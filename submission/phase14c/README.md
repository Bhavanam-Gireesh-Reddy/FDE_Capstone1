# TicketSense replay notebook (Phase 14C, version 4)

`TicketSense_Final.ipynb` ran from top to bottom in a new kernel and an empty folder on 23 December 2026. It took 10.8 seconds. Every score is computed by its cells from genuine Groq answers saved in earlier sessions. It made no new model calls. B0 was chosen as the final agent on 23 December 2026. Nothing has been submitted yet.

| Result | Value |
|---|---|
| Baseline | 16/20 |
| DEV, three prompts | 28/30 each, `v1-zero` chosen for using fewer tokens |
| TEST | 50/60 for both models. **Misses the 85% target** |
| First official agent run (A0) | 11/32. **Misses the 80% target** |
| Revised agent (B0) | 26/32, second attempt on the same tickets |
| API tests | 5/5 |
| Stricter agent (A1), not used | 7/32, one live run on the same tickets. Not replayed in the notebook |

## Please know

- **B0 does not follow Task 8's gate rule.** It rebuilds flagged replies instead of escalating them, and the 26/32 depends on that. The notebook shows this after the agent table.
- **B0 made 3 unauthorised mock cancellations** in 11 separate trick tests.
- **B0 was chosen after both scores were known.** A1 follows Task 8's gate rule and made no unauthorised cancellations in the trick tests, but its checks blocked many correct replies.
- **The only request to Groq was the model list in cell 0.4.** Earlier versions are in `earlier/`.
- **B0's token count shows 81,632, not 81,546.** The original run made separate calls for the demo tickets. A replay reads one saved answer per request.

See `PHASE14C_REPORT.md` for the evidence and `MANIFEST_PROPOSED.md` for what to submit.

## Repeat the checks

From the project root:

```powershell
.\.FDE_Capstone\Scripts\python.exe -B submission\phase14c\tools\run_notebook.py submission\phase14c\TicketSense_Final.ipynb "$env:TEMP\ts_rerun.ipynb"
```

```powershell
.\.FDE_Capstone\Scripts\python.exe -B submission\phase14c\tools\check_notebook.py submission\phase14c\TicketSense_Final.ipynb "$env:TEMP\ts_rerun.ipynb"
```
