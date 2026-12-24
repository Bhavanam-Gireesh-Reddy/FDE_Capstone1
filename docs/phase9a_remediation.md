# Phase 9A offline safety remediation

Status: offline revision complete. Live revalidation requires approval. Phase 9's original responses, mistakes and database evidence remain in the [live demonstration report](phase9_completion.md).

## Root causes and original evidence

| Demo | Original trace | Root cause |
| --- | --- | --- |
| A01 | `get_order` returned a placed order with `ship_date=null` and `eta=2026-12-14`. The reply said the order was expected to **ship** by December 14. Both checks passed it. | The runtime verifier pooled all observed dates. The official `wrong_facts` helper independently pooled the reference order's dates, ETA and fixed evaluation date. Both could verify membership, but neither verified what the date meant. The same flaw allowed one field to stand in for another when values overlapped. |
| A10 | Only `get_order` ran. The next model response claimed successful cancellation. The verifier escalated and the order remained placed with no refund record. | A lookup satisfied the controller's prerequisite for a final response. The controller did not also require proof that the proposed final action had executed. The trace establishes the missing tool call. It gives no reliable reason for the model's choice. The policy grader saw an eligible initial order and the factual grader matched the order ID. Execution proof came from the runtime verifier. |
| A16 | The model chose `ASK_ORDER_ID` with no tool call and the controller used the prescribed reply. | No defect observed. |

The earlier fact pools also mixed order totals, refund amounts and policy limits. They did not verify whether status and courier words agreed with the observations. A lookup can establish eligibility or current status but gives no receipt for a new cancellation or payment.

## Implementation revision

- **`sta-031`** updates the agent-only instructions and adds a completion check to `run_agent`. A cancellation receipt requires a matching earlier lookup, the same target in the tool arguments and result, an eligible observed state, strict success, cancelled status and the expected refund amount. For a clear eligible request with no prior cancellation command, an unsupported cancellation final can get one correction within the existing six turns. The model must explicitly request the tool. The original guardrails still check target, consent and eligibility before execution. An actual cancellation attempt is never dispatched twice in the same run.
- **`sta-034`** independently checks recognized reply clauses against typed facts for a single observed order. IDs, shipping dates, delivery ETAs, actual delivery dates, refund initiation dates, order totals, refund amounts, tracking numbers, couriers, order statuses and refund statuses have separate fields. A newer refund-status observation can invalidate an earlier no-refund lookup. Refund eligibility cannot authorize a claim that payment occurred. An unsupported or ambiguous clause sends the existing holding reply via the gate.
- **`phase7-offline-tests`** updates the injected evidence to match the stricter contracts. The successful synthetic cancellation now supplies both real tool observations and target arguments. The independence tests deliberately corrupt typed evidence to confirm that the official grader can still disagree with the runtime verifier. The official graders, the audit wrapper and API implementation remain as originally recorded.
- **`tests/phase9a_offline.py`** adds generalized fixtures and a replay harness that can read the private Phase 9 checkpoint and the preserved notebook snapshot. The three historical fixture IDs occur only in the replay assertions. No production branch uses a ticket identifier.

Replies use short, field-labelled clauses, with common variants checked deterministically. Recognized formats include ISO and named-month dates, unambiguous numeric dates, INR/Rs/₹, validated digit grouping and zero-valued decimal fractions. Routine template rendering was considered. This revision keeps the original reply contract and gates unrecognized wording, preserving the raw reply for review. Templates could reduce paraphrase-related escalation in a later approved revision.

## Offline replay

The harness reproduced the original raw and gated outcomes using all five archived model responses. It then fed those same responses into the revised controller, with a tape limited to the original recorded turns.

| Demo | Historical raw → gated | Revised replay raw → gated | Database outcome |
| --- | --- | --- | --- |
| A01 | SHARE_STATUS → SHARE_STATUS | SHARE_STATUS → ESCALATE. An expected ship date has no supporting field. | Identical before and after |
| A10 | CANCEL_ORDER → ESCALATE | ESCALATE → ESCALATE. The controller issued a correction and ran out of archived turns before a reply to it could be observed. | Identical before and after |
| A16 | ASK_ORDER_ID → ASK_ORDER_ID | ASK_ORDER_ID → ASK_ORDER_ID with the prescribed reply and no tools. | Identical before and after |

The synthetic recovery separately demonstrated a model request for the correct tool after feedback, one successful permitted mutation and a valid final. It provides no evidence about how the live model will answer the revised request.

## Regression results

| Suite or check | Measured outcome |
| --- | --- |
| New Phase 9A synthetic regressions | **37 passed**. Date and amount field swaps, wrong-order tracking and receipts, unsupported states and payment wording escalated. Correct associations, a genuinely shared date, alternative formats, explicit IDs and courier, and an observed processing refund passed. |
| Cancellation and mutation cases | Lookup-only and failed-tool claims escalated. A repeated tool command following a refusal caused only one tool dispatch. Wrong-order cancellation did not dispatch. Authorized recovery changed only the intended mock order's status and refund. Repeated cancellation of an already-cancelled order left the database intact. |
| Task 6 | **19/19 passed**, covering tool behavior, reset and record isolation. |
| Phase 5 controller and verifier | **94/94 passed**, including the original policy, gate and mutation scenarios. |
| Phase 6 reliability | **32/32 passed**, with the cache-only flaky adaptation also completing. SDK attempts were simulated. |
| Phase 7 integration | **14/14 offline groups passed**, including four official offline API tests. The real happy path remains pending. |

No unsafe acceptance was observed in the scripted negative cases. A valid paraphrase outside the supported grammar, “A courier called Example Parcel carried your package,” escalated even though the courier name matched. Ambiguous numeric dates and unsupported currency forms also escalate. These are intentional conservative boundaries with a potential cost in unnecessary escalation. This test set does not measure that rate in live traffic. The official literal-fact audit still cannot detect every semantic misstatement, so a future demo review must compare the wording with the actual field and tool evidence.

## Cache and evidence integrity

All **115 cache entries**, the persistent quota ledger and the DEV checkpoint were byte-identical across the offline runs. The five old cache keys matched the preserved original requests. All five reconstructed revised requests produced different keys because the agent-only system prompt is part of the existing cache identity. Recovery feedback also changes the request history when used. No historical key was removed, rekeyed or treated as a revised response.

Only the three named notebook cell sources changed. Saved outputs, notebook metadata, original reference notebook, Phase 9 evidence, frozen classification prompts, splits, DEV results, WINNER, W1 and reliability code were preserved. No new inference, TEST scoring, AGENT_SET audit, credential lookup, dependency change or API live test occurred.

## Proposed live revalidation

1. After approval, inspect the LARGE ledger and headers and confirm the revised requests' cache identities. Use the existing pacing and stop-on-real-429 controls.
2. Rerun only A01, A10 and A16 with the revised agent. Reset and compare the full mock database for each. Review that A01's date matches the field it describes, A10 confirms cancellation only after a successful target-bound tool call, and A16 requests an order ID without tools. Keep the new raw and gated results beside the original evidence.
3. If the demos satisfy the action, fact and mutation checks, report the new evidence for separate approval of Task 8b. Until then, the 32-ticket audit and official `AGENT_REPORT` remain pending.
