"""Read sealed evidence and render only reporting cells. Never start a model client."""
import ast
import contextlib
import hashlib
import io
import json
from pathlib import Path
import re
from pprint import pformat
from importlib.metadata import version
import time
from zipfile import ZipFile, ZIP_DEFLATED

import nbformat as nb

if not __debug__:
    raise RuntimeError("Enable assertions")
root = Path(__file__).resolve().parents[1]
docs = root / "docs"
out = root / "submission"
out.mkdir(exist_ok=True)
raw_seal = (docs / "phase12_evidence.json").read_bytes()
assert hashlib.sha256(raw_seal).hexdigest() == "7ad18afdc2161ac957b0be6213b74d42b6250b92eaa3a9cc80a3e7f5f1d65565"
seal = json.loads(raw_seal)
for line in (root / "requirements.txt").read_text().splitlines():
    if "==" in line:
        package, pin = line.split("==")
        assert version(package) == pin, package


def read(path):
    data = path.read_bytes()
    assert hashlib.sha256(data).hexdigest() == {**seal["protected"], **seal["files"]}[path.name]
    return data.decode("utf8")


book = nb.reads(read(root / "TicketSense_Final.ipynb"), as_version=4)
cells = {c.id: c for c in book.cells}
api = json.loads(read(docs / "phase11_api_checkpoint.json"))
paired = json.loads(read(docs / "phase11d_paired_checkpoint.json"))
events = json.loads(read(Path.home() / "AppData/Local/Temp/ticketsense_cache/inference_usage.json"))["events"]
assert len(paired["predictions"]) == 86 and len(events) == 525
assert api["API_TESTS"] == [5, 5] and api["winner"] == "v1-zero"
assert api["scenarios"]["test_happy_path"]["source"] == "fresh_live"
rows = []
for name, entry in api["scenarios"].items():
    assert entry["status"] == "passed"
    details = entry["details"]
    rows.append((name, entry["source"], entry["status"], *[details.get(k, "-") for k in
                ("request_id", "intent", "action", "needs_human")]))
assert len(rows) == 7
ctx = dict(SMALL=api["chosen_model"], LARGE=api["agent_model"], WINNER=api["winner"],
           USAGE=[], START_TIME=time.time(), time=time)
with contextlib.redirect_stdout(io.StringIO()):
    for name in ("sta-008", "phase9bc-agent-evidence", "phase9e-agent-evidence", "phase10-test-evidence"):
        exec(cells[name].source, ctx)
assert ctx["AGENT_REPORT"]["action_accuracy"] == 11/32 and ctx["AGENT_REPORT_PHASE9E"]["action_accuracy"] == 26/32
assert ctx["CHOSEN_MODEL"] == ctx["SMALL"]
assert all(ctx["TEST_RESULTS"][m]["accuracy"] == 50/60 for m in ctx["PRICES"])
benchmark = json.loads(read(docs / "phase10b_large_checkpoint.json"))
assert benchmark["TEST_RESULTS"] == ctx["TEST_RESULTS"] and benchmark["CHOSEN_MODEL"] == ctx["CHOSEN_MODEL"]
assert len(benchmark["logs"]) == 3
assert all(set(json.loads(line)) == {"request_id","ticket_id","model","prompt_version","intent",
           "needs_human","latency_ms","tokens","attempts","decided_by"} for line in benchmark["logs"])
svm = json.loads(read(docs / "phase11d_grouped_independent_checkpoint.json"))
assert svm["metrics"]["correct"] == len(svm["predictions"]) == 120
for name, title, anchor, gated in [
    ("phase9b_9c_completion.md","First official live audit","phase9bc-agent-evidence",11),
    ("phase9e_live_validation.md","Revised live audit on previously seen scenarios","phase9e-agent-evidence",26)]:
    raw = read(docs / name).replace("\r\n", "\n")
    table = raw[raw.index("| Ticket | Intent | Gold |"):].split("\n\n")[0]
    lines = table.splitlines()
    col = [v.strip() for v in lines[0].split("|")].index("Gated")
    assert len(lines) == 34 and sum(l.split("|")[3].strip()==l.split("|")[col].strip() for l in lines[2:]) == gated
    demos = raw.split("## Live demonstrations")[1].split("\n## ")[0]
    assert all(f"### {k}" in demos for k in ("A01","A10","A16"))
    book.cells.insert(book.cells.index(cells[anchor])+1, nb.v4.new_markdown_cell(
        "### " + title + "\n\nArchived demonstration evidence and per-ticket audit.\n" + demos +
        "\n\n" + table, id=anchor+"-audit"))
comparison = ["### Recorded TEST comparison", "", "| Model | Correct | Invalid | Human | p50 / p95 ms | Input / output | USD / 1k |",
              "|---|---|---|---|---|---|---|"]
for model, m in ctx["TEST_RESULTS"].items():
    comparison.append(f"| {model} | 50/60 | {m['invalid_rate']:.2%} | {m['needs_human_rate']:.2%} | "
                      f"{m['median_latency_ms']:.1f} / {m['p95_latency_ms']:.1f} | "
                      f"{m['prompt_tokens']} / {m['completion_tokens']} | {m['cost_per_1k']:.6f} |")
sm, lg = [ctx["TEST_RESULTS"][ctx[n]]["per_category"] for n in ("SMALL","LARGE")]
comparison += ["", "| Category | SMALL | LARGE |", "|---|---|---|"]
comparison += [f"| {k} | {sm[k]:.2%} | {lg[k]:.2%} |" for k in sm]
comparison += ["","Three recorded Task 10 log lines", "", "```json", *benchmark["logs"], "```"]
book.cells.insert(book.cells.index(cells["sta-040"]), nb.v4.new_markdown_cell(
    "\n".join(comparison), id="phase12-comparison"))


def budget(records):
    summary = {}
    for model, prices in ctx["PRICES"].items():
        attempts = [e for e in records if e["model"] == model]
        ok = [e for e in attempts if e["status"] in ("success", "legacy_success")]
        x, y = [sum(e[k] for e in ok) for k in ("prompt_tokens", "completion_tokens")]
        summary[model] = dict(attempts=len(attempts), successes=len(ok), unknown=len(attempts)-len(ok),
                              input=x, output=y, tokens=x+y,
                              estimated_usd=round(ctx["estimate_cost"](x,y,prices["input"],prices["output"]),8))
    return summary


totals = {"through API validation": budget(events[:379]), "supplementary": budget(events[379:]),
          "cumulative": budget(events)}
assert events[379:439] and len(events[439:]) == 86
metrics = dict(official_test=ctx["TEST_RESULTS"], chosen=ctx["CHOSEN_MODEL"], winner=ctx["WINNER"],
               original=ctx["AGENT_REPORT"], remediation_same_set=ctx["AGENT_REPORT_PHASE9E"],
               api=api["API_TESTS"], svm_same_corpus="120/120", paired_progress="86/120", usage=totals)
report = nb.v4.new_code_cell("""# Recorded Phase 11 API evidence. This cell makes no requests.
# Columns: scenario, source, outcome, request ID, intent, action, human review
RECORDED_API = """ + pformat(rows, width=110) + """
for record in RECORDED_API:
    print(*record)
if 'API_TESTS' not in globals():
    API_TESTS = tuple(""" + repr(api["API_TESTS"]) + """)
print("API_TESTS", API_TESTS)
print("Historical ledger • known usage only, USD at Part 0 prices. Unknown attempts excluded from token costs.")
HISTORICAL_USAGE = """ + pformat(totals, width=110) + """
for scope, models in HISTORICAL_USAGE.items():
    print(scope)
    for model, usage in models.items():
        print(model, usage)
print("Recorded supplementary results • same-corpus SVM 120/120. Paired SMALL progress 86/120, incomplete.")
print("Revised agent on previously audited scenarios", AGENT_REPORT_PHASE9E)
print("Official classifier", WINNER, CHOSEN_MODEL)""", id="phase12-recorded-api")
index = book.cells.index(cells["sta-048"])
book.cells[index:index] = [nb.v4.new_markdown_cell(
    "### Recorded results across sessions\nThe saved summary below was executed offline from the measured reports and the recorded DEV winner. "
    "Its session counter covers summary generation only. The original gated audit remains the grading input. "
    "The later live audit reused the same scenarios after remediation. No fresh end-to-end run is claimed.",
    id="phase12-scope"), report]
for cell in (report, cells["sta-048"]):
    with contextlib.redirect_stdout(io.StringIO()) as stream:
        exec(cell.source, ctx)
    cell.outputs = [nb.v4.new_output("stream", name="stdout", text=stream.getvalue())]
assert stream.getvalue().count("❌") == 2 and "5/5" in stream.getvalue()
small, large = [totals["cumulative"][ctx[m]]["tokens"] for m in ("SMALL","LARGE")]
cells["sta-049"].source = f"""**Closing note**  
Both LLMs scored 50/60 (83.33%). I would test clearer delivery and refund boundaries on new development data before another blind evaluation.  
The original agent scored 11/32 (34.375%). Receipt-based reconciliation reached 26/32 (81.25%) on the same scenarios. I would validate it on unseen orders before rollout.  
The API passed 5/5. This offline summary used zero live tokens per model. Across sessions the ledger records {small:,} SMALL and {large:,} LARGE known tokens including supplementary work.  
The local SVM scored 120/120 on an independent same-corpus sample. The paired LLM run is incomplete at 86/120. Neither changes the official thresholds."""
for c in book.cells:
    if c.cell_type == "code":
        if not c.source.lstrip().startswith(("%","!")):
            ast.parse(c.source)
        assert all(o.output_type != "error" for o in c.outputs)
        for o in c.outputs:
            if o.output_type == "stream":
                o.text = re.sub(r"(?i)[a-z]:[\\/]+users[\\/]+[^\\/\s]+", "~", o.text)
nb.validate(book)
target = out / "TicketSense_Final.ipynb"
nb.write(book, target)
saved = nb.read(target, as_version=4)
nb.validate(saved)
sources = {c.id: c.source for c in saved.cells}
assert all(f"sta-{n:03}" in sources for n in range(50))
for cell in nb.read(root / "TicketSense_Final.ipynb", as_version=4).cells:
    if cell.id != "sta-049":
        assert sources[cell.id] == cell.source
(docs / "phase12_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf8")
bundle = out / "TicketSense_submission.zip"
files = [target, root / "requirements.txt", docs / "phase12_metrics.json", out / "README.md"]
for p in files:
    assert not re.search(rb"gsk_[A-Za-z0-9_-]{15,}|sk-[A-Za-z0-9_-]{25,}|(?i:[a-z]:[\\/]+users[\\/]+)", p.read_bytes()), p.name
with ZipFile(bundle, "w", ZIP_DEFLATED) as z:
    for p in files:
        z.writestr(p.name, p.read_bytes())
with ZipFile(bundle) as z:
    assert z.testzip() is None and len(z.namelist()) == len(files)
print(stream.getvalue(), totals)

