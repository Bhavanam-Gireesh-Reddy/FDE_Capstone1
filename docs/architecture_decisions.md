# Architecture decision records

Status: Phase 1 design baseline, 2026-12-15. Decisions below do not authorize
application implementation, inference, deployment or publication. `Adopted` means
documented for V1 within official constraints; `Deferred` needs later scope approval.

## ADR-001: Notebook-first modular monolith - Adopted

Context: marks are evaluated from the notebook and its saved outputs. Decision:
retain all required implementations in the working notebook with logical component
boundaries; extract a package for V2. Alternatives: immediate backend package plus
notebook imports, microservices. Rationale: keeps the submission standalone and
preserves execution order/interfaces. Trade-off: temporary notebook-level coupling
and some later extraction work. Consequence: no `src/` skeleton or application code
is created in Phase 1; main.py remains empty.

## ADR-002: Preserve official interfaces and independent grading - Adopted

Decision: exact public signatures, fixture seeds, constants, helpers and output keys
are compatibility boundaries. expected_action/wrong_facts/breaks_policy are confined
to fixture generation and independent audits. Alternatives: reuse the oracle to
make perfect runtime decisions, replace the official grader with our verifier.
Rationale: prevents evaluation contamination and false safety claims. Trade-off:
runtime policy checks duplicate the business rule rather than calling the oracle.
Consequence: review call sites and test independence after implementation.

## ADR-003: Native Python JSON ReAct and six tools - Adopted

Decision: use bounded six-step orchestration, explicit registry and program-command
prompts. Alternatives: LangChain/LangGraph, native provider function calling, open
agent framework. Rationale: matches the assignment and avoids the gpt-oss native-call
format failure described in the source. Trade-off: implement protocol validation
and recovery explicitly. Consequence: no framework, arbitrary execution, dynamic
tool loading or newly invented refund tool.

## ADR-004: Pydantic boundaries with stable dict contracts - Adopted

Decision: required Pydantic schemas remain exact; proposed internal tool argument and
observation schemas dump to official dict shapes. Alternatives: trust JSON alone,
or change every public return to a new model. Rationale: shape validation catches
invalid capabilities/args while preserving the rubric. Trade-off: additional schema
maintenance. Consequence: distinguish schema validity from correct intent or facts;
lenient flat final answers still pass through prescribed parsing rules.

## ADR-005: Confidence routes uncertainty, not calibrated certainty - Adopted

Decision: use the official high/low flag only; low goes to human, high still faces
allowlist/policy/verification. Alternatives: invent confidence percentages, require
second-model consensus on every message, tune thresholds on TEST. Rationale: no
calibration dataset/contract exists; redundant calls increase tokens and latency.
Trade-off: confident wrong labels remain possible. Consequence: document residual
intent risk; measure calibration on separate data only as a future extension.

## ADR-006: Policy before mutation plus verification after - Adopted with limitation

Decision: cancel_order rechecks current state before changing DB. Proposed compatible
target binding ties model IDs to original text. Alternatives: let the model mutate
then rely on gate, or blindly retry a timed-out mutation. Rationale: suppressing a
reply does not reverse a cancellation. Trade-off: additional deterministic guards
may escalate ambiguous but legitimate requests. Consequence: retain execution evidence
even if final gate fails. Classified intent is not authenticated consent. The public
run_agent signature has no intent/context parameter; any private context extension
must preserve public interfaces and be reviewed before implementation. Durable
idempotency, atomicity and customer confirmation are V2 decisions, not V1 guarantees.

## ADR-007: Refund decision and human handoff remain simulations - Adopted

Decision: START_REFUND reports the official eligible action; no payment API exists.
handoff_to_human returns the prescribed mock dict; no actual staff message is sent.
Alternatives: add real refund tool/queue now, or claim real execution from a label.
Rationale: six-tool contract and privacy/scope. Trade-off: a real business process
still needs adapters. Consequence: do not market this as a working payment/queue
integration or guaranteed 24-hour staff response.

## ADR-008: Retain provided model cache, no business-response cache - Adopted

Decision: use exact-request gateway caching for reproducible V1 model text. Never
cache tool reads/mutations/final customer responses. Alternatives: semantic cache,
Redis, cache final resolution by ticket text. Rationale: mutable order state makes
business response replay unsafe; no extra infrastructure needed. Trade-off: original
gateway cache can replay stale model choices and retains historical token/latency
values. Consequence: execute current tools/guard/gate on every run; distinguish live
usage from replay statistics. Model/prompt/policy/DB versioning and TTL are V2 cache
controls; do not silently modify Part0 helper keys in V1.

## ADR-009: One retry owner per path and bounded concurrency - Adopted

Decision: sync llm owns transient retries; async classify_one owns retries around
single-attempt allm, with the official semaphore parameter and pacing. The approved
recovery transport guard initially caps actual concurrency at1 and counts every retry.
A real429 trips the run without retry. BadRequestError in ReAct becomes
repair feedback within the six-step bound. Alternatives: SDK retries plus outer
retries, unlimited gather, retry every error. Rationale: avoids multiplied calls
and latency while respecting source behavior. Trade-off: pacing/backoff can hold a
semaphore slot; 30s timeout is not an overall deadline. Consequence: no blind tool
retries, no multiworker production promise; add overall budgets/coordination later.

## ADR-010: Controlled evaluation and snapshot accounting - Adopted

Decision: POOL examples only; DEV for prompts; frozen WINNER before one final
both-model TEST benchmark; LARGE agent evaluation separately. Use official PRICES
as a dated exercise snapshot, and usage counters for actual available measurements.
Alternatives: optimize prompts repeatedly against TEST, copy sample scores, compare
historical cached latency as live endpoint latency. Rationale: honest held-out
assessment and reproducibility. Trade-off: small per-label sample sizes and imperfect
billing observability. Consequence: qualify uncertainty and cache measurement scope;
both W1/W2 must come from own outputs, not from this documentation.

## ADR-011: Minimal allowlisted telemetry and correlation - Adopted

Decision: one ticket_done or ticket_rejected per POST; batch event per ticket;
class-name errors, no raw customer/model/tool payloads. Alternatives: dump prompts,
reasoning, exception strings or all observations into logs. Rationale: privacy and
official event counts. Trade-off: troubleshooting needs controlled private mock
step artifacts rather than production payload logging. Consequence: test log count,
request ID correspondence and absence of sensitive fields; 422 detail can echo input
to the caller but must not enter logs.

## ADR-012: Existing environment and verified direct pins - Adopted

Decision: use .FDE_Capstone Python3.13.7 explicitly, record verified direct versions,
install nothing. Alternatives: create .venv, upgrade SDK based on latest online docs,
freeze every transitive package. Rationale: follows user environment and keeps direct
dependency intent clear. Trade-off: no full transitive lock or clean-machine proof;
pip check validates metadata, not Groq compatibility. Consequence: preserve the
provided httpx2/httpx error-construction compatibility path; test local contracts
before authorized live inference. pytest is already installed but not a direct V1
requirement because the mandatory tests are plain asserts using run_tests.

## ADR-013: Local privacy takes precedence over public-repo playbook - Adopted

Decision: ignore references and original notebook; do not commit/push/publish now.
Alternatives: immediately follow playbook public GitHub steps. Rationale: the user's
explicit restrictions override optional publishing guidance. Trade-off: final sharing
needs a permission-reviewed artifact and channel choice. Consequence: even derived
docs or completed notebooks can contain course material; ignore rules alone are not
publication permission. ZIP must be curated, not a zip of the entire workspace.

## ADR-014: Defer enterprise deployment and persistence - Deferred to V2/V3

Decision: no UI, authentication service, database, vector store, RAG, cloud deployment,
metrics platform or load test now. Alternatives: build full portfolio first.
Rationale: none earns V1 marks or resolves current placeholders. Trade-off: architecture
is not production-ready. Consequence: finish V1 evidence before module extraction;
V2 defines ownership/auth, durable review, idempotency and state coordination; V3
adds load/scaling/release automation after those contracts are settled.

## ADR-015: Verified quotas, persistent attempt admission and staged evaluation - Adopted

The account has 10 RPM/100 RPD/8,000 TPM/200,000 TPD for both prescribed models.
The earlier30-RPM assumption caused unsafe admission. Apply8 RPM with>=7.5s spacing,
90 attempts/rolling24h,7,000 TPM,180,000 tokens/rolling24h, actual concurrency1.
Wrap actual SDK attempts so cache replay stays free and all retries are paced.
Keep original helpers, model identifiers and cache-key serialization unchanged.
Retain allowlisted response headers, not prompts/keys/error bodies; pause on real429.
Alternative rejected: lowering only RPM_BUDGET, which does not enforce daily budgets,
preserve state across restarts or stop the original automatic429 retry.
Trade-offs: conservative token reservations reduce throughput; one active kernel
is required; missing historic failures and external organization usage stay unknown.
The remaining capstone cannot be assumed to fit one day: see inference_budget.md.

## ADR-016: Settle daily tokens while retaining admission evidence - Adopted

The 2026-12-16 audit found that the guard incorrectly charged full request estimates
for an entire day after successful measured usage was available. Both daily checks
now use actual input plus output tokens for known successful responses, including
compatible historical successes. Original reserved_tokens are retained as audit
evidence and remain binding for the full minute. Pending, failed or missing/invalid
usage retains the conservative charge. Successful zero usage must be explicit.
New successes record usage-known, settled and released daily token fields.

Request counters, retry headroom, every account/local cap, spacing, concurrency,
provider headers and stop-on-429 remain unchanged. Cache hits never reach the
attempt wrapper. No old events or cached responses are deleted. This corrects
accounting rather than increasing any rate-limit target. See
[DEV accounting recovery](dev_accounting_recovery.md) for reconciliation and tests.

## ADR-017: Request-bound agent mutation and independent evidence gate - Adopted

The Phase5 user request authorizes strict internal tool arguments, original-order
target binding and conservative original-text cancellation authorization before
state change. Preserve exact official public signatures and AgentResult fields.
Use per-call locals, not a global consent flag or gold intent. Recheck eligible
state through the existing tool; unknown/ambiguous/negated/conflicting requests
cannot mutate. No orchestration framework or external transaction adapter is added.

Only Python tool observations establish facts. Error text, model-provided results
and echoed handoff reasons are untrusted. The independent gate enforces specified
facts and cancellation/refund requirements, retaining the official known prose
limitations. It cannot roll back an actual cancellation. No grader helper participates
in runtime decisions. Offline checks passed94/94; live demonstrations and the
independent32-ticket audit remain unexecuted. See phase5_design_notes.md and
phase5_completion.md for compatibility, expected/actual results and limitations.

## ADR-018: One async retry owner and pre-timeout quota admission - Adopted

Task9 owns bounded transient retries around single-attempt allm; the SDK stays
max_retries0. Keep the semaphore3 interface while sharing actual transport queue1
across models. Place queue/pacing before wait_for30s. Context-local pacing consults
the existing persistent guard without another reservation and delegates unchanged
outside Task9. Existing gateway/guard source and cache-key contracts are unchanged.

Preserve unused retry headroom as read-only admission:3 initial request slots and
token allowance, then2/1 on retries. SDK dispatch alone records each actual post.
Known success settles daily tokens; uncertain timed-out/failed dispatch stays charged.
Real429 stops durably; local simulation helper errors are explicitly tagged and may
retry. Unmarked429 fails closed rather than being assumed simulated. Custom real
callers must use the same guarded SDK; no alternate provider route is introduced.

32 isolated scenarios and two historical cached flaky completions passed without
inference. No business mutation is retried. The exact WINNER-based official demo
is prepared, not run; see phase6_completion.md for measured evidence and limits.
