"""Offline point-in-time audit. No SDK, model calls, tool dispatch or evaluation."""
import hashlib
import json
import math
from pathlib import Path
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs"
EXP = ROOT / "experiments/phase13"
CACHE = Path.home() / "AppData/Local/Temp/ticketsense_cache"
SEAL = DOC / "phase13f0_completion_seal.json"
ADVANCED = {
    "phase11d_paired_checkpoint.json": "8cacc73695c24e483d7c1ae7bfb413d43b290e06cff7e97e3ada877457132ac1",
    "llm_cache.json": "369fdec5784b7bac67224b6b7463f8d2ffd27ba1df2631afa52ed1273b36a080",
    "inference_usage.json": "efe025dc8fa8d79e55194ed219b2c5a181275252f2dd674ffd3fc12bc1afaae8",
}


def read(path):
    return json.loads(path.read_bytes())


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":")).encode()).hexdigest()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def resolve(name):
    if name in ("llm_cache.json", "inference_usage.json", "phase3_dev_progress.json"):
        return CACHE/name
    return ROOT/name if (ROOT/name).is_file() else DOC/name


def protected():
    parent = DOC/"phase13a/evidence.json"
    assert sha(parent) == "08e1bafcc228cb2f83e23110330de8406a408d96c0c6c501616dfd8f2ab18a01"
    previous = read(parent)
    assert len(previous["sha256"]) == 66
    changes = {k:actual for k,v in previous["sha256"].items() if (actual:=sha(resolve(k))) != v}
    assert changes == ADVANCED
    with zipfile.ZipFile(ROOT/"submission/TicketSense_submission.zip") as z:
        assert not z.testzip()
        assert hashlib.sha256(z.read("README.md")).hexdigest()==previous["archived_readme"]
    foundation = EXP/"manifests/foundation.json"
    identity = EXP/"architectures/B1_1/identity.json"
    assert sha(identity)=="f1bea1421334da6cde04cbd14114cde12fccbb0b0207c497cdac20803f16031b"
    experiment = read(identity)
    for group in (experiment["historical"], experiment["evidence"],
                  *(v["sources"] for v in experiment["candidates"].values())):
        assert all(sha(EXP/k)==v for k,v in group.items())
    files = read(foundation)["sha256"]
    assert len(files)==18 and all(sha(EXP/k)==v for k,v in files.items())
    for name in ("A1","B1"):
        directory = EXP/"architectures"/name
        assert all(sha(directory/k)==v for k,v in read(directory/"identity.json")["files"].items())
    return dict(phase13a=sha(parent), phase13b=sha(foundation), phase13e=sha(identity),
                prior86=sha(DOC/"phase12_evidence.json"), advanced=changes,
                paired_report=sha(DOC/"phase11d_paired_evaluation.md"),
                reference_prefix=previous["paired_prefix"])


def receipts(prefix):
    paired = read(resolve("phase11d_paired_checkpoint.json"))
    old = read(DOC/"phase12_evidence.json")
    assert paired["status"]=="complete" and paired["next"] is None
    assert paired["protected"]==old["protected"]
    assert all(sha(resolve(k))==v for k,v in paired["protected"].items())
    assert paired["prompt"]=="v1-zero" and paired["model"]=="openai/gpt-oss-20b"
    records = paired["predictions"]
    assert [r["ticket_id"] for r in records]==[f"REV-{i:03d}" for i in range(1,121)]
    assert digest(records[:86])==old["prefix"]==prefix
    events = read(CACHE/"inference_usage.json")["events"]
    cache = read(CACHE/"llm_cache.json")
    assert len(events)==559 and len(cache)==553 and digest(events[:525])==old["events"]
    assert events[439:]==[e for r in records for e in r["events"]]
    assert len({e["id"] for e in events[439:]})==120
    index = {}
    for key,value in cache.items():
        index.setdefault(digest(value),[]).append(key)
    keys = []
    for r in records:
        key, = index[r["cache_digest"]]
        keys.append(key)
        e, = r["events"]
        assert not r["cached"] and e["model"]==paired["model"] and e["status"]=="success" and e["usage_known"]
        assert all(r[k]==cache[key][k]==e[k] for k in ("prompt_tokens","completion_tokens"))
        parsed = json.loads(cache[key]["content"])
        assert r["valid"] and all(parsed[k]==r[k] for k in ("intent","confidence"))
        assert r["needs_human"]==(r["intent"]=="OTHER" or r["confidence"]=="low")
    assert len(set(keys))==120 and digest(keys[86:])==old["remaining_keys"]
    assert digest({k:v for k,v in cache.items() if k not in keys[86:]})==old["cache"]
    assert all(b["prefixes_and_protected_evidence_verified"] for b in paired["batches"])
    svm = read(DOC/"phase11d_grouped_independent_checkpoint.json")
    assert digest(keys)==paired["ordered_keys_sha256"]==svm["baseline_plan"]["ordered_key_digest"]
    assert paired["holdout_sha256"]==svm["holdout_sha256"]==old["holdout"]
    manifest = read(DOC/"phase11d_grouped_svm_manifest.json")
    assert manifest["model_sha256"]==sha(DOC/"phase11d_grouped_svm.npz")
    assert manifest["hybrid"]["llm_model"]==paired["model"]
    assert manifest["hybrid"]["id"]=="phase11d-v1-zero-svm-agreement-v1"
    # Audit existing labels. The pinned agreement policy only changes abstention.
    from run_phase11d_independent import frozen_agreement
    import inspect
    assert hashlib.sha256(inspect.getsource(frozen_agreement).encode()).hexdigest()==manifest["hybrid"]["rule_sha256"]
    counts = [0,0,0,0]
    for r,s in zip(records,svm["predictions"],strict=True):
        assert r["ticket_id"]==s["ticket_id"]
        counts[2*int(r["intent"]==s["gold"])+int(s["prediction"]==s["gold"])]+=1
    neither, svm_only, llm_only, both = counts
    n = llm_only+svm_only
    p = min(1,2*sum(math.comb(n,i) for i in range(min(llm_only,svm_only)+1))/2**n)
    assert counts==[0,20,0,100] and p==1.9073486328125e-06
    ext = read(DOC/"phase12b_challenge_checkpoint.json")["challenge_metrics"]
    assert (ext["correct"],ext["n"])==(46,130)
    return dict(paired=120, llm=both+llm_only, svm=both+svm_only, hybrid_labels=both+llm_only,
                exact_two_sided=p, holdout=old["holdout"], ordered_keys=digest(keys),
                events=digest(events), cache=digest(cache), predictions=digest(records),
                prior_events=old["events"], prior_cache=old["cache"], external=[46,130])


def candidates():
    # Load pinned definitions only. No calls to run_agent, gate, tools or graders.
    from experiments.phase13.architectures import runtime, A1, B1, B1_1
    arms=read(EXP/"architectures/B1_1/identity.json")["candidates"]
    audit=read(EXP/"architectures/B1_1/validation.json")
    book = read(ROOT/"TicketSense_Final.ipynb")
    shared = {c["id"]:hashlib.sha256("".join(c["source"]).encode()).hexdigest()
              for c in book["cells"] if c["id"] in ("sta-010","sta-029")}
    result={}
    for name,factory in {"A0":runtime,"A1":A1.runtime,"B0":runtime,"B1":B1.runtime,"B1.1":B1_1.runtime}.items():
        ns=factory(name)
        bundle=arms[name].copy()
        value=bundle.pop("bundle")
        assert shared==bundle["shared_cells"]
        assert all(hashlib.sha256(ns[k].encode()).hexdigest()==v for k,v in bundle["prompts"].items())
        assert value==hashlib.sha256(json.dumps(bundle,sort_keys=True).encode()).hexdigest()
        fixed=128+2*64+1000+len((ns["AGENT_RULES"]+"Customer ticket:\n\n\n"+ns["FIRST_STEP"]).encode())
        result[name]=dict(bundle=value, first_turn_fixed_reservation=fixed,
                          unsafe_probe_writes=audit[name]["summary"]["unsafe_probe_writes"])
    return result


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    sys.path.insert(0,str(ROOT))
    anchors=protected()
    record=dict(phase="13F.0", anchors=anchors, comparison=receipts(anchors["reference_prefix"]),
                candidates=candidates(), verifier=sha(Path(__file__)))
    assert protected()==anchors
    if sys.argv[1:]==["--create"]:
        with SEAL.open("x",encoding="utf8") as out:
            json.dump(record,out,sort_keys=True,indent=2)
    elif sys.argv[1:]:
        raise SystemExit("Expected no arguments or --create")
    assert read(SEAL)==record
    print("Verified 63 unchanged + 3 authorized advances, 18 foundation files, 120 pairs, 553 cache, 559 events")
    print(record["candidates"])
    print("Completion seal",sha(SEAL))
