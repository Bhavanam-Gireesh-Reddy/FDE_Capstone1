# TicketSense V1: final closure report

23 December 2026. **The submission is ready to upload.** You approved the written answers and the final ZIP, and both are done.

No model or model-list request was made in this phase. Nothing was committed, pushed, published or submitted.

## 1. Main README

[README.md](../../README.md) is new. It covers the business case, nine diagrams (one marked as a proposal), data, prompts, agent versions, results, root causes, cost, setup, API, tests, limits and roadmap. All nine diagrams rendered without errors. The local service examples were run and gave the documented answers.

## 2. Academic README

[submission/final_submission/README.md](../../submission/final_submission/README.md) now has your name, program, assignment summary, architecture, setup steps and limits. Its results match the notebook.

## 3. Written answers

[WRITTEN_ANSWERS_REVIEW.md](WRITTEN_ANSWERS_REVIEW.md) records the four approved changes: W1, W2, one sentence under Task 8, and your name. W2 now recommends a trial with staff checking, and states the main risk in full. Only those text cells changed.

## 4. Portfolio

- **Four new pages:** Root Causes, Safety, Cost and Latency, and Case Study.
- **Updated:** Overview, Evaluation Lab, Agent Explorer, Human Review, System Health, Architecture (now compares all five agent versions) and About.
- **Evidence labels** separate live, replay, offline, what-if, scripted and projected results. The portal, review and explorer pages are marked as simulated. Tests compare the main displayed values with the recorded files.
- **Screenshots:** 20 in `portfolio/screenshots/phase16/`. Four appear in the README.

## 5. Final results

| Result | Value |
|---|---|
| Classification on unseen tickets, both models | 50/60 (83.3%). Target 85%, missed |
| Agent A0, first official run | 11/32 (34.4%). Target 80%, missed |
| Agent B0, selected, same tickets | 26/32 (81.3%) |
| B0's answers under the literal Task 8a rule | 24/32 (75%) |
| Agent A1, strict version, same tickets | 7/32 (21.9%) |
| API tests | B0 5/5, A1 4/5 |
| Unauthorized cancellations, scripted | B0 3 of 11, A1 0 of 11 |

## 6. Budget

**632 requests, 441,168 known tokens, worth $0.127 at list price.** Coursework was $0.085 of that, and research $0.042. Six failed requests have no usage record. What you were actually charged is unknown, because no invoice was checked. A1's record began as a copy of the main one, so only its 73 new requests were added. Source: [cost_reconciliation.json](cost_reconciliation.json).

## 7. Tests

| Check | Result |
|---|---|
| Six Python suites | All pass |
| Website: lint, types, production build | Pass |
| Website tests | 10 of 10 |
| Browser test in Chrome, with the local service | Pass. 12 pages at three widths, order form, reviews, dark mode, safe fallback |
| Frozen agent versions and evidence | Unchanged |
| Notebook against recorded evidence | All checks pass |

## 8. Backup

The local backup is identical to the originals. **It is on the same computer. No copy on another device has been verified.** The [evidence manifest](EVIDENCE_MANIFEST.json) lists 187 files. The copy and check commands were tested in a temporary folder.

## 9. ZIP

**Created:** `submission/TicketSense_Final_Submission_Gireesh_Reddy_Bhavanam.zip`. It holds exactly the notebook, README and requirements. I unpacked it and compared every file, and all checks passed. It was rebuilt later on 23 December 2026 to change the author name to Gireesh Reddy Bhavanam. Nothing else in it changed. The earlier ZIP is kept in `submission/phase14c/earlier/`.

- ZIP: `c06f20c9533ca969183c8b3cd12c1a0c2acb8983bde47dc67f5dd930ccb10911`
- Notebook: `c3a0de3ad54a0b6813ea1fe34bb55f08872987ad2834dcf0ca59d2a1b8b17406`

Details: [PACKAGING.md](PACKAGING.md).

## 10. Public repository

**Not ready to publish.** A list of 77 files passed the checks for keys, personal paths, copied course text and broken links. I found no written permission from the course to publish solutions. See [PUBLICATION_MANIFEST.md](PUBLICATION_MANIFEST.md).

## 11. Remaining limits

- Both original targets were missed on the first official runs.
- B0 departs from Task 8a, was chosen after its score was known, and was tested on tickets already studied.
- B0 can cancel an order without clear permission. It must not control real orders.
- No full live run was done in one session. Installing on another computer, macOS and Linux were not tested.
- Orders, refunds and human review are simulated. Nothing is deployed or load tested.

## 12. What you need to do

1. Read the written answers once more in the notebook.
2. Copy the project to an external drive, and run the check command.
3. Upload the ZIP yourself by 29 December, and keep the receipt.
4. Ask the course whether you may publish your solution, before any GitHub work.
