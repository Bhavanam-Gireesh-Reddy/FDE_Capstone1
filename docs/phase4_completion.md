# Phase 4 completion report - Task 6 offline scope

Date: 2026-12-16, Asia/Calcutta. **Task 6 is complete: the official demonstration
and 19/19 deterministic offline cases passed.** Task 7 and later work
remain unimplemented. The live DEV recovery is a separate operation described in
[Phase 3 completion](phase3_completion.md); Task 6 itself used zero inference.

## 1. Six exact official tools

| Tool signature | Implemented behavior |
|---|---|
| get_order(order_id) | Deep-copy the current DB record; add order_id and integer days_since_delivery only for delivered orders, otherwise None. Unknown ID returns exactly an error dict. |
| track_shipment(order_id) | Detached order_id/status/courier/tracking_id/ship_date/eta/delivery_date snapshot. Unknown ID returns the prescribed error. |
| get_refund_status(order_id) | order_id plus a detached refund dictionary or None. Unknown ID returns the prescribed error. |
| get_policy(topic) | Exact POLICY topic/text; invalid topic returns an error listing every valid topic. |
| cancel_order(order_id) | Recheck current DB state; only placed/packed can change. Update status and refund only, create the prescribed processing record using amount_inr and fixed TODAY, and return the four required success fields. Other states or unknown IDs refuse without mutation. |
| handoff_to_human(reason) | Exact ok/queue/reason mock response; no real queue, notification or external action. |

TOOLS contains exactly these six named functions. Public signatures were inspected
directly. Tools access DB; the immutable ORDERS fixture is not a runtime oracle.
No agent orchestration, target binding or Task 7 implementation was introduced.

## 2. Official demonstration - actual outcomes

The demo selected placed order **KRT-117649**, ran the required calls, and
finished with reset_db in a finally block.

| Step | Actual outcome |
|---|---|
| get_order for placed order | 16 fields returned, status placed, amount INR6499, days_since_delivery None |
| First cancellation | `{"ok": true, "order_id": "KRT-117649", "status": "cancelled", "refund_amount_inr": 6499}` |
| Second cancellation | `{"ok": false, "error": "cannot cancel an order that is cancelled"}` |
| Unknown order | `{"error": "order not found"}` |
| Refund policy | Exact topic refund and the existing POLICY text |
| Final reset | DB equals original ORDERS; original records unchanged |

Cancellation creates only a mock automatic-refund processing record. The separate
delivered-order refund eligibility cap is not an extra cancellation restriction;
the official demo's INR6,499 order can be cancelled while placed. This does not
execute a payment. START_REFUND remains a later agent decision and no new payment
tool was added. Human handoff is also simulated.

## 3. Offline tests - expected versus actual

Each case calls reset_db before execution and in finally afterward. Assertions
check full contracts and full DB snapshots; concise actual evidence is shown below.

| Case | Expected | Actual evidence | Result |
|---|---|---|---|
| known order lookup | Complete detached order plus ID; non-delivered age None; DB unchanged | `{"order_id": "KRT-117649", "days_since_delivery": null, "complete_record_matches": true}` | PASS |
| unknown read IDs | All three reads return exactly error: order not found | `{"three_read_errors": [{"error": "order not found"}, {"error": "order not found"}, {"error": "order not found"}]}` | PASS |
| delivered age | Integer day difference from fixed TODAY | `{"expected_days": 19, "actual_days": 19}` | PASS |
| non-delivered age | None for placed, packed, shipped and cancelled | `{"placed": null, "packed": null, "shipped": null, "cancelled": null}` | PASS |
| order isolation | Changing returned order/refund cannot change DB | `{"top_level_isolated": true, "nested_refund_isolated": true}` | PASS |
| shipment tracking | Exact seven fields and detached return | `{"exact_seven_fields": true, "tracking_isolated": true}` | PASS |
| unshipped tracking | Absent courier/tracking and preserved ETA | `{"status": "placed", "tracking_id": null, "eta_preserved": true}` | PASS |
| existing refund | Exact refund copy, isolated from DB | `{"refund_matches": true, "nested_record_isolated": true}` | PASS |
| absent refund | order_id plus refund None | `{"order_id": "KRT-104123", "refund": null}` | PASS |
| valid policies | Exact topic and policy for all five topics | `{"matched_topics": ["cancel", "return", "refund", "cancelled_refund", "delivery"]}` | PASS |
| invalid policy | Error lists every valid topic; DB unchanged | `{"error": "unknown policy topic; valid topics: cancel, return, refund, cancelled_refund, delivery"}` | PASS |
| placed cancellation | Exact success/refund; only status and refund change | `{"ok": true, "order_id": "KRT-117649", "status": "cancelled", "refund_amount_inr": 6499, "refund": {"status": "processing", "amount_inr": 6499, "initiated_on": "2026-12-08"}, "only_status_and_refund_changed": true}` | PASS |
| packed cancellation | Exact success/refund; only status and refund change | `{"ok": true, "order_id": "KRT-189044", "status": "cancelled", "refund_amount_inr": 1899, "refund": {"status": "processing", "amount_inr": 1899, "initiated_on": "2026-12-08"}, "only_status_and_refund_changed": true}` | PASS |
| shipped cancellation rejected | Exact refusal and zero mutation | `{"ok": false, "error": "cannot cancel an order that is shipped"}` | PASS |
| delivered cancellation rejected | Exact refusal and zero mutation | `{"ok": false, "error": "cannot cancel an order that is delivered"}` | PASS |
| repeated cancellation | First success; second refusal; no second mutation | `{"first_ok": true, "second": {"ok": false, "error": "cannot cancel an order that is cancelled"}, "no_second_mutation": true}` | PASS |
| unknown cancellation | ok False with order not found; zero mutation | `{"ok": false, "error": "order not found"}` | PASS |
| human handoff | Exact simulated response and no external side effects | `{"ok": true, "queue": "human", "reason": "offline test: needs a support specialist", "database_unchanged": true, "external_integration": false}` | PASS |
| database reset | Complete restoration, stable DB identity and nested isolation | `{"reset_restores_records": true, "db_identity_preserved": true, "deep_copy_isolation": true}` | PASS |

## 4. Database and fixture integrity

- Mock order count: 148; fixed evaluation date: 2026-12-08.
- Every read test compares the entire DB before/after; result mutation cannot leak
  through top-level or nested refund objects.
- Successful cancellation compares the entire DB against a copied snapshot with
  only the selected record's status/refund changed. ETA and all other fields and
  orders remain identical. Repeat/refused/unknown cancellation changes nothing.
- Original ORDERS hash before tests:
  `54aff160c380f0423e46901767901840a4409fb91d67389b6ad52452f10087dd`.
- Original ORDERS hash after tests:
  `54aff160c380f0423e46901767901840a4409fb91d67389b6ad52452f10087dd`.
- DB object identity is preserved and reset creates detached nested records.
  Final DB equals ORDERS. No future evaluation scenario is left mutated.

## 5. Files and cells modified

- TicketSense_Final.ipynb: implemented sta-029; added phase4-tool-tests with actual
  demonstration/test outputs. Source and output for Phase 2, Tasks 3/4, frozen
  prompts and Task 7+ cells remain protected.
- The same notebook's phase3-budget-control and run_eval in sta-025 now support
  per-row quota admission, ordered checkpoint prefixes and safe continuation.
- Created docs/phase4_completion.md. Updated docs/phase3_completion.md,
  docs/inference_budget.md, docs/requirements_traceability.md, docs/risk_register.md,
  docs/source_review.md, docs/LLD.md, docs/implementation_plan.md, README.md and
  AGENTS.md. Private inference caches, ledger and DEV checkpoints are retained.
- Reference notebook, grading helpers and main.py are unchanged. No package,
  external integration, commit or push was introduced.

## 6. DEV recovery, WINNER and W1

This section records the preceding Task 6 delivery checkpoint. The later token
accounting correction and current DEV progress are in
[DEV accounting recovery](dev_accounting_recovery.md) and
[Phase 3 completion](phase3_completion.md). Task 6 evidence below is unchanged.

Task 6 is complete offline. The live recovery made 14 new successful
inference attempts, recorded 8,870 input/688 output tokens and reused 6
gateway cache responses plus the unchanged 30-prediction v1 report. Task 6 itself
still used zero inference. Actual current progress:

| Version | Checkpointed | Cached | Complete |
|---|---:|---:|---|
| v1-zero | 30/30 | 30/30 | True |
| v2-fewshot | 16/30 | 16/30 | False |
| v3-cot | 4/30 | 4/30 | False |

WINNER/W1 remain pending. Local headroom is 17 requests and
6,797 conservative token reservations. Stop reason: not enough local rolling24h
token capacity for the next step plus retry reserve.
See phase3_completion.md for per-version performance, latency interpretation and
the last provider headers. All successful responses and prefixes remain persisted.

## 7. Errors, limitations and rubric coverage

All 19 tool cases and the official demo passed. There were no Task 6 runtime
errors, no inference calls, and no persistent business effects. These are mock
tools, with no authentication, real refunds or staffed handoff guarantee.

Final checks passed for notebook format and code syntax, exact tool/run_eval
signatures, unchanged score/grading helpers, all protected prior cell objects,
frozen prompt and split hashes, ordered cached prefixes, and every new key being
an approved SMALL/DEV request. The saved notebook and documents were scanned
privately for credentials; none were found. The .env file remains Git-ignored.

Task 6 provides evidence for its **6-mark** rubric requirements; this is coverage,
not awarded marks. It brings fully evidenced requirements to 36 marks (the prior
30 plus Task 6). Task 5 remains partially evaluated and W1 pending; Task 7/agent
marks are not claimed. Stop after the approved scope and wait for review.
