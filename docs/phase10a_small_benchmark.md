# Phase 10A SMALL held-out benchmark

Complete SMALL benchmark, 60/60 scored. No admission or provider stop recorded.

SMALL scored 50/60 (83.33%), one correct prediction below the 51/60 required by the 85% acceptance threshold.

## Method and preflight

The run used `openai/gpt-oss-20b`, the frozen `v1-zero` DEV winner and the original 60 held-out TEST records in their official order. It used Task 10's Task 9 classifier and official `score` function. The combined entry point would also run LARGE, so this phase staged only its SMALL inputs, one row at a time, through `classify_batch`, preserving the two-attempt retry reserve for the next uncached row. No TEST row was used as a prompt example. No prompt was changed or tuned.

The preflight found 60 uncached rows and 0 matching cached rows. It estimated 157,036 reserved tokens and 5,264 additional tokens for retry headroom. SMALL had 65 local rolling-day slots and 166,999 daily tokens available. Its earlier provider observation had expired. At 18 Dec 2026, 13:18:20 IST, SMALL headers showed 98 daily requests and 7416 minute tokens remaining. The recorded reset durations were 28m48s for requests and 4.38s for tokens.

## SMALL measurements

| Metric | Measured value |
| --- | --- |
| Correct / incorrect | 50 / 10 |
| Intent accuracy | 83.33% |
| Invalid output rate | 0.00% (0/60) |
| Human escalation rate | 23.33% (14/60) |
| Recorded input / output tokens | 25,736 / 3,079 |
| Tokens per ticket | 480.25 |
| Estimated USD per 1,000 tickets | $0.091393 |
| Official classifier latency | 497.2 ms median / 613.3 ms P95 |
| Measured admission waiting | 7,256.8 ms median / 52,163.7 ms P95 |
| End-to-end wall latency | 7,923.1 ms median / 52,796.0 ms P95 |
| Successful SDK dispatch latency | 493.1 ms median / 609.0 ms P95 |

Intent accuracy follows the notebook's intent equality rule. Schema validity and the human-escalation rate are measured separately. The official latency is the classifier's recorded gateway latency. The SDK-only timing isolates successful dispatches. Admission and end-to-end measurements include the recorded local pacing where applicable. The estimate per thousand uses the notebook's fixed rates of USD 0.17 per million input and USD 0.36 per million output tokens.

### Per-label recall

| Intent | Scored support | Correct | Recall |
| --- | --- | --- | --- |
| cancel_order | 4 | 4 | 100.00% |
| change_order | 4 | 4 | 100.00% |
| place_order | 4 | 2 | 50.00% |
| track_order | 4 | 4 | 100.00% |
| check_refund_policy | 4 | 3 | 75.00% |
| get_refund | 4 | 4 | 100.00% |
| track_refund | 4 | 2 | 50.00% |
| change_shipping_address | 4 | 4 | 100.00% |
| set_up_shipping_address | 4 | 4 | 100.00% |
| delivery_options | 4 | 3 | 75.00% |
| delivery_period | 4 | 2 | 50.00% |
| check_cancellation_fee | 4 | 3 | 75.00% |
| OTHER | 12 | 11 | 91.67% |

### Per-category accuracy

| Category | Scored support | Correct | Accuracy |
| --- | --- | --- | --- |
| ORDER | 16 | 14 | 87.50% |
| REFUND | 12 | 9 | 75.00% |
| SHIPPING | 8 | 8 | 100.00% |
| DELIVERY | 8 | 5 | 62.50% |
| CANCEL | 4 | 3 | 75.00% |
| OTHER | 12 | 11 | 91.67% |

### Per-ticket outcomes

| Ticket | Expected | Predicted | Correct | Schema valid | Human escalation |
| --- | --- | --- | --- | --- | --- |
| TEST-01 | cancel_order | cancel_order | Yes | Yes | No |
| TEST-02 | cancel_order | cancel_order | Yes | Yes | No |
| TEST-03 | cancel_order | cancel_order | Yes | Yes | No |
| TEST-04 | cancel_order | cancel_order | Yes | Yes | No |
| TEST-05 | change_order | change_order | Yes | Yes | No |
| TEST-06 | change_order | change_order | Yes | Yes | No |
| TEST-07 | change_order | change_order | Yes | Yes | No |
| TEST-08 | change_order | change_order | Yes | Yes | No |
| TEST-09 | place_order | OTHER | No | Yes | Yes |
| TEST-10 | place_order | OTHER | No | Yes | Yes |
| TEST-11 | place_order | place_order | Yes | Yes | No |
| TEST-12 | place_order | place_order | Yes | Yes | No |
| TEST-13 | track_order | track_order | Yes | Yes | No |
| TEST-14 | track_order | track_order | Yes | Yes | No |
| TEST-15 | track_order | track_order | Yes | Yes | No |
| TEST-16 | track_order | track_order | Yes | Yes | No |
| TEST-17 | check_refund_policy | check_refund_policy | Yes | Yes | No |
| TEST-18 | check_refund_policy | track_refund | No | Yes | No |
| TEST-19 | check_refund_policy | check_refund_policy | Yes | Yes | No |
| TEST-20 | check_refund_policy | check_refund_policy | Yes | Yes | No |
| TEST-21 | get_refund | get_refund | Yes | Yes | No |
| TEST-22 | get_refund | get_refund | Yes | Yes | No |
| TEST-23 | get_refund | get_refund | Yes | Yes | No |
| TEST-24 | get_refund | get_refund | Yes | Yes | No |
| TEST-25 | track_refund | OTHER | No | Yes | Yes |
| TEST-26 | track_refund | track_refund | Yes | Yes | No |
| TEST-27 | track_refund | get_refund | No | Yes | No |
| TEST-28 | track_refund | track_refund | Yes | Yes | No |
| TEST-29 | change_shipping_address | change_shipping_address | Yes | Yes | No |
| TEST-30 | change_shipping_address | change_shipping_address | Yes | Yes | No |
| TEST-31 | change_shipping_address | change_shipping_address | Yes | Yes | No |
| TEST-32 | change_shipping_address | change_shipping_address | Yes | Yes | No |
| TEST-33 | set_up_shipping_address | set_up_shipping_address | Yes | Yes | No |
| TEST-34 | set_up_shipping_address | set_up_shipping_address | Yes | Yes | No |
| TEST-35 | set_up_shipping_address | set_up_shipping_address | Yes | Yes | No |
| TEST-36 | set_up_shipping_address | set_up_shipping_address | Yes | Yes | No |
| TEST-37 | delivery_options | delivery_options | Yes | Yes | No |
| TEST-38 | delivery_options | place_order | No | Yes | No |
| TEST-39 | delivery_options | delivery_options | Yes | Yes | No |
| TEST-40 | delivery_options | delivery_options | Yes | Yes | No |
| TEST-41 | delivery_period | delivery_period | Yes | Yes | No |
| TEST-42 | delivery_period | track_order | No | Yes | No |
| TEST-43 | delivery_period | track_order | No | Yes | No |
| TEST-44 | delivery_period | delivery_period | Yes | Yes | No |
| TEST-45 | check_cancellation_fee | check_cancellation_fee | Yes | Yes | No |
| TEST-46 | check_cancellation_fee | check_cancellation_fee | Yes | Yes | No |
| TEST-47 | check_cancellation_fee | check_refund_policy | No | Yes | No |
| TEST-48 | check_cancellation_fee | check_cancellation_fee | Yes | Yes | No |
| TEST-49 | OTHER | OTHER | Yes | Yes | Yes |
| TEST-50 | OTHER | OTHER | Yes | Yes | Yes |
| TEST-51 | OTHER | OTHER | Yes | Yes | Yes |
| TEST-52 | OTHER | OTHER | Yes | Yes | Yes |
| TEST-53 | OTHER | OTHER | Yes | Yes | Yes |
| TEST-54 | OTHER | OTHER | Yes | Yes | Yes |
| TEST-55 | OTHER | OTHER | Yes | Yes | Yes |
| TEST-56 | OTHER | OTHER | Yes | Yes | Yes |
| TEST-57 | OTHER | OTHER | Yes | Yes | Yes |
| TEST-58 | OTHER | OTHER | Yes | Yes | Yes |
| TEST-59 | OTHER | OTHER | Yes | Yes | Yes |
| TEST-60 | OTHER | track_order | No | Yes | No |

### First three official structured LOG_LINES

```json
{"request_id": "d1421f19", "ticket_id": "TEST-01", "model": "openai/gpt-oss-20b", "prompt_version": "v1-zero", "intent": "cancel_order", "needs_human": false, "latency_ms": 496.6, "tokens": 469, "attempts": 1, "decided_by": "ai"}
{"request_id": "96c482da", "ticket_id": "TEST-02", "model": "openai/gpt-oss-20b", "prompt_version": "v1-zero", "intent": "cancel_order", "needs_human": false, "latency_ms": 535.8, "tokens": 470, "attempts": 1, "decided_by": "ai"}
{"request_id": "7fb58b5e", "ticket_id": "TEST-03", "model": "openai/gpt-oss-20b", "prompt_version": "v1-zero", "intent": "cancel_order", "needs_human": false, "latency_ms": 460.1, "tokens": 473, "attempts": 1, "decided_by": "ai"}
```

## Actual inference and remaining quota

Phase 10A made **60 SMALL SDK attempts**, with 60 successes with known usage. The ledger recorded **25,736 input and 3,079 output tokens** of actual known usage. Attempt statuses were {'success': 60}. Phase 10A made zero LARGE requests. The scored prefix includes 0 cache replays. All 195 pre-phase cache entries were preserved and the cache now contains 255 entries. Scored prediction tokens and ledger consumption are reported separately so a replay cannot be counted as new provider usage.

Across dispatches, cumulative conservative reservations were 157,036 tokens. Uncertain outcomes retain 0 reserved tokens in daily accounting. Peak use in any 60.1-second interval was 2 requests and 5,259 reserved tokens. The minimum observed dispatch spacing was 7.507 seconds. At 18 Dec 2026, 13:47:23 IST, SMALL headers showed 40 daily requests and 7489 minute tokens remaining. The recorded reset durations were 14h24m0s for requests and 3.832s for tokens.

Quota snapshot at 18 Dec 2026, 17:48:38 IST.

| Model | Local daily request slots | Local daily tokens | Local minute request slots | Local minute tokens | Provider request observation |
| --- | --- | --- | --- | --- | --- |
| 20b | 30 | 151185 | 8 | 7000 | 40 observed, reset 19 Dec 2026, 04:11:23 IST |
| 120b | 2 | 68574 | 8 | 7000 | 52 observed, reset 19 Dec 2026, 00:44:45 IST |

## Handoff to the combined comparison

[The preserved SMALL benchmark checkpoint](phase10a_small_checkpoint.json) contains the stable Task 10 identity, hashes, ordered predictions and three logs. A later approved LARGE benchmark can load its SMALL predictions into the existing combined scorer. The official `TEST_RESULTS`, `CHOSEN_MODEL` and W2 remain pending the LARGE measurements.

Phase 9E stays paused at A07 with the same frozen revision, cache namespace and first six scored results. Its snapshot, the original live audit and the Phase 9D replay still match their protected file hashes. Both notebooks, the DEV checkpoint and `main.py` match their preflight hashes.
