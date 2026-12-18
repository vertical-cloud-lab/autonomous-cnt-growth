# Edison literature queries: run 5 (power, heat and utilities)

Four Edison Scientific literature tasks for simulation run 5 (power, heat and utilities budget) of the autonomous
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

## `cnt-cvd-energy`

> What is the measured or modeled energy use of chemical vapor deposition (CVD) growth of carbon nanotubes and vertically aligned carbon nanotube forests at laboratory and pilot scale, per run, per gram and per square centimeter of substrate? Give the breakdown between furnace or substrate heating, gas supply, vacuum pumps, ventilation and HVAC, and automation where reported, and the furnace or heater power at stated temperatures. Include life-cycle assessments such as Plata et al. 2009, Healy et al. 2008, Kushnir and Sanden 2008, Gutowski et al. 2010, Isaacs et al. 2010 and Teah et al. 2020, and autonomous or high-throughput CVD systems such as ARES and Robofurnace. Give numbers and DOIs.

## `lab-exhaust-energy`

> What is the annual energy use and cost of laboratory exhaust with 100 percent outside air, per cfm (or per L/s) of exhaust, including supply and exhaust fan power (W per cfm) and the heating, cooling and humidification of make-up air, in cold, dry climates such as Salt Lake City or Provo, Utah? Include Mills and Sartor 2005 (Energy), the Labs21 and I2SL benchmarks, ASHRAE laboratory design guide values and measured laboratory building data. Give numbers with units, climates and DOIs or report numbers.

## `heater-gas-loss`

> How much more power does a small resistive substrate heater (about 25 mm diameter, at 600 to 1000 C) need in 1 atm of hydrogen, argon or helium than in vacuum, in cold-wall chemical vapor deposition reactors for graphene or carbon nanotubes? Give measured heater powers or heat transfer coefficients with the gas, pressure, flow, temperature and geometry, and models of gas conduction and natural convection from a hot disk in a cold-wall chamber (for example cold-wall CVD reactor studies, Robofurnace by Oliver et al. 2013, Meshot et al. 2009, and heater designs from the Hart and Bedewy groups). Give DOIs.

## `tube-furnace-holding-power`

> What are the steady-state holding powers and heat-up energies of small laboratory split tube furnaces (heated length 150 to 300 mm, tubes 25 to 50 mm, 1100 to 1200 C maximum, about 1 to 2 kW maximum power), as published by manufacturers (Carbolite Gero MTF, Nabertherm R and RT, Thermo Scientific Lindberg/Blue M Mini-Mite, MTI OTF-1200X) or measured in papers, at 700 to 1000 C? How much of the heat goes to the room rather than the tube, and how long do they take to cool from 750 C to room temperature? Give numbers with sources.
