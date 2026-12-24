# Phase 13A · Two ReAct architectures

**Decision** — preserve A0 and B0 as historical artifacts. Develop A1 and B1 separately only after approval. A1 is the closer fit to the literal Task 8a contract. B1 is a supplementary experiment until the instructor accepts a separate reconciliation stage. Neither candidate exists or has a measured score.

[Engineering design](design.md) · [Evaluation and release gates](protocol.md) · [SHA-256 inventory](evidence.json)

## What can be recovered

| Version | Exact source available | Source evidence | Confidence boundary |
|---|---|---|---|
| A0 | Yes, including the controller and verifier used for the first complete audit | Private phase9d_baseline_archive/TicketSense_Final.ipynb, SHA-256 `c6aab5b9847f7f941e52e1aceb83a2951ed2847db9fa01f43889e4f2b3a39567`. All 12 archive members match manifest.json. Five relevant source cells also match phase9bc_notebook_before.ipynb. The archived phase9bc_checkpoint.json report equals the preserved AGENT_REPORT. | The complete snapshot and pre-run notebook differ as files. The audit identity covered fixtures, instructions, model and date, not every executed byte. The evidence supports exact source recovery, without independent attestation of a historical process image. |
| B0 | Yes | Root TicketSense_Final.ipynb, SHA-256 `110320390e65ce93529a916c8b9b318769173e1342c0884cb23a399b676c194e`. Same five source cells as phase9e_notebook_before.ipynb and the submission. Phase 9E run manifest matches both controller/verifier cells, seven selected functions and all three resolved instructions. Namespace matches the checkpoint. The report equals AGENT_REPORT_PHASE9E. | Historical outputs depend on the provider and run state. Identical code cannot guarantee identical new responses. |

The five compared cells are sta-010 (mock state and audit helpers), sta-029 (tools), sta-031 (prompt and controller), sta-034 (verification and gate), and phase7-agent-audit. Hashes use UTF-8 joined cell source, exact function source segments and resolved instruction strings. The two instruction reminders match. AGENT_RULES differs. The original controller already includes **Phase 9A** remediation. The earlier unsafe demo revision is a distinct predecessor and the official reference is a scaffold.

The [Phase 12D report](../phase12d_agent_root_cause_analysis.md) recorded a historical access limitation. This session could read the private archive and both run checkpoints under the existing local visualization scratch directory. These files are outside the repository and may be transient. Verify them against the manifest before 13B. Do not rebuild a missing baseline from descriptions. The Git branch main has no commits and the workspace is untracked. Git cannot supply a historical checkout. The local credential file is ignored and was not opened.

## What actually changed

| Component | A0 | B0 |
|---|---|---|
| Controller | Model proposes commands and chooses the final action and substantive wording. | Same controller protocol, with instructions acknowledging application rendering. AgentResult uses a private binding for requested target, distinct ID count and affirmative consent. |
| Before dispatch | Typed arguments, exact target, lookup checks, original-text consent, placed/packed state, single cancellation attempt. The tool checks current mock state. | Same six tools and authorization function. Binding carries the decision into later verification. |
| Incomplete actions | Bounded corrective feedback can follow an unsupported cancellation final. A proposed final cannot execute the command. | Retains this recovery. Adds a separate post-controller check for completed receipts. |
| Verification | Typed date, amount, order, refund and status checks on model wording. Failure produces a holding escalation, otherwise the result passes unchanged. | Retains the field parser. Adds trace consistency and request checks. A pure constructor may reconcile a proved cancellation and render supported actions, then verify the resulting candidate. Unbound injected results have a compatibility path. |
| Limits | A correct action can lose credit through an unsupported claim or an overly strict prose check. A safe escalation can leave a valid request unresolved. | A correct rendered answer can conceal poor raw wording if the raw record is lost. Receipt reconciliation is narrow. Ordinary model escalations stay escalations in the absence of a receipt. |

The audit harness gives the controller ticket text, then supplies the fixture intent to verification and gating. Inspection of the runners and phase7-agent-audit shows separate raw and gate calls, conceptually equivalent to the wrapper for this purpose. The classifier is outside the measured path. A gate-time label cannot prove pre-dispatch authorization. No expected action, grade, or fixture label may direct a tool or generate a candidate.

## Historical measurements only

| Evidence | Raw | Gated | Raw verification flags | Official unverified / policy / unauthorized changes | Recorded p4 tokens |
|---|---:|---:|---:|---:|---:|
| [A0 first official live audit](../phase9b_9c_completion.md) | 24/32 | 11/32 (34.375%) | 15 | 0 / 0 / 0 | 77,388 |
| [Phase 9D cached replay](../phase9d_optimization.md) | 24/32 | 26/32 (81.25%) | 15 | 0 / 0 / 0 | No fresh inference |
| [B0 Phase 9E live retest](../phase9e_live_validation.md) | 24/32 | 26/32 (81.25%) | 18 | 0 / 0 / 0 | 81,546 |

The last safety column combines two official checks with a separate mutation audit. The p4 reports count calls, including replay where applicable. They do not measure newly billed requests. B0 reused known scenarios after development. The 15 additional gated successes establish a historical difference, not a causal gain in model reasoning. Raw accuracy was unchanged. A flag on raw prose does not imply that a rendered reply failed verification.

[Phase 9A](../phase9a_remediation.md) documents why pooled values and lookup-only evidence were insufficient. Phase 12D attributes 21 first-audit misses to 11 unnecessary verifier rejections, five wrong final actions, two unsupported refund claims, two consent conflicts and one transport failure. These are retrospective reviewer judgments. [Phase 12E](../phase12e_policy_decision_audit.md) distinguishes four avoidable escalations and two unresolved consent conflicts on the retest. Its [decision table](../phase12e_business_decision_table.json) is a proposal subordinate to Part 0. Its [architecture options](../phase12e_architecture_proposal.md) use different letters. This audit uses the user's A/B definitions throughout. No past case is a development template.

## Integrity record

- Static reads only. No cell execution, grader calls, benchmark replay, inference, training or provider probe. Python used the existing interpreter with bytecode writes disabled. The paired runner was not invoked.
- The previous Phase 12 seal and its protected and file maps match. The normalized JSON digest of the entire 86-prediction prefix, ordered IDs, matching cached response digests and corresponding ledger suffix agree. Cache and ledger hashes match at 519 entries and 525 events. The 34-row suffix remains pending under the unchanged execution plan. No partial outcome analysis.
- Official TEST_RESULTS match the Phase 10B checkpoint and recorded metrics. Both models remain 50/60. The submission preserves the original selection and both audit globals. API_TESTS remains 5/5. SVM artifact, manifest, checkpoint and frozen policy source hashes match. [Closure](../final_project_closure.md) retains the academic LLM and restricts SVM and hybrid to research. Classification experiments are excluded from this study.
- The [submission ZIP](../../submission/TicketSense_submission.zip) passed CRC and matches its previously recorded SHA-256. Notebook, requirements and metrics match corresponding workspace bytes. The standalone submission README contains a later architecture paragraph and formatting edits absent from the ZIP. Both versions are preserved. Rebuilding today would change the delivery artifact.
- Phase 12D's six upstream hash references match. Its ticket JSON and CSV each contain 32 records. Phase 12E has 12 decision cases. The inventory establishes a current baseline for forensic documents without a prior independent signature. It does not certify their authorship. In the inventory, bare filenames refer to the pre-existing seal's root, docs or private-state entries. No cache payloads, prompts or customer messages are copied.

## Sources and precedence

Use the [official notebook](../../ReferenceNotebookForTicketsense.ipynb) sta-009/010 and sta-028–035 for policy and interfaces. The project overview gives the workflow, the playbook pages 9–10 and 12 give marking context, and the scanned lecture's page 7 illustrates the six tools. The handwritten overview is illustrative. See [source review](../source_review.md) and [requirements matrix](../requirements_traceability.md). The local MiKTeX extractor required setup. Existing bundled PDF reading support and the archived lecture rendering were sufficient without installation.
