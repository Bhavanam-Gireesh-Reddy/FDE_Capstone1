# Final execution plan — Phase 10B resume & API validation prep

**Updated 20 Dec 2026, 10:59 IST.** Steps 1–4 are now **complete**: Phase 8 (DEV 90/90, `WINNER=v1-zero`, W1, Task 9 cached demo), Step 3 (`AGENT_REPORT` 11/32 + `AGENT_REPORT_PHASE9E` 26/32), Phase 10A SMALL held-out TEST (`50/60`, `83.33%`), and Phase 10B LARGE held-out TEST (`50/60`, `83.33%`). Official `TEST_RESULTS` and `CHOSEN_MODEL = openai/gpt-oss-20b` (tie-break on lower `cost_per_1k`; neither meets the `>= 85%` target) are recorded in `TicketSense_Final.ipynb` (`phase10-test-evidence`), and W2 (`sta-040`) is complete. **Remaining:** Task 11/12 mandatory live API validation (not yet executed; requires separate approval and LARGE rolling-24h headroom after `2026-12-20 15:20:22 IST`), `_summary()` (`sta-048`), and closing note (`sta-049`). See [Phase 10B benchmark report](phase10b_large_benchmark.md) and the updated Task 11/12 quota table below.

---

*Historical Phase 7 baseline plan preserved below for audit traceability:*

Prepared December 17, 2026 (IST). Phase 7 made no provider calls. This plan does
not authorize the steps below. Run one guarded kernel against the private cache
and ledger; keep the original notebook, prompts, splits and graders fixed.

At the December 17 local inspection, all 88 recorded attempts had aged out of the
rolling 24-hour window. Both models had 90 local request slots and 180,000 local
daily token headroom. Historical records remain intact. The last SMALL provider
observation, from December 16, has expired; there is no fresh provider remainder
for either model. Local ledger headroom is not proof of provider availability.
The verified account caps are 10 RPM, 100 RPD, 8,000 TPM and 200,000 TPD per model.
Keep the existing local 8 RPM, 7.5-second spacing, 90 rolling requests, 7,000 TPM,
180,000 rolling daily tokens and physical concurrency 1. Do not probe a reset or
retry a real 429. Use the existing environment, privately load the key, verify
guard installation and reconcile the real ledger before each live stage.
Use the registered `.FDE_Capstone` kernel and selective initialization rather than
Run All. Restore frozen prompt definitions and the saved DEV checkpoint before
executing Task 5 (`sta-025`); execute later definition cells before invoking their
explicit entry points. Verify installed imports before running any dependency cell.

| Order | Stage and prerequisites | Cold request planning, excluding transport retries | Evidence / stop condition |
|---:|---|---|---|
| 1 | Complete Task 5 with the existing ordered DEV checkpoints. Finish the 25 missing CoT predictions on SMALL; reuse the 65 existing predictions. | 25 SMALL misses. Retain two retry slots per new row. | Publish three complete 30-row reports. The existing rule chooses highest DEV accuracy, breaking ties by fewer tokens per ticket. Write W1 from the measured differences and freeze `WINNER`. A blocked row stays unscored. |
| 2 | Run `await run_official_task9_demo()` after `WINNER` exists. Check both winning DEV cache keys first. | Expected zero; at most two SMALL misses if the keys differ. The two simulated failures per row are not network requests. | Report two attempt-three results and whether the completions were cached. Investigate unexpected misses before sending new calls. |
| 3 | Run the three official Task 7 demos (`run_official_agent_demo()`) on LARGE. Reset DB between demos. Then run `run_official_agent_evaluation(live=True)` sequentially, reset before every ticket. | Up to 18 controller calls for the three demos and up to 192 for 32 evaluation tickets before retries. Exact matching demo histories may replay in the audit. Each controller call can make up to three SDK attempts. | Keep an ordered checkpoint across quota pauses. Only publish `AGENT_REPORT` after all 32 are scored. Save raw/gated actions, official fact/policy audit, catch count/rate and token totals. Target ≥80% final action accuracy, zero unverified replies and zero policy violations; report misses as measured. |
| 4 | With the winning prompt frozen and LARGE capacity checked after the audit, run `await run_official_test_benchmark(live=True)`. Do not inspect held-out outcomes to change prompts. | Up to 60 classification misses per model; each can make up to three SDK attempts. The planner uses exact cache keys and current conservative reservations. | Start both admitted model batches together; physical concurrency remains 1. If quota will not cover the remainder, use subsequent ordered stages. Publish `TEST_RESULTS` and `CHOSEN_MODEL` only at 60/60 for each. Choose cheapest ≥85%; otherwise most accurate, with the coded ties. Write W2 using measured categories, p95, cost per thousand, cost at 5,000/day, and why the agent still uses LARGE. |
| 5 | With real selections in place, call `run_official_api_demo(live=True)` and `run_official_api_tests(live=True)`. These use the in-process TestClient; no server required. | Expect the demo's TEST `OTHER` classification to replay exactly. At most two additional classifier misses for the agent demo and shipped-order happy path, plus up to 12 LARGE controller calls before retries. Check keys and current headroom. | Print two real demo responses and matching IDs. Keep the official `test_happy_path` on `llm`; it may replay authentic cache entries. Record `API_TESTS` from all five official tests, after measuring the real happy path. The offline injected happy path is not a substitute. |
| 6 | Review actual metrics and outputs. Run the provided summary only after all required result globals exist. Write the closing note, review saved outputs and submission files. | Summary and review require no inference. Any clean replay must first pass the quota and cache checks. | Report measured acceptance, not promised passing values. Keep W1/W2/closing note tied to actual results. Confirm the administrative submission channel and separate permission before publication or Git changes. |

Steps 3 and 4 compete for LARGE quota; do not run them simultaneously. Steps 1–2
unlock Task 10, and Task 10 unlocks the official API validation. A cold worst-case
LARGE audit may need multiple rolling windows even without retries. Request counts
are not token estimates: consult the per-prompt byte-based reservation, minute
headroom and retained retry allowance before dispatch. Longer agent histories can
hit the 7,000-token admission bound; pause and report it rather than changing the
frozen inputs or inflating limits.

The DEV checkpoint persists on disk. New Task 8b and Task 10 wrappers retain their
completed prefixes in the active kernel; the response cache and attempt ledger
are persistent. Keep the same kernel when possible. If it must be restarted,
reconstruct from the same ordered fixtures and replay matching cache entries with
mock DB resets, rather than treating an unfinished summary as final. At every
checkpoint snapshot cache and ledger privately. A replay's historical token and
gateway latency values are not new provider usage or current wall time. Compare
stage-specific USAGE deltas and SDK ledger events separately. The exact course
`tokens_for('p4')` report is cumulative within the kernel, including cached
agent steps and earlier demos; capture its before/after delta for audit-only usage.

No Task 10 staging results should be used for prompt development. If a real 429
occurs, stop provider dispatch and keep completed evidence. Stop short of a new
provider attempt when admission is denied; do not count quota placeholders as
predictions or write `WINNER`, `CHOSEN_MODEL` or final reports from partial results.

---

## Task 11 / Task 12 live API validation plan (prepared, not executed)

Prerequisites before running live API validation (requires separate approval after Phase 10B completes):

1. Phase 10B completes `TEST-37..60` (60/60 LARGE), populating `TEST_RESULTS` and `CHOSEN_MODEL`.
2. W2 (`sta-040`) is written from measured `TEST_RESULTS` and `CHOSEN_MODEL`.
3. Fresh quota preflight confirms headroom + 2 retry slots for `CHOSEN_MODEL` and `LARGE` (`AGENT_MODEL`).
4. One active guarded kernel (`_phase7_require_guard()` active; `llm` injected; no stand-in for `test_happy_path`).

### Official test and demo inventory (`sta-043`, `sta-045`)

| Entry point | Test / fixture | Caller | Classifier cache (`v1-zero`) | Agent cache (`LARGE`, plain `sta-031`) | Expected network calls (typical / cold ceiling before retries) |
| --- | --- | --- | --- | --- | --- |
| `run_official_api_demo(live=True)` | `AGENT_SET[0]` (`A01`: `"I can't see the status of order KRT-938487"`) | `llm` (`call_id='p6'` / `'p4'`) | **Miss** on both `SMALL` (`1d1cfbf793bb...`, res 2,612) and `LARGE` (`c991acef0a84...`, res 2,612) | **Miss** (`b4fd19074a05...`, res 5,172; Phase 9E used a private namespace) | 1 classifier + 2 agent typical (up to 6 agent ceiling) |
| `run_official_api_demo(live=True)` | First `TEST` row with `intent == 'OTHER'` (expected `TEST-49`) | `llm` (`call_id='p6'`) | **Hit expected** for `SMALL` (already cached) and for `LARGE` after Phase 10B finishes `TEST-37..60` — re-verify key before dispatch | N/A (`OTHER` escalates before agent) | 0 expected |
| `test_healthz()` | `GET /healthz` | forbidden stub | N/A | N/A | 0 |
| `test_bad_input_422()` | 4 invalid payloads (missing, empty, 2001 chars, extra field) | forbidden stub | N/A | N/A | 0 |
| `test_happy_path()` | `HAPPY-LIVE`: `"Where is my order KRT-135753? Please track it."` (first `shipped` order in `ORDER_IDS`) | **`llm` (mandatory live)** | **Miss** on both `SMALL` (`236da31536eb...`, res 2,616) and `LARGE` (`39f34236dc71...`, res 2,616) | **Miss** (`b940aa470321...`, res 5,176) | 1 classifier + 2–3 agent typical (up to 6 agent ceiling) |
| `test_garbage_model_goes_to_human()` | Invalid model output | `garbage_llm` (offline config) | N/A | N/A | 0 |
| `test_model_down_goes_to_human()` | Simulated model outage | `broken_llm` (offline config) | N/A | N/A | 0 |

### Model-specific quota requirements for Task 11 + Task 12 (post-Phase-10B, `CHOSEN_MODEL = openai/gpt-oss-20b`)

**Selected configuration:** Classifier = `CHOSEN_MODEL = openai/gpt-oss-20b` (SMALL); Agent = `AGENT_MODEL = openai/gpt-oss-120b` (LARGE). `TEST-49` is now a cache hit on **both** models (`SMALL` and `LARGE`).

| Model | Workload (typical / cold ceiling before retries) | Retry reserve | Required slots (typical / worst-case at 3 tries) | Current local rolling-24h headroom (`10:58:50 IST`) | Provider RPD observation | Readiness |
| --- | --- | --- | --- | --- | --- | --- |
| `openai/gpt-oss-20b` (SMALL classifier) | **2 misses** (`A01` + `HAPPY-LIVE`; `TEST-49` cached) | +2 | **4 typical** / 8 worst-case (~5,228 res, ~1,000 actual tok) | **90 / 90 slots**, **180,000 / 180,000 tok** | Expired (`40` on `18 Dec 13:47 IST`) | **READY locally** |
| `openai/gpt-oss-120b` (LARGE agent) | **4–5 agent turns** typical (12 cold ceiling: 6 for `A01` + 6 for `HAPPY-LIVE`) | +2 | **6–7 typical** / 38 worst-case (~21k–32k res typical, ~6k–10k actual tok) | **4 / 90 slots**, **120,947 / 180,000 tok** | **`76` remaining** at `20 Dec 10:58:17 IST` (reset `16:43:53 IST`) | **Locally blocked** until `2026-12-20 15:20:22 IST` (`+26` slots roll off in `15:00` hour) |

- **Active wall time once admitted:** ~4–6 minutes typical (agent turns reserve ~5,172–6,400 tokens each under the 7,000 TPM local budget, so ~1 minute pacing per turn).
- **Earliest execution window:** **`2026-12-20 15:20:22 IST`** (after the `15:00` IST wave restores LARGE local rolling-24h headroom from `4/90` to `30/90` slots, assuming no intervening LARGE usage). Still requires separate explicit approval.
- **Prepared runner (Phase 11B):** [scripts/run_phase11_api_validation.py](../scripts/run_phase11_api_validation.py) — offline self-test & read-only preflight passed (`0` inference). Command once approved after `15:20:22 IST`:
  `.\.FDE_Capstone\Scripts\python.exe scripts\run_phase11_api_validation.py --live --admission-mode worst`

### Notes and minor defects flagged during onboarding

- `run_official_api_demo` and `test_happy_path` use sync `llm` directly with no outer batch admission gate; verify local/provider headroom + 2 retry slots *before* calling them. Each SDK attempt still passes through `phase2-quota-guard`, and a real 429 trips `_QUOTA_TRIPPED` immediately without retry.
- `test_happy_path` asserts `(intent, action, needs_human) == ('track_order', 'SHARE_STATUS', False)` and `'KRT-135753' in body['reply']`; DB is reset in `try/finally`.
- `phase9e-agent-evidence` cell line 1 comment still says `"first complete official live LARGE audit"` (copied from `phase9bc-agent-evidence`). Its variable `AGENT_REPORT_PHASE9E` (0.8125) is distinct from `AGENT_REPORT` (0.34375), which `sta-048` (`_summary()`) reads by default. Keep both separately identifiable when executing `_summary()` and writing `sta-049`.
