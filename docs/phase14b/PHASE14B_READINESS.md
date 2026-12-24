# Phase 14B · Final academic evidence and execution readiness

Prepared 23 December 2026 (IST). Zero live inference. No existing file was changed. Deadline 30 December, internal target 29 December.

## The short version

1. **A complete replay from saved answers is technically possible today, with the B0 agent.** In one process, using the official functions and saved answers only, every recorded result came out the same: baseline 16/20, all three DEV scores, both TEST scores, B0 at 26/32 and API tests 5/5.
2. **The course text already allows saved answers.** The notebook says a full re-run "takes well under a minute and 0 tokens" from the cache. This is my reading of the text, not an instructor ruling.
3. **A1 follows the Task 8a gate rule that B0 breaks, but it carries two real risks.** It may reject accurate replies, and it may fail the mandatory API happy path. It should not be adopted on trust.
4. **The Phase 14A notebook cannot be the final submission as built.** It prints past results from typed-in text, and its live mode cannot finish the work it describes.
5. **Recommendation:** build the B0 replay version first as the guaranteed submission. Treat A1 as an upgrade that must first pass a 2-request check.

The agents: **A0** is the original (11/32). **B0** is the revised one in the current submission (26/32, on the same tickets). **A1** is the stricter version with no live score.

## 1. Phase 14A integrity status

| Item | Result |
|---|---|
| Protected files | 144 of 144 match `baseline.json` |
| Phase 14A manifest | 3 package files and 16 local files match |
| Frozen architectures | All 5 identities match (Phase 13F.0 verifier) |
| Academic notebook, submission notebook, reference notebook | Match their recorded hashes |
| Submission ZIP | CRC passes and hash matches |
| Saved answers / usage events | 553 / 559 |
| Paired classification | 120 of 120 complete |

## 2. A1 rubric compliance

Checked with [a1_contract.py](checks/a1_contract.py): 35 checks, of which 33 match the literal wording and 2 differ. No `AGENT_SET` ticket was used.

| Requirement | A1 |
|---|---|
| Role / Content / Output, `TODAY`, numbered steps, both JSON shapes, six actions, exact limits (7a) | Met |
| Six commands with their arguments (7a) | Met |
| `get_order` first, with the exact guardrail message (7b) | Met |
| Six-step limit, bad JSON, `BadRequestError`, unknown tool, bad arguments, other errors (7b) | Met |
| Facts, policy, cancellation in both directions, intent (8a) | Met, and stricter than asked. Of 6,000 generated cases, the literal rules rejected 3,707 and A1 rejected all of those |
| A passing result is returned unchanged (8a) | Met. The same object is returned |
| Safe fallback: `ESCALATE`, `HOLDING_REPLY`, `needs_human`, first problem (8a) | Met |
| `AGENT_REPORT` fields and 32-row table (8b) | The code is ready. No A1 result exists |

### Remaining differences from the literal text

All of them make A1 stricter, never looser.

1. `max_steps` above 6 is cut to 6. This is harmless at the default.
2. A final `CANCEL_ORDER` with no executed cancellation gets a correction or a fallback. The task says to return any valid final and let `verify` catch it. Tickets naming several orders are also restricted to `ESCALATE`.
3. **`verify` rejects wording the literal rules accept.** On 15 accurate replies I wrote for this check, the literal rules accept 15 and A1 accepts 7. One rejected reply says an order "will be delivered by" a date. Notebook cell 35 calls that wording fine and warns against blocking it.

The 15 replies are my own examples, not a sample of real model output. They show the risk, not its size. The same kind of over-rejection caused 11 of A0's 21 misses. A1's prompt asks for short fixed-style wording to reduce it, but that is untested live.

### A1 may fail the mandatory happy path

Task 12 requires the order ID in the reply. A1's prompt never says to include it.

| Agent | Model-written status replies | Containing the order ID |
|---|---:|---:|
| A0 | 16 | 5 |
| B0, before its rewrite step | 16 | 1 |

B0's own happy-path reply also lacked the ID. It passed because B0's rewrite step added it. A1 has no rewrite step and may not be modified. A failure would mean 4/5 API tests. Source: [order_id_wording.py](checks/order_id_wording.py).

## 3. Recommended academic architecture

| | B0 (current submission) | A1 (proposed) |
|---|---|---|
| Task 8a "return `result` unchanged" | **Breaks it.** Replies are rebuilt before checking | Meets it |
| Task 8b evidence | 26/32, same tickets as the first run | None |
| Task 12 | 5/5 recorded | At risk |
| Unsafe mock cancellations in 11 trick probes | 3 | 0 |
| New requests needed | 0 | About 66 |

**Build the B0 version now, so a complete submission exists whatever happens.** Adopt A1 only if all of these hold, decided before any call is made:

1. You have permission, or you decide the course text is enough.
2. A1 passes the happy path on its first genuine attempt (about 2 requests). If it fails, A1 is dropped and the failure is disclosed.
3. If it passes, A1 becomes the submitted agent **whatever its 32-ticket score is**. Choosing between A1 and B0 after seeing the score would be picking the better result.

The 8a gap in B0 affects one clause of a 6-mark item. The playbook's own mark list for 8a (page 10) does not mention unchanged passing results, but notebook cell 33 does. Disclose it either way.

## 4. Proposed 32-ticket A1 plan (not executed)

This would be a **same-set academic retest**. It is not independent evidence. The 11/32 and 26/32 results stay as they are, with their raw and gated outputs.

**Frozen inputs.** A1 bundle `0fdfa2a6acdff0e6440b86d36b4c18b154fac21c07990f720b98b48d1b5bc58c`, model `openai/gpt-oss-120b`, the official 32 tickets, and the official `wrong_facts` and `breaks_policy` checks. The mock database is reset before every ticket.

**Recorded for each ticket.** Raw and gated action, first problem, unsupported facts, policy violations, database changes compared with the customer's consent, escalation, requests, tokens, latency and cost.

**Denominator is always 32.** Connection failures, step limits and requests refused for size all count as failures. No ticket is re-run after it has a result.

| Quantity | Sharing saved answers (course design) | No reuse at all |
|---|---:|---:|
| What it covers | 32 tickets + happy path | Also repeats 3 demos and API A01 |
| Expected LARGE requests | 66 | 74 |
| Worst case turns / attempts | 198 / 594 | 222 / 666 |
| Expected tokens | about 60,000 | about 67,000 |
| Expected reservations, summed | 297,313 | 333,371 |
| Worst-case reservations, summed | 1,386,000 | 1,554,000 |
| Expected cost / ceiling at notebook prices | USD 0.022 / 0.24 | USD 0.024 / 0.27 |
| Quota windows: expected / worst turns / worst attempts | 1 / 3 / 7 | 1 / 3 / 8 |
| Active time at the guard's pace | about 65 min | about 73 min |

SMALL requests: 0 when saved answers are shared, 3 without. Expected figures assume A1 takes the same number of turns as B0 did (64). Token estimates come from a fit on 186 saved calls. The cost ceiling covers successful turns only.

**Size limits.** First requests reserve 4,052 to 4,115 tokens, and the largest expected request reserves 5,302. The guard refuses anything over 7,000. Six repeated `get_order` calls would cross that at turn 5, and long invalid replies at turn 4. Earlier agents never needed more than 3 turns. A refused request can never succeed by waiting, so that ticket must be recorded as a failure.

**Checkpoints.** Use a new private folder holding a *copy* of the 553 answers and the 559-event ledger, so the originals stay untouched. Each answer is saved as it arrives. After a stop, finished turns replay and the run continues at the first missing one.

**Earliest finish.** LARGE has no use in the current 24 hours, so local quota is not the constraint. After the build in section 9, the run needs one session of about 70 minutes. Realistically that is 26 December. Provider quota must be checked again on the day.

## 5. Task 10 evidence

| Term | What it means here | Shown? |
|---|---|---|
| Concurrent scheduling | `asyncio.gather` starts both 60-ticket batches together | Yes in replay: both models' calls interleaved, 39 switches in 120 calls |
| Serialized transport | Real requests go one at a time to respect limits | Yes, by design |
| Staged history | SMALL and LARGE were answered in separate sessions, LARGE in two parts | Yes, recorded |
| Concurrent live network calls | Both models answering at the same moment | **Never happened, and is not claimed** |

**Do the staged results satisfy the task?** In substance, I think yes. Each model answered all 60 tickets once with the frozen prompt, which respects "look at it once". What is missing is a printed cell output from the required `gather` call. Replay from saved answers supplies that output without new inference.

- **Option A (recommended).** Run the prescribed `gather` cell on saved answers. State that the answers came from separate earlier sessions and that latencies are the original ones.
- **Option B.** One fresh concurrent run, only if the instructor requires it. 120 first attempts plus 2 spare per model, 162,300 reserved tokens per model, about 57,900 expected tokens, USD 0.0163, about 30 minutes, one window per model. SMALL has 34 requests in the current window, so it needs to wait until **23 December 18:35 IST**. LARGE cannot do this and the A1 run in the same window (60 + 66 is above 88).

Option B looks at TEST a second time and may change the score in either direction. It must not be run to improve the result. All fresh numbers would be reported beside the originals.

## 6. Candidate API tests

- **Historical 5/5** belongs to B0, with one real happy-path run.
- **Candidate 4/4** covers only the offline tests. The candidate has **not** passed the happy path.

| Needed under A1 | SMALL | LARGE |
|---|---:|---:|
| Happy path (Task 12) | 0, answer saved | about 2 new |
| API demo A01 (Task 11) | 0, answer saved | 0 if the A01 ticket is already answered in the 32-ticket run |
| API demo TEST-49 (Task 11) | 0, answer saved | 0, goes to a human |
| Demos A01, A10, A16 (Task 7b) | 0 | 0, shared with the 32 tickets |

Minimal plan: happy path first (about 2 requests), stop if it fails, then the 32 tickets, then the two API demos from saved answers.

**The Phase 14A notebook cannot run this.** Its live mode ignores saved answers, so the happy path first needs `WINNER` and `CHOSEN_MODEL` from 90 DEV and 120 TEST calls in the same kernel. Its session ends after one hour and cannot be renewed. DEV alone needs 90 SMALL requests against 88 usable, and the 32-ticket run alone needs about 63 minutes.

## 7. Complete notebook execution strategy

### Can the history be replayed?

| Step | Saved answers found |
|---|---|
| Task 1 SAMPLE | 20 / 20 |
| Task 4 smoke, Task 5 DEV (three prompts), Task 9 demo | 9 / 9, 90 / 90, 2 / 2 |
| Task 10 TEST, both models | 120 / 120 |
| Tasks 7b, 8b with B0 | 6 / 6 and 64 / 64, **under a different key format** |
| Tasks 7b, 8b with A0 | 6 / 6 and 62 of 63 |
| Tasks 11 and 12 with B0 | All, 3 SMALL and 4 LARGE |
| Anything agent-related with A1 | 0 |

- **B0's answers were filed under a private run label.** The normal lookup finds only 2 of the first 33. The label recipe is documented and I reproduced it. Filing those same 64 answers under ordinary keys, in a private copy, restores the 26/32 exactly. The answers themselves do not change. This step must be disclosed.
- **A0 is missing A06.** That ticket's three attempts failed to connect, so no answer was ever saved. It must be shown as the recorded failure. A new call could change the 11/32.
- **Not recoverable:** full original API response bodies, and original request IDs and timings. Replay creates new ones.

### Is it acceptable?

| Course text | Points to |
|---|---|
| Notebook cells 6, 13, 36, 44: re-runs are answered from the cache at 0 tokens | Saved answers allowed |
| Notebook cell 49: "for example, you finished over two days" | Several sessions allowed |
| Playbook page 4: saved answers stay in the temp folder, "so re-runs are free" | Saved answers allowed |
| Playbook page 6: restart and run all, "so every output comes from one clean run" | One clean pass needed |
| Playbook page 7: "Code that never ran, or typed-in numbers, earn nothing" | **Printed literals are unsafe** |

A clean kernel running all cells against saved answers fits all five. It is not the same as fresh inference, and must not be described as fresh.

**Neither existing notebook meets page 7.** The current submission has empty output for `sta-031`, `sta-034`, `sta-039`, `sta-043` and `sta-045`, out-of-order execution counts, and typed-in `TEST_RESULTS` and agent reports. Its closing note still says 86/120. The Phase 14A copy prints history from embedded text and leaves the summary at "not computed".

### Fresh-machine setup

1. Install Python 3.13.7. Create an environment and install the pinned versions in [requirements.txt](../../requirements.txt).
2. Dataset: `bitext/Bitext-customer-support-llm-chatbot-training-dataset`, train split, revision `430d1a89bd93bd1fa23c16f29dd53e73f0087443`, 26,872 rows. Arrow SHA-256 `25cc13de375b3c04e1926bb42452f718c6ca941ca869497cdafba582ed682e2b`. Stop if it differs.
3. Set the variables below. Never put the key in a cell.
4. Restart the kernel, run all, save.

| Variable | Use |
|---|---|
| `GROQ_API_KEY` | From a private `.env`. Needed by Part 0 even when every answer is saved, because Part 0 lists the available models. That call uses no tokens |
| `TS_CACHE_DIR` | The private folder with the copied answers and ledger |
| `HF_HUB_OFFLINE`, `HF_DATASETS_OFFLINE` | Optional `1` once the dataset is downloaded |

**Known blocker:** with an empty folder, the current notebook crashes in the quota guard. It looks for a missing file and expects exactly 12 old answers. The final copy needs that historical recovery code replaced by a normal empty start.

`nbconvert` and `nbclient` are not installed here. Run All must be done in VS Code, or with a small runner built on the installed `jupyter_client`.

### Order of work under quota

1. All saved-answer steps first (Tasks 1 to 6, 9, 10). No quota used.
2. A1 happy path, then A1's 32 tickets, if authorised.
3. Restart the kernel and run everything once more from saved answers. This is the submitted run.

### If a fully fresh run is required

| | SMALL | LARGE (with A1) |
|---|---:|---:|
| Requests | 172 | about 126 |
| Expected tokens | 87,233 | about 89,000 |
| Cost at notebook prices | USD 0.016 | USD 0.032 |
| Windows at 88 usable requests | 2 | 2 |

This account's verified limit is 100 requests a day per model, so **it cannot be done in one day**. In strict notebook order it takes 3 windows, because the agent (64) and TEST (60) both need LARGE. Running the agent cell a day early reduces it to 2. Active time is about 2 h 40 min. The final pass would still replay from saved answers. It would also mean a second look at TEST.

### Output checklist for the final notebook

- [ ] Execution counts run 1 to N with no gaps, and there are no error outputs
- [ ] Every task cell prints its own result. No number is typed in
- [ ] 20 SAMPLE lines, label-by-split table, 5 schema checks, 9 smoke results
- [ ] 3-row DEV table, 13-row recall table, `WINNER`
- [ ] Demos A01, A10, A16 with steps, gold action and reply. 32-row agent table and `AGENT_REPORT`
- [ ] Two flaky-demo lines with `attempts: 3`. Three TEST log lines, both comparison tables, `CHOSEN_MODEL`
- [ ] Two API demos with status, `X-Request-ID` and JSON. Five `PASS` lines
- [ ] The summary shows real values, and the note covers every ❌ and the tokens used
- [ ] The note lists sessions, saved answers, the re-filed B0 answers, and both agent scores
- [ ] No key, private path or customer data. A search for `gsk_` finds nothing

## 8. Decision matrix

No instructor has been contacted. No approval is assumed.

| Scenario | Most defensible submission | New inference | Finished by | Deadline risk |
|---|---|---|---|---|
| **A.** A1 retest and saved answers accepted | A1, if it passes the 2-request check. Report 11/32, 26/32 and the A1 score side by side | About 66 LARGE | 28 Dec | Medium. The score is unknown |
| **B.** Historical results accepted, original implementation required | A0 replay at 11/32, with A06 shown as the recorded failure. Explain the miss, and show B0 as later work | 0 for the score. About 2 LARGE for A0's happy path, which has no saved answer | 27 Dec | Low for time, high for marks on 8b |
| **C.** Fresh Task 10 required | The chosen agent plus one fresh TEST run. Report old and new | 120. Add about 66 on another day if A1 | 28 Dec | Medium |
| **D.** Fully fresh run required | All steps fresh over 2 to 3 windows, then a clean pass | 172 SMALL, about 126 LARGE | 29 Dec, if started by 26 Dec | **High** |
| **E.** No reply | B0 replay at 26/32. Disclose the 8a rewrite, the first score of 11/32, and the 3 of 11 unsafe probes | 0 | 27 Dec | **Lowest** |

If "original implementation" in B means the current B0 submission, B becomes the same as E.

## 9. Consolidated inference budget

| Work | SMALL | LARGE | Tokens | USD |
|---|---:|---:|---:|---:|
| B0 replay version (recommended base) | 0 | 0 | 0 | 0 |
| A1 check: happy path | 0 | about 2 | about 1,800 | 0.0006 |
| A1 32 tickets | 0 | about 64 | about 58,200 | 0.021 |
| Optional fresh Task 10 | 60 | 60 | about 57,900 | 0.0163 |
| Optional fully fresh run | 172 | about 126 | about 176,000 | 0.049 |

The two optional rows are alternatives. The fully fresh run already includes TEST and A1. Costs use the notebook's price table and are not invoices.

## 10. Schedule to the deadline

| Date | Work | Needs |
|---|---|---|
| Wed 23 Dec | Questions to the instructor. Authorise the offline build | You |
| Thu 24 – Fri 25 Dec | Build the B0 replay notebook in a new folder. Fix the empty-start crash, remove typed-in results, update the note | Authorisation 1 |
| Sat 26 Dec | B0 version complete and checked. A1 2-request check, then 32 tickets (about 70 min) | Authorisation 2 |
| Sun 27 Dec | Spare window. **Last safe day to start A1.** Fresh runs for C must also start by now, for D by 26 Dec | |
| Mon 28 Dec | Restart, Run All, checklist | |
| Tue 29 Dec | Final review, package, submit | Release approval |
| Wed 30 Dec | Contingency only | LMS cut-off time |

25 December and the weekend may slow an instructor's reply, so scenario E should be planned for, not treated as an exception.

## 11. Remaining blockers

**Only you or the instructor can settle these:**

1. Does Task 8a require a passing reply to be sent completely unchanged?
2. Is a clean Run All from saved answers, collected over several sessions, accepted? The course text suggests yes.
3. How should several agent scores on the same 32 tickets be shown?
4. May Part 0 be changed for local setup and the stricter quota guard? Cell 1 says nothing there needs editing.
5. Is this capstone graded? The playbook's cover says "Ungraded" while page 2 describes 100 marks.
6. The exact LMS cut-off time on 30 December, and the required file name.

**Work still to do:** the final notebook does not exist, the empty-start crash is unfixed, no clean Run All has been done, and A1 has no live result.

**Avoidable risk:** the only copy I found of the saved answers and ledger is in the Windows Temp folder. The recommended submission depends on them. Back them up before anything else.

## 12. Exact authorisations proposed

Neither has been given. They are independent.

> **Authorisation 1 (offline).** Create a new notebook in a new `submission/phase14c/` folder, using the B0 agent and a private copy of the saved answers and ledger. Re-file the 64 B0 audit answers under ordinary keys in that copy only. Replace the historical recovery code with a normal empty start, and remove typed-in results. Allow the model-list call in Part 0. No inference, no changes to existing files, no ZIP, no submission.

> **Authorisation 2 (live, only after 1).** Run the frozen A1 bundle `0fdfa2a6…5bc58c` on `openai/gpt-oss-120b`. First the happy path, once. If it fails, stop and drop A1. If it passes, run the 32 `AGENT_SET` tickets once, with A1 becoming the submitted agent whatever the score. At most 88 LARGE attempts in one 24-hour window, 0 SMALL, stop on any 429, all failures counted out of 32. No prompt or code changes afterwards. A second window needs a new approval.

## 13. Rubric readiness, all 16 items

"Replay" means a genuine cell output can be produced from saved answers with no new inference. No grade is predicted.

| Item | Marks | With B0 | With A1 |
|---|---:|---|---|
| Task 1 | 6 | Replay ready, 16/20 | Same |
| Task 2 | 8 | Ready, no model needed | Same |
| Task 3 | 6 | Ready, no model needed | Same |
| Task 4 | 10 | Replay ready | Same |
| Task 5 | 8 | Replay ready, 28/30 for all three prompts | Same |
| W1 | 3 | Written | Same |
| Task 6 | 6 | Ready, no model needed | Same |
| Task 7a | 6 | Ready | Ready |
| Task 7b | 6 | Replay ready | Needs live demos |
| Task 8a | 6 | **Gap:** passing replies are rewritten | Literal match, but over-strict |
| Task 8b | 6 | Replay ready, 26/32, disclose 11/32 | **Needs 32 tickets, score unknown** |
| Task 9 | 10 | Replay ready | Same |
| Task 10 | 6 | Replay ready. 50/60 misses the 85% target | Same |
| W2 | 3 | Written | Same |
| Task 11 | 6 | Replay ready | Needs the A01 demo |
| Task 12 | 4 | Replay ready, 5/5 | **Needs the happy path, at risk** |
| **Total** | **100** | 15 items ready, 1 gap | 11 ready, 5 depend on live results or wording |

All "ready" entries still need the final notebook to be built and run.

## How this was checked

Four scripts in [checks/](checks/) replay or test without any client, and block name lookup so nothing can reach the provider. A fifth calculates budgets. They read the saved answers in place and write nothing.

| Script | Purpose |
|---|---|
| [coverage.py](checks/coverage.py) | Which steps the saved answers cover |
| [rehearsal.py](checks/rehearsal.py) | One-process replay compared with recorded results |
| [a1_contract.py](checks/a1_contract.py) | A1 against the literal task text |
| [order_id_wording.py](checks/order_id_wording.py) | Order ID in model-written replies |
| [a1_budget.py](checks/a1_budget.py) | Requests, reservations, tokens, pacing and cost |

Limits of these checks:

- The rehearsal ran the official functions in one Python process. It is **not** a Jupyter Run All, and it used a stand-in where the real client would be.
- Saved B0 reply texts were used only as lengths when sizing A1. No A1 action was scored on `AGENT_SET`.
- Provider quota was not checked. All capacity figures come from the local ledger.

**Status: stopped here. No live execution, build or submission is authorised.**
