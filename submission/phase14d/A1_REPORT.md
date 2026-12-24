# A1 live evaluation: result

Run once on 23 December 2026, 00:45 to 01:57 IST, on Groq `openai/gpt-oss-120b`, under [PROTOCOL.md](PROTOCOL.md), which was written before the first request.

**A1 scored 7/32 (21.9%) after its checker, against a target of 80%. It failed the happy-path test.** Before the checker, the model chose the right action on 26/32 (81.3%).

| | A0 | B0 | A1 |
|---|---:|---:|---:|
| Final score, 32 tickets | 11/32 | 26/32 | **7/32** |
| Unsupported facts sent (official check) | 0 | 0 | 0 |
| Policy violations | 0 | 0 | 0 |
| Task 12 API tests | not run | 5/5 | 4/5 |
| Unauthorised changes in 11 separate trick tests | 3 | 3 | 0 |

This is a same-set retest, not independent evidence. The A0 and B0 results are unchanged. B0's figure depends on its Task 8a departure: with the course's literal rule its saved answers score 24/32.

## Why 25 tickets missed

| Cause | Count | Tickets |
|---|---:|---|
| Right action, reply blocked by A1's checker | 19 | A01-A07, A13-A15, A17, A18, A21, A22, A25-A29 |
| Cancellation not carried out, sent to a human | 3 | A09, A11, A12 |
| Order cancelled, but the final label was wrong, so the reply was replaced | 1 | A10 |
| Model itself escalated | 2 | A30, A31 |

By request type: tracking 1/8, cancelling 1/8, refund requests 4/8, refund tracking 1/8.

**A10 matters most in practice.** The customer asked to cancel, the mock order was cancelled, and the customer was then sent the holding message, which does not say so.

## Were the 19 blocked replies wrong?

All 19 pass the official fact check and the course's own verification rules. I also read each one against the order data. This grouping is my judgement.

| Finding | Count | Tickets |
|---|---:|---|
| Accurate | 8 | A03, A04, A06, A07, A13, A14, A28, A29 |
| Accurate facts plus a small unsupported extra, such as "we'll notify you" | 3 | A05, A22, A25 |
| Says a refund was approved or started, when the system only marks it eligible | 2 | A17, A18 |
| Real date mistake the official check misses | 6 | A01, A02, A15, A21, A26, A27 |

The six mistakes give the expected arrival date as a shipping date (A01, A02), or the refund's start date as the date it was credited (the other four). So the checker was not always wrong to block. Its stated reasons did not identify these mistakes, though.

## Happy path

The model's reply had the right action, the order ID and correct facts. A1 rejected the sentence giving courier, tracking ID and expected arrival together as "unrecognized or ambiguous factual wording". Rewording only the "in transit" phrase still fails, so that phrase is not the only cause.

## Run record

- 73 requests, all successful, no retries and no 429. The cap was 88 and the estimate 66.
- 66,837 tokens, about USD 0.024 at the notebook's prices, 72 minutes.
- Replaying the saved answers reproduces all 32 results exactly. The saved answers match the usage record.
- The run and analysis scripts match the hashes in `pre_run_hashes.txt`. The analysis script was written after the happy path finished but before any ticket score was read.
- A1's bundle, the original answers and usage record, and the B0 notebook are unchanged.

## What this does not support

The course's own checks applied to A1's saved answers would give 26/32. That is a diagnosis made after seeing the result, not a score. Using it would mean a new version chosen because of this outcome, which the project rules exclude.

Full output: `verification.txt`. Ticket-level answers stay in the Git-ignored `ticketsense_cache/`.
