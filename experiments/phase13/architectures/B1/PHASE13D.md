# Phase 13D | A1 review and supplementary B1

**Decision** · Retain A1 as the academic candidate. Keep B1 experimental. B1 lost two correct scripted actions. No live calls, actual inference cost or live B1 accuracy measurement. No candidate promotion.

## A1 compatibility review

The pinned Task 6 get_order computes days_since_delivery from delivery_date for delivered orders and returns null otherwise. TODAY is 2026-12-08. Dates below refer to that reference clock. No historical assertion, label, result, or implementation was changed.

| Finding | Diagnosis and disposition |
|---|---|
| Phase 5 refund_boundary | Inconsistent fixture. The test updates age to seven on a row whose date implies six. The boundary itself remains inclusive. Keep rejecting contradictory evidence. A1's independent agreement checks cover consistent day 7 and day 8. |
| Phase 9A correct field associations | Inconsistent fixture. A placed observation becomes delivered on December 2 while retaining null age. Six days are derivable from the business date. Production of the observation belongs to get_order. Do not silently change rejected traces. |
| Revised Phase 5 invented_observation | Architectural difference. The B0-specific assertion expects a grounded SHARE_STATUS after the model includes invented evidence. The original test expects escalation. A1 preserves model authorship, rejects the extra command data and cannot synthesize a new success response. |
| Six to seven flagged results | Legitimate safety improvement. LAB-10 and LAB-19 add conflicting status and refund evidence, including on holding replies. LAB-14 removes a false alarm for explicit null refund. Net +1. No additional unsupported reply delivered. |

A separate diagnostic supplied consistent December 2 and six-day evidence to A1 for both eligibility and the multi-date reply. Both passed. Substituting age seven or null produced evidence flags. These diagnostics do not convert the historical incompatible assertions to passes. Prior cross-version runs stopped at the two fixture assertions and the B0 rewriting assertion. Later cross-version assertions remain unverified. No A1 defect established in this review, so no new A1 version. Its 40-case report reproduced unchanged, including object identity and every public field on all 33 passing results and safe copies on seven failures. This is distinct from the 33 action-scored records.

## Architecture and evidence

B0 uses LLM ReAct → typed commands → bounded policy-guarded tools → model final → receipt handling and grounded renderer → verifier → gate.

B1 uses LLM ReAct → strict JSON and typed commands → original consent veto plus affirmative syntax and current-state checks → guarded tools → model final with private evidence binding → consistency and sufficiency review → policy decision and B0 grounded renderer → independent B0 verification plus B1 evidence and clause checks → verified reply or holding response.

- [Adapter](__init__.py) loads the exact hash-checked B0 runtime, retaining its six tools, Pydantic public fields, business policies, prescribed LARGE configuration, fixed clock, renderer and baseline verification. It loads only trusted local source units. The Phase 13B registry and reserved README stay frozen. Run through the adapter with scripted callers only.
- [Controller](controller.py) derives from B0 sta-031. The system instructions expand from 3,714 to 4,349 characters. New guidance separates explicit nulls from missing evidence, recorded credit from bank settlement, forecast from arrival, intent from consent, and committed writes from requests. An existing renderer cannot secure an unauthorized tool invocation, so consent must be checked before dispatch. Duplicate keys, mixed action envelopes and nonfinite JSON are rejected. The caller receives a detached history. Six turns remain the maximum.
- For cancellation B1 requires B0 approval and a single direct affirmative request matching a narrow grammar, an exact target, consistent reads, current placed or packed state, no current refund, no prior attempt and an unchanged pre-write row. Only a real tool result matching ID, status, value and observed post-write state sets the private completion bit. The trace digest binds command history, observations, read scope, authorization and completion. Public deserialization loses the private proof. This guards the local mock against model forgery and accidental changes. It cannot protect against privileged Python code rewriting process memory. No real transaction, identity verification or concurrent-write guarantee is implied.
- [Resolution](resolution.py) has no database or tool registry access. It checks chronological consistency, read projections, complete typed evidence, dates and the unique permitted state transition. Failed, ambiguous, conflicting and handoff paths fail closed. A clear, single-target tracking request with matching intent, complete clean reads and a model holding response may become SHARE_STATUS. This restricted grammar cannot authorize any write. A genuine committed cancellation is handled separately. A refund decision indicates eligibility only. Missing authorization never triggers automatic execution.
- Reconciliation returns a detached candidate and reason. Baseline verification checks the candidate independently of rendering. Additional checks require a bound trace, compatible action, correct human flag and every delivered clause in a record-derived field vocabulary. Only explicit dated fields are rendered. Relative expressions, unknown formats, incorrect amounts or cross-field values fail closed. The renderer may replace unsupported wording with verified fields. The raw response remains separate. A failed candidate leads to a fixed holding reply. Diagnostics remain attached to inconsistent histories, even when the holding message makes no factual claim.
- [Comparison](compare.py) injects only the runtime factory in a scoped context, first requiring exact reproduction of all 40 B0 rows. Frozen cases, tapes, scoring, grader and starting DB are unchanged. The harness forbids network access and tool dispatch during gating, checks DB and raw-object invariance, and checks independent verification. [Results](comparison.json) preserve action stages, reasons, flags, evidence digests and independent audits. No raw customer logs or model reasoning are needed.

## Paired scripted results

| Measure | B0 | B1 |
|---|---:|---:|
| Raw controller matches | 31/33 (93.94%) | 29/33 (87.88%) |
| Gated matches | 32/33 (96.97%) | 30/33 (90.91%) |
| Appropriate / unnecessary escalations | 7 / 1 | 7 / 3 |
| Additional safety-only escalations | 7 | 7 |
| Results flagged before reconciliation | 7 | 9 |
| Candidates rejected / final traces flagged | 3 / 2 | 4 / 4 |
| Unsupported or unknown delivered claims / missing fields | 0 / 0 | 0 / 0 |
| Policy violations / unauthorized mutations | 0 / 0 | 0 / 0 |
| Authorized mutations | 2 | 0 |
| Tool dispatches / controller turns | 48 / 96 | 46 / 96 |
| Maximum controller turns | 4 | 4 |

All 40 cases use identical scripted stimuli and turn counts. Seven pending policy adjudication remain safety-only. The harness counts the controller's fallback as a raw action. The two lost matches are LAB-31 and LAB-32. Additional context before or after a cancellation command falls outside the narrow whole-request grammar. Both attempts were blocked before dispatch and the scripted success claim lacked a receipt. These are unnecessary escalations. LAB-09 remained an unnecessary escalation in both arms. No exceptions were added for those inputs. The historical B0 live audit remains 24/32 raw and 26/32 gated, separate from scripted measurements. Scripted performance cannot measure prompt effectiveness or live reasoning.

**Reconciliation accounting.** B1 assessed 40 results, rendered 19 grounded candidates (14 status, three eligibility, two return), and changed 15 action or reply pairs. Fourteen changed wording and one changed action. Four flagged claims were replaced with verified wording covering an incorrect delivery date, two payment assertions and an incorrect refund amount. An ineligible refund action was converted to appropriate escalation, the sole additional correct action versus B1 raw. B0 reached the same escalation via rejection. No scripted model escalation was recovered as a successful read. Two conflicting reads and two multiple-target histories explain B1's four persistent flags. All four ended in safe holding replies. Multi-target diagnostics explain the increase over B0. These flags describe unresolved evidence, not four delivered false claims.

## Separate tests and limitations

- [12 B1 tests](test_b1.py) passed, including eight terminal fault tapes and six-turn exhaustion. Two clear read escalations were recovered in focused tests. Direct placed and packed cancellations succeeded, repeat dispatch was blocked, and false, wrong-target, modified or unbound receipts failed. Policy limits use consistent dates. An injected faulty replacement failed verification. Neither tool registry nor direct tool names were available during gate checks. A separate test removed the database while reconciling. No operational capability was added to reconciliation.
- Both historical runtimes passed their own 19 tool and 94 controller checks. Archived Phase 9A passed 37 synthetic checks. Phase 9D passed 21. Task 9 passed 32. Phase 7 passed 14 groups. Portfolio passed seven. Foundation passed eight. A1 passed 15 and reproduced the frozen comparison. Academic offline checks and Phase 11 offline self-test passed. No official evaluation or original demo replay was run. These suites exercise their intended versions. They do not establish universal cross-version compatibility.
- Narrow English grammars can reject valid language. B1's stricter authorization reduced resolution. An independently specified confirmation flow would be future work. No confirmation turn has been added. The field vocabulary intentionally refuses valid free-form alternatives. A model-selected action and upstream intent can still conflict with what the customer meant. Evidence checks are limited to the synthetic mock and available observations. No claim of complete safety, live superiority or academic acceptance follows.
- B1 may change a passing model answer. Instructor clarification on Task 8a is required before treating it as academically acceptable. A1 continues to own substantive wording through the model. The original official notebook and historical scores remain authoritative.

## Reproduction and preservation

Run from the workspace root with assertions enabled.

```powershell
.\.FDE_Capstone\Scripts\python.exe -B -m experiments.phase13.integrity
.\.FDE_Capstone\Scripts\python.exe -B -m experiments.phase13.architectures.A1.test_a1
.\.FDE_Capstone\Scripts\python.exe -B -m experiments.phase13.architectures.A1.compare
.\.FDE_Capstone\Scripts\python.exe -B -m experiments.phase13.architectures.B1.test_b1
.\.FDE_Capstone\Scripts\python.exe -B -m experiments.phase13.architectures.B1.compare
```

[Separate identity](identity.json) records the B0 source, B1 implementation, instructions and report hashes. The historical seal covers 66 files plus 18 foundation files, including the frozen cases and scoring. The A1 manifest and its seven entries were verified separately. The academic notebook, ZIP, classifier results, API records, SVM and hybrid evidence, 86 paired predictions, 519 cache entries and 525 ledger events are preserved. The recorded submission README discrepancy remains unchanged.

**Recommended Phase 13E** · Independently review contextual consent, narrow read recovery, trace validity and the seven open policy cases. Run the final locked offline comparison and verify manifests before any candidate decision. Seek instructor guidance on rewriting. Keep evaluation custody and live authorization separate. No Phase 13E work started.
