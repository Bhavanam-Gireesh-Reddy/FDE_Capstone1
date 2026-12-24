"""Reproducible Phase 11 live API validation runner (Task 11 demo + Task 12 suite).

Modes:
  --preflight-only  (default) Read-only quota and cache-key preflight; zero inference.
  --offline-test    Fail-closed offline validation of runner logic using mocks & temp files.
  --live            Execute pending scenarios sequentially with quota admission and checkpointing.
"""
import argparse
import ast
import hashlib
import json
import os
import re
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NB_PATH = ROOT / "TicketSense_Final.ipynb"
CKPT_PATH = ROOT / "docs" / "phase11_api_checkpoint.json"
CACHE_DIR = Path(os.environ.get("TEMP", tempfile.gettempdir())) / "ticketsense_cache"
DEFAULT_CACHE_PATH = CACHE_DIR / "llm_cache.json"
DEFAULT_USAGE_PATH = CACHE_DIR / "inference_usage.json"

CHOSEN_MODEL = "openai/gpt-oss-20b"
AGENT_MODEL = "openai/gpt-oss-120b"
WINNER = "v1-zero"
IST = timezone(timedelta(hours=5, minutes=30))

# Conservative per-model limits matching phase2-quota-guard
DAILY_REQ_LIMIT = 90
DAILY_TOK_LIMIT = 180_000
RETRY_RESERVE_SLOTS = 2
MAX_SDK_TRIES_PER_CALL = 3
MAX_AGENT_STEPS = 6

# Scenario-level demand table (before +2 protected retry reserve)
SCENARIO_SPECS = {
    "test_healthz": {
        "kind": "offline",
        "small_typical": 0, "small_worst": 0, "small_res_tok": 0,
        "large_typical": 0, "large_worst": 0, "large_res_tok": 0,
    },
    "test_bad_input_422": {
        "kind": "offline",
        "small_typical": 0, "small_worst": 0, "small_res_tok": 0,
        "large_typical": 0, "large_worst": 0, "large_res_tok": 0,
    },
    "test_garbage_model_goes_to_human": {
        "kind": "offline",
        "small_typical": 0, "small_worst": 0, "small_res_tok": 0,
        "large_typical": 0, "large_worst": 0, "large_res_tok": 0,
    },
    "test_model_down_goes_to_human": {
        "kind": "offline",
        "small_typical": 0, "small_worst": 0, "small_res_tok": 0,
        "large_typical": 0, "large_worst": 0, "large_res_tok": 0,
    },
    "api_demo_A01": {
        "kind": "live",
        "small_typical": 1, "small_worst": 1 * MAX_SDK_TRIES_PER_CALL, "small_res_tok": 2_612,
        "large_typical": 2, "large_worst": MAX_AGENT_STEPS * MAX_SDK_TRIES_PER_CALL, "large_res_tok": 10_500,
    },
    "api_demo_TEST_49": {
        "kind": "live",
        "small_typical": 0, "small_worst": 1 * MAX_SDK_TRIES_PER_CALL, "small_res_tok": 0,
        "large_typical": 0, "large_worst": 0, "large_res_tok": 0,
    },
    "test_happy_path": {
        "kind": "live",
        "small_typical": 1, "small_worst": 1 * MAX_SDK_TRIES_PER_CALL, "small_res_tok": 2_616,
        "large_typical": 3, "large_worst": MAX_AGENT_STEPS * MAX_SDK_TRIES_PER_CALL, "large_res_tok": 16_000,
    },
}

SCENARIO_ORDER = [
    "test_healthz",
    "test_bad_input_422",
    "test_garbage_model_goes_to_human",
    "test_model_down_goes_to_human",
    "api_demo_A01",
    "api_demo_TEST_49",
    "test_happy_path",
]

# Known Phase 11 cache-key prefixes verified against v1-zero
KNOWN_CACHE_PREFIXES = {
    "A01_SMALL": "1d1cfbf793bb",
    "A01_LARGE": "c991acef0a84",
    "TEST49_SMALL": "ce2be61abc5f",
    "TEST49_LARGE": "3fb5a8b5fe1d",
    "HAPPY_SMALL": "236da31536eb",
    "HAPPY_LARGE": "39f34236dc71",
    "A01_AGENT_STEP1": "b4fd19074a05",
    "HAPPY_AGENT_STEP1": "b940aa470321",
}


def fmt_ist(ts=None):
    return datetime.fromtimestamp(time.time() if ts is None else ts, IST).strftime("%Y-%m-%d %H:%M:%S IST")


def read_json(path, default=None):
    p = Path(path)
    if not p.exists():
        return default
    return json.loads(p.read_text(encoding="utf-8"))


def write_json(path, data):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def quota_snapshot(usage_path, now=None):
    """Read-only rolling-24h headroom calculation per prescribed model."""
    now = time.time() if now is None else now
    ledger = read_json(usage_path, {"events": [], "models": {}})
    events = ledger.get("events", [])
    models_obs = ledger.get("models", {})
    out = {}
    for model in (CHOSEN_MODEL, AGENT_MODEL):
        me = [e for e in events if e.get("model") == model]
        active_24h = [e for e in me if max(e.get("started", 0), e.get("finished") or 0) >= now - 86400]
        charged_24h = sum(e.get("settled_daily_tokens", e.get("reserved_tokens", 0)) for e in active_24h)
        raw_res_24h = sum(e.get("reserved_tokens", 0) for e in active_24h)
        obs = models_obs.get(model, {})
        rst = obs.get("request_reset_at")
        unexpired = bool(rst and rst > now)
        rem_raw = obs.get("headers", {}).get("x-ratelimit-remaining-requests")
        provider_rem = int(rem_raw) if unexpired and str(rem_raw).isdigit() else None
        out[model] = {
            "active_24h_events": len(active_24h),
            "free_daily_slots": max(0, DAILY_REQ_LIMIT - len(active_24h)),
            "charged_24h_tokens": charged_24h,
            "raw_reserved_24h_tokens": raw_res_24h,
            "free_daily_tokens": max(0, DAILY_TOK_LIMIT - charged_24h),
            "provider_unexpired_remaining": provider_rem,
            "provider_reset_at_ist": fmt_ist(rst) if rst else None,
            "earliest_rolloff_ist": fmt_ist(min(e["started"] for e in active_24h) + 86400) if active_24h else None,
        }
    return out


def check_cache_keys(cache_path):
    cache = read_json(cache_path, {})
    hits = {}
    for label, prefix in KNOWN_CACHE_PREFIXES.items():
        hits[label] = any(k.startswith(prefix) for k in cache)
    return {"total_entries": len(cache), "hits": hits}


def admit_scenario(scenario_name, snap, cache_info, *, mode="typical"):
    """Determine if a scenario can be safely admitted with +2 protected retry reserve."""
    spec = SCENARIO_SPECS[scenario_name]
    if spec["kind"] == "offline":
        return {"admitted": True, "reason": None, "required": {"small_slots": 0, "large_slots": 0, "small_tok": 0, "large_tok": 0}}

    s_calls = spec["small_typical"] if mode == "typical" else spec["small_worst"]
    l_calls = spec["large_typical"] if mode == "typical" else spec["large_worst"]
    s_tok = spec["small_res_tok"]
    l_tok = spec["large_res_tok"]

    # Adjust TEST-49 dynamically based on verified cache availability (zero inference)
    if scenario_name == "api_demo_TEST_49" and cache_info["hits"].get("TEST49_SMALL"):
        s_calls = 0 if mode == "typical" else 0
        s_tok = 0

    s_req = (s_calls + RETRY_RESERVE_SLOTS) if s_calls > 0 else 0
    l_req = (l_calls + RETRY_RESERVE_SLOTS) if l_calls > 0 else 0

    s_head = snap[CHOSEN_MODEL]
    l_head = snap[AGENT_MODEL]
    reasons = []
    if s_req > s_head["free_daily_slots"]:
        reasons.append(f"SMALL local slots {s_head['free_daily_slots']} < {s_req}")
    if s_tok > s_head["free_daily_tokens"]:
        reasons.append(f"SMALL local tokens {s_head['free_daily_tokens']} < {s_tok}")
    if s_head["provider_unexpired_remaining"] is not None and s_req > s_head["provider_unexpired_remaining"]:
        reasons.append(f"SMALL provider remaining {s_head['provider_unexpired_remaining']} < {s_req}")
    if l_req > l_head["free_daily_slots"]:
        reasons.append(f"LARGE local slots {l_head['free_daily_slots']} < {l_req}")
    if l_tok > l_head["free_daily_tokens"]:
        reasons.append(f"LARGE local tokens {l_head['free_daily_tokens']} < {l_tok}")
    if l_head["provider_unexpired_remaining"] is not None and l_req > l_head["provider_unexpired_remaining"]:
        reasons.append(f"LARGE provider remaining {l_head['provider_unexpired_remaining']} < {l_req}")

    return {
        "admitted": not reasons,
        "reason": "; ".join(reasons) if reasons else None,
        "required": {
            "small_slots": s_req, "large_slots": l_req,
            "small_calls": s_calls, "large_calls": l_calls,
            "small_tok": s_tok, "large_tok": l_tok,
            "mode": mode,
        },
    }


def load_or_init_checkpoint(ckpt_path):
    existing = read_json(ckpt_path)
    if existing and existing.get("chosen_model") == CHOSEN_MODEL and existing.get("agent_model") == AGENT_MODEL:
        return existing
    return {
        "schema_version": 1,
        "winner": WINNER,
        "chosen_model": CHOSEN_MODEL,
        "agent_model": AGENT_MODEL,
        "created_at_ist": fmt_ist(),
        "updated_at_ist": fmt_ist(),
        "scenarios": {
            name: {"status": "not_executed", "source": None, "details": None}
            for name in SCENARIO_ORDER
        },
        "API_TESTS": None,
        "stopped_reason": None,
    }


def save_checkpoint(ckpt_path, ckpt):
    ckpt["updated_at_ist"] = fmt_ist()
    write_json(ckpt_path, ckpt)


def redact_log_line(line_str):
    """Allowlist safe structured fields; never expose raw ticket text or secrets."""
    try:
        obj = json.loads(line_str)
    except Exception:
        return {"raw_redacted": True}
    allow = {"event", "request_id", "ticket_id", "intent", "action", "needs_human", "duration_ms", "error", "path", "errors"}
    return {k: v for k, v in obj.items() if k in allow}


def ledger_delta(usage_path, before_count):
    ledger = read_json(usage_path, {"events": []})
    new_evs = ledger.get("events", [])[before_count:]
    by_model = {}
    for ev in new_evs:
        m = ev.get("model", "unknown")
        b = by_model.setdefault(m, {"attempts": 0, "prompt_tokens": 0, "completion_tokens": 0, "statuses": {}})
        b["attempts"] += 1
        b["prompt_tokens"] += ev.get("prompt_tokens") or 0
        b["completion_tokens"] += ev.get("completion_tokens") or 0
        st = ev.get("status", "unknown")
        b["statuses"][st] = b["statuses"].get(st, 0) + 1
    return {"new_events": len(new_evs), "by_model": by_model}


def run_preflight(usage_path=DEFAULT_USAGE_PATH, cache_path=DEFAULT_CACHE_PATH):
    snap = quota_snapshot(usage_path)
    cache_info = check_cache_keys(cache_path)
    print(f"=== Phase 11 Preflight ({fmt_ist()}) ===")
    print(f"CHOSEN_MODEL = {CHOSEN_MODEL}  |  AGENT_MODEL = {AGENT_MODEL}  |  WINNER = {WINNER}")
    print(f"Cache entries: {cache_info['total_entries']}")
    print("Verified cache keys:")
    for k, hit in cache_info["hits"].items():
        print(f"  {k:20s}: {'HIT' if hit else 'MISS'}")
    print("\nRolling-24h quota headroom:")
    for m, info in snap.items():
        print(f"  {m}: slots={info['free_daily_slots']}/{DAILY_REQ_LIMIT}, "
              f"tokens={info['free_daily_tokens']:,}/{DAILY_TOK_LIMIT:,}, "
              f"provider_rem={info['provider_unexpired_remaining']}, "
              f"earliest_rolloff={info['earliest_rolloff_ist']}")
    print("\nScenario admission matrix (with +2 retry reserve):")
    print(f"  {'Scenario':34s} {'Typical':18s} {'Worst-case':18s}")
    for name in SCENARIO_ORDER:
        adm_t = admit_scenario(name, snap, cache_info, mode="typical")
        adm_w = admit_scenario(name, snap, cache_info, mode="worst")
        t_str = "ADMIT" if adm_t["admitted"] else "BLOCKED"
        w_str = "ADMIT" if adm_w["admitted"] else "BLOCKED"
        print(f"  {name:34s} {t_str:18s} {w_str:18s}")
    return {"snapshot": snap, "cache": cache_info}


def _exec_ast_nodes(code, label, ns, keep_names):
    tree = ast.parse(code, filename=label)
    selected = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in keep_names:
            selected.append(node)
        elif isinstance(node, ast.Assign):
            targets = [t.id for t in node.targets if isinstance(t, ast.Name)]
            if any(t in keep_names for t in targets):
                selected.append(node)
    exec(compile(ast.Module(body=selected, type_ignores=[]), label, "exec", dont_inherit=True), ns)


def _load_live_notebook_ns():
    nb = json.loads(NB_PATH.read_text(encoding="utf-8"))
    by_id = {c.get("id"): "".join(c.get("source", [])) for c in nb["cells"] if c.get("cell_type") == "code"}
    load_order = [
        "phase2-local-bootstrap", "sta-003", "sta-005", "sta-007", "sta-008",
        "sta-010", "sta-012", "phase2-quota-guard", "sta-018", "sta-021",
        "phase3-schema-tests", "phase3-budget-control", "sta-023",
        "sta-029", "sta-031", "sta-034", "phase7-agent-audit",
        "sta-039", "phase10-test-evidence", "sta-043", "sta-045",
    ]
    ns = {"__name__": "__main__"}
    for cid in load_order:
        if cid == "sta-023":
            _exec_ast_nodes(by_id["sta-015"], "sta-015[LABEL_GUIDE]", ns, {"LABEL_GUIDE"})
        if cid == "sta-039":
            _exec_ast_nodes(by_id["sta-025"], "sta-025[score]", ns, {"score"})
            _exec_ast_nodes(by_id["sta-037"], "sta-037[classify_batch]", ns, {"classify_batch"})
        exec(compile(by_id[cid], f"TicketSense_Final.ipynb::{cid}", "exec", dont_inherit=True), ns)
    ns["WINNER"] = WINNER
    ns["_phase7_require_guard"](asynchronous=False)
    assert ns["CHOSEN_MODEL"] == CHOSEN_MODEL, f"Unexpected CHOSEN_MODEL: {ns['CHOSEN_MODEL']}"
    assert ns["AGENT_MODEL"] == AGENT_MODEL, f"Unexpected AGENT_MODEL: {ns['AGENT_MODEL']}"
    return ns


def run_live(ckpt_path=CKPT_PATH, usage_path=DEFAULT_USAGE_PATH, cache_path=DEFAULT_CACHE_PATH, *, admission_mode="typical"):
    """Execute pending Phase 11 scenarios sequentially with strict quota admission and checkpointing."""
    ckpt = load_or_init_checkpoint(ckpt_path)
    ns = _load_live_notebook_ns()
    TestClient = ns["TestClient"]
    make_app = ns["make_app"]
    reset_db = ns["reset_db"]
    TicketOut = ns["TicketOut"]
    LOG_LINES = ns["LOG_LINES"]

    for name in SCENARIO_ORDER:
        if ckpt["scenarios"][name]["status"] == "passed":
            print(f"[SKIP] {name}: already passed (source={ckpt['scenarios'][name]['source']})")
            continue

        snap = quota_snapshot(usage_path)
        cache_info = check_cache_keys(cache_path)
        adm = admit_scenario(name, snap, cache_info, mode=admission_mode)
        if not adm["admitted"]:
            ckpt["scenarios"][name] = {
                "status": "quota_blocked",
                "source": None,
                "details": {"reason": adm["reason"], "required": adm["required"], "checked_at_ist": fmt_ist()},
            }
            ckpt["stopped_reason"] = f"Admission blocked before {name}: {adm['reason']}"
            save_checkpoint(ckpt_path, ckpt)
            print(f"[QUOTA BLOCK] {name}: {adm['reason']}")
            break

        before_events = len(read_json(usage_path, {"events": []}).get("events", []))
        t0 = time.perf_counter()
        log_start = len(LOG_LINES)

        try:
            if name in ("test_healthz", "test_bad_input_422", "test_garbage_model_goes_to_human", "test_model_down_goes_to_human"):
                ns[name]()
                ckpt["scenarios"][name] = {
                    "status": "passed",
                    "source": "offline_fixture",
                    "details": {"duration_ms": round((time.perf_counter() - t0) * 1000, 1)},
                }
            elif name == "api_demo_A01":
                ticket = ns["AGENT_SET"][0]
                reset_db()
                try:
                    with TestClient(make_app(call=ns["llm"])) as api:
                        res = api.post("/tickets", json={"ticket_id": ticket["ticket_id"], "text": ticket["text"]})
                    body = res.json()
                    assert res.status_code == 200
                    assert res.headers.get("X-Request-ID") == body.get("request_id")
                    TicketOut.model_validate(body)
                finally:
                    reset_db()
                delta = ledger_delta(usage_path, before_events)
                src = "fresh_live" if delta["new_events"] > 0 else "cached_replay"
                ckpt["scenarios"][name] = {
                    "status": "passed", "source": src,
                    "details": {
                        "request_id": body["request_id"], "intent": body["intent"],
                        "action": body["action"], "needs_human": body["needs_human"],
                        "duration_ms": round((time.perf_counter() - t0) * 1000, 1),
                        "ledger_delta": delta,
                        "logs": [redact_log_line(l) for l in LOG_LINES[log_start:]],
                    },
                }
            elif name == "api_demo_TEST_49":
                ticket = next(r for r in ns["TEST"] if r["intent"] == "OTHER")
                reset_db()
                try:
                    with TestClient(make_app(call=ns["llm"])) as api:
                        res = api.post("/tickets", json={"ticket_id": ticket["ticket_id"], "text": ticket["text"]})
                    body = res.json()
                    assert res.status_code == 200
                    assert res.headers.get("X-Request-ID") == body.get("request_id")
                    TicketOut.model_validate(body)
                finally:
                    reset_db()
                delta = ledger_delta(usage_path, before_events)
                src = "fresh_live" if delta["new_events"] > 0 else "cached_replay"
                ckpt["scenarios"][name] = {
                    "status": "passed", "source": src,
                    "details": {
                        "ticket_id": ticket["ticket_id"], "request_id": body["request_id"],
                        "intent": body["intent"], "action": body["action"], "needs_human": body["needs_human"],
                        "duration_ms": round((time.perf_counter() - t0) * 1000, 1),
                        "ledger_delta": delta,
                        "logs": [redact_log_line(l) for l in LOG_LINES[log_start:]],
                    },
                }
            elif name == "test_happy_path":
                ns["test_happy_path"]()
                delta = ledger_delta(usage_path, before_events)
                src = "fresh_live" if delta["new_events"] > 0 else "cached_replay"
                logs = [redact_log_line(l) for l in LOG_LINES[log_start:]]
                last = logs[-1] if logs else {}
                ckpt["scenarios"][name] = {
                    "status": "passed", "source": src,
                    "details": {
                        "request_id": last.get("request_id"), "intent": last.get("intent"),
                        "action": last.get("action"), "needs_human": last.get("needs_human"),
                        "duration_ms": round((time.perf_counter() - t0) * 1000, 1),
                        "ledger_delta": delta, "logs": logs,
                    },
                }
            save_checkpoint(ckpt_path, ckpt)
            print(f"[PASS] {name} (source={ckpt['scenarios'][name]['source']})")
        except Exception as exc:
            delta = ledger_delta(usage_path, before_events)
            is_quota = type(exc).__name__ in {"InferenceQuotaPause", "RateLimitError"} or ns.get("_QUOTA_TRIPPED", False)
            ckpt["scenarios"][name] = {
                "status": "quota_blocked" if is_quota else "failed",
                "source": "fresh_live" if delta["new_events"] > 0 else None,
                "details": {
                    "error_class": type(exc).__name__,
                    "duration_ms": round((time.perf_counter() - t0) * 1000, 1),
                    "ledger_delta": delta,
                },
            }
            ckpt["stopped_reason"] = f"{name} stopped with {type(exc).__name__}"
            save_checkpoint(ckpt_path, ckpt)
            print(f"[STOP] {name}: {type(exc).__name__} (quota={is_quota})")
            break

        if ns.get("_QUOTA_TRIPPED", False):
            ckpt["stopped_reason"] = f"Provider 429 circuit tripped after {name}"
            save_checkpoint(ckpt_path, ckpt)
            print(f"[429 STOP] Circuit tripped after {name}")
            break

    official_tests = ["test_healthz", "test_bad_input_422", "test_happy_path",
                      "test_garbage_model_goes_to_human", "test_model_down_goes_to_human"]
    passed_count = sum(1 for t in official_tests if ckpt["scenarios"][t]["status"] == "passed")
    if passed_count == len(official_tests):
        ckpt["API_TESTS"] = [passed_count, len(official_tests)]
        ckpt["stopped_reason"] = None
        save_checkpoint(ckpt_path, ckpt)
        print(f"API_TESTS = ({passed_count}, {len(official_tests)})")
    return ckpt


def run_offline_self_test():
    """Validate admission, retry-reserve, TEST-49 cache handling, redaction, and checkpointing offline."""
    with tempfile.TemporaryDirectory(prefix="phase11_selftest_") as tmp:
        tmp_dir = Path(tmp)
        u_path = tmp_dir / "usage.json"
        c_path = tmp_dir / "cache.json"
        ck_path = tmp_dir / "ckpt.json"

        now = time.time()
        # Simulate current afternoon-blocked LARGE (86 active) & open SMALL (0 active)
        events = [
            {"model": AGENT_MODEL, "started": now - 3600, "finished": now - 3599,
             "reserved_tokens": 2600, "settled_daily_tokens": 500, "status": "success"}
            for _ in range(86)
        ]
        write_json(u_path, {"events": events, "models": {}})
        write_json(c_path, {KNOWN_CACHE_PREFIXES["TEST49_SMALL"] + "0" * 52: "{}"})

        snap = quota_snapshot(u_path, now=now)
        cache_info = check_cache_keys(c_path)
        assert snap[CHOSEN_MODEL]["free_daily_slots"] == 90
        assert snap[AGENT_MODEL]["free_daily_slots"] == 4
        assert cache_info["hits"]["TEST49_SMALL"] is True
        assert cache_info["hits"]["A01_SMALL"] is False

        # Offline tests always admit
        assert admit_scenario("test_healthz", snap, cache_info)["admitted"] is True
        # TEST-49 cache hit needs 0 slots
        assert admit_scenario("api_demo_TEST_49", snap, cache_info)["admitted"] is True
        # At 4 LARGE slots: A01 typical (2+2=4) admits at boundary, A01 worst (18+2=20) & happy_path (3+2=5) MUST block
        a01_typ = admit_scenario("api_demo_A01", snap, cache_info, mode="typical")
        assert a01_typ["admitted"] is True and a01_typ["required"]["large_slots"] == 4
        a01_wst = admit_scenario("api_demo_A01", snap, cache_info, mode="worst")
        assert a01_wst["admitted"] is False and "LARGE local slots" in a01_wst["reason"]
        hp_adm = admit_scenario("test_happy_path", snap, cache_info, mode="typical")
        assert hp_adm["admitted"] is False and "LARGE local slots" in hp_adm["reason"]

        # Simulate post-15:20 IST rolloff (26 events aged out -> 30 LARGE slots free)
        for ev in events[:26]:
            ev["started"] = now - 90000
            ev["finished"] = now - 89999
        write_json(u_path, {"events": events, "models": {}})
        snap_pm = quota_snapshot(u_path, now=now)
        assert snap_pm[AGENT_MODEL]["free_daily_slots"] == 30
        assert admit_scenario("api_demo_A01", snap_pm, cache_info, mode="typical")["admitted"] is True
        assert admit_scenario("test_happy_path", snap_pm, cache_info, mode="typical")["admitted"] is True
        assert admit_scenario("api_demo_A01", snap_pm, cache_info, mode="worst")["admitted"] is True
        assert admit_scenario("test_happy_path", snap_pm, cache_info, mode="worst")["admitted"] is True

        # Checkpoint/resume preserves passed scenarios and distinguishes status/source
        ck = load_or_init_checkpoint(ck_path)
        ck["scenarios"]["test_healthz"] = {"status": "passed", "source": "offline_fixture", "details": {}}
        save_checkpoint(ck_path, ck)
        ck2 = load_or_init_checkpoint(ck_path)
        assert ck2["scenarios"]["test_healthz"]["status"] == "passed"
        assert ck2["scenarios"]["test_happy_path"]["status"] == "not_executed"

        # Log redaction drops arbitrary raw text
        red = redact_log_line(json.dumps({
            "event": "ticket_done", "request_id": "abcd1234", "ticket_id": "A01",
            "intent": "track_order", "action": "SHARE_STATUS", "needs_human": False,
            "duration_ms": 12.3, "error": None, "text": "SECRET CUSTOMER TEXT", "prompt": "RAW",
        }))
        assert "text" not in red and "prompt" not in red and red["request_id"] == "abcd1234"

        # Ledger delta distinguishes fresh live vs cached replay
        assert ledger_delta(u_path, len(events))["new_events"] == 0
        events.append({"model": CHOSEN_MODEL, "started": now, "finished": now,
                       "prompt_tokens": 420, "completion_tokens": 45, "status": "success"})
        write_json(u_path, {"events": events, "models": {}})
        d = ledger_delta(u_path, len(events) - 1)
        assert d["new_events"] == 1 and d["by_model"][CHOSEN_MODEL]["prompt_tokens"] == 420

        print("PASS: Phase 11B runner offline self-test (admission, rolloff, TEST-49 hit, resume, redaction, ledger delta).")
        print("PASS: Zero network calls; real cache, ledger, and workspace checkpoint untouched.")


def main():
    parser = argparse.ArgumentParser(description="Phase 11 Task 11/12 API validation runner")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--preflight-only", action="store_true", help="Read-only quota & cache preflight (default)")
    group.add_argument("--offline-test", action="store_true", help="Run fail-closed offline self-tests")
    group.add_argument("--live", action="store_true", help="Execute pending scenarios against Groq API")
    parser.add_argument("--admission-mode", choices=["typical", "worst"], default="typical")
    args = parser.parse_args()

    if args.offline_test:
        run_offline_self_test()
    elif args.live:
        run_live(admission_mode=args.admission_mode)
    else:
        run_preflight()


if __name__ == "__main__":
    main()
