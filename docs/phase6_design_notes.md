# Phase 6 reliability compatibility decisions

Task 9 keeps exact backoff_seconds, classify_one and classify_batch interfaces.
The official generic retry of RateLimitError applies to the provided simulated
errors. Actual SDK429 is already captured and converted to InferenceQuotaPause by
the approved guard, so it stops the current run instead of entering the retry ladder.
No supplied gateway or quota-guard source is changed for this integration.

Task 9 will use a context-local pace wrapper: outside Task9 it delegates unchanged
to the provided pacer; inside Task9, mocks require no physical quota and real calls
wait against the persistent guard without reserving another attempt. An async
transport queue serializes Task9 real calls before the timeout; actual SDK dispatch
rechecks admission and persists exactly one reservation, including each real retry.
The official batch semaphore(default3) remains unchanged; actual network concurrency
stays1. Cache hits bypass the physical queue and quota. This avoids phantom legacy
reservations for simulated errors and duplicate daily accounting.

The original30-second wait_for still wraps the single-attempt caller. Pacing and
Task9 queue admission occur before it. Concurrent non-Task9 calls can still change
state before SDK revalidation; the guard remains authoritative and may conservatively
pause. One active inference kernel remains required. A timeout after dispatch has
unknown billing; persistent pending/failure reservations must not be released as zero.

backoff_seconds retains the exact cap60 Retry-After contract. Full actual-provider
cooldowns remain enforced by the unchanged guard and are never truncated for retry.
HTTP-date/compound reset parsing stays in that guard. Ordinary injected Retry-After
seconds use the required Task9 helper. External asyncio cancellation propagates;
ordinary failures return a safe result and exactly one allowlisted final log.

The exact official demo uses WINNER, which remains unset. A separately labelled
offline adaptation will run the unchanged reset_flaky/flaky_allm helpers on DEV[:2]
with frozen v1-zero and cache-only completion. Any cache miss must fail closed.
The WINNER-based demo is prepared but not run. No TEST or agent evaluation occurs.

The simulation distinction is explicit: an idempotent runtime make_api_error wrapper
tags exceptions created by the unchanged local helper. Unmarked RateLimitError
fails closed and trips the in-process circuit. Real SDK429 still uses the existing
durable guard path with full header capture. No remote error is assumed simulated.
Initial Task9 admission retains three request slots/token headroom; subsequent
retries require only the remaining2/1 attempts. This is planning, not consumption.
The portable tests/task9_offline.py owns fake clients and one fresh temporary ledger
per case; normal notebook execution only defines the tests and prints its command.
