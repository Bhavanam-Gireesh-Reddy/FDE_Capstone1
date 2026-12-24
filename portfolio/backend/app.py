"""Single-process loopback demo. No provider, transaction or delivery client."""
import json
import logging
import re
from threading import Lock
from typing import Literal
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, field_validator
from starlette.middleware.trustedhost import TrustedHostMiddleware

from .engines import Classifiers, Decision, Engine, DOCS

origins = ["http://127.0.0.1:3000", "http://localhost:3000"]
logger = logging.getLogger("ticketsense.audit")
logger.setLevel(logging.INFO)
if not logger.handlers:
    logger.addHandler(logging.StreamHandler())


class Ticket(BaseModel):
    model_config = ConfigDict(extra="forbid")
    engine: Engine
    text: str = Field(min_length=1, max_length=2000)

    @field_validator("text")
    @classmethod
    def nonempty(cls, value):
        if not value.strip():
            raise ValueError("Blank ticket")
        return value


class Review(BaseModel):
    model_config = ConfigDict(extra="forbid")
    status: Literal["Approved", "Revised", "Rejected"]
    revision: str = Field(default="", max_length=2000)


class Result(BaseModel):
    request_id: str
    decision: Decision
    action: Literal["SHARE_STATUS", "ASK_ORDER_ID", "ESCALATE"]
    reply: str
    needs_human: bool
    trace: list[str]


def simulate(decision, text):
    trace = [decision.source, "Agent eligible" if decision.eligible else "Agent blocked"]
    if decision.eligible and decision.intent == "track_order":
        ids = re.findall(r"\bKRT-\d{6}\b", text.upper())
        if not ids and "KRT" not in text.upper():
            return "ASK_ORDER_ID", "Please provide your KRT order ID.", trace + ["No lookup without an ID"]
        if len(ids) == 1 and ids[0] in ("KRT-204801", "KRT-135753") and text.upper().count("KRT") == 1:
            return "SHARE_STATUS", f"Simulated order {ids[0]} is shipped.", trace + [
                "Simulated get_order → shipped", "Matched one fixture ID and status. No changes."]
    return "ESCALATE", "Queued for local review. No order changes made.", trace + [
        "No verified automatic response in this demo", "Queued for review"]


def create_app(factory=Classifiers):
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    app.add_middleware(CORSMiddleware, allow_origins=origins, allow_methods=["GET", "POST"],
                       allow_headers=["Content-Type"])
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "testserver"])
    queue, lock = {}, Lock()
    try:
        engines = factory()
    except Exception:
        engines = None

    @app.middleware("http")
    async def audit(request: Request, call_next):
        request.state.id = uuid4().hex
        if request.headers.get("origin") not in [None, *origins]:
            response = JSONResponse({"detail": "Origin denied"}, status_code=403)
        else:
            response = await call_next(request)
        response.headers["X-Request-ID"] = request.state.id
        response.headers["Cache-Control"] = "no-store"
        logger.info(json.dumps(dict(request_id=request.state.id, status=response.status_code,
                                    **getattr(request.state, "event", {}))))
        return response

    @app.exception_handler(RequestValidationError)
    async def invalid(request, exc):
        return JSONResponse({"detail": "Invalid input"}, status_code=422)

    @app.post("/tickets", response_model=Result)
    def ticket(data: Ticket, request: Request):
        rid = request.state.id
        try:
            decision = engines.classify(data.engine, data.text)
        except Exception:
            decision = Decision(intent="OTHER", confidence="low", valid=False, eligible=False,
                                needs_human=True, source="unavailable")
        action, reply, trace = simulate(decision, data.text)
        human = action == "ESCALATE"
        request.state.event = dict(engine=data.engine, source=decision.source, action=action, human=human)
        if human:
            with lock:
                if len(queue) >= 200:
                    raise HTTPException(503, "Review queue full")
                queue[rid] = dict(id=rid, request=data.text, intent=decision.intent, proposed=reply,
                                  findings=trace, reason=data.engine + " · " + decision.source,
                                  observation=dict(mutation="None"), status="Pending")
        return Result(request_id=rid, decision=decision, action=action, reply=reply, needs_human=human, trace=trace)

    @app.get("/reviews")
    def reviews():
        with lock:
            return list(reversed(list(queue.values())))

    @app.get("/evaluations")
    def evaluations():
        try:
            record = json.loads((DOCS / "phase12_metrics.json").read_bytes())
            pairs = json.loads((DOCS / "phase13f0_completion_seal.json").read_bytes())["comparison"]
            chosen = record["chosen"]
            return dict(classifier=chosen, accuracy=record["official_test"][chosen]["accuracy"],
                        original=record["original"]["action_accuracy"],
                        revised=record["remediation_same_set"]["action_accuracy"],
                        api=record["api"], paired=f"{pairs['llm']}/{pairs['paired']}", svm=record["svm_same_corpus"])
        except (OSError, ValueError, TypeError, KeyError):
            raise HTTPException(503, "Metrics unavailable") from None

    @app.post("/reviews/{rid}")
    def update(rid: str, data: Review, request: Request):
        with lock:
            if rid not in queue:
                raise HTTPException(404, "Unknown review")
            if data.status == "Revised" and not data.revision.strip():
                raise HTTPException(422, "Revision required")
            draft = data.revision.strip() if data.status == "Revised" else queue[rid]["proposed"]
            queue[rid] = dict(queue[rid], status=data.status, proposed=draft)
            request.state.event = dict(review=rid, decision=data.status)
            return queue[rid]
    return app

