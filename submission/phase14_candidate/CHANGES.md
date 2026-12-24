# Phase 14A candidate change log

Initial inventory recorded before candidate work. See baseline.json for original file, cell source and output hashes, execution counts and benchmark identities. Parent files remain immutable. Its 86/120 field belongs to the preserved historical Phase 12 snapshot. The later paired checkpoint is complete.

## Phase 14A · isolated changes only

- Added TicketSense_Phase14A.ipynb, README.md, requirements.txt, PHASE14A_REPORT.md, baseline.json and MANIFEST.json. Expanded this file and TRACEABILITY.md from the initial inventory.
- Candidate setup replaces automatic installs, key discovery, machine-specific cache paths and incident recovery with explicit runtime modes, local dataset validation and guarded private live setup.
- Separated measured historical extracts from deterministic tasks and explicit model functions. Preserved the earlier notebooks, output history and grading logic. Copied the frozen A1 source for review only. Added isolated gate and async checks. Required full concurrent Task 10 scheduling in the candidate. Retained the unmodified original summary and added a five-line closing note.
- Local work/ includes build.py, gateway.py, live.py, probes.py, benchmark.py, concurrent.py, history.py and closing.md to render the notebook. identity.json holds 30 DEV request hashes and the system digest only. validate.py, worker.py and guard_probe.py provide isolated offline tests. The test harness requires access to the private historical evidence during preparation. A recipient never needs these tools to run the offline candidate.
- Rebuild only within the original authorized workspace by passing the existing private evidence directory and the pinned train Arrow file as the two positional arguments to work/validate.py using the existing interpreter with -B. This rewrites only the candidate copy and produces new measured counts and timings. Regenerate the manifest afterward. Do not rebuild for distribution until approved.

## Original SHA-256 fingerprints

|Protected input|SHA-256|
|---|---|
|Reference notebook|e92ac4f003945988f71ff5487b3f13b27b9b107413112c834803cc3306ae5ee8|
|Academic workspace notebook|110320390e65ce93529a916c8b9b318769173e1342c0884cb23a399b676c194e|
|Submission notebook|302973889f308cead6e646b39347eba2b7e0d5c8edda9bd16c4bad84d9e130a1|
|Submission ZIP|85555c9f326e9dde707731cd61621bb8d689dfdbea4a49625c65955b566ca9cb|
