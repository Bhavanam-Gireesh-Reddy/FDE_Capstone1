"""Offline adapters. Only trusted, pinned source definitions enter the runtime."""
import ast
from collections import deque
import hashlib
import inspect
import json
from pathlib import Path
import sys
import time
from typing import Literal

import numpy as np
from pydantic import BaseModel, ConfigDict, Field, ValidationError

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs"
MANIFEST = "2169d28dd776d8a7633036ecc2c56dc76b66b6ceacd29445170ad53e4086489d"
NOTEBOOK = "110320390e65ce93529a916c8b9b318769173e1342c0884cb23a399b676c194e"
REPLAY = "236da31536eb69a27aadf18c1731dfe1dc9b4dee601551e19a6805b957b9e7f7"
RECEIPT = "b7ee969cd714c5ff97feb364edb2d01602c3225da2fea311d2780aa17198f2e8"
Engine = Literal["llm", "svm", "hybrid"]


def verify(data, expected):
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError("Artifact integrity failure")
    return data


def definitions():
    notebook = json.loads(verify((ROOT / "TicketSense_Final.ipynb").read_bytes(), NOTEBOOK))
    allow = {"sta-007": {"_cache_key"}, "sta-012": {"IN_SCOPE", "LABELS", "AGENT_INTENTS"},
             "sta-015": {"LABEL_GUIDE"}, "sta-021": {"TicketLabel", "parse_label"},
             "sta-023": {"_structured_base", "build_messages", "classify"}}
    ns = dict(json=json, hashlib=hashlib, time=time, BaseModel=BaseModel, ConfigDict=ConfigDict,
              Literal=Literal, Field=Field, ValidationError=ValidationError, llm=None,
              PHASE3_CALL_TRACE=deque(maxlen=32))
    for cell in notebook["cells"]:
        if cell["id"] not in allow:
            continue
        for node in ast.parse("".join(cell["source"])).body:
            name = getattr(node.targets[0], "id", None) if isinstance(node, ast.Assign) else getattr(node, "name", None)
            if name in allow[cell["id"]]:
                exec(compile(ast.Module([node], []), "pinned-definitions", "exec"), ns)
    ns["PROMPTS"] = {"v1-zero": ns["_structured_base"]}
    return ns


class Decision(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    intent: str
    confidence: Literal["high", "low"]
    needs_human: bool
    valid: bool
    eligible: bool
    source: Literal["offline SVM", "cached SMALL", "cached SMALL + offline SVM", "unavailable", "fixture"]


def replay(messages, model, *, call_id):
    path = Path.home() / "AppData/Local/Temp/ticketsense_cache/llm_cache.json"
    record = json.loads(path.read_bytes())[REPLAY]
    verify(json.dumps(record, sort_keys=True).encode(), RECEIPT)
    return dict(record, cached=True)


class Classifiers:
    def __init__(self, caller=replay):
        self.caller = caller
        self.ns = definitions()
        m = json.loads(verify((DOCS / "phase11d_grouped_svm_manifest.json").read_bytes(), MANIFEST))
        for name, sha in m["code_sha256"].items():
            verify((ROOT / "scripts" / name).read_bytes(), sha)
        sys.path.insert(0, str(ROOT / "scripts"))
        try:
            from run_phase11d_hybrid_offline import Tfidf
            from run_phase11d_independent import frozen_agreement, predict
        finally:
            sys.path.pop(0)
        verify(inspect.getsource(frozen_agreement).encode(), m["hybrid"]["rule_sha256"])
        verify(self.ns["_structured_base"].encode(), m["hybrid"]["llm_prompt_sha256"])
        self.model = m["hybrid"]["llm_model"]
        self.agree, self.predict = frozen_agreement, predict
        self.tf = Tfidf.__new__(Tfidf)
        with (DOCS / "phase11d_grouped_svm.npz").open("rb") as f:
            verify(f.read(), m["model_sha256"])
            f.seek(0)
            with np.load(f, allow_pickle=False) as data:
                self.tf.indices = {term: i for i, term in enumerate(data["terms"].tolist())}
                self.tf.idf = data["idf"]
                self.w, self.b, self.labels = data["weights"], data["intercept"], data["labels"].tolist()
        if self.labels != self.ns["LABELS"] or self.labels != m["labels"]:
            raise ValueError("Label mismatch")
        for array in (self.tf.idf, self.w, self.b):
            array.flags.writeable = False

    def classify(self, engine: Engine, text: str) -> Decision:
        if engine not in ("llm", "svm", "hybrid") or not isinstance(text, str) or not text.strip() or len(text)>2000:
            raise ValueError("Invalid input")
        if engine in ("svm", "hybrid"):
            local = self.predict(text, self.tf, self.w, self.b, self.labels)
            result, source = local, "offline SVM"
        if engine in ("llm", "hybrid"):
            if self.caller is replay:
                key = self.ns["_cache_key"](self.model, self.ns["build_messages"](text, "v1-zero"), True, 800)
                if key != REPLAY:
                    raise LookupError("No approved replay")
            result = self.ns["classify"](text, "v1-zero", self.model, call=self.caller)
            source = "cached SMALL"
            if engine == "hybrid":
                result, source = self.agree(result, local), "cached SMALL + offline SVM"
            if self.caller is not replay:
                source = "fixture"
            if not result["valid"]:
                source = "unavailable"
        intent = result["intent"]
        if intent not in self.labels:
            raise ValueError("Invalid label")
        human = result["needs_human"] or not result["valid"] or result["confidence"] != "high" or intent == "OTHER"
        return Decision(intent=intent, confidence=result["confidence"], needs_human=human, valid=result["valid"],
                        eligible=not human and intent in self.ns["AGENT_INTENTS"], source=source)

