# DEV accounting audit and recovery

Date: 2026-12-16 11:19:15 IST. **Daily token settlement corrected; DEV remains request-limited.** No TEST evaluation or Task 7 work occurred.

## Findings against each requested check

| Check | Finding / disposition |
|---|---|
| Actual versus reserved tokens | Before this audit: 34,240 known actual tokens, 173,203 charged estimates. Three historical failures have unknown usage and retain 6,000 reserved tokens. |
| Unused successful reservations | **Confirmed defect:** both the transport daily check and DEV preflight used max(estimate, actual) throughout rolling24h. Fixed both to settle known successes to actual input plus output usage. |
| Retry reservations | No persistent overcount. The two-attempt allowance is read-only admission headroom. It is not appended to the ledger or consumed unless an actual retry is sent. Preserved. |
| Cache hits | No quota charge: cache lookup precedes transport, so replays create no attempt/event. Historical USAGE token values are distinct from new consumption. Preserved. |
| Expired windows | Correct: entries at age >=86,400 seconds do not count toward daily admission; minute entries expire at 60.1 seconds. Old events remain as an audit history. Boundary tests passed. |
| Provider alignment | Verified account caps stay 10 RPM/100 RPD/8,000 TPM/200,000 TPD; local targets stay 8 RPM/>=7.5s/90 rolling24h/7,000 TPM/180,000 rolling24h/concurrency 1. Provider organization counters and local rolling history have different scopes and need not match numerically. |

The correction releases **132,963** overstated daily tokens: 173,203 -
(34,240 + 6,000) = 132,963. Corrected pre-run daily charge was **40,240**,
leaving **139,760** token capacity, rather than 6,797. No past event was deleted,
re-timestamped or reset. Original reserved_tokens remain immutable audit evidence
and continue to constrain the full minute. Failed, pending, missing/invalid usage
retains its reservation; valid actual usage above an estimate remains charged.
New successful events persist usage_known, settled_daily_tokens and
released_daily_tokens. Legacy successes reconcile through the same helper without
rewriting historical ledger entries. Missing usage is never assumed to be free.

The large original estimate comes from UTF-8 bytes plus message framing and the
full completion allowance. It is deliberately conservative before dispatch, but
keeping that unused allowance for the entire day after measured success was the
defect. Minute admission retains it as a separate conservative policy; it is not
reported as actual provider token consumption.

## Actual DEV recovery

| Version | Persisted predictions | Remaining | Status |
|---|---:|---:|---|
| v1-zero | 30/30 | 0 | Complete |
| v2-fewshot | 30/30 | 0 | Complete |
| v3-cot | 5/30 | 25 | Partial |

The prior 70 response payloads, frozen prompts and existing prediction prefixes
were preserved. Only uncached records ran, in deterministic v2-fewshot then
v3-cot order. Every success was checkpointed. Cache now has **85**
responses. Previously completed v1 results were loaded unchanged.

| Current run usage | Actual |
|---|---:|
| New network attempts | 15 |
| Successful responses | 15 |
| Actual input tokens | 9,481 |
| Actual output tokens | 744 |
| New recorded total tokens | 10,225 |
| Gateway cache replays | 0 |
| Failed new attempts / real429s | 0 / 0 |
| LARGE inference requests | 0 |

Saved prefixes/report reuse causes zero gateway requests and zero new tokens.
One model-list setup GET is separate from inference counts. Current-run cost at
the official notebook price snapshot is USD 0.00187961; this
is an estimate, not an invoice. Unknown historical failed-attempt billing remains
unavailable. Recorded successful tokens now total 44,465; daily charged tokens
are 50,465, including retained uncertain-attempt charges.

## Complete DEV metrics only

| Version | n | Accuracy | Invalid | Human | Input | Output | Tokens/ticket | Median ms | P95 ms | USD/1k |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| v1-zero | 30 | 0.9333 | 0.0000 | 0.2000 | 12841 | 1455 | 476.53 | 30036.25 | 52876.90 | 0.0902257 |
| v2-fewshot | 30 | 0.9333 | 0.0000 | 0.2000 | 19381 | 1453 | 694.47 | 60088.70 | 60632.10 | 0.1272617 |
| v3-cot | Pending full 30 | — | — | — | — | — | — | — | — | — |

| Label recall | v1-zero | v2-fewshot | v3-cot |
|---|---:|---:|---:|
| cancel_order | 1.0000 | 1.0000 | Pending |
| change_order | 1.0000 | 1.0000 | Pending |
| place_order | 1.0000 | 1.0000 | Pending |
| track_order | 1.0000 | 1.0000 | Pending |
| check_refund_policy | 1.0000 | 1.0000 | Pending |
| get_refund | 0.5000 | 0.5000 | Pending |
| track_refund | 1.0000 | 1.0000 | Pending |
| change_shipping_address | 1.0000 | 1.0000 | Pending |
| set_up_shipping_address | 1.0000 | 1.0000 | Pending |
| delivery_options | 1.0000 | 1.0000 | Pending |
| delivery_period | 0.5000 | 0.5000 | Pending |
| check_cancellation_fee | 1.0000 | 1.0000 | Pending |
| OTHER | 1.0000 | 1.0000 | Pending |

| Category accuracy | v1-zero | v2-fewshot | v3-cot |
|---|---:|---:|---:|
| ORDER | 1.0000 | 1.0000 | Pending |
| REFUND | 0.8333 | 0.8333 | Pending |
| SHIPPING | 1.0000 | 1.0000 | Pending |
| DELIVERY | 0.7500 | 0.7500 | Pending |
| CANCEL | 1.0000 | 1.0000 | Pending |
| OTHER | 1.0000 | 1.0000 | Pending |

| Complete version | OTHER correctly sent to human | In-scope sent to human |
|---|---:|---:|
| v1-zero | 6/6 | 0/24 |
| v2-fewshot | 6/6 | 0/24 |

Misclassified records from complete reports only:

| Version | Ticket | Gold | Predicted | Schema valid |
|---|---|---|---|---|
| v1-zero | DEV-12 | get_refund | track_refund | True |
| v1-zero | DEV-22 | delivery_period | track_order | True |
| v2-fewshot | DEV-12 | get_refund | track_refund | True |
| v2-fewshot | DEV-22 | delivery_period | track_order | True |

These are measured confusions, not prompt edits or manually corrected outputs.
Incomplete prefixes are not comparable aggregate evaluations. The official
highest-accuracy/fewer-tokens WINNER rule remains intact. WINNER is
**pending**; W1 remains pending until all 90 predictions exist.

## Exact remaining restriction and known times

Stop reason: Not enough local rolling24h request slots for this step plus retry reserve.

The binding check is the unchanged **local rolling24h request cap plus two-attempt
retry allowance**, not token capacity or a newly observed provider429. The ledger
has 88 attempts under the 90 target, leaving **2 local request slots**.
The next uncached step requires three slots: one request plus two retry slots.
Remaining daily token capacity is **129,535** under the unchanged 180,000
target. Unsent retry allowance is not reported as actual consumption.
The pending CoT row requires 2,722 tokens plus 5,444 retry-token headroom, which
fits comfortably; its three-request requirement is the sole local admission
blocker. Known successful token usage is 44,465; the other 6,000 daily charge
remains reserved against the three historical failures with unknown usage.

- Earliest next local request admission from recorded expiries: **2026-12-16 20:03:15 IST**.
- Earliest local request capacity for all 25 pending rows plus two retries,
  assuming no intervening new usage: **2026-12-17 09:39:16 IST**.
- Last provider observation: **2026-12-16 11:19:08 IST**.
- Observed provider request-bucket reset: **2026-12-17 02:11:56 IST**.
- Observed provider token-bucket reset: **2026-12-16 11:19:12 IST**.

| Allowlisted provider header | Observed value |
|---|---|
| date | Wed, 16 Dec 2026 05:49:08 GMT |
| x-ratelimit-limit-requests | 100 |
| x-ratelimit-limit-tokens | 8000 |
| x-ratelimit-remaining-requests | 38 |
| x-ratelimit-remaining-tokens | 7486 |
| x-ratelimit-reset-requests | 14h52m48s |
| x-ratelimit-reset-tokens | 3.855s |

No genuine provider rejection was observed in this run. These provider observations
are not a fresh account-wide guarantee and do not supply a TPD reset timestamp.
Groq identifies request headers as RPD and token headers as TPM; Retry-After is
returned on429. [Groq rate-limit documentation](https://console.groq.com/docs/rate-limits).
No quota polling, plan changes, model substitutions or limit bypass occurred.
Future admission must recheck current persisted state and provider information.
The earliest local release uses the conservative legacy timestamps kept when
exact historical attempt times were unavailable. No historical timestamps were
replaced with assumed provider reset times. The full-remainder capacity forecast
is planning information, not a whole-batch-fit prerequisite or a completion time;
smaller deterministic prefixes may resume earlier when their own admission fits.
Displayed times are to whole seconds. The exact earliest local recorded expiry is
20:03:15.636307 IST on 16 December; 20:03:16 IST is the first whole second after it.

## Timing, tests and integrity

Current new-call median network-attempt duration: 742.779ms.
Current new-call median gateway wall time: 60094.395ms.
The gateway includes pacing/admission wait; it is not pure provider execution time.
Historical cached score latency was preserved. Concurrency stays one.

Ten targeted accounting cases and four isolated transport regression groups passed,
using zero network calls. Tests cover success/legacy settlement, actual overruns,
uncertain/invalid/zero usage, minute reservations, pending daily reservations,
daily/minute boundary expiry, unchanged request limits/model isolation, provider
reset/margin handling, persisted settlement, free cache replay and read-only retry
planning. Simulated429 still stops without retry; sync/async retry attempts remain
paced and counted exactly once. The score/caller contract tests also passed before
live evaluation. Final protected-cell, cache, fingerprint, schema and credential
checks are reported with the completion evidence.

Final verification passed: all 70 pre-run cache payloads, all prior ledger events
and saved prediction prefixes are unchanged; prompt/split hashes match; every new
response belongs to an approved SMALL/DEV key. New settlement metadata agrees
with response usage. Minute request/token peaks and >=7.5-second spacing satisfy
the unchanged limits. Complete metrics, all recalls/categories and costs were
independently recomputed. Notebook schema/syntax and all protected cells passed;
private credential scans found none in saved notebook/documents. .env remains
Git-ignored. Task 6's saved 19/19 evidence remains untouched.

Notebook changes are confined to phase2-quota-guard (daily settlement helper and
success metadata), phase3-budget-control (same daily charge for preflight), and
execution outputs for sta-025. score, run_eval, prompts, Task 6 tools/tests,
grading helpers, reference notebook, W1 question and main.py remain unchanged.
Supporting updates: AGENTS.md, README.md, docs/phase3_completion.md,
docs/phase4_completion.md, docs/inference_budget.md, docs/risk_register.md,
docs/architecture_decisions.md, docs/requirements_traceability.md and this report.
No installs, TEST runs, Task 7+, commits or pushes. Stop for user review.
