# Edison literature queries: run 1 (thermal FEA)

Four Edison Scientific literature tasks for simulation run 1 (thermal FEA of the reaction cell) of the autonomous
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

## `window-thermal`

> What limits the temperature, heating and cooling rate and thermal stress of ultra-high-vacuum viewports (Kodial or Corning 7056 borosilicate glass sealed to a Kovar sleeve in a 304 stainless CF flange, fused silica, sapphire) when a substrate heater at 500 to 1000 C sits a few centimeters away in a cold-wall CVD or deposition chamber? Give the makers' published limits (Kurt J. Lesker, MDC Precision, Kyocera, VACOM, Pfeiffer, Torr Scientific: maximum operating and bakeout temperature, maximum ramp rate, allowed temperature difference across the window), measured window temperatures near heaters, thermal stress models for a glass disc with a radial temperature gradient or a glass-to-metal seal, measured or modeled failure (cracks, seal leaks), the infrared absorption of these glasses (transmission cut-off near 2.7 to 4.5 micrometers), and design practice (heat shields, shutters, distance, cooling, IR-reflecting coatings). Give numbers and DOIs.

## `cold-wall-heat`

> In cold-wall chemical vapor deposition reactors with a small heated substrate stage (a 25 to 50 mm resistive, radiative or button heater) at 1 atm in hydrogen, argon or hydrogen-argon mixtures, how much heater power is needed at 600 to 1000 C compared with vacuum, how do gas conduction, natural convection and radiation split the heat loss, how hot do the chamber walls, viewports and flanges get with and without water cooling, and which finite-element or CFD models of such reactors were validated against thermocouple or pyrometer measurements? Include carbon nanotube and graphene cold-wall CVD (for example MIT's cold-wall reactor of Giannetto et al. 2023, Moorfield nanoCVD, Aixtron Black Magic, laser or resistively heated stages), heater power data in H2, the substrate temperature non-uniformity, and heating and cooling rates achieved. Give numbers and DOIs.

## `seals-ratings`

> What are the temperature limits and failure modes of vacuum seals and feedthroughs used on CF and KF hardware: Viton or FKM O-rings (continuous and short-term limits, compression set and leak rate at 150 to 250 C, permeation and outgassing against temperature, behavior in hydrogen), OFHC copper CF gaskets (maximum bakeout, leaks after thermal cycling, and leaks caused by a temperature difference between the two mating flanges or a fast transient), elastomer-sealed gate valves, PEEK and ceramic electrical feedthroughs, and O-ring compression couplings on quartz tubes near tube furnaces (the usual 100 to 200 C limit and water-cooled end flanges)? Give measured numbers, maker data where published (Kurt J. Lesker, Agilent, MDC, Chemours, Parker, Accu-Glass) and DOIs.

## `gas-properties`

> Give measured values and recommended correlations, with DOIs, for: (1) thermal conductivity, viscosity and heat capacity of hydrogen, argon, ethylene and hydrogen-argon mixtures (for example 60 percent H2 in Ar) from 300 to 1300 K at 1 atm, and how well mixing rules (Wassiljewa with Mason-Saxena, Kestin's correlations, Chapman-Enskog) reproduce mixture data; (2) natural convection from a small heated horizontal disc, cylinder or sphere inside a cooled enclosure at Rayleigh numbers from 100 to 100000, including enclosure correlations such as Raithby and Hollands for concentric spheres; and (3) total hemispherical emissivity against temperature (300 to 1300 K) of alumina ceramic, 304 stainless steel (as received and oxidized), molybdenum foil, fused quartz, OFHC copper, and vertically aligned carbon nanotube forests.
