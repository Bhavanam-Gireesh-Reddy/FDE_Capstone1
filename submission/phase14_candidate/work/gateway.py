# Execution boundary. Start a new kernel to change mode. No implicit state discovery.
class EvidenceError(RuntimeError):
    pass

def _sha(data):
    return hashlib.sha256(data).hexdigest()

def _canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()

def _read_replay(path, digest):
    if not path or not Path(path).is_file():
        raise EvidenceError("Missing verified DEV receipt subset. No network fallback.")
    data = Path(path).read_bytes()
    if _sha(data) != digest:
        raise EvidenceError("DEV receipt digest mismatch. Replay refused.")
    return json.loads(data)

def _validate_receipt(model, messages, json_mode, max_tokens):
    key = _cache_key(model, messages, json_mode, max_tokens)
    if (model != SMALL or json_mode is not True or max_tokens != MAX_TOKENS
            or key not in _receipts or _sha(_canonical(_receipts)) != RECEIPT_HASH
            or _sha(messages[0]["content"].encode()) != SYSTEM_HASH):
        raise EvidenceError("No compatible verified v1-zero SMALL DEV receipt.")
    return key

def _enter_gateway(model, messages, json_mode, max_tokens, call_id, use):
    if use is not None:
        raise EvidenceError("Client override disabled. Inject test doubles into the caller.")
    if MODE == "replay":
        key = _validate_receipt(model, messages, json_mode, max_tokens)
        print("Historical DEV receipt · recorded latency · zero new provider tokens")
        return _from_cache(model, key, call_id)
    if MODE != "live" or model not in (SMALL, LARGE) or not _armed:
        raise EvidenceError("Live inference disabled. No dispatch.")
    if _QUOTA_TRIPPED:
        raise InferenceQuotaPause("Quota stop remains in force.")

def _must_live():
    if MODE != "live" or not _armed:
        raise EvidenceError("A separately approved live session is required.")
    if _QUOTA_TRIPPED:
        raise InferenceQuotaPause("Quota stop remains in force.")

client = aclient = None
_armed = False
CACHE_DIR = Path("ticketsense-private")
if MODE == "live":
    if not os.getenv("TS_STATE_DIR"):
        raise EvidenceError("Supply a private persistent TS_STATE_DIR.")
    CACHE_DIR = Path(os.environ["TS_STATE_DIR"])
SESSION = CACHE_DIR / uuid.uuid4().hex
CACHE_PATH = str(SESSION / "responses.json")
CACHE = {}  # read-only receipt lookup in replay only
_receipts = {}
if MODE == "replay":
    _receipts = _read_replay(os.getenv("TS_REPLAY_FILE"), RECEIPT_HASH)
    CACHE = _receipts
_live_receipts = []
def _record_live(key, reply, call_id):
    _live_receipts.append(dict(key=key, call_id=call_id, reply=reply.copy()))
    tmp = Path(CACHE_PATH + ".tmp")
    tmp.write_bytes(_canonical(_live_receipts))
    os.replace(tmp, CACHE_PATH)
