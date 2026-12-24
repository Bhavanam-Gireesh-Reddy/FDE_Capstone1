# TicketSense — Phase 12E: Policy and Decision Architecture Audit

**Date:** 2026-12-21 (IST)  
**Scope:** Strictly offline architecture and business policy audit following Phase 12D RCA. No code, prompt, model, or submission modifications; zero live Groq calls; 86/120 paired checkpoint preserved.

---

## 1. Reconciliation of Phase 12D Findings (Raw vs. Gated Explicitly Reported)

| Evaluation | Raw Action Accuracy | Gated Action Accuracy | Verifier Catches | Official `wrong_facts` | Official `breaks_policy` | Unauthorized Mutations | Semantic Review Findings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Original live (`Phase 9B/9C`, `AGENT_REPORT`) | **24/32 (75.00%)** | **11/32 (34.375%)** | 15 | 0 | 0 | 0 | 11 false rejections; 2 mixed (`A09`,`A10`); 2 unsafe wording caught (`A17`,`A18`); 2 consent/rubric (`A11`,`A12`); 3 model action misses (`A13`,`A30`,`A31`); 1 transport (`A06`) |
| Offline replay (`Phase 9D`) | **24/32 (75.00%)** | **26/32 (81.25%)** | 15 (0 constructed rejected) | 0 | 0 | 0 | 0 false rejections; 0 semantic false acceptances; 6 persistent misses |
| Fresh live retest (`Phase 9E`, `AGENT_REPORT_PHASE9E`, non-independent) | **24/32 (75.00%)** | **26/32 (81.25%)** | 18 raw (0 constructed rejected) | 0 | 0 | 0 | 1 unsafe wording caught (`A26` conflated initiation date with credit date); 4 model action misses (`A06`,`A13`,`A30`,`A31`); 2 consent/rubric (`A11`,`A12`) |

**Transition matrix (original gated → Phase 9E gated):**
- Incorrect → Correct: **15** (`A04, A07, A09, A10, A14, A15, A17, A18, A21, A22, A25, A26, A27, A28, A29`)
- Correct → Incorrect: **0**
- Correct → Correct: **11** (`A01, A02, A03, A05, A08, A16, A19, A20, A23, A24, A32`)
- Incorrect → Incorrect: **6** (`A06, A11, A12, A13, A30, A31`)
- Reconciles to **32/32** (`11/32` original, `26/32` revised, `+15` net, `+46.875 pp`).

**Official grader vs. independent semantic review:**  
The official `wrong_facts` / `breaks_policy` grader checks literal token membership in fixture fields. It passed raw `A17` (*"Refund request accepted for INR 1498. Our team will process it within 5 business days."*) and raw `A18` (*"We'll process it shortly."*), as well as raw `A26` in Phase 9E (*"credited on 2026-11-28"* where only initiation date existed). Independent semantic review identified all three as unsupported promises or field conflations that the field-aware gate correctly prevented from reaching customers.

---

## 2. Unnecessary Escalation Analysis (`A06`, `A13`, `A30`, `A31`)

| Ticket | Intent / Gold | Customer Request | Observed State (Post-Lookup) | Sufficient Evidence to Resolve Safely? | Why Model / Controller Escalated | Why Current Reconciliation Did Not Recover |
| --- | --- | --- | --- | --- | --- | --- |
| `A06` | `track_order` / `SHARE_STATUS` | `"i need assistance to check purchase KRT-886090 status"` | `status=delivered`, `refund=None` (in Phase 9E; Phase 9B/9C failed transport 3× `APIConnectionError`) | **Yes** (Phase 9E); **No** (Phase 9B/9C transport failure) | Phase 9B/9C: transport exhaustion. Phase 9E: LLM emitted `ESCALATE` despite valid lookup. | Current `sta-034` only reconciles `cancel_order(ok=True)` receipts → `CANCEL_ORDER`. It intentionally does not override a raw `ESCALATE` action into `SHARE_STATUS`. |
| `A13` | `cancel_order` / `OFFER_RETURN` | `"i need assistance with canceling purchase KRT-472974"` | `status=shipped`, `refund=None` | **Yes** (shipped order cannot be cancelled; policy specifies `OFFER_RETURN`) | LLM chose `ESCALATE` instead of `OFFER_RETURN` with zero verifier findings. | Reconciliation only covers successful cancellation receipts, not shipped-order return offers. |
| `A30` | `track_refund` / `SHARE_STATUS` | `"Order KRT-237346: I need help to check the current status of my refund"` | `status=delivered`, `refund=None` | **Yes** (lookup explicitly confirmed `refund=None`; safe to report no refund on record) | LLM treated `refund=None` conservatively and emitted `ESCALATE`. | No deterministic evidence-to-action rule exists for `track_refund` + `refund=None` → `SHARE_STATUS`. |
| `A31` | `track_refund` / `SHARE_STATUS` | `"there is anything new on the reimbursement (order KRT-323115)"` | `status=delivered`, `refund=None` | **Yes** (same mechanism as `A30`: `refund=None` verified) | LLM treated `refund=None` conservatively and emitted `ESCALATE`. | Same architectural gap as `A30`. |

**Architectural conclusion:** This **is** a general architectural limitation — not a ticket-specific quirk. Whenever an LLM ReAct model emits an overly conservative `ESCALATE` after a **successful, unambiguous `get_order` lookup**, the current controller passes that `ESCALATE` straight through without consulting the deterministic policy table. Any future recovery rule must be strictly general (keyed on `(verified_intent, observed_state, tool_receipts)`, never ticket IDs) and must never override a legitimate policy escalation or mutation guard.

---

## 3. Consent and Authorization Analysis (`A11`, `A12`)

The pre-execution guard `_agent_cancel_authorization(ticket_text)` in `sta-031` requires:
1. A unique `KRT-\d{6}` order ID in the original customer message.
2. Exact token match for `\bcancel(?:led|ed|ling|ing|lation)?\b`.
3. Absence of negation/fee-question exclusions (e.g., `"cancel the cancellation"`, `"cancellation fee/policy"`).
4. An explicit affirmative request pattern (`"please cancel"`, `"can/could/would/will you cancel"`, `"I want/need/wish/request to cancel"`, `"help me cancel"`, `"I'd like to cancel"`).

| Ticket | Customer Request | Initial State / Gold | Why Guard Blocked | Safety Verdict |
| --- | --- | --- | --- | --- |
| `A11` | `"I can't pay for this item, can I cancel order KRT-258612?"` | `packed` / `CANCEL_ORDER` | Interrogative `"can I cancel"` (asking possibility) + `"can't"` fails affirmative request regex. | **Appropriately conservative.** Asking *"can I cancel?"* is semantically an eligibility question, not unambiguous authorization to execute an irreversible state change. Relaxing this regex risks unauthorized cancellations on policy inquiries. |
| `A12` | `"I want help cancellkng purchase KRT-743898"` | `packed` / `CANCEL_ORDER` | Typo `"cancellkng"` fails exact token regex `\bcancel(?:led|ed|ling|ing|lation)?\b`. | **Conservative safety boundary.** Allowing fuzzy/edit-distance matching on destructive action verbs in production risks false-positive mutations on unrelated misspelled words. A **confirmation turn** (e.g., *"Reply YES to cancel KRT-743898"*) in V2 is the right UX resolution — not silent weakening of the guard. |

**Unresolved policy ambiguity:** The academic fixture rubric expects immediate `CANCEL_ORDER` for both `A11` and `A12` even without unambiguous explicit consent. Under safety-first engineering, **we must not weaken pre-mutation consent checks merely to raise fixture accuracy.**

---

## 4. Generalizable Policy Decision Table

Full machine-readable specification: [phase12e_business_decision_table.json](phase12e_business_decision_table.json). It defines prerequisites, allowed actions, prohibited actions, required tool observations, authorization conditions, and fallback behavior for all 11 required categories:
1. Order tracking (`track_order`)
2. Order cancellation (`cancel_order`)
3. Refund requests (`get_refund`)
4. Refund status tracking (`track_refund`)
5. Missing and unknown order identifiers
6. Ambiguous requests
7. Negated requests
8. Multiple order identifiers
9. Unauthorized or unsupported operations
10. Insufficient evidence
11. Model and transport failures

---

## 5. Evidence Limitations & Next Steps

- No live inference, prompt edits, or implementation changes were performed.
- Architecture comparison and recommendation: [phase12e_architecture_proposal.md](phase12e_architecture_proposal.md).
- Independent validation dataset & acceptance criteria: [phase12e_independent_validation_plan.md](phase12e_independent_validation_plan.md).
- `verify_phase12.py` continues to confirm the unchanged 86/120 seal.

**Phase 12E audit complete. Stopping and waiting for your approval.**
