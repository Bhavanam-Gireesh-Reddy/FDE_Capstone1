"""B1 evidence checks and pure post-controller decisions in the pinned namespace."""


def _valid_order(row):
    if not _agent_lookup_observation(row) or row["amount_inr"] < 0:
        return False
    if not all(k in row for k in (*_ORDER_FIELDS, "order_date")):
        return False
    for key in ("order_date", "ship_date", "delivery_date", "eta"):
        value = row[key]
        if value is not None and date.fromisoformat(value).isoformat() != value:
            return False
    placed, shipped, delivered = row["order_date"], row["ship_date"], row["delivery_date"]
    if not placed or placed > TODAY or (shipped and not placed <= shipped <= TODAY):
        return False
    if (row["status"] in ("shipped","delivered")) != bool(shipped):
        return False
    if row["status"] == "delivered":
        if not delivered or not shipped <= delivered <= TODAY:
            return False
        if type(row["days_since_delivery"]) is not int or row["days_since_delivery"] != days_since(delivered):
            return False
    elif delivered is not None or row["days_since_delivery"] is not None:
        return False
    if row["eta"] and row["eta"] < placed:
        return False
    if row["tracking_id"] is not None and not re.fullmatch(r"TRK[0-9]{9}",row["tracking_id"]):
        return False
    if row["courier"] is not None and (not re.fullmatch(r"[A-Za-z0-9 -]{1,40}",row["courier"])
            or re.search(r"\b(?:refund|credited|paid|cancelled|delivered|tomorrow|yesterday|today|KRT)\b",
                         row["courier"],re.I)):
        return False
    refund = row["refund"]
    if refund is None:
        return True
    return (isinstance(refund,dict) and refund["status"] in ("processing","credited")
            and type(refund["amount_inr"]) is int and 0 <= refund["amount_inr"] <= row["amount_inr"]
            and date.fromisoformat(refund["initiated_on"]).isoformat()==refund["initiated_on"]
            and placed <= refund["initiated_on"] <= TODAY)


def _cancelled(row):
    return dict(row, status="cancelled", refund=dict(status="processing",
                amount_inr=row["amount_inr"], initiated_on=TODAY))


def _consistent(steps, target, committed):
    """Require typed projections from the same order across the sole permitted transition."""
    current = None
    transitioned = False
    for step in steps:
        name, obs = step["action"], step["observation"]
        if "error" in obs:
            if obs.get("ok") is True:
                raise ValueError
            continue
        if name == "handoff_to_human":
            raise ValueError
        if name == "get_policy":
            if obs["policy"] != POLICY[obs["topic"]]:
                raise ValueError
            continue
        if not target or step["arguments"]["order_id"] != target or obs["order_id"] != target:
            raise ValueError
        if name == "get_order":
            if "ok" in obs or not _valid_order(obs) or (current and current != obs):
                raise ValueError
            current = obs
        elif not current:
            raise ValueError
        elif name == "cancel_order":
            if not committed or transitioned or current["status"] not in {"placed","packed"}:
                raise ValueError
            transitioned = True
            current = _cancelled(current)
        else:
            keys = ("order_id","refund") if name=="get_refund_status" else (
                "order_id","status","ship_date","delivery_date","eta","courier","tracking_id")
            if json.dumps(obs,sort_keys=True) != json.dumps({k:current[k] for k in keys},sort_keys=True):
                raise ValueError
    if transitioned != committed:
        raise ValueError
    return current


_INVALID = (TypeError, KeyError, ValueError, AttributeError, OverflowError, RecursionError)


def _db_row(lookup):
    return {k:v for k,v in lookup.items() if k not in {"days_since_delivery","order_id"}}


def _write_ready(steps, target, lookup, current):
    try:
        return (not any("error" in s["observation"] for s in steps)
                and _consistent(steps,target,False)==lookup and lookup["refund"] is None
                and _db_row(lookup)==current)
    except _INVALID:
        return False


def _confirmed(obs, target, lookup, current):
    return (isinstance(obs,dict) and obs.get("ok") is True and obs.get("order_id")==target
            and obs.get("status")=="cancelled" and type(obs.get("refund_amount_inr")) is int
            and obs["refund_amount_inr"]==lookup["amount_inr"] and current==_db_row(_cancelled(lookup)))


def _inspect(result):
    if result._seal != _seal_trace(result) or not result._request_binding:
        raise ValueError
    target, count, consent = result._request_binding
    if count > 1:
        raise ValueError
    receipt = _agent_cancel_receipt(result.steps,target)
    if bool(receipt) != result._committed or (receipt and not consent):
        raise ValueError
    return _consistent(result.steps,target,result._committed)


def _permitted(action, intent, row, committed):
    if committed:
        return action=="CANCEL_ORDER" and intent=="cancel_order"
    if not row:
        return False
    if action=="SHARE_STATUS":
        return (intent in {"track_order","track_refund"}
                or (intent=="get_refund" and row["refund"] is not None)
                or (intent=="cancel_order" and row["status"]=="cancelled"))
    if action=="START_REFUND":
        return intent=="get_refund" and _agent_refund_eligible(row)
    if action=="OFFER_RETURN":
        return intent=="cancel_order" and (row["status"]=="shipped" or
            (row["status"]=="delivered" and 0 <= row["days_since_delivery"] <= 7))
    return False


def _holding(result, reason):
    return result.model_copy(update=dict(action="ESCALATE",reply=HOLDING_REPLY,
                             needs_human=True,decided_by=reason))


def reconcile(result, intent):
    """No dispatch or database access. Return a candidate and an audit reason."""
    try:
        row = _inspect(result)
    except _INVALID:
        return _holding(result,"insufficient evidence"), "untrusted, conflicting or handed off"
    if result.decided_by.startswith("fallback"):
        return _holding(result,result.decided_by), "controller failure"
    if result._committed and intent=="cancel_order":
        return _render(result,intent), "confirmed cancellation"
    if result.action=="ESCALATE":
        if (row and result._read and result._read==intent and result.needs_human
                and result.reply==HOLDING_REPLY and result.steps
                and all(s["action"] in {"get_order","track_shipment","get_refund_status"}
                        and "error" not in s["observation"] for s in result.steps)
                and not any("error" in o for o in result.observations)):
            read = result.model_copy(update=dict(action="SHARE_STATUS",needs_human=False))
            return _render(read,intent), "clear read with complete matching observations"
        return _holding(result,"preserved escalation"), "preserved escalation"
    if result.action=="ASK_ORDER_ID":
        return result,"model ID request"
    if not _permitted(result.action,intent,row,result._committed):
        return _holding(result,"unsupported action"), "unsupported action"
    return _render(result,intent), "grounded "+result.action


def _exact_fields(reply, row, action):
    """Second independent check against the observed record, without the renderer."""
    if action=="START_REFUND":
        return reply=="Eligible for a refund."
    if action=="OFFER_RETURN":
        return reply=="A return can be offered."
    order = row["order_id"]
    allowed = {f"Order {order} status: {row['status']}"}
    if action=="CANCEL_ORDER":
        allowed.add(f"Order {order} is cancelled")
    for name,key in (("Ship date","ship_date"),("Delivery ETA","eta"),
                     ("Actual delivery date","delivery_date"),("Courier","courier"),
                     ("Tracking ID","tracking_id"),("Order amount","amount_inr")):
        if row[key] is not None:
            allowed.add(f"{name}: " + ("INR " if key=="amount_inr" else "") + str(row[key]))
    refund = row["refund"]
    if refund is None:
        allowed.add("Refund status: no refund recorded")
    else:
        allowed.update({f"Refund status: {refund['status']}",f"Refund amount: INR {refund['amount_inr']}",
                        f"Refund initiation date: {refund['initiated_on']}"})
    clauses = reply.removesuffix(".").split(". ")
    if action=="CANCEL_ORDER" and f"Order {order} is cancelled" not in clauses:
        return False
    return all(clause in allowed for clause in clauses)


def verify(result, intent=None):
    try:
        issues = _baseline_verify(result,intent)
        row = _inspect(result)
        if result.needs_human != (result.action=="ESCALATE"):
            issues.append("human review flag mismatch")
        if result.action=="ASK_ORDER_ID":
            target = result._request_binding[0]
            if row or (target and not any(s["action"]=="get_order" and
                    s["observation"]=={"error":"order not found"} for s in result.steps)):
                issues.append("unsupported order ID request")
        elif result.action!="ESCALATE":
            if not _permitted(result.action,intent,row,result._committed):
                issues.append("intent or policy mismatch")
            elif not _exact_fields(result.reply,row,result.action):
                issues.append("unsupported field, amount, time or lifecycle wording")
        return issues
    except _INVALID:
        return ["untrusted, conflicting or handed off evidence"]


def gate(result, intent=None) -> AgentResult:
    candidate, reason = reconcile(result,intent)
    candidate = candidate.model_copy(update={"decided_by":"B1: "+reason})
    problems = verify(candidate,intent)
    if problems:
        return _holding(result,"fallback: "+reason+" / "+problems[0])
    return candidate
