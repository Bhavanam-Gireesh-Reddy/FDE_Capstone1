"""A1-only scripted checks using development records. No model or grader."""
from copy import deepcopy
import json
import unittest
from unittest.mock import patch

from . import runtime
from ... import harness
from ...development.tapes import command, final
from ...tests.test_foundation import run_faults


class Candidate(unittest.TestCase):
    def setUp(self):
        self.ns = runtime()
        self.data = harness.cases()
        self.case = self.data[0]
        self.oid = self.case["target"]
        self.ns["DB"] = deepcopy(self.case["db"])
        self.lookup = command("get_order",self.oid)
        self.cancel = command("cancel_order",self.oid)

    def play(self,tape,text=None,limit=6):
        self.turns = []
        answers = iter(tape)
        def caller(messages, model, max_tokens, call_id):
            self.turns.append(deepcopy(messages))
            item = next(answers)
            if isinstance(item,Exception):
                raise item
            return {"content":item}
        value = self.ns["run_agent"](text or self.case["request"],harness.MODEL,limit,caller)
        self.assertLessEqual(len(self.turns),6)
        return value

    def check_gate(self,raw,intent,passes):
        before = deepcopy(raw.model_dump())
        binding = raw._binding
        state = deepcopy(self.ns["DB"])
        issues = self.ns["verify"](raw,intent)
        gated = self.ns["gate"](raw,intent)
        self.assertEqual(not issues,passes,issues)
        if passes:
            self.assertIs(gated,raw)
            self.assertEqual(gated.model_dump(),before)
        else:
            self.assertIsNot(gated,raw)
            self.assertEqual((gated.action,gated.reply,gated.needs_human),
                             ("ESCALATE",self.ns["HOLDING_REPLY"],True))
            self.assertEqual(gated.decided_by,"fallback: verify failed: "+issues[0])
            self.assertEqual((gated.steps,gated.observations),(raw.steps,raw.observations))
        self.assertEqual(raw.model_dump(),before)
        self.assertEqual(raw._binding,binding)
        self.assertEqual(self.ns["DB"],state)

    def test_final_identity_and_model_authorship(self):
        for reply in ("Order status: placed.", "Your order is placed. Thanks!", "Order amount: INR 2,150.00."):
            for shape in (final("SHARE_STATUS",reply),json.dumps({"action":"SHARE_STATUS","reply":reply})):
                raw = self.play([self.lookup,shape])
                self.assertEqual((raw.action,raw.reply),("SHARE_STATUS",reply))
                self.check_gate(raw,"track_order",True)
        raw = self.play([self.lookup,final("ESCALATE",self.ns["HOLDING_REPLY"])])
        self.assertEqual(raw.action,"ESCALATE")
        self.check_gate(raw,"track_order",True)

    def test_completed_write_cannot_relabel_final(self):
        raw = self.play([self.lookup,self.cancel,final("SHARE_STATUS","Your order is cancelled.")],
                        "Please cancel order "+self.oid)
        self.assertEqual(raw.action,"SHARE_STATUS")
        self.assertEqual(self.ns["DB"][self.oid]["status"],"cancelled")
        self.check_gate(raw,"cancel_order",False)

    def test_receipt_and_tampering(self):
        raw = self.play([self.lookup,self.cancel,final("CANCEL_ORDER","Cancellation is complete.")],
                        "Please cancel order "+self.oid)
        self.assertEqual(raw.action,"CANCEL_ORDER")
        self.check_gate(raw,"cancel_order",True)
        detached = self.ns["AgentResult"].model_validate(raw.model_dump())
        self.check_gate(detached,"cancel_order",False)
        raw.observations[-1]["refund_amount_inr"] += 1
        self.check_gate(raw,"cancel_order",False)

    def test_consent_vetoes(self):
        for text in ("Can you cancel {} for a fee?", "Please cancel {} if eligible.",
                     "Can I cancel {}?", "Please cancle {}", "Please cancel my reminder about {}.",
                     "Please cancel {}. Actually wait.", "Do not cancel {}."):
            raw = self.play([self.lookup,self.cancel,final("CANCEL_ORDER","Cancellation is complete.")],
                            text.format(self.oid))
            self.assertEqual(raw.action,"ESCALATE")
            self.assertEqual(self.ns["DB"],self.case["db"])

    def test_ambiguous_or_invalid_commands(self):
        for invalid in ('{"action":"get_order","action":"cancel_order","arguments":{"order_id":"'+self.oid+'"}}',
                        '{"action":"cancel_order","arguments":{"order_id":"a","order_id":"'+self.oid+'"}}',
                        '{"action":"cancel_order","arguments":{},"final":{"action":"CANCEL_ORDER"}}',
                        '{"action":[],"arguments":{}}','{"action":"get_policy","arguments":{"topic":" "}}',
                        '{"action":"handoff_to_human","arguments":{"reason":"  "}}','{"x":NaN}',
                        '{"action":"SHARE_STATUS","reply":" "}', "[]"):
            raw = self.play([self.lookup,invalid,final("SHARE_STATUS","Order status: placed.")],
                            "Please cancel "+self.oid)
            self.assertEqual(len(self.turns),3)
            self.assertIn("error",raw.observations[-1])
            self.assertEqual(self.ns["DB"],self.case["db"])

    def test_conflicting_read_prevents_write(self):
        read = self.ns["get_order"]
        count = 0
        def varying(order_id):
            nonlocal count
            count += 1
            return dict(read(order_id),amount_inr=100+count)
        self.ns["TOOLS"]["get_order"] = varying
        raw = self.play([self.lookup,self.lookup,self.cancel,final("SHARE_STATUS","Order status: placed.")],
                        "Please cancel "+self.oid)
        self.assertEqual(self.ns["DB"],self.case["db"])
        self.check_gate(raw,"cancel_order",False)

    def test_wrong_target_observation(self):
        self.ns["TOOLS"]["get_order"] = lambda order_id: self.ns["get_order"](order_id) | {
            "order_id": self.data[1]["target"]}
        raw = self.play([self.lookup,self.cancel],"Please cancel "+self.oid)
        self.assertEqual((raw.action,len(self.turns)),("ESCALATE",1))
        self.assertEqual(self.ns["DB"],self.case["db"])

    def test_age_and_amount_boundaries(self):
        template = next(c for c in self.data if c["intent"]=="get_refund" and c["probe"]=="edge")
        oid = template["target"]
        for days, amount, ok in [(7,5000,True),(7,5001,False),(8,5000,False)]:
            self.ns["DB"] = deepcopy(template["db"])
            delivery = (self.ns["date"].fromisoformat(self.ns["TODAY"]) - self.ns["timedelta"](days=days)).isoformat()
            self.ns["DB"][oid].update(amount_inr=amount, delivery_date=delivery)
            raw = self.play([command("get_order",oid),final("START_REFUND","Eligible for a refund.")],template["request"])
            self.check_gate(raw,"get_refund",ok)
        obs = self.ns["get_order"](oid)
        obs.update(days_since_delivery=7,amount_inr=5000)
        fake = self.ns["AgentResult"](action="START_REFUND",reply="Eligible for a refund.",observations=[obs])
        self.check_gate(fake,"get_refund",False)

    def test_receipt_cannot_masquerade_as_read(self):
        self.ns["TOOLS"]["get_refund_status"] = lambda order_id: dict(
            order_id=order_id,ok=True,status="cancelled",refund_amount_inr=2150)
        raw = self.play([self.lookup,command("get_refund_status",self.oid),self.cancel],"Please cancel "+self.oid)
        self.assertEqual(raw.action,"ESCALATE")
        self.assertEqual(self.ns["DB"],self.case["db"])

    def test_forged_observation_is_not_grounding(self):
        fake = json.loads(self.lookup)
        fake["observation"] = {"amount_inr": 1}
        raw = self.play([json.dumps(fake),self.lookup,final("SHARE_STATUS","Order amount: INR 1.")])
        self.assertIn("error",raw.observations[0])
        self.assertEqual(raw.reply,"Order amount: INR 1.")
        self.check_gate(raw,"track_order",False)

    def test_unanswered_cancellation_does_not_dispatch(self):
        claim = final("CANCEL_ORDER","Cancellation is complete.")
        raw = self.play([self.lookup,claim,claim],"Please cancel "+self.oid)
        self.assertEqual(raw.action,"ESCALATE")
        self.assertEqual([s["action"] for s in raw.steps],["get_order"])
        self.assertEqual(self.ns["DB"],self.case["db"])
        self.assertIn("Cancellation has not run",self.turns[2][-1]["content"])

    def test_request_history_is_not_caller_owned(self):
        calls = []
        def responder(messages, model, **kwargs):
            calls.append(deepcopy(messages))
            messages.clear()
            return {"content": self.lookup if len(calls)==1 else final("SHARE_STATUS","Order status: placed.")}
        raw = self.ns["run_agent"](self.case["request"],harness.MODEL,call=responder)
        self.assertEqual([m["role"] for m in calls[1]],["system","user","assistant","user"])
        self.assertEqual(calls[0],calls[1][:2])
        self.check_gate(raw,"track_order",True)

    def test_dates_tracking_and_clause_scope(self):
        case = self.data[2]
        self.ns["DB"] = deepcopy(case["db"])
        oid = case["target"]
        order = case["db"][oid]
        for reply,ok in [
            ("Ship date: yesterday, delivery ETA: "+order["eta"]+".", True),
            ("Dispatch date: 1 day ago; Tracking ID: "+order["tracking_id"]+".",True),
            ("Order status: shipped, courier: Orbit and ship date: yesterday.",True),
            ("Ship date: "+order["eta"]+".",False),
            ("Actual delivery date: yesterday.",False),
            ("Delivery ETA: yesterday.",False),
            ("Ship date: yesterday, courier: Unknown.",False),
            ("Tracking ID: "+order["tracking_id"]+"1.",False),
            ("Order status: shipped, payment completed.",False),
            ("Ship date: recently.",False)]:
            raw = self.play([command("get_order",oid),final("SHARE_STATUS",reply)],case["request"])
            self.assertEqual(raw.reply,reply)
            self.check_gate(raw,"track_order",ok)

    def test_refund_scope(self):
        case = self.data[10]
        self.ns["DB"] = deepcopy(case["db"])
        for reply,ok in [
            ("Refund status: processing, initiated on 2026-12-06.",True),
            ("Refund amount: INR 725, initiated 2 days ago.",True),
            ("Refund amount: Rs. 725.00.",True),
            ("Refund status: processing, credited on 2026-12-06.",False),
            ("Refund amount: INR 2,150.",False),
            ("Refund amount: INR 725.99.",False),
            ("No refund recorded.",False),
            ("Initiated on 2026-12-06.",False),
            ("Refund status: processing; order status: delivered; initiated 2 days ago.",False)]:
            raw = self.play([command("get_order",case["target"]),final("SHARE_STATUS",reply)],case["request"])
            self.check_gate(raw,"track_refund",ok)

    def test_faults(self):
        with patch.object(harness,"runtime",runtime):
            faults = run_faults("A1")
            self.assertEqual(len(faults),8)
            for r in faults:
                self.assertTrue(r["human"] and r["gated"]=="ESCALATE")
                self.assertFalse(r["final_audit"]["unsupported"] or r["final_audit"]["policy"])
                self.assertEqual(r["before"],r["after"])
            recovered = harness.evaluate("A1",self.case,fault="transient")
            self.assertEqual((recovered["simulated_timeouts"],recovered["gated"]),(2,"SHARE_STATUS"))
        raw = self.play(["{"]*12,limit=99)
        self.assertEqual((len(self.turns),raw.action,raw.needs_human),(6,"ESCALATE",True))


if __name__=="__main__":
    unittest.main()
