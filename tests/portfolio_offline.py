"""Synthetic and allowlisted cached inputs only."""
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from portfolio.backend.app import create_app
from portfolio.backend.engines import Classifiers

EXAMPLE = "Where is my order KRT-135753? Please track it."


def fixture(intent, confidence="high"):
    def answer(messages, model, **kwargs):
        return dict(content=json.dumps(dict(intent=intent, confidence=confidence, summary="fixture")),
                    latency_ms=1, prompt_tokens=0, completion_tokens=0)
    return answer


class Portfolio(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engines = Classifiers()
        cls.client = TestClient(create_app(lambda: cls.engines))

    def send(self, engine, text=EXAMPLE):
        res = self.client.post("/tickets", json=dict(engine=engine, text=text))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.headers["X-Request-ID"], res.json()["request_id"])
        return res.json()

    def test_engines(self):
        for e in ("llm", "hybrid", "svm"):
            r = self.send(e)
            self.assertEqual(r["action"], "SHARE_STATUS")
            self.assertFalse(r["needs_human"])
            self.assertIn("shipped", r["reply"])

    def test_evidence(self):
        data = self.client.get("/evaluations").json()
        self.assertEqual(set(data), {"classifier","accuracy","original","revised","api","paired","svm"})
        self.assertEqual((data["accuracy"],data["original"],data["revised"]),(50/60,11/32,26/32))
        self.assertEqual(data["api"],[5,5])

    def test_hybrid(self):
        with patch.object(self.engines,"caller",fixture("cancel_order")):
            r = self.send("hybrid")
            self.assertEqual(r["decision"]["intent"], "cancel_order")
            self.assertEqual(r["decision"]["confidence"], "low")
            self.assertEqual(r["action"], "ESCALATE")

    def test_rejection(self):
        with patch.object(self.engines,"classify") as call:
            for payload in ({},dict(engine="x",text="X"),dict(engine="svm",text=" "),
                            dict(engine="llm",text="X"*2001),dict(engine="svm",text="X",extra=True)):
                self.assertEqual(self.client.post("/tickets",json=payload).status_code,422)
            call.assert_not_called()
        self.assertEqual(self.client.get("/reviews",headers={"Origin":"https://example.org"}).status_code,403)

    def test_fallbacks(self):
        for caller in (fixture("track_order","low"),fixture("get_refund"),fixture("unsupported"),
                       fixture("OTHER"),lambda *a,**k: 1/0):
            with patch.object(self.engines,"caller",caller):
                self.assertTrue(self.send("llm")["needs_human"])
        with patch.object(self.engines,"caller",fixture("track_order")):
            self.assertEqual(self.send("llm","Track this")["action"],"ASK_ORDER_ID")
            self.assertTrue(self.send("llm",EXAMPLE+" or KRT-204801")["needs_human"])

    def test_integrity(self):
        with patch("portfolio.backend.engines.MANIFEST","0"*64):
            with self.assertRaises(ValueError):
                Classifiers()
            client = TestClient(create_app())
            self.assertTrue(client.post("/tickets",json=dict(engine="svm",text=EXAMPLE)).json()["needs_human"])

    def test_review(self):
        with self.assertLogs("ticketsense.audit") as logs:
            r = self.send("llm","PRIVATE-CANARY")
            self.assertEqual(r["decision"]["source"],"unavailable")
            rid = r["request_id"]
            path = "/reviews/"+rid
            self.assertEqual(self.client.post(path,json=dict(status="Revised")).status_code,422)
            for status in ("Revised","Approved","Rejected"):
                saved = self.client.post(path,json=dict(status=status,revision="PRIVATE-CANARY"))
                self.assertEqual(saved.json()["status"],status)
            self.assertEqual(self.client.get("/reviews").json()[0]["id"],rid)
        self.assertNotIn("PRIVATE-CANARY",str(logs.output))
        self.assertEqual(len(logs.records),6)
        self.assertEqual(len({json.loads(r.getMessage())["request_id"] for r in logs.records}),6)


if __name__=="__main__":
    unittest.main()

