# Edison literature queries: cold-wall substrate temperature uniformity

> **Status (2026-12-12): not run.** Edison refused the repository's key (403 at `/auth/login`; with JWT auth,
> "Permission denied for task job-futurehouse-paperqa3"), so no task was created and `task-ids.json` does not
> exist. Details: [`../search-log.md`](../search-log.md).

Two Edison Scientific literature tasks for the cold-wall substrate temperature uniformity survey
(coupled CHT study of the CNT growth cell). Task ids are written to [`task-ids.json`](task-ids.json) at
submission; each task's answer and fetched artifacts go in its `<label>-<task id>/` folder.
Search log: [`../search-log.md`](../search-log.md).

| Field | Value |
|---|---|
| Date | 2026-12-12 |
| Job | `JobNames.LITERATURE` = `job-futurehouse-paperqa3` (PaperQA3 literature review) |
| Client | `edison-client` 0.19.0, Python 3.12.16 |
| Endpoint | `https://api.platform.edisonscientific.com` (the client's default PROD stage) |
| Script | [`edison_tasks.py`](edison_tasks.py): `submit`, then `wait` (which also fetches) |

The query texts below are verbatim. The same strings are in `QUERIES` in the script and in
each task's `task.json` (`query`).

## `uniformity`

> In cold-wall chemical vapor deposition (CVD) reactors used to grow vertically aligned carbon nanotube (CNT) forests (and, second, graphene), where only the substrate or a small stage is heated (resistive button or stage heaters, Joule-heated silicon or metal-foil substrates, graphite or SiC susceptors, laser or lamp heating) and the walls are water-cooled, what has been MEASURED about (1) temperature uniformity across the substrate (for example the temperature difference across a 10 to 25 mm silicon substrate) and (2) the offset between the heater's own thermocouple and the true substrate surface temperature? For each paper give authors, year, journal, DOI, the heater type and size, substrate size and material, pressure and gas (for example C2H4/H2/Ar near 1 atm), the measurement method (thermocouple on the substrate, optical pyrometer, IR camera, Raman thermometry, melting-point standards), the measured spread over a stated span and the offset in kelvin. Include papers that infer local temperature from CNT forest height maps, and simulation (CFD or conjugate heat transfer) studies of cold-wall CVD substrate heating that report substrate temperature non-uniformity.

## `fixes`

> How do groups that grow carbon nanotube forests or graphene in cold-wall CVD reactors at about atmospheric pressure (hydrogen, helium, argon, ethylene) make the substrate temperature uniform and known? I am looking for quantitative evidence on: a heater larger than the substrate, high-conductivity susceptors or carriers (SiC, graphite, molybdenum) versus quartz carriers, guard heaters or radiation shields, gas preheating (for example Meshot et al. 2009 ACS Nano decoupled reactor, Nessim et al. preheating), calibration of the heater thermocouple against the substrate (pyrometer, thermocouple bonded to the substrate, Raman), the effect of convective cooling by room-temperature gas and of gas thermal conductivity (He, H2) on substrate temperature, and the resulting growth (forest height) non-uniformity. Give numbers (temperature differences in kelvin over a stated span, offsets between setpoint and surface) with DOIs, and name commercial cold-wall systems' published uniformity specifications if any (Aixtron BlackMagic, Moorfield nanoCVD, HeatWave Labs button heaters).
