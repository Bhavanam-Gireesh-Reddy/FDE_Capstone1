# TicketSense

**An AI order-support assistant that checks its replies against shop records before sending them.**

Gireesh Reddy Bhavanam · Capstone 1, AI Forward Deployed Engineering, IIT Delhi × Varsity by InterviewBit, October 2026 cohort

TicketSense labels customer messages, handles four routine order requests with tools, and sends uncertain cases to a person. It is a finished academic project (V1, frozen in December 2026), not a production system. The shop, its orders and its human queue are simulated.

![Overview page of the TicketSense portfolio](portfolio/screenshots/phase16/overview.png)

| Question | Result | Evidence |
|---|---|---|
| Does it label messages correctly? | **50/60 (83.3%)**. Target 85%, **missed** | Live, unseen tickets |
| Does the agent take the right action? | First official run **11/32 (34.4%)**. Target 80%, **missed** | Live |
| Did the selected version improve? | **26/32 (81.3%)**, on the same 32 tickets | Live, not independent |
| Does it follow the assignment's checking rule? | **No.** With that rule the same answers score 24/32 (75%) | What-if replay |
| Is it safe to connect to real orders? | **No.** It allowed 3 of 11 unauthorized cancellations | Scripted test |
| What does classification cost? | About **$0.09 per 1,000 tickets** at list price | Calculated from test averages |

**Contents:** [Overview](#project-overview) · [Requirements](#business-requirements) · [Architecture](#system-architecture) · [Technology](#technology-stack) · [Data](#dataset-engineering) · [Prompts](#prompt-engineering) · [Agent](#agent-architecture) · [Results](#experiments-and-results) · [Root causes](#root-cause-analysis) · [Cost](#cost-latency-and-operations) · [Run it](#installation-and-execution) · [API](#api) · [Tests](#testing-and-reproducibility) · [Repository](#repository-structure) · [Limits](#security-and-limitations) · [Lessons](#engineering-lessons-and-roadmap)

## Project overview

Kartly is a fictional Indian online shop. The assignment says its order desk gets about 5,000 messages a day. **That number is a scenario. TicketSense has only processed evaluation tickets**, using 632 model requests in total.

Most messages are routine: track an order, cancel it, ask for a refund. Three things make them hard to automate:

- Customers write informally, with typos and missing order numbers.
- A fluent reply can be false. "Your refund has been credited" is harmful if the refund has only started.
- Some actions cannot be undone, so permission must be clear first.

**In scope:** labelling 12 order intents plus `OTHER`, resolving four of them, checking replies, escalation, an API, and measured cost and latency.
**Out of scope:** real orders, payments, customer sign-in, staffed review and deployment.

## Business requirements

| Requirement | How TicketSense handles it |
|---|---|
| Classify intent | One of 13 labels plus a high or low confidence flag, as validated JSON |
| Resolve routine requests | An agent handles tracking, cancelling, refund requests and refund tracking |
| Stay factual | Order IDs, amounts, dates and statuses are compared with tool results |
| Authorize cancellations | The order must be looked up, placed or packed, and named by the customer |
| Apply refund policy | Delivered within 7 days, up to ₹5,000, no earlier refund. The result is only "eligible". No payment is made |
| Escalate | Low confidence, other topics, errors and unresolved problems get a fixed holding reply |
| Be reliable | 30-second timeout, three tries for temporary errors, rate limiting, safe fallback |
| Control cost | Token use is recorded for each request, and repeat runs read saved answers |
| Offer an API | `POST /tickets` and `GET /healthz` with strict input checks |

## System architecture

Diagrams 1 to 8 show what is built. Diagram 9 is a proposal.

### 1. High-level view

```mermaid
flowchart LR
  C[Customer message] --> API[FastAPI service]
  API --> CL[Classifier<br/>GPT-OSS 20B]
  CL -->|four routine intents,<br/>high confidence| AG[Agent B0<br/>GPT-OSS 120B]
  CL -->|anything else| H[Simulated human queue]
  AG <--> T[Six tools]
  T <--> DB[(Mock order database)]
  AG --> V[Rebuild and verify]
  V -->|no problems| R[Reply]
  V -->|problems| H
```

### 2. Life of a ticket

```mermaid
stateDiagram-v2
  [*] --> Received
  Received --> Rejected: invalid input, 422
  Received --> Classified
  Classified --> HumanQueue: other intent or low confidence
  Classified --> AgentWorking: routine intent
  AgentWorking --> HumanQueue: error or step limit
  AgentWorking --> Checked: final answer
  Checked --> Answered: no problems left
  Checked --> HumanQueue: problems remain
  Answered --> [*]
  HumanQueue --> [*]
  Rejected --> [*]
```

### 3. Classification and routing

```mermaid
flowchart TD
  A[Ticket text] --> B[Prompt v1-zero]
  B --> C[Model returns JSON]
  C --> D{Valid label and fields?}
  D -->|no| O[OTHER, needs a person]
  D -->|yes| E{OTHER or low confidence?}
  E -->|yes| H[Human queue]
  E -->|no| F{One of the four<br/>agent intents?}
  F -->|no| H
  F -->|yes| G[Agent]
```

The customer's original words go to the agent. A label never authorizes an action.

### 4. The agent loop

```mermaid
flowchart TD
  S[Rules and ticket] --> M[Model writes one JSON step]
  M --> Q{What is it?}
  Q -->|tool command| V{Known tool and<br/>valid arguments?}
  V -->|yes| X[Run tool]
  V -->|no| E[Return an error]
  X --> N[Add result to the conversation]
  E --> N
  N --> L{Six steps used?}
  L -->|no| M
  L -->|yes| H[Hand over to a person]
  Q -->|final answer| F{Order looked up<br/>if one was named?}
  F -->|no| E
  F -->|yes| R[Raw result]
```

### 5. Tools and the mock database

```mermaid
sequenceDiagram
  participant A as Agent loop
  participant G as Consent guard
  participant T as Tool
  participant D as Mock database
  A->>T: get_order
  T->>D: read
  D-->>A: copy of the order
  A->>G: cancel_order
  alt customer text accepted, order matches, placed or packed
    G->>T: allow
    T->>D: set cancelled, refund processing
    T-->>A: receipt, ok true
  else refused
    G-->>A: error, nothing changed
  end
```

### 6. B0's rebuild and check

```mermaid
flowchart TD
  R[Raw result] --> C{Did a cancellation<br/>succeed in this run?}
  C -->|yes| L[Set action to CANCEL_ORDER]
  C -->|no| K[Keep the model's action]
  L --> B[Rebuild the facts from tool results]
  K --> B
  B --> V{Any problems in<br/>the rebuilt reply?}
  V -->|no| S[Return the rebuilt reply]
  V -->|yes| H[Holding reply, needs a person]
```

**This departs from the assignment.** Task 8a says to escalate a flagged reply and return a clean one unchanged. Correcting and rebuilding are not allowed by that rule.

### 7. Human escalation

```mermaid
flowchart LR
  A[Unclear or unsupported] --> H[ESCALATE<br/>needs_human = true]
  B[Model error or timeout] --> H
  C[Step limit] --> H
  D[Unresolved check problem] --> H
  H --> M[Fixed holding reply]
  H --> Q[Simulated queue]
  Q -.portfolio demo only.-> P[Approve, revise or reject]
```

### 8. An API request

```mermaid
sequenceDiagram
  participant U as Client
  participant F as FastAPI
  participant C as Classifier
  participant G as Agent and gate
  U->>F: POST /tickets
  alt invalid input
    F-->>U: 422 with a request ID
  else valid
    F->>C: classify
    opt routine and confident
      F->>G: resolve and check
    end
    Note over F: any failure becomes ESCALATE
    F->>F: write one log line, no ticket text
    F-->>U: 200 with action, reply and needs_human
  end
```

### 9. Proposed future architecture (not built)

```mermaid
flowchart LR
  U[Signed-in customer] -.-> A[API with order ownership]
  A -.-> G[Agent asks for clear consent]
  G -.-> O[(Real order system,<br/>safe to retry)]
  G -.-> W[Lasting review queue]
  W -.-> S[Support staff]
  A -.-> M[Monitoring and alerts]
```

## Technology stack

| Technology | What it does here |
|---|---|
| Python 3.13 | The notebook, agent, tests and evaluation scripts |
| Groq API, through the `openai` package | Runs the models. Groq offers an OpenAI-compatible endpoint |
| `openai/gpt-oss-20b`, `openai/gpt-oss-120b` | The smaller model classifies. The larger one runs the agent |
| Pydantic | Checks model output, API input and API output |
| FastAPI, Uvicorn | The ticket API, and the local service behind the portfolio |
| `asyncio` | Batch classification with timeouts, retries and a concurrency limit |
| Hugging Face `datasets` | Downloads the ticket dataset |
| NumPy | The experimental TF-IDF and SVM classifier |
| Next.js, React, TypeScript, Tailwind CSS | The portfolio website |
| Recharts, Zod | Charts, and checks on data from the local service |

There is no agent framework, vector database, cloud service or container. The agent loop is plain Python.

## Dataset engineering

**Source:** the [Bitext customer support dataset](https://huggingface.co/datasets/bitext/Bitext-customer-support-llm-chatbot-training-dataset) on Hugging Face, with 26,872 messages and 27 intents. Its page lists the [CDLA-Sharing 1.0](https://cdla.dev/sharing-1-0/) licence. It is downloaded when needed and is not included here. Check the current terms before sharing any data taken from it.

- **Labels:** 12 order-desk intents keep their names. All others become `OTHER`.
- **Placeholders** such as `{{Order Number}}` are filled with mock values.
- **Cleaning:** 77 rows matching reserved examples and 2,573 duplicates were removed, leaving 24,222.
- **Leakage checks:** the splits share no text with each other or with the reserved examples. Prompt examples come only from POOL.

| Set | Size | Purpose |
|---|---:|---|
| SAMPLE | 20 | Baseline |
| DEV | 30 | Choosing the prompt. 2 per intent, 6 `OTHER` |
| TEST | 60 | Final score, once the prompt was frozen. 4 per intent, 12 `OTHER` |
| POOL | 30 | Examples for the few-shot prompt |
| AGENT_SET | 32 | Agent tickets, 8 for each of four intents, covering different order states |
| Paired holdout | 120 | Extra research. Same dataset, unseen tickets |
| External challenge | 130 | Extra research. Newly written synthetic tickets. No independent person has reviewed the labels |

**Mock database:** generated orders in five states (placed, packed, shipped, delivered, cancelled), with a fixed date so results can be repeated. It is reset before each agent ticket.

## Prompt engineering

Each prompt asks for the same JSON: `intent`, `confidence` and `summary`. Prompts have version names, and the winner was frozen before TEST.

| Prompt | DEV score | Tokens per ticket | Cost per 1,000 | Median network time |
|---|---:|---:|---:|---:|
| **v1-zero**: instructions only | 28/30 | 476.5 | $0.0902 | 650 ms |
| v2-fewshot: plus 15 examples | 28/30 | 694.5 | $0.1273 | 728 ms |
| v3-cot: reasons first | 28/30 | 518.9 | $0.1000 | 597 ms |

All three tied, so the official rule chose the one using the fewest tokens. On 30 tickets, a difference of one or two would not mean much anyway.

**Model choice.** Both models scored 50/60 on TEST. The smaller one won on cost. They differ in where they fail: each sent four non-agent tickets to the agent, and both were weakest on delivery questions.

## Agent architecture

**Six tools:** `get_order`, `track_shipment`, `get_refund_status`, `get_policy`, `cancel_order` and `handoff_to_human`. Only `cancel_order` changes anything.

**Six final actions:** `SHARE_STATUS`, `CANCEL_ORDER`, `OFFER_RETURN`, `START_REFUND`, `ASK_ORDER_ID` and `ESCALATE`.

**Controls in code, not only in the prompt:**
- At most six steps, and only registered tools with checked arguments.
- `cancel_order` runs only after a lookup, for one matching order, in the right state, when a phrase check accepts the customer's text.
- Each successful cancellation leaves a receipt, which later checks rely on.
- `START_REFUND` needs the eligibility facts from a lookup.
- Any failure ends with the holding reply and `needs_human = true`.

**Five frozen versions**

| Version | Approach | Live final score | Scripted tests | Unauthorized cancellations | Status |
|---|---|---:|---:|---:|---|
| A0 | Escalates flagged replies | 11/32 | 27/33 | 3 of 11 | First official run |
| **B0** | **Rebuilds replies and corrects labels** | **26/32** | **32/33** | **3 of 11** | **Selected for academic V1** |
| A1 | Escalates flagged replies, stricter consent | 7/32 | 28/33 | 0 of 11 | Live comparison |
| B1 | Whole-message consent grammar | Not run | 30/33 | 0 of 11 | Research. Refused 3 of 4 valid requests |
| B1.1 | B1, allowing greetings and short reasons | Not run | 30/33 | 0 of 11 | Research |

B0 was chosen after its score and A1's were known. It has the best measured result, along with a rule departure and a safety weakness that are both disclosed.

## Experiments and results

**Types of evidence.** These are not interchangeable.

| Type | Meaning |
|---|---|
| Live | Real requests to Groq |
| Replay | The saved answers from a live run, processed again without new requests |
| What-if replay | Saved answers scored under a rule that never ran live |
| Scripted | Prepared answers that test the code, not the model |
| Offline | Local classifiers, with no language model |
| Projection | Calculated from averages, such as cost per 5,000 tickets |

### Coursework results

| Test | Result | Type |
|---|---|---|
| Baseline on SAMPLE | 16/20 (80.0%) | Live |
| DEV, each of three prompts | 28/30 (93.3%) | Live |
| TEST, 20B | 50/60 (83.3%) | Live |
| TEST, 120B | 50/60 (83.3%) | Live |
| Agent A0, model's own action | 24/32 (75.0%) | Live |
| Agent A0, final | 11/32 (34.4%) | Live |
| Agent B0, model's own action | 24/32 (75.0%) | Live |
| Agent B0, final | 26/32 (81.3%) | Live, same tickets as A0 |
| B0's answers under the literal Task 8a rule | 24/32 (75.0%) | What-if replay |
| B0's own strict check, escalating if flagged | 8/32 (25.0%) | What-if replay |
| API tests, B0 | 5/5 | One live test, four with stand-in models |

The official checks found no unsupported facts and no policy violations in the final replies. Those checks have a known gap, described [below](#root-cause-analysis).

### Extra research

| Test | Result | Type |
|---|---|---|
| Agent A1, model's own action | 26/32 (81.3%) | Live |
| Agent A1, final | 7/32 (21.9%) | Live |
| API tests, A1 | 4/5 | One live test, four with stand-in models |
| Language model on 120 tickets from the same dataset | 100/120 (83.3%) | Live |
| SVM on the same 120 | 120/120 (100%) | Offline |
| SVM on 130 external-style tickets | **46/130 (35.4%)** | Offline |
| SVM on 26 adversarial messages | 13 wrongly sent to the agent | Offline |

**The 32 agent tickets are not independent evidence.** After A0's run, I studied them and changed the agent. B0 and A1 were then run on the same tickets. New tickets are needed to know how either would perform.

**The SVM is a warning about easy tests.** It was perfect on tickets like its training data and failed on new wording, always reporting high confidence. It was rejected. The language model was not run on the external set, so no claim is made that it would do better there.

**The hybrid** keeps the language model's label and escalates when the SVM disagrees. On the 120 tickets it corrected no labels. It stopped seven wrong handovers to the agent, and all 76 labels it kept were right. The cost was 12 more tickets for people to review (44 instead of 32).

![Evaluation page](portfolio/screenshots/phase16/evaluations.png)

## Root cause analysis

I replayed B0's saved answers and studied each failure.

**Why the literal rule scores 24/32.** Eight tickets were already wrong before any checking:

| Cause | Tickets |
|---|---|
| The model handed over when it did not need to | 4: A06, A13, A30, A31 |
| The work was right but the final label was wrong | 2: A09, A10 |
| B0's consent guard blocked the cancellation | 2: A11, A12 |

**Why B0 scores 26/32.** It corrected the labels on A09 and A10. **Those two tickets are the entire gain from 75% to 81.25%.** Both corrections were safe, since the customers had asked to cancel and the orders were cancelled. A gain of two tickets in 32 could easily be chance.

**What B0's 18 warnings really were**

| Finding | Count |
|---|---:|
| False alarm about wording or format | 15 |
| Label did not match the tool result | 2 |
| A real factual mistake | 1 |

**The mistake (A26):** the model said a refund was *credited* on 2026-11-28. That was the date the refund *started*. The official check passes it, because it only asks whether the date appears in the order. B0's rebuilt reply is correct.

**The opposite failures of B0 and A1.** B0's guard allowed cancellations when a customer asked to wait for approval, asked a question, or described a hypothetical. A1 stopped all of those, but its checker also blocked 19 live replies whose action was right. Of these, 8 were fully accurate and 6 contained real date mistakes that the official check misses, by my own reading.

**What this teaches**
1. A checker needs its own evaluation. Here, false alarms cost more tickets than wrong facts did.
2. "This contradicts the data" and "I cannot read this" are different findings.
3. A true value attached to the wrong meaning is still a false statement.
4. Permission must be checked before the action. Checking the reply is too late.
5. Report the model's own result separately from the corrected one.

![Root cause analysis page](portfolio/screenshots/phase16/root-cause.png)

## Cost, latency and operations

Totals come from the usage records. The A1 record started as a copy of the main one, so only its 73 new requests are added.

| Work | Requests | Known tokens | Value at list price |
|---|---:|---:|---:|
| Coursework, 15–20 December | 379 | 278,115 | $0.0845 |
| Research: extra prompt trials | 60 | 38,690 | $0.0071 |
| Research: 120-ticket comparison | 120 | 57,526 | $0.0109 |
| Research: A1 live evaluation | 73 | 66,837 | $0.0241 |
| **Total** | **632** | **441,168** | **$0.1266** |

- **Known usage:** 626 requests succeeded, using 405,079 input and 36,089 output tokens.
- **Unknown usage:** six requests failed (three rate limits, three connection errors) with no token record.
- **Actual charges:** not known. No invoice was checked. The values use Groq's listed prices from 8 December 2026: $0.17 and $0.36 per million tokens for 20B, $0.33 and $0.71 for 120B.
- **Saved answers:** repeat runs use no new tokens and are not counted twice.
- **Model-list requests:** these use no tokens and are not in the usage record. The two final notebook runs made one each.

| Latency on TEST | Median | 95th percentile |
|---|---:|---:|
| 20B | 497 ms | 613 ms |
| 120B | 585 ms | 1,348 ms |

**Waiting for rate limits matters more than model speed.** In the 120-ticket comparison, a typical request took 0.6 seconds on the network but 8.4 seconds overall.

| Projection at list price | Per 1,000 | Per 5,000 |
|---|---:|---:|
| Classify with 20B | $0.091 | $0.46 |
| Classify with 120B | $0.181 | $0.90 |
| B0 agent, for tickets that reach it | $0.90 | $4.51 |

These leave out hosting, storage and staff. **The free account could not support 5,000 tickets a day.** It allowed about 100 requests and 200,000 tokens a day for each model, while classifying 5,000 tickets needs 5,000 requests and about 2.4 million tokens.

![Cost and latency page](portfolio/screenshots/phase16/costs.png)

## Installation and execution

**You need:** Python 3.13 (tested on 3.13.7). For the website, Node.js 20.9 or newer (tested on 22.19). For live runs, a Groq API key.

The Windows commands use PowerShell from the project root. Installing into a new environment on another computer has not been tested. **macOS and Linux are untested.**

### 1. Set up Python

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

macOS or Linux (untested):

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Activate the environment again in each new terminal. If PowerShell blocks activation, use `.\.venv\Scripts\python.exe` in place of `python`. The project's own environment is called `.FDE_Capstone`.

### 2. Set the Groq key

Only the notebook needs a key. Copy the template, then edit `.env` in a text editor:

```powershell
Copy-Item .env.example .env
```

Never put the key in a notebook, a command or a commit. `.env` is ignored by Git.

### 3. Choose how to run

| Mode | Needs | Time | What you get |
|---|---|---|---|
| Read the saved notebook | Nothing | – | All recorded outputs |
| Offline tests and simulated website | No key | Minutes | Checks of the code. No model results |
| Replay saved answers | The private saved answers, a key and internet | Under a minute | The recorded results, with no new tokens |
| New live run | Your own key | About two days within the daily limits | New results, which may differ |

**The notebook.** Install a program that opens notebooks, such as VS Code or Jupyter. Jupyter is not in `requirements.txt`, and this project did not test installing it:

```powershell
python -m pip install notebook
```

```powershell
python -m notebook submission\final_submission\TicketSense_Final.ipynb
```

- **Dataset:** the notebook downloads it on the first run.
- **Live run:** set `ALLOW_LIVE_CALLS = True` in the first code cell, then choose Run All. A rate-limit error stops the run. Run it again later, and finished answers are reused.
- **Replay:** keep `ALLOW_LIVE_CALLS = False` and put the saved answers in `ticketsense_cache` beside the notebook. They are private and not included, so without them the run stops at Task 1. Replay still makes one request, for Groq's model list.

### 4. The website

```powershell
cd portfolio\frontend
npm.cmd ci
npm.cmd run dev -- --port 3000
```

Open <http://127.0.0.1:3000>. The browser simulation needs nothing else.

To use the local classifiers too, open a second terminal at the project root:

```powershell
python -B -m uvicorn portfolio.backend.app:create_app --factory --host 127.0.0.1 --port 8012 --no-access-log
```

This service needs private files that are not published: the SVM model, the full notebook and the saved answers. Without them it sends every ticket to review. It has no sign-in, so keep it on your own computer.

### Troubleshooting

| Problem | What to do |
|---|---|
| `GROQ_API_KEY is unavailable` | Create `.env` as in step 2, or set the variable |
| `Groq rejected the key (401)` | Create a new key in the Groq console |
| The run stops at Task 1 | The saved answers are missing. Turn on live calls, or add them |
| The run stops with a rate limit | Wait for the daily limit to reset, then run again |
| `npm` is blocked in PowerShell | Use `npm.cmd` |
| "Local API unavailable" on the website | Start the service on port 8012, and keep the website on port 3000 |

## API

The API is built by `make_app()` in Task 11 of the notebook. The recorded runs call it inside the notebook, not over a network.

| Endpoint | Purpose | Responses |
|---|---|---|
| `GET /healthz` | Health check | 200 `{"status": "ok"}` |
| `POST /tickets` | Handle one ticket | 200 with a result, or 422 for invalid input |

**Request:** `ticket_id` (text) and `text` (1 to 2,000 characters). Other fields are rejected.
**Response:** `request_id`, `intent`, `action`, `reply`, `needs_human`. The ID is also in the `X-Request-ID` header.
**Failures:** if the model fails or returns nonsense, the answer is still 200, with `action` set to `ESCALATE`, a holding reply and `needs_human` set to true.

### Try the portfolio service

This is a separate, simpler service on port 8012, with a different request format. It never contacts Groq.

```powershell
$body = @{ engine = "svm"; text = "Where is my order KRT-135753? Please track it." } | ConvertTo-Json
Invoke-RestMethod http://127.0.0.1:8012/tickets -Method Post -ContentType "application/json" -Body $body
```

Expected: `action` is `SHARE_STATUS` and `needs_human` is `False`.

| Endpoint | Purpose |
|---|---|
| `POST /tickets` | `engine` (`llm`, `svm` or `hybrid`) and `text`. `llm` and `hybrid` only know one saved example |
| `GET /reviews`, `POST /reviews/{id}` | List and decide simulated reviews, kept in memory |
| `GET /evaluations` | Recorded results |

The service only knows orders `KRT-135753` and `KRT-204801`. It answers 422 for invalid input, 403 for other websites, 404 for an unknown review and 503 if the queue is full.

## Testing and reproducibility

| Suite | Covers | Last result |
|---|---|---|
| `tests/academic_offline.py` | Schemas, prompts, scoring | Passed |
| `tests/task9_offline.py` | Retries, timeouts, rate limits | 32 of 32 |
| `tests/phase7_offline.py` | API, gate and benchmark logic | 14 groups |
| `tests/phase9a_offline.py` | Fact checks | 37 cases |
| `tests/phase9d_offline.py` | B0's reconciliation | 21 cases |
| `tests/portfolio_offline.py` | Local portfolio service | 7 tests |
| `portfolio/frontend/tests` | Website logic, and shown numbers against records | 10 tests |
| `portfolio/frontend/scripts/smoke.mjs` | Every page in Chrome at three widths | Passed |

```powershell
python -B tests/task9_offline.py
```

```powershell
cd portfolio\frontend
npm.cmd run lint
npm.cmd run typecheck
npm.cmd test
npm.cmd run build
```

The Python suites need the author's private saved answers and usage records, so they will not all run from a public copy.

- **Clean run:** the submitted notebook was run from start to finish in a new kernel, using saved answers. No full live run has been done in one session.
- **Frozen versions:** each agent version has a recorded fingerprint, checked by `scripts/verify_phase13f0.py`.
- **Root cause data:** `docs/phase15a/analyze_b0.py` rebuilds the analysis, and gives identical files each time.
- **Limits:** a live rerun may give different answers, even at temperature 0. The models, limits and prices are Groq's and can change.

## Repository structure

```text
FDE_Capstone/
├── README.md                     This file
├── requirements.txt              Python packages
├── .env.example                  Template with no real key
├── TicketSense_Final.ipynb       Frozen development notebook
├── submission/final_submission/  Notebook, README and requirements for grading
├── portfolio/
│   ├── backend/                  Local service, no provider access
│   ├── frontend/                 Next.js website
│   └── screenshots/phase16/      Current screenshots
├── experiments/phase13/          Frozen agent versions and scripted tests
├── docs/                         Design documents and evidence for each phase
│   ├── phase15a/                 Root cause analysis
│   └── phase16/                  Cost totals, answer review, publication lists
├── scripts/                      Evaluation and integrity scripts
└── tests/                        Offline test suites
```

Not listed, and not for publication: API keys, saved answers and usage records, environments, `node_modules`, course files and the SVM model file. Some listed files contain course material too. **A public copy holds only part of this tree**.

## Security and limitations

- **Targets missed.** Classification reached 83.3% against 85%. The first official agent run reached 34.4% against 80%.
- **Rule departure.** B0 rebuilds and corrects flagged replies. Task 8a asks for escalation.
- **Reused tickets.** The 26/32 and 7/32 results come from tickets already studied.
- **Unsafe consent check.** B0 allowed 3 of 11 unauthorized cancellations in scripted tests. It must not control real orders.
- **Narrow fact checks.** The checker reads known wording. The official check can miss a true value used with the wrong meaning.
- **SVM.** It failed on external-style tickets and always reports high confidence.
- **Human handover.** It is simulated. If a handover follows a completed cancellation, the holding message does not mention the cancellation.
- **Simulated business.** Orders, refunds and the queue are mock data. There is no sign-in, order ownership or payment.
- **Not deployed.** There is no load test, monitoring or production review.
- **Saved answers.** They reproduce past results. They do not show how the models behave today.
- **Logs.** Log lines leave out ticket text and keys.

## Engineering lessons and roadmap

- **Measure the safeguards, not only the model.** The first checker turned 24 correct actions into 11.
- **A better score can hide a broken rule.** The gain only made sense after separating raw, literal and corrected results.
- **Test on different data.** One change of dataset took the SVM from 100% to 35%.
- **Freeze, then compare.** Fixed versions and saved answers made every later analysis possible without new requests.
- **Plan for rate limits early.** They shaped the schedule more than cost did.

**Next steps, none of them built**
1. Return the gate to the plain rule, and let the model fix contradictions before it.
2. Compare each date and amount with the field it describes.
3. Judge consent by meaning, and ask a person when it is unclear.
4. Evaluate any new version on new tickets, with the pass mark fixed first.
5. Add sign-in, a lasting review queue, safe retries, monitoring and load tests before using real orders.

More detail: [architecture recommendations](docs/phase15a/B0_ARCHITECTURE_RECOMMENDATIONS.md).

## Author and acknowledgements

**Gireesh Reddy Bhavanam**

- Built for Capstone 1 of the AI Forward Deployed Engineering program by IIT Delhi × Varsity by InterviewBit, which provided the case, starter notebook, mock data and grading helpers.
- Ticket data by Bitext. GPT-OSS models by OpenAI, served by Groq.

This is a student project. No institution or company named here endorses it, and it has not been used in production.
