# Phase 10B LARGE held-out benchmark — COMPLETE (60/60)

**Completed 20 Dec 2026, 10:58:17 IST.** All 60 held-out TEST predictions are complete for both `openai/gpt-oss-20b` (SMALL, Phase 10A) and `openai/gpt-oss-120b` (LARGE, Phase 10B) using the frozen `v1-zero` prompt.

- **SMALL (`openai/gpt-oss-20b`):** `50/60` (`83.33%`), `0.00%` invalid, `23.33%` human escalation, `480.25` tok/t, `$0.091393/1k` (`$0.456963/day` at 5,000), `p50=497.2 ms` / `p95=613.3 ms`.
- **LARGE (`openai/gpt-oss-120b`):** `50/60` (`83.33%`), `0.00%` invalid, `26.67%` human escalation, `484.35` tok/t, `$0.180894/1k` (`$0.904469/day` at 5,000), `p50=585.0 ms` / `p95=1,347.7 ms`.
- **Official `CHOSEN_MODEL`:** **`openai/gpt-oss-20b`** (tie at `50/60` / `83.33%`; neither model meets the `>= 85%` target; official `choose_benchmark_model` tie-break selects lower `cost_per_1k`).
- **SMALL vs LARGE intent agreement:** `54/60` (`90.00%`).
- **Notebook state:** Frozen measured globals `TEST_RESULTS` and `CHOSEN_MODEL` added in cell `phase10-test-evidence` (right after `sta-039`); W2 (`sta-040`) completed with measured results.

## Full 60/60 model comparison (`v1-zero`, held-out TEST)

| Metric | SMALL (`openai/gpt-oss-20b`) | LARGE (`openai/gpt-oss-120b`) |
| --- | --- | --- |
| Correct / incorrect | 50 / 10 | 50 / 10 |
| Intent accuracy | 83.33% (target ≥85% — **unmet**) | 83.33% (target ≥85% — **unmet**) |
| Invalid output rate | 0.00% (0/60) | 0.00% (0/60) |
| Human escalation rate | 23.33% (14/60) | 26.67% (16/60) |
| Prompt / completion tokens | 25,736 / 3,079 | 25,736 / 3,325 |
| Tokens per ticket | 480.25 | 484.35 |
| Cost per 1,000 tickets | $0.091393 | $0.180894 |
| Cost per day (5,000 tickets) | $0.456963 | $0.904469 |
| Official latency (median / P95) | 497.2 ms / 613.3 ms | 585.0 ms / 1,347.7 ms |

### Per-category accuracy (60 rows)

| Category | Support | SMALL | LARGE | Difference |
| --- | --- | --- | --- | --- |
| ORDER | 16 | 87.50% (14/16) | 87.50% (14/16) | Tie |
| REFUND | 12 | 75.00% (9/12) | 75.00% (9/12) | Tie |
| SHIPPING | 8 | 100.00% (8/8) | 100.00% (8/8) | Tie |
| DELIVERY | 8 | **62.50% (5/8)** | 50.00% (4/8) | SMALL +12.50 pp |
| CANCEL | 4 | 75.00% (3/4) | 75.00% (3/4) | Tie |
| OTHER | 12 | 91.67% (11/12) | **100.00% (12/12)** | LARGE +8.33 pp |

### Per-label recall (LARGE, 60 rows)

| Intent | Support | SMALL Recall | LARGE Recall |
| --- | --- | --- | --- |
| cancel_order | 4 | 100.00% | 100.00% |
| change_order | 4 | 100.00% | 100.00% |
| place_order | 4 | 50.00% | 50.00% |
| track_order | 4 | 100.00% | 100.00% |
| check_refund_policy | 4 | 75.00% | 75.00% |
| get_refund | 4 | 100.00% | 75.00% |
| track_refund | 4 | 50.00% | 75.00% |
| change_shipping_address | 4 | 100.00% | 100.00% |
| set_up_shipping_address | 4 | 100.00% | 100.00% |
| delivery_options | 4 | 75.00% | 75.00% |
| delivery_period | 4 | 50.00% | 25.00% |
| check_cancellation_fee | 4 | 75.00% | 75.00% |
| OTHER | 12 | 91.67% | 100.00% |

## Phase 10B resume execution (`TEST-37..60`, 20 Dec 2026)

- **Preflight at `2026-12-20 10:43:10 IST`:** `openai/gpt-oss-120b` had `28/90` local rolling-24h slots free (`62` active events, oldest expiring `15:20:22 IST`), `132,540/180,000` local daily tokens free, and `8/8` 60s slots / `7,000` 60s tokens free. Previous provider header observation (`50` at `19 Dec 20:49:21 IST`) had expired. `24` remaining rows + `2` retry reserve = `26` slots required → **ADMITTED**.
- **Execution:** `24` sequential `classify_batch` calls (`TEST-37..60`), `0` cache hits, `24/24` SDK attempts succeeded on attempt 1, `0` retries, `0` real 429s, `0` SMALL requests.
- **Actual usage (resume leg):** `10,285` input + `1,308` output tokens (`62,817` cumulative minute reservations).
- **Total Phase 10B usage (all 60 LARGE rows):** `25,736` input + `3,325` output tokens (`60/60` successes on attempt 1).
- **Timing (resume leg, `TEST-37..60`):**
  - Min dispatch spacing: `7.509 s`
  - SDK dispatch latency: `605.8 ms` median / `1,380.3 ms` P95
  - Admission wait: `7,203.1 ms` median / `52,045.2 ms` P95
  - End-to-end wall latency: `8,448.2 ms` median / `52,577.2 ms` P95
- **State growth:** `llm_cache.json` `343 -> 367` entries; `inference_usage.json` `349 -> 373` events.

### Resume leg ticket-by-ticket outcomes (`TEST-37..60`, LARGE)

| Ticket | Expected | Predicted | Correct | Valid | Human | Tokens (in+out) | Latency (ms) | Wall (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TEST-37 | delivery_options | delivery_options | Yes | Yes | No | 426+47 | 645.4 | 650.9 |
| TEST-38 | delivery_options | place_order | No | Yes | No | 427+82 | 1,357.3 | 8,212.5 |
| TEST-39 | delivery_options | delivery_options | Yes | Yes | No | 426+47 | 395.0 | 51,619.3 |
| TEST-40 | delivery_options | delivery_options | Yes | Yes | No | 432+45 | 609.7 | 7,722.4 |
| TEST-41 | delivery_period | track_order | No | Yes | No | 431+69 | 619.4 | 52,583.5 |
| TEST-42 | delivery_period | track_order | No | Yes | No | 427+41 | 509.0 | 7,394.3 |
| TEST-43 | delivery_period | track_order | No | Yes | No | 431+72 | 324.4 | 52,387.9 |
| TEST-44 | delivery_period | delivery_period | Yes | Yes | No | 431+65 | 517.2 | 7,703.7 |
| TEST-45 | check_cancellation_fee | OTHER | No | Yes | Yes | 425+49 | 487.2 | 52,541.8 |
| TEST-46 | check_cancellation_fee | check_cancellation_fee | Yes | Yes | No | 429+66 | 1,388.8 | 8,409.5 |
| TEST-47 | check_cancellation_fee | check_cancellation_fee | Yes | Yes | No | 430+55 | 484.6 | 51,674.7 |
| TEST-48 | check_cancellation_fee | check_cancellation_fee | Yes | Yes | No | 430+54 | 592.3 | 7,609.4 |
| TEST-49 | OTHER | OTHER | Yes | Yes | Yes | 426+48 | 745.4 | 52,737.1 |
| TEST-50 | OTHER | OTHER | Yes | Yes | Yes | 425+54 | 995.0 | 7,752.5 |
| TEST-51 | OTHER | OTHER | Yes | Yes | Yes | 431+50 | 798.0 | 52,433.8 |
| TEST-52 | OTHER | OTHER | Yes | Yes | Yes | 429+46 | 979.5 | 7,793.4 |
| TEST-53 | OTHER | OTHER | Yes | Yes | Yes | 430+52 | 618.1 | 52,083.6 |
| TEST-54 | OTHER | OTHER | Yes | Yes | Yes | 423+56 | 1,468.4 | 8,443.2 |
| TEST-55 | OTHER | OTHER | Yes | Yes | Yes | 426+55 | 372.7 | 51,384.8 |
| TEST-56 | OTHER | OTHER | Yes | Yes | Yes | 431+46 | 615.5 | 7,835.1 |
| TEST-57 | OTHER | OTHER | Yes | Yes | Yes | 425+53 | 579.8 | 52,440.7 |
| TEST-58 | OTHER | OTHER | Yes | Yes | Yes | 430+52 | 602.4 | 7,634.1 |
| TEST-59 | OTHER | OTHER | Yes | Yes | Yes | 431+48 | 504.4 | 52,361.2 |
| TEST-60 | OTHER | OTHER | Yes | Yes | Yes | 433+56 | 1,347.7 | 8,453.2 |

## Post-Phase-10B quota snapshot (`2026-12-20 10:58:50 IST`)

| Model | Active <24h events | Local daily slots free | Local daily tokens free | Local 60s slots free | Provider RPD observation |
| --- | --- | --- | --- | --- | --- |
| `openai/gpt-oss-20b` (`CHOSEN_MODEL`) | 0 | **90 / 90** | **180,000 / 180,000** | 8 / 8 | Expired (`40` at `18 Dec 13:47:23 IST`, reset `19 Dec 04:11:23 IST`) |
| `openai/gpt-oss-120b` (`AGENT_MODEL`) | 86 | **4 / 90** | **120,947 / 180,000** (`59,053` charged; `301,528` raw reserved) | 6 / 8 | **`76` remaining** at `20 Dec 10:58:17 IST` (reset `20 Dec 16:43:53 IST`, `5h45m36s`), `7,501` minute tokens |

- Earliest LARGE rolling-24h expiration: **`2026-12-20 15:20:22 IST`** (when the `15:00` IST wave frees `+26` slots).
- Task 11/12 live API validation is **not yet executed** and requires separate approval. See [final_execution_plan.md](final_execution_plan.md#task-11--task-12-live-api-validation-plan-prepared-not-executed).

## Preserved artifacts

- Full ordered checkpoint (60 SMALL + 60 LARGE, `TEST_RESULTS`, `CHOSEN_MODEL`, `logs`): [phase10b_large_checkpoint.json](phase10b_large_checkpoint.json).
- First official `AGENT_REPORT` (`11/32`, `34.38%`), Phase 9D offline replay (`26/32`, `81.25%`), and `AGENT_REPORT_PHASE9E` (`26/32`, `81.25%`) remain separately preserved.
- Earlier Phase 10B prefix (`TEST-01..36`, `31/36`) and pause evidence remain preserved inside the checkpoint and git history.
