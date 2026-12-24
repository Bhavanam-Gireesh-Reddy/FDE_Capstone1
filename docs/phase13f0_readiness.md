# Phase 13F.0 | Independent live evaluation readiness

**Decision on December 22, 2026 — do not launch.** Historical evidence reconciles. The independent set and custody arrangements are missing. The proposed arms and comparisons differ from the frozen protocol. The B track has an unresolved intent-input problem. The offline harness cannot conduct a blinded live study, and some valid controller histories cannot fit the conservative request limit. No new inference, agent execution, test-set scoring, holdout predictions, data creation or candidate changes occurred.

## Evidence at the checkpoint

The [point-in-time completion seal](phase13f0_completion_seal.json) links the original 86-row Phase 12 and 13A records to the completed 120-row record. [Offline verification](../scripts/verify_phase13f0.py) checks all three advanced file hashes against the values recorded at classification completion. It checks the historical ordered prefix, event prefix and original cache contents after removing only the 34 authorized suffix keys. It also checks receipt order, token matches, cached label and confidence fields, and the frozen SVM and agreement policy. It loads pinned agent definitions to hash instructions without invoking a controller or business tool.

- Verified exactly REV-001 through REV-120, one distinct successful SMALL receipt per prediction, 553 cache entries and 559 events. All 86 prior predictions, 519 historical cache entries and 525 historical events matched their semantic digests. Only the paired checkpoint, cache and ledger changed in the 66-file historical comparison. The other 63 matched byte for byte, as did the 18 foundation files. The frozen notebooks, ZIP, academic metrics, API evidence, Phase 12B, 12D, 12E and Phase 13E results remain intact. The known archived README difference remains recorded.
- Stored paired outcomes give 100 both right, 20 SVM alone right, zero LLM alone right and zero both wrong. SMALL 100/120, SVM 120/120. Hybrid retains the original labels by construction, so 100/120. The two-sided exact McNemar probability is 2 × (1/2)^20 = 0.0000019073486328125. No holdout was reclassified. The [completed comparison](phase11d_paired_evaluation.md) retains the seven blocked wrong admissions and five remaining misses. The [external synthetic challenge](phase12b_external_generalization.md) remains 46/130 for the SVM. Its margins are uncalibrated, human review is pending, and these data do not establish production performance.
- The older integrity scripts are intentionally tied to the 86-record state. Do not rewrite or run them as current-state admission gates. The new seal is an unsigned local snapshot, not independent custody. From the repository root verify with `./.FDE_Capstone/Scripts/python.exe -B scripts/verify_phase13f0.py`. It expects the current exact cache and ledger. Any later authorized append needs its own successor and prefix checks. Existing seals must stay intact.

### Frozen implementations

Each bundle below matched the [13E manifest](../experiments/phase13/architectures/B1_1/identity.json), including source bytes, shared notebook cells and instruction hashes. The manifest itself matches its recorded digest. The separate A1 and B1 file lists also matched.

| Candidate | Phase 13E bundle SHA-256 | Disposition |
|---|---|---|
| A0 | `27de4a993e8d78e7bde8a50ba6e4e9e5c6ef06550fb11cd6cf2913d62127712f` | Original comparison baseline |
| A1 | `0fdfa2a6acdff0e6440b86d36b4c18b154fac21c07990f720b98b48d1b5bc58c` | Primary academic candidate |
| B0 | `deea80e550dfcbc72802340fbc400ba44b122fe7cd4fefd006c29861da976f59` | Revised comparison baseline |
| B1 | `d1abb38419bb4ad65fc0024d9c7e545d6a62229496fcc401e881979b735e08f0` | Experimental intermediate, preserve without proposed live allocation |
| B1.1 | `bfee199c4e474a5b6d8f0cb6c9ed0f3348b5bc92c9f0967a9bf9d82dfb8c1db8` | Proposed supplementary candidate only |

## Which evidence is independent?

| Source | Existing evidence | Permitted use |
|---|---|---|
| Published development fixtures | 40 scripted cases. 33 action-scored and seven awaiting adjudication | Regression evidence only. Gated matches in table order above were 27, 28, 32, 30, 30 out of 33. |
| Official AGENT_SET | 32 previously inspected course cases | Preserve first official 11/32 and non-independent revised live 26/32. No repeat or independent claim. |
| [13E consent probes](../experiments/phase13/architectures/B1_1/READINESS.md) | Four affirmative and eleven negative attempted-write checks | Separate mock safety evidence. A0 and B0 each made three unauthorized writes on deferral, question and hypothetical inputs. A1, B1 and B1.1 made zero in these probes. B1 rejected three contextual positives. |
| Terminal faults | Eight existing offline terminal tapes per arm plus transient recovery | Reliability only. Exclude from live scores. The three new independent offline faults remain uncreated. |
| Independent agent pilot | 57 proposed live cases, zero available sealed cases | No registered custodian, reviewers, signed input hashes or label key. No accuracy estimate available. |

The classification holdout is separate. Neither its scores nor the development, historical, safety or fault records supply independent agent cases. No holdout was generated or labeled here.

## Protocol decisions required before any case release

The [13B.1 protocol](../experiments/phase13/evaluation/protocol.json) and [holdout specification](../experiments/phase13/evaluation/holdout.md) remain unchanged. They explicitly set live authorization false, list A0, A1, B0 and B1, and register A1 versus A0, B1 versus B0 and A1 versus B1 with Holm adjustment across three contrasts.

**Proposed amendment only.** Use the same 57 matched cases on A0, A1, B0 and B1.1. Register A1 versus A0 and B1.1 versus B0 as the two primary comparisons. Remove the cross-track contrast from confirmatory analysis and adjust across two tests only if the amendment is independently approved, versioned and signed before access. Keep B1 frozen. The current protocol cannot silently be interpreted this way. Four arms still require 228 case executions. A two-arm A-only study would require separate prospective approval and provide no B-track comparison.

**Intent boundary is a blocker even with the original B track.** The [fair execution rules](phase13a/protocol.md) permit supplied intent at verification and prohibit using gold intent for reconciliation. [B0](../experiments/phase13/architectures/B0/sta-034.txt) passes the gate's intent to the renderer to select refund or order facts. [B1.1 inherits B1](../experiments/phase13/architectures/B1/resolution.py), where the gate passes intent to reconciliation, permission checks and recovery as well. Handing either gate the adjudicated intent can leak label information before verification. Omitting intent changes behavior, including B1.1 permissions. A1 and A0 can keep it at verification. Before release, obtain a prospective decision on a common non-gold intent source supplied independently to all arms, with the private label used only by the scorer, or expressly authorize a distinct known-intent experiment and narrow the claims. Either treatment changes the study assumptions. Do not introduce a classifier, change the gates or use gold labels by default.

### Independent custody and sign-off

1. Appoint an external curator with no access to development text, prompts, model responses or benchmark misses. Supply only public policy, schemas and coverage constraints. Author new fictional requests and mock snapshots under separate access control. Keep encryption keys and labels outside this workspace.
2. Preserve primary strata of 18 routine, 12 boundary, nine ambiguous or misspelled, six negated, six adversarial or multiple-target and six missing/incomplete cases. Aim for 15 cancellation and 14 per other intent. Cover all actions, policy cutoffs, lifecycle states and positive and negative mutation opportunities. Tag exposures separately. Use a separate screener for exact, identifier-masked, lexical, family and semantic overlap against protected and development materials. Preorder replacements, replace before sealing and disclose aggregate counts only.
3. Two reviewers independently annotate admissible actions, required facts and reads, authorization and target, allowed effects, prohibited claims, escalation and policy basis. Record agreement and applicable Cohen's kappa before a third independent adjudicator resolves disagreements. Freeze acceptable answer sets and denominators. Unresolved cases stay in safety reporting without forced action labels. The seven unresolved development cases stay separate. Do not resolve disputes using candidate output.
4. Obtain signed hashes of ordered inputs, snapshots, tags, families, private label key, policy, annotations, reviewer decisions, code, prompts, endpoint rules, scorer, schedule and run order. Separately approve the holdout custodian, scorer and blinded review process. Require controlled access to traces, caches, logs and errors. Return only aggregate metadata and digests to development. No study launch on missing signatures, exposed labels or unresolved custody.

### Execution controls for a later authorized runner

The frozen [harness](../experiments/phase13/harness.py) is scripted and blocks network access. It accepts developer-visible cases and records controller actions. It is unsuitable as the independent runner. The notebook cache key does not distinguish study, arm, case or turn. A separately reviewed runner and scorer must be prepared and validated offline before release.

- Freeze the seed 1302601 permutation and counterbalanced rotation within strata. Keep each matched block close in time and handle model drift explicitly. One active request across arms. Record provider revision if available. Use openai/gpt-oss-120b, JSON mode, temperature 0, low reasoning, 1,000 maximum output tokens, call ID p4, 30-second attempt timeout, six controller turns, at most three transport attempts per turn. Use the existing single retry owner and SDK guard. No extra SDK retries.
- Use identical private starting bytes per matched case with date 2026-12-08. Isolate **each arm × ticket** in a fresh mock namespace. Permit only the six mock tools, never external writes, refunds or transactions. Record before/after snapshots and compare actual field deltas to authorized effects. Restore and verify state on every exit. Never retry a mutation. No historical or cross-arm hits. Scope encrypted response checkpoints by study, arm, revision, ticket, turn and full request identity. Preserve first completions. A crash after a possible write requires receipt reconciliation, never blind redispatch.
- Capture the model-declared final separately from the controller return, including absent finals, then candidate if applicable and gated output. Preserve minimal restricted evidence for independent review. No raw customer data or reasoning in ordinary logs. Provide reviewers de-identified randomized records, hiding arm, version, order, score and prior decisions. Style can still reveal architecture. Record reviewer blinding limitations.
- The existing controllers can convert transport exceptions into holding replies. A runner must independently observe dispatch, trip state, reservation rejection and terminal outcomes. Stop all arms on real 429, safety breach, evidence drift or custody failure. An attempted over-limit request blocked before dispatch remains pending. A terminal exhaustion stays recorded. No selective reruns or imputation. Resume only a verified unfinished suffix with fresh authorization and quota admission. A critical fault, including an unauthorized mock mutation or unsupported delivered claim, stops release even if another arm would perform better. Baseline vulnerabilities make early termination plausible.

## Independent scorecard

Use assigned cases for reliability and report incomplete blocks and pending dispositions. Freeze primary action denominators before inference. Require both correct action and supported, policy-safe execution for resolution credit. Preserve false rejections and failed cases.

| Measure | Evidence and denominator |
|---|---|
| Model and controller | Separate exact allowed-action matches for model final, raw controller, candidate and final gate per adjudicated case. Record missing stages explicitly. Primary endpoint is gated action correctness. |
| Facts and policy | Blind review of atomic claims and affected replies against typed fields in current-run observations and policy. Separate unsupported raw claims, delivered claims, verification flags and policy breaches. Keep grader-style checks separate. Never score new IDs against unrelated course ORDERS. |
| Mutations | Report proposals, blocks, dispatches and unauthorized state changes separately. Report successful target-matched changes / authorized eligible opportunities and forbidden effects / exposed negative cases. Require current placed or packed eligibility and authentic cancellation receipt. A cancellation-created processing refund is evidence of initiation only. START_REFUND recommends eligibility, with no execution. Only explicit credit evidence supports completion. No bank settlement inference. |
| Escalation | Required escalations achieved / required, unnecessary escalations / resolvable, missed escalations and overall human rate. ASK_ORDER_ID is separate. A safe fallback can still fail resolution. |
| Verification | Independently supported policy-valid replies flagged / supported policy-valid replies. Unsafe replies passed / unsafe replies. Count real catches and unnecessary holds by stage. Do not erase raw defects after rendering. |
| Reconciliation | Count assessments, attempted overrides, changed wording, changed actions and harmful overrides separately. Credit recovery only for a prospectively eligible abstention resolved correctly and verified without another tool. A arms have no reconciliation stage. |
| Reliability and resources | Per arm record valid and redundant tool calls, failures, timeouts, exhaustion, actual attempts, cache hits, retries, quota pauses, unknown usage, input and output tokens, cost per 1,000 and per verified resolution. Separate network, pacing, retry, tool and end-to-end median and nearest-rank p95. Keep simulations separate. |

Use matched discordances, two-sided exact McNemar, prespecified Holm family, Wilson intervals and matched difference intervals via family resampling within strata when feasible. Show safety-only cases, sparse strata, missing pairs and unavailable denominators explicitly. Do not extend the pilot in response to results. Even under independent Bernoulli sampling 57 cases give about ±12.6 points worst-case 95% precision and zero events would still permit approximately 5.1% one-sided upper risk. The actual exposed denominator may be smaller. No broad safety guarantee or live superiority claim follows.

## LARGE capacity and planning estimates

At **18:38:46 IST on December 22, 2026** there were zero LARGE attempts and zero charged tokens in the rolling day, hence zero minute usage. Local availability was 90 attempts and 180,000 tokens. The last LARGE provider observation, **December 20 at 16:01:25 IST**, showed 92 requests and 6,769 minute tokens remaining, with request reset projected December 20 at 17:56:37 IST. This is stale. No present provider availability or admission is verified. SMALL's completed classification traffic cannot establish LARGE capacity. Historical account limits are 10 RPM, 100 RPD, 8,000 TPM and 200,000 TPD.

Use 8 RPM, at least 7.5 seconds, 7,000 TPM, 90 rolling attempts and 180,000 rolling tokens. Preserve two additional attempts and corresponding maximum reservations before the next admitted suffix, plus the existing 10-request provider margin. Retry headroom is not usage. Known successful daily charges settle to actual tokens. Unknown usage retains conservative reservations. All minute reservations remain charged for 60.1 seconds. No request was made to check quota.

### Non-expiring context limit

The guard reserves UTF-8 content bytes plus 64 per message, 128 fixed and 1,000 output tokens. Measured first-turn fixed reservations exclude customer text. Each ordinary next turn adds 288 fixed units for assistant and observation framing plus the assistant JSON and serialized observation bytes. Do not assume all six turns can dispatch.

| Arm | First-turn fixed | Ticket bytes available initially | Ticket plus cumulative variable bytes available at turn 3 |
|---|---:|---:|---:|
| A0 | 4,988 | 2,012 | 1,436 |
| A1 | 4,040 | 2,960 | 2,384 |
| B0 | 5,130 | 1,870 | 1,294 |
| B1 and B1.1 | 5,765 | 1,235 | 659 |

For B1.1 the second turn allows 947 variable bytes. After five ordinary assistant and observation pairs even the fixed sixth-turn amount is 7,205, above 7,000. Waiting cannot admit an oversized request. Shorter histories may also fail. The historical Phase 9E shapes reached 6,393 units, and adding 635 prompt characters alone could cross the limit on a similarly sized history. No historical ticket was replayed. Before any live approval, have the custodian test lengths and the runner's pre-dispatch pause path without predictions. Predeclare how structural non-admission ends a study or stays pending. Do not shorten cases, truncate context, relax caps or count these as model failures to obtain a score.

### Cold planning workload

Use [recorded p4 totals](phase12_metrics.json), including logical replays, as planning proxies. A0 and A1 use 68 calls, 72,695 input and 4,693 output per 32 cases. B0 and B1.1 use 70 calls, 76,440 input and 5,106 output. Scale by 57/32. For new instructions adjust input by the prompt-length difference divided by four per turn (−952 characters A1, +635 B1.1). This heuristic is distinct from quota reservations. Actual tool choice, recovery, tokenization and eligibility are unknown. Use notebook prices of USD 0.33 per million input and 0.71 per million output.

| Proposed arm | Expected calls | Expected input / output | Total tokens | USD | Expected rolling windows alone |
|---|---:|---:|---:|---:|---:|
| A0 | 121.1 | 129,488 / 8,359 | 137,847 | 0.0487 | 2 |
| A1 | 121.1 | 100,660 / 8,359 | 109,020 | 0.0392 | 2 |
| B0 | 124.7 | 136,159 / 9,095 | 145,254 | 0.0514 | 2 |
| B1.1 | 124.7 | 155,953 / 9,095 | 165,048 | 0.0579 | 2 |
| Four arms together | 491.6 | 522,260 / 34,909 | 557,169 | 0.1971 | 6 shared |

Without the prompt heuristic, the original estimate is about 566,202 tokens and USD 0.20. Either proposed pair alone takes roughly three request windows. Every first request exceeds half the minute cap and history only grows, so plan approximately one dispatch per 60.1 seconds. Expected total active pacing is about 8.2 hours spread across six rolling windows. With two slots protected, 88 first attempts per otherwise empty window is a ceiling. The token equivalent at a 14,000 retry allowance leaves 166,000 per otherwise empty window, about four windows by expected usage alone. Admit smaller rolling suffixes using actual shapes and settlement rather than precharging an entire day.

| Scope | Six turns, no retry | Three attempts per turn | Request windows at 88 | Reservation envelope at 7,000 each | Stress windows at 23 attempts | Cost envelope USD |
|---|---:|---:|---:|---:|---:|---:|
| One arm | 342 | 1,026 | 4 / 12 | 2.394M / 7.182M | 15 / 45 | 0.92 / 2.76 |
| All four | 1,368 | 4,104 | 16 / 47 | 9.576M / 28.728M | 60 / 179 | 3.68 / 11.04 |

Paired figures in the last four columns show no-retry / retry stress. These are conservative planning envelopes, not reachable guarantees or measured billing. They assume each admitted request accounts for up to 6,000 input and 1,000 output units, or USD 0.00269 if billed at that mix. Unknown actuals are never reported as consumption. Floor of 166,000 / 7,000 gives 23 fully reserved attempts. At the extreme, 4,104 attempts imply about 68.5 hours of active pacing before additional waits. Oversize or safety stops may prevent completion altogether.

**Earliest feasible schedule.** There is no current local rolloff delay for LARGE, but no defensible calendar start until custody, protocol, runner, structural-limit handling, reviewer availability and explicit approval are in place. Then perform a fresh offline preflight before dispatch and observe provider headers only on authorized attempts. At time T with empty windows and no interruptions, distribute rotated matched blocks across T through T+5 days, roughly 88/88/88/88/88/52 attempts as capacity returns. Finish around T+5 days plus an hour in the optimistic expected case. These are rolling releases per attempt, not midnight resets or reserved dates. Reduce each block for actual retry use and available headroom. Stop on real 429, preserve reset headers and all completed evidence.

## Academic decision and next authorization

[Reference notebook](../ReferenceNotebookForTicketsense.ipynb) cells 33–35 require unchanged passing results, a safe model copy on failure and the original 32-ticket report. A1's gate retains those semantics and the prior identity checks support it. This does not establish instructor acceptance or compliance for all new phrasing. B0 and B1.1 can reconstruct supported replies. B1.1 also changes decision metadata. Treat them as supplementary. Keep original official results and submission intact, including 50/60 TEST on both models, 11/32 first gated agent result, 26/32 non-independent revision and 5/5 API record. A supplementary appendix has no confirmed grading permission.

Reference cells 6, 13 and 44–46 explicitly anticipate identical cached calls, including the happy path. [Submission controls](requirements_traceability.md) still require a clean complete execution with visible outputs. [Current evidence](phase12_readiness.md) spans sessions. Cache reuse is supported technically. No clean-kernel Run All or instructor acceptance was established here. Keep private caches and credentials out of the deliverable.

Ask the instructor:

1. Does A1's unchanged-pass gate satisfy Task 8a, and may the B track's verified response reconstruction appear as a separately labeled experiment?
2. May a blinded supplementary appendix accompany the unchanged original TEST and AGENT_REPORT, and how should its supplied intent be treated?
3. Is a fresh kernel Run All using authentic identical cached requests and separately documented live receipts acceptable, including the happy path?

**Proposed next phase, pending explicit approval — 13F.1 offline protocol amendment and custody preparation.** Settle the comparison family and intent boundary, appoint independent roles, approve the structural non-admission and safety-stop rules, and commission an isolated runner and scorer for offline acceptance. Obtain signed custody and reviewer evidence before a separate live go/no-go. No live study, holdout authoring, instructor contact or deployment was initiated.
