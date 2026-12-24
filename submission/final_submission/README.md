# TicketSense: Kartly order desk

| | |
|---|---|
| **Author** | Gireesh Reddy Bhavanam |
| **Program** | AI Forward Deployed Engineering, IIT Delhi × Varsity by InterviewBit |
| **Cohort** | October 2026 |
| **Assignment** | Capstone 1, TicketSense |

`TicketSense_Final.ipynb` is my completed notebook. All outputs are saved, so it can be read and graded without running it.

## The assignment

Kartly is a fictional online shop. TicketSense must label each customer message, resolve routine order requests with tools, never state anything the shop's records do not support, run within Groq's free limits, and work as an API. The notebook has 12 tasks and three written answers.

| File | Contents |
|---|---|
| `TicketSense_Final.ipynb` | Code, saved outputs and written answers |
| `README.md` | This guide |
| `requirements.txt` | Tested package versions |

## How it works

1. **Classify.** `openai/gpt-oss-20b` returns one of 12 intents or `OTHER`, with high or low confidence.
2. **Route.** Order tracking, cancellation, refund requests and refund tracking go to the agent. Everything else goes to a person.
3. **Resolve.** `openai/gpt-oss-120b` works in at most six steps with six tools on a mock order database. Code checks each cancellation before it runs.
4. **Check.** The gate rebuilds the reply from the tool results and checks it. Unresolved problems are escalated.
5. **Serve.** FastAPI offers `POST /tickets` and `GET /healthz`. If a model fails, the customer gets a safe holding reply.

## Results

| Result | Value | Target |
|---|---|---|
| Baseline, 20 sample tickets | 16/20 | – |
| DEV, three prompts | 28/30 each. `v1-zero` chosen because it uses fewer tokens | – |
| Intent accuracy, TEST | 50/60 (83.3%) for both models. `openai/gpt-oss-20b` chosen on cost | 85%, **missed** |
| Agent, first official run | 11/32 (34.4%) | 80%, **missed** |
| Agent, revised version | 26/32 (81.3%), with 0 unverified replies and 0 policy violations by the provided checks | 80%, reached with the limits below |
| Cost per 1,000 tickets | $0.091 for 20B, $0.181 for 120B, at list price | Report both |
| API tests | 5/5 | 5/5 |

## Limits

- **The 26/32 is a second attempt on the same 32 tickets.** It is not independent evidence.
- **The revised agent departs from Task 8's gate rule.** It rebuilds flagged replies instead of escalating them. With only the checks listed in Task 8, the same answers score 24/32 (75%).
- **It made 3 unauthorised cancellations** in the mock database, in a separate test with 11 trick messages.
- **I also tried a stricter version (A1).** It escalates every flagged reply. It scored 7/32 on the same tickets and 4/5 on the API tests. I chose the revised version after seeing both scores.
- **The saved run used genuine Groq answers from earlier sessions** and made no new model calls. Its only request to Groq was the model list in cell 0.4.
- **Small token difference.** The replay counts 81,632 agent tokens. The original run counted 81,546, because it made separate calls for the demo tickets. No score changes.

The notebook explains the main points where they apply.

## Running it again

**1. Install.** Use Python 3.13. These are the Windows PowerShell commands. On macOS or Linux, activate with `source .venv/bin/activate` (not tested).

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

You also need a program that opens notebooks, such as Jupyter or VS Code.

**2. Add your Groq key.** Create a file named `.env` beside the notebook with this line, using your own key:

```text
GROQ_API_KEY=your_key_here
```

Do not type the key into the notebook, and do not share `.env`.

**3. Choose a mode.**

| Mode | What to do | What happens |
|---|---|---|
| New live run | Set `ALLOW_LIVE_CALLS = True` in the first code cell, then Run All | Makes new model calls. Takes about two days within the daily limits. Scores may differ |
| Saved answers | Keep `ALLOW_LIVE_CALLS = False` and place the `ticketsense_cache` folder beside the notebook | Repeats the recorded results in under a minute, with no new tokens |

The saved answers are not included here. Without them, a run with live calls off stops at Task 1 with a message instead of guessing a result.

**Dataset.** The first run downloads the course's Bitext dataset from Hugging Face, so it needs internet access.

**Limits on my account, for each model:** 10 requests a minute, 100 requests a day, 8,000 tokens a minute and 200,000 tokens a day. The notebook stays a little below these. If a rate limit stops the run, wait for it to reset and choose Run All again. Finished answers are reused.

**What was tested.** The saved outputs come from one complete run in a new kernel, using saved answers. I have not done a full live run in one session, and I have not tested installing on another computer.
