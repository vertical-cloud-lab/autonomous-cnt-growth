# Edison literature tasks: run 5 (power, heat and utilities)

**Status (2026-12-11, 05:35 UTC): not run.** Edison refused the repository's API key at login
(`403 Forbidden` from `/auth/login`), as it did for run 11 at 04:53 UTC today and on 2026-12-09
([`../../../mlip/literature/edison/README.md`](../../../mlip/literature/edison/README.md)). No task was
created and there are no task ids. Nothing in this folder is Edison output.

## What was asked

Four `JobNames.LITERATURE` (PaperQA3) tasks; the query texts are verbatim in [`queries.md`](queries.md)
and in `QUERIES` in [`edison_tasks.py`](edison_tasks.py) (run 11's script with this run's queries; the
same scrubbing of e-mails, signed URLs and account fields before anything is written):

- `cnt-cvd-energy`: measured or modeled energy use of CVD growth of CNTs and forests, per run and per
  gram, and how it splits between heating, gases, vacuum, ventilation and automation.
- `lab-exhaust-energy`: annual energy and cost of 100 % outside-air laboratory exhaust per cfm in a
  cold, dry climate, with fan power per cfm.
- `heater-gas-loss`: how much more power a 25 mm substrate heater needs in 1 atm H2, Ar or He than in
  vacuum, in cold-wall CVD reactors.
- `tube-furnace-holding-power`: holding power and heat-up energy of small split tube furnaces at 700 to
  1000 C, the heat that goes to the room, and cool-down times.

## What happened

- `submit` with `edison-client` 0.19.0 (Python 3.12.16): `403 Forbidden` from `/auth/login` for the first
  task; the script stopped before creating anything.
- Retried at 06:52 UTC the same day: the same `403 Forbidden` from `/auth/login`; no task created.

So the manual searches (OpenAlex, Semantic Scholar, Crossref, OSTI, arXiv, web search and makers'
datasheets) carried the literature step alone; see [`../sources.md`](../sources.md) and
[`../search-log.csv`](../search-log.csv). The lab-browser route through the Pi was not used in this run:
the pages that blocked the runner are marked BLOCKED in the search log for a later retry, and none of them
holds a number the budget's decisions depend on.

## To run it

1. Sterling: create a new Edison API key and update the repository secret `EDISON_PLATFORM_API_KEY`.
2. A follow-up Claude run, in a Python 3.12 venv with `edison-client`:

       python -I simulation/power-utilities/literature/edison/edison_tasks.py submit --out simulation/power-utilities/literature/edison
       python -I simulation/power-utilities/literature/edison/edison_tasks.py wait   --out simulation/power-utilities/literature/edison

   `wait` blocks in the foreground (polling every 4 minutes, up to 45 minutes) and then fetches every
   trajectory's artifacts into `<label>-<task id>/`.
3. Read the full text of the papers it cites before relying on them (literature-search skill), and
   compare with [`../sources.md`](../sources.md).
