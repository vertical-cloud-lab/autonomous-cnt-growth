# Edison literature tasks: run 6 (forest mechanics)

**Status (2026-12-11, 05:36 UTC): not run.** Edison refused the repository's API key at login
(`403 Forbidden` from `/auth/login`, edison-client 0.19.0, Python 3.12.16), as it did on 2026-12-09
and for run 11 earlier today. Retried at 09:10 UTC: the same 403 on the first call (building the
client succeeds; the login happens at the first request). No task was created and there are no task
ids. Nothing in this folder is Edison output.

The four `JobNames.LITERATURE` queries are verbatim in [`queries.md`](queries.md) and in `QUERIES`
in [`edison_tasks.py`](edison_tasks.py) (run 11's script with this run's queries):

- `forest-compression-data`: quantitative compression and flat-punch data for as-grown forests;
- `forest-constitutive-models`: continuum models and their parameters (Hutchens, Needleman and
  Greer; Pathak et al.; anisotropic constants; spring chains; hysteresis);
- `forest-indentation-size-effects`: punch size against forest height and extent, edge shear;
- `infiltrated-forest-on-foil`: carbon-infiltrated forests (BYU CI-CNT) and forests on metal foil.

The manual searches (OpenAlex, Semantic Scholar, Crossref, arXiv, and publisher pages through the
lab Pi) carried the literature step alone; see [`../sources.md`](../sources.md) and
[`../sources-pi.md`](../sources-pi.md).

## To run it

1. Sterling: create a new Edison API key and update the repository secret `EDISON_PLATFORM_API_KEY`.
2. A follow-up Claude run, in a Python 3.12 venv with `edison-client`:

       python -I simulation/forest-mechanics/literature/edison/edison_tasks.py submit --out simulation/forest-mechanics/literature/edison
       python -I simulation/forest-mechanics/literature/edison/edison_tasks.py wait   --out simulation/forest-mechanics/literature/edison

   `wait` blocks in the foreground (polling every 4 minutes, up to 45 minutes) and then fetches every
   trajectory's artifacts into `<label>-<task id>/`.
3. Read the full text of the papers it cites before relying on them, and compare with
   [`../review.md`](../review.md).
