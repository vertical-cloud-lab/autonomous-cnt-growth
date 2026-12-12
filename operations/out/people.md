# Person-hours by manual step

Mean of the simulated years (out/results.json) joined to data/manual_steps.csv. H21 to H23 are not simulated; they are counted from their stated frequency. People work 8 am to 5 pm, Monday to Friday, minus BYU holidays; nothing in the simulation is done by a person outside those hours except the remote resets of the last column.

| Step | What | Skill | base: hotel 24, unattended (h a year) | hotel 72, unattended (h a year) | hotel 72, weeknights only (h a year) | hotel 72, unattended, in-cell evaporator (h a year) | attended hours only (h a year) | hotel 72, on-call remote resets (h a year) |
|---|---|---|---|---|---|---|---|---|
| H01 | Morning check: read the night's log and alarms, cylinder gauges, exhaust display; look into the enclosure | operator | 42 | 42 | 42 | 42 | 42 | 42 |
| H02 | Review the runs and approve or edit the queued campaign (operating envelope) | researcher | 124 | 124 | 124 | 124 | 124 | 124 |
| H03 | Restock the hotel: robot parked on its charger, open the lid, swap tested carriers for a loaded set | operator | 80 | 89 | 72 | 89 | 51 | 91 |
| H04 | Carrier prep at the bench: move each tested forest into a labeled archive box, wipe and inspect the carrier, place a fresh coupon, log the carrier code | operator | 163 | 199 | 133 | 199 | 59 | 209 |
| H05 | Make catalyst coupons: Al2O3 then Fe on four 100 mm wafers in BYU's cleanroom evaporator, scribe and break into 20 x 20 mm coupons, clean, box | operator (cleanroom trained) | 256 | 313 | 210 | 121 | 89 | 328 |
| H06 | Change a gas cylinder: close, vent and cross-purge the pigtail, swap, sniff-test the joint; the automated pressure-decay test follows | trained operator (gas) | 38 | 50 | 33 | 50 | 14 | 53 |
| H07 | Recover from a fault that needs a person (see failure_modes.csv: dropped carrier; docking fault; protective stop; software hang; interlock reset; power outage) | operator or trained operator | 36 | 39 | 34 | 39 | 29 | 37 |
| H08 | Replace a failed part (heater, thermocouple, MFC, pump, camera, indenter device) | technician | 9 | 11 | 8 | 11 | 5 | 11 |
| H09 | Gas detector bump test with hydrogen and ethylene test gas | trained operator (gas) | 6 | 6 | 6 | 6 | 6 | 6 |
| H10 | Gas detector calibration | technician | 3 | 3 | 3 | 3 | 3 | 3 |
| H11 | Cell clean-out: heater button, windows and carrier pads; new copper gaskets; pump-down, bake, leak test | technician | 47 | 56 | 38 | 56 | 16 | 59 |
| H12 | Thermocouple replacement | technician | 4 | 5 | 4 | 5 | 1 | 6 |
| H13 | Scroll pump tip-seal change | technician | 0 | 0 | 0 | 0 | 0 | 0 |
| H14 | MFC recalibration: swap each of the six with a calibrated spare, ship out, return | technician | 6 | 6 | 6 | 6 | 6 | 6 |
| H15 | Robot care: UR12e monthly checks and yearly inspection; MiR250 weekly scanner cleaning, monthly wheel check, quarterly brake and E-stop tests, yearly wheel change; Hand-E fingertip check monthly | operator or technician | 24 | 24 | 24 | 24 | 24 | 24 |
| H16 | Load cell calibration with the weight set and flat punch cleaning | operator | 14 | 14 | 14 | 14 | 14 | 14 |
| H17 | Software update and data backup check | researcher | 12 | 12 | 12 | 12 | 12 | 12 |
| H18 | Supplies: spares, gas and consumables inventory and reorders; receive deliveries | operator | 16 | 16 | 16 | 16 | 16 | 16 |
| H19 | CNT waste out to EHS pickup and the pickup request | operator | 4 | 4 | 4 | 4 | 4 | 4 |
| H20 | Fire extinguisher and eyewash monthly look | operator | 2 | 2 | 2 | 2 | 2 | 2 |
| H21 | Training: lab safety, hydrogen and ethylene handling, robot collaborative-zone rules, the instrument's procedures | everyone | 32 | 32 | 32 | 32 | 32 | 32 |
| H22 | Outside users: review a submitted recipe file and help with the first campaign | researcher | 48 | 48 | 48 | 48 | 48 | 48 |
| H23 | Safety walk-through with EHS and the instrument's self-check review | technician | 8 | 8 | 8 | 8 | 8 | 8 |
| H24 | Gas detector sensor replacement (three catalytic sensors) | technician | 0 | 0 | 0 | 0 | 0 | 0 |
| | **Total, hours a year** | | **976** | **1,104** | **873** | **911** | **605** | **1,134** |
| | **Hours a week** | | **18.7** | **21.1** | **16.7** | **17.4** | **11.6** | **21.7** |
| | Forests a year (mean) | | 4,757 | 5,854 | 3,856 | 5,854 | 1,560 | 6,141 |
| | Person-minutes per forest | | 12.3 | 11.3 | 13.6 | 9.3 | 23.3 | 11.1 |

## By skill (hours a year)

| Skill | base: hotel 24, unattended | hotel 72, unattended | hotel 72, weeknights only | hotel 72, unattended, in-cell evaporator | attended hours only | hotel 72, on-call remote resets |
|---|---|---|---|---|---|---|
| operator | 357 | 405 | 317 | 526 | 215 | 418 |
| operator (cleanroom trained) | 256 | 313 | 210 | 0 | 89 | 328 |
| researcher | 191 | 191 | 191 | 191 | 191 | 188 |
| technician | 81 | 92 | 70 | 92 | 43 | 95 |
| trained operator (gas) | 58 | 69 | 53 | 69 | 33 | 73 |
| everyone (training) | 32 | 32 | 32 | 32 | 32 | 32 |
| technician (vendor service) | 1 | 1 | 1 | 1 | 1 | 1 |

Not simulated: H21 32 h a year (4 trained people x 8 h a year); H22 48 h a year (2 outside campaigns a month x 2 h); H23 8 h a year (4 walk-throughs a year x 2 h)
