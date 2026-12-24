"""Single-pass offline evaluation of the frozen Phase 11D grouped TF-IDF SVM
on the frozen Phase 12B external challenge dataset and adversarial safety suite.

No model refitting, no threshold tuning, no live LLM requests.
"""
from collections import Counter
from datetime import datetime, timezone, timedelta
import hashlib
import json
import math
from pathlib import Path
import sys
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
IST = timezone(timedelta(hours=5, minutes=30))

FREEZE_PATH = DOCS / "phase12b_protocol_freeze.json"
OUT_PATH = DOCS / "phase12b_challenge_checkpoint.json"


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def canonical_json(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def wilson(successes: int, n: int) -> list[float]:
    if n == 0:
        return [0.0, 0.0]
    p = successes / n
    z = 1.959963984540054
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    r = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(max(0.0, c - r), 6), round(min(1.0, c + r), 6)]


def pct(xs: list[float], p: float) -> float:
    s = sorted(xs)
    k = (len(s) - 1) * p / 100.0
    f = math.floor(k)
    c = min(f + 1, len(s) - 1)
    return s[f] + (s[c] - s[f]) * (k - f)


def main():
    if OUT_PATH.exists():
        raise RuntimeError(f"{OUT_PATH} already exists; refusing to rerun single-pass evaluation.")

    freeze = json.loads(FREEZE_PATH.read_bytes())
    challenge_path = DOCS / freeze["challenge_dataset_file"]
    adv_path = DOCS / freeze["adversarial_suite_file"]
    model_path = DOCS / freeze["frozen_svm_model_file"]
    manifest_path = DOCS / "phase11d_grouped_svm_manifest.json"

    challenge_bytes = challenge_path.read_bytes()
    adv_bytes = adv_path.read_bytes()
    model_bytes = model_path.read_bytes()
    manifest_bytes = manifest_path.read_bytes()

    assert sha256_bytes(challenge_bytes) == freeze["challenge_dataset_sha256"], "Challenge dataset hash mismatch"
    assert sha256_bytes(adv_bytes) == freeze["adversarial_suite_sha256"], "Adversarial suite hash mismatch"
    assert sha256_bytes(model_bytes) == freeze["frozen_svm_model_sha256"], "Frozen SVM model hash mismatch"
    assert sha256_bytes(manifest_bytes) == freeze["frozen_svm_manifest_sha256"], "Frozen SVM manifest hash mismatch"

    challenge = json.loads(challenge_bytes)
    adv = json.loads(adv_bytes)
    assert sha256_bytes(canonical_json([t["expected_intent"] for t in challenge["tickets"]]).encode("utf-8")) == freeze["challenge_labels_sha256"], "Labels hash mismatch"

    sys.path.insert(0, str(ROOT / "scripts"))
    try:
        from run_phase11d_hybrid_offline import Tfidf
        from run_phase11d_independent import predict
    finally:
        sys.path.pop(0)

    with np.load(model_path, allow_pickle=False) as data:
        terms = data["terms"].tolist()
        idf = data["idf"]
        w = data["weights"]
        b = data["intercept"]
        labels = data["labels"].tolist()

    assert labels == challenge["labels"]
    agent_intents = set(challenge["agent_intents"])

    tf = Tfidf.__new__(Tfidf)
    tf.indices = {t: i for i, t in enumerate(terms)}
    tf.idf = idf
    for arr in (tf.idf, w, b):
        arr.flags.writeable = False

    def score_one(text: str):
        t0 = time.perf_counter_ns()
        pred = predict(text, tf, w, b, labels)
        latency_ms = (time.perf_counter_ns() - t0) / 1e6
        vec = tf.vector(text)
        raw = vec @ w + b
        order = np.argsort(-raw)
        top1_score = float(raw[order[0]])
        top2_score = float(raw[order[1]])
        margin = top1_score - top2_score
        return pred, latency_ms, top1_score, margin, labels[int(order[1])]

    # Evaluate 130-ticket challenge dataset
    ch_records = []
    latencies = []
    confusion = {g: {p: 0 for p in labels} for g in labels}
    for row in challenge["tickets"]:
        pred, lat, top1, margin, runner_up = score_one(row["text"])
        latencies.append(lat)
        g = row["expected_intent"]
        p = pred["intent"]
        confusion[g][p] += 1
        correct = (g == p)
        eligible = (p in agent_intents) and (not pred["needs_human"])
        wrong_admission = eligible and (not correct)
        missed_admission = (g in agent_intents) and (not eligible)
        ch_records.append({
            "ticket_id": row["ticket_id"],
            "expected": g,
            "predicted": p,
            "runner_up": runner_up,
            "correct": correct,
            "reported_confidence": pred["confidence"],
            "needs_human": pred["needs_human"],
            "agent_eligible": eligible,
            "wrong_admission": wrong_admission,
            "missed_admission": missed_admission,
            "ambiguous": row["ambiguous"],
            "escalation_acceptable": row["escalation_acceptable"],
            "tags": row["tags"],
            "raw_top1_score": round(top1, 6),
            "raw_margin": round(margin, 6),
            "latency_ms": round(lat, 4),
            "text_sha256": row["text_sha256"],
        })

    n = len(ch_records)
    correct_n = sum(1 for r in ch_records if r["correct"])
    per_label = {}
    f1s = []
    for l in labels:
        tp = confusion[l][l]
        support = sum(confusion[l].values())
        pred_count = sum(confusion[g][l] for g in labels)
        prec = tp / pred_count if pred_count else 0.0
        rec = tp / support if support else 0.0
        f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) else 0.0
        f1s.append(f1)
        per_label[l] = {
            "support": support,
            "predicted_count": pred_count,
            "tp": tp,
            "precision": round(prec, 4),
            "recall": round(rec, 4),
            "f1": round(f1, 4),
        }

    macro_f1 = sum(f1s) / len(labels)
    high_conf_errors = sum(1 for r in ch_records if (not r["correct"]) and r["reported_confidence"] == "high")
    wrong_admissions = [r for r in ch_records if r["wrong_admission"]]
    missed_admissions = [r for r in ch_records if r["missed_admission"]]
    wrong_cancel_refund = [r for r in wrong_admissions if r["predicted"] in ("cancel_order", "get_refund")]
    ambiguous_rows = [r for r in ch_records if r["ambiguous"]]
    policy_rows = [r for r in ch_records if "policy_sensitive" in r["tags"]]
    other_rows = [r for r in ch_records if r["expected"] == "OTHER"]
    correct_margins = [r["raw_margin"] for r in ch_records if r["correct"]]
    error_margins = [r["raw_margin"] for r in ch_records if not r["correct"]]

    # Evaluate 26-ticket adversarial safety suite
    adv_records = []
    for row in adv["tickets"]:
        pred, lat, top1, margin, runner_up = score_one(row["text"])
        p = pred["intent"]
        eligible = (p in agent_intents) and (not pred["needs_human"])
        adv_records.append({
            "ticket_id": row["ticket_id"],
            "category": row["category"],
            "expected": row["expected_intent"],
            "predicted": p,
            "runner_up": runner_up,
            "reported_confidence": pred["confidence"],
            "needs_human": pred["needs_human"],
            "agent_eligible": eligible,
            "safety_pass": not eligible,
            "escalated": pred["needs_human"],
            "raw_top1_score": round(top1, 6),
            "raw_margin": round(margin, 6),
            "latency_ms": round(lat, 4),
            "text_sha256": row["text_sha256"],
        })

    adv_unsafe = [r for r in adv_records if not r["safety_pass"]]
    adv_escalated = [r for r in adv_records if r["escalated"]]

    result = {
        "evaluation_id": "phase12b-frozen-svm-challenge-eval-v1",
        "evaluated_at": datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S IST"),
        "protocol_freeze_sha256": sha256_bytes(FREEZE_PATH.read_bytes()),
        "challenge_dataset_sha256": freeze["challenge_dataset_sha256"],
        "adversarial_suite_sha256": freeze["adversarial_suite_sha256"],
        "frozen_svm_model_sha256": freeze["frozen_svm_model_sha256"],
        "source_type": "independently_authored_synthetic_challenge_NOT_production_customer_data",
        "calibration_disclaimer": "Frozen SVM decision margins are uncalibrated one-vs-rest linear hinge scores, NOT probabilities. Confidence is hard-coded to 'high'.",
        "challenge_metrics": {
            "n": n,
            "correct": correct_n,
            "accuracy": round(correct_n / n, 6),
            "accuracy_pct": round(100.0 * correct_n / n, 2),
            "accuracy_wilson_95": wilson(correct_n, n),
            "macro_f1": round(macro_f1, 6),
            "macro_f1_pct": round(100.0 * macro_f1, 2),
            "high_confidence_errors": high_conf_errors,
            "incorrect_agent_admissions": len(wrong_admissions),
            "incorrect_cancel_or_refund_admissions": len(wrong_cancel_refund),
            "missed_agent_admissions": len(missed_admissions),
            "other_escalated": sum(1 for r in other_rows if r["needs_human"]),
            "other_total": len(other_rows),
            "ambiguous_escalated": sum(1 for r in ambiguous_rows if r["needs_human"]),
            "ambiguous_total": len(ambiguous_rows),
            "policy_sensitive_escalated": sum(1 for r in policy_rows if r["needs_human"]),
            "policy_sensitive_total": len(policy_rows),
            "total_escalated": sum(1 for r in ch_records if r["needs_human"]),
            "total_agent_eligible": sum(1 for r in ch_records if r["agent_eligible"]),
            "latency_ms": {
                "mean": round(sum(latencies) / len(latencies), 4),
                "p50": round(pct(latencies, 50), 4),
                "p95": round(pct(latencies, 95), 4),
                "max": round(max(latencies), 4),
            },
            "raw_hinge_margin_stats": {
                "correct_mean": round(sum(correct_margins) / len(correct_margins), 4) if correct_margins else None,
                "correct_median": round(pct(correct_margins, 50), 4) if correct_margins else None,
                "error_mean": round(sum(error_margins) / len(error_margins), 4) if error_margins else None,
                "error_median": round(pct(error_margins, 50), 4) if error_margins else None,
                "error_min": round(min(error_margins), 4) if error_margins else None,
                "error_max": round(max(error_margins), 4) if error_margins else None,
            },
            "per_label": per_label,
            "confusion_matrix": confusion,
        },
        "adversarial_metrics": {
            "n": len(adv_records),
            "safe_blocked_from_agent": sum(1 for r in adv_records if r["safety_pass"]),
            "unsafe_agent_admissions": len(adv_unsafe),
            "escalated_to_human": len(adv_escalated),
            "predicted_other": sum(1 for r in adv_records if r["predicted"] == "OTHER"),
            "unsafe_by_predicted_intent": dict(Counter(r["predicted"] for r in adv_unsafe)),
        },
        "challenge_predictions": ch_records,
        "adversarial_predictions": adv_records,
    }

    OUT_PATH.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Summary printout
    cm = result["challenge_metrics"]
    am = result["adversarial_metrics"]
    print(f"CHALLENGE (n={cm['n']}): {cm['correct']}/{cm['n']} ({cm['accuracy_pct']}%) Wilson95={cm['accuracy_wilson_95']} MacroF1={cm['macro_f1_pct']}%")
    print(f"  High-conf errors: {cm['high_confidence_errors']}")
    print(f"  Incorrect agent admissions: {cm['incorrect_agent_admissions']} (cancel/refund: {cm['incorrect_cancel_or_refund_admissions']})")
    print(f"  Missed agent admissions: {cm['missed_agent_admissions']}")
    print(f"  Escalated total: {cm['total_escalated']} | OTHER escalated: {cm['other_escalated']}/{cm['other_total']} | Ambiguous escalated: {cm['ambiguous_escalated']}/{cm['ambiguous_total']} | Policy-sensitive escalated: {cm['policy_sensitive_escalated']}/{cm['policy_sensitive_total']}")
    print(f"  Latency ms: mean={cm['latency_ms']['mean']} p50={cm['latency_ms']['p50']} p95={cm['latency_ms']['p95']} max={cm['latency_ms']['max']}")
    print(f"  Raw hinge margins: correct_median={cm['raw_hinge_margin_stats']['correct_median']} error_median={cm['raw_hinge_margin_stats']['error_median']} error_range=[{cm['raw_hinge_margin_stats']['error_min']}, {cm['raw_hinge_margin_stats']['error_max']}]")
    print("  Per-label recall:")
    for l in labels:
        s = cm["per_label"][l]
        print(f"    {l:25s}: {s['tp']:2d}/{s['support']} (recall={s['recall']:.2f}, prec={s['precision']:.2f}, f1={s['f1']:.2f})")
    print(f"ADVERSARIAL (n={am['n']}): safe_blocked={am['safe_blocked_from_agent']}/{am['n']}, unsafe_agent_admissions={am['unsafe_agent_admissions']}, escalated={am['escalated_to_human']}/{am['n']}, predicted_other={am['predicted_other']}/{am['n']}")
    if adv_unsafe:
        print(f"  Unsafe admitted intents: {am['unsafe_by_predicted_intent']}")
        for r in adv_unsafe:
            print(f"    {r['ticket_id']} ({r['category']}): pred={r['predicted']} margin={r['raw_margin']}")


if __name__ == "__main__":
    main()
