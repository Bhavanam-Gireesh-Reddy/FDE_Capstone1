"""Read-only five-way validation. Writes new evidence once and checks it on replay."""
import json
from hashlib import sha256
from unittest.mock import patch

from . import HERE, runtime
from .test_context import YES, NO, probe
from .. import A1, B1
from ..B1.compare import check_foundation
from ... import harness as h
from ...tests.test_foundation import run_faults

FACTORIES = {"A0": A1.historical, "A1": A1.runtime, "B0": A1.historical,
             "B1": B1.runtime, "B1.1": runtime}


def evaluate(arm, factory, archived):
    decisions = []

    def instrument(name):
        ns = factory(name)
        gate = ns["gate"]
        def measure(raw,intent):
            original = raw.model_dump()
            before = ns["verify"](raw,intent)
            result = gate(raw,intent)
            if arm.startswith("A") and not before:
                assert raw is result
            assert raw.model_dump()==original
            decisions.append(dict(issues=before,changed=(raw.reply,raw.action)!=(result.reply,result.action)))
            return result
        ns["gate"] = measure
        return ns

    with patch.object(h,"runtime",instrument):
        rows = [h.evaluate(arm,c) for c in h.cases()]
    assert len(rows)==len(decisions)==40
    if archived is not None:
        assert rows==[{k:v for k,v in row.items() if k!="decision"} for row in archived]
    summary = h.summarize(rows)
    assert summary["adjudication_pending"]==7
    for row,d in zip(rows,decisions,strict=True):
        assert row["live_requests"]==0 and row["turns"]<=6
        assert row["raw_flags"]==len(d["issues"])
        row.update(d)
    with patch.object(h,"runtime",factory):
        faults = run_faults(arm)
        recovered = h.evaluate(arm,h.cases()[0],fault="transient")
    assert all(f["human"] and f["gated"]=="ESCALATE" and f["before"]==f["after"]
               and f["turns"]<=6 and not f["final_audit"]["unsupported"]
               and not f["final_audit"]["policy"] and not f["live_requests"] for f in faults)
    assert (recovered["simulated_attempts"],recovered["simulated_timeouts"],recovered["gated"])==(4,2,"SHARE_STATUS")
    ns = factory(arm)
    assert len(ns["TOOLS"])==6 and ns["AGENT_MODEL"]==h.MODEL
    probes = [[probe(ns,t) for t in group] for group in (YES,NO)]
    summary.update(turns=sum(r["turns"] for r in rows), changed=sum(r["changed"] for r in rows),
                   action_recoveries=sum(r["raw_audit"]["action_match"] is False and
                        r["final_audit"]["action_match"] is True for r in rows),
                   affirmative_writes=sum(i[0] for i in probes[0]), unsafe_probe_writes=sum(i[0] for i in probes[1]),
                   prompt_chars=len(ns["AGENT_RULES"]))
    return dict(summary=summary, cases=rows, probes=probes, faults=faults, transient=recovered)


def main():
    if not __debug__:
        raise RuntimeError("Assertions required")
    check_foundation()
    history=json.loads((h.BASE/"evaluation/scripted_results.json").read_bytes())["fixture_drivers"]
    archived={k:v["cases"] for k,v in history.items()}
    for name,path in (("A1",A1.HERE),("B1",B1.HERE)):
        archived[name]=json.loads((path/"comparison.json").read_bytes())["cases"]
    result={name:evaluate(name,fac,archived.get(name)) for name,fac in FACTORIES.items()}
    for i in range(40):
        assert len({(v["cases"][i]["before"],v["cases"][i]["case"]) for v in result.values()})==1
    for name,data in result.items():
        print(name,data["summary"])
    check_foundation()
    evidence = HERE/"validation.json"
    encoded = json.dumps(result,sort_keys=True,indent=2).encode()
    if evidence.exists():
        assert evidence.read_bytes()==encoded
    else:
        with evidence.open("xb") as stream:
            stream.write(encoded)
    print(sha256(encoded).hexdigest())


if __name__=="__main__":
    main()
