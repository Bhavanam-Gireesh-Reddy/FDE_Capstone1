# TicketSense Phase 11D.2B offline hybrid investigation

The strongest local experiment was TF-IDF with a NumPy linear SVM. It scored **448/450 (99.56%)** on a new internal same-corpus split and **30/30 on existing DEV**. Both frozen LLMs scored 28/30 on those same DEV tickets. Agreement with the local model removed both wrong agent admissions from each LLM result, while the underlying label accuracy remained 28/30. The 120-ticket frozen holdout was excluded from model fitting and scoring. These results support independent evaluation, with no change to the official 83.33% TEST result.

## Environment and reproducibility

The workspace Python 3.13.7 environment successfully imported NumPy 2.5.5, datasets 5.2.0, and PyArrow 26.0.1. `sklearn`, `scipy`, `joblib`, and `threadpoolctl` all raised `ModuleNotFoundError`. This blocked the scikit-learn implementations. The available NumPy installation supported practical implementations of both objectives, so the experiments ran without installing anything. If scikit-learn replication is approved, the workspace command is `.\.FDE_Capstone\Scripts\python.exe -m pip install scikit-learn`. It was not run.

The runner uses the immutable local Bitext Arrow source. Only the rendered customer instruction is passed to the feature extractor and classifiers. Source labels supply supervised targets and split strata. Source row IDs supply provenance and deterministic ordering. Category, source label, dataset responses, and other source fields do not enter the feature vectors. Case, punctuation, numeric literals, and synthetic order or invoice IDs are normalized from the instruction itself. Word unigrams and bigrams and character trigrams and four-grams use log term frequency, smoothed IDF, and L2 normalization. The 4,096-feature vocabulary and IDF statistics are fitted on training data. Multinomial softmax logistic loss and one-vs-rest linear hinge loss both use L2 regularization and deterministic NumPy minibatch optimization with 100 epochs. Fit time was 1.80 seconds for logistic regression and 1.72 seconds for the SVM, excluding feature extraction. This is an offline baseline using a fixed optimization schedule.

The split seed `ticketsense-phase11d-hybrid-v1` ranks source rows by SHA-256. SAMPLE, DEV, TEST, POOL, AGENT_SET, the previous API happy-path input, and the sealed 120-row holdout contributed only exclusion keys. Reconstructing the holdout for exclusion reproduced its already committed fingerprint. The runner never classified, scored, or displayed any of its rows. TEST text was used solely for the blind exclusion check. Source ID and normalized raw/rendered exact matches were excluded. The runner also blocks exact normalized skeletons and character-trigram Jaccard similarity of at least 0.82 against protected, validation, and previously accepted examples. Skeletons normalize case, punctuation, numeric literals and mock IDs. It rejected 360 near-template candidates and 228 exact or unresolved candidates among the rows considered. This lexical threshold can miss semantically equivalent paraphrases.

| Split | Size | In-scope counts | OTHER counts | Ordered manifest SHA-256 |
| --- | ---: | --- | --- | --- |
| Train | 1,500 | 100 × 12 | 300, 20 from each out-of-scope source intent | `b0ef833dc24ee2b2372ac4b7caa42a7cb734ab5302710d29daa7871d11050903` |
| Internal validation | 450 | 30 × 12 | 90, 6 from each out-of-scope source intent | `8880ee6fd36af2f300346a7da1b259536ee1fb5472cbe945f46a6606021f4fc0` |

A second complete offline run reproduced both fingerprints, all DEV predictions and all non-timing score metrics. The artifact stores aggregates and DEV labels without customer instructions or cache payloads. [Offline experiment runner](../scripts/run_phase11d_hybrid_offline.py) · [Machine-readable results and full confusion matrices](phase11d_hybrid_results.json)

## Internal validation, 450 previously unused tickets

Only the two local models were measured on this split. Cached DEV output has no matching LLM predictions for these tickets.

| Model | Accuracy | Macro F1 | Incorrect agent eligibility | Wrong active routes | Wrong cancellation or new-refund routes | Escalation flags | Local p50 / p95 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| TF-IDF logistic regression | 436/450 (96.89%) | 0.9706 | 2 | 3 | 0 | 99/450 | 0.224 / 0.308 ms |
| TF-IDF linear SVM | 448/450 (99.56%) | 0.9957 | 0 | 0 | 0 | 91/450 | 0.226 / 0.298 ms |

Incorrect eligibility counts both wrong admissions and missed admissions relative to the gold label's agent eligibility. Wrong active routes count all wrong labels that would still admit the ticket to the agent, regardless of the gold label's eligibility. Escalation flags are classifier-level and do not include the existing API's additional escalation of unsupported intents or agent outcomes. Local timings are warm single-ticket feature extraction and prediction with one BLAS thread. Neither model calls a paid inference API. An illustrative $0.10/CPU-hour applied to measured mean request compute gives approximately **$0.0000063 per 1,000** for either local model. The estimate excludes idle capacity, service, storage, monitoring and training costs.

| Gold label | Logistic recall | Linear SVM recall |
| --- | ---: | ---: |
| `cancel_order` | 100% | 100% |
| `change_order` | 96.67% | 100% |
| `place_order` | 96.67% | 100% |
| `track_order` | 96.67% | 100% |
| `check_refund_policy` | 100% | 100% |
| `get_refund` | 86.67% | 100% |
| `track_refund` | 100% | 100% |
| `change_shipping_address` | 100% | 100% |
| `set_up_shipping_address` | 100% | 100% |
| `delivery_options` | 76.67% | 93.33% |
| `delivery_period` | 100% | 100% |
| `check_cancellation_fee` | 100% | 100% |
| `OTHER` | 100% | 100% |

Nonzero off-diagonal confusion counts, written gold → prediction:

- **Logistic regression.** `change_order → place_order` 1, `place_order → OTHER` 1, `track_order → change_order` 1, `get_refund → track_refund` 3, `get_refund → OTHER` 1, `delivery_options → OTHER` 7.
- **Linear SVM.** `delivery_options → delivery_period` 1, `delivery_options → OTHER` 1.

## Paired existing DEV comparison, 30 tickets

Both local classifiers predicted all 30 labels correctly, including the two cases previously missed by both cached prompts. The semantic rule checks explicit evidence of a new or existing refund and a general delivery estimate or a placed order. Conflicting, negative, or missing context in the targeted label families triggers low confidence. It suppressed both wrong active routes on these DEV rows by escalating, and did not change their labels. Model agreement is a separate policy. If the cached LLM and the local classifier disagree or the LLM already abstains, it retains the LLM label and escalates. It cannot elevate an invalid or low-confidence LLM output into an agent invocation.

| DEV method | Accuracy | Macro F1 | Incorrect agent eligibility | Wrong active routes | Agent-eligible | Escalation flags | Added local p95 | Est. provider cost / 1,000 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Frozen `v1-zero` | 28/30 | 0.9179 | 1 | 2 | 9 | 6 | — | $0.090226 |
| Frozen `v4-refined-zero` | 28/30 | 0.9179 | 1 | 2 | 9 | 6 | — | $0.109326 |
| Local TF-IDF logistic | 30/30 | 1.0000 | 0 | 0 | 8 | 6 | 0.279 ms total | $0 |
| Local TF-IDF SVM | 30/30 | 1.0000 | 0 | 0 | 8 | 6 | 0.339 ms total | $0 |
| `v1-zero` + deterministic rules | 28/30 | 0.9179 | 4 | 0 | 4 | 12 | 0.188 ms | $0.090226 |
| `v4-refined-zero` + deterministic rules | 28/30 | 0.9179 | 4 | 0 | 4 | 12 | 0.005 ms | $0.109326 |
| `v1-zero` + LR / SVM agreement | 28/30 | 0.9179 | 1 | 0 | 7 | 8 | 0.279 / 0.339 ms | $0.090226 |
| `v4-refined-zero` + LR / SVM agreement | 28/30 | 0.9179 | 1 | 0 | 7 | 8 | 0.279 / 0.339 ms | $0.109326 |

All DEV variants had zero invalid outputs and zero wrong cancellation or new-refund admissions. The disagreement gate blocked one wrong label that would have entered the agent and one wrong workflow among otherwise eligible tickets. The latter becomes a missed eligible ticket in the binary eligibility count. All cached-label variants retain the same two off-diagonal cells as the original prompts (`get_refund → track_refund` and `delivery_period → track_order`, one each). Their gold-label recalls are 50% for `get_refund` and `delivery_period` and 100% elsewhere. The local DEV confusion matrices are diagonal and recall is 100% for all 13 labels. The paired accuracy difference is two tickets and the two-sided exact McNemar p-value is 0.50. DEV is small and its known failures influenced the design.

Historical network p50/p95 were 649.7/816.3 ms for `v1-zero` and 579.66/1,041.30 ms for `v4-refined-zero`. Their recorded end-to-end p50/p95 were 30,036.25/52,876.9 ms and 7,673.69/53,057.75 ms respectively, including run pacing. The hybrid produced only the local overhead shown above, so the quoted provider costs reflect one upstream LLM call per fresh ticket at the historical DEV token profile. The experiments reused stored predictions directly and incurred **$0 in new provider spend**. [Phase 8 transport reconciliation](phase8_completion.md) · [Phase 11D.2 transport reconciliation](phase11d_classification_optimization.md)

## Historical few-shot fingerprint resolved

The official notebook and the archived Phase 3 and Phase 8 evidence used **15 examples**, with identical ticket ID lists and the same prompt digest `035324a24304a262507e5b9505bfcd647297aaa571f0230a838c3b61acfb7056`. The older lightweight Phase 11D runner selected `ast.Assign` for notebook reconstruction but skipped `ast.AugAssign`. That omitted the `_fewshot_rows += ...` statement appending `POOL-25`, `POOL-26`, and `POOL-27`. Reconstructing only the first 12 examples yielded exactly the previously reported `f73344a90fa9de9b5af570047c01aeec97207d55b5ce5e0c94630018c189a076` digest and zero matching DEV cache keys. Including the omitted statement reproduced the archived 2,504-byte prompt digest and **30/30 matching v2 cache keys**. The two reconstructions share the same DEV data fingerprint. The experiment loader now includes augmented assignments and verifies the archived prompt hash directly. This corrects a reconstruction issue in the supplementary runner. Both official notebooks, prompts and historical results were preserved.

## Recommendation and limits

- Carry forward the linear SVM as the strongest local candidate for a separately approved independent evaluation. Its 99.56% result is from a strongly stratified, same-corpus split. Source templating, synthetic slot rendering, label noise and paraphrases beyond the lexical filter can inflate apparent generalization over genuine support traffic. The local argmax has no calibrated confidence and the offline routing counts assume acceptance of its in-scope argmax.
- Carry forward **`v1-zero` plus SVM agreement** as the lower-cost guarded hybrid if subsequent review prioritizes reducing wrong routing over maximizing automation. Its observed trade-off was two more classifier escalations per 30 DEV tickets, without a label-accuracy gain. The semantic rules retained four of the eight gold-eligible tickets, compared with seven for agreement. Neither policy changed the predicted labels on these rows.
- Keep the official API classifier and business guardrails in place. The experiments did not execute tools, invoke the agent, or test real business mutations. A later operational change needs independent holdout approval, a routing-coverage criterion, and fresh API validation under the revised configuration. The internal split and DEV results carry no official grading credit.

This work changed the offline runner, the supplementary DEV loader, this report and the machine-readable results. A repeat pass verified nine hashes covering both notebooks, official benchmark and API evidence, existing DEV evidence, and the private cache and ledger. Portfolio P1 was left intact. No packages were installed, no live inference or sealed holdout evaluation occurred, and Phase 11D.3 and Phase 12 remain suspended.
