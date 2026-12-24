# A1, Task 8a. Interpret claims only for verification, never for response generation.
AGENT_MODEL = LARGE

def _agent_refund_eligible(order):
    return (order.get("status") == "delivered" and order.get("refund") is None
            and type(order.get("amount_inr")) is int and 0 <= order["amount_inr"] <= 5000
            and type(order.get("days_since_delivery")) is int and 0 <= order["days_since_delivery"] <= 7)


_ORDER_FIELDS = ("status", "ship_date", "eta", "delivery_date", "amount_inr", "tracking_id", "courier")
_CLAIM_FIELDS = (
    ("order_id", r"order (?:id|number)"),
    ("expected_ship_date", r"(?:(?:is |was )?expected to ship(?: on| by)?|ship by|estimated ship(?:ping)? date)"),
    ("ship_date", r"(?:ship(?:ment|ping)? date|dispatch date|(?:was |is )?(?:shipped|dispatched)(?: on)?)"),
    ("eta", r"(?:delivery eta|eta|estimated delivery(?: date)?|(?:is )?expected to arrive(?: on| by)?|(?:is )?expected to be delivered(?: on| by)?)"),
    ("delivery_date", r"(?:actual delivery date|delivery date|(?:was |is )?delivered(?: on)?|delivery is)"),
    ("refund_date", r"(?:refund initiation date|refund (?:was |has been )?(?:initiated|started)(?: on)?)"),
    ("amount_inr", r"(?:order (?:amount|total)|total(?: order)? amount)"),
    ("refund_amount", r"(?:refund amount|refund of)"),
    ("tracking_id", r"(?:tracking (?:id|number|code)|track it using|tracking)"),
    ("courier", r"(?:courier(?: name)?|carrier|shipped (?:via|with))"),
    ("status", r"(?:order )?status"),
    ("refund_status", r"refund status|refund(?=\s+is\s+(?:processing|credited|none)\b)"),
    ("policy_limit", r"(?:the )?refund eligibility limit"),
    ("refund_amount", r"refund(?=\s+(?:inr|rs\.?|₹))"),
)


def _agent_date_value(text):
    # Only unambiguous numeric dates and dates with named months are accepted.
    from datetime import datetime
    relative = {"today": 0, "yesterday": -1, "tomorrow": 1}
    if text in relative:
        return (date.fromisoformat(TODAY) + timedelta(days=relative[text])).isoformat()
    days = re.fullmatch(r"([0-9]{1,3}) days? ago", text)
    if days:
        return (date.fromisoformat(TODAY) - timedelta(days=int(days[1]))).isoformat()
    if re.search(r"\d\.\d", text):
        return None
    text = re.sub(r"(?<=\d)(?:st|nd|rd|th)\b", "", text, flags=re.I).replace(",", "").replace(".", "")
    for pattern in ("%Y-%m-%d", "%Y/%m/%d", "%d %b %Y", "%d %B %Y", "%b %d %Y", "%B %d %Y"):
        try:
            return datetime.strptime(text, pattern).date().isoformat()
        except ValueError:
            continue
    match = re.fullmatch(r"(\d{1,2})([-/])(\d{1,2})\2(\d{4})", text)
    if match:
        a, b, year = (int(match[i]) for i in (1, 3, 4))
        if a != b and a <= 12 and b <= 12:
            return None
        day, month = (a, b) if a >= b else (b, a)
        try:
            return date(year, month, day).isoformat()
        except ValueError:
            pass
    return None


def _agent_money_value(text):
    digits = r"(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+|[0-9]{1,2}(?:,[0-9]{2})+,[0-9]{3})"
    match = re.fullmatch(rf"(?:inr|rs\.?|₹)\s*({digits})(?:\.00)?", text, flags=re.I)
    return int(match[1].replace(",", "")) if match else None


def _agent_fact_view(observations, target):
    facts, refund, policies = {}, None, {}
    for obs in observations:
        if not isinstance(obs, dict) or "error" in obs or obs.get("ok") is False:
            continue
        topic = obs.get("topic")
        if isinstance(topic, str) and topic in POLICY and obs.get("policy") == POLICY[topic]:
            policies[topic] = obs["policy"]
        if target is None or obs.get("order_id") != target:
            continue
        if _agent_lookup_observation(obs) or {"status", "tracking_id", "ship_date", "eta", "delivery_date"} <= obs.keys():
            facts.update({key: obs[key] for key in _ORDER_FIELDS if key in obs})
        if "refund" in obs and (_agent_lookup_observation(obs) or obs.keys() == {"order_id", "refund"}):
            refund = obs["refund"]
    return facts, refund, policies


def _agent_claim_problems(result, target, facts, refund, policies, eligibility, receipt):
    if result.reply in {HOLDING_REPLY, ASK_ID_REPLY}:
        permitted = ((result.action == "ESCALATE" and result.reply == HOLDING_REPLY)
                     or (result.action == "ASK_ORDER_ID" and result.reply == ASK_ID_REPLY))
        return [] if permitted else ["response does not match its action"]
    if result.action in {"ESCALATE", "ASK_ORDER_ID"}:
        return ["uncertainty response requires the fixed safe wording"]
    if not result.reply.strip() or len(result.reply.split()) > 60:
        return ["reply must contain 1–60 words"]
    if re.search(r"\[[^\]\n]+\]|\{[^}\n]+\}", result.reply):
        return ["unfilled template placeholder"]

    status = facts.get("status")
    if result.reply.strip() in policies.values():
        return [] if result.action == "SHARE_STATUS" else ["policy text cannot establish completion"]
    # Preserve currency grouping, Rs. and month-day commas. Only split a
    # comma before words. The continuation must pass a complete field check.
    clauses = re.split(r";|\n+|(?<!\bRs)\.(?=\s+[a-z])|,\s*(?:and\s+)?(?=[a-z])|\s+and\s+",
                       result.reply, flags=re.I)
    problems = []
    refund_context = False
    recognized = False
    for clause in clauses:
        clause = " ".join(clause.strip(" .!\t").casefold().split())
        if not clause:
            continue
        if refund_context and re.match(r"^initiated(?: on)?(?:\s|:)", clause):
            clause = "refund " + clause
        refund_context = bool(re.match(r"^(?:(?:your|the) )?refund (?:status|amount|of|is|was)\b", clause))
        mentioned = re.findall(r"\bkrt-[a-z0-9-]+\b", clause)
        if any(oid.upper() != target for oid in mentioned):
            problems.append("order ID does not match the observed order")
            continue
        order_prefix = re.match(r"(?:your |the )?order\b(?: krt-[0-9]{6}\b)?", clause)
        with_order = order_prefix is not None
        # Keep named fields such as 'order amount' intact.
        if with_order and not re.match(r"order (?:status|amount|total|id|number)\b", clause):
            clause = clause[order_prefix.end():].strip()
        clause = re.sub(r"^(?:your|the) (?=(?:existing )?refund|tracking|courier|carrier)", "", clause)
        if clause in {"thank you", "thanks", "thanks for writing to kartly", "we found your order",
                      "information available", "refund status is available", "existing refund status is available"}:
            if "refund status" not in clause or isinstance(refund, dict):
                if clause.startswith("we found") or "available" in clause:
                    recognized = True
                continue
        if with_order and not clause and mentioned:
            continue
        recognized = True
        if clause in {"refund status: no refund recorded", "no refund on record", "no refund recorded"}:
            if facts.get("refund_status") != "no refund recorded":
                problems.append("refund absence requires an explicit null refund")
            continue
        if re.fullmatch(r"(?:(?:is|was) )?(?:currently |already )?(?:placed|packed|shipped|delivered|cancelled)", clause):
            if with_order and clause.split()[-1] == status:
                continue
            problems.append("order status does not match the observed state")
            continue
        if re.fullmatch(r"(?:(?:is|was|has been) )?(?:successfully cancelled|cancelled successfully)|has been cancelled|(?:cancellation (?:is )?(?:complete|completed|confirmed|successful|done))", clause):
            if receipt and result.action == "CANCEL_ORDER":
                continue
            problems.append("cancellation wording has no observed successful outcome")
            continue
        if re.fullmatch(r"(?:is )?eligible for (?:a )?refund", clause):
            if result.action == "START_REFUND" and eligibility:
                continue
            problems.append("refund eligibility claim has no matching eligible action")
            continue
        if clause in {"a return can be offered", "we can offer a return", "you can return this order",
                      "cannot be cancelled"} and result.action == "OFFER_RETURN":
            # The independent action check also requires an eligible state.
            continue
        processing = re.fullmatch(r"refund of (.+?) is (processing|credited)", clause)
        if processing:
            if (_agent_money_value(processing[1]) == facts.get("refund_amount")
                    and type(facts.get("refund_amount")) is int and processing[2] == facts.get("refund_status")):
                continue
            problems.append("refund amount or status does not match the observed refund")
            continue
        for field, pattern in _CLAIM_FIELDS:
            match = re.fullmatch(rf"(?:{pattern})(?:\s*:\s*|\s+(?:is |was )?)(.+)", clause)
            if not match:
                continue
            value, expected = match[1], facts.get(field)
            if field in {"ship_date", "expected_ship_date", "eta", "delivery_date", "refund_date"}:
                supported = isinstance(expected, str) and _agent_date_value(value) == expected
            elif field in {"amount_inr", "refund_amount"}:
                supported = type(expected) is int and _agent_money_value(value) == expected
            elif field == "policy_limit":
                limit = re.findall(AMOUNT_RE, policies.get("refund", ""))
                supported = bool(limit and _agent_money_value(value) == int(limit[0].replace(",", "")))
            else:
                supported = isinstance(expected, str) and value == expected.casefold()
            if not supported:
                problems.append(f"{field} claim does not match the observed field")
            break
        else:
            if re.search(r"\b(?:refund\w*|credit\w*|pay\w*|transfer\w*|paid)\b", clause):
                problems.append("unsupported refund or payment claim")
            else:
                problems.append("unrecognized or ambiguous factual wording")
    if not recognized and not problems:
        problems.append("no verifiable substantive claim")
    return problems


def _trace_conflicts(observations, target, receipt):
    try:
        return _inconsistent_records(observations, target, receipt)
    except (TypeError, KeyError, ValueError, AttributeError, OverflowError):
        return True


def _inconsistent_records(observations, target, receipt):
    """A successful matched write is the only allowed state transition."""
    known = {}
    transitioned = False
    for obs in observations:
        if not isinstance(obs,dict):
            return True
        if "error" in obs:
            if obs.get("ok") is True:
                return True
            continue
        if "order_id" not in obs:
            continue
        if obs["order_id"] != target:
            return True
        if obs.get("ok") is True:
            if not receipt or obs != receipt or transitioned or known.get("status") not in {"placed","packed"}:
                return True
            transitioned = True
            known.update(status="cancelled", refund={"status":"processing",
                         "amount_inr":receipt["refund_amount_inr"], "initiated_on":TODAY})
            continue
        for key in (*_ORDER_FIELDS, "refund","days_since_delivery"):
            if key not in obs:
                continue
            if key in known and known[key] != obs[key]:
                return True
            known[key] = obs[key]
        if "tracking_id" in obs and obs["tracking_id"] is not None and not re.fullmatch(r"TRK[0-9]{9}", obs["tracking_id"]):
            return True
        if _agent_lookup_observation(obs):
            if obs["amount_inr"] < 0:
                return True
            if obs["status"]!="delivered" and (obs.get("delivery_date") or obs["days_since_delivery"] is not None):
                return True
            if obs["status"]=="delivered" and (
                    type(obs["days_since_delivery"]) is not int or obs["days_since_delivery"]<0
                    or ("delivery_date" in obs and days_since(obs["delivery_date"]) != obs["days_since_delivery"])):
                return True
        refund = obs.get("refund")
        if refund is not None and (not isinstance(refund,dict)
                or refund.get("status") not in {"processing","credited"}
                or type(refund.get("amount_inr")) is not int or refund["amount_inr"]<0
                or days_since(refund["initiated_on"])<0):
            return True
        if obs.get("ship_date") and days_since(obs["ship_date"])<0:
            return True
        if obs.get("delivery_date") and obs.get("ship_date") and obs["delivery_date"] < obs["ship_date"]:
            return True
    return False


def _verify_evidence(result, intent):
    lookups = [o for o in result.observations if _agent_lookup_observation(o)]
    ids = {o["order_id"] for o in lookups}
    target = next(iter(ids)) if len(ids) == 1 else None
    receipt = _agent_cancel_receipt(result.steps, target)
    facts, refund, policies = _agent_fact_view(result.observations, target)
    if target is not None:
        facts["order_id"] = target
    if receipt:
        facts["status"] = "cancelled"
        refund = {"status": "processing", "amount_inr": receipt["refund_amount_inr"], "initiated_on": TODAY}
    if isinstance(refund, dict):
        facts.update(refund_date=refund.get("initiated_on"), refund_amount=refund.get("amount_inr"),
                     refund_status=refund.get("status"))
    elif lookups and refund is None and lookups[-1]["refund"] is None and not receipt:
        facts["refund_status"] = "no refund recorded"
    eligibility = bool(lookups and facts.get("status") == "delivered" and refund is None
                       and _agent_refund_eligible(lookups[-1]))
    problems = _agent_claim_problems(result, target, facts, refund, policies, eligibility, receipt)
    if result.needs_human != (result.action == "ESCALATE"):
        problems.append("inconsistent escalation flag")
    if result.action=="OFFER_RETURN" and intent not in (None,"cancel_order"):
        problems.append("return offer conflicts with intent")
    if result.action=="ASK_ORDER_ID" and lookups:
        problems.append("already found the requested order")
    if result.action=="SHARE_STATUS" and lookups:
        if intent=="get_refund" and not isinstance(refund,dict):
            problems.append("no existing refund supports this request")
        if intent=="cancel_order" and facts.get("status")!="cancelled":
            problems.append("status alone does not resolve cancellation")
    if result.action != "ESCALATE" and any(
            step.get("action")=="handoff_to_human" and step.get("observation",{}).get("ok") is True
            for step in result.steps):
        problems.append("completed handoff requires human review")
    if _trace_conflicts(result.observations, target, receipt):
        problems.append("contradictory or malformed evidence")
    binding = result._binding
    if binding:
        requested, count, authorized, fingerprint = binding
        if fingerprint != _trace_id(result.steps,result.observations):
            problems.append("trace changed since controller completion")
        if target and (count != 1 or requested != target):
            problems.append("mismatched request and lookup")
        if result.action=="ASK_ORDER_ID" and count and not any(
                step["action"]=="get_order" and step["observation"]=={"error":"order not found"}
                for step in result.steps):
            problems.append("lookup failure does not establish unknown order")
        if receipt and (not authorized or receipt not in result.observations):
            problems.append("unbound cancellation receipt")
    elif receipt:
        problems.append("cancellation lacks original request authorization")
    if len(ids) > 1:
        problems.append("multiple order targets in lookup evidence")
    if any(isinstance(o, dict) and "error" not in o and isinstance(o.get("order_id"), str)
           and target is not None and o["order_id"] != target for o in result.observations):
        problems.append("observation refers to another order")
    if receipt and result.action != "CANCEL_ORDER":
        problems.append("successful cancellation must finish with CANCEL_ORDER")
    if result.action == "CANCEL_ORDER":
        if not receipt:
            problems.append("CANCEL_ORDER requires a successful cancellation for the looked-up order in this run")
        if intent is not None and intent != "cancel_order":
            problems.append("CANCEL_ORDER conflicts with customer intent")
    if result.action == "START_REFUND":
        if not eligibility:
            problems.append("START_REFUND requires delivered/no-refund/day7/INR5000 eligibility")
        if intent is not None and intent != "get_refund":
            problems.append("START_REFUND conflicts with customer intent")
    if result.action in {"SHARE_STATUS", "CANCEL_ORDER", "OFFER_RETURN", "START_REFUND"} and not lookups:
        problems.append("business action requires successful get_order lookup")
    if result.action == "OFFER_RETURN" and not (lookups and (
            lookups[-1]["status"] == "shipped" or (lookups[-1]["status"] == "delivered"
            and type(lookups[-1].get("days_since_delivery")) is int
            and 0 <= lookups[-1]["days_since_delivery"] <= 7))):
        problems.append("OFFER_RETURN requires shipped or recently delivered order")
    return problems


def verify(result, intent=None) -> list[str]:
    try:
        return _verify_evidence(result, intent)
    except (KeyError, ValueError, TypeError, AttributeError, OverflowError, RecursionError):
        return ["malformed evidence"]


def gate(result, intent=None) -> AgentResult:
    problems = verify(result, intent)
    if not problems:
        return result
    return result.model_copy(update={"action": "ESCALATE", "reply": HOLDING_REPLY,
        "needs_human": True, "decided_by": "fallback: verify failed: " + problems[0]})


def guarded_agent(ticket_text, model, intent=None, call=llm):
    return gate(run_agent(ticket_text, model, call=call), intent)

