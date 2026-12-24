# Phase 11D.3C paired evaluation

## Final paired results · December 22, 2026

**120/120 complete.** The original v1-zero SMALL classifier scored 100/120. The frozen SVM scored 120/120. Hybrid retained the LLM predictions and changed only the confidence and escalation decision. This supplementary experiment leaves the academic TEST score at 50/60 (83.33%) for both models, below 85%. No classifier or agent has been promoted.

### Paired classification

| Method | Correct | Accuracy | 95% Wilson interval | Macro precision / recall / F1 | High-confidence errors | Invalid |
| --- | --- | --- | --- | --- | --- | --- |
| LLM | 100 | 83.33% | 75.65%–88.94% | 89.90% / 80.77% / 81.19% | 20 | 0 (0.00%) |
| SVM | 120 | 100.00% | 96.90%–100.00% | 100.00% / 100.00% / 100.00% | 0 | 0 (0.00%) |
| Hybrid | 100 | 83.33% | 75.65%–88.94% | 89.90% / 80.77% / 81.19% | 0 | 0 (0.00%) |

Agreement was 100/120 (83.33%), with 20 disagreements. Both correct 100, LLM alone correct 0, SVM alone correct 20, both incorrect 0. The frozen two-sided exact McNemar comparison conditions on 20 discordant pairs and doubles the smaller fair-binomial tail, capped at 1. **p = 1.90734863e-06**. The observed SVM minus LLM accuracy gap was 16.67 percentage points. Hybrid uses identical labels, so no second classifier test was run.

Wilson intervals describe individual accuracy under an independent Bernoulli approximation. The paired test assumes exchangeable correctness within discordant pairs under the null and independent pairs. Stratification and related Bitext templates limit the population interpretation. Neither calculation accounts for distribution shift.

### Routing and selective performance

| Method | Escalated | Accepted coverage | Selective accuracy | Agent admissions | Wrong admissions from outside | Wrong workflow within | Missed admissions | Wrong cancel / start-refund combined |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LLM | 32 (26.67%) | 88/120 (73.33%) | 76/88 (86.36%) | 34/120 (28.33%) | 7 | 0 | 5 | 0 |
| SVM | 24 (20.00%) | 96/120 (80.00%) | 96/96 (100.00%) | 32/120 (26.67%) | 0 | 0 | 0 | 0 |
| Hybrid | 44 (36.67%) | 76/120 (63.33%) | 76/76 (100.00%) | 27/120 (22.50%) | 0 | 0 | 5 | 0 |

Classifier coverage counts valid, non-escalated outputs. Selective accuracy uses only those outputs. The four agent intents comprise 32 gold tickets. All other predictions require non-agent handling under the API allowlist. Agent-eligible selective accuracy was 27/34 (79.41%) for SMALL, 32/32 (100.00%) for the SVM and 27/27 (100.00%) for hybrid. No agent ran. An admitted wrong workflow is distinct from a missed admission.

Hybrid requires valid high-confidence agreement with neither side abstaining. It blocked 7 wrong active routes and introduced zero new incorrect cancellation or refund admissions. It corrected zero labels. Agent coverage loss was 5.83 percentage points across all tickets. The five-point review threshold was exceeded. Misses include deliberate abstentions. The post-gate high-confidence error count reflects demotion on disagreement. SVM confidence is a constant high flag.

**Coverage review.** All seven blocked agent admissions were incorrect track_order routes. All 27 correct admissions survived, and both policies missed five of 32 eligible tickets. The admission rate fell from 28.33% to 22.50% of all tickets. Correct-route recall stayed at 27/32 (84.38%). Across the broader classifier, the gate sent 12 additional tickets to review and preserved all 76 correct accepted labels. This trade-off meets the no-new-wrong-route and invalid-output criteria on this sample. It increases the human workload by 10 percentage points. Agent abstention under the API allowlist would apply to 86/120 LLM, 88/120 SVM and 93/120 hybrid results. The weakest LLM category was DELIVERY at 8/16, including delivery_period recall of 1/8. All eight cancel_order examples were correctly labeled by both classifiers.

### Per-intent and category results

| Intent | Support | LLM and hybrid P / R / F1 | SVM P / R / F1 | LLM and hybrid off-diagonal predictions |
| --- | --- | --- | --- | --- |
| cancel_order | 8 | 100.00% / 100.00% / 100.00% | 100.00% / 100.00% / 100.00% | None |
| change_order | 8 | 100.00% / 87.50% / 93.33% | 100.00% / 100.00% / 100.00% | place_order × 1 |
| place_order | 8 | 71.43% / 62.50% / 66.67% | 100.00% / 100.00% / 100.00% | check_refund_policy × 1, OTHER × 2 |
| track_order | 8 | 53.33% / 100.00% / 69.57% | 100.00% / 100.00% / 100.00% | None |
| check_refund_policy | 8 | 88.89% / 100.00% / 94.12% | 100.00% / 100.00% / 100.00% | None |
| get_refund | 8 | 100.00% / 62.50% / 76.92% | 100.00% / 100.00% / 100.00% | OTHER × 3 |
| track_refund | 8 | 100.00% / 75.00% / 85.71% | 100.00% / 100.00% / 100.00% | OTHER × 2 |
| change_shipping_address | 8 | 80.00% / 100.00% / 88.89% | 100.00% / 100.00% / 100.00% | None |
| set_up_shipping_address | 8 | 100.00% / 75.00% / 85.71% | 100.00% / 100.00% / 100.00% | change_shipping_address × 2 |
| delivery_options | 8 | 100.00% / 87.50% / 93.33% | 100.00% / 100.00% / 100.00% | place_order × 1 |
| delivery_period | 8 | 100.00% / 12.50% / 22.22% | 100.00% / 100.00% / 100.00% | track_order × 7 |
| check_cancellation_fee | 8 | 100.00% / 87.50% / 93.33% | 100.00% / 100.00% / 100.00% | OTHER × 1 |
| OTHER | 24 | 75.00% / 100.00% / 85.71% | 100.00% / 100.00% / 100.00% | None |

The off-diagonal counts plus each row's support reconstruct the full LLM and hybrid confusion matrices. The SVM matrix is diagonal. Category accuracy is exact intent correctness grouped by gold category.

| Gold category | LLM and hybrid exact intent | SVM exact intent |
| --- | --- | --- |
| CANCEL | 7/8 (87.50%) | 8/8 (100%) |
| DELIVERY | 8/16 (50.00%) | 16/16 (100%) |
| ORDER | 28/32 (87.50%) | 32/32 (100%) |
| OTHER | 24/24 (100.00%) | 24/24 (100%) |
| REFUND | 19/24 (79.17%) | 24/24 (100%) |
| SHIPPING | 14/16 (87.50%) | 16/16 (100%) |

### Request accounting

| Window | Requests | Input / output | Total tokens | USD | Network p50 / p95 ms | Elapsed p50 / p95 ms | Hits / retries / errors / unknown usage |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Final 34 | 34 | 14,528 / 1,706 | 16,234 | 0.00308392 | 671.513 / 2,059.963 | 9,003.703 / 52,994.329 | 0 / 0 / 0 / 0 |
| All 120 | 120 | 51,368 / 6,158 | 57,526 | 0.01094944 | 605.392 / 1,227.513 | 8,383.267 / 52,899.179 | 0 / 0 / 0 / 0 |

All timings use milliseconds. Network measures SDK attempt start to completion. Elapsed includes pacing, local work and transport. Batch minimum spacing was 7.503 s. Batch elapsed time summed across classifications was 16.14 minutes. SVM p50 / p95 was 0.286 / 0.396 ms from the existing scoring checkpoint. Hybrid reused the paired records with zero additional calls. An illustrative sequential elapsed estimate is 8,383.556 / 52,899.543 ms, adding each stored SVM latency to its LLM elapsed time. This excludes gate overhead and is not a measured live hybrid endpoint.

The LLM averaged 479.38 tokens per ticket. Notebook prices in USD per million input / output tokens were 0.17 / 0.36. SMALL alone and hybrid at one SMALL request per ticket each project to USD 0.091245 per 1,000 and USD 0.456227 per 5,000. The SVM incurs zero provider cost. Local compute, hosting, downstream agent calls and human review are excluded. The 5,000-ticket figure is a cost projection beyond the current plan's request capacity.

### Admission and reconciliation

The initial preflight at 18:17:59 IST had 56 rolling slots and 163,698 tokens free. When the runner admitted this batch at 2026-12-22 18:18:22 IST, additional events had expired, leaving 58 slots and 164,660 tokens. All 34 misses plus two retries fit, with 88,888 first-attempt and 5,262 retry tokens reserved for planning. The earlier provider headers had expired. The protected guard retained 8 RPM, 7.5 s minimum spacing, 7,000 TPM, 90 requests and 180,000 tokens per rolling day with concurrency one. Account limits were 10 RPM, 8,000 TPM, 100 RPD and 200,000 TPD.

At 2026-12-22 18:34:32 IST, local headroom was 56 slots and 163,766 tokens, with 2 minute requests and 5218 minute reservation tokens. The latest provider observation showed 66 remaining requests and 7523 remaining minute tokens. These snapshots expire. The header token counter does not establish daily provider token capacity.

REV-087 through REV-120 were appended once in order. All 120 identifiers, cache keys, parsed labels, confidence, escalation flags, tokens and ledger receipts reconciled. The cache grew from 519 to 553 and ledger from 525 to 559. The original 86 predictions, 519 cache entries and 525 events matched their sealed semantic digests. All five Phase 13 identities and prior evaluation evidence were checked by hash, with no agent evaluation. The frozen 18 foundation files and 63 unchanged files in the historical 66-file seal matched. Only the three authorized append paths changed in that seal. The historical 86-row verification utilities describe a point-in-time snapshot and will no longer pass unchanged against the advanced files. The original seals were preserved.

Final SHA-256 values for the [paired checkpoint](phase11d_paired_checkpoint.json), cache and ledger respectively

- 8cacc73695c24e483d7c1ae7bfb413d43b290e06cff7e97e3ada877457132ac1
- 369fdec5784b7bac67224b6b7463f8d2ffd27ba1df2631afa52ed1273b36a080
- efe025dc8fa8d79e55194ed219b2c5a181275252f2dd674ffd3fc12bc1afaae8

### External validity and decision

The frozen SVM's independent same-corpus score must be read alongside [Phase 12B](phase12b_external_generalization.md), where it scored **46/130 (35.38%)** on independently authored synthetic challenges. Those cases await independent human review. The raw hinge margin is uncalibrated. Shared errors could also pass an agreement gate. No new external LLM or hybrid scores were measured. Retain the official LLM submission and keep the SVM and hybrid experimental pending separately authorized external validation, calibration and review of coverage and operational costs.

---

The batch records below preserve earlier point-in-time findings.

## Batch 2 completed on December 21, 2026

**86/120 checkpointed.** The run processed REV-027 through REV-086 once in the approved order. REV-087 is next. The first 26 prediction records retained digest `abee3f394386b8e8da7d0797e85986635e2488e3142f71556f3311301ad35889`. A post-run check reconciled all 86 records with cached outputs and ledger events. Frozen model, holdout, hybrid policy, prompt and protected evidence hashes passed.

| Execution measure | Batch 2 | Cumulative |
| --- | ---: | ---: |
| SMALL requests | 60 | 86 |
| Input / output tokens | 25,703 / 3,085 | 36,840 / 4,452 |
| Estimated USD | 0.00548011 | 0.00786552 |
| Transport median / p95 ms | 573.76 / 779.94 | 588.42 / 1,066.13 |
| Elapsed median / p95 ms including pacing | 7,870.94 / 52,779.28 | 7,988.00 / 52,869.42 |
| Cache hits / retries / errors | 0 / 0 / 0 | 0 / 0 / 0 |

At 18:05 IST the local minute window was empty. The guard admitted 62 slots and 162,283 reservation tokens including retries against 64 slots and 167,496 tokens. Prior provider headers had expired. Early authorized responses confirmed capacity. The minimum attempt interval was 7.503 seconds. Cache entries rose from 459 to 519 and ledger events from 465 to 525. Cumulative increases were 86 each.

At 18:34 IST the local rolling budget had 4 slots and 138,708 tokens available. The last provider observation showed 40 requests and 7,498 tokens remaining. Two more first attempts could fit locally after minute pacing with both retry slots intact. Execution stopped at the authorized batch boundary. All 34 remaining requests require 36 slots and 94,150 reservation tokens with retries. The earliest projected full admission is **December 22, 2026 at 18:07:17 IST**, rounded up with a safety buffer, assuming no other usage. Recheck capacity before resumption. No interim comparisons were performed.

## Batch 1 completed on December 20, 2026

**26/120 saved, 94 pending.** At 21:19:06 IST the requested 60 first attempts plus two retries exceeded the 28 available local slots. The largest admitted batch covered REV-001 through REV-026. The next pending ticket is REV-027. The runner stopped after the admitted batch at 21:31:15 IST with both remaining slots reserved. No real HTTP 429 occurred.

| SMALL accounting | Before | After |
| --- | ---: | ---: |
| Local slots free out of 90 | 28 | 2 |
| Local tokens free out of 180,000 | 140,358 | 127,854 |
| Provider requests remaining, last observation | 39 | 30 |
| Cache entries | 433 | 459 |
| Ledger events | 439 | 465 |

All 26 attempts succeeded, with zero replays, retries or HTTP errors. The initial 68,065 token reservations settled to 11,137 input and 1,367 output tokens. Estimated cost was $0.00238541 at the notebook prices, equivalent to $0.09175 per 1,000 or $0.45873 per 5,000 at this partial usage profile. Transport p50/p95 was 750.5/1,566.1 ms and elapsed p50/p95 including guard waits was 8,070.5/53,139.2 ms. The batch took about 12 minutes. Minimum dispatch spacing was 7.505 s. The final minute contained two attempts and 5,249 reserved tokens. The last provider response showed 7,481 tokens remaining and a request reset projected for December 21 at 14:19:15 IST. The runner verified every historical cache entry and ledger event prefix and rechecked the protected files after the batch. No other models or hybrid requests ran.

The earliest conservative local projection for one request plus two retry slots is **December 21 at 15:58:26 IST**. For 60 tickets plus two retry slots, the projection is **17:08:33 IST** that day, rounded up using the later of request start and completion plus a one-second buffer. The next 60 require 157,021 first-attempt reservation tokens and 5,262 for retries. Recheck both limits and provider margins before dispatch. These projections assume no intervening usage. If that batch fits, the last 34 must be admitted separately as capacity returns. No comparative scores, significance or architecture selection are reported from this prefix. Phase 12 remains suspended.

## Protocol and evidence

The supplementary comparison uses the sealed 120-ticket Bitext holdout in its original order. The runner verified the frozen model file, its parameter, vocabulary, IDF and label hashes, preprocessing and grouping source, classifier and hybrid policy, and the ordered SVM predictions. The 120 input digests, ticket IDs, gold labels and ordered baseline cache keys matched their independent checkpoint. The original notebook, official benchmark and API checkpoints and historical inference state matched before dispatch. No SVM training or scoring was repeated. The model, API and agent implementations remain outside this experiment.

The baseline uses only the original SMALL model and frozen `v1-zero` system prompt. The quota guard owns every actual SDK attempt and the existing synchronous gateway owns transient retries. The admitted batch must fit with two additional request slots and two maximum token reservations. The runner checks the remaining suffix before each dispatch, preserves first responses by original cache key, and saves ordered checkpoints without customer messages. A real 429 trips the existing circuit breaker.

The comparison requires all 120 baseline responses. The agreement policy retains the original LLM label and escalates on disagreement, invalid output, low confidence or abstention. This can change coverage and routing safety without changing classification accuracy. Use the recorded SVM and LLM predictions to calculate eligibility, wrong admissions, missed admissions, invalids, and correct labels among accepted tickets. Report both classifier coverage and the narrower agent allowlist coverage. Apply Wilson intervals to each classifier and the exact two-sided McNemar test to paired correctness. Separately assess zero new incorrect cancellation or refund admissions, no increase in wrong routes or invalids, and review any eligibility coverage loss above five percentage points. No provider calls are needed for the agreement policy.

## Academic and operational scope

The official 50/60 for each LLM, original WINNER, CHOSEN_MODEL and API evidence remain the academic results. The supplementary same-corpus assessment requires instructor approval for any grading substitution. The portfolio decision is deferred until the pair is complete. The frozen SVM is a low-latency local candidate with uncalibrated argmax and unknown out-of-distribution behavior. The original LLM incurs network cost and quota risk. Agreement retains that expense and may reduce wrong routing at the cost of coverage. SVM-first selective fallback remains a proposal requiring independently validated triggers, abstention and out-of-distribution handling, maintenance of both models, and renewed API safety checks.

[Paired checkpoint](phase11d_paired_checkpoint.json) · [Frozen SVM evidence](phase11d_grouped_independent_checkpoint.json) · [Batch runner](../scripts/run_phase11d_paired.py)
