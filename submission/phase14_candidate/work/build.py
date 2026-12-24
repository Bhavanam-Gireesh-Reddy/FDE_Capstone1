"""Local maintainer tool. Read protected artifacts only, emit a new review document."""
from pathlib import Path
import json, hashlib, textwrap, sys, re
from collections import Counter
import nbformat as nb

W = Path(__file__).resolve().parent
D = W.parent
ROOT = D.parents[1]
read = lambda p: json.loads(p.read_bytes())
sha = lambda data: hashlib.sha256(data).hexdigest()
canonical = lambda obj: json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
base = read(D/"baseline.json")
def verify():
    for p,h in base["files"].items():
        if sha((ROOT/p).read_bytes()) != h:
            raise RuntimeError("Protected artifact mismatch: " + p)
if __name__ == "__main__":
    verify()
    assert not sys.flags.optimize
    old = read(D.parent/"TicketSense_Final.ipynb")["cells"]
    S = ["".join(c["source"]) for c in old]
    def lines(i,a,b=None):
        return "\n".join(S[i].splitlines()[a-1:b]) + "\n"
    def snippet(f):
        return (W/(f+".py")).read_text(encoding="utf8")
    def archive(ident,title,obj,code):
        data = canonical(obj)
        add(ident, 'print('+repr(title)+')\n_payload = '+repr(data.decode())+
            '\nassert _sha(_payload.encode()) == '+repr(sha(data))+'\n'+code)
    N = nb.v4.new_notebook(metadata={"kernelspec":dict(name="python3",language="python",display_name="Python 3")})
    def add(ident,body,markdown=False):
        cell=(nb.v4.new_markdown_cell if markdown else nb.v4.new_code_cell)(body.strip())
        cell.id = ident
        N.cells.append(cell)
    def keep(i,body=None):
        add(old[i]["id"],S[i] if body is None else body,old[i]["cell_type"]=="markdown")
    def copycells(*ids):
        for i in ids: keep(i)
    def wrap(header,body):
        return header+"\n"+textwrap.indent(body,"    ")
    private=Path(sys.argv[1])
    events=read(private/"inference_usage.json")["events"]
    cache=read(private/"llm_cache.json")
    dev=read(private/"phase3_dev_progress.json")["evaluations"]
    assert len(events)==559 and len(cache)==553 and len(dev)==3
    reports={v["version"]:{k:w for k,w in v["report"].items() if k!="preds"} for v in dev.values()}
    assert all(v["complete"] and len(v["preds"])==30 for v in dev.values())
    system=dev["openai/gpt-oss-20b:v1-zero"]["prompt_sha256"]
    seal=W/"identity.json"
    receipt_hash=None
    if seal.exists():
        ids=read(seal)
        assert ids["system"]==system
        subset={k:cache[k] for k in ids["keys"]}
        assert len(subset)==30
        for k,p in zip(ids["keys"],dev["openai/gpt-oss-20b:v1-zero"]["preds"],strict=True):
            assert all(cache[k][f]==p[f] for f in ("prompt_tokens","completion_tokens","latency_ms"))
        receipt_hash=sha(canonical(subset))
        if len(sys.argv)>2:
            with Path(sys.argv[2]).open('xb') as fp: fp.write(canonical(subset))
    add("candidate-scope", """# TicketSense · Phase 14A academic review copy
**Offline by default.** This is a proposed compatibility review of the frozen A1 source. Its live results are unknown. No architecture has been promoted. Historical tables are read-only extracts and never populate this session's grading variables. A0 and B0 results belong to different controllers.

Use the README for setup. Running cells in order validates deterministic components and fixtures. Model tasks remain explicit entry points. Course checkpoints below describe expected output, not the status of this session. The final course summary is intentionally session-only.""",True)
    keep(0,S[0].split("## What is provided")[0])
    keep(1,"## Part 0 — Portable initialization\n\nA new kernel is required for each mode. Use a trusted local Bitext Arrow file. No installation or dataset download is attempted.")
    keep(3,'''from pathlib import Path
import os, sys, importlib.metadata
if not __debug__:
    raise RuntimeError("Assertions must remain enabled")
if "_TS_BOOT" in globals():
    raise RuntimeError("Restart the kernel before reinitializing")
_TS_BOOT = True
MODE = os.getenv("TS_MODE","offline")
if MODE not in ("offline","live","replay"):
    raise ValueError("Unknown execution mode")
for name in ("datasets","pydantic","openai","fastapi","httpx","httpx2","IPython","ipykernel"):
    print(name,importlib.metadata.version(name))
print("Execution mode", MODE)''')
    keep(4)
    keep(5,"### Provider boundary\nSMALL and LARGE retain the official Groq endpoint and settings. Credentials are read from the process environment only during a separately authorized live session.")
    keep(6,lines(6,2,4)+f"\nSYSTEM_HASH = {system!r}\nRECEIPT_HASH = {receipt_hash!r}")
    keep(7,"Live requests bypass all response lookup. Replay accepts only pinned SMALL v1-zero DEV receipts with exact request settings. Logged replay tokens and latency describe the original response. The session budget excludes these hits.")
    gateway=lines(8,4,11).replace("_groq_key",'os.environ["GROQ_API_KEY"]')+snippet("gateway")+"\n"+lines(8,58)
    gateway=gateway.replace("RPM_BUDGET = 25      # requests per minute (free plan: 30)","RPM_BUDGET = 8")
    gateway=gateway[:gateway.index('        if content:')]+'''        _record_live(key, reply, call_id)
'''+gateway[gateway.index('    USAGE.append'):]
    gateway=gateway.replace('use = use or ','''replayed = _enter_gateway(model, messages, json_mode, max_tokens, call_id, use)
    if replayed is not None:
        return replayed
    use = use or ''').replace('    if live and key in CACHE:\n        return _from_cache(model, key, call_id)\n','')
    gateway=gateway.replace('cache -> pacing -> request -> retry on 429/timeout/5xx','mode -> pacing -> request -> transient retries, stop on SDK 429').replace('swaps the client','is reserved')
    gateway=gateway.replace("Re-runs of finished cells are free thanks to the cache.","Do not retry finished cells.")
    gateway=gateway.replace('"cached": True, "live": True','"cached": True, "live": False')
    gateway=gateway.replace('            _wait_for_room(model, messages)', '''            _sync_reserve(model, messages, json_mode, max_tokens, MAX_TRIES-attempt+1)
            _wait_for_room(model, messages)''')
    keep(8,gateway)
    keep(9)
    guard=lines(15,1,143)+lines(15,169,288)
    guard=guard.replace('    return {"version": 1, "events": [], "models": {}, "cache_hits": {}}','    raise InferenceQuotaPause("No reviewed ledger. No dispatch.")')
    guard=guard.replace('    delay = _quota_delay(state, kwargs', '''    if kwargs.get("model") not in (SMALL, LARGE):
        raise InferenceQuotaPause("Unexpected model")
    _review_room(state, kwargs["model"], 1, reserved)
    delay = _quota_delay(state, kwargs''')
    keep(15,guard+snippet("live"))
    copycells(10,11,12)
    keep(13,'''from datasets import Dataset
_source = Path(os.getenv("TS_DATASET_ARROW","bitext-train.arrow"))
if not _source.is_file():
    raise FileNotFoundError("Provide the public Bitext train Arrow file via TS_DATASET_ARROW. Setup is offline.")
if _sha(_source.read_bytes()) != "25cc13de375b3c04e1926bb42452f718c6ca941ca869497cdafba582ed682e2b":
    raise ValueError("Unrecognized dataset revision or encoding. Stop before split generation.")
raw = Dataset.from_file(str(_source))
'''+lines(13,3))
    keep(16,"### Budget\nPer model we limit attempts to 8/minute, 90/rolling day, 7,000 tokens/minute and 180,000 tokens/rolling day. One SDK request at a time. A real 429 stops the run. No automatic migration of private accounting. See the separate archive and session totals at the end.")
    keep(17)
    keep(18,lines(18,1,37)+wrap("def run_sample():",'''global BASELINE_RESULTS, BASELINE_REPORT
_must_live()
if tokens_for("p1")["calls"]:
    raise RuntimeError("Review prior SAMPLE calls before restarting")
'''+lines(18,38)))
    def stored(i):
        return "".join("".join(o.get("text",[])) for o in old[i]["outputs"])
    sample = [l for l in stored(18).splitlines() if re.match(r"^S\d\d  gold=",l)]
    assert len(sample)==20 and sum(l.endswith("✓") for l in sample)==16
    archive("archive-sample","Historical SAMPLE output · 12 cache hits, eight new calls in the original session",
            sample+stored(18).splitlines()[-5:],'print("\\n".join(json.loads(_payload)))')
    copycells(19,20,21,22,25,26,27,28,29)
    budget=S[30].replace('Path(CACHE_DIR) /','SESSION /').replace('    state = _quota_load()', '    _must_live()\n    state = _quota_load()')
    budget=budget.replace('    info = state["models"]','    _review_room(state, model, request_need, token_need)\n    info = state["models"]')
    budget=budget.replace('    smoke = {}','    _must_live()\n    smoke = {}')
    keep(30,budget)
    strict_classifier=lines(31,1,122).replace("    except Exception as error:", "    except EvidenceError:\n        raise\n    except Exception as error:")
    keep(31,strict_classifier+'''
if _sha(PROMPTS["v1-zero"].encode()) != SYSTEM_HASH:
    raise EvidenceError("Frozen prompt mismatch")
if MODE == "replay":
    if set(CACHE) != {_phase3_cache_key(r,"v1-zero") for r in DEV}:
        raise EvidenceError("DEV identity mismatch")
    print("Verified DEV receipts", len(CACHE))
def replay_receipt(ticket_id):
    if MODE != "replay":
        raise EvidenceError("Replay mode required")
    row = next(row for row in DEV if row["ticket_id"]==ticket_id)
    return llm(build_messages(row["text"],"v1-zero"), SMALL, call_id="replay")
''')
    import ast
    smoke=[]
    for line in stored(31).splitlines():
        if re.match(r'^v[123]-\S+ DEV-\d+ \{',line):
            version,tid,raw=line.split(' ',2)
            record=ast.literal_eval(raw)
            smoke.append([version,tid,*[record[k] for k in ("intent","confidence","valid","needs_human")]])
    assert len(smoke)==9
    archive("archive-smoke","Historical smoke · version, ID, intent, confidence, valid, human · summaries omitted",smoke,
            'for row in json.loads(_payload): print(*row)')
    keep(32)
    keep(33,lines(33,1,105)+wrap('def run_dev():','global DEV_RESULTS, WINNER\n_must_live()\n'+lines(33,108)))
    archive("archive-dev","Historical DEV checkpoint · report extract only",reports,'_phase3_print_results(json.loads(_payload))')
    keep(34,"### W1 · Historical DEV\n\n"+S[34].split("\n\n")[-1])
    copycells(35,36,37,38,39)
    a1=ROOT/"experiments/phase13/architectures/A1"
    add("a1-review","**Provisional A1 contract review only.** The two frozen source cells below have no attached live demonstrations, AGENT_REPORT or API_TESTS. Historical A0 and B0 performance does not establish A1 performance.",True)
    keep(40,(a1/"controller.py").read_text("utf8"))
    copycells(41,42)
    keep(43,(a1/"verifier.py").read_text("utf8"))
    keep(44)
    demo=S[45].replace('    try:', '    _must_live()\n    _phase7_require_guard()\n    try:',1)
    keep(45,demo.replace('            print({"ticket_id"', '''            if _QUOTA_TRIPPED or result.decided_by == "fallback: InferenceQuotaPause":
                raise InferenceQuotaPause("Stop before reporting a blocked scenario.")
            print({"ticket_id"'''))
    add("a1-contract-probes",snippet("probes"))
    copycells(51,52)
    async_task=S[53].replace('    reset_flaky()', '    _must_live()\n    reset_flaky()')
    async_task=async_task.replace('        needed = 1 + context["remaining_retries"]','        needed = 1 + context["remaining_retries"]\n        _review_room(state, model, needed, reserved*needed)')
    keep(53,async_task)
    logs=[json.loads(l) for l in stored(54).splitlines() if l.startswith('{"request_id"')]
    assert len(logs)==2 and all(l["attempts"]==3 for l in logs)
    archive("archive-retries","Historical Task 9 · injected faults then cached completions · log extract",logs,
            'for line in json.loads(_payload): print(json.dumps(line))')
    keep(56)
    benchmark=lines(57,2,27)+lines(57,35,51)
    benchmark=benchmark.split('    identity =')[0]
    keep(57,benchmark+snippet("benchmark"))
    add("concurrency-check",snippet("concurrent"))
    historical_logs=[json.loads(l) for l in S[59].splitlines() if l.startswith('{"request_id"')]
    assert len(historical_logs)==3
    archive("archive-logs","Historical Task 10 · first three logs from the staged run",historical_logs,
            'for line in json.loads(_payload): print(json.dumps(line))')
    academic=base["academic"]
    archive("archive-test","Historical held-out TEST · separate resumed sessions · zero new calls",academic["official_test"],'_print_benchmark(json.loads(_payload))')
    keep(60,"### W2 · Historical TEST\n\n"+S[60].split("** ")[-1].split(" For the action-taking")[0]+" For action-taking we retained LARGE as prescribed because multi-step orchestration needs grounded evidence and careful argument checks. A1 has no measured live accuracy.")
    copycells(61,62,63,64,65)
    add("api-offline",'''print("Offline subset only. The required live happy path is excluded.")
offline_api = run_offline_task12_tests()
assert offline_api == (4,4)''')
    keep(67)
    archive("archive-api","Historical B0 API · redacted scenario summaries only, no reconstructed response bodies",
            stored(70).splitlines()[:8],'print("\\n".join(json.loads(_payload)))')
    add("budget-scope","## Historical costs and attribution\nThe following extracts come from the original audit, revised retest, API checkpoint and persistent ledger. They are not predictions by this notebook. No archive row enters the course summary.",True)
    usage=[]
    for name,group in [("Through API",events[:379]),("Supplement",events[379:])]:
        for model in sorted({e["model"] for e in group}):
            rows=[e for e in group if e["model"]==model]
            ok=[e for e in rows if e["status"] in ("legacy_success","success")]
            usage.append([name,model,len(rows),len(ok),sum(e["prompt_tokens"] for e in ok),sum(e["completion_tokens"] for e in ok)])
            if name=="Through API":
                oldrow=academic["usage"]["through API validation"][model]
                assert usage[-1][2:]==[oldrow[k] for k in ("attempts","successes","input","output")]
    history={"usage":usage,"statuses":dict(Counter(e["status"] for e in events)), "A0":academic["original"],"B0":academic["remediation_same_set"],"B0_API":academic["api"]}
    archive("archive-ledger","Archived account activity · cost estimate, no invoice",history,snippet("history"))
    add("session-only","### Current session only\nMissing variables mean the relevant assessments have not been run in this session. No historical grading variable is injected.",True)
    keep(71)
    keep(72,(W/"closing.md").read_text(encoding="utf8"))
    nb.validate(N)
    nb.write(N,str(D/"TicketSense_Phase14A.ipynb"))
