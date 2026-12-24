# Phase 5 compatibility decisions before implementation

The official Task 7/8 interfaces remain unchanged. This phase implements Task 7a,
Task 7b and Task 8a offline. It prepares the A01/A10/A16 demo as an uncalled function;
Task 8b's 32-ticket evaluation and AGENT_REPORT are not implemented.

The latest user request explicitly authorizes the previously proposed argument,
target-binding and pre-execution consent enhancements. There is no known conflict
with the official reference contract: controller messages and AgentResult retain
their prescribed shapes, and injected callers keep their original signatures.

| Compatible enhancement | Scope / trade-off |
|---|---|
| Strict internal argument schemas | One required string argument per tool, exact KRT ID pattern, no unexpected arguments. Unknown policy topics still reach the official tool and list valid topics. AgentResult itself keeps the official permissive extra-field behavior. |
| Local request context | Derive one target ID and conservative cancellation permission from the original ticket inside run_agent. No new public argument, global cross-request context, classifier authorization or gold-label lookup. Bind every order command to that ID. |
| Original-request cancellation check | Recognize explicit imperative/personal cancellation requests. Reject negation, conditional/ambiguous or conflicting requests, quoted instructions and multiple targets before mutation. Unsupported phrasing escalates conservatively; this is not production authentication or a general language-proof system. |
| State-changing preconditions | Successful same-target lookup, explicit original-text authorization and observed placed/packed eligibility precede cancel_order. The unchanged tool rechecks current DB state immediately before mutation. No blind tool retry. |
| Absolute six-step bound | max_steps can reduce the loop budget; it cannot exceed the prescribed six controller calls. Recovery consumes the same budget. |
| Independent typed fact evidence | Use only successful recognized business observations; error messages and human-handoff reasons cannot establish facts. Keep flat official observation dictionaries. Integer amount fields and observed policy currency amounts are evidence; incidental ID digits are not. |
| Additional policy checks | Reject ineligible OFFER_RETURN, unsupported cancellation wording and completed-payment claims under START_REFUND. Reject malformed-length IDs and fractional currency outside the official integer-amount contract. No generic shipped/delivered wording filter is introduced. |

Cancellation is a mock mutation and cannot be rolled back by a response gate. If a
later response fails verification, gate preserves execution evidence and escalates;
it does not invent compensation. START_REFUND remains eligibility, not execution.

The attachment's quota numbers are stale. The previous audit already corrected
daily settlement; the latest state is 85 cache responses and DEV 30/30,30/30,5/30.
No quota limits or retry reserves are weakened. Current admission still needs three
request slots while only two remain. Phase 5 can proceed completely offline.
