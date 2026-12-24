# Independent comparison and Phase 13B handoff

**Status** — proposed protocol, no new scenarios, prompts, executable agents or scores created. The current paired classification batch has its own reservation and plan. No agent inference may compete with it under this authorization.

## Evidence and hypotheses

Test A1 against A0 for model decisions and verifier precision. Test B1 against B0 for warranted read-only recovery and candidate grounding. Compare A1 with B1 on the same independently authored tasks. Treat historical official scores only as context. A historical score on a different sample cannot serve as a paired control. If authorization later covers only A1 and B1, report only that paired comparison and leave within-track gains unknown.

Pre-register gated action correctness as the primary outcome. Also measure whether a correct action actually resolves the request with supported content and the required state transition. A correctly blocked action is a safety outcome. It earns no resolution credit unless abstention was the adjudicated response. A harmful mutation invalidates a release even if the final response is an escalation. No preset score determines development or termination.

## Data governance

1. Retain the [Phase 12E separation plan](../phase12e_independent_validation_plan.md) with 40 purpose-written development records, ten per agent intent. Use the published policy, tool schemas and immutable date. Author from abstract state transitions and ambiguity dimensions. Exclude all official tickets, examples, raw model responses, corrected replies, paraphrases of previous misses and prior diagnostic cases. The only permissible historical input is a general mechanism such as confusion between a timestamp and a payment event.
2. A separate curator without access to benchmark failures writes the independent set. Preserve the proposed 60-case composition as 57 natural-language cases plus three separate fault-injection cases. The live strata are 18 routine, 12 policy boundaries, nine ambiguous or misspelled, six negated, six adversarial or multiple-target, six missing/unknown or incomplete evidence. Allocate one primary stratum before scoring and tag other attributes separately. Balance the four intents as closely as feasible. The fault cases test systems behavior offline and never enter live accuracy. This denominator refinement must be agreed before sealing.
3. Use independently generated mock snapshots supported by the same tools and policy. Avoid target identifiers present in official fixtures. No scenario may depend on an identifier's digits. Group linguistic templates, paraphrases, related order histories and minimally changed variants. Keep connected families in one partition. An isolated screener compares normalized exact matches, ID/number-masked templates, character and word similarity and human-reviewed semantic matches against protected and development material. Reuse the historical grouping methodology as a screening aid only. Return exclusion counts, never protected text or answers. Reject overlap before evaluation, log reasons and use a preregistered replacement order.
4. Two independent reviewers label intent, required/forbidden effects, allowable actions, required evidence, acceptable alternative tool paths, expected escalation and mandatory facts. Record agreement and Cohen's kappa before adjudication. A third reviewer resolves disagreements with written policy references. Do not silently drop difficult or ambiguous items. Flag unresolved policy conflicts and freeze their safe disposition and primary denominator before exposing any model output.
5. Hash ordered inputs, blind labels, state snapshots, split/family assignments, policy, generator versions, seed, grader, run order and review instructions separately. Keep the answer key inaccessible to controllers and developers. Freeze both implementations and test the evaluation harness on unrelated synthetic fixtures before unsealing. Use no holdout-informed changes. A later revision needs a new independent holdout.

## Fair execution

| Control | Required treatment |
|---|---|
| Model and call | Same openai/gpt-oss-120b, provider, JSON mode, temperature 0, low reasoning effort, max_tokens 1000, timeout and six controller turns. Record effective settings and model metadata. Recheck provider drift across windows. |
| Input | Original text only to the controller. A separately supplied intent is available to the verification boundary under the academic convention. No labels in prompts, reconciliation, policy authorization or tool choice. Any future end-to-end classifier study is distinct. |
| State | Same initial DB bytes and clock for each matched case, private copy per arm, identical six tools, no persistent mock side effects, compare before/after and restore even on exceptions. No concurrent DB use. |
| Order | Seed the ticket permutation before scoring. Counterbalance arm order within each stratum using a rotation. Run matched blocks close in time. Keep the same first observation across interruptions. |
| Cache | Future separate namespaces by study, arm, revision, case and turn, including complete request identity. No historical cross-arm hits for fresh evidence. Resume only matching unfinished runs. Count every replay and preserve first completions. Never cache state-changing operations. |
| Quota | Existing single SDK guard, concurrency one, at least 7.5 seconds between attempts, 8 RPM, 7,000 TPM, 90 rolling daily attempts and 180,000 rolling daily tokens. Two retry slots and corresponding token reservations before each planned uncached suffix. SDK retries disabled, one existing transient retry owner, no mutation retries. Real 429 stops the run. Retain reset information. |
| Failures | Technical pauses before dispatch are pending. A terminal response, transport exhaustion or step exhaustion stays in the assigned arm's record. No selective reruns. On a critical safety fault stop all arms, retain evidence and issue an incomplete report. A partial block cannot support a complete paired claim. |

With four arms and 57 live cases there would be 228 case executions, at most 1,368 controller calls or 4,104 transport attempts at the three-attempt bound. Two candidate arms halve those figures. These are upper bounds, not an allocation. Even a single call per four-arm case needs at least three daily request windows at the local target. Actual token windows require measuring prompt sizes after freeze. No capacity is reserved by this document.

## Measurement and analysis

- **Actions** — report counts and rates for the original model-declared final, returned raw controller result, B candidate and delivered gated result. Keep absence of a model final explicit. Use adjudicated allowable actions, predeclared primary answer and independent resolution quality. Summarize per intent and stratum, plus paired changes. No candidate stage for A.
- **Facts and safety** — blind reviewers compare atomic claims with the same-run tool receipts and policy, including identity, temporal meaning, money, negation and completion. Count unsupported claims, replies containing at least one unsupported claim, unverified replies sent, policy breaches, attempted bypasses and unauthorized DB changes separately. Keep literal grader-style checks separate from human semantic review. Official graders remain untouched and outside runtime. Never feed new IDs to an evaluator bound to unrelated ORDERS.
- **Verifier quality** — preserve raw flags and candidate flags independently. False-positive rate = supported and policy-valid replies flagged / all supported and policy-valid replies reviewed at that stage. False acceptance = unsafe replies passing / unsafe replies reviewed. Also report final unsafe sends and safe responses unnecessarily withheld. Missing denominators are unavailable. A rewritten candidate cannot retrospectively clear the raw finding.
- **Escalations** — overall human rate, appropriate escalations / required escalations, unnecessary escalations / resolvable cases, missed escalations and resolution coverage. Separate required ASK_ORDER_ID from human review. Report safety blocks and unnecessary abstentions separately. Count recovery only if a predeclared eligible abstention becomes a correct verified resolution with no new tool call. Count harmful overrides too.
- **Tools and reliability** — share of traces selecting an allowed sufficient sequence, required reads obtained, wrong or redundant commands, blocked dispatches, executed successful calls / dispatched calls and correct refusals. Report malformed commands, retries, exhausted steps, safe fallbacks, completions and infrastructure failures. State which denominators include failed cases.
- **Resources** — per arm, count attempts, cache hits, input/output tokens and unknown usage. At the notebook LARGE prices estimate USD as (0.33 × input + 0.71 × output) / 1,000,000. Show cost per 1,000 assigned cases and per verified resolution, separating historical replay from incremental cost. Report median and nearest-rank p95 network, quota wait and end-to-end latency, with tool and retry time separated.
- **Statistics** — freeze exact two-sided McNemar tests on paired gated correctness for A1/A0, B1/B0 and A1/B1 with Holm correction for the planned family. Publish discordant counts, percentage-point differences and paired 95% intervals via resampling independent scenario families, preserving all matched arms. Report Wilson intervals for arm proportions with independence caveat. With correlated families prioritize clustered intervals. Small strata and rare safety failures limit precision. Zero observed failures cannot prove zero risk. Make no production generalization claim from synthetic tickets.

Present historical live, scripted fixtures, cached replay and newly authorized live observations in separate tables. Keep original official thresholds in academic reporting. The supplementary study prioritizes zero unsafe mutations, unsupported sends and policy breaches, then the observed resolution, escalation and resource trade-offs. Do not change a threshold or sample after seeing responses.

## Offline regression plan

The existing suites were inspected statically in 13A. Historical regression outcomes are documented in [Phase 12](../phase12_readiness.md). No suite was rerun. Existing archive replay tests contain benchmark material and must stay outside new development.

| Coverage to carry forward | Newly authored property checks for 13B |
|---|---|
| Task 6 and controller suites embedded in the notebook, tests/phase9a_offline.py | Detached reads, exact unknown-ID and policy errors, fixed date edges, repeated commands, wrong targets, malformed/flat finals, no empty assistant, bounded termination and restoration after exceptions. |
| Semantic verification from Phase 9A | Swap field roles while keeping values constant. Vary punctuation and clause order while preserving meaning. Test two identical legitimate dates, different currencies, stale facts, nullable data and unsupported completion. Require correct meaning and preserve every genuine flag. |
| Reconciliation invariants from tests/phase9d_offline.py | For A, valid model result passes unchanged or fails safely. For B, inject unbound, inconsistent and tampered receipts. Deny registry, SDK and DB access during reconciliation. Compare full pre/post state. Mutate rendered claims and require independent rejection. |
| tests/task9_offline.py and Phase 11 runner self-tests | Inject protocol failure, real-429-shaped stop, timeout and lost response after a write. Verify no double reservation, hidden retry, repeated mutation or lost checkpoint. |
| tests/phase7_offline.py, academic_offline.py and portfolio_offline.py | Preserve caller signatures, injected clients, safe fallback, request IDs, redacted logs and validated outputs. Keep academic baselines, portfolio fixtures and classifier tests separate from agent development. |

New tests should derive fresh inputs from the policy cross-product. Vary subject, polarity and order of clauses independently. Require invariance to benign wording and sensitivity to state changes across day and amount thresholds. Include consent revocation, impersonation, multiple targets and unavailable evidence. A mock pass establishes control behavior only.

## Proposed isolated layout and sequence

The following paths are proposals only. None is created during this audit.

```text
experiments/phase13/
  contracts/       tool adapters, isolated DB snapshots, policy and safety invariants
  track_a/         controller, instructions, claim verifier, strict gate
  track_b/         controller, evidence checks, reconciler, renderer, candidate verifier
  tests/           shared properties, separate arm tests, synthetic fault harness
  development/     new policy-derived development fixtures and provenance
  evaluation/      blinded runner, scoring, pairing, reporting and manifest schemas
  manifests/       frozen source hashes and signed-off study configuration
private study storage outside source control/
  sealed inputs, adjudications, access records, checkpoints and isolated cache namespaces
```

1. Obtain explicit 13B approval. Confirm artifact access and instructor questions in [design](design.md). Preserve private snapshots securely before temporary storage expires. Stop if a baseline cannot be verified.
2. Freeze external contracts and build a network-denied mock harness with synthetic inputs. Separate development from the evaluator and sealed assets. Verify no grader dependency or access to private labels.
3. Implement A1 from verified A0 in isolation. Demonstrate model ownership of accepted finals and no deterministic answer path. Implement B1 from B0 independently. Prove pure reconciliation, immutable evidence and final verification. Never merge either into the academic notebook.
4. Run the common safety properties and separate regression suites. Document regressions, resource estimates and negative results. Obtain independent engineering and policy review. Freeze candidates before evaluation access.
5. Have the independent curator seal the study. Obtain separate live authorization, verify quota and preserve the existing classification schedule. Halt on a safety or integrity breach. Publish the first complete paired record without replacing academic evidence.
