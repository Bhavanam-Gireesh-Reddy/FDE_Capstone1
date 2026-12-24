# Phase 7 — offline benchmark and API completion

December 17, 2026 (IST). Implemented Tasks 8b, 10, 11 and 12 in the working notebook. The isolated suite passed **14 scenario groups**, including **4/4 official offline-capable API tests**. The required real-model happy path was not run. **Zero provider requests and zero new inference tokens** were consumed. No actual TEST, AGENT_SET evaluation, remaining CoT, or live demo was run.

## Files and interfaces

| Notebook cell | Change |
|---|---|
| `phase7-agent-audit` (new, after `sta-034`) | Evaluation-only runner, audit aggregation and explicitly enabled 32-ticket entry point. Task 8a remains unchanged. |
| `sta-039` | Two-model scoring/selection, concurrent admitted stages and an explicitly enabled TEST entry point. |
| `sta-043` | `TicketIn`, `TicketOut`, `make_app(call=llm) -> FastAPI`, isolated offline app configuration and the gated official demo. |
| `sta-045` | Five named official tests and distinct offline/official runners. The mandatory test keeps `call=llm`. |
| `phase7-offline-tests` (new, after `sta-045`) | Synthetic benchmark and injected API scenarios, with saved measured outputs. Runs only in the isolated harness. |

Added `tests/phase7_offline.py` and [the final execution plan](final_execution_plan.md). Updated `AGENTS.md`, `README.md`, the implementation plan, inference budget and requirements traceability. All earlier notebook cell objects, including outputs, are unchanged except the three authorized placeholders. The original reference notebook, grader functions, Phase 5–6 implementation, W1/W2 questions, success summary and `main.py` are untouched.

## Agent and classifier benchmarking

**Task 8b.** Defaults to `run_agent` on the prescribed `AGENT_MODEL = LARGE`. Each ticket starts with a reset; a final reset also runs on failure. The evaluator retains raw/gated results, reasons, gold actions, independent factual findings and violations. It uses `expected_action`, `wrong_facts` and `breaks_policy` only in evaluation, with the pre-run order snapshot for policy. The completed report has exactly `action_accuracy`, `raw_action_accuracy`, `caught_by_verify`, `unverified_sent`, `policy_violations` and the official `tokens_for('p4')` total. The catch rate is printed separately. A quota-blocked row is not scored, and no partial `AGENT_REPORT` is published.

**Task 10.** Uses the existing `classify_batch` and `score` with the frozen, measured DEV `WINNER` when explicitly enabled. The two admitted batches use `asyncio.gather`; the SDK guard still caps transport concurrency at one. If the full remainder does not fit, the runner measures an admitted ordered prefix for each model and preserves it in the active kernel. It checks row alignment and does not accept quota fallback as a prediction. When both models reach 60/60, it prints three benchmark log examples, comparison and category tables, and publishes the two full score dictionaries under `TEST_RESULTS`. The selection rule is lowest estimated cost per 1,000 among models with accuracy ≥85%; if neither meets it, highest accuracy. Equal cost favors higher accuracy, equal accuracy favors lower cost, and a full tie favors SMALL. There is no provider price lookup or quotation of current pricing; calculations use the notebook's course snapshot.

The live checkpoints bind to input fingerprints and are in memory. The underlying response cache and actual-attempt ledger remain persistent. Neither benchmark was populated with synthetic reports. `WINNER`, `CHOSEN_MODEL`, `TEST_RESULTS`, `AGENT_REPORT` and `API_TESTS` were absent in the offline harness.

## FastAPI and tests

- The input model requires `ticket_id: str` and `text: str` of length 1–2,000, forbidding extra fields. Success and escalation responses use the five exact `TicketOut` fields. Both valid and rejected ticket posts return matching `X-Request-ID` and body IDs. Rejection keeps FastAPI's usual 422 `detail`; only its count and route path enter the log. Validation details may echo the submitting client's invalid input in the response, so access logs must not capture response bodies.
- `/healthz` makes no model call. `/tickets` passes the unchanged original text and injected caller into classification (`p6`), then the same caller into the existing `guarded_agent` on LARGE (`p4`) only for a valid, high-confidence supported intent with no human flag. Missing selections return a safe HTTP 200 escalation before any inference. Offline selection is app-local and cannot be installed with the real caller. Exceptions and unsafe agent responses use the holding reply. Requests serialize synchronous orchestration around the shared mock DB/cache in this process; this is not multi-worker transaction isolation. The endpoint does not reset or retry business mutations. The existing pre-execution guards still control cancellation.
- Each ticket post emits one `ticket_done` or one `ticket_rejected` event. The API logs the exception class only on its outer catch branch; ordinary classifier failures handled inside `classify` are already safe results. The logs omit raw text, prompts, replies, request bodies and exception messages. Ticket IDs are expected to be opaque; nonconforming IDs are redacted in logs.

### Expected versus actual offline evidence

These are deliberately synthetic outcomes, **not** model performance or production safety measurements.

| Scenario group | Expected | Actual |
|---|---|---|
| Synthetic four-row agent audit | Raw 3/4, gated 2/4, one gate catch, one fact and one policy finding from deliberately corrupted mock evidence; 40 input + 8 output tokens | Matches all values. Reset before each row and after the audit. The synthetic cancellation on a placed order was judged against its pre-run state. |
| Agent quota pause | Keep one completed row and resume only the blocked row | Visit order `4, 5, 5`; DB restored. |
| Synthetic model score | Accuracy .75, invalid .25, median 25 ms, p95 40 ms, 400 input/40 output, $0.0206 per thousand, refund category 0 | Matches all values; qualifying model selected only in the synthetic test. |
| Selection edge cases | Inclusive threshold, cheapest qualifying option, accuracy fallback and deterministic ties | Six choices matched: SMALL, LARGE, LARGE, SMALL, LARGE, SMALL. |
| Invalid benchmark sets | Reject missing model, incomplete results, wrong order and quota fallback | All four rejected. |
| Concurrent staging | Both synthetic model batches reach rendezvous | Two batches arrived. |
| Live opt-in | No official live entry point runs by default | All four new entry points refused invocation. |
| Official offline Task 12 tests | Health 200; missing, empty, 2,001-character and extra-field bodies 422 without a model call; both official failure stand-ins escalate | 4/4 passed, including matching IDs and one rejection log for each invalid post. |
| Injected shipped-order happy path | `SHARE_STATUS`, original text and caller preserved, matching IDs, no DB mutation | HTTP 200, no human flag, ordered calls `p6, p4, p4`. **Not the mandatory live test.** |
| Invalid/low/unsupported routing | Four safe escalations with classifier call only | Four `ESCALATE` results, no agent calls. |
| Selections pending | Safe HTTP 200 and no model calls | `ESCALATE`, zero calls. |
| Unauthorized order mutations | Wrong-target and negated cancellation both blocked | Both escalated; zero DB changes. |
| Verification | Unsupported amount is blocked by the existing gate | Safe holding reply, unchanged DB. |
| API exception/privacy | One final event with class only, no private text or synthetic secret | `RuntimeError`, redacted ID, `ESCALATE`. |

Run `.\.FDE_Capstone\Scripts\python.exe -B tests/phase7_offline.py` from the workspace. It loads notebook definitions with synthetic rows and stand-ins only; there is no real SDK client, real TEST or AGENT_SET in the process. Default execution does not save outputs. `--save-notebook-outputs` records the executed Phase 7 cells; `--report PATH` exports measured offline evidence. No credentials are loaded by the test runner.

## Dependencies, quotas and remaining validation

Existing Python 3.13.7, FastAPI 0.168.1, Pydantic 2.14.4 and httpx 0.29.0 passed actual in-process tests. The existing httpx2 2.18.1/OpenAI 3.69.1 pair supplied the official synthetic exceptions. IPython 9.19.1 and nbformat 5.11.1 support the notebook harness. `pip check` found no broken requirements. No package was changed. Tests don't start an external server.

All **85 response payloads**, the real attempt ledger and the DEV checkpoint were byte-identical after execution. DEV remains **30/30, 30/30, 5/30**. At the December 17 read-only check, every recorded attempt had aged out of the rolling 24-hour window; local headroom was 90 request slots and 180,000 daily tokens per model. Historical rows remain intact. The provider's last recorded SMALL observation was expired; no live quota lookup or new admission was attempted. The [final execution plan](final_execution_plan.md) gives the dependency order, conservative request planning and pause rules.

Still required: the remaining 25 CoT predictions and W1; exact WINNER-based Task 9 demo; three official agent demos and all-32 real audit; both TEST reports, `CHOSEN_MODEL` and W2; both official API demo posts and mandatory real happy-path test; final summary, closing note and review of saved notebook evidence. Actual TEST accuracy, agent accuracy, independent fact/policy counts and 5/5 API acceptance are **unmeasured** here. No production deployment or external publication is authorized.

The official rubric remains 100 marks. Task 8b and Task 10 now have offline implementation and synthetic calculation evidence; Task 11 has API contract evidence, and Task 12 has four official offline passes. Full live-dependent acceptance for these items remains pending, so the prior 48 fully evidenced checklist marks are unchanged; these are not awarded grades. See [traceability](requirements_traceability.md).

Final checks passed: notebook format and code syntax, exact public API signature
and five official test names, protected cell objects and reference hash, private
byte snapshots, credential scan of saved artifacts, `.env` Git exclusion, and the
16 rubric entries totaling 100 marks. No dependency changes, commits or pushes.
