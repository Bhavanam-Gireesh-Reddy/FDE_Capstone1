# Phase 15A: general improvements that keep Task 8a literal

Proposals only. Nothing here is implemented, tested or scored, and no accuracy gain is claimed. Any of them needs approval, a new version name and **new tickets**, because these 32 have been studied too closely to give a fair result.

## The main idea

Fix answers **before** the gate, and keep the gate as plain as the task describes. B0 does the reverse: its gate repairs answers, and its strict checker creates most of the work.

1. The model proposes an action and a reply.
2. The agent loop may ask the model to correct a contradiction. It never rewrites the answer itself.
3. `verify` lists problems.
4. `gate` escalates if there are any, and otherwise returns the result unchanged.

## Recommendations

| # | Change | Addresses | Fit with the task |
|---|---|---|---|
| 1 | Make `gate` literal. No rebuilding, no action changes | B0's departure from Task 8a | Required by 8a |
| 2 | Clarify the rules: if **you** cancelled the order in this run, finish with `CANCEL_ORDER`. Use `SHARE_STATUS` only if it was already cancelled at lookup | A09, A10 | Within 7a |
| 3 | If the final action contradicts a successful tool result, send that back as an error observation, once. If the model repeats it, `verify` escalates | A09, A10 | Extension of 7b, which says to "return" a valid final. Ask the instructor first |
| 4 | Separate "track a refund" from "request a refund" in the rules. The 7-day and INR 5,000 limits apply only to a new refund. "No refund on record" is a status that can be shared | A30, A31 | Within 7a |
| 5 | State when `ESCALATE` is right, and that a successful status lookup normally is not one of those cases | A06, A13 | Within 7a |
| 6 | Ask for one fact per sentence with a clear label | False alarms, A26 | Within 7a |
| 7 | Add a check that a date or amount matches the field it is described as | A26 | Allowed: 8a's list is a minimum |
| 8 | In that check, treat "contradicts the data" and "could not be read" differently. Only a contradiction is a detected error | 15 false alarms | Design choice, see below |
| 9 | Check consent before any change, by meaning rather than by a fixed list of phrases | A11, A12 and the loose cases | Extension of 7b |

## Notes on the harder ones

**Dates (7).** Keep separate names for ship date, expected arrival, actual delivery and refund start. No tool returns a refund *credit* date, so any such claim is unsupported. B0's saved answers contain one such mistake (A26). A1's live run contained six date mistakes, including arrival dates given as shipping dates.

**Unreadable wording (8).** There is a real trade-off:
- Escalating everything unreadable is safest, but it sinks correct replies. B0's strict check would fall to 8/32 on its saved answers, and A1 scored 7/32 live.
- Letting it through can miss errors.
- A middle path is to apply the literal checks to everything, block contradictions, and log unreadable wording for review. Recommendation 6 makes that case rarer.

**Consent (9).** The present guard is wrong in both directions. It refuses "I want help cancelling purchase…" and accepts "Please cancel order… Wait, disregard that." Adding phrases would only move the problem. A safer design:
- the request must name one order and ask for it to be cancelled
- a later withdrawal, a question or a quoted example does not count
- unclear cases go to a human, with no change made

A "can I cancel?" message is genuinely unclear. The course expects `CANCEL_ORDER` for A11. Requiring confirmation may be better in a real shop, but it would score as a miss here. That is a policy decision, not a bug to hide.

**After a completed change.** Under the literal rule, a cancelled order can end in a holding message that does not mention the cancellation. The task fixes that message, so the fix is to prevent the mismatch (2 and 3). In a real system, the human who takes over must also be told that the change was made.

## What not to do

- No rules for particular tickets, order numbers or phrases taken from these 32.
- No use of `expected_action`, `wrong_facts` or `breaks_policy` inside the agent.
- No loosening of the ID, amount, date or tracking checks.
- No counting a corrected action as the model's own. Raw and final results stay separate.

## How to test fairly

1. Freeze the design, then write new tickets, or have someone else write them, covering all order states.
2. Include unclear consent, withdrawn requests, refund-status questions with no refund, and facts placed in the wrong field.
3. Fix the scoring and the pass mark before the run.
4. Report raw score, final score, false alarms, missed errors and unauthorized changes separately.
5. Use enough tickets. On 32, one ticket is 3.1 points, and a 2-ticket gain proves little.

For the current submission, B0 stays frozen, with its departure from Task 8a disclosed.
