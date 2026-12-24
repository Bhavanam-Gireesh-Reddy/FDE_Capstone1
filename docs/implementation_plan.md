# Dependency-aware implementation plan

All requested V1 infrastructure through Task 12 is now implemented. Phase 7 has
14 passing offline scenario groups with no provider calls. DEV completion,
the live benchmarks/audits/demos, mandatory API happy path, W1/W2 and final
evidence are pending. Follow the dependency and quota sequence in the
[final execution plan](final_execution_plan.md) once separately authorized.

## Release gates

1. **Now:** review the [Phase 7 offline evidence](phase7_completion.md); no live evaluations or demos are authorized.
2. **V1:** complete all mandatory notebook tasks, offline checks, approved live
   evaluation and saved reproducible outputs. No UI/server/deployment required.
3. **V2:** separately approve modular extraction, customer UI, authentication,
   durable review, transaction safeguards and dashboard.
4. **V3:** separately approve load testing, infrastructure, automation and scaling.

Do not create a second environment. Use `.FDE_Capstone/Scripts/python.exe` and the
same notebook kernel. requirements.txt is already a verified snapshot; any later
package change must solve an observed issue and have authorized scope.

## Dependency graph

```mermaid
flowchart TD
    P[Approve V1 implementation] --> S[Local bootstrap and preserved Part0]
    S --> B[Task1 baseline]
    S --> D[Task2 dataset splits]
    B --> C[Tasks3-4 schema and prompt variants]
    D --> C
    C --> E[Task5 DEV comparison and W1]
    S --> T[Task6 tools]
    T --> A[Task7 agent]
    A --> V[Task8 verifier and independent agent audit]
    E --> AS[Task9 async ladder]
    AS --> BM[Task10 final both-model benchmark and W2]
    V --> API[Task11 API]
    BM --> API
    API --> TS[Task12 five API tests]
    TS --> FIN[Fresh complete run, summary, closing note and private artifact review]
```

The graph describes dependency order, not authorization to delegate or run agents
in parallel. In particular mutable-DB agent tests must run sequentially.

## Execution roadmap

| Step | Objectives / tasks | Files affected after approval | Acceptance / checkpoint | Effort estimate | Main risk | Mandatory? |
|---|---|---|---|---|---|---|
| 0 | Review docs, source conflicts and approval boundary | docs as needed | Explicit implementation approval; confirm no source/credential changes | User review | Unclear scope/deadline | Yes |
| 1 | Select existing kernel; separate local dotenv bootstrap; validate installed imports without upgrading; preserve Part0 | TicketSense_Final.ipynb bootstrap only; docs status | Source helpers/constants unchanged; local key loaded privately only when a live run is approved; no printed secret | 1-2h | Setup cell can install packages and call models/list endpoint | Yes for later local run |
| 2 | Task1 LABEL_GUIDE/RULES_V1/classify_v1 and baseline arithmetic | Working notebook cell15 | Offline malformed-output checks; authorized 20-ticket SMALL baseline with actual outputs and cost/1k | 2-3h | Cost scaling or weak parser | Yes |
| 3 | Task2 map/dedup/reserved/splits/provenance | Working notebook cell18 | Exact seed/order/counts/disjointness, placeholders; count table +3 DEV examples | 2-4h | Leakage or RNG order drift | Yes |
| 4 | Tasks3/4 contract, parser, prompt variants and classify | Working notebook cells21/23 | Five raw parser cases; injected failure/low/OTHER; POOL-only examples; smoke3 DEV each version | 3-5h | Schema-valid wrong labels; reason-key parsing | Yes |
| 5 | Task5 score/run_eval/DEV_RESULTS/WINNER and W1 | Working notebook cells25/26 | Metrics arithmetic verified offline; actual three-version DEV tables; coded winner and own 3-5 sentences | 3-4h | Tuning TEST or mistaking one-ticket difference | Yes |
| 6 | Task6 exact six tools; proposed boundary validation | Working notebook cell29 | Copy isolation/state policies, exact mutation fields, repeat refusal; demo and final reset | 2-4h | Mutating ORDERS or stale nested dict | Yes; extra schemas compatible E |
| 7 | Task7 JSON ReAct, AgentResult/rules, bounded recovery | Working notebook cell31 | Scripted recovery tests; no premature final/empty assistant; live A01/A10/A16 with reset and evidence | 4-6h | Prompt native-call quirk, unbounded retries, wrong tool target | Yes |
| 8 | Task8 independent verify/gate and 32-ticket audit | Working notebook cell34 | Deterministic adversarial facts/policies first; live LARGE 32 sequential tickets; AGENT_REPORT independent audit counts | 3-5h | Gate masks mutation; audit self-contamination | Yes |
| 9 | Task9 async retries/timeouts/order/logging | Working notebook cell37 | Scripted no-network ladder, max3 concurrency; authorized flaky demo with attempts3 | 2-4h | flaky helper actually goes live, multiplied retries | Yes |
| 10 | Freeze prompt/rules; Task10 both-model TEST and W2 | Working notebook cells39/40 | One final benchmark, tables and coded model choice; own 4-6 sentences including per-day costs and risk | 2-3h plus provider waits | TEST reuse, quota exhaustion | Yes |
| 11 | Task11 API and Task12 five tests | Working notebook cells43/45 | Strict input, matched request IDs, one event/POST, safe fallback; demo and (5,5) tests, real shipped-order happy path | 3-5h | Misreported all-pass, caller not injected through agent | Yes |
| 12 | Fresh restart/run-all, summary/closing note and artifact review | Working notebook outputs/cell49; README/docs status | All placeholders filled, no red errors, own metrics, all failed targets explained, no secrets, saved notebook readable | 2-3h plus full-run waits | Hidden cell-state dependencies; saved outputs omitted | Yes |

Indicative active engineering effort for steps1-12: **29-48 hours**, plus review,
debugging and provider waits. The source estimates roughly one hour for a first
full run and ~110K SMALL/~120K LARGE tokens; those are reference estimates, not
observed local results or current quota guarantees. Schedule one deliberate full
run rather than repeated live trial-and-error.

Recovery correction: the actual account allows10 RPM/100 RPD/8,000 TPM/200,000 TPD
per model; approved targets are8 RPM,>=7.5s,90 requests/rolling24h,7,000 TPM,
180,000 tokens/rolling24h and actual concurrency1. The one-hour/one-day course
expectation is not feasible for all cold requests with100 RPD. Stage experiments
using [the model-specific budget](inference_budget.md); reserve retry capacity and
start final TEST only with at least60 request slots/model and sufficient tokens.
Saved results across staged runs must be clearly identified; a final clean cached
replay can demonstrate reproducibility without repeating successful inference.

## Offline-first checks after implementation approval

Use pure parser, tool, verifier and scripted-caller tests before any real inference.
Extract definitions only into controlled test contexts if necessary; executing Part0
wholesale is not an offline test. Do not import an application module whose top-level
code immediately reads credentials, initializes a live client or downloads data.
Future tests can use synthetic known records and isolated DB reset; no graded
success metric may be substituted with a synthetic result.

The five official API tests remain notebook plain functions run through run_tests.
pytest is optional test tooling and already installed, but not necessary for those
tests. Additional deterministic tests must cover actual boundary risks rather than
mirror implementation details. They must not replace required demos/evaluations.

## Live-run gate and freeze procedure

- Require scope authorization before loading private credentials or consuming tokens.
  Never ask the user to paste a credential into chat.
- Validate the prescribed models' availability through the authorized setup. If one
  is unavailable, stop the live stage and report; do not substitute silently.
- Freeze raw split provenance, prompts and selection rule before TEST. Do not use
  gold actions as runtime instructions. Preserve the immutable reference checksum.
- Inspect usage and cache state privately; cache model text only. Keep mutation and
  agent-audit runs isolated with reset_db per ticket.
- Separate failed-attempt coverage and cached historical statistics from newly
  consumed tokens and endpoint duration. Do not invent usage for failed calls.
- A final cached replay is valid reproducibility evidence if accurately described;
  it is not a second opportunity to tune against TEST. Material retuning needs a new
  untouched evaluation set outside the official final report and explicit disclosure.

## Optional work, deferred

| Release | Work | Gate |
|---|---|---|
| V1 optional | Stronger tool schemas/target binding, deterministic defensive checks | Preserve exact interfaces and successful official cases; no extra infrastructure |
| V1 optional | main.py and local Uvicorn server | Only after notebook acceptance and separate authorization; not required for marks |
| V2 | Backend package, authenticated UI, order ownership, persistent review case, idempotent transaction adapters, monitoring dashboard | Approve product and security/data contracts; no simulated payment claims |
| V3 | Container/deploy automation, distributed quota/cache/DB coordination, load tests and SLOs | V2 correctness first; approve costs/deployment target and production scope |

## Outstanding decisions

- Approve V1 implementation in the working notebook; this is the immediate gate.
- Decide whether to include compatible additional target-binding/tool schemas in
  V1 or defer them; state checks required by the official tools remain mandatory.
- Confirm the course's actual due date, grading status, accepted filename and
  submission channel before delivery. Sources do not settle those administrative details.
- Any public sharing of course-derived content or deployment remains a separate
  decision. No approval for those actions is inferred from notebook implementation.
