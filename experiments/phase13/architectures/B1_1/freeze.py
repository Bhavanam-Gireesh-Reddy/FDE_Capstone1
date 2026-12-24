"""Create once, then compare byte identities against the recorded seal."""
import json
from hashlib import sha256

from .validate import FACTORIES, HERE, check_foundation, h
from ...integrity import sha


def identities():
    check_foundation()
    base = h.BASE
    source = json.loads((base.parents[1]/"docs/phase13a/evidence.json").read_bytes())
    shared = ["architectures/__init__.py"]
    def files(paths):
        return {name:sha(base/name) for name in paths}
    def units(arm,*names):
        return [f"architectures/{arm}/{name}" for name in names]
    paths = {arm:shared+units(arm,"sta-031.txt","sta-034.txt") for arm in ("A0","B0")}
    paths["A1"]=paths["A0"]+units("A1","__init__.py","controller.py","verifier.py")
    paths["B1"]=paths["B0"]+units("B1","__init__.py","controller.py","resolution.py")
    paths["B1.1"]=paths["B1"]+units("B1_1","__init__.py")
    result={}
    for name, factory in FACTORIES.items():
        ns = factory(name)
        identity = dict(sources=files(paths[name]), shared_cells={
            k:source["revisions"]["B0"]["cells"][k] for k in ("sta-010","sta-029")},
            prompts={k:sha256(ns[k].encode()).hexdigest() for k in ("AGENT_RULES","FIRST_STEP","NEXT_STEP")})
        result[name] = dict(identity, bundle=sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest())
    assert result["B1"]["prompts"]==result["B1.1"]["prompts"]
    return dict(phase="13E", live_requests=0, live_accuracy=None, candidates=result,
                historical=files(["manifests/foundation.json","architectures/A1/identity.json",
                                  "architectures/B1/identity.json","development/cases.json","evaluation/checks.py"]),
                evidence=files(units("B1_1","test_context.py","validate.py","validation.json","freeze.py","READINESS.md")))


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    data = identities()
    path = HERE/"identity.json"
    if not path.exists():
        with path.open("x",encoding="utf8") as f:
            json.dump(data,f,indent=2,sort_keys=True)
    assert json.loads(path.read_bytes())==data
    for name,item in data["candidates"].items():
        print(name,item["bundle"])
    print("Seal",sha(path))
