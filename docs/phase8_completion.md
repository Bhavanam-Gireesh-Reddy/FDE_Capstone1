# Phase 8 completion

As of 17 Dec 2026, 22:58:35 IST, DEV checkpoints are 30/30 zero-shot, 30/30 few-shot and 30/30 CoT. The Phase 7 snapshots matched all 85 cache values, the DEV progress and the ledger at preflight. The existing Python environment passed dependency checks. Both local rolling windows started empty and the 25 CoT misses each passed admission with two retry slots of headroom.

## DEV comparison

| Prompt | DEV rows | Accuracy | Invalid | Escalation | Input | Output | Tokens/ticket | USD/1,000 | Median ms | P95 ms |
|---|---|---|---|---|---|---|---|---|---|---|
| v1-zero | 30 | 93.33% | 0.00% | 20.00% | 12841 | 1455 | 476.53 | 0.090226 | 30036.25 | 52876.9 |
| v2-fewshot | 30 | 93.33% | 0.00% | 20.00% | 19381 | 1453 | 694.47 | 0.127262 | 60088.7 | 60632.1 |
| v3-cot | 30 | 93.33% | 0.00% | 20.00% | 13711 | 1857 | 518.93 | 0.099980 | 7664.05 | 52781.7 |

Per-label recall:

| Label | v1-zero | v2-fewshot | v3-cot |
|---|---|---|---|
| cancel_order | 100% | 100% | 100% |
| change_order | 100% | 100% | 100% |
| place_order | 100% | 100% | 100% |
| track_order | 100% | 100% | 100% |
| check_refund_policy | 100% | 100% | 100% |
| get_refund | 50% | 50% | 50% |
| track_refund | 100% | 100% | 100% |
| change_shipping_address | 100% | 100% | 100% |
| set_up_shipping_address | 100% | 100% | 100% |
| delivery_options | 100% | 100% | 100% |
| delivery_period | 50% | 50% | 50% |
| check_cancellation_fee | 100% | 100% | 100% |
| OTHER | 100% | 100% | 100% |

Per-category accuracy:

| Category | v1-zero | v2-fewshot | v3-cot |
|---|---|---|---|
| ORDER | 100% | 100% | 100% |
| REFUND | 83% | 83% | 83% |
| SHIPPING | 100% | 100% | 100% |
| DELIVERY | 75% | 75% | 75% |
| CANCEL | 100% | 100% | 100% |
| OTHER | 100% | 100% | 100% |

Official latency columns use the original measured response times, including pacing. SDK intervals below use actual dispatch through completion from the quota ledger. Pre-dispatch time is estimated as recorded response latency minus that SDK interval. It includes quota waiting and local overhead.

| Prompt | Matched attempts | SDK median ms | SDK P95 ms | Pre-dispatch + overhead median ms | Pre-dispatch + overhead P95 ms |
|---|---|---|---|---|---|
| v1-zero | 30 | 649.7 | 816.3 | 29456.9 | 52049.5 |
| v2-fewshot | 30 | 727.5 | 1192.3 | 59360.7 | 59654.7 |
| v3-cot | 30 | 597.3 | 887.7 | 6944.3 | 52180.3 |

## Selection and W1

All three prompts tied at 28 of 30 correct (93.33%), so the official fewer-tokens tie-break selected v1-zero. It used 476.53 tokens per ticket and cost an estimated $0.0902 per 1,000 tickets, compared with 694.47 and $0.1273 for few-shot and 518.93 and $0.1000 for CoT. The additional tokens bought no measured accuracy gain on DEV. The winner recalled only half of the get_refund and delivery_period tickets, where phrasing can blur a new refund request with refund tracking and general delivery time with tracking an existing order. One ticket changes accuracy by 3.33 percentage points on this split, so a difference of one or two tickets would need confirmation on the held-out benchmark.

## Official Task 9 demonstration

| Ticket | Intent | Logical attempts | Cached completion |
|---|---|---|---|
| DEV-01 | cancel_order | 3 | Yes |
| DEV-02 | cancel_order | 3 | Yes |

The provided flaky helper simulated a 429 and a timeout per ticket. Each third attempt reused the matching winner cache entry and emitted one structured log. Phase 6 separately verified exhaustion, safe fallback and the real-429 stop.

## Provider usage and rolling capacity

This checkpoint recorded **25 SMALL SDK attempts**, including 25 known successful responses and 11,424 input plus 1,577 output tokens. Every attempt succeeded, with no real 429 or network retry. The cache grew from 85 to 110 entries. All original payloads and prior DEV predictions matched the snapshots. Official Task 9 replays account for 856 historical input and 88 historical output tokens, and zero new provider tokens. LARGE made zero requests.

| Model | Active attempts | Local slots | Charged tokens | Local daily token headroom | Local minute slots | Local minute token headroom | Provider RPD observation |
|---|---|---|---|---|---|---|---|
| SMALL | 25 | 65 | 13001 | 166999 | 8 | 7000 | 75 remaining through 17 Dec 2026, 23:25:57 IST |
| LARGE | 0 | 90 | 0 | 180000 | 8 | 7000 | Unavailable |

Local limits remain 8 RPM, 7.5 seconds minimum spacing, 90 rolling requests, 7,000 TPM and 180,000 rolling daily tokens. The transport guard accounts for each dispatch and keeps estimates in the minute window. The measured minimum spacing was 7.502 seconds, with no overlapping SDK attempts. Peak usage over a 60.1-second window was 2 requests and 5,503 reserved tokens. Across the run, 68,581 reserved tokens settled to 13,001 daily tokens, releasing 55,580 tokens of daily headroom. A real 429 stops dispatch. Local LARGE capacity was read independently, with no fresh provider LARGE quota observation.

## LARGE planning

The three demos are A01, A10 and A16, all present in the 32-ticket evaluation. Offline inspection found 32 distinct first-message cache keys and zero hits. The 28 rows with an ID need a lookup before a business final, and four reference cancellations normally need a further tool turn. A one-final-per-ticket lower bound is 32 distinct requests with exact demo reuse. A straightforward workflow is about 64 requests, plus up to six duplicate demo turns if histories differ. Cache reuse requires the same model, system and ticket messages, token limit and subsequent observation history with the DB reset.

The unchanged estimator reserved 4,593–4,656 tokens for an initial request and 148,247 across all 32 initial prompts. The legacy estimation helper projects roughly 1,034–1,050 framed input tokens for those prompts. A representative lookup and cancellation previously reserved 5,341 and 5,812 tokens in later turns. For about 64 straightforward calls, plan roughly 70,000–115,000 actual tokens assuming about 1,050–1,500 input plus 50–300 output each. Those are workload estimates. A 4,600–5,800-token admission estimate gives roughly 294,000–371,000 cumulative reservations, which remain in the minute window and settle to actual usage for successful daily accounting.

The cold ceiling is 18 demo and 192 evaluation controller turns, or up to 630 SDK attempts with three transport tries per turn. At the per-request admission ceiling that is up to 4.41 million cumulative reservation tokens. Oversized histories pause before dispatch. The first-message reservations leave room for only one such request per minute. Plan about 32 minutes active at the lower bound, 64–70 minutes for the straightforward workload and up to about 10.5 active hours of pacing for the cold retry ceiling, excluding response, backoff and rolling-window waits. The straightforward run may fit one window if observed tokens settle as estimated. The cold controller ceiling needs at least three request windows and the retry ceiling at least seven. Unknown attempts at full reservations could require up to 26 token windows. Replan from measured charges and provider headers after approval.

## Files and validation

The working notebook stores the measured Task 5 output in sta-025, W1 in sta-026, and the measured cache-only Task 9 execution in phase8-official-task9-demo after sta-037. The notebook passed nbformat validation. All other original cells, notebook metadata, frozen prompts, DEV fingerprint, POOL example IDs, existing DEV reports and the original reference hash passed preservation checks. The traceability matrix and final execution plan reflect this checkpoint.

## Submission status

Task 5, W1 and the exact Task 9 demonstration add 21 evidenced marks to the prior 48, totaling 69 of 100 checklist marks. These are coverage counts.

Remaining work includes the three live LARGE demonstrations and 32-ticket audit, both held-out TEST benchmarks and CHOSEN_MODEL, W2, the live API demonstrations and mandatory real-model happy path, then the final summary and closing note. See [the final execution plan](final_execution_plan.md).
