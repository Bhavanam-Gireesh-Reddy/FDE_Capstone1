# Phase 11A — Offline Readiness and Reproducibility Audit

**Date:** `2026-12-20 11:05 IST`  
**Scope:** Strictly offline audit (`0` live inference requests, `0` functional code edits, `0` Git commits/pushes, `0` dependency installs).  
**Status:** **READY FOR APPROVAL** to execute Phase 11 live API validation once LARGE rolling-24h local quota reopens at **`2026-12-20 15:20:22 IST`**.

---

## 1. Benchmark Checkpoints, `TEST_RESULTS`, `CHOSEN_MODEL`, W2 & Frozen Identities

- **Checkpoint alignment:** `docs/phase10a_small_checkpoint.json` and `docs/phase10b_large_checkpoint.json` match identically on:
  - `identity`: `2b167133507d5f83...`
  - `winner`: `v1-zero`
  - `test_sha256`: `e7101cbbe685d515...`
  - `prompt_sha256`: `46767e65b2bda3ee...`
  - All `60` SMALL (`openai/gpt-oss-20b`) predictions byte-equal.
- **Completeness:** `phase10b_large_checkpoint.json` has `complete=True`, `completed_rows=60`, `stop=None`, continuous ticket IDs `TEST-01..60` for both models.
- **Independent recomputation verified:**
  - `openai/gpt-oss-20b`: `25,736` in / `3,079` out, `480.25` tok/t, `invalid_rate=0.0000`, `needs_human_rate=0.2333`, `50/60` (`83.33%`), `$0.091393/1k`, `$0.456963/day` at 5,000.
  - `openai/gpt-oss-120b`: `25,736` in / `3,325` out, `484.35` tok/t, `invalid_rate=0.0000`, `needs_human_rate=0.2667`, `50/60` (`83.33%`), `$0.180894/1k`, `$0.904469/day` at 5,000.
- **Notebook globals:** `phase10-test-evidence` matches `large_ckpt['TEST_RESULTS']` and `large_ckpt['CHOSEN_MODEL']` (`openai/gpt-oss-20b`) identically.
- **W2 (`sta-040`):** `1,506` chars; covers `50/60` (`83.33%`), unmet `85%` target, category differences (`DELIVERY`, `OTHER`), `p95` latency, cost per 1,000 and per day at 5,000 tickets, risk & switch condition, and why `AGENT_MODEL` remains `LARGE`.

## 2. Ledger Event Reconciliation (`events[349:373]`)

- Total ledger events: **`373`** (event `#349` was the last pre-resume event on `2026-12-19 20:49:21 IST`).
- Exactly **`24`** new events were added during Phase 10B resume (`2026-12-20 10:47:07 – 10:58:16 IST`).
- **All 24** have `model == openai/gpt-oss-120b`, `status == 'success'`, `usage_known == True`.
- **1-to-1 token match:** Every `(prompt_tokens, completion_tokens)` pair matches `TEST-37..60` in exact order (`0` mismatches).
- **Zero wasted quota:** `0` ledger events occurred during the earlier failed dry-run/import window (`10:43–10:46 IST`).

## 3. Requirements Traceability

Updated [requirements_traceability.md](requirements_traceability.md) with:
- `O-T10`: Complete (`50/60` / `83.33%` on both models; `TEST_RESULTS` and `CHOSEN_MODEL = openai/gpt-oss-20b` recorded).
- `O-W02`: Complete (`sta-040`).
- `O-A01`: **UNMET** (`83.33% < 85%` transparently preserved; no prompt tuning or TEST rerun).
- `O-A06`: Complete.

## 4. Notebook Reproducibility & External Path Dependencies

- `TicketSense_Final.ipynb` (`68` cells) contains **zero** references to `.codex`, `.gemini`, or external `scratch/` directories.
- Only `sta-006` and `sta-007` reference `ticketsense_cache` (via the standard local `%TEMP%` directory `C:\Users\hp\AppData\Local\Temp\ticketsense_cache`).
- Frozen evidence cells (`phase9bc-agent-evidence`, `phase9e-agent-evidence`, `phase10-test-evidence`) restore `AGENT_REPORT`, `AGENT_REPORT_PHASE9E`, `TEST_RESULTS`, and `CHOSEN_MODEL` without requiring inference.

## 5. Task 11 & Task 12 Implementation Review

- **API contracts (`sta-043`):** `TicketIn` (`extra='forbid'`, `text` `1..2000`), `TicketOut` (`request_id`, `intent`, `action`, `reply`, `needs_human`), `GET /healthz`, `POST /tickets`, custom 422 handler returning matching `X-Request-ID` header & body, process-local `_TICKET_WORK_LOCK`, safe 200 fallback on exceptions with class-only error logging, and `_ticket_log_id()` redaction preventing arbitrary customer text from leaking into logs.
- **Test contracts (`sta-045`):** `test_healthz`, `test_bad_input_422`, `test_happy_path` (mandatory live on `llm`, asserts `('track_order', 'SHARE_STATUS', False)` and order ID in reply, DB reset in `try/finally`), `test_garbage_model_goes_to_human`, `test_model_down_goes_to_human`.
- **Minor defect / operational note (not modified in audit):** `run_official_api_demo` and `test_happy_path` call sync `llm` directly without an outer batch admission planner. Each SDK attempt still passes through `phase2-quota-guard` (and trips `_QUOTA_TRIPPED` on any real 429), so the runner must verify preflight headroom + 2 retry slots *before* dispatching each live scenario.

## 6. Offline Regression Test Results (Fail-Closed, Zero Network)

All four existing offline regression suites executed inside the network-isolated sandbox with **100% pass rate** and byte-identical cache/ledger/DEV state:

| Suite | Result | Notes |
| --- | --- | --- |
| `tests/phase7_offline.py` | **14/14 scenario groups PASS** (incl. **4/4** official offline Task 12 tests) | Real cache, ledger, DEV checkpoint byte-identical |
| `tests/phase9a_offline.py` | **TASK6 19/19, PHASE5 94/94, Phase 9A 37/37 PASS** | 367 cache entries, ledger, DEV checkpoint byte-identical |
| `tests/phase9d_offline.py` | **21/21 synthetic validations PASS** | No SDK client or network calls |
| `tests/task9_offline.py` | **32/32 Phase 6 async reliability PASS** + cached flaky demo | Byte-identical state; minor stale print label `"actual85-response"` noted below |

## 7. Scenario-Level Admission, Checkpointing & Resume Feasibility

Individual live scenarios **can** be safely admitted, executed, checkpointed, and resumed sequentially without weakening official tests or repeating completed calls:
1. `test_healthz` & `test_bad_input_422` & `test_garbage_model_goes_to_human` & `test_model_down_goes_to_human` — offline, zero quota.
2. `run_official_api_demo` ticket 1 (`A01`) — DB reset before/after; replayable from `llm_cache.json` once completed.
3. `run_official_api_demo` ticket 2 (`TEST-49`) — **already cached on both SMALL and LARGE** (`0` network calls expected).
4. `test_happy_path` (`HAPPY-LIVE`, `KRT-135753`) — DB reset in `try/finally`; replayable from `llm_cache.json` once completed; official `API_TESTS = (5, 5)` recorded only after all 5 official tests pass on their required callers.

## 8. Scenario-Level Quota Requirements (`CHOSEN_MODEL = openai/gpt-oss-20b`)

**Verified cache state (`367` entries):**
- `TEST-49`: **HIT** on SMALL (`ce2be61abc5f...`) and LARGE (`3fb5a8b5fe1d...`).
- `A01`: **MISS** on SMALL (`1d1cfbf793bb...`), **MISS** on plain LARGE agent step 1 (`b4fd19074a05...`).
- `HAPPY-LIVE` (`KRT-135753`): **MISS** on SMALL (`236da31536eb...`), **MISS** on plain LARGE agent step 1 (`b940aa470321...`).

| Scenario | SMALL (`openai/gpt-oss-20b`) typical / worst | LARGE (`openai/gpt-oss-120b`) typical / worst | Notes |
| --- | --- | --- | --- |
| `API Demo — A01` | `1` call (~2,612 res) / `3` SDK attempts | `2` turns (~10.5k res) / `6` turns (`18` SDK attempts) | Cold miss on both |
| `API Demo — TEST-49` | `0` (cache hit) | `0` (cache hit; `OTHER` escalates pre-agent) | Re-verify key before dispatch |
| `test_happy_path` (`KRT-135753`) | `1` call (~2,616 res) / `3` SDK attempts | `2–3` turns (~10.5k–16k res) / `6` turns (`18` SDK attempts) | Mandatory live on `llm` |
| Other 4 official Task 12 tests | `0` | `0` | Forbidden/offline stubs |
| **Total + `+2` retry reserve** | **`4` slots typical / `8` worst** (~5,228 res, ~1,000 actual tok) | **`6–7` slots typical / `38` worst** (~21k–32k res typical, ~6k–10k actual tok) | ~4–6 min active pacing (7k TPM) |

**Current local rolling-24h headroom (`2026-12-20 11:04:31 IST`):**
- **SMALL (`openai/gpt-oss-20b`):** `90/90` slots, `180,000/180,000` tok free (provider obs expired: `40` on `18 Dec 13:47 IST`). **READY locally.**
- **LARGE (`openai/gpt-oss-120b`):** `4/90` slots, `120,947/180,000` tok free (`59,053` charged, `301,528` raw reserved; provider obs: **`76` remaining** at `20 Dec 10:58:17 IST`, reset `16:43:53 IST`). **Locally BLOCKED** until **`2026-12-20 15:20:22 IST`**.
- **LARGE rolloff waves (IST):** `2026-12-20 15:00` **`+26` slots / `+29,992` tok**; `2026-12-20 20:00` **`+36` slots / `+17,468` tok**; `2026-12-21 10:00` **`+24` slots / `+11,593` tok**.

## 9. Review of `sta-048` (`_summary()`) and `sta-049` (Closing Note)

- `sta-048` (provided) reads **`AGENT_REPORT`** (`11/32`, `0.34375`) and does **not** reference `AGENT_REPORT_PHASE9E` (`26/32`, `0.8125`). Keep `sta-048` unmodified.
- When finalizing `sta-049` after Phase 11 live API validation, explicitly state:
  1. Unmet classification accuracy target (`50/60`, `83.33%` on both models vs `>= 85%` target; `CHOSEN_MODEL = openai/gpt-oss-20b` by tie-break).
  2. Both agent audit results kept distinct: original `AGENT_REPORT` (`11/32`, `34.38%`) vs revised `AGENT_REPORT_PHASE9E` (`26/32`, `81.25%`, not an independent held-out set).
  3. Final per-model `budget_report()` token totals and multi-day execution window.
  4. Final `API_TESTS = (5, 5)` status once Phase 11 completes.
- Neither cell was finalized during Phase 11A.

## 10. Repository Security & Submission-Readiness Audit

- **`.gitignore`:** Properly excludes `.env`, `.env.*` (except `.env.example`), `*.key`, `*.pem`, `secrets*`, `.FDE_Capstone/`, `references/`, `/ReferenceNotebookForTicketsense.ipynb`, `llm_cache.json`, `inference_usage.json`, `phase3_dev_progress.json`, `ticketsense_cache/`.
- **Secret scan (filenames/patterns only; no values printed):** `0` hits for `gsk_` or `hf_` across `TicketSense_Final.ipynb` (cells and outputs), `docs/`, `tests/`, and `portfolio/`.
- **`.env`:** Exists locally (never opened or printed); `.env.example` exists as safe template.

## 11. Protected File Integrity & Verification Limitations

`portfolio/frozen-before.json` (`14` entries):
- **`9 MATCH`:** `ReferenceNotebookForTicketsense.ipynb`, `main.py`, `requirements.txt`, `phase10a_small_checkpoint.json`, `tests/phase7_offline.py`, `tests/phase9a_offline.py`, `tests/phase9d_offline.py`, `tests/task9_offline.py`, `phase3_dev_progress.json`.
- **`3 CHANGED` (expected from authorized Phases 9E/10A/10B):** `TicketSense_Final.ipynb`, `llm_cache.json` (`367` entries), `inference_usage.json` (`373` events).
- **`2 UNREADABLE` (sandbox limitation, not bypassed):** `C:\Users\hp\.codex\visualizations\2026\12\15\01a279fb-d4e6-77b0-ba98-18beab59818d\tmp\phase9e_checkpoint.json` and `phase9e_run_manifest.json`.
- **`0 MISSING`.**

## 12. Corrections Applied (Phase 11B)

1. Corrected `phase9e-agent-evidence` line 1 comment in `TicketSense_Final.ipynb` to `"# Frozen, measured output of the revised Phase 9E official live LARGE retest (not an independent held-out set)."` (`AGENT_REPORT_PHASE9E` untouched).
2. Updated `tests/task9_offline.py` final print label from `"actual85-response cache"` to `"actual cache"`; re-verified **32/32 PASS**.
3. Built reproducible workspace runner [scripts/run_phase11_api_validation.py](../scripts/run_phase11_api_validation.py) with model-specific quota admission, `+2` protected retry reserve, `TEST-49` cache check, scenario checkpointing (`docs/phase11_api_checkpoint.json`), status/source distinction (`passed`/`failed`/`quota_blocked`/`not_executed`; `fresh_live`/`cached_replay`/`offline_fixture`), safe redaction, and HTTP 429 stop. Validated offline via `--offline-test` (**PASS**) and `--preflight-only` (**zero inference**).

## 13. Scenario-Level Execution Table & Afternoon Capacity (`2026-12-20 15:20:22 IST`)

After the `15:00` IST rolloff wave, LARGE has **`30/90`** local rolling-24h slots (`+26` roll off; `150,939/180,000` tokens free) and SMALL has **`90/90`** slots (`180,000/180,000` tokens free).

| Order | Scenario | SMALL (typical / worst incl. `+2` reserve) | LARGE (typical / worst incl. `+2` reserve) | Now (`11:07 IST`: `4` LARGE) | Post-`15:20 IST` (`30` LARGE) |
| --- | --- | --- | --- | --- | --- |
| 1 | `test_healthz` | `0 / 0` | `0 / 0` | ADMIT | ADMIT |
| 2 | `test_bad_input_422` | `0 / 0` | `0 / 0` | ADMIT | ADMIT |
| 3 | `test_garbage_model_goes_to_human` | `0 / 0` | `0 / 0` | ADMIT | ADMIT |
| 4 | `test_model_down_goes_to_human` | `0 / 0` | `0 / 0` | ADMIT | ADMIT |
| 5 | `api_demo_A01` | `3 / 5` (~2,612 res) | `4 / 20` (~10.5k res typ) | ADMIT (typ) / **BLOCKED (worst)** | **ADMIT (typ & worst)** |
| 6 | `api_demo_TEST_49` | `0 / 0` (`HIT` verified) | `0 / 0` (`HIT` verified) | ADMIT | ADMIT |
| 7 | `test_happy_path` (`KRT-135753`) | `3 / 5` (~2,616 res) | `5 / 20` (~16k res typ) | **BLOCKED (typ & worst)** | **ADMIT (typ & worst)** |

Each live scenario is safely admissible **individually in worst-case mode** (`20 ≤ 30` slots) once the `15:20:22 IST` wave completes. If `A01` finishes in typical `2–3` turns, `27–28` LARGE slots remain — still sufficient to admit `test_happy_path` in worst-case mode (`20 ≤ 27`).

## 14. Exact Live Execution Command (Awaiting Separate Approval)

```powershell
.\.FDE_Capstone\Scripts\python.exe scripts\run_phase11_api_validation.py --live --admission-mode worst
```

After completion (`API_TESTS = (5, 5)`), record the frozen `API_TESTS` evidence cell, run `_summary()` (`sta-048`), finalize `sta-049`, verify protected file hashes, and prepare the final submission report.
