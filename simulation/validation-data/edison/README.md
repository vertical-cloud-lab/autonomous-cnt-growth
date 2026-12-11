# Edison literature tasks: Run 10 (validation data)

**Status (2026-12-11, 05:26 UTC): not run.** A plain `POST /auth/login` to
`https://api.platform.edisonscientific.com` with the repository's `EDISON_PLATFORM_API_KEY` returned
`403 {"detail":"Forbidden"}`, as it did for Run 11 at 04:53 UTC and on 2026-12-09. No task was created;
nothing in this folder is Edison output. The `edison-client` package also failed to import in a fresh
Python 3.14 venv (`No module named 'lmi.config'`); Run 11's script ran it under Python 3.12.

The literature step therefore rests on manual searches (OpenAlex, Semantic Scholar, Crossref, arXiv,
Europe PMC, OSTI, institutional repositories, general web search, and publisher pages through the
lab Pi's browser). Each topic folder's `sources.md` logs them.

## Queries for a follow-up run (verbatim)

Run as `JobNames.LITERATURE` tasks once Sterling renews the key, with Run 11's script
([`../../mlip/literature/edison/edison_tasks.py`](../../mlip/literature/edison/edison_tasks.py)) and these
texts, then read the full text of every paper the answers cite before adding a number here.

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
