# Phase 14A | pre-change requirements

-  O-T01   Task 1; NB 14-16; playbook p.7  ( 6  marks)
-  O-T02   Task 2; NB 17-19; p.8  ( 8  marks)
-  O-T03   Task 3; NB 20-21; p.8  ( 6  marks)
-  O-T04   Task 4; NB 22-23; p.9  ( 10  marks)
-  O-T05   Task 5; NB 24-25,27; p.9  ( 8  marks)
-  O-W01   Written answer 1; NB 26; pp.9,12  ( 3  marks)
-  O-T06   Task 6; NB 28-29; p.9  ( 6  marks)
-  O-T07A   Task 7a; NB 30-32; pp.9-10  ( 6  marks)
-  O-T07B   Task 7b; NB 30-32; p.10  ( 6  marks)
-  O-T08A   Task 8a; NB 33-35; p.10  ( 6  marks)
-  O-T08B   Task 8b; NB 33-35; p.10  ( 6  marks)
-  O-T09   Task 9; NB 36-37; pp.10-11  ( 10  marks)
-  O-T10   Task 10; NB 38-39,41; p.11  ( 6  marks)
-  O-W02   Written answer 2; NB 40; pp.11-12  ( 3  marks)
-  O-T11   Task 11; NB 42-43; pp.11-12  ( 6  marks)
-  O-T12   Task 12; NB 44-46; p.11  ( 4  marks)

## Candidate reconciliation

The source index above gives the exact controlling task cells and playbook pages. The requirements below condense those instructions. Numbers refer to cell IDs with the sta- prefix in [the candidate](TicketSense_Phase14A.ipynb). Historical means the extract is display-only. Parent means the unchanged [older submission](../TicketSense_Final.ipynb). The two right columns concern any additional model work and the instructor decision still needed for full credit evidence.

|Item|Marks|Required behavior or output|Implementation|Evidence and validation|Remaining limitation|Fresh inference|Clarification|
|---|---:|---|---|---|---|---|---|
|1|6|Role, content, output, 12 intents plus OTHER, JSON-only SMALL, invalid handling, 20 SAMPLE checks, accuracy, tokens and cost/1k|015, run_sample|archive-sample shows historical 16/20, 6,155 + 613 and USD 0.063352/1k|Mixed 12 hits and eight live in original session|20 if repeated cold|Accept historical SAMPLE?|
|2|8|Map labels, first normalized duplicate, exclude RESERVED, seed 42, placeholders, required IDs and fields, distribution and three DEV examples|012, 018|phase2-dataset-validation rebuilt 30/60/30, each named label 2/4/2 and OTHER 6/12/6|Exact public Arrow encoding needed|No|Portable file setup exception|
|3|6|Strict TicketLabel, 13 labels, high/low, summary up to 120 chars, discard reasoning only, invalid returns None|021|021 and phase3-schema-tests executed official five examples and boundary cases|Schema cannot prove correctness|No|No|
|4|10|Three versioned prompts, 12+3 POOL examples, original text, classify with injected caller, validation, safe routing, tokens, latency, three DEV checks per prompt|023, phase3-budget-control|Nine synthetic checks and source isolation passed. archive-smoke has nine historical decisions|Extract omits customer summaries, no fresh generation|9 if required|Accept extracts?|
|5|8|score and run_eval for three full DEV runs, accuracy, invalid/human rates, recall, category, latency, tokens, cost, comparison and accuracy then token tie-break|025, run_dev|Offline arithmetic and selection fixtures passed. archive-dev displays measured three-way 28/30 tie|Current WINNER unset. Only v1 DEV receipt subset sealed here|90 cold|Accept stored reports?|
|W1|3|Three to five sentences on winner, margin, token trade-off, confused labels and 30-ticket uncertainty|026|Retained measured rationale with archive-dev|Historical comparison, no tuning|No|No separate question|
|6|6|Six exact mock tools, reads detached, placed/packed cancellation and processing refund, unknown order, repeat refusal, policy and handoff|029|Original demo executed, phase4-tool-tests 19/19 and reset|No external payments or handoff|No|No|
|7a|6|Role, date, JSON command and final formats, six tools, actions, lookup, deadlines, amounts and missing ID rules|031, AGENT_RULES, FIRST_STEP, NEXT_STEP|Frozen A1 source comparison and offline probes|Review version only|No for source|Approve revision for grading?|
|7b|6|AgentResult, six-step ReAct loop, validate commands, malformed JSON, bad arguments, API errors, escalation, A01/A10/A16 steps, gold and reply|031, phase5-live-demo|Scripted cancellation checks passed. Parent phase9e-agent-evidence-audit is B0 only|No A1 demonstrations|Yes if adopting A1|Approve aligned demonstration plan|
|8a|6|ID, money, dates, tracking, placeholders, lookup, same-run cancellation in both directions, refund bounds, intent, identity on pass and exact safe copy on failure|034, guarded_agent|a1-contract-probes exercised accepted and rejected facts and transactions. See detailed audit|A1 uses field parsing, stricter than simple seen membership and different from literal regex recipe|No for contract tests|Confirm equivalence and Part 0 editing limits|
|8b|6|LARGE, reset for 32, raw and gated vs gold, first problem table, independent facts and policy audits, p4 token report|phase7-agent-audit|archive-ledger and parent phase9bc/phase9e agent evidence tables. A0 11/32, B0 26/32|A0 missed target. Previously seen B0 scenarios. No A1 AGENT_REPORT|Yes for A1|How should aligned evidence and first score coexist?|
|9|10|Async, semaphore 3, ordering, 30s timeout, up to three attempts, exponential jitter, Retry-After, logs, IDs, fallback, two flaky WINNER calls|037|concurrency-check and archive-retries. Original two requests reached attempt three on cache|Real 429 stops, simulated retries tested. No current WINNER demo|2 cold after injected faults|Accept cached demo and real-429 stop?|
|10|6|Concurrent full model batches, SHOW_LOGS off then three lines and restore, score both, TEST_RESULTS, model/category tables, choose by rule|039|concurrency-check, archive-logs, archive-test. Both 50/60, SMALL by cost|Historical staged run lacks concurrent evidence, 85% unmet, variables unset|120 cold if required|Accept staging with serialized SDK proof?|
|W2|3|Four to six sentences on production choice, both accuracy and cost figures, p95, daily cost at 5,000, risks, switch criterion and agent|040|Retained historical model rationale, aligned to archive-test|No fresh TEST evidence|No|No separate question|
|11|6|Injected FastAPI app, validated input and output, health, POST, 422 before inference, IDs, deterministic routing, verification, safe failure, logs, two demos with status, header and JSON|043|api-offline and archive-api. Prior A01 fresh, TEST-49 cached|Original full JSON bodies absent from checkpoint, A1 demos absent|Yes for aligned evidence|Confirm required demo display and cache rules|
|12|4|Health, invalid requests, real shipped happy path with ID, garbage and unavailable callers, run_tests and API_TESTS|045|api-offline 4/4. Historical archive-api 5/5 including live happy path|No candidate happy path or current API_TESTS|Yes for aligned happy path|Confirm fresh live requirement for chosen revision|
|Available|100|16 items|All mapped|No grade assigned|Release remains blocked|||

**Cross-cutting.** The unchanged course summary in 048 and the note in 049 separate final-session usage from archived costs. The playbook's restart, Run All, visible outputs and private delivery expectations still need final validation. The live independent agent study, alternative classifiers, external challenge and portfolio are supplementary only.
