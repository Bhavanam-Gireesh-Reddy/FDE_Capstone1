# Phase 11 mandatory API validation

The approved worst-case preflight at 11:11:19 IST on December 20, 2026 blocked the first live scenario. LARGE had four of the 20 rolling request slots required for A01. The 20-slot requirement includes the two-slot retry reserve. The live runner was held at preflight, and no provider request was sent.

## Scenario status

| Order | Scenario | Available evidence | Phase 11 status |
| --- | --- | --- | --- |
| 1 | `test_healthz` | Previously passed with the offline fixture | Pending in the live runner |
| 2 | `test_bad_input_422` | Previously passed with the offline fixture | Pending in the live runner |
| 3 | `test_garbage_model_goes_to_human` | Previously passed with the offline fixture | Pending in the live runner |
| 4 | `test_model_down_goes_to_human` | Previously passed with the offline fixture | Pending in the live runner |
| 5 | Task 11 demo `api_demo_A01` | Requires live admission | Blocked before execution |
| 6 | Task 11 demo `api_demo_TEST_49` | Matching cached classification available | Pending behind A01. No replay performed. |
| 7 | `test_happy_path` | Requires fresh live inference and the original assertions | Pending. Worst-case admission also requires 20 LARGE slots. |

The prior four offline passes are documented in the [Phase 11A readiness audit](phase11a_readiness.md). The live runner checkpoint has not been created. No assertions ran in this execution attempt. No new API response bodies, request IDs, intent or action results, reply verification findings, or escalation decisions are available. The official five-test run and `API_TESTS` remain pending. The result has not been recorded in the notebook. Cells `sta-048` and `sta-049` were left untouched.

## Quota and consumption

| Model | Rolling requests used / target | Requests available | Daily tokens charged | Daily tokens available | Last usable provider request observation |
| --- | ---: | ---: | ---: | ---: | --- |
| SMALL (`openai/gpt-oss-20b`) | 0 / 90 | 90 | 0 | 180,000 | Prior observation expired |
| LARGE (`openai/gpt-oss-120b`) | 86 / 90 | 4 | 59,053 | 120,947 | 76 remaining at the last observation, reset at 16:43:53 IST |

A01 also requires 5 SMALL slots and token headroom of 2,612 SMALL and 10,500 LARGE. Both models had sufficient token headroom. The first LARGE request expires shortly after 15:20:22 IST. The ledger projects 20 available LARGE slots shortly after **15:35:25 IST on December 20**, assuming no intervening use. This is a projection for A01 admission. The runner must evaluate admission again before the happy path using capacity left after A01.

For each model, actual inference requests, cache hits served, retries, HTTP errors, and input and output tokens were all zero. Inference cost was $0 and there are no inference latency samples. The cache stayed at 367 entries and the ledger at 373 historical events. No reservations were created.

## Execution environment and integrity

The first preflight resolved the sandbox temp folder to an empty cache location. Its output was discarded. The effective preflight used the existing workspace inference state under the user's local temp folder. Both checks were local reads and no network probe was sent.

This report is the only file added. The runner, both notebooks, `main.py`, and private inference state passed before-and-after hash checks. Portfolio files and benchmark evidence were outside the executed path.
