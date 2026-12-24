"""Run agent regression checks with synthetic tools and optional archived Phase 9 traces."""
import argparse
import ast
import contextlib
import io
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECKPOINT_FILES = ("llm_cache.json", "inference_usage.json", "phase3_dev_progress.json")


def read(path):
    return json.loads(path.read_bytes())


def load_runtime(notebook):
    cells = {cell["id"]: "".join(cell["source"]) for cell in notebook["cells"]}

    def no_inference(*args, **kwargs):
        raise AssertionError("The offline regression suite must inject every model call")

    runtime = dict(__name__="__main__", llm=no_inference,
                   LARGE="openai/gpt-oss-120b", MAX_TOKENS=800)
    names = {"get_order", "track_shipment", "get_refund_status", "get_policy",
             "cancel_order", "handoff_to_human", "TOOLS", "_cache_key"}
    with contextlib.redirect_stdout(io.StringIO()):
        for cid in ("sta-003", "sta-008", "sta-010", "sta-029", "sta-007", "sta-031", "sta-034"):
            source = cells[cid]
            if cid in {"sta-029", "sta-007"}:
                tree = ast.parse(source)
                tree.body = [n for n in tree.body if getattr(n, "name", None) in names or
                             any(getattr(t, "id", None) in names for t in getattr(n, "targets", []))]
                source = ast.unparse(tree)
            exec(compile(source, cid, "exec"), runtime)
    return runtime


class SequentialResponses:
    def __init__(self, responses):
        self.responses = iter(responses)
        self.messages = []

    def __call__(self, messages, model, max_tokens, call_id):
        self.messages.append([dict(message) for message in messages])
        assert model == "openai/gpt-oss-120b" and max_tokens == 1000 and call_id == "p4"
        return {"content": next(self.responses)}


def tool(name, oid):
    return json.dumps({"action": name, "arguments": {"order_id": oid}})


def final(action, reply):
    return json.dumps({"final": {"action": action, "reply": reply}})


def run_synthetic(ns):
    DB, orders, reset = ns["DB"], ns["ORDERS"], ns["reset_db"]
    oid = next(k for k, v in orders.items() if v["status"] == "placed")
    other = next(k for k, v in orders.items() if v["status"] == "shipped")
    model, agent, result = ns["LARGE"], ns["run_agent"], ns["AgentResult"]
    verify, gate = ns["verify"], ns["gate"]
    observation = ns["get_order"](oid)
    observation.update(status="delivered", ship_date="2026-11-27", eta="2026-12-01",
                       delivery_date="2026-12-02", tracking_id="TRK123456789", courier="Example Parcel",
                       amount_inr=12499, refund={"status": "processing", "amount_inr": 490,
                                                 "initiated_on": "2026-12-04"})
    examples = [
        ("ETA as ship date", "Ship date: 2026-12-01.", False),
        ("actual ship date as an estimate", "Expected to ship by 2026-11-27.", False),
        ("ship date as delivery date", "Delivery date: 2026-11-27.", False),
        ("refund date as delivery date", "Delivered on 2026-12-04.", False),
        ("correct field associations", "Ship date: 2026-11-27; ETA: 2026-12-01; delivered on 2026-12-02; refund initiated on 2026-12-04.", True),
        ("named month and ordinal dates", "Shipped on November 27th, 2026; delivered on 2 December 2026.", True),
        ("unambiguous numeric date", "Ship date: 27/11/2026.", True),
        ("ambiguous numeric date", "ETA: 01/12/2026.", False),
        ("order amount as refund amount", "Refund amount: INR 12,499.", False),
        ("valid currency variants", "Order amount: ₹12,499.00; refund amount: Rs. 490.", True),
        ("fractional amount", "Refund amount: INR 490.01.", False),
        ("tracking for different order", f"Order {other} tracking ID: TRK123456789.", False),
        ("tracked order and courier", f"Order {oid} is delivered; tracking number: TRK123456789; courier: Example Parcel.", True),
        ("unobserved courier", "Courier: Another Carrier.", False),
        ("correct explicitly labelled order ID", f"Order ID: {oid}.", True),
        ("incorrect order ID", f"Order number: {other}.", False),
        ("incorrect order status", "Order status: shipped.", False),
        ("incorrect refund status", "Refund status: credited.", False),
        ("correct refund status", "Refund status: processing.", True),
        ("refund status as a sentence", "Your refund is processing.", True),
        ("unsupported payment completion", "Your refund has been paid.", False),
        ("unsupported payment collection", "Amount paid: INR 12499.", False),
        ("business negation", "Order status is not delivered.", False),
        ("contradictory second clause", "Order status: delivered; work is finished and the parcel is lost.", False),
        ("valid meaning outside supported grammar", "A courier called Example Parcel carried your package.", False),
        ("vague standalone date", "2026-12-01.", False),
    ]
    checks = []
    for name, reply, expected in examples:
        r = result(action="SHARE_STATUS", reply=reply, observations=[observation])
        problems = verify(r, "track_order")
        actual = not problems
        assert actual == expected, (name, problems)
        checks.append((name, "accepted" if actual else "escalated"))
    both = dict(observation, eta=observation["delivery_date"])
    assert not verify(result(action="SHARE_STATUS", reply="ETA: 2026-12-02; delivered on 2026-12-02.",
                             observations=[both]), "track_order")
    checks.append(("same date in two legitimate fields", "accepted"))
    cross = ns["track_shipment"](other)
    r = result(action="SHARE_STATUS", reply=f"Tracking number: {cross['tracking_id']}.", observations=[observation, cross])
    assert verify(r, "track_order")
    checks.append(("foreign structured shipment observation", "escalated"))

    placed_lookup = tool("get_order", oid)
    cancel = tool("cancel_order", oid)
    claimed = final("CANCEL_ORDER", "Cancellation is complete.")
    request = f"Please cancel {oid}."
    unsupported = SequentialResponses([placed_lookup, claimed, claimed])
    raw = agent(request, model, call=unsupported)
    assert raw.action == "ESCALATE" and raw.decided_by == "fallback: unverified cancellation" and DB == orders
    assert len(unsupported.messages) == 3 and "Cancellation has not run" in unsupported.messages[2][-1]["content"]
    checks.append(("unsupported cancellation attempts one bounded correction", "escalated, no mutation"))

    recovered = SequentialResponses([placed_lookup, claimed, cancel, claimed])
    raw = agent(request, model, call=recovered)
    assert gate(raw, "cancel_order").action == "CANCEL_ORDER"
    assert not verify(raw.model_copy(update={"reply": "Your order has been cancelled."}), "cancel_order")
    expected = {**orders[oid], "status": "cancelled",
                "refund": dict(status="processing", amount_inr=orders[oid]["amount_inr"], initiated_on=ns["TODAY"])}
    assert DB == {**orders, oid: expected} and len(recovered.messages) == 4
    checks.append(("authorized recovery uses real tool receipt", "one permitted mutation"))
    repeated = SequentialResponses([placed_lookup, cancel, final("SHARE_STATUS", "Your order is already cancelled.")])
    repeat = agent(request, model, call=repeated)
    assert "error" in repeat.steps[1]["observation"] and gate(repeat, "cancel_order").action == "SHARE_STATUS"
    assert DB == {**orders, oid: expected}
    checks.append(("repeated cancellation of an already cancelled order", "no second mutation"))
    reset()

    # Simulate a refusal even though the preceding lookup showed an eligible order.
    calls = []
    old_cancel = ns["TOOLS"]["cancel_order"]
    try:
        def refuse(order_id):
            calls.append(order_id)
            return {"ok": False, "error": "simulated refusal"}
        ns["TOOLS"]["cancel_order"] = refuse
        failed = SequentialResponses([placed_lookup, cancel, cancel, claimed])
        result_failed = agent(request, model, call=failed)
        assert calls == [oid] and result_failed.action == "ESCALATE" and DB == orders
        assert "already attempted" in result_failed.steps[-1]["observation"]["error"]
    finally:
        ns["TOOLS"]["cancel_order"] = old_cancel
        reset()
    checks.append(("failed cancellation and repeated tool command", "escalated, one failed dispatch"))

    foreign = SequentialResponses([placed_lookup, tool("cancel_order", other), claimed, claimed])
    raw = agent(request, model, call=foreign)
    assert raw.action == "ESCALATE" and "order target" in raw.steps[-1]["observation"]["error"] and DB == orders
    checks.append(("wrong-order cancellation", "blocked before dispatch"))
    receipt = {"ok": True, "order_id": other, "status": "cancelled", "refund_amount_inr": DB[oid]["amount_inr"]}
    forged_result = result(action="CANCEL_ORDER", reply="Cancellation is complete.",
                           observations=[ns["get_order"](oid), receipt], steps=[
                               {"action": "get_order", "arguments": {"order_id": oid}, "observation": ns["get_order"](oid)},
                               {"action": "cancel_order", "arguments": {"order_id": oid}, "observation": receipt}])
    assert gate(forged_result, "cancel_order").action == "ESCALATE" and DB == orders
    checks.append(("wrong-order cancellation receipt", "escalated"))
    eligible = next(row for key in orders if ns["_agent_refund_eligible"](row := ns["get_order"](key)))
    raw = result(action="START_REFUND", reply="Eligible for a refund.", observations=[eligible])
    assert gate(raw, "get_refund").action == "START_REFUND"
    raw.reply = "I initiated your refund and paid it to your account."
    assert gate(raw, "get_refund").action == "ESCALATE" and DB == orders
    checks.append(("eligibility versus executed payment", "eligibility accepted, payment escalated"))
    raw.reply = "Eligible for a refund."
    raw.observations.append(dict(order_id=eligible["order_id"],
                                 refund=dict(status="processing", amount_inr=490, initiated_on=ns["TODAY"])))
    assert gate(raw, "get_refund").action == "ESCALATE"
    checks.append(("newer refund status overrides no-refund lookup", "escalated"))
    missing = SequentialResponses([final("ASK_ORDER_ID", "Discard this text.")])
    raw = agent("Please track my order.", model, call=missing)
    assert raw.reply == ns["ASK_ID_REPLY"] and not raw.steps and DB == orders
    checks.append(("missing order ID and database restoration", "fixed ID request, DB matches original"))
    return checks


def replay(ns, original, checkpoint, cache):
    expected = {"A01": ("SHARE_STATUS", "ESCALATE"), "A10": ("ESCALATE", "ESCALATE"),
                "A16": ("ASK_ORDER_ID", "ASK_ORDER_ID")}
    results = []
    for demo in checkpoint["demos"]:
        ticket = demo["ticket_id"]
        key_fn = ns["_cache_key"]
        keys = [call["key"] for call in demo["calls"]]
        replies = [cache[key]["content"] for key in keys]
        for runtime in (original, ns):
            runtime["reset_db"]()
        try:
            old_call = SequentialResponses(replies)
            old_raw = original["run_agent"](demo["text"], original["LARGE"], call=old_call)
            old_final = original["gate"](old_raw, demo["intent"])
            assert old_raw.model_dump() == demo["raw"] and old_final.model_dump() == demo["final"]
            assert [key_fn(ns["LARGE"], msg, True, 1000) for msg in old_call.messages] == keys

            # The historical tape is finite. An added recovery turn has no recorded answer.
            new_call = SequentialResponses(replies)
            raw = ns["run_agent"](demo["text"], ns["LARGE"], max_steps=len(replies), call=new_call)
            gated = ns["gate"](raw, demo["intent"])
            assert (old_final.action, gated.action) == expected[ticket]
            assert all(key_fn(ns["LARGE"], msg, True, 1000) != key
                       for msg, key in zip(new_call.messages, keys, strict=True))
            if ticket == "A01":
                assert any("ship_date" in problem for problem in ns["verify"](raw, demo["intent"]))
            if ticket == "A10":
                assert "Cancellation has not run" in raw.observations[-1]["error"]
                assert raw.decided_by == "fallback: step limit"
            assert ns["DB"] == ns["ORDERS"] and original["DB"] == original["ORDERS"]
            results.append(dict(ticket=ticket, old_raw=old_raw.action, old_gate=old_final.action,
                                revised_raw=raw.action, revised_gate=gated.action, tape_turns=len(replies),
                                revised_reason=gated.decided_by, mutated=False))
        finally:
            ns["reset_db"]()
            original["reset_db"]()
    assert len(results) == 3
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--notebook", type=Path, default=ROOT / "TicketSense_Final.ipynb")
    parser.add_argument("--checkpoint", type=Path)
    parser.add_argument("--original-notebook", type=Path)
    args = parser.parse_args()
    if bool(args.checkpoint) != bool(args.original_notebook):
        parser.error("pass both replay input paths together")
    nb = read(args.notebook)
    init = next(c for c in nb["cells"] if c["id"] == "phase2-initialization-checks")
    init_lines = "".join(o.get("text", "") for o in init["outputs"] if o["output_type"] == "stream").splitlines()
    cache_dir = Path(json.loads(next(line for line in init_lines if line.startswith("INITIALIZATION_REPORT: ")).split(" ", 1)[1])["cache_path"]).parent
    protected = {name: (cache_dir / name).read_bytes() for name in CHECKPOINT_FILES}
    runtime = load_runtime(nb)
    for cell_id in ("phase4-tool-tests", "phase5-offline-tests"):
        existing_suite = next(c for c in nb["cells"] if c["id"] == cell_id)
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            exec("".join(existing_suite["source"]), runtime)
        print(output.getvalue().splitlines()[-1])
    results = run_synthetic(runtime)
    for case, outcome in results:
        print(f"PASS: {case} ({outcome})")
    if args.checkpoint:
        original = load_runtime(read(args.original_notebook))
        for evidence in replay(runtime, original, read(args.checkpoint), json.loads(protected["llm_cache.json"])):
            print("REPLAY:", json.dumps(evidence))
    assert all((cache_dir / name).read_bytes() == data for name, data in protected.items())
    print(f"{len(results)} new regression cases passed. {len(json.loads(protected['llm_cache.json']))} cache entries, ledger and DEV checkpoint are byte-identical.")


if __name__ == "__main__":
    main()
