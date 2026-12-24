"""Separate read-only leakage check. Emits aggregate counts only. No model or grading."""
import contextlib
import io
import os
from pathlib import Path
import re
import sys
from difflib import SequenceMatcher

from ..harness import cases, denied
from ..architectures import ROOT
from unittest.mock import patch


def mask(text):
    s = re.sub(r"\bkrt-\d+\b", " orderid ", text.casefold())
    return " ".join(re.findall(r"[a-z]+",s))


def screen():
    sys.path.insert(0,str(ROOT/"scripts"))
    source = next((Path.home()/".cache/huggingface/datasets/bitext___bitext-customer-support-llm-chatbot-training-dataset").rglob("*train.arrow"))
    cache = Path.home()/"AppData/Local/Temp/ticketsense_cache"
    os.environ.update(TS_CACHE_DIR=str(cache),HF_HUB_OFFLINE="1",HF_DATASETS_OFFLINE="1")
    with patch("socket.socket.connect",denied), patch("socket.getaddrinfo",denied), contextlib.redirect_stdout(io.StringIO()):
        from run_phase11d_dev import load_notebook
        # Existing hash-pinned offline loader prepares the deterministic partitions only.
        ns = load_notebook(source,cache,live=False)
        protected = [mask(r["text"]) for k in ("TEST","AGENT_SET","DEV","POOL","SAMPLE") for r in ns[k]]
        dev = [mask(r["request"]) for r in cases()]
        assert len(set(dev)) == len(dev) == 40
        assert not {oid for c in cases() for oid in [*c["db"],c["target"]]} & set(ns["ORDERS"])
        exact = sum(q in protected for q in dev)
        near = sum(any(SequenceMatcher(None,q,p,autojunk=False).ratio()>=.8 or
                       len(set(q.split())&set(p.split()))/len(set(q.split())|set(p.split()))>=.7
                       for p in protected) for q in dev)
    print(dict(protected=len(protected),dev=len(dev),masked_exact=exact,lexical_flags=near))
    if exact or near:
        raise ValueError("Independent review required")


if __name__=="__main__":
    screen()
