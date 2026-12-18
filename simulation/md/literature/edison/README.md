# Edison literature tasks: run 8 (reactive MD, ReaxFF)

**Status (2026-12-11, 05:31 UTC): not run.** Edison refused the repository's API key at login
(`403 Forbidden` from `/auth/login`, `edison-client` 0.19.0, Python 3.12.16), as it did for run 11
at 04:53 UTC and on 2026-12-09. No task was created and there are no task ids. Nothing in this
folder is Edison output.

## What was asked

Four `JobNames.LITERATURE` tasks; the texts are verbatim in [`queries.md`](queries.md) and in
`QUERIES` in [`edison_tasks.py`](edison_tasks.py) (run 11's script with run 8's queries):

- `reaxff-fe-c-h`: every ReaxFF parameter set with Fe, C and H, its training set, its errors and
  where its parameter file is published.
- `reaxff-cnt-growth-fe`: reactive MD of hydrocarbon decomposition, carbon dissolution, cap
  nucleation and deactivation on Fe.
- `fe-c-h-reference`: DFT and experimental reference values for testing an Fe/C/H force field.
- `md-to-measurement`: what nanosecond reactive MD can predict that a forest-growth experiment
  can test, and how others closed the time-scale gap.

The manual searches (OpenAlex, Semantic Scholar, Crossref, arXiv, publisher pages through the lab
Pi) carried the literature step alone; see [`../sources.md`](../sources.md).

## To run it

1. Sterling: create a new Edison API key and update the repository secret `EDISON_PLATFORM_API_KEY`.
2. A follow-up Claude run, in a Python 3.12 venv with `edison-client`:

       python -I simulation/md/literature/edison/edison_tasks.py submit --out simulation/md/literature/edison
       python -I simulation/md/literature/edison/edison_tasks.py wait   --out simulation/md/literature/edison

   `wait` blocks in the foreground (polling every 4 minutes, up to 45 minutes) and then fetches
   every trajectory's artifacts into `<label>-<task id>/`.
3. Read the full text of the papers it cites before relying on them, and compare with
   [`../survey.md`](../survey.md).
