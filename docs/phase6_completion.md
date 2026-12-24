# Phase 6 completion - offline reliability engineering

Date: 2026-12-16 18:37:57 IST. **Task 9 offline implementation complete: 32/32 scenarios passed.**
No live inference, provider metadata calls, TEST evaluation, agent evaluation or
Task 10+ implementation occurred. All 85 existing responses and earlier evidence
were preserved. The exact official WINNER-based demo remains pending; a labelled
cache-only adaptation using the provided flaky helper completed without inference.

## 1. Files and cells

- TicketSense_Final.ipynb: sta-037 now implements TIMEOUT_S=30,
  backoff_seconds(attempt, retry_after=None), async classify_one(row, version,
  model, sem, call=allm), and async classify_batch(rows, version, model,
  concurrency=3, call=allm). Public signatures/defaults are preserved.
- Added phase6-offline-tests, with real execution outputs for the isolated suite.
  It does not run against live notebook globals. Outside the isolated harness it
  prints the safe runner command instead of changing clients or quota state.
- Added tests/task9_offline.py, a portable fake-SDK executor with temporary test
  ledgers/cache copies and actual cached dataset fixtures. Default execution never
  rewrites the notebook. --save-notebook-outputs explicitly records executed cells;
  --report PATH exports measured JSON evidence.
- Created docs/phase6_completion.md and docs/phase6_design_notes.md. Updated
  AGENTS.md, README.md, docs/LLD.md, docs/data_contracts.md,
  docs/architecture_decisions.md, docs/requirements_traceability.md,
  docs/inference_budget.md, docs/implementation_plan.md, docs/source_review.md
  and docs/risk_register.md for current scope/evidence.

No earlier notebook cell object changed, including Part 0, cache helpers, quota
guard, frozen prompts, baseline/splits/DEV outputs, tools, agent and verifier.
The immutable reference and main.py are unchanged. No dependency was installed.

## 2. Official contract and result behavior

| Requirement | Implemented behavior |
|---|---|
| Backoff | Retry-After seconds clamped to0..60; otherwise min(20,2**attempt)+uniform(0,1); invalid/non-finite header falls back to jitter formula |
| Async calls | wait_for(call(messages, model, call_id='p5'), timeout=30) |
| Concurrency | One Semaphore(concurrency), default3; gather preserves input ordering |
| Attempts | Up to original MAX_TRIES=3; no unnecessary sleep after final failure |
| Retry types | Async timeout and transient SDK errors; explicitly simulated429 may retry; actual/unknown429 fails closed |
| Parsing | Existing build_messages/parse_label; invalid content falls back without resampling |
| Output | Same classify fields plus ticket_id/attempts; valid low confidence/OTHER routes to human |
| Exceptions | Ordinary failures become OTHER/low/invalid/human with class-name reason; external cancellation propagates |
| Logging | uuid4().hex[:8] correlation; exactly one allowlisted final event per completed ticket |

Malformed gateway results cannot retain a partially valid prediction. Successful
invalid JSON still retains its returned usage/latency. Failed calls report zero
known returned tokens, not a claim of zero provider cost. Dispatch uncertainty
remains conservatively charged in the existing ledger. No business operation is
called or retried by Task9.

## 3. Quota integration and429 compatibility

The generic official retry instruction is subordinate to the approved real429
stop behavior. The original SDK guard still records actual429, full Retry-After
and reset information, trips the run and raises non-retryable InferenceQuotaPause.
Task9 does not retry it. A simulated SDK-path429 test observed one fake post,
one test-ledger event, full125-second cooldown and no second post.

The unchanged make_api_error implementation is retained behind an idempotent
runtime wrapper that tags its local simulated exceptions. The official flaky
helper therefore retries its synthetic429 normally. An unmarked RateLimitError
is not assumed fake: it stops retries and trips the in-process circuit. Custom
real callers must use the SDK guard; only that guard can persist actual attempt
history and full provider cooldown metadata. Raw injected callers are test hooks,
not an alternate route around provider limits.

The provided pace source remains untouched. A context-local wrapper delegates
unchanged outside Task9. Within Task9 it skips physical accounting for mocks/cache
and waits against the persistent guard without creating another reservation.
Task9 real calls share an async transport queue across both models; queue/pacing
waits precede the30-second caller timeout. The SDK rechecks and records the actual
attempt exactly once. The tests measured semaphore peak3 for mocks and physical
peak1 across simultaneous model batches.

Initial admission retains three request slots and corresponding daily token
headroom for one request plus two retries. The allowance decreases only as actual
retry opportunities are used; unsent retries are never persisted as consumption.
At88/90 recent attempts the next new ticket is blocked, even with token capacity.
Success settles daily tokens to actual usage; minute estimates and unknown failed/
pending usage remain conservative. Cache replay needs no new request reservation.

## 4. Offline tests - expected versus actual

All SDK posts in this table are **simulated**, writing only isolated temporary
test ledgers. Backoff/pacing tests use an advancing mock clock. Request-timeout and
concurrency tests use real short async waits; TIMEOUT_S is restored to30 afterward.

| Case | Expected | Actual observed evidence | Outcome |
|---|---|---|---|
| first-attempt success | Exact classify-plus-ID/attempts result; one safe log | `{"intent": "track_order", "human": false, "attempts": 1, "logs": 1}` | PASS |
| low-confidence routing | Valid low confidence routes to human | `{"intent": "track_order", "human": true, "attempts": 1, "logs": 1}` | PASS |
| OTHER routing | Valid OTHER routes to human | `{"intent": "OTHER", "human": true, "attempts": 1, "logs": 1}` | PASS |
| invalid content is not resampled | Safe fallback with measured response tokens; no retry | `{"safe_fallback": true, "attempts": 1, "successful_response_tokens_preserved": 12}` | PASS |
| temporary server failure recovery | One transient retry; no mock quota consumption | `{"attempts": 2, "sleep_s": 2.25, "logs": 1, "persistent_attempts": 0}` | PASS |
| simulated429 Retry-After | Provided simulated429 retries after one second | `{"attempts": 2, "sleep_s": 1.0, "logs": 1, "persistent_attempts": 0}` | PASS |
| API timeout recovery | Provided API timeout retries then succeeds | `{"attempts": 2, "sleep_s": 2.25, "logs": 1, "persistent_attempts": 0}` | PASS |
| retry exhaustion | Three attempts, two sleeps, zero known failure tokens, human fallback | `{"attempts": 3, "backoff_sleeps": 2, "no_final_sleep": true, "safe_fallback": true}` | PASS |
| wait_for timeout exhaustion | Every timed-out caller cancelled; bounded retries and one final log | `{"calls": 3, "cancelled": 3, "attempts": 3, "orphan_call_tasks": 0, "fallback": "fallback: TimeoutError"}` | PASS |
| non-retryable exception | One attempt, no delay/retry, no raw exception logging | `{"attempts": 1, "retry_sleeps": 0, "exception_class_only": true}` | PASS |
| malformed gateway result | Missing usage fields cannot leave a falsely valid prediction | `{"safe_fallback": true, "attempts": 1}` | PASS |
| prompt construction failure | No caller invocation; one safe fallback log | `{"attempts": 0, "caller_not_invoked": true, "logs": 1}` | PASS |
| backoff and jitter bounds | Exact exponential/cap/jitter formula and Retry-After seconds contract | `{"jitter_boundary_combinations": 12, "retry_after_cap_s": 60, "fractional_seconds": 2.5}` | PASS |
| pacing outside request timeout | Slow admission does not consume the caller timeout | `{"admission_wait_exceeded_call_timeout": true, "result_valid": true}` | PASS |
| batch concurrency and ordering | At most3 active mocks; ordered gather despite out-of-order completion | `{"scheduled_limit": 3, "peak": 3, "input_order_preserved": true, "logs": 9, "unique_ids": 9}` | PASS |
| serial batch configuration | Explicit concurrency1 remains serial and ordered | `{"scheduled_limit": 1, "peak": 1, "input_order_preserved": true, "logs": 9, "unique_ids": 9}` | PASS |
| invalid concurrency fails early | Reject deadlocking/non-integral semaphore configurations | `{"invalid_values_rejected": 4, "tasks_created": 0}` | PASS |
| empty batch | Empty ordered result and no ticket log | `{"results": 0, "logs": 0}` | PASS |
| external task cancellation | Do not swallow cancellation or leave held slots/orphan tasks | `{"external_cancellation_propagated": true, "semaphore_released": true, "no_fake_completion_log": true}` | PASS |
| actual-provider429 path simulation | Unchanged SDK guard converts429 to non-retryable pause; no retry storm | `{"fake_provider_posts": 1, "automatic_retries": 0, "full_cooldown_s": 125, "next_ticket_blocked": true}` | PASS |
| unmarked429 fails closed | Only explicitly simulated test429 may retry; ambiguous429 stops the run | `{"unmarked429_not_assumed_simulated": true, "attempts": 1, "retry_sleeps": 0, "in_process_circuit_tripped": true}` | PASS |
| SDK integration reservation and concurrency | Single actual transport; exactly one persistent fake event per post; settled usage | `{"fake_posts": 3, "persistent_test_events": 3, "physical_peak": 1, "daily_actual_tokens": 36, "duplicate_reservations": 0}` | PASS |
| cache does not consume quota | Second identical call reuses response with no new ledger event/reservation | `{"fake_posts": 1, "cache_replays": 1, "ledger_unchanged_on_replay": true, "historical_tokens_not_new_consumption": true}` | PASS |
| guarded SDK retry accounting | Each real-path simulated retry counted once; unknown failure charged conservatively | `{"fake_posts": 2, "persistent_test_events": 2, "unknown_failure_reservation_retained": true, "successful_actual_tokens": 12}` | PASS |
| timeout after SDK dispatch accounting | Timed-out dispatched calls retain unknown-usage reservations; callers cancelled | `{"timed_out_fake_posts": 3, "persistent_unknown_attempts": 3, "reservations_not_released_as_zero": true, "orphan_callers": 0}` | PASS |
| transport queue outside timeout | Queue wait can exceed deadline while each actual call still succeeds within its own deadline | `{"all_valid": true, "queued_admission_exceeded_attempt_timeout": true, "physical_peak": 1}` | PASS |
| shared transport across models | Concurrent Task9 batches share physical concurrency1 and separate model ledgers | `{"models": 2, "persistent_events": 2, "shared_physical_peak": 1}` | PASS |
| cache after quota circuit trip | A tripped network circuit does not consume quota or block existing cache replay | `{"cached_response_allowed_after_trip": true, "new_fake_posts": 0}` | PASS |
| original pacer delegation | The runtime wrapper preserves pacing outside Task9 context | `{"outside_task9_original_pacer_preserved": true}` | PASS |
| quota admission is read-only | Blocked real-gateway attempt adds no phantom reservations or retries | `{"local_pause": true, "fake_posts": 0, "ledger_not_modified_by_preadmission": true}` | PASS |
| two-retry headroom retained | Two remaining slots cannot admit a new three-attempt ticket; allowance is not persistent consumption | `{"available_request_slots": 2, "initial_attempt_slots_required": 3, "no_post_or_extra_reservation": true}` | PASS |
| correlation and logging privacy | 40 unique tested IDs and exactly one allowlisted log per ticket; no text/reasoning | `{"completed_tickets": 40, "unique_ids": 40, "exactly_one_log_each": true, "only_allowlisted_fields": true}` | PASS |

## 5. Provided flaky-helper demonstration

The exact official expression uses WINNER, which is not yet available. No fake
WINNER was assigned and no frozen prompt was changed. The prepared uncalled
run_official_task9_demo function preserves reset_flaky followed by
classify_batch(DEV[:2], WINNER, SMALL, call=flaky_allm).

The separate **offline adaptation** ran the original reset_flaky/flaky_allm using
frozen v1-zero. Its first two per-ticket failures were the supplied simulated429
and timeout; its third attempt replayed the existing allm cache entry. Any cache
miss was wired to a fake/forbidden SDK, so it could not reach Groq. Results:

| Ticket | Cached intent | Valid | Attempts | Historical input | Historical output | Recorded latency ms |
|---|---|---|---:|---:|---:|---:|
| DEV-01 | cancel_order | True | 3 | 429 | 46 | 426.4 |
| DEV-02 | cancel_order | True | 3 | 427 | 42 | 7758.2 |

Actual new inference: **0 requests,0 tokens**. Cache replays: **2**. Historical
usage attached to those responses: 856 input and
88 output tokens (944 total).
These are replayed measurements, not newly consumed tokens or fresh provider latency.
No persistent attempt or volatile pacing reservation was created for the demo.

Actual final structured demo logs:

```json
{"request_id": "98d87238", "ticket_id": "DEV-01", "model": "openai/gpt-oss-20b", "prompt_version": "v1-zero", "intent": "cancel_order", "needs_human": false, "latency_ms": 426.4, "tokens": 475, "attempts": 3, "decided_by": "ai"}
{"request_id": "1e57c5e8", "ticket_id": "DEV-02", "model": "openai/gpt-oss-20b", "prompt_version": "v1-zero", "intent": "cancel_order", "needs_human": false, "latency_ms": 7758.2, "tokens": 469, "attempts": 3, "decided_by": "ai"}
```

The logs contain only request/ticket IDs, prescribed model/version, validated
intent/human flag, latency/tokens/attempts and class-name decision provenance.
No ticket text, summary, reasoning, credentials, raw prompts, raw exceptions or
tool payloads are logged. The40-ticket test observed40 distinct IDs and one event
per ticket. Eight-hex IDs follow the official contract; this is not a proof of
collision freedom at production scale.

## 6. Timing and accounting scope

Successful results preserve the provided gateway latency; cache hits retain the
original saved value. Failure latency uses current elapsed wall time across retry/
waits. TASK9_TRACE separately records current wall_ms, transport/pacing admission_ms
and aggregate caller_ms, plus cache status and attempts. Wall time also includes
the outer semaphore queue and backoff; caller time is not overall ticket latency.
No synthetic timing or token values are presented as live model performance.

Timeout after SDK dispatch cancels the caller and releases locks, but usage may
be unknown. The unchanged guard leaves a pending attempt reservation; the suite
verified three timed-out fake posts remained three charged unknown attempts.
Retries cannot multiply reservations outside actual SDK dispatch. There is still
no whole-ticket service deadline across semaphore wait, pacing and backoff.

## 7. Current persisted quota and pending inference

At 2026-12-16 18:37:57 IST, SMALL has 88 rolling24h attempts under the90 target,
44,465 known successful tokens and 50,465 charged daily tokens including
6,000 held for historical unknown failures. Local remainder: **2
request slots** and **129,535 daily tokens**. A new uncached classification
still needs three request slots including retries, so no DEV inference was sent.

The first local expiry is 2026-12-16 20:03:15 IST (exact historical timestamp
20:03:15.636307 IST). Only15 old records expire then: if no other usage occurs,
73 records still remain and there are 17 local request slots.
**This is not a full quota reset.** Admission must be recomputed per attempt;
all unexpired reservations, provider headers and retry reserves still apply.

Last actual provider observation remains 2026-12-16 11:19:08 IST:
38 RPD requests and7,486 TPM tokens remaining at that observation; request reset
recorded for 2026-12-17 02:11:56 IST. The token observation has
expired, and no provider TPD reset is known. Nothing was probed to refresh it.

| Frozen DEV version | Checkpoint | Status |
|---|---:|---|
| v1-zero | 30/30 | Complete |
| v2-fewshot | 30/30 | Complete |
| v3-cot | 5/30 | Partial |

Twenty-five CoT predictions, WINNER and W1 remain pending. No TEST, live agent
demonstrations or full agent evaluation occurred. LARGE live usage in this phase
is also zero; two-model transport tests used fake SDK responses only.

## 8. Reproduction, limitations and coverage

Run from the workspace with the existing interpreter:

```powershell
.\.FDE_Capstone\Scripts\python.exe -B tests/task9_offline.py
```

The runner requires the existing local Bitext Arrow cache and response cache,
loads no credentials and creates no real SDK client. It refuses a real post.
Fake clients, counters, caches and ledgers live in an isolated process/temporary
workspace. Normal notebook execution cannot accidentally run fixture resets on
the real ledger. Existing85-entry cache, real ledger and DEV checkpoint were
verified byte-identical before/after.

The Windows harness uses a Selector event-loop policy to avoid an observed
Proactor cleanup invalid-handle exit. A temporary atomic-rename denial during
rapid fixture reset was addressed with one fresh workspace ledger per test case;
its underlying transient file-handle cause was not established. Neither change
alters the production quota guard or installs a dependency. Final execution exited0
with all32 scenarios passing and real notebook outputs saved.

Task9 code and offline reliability behavior are evidenced. Its exact WINNER-based
official demo remains pending, so full live/demo acceptance and its10 rubric marks
are not claimed as completed. Earlier48 fully evidenced checklist marks remain;
Task7b demos/Task8b evaluation and Task5/W1 are still pending. Task10+ is untouched.

One inference kernel is required. The Task9 transport queue covers canonical allm/
flaky_allm; unrelated concurrent sync/custom callers may change quota between the
read-only precheck and SDK revalidation. The SDK remains authoritative and can
conservatively pause or wait, including inside the timeout in that race. This does
not permit a quota bypass. Arbitrary injected real callers are unsupported unless
they use the same guarded SDK. No retry logic is applied to business mutations.

No main.py edits, dependencies, commits or pushes. Stop for approval.

Final verification passed: all prior notebook cell objects except the authorized
Task9 placeholder are identical; the original reference hash, agent/tools/verifier,
frozen prompts and quota-helper source are unchanged. Public signatures/defaults,
saved32-case outputs and the two cached demo logs were checked. All85 cache entries,
real ledger and DEV progress are byte-identical. Notebook schema/syntax, private
credential scan, Markdown links/fences, official100-mark rubric arithmetic and
temporary workspace cleanup passed. .env remains excluded by Git.
