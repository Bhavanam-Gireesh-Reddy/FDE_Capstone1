# TicketSense engineering instructions

## Current scope and approval boundary

**Current status (2026-12-20, 10:59 IST):**
- **Completed:** Phase 8 (DEV 90/90, frozen `WINNER = v1-zero`, W1, official Task 9 cached demo); first official live LARGE agent audit (`AGENT_REPORT`: 11/32 gated, 34.38%); Phase 9D offline replay (26/32, 81.25%); Phase 9E fresh revised LARGE retest (`AGENT_REPORT_PHASE9E`: 26/32 gated, 81.25%, 0 unverified, 0 policy violations, 0 unauthorized mutations — kept separate from `AGENT_REPORT`, not an independent held-out set); Phase 10A SMALL held-out TEST (`50/60`, 83.33%, `$0.091393/1k`, p95 `613.3 ms`); **Phase 10B LARGE held-out TEST (`50/60`, 83.33%, `$0.180894/1k`, p95 `1,347.7 ms`)**; official `TEST_RESULTS` and **`CHOSEN_MODEL = openai/gpt-oss-20b`** (tie-break on lower `cost_per_1k`; neither meets the `>= 85%` target) recorded in `phase10-test-evidence`; W2 (`sta-040`) complete.
- **Pending:** Task 11/12 mandatory live API validation (not yet executed; requires separate approval — SMALL is ready at `90/90` local slots, LARGE is locally blocked at `4/90` slots until `2026-12-20 15:20:22 IST` when `+26` slots roll off), `_summary()` (`sta-048`), and closing note (`sta-049`).
- **Verification limitation:** Two historical Codex checkpoint files under `C:\Users\hp\.codex\visualizations\...\tmp\phase9e_*.json` were unreadable in the restricted sandbox and were not bypassed.
- **Preserved boundaries:** Preserve all cached responses (367 entries), ledger history (373 events), DEV progress (90 predictions), frozen prompts, dataset splits, Portfolio P1, `main.py`, and both `AGENT_REPORT` (11/32) and `AGENT_REPORT_PHASE9E` (26/32) separately identifiable. Do not assign `API_TESTS` from synthetic results. Do not edit `main.py`, modify frozen prompts, install packages, deploy, commit, or push.

*Historical Phase 7 baseline note (preserved):* Prior authorization covered Phase 7 offline implementation and testing of Tasks 8b, 10, 11 and 12. Phase 6 is approved. Preserve all prior source/results and private state.
Tasks 5/W1 remain pending until all three DEV reports complete. Task 6 is approved.
Preserve all Phase 2 evidence, all cached responses, frozen prompts, dataset splits,
completed v1-zero DEV results, quota guards and grading helpers.
Do not run inference, evaluate TEST or AGENT_SET, continue CoT, run live demos or
the mandatory live happy path, edit `main.py`, deploy, change packages, commit or push.
The original reference notebook remains immutable.
Load the existing credential privately through python-dotenv when needed; never
display its value or inspect it as raw text. The user's current instructions take
precedence over this file.
Preserve all 85 responses and 65 measured DEV predictions. Do not assign WINNER,
CHOSEN_MODEL, TEST_RESULTS, AGENT_REPORT or API_TESTS from synthetic fixtures.
API offline configs are per app and use injected callers; the mandatory happy path
remains on llm. The final execution plan requires separate approval regardless of quota.
Task 9 owns async transient retries around single-attempt allm. Real SDK429 stays
a non-retryable quota pause; injected simulated429 can follow the official ladder.
Keep pacing and Task9 transport-queue waiting outside the30-second attempt timeout.
Use the persistent SDK guard as the only network reservation authority. The flaky
demo may run offline against existing cache keys only; never assign a fake WINNER.

## Sources and V1 compatibility

- Read `docs/source_review.md` and `docs/requirements_traceability.md` before implementation.
- The original `ReferenceNotebookForTicketsense.ipynb` is immutable course material.
  Work in `TicketSense_Final.ipynb` only after implementation approval.
- Preserve official function signatures, constants, mock fixtures, evaluation helpers,
  task cells, required output variables and written analyses. Keep Part 0 intact,
  except the documented optional cache setting; a separate local dotenv bootstrap
  may be added to the working notebook in an authorized implementation phase.
- Use Groq with `openai/gpt-oss-20b` and `openai/gpt-oss-120b`; `AGENT_MODEL = LARGE`.
  Do not silently substitute a model/provider if unavailable.
- Never use `expected_action`, `breaks_policy`, `wrong_facts`, gold labels or
  `AGENT_SET` answers as runtime decision engines. Those belong to fixtures/audits.
- Prompt examples come only from POOL. TEST inputs are permitted as the query
  under evaluation and in the official Task 11 demo, never as demonstrations or
  tuning material. Freeze the winning prompt before final TEST benchmarking.
- Fill all 12 tasks, W1, W2 and the closing note. Report measured results only.
  Keep live, cached and hypothetical cost/latency accounting distinct.
- Do not publish course materials, reference notebooks or derived instructional
  content without permission, even though the playbook describes public GitHub.

## Environment and workflow

- Workspace: `C:/Users/hp/Downloads/FDE_Capstone`.
- Use `.FDE_Capstone/Scripts/python.exe` for every Python command. Reuse this
  Python 3.13.7 environment; do not create another environment.
- Do not run a notebook wholesale to inspect it: Part 0 can install packages,
  read credentials, call Groq's model listing and download a dataset.
- Read notebook JSON/AST without executing cells. Avoid dumping stored outputs
  if they could contain private information. Never open `.env` for inspection.
- Before changing protected inputs, record hashes; after permitted edits verify
  immutable inputs remain unchanged. Check Git status and ignore rules.
- Keep requirements limited to verified direct dependencies. Installation,
  dependency upgrades and network-backed runs require authorized scope.
- Account-verified limits per prescribed model: 10 RPM, 100 RPD, 8,000 TPM,
  200,000 TPD. Use conservative targets 8 RPM, >=7.5 seconds between actual
  attempts, 90 requests/rolling24h, 7,000 TPM and 180,000 tokens/rolling24h.
  Initial actual network concurrency is 1 across both sync and async paths.
- Settle daily token charges to valid actual usage after successful requests.
  Keep original estimates as audit evidence and full-minute admission reservations;
  unknown/pending/failed usage keeps its conservative daily charge. Settlement
  never removes the actual request from RPM/RPD or charges a cache replay. Retry
  headroom is admission planning, not persistent consumption before an attempt.
- Preserve gateway/cache interfaces. The approved quota wrapper observes each real
  SDK attempt, including retries, with persistent reservations and safe header-only
  evidence. Cache hits consume no request budget. Use one active inference kernel.
- A real HTTP429 must record safe bucket/reset/Retry-After information, trip the
  current run and stop without automatic retry. No API polling for quota resets.
  Original sync retries own other transient failures; async caller retries own allm.
  SDK retries remain disabled. Never layer another retry owner around these paths.
- Admit each next uncached DEV row with the same two-attempt retry allowance and
  token reservations; an entire prompt-version batch need not fit. Keep deterministic
  record order and checkpoint every result, binding prefixes to prompt/data hashes
  and ticket IDs. Resume v2-fewshot before v3-cot. A cheaper next-version step can
  proceed only if its own reserve fits; a real429 stops all live inference immediately.
  Cache-only work consumes no network quota. Never turn a blocked row into a
  synthetic prediction. WINNER and W1 require all three complete 30-record reports.
- Task 6 uses only the fixed mock DB/date and exact six-tool contracts. Reads return
  detached copies; cancellation checks current placed/packed state and changes only
  status/refund. Reset DB after the official demo and before/after each test. Human
  handoff and refund records remain simulations; no external transactions.
- Keep prompts frozen during the DEV comparison and source few-shot examples only
  from POOL (one per in-scope intent plus three OTHER). Do not insert baseline-ticket
  corrections. Classifier schema validity does not establish correct intent.
- Preserve official score latency fields. With the SDK pacing wrapper, the gateway
  timer can include guard admission wait. Report that scope explicitly and separate
  current cache retrieval wall time and recorded network-attempt duration.
- Prefer small changes and meaningful deterministic failure-path tests. After
  implementation approval, test boundaries and policies offline before a real run.
- Do not claim API tests, model metrics, deployment or reproducibility succeeded
  unless those checks actually ran. `flaky_allm` is NOT fully offline: its third
  attempt reaches the real gateway.
- No commit/push by default. Review staged content and notebook outputs for secrets
  before any later authorized commit. Ignore rules do not protect tracked secrets.

## Architecture principles

- V1 is a notebook-first modular monolith with plain Python ReAct orchestration.
  Keep conceptual boundaries; defer package extraction, UI and infrastructure to V2.
- Use deterministic Python for routing, policy checks, bounds and accounting.
  Treat input, model output and tool observations as untrusted at their boundaries.
- Validate with Pydantic where useful, retaining official dict-based interfaces.
  A valid schema or high self-reported confidence does not prove semantic correctness.
- Preserve the original customer message throughout classification and agent routing;
  summaries are not authorization to cancel or refund.
- Execute only the six official tools through an explicit registry, with validated
  arguments. No eval, exec, dynamic imports or arbitrary function lookup from model text.
- Enforce state policy before mutation, not just in the final verifier. Re-read current
  DB state; return detached copies. Do not blindly retry state-changing operations.
- Do not cache mutable DB reads, tool execution, cancellation results or final customer
  responses. The provided gateway cache replays model text; current tools and the gate
  must still run. Production replay needs freshness/version controls before deployment.
- Keep six-step agent bounds, three-attempt transient retry bounds, timeouts,
  semaphore concurrency control, pacing and retry-after handling. Preserve the
  official future classify_batch(concurrency=3) interface while the transport guard
  enforces the approved initial actual concurrency of 1.
- Escalate uncertainty with the official holding reply. The V1 handoff is simulated;
  `START_REFUND` is an eligible decision, not a real payment operation.
- Verify facts from current-run observations independently of model claims. Preserve
  the grader's independent audits and acknowledge their limited fact coverage.
- Never log ticket text, names, credentials, raw prompts, reasoning, tool payloads or
  raw exception text. Emit allowlisted fields and request correlation identifiers.
- Shared mock DB/cache/pacing are suitable for controlled local evaluation, not
  concurrent multiworker production. Never run agent evaluations in parallel against DB.
- Avoid unnecessary frameworks, RAG, vector stores, microservices or cloud resources.

## Release sequence

V1: all official notebook requirements and measured evaluation.
V2: modular application, authenticated customer interface, durable review workflow,
transaction safeguards and monitoring.
V3: load tests, deployment automation and scaling. V2/V3 cannot displace V1 work.
