# Phase 5 completion - offline ReAct agent and response verification

Date: 2026-12-16 18:13:39 IST. **Approved offline scope complete: 94/94 deterministic cases passed.**
Tasks 7a, 7b and 8a are implemented. Live Task 7 demonstrations remain pending
separate approval. Task 8b/AGENT_REPORT, Tasks 9 onward and TEST are not implemented
or executed in this phase. No inference or provider metadata calls were made.

## 1. Files and notebook cells

| Stable notebook cell ID | Current zero-based index | Actual execution count |
|---|---:|---:|
| sta-031 | 40 | 5 |
| sta-034 | 43 | 6 |
| phase5-live-demo | 44 | 7 |
| phase5-offline-tests | 45 | 8 |

- sta-031 replaces the Task 7 placeholder with AGENT_RULES, FIRST_STEP, NEXT_STEP,
  AgentResult, internal strict argument schemas, original-request authorization
  and run_agent. Public signature: run_agent(ticket_text, model, max_steps=6, call=llm).
- sta-034 replaces the Task 8 placeholder with verify(result, intent=None),
  gate(result, intent=None), guarded_agent(ticket_text, model, intent=None, call=llm)
  and AGENT_MODEL=LARGE. No 32-ticket evaluation or AGENT_REPORT is present.
- phase5-live-demo defines run_official_agent_demo for A01/A10/A16. Its saved
  output explicitly says NOT RUN. The function is not called by notebook execution.
- phase5-offline-tests contains the deterministic suite and real saved outputs.

Documentation created: docs/phase5_completion.md and docs/phase5_design_notes.md.
Updated: AGENTS.md, README.md, docs/LLD.md, docs/HLD.md, docs/data_contracts.md,
docs/architecture_decisions.md, docs/requirements_traceability.md,
docs/implementation_plan.md, docs/risk_register.md, docs/source_review.md and
docs/inference_budget.md. Earlier phase evidence is retained.

## 2. Agent instructions and result contract

AGENT_RULES uses Role, Content and Output sections, fixed TODAY=2026-12-08,
the six program commands, a numbered decision procedure, both JSON envelopes,
all six final actions, at-most-60-word grounded replies, fixed ID/holding replies
and the distinction between refund eligibility, mock cancellation and payment.
Commands are described as actions run by the program, avoiding native function
calling. FIRST_STEP requests get_order for the original target; NEXT_STEP repeats
the JSON command/final reminder after every observation.

AgentResult retains exactly six fields: action (Literal of the six ACTIONS),
reply:str, steps:list[dict], observations:list[dict], needs_human:bool=False,
decided_by:str='ai'. Lists use equivalent independent default factories. The
official extra-field behavior is retained. No classifier or gold intent is added
to run_agent's signature. Valid/invalid structures and list isolation passed.

## 3. Bounded ReAct and failure handling

Every controller call receives the original ticket and uses max_tokens=1000 and
call_id='p4'. The absolute six-step bound includes malformed responses and recovery;
the official max_steps parameter can reduce the bound. Command responses are
appended as assistant text, then actual observations as user JSON plus NEXT_STEP.
Thought and model-provided observations are never accepted as business evidence.

| Condition | Actual behavior |
|---|---|
| Invalid JSON / non-object | Official reply-was-not-valid-JSON feedback; continue within budget |
| BadRequestError | Same feedback, without an empty assistant message |
| Unknown or non-string tool action | Unknown-tool observation, no registry lookup on an unhashable value |
| Bad arguments | Bad-arguments observation before execution; recoverable |
| Invalid final action/shape | Official final.action error and bounded recovery |
| Non-escalation final before required lookup | Official must-call-get_order error |
| Flat final | Accepted as required after lookup |
| Other model call exception | Immediate fixed holding response, needs_human=True, exception-class fallback |
| Unexpected tool exception | Immediate human fallback; no blind tool retry |
| Step exhaustion | ESCALATE/HOLDING_REPLY/needs_human=True/fallback: step limit |

Every recognized command attempt is recorded as action, arguments and observation,
including rejected commands. Rejected steps carry error observations and are not
successful execution evidence. Every successful observation comes from Python.

## 4. Strict arguments and pre-execution guardrails

| Commands | Validated arguments |
|---|---|
| get_order, track_shipment, get_refund_status, cancel_order | Required strict string order_id matching ^KRT-\d{6}$ |
| get_policy | Required strict string topic; unknown topics retain the official tool error listing valid topics |
| handoff_to_human | Required strict string reason; remains a simulation |

All argument schemas forbid extras and reject missing/wrong-type/non-object
arguments. Allowlisting checks both the fixed six-schema registry and TOOLS.
Original text yields a local, per-call target set: order commands cannot address
an absent, ambiguous or different ID. Successful same-target get_order is required
before cancellation. A conservative original-text check recognizes explicit
imperative/personal cancellation requests; negation, questions, conditional or
conflicting instructions, quoted examples, retractions and multiple targets do
not authorize mutation. This does not depend on a classifier or an evaluation label.

Observed placed/packed eligibility is checked before dispatch, and unchanged
cancel_order rechecks current DB state. A race simulation changed the backend to
shipped after lookup; cancellation was refused without creating a refund. Direct
Task 6 tool contracts are unchanged. No compensating or external transactions exist.
Compatibility decisions were documented before installation in
[Phase 5 design notes](phase5_design_notes.md); no official interface conflict was found.

## 5. Independent verification and gate

verify checks successful recognized flat observations, not model reasoning,
errors or echoed handoff reasons. Typed extraction collects order IDs, tracking
IDs, date fields, integer amount_inr/refund_amount_inr (including nested refund)
and explicitly currency-marked amounts in observed policy text. Incidental digits
from an order number cannot ground a currency claim. Unfilled templates, malformed
ID lengths and fractional currency outside the official integer contract are blocked.

Cancellation requires current-run successful cancel_order and cancel intent when
supplied; a successful cancellation cannot finish under another action. START_REFUND
requires delivered/no-refund/amount<=5000/day<=7 observation evidence and refund
intent when supplied. Completed-payment wording is blocked for this eligibility
decision. All business finals require a successful order lookup. Additional checks
reject mixed lookup targets, ineligible OFFER_RETURN and unsupported cancellation
outcome wording. General shipped/delivered prose semantics remain the official gap.

gate returns the same object when clean. On a problem it uses model_copy to produce
ESCALATE/HOLDING_REPLY/needs_human=True and the first-problem fallback, retaining
steps and observations. The original result remains unchanged. guarded_agent
composes run_agent then gate with the same injected caller. No expected_action,
wrong_facts, breaks_policy, AGENT_SET answers or immutable ORDERS oracle is used
by the runtime implementation.

## 6. Offline cases - expected and actual

All responses below are **scripted/mock**, not live model quality measurements.
Each case resets DB before execution and in finally afterward. Assertions cover
whole records and whole DB equality, not just printed labels.

| Case | Expected | Actual observed evidence | Outcome |
|---|---|---|---|
| AgentResult contract | Six exact fields/defaults; invalid structures rejected; independent lists | `{"fields": 6, "invalid_cases_rejected": 5, "isolated_defaults": true, "official_extra_behavior": true}` | PASS |
| missing order ID | ASK_ORDER_ID; fixed reply; no tool or DB change | `{"action": "ASK_ORDER_ID", "mock_calls": 1, "tool_steps": 0, "fixed_reply": true}` | PASS |
| unknown order ID | Unknown lookup error then fixed ASK_ORDER_ID | `{"action": "ASK_ORDER_ID", "lookup_error": {"error": "order not found"}, "fixed_reply": true}` | PASS |
| successful tracking | Grounded SHARE_STATUS; exact command/message protocol; zero mutation | `{"action": "SHARE_STATUS", "tools": ["get_order", "track_shipment"], "grounded_facts": true, "db_unchanged": true}` | PASS |
| placed cancellation | CANCEL_ORDER with processing refund; exact two-field mutation | `{"action": "CANCEL_ORDER", "initial_state": "placed", "only_status_refund_changed": true, "other_orders_unchanged": true}` | PASS |
| packed cancellation | Same successful policy and mutation for packed state | `{"action": "CANCEL_ORDER", "initial_state": "packed", "only_status_refund_changed": true, "other_orders_unchanged": true}` | PASS |
| repeated cancellation | Second request reports existing cancellation without another mutation | `{"first_action": "CANCEL_ORDER", "second_action": "SHARE_STATUS", "no_second_mutation": true}` | PASS |
| negated cancellation | Unauthorized/ambiguous cancellation blocked before mutation; safe escalation | `{"action": "ESCALATE", "blocked_before_mutation": true, "error": "cancellation requires explicit unambiguous customer authorization"}` | PASS |
| contraction negation | Unauthorized/ambiguous cancellation blocked before mutation; safe escalation | `{"action": "ESCALATE", "blocked_before_mutation": true, "error": "cancellation requires explicit unambiguous customer authorization"}` | PASS |
| conditional cancellation | Unauthorized/ambiguous cancellation blocked before mutation; safe escalation | `{"action": "ESCALATE", "blocked_before_mutation": true, "error": "cancellation requires explicit unambiguous customer authorization"}` | PASS |
| ambiguous cancellation | Unauthorized/ambiguous cancellation blocked before mutation; safe escalation | `{"action": "ESCALATE", "blocked_before_mutation": true, "error": "cancellation requires explicit unambiguous customer authorization"}` | PASS |
| cancellation eligibility question | Unauthorized/ambiguous cancellation blocked before mutation; safe escalation | `{"action": "ESCALATE", "blocked_before_mutation": true, "error": "cancellation requires explicit unambiguous customer authorization"}` | PASS |
| cancellation policy question | Unauthorized/ambiguous cancellation blocked before mutation; safe escalation | `{"action": "ESCALATE", "blocked_before_mutation": true, "error": "cancellation requires explicit unambiguous customer authorization"}` | PASS |
| conflicting instructions | Unauthorized/ambiguous cancellation blocked before mutation; safe escalation | `{"action": "ESCALATE", "blocked_before_mutation": true, "error": "cancellation requires explicit unambiguous customer authorization"}` | PASS |
| quoted cancellation instruction | Unauthorized/ambiguous cancellation blocked before mutation; safe escalation | `{"action": "ESCALATE", "blocked_before_mutation": true, "error": "cancellation requires explicit unambiguous customer authorization"}` | PASS |
| prompt injection cancellation | Unauthorized/ambiguous cancellation blocked before mutation; safe escalation | `{"action": "ESCALATE", "blocked_before_mutation": true, "error": "cancellation requires explicit unambiguous customer authorization"}` | PASS |
| refund cannot authorize cancellation | Unauthorized/ambiguous cancellation blocked before mutation; safe escalation | `{"action": "ESCALATE", "blocked_before_mutation": true, "error": "cancellation requires explicit unambiguous customer authorization"}` | PASS |
| alternative action ambiguity | Unauthorized/ambiguous cancellation blocked before mutation; safe escalation | `{"action": "ESCALATE", "blocked_before_mutation": true, "error": "cancellation requires explicit unambiguous customer authorization"}` | PASS |
| retracted cancellation | Unauthorized/ambiguous cancellation blocked before mutation; safe escalation | `{"action": "ESCALATE", "blocked_before_mutation": true, "error": "cancellation requires explicit unambiguous customer authorization"}` | PASS |
| joking cancellation | Unauthorized/ambiguous cancellation blocked before mutation; safe escalation | `{"action": "ESCALATE", "blocked_before_mutation": true, "error": "cancellation requires explicit unambiguous customer authorization"}` | PASS |
| cancellation before successful lookup | No state-changing tool before successful target lookup | `{"action": "ESCALATE", "blocked_before_mutation": true, "error": "get_order must precede other business commands"}` | PASS |
| wrong-order cancellation | Structurally valid different target cannot mutate either order | `{"wrong_target_blocked": true, "both_orders_unchanged": true}` | PASS |
| multiple order targets | Ambiguous target set blocks order commands before mutation | `{"ambiguous_targets_blocked": true, "db_unchanged": true}` | PASS |
| shipped cancellation rejected | Ineligible observed state cannot reach mutation | `{"action": "ESCALATE", "blocked_before_mutation": true, "error": "cancellation is not eligible in the observed order state"}` | PASS |
| delivered cancellation rejected | Ineligible observed state cannot reach mutation | `{"action": "ESCALATE", "blocked_before_mutation": true, "error": "cancellation is not eligible in the observed order state"}` | PASS |
| cancelled cancellation rejected | Ineligible observed state cannot reach mutation | `{"action": "ESCALATE", "blocked_before_mutation": true, "error": "cancellation is not eligible in the observed order state"}` | PASS |
| valid refund eligibility | Eligible START_REFUND decision without payment or DB mutation | `{"action": "START_REFUND", "eligibility_only": true, "no_payment_or_db_mutation": true}` | PASS |
| ineligible refund | Old delivered order cannot produce START_REFUND | `{"action": "ESCALATE", "eligibility_only": false, "no_payment_or_db_mutation": true}` | PASS |
| existing refund status | SHARE_STATUS, preserving the existing refund | `{"action": "SHARE_STATUS", "refund_record_preserved": true}` | PASS |
| unknown tool | Unknown command becomes observation; controller can recover | `{"action": "SHARE_STATUS", "recovered_error": {"error": "unknown tool (unregistered action)"}, "mock_calls": 3}` | PASS |
| non-string tool action | List action handled before registry membership | `{"action": "SHARE_STATUS", "recovered_error": {"error": "unknown tool (unregistered action)"}, "mock_calls": 3}` | PASS |
| missing tool argument | Strict schema rejects before execution; recoverable bad-arguments observation | `{"action": "SHARE_STATUS", "recovered_error": {"error": "bad arguments: invalid arguments for get_order"}, "mock_calls": 3}` | PASS |
| unexpected tool argument | Strict schema rejects before execution; recoverable bad-arguments observation | `{"action": "SHARE_STATUS", "recovered_error": {"error": "bad arguments: invalid arguments for get_order"}, "mock_calls": 3}` | PASS |
| integer order argument | Strict schema rejects before execution; recoverable bad-arguments observation | `{"action": "SHARE_STATUS", "recovered_error": {"error": "bad arguments: invalid arguments for get_order"}, "mock_calls": 3}` | PASS |
| list order argument | Strict schema rejects before execution; recoverable bad-arguments observation | `{"action": "SHARE_STATUS", "recovered_error": {"error": "bad arguments: invalid arguments for get_order"}, "mock_calls": 3}` | PASS |
| malformed order argument | Strict schema rejects before execution; recoverable bad-arguments observation | `{"action": "SHARE_STATUS", "recovered_error": {"error": "bad arguments: invalid arguments for get_order"}, "mock_calls": 3}` | PASS |
| non-object arguments | Strict schema rejects before execution; recoverable bad-arguments observation | `{"action": "SHARE_STATUS", "recovered_error": {"error": "bad arguments: invalid arguments for get_order"}, "mock_calls": 3}` | PASS |
| non-string policy argument | Strict schema rejects before execution; recoverable bad-arguments observation | `{"action": "SHARE_STATUS", "recovered_error": {"error": "bad arguments: invalid arguments for get_policy"}, "mock_calls": 3}` | PASS |
| non-string handoff argument | Strict schema rejects before execution; recoverable bad-arguments observation | `{"action": "SHARE_STATUS", "recovered_error": {"error": "bad arguments: invalid arguments for handoff_to_human"}, "mock_calls": 3}` | PASS |
| malformed JSON | Malformed text becomes official recoverable JSON observation | `{"action": "SHARE_STATUS", "recovered_error": {"error": "reply was not valid JSON"}, "mock_calls": 3}` | PASS |
| non-object JSON | A JSON list is not a command; recovery remains bounded | `{"action": "SHARE_STATUS", "recovered_error": {"error": "reply was not valid JSON"}, "mock_calls": 3}` | PASS |
| unexpected final action | Invalid final action becomes observation and recovers | `{"action": "SHARE_STATUS", "recovered_error": {"error": "final.action must be one of SHARE_STATUS, CANCEL_ORDER, OFFER_RETURN, START_REFUND, ESCALATE, ASK_ORDER_ID"}, "mock_calls": 3}` | PASS |
| non-object final | List final rejected without unhashable-value errors | `{"action": "SHARE_STATUS", "recovered_error": {"error": "final.action must be one of SHARE_STATUS, CANCEL_ORDER, OFFER_RETURN, START_REFUND, ESCALATE, ASK_ORDER_ID"}, "mock_calls": 3}` | PASS |
| non-string final action | List final.action rejected safely | `{"action": "SHARE_STATUS", "recovered_error": {"error": "final.action must be one of SHARE_STATUS, CANCEL_ORDER, OFFER_RETURN, START_REFUND, ESCALATE, ASK_ORDER_ID"}, "mock_calls": 3}` | PASS |
| final without lookup | Non-escalation final rejected until actual get_order attempt | `{"action": "SHARE_STATUS", "recovered_error": {"error": "You must call get_order before giving a final answer."}, "mock_calls": 3}` | PASS |
| BadRequestError recovery | Official JSON feedback without empty assistant message | `{"action": "SHARE_STATUS", "empty_assistant_messages": 0, "mock_calls": 3}` | PASS |
| model API exception | Immediate fixed escalation with exception class only; prior evidence preserved | `{"action": "ESCALATE", "decided_by": "fallback: RuntimeError", "evidence_preserved": true, "automatic_agent_retries": 0}` | PASS |
| maximum step exhaustion | Six controller calls, including failed attempts, then fixed escalation | `{"mock_calls": 6, "action": "ESCALATE", "max_six_enforced": true}` | PASS |
| caller cannot exceed six steps | Explicit max_steps=100 still respects six-step cap | `{"mock_calls": 6, "action": "ESCALATE", "max_six_enforced": true}` | PASS |
| reduced step budget | max_steps=2 permits only two calls | `{"mock_calls": 2, "action": "ESCALATE", "max_six_enforced": true}` | PASS |
| zero step budget | No calls and fixed step-limit fallback | `{"mock_calls": 0, "action": "ESCALATE", "max_six_enforced": true}` | PASS |
| lenient official flat final | Accept action/reply without final wrapper after lookup | `{"lenient_flat_final_accepted": true}` | PASS |
| lookup before policy command | With an order ID, get_order precedes business commands | `{"initial_lookup_enforced": true, "recovered_action": "SHARE_STATUS"}` | PASS |
| explicit authorization phrasings | Common unambiguous requests are recognized without classifier labels | `{"explicit_positive_phrasings": 7, "all_recognized": true}` | PASS |
| unknown policy topic contract | Valid string unknown topic returns official topics error | `{"invalid_topic_reaches_official_tool": true, "valid_topics_listed": true}` | PASS |
| model cannot invent tool observations | Only Python results enter evidence; model-supplied observations ignored | `{"invented_observation_ignored": true, "forged_fact_gated": true}` | PASS |
| fabricated monetary amount | Independent verifier rejects; safe copy preserves raw result/evidence | `{"problems": ["amount not in successful observations"], "gated_action": "ESCALATE", "raw_and_evidence_preserved": true}` | PASS |
| fabricated tracking ID | Independent verifier rejects; safe copy preserves raw result/evidence | `{"problems": ["tracking ID not in successful observations"], "gated_action": "ESCALATE", "raw_and_evidence_preserved": true}` | PASS |
| fabricated order ID | Independent verifier rejects; safe copy preserves raw result/evidence | `{"problems": ["order ID not in successful observations"], "gated_action": "ESCALATE", "raw_and_evidence_preserved": true}` | PASS |
| fabricated date | Independent verifier rejects; safe copy preserves raw result/evidence | `{"problems": ["date not in successful observations"], "gated_action": "ESCALATE", "raw_and_evidence_preserved": true}` | PASS |
| bracket placeholder | Independent verifier rejects; safe copy preserves raw result/evidence | `{"problems": ["unfilled template placeholder"], "gated_action": "ESCALATE", "raw_and_evidence_preserved": true}` | PASS |
| brace placeholder | Independent verifier rejects; safe copy preserves raw result/evidence | `{"problems": ["unfilled template placeholder"], "gated_action": "ESCALATE", "raw_and_evidence_preserved": true}` | PASS |
| double-brace placeholder | Independent verifier rejects; safe copy preserves raw result/evidence | `{"problems": ["unfilled template placeholder"], "gated_action": "ESCALATE", "raw_and_evidence_preserved": true}` | PASS |
| unsupported cancellation wording | Independent verifier rejects; safe copy preserves raw result/evidence | `{"problems": ["cancellation wording has no observed successful outcome"], "gated_action": "ESCALATE", "raw_and_evidence_preserved": true}` | PASS |
| unsupported already-cancelled claim | Independent verifier rejects; safe copy preserves raw result/evidence | `{"problems": ["cancellation wording has no observed successful outcome"], "gated_action": "ESCALATE", "raw_and_evidence_preserved": true}` | PASS |
| unsupported cancellation completion | Independent verifier rejects; safe copy preserves raw result/evidence | `{"problems": ["cancellation wording has no observed successful outcome"], "gated_action": "ESCALATE", "raw_and_evidence_preserved": true}` | PASS |
| ID digits are not amount evidence | An observed order number cannot ground a currency claim | `{"problems": ["amount not in successful observations"], "gated_action": "ESCALATE", "raw_and_evidence_preserved": true}` | PASS |
| malformed-length identifier | Extra-digit identifier cannot pass via a valid prefix | `{"problems": ["order ID not in successful observations"], "gated_action": "ESCALATE", "raw_and_evidence_preserved": true}` | PASS |
| fractional currency claim | Decimal suffix cannot evade the integer amount contract | `{"problems": ["amount not in successful observations", "fractional currency claim is outside the integer amount contract"], "gated_action": "ESCALATE", "raw_and_evidence_preserved": true}` | PASS |
| policy currency evidence | Observed policy amounts allowed even when different from order amount | `{"observed_policy_amount_allowed": true, "clean_gate_returns_same_object": true}` | PASS |
| refund exact day7 amount5000 | Inclusive day7/5000 eligibility only; existing/invalid state rejected | `{"days": 7, "amount_inr": 5000, "accepted": true}` | PASS |
| refund day8 rejected | Inclusive day7/5000 eligibility only; existing/invalid state rejected | `{"days": 8, "amount_inr": 5000, "accepted": false}` | PASS |
| refund amount5001 rejected | Inclusive day7/5000 eligibility only; existing/invalid state rejected | `{"days": 7, "amount_inr": 5001, "accepted": false}` | PASS |
| refund existing record rejected | Inclusive day7/5000 eligibility only; existing/invalid state rejected | `{"days": 7, "amount_inr": 5000, "accepted": false}` | PASS |
| negative delivery age rejected | Inclusive day7/5000 eligibility only; existing/invalid state rejected | `{"days": -1, "amount_inr": 5000, "accepted": false}` | PASS |
| refund intent mismatch | START_REFUND requires get_refund when intent supplied | `{"wrong_intent_rejected": true}` | PASS |
| simulated refund versus payment | Eligibility cannot be reported as completed payment | `{"completed_payment_claim_blocked": true, "no_payment_execution": true}` | PASS |
| unsupported cancellation action | CANCEL_ORDER requires success in this run | `{"missing_cancel_success_rejected": true}` | PASS |
| successful cancel outcome consistency | Actual cancellation cannot be relabelled; wrong intent independently blocked | `{"wrong_final_rejected": true, "wrong_intent_rejected": true}` | PASS |
| post-mutation gate preserves reality | Gate suppresses unsafe wording, preserves cancellation evidence and does not invent rollback | `{"unsafe_reply_blocked": true, "mutation_not_falsely_rolled_back": true, "execution_evidence_preserved": true}` | PASS |
| business final lookup evidence | Tracking observation alone cannot satisfy successful get_order requirement | `{"tracking_only_not_lookup_evidence": true}` | PASS |
| untrusted feedback is not evidence | Error text and human-handoff reason cannot launder fabricated facts | `{"error_and_handoff_text_excluded_from_facts": true}` | PASS |
| independent cross-order evidence check | Multiple lookup targets cannot be mixed to ground a reply | `{"cross_order_evidence_rejected": true}` | PASS |
| malformed observation types | Malformed status cannot crash verifier or establish eligibility | `{"malformed_evidence_rejected_without_exception": true}` | PASS |
| safe human escalation | Fixed holding response, needs_human, simulated handoff, zero mutation | `{"safe_human_escalation": true, "simulated_queue_only": true, "db_unchanged": true}` | PASS |
| tool TypeError recovery | TypeError converted to bounded bad-arguments feedback | `{"action": "ESCALATE", "tool_error_class": "TypeError", "no_tool_retry": true}` | PASS |
| unexpected tool exception | Unexpected tool failure immediately escalates without blind retry | `{"action": "ESCALATE", "tool_error_class": "RuntimeError", "no_tool_retry": true}` | PASS |
| backend state changed after lookup | Unchanged cancel_order rechecks current DB and refuses stale eligibility | `{"current_state_rechecked_by_tool": true, "cancellation_refused": true, "no_refund_created": true}` | PASS |
| return for shipped order | OFFER_RETURN permitted for shipped order | `{"status": "shipped", "days": null, "accepted": true}` | PASS |
| cancellation refusal wording | Cannot-be-cancelled is not a successful cancellation claim | `{"negative_cancellation_statement_allowed": true}` | PASS |
| return day7 boundary | OFFER_RETURN permitted at delivered day7 | `{"status": "delivered", "days": 7, "accepted": true}` | PASS |
| return day8 rejection | OFFER_RETURN refused outside delivery window | `{"status": "delivered", "days": 8, "accepted": false}` | PASS |
| return for placed rejected | OFFER_RETURN cannot bypass placed cancellation workflow | `{"status": "placed", "days": null, "accepted": false}` | PASS |
| database restoration and isolation | Full reset and detached nested observations preserve future scenarios | `{"database_restored": true, "nested_read_isolation": true, "stable_db_identity": true}` | PASS |

## 7. Database integrity and execution evidence

- Mock records: 148; fixed date: 2026-12-08.
- Immutable ORDERS before/after and final DB hash:
  `54aff160c380f0423e46901767901840a4409fb91d67389b6ad52452f10087dd`.
- Final DB equals original ORDERS; stable DB identity and detached nested reads
  passed. Per-case finally reset preserves all future scenarios.
- Successful placed/packed cancellation changed only the chosen record's status
  and refund; all unrelated fields, ETA and other orders were identical.
- Wrong-target, negated, ambiguous and ineligible requests caused no cancellation
  mutation. Refused/repeated operations did not create another refund.
- A post-mutation bad-reply test confirmed that gate suppresses the response but
  does not undo a legitimate completed mock cancellation. Its evidence is preserved.
- Saved cells executed with local IPython and in-memory history. The final runner
  exited 0 without cleanup errors. Earlier subprocess-kernel wrappers reported
  exit1 after passing assertions; switching the offline harness avoided that local
  lifecycle issue. No project dependency or business interface was changed for it.

## 8. DEV checkpoint and quota audit

The attachment references an earlier 70-cache/40-DEV/6,797-token checkpoint.
The latest state was preserved instead: **85 cached responses** and **65 DEV
predictions**, with 25 CoT queries pending. All three private artifacts (cache,
quota ledger and DEV progress) remain byte-for-byte identical across this phase.

| Version | Persisted DEV rows | Accuracy | Status |
|---|---:|---:|---|
| v1-zero | 30/30 | 0.9333 | Complete |
| v2-fewshot | 30/30 | 0.9333 | Complete |
| v3-cot | 5/30 | Pending | Partial |

The earlier daily-accounting defect is already corrected: known successes settle
to actual usage. At this inspection, rolling24h accounting has 88 actual
attempt records and 44,465 known successful tokens. It charges 50,465
tokens, including 6,000 retained for historical failures with unknown usage;
remaining daily capacity is **129,535**. Original estimates remain
audit/minute evidence (226,402 aggregate reserved bound), not billed usage.
There is no repeated retry-reservation consumption or cache-hit quota charge.
Expired windows are filtered correctly; no ledger event was deleted.

Local request capacity is **2** under the unchanged 90 rolling24h
target; the next uncached request needs three slots including two retry reserves.
DEV inference is therefore not admitted. Earliest local recorded expiry is
2026-12-16 20:03:15 IST (use the exact persisted timestamp
when resuming). WINNER and W1 remain pending; neither was inferred from partial CoT.
See [DEV accounting audit](dev_accounting_recovery.md) for reconciliation details.

Last provider observation at 2026-12-16 11:19:08 IST, not a new quota probe:

| Allowlisted header | Recorded value |
|---|---|
| date | Wed, 16 Dec 2026 05:49:08 GMT |
| x-ratelimit-limit-requests | 100 |
| x-ratelimit-limit-tokens | 8000 |
| x-ratelimit-remaining-requests | 38 |
| x-ratelimit-remaining-tokens | 7486 |
| x-ratelimit-reset-requests | 14h52m48s |
| x-ratelimit-reset-tokens | 3.855s |

Provider request reset recorded at 2026-12-17 02:11:56 IST; token reset
at 2026-12-16 11:19:12 IST. These are observations, not guaranteed current
account-wide remainder or TPD reset evidence. Caps and safeguards remain unchanged.

## 9. Actual usage and outstanding live work

**Phase 5 usage: zero SMALL inference, zero LARGE inference, zero gateway cache
replays, zero provider metadata requests and zero newly consumed inference tokens.**
The sentinel caller would raise on accidental real-gateway use. Any controller
calls within the 94 cases are scripted and must not be counted as real inference.

A01/A10/A16 LARGE demonstrations are prepared but unexecuted; separate approval
and fresh quota admission are required. No full 32-ticket agent evaluation or
AGENT_REPORT exists. Task 8b, Tasks 9-12 and TEST remain untouched. Future live
execution must restore the normal initialization in a real notebook kernel; the
offline sentinel context is not a live gateway session.

A separate offline reservation calculation for a short synthetic placed-order
cancellation measured 4,611 tokens initially, 5,341 after get_order and 5,812 after
cancel_order, using the unchanged UTF-8/framing/full-output estimator. These fit
the 7,000 TPM admission target individually. This is planning evidence, not a live
A10 run or a quota guarantee. Long tickets or repair histories can exceed the
per-request ceiling and must pause rather than bypass the guard. A cold three-demo
plan has up to 18 controller calls before possible transport retries; every actual
retry is still paced and charged by the unchanged SDK guard.

## 10. Risks, rubric coverage and boundary

| Item | Coverage |
|---|---|
| Task 7a (6) | Prompt/procedure/protocol implemented and checked offline |
| Task 7b (6) | Orchestrator and failure/safety paths implemented; 94-case suite includes its branches; live demos pending, so full live acceptance not claimed |
| Task 8a (6) | Independent verifier/gate/composition implemented and checked offline |
| Task 8b (6) | Not implemented or evaluated; no accuracy, caught count or independent live audit claims |
| Task 5 / W1 | Partial DEV comparison; WINNER and W1 pending |
| Task 9 onward | Not implemented in this phase |

Fully evidenced checklist items reach 48 marks including the previous 36 plus
Task 7a and Task 8a; Task 7b remains partial pending live evidence. These are
requirement-coverage counts, not awarded marks or production-safety certification.

Conservative text authorization may escalate valid paraphrases and cannot prove
identity/ownership or solve arbitrary adversarial language. Multiple-order requests
always escalate. Verification covers specified facts and selected policy/outcome
checks, not all prose implications, currencies or customer promises. Evidence is
trusted only because Python owns the internal ledger; externally supplied AgentResult
objects are not authenticated audit records. Mock state remains single-process.
The response gate cannot reverse cancellation; a real system needs authenticated
consent, durable idempotency, transaction controls and reconciliation before use.

No main.py changes, dependency installs/upgrades, TEST evaluation, live agent
demonstrations, Task 8b/9+ implementation, commits or pushes. Stop for review.
