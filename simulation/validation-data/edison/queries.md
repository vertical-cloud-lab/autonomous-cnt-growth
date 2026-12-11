# Edison literature queries: run 10 (validation data)

**Not submitted:** the first `create_task` failed with 403 at `/auth/login` (2026-12-11, 06:43 UTC),
so there is no `task-ids.json` yet. See [`README.md`](README.md).

Six Edison Scientific literature tasks for simulation run 10 (validation data from the literature) of the autonomous
CNT forest growth instrument. Task ids are written to [`task-ids.json`](task-ids.json) at
submission; each task's answer and fetched artifacts go in its `<label>-<task id>/` folder.
Status and file list: [`README.md`](README.md).

| Field | Value |
|---|---|
| Date | 2026-12-11 |
| Job | `JobNames.LITERATURE` = `job-futurehouse-paperqa3` (PaperQA3 literature review) |
| Client | `edison-client` 0.19.0, Python 3.12.16 |
| Endpoint | `https://api.platform.edisonscientific.com` (the client's default PROD stage) |
| Script | [`edison_tasks.py`](edison_tasks.py): `submit`, then `wait` (which also fetches) |

The query texts below are verbatim. The same strings are in `QUERIES` in the script and in
each task's `task.json` (`query`).

## `forest-mechanics-data`

> Which published experiments report full compression or indentation curves (stress-strain or load-depth, with unloading) of as-grown multiwall carbon nanotube forests grown by thermal CVD, with the forest height, mass density and punch size stated? List each paper with the figure, the modulus, the buckling or plateau stress and the recovery, and say which ones are open access.

## `growth-curve-data`

> Which papers report in-situ, time-resolved height of vertically aligned carbon nanotube forests grown from ethylene and hydrogen (with or without water) on Fe/Al2O3, including the termination of growth, with the temperature, partial pressures and catalyst thickness? Include theses. Give figure numbers and whether the data are tabulated.

## `ethylene-pyrolysis-data`

> Which flow-reactor or jet-stirred-reactor experiments give species mole fractions from ethylene (with or without hydrogen) pyrolysis between 700 and 1100 C near atmospheric pressure, with residence times of 0.1 to 10 s, that kinetic mechanisms have been validated against? Include studies made for carbon nanotube growth or pyrolytic carbon CVD.

## `cvi-cnt-data`

> What rates of pyrolytic carbon deposition or chemical vapor infiltration have been measured inside carbon nanotube forests or aligned CNT arrays, from ethylene, acetylene or methane at 700 to 1000 C, and were fill profiles through the thickness measured?

## `cell-materials-ratings`

> What are the maximum continuous and bakeout temperatures, and the maximum heating and cooling rates, that makers give for CF zero-length viewports with Kodial (7056-type) glass, for FKM O-rings in KF flanges, and for OFHC copper CF gaskets?

## `insitu-mass-data`

> Which experiments measured the mass of a growing carbon nanotube forest or carbon deposit in situ during chemical vapor deposition (thermogravimetric analysis, microbalances, quartz crystal or cantilever resonators, or magnetic suspension balances), at 600 to 900 C in hydrocarbon and hydrogen flows? For each, give the instrument, the mass resolution or noise and its averaging time, the sample mass, the temperature and gas, and how buoyancy and drag were corrected. Give DOIs.
