# Edison literature tasks: run 1 (thermal FEA)

**Status (2026-12-11, 05:47 UTC): not run.** Edison refused the repository's API key at login
(`403 Forbidden` from `/auth/login`), as it did for run 11 at 04:53 UTC and on 2026-12-09. The client
object was created, but the first `create_task` failed at authentication, so no task was created and
there are no task ids. Nothing in this folder is Edison output.

## What was asked

Four `JobNames.LITERATURE` (PaperQA3) tasks; the texts are verbatim in [`queries.md`](queries.md) and in
`QUERIES` in [`edison_tasks.py`](edison_tasks.py) (adapted from run 11's script, with the same scrubbing
of e-mails, signed URLs and account fields before anything is written):

- `window-thermal`: limits on temperature, ramp rate and thermal stress of Kodial, fused silica and
  sapphire viewports near a heater; makers' limits; IR absorption; shields.
- `cold-wall-heat`: heater power in 1 atm H2 and Ar against vacuum for small stages; how gas conduction,
  convection and radiation split; wall and viewport temperatures; validated FEA and CFD of such reactors.
- `seals-ratings`: Viton, copper CF gaskets, elastomer gate valves, PEEK and ceramic feedthroughs, and
  O-ring couplings on quartz tubes near furnaces.
- `gas-properties`: conductivity, viscosity and cp of H2, Ar, C2H4 and H2-Ar mixtures to 1300 K; natural
  convection correlations; emissivities of the cell's materials.

## What carried the literature step instead

Manual searches (OpenAlex, Semantic Scholar, Crossref, arXiv, makers' pages, and the lab Pi's browser for
blocked sites), logged in [`../sources.md`](../sources.md).

## To run it later

1. Sterling: create a new Edison API key and update the repository secret `EDISON_PLATFORM_API_KEY`.
2. A follow-up Claude run, in a Python 3.12 venv with `edison-client`:

       python -I simulation/thermal-fea/literature/edison/edison_tasks.py submit --out simulation/thermal-fea/literature/edison
       python -I simulation/thermal-fea/literature/edison/edison_tasks.py wait   --out simulation/thermal-fea/literature/edison

   `wait` blocks in the foreground (polling every 4 minutes, up to 45 minutes), then fetches every
   trajectory's artifacts into `<label>-<task id>/`. Read the full text of what it cites before relying on it.
