# Phase 3 completion and recovery report

Date: 2026-12-16 11:19:15 IST. Task 5 remains partially evaluated; WINNER/W1 require all
three complete DEV reports. Tasks 3/4 and the frozen prompts remain approved.
See [DEV accounting audit](dev_accounting_recovery.md) for the confirmed defect,
fix, ten offline checks, actual usage, exact quota evidence and reset times.

## DEV progress

| Version | Persisted predictions | Remaining | Status |
|---|---:|---:|---|
| v1-zero | 30/30 | 0 | Complete |
| v2-fewshot | 30/30 | 0 | Complete |
| v3-cot | 5/30 | 25 | Partial |

## Complete comparative metrics available so far

| Version | n | Accuracy | Invalid | Human | Input | Output | Tokens/ticket | Median ms | P95 ms | USD/1k |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| v1-zero | 30 | 0.9333 | 0.0000 | 0.2000 | 12841 | 1455 | 476.53 | 30036.25 | 52876.90 | 0.0902257 |
| v2-fewshot | 30 | 0.9333 | 0.0000 | 0.2000 | 19381 | 1453 | 694.47 | 60088.70 | 60632.10 | 0.1272617 |
| v3-cot | Pending full 30 | — | — | — | — | — | — | — | — | — |

| Label recall | v1-zero | v2-fewshot | v3-cot |
|---|---:|---:|---:|
| cancel_order | 1.0000 | 1.0000 | Pending |
| change_order | 1.0000 | 1.0000 | Pending |
| place_order | 1.0000 | 1.0000 | Pending |
| track_order | 1.0000 | 1.0000 | Pending |
| check_refund_policy | 1.0000 | 1.0000 | Pending |
| get_refund | 0.5000 | 0.5000 | Pending |
| track_refund | 1.0000 | 1.0000 | Pending |
| change_shipping_address | 1.0000 | 1.0000 | Pending |
| set_up_shipping_address | 1.0000 | 1.0000 | Pending |
| delivery_options | 1.0000 | 1.0000 | Pending |
| delivery_period | 0.5000 | 0.5000 | Pending |
| check_cancellation_fee | 1.0000 | 1.0000 | Pending |
| OTHER | 1.0000 | 1.0000 | Pending |

| Category accuracy | v1-zero | v2-fewshot | v3-cot |
|---|---:|---:|---:|
| ORDER | 1.0000 | 1.0000 | Pending |
| REFUND | 0.8333 | 0.8333 | Pending |
| SHIPPING | 1.0000 | 1.0000 | Pending |
| DELIVERY | 0.7500 | 0.7500 | Pending |
| CANCEL | 1.0000 | 1.0000 | Pending |
| OTHER | 1.0000 | 1.0000 | Pending |

The audit report includes escalation correctness and the measured misclassified
records for each complete version. Incomplete CoT metrics, overall WINNER and W1
are not fabricated. The official highest-accuracy/fewer-tokens selection rule is
unchanged. One ticket on DEV is 3.33 percentage points, so small differences need
careful interpretation after all versions finish.

## Usage, integrity and blocker

This run made 15 actual SMALL requests (9,481 input/744 output tokens),
0 gateway cache replays and zero LARGE inference requests. All 70 prior
cached payloads were preserved; total cache entries are 85.
Existing prefix predictions and the complete v1 report are unchanged.

Successful daily reservations now settle to actual usage; the corrected pre-run
headroom was 139,760 tokens, not 6,797. Remaining local headroom is 2 requests
and 129,535 daily tokens. The two-attempt retry allowance and 90-request
rolling24h target stop further inference. Earliest next local admission:
2026-12-16 20:03:15 IST; all 25 remaining requests plus retries can fit the
request counter no earlier than 2026-12-17 09:39:16 IST, assuming no intervening usage.
No new provider429 occurred. See the audit for provider observations and caveats.

All Phase 2 results, prompt/split hashes, official graders, Task 6 outputs,
reference notebook and main.py remain unchanged. No TEST inference or Task 7+.
Schema/parser/classifier/metrics/recovery tests from prior phases remain preserved;
the accounting fix passed ten targeted cases and four transport regression groups.
Task 5 is partial; W1 pending; no new rubric marks are claimed. Task 6 remains
complete offline with 19/19 tests; see [Phase 4 report](phase4_completion.md).
