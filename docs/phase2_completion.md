# Phase 2 recovery and completion report

Completed 2026-12-15, Asia/Calcutta. Scope: initialization, original Task 1 baseline,
Task 2, quota protection and documentation. Task 3 and later tasks were neither
implemented nor executed. No package installation/upgrade, commit or push occurred.

## 1. Rate-limit diagnosis and observed headers

The previous run retained successful responses and three console429 notices, but
not error bodies or raw headers. RPM is the likely cause because the old helper
allowed25 RPM while the user-verified cap is10. It is not possible to prove the
historical bucket or reconstruct exact Retry-After/reset values; printed waits
included jitter. No API polling was used to discover whether a limit had reset.

The last original cache write was already more than60 seconds old when recovery
was evaluated. Twelve known successes and three observed failed attempts were
migrated conservatively into persistent local accounting. Eight uncached requests
then completed under the guard: **zero new429s, zero retries**.

The latest actual successful response reported, at2026-12-15 14:55:18 UTC
(20:25:18 Asia/Calcutta):

| Header | Observed value / meaning |
|---|---|
| x-ratelimit-limit-requests |100 requests/day |
| x-ratelimit-remaining-requests |81 at that observation |
| x-ratelimit-reset-requests |4h33m36s duration reported at observation |
| x-ratelimit-limit-tokens |8,000 tokens/minute |
| x-ratelimit-remaining-tokens |7,668 at observation |
| x-ratelimit-reset-tokens |2.49s duration reported at observation |
| Retry-After |Absent on these successful responses; not invented |

Header meanings follow [Groq's rate-limit documentation](https://console.groq.com/docs/rate-limits).
These are historical observations, not a promise about current organization quota.

## 2. Conservative guard and retry ownership

Per-model targets:8 RPM, minimum7.5s start spacing,90 attempts/rolling24h,7,000 TPM,
180,000 tokens/rolling24h. Actual initial concurrency is1 across sync and async.
The original gateway source/signatures and cache keys remain unchanged. A separate
quota cell overrides only runtime RPM/TPM configuration and wraps actual SDK calls.
Every network attempt, including original-helper retries, is reserved persistently
before dispatch. Cached responses never enter this network gate.

A real429 records an allowlisted header set, classified bucket and cooldown, then
raises InferenceQuotaPause outside RETRYABLE. This stops the run without automatic
429 retries. Other transient errors keep the original sync retry owner; allm remains
single-attempt for the future async owner. SDK retries remain disabled. Full
Retry-After/reset delays are respected rather than truncated. No model/provider,
plan or account changes were made.

Simulated checks passed for duration/HTTP-date parsing, header filtering, all four
budget dimensions, RPD/TPM header meaning, one-attempt429 stop, persistent cooldown,
non-429 retry spacing/accounting, cache bypass and async guarding. No real tokens
were used by those tests.

Observed live recovery evidence:

| Check | Measured result |
|---|---:|
| Successful new attempts |8 |
| New429 / retries |0 /0 |
| Minimum recorded start interval |7.500699s |
| Peak requests in a rolling60.1s window |3 |
| Peak reserved tokens in a rolling60.1s window |6,012 |
| Local rolling24h observed-attempt count, including conservative legacy history |23 |
| Remaining local request slots under90, at verification |67 |
| Rolling24h token reservation, including failure allowance |26,054 |
| Local reserved-token headroom under180,000 |153,946 |

The byte-based reservation is intentionally conservative and can limit throughput
below8 RPM. It is not the same as billed tokens. One active kernel is required;
this is not multi-process or organization-wide quota coordination.

## 3. Cache integrity, persistence and reuse

- All12 original entries were matched toS01-S12 using the unchanged RULES_V1,
  LABEL_GUIDE, model, JSON mode, max_tokens and original _cache_key function.
- Fresh-interpreter reconstruction and a restarted Jupyter kernel loaded those12
  entries from disk. No entry was invalidated or recomputed.
- The full baseline used12 cache hits plus8 new requests forS13-S20.
- A post-run fresh-process read found20 entries; all original12 payloads are exactly
  equal to their pre-recovery snapshots. This verifies persistence after shutdown.
- An additional cache-hit validation made zero network requests and used a separate
  call_id so it did not contaminate baseline totals.
- Cache and persistent inference_usage.json remain beside one another in the
  existing local temp/ticketsense_cache directory; neither is a public artifact.

## 4. Completed baseline and per-ticket predictions

**16/20 correct = 80%.** The simple zero-shot prompt was not changed,
tuned or manually corrected. The85% target belongs to the later held-out TEST
evaluation, not Task 1's20-ticket baseline.

| Ticket | Gold intent | Predicted intent | Correct |
|---|---|---|---|
| S01 | check_cancellation_fee | check_cancellation_fee | Yes |
| S02 | check_refund_policy | check_refund_policy | Yes |
| S03 | delivery_period | track_order | No |
| S04 | get_refund | get_refund | Yes |
| S05 | change_shipping_address | change_shipping_address | Yes |
| S06 | OTHER | OTHER | Yes |
| S07 | OTHER | OTHER | Yes |
| S08 | track_refund | OTHER | No |
| S09 | change_order | change_order | Yes |
| S10 | OTHER | OTHER | Yes |
| S11 | OTHER | OTHER | Yes |
| S12 | place_order | OTHER | No |
| S13 | OTHER | OTHER | Yes |
| S14 | track_order | track_order | Yes |
| S15 | delivery_options | delivery_options | Yes |
| S16 | cancel_order | cancel_order | Yes |
| S17 | OTHER | OTHER | Yes |
| S18 | OTHER | OTHER | Yes |
| S19 | set_up_shipping_address | change_shipping_address | No |
| S20 | OTHER | OTHER | Yes |

## 5. Misclassification root causes

| Ticket | Observed model output | Classification of failure | Plausible semantic cause |
|---|---|---|---|
| S03 | `{"intent":"track_order"}` |Genuine intent misclassification; valid JSON and supported label |'how soon can I expect the shipment' mixes delivery-duration and order-tracking language. |
| S08 | `{"intent":"OTHER"}` |Genuine intent misclassification; valid JSON and supported label |'updates on my compensation' does not explicitly name a refund. |
| S12 | `{"intent":"OTHER"}` |Genuine intent misclassification; valid JSON and supported label |'earn some of your item' is an awkward purchasing paraphrase. |
| S19 | change_shipping_address |Supported-label confusion |'submit another shipping address' is closer to setup than modification, but wording is ambiguous. |

The first three were checked directly against their preserved raw cached responses.
None was invalid JSON, an unsupported label or a parsing failure. Explanations of
why the model chose a label are hypotheses, not evidence of its internal reasoning.

## 6. Token and cost accounting

| Portion | Responses | Prompt tokens | Completion tokens | Total recorded tokens |
|---|---:|---:|---:|---:|
| Original successful responses, replayed |12 |3,706 |381 |4,087 |
| Newly consumed recovery responses |8 |2,449 |232 |2,681 |
| Full20-ticket baseline |20 |6,155 |613 |6,768 |

LARGE inference usage was zero. Old rejected attempts have no retained token usage;
their billing/quota consumption is unknown and not fabricated. Cached historical
usage contributes to the official baseline comparison, not new consumption.

Using the preserved notebook price snapshot (SMALL USD0.17 input and0.36 output
per million tokens), total hypothetical paid cost isUSD0.00126703 for20 tickets,
or **USD0.0633515 per1,000 tickets**. This is not an invoice or a claim
about current provider prices. The baseline cell prints the rounded value0.063352.

## 7. Actual dataset engineering results

| Stage | Records |
|---|---:|
| Raw Bitext rows |26,872 |
| Rows matching52 RESERVED normalized texts |77 excluded |
| Additional normalized duplicate rows |2,573 excluded |
| Eligible unique candidates |24,222 |

| Label | DEV | TEST | POOL |
|---|---:|---:|---:|
| cancel_order | 2 | 4 | 2 |
| change_order | 2 | 4 | 2 |
| place_order | 2 | 4 | 2 |
| track_order | 2 | 4 | 2 |
| check_refund_policy | 2 | 4 | 2 |
| get_refund | 2 | 4 | 2 |
| track_refund | 2 | 4 | 2 |
| change_shipping_address | 2 | 4 | 2 |
| set_up_shipping_address | 2 | 4 | 2 |
| delivery_options | 2 | 4 | 2 |
| delivery_period | 2 | 4 | 2 |
| check_cancellation_fee | 2 | 4 | 2 |
| OTHER | 6 | 12 | 6 |
| **Total** |**30** |**60** |**30** |

The required instruction/category/intent/flags/response source columns,27 raw
intents,20 SAMPLE tickets,32 AGENT_SET tickets and148 mock orders were verified.
The Task 2 outputs print only three DEV examples; TEST query text was not displayed
for prompt development or sent to an LLM.

## 8. Leakage and reproducibility acceptance

All passed: one Random(42); exact per-label counts; first normalized duplicate
retention; RESERVED raw exclusion; uniqueness within each split; disjoint raw and
rendered text across splits; no rendered fixture collision; placeholder replacement;
ticket identifiers; exact five record fields; category mapping; identical full
records and provenance on independent rebuild. The mock DB remains unchanged.

Frozen split SHA256 fingerprints (canonical sorted-key JSON):

| Split | Fingerprint |
|---|---|
| DEV | `a2167c8d4821b59adc1bcea9730c23b7aa3786664509f1767c1fbb3354b66655` |
| TEST | `e7101cbbe685d515ebb699976afd472282c48716a75b8174b90d0609f1afb244` |
| POOL | `fed0c8294db793f22721959cd4e0b274d08e617e55b0a3f7a85c594bae1080bc` |

## 9. Files, cells and compatibility

Modified project files: TicketSense_Final.ipynb, AGENTS.md, README.md, docs/HLD.md,
docs/LLD.md, docs/architecture_decisions.md, docs/implementation_plan.md,
docs/requirements_traceability.md, docs/risk_register.md and docs/source_review.md.
Created docs/inference_budget.md and this report. The private quota ledger is a
local runtime artifact; existing successful cache content was preserved.

Task1 sta-015 and Task2 sta-018 sources remain exactly as approved before recovery;
only their execution outputs changed. New cells: phase2-quota-guard,
phase2-dataset-validation and phase2-cache-audit. Existing initialization and
Phase2 validation cells were executed again. All official helper sources and every
original Task3+ cell remain unchanged, including grading helpers and _summary.
Original notebook SHA256 remains
`e92ac4f003945988f71ff5487b3f13b27b9b107413112c834803cc3306ae5ee8`.
main.py remains empty. The saved notebook was schema-validated and scanned for the
loaded key and credential-like patterns without displaying credentials.

## 10. Requirement coverage and remaining work

Task1's6-mark requirements and Task2's8-mark requirements have implementation and
execution evidence: **14 rubric marks of requirements covered**, not a grading
award. No later-task performance or API-test success is claimed.

There is no remaining Phase2 blocker. Historical429 header detail and failed-token
usage remain unavailable. Conservative token admission, external organization
usage and single-kernel operation remain limitations. Optional progress-widget
warnings did not prevent execution; no package upgrade was needed.

The [model-specific remaining budget](inference_budget.md) stages later experiments
under90 local requests/rolling24h. Typical remaining work requires at least two
quota windows/model, and the cold LARGE upper bound can require four planned
windows at80 requests/window. A clean cached replay is distinct from new inference.

Recommended next phase after approval: Task3 schema/parser, Task4 prompt variants
using POOL only, and Task5 measured DEV comparison plus W1, staged by quota.
Stop here; do not implement those tasks, agent enhancements, commit or push.
