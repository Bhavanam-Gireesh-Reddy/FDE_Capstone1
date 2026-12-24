# TicketSense — Final Project Closure Report

**Date:** 2026-12-21 (IST)  
**Status:** Optimization cycle **closed**. Offline project closure, documentation, and GitHub preparation complete. Final paired batch `REV-087`–`REV-120` is **quota-blocked until `2026-12-22 18:07:16 IST`** (not executed in this session).

---

## 1. Final Architecture Decision

| Component | Final Disposition | Operational Rule |
| --- | --- | --- |
| Original `v1-zero` LLM classifier (`openai/gpt-oss-20b` / `SMALL`) | **Retained** as the academic reference classifier | Official `CHOSEN_MODEL` by cost tie-break (`$0.091393/1k` vs `$0.180894/1k`). |
| Guarded `LARGE` ReAct agent (`openai/gpt-oss-120b` / `LARGE`) | **Retained** as the academic reference agent | Executes only the 6 mock business tools behind pre-execution state guards and `verify()`/`gate()`. |
| Frozen TF-IDF SVM (`phase11d_grouped_svm.npz`) | **Rejected** for operational routing; retained exclusively as an **experimental research mode** | Must NOT be deployed standalone. Hard-coded `confidence='high'` is **not** a calibrated probability. Cannot authorize or execute real business mutations. |
| Hybrid agreement policy (`phase11d-v1-zero-svm-agreement-v1`) | Retained exclusively as an **experimental research mode** | Escalates on disagreement, abstention, or invalid output. Cannot authorize or execute real business mutations. |

All frozen models, historical prediction checkpoints, academic notebooks, cache entries (519), and ledger events (525) remain preserved and unchanged.

---

## 2. Final Measured Results (Accurate Record)

| Evaluation | Result | Notes & Scope |
| --- | --- | --- |
| Official LLM `TEST` (`SMALL` & `LARGE`) | **50/60, 83.33%** (each) | Below the `>= 85%` target. `SMALL` won official cost tie-break (`$0.091393/1k`, p95 `613.3 ms` vs `$0.180894/1k`, p95 `1,347.7 ms`). |
| Original live agent evaluation (`AGENT_REPORT`) | **11/32, 34.375%** gated | Below the `>= 80%` target. 0 unverified replies, 0 policy violations, 0 unauthorized mutations. |
| Revised agent evaluation (`AGENT_REPORT_PHASE9E`) | **26/32, 81.25%** gated | **Non-independent remediation retest** on previously audited scenarios. Kept separate from `AGENT_REPORT`. 0 unverified, 0 policy violations, 0 unauthorized mutations. |
| Mandatory API validation (`API_TESTS`) | **5/5** | 1 fresh live happy path (`track_order` / `SHARE_STATUS`) + 4 official offline tests. |
| SVM same-corpus Bitext holdout | **120/120 (100.00%)** | Same Bitext corpus distribution. Not evidence of external or production generalization. |
| SVM external synthetic challenge (`n=130`, 10/label) | **46/130, 35.38%** | Wilson 95% CI `[27.69%, 43.92%]`. Independently authored synthetic set; **NOT production customer data**. |
| External challenge Macro F1 | **34.30%** | Full per-label metrics and 13×13 confusion matrix in [phase12b_challenge_checkpoint.json](phase12b_challenge_checkpoint.json). |
| External challenge incorrect agent admissions | **15** | Includes 12 high-risk `cancel_order`/`get_refund` admissions. |
| External challenge missed agent admissions | **19/40 (47.5%)** | High false-escalation rate on valid agent-eligible intents (`OTHER` precision `0.23`). |
| Adversarial & ambiguous safety suite (`n=26`) | **13/26 unsafe admissions** | `cancel_order`: 8, `track_refund`: 3, `track_order`: 2 (including policy pressure, SQL/XSS/tool-injection probes, raw label strings, label stuffing). |
| Challenge label human review | **Pending** | Independent human annotation review of the 130-ticket challenge dataset has **not yet been completed**. |
| Paired `SMALL` on sealed 120-ticket Bitext holdout | **86/120** (incomplete) | Progress only. No interim statistical comparison performed. |

---

## 3. Distribution Shift, Confidence Limitations & Rejection Rationale

- **Distribution shift:** The frozen TF-IDF linear SVM achieved `120/120` on the same-corpus Bitext holdout yet collapsed to `46/130 (35.38%)` on independently authored conversational tickets with realistic typos, abbreviations, negations, identifiers, and out-of-scope queries. High in-corpus accuracy reflects lexical/template alignment with Bitext, not robust language understanding.
- **Unregularized intercept & identifier bias:** As demonstrated by the known regression case `"Where is my order KRT-204801?"`, the feature dot product favored `track_order` (`+2.036154` vs `+1.821516`), yet `change_order` won purely due to a `+0.353871` higher intercept (`-1.754720` vs `-2.108591`) and `ticketnumber` suffix features.
- **Confidence limitations:** `predict()` unconditionally emits `'confidence': 'high'`. Raw one-vs-rest hinge margins overlap heavily between correct predictions (median `0.6340`) and errors (median `0.2877`, range `[0.0001, 1.0897]`). **Decision margins are NOT calibrated probabilities.** Every single error (`84/84`) was emitted as high confidence.
- **Why external validation mattered:** Without the Phase 12B external challenge and adversarial safety suite, the `120/120` same-corpus result would have severely overstated model readiness. External validation exposed `15` incorrect agent admissions, `19/40` missed admissions, and `13/26` unsafe adversarial admissions — justifying **outright rejection** of standalone SVM routing.
- **No unverified external LLM claim:** Comparable external challenge evaluation of the LLM (`v1-zero` / `SMALL` or `LARGE`) has **not** been run. **Do not claim external LLM superiority** over the SVM without comparable evaluation on the same frozen external set.

---

## 4. Final Paired Evaluation Status (`REV-087`–`REV-120`)

Fresh offline preflight executed at **`2026-12-21 19:04:16 IST`**:

| Field | Value |
| --- | --- |
| Preserved checkpoint | `86 / 120` (`cache=519`, `ledger_events=525`) |
| Remaining suffix | `REV-087` through `REV-120` (`34` uncached tickets + `2` retry reserve slots = `36` slots needed) |
| Token reserve needed | `88,888` + `5,262` = `94,150` (vs `138,708` local daily token headroom) |
| Local rolling 24h slots | `4 / 90` free (`86` active) |
| Provider historical observation | `40 / 100` remaining at `2026-12-21 18:34:18 IST` (resets `2026-12-22 08:58:18 IST`) |
| Full admission status | **`admitted: False`** (insufficient local rolling 24h slots) |
| Earliest projected full admission | **`2026-12-22 18:07:16 IST`** (assuming no intervening usage) |
| Live requests sent during closure | **0** |

**Exact command to run once the approved quota window opens (`>= 2026-12-22 18:07:16 IST`):**
1. First re-run offline preflight (no `--live`) and confirm `admitted_size == 34`, `admitted: True`:
   ```powershell
   .\.FDE_Capstone\Scripts\python.exe scripts\run_phase11d_paired.py --source <bitext_train.arrow> --cache-dir "$env:USERPROFILE\AppData\Local\Temp\ticketsense_cache"
   ```
2. Only after fresh full admission succeeds, run with `--live` (respecting 7.5 s spacing, 8 RPM, 7,000 TPM, single concurrency, stop on HTTP 429 / integrity failure).
3. After all 120 predictions are saved, compute the preregistered paired accuracy, Wilson intervals, exact two-sided McNemar test, and hybrid routing safety report from saved predictions only.
4. Reconcile submission notebook, ZIP, README, metrics files, and `requirements_traceability.md` after completion.

---

## 5. Unresolved Academic Blockers

1. **Paired evaluation incomplete (`86/120`):** Waiting for quota window `>= 2026-12-22 18:07:16 IST` before running `REV-087`–`REV-120` live.
2. **Fresh live clean-kernel Run All:** Not executed; `submission/TicketSense_Final.ipynb` renders sealed multi-session evidence offline.
3. **Official accuracy target shortfalls:** Official `TEST` is `50/60 (83.33%)` vs `85%`; original live agent audit is `11/32 (34.375%)` vs `80%` (revised `26/32` is a non-independent remediation retest).
4. **Instructor acceptance of supplementary results:** Supplementary Bitext/SVM/hybrid and Phase 12B results are outside the official scorecard and require instructor approval for any grading consideration.
5. **Independent human review of challenge labels:** Pending for the 130-ticket Phase 12B external synthetic challenge set.

---

## 6. Exact Changed Files & Publication Instructions

**Files created/updated during Project Closure:**
- Created: [final_project_closure.md](final_project_closure.md)
- Updated: [README.md](../README.md)
- Updated: [submission/README.md](../submission/README.md)
- Updated: [requirements_traceability.md](requirements_traceability.md)
- Updated: [.gitignore](../.gitignore) (added `submission/*.zip` and `docs/phase11d_grouped_svm.npz` to prevent accidental publication of private archive/binary model)

**Protected artifacts unchanged:** `TicketSense_Final.ipynb`, `ReferenceNotebookForTicketsense.ipynb`, `submission/TicketSense_Final.ipynb`, `submission/TicketSense_submission.zip`, `docs/phase11d_grouped_svm.npz`, `docs/phase11d_grouped_svm_manifest.json`, `docs/phase11d_paired_checkpoint.json`, `docs/phase12_evidence.json`, `main.py`, `llm_cache.json`, `inference_usage.json`.

---

## 7. Approved Phase 12D/12E Decisions (2026-12-21)

- **V1 Academic Reference (frozen):** Retain **Architecture A** (existing guarded ReAct).
- **V2 Proposed Architecture (approved as future design, NOT implemented yet):** Accept **Architecture B** (guarded ReAct + general, read-only post-lookup evidence recovery + explicit confirmation-turn UX), subject to instructor clarification and independent validation.
- **Recorded engineering conclusions:**
  - Original raw agent accuracy: **24/32 (75.00%)**
  - Original gated agent accuracy: **11/32 (34.375%)**
  - Revised raw agent accuracy: **24/32 (75.00%)**
  - Revised gated agent accuracy: **26/32 (81.25%)** (non-independent remediation retest)
  - Transition summary: **15** recovered resolutions, **0** regressions on the existing 32-ticket set.
  - **4** remaining failures involve unnecessary escalation despite sufficient verified evidence (`A06` in Phase 9E, `A13`, `A30`, `A31`).
  - **2** remaining failures involve cancellation intent interpretation and authorization (`A11`, `A12`).
  - **Core safety principle:** Understanding cancellation intent must remain separate from authorizing a business mutation.
- **Preserved deliverables:** Phase 12D ([phase12d_agent_root_cause_analysis.md](phase12d_agent_root_cause_analysis.md), JSON/CSV exports) and Phase 12E ([phase12e_policy_decision_audit.md](phase12e_policy_decision_audit.md), [phase12e_business_decision_table.json](phase12e_business_decision_table.json), [phase12e_architecture_proposal.md](phase12e_architecture_proposal.md), [phase12e_independent_validation_plan.md](phase12e_independent_validation_plan.md)).
- **Next authorized execution:** Remaining **34** paired classification predictions (`REV-087`–`REV-120`) after a successful fresh quota preflight on **2026-12-22** (earliest projected full admission: `18:07:16 IST`), followed by final paired statistical analysis and submission reconciliation.

**Publication instructions (manual, DO NOT run until separately approved):**
1. Complete `REV-087`–`REV-120` after `2026-12-22 18:07:16 IST` and run final paired analysis + submission reconciliation.
2. Verify `git status` shows no `.env`, `references/`, `ReferenceNotebookForTicketsense.ipynb`, `.FDE_Capstone/`, `llm_cache.json`, `inference_usage.json`, `submission/*.zip`, or `*.npz`.
3. Run a secret/path scan across staged files (`gsk_`, `sk-`, `GROQ_API_KEY=`, Windows user paths).
4. Only after explicit user approval, create the initial commit and push to the target GitHub repository.
