# Official requirements and rubric traceability

Reviewed 2026-12-15. Source: `references/MINI-CAPSTONE 1_ Guide Playbook.pdf`,
pp. 2, 7-12, especially the 16-item scorecard on p. 12, checked visually against
its two-column table. Notebook task text supplies exact signatures and contracts.
See [source review](source_review.md) for disagreements and provenance.

**Phase 12 offline checkpoint.** The [submission copy](../submission/TicketSense_Final.ipynb) contains recorded outputs from multiple sessions. The two original accuracy targets remain unmet. The [validation record](phase12_readiness.md) separates archived evidence from offline checks. Supplementary and portfolio results are outside the official scorecard.

## Task and marking matrix

| Requirement ID | Official item / source | Component and required implementation | Full-credit acceptance and output evidence | Planned test coverage | Marks | Implementation status |
|---|---|---|---|---|---|---|
| O-T01 | Task 1; NB 14-16; playbook p.7 | Classifier baseline: LABEL_GUIDE, RULES_V1, classify_v1 | Role/Content/Output; all 13 labels; JSON only; invalid/unknown -> OTHER without crashing; all 20 SAMPLE on SMALL with per-ticket checks; actual accuracy, total input/output tokens, cost scaled to 1,000 using both prices | Baseline bad JSON/unknown/non-dict; message structure; 20-row output; independent cost arithmetic | 6 | Complete:20 predictions,16 correct, usage/cost saved; no marks awarded here |
| O-T02 | Task 2; NB 17-19; p.8 | Dataset mapping and splits: to_label, DEV/TEST/POOL | 12 intents retained, rest OTHER; first normalized duplicate kept; RESERVED excluded; one Random(42); exact 30/60/30 and 2/4/2 plus 6/12/6; assert counts/disjointness; placeholders filled; label counts and 3 DEV examples printed | Mapping across all intents; dedup/RESERVED; deterministic counts/provenance overlap and rendered overlap; placeholder checks | 8 | Complete:30/60/30, exact distributions, raw/rendered leakage and reproducibility checks passed |
| O-T03 | Task 3; NB 20-21; p.8 | TicketLabel and parse_label | extra forbid; 13 Literal intents; high/low Literal confidence; summary <=120 chars; JSON/validation failures -> None; only reasoning removed; all 5 specified raw answers tested | Five official examples; max-length boundary; null/list/missing key; extra field rejection | 6 | Complete: five prescribed examples and 19 offline boundary cases passed |
| O-T04 | Task 4; NB 22-23; p.9 | PROMPTS, build_messages, classify | v1-zero/v2-fewshot/v3-cot shared rules; POOL-only examples; valid JSON CoT; correct result keys/tokens/latency; low/OTHER human routing; parse and model errors never crash; each version smoke-tested on DEV[:3] | Prompt keys and provenance; caller injection; valid/low/OTHER/invalid/exception paths; original text preserved | 10 | Complete: three frozen prompts, POOL 12+3 provenance, nine mocked cases and nine live smoke queries |
| O-T05 | Task 5; NB 24-25,27; p.9 | score, run_eval, DEV_RESULTS, WINNER | All score metrics incl. recall and per-category accuracy; 3 DEV versions on SMALL; comparison and 13-label recall tables; coded winner rule stated, no eyeballing | Synthetic metric arithmetic and percentile; row alignment; complete tables; deterministic winner/tie rule | 8 | Complete: all 90 DEV predictions measured and v1-zero selected |
| O-W01 | Written answer 1; NB 26; pp.9,12 | Measured prompt justification | 3-5 sentences; own DEV differences and token/cost trade-off; weak label/confusion; uncertainty of 1-2 tickets on 30 (one is 3.33 percentage points) | Manual reconciliation of every number against DEV_RESULTS and recall table | 3 | Complete: measured DEV justification saved in sta-026 |
| O-T06 | Task 6; NB 28-29; p.9 | Six tools and TOOLS registry | All six use DB, not ORDERS; detached copies; unknown IDs/errors; unknown policy lists topics; cancel only placed/packed, processing refund recorded, all unrelated fields unchanged; repeat/shipped cancellation refused; prescribed demo ends reset_db | Copy isolation; six registry entries; exact return keys/errors; mutation-diff assertion; repeat/refused cancellation; reset | 6 | Complete: six exact tools, official demo, 19 deterministic tests, copy/mutation/reset checks; zero inference |
| O-T07A | Task 7a; NB 30-32; pp.9-10 | AGENT_RULES, FIRST_STEP, NEXT_STEP | Role/Content/Output; TODAY; six program commands; numbered procedure; no ID -> ASK_ORDER_ID; get_order first; precise day/amount/already-cancelled/existing-refund cases; JSON shapes/final actions; <=60-word replies grounded in observations; 24-hour holding response | Prompt content checklist; no native tool API; policy edge scenarios and fixed no-ID reply | 6 | Offline complete: Role/Content/Output rules, six commands/actions, fixed date, AgentResult/JSON protocol checks |
| O-T07B | Task 7b; NB 30-32; p.10 | AgentResult and run_agent | max_steps=6; proper assistant/observation messages; malformed JSON/BadRequestError/unknown or non-string tool/bad args/invalid final recover as observations; no empty assistant after BadRequestError; lenient flat final; pre-final lookup guard; other API errors/limit -> ESCALATE; A01/A10/A16 demo with reset and steps/gold/reply | Scripted controller branches, six-step bound, no-ID/lookup/flat-final; required LARGE demos | 6 | Revised LARGE demos measured 3/3, gated actions correct 2/3; original Phase 9 failure archived / Phase 9E fresh demos 3/3; expected gated actions 3 |
| O-T08A | Task 8a; NB 33-35; p.10 | verify, gate, guarded_agent | IDs/tracking/ISO dates and real currency amount fields/policy amounts grounded; placeholders rejected; cancellation success and intent required, successful cancellation cannot be reported otherwise; refund eligibility and intent checked; successful lookup for business actions; model_copy safe gate preserving evidence | Injected false facts; ID digits mistaken for amounts; placeholders; cancellation success/missing/wrong-intent; refund day7/day8 and 5000/5001; gate behavior | 6 | Field-aware Phase 9A verifier passed 37 regressions and three archive replays; live semantic review recorded in Phase 9B/9C / Phase 9E frozen field-aware candidates and semantic review, 32 audit rows reviewed |
| O-T08B | Task 8b; NB 33-35; p.10 | Independent agent evaluation and AGENT_REPORT | AGENT_MODEL=LARGE; all 32 with reset_db before each; raw/gated results and per-ticket table; final accuracy >=.80; raw accuracy/caught count/tokens; unverified_sent via wrong_facts =0; policy_violations via breaks_policy against pre-run ORDERS =0 | Audit computation, 32-row completeness, reset isolation, runtime prohibition on graders; real model run required | 6 | Live audit complete at 11/32 correct, 0 unverified, 0 policy violations / Phase 9E fresh retest 32/32; separate AGENT_REPORT saved |
| O-T09 | Task 9; NB 36-37; pp.10-11 | backoff_seconds, async classify_one/classify_batch | Semaphore(3); 30-second wait_for; pace outside timeout; up to 3 transient/timeout attempts; retry-after <=60 or min(20,2**attempt)+jitter; non-transient no retry; never raise ordinary failures; ordered output; exactly one safe JSON log/ticket; flaky_allm DEV[:2] demo shows attempts 3 and real intent | Scripted retry/timeout/non-transient/invalid output; max concurrency; ordering; one event; timing math; official flaky demo separately live | 10 | Complete: 32 offline cases and exact winner-based flaky demo, both valid cache replays on attempt three |
| O-T10 | Task 10; NB 38-39,41; p.11 | Both-model TEST benchmark, TEST_RESULTS, CHOSEN_MODEL | Frozen WINNER; one final TEST evaluation for both models concurrently; SHOW_LOGS toggle and 3 log examples; accuracy/invalid/p50/p95/tokens/cost table and per-category table; model selection coded with stated rule | Complete two-model reports, sample count60 each, no prompt example leakage; selection rule; measurement provenance | 6 | Complete: SMALL 50/60 (83.33%, $0.091393/1k, p95 613.3 ms) and LARGE 50/60 (83.33%, $0.180894/1k, p95 1,347.7 ms); neither met >=85%. `TEST_RESULTS` and `CHOSEN_MODEL = openai/gpt-oss-20b` recorded in `phase10-test-evidence`. [Phase 10B evidence](phase10b_large_benchmark.md) |
| O-W02 | Written answer 2; NB 40; pp.11-12 | Support-lead recommendation | 4-6 sentences with own TEST accuracy/category differences/p95/cost per1k and per day at5000; reasoned choice/risk/change trigger; explain LARGE agent versus classifier choice | Manual reconciliation to TEST_RESULTS and AGENT_MODEL; daily cost=5*cost_per_1k | 3 | Complete: measured recommendation saved in `sta-040` (SMALL chosen by tie-break; $0.456963/day vs $0.904469/day at 5,000 tickets; LARGE retained for `AGENT_MODEL`) |
| O-T11 | Task 11; NB 42-43; pp.11-12 | TicketIn, TicketOut, make_app | Input extra forbid and text1..2000; healthz; POST/tickets; same injected caller throughout; agent only for four intents with no human flag; original text; safe200 on exceptions; 422 handler request ID in body/header; exactly one done/rejected event and no text; demo one agent plus TEST OTHER with DB reset, status/header/body printed | Input four422 cases; routing low/unsupported; header/body equality; event count/privacy; exception fallback; in-process demo | 6 | Passed. A01 fresh live SHARE_STATUS and TEST-49 cached ESCALATE. See phase12-recorded-api. |
| O-T12 | Task 12; NB 44-46; p.11 | Five official test functions, API_TESTS | healthz; four invalid-input variants; real happy path for shipped order -> track_order/SHARE_STATUS/no human/order ID and request header; garbage ->200 human ESCALATE; broken ->200 human; all five registered and pass; stand-ins for failures | Exactly the five named tests, separate clients, API_TESTS=(5,5); added assertions do not replace real happy path | 4 | 5/5 recorded. Four offline fixtures and one genuine live happy path. |

## Total-mark verification

| Official phase | Included items | Marks |
|---|---|---|
| 1 Baseline | T01 | 6 |
| 2 Dataset | T02 | 8 |
| 3 Prompts | T03 + T04 + T05 + W01 | 27 |
| 4 Agent | T06 + T07A + T07B | 18 |
| 5 Verify/scale | T08A + T08B + T09 + T10 + W02 | 31 |
| 6 Ship | T11 + T12 | 10 |
| **Total** | **16 rubric items** | **100** |

Arithmetic: 6+8+6+10+8+3+6+6+6+6+6+10+6+3+6+4 = **100**.
The note at NB49 and summary at NB48 are required submission evidence but have no
separate marks in the source; no extra marks have been invented.

## Cross-cutting acceptance and submission controls

| ID | Official or user requirement | Architecture / implementation | Acceptance and planned coverage | Status |
|---|---|---|---|---|
| O-A01 | TEST accuracy >=85% | score / CHOSEN_MODEL / _summary | >=51 correct of60 for selected classifier; actual report | **UNMET:** SMALL 50/60 (83.33%) and LARGE 50/60 (83.33%); `CHOSEN_MODEL = openai/gpt-oss-20b` (tie-break). |
| O-A02 | Agent final accuracy >=80% | gate / AGENT_REPORT | >=26 correct of32 (25/32 is below80%); actual final actions | Official gated accuracy 11/32 (34.38%); target missed / Phase 9E fresh gated correct 26/32 |
| O-A03 | Zero unverified facts sent | Independent audit, not self-score | wrong_facts empty for every gated reply | Official wrong_facts found 0 unverified gated replies out of 32 / Phase 9E fresh official unverified 0 on 32 scored rows |
| O-A04 | Zero policy violations | Tools, pre-state checks, independent audit | breaks_policy false for every gated action | Official breaks_policy found 0 gated violations out of 32 / Phase 9E fresh official violations 0 on 32 scored rows |
| O-A05 | Five API tests | Task12 / run_tests | API_TESTS exactly(5,5), output from all named tests | 5/5 recorded in the submission from the December 20 checkpoint. |
| O-A06 | Measured cost/tokens/latency | Gateway usage / score / budget_report | Both models; cache versus live explained; p50/p95; no typed-in results | Complete: SMALL 480.25 tok/t ($0.091393/1k, p50 497.2 ms, p95 613.3 ms); LARGE 484.35 tok/t ($0.180894/1k, p50 585.0 ms, p95 1,347.7 ms). |
| O-S01 | Fresh complete notebook with outputs | Working notebook all12 tasks | Clean restart/run-all no red errors; every placeholder filled; saved outputs visible | All tasks present. Multi-session outputs checked. Fresh clean-kernel Run All remains unverified. |
| O-S02 | Two written answers plus closing note | NB26/40/49 | Own numbers, each failed summary item addressed, per-model budget totals | W1 and W2 preserved. Submission sta-049 addresses both failures and cumulative budget. |
| O-S03 | Success summary intact | Provided NB48 | Reports TEST/agent/audits/cost/API results and budget/wall time | Original summary executed offline against recorded evidence. Session usage excludes historical calls. |
| O-S04 | No credentials in submission | Private config, logs, ignore rules | Later redacted presence-only scanning of allowed submission files, no credential display | ZIP allowlist and credential-pattern scan passed. Private inference state excluded. |
| O-S05 | POOL-only demonstrations; no TEST tuning | Split provenance, prompt freeze | Assertions/examples review; TEST only query inputs during benchmark and specified demo | POOL-only examples verified. Official TEST completed once per model plus the specified API demonstration. |
| O-S06 | Own work / no peer copying | Development and review workflow | Original implementation and written analysis; no borrowed ShelfSense code | Persistent instructions documented |
| O-S07 | GitHub or ZIP notebook delivery | Submission procedure | Permission-reviewed artifact opens with notebook outputs; no env/venv/course PDFs included | Private submission ZIP built and checked. No publication. |
| U-C01 | Preserve originals, interfaces and graders | Hashes / API inventory | No original/reference changes; graders never runtime engines | Phase1 protected hashes verified |
| U-C02 | No credentials/inference/install/commit in Phase1 | Local read-only analysis + docs | No dotenv load/notebook exec/model call/package mutation/Git commit | Enforced in Phase1 |
| U-C03 | Approval before application code | Phase gate | User reviews these docs before notebook implementation | Phase 7 complete offline; separate approval required for live execution |

The playbook says TEST must never appear in a prompt in its short rules, but its
benchmark necessarily sends each TEST text as a query and Task11 explicitly uses
one OTHER TEST ticket as a demo query. The coherent interpretation is no TEST
demonstrations/system-prompt examples/tuning; official evaluation queries remain allowed.
Never copy the playbook's illustrative ShelfSense scores into TicketSense results.

The document's 'ungraded' banner conflicts with graded-language sections; retain
the official 100-mark requirements as a quality checklist and confirm administrative
grading/submission details with the course before delivery.

## Phase 5 coverage boundary

The phase-specific sections below preserve historical milestones. Use the matrix above and submission checklist for current status.

The approved offline scope passed94/94 scripted cases with zero inference. Task7a
and Task8a add12 marks of evidenced checklist coverage to the previous36 (48 total,
not awarded marks). Task7b's six-mark item remains partial because its three live
demonstrations were intentionally not run. Task8b/AGENT_REPORT and Task9+ are not
implemented. All earlier measurements,85 cache entries, frozen prompts and graders
were preserved. See [Phase5 expected/actual evidence](phase5_completion.md).

## Phase6 coverage boundary

Task9 code and32 offline scenarios passed with zero inference; two existing cached
DEV completions demonstrated the provided flaky helper at attempt3. No WINNER was
invented, so the exact official WINNER-dependent demo is still pending and full
10-mark acceptance is not claimed. Earlier48 fully evidenced checklist marks are
unchanged. Task10+ and TEST were not implemented/evaluated. See phase6_completion.md.

## Phase 7 coverage boundary

Tasks 8b, 10, 11 and 12 have 14 offline scenario groups with zero provider calls.
The four official offline-capable API tests passed; the injected shipped-order
check is not the mandatory live test. Do not present the synthetic audit/benchmark
numbers as measured course results. The previous 48 fully evidenced checklist
marks remain; no new live-dependent item is claimed as complete. The original
16 rubric rows still total 100. See [Phase 7 completion](phase7_completion.md).

Phase 8 results and current status are recorded in [the completion report](phase8_completion.md).

See the [Phase 9 live safety audit](phase9_completion.md).

See the [original Phase 9 evidence](phase9_completion.md) and [offline remediation](phase9a_remediation.md).

See the [first complete live audit](phase9b_9c_completion.md), [Phase 9D optimization](phase9d_optimization.md) and [Phase 9E retest](phase9e_live_validation.md).

## Submission checklist

| Evidence to review | Status |
| --- | --- |
| Baseline, dataset splits, schema, frozen prompt and W1 | [Phase 2](phase2_completion.md), [Phase 3](phase3_completion.md), and [completed DEV evaluation](phase8_completion.md) |
| Business tool behavior, mutation guards, verifier and async reliability | [Tools](phase4_completion.md), [agent foundations](phase5_completion.md), [reliability](phase6_completion.md), and [offline remediation and replay](phase9d_optimization.md) |
| First official agent audit and separate revised evidence | [First official audit](phase9b_9c_completion.md) recorded 11/32 gated and missed 26/32 (stored in `AGENT_REPORT`). [Offline replay](phase9d_optimization.md) recorded 26/32. [Phase 9E fresh retest](phase9e_live_validation.md) completed 32/32 at 26/32 gated (stored in `AGENT_REPORT_PHASE9E`). |
| Phase 12B external generalization & project closure | [Phase 12B report](phase12b_external_generalization.md) and [final project closure](final_project_closure.md). Standalone SVM rejected for operational routing (`46/130`, `35.38%`, Macro F1 `34.30%`, `13/26` unsafe adversarial admissions). Optimization cycle closed; `REV-087`–`REV-120` quota-blocked until `2026-12-22 18:07:16 IST`. Fresh live clean-kernel Run All and instructor acceptance of supplementary results remain unresolved. |
| Held-out classification | [SMALL](phase10a_small_benchmark.md) scored 50/60 (83.33%) and [LARGE](phase10b_large_benchmark.md) scored 50/60 (83.33%), both below 85%. Official `TEST_RESULTS`, `CHOSEN_MODEL = openai/gpt-oss-20b`, and W2 (`sta-040`) are recorded. |
| Mandatory API result | [December 20 checkpoint](phase11_api_checkpoint.json) supersedes the earlier blocked preflight. All five tests passed. |
| Submission preflight | [ZIP and verification](phase12_readiness.md) complete offline. Fresh Run All remains unverified. |

See the [first complete live audit](phase9b_9c_completion.md), [Phase 9D optimization](phase9d_optimization.md) and [Phase 9E retest](phase9e_live_validation.md).
