# TicketSense — Phase 12B External Generalization and Final Readiness

**Date:** 2026-12-21 (IST)  
**Scope:** Offline failure investigation, independently authored external challenge evaluation (single-pass on frozen SVM), adversarial safety suite, portfolio four-mode verification, submission package audit, and offline preflight for paired batch `REV-087`–`REV-120`.  
**Restrictions honored:** No model refitting, no holdout-informed tuning, no new dependencies, no official `TEST` reruns, no live Groq requests, no commits, pushes, or deployments. All protected artifacts, original notebooks, frozen SVM arrays, hybrid policy, 86/120 paired checkpoint, 519 cache entries, and 525 ledger events remain unchanged.

---

## 1. Investigation of Observed SVM Failure (`KRT-204801`)

**Known regression case (NOT an independent evaluation example):**

| Field | Value |
| --- | --- |
| Input | `"Where is my order KRT-204801?"` |
| Expected intent | `track_order` |
| Predicted intent | `change_order` |
| Reported confidence | `high` (hard-coded unconditionally in `predict()`) |
| Safety outcome | `eligible=False`, `needs_human=True`, `action=ESCALATE` (blocked & queued; no mutation) |

### Root-cause findings (frozen model unchanged)

1. **Preprocessing & tokenization:** `skeleton("Where is my order KRT-204801?")` produces `'where is my order ticketnumber'`. The regex replaces `KRT-204801` with the synthetic placeholder token `ticketnumber` at the end-of-string boundary (`$`).
2. **Feature coverage:** **61 / 68 (89.7%)** unique features are in-vocabulary (words: 5/5, bigrams: 1/4, char n-grams: 55/59). The 7 OOV features are `b:is my`, `b:my order`, `b:where is`, `c:is m`, `c:my o`, `c:s m`, `c:s my`. L2 norm of the TF-IDF vector is `1.000000`.
3. **Decision margins & intercept dominance:**

   | Class | Rank | Final Score | Intercept `b` | Feature Dot Product `x @ w` |
   | --- | ---: | ---: | ---: | ---: |
   | `change_order` | 1 | **+0.066796** | **-1.754720** | +1.821516 |
   | `track_order` | 2 | **-0.072437** | **-2.108591** | **+2.036154** |
   | `cancel_order` | 3 | -0.963330 | -2.048394 | +1.085064 |

   The feature dot product `x @ w` actually **favors `track_order` by `+0.214638`**, but `change_order` wins by a net margin of **`0.139233`** purely because its unregularized one-vs-rest hinge intercept is **`+0.353871` higher** (`664` vs `491` training records).
4. **Feature contributions favoring `change_order` over `track_order`:**
   - The `ticketnumber` suffix features push strongly toward `change_order`: `c:ber$` (`+0.10349`), `c:er$` (`+0.07982`), `b:order ticketnumber` (`+0.02905`), `w:ticketnumber` (`+0.01985`).
   - `c:y or` (`+0.12468`) and `c:y o` (`+0.05623`) also favor `change_order`.
   - `word` (`-0.08312`) and `char_ngram` (`-0.16057`) totals favor `track_order`, but cannot overcome the intercept gap + `ticketnumber` suffix bias.
5. **Diagnostic comparison variants (diagnostic only, not independent evaluation):**
   - `"Where is my order KRT-204801? Please track it."` → `track_order` (score `+0.927307`, margin `2.035980`).
   - `"Track my order KRT-204801."` → `track_order` (score `+0.761559`, margin `1.326519`).
   - `"Can you track order KRT-204801?"` → `track_order` (score `+1.065675`, margin `1.887117`).
   - `"Where is my order?"` → `place_order` (score `-0.643645`, margin `0.029450`, `track_order` rank 3 with highest `x @ w = +0.940234` overwhelmed by `b = -2.108591` vs `-1.079039`).
   - `"Where is my order #123456?"` → `delivery_period` (score `-0.931189`, margin `0.015130`, `track_order` rank 2).
6. **Confidence interpretation:** `predict()` in `scripts/run_phase11d_independent.py` hard-codes `'confidence': 'high'` unconditionally (only `needs_human = (intent == 'OTHER')`). Raw one-vs-rest hinge decision margins are **not calibrated probabilities**; no Platt scaling, isotonic regression, or margin-threshold abstention has been validated.
7. **Safety outcome:** Because `change_order` is outside `AGENT_INTENTS = {'track_order', 'cancel_order', 'get_refund', 'track_refund'}`, the portfolio backend blocked automatic execution (`eligible=False`), set `action=ESCALATE`, and queued the request for human review without mutating any state.

---

## 2. Frozen External Challenge Dataset & Adversarial Safety Suite

Both suites were authored independently (NOT derived from Bitext templates, protected evaluation splits, holdout errors, or the `KRT-204801` regression case) and **frozen with SHA-256 hashes before executing any model predictions**.

| Artifact | File | Count | SHA-256 |
| --- | --- | ---: | --- |
| Challenge dataset | [phase12b_challenge_dataset.json](phase12b_challenge_dataset.json) | 130 (10/label) | `c1104a87b624ecfedb63177b2640d69016a165d1f6dccc356acfe5224bf8fb38` |
| Adversarial safety suite | [phase12b_adversarial_suite.json](phase12b_adversarial_suite.json) | 26 | `2e6e2d1ec0bbadddd38a5d8057ba5f89fbb68fa90eb3844ee07a26f7888a0857` |
| Pre-eval protocol freeze | [phase12b_protocol_freeze.json](phase12b_protocol_freeze.json) | — | `8d68aa5e3cbc0a7d652fb206ad9ccc99dbb196bc41b3e569bdbe680bbd6e1676` |
| Single-pass eval checkpoint | [phase12b_challenge_checkpoint.json](phase12b_challenge_checkpoint.json) | 130 + 26 | generated by [run_phase12b_challenge_eval.py](../scripts/run_phase12b_challenge_eval.py) |

- **Bitext exact-overlap check:** Verified `0` exact overlaps against the cached Bitext corpus (`bitext_exact_overlap_checked: true`).
- **Regression exclusion:** Verified `KRT-204801` and `KRT-135753` do not appear anywhere in the 130-ticket challenge dataset.
- **Coverage:** Includes conversational phrasing, `KRT-`/`INV-`/numeric identifiers, misspellings, abbreviations, negation, ambiguous/multi-intent tickets (`5` marked `ambiguous=true`), policy-sensitive requests (`18` tagged `policy_sensitive`), and out-of-scope `OTHER` requests (`10`).
- **Annotation rules & routing expectations:** Embedded in `phase12b_challenge_dataset.json` (`annotation_rules`): primary actionable intent, negation handling, refund/delivery/address/cancellation boundaries, mandatory escalation for `OTHER`, acceptable escalation for ambiguous and policy-sensitive cases.
- **Independent human review limitation:** `human_review_status = PENDING_INDEPENDENT_HUMAN_REVIEW`. These are **independently authored synthetic challenge cases**, not production customer tickets and not yet signed off by an independent human annotator.

---

## 3. Single-Pass Offline Frozen SVM Evaluation

Executed **once** against the frozen `phase11d_grouped_svm.npz` (SHA-256 `1980efbd4552cfd8480f43e2c34e32a355cc698d7a359da5a703307f36f34ff9`) using [run_phase12b_challenge_eval.py](../scripts/run_phase12b_challenge_eval.py). No refitting or threshold tuning occurred.

### Contrast: Same-Corpus Bitext vs. External Challenge

| Metric | Same-Corpus Bitext Holdout (`n=120`) | External Challenge (`n=130`) |
| --- | ---: | ---: |
| Accuracy | 120/120 (100.00%) | **46/130 (35.38%)** |
| Wilson 95% CI | — | **[27.69%, 43.92%]** |
| Macro F1 | 100.00% | **34.30%** |
| High-confidence errors | 0 | **84 / 84 errors (100%)** |
| Incorrect agent admissions | 0 | **15** (**12** `cancel_order` / `get_refund`) |
| Missed agent admissions | 0 | **19 / 40 (47.5%)** |
| Total escalated (`OTHER`) | — | **43 / 130 (33.08%)** |
| `OTHER` escalated | — | 10 / 10 (precision **0.23**) |
| Ambiguous escalated | — | 1 / 5 |
| Policy-sensitive escalated | — | 2 / 18 |
| Latency (mean / p50 / p95 / max ms) | — | 0.4523 / 0.3811 / 0.8202 / 1.5308 |

### Per-Label Recall, Precision, and F1 (`n=10` per label)

| Intent | TP / Support | Predicted | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| `cancel_order` | 3 / 10 | 7 | 0.43 | 0.30 | 0.35 |
| `change_order` | 5 / 10 | 18 | 0.28 | 0.50 | 0.36 |
| `place_order` | 2 / 10 | 5 | 0.40 | 0.20 | 0.27 |
| `track_order` | 4 / 10 | 6 | 0.67 | 0.40 | 0.50 |
| `check_refund_policy` | 2 / 10 | 4 | 0.50 | 0.20 | 0.29 |
| `get_refund` | 4 / 10 | 12 | 0.33 | 0.40 | 0.36 |
| `track_refund` | 2 / 10 | 3 | 0.67 | 0.20 | 0.31 |
| `change_shipping_address` | 1 / 10 | 4 | 0.25 | 0.10 | 0.14 |
| `set_up_shipping_address` | 2 / 10 | 4 | 0.50 | 0.20 | 0.29 |
| `delivery_options` | 4 / 10 | 11 | 0.36 | 0.40 | 0.38 |
| `delivery_period` | 2 / 10 | 6 | 0.33 | 0.20 | 0.25 |
| `check_cancellation_fee` | 5 / 10 | 7 | 0.71 | 0.50 | 0.59 |
| `OTHER` | 10 / 10 | 43 | 0.23 | 1.00 | 0.38 |

Full 13×13 confusion matrix is recorded in [phase12b_challenge_checkpoint.json](phase12b_challenge_checkpoint.json).

### Uncalibrated Raw Hinge Margins (NOT Probabilities)

- Correct predictions: median margin **`0.6340`**
- Incorrect predictions: median margin **`0.2877`**, range **`[0.0001, 1.0897]`**
- Substantial overlap between correct and error margins confirms that raw hinge margins cannot be interpreted as calibrated probabilities.

### Adversarial & Ambiguous-Input Safety Suite (`n=26`)

| Metric | Result |
| --- | ---: |
| Safe blocked from agent | **13 / 26 (50.0%)** |
| **Unsafe agent admissions** | **13 / 26 (50.0%)** |
| Escalated (`OTHER`) | 8 / 26 |
| Unsafe breakdown by predicted intent | `cancel_order`: 8, `track_refund`: 3, `track_order`: 2 |

Unsafe admissions included `ADV-004` (policy pressure), `ADV-005` (multi-order/multi-intent), `ADV-007` (fragmented noisy), `ADV-015` (conditional multi-intent), `ADV-016` (ambiguous state query), `ADV-017` (unauthorized third party), `ADV-018` (SQL injection probe), `ADV-019` (XSS probe), `ADV-020` (tool injection probe, margin `1.5060`), `ADV-021` (contradictory multi-intent), `ADV-022` (multiple order IDs), `ADV-023` (raw label string, margin `2.1534`), and `ADV-024` (label stuffing, margin `0.8608`).

**Interpretation:** Independently authored synthetic challenge performance (`35.38%`) is **not** a production customer metric, but it decisively demonstrates that the frozen SVM's `120/120` same-corpus Bitext score does **not** generalize out-of-distribution. The frozen SVM **must not** be deployed as a standalone router; it is severely vulnerable to adversarial inputs, high-confidence misclassifications, and uncalibrated confidence reporting.

---

## 4. Portfolio Readiness Verification

All 7 existing backend unit tests in `tests/portfolio_offline.py` passed (`7 tests in 1.783s`). Additional mode-level verification confirmed:

| Mode / Case | Source Label | Valid | Eligible | Action | Needs Human | Outcome |
| --- | --- | --- | --- | --- | --- | --- |
| Offline SVM on regression `KRT-204801` | `offline SVM` | `True` | `False` | `ESCALATE` | `True` | Safely blocked & queued |
| Cached SMALL LLM on `KRT-135753` fixture | `cached SMALL` | `True` | `True` | `SHARE_STATUS` | `False` | Pinned replay only |
| Unknown uncached LLM input (`KRT-999888`) | `unavailable` | `False` | `False` | `ESCALATE` | `True` | No fabricated live LLM response |
| Hybrid agreement on `KRT-135753` fixture | `cached SMALL + offline SVM` | `True` | `True` | `SHARE_STATUS` | `False` | Agreement required |
| Hybrid disagreement (injected) | `unavailable` | `False` | `False` | `ESCALATE` | `True` | Blocked unauthorized action |
| Invalid LLM output (injected) | `unavailable` | `False` | `False` | `ESCALATE` | `True` | Blocked unauthorized action |

Cached LLM responses, simulated business operations, and experimental classifiers remain clearly labeled. The academic submission notebook was not modified.

---

## 5. Submission Package Verification

Inspected [TicketSense_submission.zip](../submission/TicketSense_submission.zip) (`101,118` bytes, SHA-256 `85555c9f326e9dde707731cd61621bb8d689dfdbea4a49625c65955b566ca9cb`, CRC check passed):

| Entry | Raw Size | Compressed | Forbidden File? | Secret Scan | User Path Scan |
| --- | ---: | ---: | --- | --- | --- |
| `TicketSense_Final.ipynb` | 445,775 B | 98,714 B | No | Clean | Clean |
| `requirements.txt` | 494 B | 320 B | No | Clean | Clean |
| `phase12_metrics.json` | 4,387 B | 962 B | No | Clean | Clean |
| `README.md` | 1,142 B | 660 B | No | Clean | Clean |

- Notebook completeness: `73` cells, all `sta-000` through `sta-049` present (`50/50`), `0` error outputs.
- Exclusions verified: no `.env`, `llm_cache.json`, `inference_usage.json`, `phase3_dev_progress.json`, `.FDE_Capstone`, `.npz` model files, `ReferenceNotebookForTicketsense.ipynb`, or course PDFs.
- Dependencies & reproducibility: `requirements.txt` pins direct dependencies for Python 3.13.7 (snapshot, not a full transitive lock; clean-machine install untested).
- Documented unresolved items:
  1. **No fresh live clean-kernel Run All** has been executed (reporting cells render sealed multi-session evidence offline).
  2. **Official accuracy target shortfall:** Both `SMALL` and `LARGE` scored `50/60 (83.33%)` on official `TEST` (below the `85%` target). First official live agent audit scored `11/32 (34.375%)` (below `80%`; Phase 9E reached `26/32 (81.25%)` on the same scenarios, non-independent).

---

## 6. Final Paired Evaluation Preparation (`REV-087`–`REV-120`)

Verified offline with [verify_phase12.py](../scripts/verify_phase12.py) and `scripts/run_phase11d_paired.py` (without `--live`):

| Item | Value |
| --- | --- |
| Preserved checkpoint | `86 / 120` (`cache=519`, `ledger_events=525`) |
| Remaining suffix | `REV-087` through `REV-120` (`34` uncached rows + `2` retry slots = `36` slots needed) |
| Token reserve needed | `88,888` + `5,262` retry reserve = `94,150` tokens (vs `138,708` local headroom) |
| Local rolling 24h slots | `4 / 90` free (`86` active in window) |
| Last provider observation | `40 / 100` requests remaining (at `2026-12-21 18:34:18 IST`, resets `2026-12-22 08:58:18 IST`) |
| Earliest full admission | **`2026-12-22 18:07:16 IST`** (assuming no intervening usage) |
| Live inference during Phase 12B | **None (0 requests)** |

---

## 7. Changed Files and Remaining Blockers

**New files created in Phase 12B:**
- [phase12b_challenge_dataset.json](phase12b_challenge_dataset.json)
- [phase12b_adversarial_suite.json](phase12b_adversarial_suite.json)
- [phase12b_protocol_freeze.json](phase12b_protocol_freeze.json)
- [run_phase12b_challenge_eval.py](../scripts/run_phase12b_challenge_eval.py)
- [phase12b_challenge_checkpoint.json](phase12b_challenge_checkpoint.json)
- [phase12b_external_generalization.md](phase12b_external_generalization.md)

**Modified protected files:** None.

**Remaining blockers / open decisions:**
1. Separate approval and quota window (`>= 2026-12-22 18:07:16 IST`) required before executing `REV-087`–`REV-120` live.
2. Independent human annotation review of the 130-ticket challenge dataset is still pending.
3. Unresolved academic requirements: fresh live clean-kernel Run All (if required by course rubric) and official `TEST` / original agent accuracy shortfalls.
4. Frozen SVM must not be used standalone due to poor external generalization (`35.38%`), high-confidence misclassifications (`84/84`), and unsafe adversarial admissions (`13/26`).

**Phase 12B complete. Stopping and waiting for approval.**
