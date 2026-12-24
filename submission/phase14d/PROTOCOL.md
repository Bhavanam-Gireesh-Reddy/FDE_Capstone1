# A1 live evaluation: rules fixed before the run

Written on 23 December 2026, before any request was sent. Authorised by the project owner: one run, the happy-path test and all 32 tickets, about 66 requests, at most 88, reported whatever it scores.

- **Agent:** frozen A1, bundle `0fdfa2a6acdff0e6440b86d36b4c18b154fac21c07990f720b98b48d1b5bc58c`. No file is changed before, during or after.
- **Model:** `openai/gpt-oss-120b` only. The happy path's label comes from a saved answer.
- **Order:** happy path once, then A01 to A32. The tickets run whether or not the happy path passes.
- **Scoring:** the official evaluation function, `wrong_facts` and `breaks_policy`. The mock database is reset before each ticket.
- **Denominator:** always 32. Connection failures (after the course gateway's three tries), step limits and requests refused for size count as failures. No ticket with a result is run again.
- **Requests:** at most 88 attempts, retries included. All other destinations and models are refused.
- **Stops:** any 429, the cap, a local quota limit, or two tickets in a row lost to connection failures. A stopped run is reported as incomplete. Continuing it needs a new approval, unless only the computer or process was interrupted.
- **Independence:** none. The same 32 tickets were used while improving earlier versions. This is a same-set retest.
- **Afterwards:** no change to prompts, checks or code because of the result. A0 (11/32) and B0 (26/32) stay as recorded. The owner chooses the agent.
- **Data:** answers and usage go to a private copy in `ticketsense_cache/`. The original files are only read.
