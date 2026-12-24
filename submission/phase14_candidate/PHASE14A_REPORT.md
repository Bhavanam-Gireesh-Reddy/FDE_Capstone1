# Phase 14A · Academic submission review

**Plan C remains the recommendation. Offline remediation passed. Final submission is on hold.** The [candidate](TicketSense_Phase14A.ipynb) is a separate review copy, not a replacement for the graded evidence. No new inference, official assessment, holdout scoring, model fitting, installation, commit, upload or deployment occurred. The independent agent study remains NO-GO.

## What changed and why

The previous bootstrap created a cache directory and tolerated a missing JSON cache. Its later recovery branch treated a missing usage ledger as a specific historical incident. It tried to stat the absent cache and required an exact 12-entry recovery set, then reconstructed older accounting. A fresh machine could not meet those conditions. The candidate separates installation checks, data preparation, authenticated live admission and receipt verification. It never infers capacity from a missing ledger. The old recovery code is preserved only in the parent.

The course's Part 0 setup is ordinarily fixed. The review copy changes the setup and transport boundary explicitly. This is a **course approval question**. It keeps the original model identifiers, request construction, prompts, prices, scoring, seeded order fixtures, grading helpers, tool definitions, API definitions, tests and summary. No inserts restore a score into a grading variable. See [README](README.md) for the execution contract, [traceability](TRACEABILITY.md) for all 16 items worth 100 available marks and [changes](CHANGES.md) for scope.

|Mode|What actually works here|Boundary|
|---|---|---|
|Offline default|Setup, local dataset, fixtures, deterministic tests and labeled archive rendering|Works without any private state or credentials. Full data work requires the pinned public train Arrow file.|
|Restricted replay|Integrity checks for a 30-response subset of original SMALL v1-zero DEV, including model, content, messages, settings and ordering against reconstructed DEV keys|No classifier was rerun. Only receipt validation and negative requests were exercised. The private replay artifact is deliberately excluded. No live fallback.|
|Fresh live|Explicit non-caching dispatch path with preserved sync/async guard, separate receipts and persistent attempt recording. Only mocked transport tested.|Requires fresh human-reviewed account evidence bound to an actual ledger, credential and model availability check, approval, per-model room and a single writer. Neither provider availability nor live readiness has been established.|

The live path treats operator-provided headroom as a trust boundary. It does not independently authenticate a provider balance or initialize an unused account. No legacy directory is discovered. A successful live receipt cannot silently satisfy a new call. No unattended cross-session continuation is authorized. A full cold start needs a reviewed continuation plan because even before API work, SAMPLE, prompt smoke, DEV, Task 9 and SMALL TEST sum to 181 first-attempt SMALL calls without reuse. That needs at least three 90-request windows with retry reserves, possibly more under token constraints.

### Provenance and replay limitations

The private v1-zero subset was constructed only inside an isolated test directory. The full 30-key list is derived from original prompt content, model, messages, JSON mode, maximum tokens, temperature and reasoning setting. The builder matches each receipt's token fields and recorded latency to the stored completed DEV checkpoint in order. The whole canonical subset, including model output, must match digest `f4aa4f3cc725737fdd1041bdf589df46f68de677e630922d0872f11e8a202532`. The v1-zero system digest is `46767e65b2bda3ee8ce35930e5c3440a5025e757cde960d5b56e6d4bf4f6a9d4`. A wrong model, prompt, query or maximum token setting failed. The original cache seal supplies local provenance, not cryptographic proof of provider authorship. Digest controls protect against accidental drift, not an editor changing both code and references.

Complete replay has **not** been established. There is no approved portable per-request manifest and sanitized receipt set covering every SAMPLE, smoke, other DEV, TEST and agent/API turn. Old A0/B0 transcripts cannot establish A1 behavior. The API summary lacks complete returned bodies, and a cached answer cannot demonstrate a new live happy path. A replay bundle would need permission, minimal disclosure review and independently pinned request-to-receipt mappings for the selected version. Raw outputs can contain ticket-derived content. No private response bundle, key, usage history or local manifest is proposed for distribution.

## Task 8a · contract audit

Reference cell 33 explicitly requires an unchanged passing result, otherwise a new AgentResult with ESCALATE, HOLDING_REPLY, needs_human true and the prescribed first-problem prefix. The submission's B0 reconstruction can change the result before the gate decides whether to send it. Even when its revised message is accurate this conflicts with the literal unchanged-pass requirement. The B track remains research evidence. The review copy includes the existing frozen A1 controller and verifier sources in 031/034, checked against the originals after trimming file-edge whitespace. This is a compatibility proposal only. No A1 adoption or score is implied.

|Contract|Candidate check and qualification|
|---|---|
|Order IDs and lookup|A1 binds recognized ID claims to a single observed target, rejects mismatched IDs, and requires a successful lookup for SHARE_STATUS, CANCEL_ORDER, OFFER_RETURN and START_REFUND. Probes rejected all four missing-lookup cases.|
|Amounts|A1 matches typed order/refund amounts, valid currency syntax and policy evidence. The independent fixture oracle uses the official AMOUNT_RE and serialized observations. Correct INR, ₹ and Rs. examples passed. ID digits masquerading as money failed. A1 uses a custom typed parser rather than calling AMOUNT_RE inside verify. Confirm whether equivalent or stricter behavior satisfies the literal implementation direction.|
|Date, tracking, placeholders|Supported ship date, ETA and tracking passed. Foreign dates and tracking, swapped ETA, bracket and brace placeholders failed. Typed comparison is stricter than presence in serialized observations. It may reject valid free prose or accept normalized surface variants outside a literal comparison.|
|Cancellation in either direction|The accepted receipt was bound to a single authorized target and the run. Wrong closing action and intent were rejected. Negation and another target prevented mutation. The gate does not roll back an earlier write. Pre-execution authorization is essential.|
|Refund|Successful delivered lookup, null refund, correct intent, 0–7 days inclusive and INR 5,000 inclusive. Day 7 at 5,000 passed. Day 8, 5,001, an ineligible state and an intent conflict failed. This is eligibility only.|
|Gate and orchestration|Passing object identity, unchanged input, exact copy fallback, preserved database and first problem were checked. guarded_agent applies gate directly to run_agent. LARGE and the official independent grading helpers remain separate from decisions.|

There were 28 passing gate assertions and two blocked writes. This finite test set does not prove universal semantic or authorization safety. In separate Phase 13E negative probes both A0 and B0 made three unauthorized mock writes in eleven attempts. A1 and B1.1 have no measured live accuracy. The [historical forensic audit](../../docs/phase12d_agent_root_cause_analysis.md) identified unnecessary verification rejection in 11 of the original 21 misses. No change was made to a frozen architecture. Any A1 adoption needs aligned demonstration, full Task 8b and API evidence unless the course team explicitly permits another route.

## Task 10 · scheduling and evidence

Reference cell 38 requests a complete 60-row batch for each model scheduled together, with three logs, restored logging, two score tables and model selection. The parent used asynchronous functions and could gather two admitted prefixes, including an empty prefix. Existing live sessions were staged and resumed. They do not establish simultaneous launch of two full model batches.

The candidate requires full per-model admission first. It schedules both complete batches with asyncio.gather, uses ordered classify_batch calls and restores SHOW_LOGS even on failure. It checks complete ordered outputs before publishing TEST_RESULTS or CHOSEN_MODEL. An injected two-batch barrier would fail if scheduling were sequential. Two sets of 60 synthetic inputs produced 120 logs and preserved row order. A separate SDK fixture used the real attempt lock and a fake transport, with measured peak concurrency one. No live concurrency is claimed. Serialized pacing remains required.

A fresh Task 10 run would require **120 first attempts**. Each model needs 60 requests plus two retry slots. Input-byte framing and maximum completion reservations total 157,036 per model plus 5,264 reserve, or **162,300 tokens per model**. Individual reservations span 2,588–2,632. Each model fits one otherwise empty rolling window, with 28 local slots and 17,700 conservative tokens unallocated at admission. Minute reservations permit two per model per 60.1 seconds, implying roughly 30 minutes or more with interleaving. Latency, retries, existing use and provider headers can extend this. Recorded usage was 28,815 SMALL and 29,061 LARGE tokens, a combined estimated USD 0.01633719 at the notebook prices. Those are historical observations, not a new quote or assurance of quota.

## Outputs and assessment

The original 73-cell submission mixed recorded outputs, absent counts, pending text, old 86/120 progress, a cache-only Task 9 assertion and restored grading literals. Its source and output fingerprints remain in [baseline.json](baseline.json). All inherited outputs and counts were discarded **in the new copy only**. The new copy has 71 cells, 38 executed code cells, 29 with recorded streams, nine silent definitions or setup cells and zero saved errors. The closing Markdown was shortened after execution. No executed code or recorded stream was changed. Archive cells parse pinned extracts from the preserved submission, DEV checkpoint, API evidence, Phase 12 metrics and current ledger. They display past results, never current predictions.

|Evidence|Status in review copy|
|---|---|
|Tasks 1–5 and W1|Historical 20 SAMPLE decisions, nine smoke summaries, all DEV reports and W1. Fresh deterministic splits, label validation, injected classifier and metric checks. All prompts historically tied at 28/30, v1-zero selected by token use.|
|Task 6|Actual six-tool demo executed. 19/19 tests passed and the original database was restored.|
|Tasks 7–8|A1 probes only. Original A0 11/32 (34.375%) missed 80%. B0 26/32 (81.25%) was a non-independent live remediation retest. Each recorded zero official unverified replies and policy violations. Neither score is A1. Keep the two original per-ticket tables and demonstrations in the parent, separate from the candidate.|
|Tasks 9–10 and W2|Two historical flaky-call logs with three attempts each, three original TEST log entries, historical comparison and W2. Both scored 50/60 (83.33%), one short of 51/60. SMALL was cheaper. No fresh official demo or benchmark.|
|Tasks 11–12|Historical A01 live and TEST-49 cached summaries, four original offline tests plus historical live shipped happy path, 5/5. New application tests passed 4/4 offline. Live happy path and complete response bodies are missing for A1.|
|Summary and closing|Original summary executed without injecting WINNER, TEST_RESULTS, AGENT_REPORT, CHOSEN_MODEL or API_TESTS. Uncomputed checks are visible. The note reports session cost separately and explains misses.|
|Optional research|All 120 pairs completed. LLM 100/120, SVM 120/120 on the same corpus. SVM 46/130 externally. Hybrid blocked seven wrong admissions and retained 27 correct admissions, with five still missed and escalations rising from 32 to 44. Classification labels did not improve.|

## Ledger reconciliation

The first 379 events reconcile by model and token totals to the historical through-API checkpoint. The final 180 SMALL events are supplementary, including 60 development and 120 paired calls. No logical replay totals were added to physical attempts.

|Scope|Attempts|Successes|Input|Output|Known tokens|Estimated USD|
|---|---:|---:|---:|---:|---:|---:|
|Academic work through API, SMALL|175|172|78,686|8,547|87,233|0.01645354|
|Academic work through API, LARGE|204|201|177,511|13,371|190,882|0.06807204|
|Supplementary SMALL|180|180|87,340|8,876|96,216|0.01804316|
|Cumulative|559|553|343,537|30,794|374,331|0.10256874|
|This offline pass|0|0|0|0|0|0|

SMALL cumulative 183,449 and LARGE 190,882. Through-API totals include historical development, demonstrations and remediation, not just final scored requests. Twelve legacy successes are counted once. Three legacy 429s and three connection failures have unknown token costs. Amounts above use known tokens at the provided price snapshot, not invoices. Historical caching includes 12 SAMPLE hits, two Task 9 hits and a cached API demo. Simulated failures consumed no provider retries. The ledger does not label every retry or cache retrieval. No exact all-time hit or retry count is asserted.

## Validation and release decision

Separate IPython processes ran in temporary working directories with isolated home and cache variables, no inherited provider secret, no repository imports for the candidate and a network-denying audit hook. Only Python's Windows loopback wakeup socket pair was allowed. Early testing found a blocked event-loop pipe and a process shutdown error. Narrowly permitting the pipe and closing the loop and history manager resolved both. The final suite exited successfully. No installation or fresh-machine test occurred. This is **not** a certified Jupyter clean-kernel live Run All.

- Blank environment, missing ledger, absent receipt file and altered receipt file each stopped at the intended boundary. The complete offline run used a copied public Arrow file and the existing Python 3.13.7 environment.
- Five schema examples and 19 boundary cases passed. Task 2 rebuilt both normalized and rendered splits, including reserved-record and identifier checks. Nine classifier fixture cases, score arithmetic, ordering, retry and fatal fallback, the API subset and the controller probes passed.
- Separate ephemeral SDK fixtures verified rejection of stale, unbound or non-exclusive reviews, both daily cap boundaries, serialized transport, settlement, retained unknown charge and a 429 latch with no retry. Those fixtures never touched real state.
- All 144 original file hashes matched. The Phase 13F.0 verifier confirmed 63 unchanged plus three previously authorized advances, 18 foundation files, all five architecture identities, 120 paired records, 553 cache entries and 559 ledger events. Seal SHA-256 is `58fde6a16540c82488ab4dbb69e47ae541ee0ff1b840c37fcec8a5701e027f3d`. This includes historical manifests, official and API evidence, Phase 12D/12E findings, external challenge and authorization findings. No historical ZIP was written.

### Recommended Phase 14B

1. Obtain a written course ruling on permitted Part 0 changes, typed verification versus literal regex behavior, evidence replay, staged concurrent scheduling, original versus aligned scores, required response displays and an acceptable multi-window Run All. Confirm naming, private ZIP route, authorship disclosures and the exact December 30 LMS cut-off. No course contact has been made.
2. Secure explicit selection and authorization before any aligned inference. If A1 is chosen, budget at least 35 LARGE first turns for three demos and 32 cases, typically multiple turns each, up to 210 agent steps before retries. A 7,000-token oversized turn cannot be solved by waiting. Two API demos and the live test add at least three SMALL classifications and two LARGE first turns if expected routing holds, with further turns likely. Add Task 10 only if staged evidence is rejected. Verify current provider room and retry allowance before scheduling. No independent study is required.
3. Approve any necessary cross-window evidence restoration before executing. Validate the selected version from a restarted kernel, retain real counts, logs, bodies and costs, and reopen the final package on December 28–29. Target private submission December 29 ahead of the December 30 deadline. If course rulings remain open, disclose limitations rather than substituting scores. No ZIP replacement or submission is authorized here.
