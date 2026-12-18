# Edison literature tasks: run 7 (carbon infiltration)

**Status (2026-12-11, 05:26 UTC): not run.** Edison refused the repository's API key at login
(`403 Forbidden` from `/auth/login`), as it did for run 11 at 04:53 UTC the same day and on
2026-12-09 ([`../../../mlip/literature/edison/README.md`](../../../mlip/literature/edison/README.md)).
No task was created and there are no task ids. Nothing in this folder is Edison output.

## What was asked

Four `JobNames.LITERATURE` tasks; the query texts are verbatim in [`queries.md`](queries.md) and in
`QUERIES` in [`edison_tasks.py`](edison_tasks.py) (run 11's script with new queries; the same
scrubbing of e-mails, signed URLs and account fields before anything is written):

- `cnt-forest-cvi`: published chemical vapor infiltration of carbon into CNT forests and aligned
  sheets (BYU CI-CNT, the Bradford, Hart and Wardle groups), with conditions, rates, uniformity
  through the height, capping, and any in-situ mass gain.
- `pyc-kinetics`: pyrocarbon deposition kinetics from ethylene and its pyrolysis products on carbon
  at 700 to 1000 °C (rate laws, orders, activation energies, surface rate constants, hydrogen
  inhibition, the surface-area-to-volume ratio).
- `cvi-models`: isothermal, isobaric CVI models with Knudsen and transition diffusion (Thiele modulus,
  fiber-overlap and pore-closure models, effective diffusivities along and across aligned fibers,
  percolation thresholds, validations against measured density profiles).
- `insitu-mass`: in-situ mass gain during CVD growth or carbon infiltration (microbalance, TGA, TEOM,
  QCM, resonators), with resolution and buoyancy corrections.

## What happened

- `submit` with `edison-client` 0.19.0 (Python 3.12.16): `403 Forbidden` from `/auth/login` for the
  first task; the script stopped before submitting the others.

The manual searches carried the literature step: OpenAlex, Semantic Scholar, Crossref, arXiv, BYU
ScholarsArchive and other open-access copies ([`../sources.md`](../sources.md)), and publisher full
text through the lab Pi's headed browser ([`../pi/sources-pi.md`](../pi/sources-pi.md)).

## To run it

1. Sterling: create a new Edison API key and update the repository secret `EDISON_PLATFORM_API_KEY`.
2. A follow-up Claude run, in a Python 3.12 venv with `edison-client`:

       python -I simulation/infiltration/literature/edison/edison_tasks.py submit --out simulation/infiltration/literature/edison
       python -I simulation/infiltration/literature/edison/edison_tasks.py wait   --out simulation/infiltration/literature/edison

   `wait` blocks in the foreground (polling every 4 minutes, up to 45 minutes) and then fetches every
   trajectory's artifacts into `<label>-<task id>/`.
3. Read the full text of the papers it cites before relying on them (literature-search skill), and
   compare with `../survey.md`.

**Retries, 2026-12-11 07:10 and 07:30 UTC:** `edison_tasks.py submit` failed again both times at the first task with `403 Forbidden` from `/auth/login` (edison-client 0.19.0, Python 3.12). Still no task ids.
