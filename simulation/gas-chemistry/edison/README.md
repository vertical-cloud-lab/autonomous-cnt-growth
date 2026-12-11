# Edison literature tasks: run 3 (gas-phase chemistry)

**Status (2026-12-11, 05:24 UTC, retried 07:35 and 08:14 UTC): not run.** Edison refused the repository's API key
at login: a plain `POST /auth/login` returned `403 {"detail":"Forbidden"}`, as it did for run 11 at
04:53 UTC and on 2026-12-09. The 07:35 retry built a client (the constructor does not authenticate) but
`submit` failed with the same 403 at `/auth/login`; at 08:14 `create_task` raised "Failed to authenticate". No task was created and there are no task ids. Nothing in this folder is Edison output.

## What would be asked

Four `JobNames.LITERATURE` tasks; the query texts are verbatim in [`queries.md`](queries.md) and in
`QUERIES` in [`edison_tasks.py`](edison_tasks.py) (run 11's script, with the same scrubbing of e-mails,
signed URLs and account fields before anything is written):

- `ethylene-pyrolysis-mechanisms`: mechanisms validated for C2H4 (and C2H4/H2) pyrolysis near 1 atm and
  900 to 1400 K, the data sets they were tested against, how well they agreed, and where the files are.
- `cnt-thermal-treatment`: what the preheated-feed CNT studies (Meshot, Plata, Nessim and later) found
  about which species form and which control growth.
- `in-situ-gas-analysis`: mass spectrometry, FTIR and GC during CNT CVD: detectable species, limits,
  interferences, and what they revealed.
- `water-oxygen-preheat`: O2 added to the feed and preheated to make water (Nessim 2009, Robofurnace),
  and whether ppm water reacts with C2H4 in the gas phase.

The manual searches (OpenAlex, Semantic Scholar, Crossref, arXiv, open theses, and publisher pages and
Google Scholar through the lab Pi) carried the literature step alone: see [`../literature/`](../literature/).

## To run it

1. Sterling: create a new Edison API key and update the repository secret `EDISON_PLATFORM_API_KEY`.
2. A follow-up Claude run, in a Python 3.12 venv with `edison-client` (0.19.0 tested):

       python -I simulation/gas-chemistry/edison/edison_tasks.py submit --out simulation/gas-chemistry/edison
       python -I simulation/gas-chemistry/edison/edison_tasks.py wait   --out simulation/gas-chemistry/edison

   `wait` blocks in the foreground (polling every 4 minutes, up to 45 minutes) and then fetches every
   trajectory's artifacts into `<label>-<task id>/`.
3. Read the full text of the papers it cites before relying on them, and compare with
   [`../literature/survey.md`](../literature/survey.md) and [`../literature/mechanisms.md`](../literature/mechanisms.md).
