# TicketSense offline finalization · December 21, 2026

## Academic record

Review the [submission notebook](../submission/TicketSense_Final.ipynb), [private ZIP](../submission/TicketSense_submission.zip), [metrics](phase12_metrics.json) and [rubric](requirements_traceability.md). The frozen root notebook is still the identity used by the paired evaluator. The submission is a separately rendered copy with recorded evidence from multiple sessions. No fresh live clean-kernel Run All, official TEST evaluation, agent inference or model fitting occurred during finalization.

| Evidence | Result | Interpretation |
| --- | --- | --- |
| DEV and W1 | Three prompts each 28/30 | v1-zero used the fewest tokens. A single DEV row changes accuracy by 3.33 points. |
| Official TEST and W2 | Both 50/60, 83.33% | Both missed 85%. SMALL won the official cost tie-break. Classification at 5,000/day would cost about $0.46 versus $0.90 for LARGE. |
| First official live audit | 11/32, 34.375% gated | Missed 26/32 and 80%. 15 catches, zero audited unverified sends, policy violations or unauthorized mutations. |
| Phase 9D | 26/32 offline replay | Archived responses only. |
| Phase 9E | 26/32, 81.25% gated | Revised live remediation evaluation on known scenarios. 18 catches and zero audited unverified sends, policy violations or unauthorized mutations. Non-independent. |
| Mandatory API | 5/5 | Recorded live happy path plus four official offline tests. |
| Independent supplementary SVM | 120/120 offline | Same Bitext corpus. External generalization remains unknown. |
| Paired SMALL | 86/120 | Progress only. No comparison until completion. |

### API evidence and notebook changes

The [December 20 checkpoint](phase11_api_checkpoint.json) completed at 16:01:25 IST, superseding the [earlier quota block](phase11_live_validation.md). A01 used fresh inference and returned track_order / SHARE_STATUS without escalation. The cached TEST-49 demonstration returned OTHER / ESCALATE with review. Health, rejected input, garbage output and model-down passed offline. The genuine live happy path passed with track_order / SHARE_STATUS and no review. Request IDs and response metadata are in the recorded API cell. No claim of a new live API run is made.

All original source cells except the closing note match the frozen academic notebook. The added audit tables reproduce both original and revised rows with demonstrations. The TEST table and three JSON log samples come from the sealed benchmark. W1 and W2 retain the original measured analyses. The recorded API cell restores API_TESTS only if absent. The original sta-048 summary ran offline against recorded globals and reported two failed criteria. Its elapsed time and zero-token session refer only to rendering. Sta-049 describes next steps for each miss. Local user paths in saved stream output were redacted.

### Cumulative ledger budget

| Scope | Attempts | Successful | Known input | Known output | Known total | Estimated USD |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SMALL through official API | 175 | 172 | 78,686 | 8,547 | 87,233 | 0.01645354 |
| SMALL supplementary | 146 | 146 | 72,812 | 7,170 | 79,982 | 0.01495924 |
| LARGE through API, no supplementary | 204 | 201 | 177,511 | 13,371 | 190,882 | 0.06807204 |
| Total | 525 | 519 | 329,009 | 29,088 | 358,097 | 0.09948482 |

The first 379 ledger events precede supplementary work. Then 60 supplementary DEV and 86 paired events follow. The latter 86 used 36,840 input and 4,452 output tokens. Known usage includes legacy successes. Three historical 429s and three connection errors have unknown usage. Their reservations are excluded from measured tokens. Cache hits add no provider attempts. Costs use the notebook prices and do not represent an invoice. Offline finalization added zero requests, tokens and charges.

## Offline verification

| Check | Expected | Observed |
| --- | --- | --- |
| [Seal](phase12_evidence.json) and [verifier](../scripts/verify_phase12.py) | Bound predictions, model, policy, prompts, keys, holdout, historical records | 86 ordered receipts reconciled against cache and ledger. All 34 suffix keys absent. 519 cache entries and 525 events unchanged. |
| [Academic checks](../tests/academic_offline.py) | Cached SAMPLE only, split and prompt isolation, schema and metric contracts | 16/20 baseline reproduced from cache. Exact 30/60/30 splits rebuilt and disjoint. Five schema examples, 19 boundaries, nine classifier fixtures, metric and winner tests passed. Grouping checks passed on 240 forms, four equivalences and six semantic distinctions. |
| Business tools and agent | Mock DB restored and guards enforced | 19/19 tools, 94/94 scripted agent cases, 37 safety regressions and 21 resolution checks passed. |
| Archive compatibility | Replay each historical contract with its corresponding revision | Phase 9A's optional A01 escalation assertion failed against the later reconciler. All three historical traces passed with the archived Phase 9A notebook. Phase 9D replay reproduced 11 and 26 correct on 32, zero official fact or policy flags. No assertions were removed. |
| Async reliability | Retry, timeout, logging and ordering contracts | 32/32 passed. Cached flaky demo used two completions. |
| API and benchmarks | Injected scenarios, quota admission and checkpoint handling | 14 offline groups and Phase 11 runner self-test passed. No live happy-path rerun. |
| Portfolio | Validate artifacts, agreement, invalid input, rejection, fallback, review, evidence and privacy | Seven backend tests passed. Six frontend tests, lint, type check and production build passed. |
| Browser | Exercise UI with local servers and isolated Chrome profile | All eight routes, charts, simulated submission, review editing, explorer, cached hybrid, cache miss, review handoff, theme persistence and mobile navigation passed. See [screenshots](../portfolio/screenshots/phase12/). |
| Package | Pinned dependencies, original cell identity, valid notebook, no stored errors, ZIP integrity | Installed direct pins matched. pip check clean. Notebook parsed, validated and reopened. ZIP contains only the notebook, readme, metrics and requirements. Clean-machine installation remains untested. |

**Observed failure outside the sealed dataset.** The browser example “Where is my order KRT-204801?” was predicted as change_order with high confidence by the frozen SVM. The initial tracking expectation failed. The application blocked agent dispatch and queued the request. The browser regression now checks that safety outcome. Classification is still incorrect. No model or prompt changes were made. The cached API fixture with explicit tracking wording passed. These examples cannot establish a new accuracy estimate.

## Security and operational checklist

- The original notebook, reference, private inference state, API evidence, benchmark checkpoints, SVM arrays and hybrid code remain protected. No private cache, ledger, credentials, model archive or reference PDFs are bundled. Git ignores the local environment. Credential-pattern and Windows user-path scans passed on the ZIP inputs. This is a limited static check.
- Treat the ZIP as private coursework. It retains fictional fixtures and measured academic output. No upload, deployment, commit or push was performed.
- [Local service](../portfolio/architecture.md) uses explicit engines, strict input validation, host and origin restrictions, one digest-checked API fixture and fail-safe review. IDs and allowlisted metadata appear in application logs. Use no access logs and only synthetic data. Review drafts and text are visible in memory until restart. No authentication, durable queue, actual payment, order mutation or email delivery exists.
- Browser simulation remains the initial selection. The independent SVM confidence is a fixed policy flag. Original SMALL and hybrid are cache-only here. A cache miss is an availability fallback. Agent traces show simulated steps. No live agent integration or experimental production default is implied.

## Final batch handoff

Use the [paired protocol](phase11d_paired_evaluation.md). Fresh local preflight found 4 SMALL rolling slots and 138,708 tokens. The last recorded provider figure was 40 requests. It is historical. REV-087 through REV-120 require 34 uncached attempts plus two retry slots, 88,888 + 5,262 reserved tokens. Do not use the smaller two-row allowance during offline preparation.

Projected full admission is **December 22, 2026 at 18:07:17 IST** with the one-second buffer. Recheck the complete seal and run the existing paired runner without the live flag immediately before any separately authorized execution. Require 34 admitted rows, two reserve slots, sufficient local and provider capacity, 7.5-second spacing, 8 RPM, 7,000 TPM and single concurrency. Respect all reset headers and stop on a real 429, integrity mismatch or transport failure. No job was scheduled. Expect roughly 17 minutes at two conservative reservations per minute, plus any extra waiting.

After 120 verified first responses, compute the preregistered paired metrics, Wilson intervals, exact McNemar comparison and hybrid routing safety from saved predictions only. Count blocked errors separately from corrected classifications. Publish a new version of the supplementary metrics and dashboard progress, retaining the 86-row seal and original academic scores. External validation, final review and any course requirement for fresh Run All remain separate decisions.

