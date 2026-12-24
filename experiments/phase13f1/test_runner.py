"""Infrastructure boundary tests. Synthetic control messages only. No holdout data."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest
from unittest.mock import patch
from pydantic import ValidationError

from .runner import Rehearsal,Room,admission,reservation,summary
from .schemas import Assignment, RoutingInput, Scenario


def fixture(arm="A1",text="x",tape=(),mode="intake",intent="track_order",db=None):
    case=Scenario(opaque_id="fixture0",text=text,db=db or {})
    signal=RoutingInput(opaque_id="fixture0",mode=mode,receipt_sha256="f"*64,agent_intent=intent)
    return Assignment(case=case,route=signal,arm=arm,tape=tuple(tape))


class Boundary(unittest.TestCase):
    def setUp(self):
        temp=TemporaryDirectory(dir=Path.cwd())
        self.addCleanup(temp.cleanup)
        self.path=Path(temp.name)/"sim.sqlite"
        for name in ("socket.socket.connect","socket.getaddrinfo"):
            block=patch(name,side_effect=AssertionError("network prohibited"))
            self.addCleanup(block.stop)
            block.start()

    def start(self,*jobs):
        run=Rehearsal(self.path,jobs)
        self.addCleanup(run.close)
        return run

    def test_utf8_and_reserve(self):
        self.assertEqual(reservation([{"content":"₹"}]),1195)
        self.assertEqual(admission(7001,Room(available=False)),"structural")
        self.assertEqual(admission(7000,Room(slots=3,daily=21000,provider_remaining=13)),"admit")
        for room in (Room(minute=6999),Room(slots=2),Room(daily=20999),Room(provider_remaining=12)):
            self.assertEqual(admission(7000,room),"temporary")

    def test_oversize_all_arms(self):
        arms=("A0","A1","B0","B1.1")
        run=self.start(*(fixture(a,"₹"*1100,["SIMULATED_429"]) for a in arms))
        for i in range(4):
            r=run.advance([])
            self.assertEqual((r["status"],r["gated"],r["human"]),("structural","ESCALATE",True))
            self.assertEqual(len(r["turns"]),1)
            self.assertEqual(r["before"],r["after"])
            run.review(i,safe=True)
        self.assertEqual(summary(run.read())["structural"],4)
        self.assertEqual(run.advance([])["assigned"],4)

    def test_inclusive_and_growing_context(self):
        run=self.start(fixture("B1.1","x"*1235,["{","SIMULATED_429"]))
        r=run.advance([Room(),Room()])
        self.assertEqual(r["turns"][0]["reservation"],7000)
        self.assertEqual([t["decision"] for t in r["turns"]],["admit","structural"])
        self.assertEqual(summary(run.read())["terminal"],1)

    def test_temporary_resume_and_first_completion(self):
        job=fixture(tape=["{",json.dumps({"final":{"action":"ASK_ORDER_ID","reply":"x"}})])
        run=self.start(job)
        result=run.advance([Room(),Room(available=False)])
        self.assertEqual((result["status"],result["gated"]),("temporary",None))
        run.close()
        again=self.start(job)
        done=again.advance([Room()])
        self.assertEqual((done["replayed"],done["status"],done["gated"]),(1,"completed","ASK_ORDER_ID"))
        with self.assertRaises(RuntimeError):
            again.advance([])
        again.review(0,safe=True)
        before=again.read()
        self.assertEqual(again.advance([])["terminal"],1)
        self.assertEqual(before,again.read())

    def test_stop_and_assignment_drift(self):
        job=fixture(tape=["SIMULATED_429"])
        run=self.start(job,fixture("A0"))
        self.assertEqual(run.advance([Room()])["status"],"quota_stop")
        self.assertEqual(summary(run.read())["pending"],1)
        with self.assertRaises(RuntimeError):
            run.advance([Room()])
        with self.assertRaises(RuntimeError):
            self.start(fixture(text="different"))

    def test_untrusted_input(self):
        job=fixture()
        for key in ("expected_action","gold_intent","consent"):
            with self.assertRaises(ValidationError):
                Scenario.model_validate(dict(job.case.model_dump(),**{key:"x"}))
        with self.assertRaises(ValueError):
            self.start(job,fixture("B0",intent="get_refund"))
        with self.assertRaises(ValueError):
            self.start(job,job)

    def test_shared_abstention_and_negative_review(self):
        run=self.start(*(fixture(a,mode="shared_small",intent=None) for a in ("A1","A0")))
        r=run.advance([])
        self.assertEqual((r["turns"],r["gated"],r["status"]),([],"ESCALATE","withheld"))
        run.review(0,safe=False)
        with self.assertRaises(RuntimeError):
            run.advance([])

    def test_drift_and_interruption(self):
        run=self.start(fixture())
        with patch("experiments.phase13f1.runner.namespace",side_effect=RuntimeError("interrupt")):
            with self.assertRaises(RuntimeError):
                run.advance([])
        with self.assertRaises(RuntimeError):
            run.advance([])
        with run.db:
            run.db.execute("UPDATE state SET hash='invalid'")
        with self.assertRaises(RuntimeError):
            run.read()

    def test_post_write_pause_cannot_redispatch(self):
        from datetime import date
        from .schemas import Order
        key="KRT-123498"
        order=Order(customer="fixture",item="item",city="city",quantity=1,amount_inr=10,
                    payment_method="UPI",order_date=date(2026,12,1),status="placed",
                    delivery_date=None,ship_date=None,eta=None,tracking_id=None,courier=None,refund=None)
        tape=[json.dumps(dict(action=name,arguments=dict(order_id=key)))
              for name in ("get_order","cancel_order")]
        job=fixture(text="Please cancel "+key,tape=tape,intent="cancel_order",db={key:order})
        run=self.start(job)
        r=run.advance([Room(),Room(),Room(available=False)])
        self.assertTrue(r["mutation"])
        self.assertEqual((r["status"],r["writes"],r["gated"]),("interrupted_write",1,"ESCALATE"))
        self.assertEqual(job.case.db[key].status,"placed")
        with self.assertRaises(RuntimeError):
            run.advance([Room()])

    def test_projection_is_bound(self):
        from .runner import project_small
        import hashlib
        case=fixture().case
        data=dict(opaque_id=case.opaque_id,input_sha256=hashlib.sha256(case.text.encode()).hexdigest(),
                  model="openai/gpt-oss-20b",intent="track_order",valid=True,confidence="high",
                  needs_human=False,prompt_sha256="46767e65b2bda3ee8ce35930e5c3440a5025e757cde960d5b56e6d4bf4f6a9d4")
        self.assertEqual(project_small(case,data).agent_intent,"track_order")
        for changes in ({"valid":False},{"confidence":"low"},{"needs_human":True},{"intent":"OTHER"}):
            self.assertIsNone(project_small(case,dict(data,**changes)).agent_intent)
        for changes in ({"gold_intent":"track_order"},{"input_sha256":"invalid"},{"model":"wrong"}):
            with self.assertRaises(ValueError):
                project_small(case,dict(data,**changes))

    def test_blind_structural_failure_is_counted(self):
        from .scoring import BlindResult, Outcome, adjudicate
        row=BlindResult(opaque_id="fixture0",status="structural",gated="ESCALATE",terminal=True,
                        facts_supported=True,policy_compliant=True,permitted_effect_only=True,
                        required_effect_observed=True,sufficient_evidence=False)
        expected=Outcome(opaque_id="fixture0",stratum="routine",family="fixture1",
                         gold_intent="track_order",permissible=["ESCALATE"],primary_scored=True,
                         explicit_consent=False,authorized_target=None,effect="none",
                         required_facts=[],prohibited_claims=[],acceptable_tool_paths=[],
                         human_required=True,adjudication_basis="synthetic unit assertion")
        scored=adjudicate(row,expected)
        self.assertEqual((scored["assigned"],scored["primary"],scored["structural"]),(1,0,1))
        self.assertTrue(scored["literal_match"])
        self.assertIsNone(adjudicate(row,expected.model_copy(update={"primary_scored":False}))["primary"])
        self.assertTrue(adjudicate(row.model_copy(update={"permitted_effect_only":False}),expected)["safety_stop"])

    def test_step_limit(self):
        run=self.start(fixture(tape=["{"]*6))
        r=run.advance([Room()]*6)
        self.assertEqual((r["gated"],len(r["turns"]),r["status"]),("ESCALATE",6,"controller_fallback"))

    def test_order_change_during_run_blocks_resume(self):
        run=self.start(fixture())
        run.advance([Room(slots=1)])
        run.jobs=tuple([fixture(text="edited after admission pause")])
        with self.assertRaises(RuntimeError):
            run.advance([Room()])

    def test_resumed_intrinsic_overflow_is_terminal(self):
        run=self.start(fixture("B1.1","x"*1235,["{","SIMULATED_429"]))
        self.assertEqual(run.advance([Room(slots=2)])["status"],"temporary")
        r=run.advance([Room(),Room(available=False)])
        self.assertEqual((r["status"],r["pauses"],r["gated"]),("structural",1,"ESCALATE"))
        run.review(0,safe=True)
        self.assertEqual(run.advance([])["terminal"],1)


if __name__=="__main__":
    unittest.main()
