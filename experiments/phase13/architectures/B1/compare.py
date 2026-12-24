"""Run the frozen development tapes and preserve decision-stage diagnostics."""
import json
from hashlib import sha256
from unittest.mock import patch
from . import HERE, runtime
from ... import harness
from ...integrity import verify


def check_foundation():
    verify()
    def digest(path):
        return sha256(path.read_bytes()).hexdigest()
    a = HERE.parent/"A1"
    assert digest(a/"identity.json")=="d0316b62696751720b98ffa2e78037c6ecc95c8cf36cd16158f4a80f5419d74d"
    identity = json.loads((a/"identity.json").read_bytes())
    assert digest(harness.BASE/"manifests/foundation.json")==identity["foundation"]
    assert all(digest(a/name)==value for name,value in identity["files"].items())


def compare():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    check_foundation()
    cases = harness.cases()
    archived = json.loads((harness.BASE/"evaluation/scripted_results.json").read_bytes())
    original = archived["fixture_drivers"]["B0"]
    baseline = [harness.evaluate("B0",c) for c in cases]
    assert baseline==original["cases"]
    details = []
    def observed(arm):
        ns = runtime(arm)
        resolve = ns["reconcile"]
        check = ns["verify"]
        def audit(raw,intent):
            candidate,reason = resolve(raw,intent)
            details.append(dict(reason=reason,raw_issues=check(raw,intent),
                            candidate_issues=check(candidate,intent),
                            changed=(raw.action,raw.reply)!=(candidate.action,candidate.reply)))
            return candidate,reason
        ns["reconcile"]=audit
        return ns

    with patch.object(harness,"runtime",observed):
        rows = [harness.evaluate("B1",c) for c in cases]
    assert len(rows)==len(details)==40
    for old,new,decision in zip(baseline,rows,details,strict=True):
        assert old["case"]==new["case"] and old["before"]==new["before"]
        assert new["turns"]<=6 and not new["live_requests"]
        assert bool(decision["candidate_issues"])==new["candidate_rejected"]
        new["decision"]=decision
    stats=harness.summarize(rows)
    assert stats["adjudication_pending"]==7
    return dict(source="scripted_offline",B0=original["summary"],B1=stats,
                changes=[r["case"] for o,r in zip(baseline,rows) if o["gated"]!=r["gated"]],
                dispatch_changes=[r["case"] for o,r in zip(baseline,rows) if o["trace"]!=r["trace"]],
                cases=rows)


if __name__=="__main__":
    data = compare()
    path = HERE/"comparison.json"
    if path.exists():
        assert data == json.loads(path.read_bytes())
    else:
        with path.open("x",encoding="utf8") as out:
            json.dump(data,out,sort_keys=True,indent=2)
    print({k:v for k,v in data.items() if k!="cases"})
