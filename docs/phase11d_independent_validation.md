# TicketSense Phase 11D.3 independent classification validation

## Phase 11D.3C paired comparison in progress

Two admitted SMALL batches saved 86 of 120 original v1-zero predictions. REV-087 is next. The SVM results and frozen agreement rule were verified without refitting or rescoring. Paired comparisons await the remaining 34 tickets. [Batch evidence and next admission projections](phase11d_paired_evaluation.md) · [Resumable checkpoint](phase11d_paired_checkpoint.json)

## Phase 11D.3B independent offline result

The frozen grouped linear SVM classified **120/120 correctly (100%)** on its first and only pass over the sealed same-corpus holdout. It passed the minimum (103), engineering (108) and stretch (114) accuracy targets. The two-sided 95% Wilson interval is **96.90%–100%**, a nominal interval treating ticket correctness as independent Bernoulli trials with a common probability. The fixed class quotas and possible dependence among Bitext paraphrases limit that approximation. This sample cannot establish performance on real customer traffic. The paired improvement and routing comparison remain pending.

### Freeze and independent checks

The earlier development run had retained fingerprints without the fitted arrays. The user authorized one deterministic SVM refit subject to exact verification. Before scoring, the runner reproduced the complete family assignments, training and validation partitions, training-only vocabulary and IDF, weight and intercept bytes, and ordered internal prediction digest for the 4,482/4,499 candidate. The prior graph audit reproduced zero cross-partition links and zero protected components assigned. The source data, preprocessing, decision code, optimizer, seed and mapping were pinned. The previously blocked audit and grouped checkpoint both recorded zero holdout predictions. The sealed 120-row fingerprint matched `7c45dd26ff154d3733ea79907191b5d9f7b680da45cded3f522b504aea9750c0`. Both notebooks, official benchmark and API evidence, historic checkpoints, cache and ledger passed hash checks.

The freeze and evaluation ran in separate processes. The scoring process loaded the saved arrays with pickle disabled, checked hashes and queried the classifier with rendered instruction text only. It stored ordered ticket IDs, input digests, predicted and reference labels, timings and eligibility decisions. No parameters were adjusted after scoring. The frozen manifest file SHA-256 is `2169d28dd776d8a7633036ecc2c56dc76b66b6ceacd29445170ad53e4086489d`. [Frozen manifest](phase11d_grouped_svm_manifest.json) · [Fitted model](phase11d_grouped_svm.npz) · [Independent checkpoint](phase11d_grouped_independent_checkpoint.json) · [Runner](../scripts/run_phase11d_grouped_independent.py)

### Measurements

Macro precision, recall and F1 were each **1.0000**. The table gives the complete confusion matrix in sparse form. Every off-diagonal cell was zero. The checkpoint contains the dense 13×13 matrix.

| Gold and predicted diagonal label | Correct / support | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: |
| cancel_order | 8/8 | 1 | 1 | 1 |
| change_order | 8/8 | 1 | 1 | 1 |
| place_order | 8/8 | 1 | 1 | 1 |
| track_order | 8/8 | 1 | 1 | 1 |
| check_refund_policy | 8/8 | 1 | 1 | 1 |
| get_refund | 8/8 | 1 | 1 | 1 |
| track_refund | 8/8 | 1 | 1 | 1 |
| change_shipping_address | 8/8 | 1 | 1 | 1 |
| set_up_shipping_address | 8/8 | 1 | 1 | 1 |
| delivery_options | 8/8 | 1 | 1 | 1 |
| delivery_period | 8/8 | 1 | 1 | 1 |
| check_cancellation_fee | 8/8 | 1 | 1 | 1 |
| OTHER | 24/24 | 1 | 1 | 1 |

The frozen policy treats every argmax as high confidence, an uncalibrated assumption. It flagged 24 OTHER tickets for human handling (20%). The API allowlist would admit 32 tickets and withhold 88. There were zero wrong active routes, missed admissions, incorrect cancellation or refund initiations, and invalid labels (0%). These are projected routing decisions. No tools or agent workflows ran. Cancellation recall was 8/8 here, while the larger grouped internal run missed 10/53. Eight examples provide limited evidence on cancellation safety.

The 4,096-feature model used 229,428 bytes of numerical arrays plus the vocabulary and runtime. The model file is 641,466 bytes. Single-threaded local feature extraction and classification took 35.189 ms total, p50 0.286 ms and p95 0.396 ms. At an illustrative $0.10 per CPU-hour, mean elapsed compute corresponds to about $0.00000815 per 1,000 requests, excluding initialization, service and hosting. Provider cost, requests and tokens were all zero.

### Paired comparison awaiting authorization

The frozen agreement policy retains the original LLM label and escalates disagreement, low confidence, invalid output or abstention from either classifier. Existing agent restrictions still apply. Its hash was verified before the SVM pass. The baseline is SMALL with original `v1-zero`. The checkpoint binds the ordered cache keys for the identical 120 queries. Before dispatch, recheck the manifest, input digests, original system prompt and available quota. Checkpoint each first outcome and reuse stored SVM predictions. Score paired discordances with the prespecified two-sided exact McNemar test. A gain requires more correct tickets than the baseline. Separately check for no increase in wrong admissions, wrong eligible workflows or invalid responses, zero new incorrect cancellation or refund admissions, and review any eligibility coverage loss over five percentage points. The zero SVM error counts meet the absolute safety conditions on this sample. Comparative gains and coverage remain unmeasured.

At 21:14:54 IST on December 20, 2026, SMALL had 28 local rolling slots and 140,358 daily tokens free. The last usable provider observation showed 39 requests remaining. The 10-request provider margin and two retry slots allow up to 26 initial successes before rolloffs, assuming no other usage or retries. LARGE had 62 local slots and 163,830 tokens free and is unnecessary for this comparison. The baseline has 0 cache hits and 120 misses. First-attempt reservations total 313,974 tokens across the run. Keep two retry slots per next uncached row and up to 5,262 additional reservation tokens for retries. The first query needs 2,615 plus 5,230 retry tokens. Actual successful usage settles daily. The historic DEV profile implies roughly 57,184 actual tokens and $0.0108 for 120 calls.

For two 60-row windows, wait for at least 62 available local slots and provider headroom, with fresh admission checks. The first local slot rolls off December 21 at 15:58:23 IST, and the recorded provider reset is 07:48:55 IST that day. Neither guarantees full capacity. Plan the second batch after sufficient rolling expirations, roughly another 24 hours later. Two reservations fit each 7,000-token minute, about 30 minutes of active dispatch per batch with one transport, 7.5-second minimum spacing and a stop on real 429. Agreement reuses the same responses. No v4 run is planned.

The official academic TEST comparison remains 50/60 for each LLM with the original WINNER, CHOSEN_MODEL and API_TESTS evidence preserved. The grouped internal score supported model selection. This supplementary evaluation measures independent rows in the same corpus. A future operational hybrid requires separate comparison, authorization, API regression and guardrail validation. Phase 12 remains suspended.

## Historical Phase 11D.3 audit before remediation

**Stopped at the integrity gate.** A stronger template audit confirmed two effectively identical instructions shared by the SVM's training and internal validation splits. Each pair differed only by a polite closing clause. The candidate was not frozen as an evaluation artifact and none of the 120 protected holdout tickets were scored. The original holdout fingerprint and acceptance criteria are intact. There was no new live inference. [Audit checkpoint](phase11d_independent_checkpoint.json) · [Offline runner](../scripts/run_phase11d_independent.py)

## Model and data integrity

| Audit area | Result |
| --- | --- |
| Objective and optimization | The classifier uses 13 one-vs-rest linear decision functions with L2-regularized hinge loss. Each update masks class margins at or above 1, regularizes weights, and leaves the intercept unregularized. The highest decision score selects the predicted label, with ties resolved by the original label order. |
| Reproducibility | An independently instrumented fit produced bit-identical weights and intercepts. The seed is `14511`, with 100 epochs, batches of 96, `0.00025` L2 coefficient, and learning rate `1 / (1 + epoch / 40)` using zero-based epochs. The split seed is `ticketsense-phase11d-hybrid-v1`. The checkpoint records parameter, vocabulary, label map, decision code, input data, and script fingerprints. |
| Optimization progress | The objective dropped from 13.0000 to 0.4502, 0.2728, 0.2243 and 0.2004 at epochs 25, 50, 75 and 100. Training accuracy reached 1,500/1,500 at epoch 75 and stayed there at epoch 100. The fixed schedule produced stable training decisions while the objective continued descending. Exact convergence to a minimum was not demonstrated. |
| Features and metadata | The only feature input is rendered customer instruction text. Token and character features use normalized text. The training labels supply hinge targets. Category, response text, source label and source row ID do not enter the feature vectors. The auditor independently rebuilt all 4,096 vocabulary entries and IDF weights from training instructions alone and matched them exactly. |
| Split identity | The original 1,500-train and 450-internal-validation manifest digests matched. The training set has 100 tickets per in-scope label and 300 OTHER. Validation has 30 per in-scope label and 90 OTHER. Validation and protected records were not directly passed into feature fitting or optimizer batches. |
| Prior overlap control | The re-audit reproduced the old source ID and normalized/template exclusions. No protected matches met its 0.82 character-trigram Jaccard threshold, including across train and validation. A stricter audit was still necessary because whole-message similarity can fall after a polite clause is added. |
| Stronger template control | Two training–validation pairs reduce to the same instruction after stripping polite boilerplate from clauses of at least six words. No training–holdout matches met that extra signature check, which does not rule out other paraphrases. Among 450 validation rows, 100 had a nearest training neighbor in the 0.70–0.82 band. Of those, 98 shared the label and two crossed labels. This count describes lexical neighborhoods, including lookalike phrasing with different requested actions. |
| Annotation consistency | The two exact normalized-clause pairs kept the same labels. No long-clause duplicate groups had conflicting labels in the audited training and validation sets. Review of both cross-label near neighbors identified real action differences, including creating versus editing a shipping address and cancelling versus locating an order. A quick check of one deterministic example per label found plausible ambiguity on the delivery-options and delivery-period boundaries. Labels were left intact. This was a spot check, not a corpus-wide reannotation. |

The confirmed pairs were training source `3033` vs. validation `3886` (`check_cancellation_fee`) and training `23424` vs. validation `23565` (`set_up_shipping_address`). Each validation example appends “can you help me?” to an instruction already in training. The two overlaps are material to interpretation of a 450-ticket result with only two observed mistakes. The reported **448/450 (99.56%)**, macro F1 **0.99566**, and zero internal agent-eligibility errors reproduced exactly, but the internal split is not clean at the clause-template level. A warm, local rerun measured **0.231 ms median / 0.475 ms p95** for feature extraction and argmax, versus **0.226 / 0.298 ms** in Phase 11D.2B. Timing varies with runtime conditions. Both sets of timings exclude network calls, model training and agent execution.

## Holdout status and prepared comparison

The 120-row manifest still hashes to `7c45dd26ff154d3733ea79907191b5d9f7b680da45cded3f522b504aea9750c0`. It was reconstructed only to check exclusions and verify the hash. There are no holdout predictions, accuracy, confidence intervals, routing or latency results. The intact thresholds are **103/120 minimum**, **108/120 engineering target**, and **114/120 stretch target**. Even a later passing result would measure same-corpus generalization. Real-world claims require separately sourced support tickets or traffic with permission and suitable privacy controls.

The candidate parameter and preprocessing fingerprints identify the audited in-memory model. They are recorded for reproduction and are not a promotion or a verified frozen model package. The prepared `phase11d-v1-zero-svm-agreement-v1` rule has source hash `b70d9dcc7b5e23c41e76b5b8b6abb3ea29b591bfe24107eb4122c608dd6ab0ea`. It preserves the LLM label, requires valid, high-confidence, non-abstaining agreement for an automated route, and escalates disagreement or abstention. Existing business controls still apply. The policy can reuse the baseline predictions and needs **zero additional provider requests**.

The paired baseline, if separately approved after the integrity issue is resolved, requires up to **120 first-attempt SMALL requests** for frozen `v1-zero`, with no LARGE usage. Plan two rolling windows of up to 60 first-attempt requests each, two retry slots and token buffers checked before each uncached dispatch, and unchanged minute pacing and stop-on-real-429 behavior. The original DEV token profile implies about **57,200 total tokens and $0.0108** at the notebook's recorded prices. Actual charges depend on observed usage. Running `v4-refined-zero` would add up to another 120 requests, about **71,000 tokens and $0.0131** on its DEV profile. Both prompts made the same classification and routing errors on DEV, so a separate v4 arm is only warranted if a new comparison question is defined in advance. Until a paired result exists, there is no evidence of an SVM advantage over an LLM on this holdout.

## Academic and operational compatibility

For the academic submission, preserve the Groq-based prompt tasks, frozen WINNER, Task 10 comparison on official TEST, measured `TEST_RESULTS`, `CHOSEN_MODEL`, and genuine API test evidence. A standalone SVM does not satisfy the LLM-based tasks. A hybrid retains an LLM call, but alters the prescribed classifier and routing path, so it cannot substitute for the completed official implementation without instructor approval. Local comparisons can be reported separately with the original official **50/60 (83.33%)** disclosed. [Official reference notebook](../ReferenceNotebookForTicketsense.ipynb) · [Rubric traceability](requirements_traceability.md)

For a future portfolio revision, an offline local classifier can be tested first in shadow mode, with no authority to route mutations. An agreement gate can be compared for its reduction in wrong agent routing, coverage loss, local latency, and provider cost. An operational switch would require independent results, an explicit abstention policy, existing action guardrails, revised API regressions and separate approval. No portfolio or production code was changed.

The next audit would group by both normalized boilerplate-independent clauses and broader paraphrase families before selecting training and validation records, check those families against the unchanged holdout exclusion manifest, and retrain and re-freeze under a new candidate identifier. No retraining, tuning, model promotion, or holdout scoring was done after the collision was confirmed. Hashes matched for both notebooks, official benchmark and API evidence, the prior DEV and hybrid evidence, and the private cache and ledger. Phase 11D.3 is blocked at the integrity gate, and Phase 12 remains suspended.

## Phase 11D.3A grouped-split remediation

The approved remediation rebuilt the supervised development split. It leaves the earlier 448/450 internal result in the historical record as a score on a split with confirmed leakage. No protected evaluation set was scored and no new inference was sent. [Grouped experiment runner](../scripts/run_phase11d_grouped_remediation.py) · [Grouped-split remediation checkpoint](phase11d_grouped_remediation_checkpoint.json)

### Grouping and isolation

The runner builds a connected-component graph over raw and rendered instruction forms. Each eligible source row connects its own two forms. The graph uses only instruction text and opaque record positions. Labels are used after grouping for conflict checks, allocation and supervised training. The audit reconstructs the existing holdout exclusion keys against the original hash. It does not replace the sealed selection, record protected input text or labels in the development checkpoint, or pass protected records to feature fitting or prediction.

1. Normalize Unicode NFKC, case and punctuation. Deduplicate exact normalized raw instructions, preserving any conflicting gold labels for the family audit. For canonical form matching, normalize apostrophes and common negative contractions to explicit negation, unify typed mock order and invoice IDs, and normalize a small set of inflections and equivalent address terms. Keep ordinary numeric quantities. Strip complete courtesy phrases only where an instruction retains its substantive clause. Explicitly handle wrappers such as “could you tell me” and a comma-delimited “help me” before an action. The earlier false splits around invoice `#` identifiers and polite wording prompted these fixes. Both known leakage pairs now occupy a single family each.
2. Join exact canonical forms and boilerplate-independent clauses of at least six words when their semantic anchors match. For remaining variants, use character-trigram set Jaccard **≥0.82** at a minimum of 12 trigrams and word-set Jaccard **≥0.82** at a minimum of five distinct words. The word comparison catches some reorderings and the character comparison catches some spelling and wording changes. Both require matching semantic anchor signatures for negation and condition terms, explicit transaction state, domain, action cues, and remaining quantities. Matching those anchors helps preserve differences such as a pending versus an approved refund or locating versus cancelling an order. The model still trains on the original rendered instruction through its existing TF-IDF feature extractor.
3. Quarantine whole connected components with any protected raw or rendered form. Quarantine any nonprotected family with conflicting mapped labels. Assign the remaining complete families using a salted SHA-256 ordering and an approximately 80/20 within-label allocation. For three-fold cross-validation, group only the training families, allocating larger families first to the least populated fold for that class. The internal validation families stay outside the folds.
4. Check vocabulary order, document frequencies and IDF independently for each fit using only that fit's training texts. Train both estimators on the grouped data with their existing fixed optimizer and report the internal and cross-validation results alongside the distinct preliminary experiment. Benchmark local classification only. No agent action or production routing decision is executed.

The optimized Jaccard join was checked against exhaustive comparisons on synthetic spelling variants. Four equivalence cases and six distinction cases passed, covering both prior collisions, punctuation and mock identifiers, negation, refund state, action, amount and domain. A second full reconstruction audited exact normalized strings, canonical forms, and anchored long-clause signatures across training, internal validation and the protected boundary. It found zero matches for all three comparisons. The two earlier leaking source pairs are now assigned within families `3033` and `22999` respectively. The checkpoint exposes family IDs and source row IDs for eligible development records only.

Residual risk remains. Lexical fingerprints cannot identify all meaning-preserving paraphrases. Anchor matching can undergroup different phrasings of the same state or intent. Transitive connectivity can merge some less similar neighbors, which is conservative for isolation but may change class balance. Ordinary numbers are kept where dropping them would conflate quantities. Without external support tickets, the strongest available claim concerns held-out template families within Bitext, not production traffic.

### Grouped split and integrity results

| Source accounting | Records |
| --- | ---: |
| Local Bitext source | 26,872 |
| Excluded protected source IDs or exact raw matches | 362 |
| Removed duplicate eligible raw instructions | 2,528 |
| Unique candidate records before family quarantine | 23,982 |
| Excluded through protected template families | 1,493 |
| Eligible after all checks | 22,489 |
| Train | 17,990 |
| Internal validation | 4,499 |

The final graph found 16,529 families among candidate records, quarantined 129 protected components, and retained 16,400 families (12,975 train and 3,425 internal validation). No mapped-label conflicts were found within the final detected families. The three largest eligible families were `16896` (122 OTHER), `8942` (81 OTHER) and `5923` (71 refund-policy). The checkpoint records the 15 largest. It also records 5,605 character-trigram links, 5,456 word-set links, and 23 anchored boilerplate-independent clause links. Some pairs satisfy more than one test. The audit rechecked all 11,084 fuzzy and clause links, with zero cross-partition links and zero protected components assigned. No family crossed a CV fold boundary within any fit.

| Label | Train | Internal validation | LR precision / recall | SVM precision / recall |
| --- | ---: | ---: | --- | --- |
| `cancel_order` | 213 | 53 | 100% / 71.70% | 100% / 81.13% |
| `change_order` | 664 | 166 | 92.18% / 99.40% | 93.79% / 100% |
| `place_order` | 776 | 194 | 100% / 96.91% | 100% / 99.48% |
| `track_order` | 491 | 123 | 100% / 96.75% | 100% / 97.56% |
| `check_refund_policy` | 563 | 141 | 99.29% / 98.58% | 100% / 100% |
| `get_refund` | 687 | 172 | 100% / 98.84% | 100% / 100% |
| `track_refund` | 515 | 129 | 100% / 99.22% | 100% / 100% |
| `change_shipping_address` | 734 | 183 | 100% / 98.36% | 100% / 99.45% |
| `set_up_shipping_address` | 741 | 186 | 98.94% / 100% | 99.47% / 100% |
| `delivery_options` | 493 | 123 | 100% / 91.87% | 100% / 98.37% |
| `delivery_period` | 698 | 175 | 99.43% / 100% | 98.87% / 100% |
| `check_cancellation_fee` | 679 | 170 | 100% / 100% | 100% / 100% |
| `OTHER` | 10,736 | 2,684 | 99.04% / 100% | 99.89% / 100% |

### Measured grouped results

| Classifier | Grouped internal accuracy | Macro precision / recall / F1 | Missed agent admissions | Wrong active routes | Invalid | Classifier escalation flags | Local p50 / p95 |
| --- | ---: | --- | ---: | ---: | ---: | ---: | --- |
| TF-IDF logistic regression | 4,455/4,499 (99.02%) | 0.9914 / 0.9628 / 0.9750 | 22 | 0 | 0 | 2,710 (60.24%) | 0.239 / 0.311 ms |
| TF-IDF linear SVM | 4,482/4,499 (99.62%) | 0.9939 / 0.9815 / 0.9868 | 13 | 0 | 0 | 2,687 (59.72%) | 0.242 / 0.458 ms |

The two models made no false admissions, wrong eligible-workflow admissions, or wrong cancellation or new-refund admissions in this grouped internal run. The 22/13 eligibility errors were missed admissions to agent workflows. In particular, the SVM labelled 10 cancellation requests as `change_order`, an intent excluded from the existing agent allowlist. Its other off-diagonal cells were `place_order → OTHER` (1), `track_order → change_order` (1), `track_order → delivery_period` (2), `change_shipping_address → set_up_shipping_address` (1), and `delivery_options → OTHER` (2). The checkpoint preserves the complete confusion matrices and per-label metrics for both models, including every fold. Classifier escalation counts are distinct from predicted human routing under the API allowlist, which would withhold agent invocation for 4,044 LR rows and 4,035 SVM rows. No agent was invoked. At the illustrative $0.10/CPU-hour, observed local compute costs are about $0.0000066 and $0.0000071 per 1,000 predictions respectively, excluding training, hosting and idle or service overhead. Both incurred zero provider cost.

| Grouped CV fold | Validation size | LR correct / macro F1 | SVM correct / macro F1 |
| --- | ---: | --- | --- |
| 1 | 6,001 | 5,931 / 0.9799 | 5,988 / 0.9946 |
| 2 | 5,998 | 5,932 / 0.9780 | 5,982 / 0.9934 |
| 3 | 5,991 | 5,904 / 0.9748 | 5,972 / 0.9906 |

The SVM led all three grouped CV folds and the separate grouped internal split on accuracy and macro F1. A second process rebuilt the same split manifests and independently matched the training vocabulary/IDF, both sets of weights and intercepts, validation prediction fingerprints, and all checked non-timing metrics. The primary run used 100 epochs, batch size 96, NumPy seed 14511 and L2 coefficient 0.00025 for both objectives. Unlike the prior 450-record split, this validation retains the source's approximately 60% OTHER prevalence. The new accuracy figures and the preliminary 448/450 therefore describe different populations. Macro F1 and the per-label results report the minority-class behavior directly.

### Candidate recommendation and release status

The grouped-development integrity gate passed the implemented checks. Propose **`phase11d-grouped-tfidf-svm-v1`** for a separately approved independent holdout evaluation. Its reproducible parameter and prediction fingerprints are in the checkpoint. No evaluation model has been frozen or promoted by this remediation. The weaker cancellation recall and uncalibrated argmax routing are operational risks. Keep the official LLM and guardrails unchanged, and require independent classification and coverage measurements before considering an operational switch. Preserve `v1-zero` as the planned paired LLM baseline. The sealed 120-ticket holdout remains at its original fingerprint with **zero predictions**. Both notebooks, historical benchmark and API evidence, the blocked Stage 11D.3 checkpoint, Portfolio P1, and the private cache and ledger were preserved. No packages were installed. Phase 12 remains suspended pending review.
