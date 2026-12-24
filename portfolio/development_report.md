# Phase P1 development report

TicketSense now has an isolated Demo Mode frontend in `portfolio/frontend`. The capstone implementation and saved evaluation state remain frozen.

## Environment preflight

- Windows with Node.js **22.19.0**, npm **11.5.2** and Git **2.50.0.windows.1**.
- The C: drive had **97.3 GB free** at preflight.
- The project started as a Python and notebook workspace with no existing frontend package or `portfolio/` directory.
- Loopback servers started successfully on ports **3000** and **3001**. Chrome reached the production app on [127.0.0.1:3001](http://127.0.0.1:3001).
- npm's registry was unreachable in the restricted shell. The approved install succeeded in the isolated frontend, with a lockfile and zero vulnerabilities reported by npm at installation. npm reported that ESLint 9 is deprecated. The installed configuration passed lint on Node 22.
- The installed stack includes Next.js 16.5.3, React 19.3.1, TypeScript 5.9.3, Tailwind 4.3.5, Lucide 0.577.0, Recharts 3.11.3 and Zod 4.6.7. The app uses a colocated, shadcn-style Button primitive.

## Delivered files and interactions

- [Frontend setup and route index](README.md) and [service and backend boundaries](architecture.md).
- `frontend/src/app/` contains eight routes, shared layout, and loading and error states.
- `frontend/src/components/` contains the collapsible shell, page sections, the measured category chart and the themed button primitive.
- `frontend/src/lib/` contains typed evidence, the schema-compatible mock service, simulated review fixtures and simulated traces.
- `frontend/tests/demo.test.ts` contains six executable tests. `frontend/scripts/smoke.mjs` is the local Chrome smoke check.
- [Overview](screenshots/overview.png), [customer portal](screenshots/customer-portal.png) and [human review](screenshots/human-review.png) screenshots came from the running local app.
- The mock portal accepts ticket text, supports all seven example requests, shows conversation history and structured evidence, and can clear or abort the current request. The review queue supports search, status filtering, response revision, approval and rejection. The trace viewer switches among three simulated outcomes.
- Evaluation views distinguish measured SMALL results, the original live audit, the offline replay and the partial fresh retest. LARGE TEST remains pending. Quota is a recorded timestamped snapshot.

## Verification and limits

- The production build generated all eight routes. TypeScript strict checking and the six automated tests passed. The initial lint warning for the PostCSS config was corrected and lint passed on the updated config.
- Chrome verified the overview chart, portal submission and clear, review revision/approval/rejection, alternate agent trace and navigation through the architecture page. The browser script then stopped on an incorrect About heading expectation. The expectation was corrected. Automatic approval review blocked the full rerun because the account hit its usage limit, so the browser assertions for persistent theme and mobile navigation remain unverified. The three successful desktop screenshots are preserved.
- The frontend uses in-memory conversation and review state. It has no live ticket adapter, real queue, credentials, storage, authentication or production transaction processing. There was no deployment.

## Frozen capstone verification

The [before](frozen-before.json) and [after](frozen-after.json) SHA-256 manifests match for all **14 files**. They cover both notebooks, `main.py`, the Python requirements and test scripts, the SMALL benchmark checkpoint, the Phase 9E A07 checkpoint and run manifest, and the private cache, quota ledger and DEV progress. **Zero Groq inference requests** were sent.

## Startup

```powershell
cd portfolio/frontend
npm.cmd ci
npm.cmd run dev -- --port 3001
```

Use `npm.cmd run build` followed by `npm.cmd run start -- --port 3001` for the local production build. Choose a free port if the existing demo process is still running.

## Approved session checkpoint

Portfolio Phase P1 is approved as implemented. Preserve the frontend, documentation, desktop screenshots, automated tests and production build evidence. Theme persistence and mobile navigation are pending browser validation. The completed desktop checks are recorded above.

Keep simulated workflows separate from measured benchmarks, the archived offline replay and the partial fresh agent evaluation. The portfolio remains in Demo Mode. Portfolio P2 and backend integration have not started.

The next session begins with a LARGE quota preflight and resumes the frozen Phase 9E audit at A07 in the existing namespace. Keep the six completed tickets and prior evidence. After the audit completes, run the LARGE TEST benchmark subject to quota. Combine it with the saved SMALL result, apply the official model-selection rule, and write W2 from the measured results. Run the mandatory live API validation after the required selections are available and its live scope is confirmed.

This checkpoint added no inference and made no changes to the frozen capstone.
