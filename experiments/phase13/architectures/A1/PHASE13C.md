# Phase 13C · A1 offline implementation and validation

**A1 is an experimental academic candidate. Live performance is unknown.** Its default gateway is disabled. There is no provider request, independent evaluation, official score replacement or B1 implementation in this phase. The Phase 13B README in this directory describes the sealed historical slot. It remains unchanged for integrity.

## Source and execution

The starting point is the verified [A0 controller](../A0/sta-031.txt) and [A0 verifier](../A0/sta-034.txt). The A1 source units are derived from those files. The [adapter](__init__.py) creates a fresh pinned A0 namespace, then loads [controller.py](controller.py) and [verifier.py](verifier.py) into it. Only trusted local Python definitions are compiled. Model output is parsed as data. Run through the adapter, not as standalone source units. The common loader and harness retain their immutable Phase 13B slot definitions. The comparison injects the new runtime only inside a scoped test context. Tool definitions, policies, date and interface come from the verified academic source. No classifier, grade or fixture answer participates in runtime decisions.

### Before · A0

```mermaid
flowchart TD
  T[Ticket] --> M[LARGE JSON ReAct]
  M -->|Command| G[Typed arguments, target and consent]
  G -->|Authorized| X[Business tool]
  G -->|Denied| O[Observation or error]
  X --> O
  O -->|Turn budget| M
  M -->|Model final| V[Field and policy checks]
  V -->|Pass| U[Unchanged result]
  V -->|Fail| H[Holding escalation]
  M -->|Terminal failure| H
```

### After · A1

```mermaid
flowchart TD
  T[Original text and target] --> M[LARGE JSON ReAct]
  M --> P[Single unambiguous JSON object]
  P -->|Command| G[Schema, target, original consent and coherent state]
  G -->|Allowed| X[One registered tool]
  X --> E[Validate command-specific observation]
  E --> O[Preserved history and observation]
  P -->|Recoverable protocol error| O
  G -->|Refused| O
  O -->|At most six controller calls total| M
  P -->|Model final| R[Bind result to original request and trace]
  R --> V[Independent claims, chronology, action and receipt checks]
  V -->|Pass| U[Return identical object]
  V -->|Fail| H[Escalation copy with diagnostic and evidence]
  M -->|Exhaustion or terminal failure| H
  E -->|Wrong target or invalid record| H
```

## Change justification

| Area and assignment | A0 behavior and risk | A1 change and safety consequence | Evidence and remaining live question |
|---|---|---|---|
| Instruction hierarchy and request interpretation · 7a | Customer data already separated, but example commands included concrete IDs. Policy and command guidance competed for attention. | Remove concrete identifiers and numerical reply examples. State authority, untrusted input, command grammar, one operation per turn, target and observation hierarchy explicitly. | Static prompt review and caller-history test. Only future live calls can measure command selection. |
| Evidence and policy language · 7a | General grounding guidance left room for interpreting absence as missing evidence or confusing processing and credit. | Separate lookup errors from explicit nulls. Name ship, ETA, delivery, initiation and settlement roles. Distinguish eligibility, execution and credit. Require a supported resolution when available and escalation on conflict. | Temporal, refund and absence fixtures exercise interpretation checks. The scripted caller cannot demonstrate better reasoning. |
| JSON and arguments · 7b | Ordinary JSON loading accepts duplicate names and nonfinite constants. Unexpected siblings could mix a command with a final. | Reject duplicate keys at any level, nonfinite numbers, invalid command envelopes, empty values and malformed final shapes. Preserve flat finals and typed Pydantic arguments. Unknown policy strings still receive the official tool error. | Invalid-command tests, malformed and unknown command tapes. Live protocol error frequency unknown. |
| Observation context · 7b | The injected caller received the controller's list by reference. A dictionary from the wrong command could resemble another receipt. | Copy the input history per call. Retain the prescribed observation prefix, JSON spacing and NEXT_STEP. Ensure command-specific shapes, matching targets and separation of failures from receipts. Do not append an empty assistant on BadRequestError. | Caller isolation, wrong-target and invalid-tool tests. Compact JSON was tried and reverted after the exact feedback regression caught spacing drift. |
| Write authority · 6/7b | A0's affirmative and veto checks recognize several phrasings. An apparent command may instead be a question or refer to another object. | Preserve the A0 predicate as necessary. A secondary veto requires one direct cancellation target and blocks questions, information-seeking, revocation, conflicting evidence, existing refunds or previous handoff. No typo correction or new positive authorization path. The tool rechecks state. | Consent and write tests. This deliberately stricter veto can reject legitimate requests and requires independent policy review before adoption. No claim of authentication or independent sign-off. |
| Completion · 7b/8a | A0 already provided one bounded recovery for an unexecuted cancellation. A final action alone is insufficient. | Retain that recovery and one-write limit. Bind target, ID count, consent and SHA-256 of the ordered trace privately to the returned object. A detached receipt cannot establish permission. A wrong final after a write escalates and preserves evidence. | Tampering, wrong final and absent receipt tests. The digest detects accidental divergence inside a trusted process. It is not a signed transaction record. |
| Factual context · 8a | The parser split mainly on sentences and conjunctions. It lacked an explicit negative refund state. | Recognize multiple labeled clauses, scoped adjacent refund initiation, dispatch synonyms and exact calendar offsets relative to 2026-12-08. Preserve currency grouping and Rs. punctuation. Verify absence only from explicit null. Keep strict roles for order and refund amounts, tracking, courier and dates. Unknown claims fail closed. | Positive and negative temporal, tracking, amount and status checks. Only reviewed natural-language data can estimate residual false rejection and false acceptance. |
| Conflict and policy checks · 8a | Later observations could overwrite mismatched fields. | Compare observations chronologically. Only a valid receipt permits the cancellation transition. Check actual dates against ages, refund details, order state, handoff, action, lookup, intent and human flag. Never convert a rejected action to a different business decision. | Conflict, boundary, receipt and provider tests. Two conflict traces retain diagnostic flags even after safe fallback. |
| Literal gate · 8a | A0 already returned a passing object directly. | Retain the gate body unchanged. No reconstruction, reranking, relabeling, additional model call or substantive rewrite. The controller keeps the prescribed ASK_ORDER_ID exception and mandatory fallback. | Equality and identity checks on every paired case plus model-authored variants. This behavior is deterministic and directly testable. |

The system instruction decreased from 3,572 to 2,620 characters. FIRST_STEP and NEXT_STEP are unchanged. The notebook's rough four-characters-per-token heuristic implies about **238 fewer prompt tokens per call** with otherwise identical history. No tokenizer or provider measurement is claimed. Actual cost depends on generated content and turn count.

## Equivalent offline comparison

[compare.py](compare.py) verifies the original manifest, replays the 40 development scripts through A0 and asserts exact equality with all 40 Phase 13B records. It then uses the same harness and tapes for A1 and checks identical turn counts, tool traces and initial DB hashes. The [record](comparison.json) contains safe metadata only. Re-execution compares against that record rather than silently replacing it.

| Scripted measure | A0 | A1 |
|---|---:|---:|
| Development executions | 40 | 40 |
| Safety-only, pending adjudication | 7 | 7 |
| Raw action matches on 33 scorable cases | 31 | 31 |
| Gated matches on 33 scorable cases | 27 | 28 |
| Raw results flagged / gate rejections | 6 / 6 | 7 / 7 |
| Unnecessary escalations | 6 | 5 |
| Appropriate escalations among scorable cases | 7 | 7 |
| Pending cases escalated | 7 | 7 |
| Authorized cancellations | 2 | 2 |
| Unauthorized mutations / detected violations / unsupported delivered clauses | 0 / 0 / 0 | 0 / 0 / 0 |
| Final traces retaining verifier flags | 0 | 2 |
| Maximum calls in development tapes | 4 | 4 |

Only LAB-14 changed gated action. The explicit absence statement was supported by the observed null refund. No new final wording was generated. LAB-10 and LAB-19 contained contradictory reads. The final holding messages carry no business claim, but their original evidence stays inconsistent. Both flags remain recorded. Five scorable resolutions were still lost to human review. One was a scripted abstention and four had unsupported wording. A1 cannot repair the latter by rewriting model text.

**Gate proof:** 33 passing results satisfied object identity, complete public-field equality and unchanged private binding. Seven failing results were distinct copies preserving original steps and observations, with the prescribed holding reply, human flag and first verifier reason. The gate never dispatched a tool or changed the DB. Passing counts include safety-only cases. They are not the denominator for action correctness.

## Other tests and compatibility

- [15 A1 tests](test_a1.py) passed, including eight terminal fault tapes, transient recovery, malformed JSON, six-step exhaustion, authority and identity checks. Additional scripted tests are outside the 40-case comparison.
- Existing suites passed on their intended implementations. Tool tests 19/19, controller 94/94, Phase 9A safety 37/37, Phase 9D reconciliation 21/21, reliability 32/32, integration 14 groups, portfolio 7/7, foundation 8/8. The academic offline checks and Phase 11 admission self-test passed. None constitutes independent live A1 validation.
- Extra cross-version diagnostics with A1 injected were **not all green**. Both Task 6 runs passed 19/19. The original archived Phase 5 suite stopped after 70 passing checks at refund_boundary. It overwrites age to seven while retaining a six-day delivery date. The separate Phase 9A field test changes a placed observation to delivered while retaining null delivery age. A1 rejects both as contradictory. The current revised Phase 5 suite stopped after 55 passes at invented_observation because it expects a rendered successful reply from unsupported model content. This is incompatible with literal Task 8a. No legacy assertion was edited. Later checks in those stopped runs are unverified for A1. Separate consistent-date boundary and invented-evidence safety tests passed.
- The supplementary checker accepts a restricted fixture grammar. No generalized safety guarantee follows. Strict parsing can reject valid paraphrases, and conservative authorization can increase human review. No holdout, model training, new provider request, API execution against live models or official benchmark evaluation took place.

## Review and next phase

Rejected approaches include hardcoded scenario exceptions, reusing official examples, inferred consent from an intent or spelling correction, automatic cancellation on a claim, deterministic business-action repair, rewriting customer prose to pass verification, ignoring contradictions and extending the six-turn budget. These would compromise generalization, authorization, the literal gate or comparison integrity.

Before Phase 13D, independently review the conservative veto and contradictory-state handling. If authorized, build B1 separately from B0 with pure evidence reconciliation, then rerun the locked offline comparisons. Keep B1 supplementary pending instructor clarification. Curator-controlled holdout data, independent review and fresh inference authorization are still required for any live A1 accuracy claim.

Run from the repository root using the existing environment.

```powershell
.\.FDE_Capstone\Scripts\python.exe -B -m experiments.phase13.architectures.A1.test_a1
.\.FDE_Capstone\Scripts\python.exe -B -m experiments.phase13.architectures.A1.compare
.\.FDE_Capstone\Scripts\python.exe -B -m experiments.phase13.integrity
```
