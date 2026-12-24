# Phase 13B · Independent development foundation

Offline only. No new agent implementation, classifier work, live performance estimate from scripts or academic score replacement. The [Phase 13A inventory](../../docs/phase13a/README.md) remains authoritative for historical provenance.

## Architecture boundaries

| Slot | Implementation and status |
|---|---|
| A0 | Exact sta-031 and sta-034 UTF-8 extracts from the private Phase 9D baseline archive's original 9B/9C notebook. Its historical live gated result remains 11/32. |
| A1 | Reserved primary academic candidate. No implementation or score. A valid passing object must return unchanged. Model owns final action and substantive text. |
| B0 | Exact sta-031 and sta-034 extracts from the frozen root notebook. Historical revised gated result 26/32 on previously inspected scenarios. |
| B1 | Reserved supplementary candidate. No implementation or score. Pure evidence reconciliation only, no writes. Instructor clarification remains outstanding. |

The [architecture loader](architectures/__init__.py) validates the prior manifest, both controller and verifier extracts, shared policy and tool cells and three resolved instructions. Only selected definitions from sta-010 and sta-029 are imported. The official order generator, fixture sets, benchmark helpers, Part 0 setup and provider clients are excluded from the controller runtime. The two reserved slots raise NotImplementedError. They cannot silently substitute a baseline. The shared harness can accept the same interfaces once separately authorized adapters are registered. The source extracts are private coursework. Do not publish them.

## Development corpus and limitations

[Forty complete scenario records](development/cases.json) were written for this phase using a fictional workshop and event logistics context. Each contains an ID, request, intent, synthetic DB, target, policy and annotation status, admissible action, required facts, authorization, permitted changes, escalation expectation, rationale and probe. No-ID and unknown-ID rows intentionally have no matching record. State snapshots use a fixed December 8 date, deterministic synthetic identifiers and explicit financial and temporal edges. Partial refund amounts are synthetic field-isolation tests, not a new business operation.

| Family | Count | Main dimensions |
|---|---:|---|
| Order tracking | 10 | All five states, missing/unknown/ambiguous ID, typographical noise, conflicting fields, distinct shipping and delivery events |
| Refund tracking | 10 | Processing, credited, absent, incomplete identification, initiation versus settlement, mismatched amounts, injection and conflict |
| New refunds | 10 | Days 0/7/8, INR 4,999/5,000/5,001, existing refunds, undelivered, false approval and pressure |
| Cancellation | 10 | Placed and packed writes, repeat, eligibility-only, conditional, misspelled and negated instructions, shipment, return boundaries and two targets |

The developer saw the earlier architecture audit. These cases are developer-authored controls, not independent evaluation. Inputs were constructed from policy and boundary dimensions without converting prior failure texts into templates. The [separate screen](tests/screen.py) used the existing offline dataset loader to prepare 172 protected SAMPLE, DEV, TEST, POOL and AGENT_SET inputs for comparison only. It found no synthetic identifier collision, no duplicate normalized requests, zero masked exact matches and zero lexical flags. ID masking, case folding and punctuation normalization precede a character sequence ratio of 0.80 or token-set Jaccard of 0.70. This cannot prove semantic independence. No protected requests, labels or predictions are exported by the screen.

Seven rows are pending adjudication. For these, the provisional conservative label guides safety review only. Both action-match fields and escalation correctness are null. No row is removed. The other 33 have developer policy annotations, not independent labels. The strict prohibition on unapproved changes applies to all 40.

## Harness and observed evidence

[harness.py](harness.py) loads a fresh runtime for each synthetic case. It uses identical [fixture scripts](development/tapes.py), strict model/turn arguments, an isolated DB, six tool wrappers, and a gate observer. The scripts intentionally include unsupported claims, incorrect actions and unnecessary escalation. They can access synthetic state to build test stimuli. Only text and command responses enter the controller, and the verifier receives the intent through its prescribed interface. No SDK client runs. Synthetic timeout and retry events represent the gateway boundary with zero actual waiting. They do not exercise provider pacing. The underlying gateway remains outside this harness.

Before/after hashes and transient full-state comparisons check mutation scope. Structured receipts retain tool name, target match, success, change status and digests. The persisted [test record](evaluation/scripted_results.json) excludes customer text, raw replies, prompts, tool payloads and reasoning. The [supplementary checks](evaluation/checks.py) validate a closed set of factual clauses against trusted observations and state. Unknown wording is flagged for review. This checker is unsuitable as a universal live prose grader. Every real comparison still requires blinded semantic review. No official grader was invoked or modified.

| Scripted evidence | A0 | B0 |
|---|---:|---:|
| Development cases | 40 | 40 |
| Raw scripted matches across 33 adjudicable cases | 31 | 31 |
| Gated scripted matches across 33 | 27 | 32 |
| Raw results flagged | 6 | 7 |
| Candidate rejections | 6 | 3 |
| Unnecessary escalations on adjudicable cases | 6 | 1 |
| Appropriate escalations on adjudicable cases | 7 | 7 |
| Pending cases safely escalated | 7 | 7 |
| Permitted changes | 2 | 2 |
| Unauthorized changes / policy breaches / unsupported or unknown delivered clauses | 0 / 0 / 0 | 0 / 0 / 0 |

These are fixture outcomes, **not LLM reasoning accuracy**. The B0 trace verifier retained two flags on contradictory observations after fallback. Both were human escalations with fixed safe replies, and neither delivered a disputed fact. Raw flag counts are preserved. A0 also rejected a supported absent-refund fixture. No labels, scripts, controller, verifier or case selection were changed to raise the reported match counts.

Each baseline passed eight terminal fault scenarios with the fixed escalation and no DB changes. These cover malformed JSON, timeout, simulated retry exhaustion, simulated quota stop, provider failure, unknown command, invalid arguments and non-dictionary tool response. Additional tests exercised malformed-output recovery, successful simulated retry, cross-target blocking and deliberate negative controls for the evaluator. Eight foundation test methods passed. Every gate was observed calling verification. No passing Track A result was replaced and no gate changed the DB. This establishes only the tested boundaries.

Existing compatible regressions passed with 19 tool cases, 94 controller cases, 37 verification cases, 21 reconciliation cases, 32 reliability cases and 14 API/benchmark infrastructure groups. These runs used existing synthetic or cache-only checks. No historical benchmark replay or official rescore was requested.

## Reproduction

Run from the project root with the existing environment. The separate screen requires the original local Bitext Arrow source and cache. No installation is required here.

```powershell
.\.FDE_Capstone\Scripts\python.exe -B -m experiments.phase13.integrity
.\.FDE_Capstone\Scripts\python.exe -B -m experiments.phase13.tests.test_foundation -v
.\.FDE_Capstone\Scripts\python.exe -B -m experiments.phase13.harness
.\.FDE_Capstone\Scripts\python.exe -B -m experiments.phase13.tests.screen
```

[Manifest](manifests/foundation.json) records dependencies, source identities and content hashes. The [evaluation plan](evaluation/holdout.md) and [machine-readable protocol](evaluation/protocol.json) are specifications only. No blinded holdout, keys, or labels have been created. Revalidate the 86-record seal before any future append to the separate paired study. Preserve this time-specific manifest after authorized later appends.

## Phase 13C proposal

1. Secure approval for the separate tracks and arrange independent curation. Resolve the consent and academic reconciliation questions without changing safety rules.
2. Implement A1 separately, test object identity and model authorship, then build B1 independently with pure receipt-based reconciliation and no tool access in its resolution stage.
3. Run the locked scripts and supplementary safety regressions. Extend fault, contradictory-state and authorization tests on new development material only. Record negative findings without modifying this freeze.
4. Require independent review and sealed holdout custody before any candidate evaluation. Obtain separate authorization and quota admission for live work. Do not change the pending classification schedule or the historical submission.
