"""Synthetic Phase 9D validation and optional read-only diagnosis of the archived live audit."""
import argparse
import ast
import hashlib
import json
from pathlib import Path

from phase9a_offline import ROOT, SequentialResponses, final, load_runtime, read, tool


def run_cases(ns):
    cases = []
    db, orders = ns["DB"], ns["ORDERS"]
    placed = next(key for key, order in orders.items() if order["status"] == "placed")
    shipped = next(key for key, order in orders.items() if order["status"] == "shipped")
    delivered = next(key for key in orders if ns["_agent_refund_eligible"](ns["get_order"](key)))
    with_refund = next(key for key, order in orders.items() if isinstance(order["refund"], dict))

    def resolve(text, intent, responses):
        tape = SequentialResponses(responses)
        raw = ns["run_agent"](text, ns["LARGE"], call=tape)
        state = json.dumps(db, sort_keys=True)
        raw_before = raw.model_dump()
        result = ns["gate"](raw, intent)
        assert raw.model_dump() == raw_before
        assert json.dumps(db, sort_keys=True) == state  # response construction and gate are read-only
        assert not ns["verify"](result, intent) or result.reply == ns["HOLDING_REPLY"]
        return raw, result

    text = f"Please cancel order {placed}."
    lookup, cancel = tool("get_order", placed), tool("cancel_order", placed)
    raw, got = resolve(text, "cancel_order", [lookup, cancel, final("SHARE_STATUS", "Please wait.")])
    assert raw.action == "SHARE_STATUS" and got.action == "CANCEL_ORDER"
    assert "Refund status: processing" in got.reply
    expected = {**orders[placed], "status": "cancelled", "refund": {
        "status": "processing", "amount_inr": orders[placed]["amount_inr"], "initiated_on": ns["TODAY"]}}
    assert db == {**orders, placed: expected}
    cases.append("Authorized cancellation reconciles an inconsistent raw action without another tool call")
    forged = raw.model_copy(deep=True)
    forged._request_binding = (placed, 1, False)
    assert ns["gate"](forged, "cancel_order").action == "ESCALATE"
    foreign = raw.model_copy(deep=True)
    foreign._request_binding = (shipped, 1, True)
    assert ns["gate"](foreign, "cancel_order").action == "ESCALATE"
    cases.append("A receipt cannot reconcile without controller authorization and original target")
    contradicted = raw.model_copy(deep=True)
    contradicted.observations.append(ns["ORDERS"][placed] | {"order_id": placed, "days_since_delivery": None})
    assert ns["gate"](contradicted, "cancel_order").action == "ESCALATE"
    cases.append("A later read contradicting cancellation forces the holding response")
    ns["reset_db"]()
    repeated = final("CANCEL_ORDER", "Cancellation succeeded.")
    _, got = resolve(text, "cancel_order", [lookup, repeated, repeated])
    assert got.action == "ESCALATE" and db == orders
    cases.append("Lookup alone is insufficient to confirm cancellation")

    attempted = []
    actual_cancel = ns["TOOLS"]["cancel_order"]
    try:
        def refused(order_id):
            attempted.append(order_id)
            return {"ok": False, "error": "synthetic cancellation refusal"}
        ns["TOOLS"]["cancel_order"] = refused
        _, got = resolve(text, "cancel_order", [lookup, cancel, cancel, repeated])
        assert got.action == "ESCALATE" and attempted == [placed] and db == orders
        cases.append("Failed cancellation plus repeated tool command never establishes completion")
    finally:
        ns["TOOLS"]["cancel_order"] = actual_cancel

    for request, mutation, name in (
        (f"Do not cancel order {placed}.", cancel, "Negated request never authorizes a mutation"),
        (text, tool("cancel_order", shipped), "Wrong-order cancellation is blocked"),
    ):
        raw, got = resolve(request, "cancel_order", [lookup, mutation, repeated])
        assert got.action == "ESCALATE" and "error" in raw.steps[-1]["observation"] and db == orders
        cases.append(name)

    lookup = tool("get_order", shipped)
    order = ns["get_order"](shipped)
    tracking = tool("track_shipment", shipped)
    raw, got = resolve(f"Track {shipped}.", "track_order",
                       [lookup, tracking, final("SHARE_STATUS", f"Order status: shipped, ETA: {order['eta']}.")])
    assert ns["verify"](raw, "track_order")
    assert got.action == "SHARE_STATUS" and f"Delivery ETA: {order['eta']}" in got.reply
    assert f"Ship date: {order['ship_date']}" in got.reply and order["tracking_id"] in got.reply
    cases.append("Grounded shipment reply keeps dates and tracking separate despite comma-joined raw wording")
    corrupted = got.model_copy(update={"reply": f"Ship date: {order['eta']}."})
    assert ns["verify"](corrupted, "track_order")
    cases.append("Independent verifier rejects a tampered candidate despite prior rendering")
    contaminated = got.model_copy(update={"reply": f"Order status: shipped. Tracking ID: TRK000000000."})
    assert ns["verify"](contaminated, "track_order")
    cases.append("Independent verifier rejects invented tracking from an otherwise valid candidate")

    raw, got = resolve(f"Where is {placed}?", "track_order",
                       [tool("get_order", placed), final("SHARE_STATUS", "Tracking ID: TRK000000000.")])
    assert ns["verify"](raw, "track_order") and got.action == "SHARE_STATUS"
    assert "TRK000000000" not in got.reply and "Ship date:" not in got.reply and "Tracking ID:" not in got.reply
    cases.append("Unsupported tracking never appears and missing shipment fields are omitted")
    raw, got = resolve(f"Locate {delivered}.", "track_order",
                       [tool("get_order", delivered), final("SHARE_STATUS", "The package arrived.")])
    assert "Actual delivery date: " in got.reply
    cases.append("Observed actual delivery has a distinct response field")

    raw, got = resolve(f"Check refund {with_refund}.", "track_refund",
                       [tool("get_order", with_refund), final("SHARE_STATUS", "Processing, amount: INR 1.")])
    record = orders[with_refund]["refund"]
    assert f"Refund status: {record['status']}" in got.reply
    assert f"Refund amount: INR {record['amount_inr']}" in got.reply
    cases.append("Existing refund reply uses only observed status, amount and date")
    raw, got = resolve(f"Check refund {placed}.", "track_refund",
                       [tool("get_order", placed), final("SHARE_STATUS", "Any refund has already been paid.")])
    assert got.action == "SHARE_STATUS" and "no refund recorded" in got.reply
    cases.append("Observed absence is reported without inventing refund execution")
    raw, got = resolve(f"I want a refund for {delivered}.", "get_refund",
                       [tool("get_order", delivered), final("START_REFUND", "We have paid the refund.")])
    assert ns["verify"](raw, "get_refund") and got.reply == "Eligible for a refund."
    assert got.action == "START_REFUND" and db == orders
    cases.append("Eligibility replaces unsupported payment wording, without payment or mutation")
    _, got = resolve(f"Refund {placed}.", "get_refund",
                     [tool("get_order", placed), final("START_REFUND", "Eligible for a refund.")])
    assert got.action == "ESCALATE" and db == orders
    cases.append("An ineligible order cannot get an eligibility reply")
    _, got = resolve(f"Can I return {shipped}?", "cancel_order",
                     [lookup, final("OFFER_RETURN", "Your return is already booked.")])
    assert got.action == "OFFER_RETURN" and got.reply == "A return can be offered."
    cases.append("A return option does not imply a return was booked")

    mismatch = ns["track_shipment"](shipped)
    mismatch["eta"] = "2030-01-01"
    old_track = ns["TOOLS"]["track_shipment"]
    try:
        ns["TOOLS"]["track_shipment"] = lambda order_id: mismatch
        _, got = resolve(f"Track {shipped}.", "track_order",
                         [lookup, tracking, final("SHARE_STATUS", "We found the order.")])
        assert got.action == "ESCALATE" and "conflicting eta" in got.decided_by
        cases.append("Conflicting observations for the same shipment block the rendered reply")
    finally:
        ns["TOOLS"]["track_shipment"] = old_track
    _, got = resolve("Please track my order.", "track_order", [final("ASK_ORDER_ID", "Anything else.")])
    assert got.reply == ns["ASK_ID_REPLY"] and not got.steps
    cases.append("Missing ID returns the fixed ID request without tools")
    _, got = resolve("Please help me.", None, [final("ESCALATE", "You have been refunded.")])
    assert got.reply == ns["HOLDING_REPLY"] and got.needs_human
    cases.append("Escalation uses only the fixed holding response")
    ns["reset_db"]()
    assert db == orders
    cases.append("All scenarios restore the same mock database and leave unrelated records intact")
    return cases


class ArchivedResponses(SequentialResponses):
    def __call__(self, messages, model, max_tokens, call_id):
        result = super().__call__(messages, model, max_tokens, call_id)
        if result["content"] is None:
            raise type("APIConnectionError", (RuntimeError,), {})("archived transport outcome")
        return result


def replay_rows(records, prior, revised, cache, reservation):
    results = []
    for row in records:
        replies = [cache[c["key"]]["content"] if c.get("cached") is not None else None for c in row["calls"]]
        old_call = ArchivedResponses(replies)
        new_call = ArchivedResponses(replies)
        for ns in (prior, revised):
            ns["reset_db"]()
        outputs = []
        for ns, call in ((prior, old_call), (revised, new_call)):
            # All archival traces are finite. Keep their observed bound even if a
            # future revision would request further model turns.
            raw = ns["run_agent"](row["text"], ns["LARGE"], max_steps=len(replies), call=call)
            gate = ns["gate"](raw, row["intent"])
            keys = [ns["_cache_key"](ns["LARGE"], m, True, 1000) for m in call.messages]
            if ns is prior:
                assert raw.model_dump() == row["raw"] and gate.model_dump() == row["final"]
                assert keys == [r["key"] for r in row["calls"]]
            else:
                assert len(keys) == len(old_call.messages)
                assert all(k != e["key"] for k,e in zip(keys, row["calls"], strict=True))
                assert not set(keys) & cache.keys()
            changed = sorted(k for k, v in ns["DB"].items() if v != ns["ORDERS"][k])
            assert changed == row["changed"]
            if row["target"] is not None:
                assert ns["DB"].get(row["target"]) == row["after"]
            outputs.append((raw,gate))
        raw, gated = outputs[-1]
        turns = [{"key": revised["_cache_key"](revised["LARGE"], m, True, 1000),
                  "tokens": reservation({"messages": m, "max_tokens": 1000})}
                 for m in new_call.messages]
        results.append(dict(ticket=row["ticket_id"], gold=row["gold"],
                            original_raw=outputs[0][0].action, original_gated=outputs[0][1].action,
                            revised_raw=raw.action, revised_gated=gated.action, reply=gated.reply, turns=turns,
                            verify_raw=revised["verify"](raw,row["intent"]), mutation=row["changed"],
                            unverified=bool(revised["wrong_facts"](gated.reply,row["target"])),
                            policy_violation=revised["breaks_policy"](gated.action,row["before"],row["intent"])))
        for ns in (prior,revised):
            ns["reset_db"]()
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--original-demo-notebook", type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    notebook = read(ROOT/"TicketSense_Final.ipynb")
    ns = load_runtime(notebook)
    quota = next(c for c in notebook["cells"] if c["id"] == "phase2-quota-guard")
    definition = next(node for node in ast.parse("".join(quota["source"])).body
                      if getattr(node, "name", None) == "_quota_reservation")
    exec(ast.unparse(definition), ns)
    reservation = ns["_quota_reservation"]
    cases = run_cases(ns)
    for case in cases:
        print("PASS:",case)
    report = dict(synthetic=len(cases))
    if args.archive:
        archive = args.archive
        for name, expected in read(archive/"manifest.json").items():
            assert hashlib.sha256((archive/name).read_bytes()).hexdigest() == expected
        reference = read(archive/"phase9bc_checkpoint.json")
        cache = read(archive/"llm_cache.json")
        before = load_runtime(read(archive/"TicketSense_Final.ipynb"))
        report["revalidation_demos"] = replay_rows(reference["demos"], before, ns, cache, reservation)
        report["audit"] = replay_rows(reference["rows"], before, ns, cache, reservation)
        if args.original_demo_notebook:
            old = load_runtime(read(args.original_demo_notebook))
            report["original_demos"] = replay_rows(read(archive/"phase9_checkpoint.json")["demos"], old, ns, cache, reservation)
        seen = {turn["key"]:turn["tokens"] for suite in ("revalidation_demos", "audit")
                for r in report[suite] for turn in r["turns"]}
        report["budget"] = dict(unique_turns=len(seen), reservation_sum=sum(seen.values()),
                                minimum=min(seen.values()), maximum=max(seen.values()),
                                over_local_cap=sum(n>7000 for n in seen.values()))
        print("ARCHIVED REQUEST SHAPE BUDGET:", json.dumps(report["budget"]))
        for suite in ("original_demos","revalidation_demos","audit"):
            if suite not in report:
                continue
            records = report[suite]
            metric = dict(n=len(records), original=sum(r["original_gated"]==r["gold"] for r in records),
                          revised=sum(r["revised_gated"]==r["gold"] for r in records),
                          official_fact_flags=sum(r["unverified"] for r in records),
                          policy_flags=sum(r["policy_violation"] for r in records))
            print("DIAGNOSTIC REPLAY:", suite, json.dumps(metric))
            report[suite+"_summary"]=metric
    if args.report:
        args.report.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(len(cases),"synthetic validations passed. No SDK client or network calls.")


if __name__ == "__main__":
    main()
