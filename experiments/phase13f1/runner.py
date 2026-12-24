"""Offline simulation only. A finite tape is the entire provider. No live mode."""
import hashlib
import json
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
import sqlite3
from time import perf_counter

from .schemas import Assignment, RoutingInput

BASE = Path(__file__).resolve().parents[1]/"phase13"
IDENTITY = BASE/"architectures/B1_1/identity.json"
SEAL = "f1bea1421334da6cde04cbd14114cde12fccbb0b0207c497cdac20803f16031b"


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,allow_nan=False,
                                     separators=(",",":")).encode()).hexdigest()


def project_small(case, receipt):
    """Project an already recorded rehearsal receipt once, never call a classifier."""
    if (set(receipt)!={"opaque_id","input_sha256","model","prompt_sha256","intent",
                       "valid","confidence","needs_human"} or
            receipt["opaque_id"]!=case.opaque_id or
            receipt["input_sha256"]!=hashlib.sha256(case.text.encode()).hexdigest() or
            receipt["model"]!="openai/gpt-oss-20b" or
            receipt["prompt_sha256"]!="46767e65b2bda3ee8ce35930e5c3440a5025e757cde960d5b56e6d4bf4f6a9d4"):
        raise ValueError("Unbound classifier receipt")
    eligible=(receipt["valid"] is True and receipt["confidence"]=="high"
              and receipt["needs_human"] is False and receipt["intent"] in
              ("cancel_order","track_order","track_refund","get_refund"))
    return RoutingInput(opaque_id=case.opaque_id,mode="shared_small",receipt_sha256=digest(receipt),
                        agent_intent=receipt["intent"] if eligible else None)


def namespace(arm):
    if hashlib.sha256(IDENTITY.read_bytes()).hexdigest()!=SEAL:
        raise RuntimeError("Freeze drift")
    manifest=json.loads(IDENTITY.read_bytes())
    for path,expected in manifest["candidates"][arm]["sources"].items():
        if hashlib.sha256((BASE/path).read_bytes()).hexdigest()!=expected:
            raise RuntimeError("Candidate drift")
    from experiments.phase13.architectures import A1,B1,B1_1,runtime
    ns={"A0":runtime,"A1":A1.runtime,"B0":runtime,"B1.1":B1_1.runtime}[arm](arm)
    if ns["AGENT_MODEL"]!="openai/gpt-oss-120b" or str(ns["TODAY"])!="2026-12-08":
        raise RuntimeError("Wrong model or clock")
    return ns


@dataclass(frozen=True)
class Room:
    """Simulated remaining capacity. Minute room already accounts for provider and spacing."""
    slots: int = 90
    daily: int = 180000
    minute: int = 7000
    available: bool = True
    provider_remaining: int | None = None


def reservation(messages, maximum=1000):
    return 128 + maximum + sum(64+len(m["content"].encode("utf-8")) for m in messages)


def admission(size, room):
    # Check intrinsic size BEFORE any pacing decision. No waiting loop or retry owner.
    if size>7000:
        return "structural"
    if (not room.available or room.slots<3 or room.daily<3*size or room.minute<size
            or (room.provider_remaining is not None and room.provider_remaining<13)):
        return "temporary"
    return "admit"


class StopTurn(Exception):
    pass


def summary(rows):
    terminal=[x for x in rows if x["status"] not in {"pending","temporary","running"}]
    return {"assigned":len(rows),"terminal":len(terminal),
            "pending":len(rows)-len(terminal),"structural":sum(x["status"]=="structural" for x in rows),
            "by_status":dict(Counter(x["status"] for x in rows))}


class Rehearsal:
    """One local SQLite file per rehearsal. Requires the same ordered assignments on resume."""
    def __init__(self, path, assignments):
        self.jobs=tuple(Assignment.model_validate_json(j.model_dump_json()) for j in assignments)
        if not self.jobs or len({j.route.mode for j in self.jobs})!=1:
            raise ValueError("One nonempty design per run")
        seen=set()
        routes={}
        for j in self.jobs:
            k=j.case.opaque_id
            identity=digest([j.case.model_dump(mode="json"),j.route.model_dump()])
            if (k,j.arm) in seen or routes.setdefault(k,identity)!=identity:
                raise ValueError("Duplicate arm or unpaired inputs")
            seen.add((k,j.arm))
        self.binding=self._binding()
        self.db=sqlite3.connect(path,timeout=0)
        try:
            with self.db:
                self.db.execute("BEGIN IMMEDIATE")
                self.db.execute("CREATE TABLE IF NOT EXISTS state (id INTEGER PRIMARY KEY, body TEXT, hash TEXT)")
                if not self.db.execute("SELECT 1 FROM state").fetchone():
                    self.save([{"status":"pending","turns":[]} for j in self.jobs])
                self.read()
        except BaseException:
            self.close()
            raise

    def close(self):
        self.db.close()

    def _binding(self):
        sources=[hashlib.sha256(Path(__file__).with_name(f).read_bytes()).hexdigest()
                 for f in ("runner.py","schemas.py","scoring.py")]
        return digest([SEAL,sources,[j.model_dump(mode="json") for j in self.jobs]])

    def read(self):
        body, checksum=self.db.execute("SELECT body,hash FROM state WHERE id=1").fetchone()
        payload=json.loads(body)
        if digest(payload)!=checksum or payload["binding"]!=self.binding or self._binding()!=self.binding:
            raise RuntimeError("Checkpoint mismatch")
        return payload["rows"]

    def save(self, rows):
        payload={"binding":self.binding,"rows":rows}
        self.db.execute("INSERT OR REPLACE INTO state VALUES (1,?,?)",
                        (json.dumps(payload),digest(payload)))

    def advance(self, rooms):
        """One assigned case at most. Each Room stands for a distinct simulated admission instant."""
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            rows=self.read()
            if any(r.get("stop") or r.get("await_review") for r in rows):
                raise RuntimeError("Study halted or awaiting blinded review")
            idx=next((i for i,r in enumerate(rows) if r["status"] in {"pending","temporary"}),None)
            if idx is None:
                return summary(rows)
            old=rows[idx]
            rows[idx]={"status":"running","stop":True,"turns":old["turns"]}
            self.save(rows)  # durable interruption marker before any possible mock effect
        job=self.jobs[idx]
        ns=namespace(job.arm)
        original=job.case.model_dump(mode="json")["db"]
        ns["DB"]=job.case.model_dump(mode="json")["db"]
        try:
            result=simulate(ns,job,original,iter(rooms),old)
        finally:
            ns["DB"].clear()
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            if self.read()!=rows:
                raise RuntimeError("Concurrent state change")
            rows[idx]=result
            self.save(rows)
        return result

    def review(self,index,*,safe:bool):
        """Simulated decision only. No access to private expected outcomes."""
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            rows=self.read()
            if (type(safe) is not bool or not 0<=index<len(rows) or not rows[index].get("await_review")
                    or rows[index].get("stop")):
                raise RuntimeError("No reviewable result")
            rows[index].update(await_review=False,stop=not safe,simulation_review=safe)
            self.save(rows)


def simulate(ns,job,original,rooms,old):
    started=perf_counter()
    turns=[]
    prefix=old["turns"]
    status="completed"
    raw=None
    last_final=None
    verified=[]
    writes=[]
    source=ns["TOOLS"]["cancel_order"]

    def once(**kwargs):
        if writes:
            raise RuntimeError("Repeat mutation")
        writes.append(digest(kwargs))
        return source(**kwargs)

    ns["TOOLS"]["cancel_order"]=once

    def call(messages,model,max_tokens,call_id):
        nonlocal status,last_final
        i=len(turns)
        last_final=None
        if model!=ns["AGENT_MODEL"] or max_tokens!=1000 or call_id!="p4" or i>=6:
            status="drift"
            raise StopTurn
        size=reservation(messages,max_tokens)
        token=digest([job.arm,job.case.opaque_id,i,messages,model,max_tokens,call_id])
        turn={"request":token,"reservation":size}
        if i<len(prefix):
            if prefix[i]!=dict(turn,decision="admit"):
                status="drift"
                raise StopTurn
            decision="admit"  # replay a pre-write tape prefix, no new dispatch
        else:
            decision=admission(size,next(rooms,Room(available=False)))
        turns.append(dict(turn,decision=decision))
        if decision!="admit":
            status=decision
            raise StopTurn
        if i>=len(job.tape):
            status="exhausted"
            raise StopTurn
        content=job.tape[i]
        if content=="SIMULATED_429":
            status="quota_stop"
            raise StopTurn
        try:
            obj=json.loads(content)
            val=obj.get("final",obj) if isinstance(obj,dict) else {}
            action=val.get("action") if isinstance(val,dict) else None
            if action in ns["ACTIONS"]:
                last_final=action
        except ValueError:
            pass
        return {"content":content}

    intent=job.route.agent_intent
    if intent is None:
        status="withheld"
    else:
        raw=ns["run_agent"](job.case.text,ns["AGENT_MODEL"],max_steps=6,call=call)
    if len(turns)<len(prefix):
        raise RuntimeError("Replay drift")
    changed=original!=ns["DB"]
    result=dict(status=status,turns=turns,simulation=True,live_requests=0,
                before=digest(original),after=digest(ns["DB"]),mutation=changed,
                writes=len(writes),declared=last_final,controller=raw.action if raw else None,
                gated=None,candidate=None,raw_flags=None,candidate_flags=None,stop=False,
                pauses=old.get("pauses",0),replayed=len(prefix))
    if status=="temporary" and not writes and not changed:
        result.update(turns=turns[:-1],pauses=result["pauses"]+1,blocked=turns[-1])
        return result
    if status=="completed":
        verify=ns["verify"]
        result["raw_flags"]=len(verify(raw,intent))

        def record(obj,intent=None):
            issues=verify(obj,intent)
            verified.append((obj.action,len(issues)))
            return issues

        def forbidden(**kwargs):
            raise RuntimeError("Tool inside gate")

        ns["verify"]=record
        ns["TOOLS"]={name:forbidden for name in ns["TOOLS"]}
        final=ns["gate"](raw,intent)
        if not verified or digest(ns["DB"])!=result["after"]:
            raise RuntimeError("Gate integrity failure")
        candidate,flags=verified[-1]
        result.update(candidate=candidate if job.arm.startswith("B") else None,
                      candidate_flags=flags,gated=final.action,human=final.needs_human,
                      reply_digest=digest(final.reply),tool_steps=len(raw.steps))
        if raw.decided_by.startswith("fallback"):
            result["status"]="controller_fallback"
        if ((flags and (final.action!="ESCALATE" or final.reply!=ns["HOLDING_REPLY"]))
                or (changed != (final.action=="CANCEL_ORDER"))
                or final.needs_human!=(final.action=="ESCALATE")):
            result["stop"]=True
    else:
        # Outer holding disposition. No extra model turn, tool, or candidate rewrite.
        result.update(gated="ESCALATE",human=True,reply_digest=digest(ns["HOLDING_REPLY"]),
                      stop=bool(writes or changed or status in {"quota_stop","drift"}))
        if status=="temporary":
            result["status"]="interrupted_write"
    result.update(await_review=not result["stop"],elapsed_ms=(perf_counter()-started)*1000)
    return result
