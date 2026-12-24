# TicketSense Portfolio

Intelligent Support. Verified Resolution.

A Next.js website for TicketSense, the AI order desk built for the fictional shop Kartly. It explains the project, shows its recorded results and includes a simulated ticket service. It never contacts a model provider.

## Run locally on Windows

Use Node.js 20.9 or newer. Commands below use npm on PowerShell. Dependencies are isolated in `portfolio/frontend`.

```powershell
cd portfolio/frontend
npm.cmd ci
npm.cmd run dev -- --port 3000
```

Open [http://127.0.0.1:3000](http://127.0.0.1:3000). For production locally, use:

```powershell
npm.cmd run build
npm.cmd run start -- --port 3000
```

The browser simulation needs no backend. For local engines, run a second terminal at the project root using the existing environment.

```powershell
.\.FDE_Capstone\Scripts\python.exe -B -m uvicorn portfolio.backend.app:create_app --factory --host 127.0.0.1 --port 8012 --no-access-log
```

Use fictional input only. Select an engine on Customer portal. Original SMALL and hybrid support the **Approved cached example** only. The frozen SVM accepts local text. All orders and agent steps are simulated. On Human review, choose **Load local queue** to inspect escalations. Approval changes the in-memory review record only. The server is unauthenticated and intended solely for single-user loopback use. Do not expose either port publicly.

## Routes

| Route | What you can do |
| --- | --- |
| `/` | See the main results, the agent comparison and the known limits. |
| `/portal` | Try seven demo support scenarios, submit your own text, inspect the latest result and clear the conversation. |
| `/review` | Search the simulated queue, filter by status, and approve, revise or reject a response. |
| `/explorer` | Step through simulated traces, including two known weaknesses. |
| `/evaluations` | Compare prompts, models, agent versions and the SVM experiment. |
| `/root-cause` | See why B0 scores 26/32, and 24/32 under the assignment's rule. |
| `/safety` | Compare unauthorized cancellations across the five agent versions. |
| `/costs` | See recorded tokens, list-price value, latency and projections. |
| `/health` | See the service boundary and the request limits used in the live runs. |
| `/case-study` | Read the decisions, lessons, limits and roadmap. |
| `/architecture` | Follow a request and switch between the five agent versions. |
| `/about` | See the scope, data sources, simulation limits and author. |

## Where the numbers come from

All displayed results live in `frontend/src/lib/evidence.ts`. `npm.cmd test` compares them with the project's recorded files when those files are present. Each result carries a label: measured live, replay, offline, what-if replay, scripted or projection.

## Checks

```powershell
npm.cmd run lint
npm.cmd run typecheck
npm.cmd test
npm.cmd run build
```

With the app running and local Chrome installed, `node scripts/smoke.mjs` runs the browser smoke check and writes screenshots to `portfolio/screenshots/phase16`. It checks all 12 pages at three widths. Set `LOCAL_API_SMOKE=1` with both services running to include local engine and queue checks. Set `CHROME_PATH` or `SMOKE_URL` if your locations differ.

The shell remembers the theme preference in local browser storage. Browser fixtures and messages reset on navigation. Local reviews last until server restart. See the [architecture](architecture.md).
