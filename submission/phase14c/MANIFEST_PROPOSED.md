# Proposed submission manifest

Proposal only. No bundle or ZIP has been made.

## Include

| Item | File | Note |
|---|---|---|
| Notebook | `TicketSense_Final.ipynb` | All outputs saved. A grader can read everything without running it |
| README | `README.md` | Results, gaps and how to run |
| Dependencies | `requirements.txt` | Copy of the tested list in `submission/phase14_candidate/`, plus `python-dotenv==1.2.4` |

## Include only if the instructor permits saved answers

| Item | File | Note |
|---|---|---|
| Minimal replay evidence | `ticketsense_cache/llm_cache.json` | 360 of 615 answers, about 100 KB. Tested: the notebook runs fully with this file alone. Made by `tools/make_bundle.py` |
| Origin record | `provenance.json` | Hashes, token counts and times. No customer or model text |

The answers are model text about invented mock orders. They include order numbers and amounts from the course's mock data. They hold no key and no real customer data.

## Leave out

- `.env`, any key, and the full private cache and usage record
- `ticketsense_cache/original_backup/`
- `earlier/`, `run_record.json`, this file and `PHASE14C_REPORT.md`, unless you want to share them
- The course PDF and the original course notebook
- `tools/`: these scripts depend on the project folder

## Run instructions for a grader

1. Use Python 3.13 and install `requirements.txt`.
2. Set `GROQ_API_KEY`. Part 0 of the course notebook needs a key even for a replay. It sends one model-list request, which uses no tokens. The first run also downloads the course dataset.
3. **With the saved answers:** keep `ticketsense_cache/` beside the notebook and choose Run All. It takes well under a minute after the dataset loads.
4. **Without them:** the notebook stops at Task 1 with a clear message. To run live, set `ALLOW_LIVE_CALLS = True`. Under this notebook's own daily limits that takes two days, and scores may differ.

## Where the evidence comes from

| Result | Live calls made |
|---|---|
| Baseline, DEV | From 15 December 2026 |
| A0 agent, 11/32 | 17–18 December |
| B0 agent, 26/32 | 18–19 December |
| TEST, SMALL | 18 December |
| TEST, LARGE | 19–20 December |
| API happy path | 20 December |
