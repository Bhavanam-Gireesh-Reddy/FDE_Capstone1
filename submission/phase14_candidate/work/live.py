# One writer only. A private current ledger and an independent account review
# are prerequisites. Absence of a ledger never creates a new daily allowance.
def _review(now):
    proof = CACHE_DIR / "review.json"
    if not proof.is_file() or not _QUOTA_LEDGER_PATH.is_file():
        raise InferenceQuotaPause("Need reviewed usage ledger and recent account review.")
    info = json.loads(proof.read_bytes())
    if (info.get("ledger_sha256") != _sha(_QUOTA_LEDGER_PATH.read_bytes())
        or not 0 <= now - info["checked_at"] <= 300 or info.get("exclusive") is not True
        or info.get("complete_rolling_history") is not True):
        raise InferenceQuotaPause("Stale or incomplete account review.")
    caps = {}
    for name in (SMALL, LARGE):
        r, t = info["available"][name]
        if type(r) is not int or type(t) is not int or not 0 <= r <= 100 or not 0 <= t <= 200000:
            raise InferenceQuotaPause("Invalid verified provider headroom.")
        caps[name] = (max(0, r-10), max(0, t-20000))
    state = _quota_load()
    if not isinstance(state.get("models"), dict) or any(
        e.get("model") not in caps or not 0 < e["started"] <= now
        or not isinstance(e["reserved_tokens"], int) or e["reserved_tokens"] < 0
        or _quota_daily_charge(e) < 0 for e in state["events"]):
        raise InferenceQuotaPause("Corrupt ledger. Review required.")
    return caps, len(state["events"]), now

def _review_room(state, model, attempts, tokens):
    caps, start, checked = _reviewed
    if not 0 <= time.time() - checked < 3600 or len(state["events"]) < start:
        raise InferenceQuotaPause("Expired review or truncated history.")
    new = [e for e in state["events"][start:] if e["model"] == model]
    if (len(new) + attempts > caps[model][0]
        or sum(map(_quota_daily_charge, new)) + tokens > caps[model][1]):
        raise InferenceQuotaPause("Insufficient verified headroom including reserves.")

def _sync_reserve(model, messages, json_mode, max_tokens, attempts):
    req = _request(model, messages, json_mode, max_tokens)
    n = _quota_reservation(req)
    state, now = _quota_load(), time.time()
    _review_room(state, model, attempts, n*attempts)
    _quota_delay(state, model, n, now)
    recent = [e for e in state["events"] if e["model"] == model and now-e["started"] < 86400]
    info = state["models"].get(model,{})
    remaining = _quota_read_number(info.get("headers",{}),"x-ratelimit-remaining-requests")
    if (len(recent)+attempts > PACING_POLICY["rpd"]
        or sum(map(_quota_daily_charge,recent))+n*attempts > PACING_POLICY["tpd"]
        or (remaining is not None and now < info.get("request_reset_at",0) and remaining < 10+attempts)):
        raise InferenceQuotaPause("Insufficient sync retry allowance.")

def _arm():
    global client, aclient, _armed, _reviewed
    if MODE != "live" or os.getenv("TS_LIVE_APPROVAL") != "authorized" or _armed:
        raise InferenceQuotaPause("Fresh live approval required.")
    _reviewed = _review(time.time())
    if not any(r >= 3 and t >= 3*MAX_TOKENS for r, t in _reviewed[0].values()):
        raise InferenceQuotaPause("Insufficient admission for inference and retries.")
    if not os.getenv("GROQ_API_KEY", "").strip():
        raise InferenceQuotaPause("Missing provider credential.")
    try:
        client, aclient = make_clients()
        _quota_install()
        listed = {m.id for m in client.models.list().data}
        if not {SMALL, LARGE} <= listed:
            raise ValueError()
    except Exception:
        client = aclient = None
        raise InferenceQuotaPause("Credential, provider or model check failed. Stop.") from None
    SESSION.mkdir()
    _armed = True

if MODE == "live":
    _arm()
print("Mode", MODE, "· SDK admitted", _armed, "· policy", PACING_POLICY)
