# Edison literature queries: run 7 (carbon infiltration)

Four Edison Scientific literature tasks for simulation run 7 (carbon infiltration, CVI, of CNT forests) of the autonomous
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

## `cnt-forest-cvi`

> What has been published on chemical vapor infiltration (CVI) or chemical vapor deposition of pyrolytic or amorphous carbon into vertically aligned carbon nanotube (CNT) forests or arrays and aligned CNT sheets, including carbon-infiltrated CNT (CI-CNT) microfabrication from Brigham Young University (Hutchison, Fazio, Hanna, Wood, Sypherd, Roberts), the Bradford group (Stano, Faraji), the Hart and Wardle groups, and others? For each study give: the precursor (ethylene, acetylene, methane, propylene), temperature, pressure, flows and infiltration time; the forest height, density and CNT diameter; the measured deposition rate (coating thickness per time, mass gain per time, or density increase); whether the infiltration was uniform through the height or concentrated near the top (skin, capping, pore closure) and how that was measured (cross-section SEM, TEM, Raman, density); and any in-situ measurement of mass gain. Give DOIs.

## `pyc-kinetics`

> Give the kinetics of pyrolytic carbon deposition from ethylene (and from acetylene, benzene and the other products of ethylene pyrolysis) on carbon surfaces at 700 to 1000 C and 1 to 100 kPa: rate laws, reaction orders, activation energies, rate constants per unit surface area, and sticking or reaction probabilities; hydrogen inhibition; and the role of the surface-area-to-volume ratio in separating homogeneous gas-phase maturation from heterogeneous surface deposition (Huttinger, Becker, Benzinger, Norinaga, Ziegler, Vignoles, Langlais, Lacroix, Tesner). Give numbers with their conditions, and DOIs.

## `cvi-models`

> Which models of isothermal, isobaric chemical vapor infiltration (CVI) describe the densification of fibrous or porous preforms with Knudsen and transition-regime diffusion and first-order surface deposition: the Thiele modulus and effectiveness factor, pore-closure and fiber-overlap models for parallel and random fiber arrays (Currier, Tomadakis and Sotirchos, Ofori and Sotirchos, Melkote and Jensen, Middleman, Gupta and Evans, Vignoles, Starr), and criteria for uniform infiltration? Include effective diffusivities parallel and perpendicular to aligned fibers in the transition regime (Bosanquet), percolation thresholds for pore closure, and validations of these models against measured density profiles. Give equations, parameter values and DOIs.

## `insitu-mass`

> Which studies measured the mass gain of carbon nanotube forests, carbon fibers or porous carbon preforms in situ during chemical vapor deposition growth or carbon infiltration, with a microbalance, thermogravimetric analysis (TGA), a tapered element oscillating microbalance (TEOM), a quartz crystal microbalance or a resonant cantilever, at 600 to 1100 C in hydrocarbon gas? Give the mass resolution, the buoyancy and drag corrections, the sample size, the rate data obtained and what the mass-gain curve revealed (for example pore closure or a change of deposition regime), with DOIs.
