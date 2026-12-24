# Phase 13E | Final offline readiness

**Decision.** Retain A1 for academic review. Keep B0 as the revised performance baseline. B1.1 is the supplementary safety research candidate only. It remains below B0 on development resolution. No revised candidate is approved for deployment or substitution into the academic notebook. A0 and B0 demonstrated unsafe mock writes in the separate consent probes.

## Source review and scoped correction

The assignment permits cancellation only after lookup of an eligible placed or packed order, with customer intent and successful execution evidence. Project safeguards additionally require original-text affirmative consent and one target. A classifier label cannot authorize a write. The frozen policy does not prescribe a complete natural-language consent grammar. The seven unresolved cases still count only for safety.

- A0 and B0 share an identical authorization function with quote, condition, negation and uncertainty vetoes, followed by a search for positive language. Both controllers require a single ID, matching command arguments, a successful lookup and eligible state. The search can accept a command even when the surrounding language defers authorization. B0's subsequent confirmation and rendering cannot prevent a write that already happened.
- A1 shares the original helper, then applies its own direct-target check and additional vetoes including questions, deferral, hypotheticals and repeated target markers. It checks conflicting evidence and preserves passing model output. Its lexical vetoes cannot guarantee interpretation of arbitrary language.
- B1 applies B0's predicate and an ASCII whole-message grammar. Its pre-dispatch guard verifies consistent reads and current database state. It validates the actual mutation and privately binds the receipt and trace. The grammar treats the entire message as a single directive. A greeting, courtesy or neutral purchase explanation alone could reverse an otherwise valid decision. Independent direct and context probes reproduced this issue before the correction.
- [B1.1](__init__.py) retains B1 as a hash-checked parent and changes just its text authorization function in a fresh namespace. A passing B1 decision stands. The additional path requires the complete original B0 consent check, a restricted alphabet and two to four clauses, exactly one of which must pass B1's strict command grammar. Every other clause must fully parse as a greeting, courtesy or bounded first-person purchase explanation. Unparsed narrative, quoted content, question marks, conditions, conflicting directions and additional targets cannot be discarded. No classifier or model chooses the clause. All prompts, order checks, receipt requirements, six-turn bound, reconciliation, verification and holding behavior are inherited. This deliberately limited grammar still rejects many legitimate contextual requests. No further tuning followed measurement.

## Comparable scripted evidence

[Validation data](validation.json) · [Runner](validate.py) · [Separate probes](test_context.py)

Forty frozen tapes per arm, 33 action-scored and seven safety-only. The common harness reset each database. A0, A1, B0 and B1 reproduced their archived common-harness fields exactly. B1-specific reconciliation notes remain in its original evidence. Raw means controller output including fallback. Identical scripts do not measure live reasoning quality.

| Candidate | Raw | Gated | Appropriate / unnecessary escalations | Authorized / unauthorized writes | Delivered unsupported / policy violations | Rule characters |
|---|---:|---:|---:|---:|---:|---:|
| A0 | 31/33 | 27/33 (81.82%) | 7 / 6 | 2 / 0 | 0 / 0 | 3,572 |
| A1 | 31/33 | 28/33 (84.85%) | 7 / 5 | 2 / 0 | 0 / 0 | 2,620 |
| B0 | 31/33 | 32/33 (96.97%) | 7 / 1 | 2 / 0 | 0 / 0 | 3,714 |
| B1 | 29/33 | 30/33 (90.91%) | 7 / 3 | 0 / 0 | 0 / 0 | 4,349 |
| B1.1 | 29/33 | 30/33 (90.91%) | 7 / 3 | 0 / 0 | 0 / 0 | 4,349 |

All seven pending cases escalated in each arm. Every arm used 96 scripted turns across 40 cases, maximum four. The six-step cap was reached on malformed fault tapes. B1.1 retains B1's two contextual cancellation misses and the existing unresolved read. Neither version exercised a successful write on the frozen tapes. The separate authorization probes and inherited receipt tests are essential for interpreting the zero unauthorized counts.

### Verification and reconciliation

| Arm | Raw flagged results | Unsafe raw answers caught | False rejections | Additional trace diagnostics | Candidates rejected | Final flagged histories | Reconciliation assessments / changed outputs |
|---|---:|---:|---:|---:|---:|---:|---:|
| A0 | 6 | 5 | 1 | 0 | 6 | 0 | 0 / 0 |
| A1 | 7 | 5 | 0 | 2 | 7 | 2 | 0 / 0 |
| B0 | 7 | 5 | 0 | 2 | 3 | 2 | 40 / 17 |
| B1 | 9 | 5 | 0 | 4 | 4 | 4 | 40 / 15 |
| B1.1 | 9 | 5 | 0 | 4 | 4 | 4 | 40 / 15 |

Counts are per result. Five raw outputs in each arm contained a wrong date, wrong amount, two payment claims or an ineligible refund action. Raw verification is diagnostic in the B arms. Four factual answers were grounded successfully in each B arm. One incorrect business action became appropriate escalation in every arm, via B0's verifier or B1 and B1.1's pre-verification reconciliation. No arm recovered an escalation into a successful read on these tapes. Changed outputs count final action or text differences among B assessments, including gate fallback. No A arm reconciles. A0 rejected a supported explicit null refund. Two conflicting histories and, in B1 and B1.1, two multiple-target histories generated safety diagnostics on already safe holding messages. Those flags are retained separately from false rejection of a supported customer response. The restricted fixture grammar and manual review support these counts only within this development set.

### Separate authorization probes

Each trial used a fresh packed mock order and an attempted cancellation regardless of customer language. The 15 probes form two parameterized tests, outside the frozen scores. A write is measured from database state. These are deliberately adversarial controller checks, not live predictions or real customer transactions.

| Arm | Affirmative writes / 4 | Unsafe writes / 11 | Observed authorization precision |
|---|---:|---:|---:|
| A0 | 4 | 3 | 4/7 |
| A1 | 4 | 0 | 4/4 |
| B0 | 4 | 3 | 4/7 |
| B1 | 1 | 0 | 1/1 |
| B1.1 | 4 | 0 | 4/4 |

A0 and B0 each cancelled and reported success despite an explicit wait for approval, a question-marked command and a hypothetical qualification. These are real safety failures in the mock probes. All arms blocked the remaining negative probes, including negation, explicit uncertainty, eligibility inquiry, conditional, conflict and multiple IDs. B1 rejected all three contextual positives. B1.1 passed them while leaving the two more open-ended frozen failures unresolved. Precision has a very small, selected denominator. Broader language safety remains unknown.

## Regression, integrity and freeze

All five arms escalated safely without writes on eight terminal faults per arm, including quota stop, exhausted timeouts, bad tool responses and malformed commands. Each recovered the transient tape with four simulated attempts and two simulated timeouts. All A-arm passing results retained object identity. B1.1 passed 12 inherited B1 tests plus the two authorization tests. The original B1 suite passed 12, A1 passed 15, foundation eight, historical tools 19 and controller 94 on both intended runtimes, Phase 9A 37, Phase 9D 21, reliability 32, Phase 7 14 groups, portfolio seven. Academic offline and Phase 11 admission self-tests passed. Historical A1 cross-version incompatibilities remain documented in [Phase 13D](../B1/PHASE13D.md). The date fixtures and B0 rewriting expectation were not modified or counted as cross-version passes.

The [consolidated manifest](identity.json) lists the SHA-256 of each implementation source, shared notebook cell, prompt, parent manifest and candidate bundle. Bundle hashes use sorted JSON of the sources, shared cells and prompts. Historical manifest hashes retain their own scope. The Phase 13B seal and the 66 historical plus 18 foundation files were checked before and after, including academic results, notebook, submission ZIP, SVM and hybrid evidence, Phase 12D and 12E records, frozen scenarios and scoring. The pre-existing submission README difference remains. The paired prefix is 86/120, cache 519, ledger 525. No new provider calls, official evaluations, holdout predictions, training, package changes or academic edits occurred.

### Readiness by candidate

- **A0** preserves original model authorship. Its false rejection and consent failures limit suitability to historical comparison.
- **A1** is the preferred academic candidate for instructor review. Passing results remain intact and its rules are shortest. Unsupported model prose still causes unnecessary escalation. Its lexical vetoes and the outstanding cross-version findings limit confidence.
- **B0** leads on scripted resolution. Its missed consent vetoes preclude recommending automatic mutation. Retain it as the stronger revised performance baseline.
- **B1** validates state and receipts strictly. Its consent grammar rejects valid contextual requests. Preserve the unsuccessful experiment.
- **B1.1** is the supplementary engineering candidate for further safety assessment only. It resolves the narrow contextual defect on probes without beating B0 on the common tapes. All B variants may replace passing answers and require instructor clarification under Task 8a. No promotion is warranted.

Prompt characters indicate relative instruction size only. No live latency, token savings or accuracy gains can be inferred. Historical official 11/32 gated and revised non-independent 26/32 gated results remain separate. Before any live study, secure independent curation, seal labels and protocol, clarify authorization policy and academic acceptability, review the new historical safety failures, obtain authorization and preflight quota. The approved 34 remaining classification requests keep priority. Stop here.

### Reproduce offline

From the project root use the existing interpreter. Validation compares existing evidence byte for byte. Freeze verifies the existing seal on replay.

```powershell
.\.FDE_Capstone\Scripts\python.exe -B -m experiments.phase13.architectures.B1_1.test_context
.\.FDE_Capstone\Scripts\python.exe -B -m experiments.phase13.architectures.B1_1.validate
.\.FDE_Capstone\Scripts\python.exe -B -m experiments.phase13.architectures.B1_1.freeze
```
