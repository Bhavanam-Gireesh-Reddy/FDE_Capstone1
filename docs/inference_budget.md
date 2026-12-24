# Model-specific inference budget and quota recovery

## Phase 7 read-only quota checkpoint — December 17, 2026

Zero new provider requests or tokens. The physical cache, ledger and 65-prediction
DEV checkpoint are byte-identical. At inspection, all 88 historical events had
aged out of both models' rolling windows: zero active daily attempts/charges and
90 local request slots / 180,000 daily tokens per model. This is based on the
actual event timestamps, not the first December 16 expiry. The provider header
snapshot was expired and no availability probe was sent. The entries below are
historical. See the [final execution plan](final_execution_plan.md) for remaining
cold budgets and per-stage prerequisites; no inference is yet authorized.

## Phase6 offline checkpoint

Task9 code,32 reliability scenarios and a two-cache-entry flaky adaptation consumed
zero new inference requests/tokens. Historical replay usage was856 input/88 output
tokens, not new consumption. All85 responses, real ledger and DEV checkpoint remain
byte-identical. Local remainder stays2 requests and129,535 daily tokens before
the first20:03:15.636307 IST expiry on16 December. That releases only15 old records,
not the entire day. Initial Task9 admission retains3 request slots including retries.

The exact WINNER demo is prepared but cannot yet run as specified. Its DEV queries
should replay if the eventual winning-version keys match; do not silently substitute
a prompt or bypass guard admission on a miss. Remaining25 CoT queries are unchanged.
See [Phase6 report](phase6_completion.md) for retry, timeout and quota evidence.

## Phase 5 offline execution checkpoint

Tasks7a/7b/8a and94 scripted cases consumed zero inference requests/tokens and no
provider metadata calls. All85 cached responses, raw quota ledger and DEV progress
remain byte-identical. DEV remains30/30,30/30,5/30:25 CoT queries still need
admission. Local request slots remain2 with a required two-attempt retry allowance;
known actual usage44,465 plus6,000 uncertain-failure charge leaves129,535 daily
tokens. Earlier6,797 capacity was an already-corrected daily settlement defect.
No limits/reserves were changed and no quota probe was sent.

Live A01/A10/A16 demonstrations may require up to18 LARGE controller calls cold,
plus actual transport retries, fewer on exact trajectory replay; these are prepared,
not authorized for execution. A short synthetic cancellation reserves4,611/5,341/
5,812 tokens at initial/after-lookup/after-cancel stages; longer repair histories
can exceed7,000 and must pause. These are offline estimates, not live demo results. Task8b
is still unimplemented. No AGENT_REPORT or production model-quality claim exists.
See [Phase5 completion](phase5_completion.md) for scope and evidence.

## Latest accounting audit and DEV checkpoint

The previous 6,797-token remainder was caused by keeping successful request
estimates charged for a full day. Both transport and DEV daily checks now settle
valid successful usage to actual tokens; minute estimates and uncertain-attempt
charges remain conservative. Corrected pre-run daily headroom: 139,760 tokens.
Retry allowance is planning only, and cached responses add no request or token
charge. Expired minute/day entries are filtered correctly; none were deleted.

Latest progress: v1-zero: 30/30, v2-fewshot: 30/30, v3-cot: 5/30. New inference: 15 SMALL requests,
9,481 input and 744 output tokens, with zero new real429s.
Local current headroom: 2 request slots / 129,535 daily tokens.
The next step needs three request slots including two retries. Earliest next
local request admission: 2026-12-16 20:03:15 IST. No limit target was raised.

| Remaining work | SMALL | LARGE |
|---|---:|---:|
| Task 5 few-shot | 0 | 0 |
| Task 5 CoT | 25 | 0 |
| Task 6 | 0 | 0 |
| Tasks 7/8 future planning | 0 | Up to 210 cold; cache reuse may reduce |
| Task 9 future planning | 0 expected; up to 2 cache misses | 0 |
| Task 10 future planning | 60 | 60 |
| Tasks 11/12 future planning | Up to 2 classifier if chosen | Up to 2 classifier if chosen plus up to 12 agent calls |

Only current DEV continuation was authorized; future counts are planning, not
execution permission. Historical sections below retain prior snapshots and may
show superseded remaining counts. The full current reconciliation and provider
observations are in [DEV accounting recovery](dev_accounting_recovery.md).

## Historical checkpoint: resumable DEV recovery and Task 6 - 2026-12-16

The latest user instruction authorizes partial prompt-version evaluation. Per-row
admission replaces the old whole-version-fit prerequisite while retaining every
network guard and the two-attempt retry request/token allowance. Successful prefixes
are checkpointed with frozen prompt/data hashes and ordered ticket IDs. Completed
v1-zero is loaded unchanged. Resume v2-fewshot first, then v3-cot; no missing row is
counted as a prediction. A real429 still stops all live inference without retry.

At recovery preflight, SMALL retained 31 local request slots and 56,428 conservative
token capacity. The last provider observation was64 RPD requests remaining with an
unexpired request-reset timestamp; it was treated only as an observation, not fresh
account-wide state. No quota probes were sent.

An offline simulation admits 13 new v2-fewshot queries (DEV-04 through DEV-16), then
one cheaper v3-cot query (DEV-04), each retaining its own two-attempt allowance.
That projects prefixes of16/30 and4/30, respectively, if all requests succeed.
Every actual step is rechecked, so the simulation is not an execution claim.
Task 6 implementation, demonstration and nineteen tests require zero inference.
Actual recovery: 14 network requests, 8,870 input/688 output tokens,
6 cache replays, and no new real429. Progress: v1-zero: 30/30, v2-fewshot: 16/30, v3-cot: 4/30.
Local headroom at the final checkpoint: 17 request slots and 6,797
conservative token reservation capacity. The next row plus its unchanged two-retry
reserve does not fit. Remaining distinct DEV queries: 40 on SMALL; LARGE remains unused.
Task 6 adds zero inference. The model-specific future-task estimates below remain
planning quantities, not authorization or actual usage. Recompute them after a
WINNER exists; no TEST inference or Task 7+ execution occurred.
See [Phase 3 completion](phase3_completion.md) for actual headers and admission plans.



## Phase 3 admission plan - 2026-12-16

Tasks 3-5 are authorized. Before live Phase 3, the unchanged rolling-24-hour ledger
still counted 23 SMALL attempts, leaving 67 local request slots and 153,946 token
reservation capacity. The old provider 81-request observation was expired and was
not used as current quota. No quota-reset probing was performed.

Frozen prompts require 30 uncached DEV requests per version, 90 total. Nine smoke
queries are a subset of those same cache keys, so they do not add another nine
distinct requests. Conservative reservations for the three full versions are
78,473 (v1-zero), 108,173 (v2-fewshot) and 82,283 (v3-cot): 268,929 total, excluding
retry allowance. This exceeds the remaining token admission capacity even before
the request cap is considered.

The staged plan is nine smoke requests, then complete v1-zero in the prescribed
version order, replaying its first three responses. This is 36 distinct new requests
and 97,518 token reservations if successful without retries. Each stage separately
checks a two-request retry allowance and its largest reservation, while the original
per-attempt guard enforces hard ceilings for every actual attempt. Recheck admission
for each remaining complete version; never present a three-row smoke result as a
30-row comparison. WINNER and W1 stay pending while any version is incomplete.

See [Phase 3 completion](phase3_completion.md) for the eventual actual checkpoint.

## Previous Phase 3 checkpoint (before this recovery)

The admitted stage completed 36 actual SMALL attempts and 3
cache replays with no new real 429. New recorded usage: 16,158 input and
1,756 output tokens. Complete DEV reports: v1-zero.
Current local headroom: 31 request slots and
56,428 conservative token reservations. These are not billed-token
or organization-wide remaining-quota claims.

| Version | Remaining uncached DEV queries | Reservation needed | Retry-token reserve | Admitted at checkpoint |
|---|---:|---:|---:|---|
| v1-zero | 0 | 0 | 0 | True |
| v2-fewshot | 27 | 97,356 | 7,238 | False |
| v3-cot | 27 | 74,055 | 5,512 | False |

The remaining full comparison needs 54 distinct requests, not another 90: the
completed version and smoke responses remain cached. Preserve prompt and DEV
fingerprints. At the next authorized continuation, recompute both request and token
admission from the persisted ledger; do not assume provider headers are still fresh.
The blocker is conservative local full-batch capacity, not a new HTTP429. WINNER
and W1 stay pending until all three complete reports exist.

## Earlier remaining model-specific budget (superseded above)

| Work | SMALL remaining requests | LARGE remaining requests | Conservative token admission |
|---|---:|---:|---|
| Task 5 v2-fewshot | 14 | 0 | 50,476 base + 7,234 two-retry allowance for this entire remainder |
| Task 5 v3-cot | 26 | 0 | 71,304 base + 5,512 two-retry allowance for this entire remainder |
| Task 6 | 0 | 0 | Complete offline |
| Task 7/8 | 0 | Up to 210 cold; reuse may reduce | Measure actual prompt/history sizes; no live work authorized yet |
| Task 9 | 0 expected; up to 2 if cache settings differ | 0 | Winning DEV keys should replay |
| Task 10 | 60 | 60 | About 45k actual tokens/model is the official reference estimate, not this run's measured admission reservation |
| Tasks 11/12 | Up to 2 classifier if chosen | Up to 2 classifier if chosen plus up to 12 agent calls | Measure after prompt/model selection; mock failures need no inference |

Future Task 7+ counts are planning only. The full-remainder retry column above is
not a new batch-fit prerequisite: live recovery admits each next row separately
with the same two-attempt reserve. UTF-8-based admission reservations exceed
observed billed tokens and remain binding until their rolling window expires.

## Prior Phase 2 budget snapshot

Updated2026-12-15. Account limits below were verified by the user and supersede
the course's30-RPM assumption. This is a planning budget, not execution results
for unimplemented tasks. Never use TEST examples to reduce experimental costs.

## Account limits and local targets

| Resource, per model | Verified account cap | Conservative local target |
|---|---|---|
| Requests/minute |10 |8 plus>=7.5s between actual attempt starts |
| Requests/day |100 |90 over rolling24h |
| Tokens/minute |8,000 |7,000 reserved tokens |
| Tokens/day |200,000 |180,000 reserved tokens over rolling24h |
| Actual concurrency |Not specified by user |1 across both sync/async paths |

Models remain openai/gpt-oss-20b (SMALL) and openai/gpt-oss-120b (LARGE). The local
request/token ceilings are admission ceilings, not targets to consume. Failed and
pending attempts retain conservative reservations; reported successful token usage
is separate. Keep only one inference kernel active. Other tools/accounts in the
same organization can consume quota that the local ledger cannot observe.

At Phase 2 completion, SMALL's local ledger contains 23 observed attempts including
15 conservative historical entries and 8 new successes: 67 local request slots
remain under the rolling-24-hour ceiling. Conservative token reservations total
26,054, leaving 153,946 local reserved-token headroom. The last provider response
reported 81 RPD requests remaining; that is an observation, not a current guarantee.
LARGE consumed zero inference requests in Phase 2; its organization-wide remainder
has not been queried. No more baseline requests are needed: all 20 are now cached.

Groq documents request-limit/remaining/reset headers as RPD, and token headers as
TPM. Retry-After is seconds; the guard additionally accepts HTTP dates, and reset
durations such as2m59.56s. Use headers to tighten admission; do not misread RPD
headers as RPM. [Groq rate-limit documentation](https://console.groq.com/docs/rate-limits).

## Historical429 diagnosis

The old run retained12 successful cached responses and console notices of three429s,
but did not persist the error bodies or raw headers. The printed retry waits included
jitter and are not exact Retry-After values. RPM is the strongest supported hypothesis
because the helper allowed25 RPM while the account permits10. Historical RPM/TPM/
RPD/TPD classification and reset timestamps cannot be proven from the retained data.
Do not invent them or probe the API repeatedly to infer them.

The guard seeds a conservative record of15 observed old attempts (12 successes,
three429s), with the old cache's latest write time as a conservative timestamp.
Old failed-token consumption and unrelated organization usage remain unknown.
New attempts reserve before dispatch and record status, actual successful usage and
allowlisted headers after completion. Any real429 persists its classified bucket/
cooldown, trips the run and raises a non-retryable pause. No reset polling occurs.

## Earlier task budget (historical counts; current remainder above)

Counts are actual uncached inference requests, excluding model-list metadata calls.
Assume prompts/settings/fixtures stay fixed and every successful response persists.
The precise token/request counts for agentic tasks cannot be known before execution.

| Task | SMALL new requests | LARGE new requests | Basis / cache opportunity |
|---|---:|---:|---|
| Phase2 recovery |0 remaining (8 completed) |0 |Replayed12 original baseline entries; onlyS13-S20 were sent. Final evidence is in phase2_completion.md. |
| Task2 dataset |0 |0 |Pure deterministic data processing; completed offline. |
| Task3 output schema |0 |0 |Five supplied raw parser cases; no inference needed. |
| Task4 smoke tests |0 remaining |0 |All nine complete; matching response keys preserved. |
| Task5 full DEV |40 remaining |0 |v1-zero: 30/30, v2-fewshot: 16/30, v3-cot: 4/30; all successful DEV keys persist. |
| Task6 tools |0 remaining |0 |Official demo and 19 offline tests complete. |
| Task7 three agent demos |0 |Up to18 |Three tickets, maximum6 controller calls each. Source expects much less. |
| Task8 agent evaluation |0 |Up to192 gross |32 tickets*6 maximum. Demo trajectories may replay, reducing combined Task7+8 distinct calls to<=192 when identical; cold planning reserves210. |
| Task9 flaky demo |0 expected |0 |Two winning-prompt DEV queries already cached by Task5. The simulated429/timeout are not network attempts. Budget up to2 SMALL if cache/settings differ, and investigate the difference. |
| Task10 final TEST |60 |60 |All60 held-out queries on both models; frozen prompt. No prompt development from TEST. |
| Task11 API demos |0-1 classifier |0-1 classifier |Exactly one chosen-model classification for an agent fixture; TEST OTHER classifier should replay. LARGE agent steps should replay Task8 for the same fixture; allow up to6 extra if controller history differs. |
| Task12 real happy path |0-1 classifier |Up to6 agent calls plus0-1 classifier |One shipped-order query. Only CHOSEN_MODEL classifies. Failure/health/input tests use zero real calls. |
| Final clean replay |0 expected |0 expected |Unchanged successful prompts replay. Any unexpected cache miss needs budget review, not silent rerun. |

Historical Phase 2 cold estimate: after baseline recovery, the main SMALL budget was150 (90 DEV plus60 TEST), plus
up to2 classifier requests if SMALL is chosen. LARGE's main budget is the agent
trajectories plus60 TEST and up to6 happy-path controller calls; chosen-model API
classification adds at most2. Plan a cold conservative LARGE ceiling of284 including
210 demo/evaluation calls,60 TEST,6 possible demo misses,6 happy-path calls and2
classifications. Successful trajectory reuse should reduce that substantially.
These are maxima/planning estimates, not reserved quota or measured usage.

## Token budget

| Work | SMALL token planning estimate | LARGE token planning estimate | Evidence |
|---|---:|---:|---|
| Completed first12 baseline |4,087 recorded |0 |3,706 prompt+381 completion; failed-attempt usage unknown. |
| Completed8 recovery responses |2,681 recorded |0 |2,449 prompt+232 completion; exactly8 new successful attempts. |
| Three-version DEV |About56k |0 |Official notebook reference estimate, not this project's results. |
| Final TEST |About45k |About45k |Official notebook reference estimate for each model. |
| Agent demos/evaluation |0 |About70-77k |Official reference estimate; model/tool trajectories may differ. |
| API extras |Measure; reserve under daily ceilings |Measure; reserve under daily ceilings |Query path and CHOSEN_MODEL not yet selected. |

At90 daily requests, RPD often binds before180k tokens. However long prompts can
make TPM/TPD bind first. The guard admits text-only requests using a conservative
UTF-8 byte bound plus framing and full completion allowance, retaining the reservation
for a full minute. This can reduce throughput below8 RPM. A reservation>7,000 pauses
locally; review context/estimation before later agent work rather than bypassing the
guard or altering official inputs. The token estimates above do not override admission.

## Dependency-aware execution schedule after Phase2 approval

- Use at most80 planned network requests/model per rolling24h, leaving10 local
  request slots for transient errors below the hard local90 ceiling.
- DEV: run two prompt versions (60 distinct queries) in one suitable window, then
  the remaining version (30) in a subsequent window. Smoke queries are included,
  not added to the90 total. Persist all successes.
- LARGE agent work: run the three required demos, then evaluate sequentially in
  cache-preserving chunks with reset_db per ticket. Pause before admission budgets
  expire; do not convert quota exhaustion into fabricated success metrics.
- Final TEST: reserve a fresh window with>=60 requests and estimated45k tokens for
  EACH model before launching the prescribed gather expression. Keep the task
  interfaces/default concurrency unchanged; transport concurrency remains1.
- API demos/tests follow model selection. Use stand-ins for all failure paths;
  reserve only the real happy-path and genuinely new classification queries.
- At least2 quota windows/model are needed for the typical remaining workloads.
  With80 planned calls/window, SMALL150-152 requires at least2 windows; LARGE's
  cold284 ceiling requires at least4. Token budgets and actual retries can extend
  this. No calendar dates are promised before later phases are approved.

Do not upgrade the plan, create accounts, substitute models or bypass provider
limits. Staging and persistent replay are the permitted way to complete V1.
