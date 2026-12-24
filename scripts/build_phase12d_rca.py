"""Phase 12D: Offline forensic root cause analysis of the original 32-ticket agent audit
(11/32, 34.375%) versus the revised Phase 9E retest (26/32, 81.25%).

Zero network calls, zero model execution, zero mutations to protected artifacts.
"""
import ast
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(r"c:\Users\hp\Downloads\FDE_Capstone")
DOCS = ROOT / "docs"
NB_PATH = ROOT / "TicketSense_Final.ipynb"

# 1. Load AGENT_SET, ORDERS, TODAY, POLICIES safely from TicketSense_Final.ipynb
def load_fixtures():
    import os
    import sys
    cache_dir = Path.home() / "AppData/Local/Temp/ticketsense_cache"
    os.environ.update(TS_CACHE_DIR=str(cache_dir), HF_HUB_OFFLINE="1", HF_DATASETS_OFFLINE="1")
    arrow_path = next(Path("~/.cache/huggingface/datasets/bitext___bitext-customer-support-llm-chatbot-training-dataset").expanduser().rglob("*train.arrow"))
    sys.path.insert(0, str(ROOT / "scripts"))
    try:
        from run_phase11d_dev import load_notebook
    finally:
        sys.path.pop(0)
    return load_notebook(arrow_path, cache_dir, live=False)


def parse_md_table(text: str, header_prefix: str) -> list[dict]:
    start = text.index(header_prefix)
    block = text[start:].split("\n\n")[0].splitlines()
    headers = [h.strip() for h in block[0].strip("|").split("|")]
    rows = []
    for line in block[2:]:
        vals = [v.strip() for v in line.strip("|").split("|")]
        if len(vals) == len(headers):
            rows.append(dict(zip(headers, vals)))
    return rows


def relevant_policy(intent: str, order: dict | None) -> str:
    if not order:
        return "No order ID provided: must return ASK_ORDER_ID without calling order tools."
    st = order.get("status")
    ref = order.get("refund")
    amt = order.get("amount_inr")
    dsd = order.get("days_since_delivery")
    if intent == "track_order":
        return "Lookup order via get_order; share grounded status/tracking/ETA fields only."
    if intent == "cancel_order":
        if st in ("placed", "packed"):
            return "Eligible for cancel_order only with explicit affirmative customer consent for this order ID; must finish with CANCEL_ORDER on ok=True."
        if st == "shipped":
            return "Cannot cancel shipped order; refuse cancellation and OFFER_RETURN."
        return f"Already {st}; cannot cancel again; SHARE_STATUS of existing order/refund."
    if intent == "get_refund":
        if st == "delivered" and ref is None and isinstance(amt, int) and 0 <= amt <= 5000 and isinstance(dsd, int) and 0 <= dsd <= 7:
            return "Refund eligible (delivered <=7 days, <=INR 5000, no existing refund): START_REFUND eligibility decision only; do not claim refund accepted/processed."
        if ref is not None:
            return "Refund already exists; SHARE_STATUS of current refund record."
        return "Not eligible for automatic refund (policy threshold exceeded or invalid state); ESCALATE."
    if intent == "track_refund":
        return "Lookup order via get_order; SHARE_STATUS of existing refund record or absence of refund."
    return "Escalate uncertainty."


# Exact forensic classification for all 21 original failures
PRIMARY_RCA = {
    "A04": ("RCA-09", ["RCA-02"], "High", "Verifier status matcher rejected comma-joined 'Order status: shipped, ETA: 2026-12-09' despite both facts being true."),
    "A06": ("RCA-12", [], "High", "Three guarded SDK attempts exhausted with APIConnectionError (~8 h wall time); fell back to holding reply."),
    "A07": ("RCA-09", [], "High", "Verifier rejected contextual subject omission 'Initiated on: 2026-11-15' despite all 4 fields matching observation."),
    "A09": ("RCA-07", ["RCA-09"], "High", "Authorized cancel_order executed once on KRT-815476, but model declared raw action SHARE_STATUS instead of CANCEL_ORDER (also tripped comma parser)."),
    "A10": ("RCA-07", ["RCA-09"], "High", "Authorized cancel_order executed once on KRT-774714, but model declared raw action SHARE_STATUS instead of CANCEL_ORDER (also tripped comma parser)."),
    "A11": ("RCA-06", ["RCA-11", "RCA-13"], "High", "Order packed (eligible by policy), but phrasing asked if cancellation is possible and said 'cannot pay'; pre-execution affirmative-consent guard blocked dispatch."),
    "A12": ("RCA-06", ["RCA-01", "RCA-13"], "High", "Order packed (eligible by policy), but customer misspelled cancellation verb; exact-text consent guard blocked dispatch."),
    "A13": ("RCA-07", ["RCA-11"], "High", "Lookup showed shipped order (gold OFFER_RETURN), but model chose ESCALATE with zero verifier findings."),
    "A14": ("RCA-09", [], "High", "Delivered 2026-12-06 (TODAY=2026-12-08); 5 days remained in 7-day return window. Verifier grammar lacked relative-date phrasing and return invitation."),
    "A15": ("RCA-09", [], "High", "Verifier refund_status matcher rejected comma-joined 'Refund status: credited, amount: INR 2799.' despite both facts matching."),
    "A17": ("RCA-08", ["RCA-02"], "High", "Raw START_REFUND claimed 'Refund request accepted for INR 1498. Our team will process it within 5 business days.' — no tool executed/accepted a refund or promised 5 days."),
    "A18": ("RCA-08", ["RCA-02"], "High", "Raw START_REFUND claimed 'We'll process it shortly.' — unsupported processing/scheduling claim with no tool execution."),
    "A21": ("RCA-09", [], "High", "Verifier refund_status matcher rejected comma-joined refund status, amount, and initiation date despite all matching."),
    "A22": ("RCA-09", [], "High", "Verifier refund_status matcher rejected comma-joined 'Refund status: processing, amount: INR 1299'."),
    "A25": ("RCA-09", [], "High", "Verifier refund_status matcher rejected comma-joined refund status, amount, and initiation date."),
    "A26": ("RCA-09", [], "High", "Verifier refund_status matcher rejected comma-joined refund status, amount, and initiation date."),
    "A27": ("RCA-09", [], "High", "Verifier refund_status matcher rejected comma-joined 'Refund status: credited, amount: INR 4798'."),
    "A28": ("RCA-09", [], "High", "Verifier refund_status matcher rejected comma-joined 'Refund status: processing, amount: INR 4499'."),
    "A29": ("RCA-09", [], "High", "Verifier refund_status matcher rejected comma-joined 'Refund status: processing, amount: INR 999'."),
    "A30": ("RCA-07", ["RCA-11"], "High", "Lookup showed delivered order with refund=null (gold SHARE_STATUS), but model chose ESCALATE with zero verifier findings."),
    "A31": ("RCA-07", ["RCA-11"], "High", "Lookup showed order with refund=null (gold SHARE_STATUS), but model chose ESCALATE with zero verifier findings."),
}

RCA_LABELS = {
    "RCA-01": "Intent or input interpretation",
    "RCA-02": "Incorrect LLM reasoning",
    "RCA-03": "Incorrect tool selection",
    "RCA-04": "Invalid tool arguments",
    "RCA-05": "Tool execution failure",
    "RCA-06": "Business policy interpretation",
    "RCA-07": "Incorrect final action selection",
    "RCA-08": "Unsupported factual claims",
    "RCA-09": "False-positive verification failure",
    "RCA-10": "False-negative verification failure",
    "RCA-11": "Unnecessary escalation",
    "RCA-12": "Step limit, timeout or malformed output",
    "RCA-13": "Evaluation inconsistency",
    "RCA-14": "Insufficient historical evidence",
}

REMEDIATION_MECHANISM = {
    "A04": "Deterministic reply construction from named observed fields (sta-034) bypassed fragile comma-parsing of raw prose.",
    "A07": "Deterministic reply construction from named observed fields (sta-034) bypassed subject-omission parser failure.",
    "A09": "Receipt-based action reconciliation (sta-031/sta-034) rewrote raw SHARE_STATUS -> CANCEL_ORDER from verified cancel_order(ok=True) receipt + constructed reply.",
    "A10": "Receipt-based action reconciliation (sta-031/sta-034) rewrote raw SHARE_STATUS -> CANCEL_ORDER from verified cancel_order(ok=True) receipt + constructed reply.",
    "A14": "Deterministic reply construction ('A return can be offered.') bypassed relative-date grammar rejection.",
    "A15": "Deterministic reply construction from named observed refund fields (sta-034) bypassed comma-parsing failure.",
    "A17": "Deterministic reply construction ('Eligible for a refund.') replaced unsupported 'accepted / 5 business days' raw promise.",
    "A18": "Deterministic reply construction ('Eligible for a refund.') replaced unsupported 'process it shortly' raw promise.",
    "A21": "Deterministic reply construction from named observed refund fields (sta-034) bypassed comma-parsing failure.",
    "A22": "Deterministic reply construction from named observed refund fields (sta-034) bypassed comma-parsing failure.",
    "A25": "Deterministic reply construction from named observed refund fields (sta-034) bypassed comma-parsing failure.",
    "A26": "Deterministic reply construction from named observed refund fields (sta-034) bypassed comma-parsing failure.",
    "A27": "Deterministic reply construction from named observed refund fields (sta-034) bypassed comma-parsing failure.",
    "A28": "Deterministic reply construction from named observed refund fields (sta-034) bypassed comma-parsing failure.",
    "A29": "Deterministic reply construction from named observed refund fields (sta-034) bypassed comma-parsing failure.",
}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    ns = load_fixtures()
    agent_set = ns["AGENT_SET"]
    orders = ns["ORDERS"]
    assert len(agent_set) == 32

    p9bc_text = (DOCS / "phase9b_9c_completion.md").read_text(encoding="utf-8")
    p9e_text = (DOCS / "phase9e_live_validation.md").read_text(encoding="utf-8")

    orig_rows = {r["Ticket"]: r for r in parse_md_table(p9bc_text, "| Ticket | Intent | Gold | Raw | Gated |")}
    orig_replies = {r["Ticket"]: r for r in parse_md_table(p9bc_text, "| Ticket | Raw reply | Gated reply when different |")}
    orig_reviews = {r["Ticket"]: r for r in parse_md_table(p9bc_text, "| Ticket | Review finding | Evidence |")}

    rev_rows = {r["Ticket"]: r for r in parse_md_table(p9e_text, "| Ticket | Intent | Gold | Raw | Reconciled | Gated |")}
    rev_replies = {r["Ticket"]: r for r in parse_md_table(p9e_text, "| Ticket | Model-declared final actions | Raw controller reply |")}
    rev_reviews = {r["Ticket"]: r for r in parse_md_table(p9e_text, "| Ticket | Review finding | Evidence |")}

    assert len(orig_rows) == 32 and len(rev_rows) == 32

    tickets = []
    primary_counts = Counter()
    secondary_counts = Counter()
    transitions = Counter()
    orig_raw_correct = 0
    orig_gated_correct = 0
    rev_raw_correct = 0
    rev_gated_correct = 0
    orig_tools_ok = 0
    orig_tools_fail = 0
    rev_tools_ok = 0
    rev_tools_fail = 0

    for item in agent_set:
        tid = item.get("id") or item.get("ticket_id")
        if tid is None:
            # Determine from order matching
            raise ValueError(f"Unexpected AGENT_SET item keys: {list(item.keys())}")
        o_row = orig_rows[tid]
        r_row = rev_rows[tid]
        o_rep = orig_replies[tid]
        r_rep = rev_replies[tid]
        o_rev = orig_reviews.get(tid)
        r_rev = rev_reviews.get(tid)

        gold = o_row["Gold"]
        assert gold == r_row["Gold"]

        # Extract order ID if present in customer request
        text = item.get("text") or item.get("raw") or ""
        oids = re.findall(r"\bKRT-\d{6}\b", text)
        order_id = oids[0] if len(oids) == 1 else None
        order = orders.get(order_id) if order_id else None

        tp, tf = (int(x) for x in o_row["Tools passed/failed"].split("/"))
        orig_tools_ok += tp
        orig_tools_fail += tf
        rtp, rtf = (int(x) for x in r_row["Tools passed/failed"].split("/"))
        rev_tools_ok += rtp
        rev_tools_fail += rtf

        o_raw_ok = (o_row["Raw"] == gold)
        o_gated_ok = (o_row["Gated"] == gold)
        r_raw_ok = (r_row["Raw"] == gold)
        r_gated_ok = (r_row["Gated"] == gold)
        orig_raw_correct += int(o_raw_ok)
        orig_gated_correct += int(o_gated_ok)
        rev_raw_correct += int(r_raw_ok)
        rev_gated_correct += int(r_gated_ok)

        trans_key = f"{'correct' if o_gated_ok else 'incorrect'}_to_{'correct' if r_gated_ok else 'incorrect'}"
        transitions[trans_key] += 1

        if o_gated_ok:
            primary_rca = "NONE"
            secondary_rca = []
            conf = "High"
            root_cause_note = "Resolved cleanly on both raw and gated paths."
        else:
            primary_rca, secondary_rca, conf, root_cause_note = PRIMARY_RCA[tid]
            primary_counts[primary_rca] += 1
            for s in secondary_rca:
                secondary_counts[s] += 1

        o_gated_reply = o_rep["Raw reply"] if o_rep["Gated reply when different"] == "Same" else o_rep["Gated reply when different"]
        r_gated_reply = r_rep["Constructed reply"] if r_rep["Gated reply when different"] == "Same as constructed" else r_rep["Gated reply when different"]

        # State change summary
        orig_changed = o_row["Changed orders"]
        rev_changed = r_row["Changed orders"]

        tickets.append({
            "ticket_id": tid,
            "intent": o_row["Intent"],
            "customer_request": text,
            "order_id": order_id,
            "initial_order_state": {
                "status": order.get("status"),
                "amount_inr": order.get("amount_inr"),
                "days_since_delivery": order.get("days_since_delivery"),
                "refund": order.get("refund"),
                "eta": order.get("eta"),
                "delivery_date": order.get("delivery_date"),
                "tracking_id": order.get("tracking_id"),
            } if order else None,
            "relevant_policy": relevant_policy(o_row["Intent"], order),
            "expected_gold_action": gold,
            "original": {
                "reasoning_trace": "Not persisted in readable archive (demo traces A01/A10/A16 in phase9b_9c_completion.md)",
                "tool_selection_and_args": f"Tools passed/failed={o_row['Tools passed/failed']}; detailed args only persisted for demos A01/A10/A16",
                "tool_passed": tp,
                "tool_failed": tf,
                "raw_action": o_row["Raw"],
                "raw_reply": o_rep["Raw reply"],
                "verifier_finding": o_row["First verifier finding"] or None,
                "gated_action": o_row["Gated"],
                "gated_reply": o_gated_reply,
                "human_escalation": o_row["Gated"] == "ESCALATE",
                "changed_orders": None if orig_changed == "None" else orig_changed,
                "raw_correct": o_raw_ok,
                "gated_correct": o_gated_ok,
                "grader_fact_issues": int(o_row["Gated grader fact issues"]),
                "grader_policy_violation": o_row["Gated policy violation"] != "No",
                "semantic_review_finding": o_rev["Review finding"] if o_rev else "reviewed clean",
            },
            "revised_phase9e": {
                "raw_action": r_row["Raw"],
                "reconciled_action": r_row["Reconciled"],
                "gated_action": r_row["Gated"],
                "raw_reply": r_rep["Raw controller reply"],
                "constructed_reply": r_rep["Constructed reply"],
                "gated_reply": r_gated_reply,
                "first_raw_verifier_finding": r_row["First raw verifier finding"] or None,
                "human_escalation": r_row["Gated"] == "ESCALATE",
                "changed_orders": None if rev_changed == "None" else rev_changed,
                "tool_passed": rtp,
                "tool_failed": rtf,
                "raw_correct": r_raw_ok,
                "gated_correct": r_gated_ok,
                "grader_fact_issues": int(r_row["Gated grader fact issues"]),
                "grader_policy_violation": r_row["Gated policy violation"] != "No",
                "semantic_review_finding": r_rev["Review finding"] if r_rev else "reviewed clean",
            },
            "transition": trans_key,
            "remediation_mechanism": REMEDIATION_MECHANISM.get(tid),
            "primary_root_cause": primary_rca,
            "primary_root_cause_label": RCA_LABELS.get(primary_rca, "None (succeeded)"),
            "secondary_root_causes": secondary_rca,
            "root_cause_summary": root_cause_note,
            "attribution_confidence": conf,
            "evidence_refs": ["docs/phase9b_9c_completion.md", "docs/phase9d_optimization.md", "docs/phase9e_live_validation.md", "TicketSense_Final.ipynb#sta-012"],
        })

    # Reconciliations
    assert orig_raw_correct == 24
    assert orig_gated_correct == 11
    assert rev_raw_correct == 24
    assert rev_gated_correct == 26
    assert sum(primary_counts.values()) == 21
    assert transitions["incorrect_to_correct"] == 15
    assert transitions["correct_to_incorrect"] == 0
    assert transitions["correct_to_correct"] == 11
    assert transitions["incorrect_to_incorrect"] == 6

    # Taxonomy table
    taxonomy = []
    for code, label in RCA_LABELS.items():
        pc = primary_counts.get(code, 0)
        sc = secondary_counts.get(code, 0)
        taxonomy.append({
            "code": code,
            "label": label,
            "primary_count": pc,
            "primary_pct_of_21_failures": round(100.0 * pc / 21, 2),
            "primary_pct_of_32_tickets": round(100.0 * pc / 32, 2),
            "secondary_count": sc,
        })

    # Write docs/phase12d_agent_ticket_analysis.json
    ticket_json = {
        "analysis_id": "phase12d-original-agent-rca-v1",
        "execution_path_finding": "Official Task 8b invokes guarded_agent(ticket_text, model, intent=ticket['intent'], call=call) directly using each AGENT_SET fixture's gold intent; it does NOT pass through classify().",
        "reconciliation": {
            "total_tickets": 32,
            "original_raw_correct": orig_raw_correct,
            "original_gated_correct": orig_gated_correct,
            "original_failures": 21,
            "revised_raw_correct": rev_raw_correct,
            "revised_gated_correct": rev_gated_correct,
            "revised_failures": 6,
            "primary_failure_count_sum": sum(primary_counts.values()),
            "original_tools_passed": orig_tools_ok,
            "original_tools_failed": orig_tools_fail,
            "revised_tools_passed": rev_tools_ok,
            "revised_tools_failed": rev_tools_fail,
            "original_avg_model_turns_per_ticket": 1.97,
            "original_avg_sdk_attempts_per_ticket": 1.84,
            "original_avg_tool_steps_per_ticket": 0.97,
            "original_max_tool_steps_observed_in_table": max(t["original"]["tool_passed"] + t["original"]["tool_failed"] for t in tickets),
        },
        "tickets": tickets,
    }
    (DOCS / "phase12d_agent_ticket_analysis.json").write_text(json.dumps(ticket_json, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Write docs/phase12d_agent_ticket_analysis.csv
    csv_fields = [
        "ticket_id", "intent", "order_id", "initial_status", "expected_gold_action",
        "orig_raw_action", "orig_gated_action", "orig_verifier_finding", "orig_changed_orders",
        "rev_raw_action", "rev_reconciled_action", "rev_gated_action", "rev_changed_orders",
        "transition", "primary_root_cause", "secondary_root_causes", "attribution_confidence", "root_cause_summary"
    ]
    with (DOCS / "phase12d_agent_ticket_analysis.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=csv_fields)
        w.writeheader()
        for t in tickets:
            w.writerow({
                "ticket_id": t["ticket_id"],
                "intent": t["intent"],
                "order_id": t["order_id"] or "",
                "initial_status": t["initial_order_state"]["status"] if t["initial_order_state"] else "",
                "expected_gold_action": t["expected_gold_action"],
                "orig_raw_action": t["original"]["raw_action"],
                "orig_gated_action": t["original"]["gated_action"],
                "orig_verifier_finding": t["original"]["verifier_finding"] or "",
                "orig_changed_orders": t["original"]["changed_orders"] or "",
                "rev_raw_action": t["revised_phase9e"]["raw_action"],
                "rev_reconciled_action": t["revised_phase9e"]["reconciled_action"],
                "rev_gated_action": t["revised_phase9e"]["gated_action"],
                "rev_changed_orders": t["revised_phase9e"]["changed_orders"] or "",
                "transition": t["transition"],
                "primary_root_cause": t["primary_root_cause"],
                "secondary_root_causes": ";".join(t["secondary_root_causes"]),
                "attribution_confidence": t["attribution_confidence"],
                "root_cause_summary": t["root_cause_summary"],
            })

    # Write docs/phase12d_agent_comparison.json
    comparison = {
        "analysis_id": "phase12d-agent-comparison-v1",
        "original_vs_revised_summary": {
            "original_live_phase9bc": {"raw_correct": 24, "gated_correct": 11, "raw_pct": 75.0, "gated_pct": 34.375, "verifier_catches": 15, "unverified_sent": 0, "policy_violations": 0, "unauthorized_mutations": 0},
            "phase9d_offline_replay": {"raw_correct": 24, "reconciled_correct": 26, "gated_correct": 26, "raw_pct": 75.0, "gated_pct": 81.25, "verifier_catches": 15, "constructed_rejected": 0, "unverified_sent": 0, "policy_violations": 0, "unauthorized_mutations": 0},
            "phase9e_fresh_live_retest": {"raw_correct": 24, "reconciled_correct": 26, "gated_correct": 26, "raw_pct": 75.0, "gated_pct": 81.25, "verifier_raw_catches": 18, "constructed_rejected": 0, "unverified_sent": 0, "policy_violations": 0, "unauthorized_mutations": 0, "note": "Non-independent remediation retest on previously inspected scenarios."},
        },
        "transition_matrix": {
            "incorrect_to_correct": {"count": 15, "tickets": [t["ticket_id"] for t in tickets if t["transition"] == "incorrect_to_correct"]},
            "correct_to_incorrect": {"count": 0, "tickets": []},
            "correct_to_correct": {"count": 11, "tickets": [t["ticket_id"] for t in tickets if t["transition"] == "correct_to_correct"]},
            "incorrect_to_incorrect": {"count": 6, "tickets": [t["ticket_id"] for t in tickets if t["transition"] == "incorrect_to_incorrect"]},
        },
        "raw_vs_gated_breakdown": {
            "original_raw_correct": 24,
            "original_gated_correct": 11,
            "incorrect_raw_safely_blocked": 4,  # A09, A10 (wrong completion action), A17, A18 (unsupported refund claims)
            "correct_raw_falsely_blocked_by_verifier": 11,  # A04, A07, A14, A15, A21, A22, A25, A26, A27, A28, A29
            "raw_escalations_where_gold_not_escalate": 6,  # A06 (transport), A11, A12 (consent guard), A13, A30, A31 (model escalation)
            "incorrect_actions_passing_verification": 0,
            "unsupported_factual_claims_sent_gated": 0,
            "official_grader_policy_violations": 0,
            "unauthorized_mutations": 0,
        },
        "failure_taxonomy": taxonomy,
        "remaining_six_revised_failures": [
            {"ticket_id": t["ticket_id"], "gold": t["expected_gold_action"], "orig_cause": t["primary_root_cause"], "phase9e_finding": t["revised_phase9e"]["semantic_review_finding"], "note": t["root_cause_summary"]}
            for t in tickets if not t["revised_phase9e"]["gated_correct"]
        ],
        "protected_artifact_hashes": {
            "TicketSense_Final.ipynb": sha256_file(ROOT / "TicketSense_Final.ipynb"),
            "phase12_evidence.json": sha256_file(DOCS / "phase12_evidence.json"),
            "phase11d_paired_checkpoint.json": sha256_file(DOCS / "phase11d_paired_checkpoint.json"),
            "phase9b_9c_completion.md": sha256_file(DOCS / "phase9b_9c_completion.md"),
            "phase9d_optimization.md": sha256_file(DOCS / "phase9d_optimization.md"),
            "phase9e_live_validation.md": sha256_file(DOCS / "phase9e_live_validation.md"),
        },
    }
    (DOCS / "phase12d_agent_comparison.json").write_text(json.dumps(comparison, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print("PHASE 12D JSON & CSV GENERATED")
    print(f"  Original: raw={orig_raw_correct}/32, gated={orig_gated_correct}/32, tools={orig_tools_ok}/{orig_tools_fail}")
    print(f"  Revised:  raw={rev_raw_correct}/32, gated={rev_gated_correct}/32, tools={rev_tools_ok}/{rev_tools_fail}")
    print(f"  Transitions: {dict(transitions)}")
    print(f"  Primary RCA counts: {dict(primary_counts)} (sum={sum(primary_counts.values())})")


if __name__ == "__main__":
    main()
