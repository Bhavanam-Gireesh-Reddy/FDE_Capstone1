# Portfolio architecture

## Boundary

The App Router app lives in `portfolio/frontend`. Browser simulation works independently. Explicit engine selection uses the Python service on loopback. The portfolio holds two distinct data sets:

- A typed snapshot of measured capstone reports in `src/lib/evidence.ts`. This includes the A0, B0 and A1 agent runs (11/32, 26/32 and 7/32 on the same tickets), SMALL and LARGE TEST (50/60 each), API tests, the root cause analysis, the safety tests, the SVM experiment and cost totals. `tests/evidence.test.ts` compares it with the project's recorded files.
- Synthetic orders, example ticket requests, review cases and traces in `src/lib/`. These drive Demo Mode interactions and are labeled accordingly in the interface.

## UI and service

The shared shell handles active navigation, mobile navigation, sidebar collapse, skip navigation and theme persistence. Reusable panels, metrics and badges handle evidence layout. The Tailwind layer and colocated shadcn-style Button primitive share semantic theme tokens. Recharts renders the bar charts. `charts.tsx`, `agent-chart.tsx`, `evidence.tsx` and `architecture-explorer.tsx` hold the shared chart, label and version-switching components. The app also supplies route-level loading and error states.

The inspected FastAPI notebook cell `sta-043` defines `POST /tickets` with `TicketIn` and `TicketOut`, plus `GET /healthz`. Zod validates the five response fields and the two request fields. The UI trims blank text before dispatch. `TicketService.submit(ticket, signal)` separates pages from any specific transport. It returns a schema-validated ticket result and optional demo detail. Those optional details are a separate UI envelope. They are not fields of the real `TicketOut` schema.

`mockTicketService` applies local deterministic scenario selection with an abortable response delay. Demo cancellation can return a simulated success action. The fixture itself stays unchanged. Human Review applies immutable updates to page state, so there is no real queue, workflow database, transaction or payment execution.

## Frozen capstone flow

Input validation → structured intent classification → deterministic routing → bounded ReAct tool proposals → authorization and target binding → mock business tool execution → receipt reconciliation → grounded reply → independent semantic verification → delivered reply or safe human escalation.

The reliability layer applies bounded retries, provider pacing and structured telemetry in the notebook. The explorer shows manually constructed teaching traces, not captured model reasoning or real payloads. Architecture and System Health describe the known implementation and report snapshots without polling a provider.

## Local backend boundary

The portal selects browser simulation or sends text and an explicit engine to POST /tickets. FastAPI validates a strict input schema. The separate portfolio envelope carries a server ID, typed classification, action, reply, review flag and public decision steps. The browser validates responses with Zod. The audit stream contains IDs, engine, action, status and routing flags. No ticket or draft text enters the application audit stream.

The pinned notebook supplies only selected classifier definitions. No notebook bootstrap or provider client runs. Original SMALL replays one digest-checked API fixture. The frozen NumPy model uses read-only parameters and training vocabulary. The agreement rule retains the LLM intent and sends uncertainty or disagreement to review. Artifact or cache failure falls back to review. Confidence is uncalibrated. No experimental production default is selected.

GET /evaluations reads an allowlisted summary from docs/phase12_metrics.json, with the final 120-ticket result from docs/phase13f0_completion_seal.json. The Evaluation Lab keeps a separately labeled static snapshot for offline browsing.

Only the four academic intents can be agent eligible. The simulator can request an ID or return the shipped state of one matching tracking fixture. Other paths queue a review. GET /reviews and POST /reviews/{id} operate on up to 200 records in one process. Review decisions never send a message or execute an order change. A full queue returns 503. Restart clears memory. Keep the service local until authentication, durable state, access control, retention, rate limiting, external evaluation and independent safety validation are in place.
