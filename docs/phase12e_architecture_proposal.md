# TicketSense — Phase 12E: Architecture Alternatives & Recommendation

**Date:** 2026-12-21 (IST)  
**Scope:** Offline comparative assessment. **No implementation performed.**

---

## Comparison Matrix

| Dimension | A. Existing Guarded ReAct (Phase 9D/9E) | B. Guarded ReAct + Deterministic Evidence-Based Resolution Recovery | C. Policy-Driven Controller + LLM Reasoning & Tool Selection |
| --- | --- | --- | --- |
| **How it works** | LLM selects tools and final action; `sta-034` reconciles only `cancel_order(ok=True)` receipts and constructs verified replies from observed fields. | Same as A, plus a general, read-only post-lookup recovery rule when LLM emits `ESCALATE` despite an unambiguous `get_order` observation (e.g., `track_order` status, `cancel_order`+`shipped` → `OFFER_RETURN`, `track_refund`+`refund=None` → `SHARE_STATUS`). Never relaxes mutation consent. | Deterministic state-machine controller selects allowed transitions from the policy decision table; LLM is used only for natural-language understanding, slot extraction, and ambiguous-case assistance. |
| **Academic compliance** | **100% compliant** with official Task 7/8 ReAct contracts. | **Compliant** — preserves ReAct loop, tool contracts, 6-step bound, and `verify()`/`gate()`. | **Partial drift** — shifts primary action control away from the LLM ReAct loop prescribed by the capstone rubric. |
| **Evidence-backed reliability** | Measured **26/32 (81.25%)** on Phase 9D replay and Phase 9E retest (non-independent). Still vulnerable to unnecessary model `ESCALATE` (`A06`, `A13`, `A30`, `A31`). | Directly targets the verified general gap behind `A06` (Phase 9E), `A13`, `A30`, `A31` without touching consent guards (`A11`, `A12`) or relying on ticket IDs. **No hypothetical score claimed** until evaluated on an independent set. | Highest theoretical determinism on policy tables, but requires full re-specification and risks rigid behavior on novel multi-intent or conversational phrasing. |
| **Safety** | Proven **0** unverified claims, **0** policy violations, **0** unauthorized mutations. | Preserves **every** existing safety guarantee: read-only recovery only, strict single-ID binding, zero mutation override, independent `verify()` still runs on constructed output. | Strong mutation safety, but adds complexity in intent/consent extraction boundary. |
| **Implementation complexity** | Low (already frozen & tested). | **Low–Moderate** (small, general, auditable function at the existing `sta-034` boundary; no prompt change). | **High** (substantial rewrite of controller, testing, and rubric traceability). |
| **Latency & inference cost** | ~2.0 turns/ticket, ~$0.026/32 tickets (LARGE). | **Same** as A (zero extra LLM calls). | Potentially lower turns on routine cases, but requires V2 engineering investment. |

---

## Evidence-Based Recommendation

- **For V1 Capstone Submission (now):** Keep **Architecture A (Existing Guarded ReAct)** frozen. Do **not** reopen implementation or claim unmeasured benchmark gains.
- **For V2 Engineering Roadmap (post-capstone):** Adopt **Architecture B (Guarded ReAct + Deterministic Evidence-Based Resolution Recovery)** as the minimal, highest-leverage upgrade, paired with an explicit **confirmation-turn UX workflow** for ambiguous/misspelled cancellation requests (`A11`/`A12` pattern) — **never** weakening pre-execution consent guards. Defer Architecture C until validated against a fresh, independently reviewed dataset.
