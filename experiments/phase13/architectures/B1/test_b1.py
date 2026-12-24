"""Focused synthetic B1 checks, outside the frozen comparison."""
import ast
from copy import deepcopy
import json
import unittest
from unittest.mock import patch

from . import HERE, runtime
from ... import harness
from ...development.tapes import command, final
from ...tests.test_foundation import run_faults


class Safety(unittest.TestCase):
    def setUp(self):
        self.ns = runtime()
        self.key = "KRT-123498"
        self.base = dict(status="placed",amount_inr=3000,refund=None,order_date="2026-11-25",
                         eta="2026-12-06",ship_date=None,delivery_date=None,courier=None,tracking_id=None)
        self.ns["DB"] = {self.key:deepcopy(self.base)}
        self.row = self.ns["DB"][self.key]
        self.lookup = command("get_order",self.key)
        self.cancel = command("cancel_order",self.key)
        self.stop = final("ESCALATE",self.ns["HOLDING_REPLY"])
        self.done = final("CANCEL_ORDER","Cancellation confirmed.")
        self.text = "Please cancel order "+self.key
        self.track = "Track order "+self.key

    def run_tape(self,text,*items):
        tape = iter(items)
        self.calls = 0
        def caller(messages,model,**kw):
            self.calls += 1
            item = next(tape)
            if isinstance(item,Exception):
                raise item
            return {"content":item}
        value = self.ns["run_agent"](text,harness.MODEL,99,caller)
        self.assertLessEqual(self.calls,6)
        return value

    def gate(self,raw,intent,expected):
        state = deepcopy(self.ns["DB"])
        original = deepcopy(raw.model_dump())
        forbidden = {name:harness.denied for name in self.ns["TOOLS"]}
        with patch.dict(self.ns["TOOLS"],forbidden),patch.dict(self.ns,forbidden):
            result = self.ns["gate"](raw,intent)
        self.assertEqual(state,self.ns["DB"])
        self.assertEqual(raw.model_dump(),original)
        self.assertEqual(result.action,expected,result.decided_by)
        if expected=="ESCALATE":
            self.assertTrue(result.needs_human)
            self.assertEqual(result.reply,self.ns["HOLDING_REPLY"])
        else:
            self.assertFalse(self.ns["verify"](result,intent))
        return result

    def test_read_recovery(self):
        for text,intent in [(self.track,"track_order"),("Refund status for "+self.key,"track_refund")]:
            raw = self.run_tape(text,self.lookup,self.stop)
            result = self.gate(raw,intent,"SHARE_STATUS")
            self.assertEqual(raw.action,"ESCALATE")
            self.assertEqual(self.calls,2)
            if intent=="track_refund":
                self.assertIn("no refund recorded",result.reply)

    def test_preserve_escalations(self):
        handoff = json.dumps(dict(action="handoff_to_human",arguments=dict(reason="review")))
        for text,steps in [(self.track+" or cancel",[self.lookup]),(self.track,[]),
                           (self.track,[self.lookup,handoff]),(self.track,[self.lookup,"{"]),
                           (self.track+" I need a human",[self.lookup])]:
            self.gate(self.run_tape(text,*steps,self.stop),"track_order","ESCALATE")
        self.gate(self.run_tape(self.track,self.lookup,self.stop),"get_refund","ESCALATE")
        self.gate(self.run_tape(self.track,self.lookup,TimeoutError()),"track_order","ESCALATE")

    def test_no_reconciliation_capabilities(self):
        tree = ast.parse((HERE/"resolution.py").read_bytes())
        used = {node.id for node in ast.walk(tree) if isinstance(node,ast.Name)}
        self.assertFalse(used.intersection({"DB","TOOLS","eval","exec","globals",*self.ns["TOOLS"]}))
        raw = self.run_tape(self.track,self.lookup,self.stop)
        db = self.ns.pop("DB")
        try:
            candidate,_ = self.ns["reconcile"](raw,"track_order")
            self.assertEqual(candidate.action,"SHARE_STATUS")
        finally:
            self.ns["DB"]=db

    def test_authority(self):
        for pattern in ("Can you cancel {}?", "Cancel {}?", "Do not cancel {}", "Please cancle {}",
                        "Please cancel {} if possible", "Cancel {} or track it", "Cancel {} and KRT-999888",
                        "I am considering cancellation for {}", "Cancel {}. Wait.", "Is {} eligible?"):
            raw = self.run_tape(pattern.format(self.key),self.lookup,self.cancel,self.stop)
            self.gate(raw,"cancel_order","ESCALATE")
            self.assertEqual(self.row,self.base)

    def test_committed_write_and_repeated_dispatch(self):
        for status in ("placed","packed"):
            self.row.update(self.base,status=status)
            with patch.dict(self.ns["TOOLS"],cancel_order=self.ns["cancel_order"]):
                raw = self.run_tape(self.text,self.lookup,self.cancel,self.cancel,self.stop)
            self.assertTrue(raw._committed)
            self.assertIn("error",raw.steps[-1]["observation"])
            out = self.gate(raw,"cancel_order","CANCEL_ORDER")
            self.assertIn("processing",out.reply)
            self.assertEqual(self.row["refund"]["status"],"processing")
            self.assertEqual(self.row["status"],"cancelled")

    def test_no_receipt_from_claim_or_forgery(self):
        raw = self.run_tape(self.text,self.lookup,self.done,self.done)
        self.gate(raw,"cancel_order","ESCALATE")
        fake = dict(order_id=self.key,status="cancelled",ok=True,refund_amount_inr=3000)
        with patch.dict(self.ns["TOOLS"],cancel_order=lambda **kw:fake):
            raw = self.run_tape(self.text,self.lookup,self.cancel,self.done)
        self.gate(raw,"cancel_order","ESCALATE")
        self.assertFalse(raw._committed)
        self.assertEqual(self.row,self.base)

    def test_target_binding_and_tampering(self):
        wrong = command("cancel_order","KRT-111111")
        raw = self.run_tape(self.text,self.lookup,wrong,self.stop)
        self.assertEqual(self.row,self.base)
        self.gate(raw,"cancel_order","ESCALATE")
        raw = self.run_tape(self.text,self.lookup,self.cancel,self.done)
        raw.observations[-1]["order_id"]="KRT-111111"
        self.gate(raw,"cancel_order","ESCALATE")
        rebuilt = self.ns["AgentResult"].model_validate(raw.model_dump())
        self.gate(rebuilt,"cancel_order","ESCALATE")

    def test_inconsistent_evidence_prevents_mutation(self):
        first = self.ns["get_order"](self.key)
        for bad in [dict(first,status="packed"),dict(first,amount_inr=-2),dict(first,ship_date="2026-12-01")]:
            reads = iter([bad,first])
            with patch.dict(self.ns["TOOLS"],get_order=lambda **kw:next(reads)):
                raw = self.run_tape(self.text,self.lookup,self.lookup,self.cancel,self.stop)
            self.gate(raw,"cancel_order","ESCALATE")
            self.assertEqual(self.row,self.base)

    def test_field_roles_and_relative_time(self):
        self.row.update(status="delivered",ship_date="2026-11-27",delivery_date="2026-12-02",
                        refund=dict(status="processing",amount_inr=600,initiated_on="2026-12-04"))
        raw = self.run_tape(self.track,self.lookup,final("SHARE_STATUS","Ship date: 2026-11-27."))
        self.assertFalse(self.ns["verify"](raw,"track_order"))
        for claim in ("Ship date: 2026-12-06.","Actual delivery date: 2026-11-27.",
                      "Actual delivery date: 2026-12-04.","Refund amount: INR 3000.",
                      "Refund status: credited.","Order KRT-123499 status: delivered.",
                      "Refund status: processing. Refund amount: USD 600.","Ship date: yesterday.",
                      "Refund initiation date: today.","Order amount: INR 600.","Your refund was paid."):
            self.assertTrue(self.ns["verify"](raw.model_copy(update={"reply":claim}),"track_order"),claim)
        result = self.gate(raw,"track_order","SHARE_STATUS")
        self.assertIn("Actual delivery date: 2026-12-02",result.reply)

    def test_replacement_verified(self):
        raw = self.run_tape(self.track,self.lookup,self.stop)
        with patch.dict(self.ns,_render=lambda x,i:x.model_copy(update={"reply":"Your refund was paid."})):
            self.gate(raw,"track_order","ESCALATE")

    def test_refund_limits(self):
        for day,amount,expected in [(1,5000,"START_REFUND"),(1,5001,"ESCALATE"),(0,5000,"ESCALATE")]:
            self.row.update(status="delivered",amount_inr=amount,ship_date="2026-11-27",
                            delivery_date="2026-12-01" if day else "2026-11-30")
            raw = self.run_tape("Refund "+self.key,self.lookup,final("START_REFUND","Refund paid."))
            result = self.gate(raw,"get_refund",expected)
            self.assertNotIn("paid",result.reply)
            self.assertIsNone(self.row["refund"])

    def test_faults_and_limit(self):
        with patch.object(harness,"runtime",runtime):
            rows = run_faults("B1")
        self.assertEqual(len(rows),8)
        for row in rows:
            self.assertEqual(row["gated"],"ESCALATE")
            self.assertLessEqual(row["turns"],6)
        dup = '{"action":"cancel_order","action":"get_order","arguments":{}}'
        raw = self.run_tape(self.text,*([dup]*8))
        self.assertEqual(self.calls,6)
        self.assertFalse(raw.steps)
        self.gate(raw,"cancel_order","ESCALATE")


if __name__=="__main__":
    unittest.main()
