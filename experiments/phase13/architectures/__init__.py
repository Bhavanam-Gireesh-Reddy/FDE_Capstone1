"""Load only pinned historical definitions. No provider, official cases or grader."""
import ast
import copy
from datetime import date, timedelta
import hashlib
import json
from pathlib import Path
import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError
from openai import BadRequestError

BASE = Path(__file__).resolve().parents[1]
ROOT = BASE.parents[1]
MODEL = "openai/gpt-oss-120b"
ARMS = {"A0": "historical", "A1": "pending academic", "B0": "historical", "B1": "pending supplementary"}


def checked(data, digest):
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Source hash mismatch")
    return data


def blocked(*args, **kwargs):
    raise AssertionError("Offline only")


def runtime(arm):
    if ARMS[arm] != "historical":
        raise NotImplementedError(ARMS[arm])
    manifest = json.loads(checked((ROOT / "docs/phase13a/evidence.json").read_bytes(),
        "08e1bafcc228cb2f83e23110330de8406a408d96c0c6c501616dfd8f2ab18a01"))
    ref = manifest["revisions"][arm]
    book = json.loads(checked((ROOT / "TicketSense_Final.ipynb").read_bytes(),
                              manifest["revisions"]["B0"]["snapshot"]))
    shared = {c["id"]: "".join(c["source"]) for c in book["cells"] if c["id"] in ("sta-010","sta-029")}
    ns = dict(__name__=__name__, LARGE=MODEL, llm=blocked, copy=copy, date=date, timedelta=timedelta,
              json=json, re=re, Literal=Literal, BaseModel=BaseModel, ConfigDict=ConfigDict,
              Field=Field, ValidationError=ValidationError, BadRequestError=BadRequestError)
    allowed = {"TODAY","ACTIONS","HOLDING_REPLY","ASK_ID_REPLY","POLICY","AMOUNT_RE","days_since",
               "get_order","track_shipment","get_refund_status","get_policy","cancel_order",
               "handoff_to_human","TOOLS"}
    for cid in ("sta-010","sta-029","sta-031","sta-034"):
        data = shared[cid].encode() if cid in shared else (BASE/"architectures"/arm/(cid+".txt")).read_bytes()
        tree = ast.parse(checked(data, ref["cells"][cid]).decode())
        if cid in shared:
            tree.body = [node for node in tree.body if getattr(node,"name",None) in allowed or
                         any(getattr(t,"id",None) in allowed for t in getattr(node,"targets",[]))]
        exec(compile(tree, cid, "exec"), ns)
    for key, value in ref["instructions"].items():
        checked(ns[key.upper()].encode(), value)
    return ns
