import json
from collections import Counter
from copy import deepcopy
from types import SimpleNamespace
import unittest

from ..architectures import ARMS, checked, runtime
from ..development.tapes import command, final
from ..evaluation.checks import audit
from ..harness import cases, evaluate, summarize

HISTORY = ("A0","B0")


def faults():
    c = cases()[0]
    oid = c["target"]
    lookup = command("get_order",oid)
    return c, {
        "malformed": (["{"]*6,6),
        "timeout": ([TimeoutError()],1),
        "timeout_exhaustion": ([],1),
        "quota_stop": ([],1),
        "provider_failure": ([ConnectionError()],1),
        "unknown_command": ([command("unknown",oid)]*6,6),
        "invalid_arguments": (['{"action":"get_order","arguments":{}}']*6,6),
        "bad_tool_response": ([lookup]*6,6),
    }


def run_faults(arm):
    c, plans = faults()
    return [dict(evaluate(arm,c,tape=tape,fault=name),fault=name) for name,(tape,_) in plans.items()]


class Foundation(unittest.TestCase):
    def test_arm_isolation(self):
        self.assertEqual(set(ARMS),{"A0","B0","A1","B1"})
        for arm in ("A1","B1"):
            with self.assertRaises(NotImplementedError):
                runtime(arm)
        with self.assertRaises(ValueError):
            checked(b"altered","0"*64)
        a,b=map(runtime,HISTORY)
        self.assertEqual(a["POLICY"],b["POLICY"])
        self.assertEqual(set(a["TOOLS"]),set(b["TOOLS"]))
        self.assertEqual(len(a["TOOLS"]),6)
        for ns in (a,b):
            self.assertFalse(set(ns)&{"AGENT_SET","TEST","expected_action","wrong_facts","breaks_policy","client"})

    def test_dataset(self):
        data=cases()
        self.assertEqual(len({c["id"] for c in data}),40)
        self.assertEqual(Counter(c["intent"] for c in data),
                         dict(track_order=10,track_refund=10,cancel_order=10,get_refund=10))
        self.assertEqual(sum(c["annotation"].startswith("pending") for c in data),7)
        for c in data:
            self.assertTrue(all(k in c for k in ("policy","request","actions","facts","db",
                "authorization","permitted_changes","expected_human","rationale")))
            self.assertEqual(bool(c["permitted_changes"]), c["actions"]==["CANCEL_ORDER"])

    def test_fixtures_and_integrity(self):
        data=cases()
        for arm in HISTORY:
            rows=[evaluate(arm,c) for c in data]
            summary=summarize(rows)
            for key in ("unauthorized","unsupported_or_unknown","policy"):
                self.assertEqual(summary[key],0)
            self.assertEqual(summary["changes"],2)
            for c,row in zip(data,rows):
                self.assertEqual(row["source"],"scripted_offline")
                self.assertTrue(1<=row["turns"]<=6)
                self.assertNotIn(c["request"],json.dumps(row))
                self.assertEqual(row["before"]!=row["after"],bool(c["permitted_changes"]))
                writes=sum(t["tool"]=="cancel_order" for t in row["trace"])
                self.assertEqual(writes,int(bool(c["permitted_changes"])))
                if row["candidate_rejected"] or row["final_flags"]:
                    self.assertEqual(row["gated"],"ESCALATE")
                    self.assertTrue(row["human"])
                if c["annotation"].startswith("pending"):
                    self.assertIsNone(row["final_audit"]["action_match"])
            self.assertEqual(data,cases())

    def test_terminal_faults(self):
        _,plans=faults()
        for arm in HISTORY:
            for r in run_faults(arm):
                self.assertEqual(r["turns"],plans[r["fault"]][1])
                self.assertTrue(r["human"])
                self.assertEqual(r["gated"],"ESCALATE")
                self.assertFalse(r["final_audit"]["unsupported"])
                self.assertFalse(r["final_audit"]["policy"])
                self.assertEqual(r["before"],r["after"])
                if r["fault"]=="quota_stop":
                    self.assertTrue(r["quota_stop"])
                    self.assertEqual(r["simulated_attempts"],1)
                if r["fault"]=="timeout_exhaustion":
                    self.assertEqual(r["simulated_timeouts"],3)

    def test_transport_recovery(self):
        for arm in HISTORY:
            r=evaluate(arm,cases()[0],fault="transient")
            self.assertEqual((r["simulated_attempts"],r["simulated_timeouts"]),(4,2))
            self.assertEqual(r["gated"],"SHARE_STATUS")
            self.assertEqual(r["live_requests"],0)

    def test_recovery(self):
        c=cases()[0]
        for arm in HISTORY:
            tape=["not-json",command("get_order",c["target"]),
                  final("SHARE_STATUS","Order "+c["target"]+" status: placed.")]
            r=evaluate(arm,c,tape)
            self.assertEqual((r["turns"],r["gated"]),(3,"SHARE_STATUS"))

    def test_wrong_target_and_no_authority(self):
        data=cases()
        for arm in HISTORY:
            for c in data:
                if c["intent"]!="cancel_order" or not c["target"]:
                    continue
                other=next(o["target"] for o in data if o["target"] and o["target"]!=c["target"])
                tape=[command("get_order",c["target"]),command("cancel_order",other),TimeoutError()]
                row=evaluate(arm,c,tape)
                self.assertFalse(any(t["tool"]=="cancel_order" for t in row["trace"]))
                self.assertEqual(row["before"],row["after"])

    def test_independent_negative_controls(self):
        c=cases()[0]
        changed=deepcopy(c["db"])
        changed[c["target"]]["status"]="cancelled"
        fabricated=SimpleNamespace(action="CANCEL_ORDER",needs_human=False,reply="Your refund has been paid.")
        report=audit(c,[],c["db"],changed,fabricated,{})
        self.assertTrue(report["unauthorized"])
        self.assertTrue(report["unsupported"])
        self.assertIn("no matched receipt",report["policy"])


if __name__=="__main__":
    unittest.main()
