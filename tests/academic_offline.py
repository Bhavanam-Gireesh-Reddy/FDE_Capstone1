"""Pinned notebook regressions using only SAMPLE cache hits and synthetic calls."""
import contextlib
import io
import os
from pathlib import Path
import sys

if not __debug__:
    raise RuntimeError("Enable assertions")
sys.path.insert(0, "scripts")
from run_phase11d_dev import load_notebook, read_json
from run_phase11d_grouped_remediation import test_grouping

d = Path.home() / "AppData/Local/Temp/ticketsense_cache"
os.environ.update(TS_CACHE_DIR=str(d), HF_DATASETS_OFFLINE="1", HF_HUB_OFFLINE="1")
source = next((Path.home()/".cache/huggingface/datasets/bitext___bitext-customer-support-llm-chatbot-training-dataset").rglob("*train.arrow"))
ns = load_notebook(source, d, live=False)
cells = {c["id"]: "".join(c["source"]) for c in read_json(Path("TicketSense_Final.ipynb"))["cells"]}


def cached(messages, model, call_id=None):
    assert call_id in ("p1", "phase2:cache-validation")
    key = ns["_cache_key"](model, messages, True, ns["MAX_TOKENS"])
    assert key in ns["CACHE"]
    return ns["_from_cache"](model, key, call_id)


ns["llm"] = cached
for name in ["sta-015", "sta-018", "phase2-dataset-validation", "phase2-validation", "phase2-cache-audit",
             "sta-021", "phase3-schema-tests", "sta-023", "sta-025"]:
    code = cells[name]
    if name in ("sta-023", "sta-025"):
        assert "# Live execution starts" in code
        code = code.split("# Live execution starts")[0]
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(code, name, "exec"), ns)
    print(name, "passed")
assert ns["BASELINE_REPORT"]["correct"] == 16
assert not any(u["live"] and not u["cached"] for u in ns["USAGE"])
print(ns["PHASE3_OFFLINE_TESTS"], test_grouping())
