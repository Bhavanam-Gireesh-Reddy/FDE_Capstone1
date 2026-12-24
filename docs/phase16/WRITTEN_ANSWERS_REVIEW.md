# Written answers for your review

**Status:** you approved all four changes on 23 December 2026, and they are now in the submission notebook. No code or output changed. "Current answer" below means the text before the change.

| Answer | Numbers | Suggested change |
|---|---|---|
| W1, prompt choice | All correct | One phrase |
| W2, recommendation | All correct | **Rewrite recommended** |
| Closing note | All correct | None |
| Task 8 explanation | All correct | One optional sentence |
| Author name | Missing from the notebook | One line |

All notebook checks passed again afterwards. The author name was then changed to Gireesh Reddy Bhavanam at your request, and the checks passed again. The notebook hash is now `c3a0de3ad54a0b6813ea1fe34bb55f08872987ad2834dcf0ca59d2a1b8b17406`. The earlier version is kept in `submission/phase14c/`.

## W1: which prompt won

**Current answer**

> All three prompts tied at 28 of 30 correct (93.33%), so the official fewer-tokens tie-break selected v1-zero. It used 476.53 tokens per ticket and cost an estimated $0.0902 per 1,000 tickets, compared with 694.47 and $0.1273 for few-shot and 518.93 and $0.1000 for CoT. The additional tokens bought no measured accuracy gain on DEV. The winner recalled only half of the get_refund and delivery_period tickets, where phrasing can blur a new refund request with refund tracking and general delivery time with tracking an existing order. One ticket changes accuracy by 3.33 percentage points on this split, so a difference of one or two tickets would need confirmation on the held-out benchmark.

**Checked:** 28/30 for all three prompts, the tokens and costs for each, 50% recall for `get_refund` and `delivery_period`, and 3.33 points per ticket.

**Problem:** the last phrase suggests using the held-out test set to choose between prompts. The assignment keeps that set for the final score only.

**Suggested change to the last sentence**

> One ticket changes accuracy by 3.33 percentage points on this split, so I would not trust a difference of one or two tickets without more development tickets.

## W2: recommendation to the support lead

**Current answer**

> Use `openai/gpt-oss-20b` (SMALL) to label incoming tickets in production. On the 60-ticket held-out TEST set with the frozen `v1-zero` prompt, SMALL and LARGE (`openai/gpt-oss-120b`) tied at 50/60 (83.33%) accuracy with 0.00% invalid outputs—so neither met the 85% target—and the tie-break selects SMALL at \$0.091393 per 1,000 tickets (\$0.46/day at 5,000 tickets) with 613.3 ms p95 latency, versus \$0.180894 per 1,000 (\$0.90/day) and 1,347.7 ms p95 for LARGE. Across categories they matched on ORDER (87.50%), REFUND (75.00%), SHIPPING (100.00%), and CANCEL (75.00%), while SMALL led on DELIVERY (62.50% vs 50.00%) and LARGE led on OTHER (100.00% vs 91.67%). The main risk of SMALL is slightly weaker out-of-scope (`OTHER`) detection—one missed `OTHER` ticket (`TEST-60`) was routed into an in-scope queue—so I would switch to LARGE or invest in a revised prompt/few-shot check only if a larger evaluation set shows materially higher `OTHER` leakage that costs more in misrouted agent work than LARGE's ~2x token price. For the action-taking agent (`AGENT_MODEL`), we kept LARGE (`openai/gpt-oss-120b`) because multi-step tool orchestration, argument selection, and grounded fact synthesis are harder than single-label routing, and errors there carry higher operational risk—even though the independent verifier remains necessary (revised version, second attempt on the same tickets: 26/32, 81.25% gated, 0 unverified replies, 0 policy violations).

**Checked:** both scores, costs, daily costs, latencies, category results and TEST-60 match the records.

**Problems**

1. **It recommends production use although the target was missed.** A trial with staff checking is easier to defend.
2. **It understates the main risk.** It names one ticket wrongly sent to the agent. The 20B model sent four that belonged elsewhere (TEST-18, 42, 43 and 60). It also sent a refund-tracking ticket down the refund-request path (TEST-27).
3. **It suggests the larger model is safer.** That model also sent four wrong tickets to the agent (TEST-18, 41, 42 and 43).
4. **"We kept LARGE" sounds like a tested choice.** The assignment sets the agent model. No smaller agent was measured.
5. **It suggests few-shot prompting,** which gave no gain on your development tickets.
6. **It quotes 26/32 without the Task 8 departure.**

**Suggested replacement (6 sentences, the assignment's limit)**

> Use `openai/gpt-oss-20b` (SMALL) to label tickets, but begin with a trial in which staff check its labels, because neither model met the 85% target. On 60 held-out tickets with the frozen `v1-zero` prompt, both models scored 50/60 (83.33%) with no invalid outputs, so cost decided: SMALL costs \$0.091 per 1,000 tickets (\$0.46 a day at 5,000 tickets) with a 613.3 ms p95, and `openai/gpt-oss-120b` (LARGE) costs \$0.181 (\$0.90 a day) with 1,347.7 ms. SMALL did better on DELIVERY (62.50% against 50.00%), LARGE did better on OTHER (100.00% against 91.67%), and the other four categories were equal. The main risk is a wrong label that starts the wrong agent workflow: each model sent the agent four tickets that belonged elsewhere, and SMALL also confused one refund-tracking ticket with a new refund request. I would switch to LARGE only if a larger test showed that SMALL's mistakes cost more than LARGE's roughly double price. For the agent I used LARGE, as the assignment sets, and did not test SMALL; its replies still need checking, because the revised agent's 26/32 (81.25%) was a second attempt on the same tickets with a gate that departs from Task 8.

## Closing note

> 1. Both original targets were missed on the first official runs: intent accuracy was 50/60 (83.3%) for both models against 85%, and the agent scored 11/32 (34.4%) against 80%. The ❌ above is the first one. Next I would write clearer label boundaries for `place_order`, `delivery_period` and `track_refund`, and test them on new development tickets, not on TEST again.
> 2. The agent line above shows 26/32 (81.3%). That is a second attempt on the same tickets, and it relies on a gate that departs from Task 8, as explained there. All six misses were sent to a human when they did not need to be. Next I would fix the unauthorised cancellations described after Task 8, then test on new orders.
> 3. This final run used 0 new Groq tokens on either model. The saved answers it read originally cost 94,035 SMALL and 185,892 LARGE tokens, counting repeats and the A0 replay.
> 4. The live calls behind the results above were spread over several days (15 to 20 December) because of the daily limits. The DEV latency figures include waiting time from my own rate limiter, so the TEST latencies are the ones to compare.

**Checked:** both missed targets, all six agent misses ending with a person, zero new tokens, 94,035 and 185,892 original tokens, the dates and the latency remark. The token figures match the notebook's own output. The length fits the 3 to 5 lines asked for.

**No change needed.** The dates cover the results shown in the notebook. The A1 run on 23 December is described separately under Task 8.

## Task 8 explanation

> **How to read this score**
>
> - **It is a second attempt.** My first version scored 11/32 (34.4%) after the gate. I then changed the agent's
>   instructions, the reply step and the checks, and ran the same 32 tickets again. The score above comes from that revised version, so it is not
>   independent evidence. A fair check needs new tickets.
> - **It does not follow Task 8's gate rule, and the score depends on that.** The task says a flagged reply is escalated and a
>   clean one is returned unchanged. My `gate` instead rebuilds the reply from the tool results, sometimes corrects the action
>   too, and checks the rebuilt version. The cell above shows the effect: every flagged reply was rebuilt and sent.
> - **What the task's own rule would give.** Escalating every flagged reply gives the lower score printed above, because my checks
>   are strict about wording. With only the checks listed in Task 8, the same saved answers score 24/32 (75%), which misses the
>   80% target. That last figure comes from a separate offline check, not from a cell here.
> - **The happy-path test in Task 12 also depends on the rebuild.** The model's own reply there left out the order id.
> - **A known weakness.** In a separate offline test with 11 trick messages, this version made 3 cancellations in the mock
>   database that the customer had not authorised. The score above does not show this, because those messages are not among the
>   32 tickets. I would fix it before any real use.
> - **I also tried a stricter version, and it scored far lower.** On 23 December I ran another version (A1) once, live, on the same
>   32 tickets. It does escalate every flagged reply, as Task 8 asks. It scored 7/32 (21.9%) and failed the happy-path test. The
>   model chose the right action on 26 tickets, but A1's checks blocked 19 of those replies. By my own reading, 8 of the 19 were
>   fully accurate and 6 had real date mistakes that the grader's helpers do not catch. A1 made no unauthorised cancellations on the
>   11 trick messages. I chose the version above after seeing both scores. The A1 run is not replayed here, so none of its figures
>   come from the cells in this notebook.

**Checked:** every figure matches the root cause analysis and the A1 record.

**Optional addition,** at the end of the point about the task's own rule:

> Those checks also miss one real mistake: on A26 the model gave a refund's start date as its credit date. My rebuilt reply corrects it.

## Author name

Your name is in the submission README and will be in the ZIP name, but not in the notebook. **Suggested first line of the "How this notebook was run" cell,** which is your own cell:

> **Author:** Gireesh Reddy Bhavanam

## Before you submit

These answers count as your own work. Read them once more in the notebook. If you change any wording, the ZIP must be built again.
