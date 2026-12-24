# TicketSense high-level design

Phase 12 preserves the notebook-first academic implementation. All twelve tasks have recorded evidence across multiple sessions. See [current verification and unmet targets](phase12_readiness.md). The isolated [portfolio service](../portfolio/architecture.md) uses offline SVM predictions or a single allowlisted replay and never invokes the academic agent or provider.

See [Phase2 evidence](phase2_completion.md) and [source review](source_review.md)
for precedence and [traceability](requirements_traceability.md) for acceptance evidence.
`O` means official V1 requirement; `E` means engineering extension, not rubric credit.

## Business problem and objectives

Kartly receives approximately 5,000 order-desk messages daily. At the source's
three-minute handling assumption this is 250 staff-hours/day, a business sizing
example rather than measured project throughput. Keywords miss negation and intent;
unverified model replies can promise nonexistent refunds. TicketSense must identify
intent, resolve routine requests with business tools and withhold unsupported claims.

V1 proves a measured, reproducible notebook pipeline. It does not implement a real
merchant integration, payment processor, staffed review queue or production SLA.

## Requirements

| ID | Kind | Requirement / acceptance |
|---|---|---|
| FR-01 | O | 12 supported classification labels plus OTHER; >= 0.85 TEST accuracy |
| FR-02 | O | Three versioned prompts; choose winner on DEV by a coded rule |
| FR-03 | O | Only four routine intents reach the agent: track_order, cancel_order, get_refund, track_refund |
| FR-04 | O | Six approved tools over mock DB; native JSON ReAct bounded to six steps |
| FR-05 | O | Final action accuracy >= 0.80 across all 32 agent tickets |
| FR-06 | O | Verify observation-backed facts and action policy; zero audited unverified facts/policy violations |
| FR-07 | O | GET /healthz and POST /tickets, strict input, validated output, safe escalation |
| FR-08 | O | 30/60/30 DEV/TEST/POOL; exclude reserved/duplicate texts; POOL-only examples |
| FR-09 | O | Both-model benchmark, five API tests, W1/W2, summary and closing note |
| NFR-01 | O | Three transient attempts, 30-second per-call timeout, paced semaphore-limited async calls |
| NFR-02 | O | Exactly one completion/rejection event per POST; no ticket text in logs |
| NFR-03 | O | No exposed credentials, no TEST demonstration leakage, independent audit helpers |
| NFR-04 | O | Actual tokens, hypothetical paid cost, p50/p95 latency, reproducible clean run |
| NFR-05 | E | Validate arguments and observations without changing public dict contracts |
| NFR-06 | E | Bind tool targets to the original request; guard mutations before execution |
| NFR-07 | E/V2 | Authenticated ownership, durable idempotency, atomic transactions, persistent human review |

### Verified account limits override the course planning assumptions

The user verified both prescribed models at 10 RPM /100 RPD /8,000 TPM /200,000 TPD.
The runtime targets 8 RPM, >=7.5-second start spacing, 90 requests and180,000 tokens
over a rolling24h, 7,000 TPM, and initial actual concurrency1. A persistent ledger
counts attempts, including retries, independently of replayed cache usage. A real429
halts the current inference run; no reset polling or provider/model changes.
The original helper source remains intact and a compatible SDK-attempt wrapper
applies this policy. See [inference budget](inference_budget.md) for staged execution.

No numeric p95 SLA, throughput guarantee or calibrated confidence target is stated
in the sources. Report latency; do not invent a production threshold. The course's
30-RPM assumption is superseded by the verified account limits above.

## System boundary and components

Use a modular monolith: clear logical boundaries in the V1 notebook, with later
package extraction in V2. A module in this document is a responsibility, not an
instruction to create application files during Phase 1.

| Component | Responsibility | V1 owner |
|---|---|---|
| API boundary | Input/output validation, correlation, route invocation, 422 handling | Task 11 |
| Classifier | Prompt construction, gateway call, parse, safe result | Tasks 1, 3, 4 |
| Router | Agent allowlist + confidence/fallback decisions | Task 11 |
| Agent controller | Bounded JSON steps, approved dispatch, evidence collection | Task 7 |
| Tool boundary | Validate arguments, enforce state policy, return detached observations | Task 6 + compatible E |
| Verifier and gate | Check facts/actions and replace unsafe replies | Task 8 |
| LLM gateway | Existing Groq clients, model cache, pacing, usage | Provided Part 0 |
| Batch classifier | Timeouts, transient retry, semaphore, ordered results | Task 9 |
| Evaluation | Splits, independent audits, metrics, selection | Tasks 2, 5, 8, 10, 12 |
| Observability | Allowlisted JSON events and usage summaries | Provided helpers + Tasks 9/11 |

## Online pipeline

Preserve original `text` unchanged. Classification cache is the existing gateway
cache, not an additional cache service. Pydantic validates the intent shape;
`confidence=high` is only an uncalibrated model claim. Low confidence, invalid
classification and non-agent intents escalate before entering the agent.

```mermaid
flowchart TD
    C[Customer ticket] --> I[FastAPI and TicketIn validation]
    I -->|invalid| R422[422 with request ID and rejection event]
    I -->|valid original text| CL[Classifier and gateway model-text cache]
    CL --> P[TicketLabel validation]
    P --> R{Valid high-confidence agent intent?}
    R -->|no| H[Safe human escalation response]
    R -->|yes original text retained| A[Bounded Python ReAct controller]
    A --> V[Allowlisted tool and argument validation]
    V --> G[Current-state policy guard before mutation]
    G --> T[Mock business tool execution]
    T --> O[Observation validation and evidence ledger]
    O --> A
    A --> F[Final candidate]
    F --> Q[Independent observation-based verifier]
    Q --> S{Safety gate passes?}
    S -->|no| H
    S -->|yes| OUT[TicketOut validation]
    H --> OUT
    OUT --> RESP[200 with request ID and completion event]
    CL -.-> GW[Groq SMALL or LARGE]
    A -.-> GW
```

Argument/observation schemas and target binding are compatible internal extensions;
their public results remain the prescribed dicts. Guard and tool are in one local
process; no middleware service, RAG, vector store or agent framework is needed.
Every replayed controller message still encounters fresh tool state and the gate.
Do not cache a tool return, transaction or final API response.

## Offline pipeline

```mermaid
flowchart LR
    D[Bitext ingestion - authorized run only] --> N[Normalize raw instruction]
    N --> U[Keep first duplicate; exclude RESERVED]
    U --> M[Map 12 intents and OTHER]
    M --> SP[Seed-42 stratified allocation and placeholder filling]
    SP --> DEV[DEV 30]
    SP --> POOL[POOL 30 - examples only]
    SP --> TEST[TEST 60 - final benchmark]
    POOL --> PR[Three versioned prompts]
    DEV --> EXP[DEV evaluation on SMALL]
    PR --> EXP
    EXP --> WIN[Freeze WINNER by coded rule]
    WIN --> BM[Benchmark both prescribed models]
    TEST --> BM
    BM --> CFG[CHOSEN_MODEL and written recommendation]
    AS[AGENT_SET 32] --> AE[Independent agent evaluation on LARGE]
    AE --> AU[wrong_facts and breaks_policy audits]
    AU --> REP[AGENT_REPORT and summary]
    CFG --> REP
```

Agent evaluation is sequential with `reset_db()` before each ticket. Classification
batches may be asynchronous because they do not mutate DB. Runtime components do
not call gold-action helpers. TEST as a user query during the official benchmark is
allowed; putting a TEST record into the reusable prompt as an example is forbidden.

## Technology and deployment

Python 3.13.7; existing `.FDE_Capstone` kernel; OpenAI-compatible Groq clients;
Pydantic; FastAPI/TestClient; Hugging Face datasets; stdlib asyncio/json/re/hashlib;
Jupyter notebook. Exact direct package versions are in `../requirements.txt`.
`uvicorn` is recorded for a future optional server, not required for V1 marks.

```mermaid
flowchart TB
    subgraph LOCAL[Controlled local VS Code notebook - V1]
      K[Existing Python kernel] --> APP[make_app plus TestClient]
      K --> EVAL[Offline evaluation orchestration]
      APP --> DB[In-memory mock DB]
      K --> CACHE[Private local gateway cache]
    end
    K -->|HTTPS; secret supplied privately| GROQ[Groq inference]
    EVAL -->|authorized dataset download| HF[Public Bitext dataset]
    subgraph LATER[Optional V2 and V3 - not implemented]
      UI[Authenticated UI] --> API[Single service deployment]
      API --> TX[Durable business adapter and transactional store]
      API --> HQ[Persistent human review workflow]
      API --> MON[Metrics and audit monitoring]
    end
```

No ports, cloud deployment, container, reverse proxy or live UI are needed for
the mandatory tests. Do not publish V1 directly as a multiworker service: shared
mock DB, process-local pacing and file cache lack production coordination.

## Security architecture and limitations

- Keep credentials in private environment configuration. `.env.example` is harmless
  placeholder text; `.gitignore` protects common secret files but is not a secret scanner.
- Separate system rules from customer content. Treat customer messages, summaries,
  reasoning and model-chosen commands as untrusted. Do not execute model text.
- Pydantic enforces shape, explicit registry enforces capability, current-state
  checks enforce policy, and independent verification checks observable facts.
- V1 has no identity or order ownership verification. Order ID possession is not
  authorization. Real mutations require V2 authentication and confirmation controls.
- The required `get_order` snapshot includes customer fields; logs must omit those.
  Production data minimization/redaction is an extension; do not rewrite fixtures.
- Gate failure after successful cancellation suppresses unsafe wording but cannot
  undo the mutation. Report this residual risk and retain actual execution evidence.
- `START_REFUND` is an eligibility decision and `handoff_to_human` is a queue-shaped
  stub. Neither proves payment movement nor staffed follow-up within 24 hours.
- Zero errors on the evaluation set do not establish universal safety; regex audits
  omit status semantics, implied promises and many possible facts.

## Release boundaries

V1: exact official notebook behavior and evaluation. V2: modular service, UI,
authentication, durable human workflow, transaction guards and dashboard. V3:
load tests, deployment automation and coordination/scaling. Optional improvements
must not alter V1 interfaces, reserved fixtures, scoring or submission evidence.
