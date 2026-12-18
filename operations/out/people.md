# Person-hours by manual step

Mean of the simulated years (out/results.json) joined to data/manual_steps.csv. H21 to H23 are not simulated; they are counted from their stated frequency. People work 8 am to 5 pm, Monday to Friday, minus BYU holidays; nothing in the simulation is done by a person outside those hours except the remote resets of the last column.

| Step | What | Skill | base: hotel 24, unattended (h a year) | hotel 72, unattended (h a year) | hotel 72, weeknights only (h a year) | hotel 72, unattended, in-cell evaporator (h a year) | attended hours only (h a year) | hotel 72, on-call remote resets (h a year) |
|---|---|---|---|---|---|---|---|---|
| H01 | Morning check: read the night's log and alarms, cylinder gauges, exhaust display; look into the enclosure | operator | 42 | 42 | 42 | 42 | 42 | 42 |
| H02 | Review the runs and approve or edit the queued campaign (operating envelope) | researcher | 124 | 124 | 124 | 124 | 124 | 124 |
| H03 | Restock the hotel: robot parked on its charger, open the lid, swap tested carriers for a loaded set | operator | 78 | 87 | 71 | 87 | 46 | 89 |
| H04 | Carrier prep at the bench: move each tested forest into a labeled archive box, wipe and inspect the carrier, place a fresh coupon, log the carrier code | operator | 182 | 218 | 153 | 218 | 78 | 228 |
| H05 | Make catalyst coupons: Al2O3 then Fe on four 100 mm wafers in BYU's cleanroom evaporator, scribe and break into 20 x 20 mm coupons, clean, box | operator (cleanroom trained) | 247 | 303 | 201 | 117 | 83 | 318 |
| H06 | Change a gas cylinder: close, vent and purge the pigtail, swap, leak-test with inert gas, sniff the joint (MT-40); test the low-pressure switches (MT-31); the automated pressure-decay test follows | trained operator (gas) | 59 | 76 | 51 | 76 | 20 | 81 |
| H07 | Recover from a fault that needs a person (see failure_modes.csv: dropped carrier; docking fault; protective stop; software hang; interlock reset; power outage) | operator or trained operator | 36 | 39 | 34 | 39 | 28 | 36 |
| H08 | Replace a failed part (heater, thermocouple, MFC, pump, camera, indenter device) | technician | 9 | 10 | 8 | 10 | 5 | 11 |
| H09 | Gas detector bump tests: combustible (MT-20) and room O2 (MT-23) | trained operator (gas) | 14 | 14 | 14 | 14 | 14 | 14 |
| H10 | Gas detector calibration (MT-21) | technician | 1 | 1 | 1 | 1 | 1 | 1 |
| H11 | Cell cleaning: swap the quartz preheat tube for the baked spare (MT-13), swap the cell viewport (MT-15), clean the in-situ viewports (MT-16) and optics (MT-17), inspect the substrate heater (MT-19) | operator (MT-19: technician) | 109 | 120 | 92 | 120 | 50 | 124 |
| H12 | Thermocouples: aluminum-point drift check (MT-11) and replacement when one drifts (MT-12) | technician | 11 | 11 | 10 | 11 | 9 | 11 |
| H13 | Vacuum and gas train: KF and ISO rings (MT-02), filters (MT-03), fitting re-makes (MT-04), tip seals (MT-05), pump check (MT-06), hygrometer (MT-08), gauge zero (MT-09), gate valve (MT-10) | technician | 13 | 13 | 13 | 13 | 13 | 13 |
| H14 | MFC recalibration: purge, remove the six, ship to Alicat, reinstall, leak-test (MT-07); assumes loaners or spares so the cell stops only for the work | technician | 7 | 7 | 7 | 7 | 7 | 7 |
| H15 | Robot care: UR12e (MT-41 to MT-43), Hand-E cleaning and inspection (MT-44, MT-45), MiR250 (MT-47 to MT-51) and its charger (MT-52), cameras (MT-18) | operator or technician | 50 | 50 | 50 | 50 | 50 | 50 |
| H16 | Mechanical test: load cell calibration (MT-53), punch tips (MT-54), in-situ probe service (MT-55) | operator (MT-55: technician) | 22 | 22 | 22 | 22 | 22 | 22 |
| H17 | Software update and data backup check | researcher | 12 | 12 | 12 | 12 | 12 | 12 |
| H18 | Supplies: spares, gas and consumables inventory and reorders; receive deliveries; send the torque tools and the calibrator out yearly (MT-56, MT-57) | operator | 17 | 17 | 17 | 17 | 17 | 17 |
| H19 | CNT waste out to EHS pickup and the pickup request | operator | 4 | 4 | 4 | 4 | 4 | 4 |
| H20 | Fire extinguishers: monthly look (MT-37), yearly service (MT-38), hydrostatic test every 5 years (MT-39) | operator | 3 | 3 | 3 | 3 | 3 | 3 |
| H21 | Training: lab safety, hydrogen and ethylene handling, robot collaborative-zone rules, the instrument's procedures | everyone | 32 | 32 | 32 | 32 | 32 | 32 |
| H22 | Outside users: review a submitted recipe file and help with the first campaign | researcher | 48 | 48 | 48 | 48 | 48 | 48 |
| H23 | Safety walk-through with EHS and the instrument's self-check review | technician | 8 | 8 | 8 | 8 | 8 | 8 |
| H24 | Detector sensors: combustible gas sensors at end of life (MT-22), room O2 sensor (MT-24) | technician | 1 | 1 | 1 | 1 | 1 | 1 |
| H25 | Safety chain checks: E-stops and doors by hand (MT-33), controller checkout (MT-27), exhaust, over-temperature and cooling-water interlocks (MT-28 to MT-30), UPS (MT-25, MT-26), valve closing time (MT-34), gas cabinet and face velocity (MT-35, MT-36), enclosures (MT-58) | technician (MT-34: trained operator (gas)) | 18 | 18 | 18 | 18 | 18 | 18 |
| | **Total, hours a year** | | **1,146** | **1,280** | **1,034** | **1,094** | **735** | **1,314** |
| | **Hours a week** | | **21.9** | **24.5** | **19.8** | **20.9** | **14.1** | **25.1** |
| | Forests a year (mean) | | 4,576 | 5,661 | 3,685 | 5,661 | 1,434 | 5,949 |
| | Person-minutes per forest | | 15.0 | 13.6 | 16.8 | 11.6 | 30.7 | 13.2 |

## By skill (hours a year)

| Skill | base: hotel 24, unattended | hotel 72, unattended | hotel 72, weeknights only | hotel 72, unattended, in-cell evaporator | attended hours only | hotel 72, on-call remote resets |
|---|---|---|---|---|---|---|
| operator | 505 | 564 | 449 | 681 | 301 | 580 |
| operator (cleanroom trained) | 247 | 303 | 201 | 0 | 83 | 318 |
| researcher | 191 | 191 | 191 | 191 | 191 | 188 |
| trained operator (gas) | 91 | 108 | 83 | 108 | 52 | 113 |
| technician | 80 | 81 | 78 | 81 | 75 | 82 |
| everyone (training) | 32 | 32 | 32 | 32 | 32 | 32 |
| technician (vendor service) | 1 | 1 | 1 | 1 | 1 | 1 |

Not simulated: H21 32 h a year (4 trained people x 8 h a year); H22 48 h a year (2 outside campaigns a month x 2 h); H23 8 h a year (4 walk-throughs a year x 2 h)
