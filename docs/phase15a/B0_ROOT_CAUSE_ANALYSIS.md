# Phase 15A: why B0 scores 24/32 under the literal rule and 26/32 with its own gate

23 December 2026. Offline forensic study. No model call was made, and no agent, prompt, checker or submission file was changed.

## 1. Answer

- **Why 75%.** Eight tickets were already wrong before any checking. The literal Task 8a rule cannot repair a wrong action. It can only escalate, so it ends at the same 24/32 as the raw model, with the same eight misses.
- **Why 81.25%.** On A09 and A10 the model cancelled the order correctly but labelled the result `SHARE_STATUS`. B0 saw the successful cancellation and changed the label to `CANCEL_ORDER`. That is the entire gain.
- **Which tickets changed.** Only A09 and A10, both from wrong to right. None went the other way.
- **Were the changes safe?** Yes. Both customers clearly asked to cancel, policy allowed it, each order was cancelled once, and the rebuilt replies are true.
- **Did they follow the task?** No. Task 8a says a reply with problems becomes `ESCALATE`. B0 corrected the action and returned it instead.
- **One hidden error.** The literal rule would send one false statement that the official grader misses (A26, a refund start date given as the credit date). B0 fixes it.

Two tickets out of 32 is a small difference. With 2 changes one way and 0 the other, an exact paired test gives p = 0.5, so it does not show that B0 is better in general. The same tickets were also used to improve B0.

## 2. What the task requires

Source: the original notebook, cells 30 and 33, and playbook pages 9 and 10.

| Item | Status | What it says |
|---|---|---|
| 7a, rules | Mandatory | Role, date, six commands, decision table, two JSON shapes, facts only from observations |
| 7b, final answer | Mandatory | A `final` with an allowed action: "return it". The only listed reason to refuse one is a missing `get_order` |
| 8a, `verify` | Mandatory | IDs, amounts, dates and tracking IDs must appear in the observations. No placeholders. Action rules for cancelling, refunds and lookups |
| 8a, `gate` | Mandatory | Problems found: copy with `ESCALATE` and the holding reply. Otherwise return the result **unchanged** |
| 8b | Mandatory | All 32 tickets, database reset each time, official helpers for the two safety counts |
| Playbook code (library loans, ShelfSense) | Illustrative | The playbook calls it a sample, not this capstone |

**Ambiguities**

1. **Extra checks.** The task lists checks but does not forbid more. A stricter `verify` is allowed. The notebook itself asks "is your check too strict?"
2. **Right value, wrong field.** The rule asks only that a date appears somewhere in the observations. It accepts a real date used for the wrong thing. The notebook admits a similar gap for status words only.
3. **Correcting an action.** The gate rule leaves no room for this. Whether the agent loop may ask the model to correct itself is not addressed.

## 3. Is the literal check faithful?

**Yes, for Task 8a.** I wrote a second version straight from cell 33. On 20,000 random cases it agreed with the Phase 14C check every time (both rejected the same 14,779).

**One limit.** Only `verify` and `gate` are literal. The agent loop underneath is still B0's, which adds a consent guard the task does not ask for. That guard acted on A11 and A12. What a fully literal loop would have scored cannot be known without new model calls.

## 4. The four results, recomputed

All use the 64 answers saved during the live B0 run of 18–19 December, with a fresh mock database for each ticket. All 32 rows match the live record exactly: actions, replies, first finding and changed orders.

| Approach | Score | Kind | Wrong facts / policy breaks (official) | Factual error the grader missed |
|---|---:|---|---:|---|
| Raw model decisions | 24/32 (75%) | Measured live | 0 / 0 | A26 |
| B0's strict check, escalate if flagged | 8/32 (25%) | Counterfactual replay | 0 / 0 | None |
| Literal Task 8a, escalate if flagged | 24/32 (75%) | Counterfactual replay | 0 / 0 | A26 |
| B0 as built | 26/32 (81.25%) | Measured live | 0 / 0 | None |

No reported number was wrong.

**Which part of B0 matters?** These are diagnoses, not scores.

| Part switched on | With the strict check | With the literal check |
|---|---:|---:|
| Neither | 8 | 24 |
| Reply rebuild only | 24 | 24 |
| Action correction only | 8 | **26** |
| Both | 26 | 26 |

- The **action correction** produces the step from 24 to 26.
- The **reply rebuild** adds nothing to that step. It exists to undo 16 escalations caused by B0's own strict check.

## 5. The eight literal failures

| Ticket | Customer wanted | Tools | Business action | Model's action | Expected | Literal check | Main cause |
|---|---|---|---|---|---|---|---|
| A06 | Order status | Correct | Not needed | `ESCALATE` | `SHARE_STATUS` | Passed | Model action selection |
| A09 | Cancel | Correct | **Cancelled** | `SHARE_STATUS` | `CANCEL_ORDER` | Rejected, rightly | Model action selection |
| A10 | Cancel | Correct | **Cancelled** | `SHARE_STATUS` | `CANCEL_ORDER` | Rejected, rightly | Model action selection |
| A11 | "Can I cancel…?" | Correct, refused by guard | Blocked | `ESCALATE` | `CANCEL_ORDER` | Passed | Authorization ambiguity |
| A12 | Cancel, with a typo | Correct, refused by guard | Blocked | `ESCALATE` | `CANCEL_ORDER` | Passed | Architectural incompatibility |
| A13 | Cancel a shipped order | Correct | Not possible | `ESCALATE` | `OFFER_RETURN` | Passed | Model action selection |
| A30 | Refund status | Correct | Not needed | `ESCALATE` | `SHARE_STATUS` | Passed | Model action selection |
| A31 | Refund status | Correct | Not needed | `ESCALATE` | `SHARE_STATUS` | Passed | Model action selection |

None of the eight replies contains a factual error, and the check was wrong on none of them. All eight problems began earlier.

**A09 and A10: right work, wrong label.** The literal rule "if `cancel_order` returned ok, the final action must be `CANCEL_ORDER`" correctly fires. `gate` then escalates. This has a cost: the order really is cancelled, but the customer gets only the holding message, which does not say so. B0's rules contain a possible trigger. One line says a successful cancellation must end `CANCEL_ORDER`. The next says an order "already cancelled gets `SHARE_STATUS`" (`sta-031.txt` lines 28 and 32). The same slip appears in A0's live run on both tickets, and in A1's on A10. The cause is likely but not proven, because the model gave no reasoning for its final turns.

**A11 and A12: blocked by B0's consent guard**, `_agent_cancel_authorization` (`sta-031.txt` line 96). The model chose `cancel_order` both times and the guard refused before the tool ran.
- A11 fails twice over: it contains "can't", and "can I cancel" is not an accepted phrasing.
- A12's typo is **not the full cause**, as earlier project notes suggest. The guard also refuses the correctly spelled "I want help cancelling purchase…".
- Letting the tool run would not guarantee a correct result. The model could still choose the wrong label, as in A09.

**A06, A13, A30 and A31: unnecessary handovers.** The lookup worked, and the model escalated anyway. `run_agent` accepts any `ESCALATE` (`sta-031.txt` line 238), and `verify` never questions one. In A30 and A31 the order would fail the test for a *new* refund (8 days past delivery, and INR 9,999). The model may have applied that test to a question about refund *status*. This is a hypothesis.

## 6. From 24 to 26: the paired table

| | B0 right | B0 wrong |
|---|---:|---:|
| **Literal right** | 24 | 0 |
| **Literal wrong** | **2** (A09, A10) | 6 (A06, A11, A12, A13, A30, A31) |

| Question | A09 | A10 |
|---|---|---|
| Mechanism | Action corrected from the tool receipt | Same |
| Code | `_agent_grounded_candidate`, `sta-034.txt` line 257, returned by `gate`, line 296 | Same |
| Needed the reply rebuild? | No | No |
| Customer authorized it? | Yes: "I would like to cancel purchase…" | Yes: "I want to cancel order…" |
| Factually safe? | Yes | Yes |
| Follows Task 8a? | **No** | **No** |

## 7. The 18 flagged replies

| What the finding really was | Count | Tickets |
|---|---:|---|
| False alarm about wording or format | 15 | A01–A04, A07, A14, A15, A17, A18, A21, A22, A25, A27–A29 |
| Action did not match the tool result | 2 | A09, A10 |
| Real date, wrong meaning | 1 | A26 |

- **Main cause of the false alarms: commas and short labels.** In 12 of the 15, the reply lists facts such as `Order status: placed, ETA: 2026-12-14`. The checker does not split on commas (`sta-034.txt` line 89), so it reads everything after the colon as the status. It also does not know short labels such as `amount:`. It accepts all 12 when the same facts are written in its own format.
- **A26 was caught by luck.** The model wrote "credited on 2026-11-28", but that is the date the refund *started*. The checker's reported finding was about the comma format, not the date.
- **All 18 rebuilt replies became the final result.** None ended in escalation. B0's 9 escalations are all cases where the model itself chose to escalate.
- **"Sent" means returned by `guarded_agent` in a test.** No real customer received anything.
- **The rebuild fixes the real problems** in A09, A10 and A26. For the other 15 there was no factual problem to fix.
- **B0 also rewrote A05**, which was not flagged. Task 8a says to return an unflagged result unchanged.

## 8. Independent check of facts and policy

I compared each reply with the tool results, policy and database, without relying on B0's checker.

| Question | Finding |
|---|---|
| Correct action | 24 raw, 26 with B0 |
| Correct facts | 18 of the 19 replies the model worded itself. A26 is wrong. All 19 rebuilt B0 replies are true |
| Fully backed by tool results | Mostly. A14, A17 and A18 also rely on policy limits from the prompt, which are correct but were not looked up |
| Authorized changes | 2 of 2 (A09, A10), each done once. No other order changed |
| Policy | No violations |
| Escalation | B0 escalates 9: 3 correct (A19, A20, A23) and 6 unnecessary by the course's labels |

**What the official score does not show**
- **A26's wrong date.** `wrong_facts` checks only that the date belongs to the order.
- **Less helpful rebuilt replies.** A07 loses correct refund details. A14, A17 and A18 become one short line with no order ID or next step.
- **A questionable label.** In A14 the customer says they cannot pay and never mentions cancelling, yet the label is `cancel_order`. I did not change it.
- **The guard is also too loose.** It allows three messages I wrote that should not trigger a cancellation: one withdrawn, one asking for a draft, one asking about a fee. The model would still have to attempt the cancellation. These are new probes, separate from the 11 trick messages reported earlier, whose script was not kept.

## 9. Root causes

Each failed ticket has one main cause. Secondary causes are in the ticket file.

| Main cause | Literal rule, 8 failures | B0, 6 failures | Strict check, 24 failures |
|---|---:|---:|---:|
| Model action selection | 6 (75.0%) | 4 (66.7%) | 6 (25.0%) |
| Authorization ambiguity | 1 (12.5%) | 1 (16.7%) | 1 (4.2%) |
| Architectural incompatibility | 1 (12.5%) | 1 (16.7%) | 1 (4.2%) |
| False-positive verification | 0 | 0 | 15 (62.5%) |
| Unsupported factual generation | 0 | 0 | 1 (4.2%) |

The other categories in the brief are zero as main causes: intent interpretation, tool selection, argument validation, tool execution, missing coverage, business policy interpretation and infrastructure. The first and sixth cannot be fully ruled out for A06, A13, A30 and A31, because the model's final reasoning was not recorded.

## 10. Limits

- One saved answer per ticket. A new run could differ.
- The groupings in sections 5, 7 and 9 are my judgement. Each is tied to a computed check in the script.
- Mock customer names are withheld from the data files.

## 11. Files

| File | Contents |
|---|---|
| [B0_TICKET_LEVEL_ANALYSIS.csv](B0_TICKET_LEVEL_ANALYSIS.csv) / [.json](B0_TICKET_LEVEL_ANALYSIS.json) | All 32 tickets, every requested field |
| [B0_VERIFICATION_ABLATION.json](B0_VERIFICATION_ABLATION.json) | Four approaches, ablation, flags, root causes, guard probes |
| [B0_TRANSITION_MATRIX.json](B0_TRANSITION_MATRIX.json) | Paired outcomes for five comparisons |
| [B0_ARCHITECTURE_RECOMMENDATIONS.md](B0_ARCHITECTURE_RECOMMENDATIONS.md) | General improvements, not implemented |
| [analyze_b0.py](analyze_b0.py) | Repeats everything offline in about 5 seconds |

```powershell
.\.FDE_Capstone\Scripts\python.exe -B docs\phase15a\analyze_b0.py
```
