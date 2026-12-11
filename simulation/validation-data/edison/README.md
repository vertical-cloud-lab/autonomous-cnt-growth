# Edison literature tasks: Run 10 (validation data)

**Status (2026-12-11, 06:43 UTC): not run; the key is refused.** Two attempts, both 403:

- 05:26 UTC: a plain `POST /auth/login` to `https://api.platform.edisonscientific.com` with the
  repository's `EDISON_PLATFORM_API_KEY` returned `403 {"detail":"Forbidden"}`. Run 11 saw the same at
  04:53 UTC, and so did a run on 2026-12-09. `edison-client` would not import under Python 3.14
  (`No module named 'lmi.config'`).
- 06:43 UTC: `edison-client` 0.19.0 under Python 3.12.16 builds the client without error, because it
  authenticates lazily. The first `create_task` then failed with `403 Forbidden` at `/auth/login`.

No task was created, and nothing in this folder is Edison output. [`edison_tasks.py`](edison_tasks.py),
adapted from Run 11's script, holds the six queries below. It wrote [`queries.md`](queries.md) before
the failure. Once Sterling renews the key, a follow-up run can submit them with
`python -I simulation/validation-data/edison/edison_tasks.py submit --out simulation/validation-data/edison`,
then `wait`, which also fetches and scrubs every artifact.

The literature step therefore rests on manual searches (OpenAlex, Semantic Scholar, Crossref, arXiv,
Europe PMC, OSTI, institutional repositories, general web search, and publisher pages through the
lab Pi's browser). Each topic folder's `sources.md` logs them.

## Queries for a follow-up run (verbatim)

Run as `JobNames.LITERATURE` tasks once Sterling renews the key, with [`edison_tasks.py`](edison_tasks.py)
(the same texts), then read the full text of every paper the answers cite before adding a number here.

1. `forest-mechanics-data`: "Which published experiments report full compression or indentation
   curves (stress-strain or load-depth, with unloading) of as-grown multiwall carbon nanotube
   forests grown by thermal CVD, with the forest height, mass density and punch size stated? List
   each paper with the figure, the modulus, the buckling or plateau stress and the recovery, and say
   which ones are open access."
2. `growth-curve-data`: "Which papers report in-situ, time-resolved height of vertically aligned
   carbon nanotube forests grown from ethylene and hydrogen (with or without water) on Fe/Al2O3,
   including the termination of growth, with the temperature, partial pressures and catalyst
   thickness? Include theses. Give figure numbers and whether the data are tabulated."
3. `ethylene-pyrolysis-data`: "Which flow-reactor or jet-stirred-reactor experiments give species
   mole fractions from ethylene (with or without hydrogen) pyrolysis between 700 and 1100 C near
   atmospheric pressure, with residence times of 0.1 to 10 s, that kinetic mechanisms have been
   validated against? Include studies made for carbon nanotube growth or pyrolytic carbon CVD."
4. `cvi-cnt-data`: "What rates of pyrolytic carbon deposition or chemical vapor infiltration have
   been measured inside carbon nanotube forests or aligned CNT arrays, from ethylene, acetylene or
   methane at 700 to 1000 C, and were fill profiles through the thickness measured?"
5. `cell-materials-ratings`: "What are the maximum continuous and bakeout temperatures, and the
   maximum heating and cooling rates, that makers give for CF zero-length viewports with Kodial
   (7056-type) glass, for FKM O-rings in KF flanges, and for OFHC copper CF gaskets?"
6. `insitu-mass-data` (added 06:43 for REQ-404): "Which experiments measured the mass of a growing
   carbon nanotube forest or carbon deposit in situ during chemical vapor deposition
   (thermogravimetric analysis, microbalances, quartz crystal or cantilever resonators, or magnetic
   suspension balances), at 600 to 900 C in hydrocarbon and hydrogen flows? For each, give the
   instrument, the mass resolution or noise and its averaging time, the sample mass, the temperature
   and gas, and how buoyancy and drag were corrected. Give DOIs."