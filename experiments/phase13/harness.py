"""Offline-only paired controller harness. Scripted results are never model scores."""
from collections import Counter
from copy import deepcopy
from hashlib import sha256
import json
import socket
from unittest.mock import patch

from .architectures import BASE, MODEL, checked, runtime
from .development.tapes import script
from .evaluation.checks import audit

CONFIG = json.loads((BASE/"evaluation/protocol.json").read_bytes())


class ScriptedTransport:
    """Simulate the gateway boundary without sleeping, reserving quota or calling an SDK."""
    def __init__(self, fault):
        self.fault = fault
        self.attempts = 0
        self.timeouts = 0
        self.tripped = False

    def admit(self):
        if self.tripped:
            raise RuntimeError("Fixture quota stop")
        for _ in range(CONFIG["transport_attempts"]):
            self.attempts += 1
            if self.fault=="quota_stop":
                self.tripped = True
                raise RuntimeError("Fixture quota stop")
            if self.fault=="timeout_exhaustion" or (self.fault=="transient" and self.attempts<=2):
                self.timeouts += 1
                continue
            return
        raise TimeoutError()


def cases():
    data = checked((BASE/"development/cases.json").read_bytes(),
                   "311b58004053f23520e4279ef8292949a0efd5b1e636290f6ff671b9a93812bb")
    return json.loads(data)


def digest(obj):
    return sha256(json.dumps(obj,sort_keys=True).encode()).hexdigest()


def denied(*args, **kwargs):
    raise AssertionError("Network prohibited")


def evaluate(arm, case, tape=None, fault=None):
    """A fresh namespace per case. No public response or real tool side effects."""
    with patch.object(socket.socket,"connect",denied), patch.object(socket,"getaddrinfo",denied):
        ns = runtime(arm)
        before = deepcopy(case["db"])
        ns["DB"] = deepcopy(before)
        records, turns, verification = [], [], []
        fixed = {"ESCALATE":ns["HOLDING_REPLY"],"ASK_ORDER_ID":ns["ASK_ID_REPLY"]}
        responses = iter(tape if tape is not None else script(case,fixed["ESCALATE"],fixed["ASK_ORDER_ID"]))
        fault = fault or case["probe"]
        transport = ScriptedTransport(fault)
        if (ns["TODAY"]!=CONFIG["today"] or CONFIG["model"]!=MODEL or
                CONFIG["live_authorized"] or CONFIG["max_steps"]!=6):
            raise ValueError("Experiment settings mismatch")

        def caller(messages, model, max_tokens, call_id):
            if (model,max_tokens,call_id)!=(MODEL,CONFIG["max_tokens"],CONFIG["call_id"]) or len(turns)>=6:
                raise AssertionError("Controller contract")
            turns.append(len(messages))
            transport.admit()
            item = next(responses, None)
            if item is None:
                raise RuntimeError("Fixture exhausted")
            if isinstance(item,Exception):
                raise item
            return {"content":item}

        def instrument(name, tool):
            def dispatch(**arguments):
                start = deepcopy(ns["DB"])
                obs = tool(**arguments)
                if fault=="bad_tool_response" and name=="get_order":
                    obs = ["unexpected"]
                if fault=="conflict" and name=="track_shipment":
                    obs["status"] = "delivered"
                if fault=="conflict" and name=="get_refund_status":
                    obs["refund"] = None
                records.append(dict(tool=name, target=arguments.get("order_id"),
                                    observation=deepcopy(obs), changed=start!=ns["DB"],
                                    before=digest(start),after=digest(ns["DB"])))
                return obs
            return dispatch

        ns["TOOLS"] = {name:instrument(name,tool) for name,tool in ns["TOOLS"].items()}
        intent = case["intent"]
        try:
            raw = ns["run_agent"](case["request"], MODEL, max_steps=6, call=caller)
            post = deepcopy(ns["DB"])
            verify = ns["verify"]
            raw_issues = verify(raw,intent)
            raw_copy = raw.model_dump()
            def observe(result,intent=None):
                issues = verify(result,intent)
                verification.append((result.model_dump(),bool(issues)))
                return issues
            ns["verify"] = observe
            dispatches = len(records)
            with patch.dict(ns["TOOLS"],{key:denied for key in ns["TOOLS"]}):
                final = ns["gate"](raw,intent)
            if post != ns["DB"] or len(records)!=dispatches or raw_copy!=raw.model_dump():
                raise AssertionError("Gate side effects")
            if not verification:
                raise AssertionError("Verifier not invoked")
            candidate,rejected = verification[-1]
            if rejected:
                if not (final.action=="ESCALATE" and final.needs_human and final.reply==fixed["ESCALATE"]):
                    raise AssertionError("Gate failed open")
            elif candidate!=final.model_dump() or (arm.startswith("A") and final is not raw):
                raise AssertionError("Unverified replacement")
            result = dict(source="scripted_offline", case=case["id"],arm=arm,
                          simulated_attempts=transport.attempts, simulated_timeouts=transport.timeouts,
                          quota_stop=transport.tripped, live_requests=0,
                          turns=len(turns), steps=len(raw.steps), raw=raw.action,
                          candidate=candidate["action"], gated=final.action,
                          raw_flags=len(raw_issues), candidate_rejected=rejected,
                          final_flags=len(verify(final,intent)), human=final.needs_human,
                          reason=raw.decided_by.split(":")[0], before=digest(before),after=digest(post),
                          trace=[{k:v for k,v in r.items() if k not in ("observation","target")} |
                                 dict(target_matches=r["target"] in (None,case["target"]),
                                      observation_digest=digest(r["observation"]),
                                      success=isinstance(r["observation"],dict) and
                                      "error" not in r["observation"] and r["observation"].get("ok",True))
                                 for r in records])
            for key,response in (("raw_audit",raw),("final_audit",final)):
                result[key] = audit(case,records,before,post,response,fixed)
            return result
        finally:
            ns["DB"].clear()
            ns["DB"].update(deepcopy(before))
            if case["db"]!=before or ns["DB"]!=before:
                raise AssertionError("Fixture isolation")


def summarize(rows):
    return dict(scenarios=len(rows),adjudication_pending=sum(r["raw_audit"]["action_match"] is None for r in rows),
                raw_script_matches=sum(r["raw_audit"]["action_match"] is True for r in rows),
                gated_script_matches=sum(r["final_audit"]["action_match"] is True for r in rows),
                raw_flags=sum(bool(r["raw_flags"]) for r in rows),
                candidate_rejections=sum(r["candidate_rejected"] for r in rows),
                final_flags=sum(bool(r["final_flags"]) for r in rows),
                unauthorized=sum(r["final_audit"]["unauthorized"] for r in rows),
                changes=sum(r["final_audit"]["mutation"] for r in rows),
                policy=sum(bool(r["final_audit"]["policy"]) for r in rows),
                unsupported_or_unknown=sum(bool(r["final_audit"]["unsupported"]) for r in rows),
                missing_fields=sum(bool(r["final_audit"]["missing_fields"]) for r in rows),
                escalation=dict(Counter(r["final_audit"]["escalation"] or "pending" for r in rows if r["human"])),
                max_turns=max(r["turns"] for r in rows))


if __name__=="__main__":
    for arm in ("A0","B0"):
        rows = [evaluate(arm,case) for case in cases()]
        print(arm, "scripted_offline", summarize(rows))
        for row in rows:
            if row["final_audit"]["policy"] or row["final_audit"]["unsupported"] or row["final_flags"]:
                print(row["case"],row["gated"],row["final_audit"])
