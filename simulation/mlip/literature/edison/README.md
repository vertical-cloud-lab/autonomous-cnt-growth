# Edison literature tasks: run 11 (MLIPs)

**Status (2026-12-11, 10:41 UTC): not run.** Edison refused the repository's API key at login, as it
did on 2026-12-09 ([`../../../literature/edison/README.md`](../../../literature/edison/README.md)),
at 04:53 UTC in run 11's first session, and again at 10:41 UTC in the resume session (one more try,
as Sterling asked). No task was created and there are no task ids. Nothing in this folder is Edison
output.

## What was asked

Four `JobNames.LITERATURE` (PaperQA3) tasks; the query texts are verbatim in [`queries.md`](queries.md)
and in `QUERIES` in [`edison_tasks.py`](edison_tasks.py) (adapted from the 2026-12-09 script, with the
same scrubbing of e-mails, signed URLs and account fields before anything is written):

- `mlip-cnt-growth`: MLIPs and ML-accelerated MD of CNT and graphene nucleation, growth and
  deactivation on Fe, Co and Ni, with training data, validation, scale, cost and availability.
- `fe-c-h-dft`: DFT reference values for Fe-C-H (C adsorption and solution, C2H4 and C2H2 barriers,
  C diffusion, Fe-C cluster melting, graphene and cap energies) and public data sets.
- `foundation-potentials`: accuracy of universal potentials for adsorption and barriers, interstitial
  diffusion, melting and carbon, the benchmarks that measure it, and fine-tuning that fixed it.
- `deactivation`: why Fe catalysts stop growing CNTs, and which simulations predicted signatures in
  the height curve, mass gain or Raman D/G.

## What happened

- `submit` with `edison-client` 0.19.0 (Python 3.12.16): `403 Forbidden` from `/auth/login` for the first
  task; the script stopped.
- A plain `POST /auth/login` with the key gave the same `403 {"detail":"Forbidden"}`. The secret has no
  whitespace; it is not shaped like a JWT, and passing it as `jwt=` also failed to authenticate.

- Resume session, 10:40 to 10:41 UTC, `edison-client` 0.19.0 in a fresh Python 3.12.16 venv:
  `EdisonClient(api_key=...)` returned without error, because the client does not log in until the
  first request. `edison_tasks.py submit` then failed on the first task with `403 Forbidden` from
  `https://api.platform.edisonscientific.com/auth/login`. The key is present in the environment
  (213 characters; its value was never printed). One attempt, as asked; no retries.

So the manual searches (OpenAlex, Semantic Scholar, Crossref, arXiv, publisher pages through the lab Pi)
carried the literature step alone; see [`../sources-survey.md`](../sources-survey.md) and
[`../sources-reference-values.md`](../sources-reference-values.md).

## To run it

1. Sterling: create a new Edison API key and update the repository secret `EDISON_PLATFORM_API_KEY`.
2. A follow-up Claude run, in a Python 3.12 venv with `edison-client`:

       python -I simulation/mlip/literature/edison/edison_tasks.py submit --out simulation/mlip/literature/edison
       python -I simulation/mlip/literature/edison/edison_tasks.py wait   --out simulation/mlip/literature/edison

   `wait` blocks in the foreground (polling every 4 minutes, up to 45 minutes) and then fetches every
   trajectory's artifacts into `<label>-<task id>/`.
3. Read the full text of the papers it cites before relying on them (literature-search skill), and
   compare with `../survey.md`.
