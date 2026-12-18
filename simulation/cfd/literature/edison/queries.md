# Edison literature queries: run 2 (reactor CFD)

Four Edison Scientific literature tasks for simulation run 2 (reactor CFD) of the autonomous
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

## `cnt-cvd-reactor-cfd`

> What computational fluid dynamics (CFD) and reactor-scale models have been published for chemical vapor deposition reactors that grow carbon nanotubes (CNT forests or vertically aligned CNTs) from ethylene, acetylene or methane: hot-wall horizontal tube furnaces, cold-wall reactors with a heated substrate, and reactors that preheat or thermally pretreat the gas separately from the substrate (for example Meshot et al. 2009 ACS Nano, Nessim et al., Plata et al., Hart group, Kuwana and Saito, Grujicic et al., Robofurnace by Oliver et al. 2013)? For each, give the geometry, flow rates and pressures, Reynolds and Grashof or Richardson numbers, the solver and mesh, whether buoyancy, radiation and gas-phase chemistry were included, the predicted gas residence time and temperature history of the gas before the catalyst, and how the model was validated (thermocouple traverses, exhaust gas analysis, growth rate). Give DOIs.

## `horizontal-tube-mixed-convection`

> For laminar gas flow (Reynolds number 5 to 50) through a horizontal circular tube heated by a furnace with an axially nonuniform wall temperature (hot zone 200 mm, tube inner diameter about 20 mm, gas H2/Ar/C2H4 at 1 atm, wall 750 to 1000 C), what do experiments and simulations show about: (1) buoyancy-driven secondary flow and return flow (mixed convection, Gr/Re^2 from 10 to 5000) in the heating and cooling sections, and its effect on the thermal entrance length and on the gas temperature reached; (2) the residence-time distribution, Taylor-Aris dispersion and deviation from plug flow; (3) published benchmark data (velocity, temperature or tracer measurements) usable to validate a CFD model, for example the horizontal CVD reactor studies of Moffat and Jensen, Visser et al., Ingle and Mountziaris, Mori and Futagami, and Hishida? Give correlations, numbers and DOIs.

## `cold-wall-cell-substrate-uniformity`

> In cold-wall CVD cells where a small substrate (about 20 x 20 mm) sits on a resistively or radiatively heated stage at 650 to 950 C inside a water-cooled stainless chamber (for example a 4.5 inch ConFlat six-way cross) at 1 atm in H2/Ar/hydrocarbon gas, what controls the substrate temperature uniformity and the heat loss: natural convection plumes, a side jet of preheated gas from a tube outlet a few mm away, gas thermal conductivity (H2 versus Ar), and radiation to cold walls? What uniformity and heater power were measured or simulated (for example MIT's cold-wall CNT reactor, Giannetto et al. 2023; Moorfield nanoCVD; graphene cold-wall CVD on foil; laser- or resistively heated CNT growth with in-situ height measurement), does the cold wall quench a preheated gas before it reaches the catalyst, and what are recommended gaps and flow rates? Give numbers and DOIs.

## `viewport-purge`

> How are optical viewports and windows kept free of deposits (soot, pyrolytic or amorphous carbon, condensed hydrocarbons, catalyst) in CVD, combustion and carbon nanotube or graphene growth reactors with in-situ optical diagnostics (camera imaging, laser height or reflectivity, Raman, pyrometry)? Give the purge-gas designs used (inert gas sweep across the window, recessed window in a purged arm, counterflow purge), the purge flow rates and velocities relative to the main flow, the Peclet-number or diffusion-length criteria used to size them, measured window fouling rates or transmission loss over time, and whether purge gas disturbs the main flow or substrate temperature. Include examples from in-situ CNT forest growth monitoring (for example time-resolved reflectivity or laser height measurements by Puretzky, Geohegan, Hart, Meshot, Einarsson) and give DOIs.
