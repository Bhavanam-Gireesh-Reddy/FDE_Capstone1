# Risk register

Reviewed 2026-12-15. Likelihood/impact are qualitative planning judgments, not measured
failure probabilities. Owners are logical engineering responsibilities, not assigned
people. Open means mitigation is designed but application controls have not been built.
No production-readiness or achieved safety claim follows from this register.

| ID / category | Risk and trigger | Likelihood / impact | Mitigation and verification | Owner | Status / release |
|---|---|---|---|---|---|
| R01 Security | Credential copied into code, notebook outputs, logs, commit or archive | Medium / Critical | Never inspect .env in Phase1; ignore secrets; placeholder example; later presence-only redacted artifact scanning; review allowed files before sharing; rotate through provider if an actual leak is found | Security/release | Foundation controls present; artifact review pending |
| R02 Evaluation | TEST enters demonstrations or tuning; invalidates evaluation and source warns of zero marks | Medium / Critical | POOL-only example provenance, separate normalized raw splits, freeze WINNER before TEST, final once-per-model report | Data/evaluation | Open V1 |
| R03 Model/transaction | High-confidence wrong intent triggers cancellation contrary to customer wish | Medium / Critical | High is uncalibrated; preserve original text; route allowlist, conservative ambiguity handling and proposed target/authorization checks; authenticated explicit consent in V2 | Router/tools | Residual V1 risk; V2 authorization needed |
| R04 Transaction | Post-execution gate suppresses a response after DB already changed | Medium / High | Pre-state guard inside cancel_order, no blind retry, retained execution evidence, human reconciliation in V2; do not claim rollback | Tools/verifier | Open V1, durable mitigation V2 |
| R05 Policy | Shipped/delivered order cancelled or boundary refund ineligible | Medium / High | Re-read DB at mutation; placed/packed only; age7/8 and amount5000/5001 tests; intent checks in verify; independent breaks_policy audit | Tools/verifier | Open V1 |
| R06 Model | Prompt injection requests arbitrary tool, different order, fake observation or role override | Medium / High | Static six-tool registry, type/argument checks, original-target binding E, evidence from Python tools only; no eval/exec; scripted adversarial tests | Agent/tools | Open V1 |
| R07 Factual | Regex fact membership passes misleading status words, implied promises or cross-order facts | High / High | Preserve official checks, document limits; typed same-order evidence and semantic templates as extensions; independent wrong_facts audit; fresh adversarial cases later | Verifier/evaluation | Known V1 limitation |
| R08 Cache | Cached model action is stale when order state/policy changes | Medium / High | No tool/final response cache; execute fresh guards/tools/gate every run; keep V1 fixtures stable; policy/DB version + TTL production cache design in V2 | Gateway/tools | Residual V1; V2 controls deferred |
| R09 Concurrency | Shared DB resets/races corrupt agent evaluations or live requests | Medium / High | Sequential agent runs with reset per ticket; no concurrent mutation tests; controlled single-process usage; per-order atomicity/storage before deployment | Runtime/evaluation | Open V1 usage constraint |
| R10 Reliability | Retry multiplication, quotas exhausted or requests wait without total deadline | High / Medium | Verified10 RPM/100 RPD/8k TPM/200k TPD; targets8 RPM/>=7.5s/90 rolling24h/7k TPM/180k rolling24h; actual concurrency1; persistent attempt guard; SDK retries0; real429 stops with no retry; other errors have one retry owner | Gateway/batch | Recovery controls implemented and simulated-tested; overall endpoint SLA deferred |
| R11 Provider | Required model unavailable or rate/pricing changed | Medium / High | Prescribed identifiers only; authorized availability check before live run; report blockage instead of substitution; label course rates as dated snapshots | Gateway | Unverified live; no inference in Phase1 |
| R12 SDK | Installed SDK exception/request transport incompatible with notebook test doubles | Medium / Medium | Preserve httpx2 fallback path; deterministic construction checks later; verified direct pins and pip check; no speculative package upgrades | Environment | Metadata check passed; runtime compatibility untested |
| R13 Data | Dataset revision/order drift changes seeded splits or has duplicate semantics | Medium / High | First normalized duplicate, RESERVED exclusion, raw/rendered provenance checks; record revision/fingerprint E at authorized ingestion; do not change prescribed seed algorithm | Data | Dataset not downloaded in Phase1 |
| R14 Evaluation | Small DEV30/TEST60/agent32 yields unstable apparent improvement | High / Medium | W1 uncertainty, per-label/per-category tables, deterministic selection; later fresh data/calibration; never tune final TEST | Evaluation | Known sample-size limitation |
| R15 Metrics | Cached latency treated as live wall time; failed attempts missing from usage | High / Medium | Distinguish historical gateway metrics, request duration and new live tokens; budget_report exclusions; disclose helper's incomplete failed-attempt billing coverage | Metrics | Open V1 reporting discipline |
| R16 Delivery | Working notebook diverges from reference interfaces or changes grading helpers | Medium / High | Immutable reference checksum, all-cell review, preserve Part0, per-task acceptance map and final clean execution | Notebook/release | Phase1 hashes unchanged; implementation pending |
| R17 Operational | Simulated START_REFUND or handoff described as real payment or staffed response | Medium / High | Explicit simulation docs; no new refund execution tool; durable adapters/review case in V2; holding reply is source text, not an SLA | Product/runtime | Known V1 capability boundary |
| R18 Privacy | Required order snapshot or validation detail contains customer data | Medium / High | No raw logs, allowlisted counts/class names; private cache and notebook review; redaction/data minimization before real customer deployment | API/observability | Open V1; real data blocked pending V2 |
| R19 Delivery | Public GitHub instructions conflict with user no-publication rule | Medium / High | User restriction wins; ignore originals/PDFs; no commit/push now; review even derived docs before permission-based sharing | Release | Foundation controls present |
| R20 Administrative | 'Ungraded' banner versus grading instructions; ten-day deadline lacks start date; 'three ways' but two documented | High / Medium | Preserve 100-mark checklist; ask course/user to confirm due date/channel/name before submission; do not invent deadline | Delivery | Open administrative decision |
| R21 Scope | UI, RAG, framework, cloud or infrastructure work delays V1 | Medium / High | Notebook-first release gate; no optional infrastructure; V2/V3 separately approved | Architecture | Controlled Phase1 |
| R22 Testing | FakeAI thought fully offline but flaky_allm third attempt calls real gateway | Medium / Medium | Scripted offline callers for unit checks; label provided flaky demo as live; approval before tokens | Test/gateway | Documented; future execution controlled |
| R23 Quality | All tests reported passing with empty list or skipped real happy path | Medium / High | Verify five exact names and API_TESTS=(5,5); real shipped-order happy path; provided summary alone insufficient | API/test | Open V1 |
| R24 Environment | Notebook uses system Python or setup installs missing packages unexpectedly | Medium / Medium | Explicit existing interpreter/kernel; no second venv; avoid executing Part0 during inspection; no installations in Phase1 | Environment | Python3.13.7 verified |
| R25 Error handling | Classifier/response/log exception escapes as HTTP500 or duplicates events | Medium / High | Protect orchestration/fallback construction, output contract, one final logging site, dedicated422 handler, injected failure tests | API | Open V1 |
| R26 Authorization | Order ID possession grants access to another person's order in a public demo | High if public / Critical | Keep mock/private V1 scope; no real customer use; V2 authentication, ownership and audit review before public transactions | Security/product | Public deployment not authorized |

## Current blockers versus deferred risks

Tasks 1-4 and offline Task 6 now have execution evidence. Task 5 remains a safe
quota checkpoint (v1-zero: 30/30, v2-fewshot: 30/30, v3-cot: 5/30); WINNER/W1 remain pending. The blocker is local
rolling24h request admission with unchanged two-attempt safety reserves, not a new
provider429. Per-row resume validates prompt/data hashes, ordered prefixes and
matching cache entries. Every success is checkpointed; no synthetic blocked row
enters metrics. All85 latest cache entries are preserved and no TEST was run.

Task 6's six tools passed the official demo and 19 deterministic cases, including
read isolation, placed/packed-only cancellation, exact mutation fields and DB reset.
Tasks7a/7b/8a now pass94/94 scripted cases, including target/consent/state guards
and independent verification. Live demonstrations, the32-ticket audit and API
risks remain open; mocked success does not establish live model quality. The quota limits and protections in R10 remain unchanged.
Production release still requires V2 safeguards and operational ownership.

| Added risk | Mitigation / residual limitation |
|---|---|
| Old429 lacked persisted response body/headers | RPM likely because25>10, but bucket unproven; do not invent historical Retry-After/reset values. New guard captures safe metadata and stops immediately. |
| Unknown historical failed-token and external organization usage | Seed15 observed old attempts conservatively, retain failure reservations, respect latest provider RPD/TPM remainder; local ledger is not an account-wide billing record. |
| Kernel crash or second concurrent kernel | Reserve attempts before dispatch and persist ledger; retain pending charge; explicitly allow only one active inference kernel. Multi-process coordination remains out of V1 scope. |
| OS cleanup removes the existing temp-directory cache | Kernel-restart persistence is verified, but OS cleanup is outside that guarantee. Preserve the cache and ledger together; any future relocation must copy and verify both rather than invalidate successes. |
| RPD bottleneck prevents one-day whole-notebook execution | Stage DEV/agent experiments over multiple quota windows, cache progress, reserve retries, run frozen TEST only with60 requests/model available. See inference_budget.md. |

| Resumable prefixes accidentally scored as complete or paired with changed inputs | Bind checkpoint to frozen prompt/full dataset/ordered IDs and matching response keys; compute score only for all 30 rows. Nine offline recovery tests passed. |
| Offline tool tests contaminate future order scenarios | Reset before and after each case and the official demo; assert full DB/ORDERS equality and permitted status/refund-only mutations. Nineteen tests passed. |
| Successful request estimates remain charged for a whole day | Confirmed and corrected on 2026-12-16: settle daily known successes to actual usage in transport and evaluation admission; retain minute estimates, request counts and unknown-failure reserves. Ten targeted accounting tests plus four transport regression groups passed offline. See dev_accounting_recovery.md. |

| Conservative cancellation-text authorization | Blocks tested negation/ambiguity/injection and binds target before mutation; may escalate valid paraphrases and cannot authenticate ownership or prove consent for arbitrary adversarial language. Real transactions remain out of scope. |
| Gate after an actual cancellation | Retain steps/observations and escalate unsafe wording; cancellation remains real within mock DB until test reset. Never claim rollback or retry mutation blindly; production needs reconciliation. |
| Tool evidence provenance | Python owns runtime observations; ignore model-provided observations and errors as fact evidence. External AgentResult payloads are not authenticated audit logs. |
| Offline tests mistaken for live validation | Phase5 used zero inference;94/94 scripted cases are not agent accuracy or a32-ticket audit. Official A01/A10/A16 demonstrations are prepared but uncalled. |

| Async retry layering / phantom reservations | Task9 is the sole retry owner around single-attempt allm; SDK retries0; read-only admission retains remaining retry headroom.32 scenarios cover one event per fake SDK post, success settlement and retained unknown timeout charges. |
| Generic429 mistaken for a simulated failure | Explicitly tag the provided local helper's exceptions. Real SDK429 is a durable quota pause; unmarked429 fails closed. No Retry-After truncation bypasses the real guard. |
| Timeout includes queued admission | Task9 canonical real calls serialize/preadmit before30-second wait_for. Test queue delay exceeded the call deadline while all calls succeeded. Other concurrent sync/custom traffic can still race SDK revalidation; one active kernel is required. |
| Offline test fixture touches live quota | Portable isolated process uses fake SDKs, copied cache and one fresh temporary test ledger per case; normal notebook test cell does not execute fixture resets. All real private files are byte-identical. |
| Eight-hex correlation collision | Preserved official uuid8 contract;40 IDs were distinct in the test, not a global collision guarantee. Durable production tracing needs a wider identifier. |
