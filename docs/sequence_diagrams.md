# V1 sequence diagrams

These show planned behavior, not executed scenarios. Argument/observation validation
and pre-execution target checks are compatible engineering extensions; the specified
V1 tool-state checks, routing and gate behavior are mandatory. Human handoff and
refund decisions below are simulated. A 200 response includes TicketOut and a
matching X-Request-ID; POST logging is exactly one done or rejected event.

## 1. Successful order tracking

```mermaid
sequenceDiagram
    actor C as Customer
    participant API as FastAPI
    participant CL as Classifier
    participant A as ReAct controller
    participant T as Tool registry
    participant V as Verifier and gate
    C->>API: POST /tickets with original text and order ID
    API->>API: Validate TicketIn and allocate request ID
    API->>CL: Classify using WINNER and CHOSEN_MODEL
    CL-->>API: track_order, high, valid, no human
    API->>A: guarded_agent(original text, LARGE, intent)
    A->>T: get_order(order_id)
    T-->>A: Current detached order observation
    opt Shipment detail needed
      A->>T: track_shipment(order_id)
      T-->>A: Tracking and ETA observation
    end
    A->>V: SHARE_STATUS candidate with evidence
    V-->>API: Checked AgentResult
    API->>API: Validate TicketOut; log ticket_done once
    API-->>C: 200 with grounded reply and request ID
```

## 2. Invalid customer input

```mermaid
sequenceDiagram
    actor C as Customer
    participant API as FastAPI validation
    participant H as RequestValidationError handler
    C->>API: Missing text, empty text, 2001 chars or extra field
    API->>H: Validation error before endpoint runs
    H->>H: Allocate request ID; log one ticket_rejected count
    H-->>C: 422 with request_id, detail and X-Request-ID
    Note over API,H: No classification, agent or tool execution
```

## 3. Invalid intent classification

```mermaid
sequenceDiagram
    actor C as Customer
    participant API as API endpoint
    participant CL as Classifier
    participant G as Groq gateway
    participant P as parse_label
    C->>API: Valid TicketIn
    API->>CL: Classify original text
    CL->>G: Versioned prompt
    G-->>CL: Invalid JSON or forbidden label/field
    CL->>P: Validate raw answer
    P-->>CL: None
    CL-->>API: OTHER, valid false, needs_human true
    API->>API: Log ticket_done once; validate fallback
    API-->>C: 200 ESCALATE with HOLDING_REPLY
    Note over API,CL: Agent is not invoked
```

## 4. Low-confidence classification

```mermaid
sequenceDiagram
    actor C as Customer
    participant API as API endpoint
    participant CL as Classifier
    C->>API: Valid TicketIn
    API->>CL: Classify original text
    CL-->>API: Valid supported intent, confidence low, needs_human true
    Note over API,CL: Confidence is a model claim, not a probability
    API->>API: Route to human; log ticket_done once
    API-->>C: 200 ESCALATE with holding reply
```

## 5. Unsupported intent

```mermaid
sequenceDiagram
    actor C as Customer
    participant API as API router
    participant CL as Classifier
    C->>API: Valid request about a non-agent intent
    API->>CL: Classify
    CL-->>API: OTHER or high-confidence change_order
    API->>API: Check AGENT_INTENTS allowlist
    Note over API,CL: 12 classified intents does not mean 12 automated operations
    API->>API: Log ticket_done once
    API-->>C: 200 ESCALATE, needs_human true
```

## 6. Successful cancellation

```mermaid
sequenceDiagram
    actor C as Customer
    participant API as Validated API router
    participant A as ReAct controller
    participant T as Tool boundary
    participant DB as Mock DB
    participant V as Verifier and gate
    C->>API: Cancel original request for an order
    API->>A: High-confidence cancel_order route
    A->>T: get_order(order_id)
    T->>DB: Read current state
    DB-->>A: Placed or packed observation via tool
    A->>T: Validated cancel_order(order_id)
    T->>DB: Recheck current state before mutation
    T->>DB: Set cancelled and processing refund; leave other fields
    T-->>A: ok true, order_id, status, refund_amount_inr
    A->>V: CANCEL_ORDER with current-run evidence
    V->>V: Check success, intent and grounded facts
    V-->>API: Approved candidate
    API->>API: Validate output; log ticket_done once
    API-->>C: 200 cancellation reply
    Note over T,DB: Mock mutation; never blindly retry the operation
```

## 7. Blocked cancellation

```mermaid
sequenceDiagram
    actor C as Customer
    participant API as API router
    participant A as ReAct controller
    participant T as cancel_order
    participant DB as Mock DB
    participant V as Verifier and gate
    C->>API: Cancel request
    API->>A: Supported intent and original text
    A->>DB: get_order through registry
    DB-->>A: Shipped order observation
    opt Model still proposes cancellation
      A->>T: cancel_order(order_id)
      T->>DB: Re-read and reject shipped status
      T-->>A: ok false, cannot cancel; no mutation
    end
    A->>V: OFFER_RETURN or unsafe CANCEL_ORDER candidate
    alt Correct policy-following candidate
      V-->>API: OFFER_RETURN
    else Claimed cancellation without success
      V-->>API: ESCALATE with holding reply
    end
    API->>API: Log ticket_done once
    API-->>C: 200 safe final action
```

## 8. Refund eligibility

```mermaid
sequenceDiagram
    actor C as Customer
    participant API as API router
    participant A as ReAct controller
    participant T as Read tools
    participant V as Verifier and gate
    C->>API: Refund request
    API->>A: get_refund, original text
    A->>T: get_order(order_id)
    T-->>A: Status, refund, amount and days_since_delivery
    opt Policy details needed
      A->>T: get_policy(refund)
      T-->>A: Official policy observation
    end
    alt Existing refund
      A->>V: SHARE_STATUS
    else Delivered, no refund, age <=7 and amount <=5000
      A->>V: START_REFUND eligibility candidate
    else Ineligible or uncertain
      A->>V: ESCALATE
    end
    V->>V: Check observed eligibility and intent
    V-->>API: Gated result
    API->>API: Log ticket_done once
    API-->>C: 200 grounded decision
    Note over A,T: No start_refund tool or real money transfer exists in V1
```

## 9. Hallucinated response

```mermaid
sequenceDiagram
    participant A as ReAct controller
    participant T as Business tools
    participant V as Independent verifier
    participant G as Safety gate
    participant API as API endpoint
    actor C as Customer
    A->>T: Approved lookup
    T-->>A: Real observation
    A->>V: Candidate with invented amount/date/tracking ID
    V->>V: Compare extracted facts with actual observations
    V-->>G: Nonempty problems list
    G->>G: model_copy to ESCALATE, keep execution evidence
    G-->>API: HOLDING_REPLY, needs_human true
    API->>API: Log ticket_done once
    API-->>C: 200 safe fallback
    Note over G,API: Gate suppresses unsafe text; it cannot undo earlier mutations
```

## 10. Human escalation

```mermaid
sequenceDiagram
    participant A as ReAct controller
    participant H as handoff_to_human stub
    participant V as Safety gate
    participant API as API endpoint
    actor C as Customer
    A->>H: reason for non-routine request
    H-->>A: ok true, queue human, reason
    A->>V: ESCALATE with HOLDING_REPLY
    V-->>API: needs_human true
    API->>API: Validate output; log ticket_done once
    API-->>C: 200 holding response
    Note over H,API: Simulated handoff; no persistent case or real staff notification
    Note over API,C: Direct classifier fallback need not call the handoff tool
```

## 11. Model timeout and retry exhaustion

```mermaid
sequenceDiagram
    participant B as classify_batch
    participant W as classify_one
    participant P as Per-model pacing
    participant G as allm gateway
    B->>W: Row, version, model and shared semaphore
    W->>W: Acquire semaphore slot
    loop At most MAX_TRIES = 3
      W->>P: pace outside inference timeout
      P-->>W: Reservation ready
      W->>G: wait_for one call, timeout 30 seconds
      G-->>W: Timeout or RETRYABLE error
      opt Another attempt remains
        W->>W: Honor retry-after or exponential backoff plus jitter
      end
    end
    W->>W: OTHER, valid false, needs_human true; log once
    W-->>B: Fallback result at original row position
    Note over W,G: Retry model requests only; no state-changing tool retries
    Note over B,W: API sync llm uses its own bounded retry helper, not this async ladder
```
