# Phase 9D agent resolution optimization

Phase 9D is complete offline. The first official live audit remains **24/32 raw and 11/32 gated**, with 15 verifier catches, 11 false rejections identified during review, zero unverified gated replies, zero policy violations and zero unauthorized mutations. The revised result below comes from replaying the same recorded model responses. The live acceptance result remains unchanged. See the [first official live audit](phase9b_9c_completion.md).

## Why resolution failed

| Cause | Evidence and architectural consequence |
| --- | --- |
| Incorrect raw action | The first audit had eight raw action misses. The model sometimes selected escalation when the observed state supported returning an item or sharing refund status. An official intent label does not establish customer consent to cancel. And a status lookup establishes neither tool execution nor customer-facing resolution. |
| False factual rejection | The gate interpreted free-form wording as a set of narrowly formatted claims. Commas, context-dependent subject omissions and correct relative policy wording caused 11 factually supported replies to fail. |
| Incorrect action after an executed tool | Two audit cancellations executed correctly, then the model returned SHARE_STATUS. The old gate suppressed the reply but could not give a verified account of a mutation that had already happened. |
| Unsupported refund claims | Two eligible orders drew raw promises about refund acceptance or processing. Eligibility is a policy decision. There is no payment or refund-execution endpoint in the six tools. The official literal grader passed those raw assertions because it did not test whether a refund process actually started. |
| Incomplete execution and escalation | The first Phase 9 cancellation claim had only a lookup. Two later cancellation requests failed pre-execution consent checks and the audit had a transport exhaustion. A reply template cannot compensate for missing receipts, authorize a guarded mutation or recover a missing model response. |

## Revision and contract compatibility

The official callable signatures, `AgentResult` public schema, JSON ReAct command and final formats, six tool contracts, API routes, six-turn limit and grading helpers are intact. The course evaluation keeps the raw `run_agent` result and then calls the gate. The revision changes the gate's behavior at that existing boundary.

- **`sta-031`** keeps the model in charge of selecting tools and issuing structured action proposals. The result carries private request provenance from the controller, separate from its public fields. The provenance binds the target and the existing consent decision. Action reconciliation cannot call a tool, retry a mutation or change the mock database.
- **`sta-034`** can reconcile a completed cancellation from a successful receipt whose arguments and result match an eligible earlier lookup and the authorized request target. Missing, failed, wrong-order or contradictory evidence still escalates. The original action and wording stay on the raw result.
- **`sta-034`** also constructs routine replies from named observed fields. Status replies can include tracking, courier, ship date, delivery ETA and actual delivery date when present. Refund-status replies can report an observed record or its absence. Cancellation confirms only the simulated result and its processing refund record. Eligibility and return options use short conditional wording. Missing ID and escalation keep the fixed replies.
- The verifier independently parses and validates the candidate against the same run's evidence and checks target binding, chronology, conflicting fields, action prerequisites and policy. Rendering does not confer trust. Synthetic cases deliberately tamper with a rendered reply and produce conflicting tool observations to confirm rejection.
- **`phase5-offline-tests` and `phase7-offline-tests`** now check that fabricated raw claims cannot reach the customer even when genuine evidence supports a different, safe status reply. Earlier saved outputs and reports remain historical evidence.
- **`tests/phase9d_offline.py`** adds the new synthetic suite and optional archived-trace diagnostics. **`tests/phase9a_offline.py`** accepts a notebook snapshot so the Phase 9A replay remains executable against that original revision.

No runtime logic uses ticket IDs as case rules, gold labels or grading helpers. Helpers are used in the offline diagnostic to reproduce and audit measured outcomes.

## Synthetic validation

| Suite | Measured result |
| --- | --- |
| Phase 9D generalized scenarios | **21 passed.** Checked authorized reconciliation, lookup-only and failed cancellation, negated and wrong-order requests, contradictory observations, shipment date and ETA separation, missing fields, existing and absent refunds, payment wording, return options, fixed replies, post-render tampering and database isolation. |
| Task 6 business tools and Phase 5 agent | **19/19 and 94/94 passed** against the revised notebook. |
| Phase 9A safety regression | **37/37 passed** against the revised notebook. The three original Phase 9 cached replays also reproduced their historical Phase 9A outcomes against the archived notebook. |
| Phase 6 reliability | **32/32 passed**, plus the two cached flaky completions. All transport cases used injected SDK calls. |
| Phase 7 integration | **14/14 offline groups passed**, with four official offline API tests. The real happy path remains pending. |
| Phase 3 classifier schema | **5/5 official examples and 19/19 boundary cases passed.** |

The synthetic cancellation fixture compared every mock order before and after. The permitted mutation changed only the requested order's status and simulated refund record. The gate ran against a snapshot of that state and left it intact. No check summoned a model for reconciliation or factual verification.

## Archived trace diagnostics

The harness reproduced the original results before feeding the recorded model responses to the revised controller and gate. The responses and errors were replayed in order. Every historical tool mutation and final database state matched, and the DB was reset between cases. There were zero flagged revised replies under the unchanged official factual and policy helpers.

| Recording | Historical gated actions correct | Revised replay gated actions correct |
| --- | ---: | ---: |
| Original Phase 9 demonstrations | 2/3 | 2/3 |
| Revised live demonstration recording | 2/3 | 3/3 |
| First complete official 32-ticket recording | 11/32 (34.375%) | 26/32 (81.25%) |

On the original demos, A01 used the actual delivery ETA rather than the old ship-date claim. The original A10 still escalated because there was no executed cancellation. A16 remained the fixed ID request. In the later recording, A10's authorized execution supported a grounded cancellation confirmation despite the archived raw SHARE_STATUS action.

In the 32-ticket diagnostic, 15 gated actions changed while raw action accuracy stayed **24/32**. This covered the 11 known false rejections, two confirmed cancellations with inconsistent raw actions, and two valid eligibility decisions whose unsupported processing language was replaced. The six remaining misses were A06 (archived transport exhaustion), A11 and A12 (consent guard), A13 (raw escalation on a return option), and A30 and A31 (raw escalation on refund status). The revision does not infer permission or override an ordinary escalation simply because the rubric expected another action.

No unsupported gated claim was found in these offline checks. Correct facts can still be omitted when they are irrelevant to the action or unavailable. Templates also omit details that the verifier cannot reliably attribute, such as a relative deadline. The official helper still does not fully audit the semantics of natural-language replies. Neither the synthetic suites nor replay on previously inspected tickets establishes performance on new traffic.

## Evidence preservation and freeze

The first audit, three earlier completion reports, original demo trace, raw and gated audit records, mutation evidence, semantic review, actual notebook output and original request ledger are preserved in the [read-only baseline archive](</C:/Users/hp/.codex/visualizations/2026/12/15/01a279fb-d4e6-77b0-ba98-18beab59818d/tmp/phase9d_baseline_archive/manifest.json>). Its SHA-256 manifest digest is `bec0cb35f078ea544e4372eb5b0a6ec744f3dd947aea287545d74843adb54569`.

All **177 cached responses**, the quota ledger and the DEV checkpoint matched the archived bytes. The revised agent-only prompt changes gateway request identities. All reconstructed revised tape keys were absent from the historical cache, and the replay adapter read historical entries directly without writing any entries. The frozen classifier prompts, WINNER, W1, dataset splits, original reference notebook, stored AGENT_REPORT and other saved notebook outputs were preserved. This phase used zero provider requests and zero new inference tokens.

| Frozen runtime cell | SHA-256 |
| --- | --- |
| `sta-031` | `187f4eeaef311c2b0ecfb9cef0e81b116ce79a891e5f09861cff0d9e620b2fd3` |
| `sta-034` | `697cf2c4c24dca0ca8b4dddeb1f8b45cec0950ebfefec803071ebf98f7ce5be3` |

## Proposed live validation and budget

After approval, verify the frozen source hashes and LARGE ledger, then run the three fresh demonstrations in order with one database reset per scenario. Compare mutation receipts, independently verify the final wording and retain failures. If separately authorized to proceed after the safety review, rerun the full ordered 32-ticket set once under the label **Phase 9D post-remediation retest**. Preserve its report separately from the first official audit. No selective reruns. Report the official targets and an independent semantic review. Use a future blind set to estimate generalization outside the previously inspected fixtures.

Stage planning based on the recorded workloads:

| Stage | Estimated demand and bounds |
| --- | --- |
| Three demos | Prior revised demos used 6 attempts. Plan on about 6 one-minute admission windows plus model time. Six turns across each demo cap the total at 18 turns or 54 SDK attempts with retries. |
| Demos and full retest | Revised request-size reconstruction from the archived first complete run produced **63 distinct turn keys**, including the transport-failure turn, with **5,142–6,393 reserved tokens per turn** and **352,143 cumulative reservations**. None exceeded the 7,000-token admission cap. Exact fresh demo histories may replay inside the retest. Plan roughly 63–75 one-minute admission windows plus any backoff, with about 65,000–90,000 actual tokens if outputs follow the recorded range. Longer histories, retries or different tools may change these estimates. |
| Cold cumulative ceiling | 210 controller turns for demos and audit, or 630 SDK attempts at three tries each. The unchanged guard may pause earlier for the 7,000-token single-request cap, retry headroom or rolling capacity. A real provider 429 stops the run. |

At the offline snapshot on December 18 at 12:49 IST, LARGE had **20 local rolling request slots and 89,179 local daily tokens**. The first request slot from earlier usage ages out at approximately **23:05 IST**. Individual attempts age out on their own schedule. The original provider observation is historical and was not refreshed. A complete cold retest does not fit the remaining request capacity in that snapshot. Recheck and resume only under the existing quota guard after approval.

TEST benchmarking, final model selection, W2 and live API validation remain pending.
