# Edison literature tasks: simulation feasibility plan

**Status (2026-12-09, 07:58 UTC): not run.** Edison refused the repository's API key, so neither task
was created and there are no task ids. Nothing in this folder is Edison output yet.

## What was asked

Two `JobNames.LITERATURE` (PaperQA3) tasks. The query texts are verbatim in [`queries.md`](queries.md).

- `growth`: simulation and modeling of vertically aligned CNT forest growth that has been compared
  with experiments: growth kinetics and termination, reactive MD of nucleation and catalyst
  deactivation, reactor-scale gas-phase chemistry and heat and flow, and the use of any of these as
  priors or surrogates in autonomous synthesis loops (such as ARES). It also asks which gaps in-situ
  height, mass and density measurements could close.
- `mechanics`: models of forest and carbon-infiltrated forest mechanics that have been compared with
  experiments: mesoscale structure models, continuum and FE models of compression, indentation and
  bending, carbon infiltration models, and ML surrogates. It also asks which gaps mechanical testing
  could close when it is done on the same forests whose growth was measured in situ.

## What happened

Between 07:53 and 07:58 UTC, five logins (through the SDK and as a plain HTTP request) all returned
`403 Forbidden` from `/auth/login`. No task was created. These checks rule out other causes:

- The runner can reach the API. An unauthenticated `GET /` returns the app's own JSON 401, not a
  firewall page.
- A made-up key gets the same `403 {"detail":"Forbidden"}`, and an empty key gets a 422 validation
  error. The login route works, and the server treats the repo secret as an unknown key.
- `.github/workflows/claude.yml` passes `EDISON_PLATFORM_API_KEY` through and the secret is set. It
  has no stray whitespace, quotes or prefix, and it is not a JWT.
- `edison-client` 0.19.0 is the newest release on PyPI.

The key has most likely been revoked or has expired, or a newer key replaced it on the Edison platform.

## To run it

1. Sterling: create a new API key on the Edison platform and update the repository secret
   `EDISON_PLATFORM_API_KEY`.
2. A follow-up Claude run, using a Python 3.12 venv with `edison-client` 0.19.0:

   ```bash
   python -I simulation/literature/edison/edison_tasks.py submit --out simulation/literature/edison
   python -I simulation/literature/edison/edison_tasks.py wait   --out simulation/literature/edison
   ```

   `submit` rewrites `queries.md` with the submission date and writes `task-ids.json` after each task.
   Run `wait` as one blocking foreground call with a Bash timeout of 3600000 ms, as CLAUDE.md
   requires. It polls every 240 s for up to 45 min and then fetches each task into
   `<label>-<task id>/`:
   - `answer.md`: the formatted answer with its references
   - `task.json`: the job-specific response
   - `response.json`: the full verbose response. A field over 2 MB goes to its own
     `response.<field>.json`.
   - `agent_state_history.json`: every agent state
   - `files.json` and `files/`: data the trajectory stored, if any
   - `references.json`: the documents PaperQA gathered, flagged if the answer cites them
   - `redactions.json`: the paths scrubbed of emails, signed URLs and account fields

   It also writes `wait-log.json` and `fetch-summary.json`, then scans for leaked keys, signed URLs
   and emails.
3. Rewrite this README with the task ids, the statuses and a short summary of each answer, marked as
   not full-text verified.

## Files

- [`queries.md`](queries.md): the two query texts, the job name, the date, the client version and
  the endpoint.
- [`edison_tasks.py`](edison_tasks.py): the script that submits, waits and fetches. The API key is
  passed in explicitly and never printed.
