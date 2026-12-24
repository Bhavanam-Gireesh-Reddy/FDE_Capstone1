# Source review and inspection record

Inspection date: 2026-12-15, Asia/Calcutta. Scope: local source analysis, architecture
and foundation files only. No notebook cell was executed; no private credential was
read; no package was installed/upgraded; no inference, commit, push or deployment occurred.

This document records the Phase1 inspection snapshot, not current implementation
status. Recovery update: the user verified10 RPM/100 RPD/8,000 TPM/200,000 TPD for
both models. The original helper's25-RPM configuration is preserved as source but
overridden by an approved quota cell:8 RPM/>=7.5s/90 rolling24h/7,000 TPM/180,000
rolling24h/actual concurrency1. See inference_budget.md and phase2_completion.md
for the Phase 2 execution evidence. Phase 3 now authorizes Tasks 3-5 and W1 subject
to complete DEV measurements; see phase3_completion.md. Task 6 is implemented and
validated offline; Tasks 7a/7b/8a are now implemented with 94 offline cases.
Live agent demos and Task8b remain pending. Task9 now has32 offline scenarios
and a cached flaky adaptation; its exact WINNER demo and Task10+ remain pending. See phase4_completion.md
and phase5_completion.md. The inventory below remains the Phase1 historical snapshot.

## Source hierarchy and read coverage

1. User's Phase1 restrictions and mandatory constraints govern actions and publication.
2. Original notebook governs executable signatures, provided helpers, fixtures,
   constants, return shapes and required outputs. Working notebook is currently identical.
3. Capstone playbook supplies detailed rubric, target values and submission workflow.
4. Overview and handwritten lecture PDF supply motivation and architecture examples.
5. Proposed architecture extensions are subordinate to all official V1 contracts.

| Source | Coverage and method | Findings / limitations |
|---|---|---|
| `references/FDE Capstone Project_261212_115212.pdf` | All4 pages read through bundled pypdf text extraction | Objective, six phases, 100-mark total, ten-day deadline, architecture and illustrative tool names. No calendar start/due date. |
| `references/MINI-CAPSTONE 1_ Guide Playbook.pdf` | All14 pages extracted/read; pp.8-12 rendered and visually checked, including scorecard p.12 | Full rubric and delivery rules readable. 'Ungraded' banner conflicts with detailed grading language. ShelfSense code/metrics are illustrative, not TicketSense implementation/results. |
| `references/TicketSense_Capstone.pdf` | All9 pages rendered and visually reviewed | Image-dominant lecture notes; p.1 decorative/blank. Text extraction misses most content. Handwritten sample order/tracking digits are not reliably transcribable, so not treated as canonical contracts. Architecture/policy-before-cancel and verification concepts readable. |
| `ReferenceNotebookForTicketsense.ipynb` | All50 cells read as JSON/text; every code cell parsed with AST; no execution | 20 code cells, 30 markdown cells; 12 placeholders; exact helper inventory below. |
| `TicketSense_Final.ipynb` | Entire file JSON parsed; all50 cells compared with original; whole-file SHA256 equal | Same content/metadata/cells as original. No execution counts or stored outputs. No modification permitted in Phase1. |

The system MiKTeX pdftotext initially failed on sandbox configuration access, then
ran with approved access but produced incomplete text for the scanned PDF. The
fallback used the existing environment interpreter plus already-bundled pypdf
through a temporary process-local import path; nothing was installed into the
environment. Existing Poppler rendered review images outside the project under
the allowed visualization scratch directory. Source files were not altered. No
source document remains wholly unread; isolated ambiguous handwriting is the
explicit fidelity limitation.

## Source conflicts and architecture corrections

| Issue | Resolution for this design |
|---|---|
| Public-repo submission advice vs user's no-publication restriction | No publish/commit/push. Keep PDFs/original ignored; obtain later permission for any public artifact, including derived docs. |
| Playbook 'Ungraded' vs 100 marks / Judge / TA text | Keep all100 marks as quality baseline; confirm actual administrative grading status. |
| Lecture notes '3 ways' vs playbook's two documented submission paths | Only GitHub and ZIP are specified. Do not invent a third channel; confirm LMS instructions. |
| Deadline '10 days' with no start date | No due date can be computed from the local documents. Confirm before delivery. |
| Notebook references CASE_STUDY.md, not present | Use available local notebook and playbook. Missing file is an unavailable auxiliary reference, not proof a requirement is absent. |
| Playbook uses ReferenceNotebookForProject filename | Local original is ReferenceNotebookForTicketsense; working file TicketSense_Final. Confirm final accepted filename; do not rename originals now. |
| Overview/lecture sample CA-/ORD-/numeric IDs and approximate tool names | Exact KRT- six-digit format and six tool functions come from notebook. |
| 12 supported intent labels vs only4 routine agent intents | Classify all13 labels; automate only AGENT_INTENTS. Even high-confidence change_order escalates. |
| START_REFUND action without start_refund tool | Eligibility/final decision only, not an actual refund transaction. Do not add a seventh tool. |
| handoff stub vs promised person within24h | Keep official holding text for evaluation; disclose no real staffing/queue SLA. |
| 'No TEST in any prompt' short rule vs required TEST evaluation/demo | Prohibit demonstrations/tuning; allow each TEST ticket as the query being classified and the specified Task11 demo. |
| Post-response verification vs irreversible business effects | Mandatory cancel state guard before mutation; later gate cannot undo. Stronger identity/consent/idempotency are V2. |
| Membership verifier vs complete correctness | Preserve official checks/audits; clearly document status/semantic/cross-order gaps. |
| 'Confidence assessment' stage implies calibration | Use high/low flag only; no invented numeric score or extra inference stage. |
| Separate inference optimization component/cache suggested | Reuse provided gateway cache; no extra semantic cache/service. Never cache mutable tool results/final responses. |
| Runtime native function calling suggested by model instincts | Describe Python commands and retain JSON protocol with FIRST_STEP/NEXT_STEP; bounded repair on BadRequestError. |
| Latest package/provider details vs local source snapshot | Record installed versions and official dated pricing; no online pricing/quota or provider-availability claim. |

## Every-cell inventory (zero-based indices)

The working and original notebooks match cell-for-cell; the same inventory applies
to both. All code cells have execution_count None and empty outputs. Task placeholders
are15,18,21,23,25,29,31,34,37,39,43,45. Written-answer cells are26,40,49.

| Cell | Type | Inspected content and preservation requirement |
|---|---|---|
| 0 | Markdown | Objective, 12 tasks, written analyses, Groq and CPU prerequisites |
| 1 | Markdown | Part0 run instructions; only optional SAVE_CACHE_TO_DRIVE setting |
| 2 | Code | Missing-dependency auto-installer; do not execute in Phase1 |
| 3 | Code | Imports, START_TIME; no runtime business logic |
| 4 | Markdown | OpenAI-compatible Groq endpoint, model names, secret handling |
| 5 | Code | Endpoint/model constants; Colab detection and key lookup, never executed here |
| 6 | Markdown | llm/allm/cache/usage/pacing/test-double contracts |
| 7 | Code | Client initialization/model listing/cache/pacing/retry/gateway and stand-ins; preserve helpers |
| 8 | Code | PRICES, cost/tokens/percentile/table/log/test/budget helpers |
| 9 | Markdown | Mock-order contract, action/policy decision table, independent grader explanation |
| 10 | Code | Fixed TODAY/POLICY, deterministic ORDERS/DB, business/audit/fill helpers |
| 11 | Markdown | Bitext scope, 12 intents, fixture meanings |
| 12 | Code | Dataset load, scope/category constants, SAMPLE/AGENT_SET/RESERVED construction |
| 13 | Markdown | Reference token estimates and cache/run-time guidance; not local results |
| 14 | Markdown | Task1 baseline requirements |
| 15 | Code | Task1 implementation placeholder |
| 16 | Markdown | Baseline output checkpoint |
| 17 | Markdown | Task2 mapping/dedup/exclusion/seed/count/disjointness instructions |
| 18 | Code | Task2 implementation placeholder |
| 19 | Markdown | Split count and placeholder checkpoint |
| 20 | Markdown | Task3 TicketLabel, parser and five raw examples |
| 21 | Code | Task3 implementation placeholder |
| 22 | Markdown | Task4 prompt variants/classify/message contracts |
| 23 | Code | Task4 implementation placeholder |
| 24 | Markdown | Task5 scoring/evaluation/winner requirements |
| 25 | Code | Task5 implementation placeholder |
| 26 | Markdown | W1 own DEV justification,3-5 sentences |
| 27 | Markdown | DEV comparison and13-label table checkpoint |
| 28 | Markdown | Task6 exact six-tool signatures/results/mutation demo |
| 29 | Code | Task6 implementation placeholder |
| 30 | Markdown | Task7 JSON protocol, AGENT_RULES, AgentResult, loop/recovery/demos |
| 31 | Code | Task7 implementation placeholder |
| 32 | Markdown | A01/A10/A16 behavior checkpoint |
| 33 | Markdown | Task8 verifier/gate/guarded_agent and independent32-ticket report |
| 34 | Code | Task8 implementation placeholder |
| 35 | Markdown | Zero-error audit targets and status-word verifier limitation |
| 36 | Markdown | Task9 async retries/timeouts/semaphore/logs/flaky demo |
| 37 | Code | Task9 implementation placeholder |
| 38 | Markdown | Task10 final both-model TEST benchmark/model choice |
| 39 | Code | Task10 implementation placeholder |
| 40 | Markdown | W2 own production recommendation,4-6 sentences |
| 41 | Markdown | TEST tables/log/model-selection checkpoint |
| 42 | Markdown | Task11 FastAPI/schema/correlation/events/422/demo requirements |
| 43 | Code | Task11 implementation placeholder |
| 44 | Markdown | Task12 exact five mandatory tests and injected callers |
| 45 | Code | Task12 implementation placeholder |
| 46 | Markdown |5/5 checkpoint; real happy path vs stand-in failures |
| 47 | Markdown | End-to-end summary instructions |
| 48 | Code | Provided _summary; reads required globals and prints budget/wall time |
| 49 | Markdown | Closing note3-5 lines, all failed targets, own per-model token totals |

## Critical constants and helper behaviors

- Groq endpoint: https://api.groq.com/openai/v1. SMALL/LARGE prescribed exactly.
- HTTP_TIMEOUT_S=30, MAX_TOKENS=800; agent calls override max_tokens=1000.
- temperature0, JSON mode, reasoning_effort low. SDK clients max_retries0.
- TPM_BUDGET=6500, RPM_BUDGET=25, rolling60s per model; MAX_TRIES=3.
- RETRYABLE covers rate limit, API timeout, connection and server errors only.
- `_backoff` includes jitter even with retry-after; Task9's separate
  backoff_seconds must follow its own stated contract (retry-after cap60, otherwise jitter).
- `_cache_key` includes model/messages/JSON/max_tokens/temp/reasoning; no TTL or
  policy/DB version. Non-Colab cache default is OS temp/ticketsense_cache; TS_CACHE_DIR
  overrides; Colab can use Drive when enabled. `_save_cache` uses temp file+replace.
- `_finish`/`_from_cache` keep USAGE; cached answers retain historical usage/latency.
  `_settle` pairs first unsettled reservation rather than a per-request ID; concurrent
  completions may attribute reservation order imperfectly. Do not modify provided helpers;
  treat multiworker/distributed pacing as future work.
- garbage_llm and broken_llm use no inference; flaky_allm fails429 then timeout,
  then calls real allm. Neither running Part0 nor flaky demo is an offline inspection.
- PRICES is the notebook's2026-12-08 snapshot, USD/million input/output:
  SMALL0.17/0.36, LARGE0.33/0.71. No external pricing verification was performed.
- TODAY='2026-12-08'; Random7 builds mock orders; Random2026/7 builds fixtures;
  Task2 requires Random42. Do not replace TODAY with the current date.
- Fixed HOLDING_REPLY and ASK_ID_REPLY must be reused. Six ACTIONS and four
  AGENT_INTENTS are separate from the13 classification LABELS.
- refund_allowed is a provided business eligibility predicate; expected_action,
  breaks_policy and wrong_facts serve fixtures/audits, never runtime decisions.
- AMOUNT_RE supports INR/Rs/rupee-prefixed integers with commas. It is not a
  complete decimal/currency parser. Existing audit coverage remains unchanged.
- log_json stores and optionally prints safe JSON; run_tests returns(passed,total).
  _summary compares API tuple equality, so independently require exactly five tests.
- Required result globals: DEV_RESULTS, WINNER, AGENT_MODEL=LARGE, AGENT_REPORT,
  TEST_RESULTS, CHOSEN_MODEL, API_TESTS plus the prepared datasets/prompts/schemas.

## Protected-file baseline

Both notebooks SHA256:
`e92ac4f003945988f71ff5487b3f13b27b9b107413112c834803cc3306ae5ee8`.

Empty main.py SHA256:
`e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.

Those three protected hashes were recorded before foundation edits. Final Phase1
verification compares against this baseline. `.env` was neither opened nor hashed.
The repository has no commits on main; no history rewrite or commit is part of this phase.

## Phase 1 verification performed

- Reused the existing Python3.13.7 interpreter at `.FDE_Capstone/Scripts/python.exe`.
- Verified all8 requirements.txt pins against installed importlib metadata; no install
  or upgrade. `pip check` reported no broken requirements. This is metadata integrity,
  not application/SDK/Groq runtime compatibility or a clean-machine install test.
- Confirmed both notebook hashes and main.py hash match the pre-edit baseline.
  Both notebooks still have50 cells,20 code cells,12 code placeholders and no outputs
  or recorded executions. No notebook definition or helper was executed.
- Verified all14 expected foundation/document files are present and nonempty,
  including the8 requested architecture documents and this source-review addition.
- Checked14 relative Markdown links resolve and code fences balance. Found16
  Mermaid blocks, including exactly11 sequence diagrams. Mermaid rendering was not
  validated; no renderer/package was installed for this documentation phase.
- Parsed the16 official traceability rows and verified their marks sum to100.
- Checked ignore behavior for .env, .env.local, both environment names, references,
  original notebook, Python/notebook/test/inference caches and representative secret
  filenames. The placeholder example, working notebook and deliverables remain visible.
- Git remains on main with no commits; all deliverables are unstaged/untracked.
  `git diff --check` returned no output; with no tracked files, this is not sufficient
  by itself, so the new documents were also read/checked directly.
- Newly created .env.example was checked against its known placeholder. Existing
  .env was not opened, loaded, printed or hashed. No credential validity claim is made.
- No application tests, LLM evaluation, dataset download, API server or inference
  was run. All application acceptance targets remain pending, not passed.

## Provided helper signature inventory

Generated from AST inspection only, with source parameter defaults retained.
No function bodies were executed. Required new interfaces are listed in LLD.md.

| Cell | Provided signature |
|---|---|
| 5 | `running_in_colab()` |
| 5 | `find_groq_key()` |
| 7 | `make_clients()` |
| 7 | `pick_cache_dir()` |
| 7 | `_save_cache()` |
| 7 | `_request(model, messages, json_mode, max_tokens)` |
| 7 | `_cache_key(model, messages, json_mode, max_tokens)` |
| 7 | `_estimate_tokens(messages)` |
| 7 | `_try_reserve(model, est)` |
| 7 | `_settle(model, tokens)` |
| 7 | `_wait_for_room(model, messages)` |
| 7 | `async pace(model, messages)` |
| 7 | `retry_after_of(err)` |
| 7 | `_backoff(attempt, retry_after=None)` |
| 7 | `_note_daily_limit(err)` |
| 7 | `_finish(model, messages, response, t0, call_id, key, use_cache)` |
| 7 | `_from_cache(model, key, call_id)` |
| 7 | `llm(messages, model, json_mode=True, max_tokens=MAX_TOKENS, call_id=None, use=None)` |
| 7 | `async allm(messages, model, json_mode=True, max_tokens=MAX_TOKENS, call_id=None, use=None)` |
| 7 | `make_api_error(kind)` |
| 7 | `garbage_llm(messages, model, **kwargs)` |
| 7 | `broken_llm(messages, model, **kwargs)` |
| 7 | `reset_flaky()` |
| 7 | `async flaky_allm(messages, model, **kwargs)` |
| 8 | `estimate_cost(input_tokens, output_tokens, input_price, output_price)` |
| 8 | `tokens_for(call_id_prefix, live_only=False)` |
| 8 | `percentile(values, p)` |
| 8 | `print_table(rows, columns=None, title=None, width=48)` |
| 8 | `log_json(**fields)` |
| 8 | `run_tests(tests)` |
| 8 | `budget_report()` |
| 10 | `days_since(iso_date)` |
| 10 | `_make_orders()` |
| 10 | `reset_db()` |
| 10 | `refund_allowed(order)` |
| 10 | `expected_action(intent, order)` |
| 10 | `breaks_policy(action, order, intent)` |
| 10 | `wrong_facts(reply, order_id)` |
| 10 | `fill_placeholders(text, order_id, rng)` |
| 12 | `norm(text)` |
| 12 | `_by_intent(rows)` |
| 12 | `_plain(r)` |
| 12 | `_only_order_placeholder(r)` |
| 12 | `_pick_order(test)` |
| 12 | `_recent(o)` |
| 48 | `_summary()` |

## Top-level assignment inventory

Names below were inspected as source, never evaluated. Some are mutable state or
temporary fixture variables rather than constants. No credential values are included.

| Cell | Assignment target |
|---|---|
| 3 | `START_TIME` |
| 5 | `GROQ_BASE_URL` |
| 5 | `SMALL` |
| 5 | `LARGE` |
| 5 | `IN_COLAB` |
| 5 | `_groq_key` |
| 7 | `SAVE_CACHE_TO_DRIVE` |
| 7 | `HTTP_TIMEOUT_S` |
| 7 | `MAX_TOKENS` |
| 7 | `(client, aclient)` |
| 7 | `CACHE_DIR` |
| 7 | `CACHE_PATH` |
| 7 | `USAGE` |
| 7 | `TPM_BUDGET` |
| 7 | `RPM_BUDGET` |
| 7 | `_WINDOW` |
| 7 | `_DAILY_WARNED` |
| 7 | `RETRYABLE` |
| 7 | `MAX_TRIES` |
| 7 | `FLAKY_FAILURES` |
| 7 | `_flaky_seen` |
| 8 | `PRICES` |
| 8 | `LOG_LINES` |
| 8 | `SHOW_LOGS` |
| 10 | `TODAY` |
| 10 | `ACTIONS` |
| 10 | `HOLDING_REPLY` |
| 10 | `ASK_ID_REPLY` |
| 10 | `POLICY` |
| 10 | `POLICY_TEXT` |
| 10 | `ORDERS` |
| 10 | `ORDER_IDS` |
| 10 | `DB` |
| 10 | `AMOUNT_RE` |
| 10 | `_NAMES` |
| 10 | `_CITIES` |
| 10 | `_COUNTRIES` |
| 10 | `_ACCOUNTS` |
| 10 | `_by_status` |
| 12 | `raw` |
| 12 | `ALL_ROWS` |
| 12 | `IN_SCOPE` |
| 12 | `LABELS` |
| 12 | `CATEGORY_OF` |
| 12 | `AGENT_INTENTS` |
| 12 | `_GROUPS` |
| 12 | `_rng` |
| 12 | `SAMPLE` |
| 12 | `_rng` |
| 12 | `_used_orders` |
| 12 | `_AGENT_PLAN` |
| 12 | `AGENT_SET` |
| 12 | `RESERVED` |
| 12 | `_gold` |
