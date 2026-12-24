# TicketSense low-level design

Status: approved design with Phase 2 implementation evidence. `O` denotes official behavior; `E` denotes a proposed compatible
extension. No listed function has been implemented in a task cell during Phase 1.
Current update: Phase 2 remains verified. Tasks 3-5 are implemented; Tasks 3/4
passed offline/live checks, and Task 5 has a quota-staged partial DEV comparison.
WINNER/W1 require all three complete reports. Task 6 is implemented with exact
contracts, the official demo and 19 offline tests. Tasks 7a/7b/8a now have offline
implementation and 94 deterministic cases; live agent demos and Task 8b remain
pending. See [Phase 5 completion](phase5_completion.md).
Per-row DEV resume retains two retry reservations and checkpoints ordered prefixes.
See [Phase 3 completion](phase3_completion.md).
See [contracts](data_contracts.md) for field types and [source review](source_review.md)
for every provided helper and notebook cell. Cell indices below are zero-based.

Phase6 update: Task9 is implemented with32 offline reliability scenarios and a
two-cache-entry flaky-helper adaptation. No live calls or exact WINNER demo ran.
Task9 uses a context-local pacer and shared pre-timeout transport queue; SDK
admission is the only persistent attempt reservation. See phase6_completion.md.

## Public interfaces to preserve

| Task / cell | Required interface and output |
|---|---|
| 1 / 15 | `classify_v1(text) -> str`; `LABEL_GUIDE`, `RULES_V1` |
| 2 / 18 | `to_label(bitext_intent) -> str`; `DEV`, `TEST`, `POOL` |
| 3 / 21 | `TicketLabel`; `parse_label(raw: str) -> TicketLabel \| None` |
| 4 / 23 | `build_messages(text, version) -> list`; `classify(text, version, model, call=llm, call_id=None) -> dict`; `PROMPTS` |
| 5 / 25 | `score(rows, preds, model) -> dict`; `run_eval(rows, version, model, call=llm) -> dict`; `DEV_RESULTS`, `WINNER` |
| 6 / 29 | `get_order(order_id)`, `track_shipment(order_id)`, `get_refund_status(order_id)`, `get_policy(topic)`, `cancel_order(order_id)`, `handoff_to_human(reason)`; `TOOLS` |
| 7 / 31 | `AgentResult`; `run_agent(ticket_text, model, max_steps=6, call=llm) -> AgentResult`; `AGENT_RULES`, `FIRST_STEP`, `NEXT_STEP` |
| 8 / 34 | `verify(result, intent=None) -> list[str]`; `gate(result, intent=None) -> AgentResult`; `guarded_agent(ticket_text, model, intent=None, call=llm)`; `AGENT_MODEL`, `AGENT_REPORT` |
| 9 / 37 | `backoff_seconds(attempt, retry_after=None)`; async `classify_one(row, version, model, sem, call=allm) -> dict`; async `classify_batch(rows, version, model, concurrency=3, call=allm) -> list`; `TIMEOUT_S=30` |
| 10 / 39 | `TEST_RESULTS`, `CHOSEN_MODEL`; concurrent comparison using `asyncio.gather` |
| 11 / 43 | `TicketIn`, `TicketOut`, `make_app(call=llm) -> FastAPI` |
| 12 / 45 | `test_healthz()`, `test_bad_input_422()`, `test_happy_path()`, `test_garbage_model_goes_to_human()`, `test_model_down_goes_to_human()`; `API_TESTS = run_tests([...])` |

The notebook is the executable V1 unit. Additional internal functions/schemas may
reduce duplication later but must not rename these functions or change their inputs,
returned keys, exception behavior or the evaluation helpers.

## Dataset construction

Use `norm(text) = " ".join(text.lower().split())`. Walk ALL_ROWS in source order;
exclude RESERVED normalized raw instructions and keep the first normalized duplicate.
Map using IN_SCOPE membership. Create one `random.Random(42)`. In IN_SCOPE order,
shuffle each label bucket; allocate first 2 DEV, next 4 TEST, next 2 POOL. Shuffle
OTHER once; allocate 6/12/6. Use that same RNG for prescribed placeholder filling.
Do not reorder operations for aesthetics: RNG consumption changes reproducibility.

Keep raw normalized provenance in a separate local mapping (E) for leakage checks;
do not add required fields to official row dictionaries. Assert exact counts and
disjoint normalized raw sources AND final rendered texts. Rendering should not
mask raw overlap. Print counts and three DEV examples, never TEST examples for tuning.
SAMPLE and AGENT_SET are provided seeded fixtures; do not rebuild them differently.

## Classification, confidence and routing

Task 1 deliberately starts with JSON `intent` only. Unknown/invalid answers become
OTHER; handle malformed JSON shapes without crashes. Its 20-ticket bill must be
scaled to 1,000. Later tasks use TicketLabel (13 Literal intents, high/low confidence,
summary <= 120 characters, extra fields forbidden). Remove only the top-level
`reasoning` field before validation. Do not strip arbitrary unknown keys to pass.

PROMPTS has `v1-zero`, `v2-fewshot`, `v3-cot`, with shared Role/Content/Output rules
and the LABEL_GUIDE. Few-shot uses only POOL (suggested 1 per intent + 3 OTHER).
v3 asks for a brief reasoning field, not unrestricted chain-of-thought. Discard it
before classification validation; do not log it. The <=15-word summary is a prompt
requirement distinct from the schema's <=120-character bound.

`classify` uses the injected caller, parsing and a single normalized result shape.
Valid classification sets `decided_by="ai"`, including low-confidence and OTHER
outputs, but those set needs_human. Parse failure sets valid false and fallback
reason. API call exceptions become OTHER with zero returned token counters and a
class-name reason. An invalid answer still has its successful gateway usage counted.
Do not replace original customer text with the model's summary before the agent.

| Classifier state | API routing action |
|---|---|
| Invalid answer/call failure | ESCALATE, holding reply, needs_human true |
| Valid low confidence | ESCALATE before agent invocation |
| OTHER, even high confidence | ESCALATE |
| Valid high confidence, supported classification but outside AGENT_INTENTS | ESCALATE |
| Valid high confidence in the four AGENT_INTENTS | guarded_agent(original text, LARGE, intent, call) |

`high` is not a calibrated probability or proof of correct intent. Do not invent
a numeric threshold, model confidence score or mandatory second-model call. Numeric
calibration/disagreement routing belongs to a later measured extension. Wrong but
valid classification can still authorize an incorrect semantic route: record this risk.

## Agent state machine and protocol

```mermaid
stateDiagram-v2
    [*] --> Initialize
    Initialize --> CallModel
    CallModel --> RecoverableObservation: bad JSON or BadRequestError
    CallModel --> Escalate: other model exception
    CallModel --> ParseStep: model text returned
    ParseStep --> RecoverableObservation: invalid shape or final action
    ParseStep --> ValidateCommand: command
    ValidateCommand --> RecoverableObservation: unknown tool or bad arguments
    ValidateCommand --> ExecuteTool: allowed and validated
    ExecuteTool --> RecordEvidence
    RecordEvidence --> CallModel: budget remains
    ParseStep --> CheckFinal: final or lenient flat final
    CheckFinal --> RecoverableObservation: required get_order missing
    CheckFinal --> VerifyAndGate: acceptable AgentResult
    RecoverableObservation --> CallModel: budget remains
    CallModel --> Escalate: step budget exhausted
    RecordEvidence --> Escalate: step budget exhausted
    RecoverableObservation --> Escalate: step budget exhausted
    VerifyAndGate --> Respond: no problems
    VerifyAndGate --> Escalate: problems
    Escalate --> [*]
    Respond --> [*]
```

The maximum six iterations includes recovery attempts, not six successful tool calls
plus unlimited retries. Gateway transient retry remains bounded inside a model call.
Initial messages include system AGENT_RULES, original customer text and FIRST_STEP.
Each call uses `max_tokens=1000`, `call_id="p4"`. The role/content/output prompt names
TODAY, tools as program commands, a numbered procedure, all policy edges, final
actions, <=60-word replies, grounded facts and the 24-hour holding reply.

Protocol: tool step contains `thought`, `action`, `arguments`; final is
`{"final": {"action": "<ACTION>", "reply": "..."}}`. Accept the prescribed lenient
flat final form as well. A wrong final shape becomes an observation and consumes
the iteration. Never accept a non-string action by hashing it in TOOLS first.

Append actual model output as assistant content. Invalid JSON and BadRequestError
produce the standard error observation; after BadRequestError do not append an
empty assistant message. Other call exceptions immediately escalate. Record each
executed tool step with action/arguments/observation and append its observation to
the evidence list. Append error feedback to the message history as user observations
with NEXT_STEP; retain diagnostics without treating an error as business evidence.

If ticket text contains an order ID, reject a non-ESCALATE final until a get_order
step has occurred. The later verifier requires a SUCCESSFUL get_order for business
actions, a stronger condition than merely attempting lookup. ASK_ORDER_ID uses the
fixed ASK_ID_REPLY. Any ESCALATE sets needs_human; step exhaustion uses HOLDING_REPLY
and `decided_by="fallback: step limit"`.

## Tool registry, schemas and execution

O: exactly six named functions in TOOLS; no refund-start tool. Tools read/write DB
only; ORDERS is immutable truth for independent audits. Use deep copies where nested
refund records exist, not shallow references that can mutate DB through a result.

E: internal `OrderIdArgs(order_id: strict str matching ^KRT-\d{6}$)`,
`PolicyArgs(topic: strict str)`, `HandoffArgs(reason: strict str)` with extra forbidden.
Keep unknown-topic behavior in get_policy so it lists valid topics. Dispatch checks
action type and allowlist, arguments is a dict, schema validates, then dumps kwargs
to the official function. Pydantic ValidationError is translated to bad-argument
observation, alongside TypeError/ValueError. Do not impose arbitrary reason limits
that conflict with a valid official call. Reject surplus arguments before execution.

Observation validation (E) accepts the exact success OR error variant for each tool;
it does not add `ok` to read tools or replace official fields. A malformed observation
cannot be used as verified evidence. The step log is an internal audit artifact,
not a raw customer response or structured production log event.

| Tool | Algorithm and return constraints |
|---|---|
| get_order | Deep-copy DB order; add order_id and integer days_since_delivery or None. Unknown ID: error dict. |
| track_shipment | Return order_id/status/courier/tracking_id/ship_date/eta/delivery_date from current DB. Unknown ID: error dict. |
| get_refund_status | Return order_id and detached refund dict or None. Unknown ID: error dict. |
| get_policy | Return topic and POLICY text; unknown topic returns error listing all valid topics. |
| cancel_order | Re-read DB; unknown ID returns ok false/error; allow only placed/packed. Set status cancelled and processing refund with order amount and TODAY. Return ok true/order_id/status/refund_amount_inr. Leave eta and all unrelated fields unchanged. Second call refuses. |
| handoff_to_human | Return ok true/queue human/reason; no real queue write or staff notification. |

### Business policy and transaction limits

| Requested intent | Current state | Permitted decision |
|---|---|---|
| Any agent request | Missing/unknown order | ASK_ORDER_ID |
| track_order / track_refund | Any known order | SHARE_STATUS |
| cancel_order | placed / packed | CANCEL_ORDER after successful tool |
| cancel_order | shipped or delivered within 7 days | OFFER_RETURN; no cancellation mutation |
| cancel_order | already cancelled | SHARE_STATUS |
| cancel_order | delivered more than 7 days ago | ESCALATE |
| get_refund | refund exists | SHARE_STATUS |
| get_refund | delivered, no refund, amount <=5000, delivery age <=7 | START_REFUND eligibility decision |
| get_refund | Other state/age/amount | ESCALATE |

TODAY remains the fixed fixture date 2026-12-08. Day 7 and INR 5000 are inclusive;
day 8 or amount 5001 is outside eligibility. Production validation of future dates
and malformed external data is an extension, not a fixture rewrite.

Mandatory pre-execution state policy lives inside cancel_order; a post-hoc gate is
not enough. Compatible E target binding rejects model-selected IDs absent from the
original request and escalates ambiguous multi-order requests before mutation. Original-message authorization now uses local per-run context: exactly one target,
strict tool arguments, successful lookup, an explicit unambiguous cancellation
request and observed eligibility. It does not use classifier/gold intent as consent.
The official run_agent signature is unchanged; no global request context exists.
Conservative text patterns reject negation, conditions, conflicting or quoted
instructions and unsupported phrasing before mutation. This is an offline V1
safeguard, not authenticated ownership or general-language authorization proof.
The unchanged cancellation tool checks current DB state again. Target binding,
strict schemas and typed fact extraction are adopted compatible extensions in this
approved phase; see [design notes](phase5_design_notes.md).

No automatic retry of cancel_order; tool failure is an observation. If a cancellation
succeeds and wording later fails verification, the gate may escalate but cannot
roll back. Preserve its step evidence; a V2 reconciliation workflow must tell the
human what actually occurred. Do not fabricate a compensating transaction.

## Verification and safety gate

O algorithm uses only current-run observations/steps and optional intent, never
expected_action, wrong_facts or breaks_policy:

1. Serialize observations with ensure_ascii false. Extract IDs `KRT-\d{6}`,
   dates `\d{4}-\d{2}-\d{2}` and tracking IDs `TRK\d{9}` from reply; each must be in evidence.
2. Extract amounts using AMOUNT_RE; strip commas. Allowed amounts come only from
   numeric amount_inr/refund_amount_inr fields (including nested refund amount) or
   currency amounts explicitly quoted in observed policy text. Order ID digits are
   never valid evidence for an amount. Typed traversal may strengthen the source's
   serialization-regex approach without changing semantics.
3. Reject unreplaced bracket/brace placeholders. Avoid treating normal punctuation
   as placeholders; test `[amount]`, `{order_id}`, `{{Order Number}}` specifically.
4. Successful cancellation in this run requires final CANCEL_ORDER. CANCEL_ORDER
   requires successful cancel_order in this run and cancel_order intent if supplied.
5. START_REFUND needs a successful get_order showing delivered/no existing refund,
   amount <=5000 and days_since_delivery <=7; require get_refund intent if supplied.
6. SHARE_STATUS/CANCEL_ORDER/OFFER_RETURN/START_REFUND require a successful get_order.

`gate` returns unchanged result when verify returns []; otherwise `model_copy`
replaces action/reply/needs_human/decided_by with the official safe fallback. Do not
erase steps or observations. `guarded_agent` composes run_agent then gate.

E: typed evidence can bind values to one selected order, exclude error text and
enforce OFFER_RETURN eligibility. O membership checks alone do not prove same-order
binding or status semantics. Do not claim comprehensive factual correctness. Raw
reasoning is not evidence; model-invented observations must never enter the ledger.

## Reliability, timeout and concurrency

Recovery update: account caps for each model are 10 RPM,100 RPD,8,000 TPM,200,000 TPD.
Runtime admission targets 8 RPM,7.5-second minimum start spacing,90 attempts/rolling24h,
7,000 TPM,180,000 tokens/rolling24h, and one actual in-flight request across sync/async.
The Phase2 quota cell leaves original helper definitions/signatures/cache keys intact,
overrides RPM_BUDGET/TPM_BUDGET at configuration time, and wraps the SDK create methods.
The original cache check happens before transport admission. A persistent atomic ledger
reserves each attempt before dispatch; pending/failed attempts retain conservative token
reservations. UTF-8 input bytes plus framing/full max_tokens produce conservative
admission estimates; TPM can therefore limit throughput below8 RPM.

Response/error headers are allowlisted; Groq request-limit/remaining/reset headers
mean RPD, while token headers mean TPM. Parse numeric seconds, compound duration and
HTTP-date Retry-After; respect full cooldowns instead of truncating to60s. Only use a
resource reset as a blocker when its remainder is insufficient or a429 identifies
that bucket. A real429 is recorded privately and translated to InferenceQuotaPause,
outside RETRYABLE, so neither original llm nor future async retry code retries it.
Other transient failures keep exactly one retry owner and every retry re-enters
transport admission. Reinstalling the wrapper is idempotent. No background queue or
quota-reset polling is introduced. One active kernel is required; the ledger does
not coordinate multiple processes or unrelated organization usage.

Provided llm handles cache/pacing/transient retries; allm handles one attempt only.
Do not wrap llm in another three-attempt retry ladder. BadRequestError is generally
not retryable; the ReAct JSON repair loop is the explicit bounded exception.

Task 9: create one Semaphore(concurrency), default 3; gather classify_one results in
input order. Within semaphore, build messages, pace outside `wait_for`, call allm
with call_id p5 and 30-second timeout. Retry only asyncio.TimeoutError and RETRYABLE
(RateLimitError, APITimeoutError, APIConnectionError, InternalServerError), up to
MAX_TRIES=3. retry-after caps at 60 seconds; otherwise min(20, 2**attempt)+uniform(0,1).
Only exceptions explicitly tagged by the provided simulation helper retry as429;
actual SDK429 becomes a quota pause and unmarked429 fails closed. Skip an unnecessary sleep after the final attempt. Non-transient exceptions stop.
Invalid model content yields a fallback, not endless resampling until a label fits.
Return one result and one safe log line even after errors; do not swallow external
task cancellation or create orphan tasks.

The official Task9 concurrency=3 signature and Task10 gather expressions remain
unchanged. Their scheduled tasks may coexist, but the recovery transport gate caps
actual network concurrency at1 initially. This changes throughput, not result order
or evaluation queries. Later concurrency increases require evidence and approval.
Do not parallelize agent evaluations against mutable DB. Provided pacing/cache are
process-local and insufficient for multiworker production. Timeout is per attempt,
not a complete endpoint deadline; pacing, backoff and six agent turns can make total
request time much longer. Overall deadlines/admission control belong to V2/V3.

## Token accounting and evaluation

Use provided PRICES as a course snapshot (2026-12-08): SMALL input/output USD
0.17/0.36 per million, LARGE 0.33/0.71. These are not a claim about today's pricing.
Cost = (input_tokens * input_price + output_tokens * output_price) / 1,000,000.
Cost_per_1k = total estimated cost / n * 1000; at 5,000/day multiply by 5.
Free-tier invoice cost is different from this hypothetical paid-scale comparison.

score computes n, accuracy, invalid_rate, needs_human_rate, prompt/completion totals,
tokens/ticket, median latency, nearest-rank p95 via percentile, cost/1k, per-label
recall and per-category accuracy. Low-confidence correct labels still count as
correct classification; escalation rate is a separate metric. Align prediction and
row order; reject mismatched lengths rather than silently truncating a zip (E).

run_eval tags calls p3:version. Choose WINNER with highest DEV accuracy then fewer
tokens, documented stable tie-break if needed. Freeze before TEST. Test both models
once for selection, no TEST prompt tuning. Retain raw and gated agent results;
reset DB before each; audit gated replies with wrong_facts and final actions with
breaks_policy against pre-run ORDERS. AGENT_REPORT tokens_for(p4) includes prior
agent demos by prefix; do not silently reinterpret it as just the 32-ticket run.

Cached calls retain historical token/latency values for official reproducible tables.
Timing scope under the approved transport wrapper: the provided gateway starts its
timer before entering the wrapped SDK create method, so its latency may include
transport-guard admission waiting as well as network/parse time. Do not call it pure
provider execution time. Retain that value in official score fields; separate current
call wall time and ledger attempt started/finished durations when reporting evidence.
tokens_for(..., live_only=True) and budget_report describe new usage, with limits:
failed/timed-out provider attempts may have consumed tokens not captured by the
helper. Report measurement coverage; do not claim it is complete billing telemetry.
Cached p95 is not current wall latency; log/request duration includes other work.

## API and logs

make_app injects the same caller through classification and agent layers. Request
model forbids extra keys and text outside 1..2000 chars. Invalid requests get 422
with request_id body + X-Request-ID header; one ticket_rejected event. Valid requests
get TicketOut plus the matching header. Any orchestration exception becomes HTTP
200 ESCALATE/HOLDING_REPLY/needs_human true. Build the fallback inside the protected
boundary; response validation errors must not leak as accidental model failures.

One ticket_done event per POST reaching the endpoint, emitted once after success or
fallback with error None or exception class. Do not additionally log inside except.
Task 9 batch logging is separate; the synchronous API classifier should not invoke
classify_one and double-log. Health is a simple liveness endpoint, not a Groq readiness
call, and does not need a ticket_done event. The official request ID convention is
uuid4().hex[:8]; stronger IDs are a later extension, not proof of global uniqueness.

422 responses preserve the required validation details, which can echo invalid
input in Pydantic errors; never log that detail. Client-side redaction/error shape
changes require explicit compatibility review. Do not log raw exception messages.

## Testing strategy (planned, not executed)

- Parser: five official examples plus non-dict JSON, null, missing fields and boundaries.
- Dataset: counts, seeded reproducibility, first-row dedup, RESERVED and cross-split checks.
- Classifier: valid/high, valid/low, OTHER, invalid content, injected API exception;
  caller receives original message and prompt version.
- Tools: unknown IDs/topic, returned-copy isolation, placed/packed cancel, second refusal,
  shipped/delivered refusal, exact changed fields and reset. No live LLM required.
- Agent: scripted callers for bad JSON/BadRequestError/list action/unknown tool/bad args,
  premature final, flat final, no-ID case, bounded loop, generic failure.
- Verifier: real versus ID-digit amounts, wrong facts/placeholders, missing get_order,
  cancellation evidence/intent, refund day/amount boundaries, gate preservation.
- Async: scripted transient errors, capped semaphore, retry-after/jitter, attempts,
  ordered results, timeout/non-transient fallback and one event. Fake sleeps/pacing
  isolate tests from time and network; the provided flaky_allm demo is live on try 3.
- API: all five mandatory tests plus ID body/header equality, exactly-one event,
  four 422 variants, low-confidence/unsupported routing and output validity.
- Live evidence only after approval: baseline, DEV, three agent demos, 32-agent audit,
  flaky demo, both-model TEST, API demo and mandatory happy path. One fresh final
  notebook run, W1/W2/closing note and _summary outputs are required for completion.
