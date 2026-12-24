# A1 and B1 engineering design

Both are **unimplemented and unmeasured**. Their only common runtime dependencies should be frozen contracts, read-only policy definitions and equally strict safety primitives. Each track owns its controller instructions, verification changes and version history. Do not give A1 access to the B1 planner or renderer.

## A1 · Model-authored resolution

```mermaid
flowchart TD
  T[Original customer text] --> M[LLM JSON ReAct controller]
  M -->|Command| V[Validate schema, target, consent and state]
  V -->|Allowed| X[Run one registered tool]
  V -->|Denied| O[Typed observation or protocol error]
  X --> O
  O -->|Within six turns| M
  M -->|Model action and model wording| P[Protocol checks]
  P -->|Recoverable protocol error| O
  P -->|Accepted final| F[Independent factual and policy verification]
  F -->|Pass| U[Unchanged model result]
  F -->|Fail| H[Fixed human escalation]
  M -->|Exhaustion or terminal failure| H
```

**Hypothesis A1.1 — clearer instructions improve raw decisions.** Separate trusted role and policy, untrusted customer intent, commands, observation interpretation and output contract. Require the controller to distinguish requested operation, evidence already present, missing prerequisite and completed effects before choosing its next step. Request only the official JSON protocol. Never request or store private reasoning. Use a concise model-authored answer with explicit subjects, units, field names and dates. Measure raw validity, first valid command, redundant reads and raw action correctness.

**A1.2 — evidence-aware generation reduces false claims.** Advise the model to report the latest compatible observation for one subject. A lookup describes state. Only an authorized successful receipt proves a new cancellation. An absent refund, eligibility, initiation, processing and settlement have distinct meanings. Treat a nullable field, omitted field, error and explicit negative as different evidence. Prefer absolute ISO dates to relative promises. Avoid arbitrary extra fields. Measure raw unsupported claims before the safety gate, including correct labels with unsafe wording.

**A1.3 — stronger parsing can reduce false rejection safely.** Validate individual claims against order-bound typed fields. Carry subjects across adjacent clauses only with a single unambiguous referent. Reset scope on subject, event or polarity change. Keep ETA, shipment, delivery and refund initiation separate even when values coincide. Parse amounts only from permitted financial fields or matching policy amounts, with currency and bounds. A relative expression needs a unique supported event and exact calendar equivalence under the fixed date. No inferred completion, invented deadlines or missing-field substitution. Require every official check as well. Reject unparsed material claims. Compare independently adjudicated false positives and unsafe acceptances together.

**A1.4 — bounded recovery.** Preserve the prescribed protocol-error loop and existing guard against unsupported execution. Feedback describes the failed prerequisite only. The model decides whether to ask, select another valid command or escalate. Once a valid substantive final reaches verification, return it unchanged on pass or the required holding escalation on failure. No deterministic relabeling, action hint derived from a gold label, completion based on a receipt alone, generated template answer or extra verifier model call. Fixed missing-ID and fallback replies are the course exceptions. A verified mutation followed by an unusable answer requires an internal discrepancy record for human follow-up and never a repeat write.

## B1 · Evidence-based resolution after ReAct

```mermaid
flowchart TD
  T[Original customer text] --> C[LLM JSON ReAct controller]
  C -->|Command| G[Schema, target, consent and state checks]
  G -->|Allowed| X[One tool execution]
  X --> O[Observation and trusted receipt]
  G -->|Denied| O
  O -->|Bounded continuation| C
  C -->|Raw final| D[Preserve raw result and findings]
  D --> E[Check request binding, provenance and sufficiency]
  E -->|Proven completed effect| R[Receipt reconciliation]
  E -->|Unique supported read decision| R
  E -->|Insufficient, contradictory or unsafe| H[Fixed human escalation]
  R --> B[Construct candidate from typed fields]
  B --> V[Independently verify candidate against original trace]
  V -->|Pass| U[Deliver verified candidate]
  V -->|Fail| H
  C -->|Terminal failure| H
```

**Hypothesis B1.1 — recover unnecessary read-only escalations without inventing evidence.** Use a pure post-controller function with immutable current-run observations. No database handle, model callback, registry, network or writes. A missing read can be requested only by the controller within its existing six turns. No hidden seventh step. Separate a deliberate model abstention on an otherwise clear read from refusal, explicit request for a person, unresolved intent, handoff already made, verification failure, transport fallback or exhausted loop. Never override the latter. Require a single unambiguous text-supported operation, one exact target, successful lookup, compatible current observations and one documented safe outcome. Ambiguous spellings can prompt caution, never supply a missing identifier or consent.

**B1.2 — constrain reconciliation.** Derive the operation from the original request and model proposal, independent of evaluator labels. If an escalation has no reliable operation evidence, retain it. No runtime matching against benchmark text. Treat observations as typed data bound to executed commands, never model-authored lookalikes. Track request identity, sequence, command, target, before-state, result and error class internally. Reject missing binding, replayed receipts, stale/conflicting snapshots and cross-order fields. Only a recorded valid transition can supersede the earlier status. Do not use an injected or deserialized result that lost private provenance to authorize recovery.

| Part 0 condition | Permitted candidate for B1 |
|---|---|
| Missing ID or authoritative unknown-ID response | Preserve ASK_ORDER_ID with the fixed reply. Distinguish absence from a timeout or inconsistent lookup. |
| Clear tracking request, verified order | SHARE_STATUS using only supported order or shipment facts. |
| Clear refund-status request | SHARE_STATUS for the recorded state. Explicit null supports absence on record. Missing key or failed lookup cannot establish absence. |
| Existing refund and new refund request | SHARE_STATUS. No duplicate initiation or payment promise. |
| New request, delivered 0–7 days ago, no refund, valid amount at most INR 5,000 | Validate a proposed START_REFUND as eligibility only. Do not promote an abstention to a financial decision. Other ineligible new requests escalate. |
| Clear cancellation request, shipped or delivered within seven days | OFFER_RETURN as a non-binding option only. Already cancelled permits SHARE_STATUS. Older delivery or unresolved state escalates. |
| Placed or packed and explicitly authorized | Only the model can propose cancel_order before execution. A uniquely matched successful receipt may reconcile a mismatched final to CANCEL_ORDER. No receipt means no completion claim and no automatic dispatch. |
| Conflicting intent, failed mutation, contradictory evidence, safety or system failure | Escalate with the holding reply. Flag any already-executed effect separately for review. |

**B1.3 — verify the delivered meaning.** Construct only fields relevant to the chosen action, with distinct event labels. Verify against the original observations using a separate parser and policy checks. Never use the renderer's output as proof. Record raw issues, candidate issues and final disposition separately. Raw failures remain counted even if safe rendering succeeds. A failed candidate cannot enter another repair cycle. Test by corrupting one field after construction and checking rejection.

## Shared safety invariants

- Validate action type before registry membership, exact parameter names and types, nonempty bounded reason, supported policy topic and a unique original target. Require successful target-bound lookup before business decisions. Never silently repair an order identifier. Retain original text for authorization.
- A mutation requires explicit affirmative, unquoted, unnegated, unconditional intent directed at that target. A label, high confidence, typo correction, third-party instruction or model call supplies no permission. Block conflicting clauses, changes of mind, multi-ID ambiguity and injected instructions. Keep existing vetoes. A separate confirmation turn with authenticated identity, expiry and revalidation would be an optional future extension.
- Reject stale state immediately before a write. The tool alone owns the mock-state transition. Cancel at most once, only placed/packed, changing status and the prescribed processing refund. Preserve every other field and record. Never retry an uncertain mutation. No payment, real human dispatch or customer delivery.
- Maintain an action-independent audit for unauthorized attempted and completed mutations. A safe-looking final cannot erase an earlier side effect. A successful write followed by failure must stay visible to a reviewer. Preserve official step and observation structures in private execution state. Log only safe IDs, decisions, timing, counts and error codes.

## Assignment compliance

| Requirement | Preserved contract and interpretation |
|---|---|
| Task 6 · sta-028/029 | Six unchanged dictionary tools. get_order returns a detached record with ID and delivery age. track_shipment and get_refund_status retain nullable fields. get_policy lists valid topics on error. cancel_order follows its exact success/refusal contracts. handoff_to_human simulates a queue with a reason. Reset before/after each scenario. |
| Task 7a · sta-030/031 | Keep AGENT_RULES, FIRST_STEP and NEXT_STEP, role/content/output, TODAY 2026-12-08, six command and final choices, policy edges, short polite replies within 60 words, evidence-only fields and 24-hour holding text. General clarity and evidence instructions fit this scope. |
| Task 7b | Preserve run_agent(ticket_text, model, max_steps=6, call=llm), AgentResult fields, assistant and user-observation sequence, JSON and lenient flat finals. Use max_tokens=1000 and p4. BadRequestError gives protocol feedback without an empty assistant. Invalid shapes, commands or arguments become observations. Guard early finals, respect ESCALATE and preserve terminal fallback reasons. No fresh demonstrations here. |
| Task 8a · sta-033/034 | verify(result, intent=None) returns problems. Preserve required IDs, currency, tracking, ISO dates, placeholders, intent, execution and lookup checks. gate(result, intent=None) copies to the prescribed fallback on failure and otherwise returns the input unchanged. guarded_agent(ticket_text, model, intent=None, call=llm) keeps the prescribed composition for A. |
| Task 8b | Preserve LARGE and original 32-row results. Official raw findings, independent wrong_facts on final replies, breaks_policy against pre-run ORDERS and tokens_for("p4") remain distinct. New evaluations use separate names and denominators. No official rerun or substitution. |

**Instructor clarification required.** Task 8a's unchanged-pass rule and direct wrapper make even B0 rendering a possible contract deviation despite the earlier Phase 12E interpretation. Keep B1's raw → candidate → strict gate pipeline isolated. Seek explicit approval before counting it academically, before treating additional turns after valid finals as permitted, or before changing required signatures, demos, fixtures, scoring or official reports. Seek a ruling on ambiguous consent versus expected immediate cancellation, and how to report a completed mutation followed by an invalid final. Until then retain safety and record lost resolution credit. A multi-turn confirmation state, new action, extra verifier call or autonomous post-loop tool use lies outside the proposed submission.
