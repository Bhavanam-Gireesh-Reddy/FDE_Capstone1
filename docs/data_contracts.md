# Data contracts

Status: proposed design, not executed payloads. `O` identifies official notebook
contracts; `E` identifies internal or future extensions. Examples describe shape
only and are not measured results. Pydantic is required by the source only for
TicketLabel, AgentResult, TicketIn and TicketOut. Other typed models below are E;
public tool/gateway/classification interfaces remain dict-based.

## Label and action vocabularies (O)

| Category | Labels |
|---|---|
| ORDER | cancel_order, change_order, place_order, track_order |
| REFUND | check_refund_policy, get_refund, track_refund |
| SHIPPING | change_shipping_address, set_up_shipping_address |
| DELIVERY | delivery_options, delivery_period |
| CANCEL | check_cancellation_fee |
| OTHER | OTHER |

AGENT_INTENTS = track_order, cancel_order, get_refund, track_refund.
Final ACTIONS = SHARE_STATUS, CANCEL_ORDER, OFFER_RETURN, START_REFUND, ESCALATE,
ASK_ORDER_ID. A classification label is not a tool name or final action.

## Customer request / TicketIn (O)

| Field | Type / rule |
|---|---|
| ticket_id | required str; source specifies no nonempty or uniqueness constraint |
| text | required str; 1..2000 characters inclusive |
| model_config | extra=forbid |

POST /tickets accepts this object, not an arbitrary prompt/messages array. Whitespace
only text is not explicitly rejected by the official length rule; stricter semantic
validation is E. Preserve original text; do not overwrite it with summary/normalization.
Authentication, customer identity, consent and idempotency key are V2 extensions.

## Dataset records (O)

Raw Bitext fields: flags, instruction, category, intent, response. load_dataset uses
train; ALL_ROWS adds integer row_id. Source describes 26,872 records and 27 intents;
these numbers were read from the course materials, not downloaded/verified here.
Raw response is not the trusted Kartly business truth or a runtime answer template.

| Prepared fixture | Fields |
|---|---|
| SAMPLE | text, intent, raw, ticket_id S01..S20, category |
| AGENT_SET | ticket_id A01..A32, text, intent, order_id str or None, gold_action, raw |
| DEV / TEST / POOL | ticket_id e.g. DEV-01, text, intent, category, bitext_intent |
| RESERVED | set of norm(raw) from SAMPLE plus AGENT_SET |

Gold intent/actions are evaluation-only and must not enter runtime prompts as answers.
DEV counts: 2 per in-scope label +6 OTHER; TEST: 4 +12; POOL: 2 +6.
Provenance hashes, dataset revision, duplicate counts and normalized source mapping
are useful E sidecar metadata; do not alter the required dictionary fields needlessly.

## LLM gateway response and usage (O)

Signatures: `llm(messages, model, json_mode=True, max_tokens=MAX_TOKENS, call_id=None, use=None)`
and async `allm` with the same arguments. Messages are a list of role/content dicts.

| Response key | Meaning |
|---|---|
| content | str, model response text; empty content remains invalid downstream |
| model | requested model identifier |
| prompt_tokens | integer input usage, 0 if provider usage absent |
| completion_tokens | integer completion usage, including reported reasoning usage |
| tokens | prompt_tokens + completion_tokens |
| latency_ms | measured attempt latency or retained historical cache latency |
| cached | boolean; whether gateway model text came from disk cache |

USAGE rows contain call_id, model, prompt_tokens, completion_tokens, latency_ms,
cached and live. The live flag describes the real client path, not whether a new
request happened: cached rows have live true but cached true. Filter both flags
for budget_report. Cache entries contain content, prompt/completion tokens and
latency; keys hash model/messages/settings. There is no business-state TTL field.
Do not expose this private cache publicly: responses can contain business data.

## TicketLabel / intent output (O)

| Field | Contract |
|---|---|
| intent | Literal of the 13 labels |
| confidence | Literal high or low; uncalibrated |
| summary | str, max_length=120; prompt additionally requests <=15 words |
| model_config | extra=forbid |

v3-cot may add one top-level reasoning key to raw JSON. parse_label removes that
key only, then validates TicketLabel. Any other extra key fails validation. Invalid
JSON/schema returns None. The model cannot choose arbitrary new intents or commands.

## Validated classification result (O)

| Key | Meaning |
|---|---|
| intent | valid label, or OTHER on fallback |
| confidence | high/low; fallback should use low |
| summary | model summary on success; safe empty summary on fallback |
| valid | boolean, schema-valid classification, not semantic correctness |
| needs_human | true for OTHER, low confidence or fallback |
| decided_by | ai; fallback: invalid AI answer; or fallback: exception class |
| prompt_tokens | gateway usage when response exists; 0 on call exception |
| completion_tokens | same convention |
| latency_ms | response latency or measured safe fallback duration |

Task 9 adds ticket_id and attempts. Log-only request_id is not a mandatory additional
classification return key. E can type this internally and check nonnegative counts.
A valid wrong label is counted wrong by evaluation, never relabeled using gold truth.

## Routing decision (O behavior, E named internal object)

The official code can use a conditional; no new public schema is required. A proposed
internal RoutingDecision has route agent/human, original_text, intent and reason.
Agent requires valid classification, needs_human false and AGENT_INTENTS membership.
Low confidence or unsupported label goes to human. Original_text is private orchestration
data and must not be included in logs. A low confidence label remains useful for
evaluation; it must not be treated as authorization for a state-changing tool.

## Mock order and policy records (O)

ORDERS maps KRT-XXXXXX to customer, city, item, quantity, amount_inr, payment_method,
status, order_date, ship_date, delivery_date, eta, courier, tracking_id and refund.
Status is placed/packed/shipped/delivered/cancelled. Payment is UPI/Card/COD/Net banking.
Dates use ISO YYYY-MM-DD; absent dates, courier/tracking and refund can be None.
Refund record fields: status processing/credited, amount_inr, initiated_on.
DB is a deep working copy; ORDERS is not a live transactional backend.

POLICY topics: cancel, return, refund, cancelled_refund, delivery. TODAY is fixed
2026-12-08. A current system date must not replace it in V1 fixtures.

## Tool command and arguments

O controller tool step:

```json
{"thought": "brief planning text", "action": "get_order", "arguments": {"order_id": "KRT-123456"}}
```

This is illustrative, not an executed order. Thought is untrusted and never factual
evidence. Final protocol is `{"final":{"action":"SHARE_STATUS","reply":"..."}}`;
the official lenient flat final form must also be accepted.

| Tool | O arguments | E schema at dispatch |
|---|---|---|
| get_order | order_id | strict str matching ^KRT-\d{6}$, extra forbidden |
| track_shipment | order_id | same |
| get_refund_status | order_id | same |
| cancel_order | order_id | same, plus original-target/state checks |
| get_policy | topic | strict str, extra forbidden; unknown values handled by tool |
| handoff_to_human | reason | strict str, extra forbidden |

The registry is static. Bad args become error observations; extra arguments are not
silently discarded. E tool command models must coexist with lenient official final
parsing. Do not require a new protocol envelope from the LLM to make validation easier.

## Tool observations (O)

| Tool | Success | Error |
|---|---|---|
| get_order | detached order fields plus order_id, days_since_delivery int or None | error: order not found |
| track_shipment | order_id, status, courier, tracking_id, ship_date, eta, delivery_date | error: order not found |
| get_refund_status | order_id, refund dict or None | error: order not found |
| get_policy | topic, policy string | error string listing valid topics |
| cancel_order | ok true, order_id, status cancelled, refund_amount_inr | ok false, error for missing order or forbidden state |
| handoff_to_human | ok true, queue human, reason | source specifies no separate failure variant |

Read observations have no required ok key. Errors are feedback, not evidence that
the asserted order/amount exists. Detached copies prevent callers modifying DB.
Internal typed success/error unions and an evidence ledger with tool provenance are E.
Only actual Python tool results enter that ledger, never model-provided observations.

## AgentResult (O Pydantic)

| Field | Contract / default |
|---|---|
| action | Literal of six ACTIONS, required |
| reply | str, required |
| steps | list[dict], default [] in the official contract |
| observations | list[dict], default [] |
| needs_human | bool, default false |
| decided_by | str, default ai |

Each step contains action, arguments, observation. Pydantic handles mutable model
defaults; using default_factory internally is equivalent if interfaces remain intact.
No extra=forbid requirement is stated for this model in the original task. Bounds
such as <=60 reply words are prompt/rubric rules, not official schema fields.

## Verification result and gate (O)

verify returns list[str]; [] means no checked problems. It is not a universal truth
certificate. gate returns the same AgentResult when clean, otherwise model_copy with
action ESCALATE, reply HOLDING_REPLY, needs_human true and decided_by beginning
`fallback: verify failed: `. Preserve steps/observations.

Checks cover IDs, currency amounts, ISO dates, tracking IDs, placeholders, successful
lookup and specific cancellation/refund rules. Status semantics and arbitrary claims
are not comprehensively checked. E structured findings may have code/severity/tool
provenance internally, but do not replace the official list[str] return.

## Human escalation (O simulation; V2 extension)

O response: action ESCALATE, needs_human true, official HOLDING_REPLY. O handoff tool
returns a human queue-shaped dict only; there is no persistent case or actual staff
notification. ASK_ORDER_ID instead uses the fixed ASK_ID_REPLY and is not itself
an automatic assertion of a completed human handoff.

V2 proposed review record: case_id, request_id, authenticated customer reference,
reason_code, approved evidence references, operations already performed, status,
created_at and assigned reviewer. Requires durable writes, access control, retention
and reconciliation. It is deliberately absent from the V1 response model.

## Final API response and errors (O)

TicketOut requires request_id, intent, action, reply as str and needs_human as bool.
The official schema uses strings for intent/action; enforce vocabularies in domain
code rather than silently changing the required public model to a different contract.
HTTP 200 includes matching X-Request-ID. A model/service failure still yields 200
with safe escalation. HTTP validation failure is 422 with request_id and detail
(encoded validation error array) and X-Request-ID; it is not a TicketOut.
GET /healthz returns exactly status ok and does not invoke Groq.

## Structured logging (O)

| Event path | Required fields |
|---|---|
| Task 9 classification | request_id, ticket_id, model, prompt_version, intent, needs_human, latency_ms, tokens, attempts, decided_by |
| ticket_done | event, request_id, ticket_id, intent, action, needs_human, duration_ms, error (None or exception class) |
| ticket_rejected | event, request_id, path, errors (integer count) |

One event per batch ticket; one done OR rejected event per POST. Do not print text,
names, keys, reasoning, prompts, tool results or validation error bodies in logs.
Task 11 demos printing response bodies are notebook evidence, distinct from logs;
use mock fixtures and inspect saved notebook outputs before publication. Request
IDs use eight hex characters in the source; collision-safe IDs/telemetry traces are E.

## Evaluation metrics (O)

score returns n, accuracy, invalid_rate, needs_human_rate, prompt_tokens,
completion_tokens, tokens_per_ticket, median_latency_ms, p95_latency_ms, cost_per_1k,
recall (13-label map) and per_category (six-category map). run_eval adds version/preds.
DEV_RESULTS maps prompt version to report; TEST_RESULTS maps prescribed model to report.

AGENT_REPORT contains action_accuracy, raw_action_accuracy, caught_by_verify,
unverified_sent, policy_violations and tokens (tokens_for p4 totals). Store raw and
gated results for every one of 32 tickets. Final facts/policy counts use independent
wrong_facts/breaks_policy, not the same verify implementation being assessed.
API_TESTS is (passed,total); mandatory acceptance is specifically (5,5), not a
vacuously passing (0,0). The provided _summary compares tuple entries; do not modify
it, but explicitly verify that all five named tests were registered.

Per-label recall = correct predictions for a true label / count for that label.
Accuracy = correct/n; invalid_rate and needs_human_rate are independent proportions.
p50 is statistics median; p95 uses the provided nearest-rank percentile. Cost uses
snapshot per-million input/output prices and scales to 1,000 tickets. Failure counters
and cache/live usage coverage must be explained alongside measurements.

## Phase 5 implementation checkpoint

The official AgentResult, run_agent, verify, gate and guarded_agent contracts are
implemented unchanged in the working notebook. Internal strict argument schemas,
per-run original-target/cancellation checks and typed successful evidence are
adopted compatible extensions. Error feedback and handoff reasons cannot establish
business facts. No model-supplied observation is accepted as a Python tool result.
The absolute loop bound is six, including recovery. Flat final answers remain
accepted, and unknown policy-topic strings retain official tool behavior.

AgentResult's default factory lists are equivalent to the official isolated model
defaults; no extra=forbid rule was added to its public schema. Safe gating copies
the result while preserving execution evidence and cannot undo mock cancellation.
94 scripted cases passed with zero live inference. Task8b and later contracts remain
unimplemented. See [Phase5 report](phase5_completion.md) for exact scope and tests.

## Phase6 Task9 checkpoint

backoff_seconds, classify_one and classify_batch now retain the official signatures.
classify_one returns exactly classify fields plus ticket_id and attempts; request_id
is an eight-hex log/trace field. It emits one final allowlisted log per completed
ticket, including ordinary failures. External cancellation propagates without a fake
completion event. Unknown failed-provider usage is not returned as measured tokens.

Runtime wrappers preserve original pace outside Task9 and mark errors from the
provided make_api_error helper as simulated, without changing their source/type/
signature. Only those simulated429 retry. Actual SDK429 keeps its durable stop and
full cooldown; unmarked429 fails closed. Task9 reserves no additional persistent
quota; initial3-attempt headroom decreases with remaining retry opportunities.
The exact WINNER demo remains pending;32 scenarios and a cache-only adaptation passed.
