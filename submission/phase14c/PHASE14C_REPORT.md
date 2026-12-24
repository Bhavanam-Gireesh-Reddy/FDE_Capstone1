# Phase 14C report: replay notebook and submission contingency

> **Update, later on 23 December 2026.** A1 was run live once and scored 7/32 ([A1 report](../phase14d/A1_REPORT.md)). The project owner then chose **B0** as the final agent. Version 3 of the notebook adds a note about A1 and two wording fixes. Its code and outputs match version 2, and it passes all 29 checks. SHA-256 `9c9a50d1aff704d400e1049b28e827b37c763b8cf774c1648d80717eb762b2d3`. Version 2 is kept in `earlier/`.
>
> **Version 4** replaces the simulated model list with Groq's real answer (one request, no tokens) and corrects two leftover comments in Tasks 11 and 12. All other outputs match version 3. SHA-256 `8264c3a74dc2d0a57e74d1219d0eeeac24003102815b2e1b4fed8b07446ad277`. It is the notebook in `submission/final_submission/`. The report below describes the state before that run.

23 December 2026. Model requests sent: **0**. This is a contingency, not approval of a final agent.

**In short**

- The B0 replay notebook is complete, runs cleanly offline and reproduces every recorded result.
- **New finding:** B0's 26/32 depends on breaking Task 8a's gate rule. With the course's own rule and checks, the same answers score 24/32 (75%), below the 80% target.
- The complete backup you asked me to verify did not exist. I made one, but it is on the same disk.

The agents: **A0** is the first official version, **B0** the revised one in the current submission, **A1** the stricter frozen version with no live score.

## 1. Backup verification

| Check | Result |
|---|---|
| Existing complete backup | **Not found** on this computer, in the places I searched (user folders, temp folder, top of C:). The only other copy is a partial archive from Phase 9D. If you have one elsewhere, I cannot see it |
| New backup | `ticketsense_cache/original_backup/`, three files, byte-identical to the originals. Git ignores it |
| Contents | 553 saved answers, 559 usage events |
| Originals | Unchanged |
| Working copy | Separate: 615 entries, which is the 553 originals plus 62 re-filed |

**Still a risk:** C: is the only drive connected, so a disk failure would lose every copy.

## 2. Candidate notebook

[TicketSense_Final.ipynb](TicketSense_Final.ipynb), version 2: 75 cells, 41 of them code. SHA-256 `daa63d85…8240b`, recorded in full in [run_record.json](run_record.json). All 35 provided course cells are byte-identical to the original. All 12 task cells and three written answers are filled in. Version 1 is kept in `earlier/`.

## 3. Replay provenance

Full record: [provenance.json](provenance.json). Script: [provenance.py](tools/provenance.py).

| Check | Result |
|---|---|
| Prompt and code identity | B0's instructions and both code cells match the hashes recorded on 19 December |
| Request identity | Each key is recomputed from the exact model, messages and settings. No loose matching |
| Origin | All 70 B0 calls match 70 consecutive successful usage events, token for token, from 18 December 12:56 to 19 December 15:45 IST |
| Content | Answer text, token counts and latency are unchanged. Times stay in the usage record, and are listed per answer in the provenance file |
| Collisions | No two evaluation turns share a request |

**Why 64 and not 70:**

| Calls | Count | What happened |
|---|---:|---|
| Evaluation, re-filed | 62 | Now findable under their ordinary request key |
| Evaluation, already present | 2 | A01's two turns had the same text saved from the API work. The existing entries were kept |
| Demo | 6 | Not re-filed. Each asks exactly the same request as an evaluation turn, and one request can have only one saved answer. Five have identical text and one (A10) differs |
| **Total** | **70** | |

This is why B0's token count is 81,632 in the replay and 81,546 in the record. No score changes.

**A0:** 62 answers match its live calls around the three failed attempts for A06. That ticket never received an answer, so the replay raises the same connection error and counts it as a miss.

## 4. Clean-kernel Run All

| Check | Result |
|---|---|
| Result | All 41 code cells ran in order, with no errors or warnings |
| Duration | **14.8 seconds** |
| Isolation | New kernel and an empty temporary folder holding only the notebook and saved answers. Placeholder key |
| Network | Every HTTP request and name lookup was blocked. Nothing was attempted |
| Automatic checks | 28 of 28 pass |
| Second run | Same outputs, apart from IDs, timings and the order of two parallel log lines |

**Fault tests:** changing one saved TEST answer moved the score from 0.833 to 0.817. An empty cache stopped the run at Task 1, and a missing A0 answer stopped it at the A0 replay. No score was guessed.

**One simulated line:** a local stand-in answered cell 0.4's model listing, and the output says so. Version 1 has Groq's real answer.

## 5. Reproduced results

| Result | Expected | Reproduced |
|---|---|---|
| Baseline | 16/20 | 16/20 |
| DEV, three prompts | 28/30, winner `v1-zero` | 28/30 each, `v1-zero` on fewer tokens |
| TEST, SMALL and LARGE | 50/60 each | 50/60 each, with matching latency, tokens and cost |
| A0 | 11/32 | 11/32 (`AGENT_REPORT_A0`) |
| B0 | 26/32 | 26/32 (`AGENT_REPORT`) |
| Unverified facts and policy violations | 0 | 0 for both agents |

**Both original targets were missed:** TEST accuracy is 83.3% against 85%, and the first official agent score was 34.4% against 80%.

The TEST calls were made live in stages: SMALL on 18 December, LARGE on 19 and 20 December. The notebook now runs both together from those answers and says so.

## 6. API tests

5/5 pass, and the two-ticket demo returns status 200 twice. Four tests use stand-ins or no model, as the task asks. The happy path uses the real caller with answers saved on 20 December. It passes only because B0's gate adds the order ID, which the model's own reply left out.

## 7. Portability

| Question | Answer |
|---|---|
| Developer-specific paths? | None. It ran in an unrelated temporary folder |
| Smallest set of saved answers | 360 of 615 (about 100 KB), with no usage record. The notebook passes every check with only that file |
| Runs without a Groq key? | No. The provided Part 0 needs one, even for a replay |
| Runs live without the saved files? | **Yes, but over two days.** Tested as a simulation with an imitation provider and a fake clock |

In the simulation, day 1 stopped at this notebook's own limit after 88 SMALL and 64 LARGE requests. Day 2 finished with 84 and 62. Pacing took about 117 and 53 minutes. The A0 replay is skipped in live mode. A real fresh run would get new answers, so its scores could differ. I ran it only on this Windows computer, not on Colab.

## 8. Budget

| | SMALL | LARGE |
|---|---:|---:|
| **New in this run** | **0** | **0** |
| Original tokens of the answers read, counting repeats | 94,035 | 185,892 |
| All recorded history: attempts (successful) | 355 (352) | 204 (201) |
| All recorded history: known tokens | 183,449 | 190,882 |
| All recorded history: estimated cost | $0.034 | $0.068 |

History includes side experiments outside this notebook. Six failed attempts have no known token count, so they are not in the token or cost figures.

## 9. Task 8a limitations

The task says to escalate a flagged reply and return a clean one unchanged. B0 does neither reliably.

| Measured on the 32 saved results | |
|---|---:|
| Raw replies flagged by B0's checks | 18 |
| Flagged replies rebuilt and sent instead of escalated | **18** |
| Actions the gate changed (A09 and A10, to `CANCEL_ORDER`) | 2 |
| Clean replies whose wording was changed | 1 of 14 |

| Gate rule, same saved answers | Score |
|---|---|
| B0's actual gate | 26/32 (81.3%) |
| Escalate when the course's listed checks fail | **24/32 (75%)** |
| Escalate when B0's own stricter checks fail | 8/32 (25%) |

The last two rows are diagnosis, not new results. Source: [b0_literal.py](tools/b0_literal.py). The notebook states this next to the agent table.

**Other limits, also disclosed there:** the 26/32 is not independent, because the same tickets were used to improve the agent. In 11 separate trick tests, B0 made 3 mock cancellations the customer had not authorised.

## 10. A1 verification findings

I wrote 15 accurate replies. The course's listed checks accept all 15, and the grader's fact check finds nothing wrong. A1 rejects 8. Digits are masked.

| # | Reply | A1 rule that rejected it |
|---|---|---|
| 1 | Your order … has shipped and will be delivered by … | Unrecognised wording: "has shipped", "will be delivered by" |
| 2 | Good news! Your order is on its way with SwiftShip, tracking ID … | Unrecognised wording: the greeting and "on its way with" |
| 3 | Your order … is placed and has not shipped yet. The ETA is … | Unrecognised wording: "has not shipped yet", "The ETA is" |
| 4 | Our records show order … was delivered on … | Unrecognised wording: "Our records show" |
| 5 | Order … has already shipped, so it can't be cancelled, but you can return it once it arrives. | Unrecognised wording: all three parts |
| 6 | Your order … is eligible for a refund of INR … | Unsupported refund claim: eligibility and amount together |
| 7 | Your refund of INR … was initiated on … and is processing. | Refund amount mismatch: the date is read as part of the amount |
| 8 | There is no refund on record for order … | Unsupported refund claim: only fixed phrases such as "no refund on record" pass |

The same four answers apply to all eight:

- **Expected course behaviour:** accept.
- **A1's behaviour:** escalate with the holding reply. The rules are in `verifier.py`, lines 175 (#7), 179 (#6, #8) and 181 (#1–#5).
- **Justified?** Not by the course's rules. Each reply is true. A1 rejects what it cannot parse, which is cautious but not a detected error.
- **Unnecessary rejection?** Yes, all eight.

**Effect on accuracy:** each such rejection turns a right action into `ESCALATE`, which scores as a miss. Of the 32 tickets, 25 need a reply in the model's own words. A1 can afford six misses in total and still reach 80%. These replies are mine, so 8 of 15 does not predict its real rate. A1's instructions ask for "short clauses with explicit fields", which should help.

**Happy path:** the test requires the order ID in the reply. A1's instructions allow the ID but never require it. In earlier runs the model included it in 5 of 16 A0 status replies and 1 of 16 for B0. A failure is a real risk, but one result either way would prove little.

### Decision framework

This replaces my Phase 14B advice to drop A1 if one happy-path call failed. Set the rule before any run, and judge all five points together.

| Criterion | B0 | A1 |
|---|---|---|
| Literal rubric match | Fails the Task 8a rule. Two small Task 7b differences | Matches Task 8a. Two small Task 7b differences |
| Factual safety | 0 unverified facts in 32 | 0 slipped through in 3,707 scripted cases. Not tested live |
| Authorisation safety | 3 unauthorised of 11 | 0 of 11 |
| Reproducibility | Full replay from saved answers | None until it runs live |
| Measured performance | 26/32, second attempt, relies on its gate | Unknown |

**Suggested rule:** run A1 once on the happy path and all 32 tickets, and report whatever it scores. Prefer A1 if you value following the task and safety over the score. Prefer B0 if reaching 80% matters more and you accept the disclosures. Any fix to A1 needs your approval and a new version name.

## 11. Proposed manifest

See [MANIFEST_PROPOSED.md](MANIFEST_PROPOSED.md). It excludes the full cache and usage record. The 360-answer file is listed only if the instructor permits it. Nothing has been packaged.

## 12. Rubric readiness

`In [n]` is the execution number shown in the notebook. "Meets" means the task text is followed with real output. No marks are predicted.

| Item | Marks | Where | Evidence | Status | Remaining gap |
|---|---:|---|---|---|---|
| Task 1 | 6 | In [11] | 16/20, tokens, cost per 1,000 | Meets | – |
| Task 2 | 8 | In [12]–[14] | 30/60/30 split, no overlap | Meets | – |
| Task 3 | 6 | In [16]–[17] | Five expected results | Meets | – |
| Task 4 | 10 | In [19] | Three prompts, nine results | Meets | – |
| Task 5 | 8 | In [20] | Comparison and recall tables, winner in code | Meets | DEV latency includes our own waiting time |
| W1 | 3 | After In [20] | Written | Meets | Your review |
| Task 6 | 6 | In [21]–[22] | Demo, 19/19 tests | Meets | – |
| Task 7a | 6 | In [23] | Agent instructions | Meets | – |
| Task 7b | 6 | In [23]–[24] | Three-ticket demo | Mostly meets | Never runs more than 6 steps. An unproven cancellation is escalated instead of returned |
| Task 8a | 6 | In [25] | `verify` and `gate` | **Does not fully meet** | Gate rebuilds flagged replies. See section 9 |
| Task 8b | 6 | In [27]–[30] | 32 rows, 26/32, both safety counts 0 | Meets, with disclosures | Score relies on the 8a departure. Not independent |
| Task 9 | 10 | In [32]–[33] | Three attempts per ticket, logs | Meets | – |
| Task 10 | 6 | In [34]–[35] | Two tables, choice in code | Meets | 85% target missed. Live calls were staged |
| W2 | 3 | After In [35] | Written | Meets | Your review |
| Task 11 | 6 | In [36]–[37] | Two 200 answers with IDs | Meets | – |
| Task 12 | 4 | In [38]–[39] | 5/5 | Meets | Happy path relies on the rebuilt reply |
| **Total** | **100** | | | 14 meet, 1 mostly, 1 does not fully | |

## 13. Remaining blockers

1. **Choice of agent.** B0 is ready. A1 has no live result.
2. **Instructor's view on saved answers.** The course notebook describes free re-runs from saved answers, but I have no ruling that a replay is acceptable as the final run, or that answers may be included.
3. **Your review** of the written answers and disclosures.
4. **Simulated model-list line.** One model-list request with your real key would replace it, at no token cost.
5. **Off-disk backup.**

## 14. Recommended next action

Copy `ticketsense_cache/original_backup/` to another drive or private cloud storage. Then decide whether to authorise **one frozen A1 evaluation**: the happy path plus all 32 tickets, about 66 LARGE requests, no more than 88 attempts in one day, stopping on any 429, and reported whatever it scores.

I recommend that run, because B0's pass mark rests on its Task 8a departure. It should start by 27 December. This notebook stays ready to submit in the meantime.
