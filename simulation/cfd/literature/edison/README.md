# Edison literature tasks: run 2 (reactor CFD)

**Status (2026-12-11, 05:30 UTC): not run.** Edison refused the repository's API key when the first task was
created (`403 Forbidden` from `/auth/login`), as it did for run 11 at 04:53 UTC and on 2026-12-09. Building the
client object succeeds; the refusal comes at the first authenticated call. No task was created and there are no
task ids. Nothing in this folder is Edison output. Re-checked at 07:00 UTC the same day: the client builds, and the first task creation fails with "Failed to authenticate" (no task created).

## What was asked

Four `JobNames.LITERATURE` (PaperQA3) tasks; the query texts are verbatim in [`queries.md`](queries.md) and in
`QUERIES` in [`edison_tasks.py`](edison_tasks.py) (adapted from run 11's script, with the same scrubbing of
e-mails, signed URLs and account fields before anything is written):

- `cnt-cvd-reactor-cfd`: published CFD and reactor models of CNT CVD reactors, including decoupled gas preheat
  (Meshot et al. 2009), with flows, dimensionless numbers, residence times and validation.
- `horizontal-tube-mixed-convection`: buoyancy-driven secondary and return flow, thermal entrance and residence-time
  distribution in a horizontal hot-wall tube at Re 5 to 50, and benchmark data to validate a CFD model.
- `cold-wall-cell-substrate-uniformity`: what sets substrate temperature uniformity and heat loss on a small heated
  stage in a cold-wall cell at 1 atm, and whether the cold wall quenches preheated gas.
- `viewport-purge`: purge designs, flows and sizing criteria that keep viewports clean in CVD and combustion
  reactors with in-situ optics.

The manual searches (OpenAlex, Semantic Scholar, Crossref, arXiv, MTI's pages and publisher pages through the lab
Pi) carried the literature step; see [`../sources.md`](../sources.md) and [`../sources-cell-purge.md`](../sources-cell-purge.md).

## To run it

1. Sterling: create a new Edison API key and update the repository secret `EDISON_PLATFORM_API_KEY`.
2. A follow-up Claude run, in a Python 3.12 venv with `edison-client` (0.19.0 was used here):

       python -I simulation/cfd/literature/edison/edison_tasks.py submit --out simulation/cfd/literature/edison
       python -I simulation/cfd/literature/edison/edison_tasks.py wait   --out simulation/cfd/literature/edison

   `wait` blocks in the foreground (polling every 4 minutes, up to 45 minutes) and then fetches every
   trajectory's artifacts into `<label>-<task id>/`.
3. Read the full text of the papers it cites before relying on them (literature-search skill).
