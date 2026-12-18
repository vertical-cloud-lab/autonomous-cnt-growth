# Yearly operating cost by category

Means over the simulated years; low and high use each line's low and high price. Utilities may be carried by BYU rather than the project.

## base: hotel 24, unattended: 4,576 tested forests a year

| Category | Per year | Per tested forest |
|---|---|---|
| consumables bought | $18,552 to $35,569 | $4.05 to $7.77 |
| consumables made in-house | $9,617 to $26,619 | $2.10 to $5.82 |
| labor | $23,556 to $32,713 | $5.15 to $7.15 |
| maintenance parts and service | $9,967 to $20,688 | $2.18 to $4.52 |
| utilities | $2,071 to $3,893 | $0.45 to $0.85 |
| **total** | **$63,764 to $119,483** | **$13.93 to $26.11** |

| Line | Category | Quantity a year | Cost a year | Source |
|---|---|---|---|---|
| Silicon wafers, 100 mm, prime, 500 um, with 100 nm thermal oxide (12 coupons of 20 x 20 mm each) | consumables bought | 394.9 (wafers) | $10,513 to $18,752 | University Wafer: ID 1066 at $26.62 (order site) and $47.48 (web store), 2026; BOM G31 range $20 to $60 |
| Lab supplies: gloves, wipes, IPA, labeled archive boxes for tested forests | consumables bought | 4,576.5 (forests) | $2,288 to $6,865 | assumption |
| Hydrogen, UHP, small cylinder (60 ft3, safety option B) | consumables bought | 25.8 (cyl_hydrogen) | $1,548 to $2,580 | no price for a small cylinder found; UT Arlington stockroom 2025 (Airgas resale): UHP size 200 $60.20, size 300 $65.46. Upper end assumed |
| Argon, UHP, size 300 (336 ft3) | consumables bought | 32.0 (cyl_argon) | $1,733 to $2,554 | UT Arlington 2025 (Airgas): $79.86; Caltech-Airgas 2016: UHP size 200 $54.18. Contents: airgas.com AR UHP300 |
| Cylinder rental, 7 cylinders on site all year (H2, C2H4, 2 Ar in use, 1 % O2 in Ar, a spare H2 and Ar) | consumables bought | 2,555.0 (year) | $562 to $1,278 | $0.22 a cylinder-day (Caltech-Airgas 2016) to $0.50 (Penn State General Stores after a year) |
| Ethylene, small cylinder (a quarter of a size 300, 108 ft3) | consumables bought | 2.0 (cyl_ethylene) | $596 to $1,270 | UT Arlington 2025: $465.03 (EYUHP300); Caltech-Airgas 2016: CP grade size 300 $298.41, research grade size 80 $636.00 |
| BYU Chemistry Stores order fee per cylinder | consumables bought | 59.8 (cylinders) | $717 to $1,195 | chem.byu.edu/fs-dashboard/chem-stores: 'a fee of $20/order or 20% gas cost (whichever sum is least)' |
| Detector calibration gas kit (50 % LEL H2 in air, 34 L, regulator) | consumables bought | 1.0 (year) | $365 to $365 | RKI 81-F004RK-LV at Transcat, $365 |
| Quartz carriers worn out (chipped notches), 5 % of the set a year | consumables bought | 2.5 (hotel_carriers) | $100 to $300 | assumption; price BOM R8. Breakage at transfers is in the simulated parts (F16) |
| CNT waste bags and sealed containers | consumables bought | 1.0 (year) | $100 to $300 | assumption; BYU's ULM procedure names no charge for routine pickups (risk.byu.edu) |
| Indenter punches: tungsten carbide rod cut and lapped, two a year | consumables bought | 2.0 (year) | $30 to $110 | BOM M13 and M13b ($15 to $55) |
| Catalyst films: BYU cleanroom evaporator time | consumables made in-house | 296.2 (evap_hours) | $8,886 to $23,696 | assumption: internal cleanroom rates not found; placeholder until the substrate run (design/substrate/) lands |
| Evaporation sources: Fe and Al2O3 pellets, crucible wear | consumables made in-house | 98.7 (batches) | $494 to $1,975 | assumption |
| Scribing: diamond scribe tips, tape, solvents | consumables made in-house | 4,739.3 (coupons) | $237 to $948 | assumption |
| operator: 505 h | labor | 504.7 (person-hours) | $6,864 to $9,648 | BYU Physics undergraduate RA wage tiers, Fall 2026: $13.60 to $17.75 an hour (physics.byu.edu/undergraduate/ras). BYU payroll benefit rates 2026: hourly students 0.0 %, students subject to FICA 7.7 % (finserve.byu.edu) |
| trained operator (gas): 91 h | labor | 90.8 (person-hours) | $3,915 to $6,159 | same as technician (assumption: EHS will want staff, not students, on the hydrogen and ethylene lines) |
| technician: 72 h | labor | 71.6 (person-hours) | $3,087 to $4,856 | low: BLS median for chemical technicians, May 2025, $29.03 an hour (bls.gov/ooh); high: a BYU lab manager posting, $73,000 to $95,000 a year (builtin.com copy, closed Jun 2026) over 2,080 h. BYU regular staff benefit rate 48.5 % (finserve.byu.edu, 2026) |
| operator (cleanroom trained): 247 h | labor | 246.8 (person-hours) | $3,357 to $4,719 | same as operator |
| researcher: 143 h | labor | 142.6 (person-hours) | $4,022 to $4,400 | BYU Physics PhD RA stipend 2026-27: $29,328 (year 1) to $32,084 (year 4) for 20 h a week for 52 weeks (physics.byu.edu/graduate/handbook); students carry no benefit rate |
| H22 (2 outside campaigns a month x 2 h), researcher rate: 48 h | labor | 48.0 (person-hours) | $1,354 to $1,481 | BYU Physics PhD RA stipend 2026-27: $29,328 (year 1) to $32,084 (year 4) for 20 h a week for 52 weeks (physics.byu.edu/graduate/handbook); students carry no benefit rate |
| H21 (4 trained people x 8 h a year), operator rate: 32 h | labor | 32.0 (person-hours) | $435 to $612 | BYU Physics undergraduate RA wage tiers, Fall 2026: $13.60 to $17.75 an hour (physics.byu.edu/undergraduate/ras). BYU payroll benefit rates 2026: hourly students 0.0 %, students subject to FICA 7.7 % (finserve.byu.edu) |
| H23 (4 walk-throughs a year x 2 h), technician rate: 8 h | labor | 8.0 (person-hours) | $345 to $543 | low: BLS median for chemical technicians, May 2025, $29.03 an hour (bls.gov/ooh); high: a BYU lab manager posting, $73,000 to $95,000 a year (builtin.com copy, closed Jun 2026) over 2,080 h. BYU regular staff benefit rate 48.5 % (finserve.byu.edu, 2026) |
| technician (vendor service): 1 h | labor | 1.2 (person-hours) | $178 to $296 | assumption: UR and MiR service is quote-only (UR offers two on-site preventive visits a year in its plans; no price published) |
| parts used in repairs (simulated failures) | maintenance parts and service | 1.0 (simulation) | $5,071 to $11,031 | data/failure_modes.csv parts ranges; failure counts simulated |
| planned maintenance: parts per task and outside services (simulated counts) | maintenance parts and service | 1.0 (simulation) | $4,103 to $8,389 | tools/maintenance.csv service_usd (ping E) and data/maintenance_ops.csv parts; task counts simulated |
| maintenance supplies, yearly (ping E's list: MC2, MC17, MC18, MC19, MC20, MC21, MC22, MC23, MC24, MC25, MC26, MC28, MC30) | maintenance parts and service | 1.0 (year) | $793 to $1,268 | tools/bom-consumables.csv (ping E), quantities as listed there |
| Make-up air: conditioning and moving 750 cfm | utilities | 1.0 (year) | $1,650 to $3,000 | simulation/power-utilities README (run 5, claude/simulation-wave) |
| Electricity | utilities | 8,427.1 (kwh) | $421 to $893 | Provo City Power FY27 general service energy charge $0.05/kWh (plus demand charges); Utah commercial average 10.57 cents (EIA Table 5.6.A, Sep 2026) |

## hotel 72, unattended: 5,661 tested forests a year

| Category | Per year | Per tested forest |
|---|---|---|
| consumables bought | $22,969 to $44,182 | $4.06 to $7.81 |
| consumables made in-house | $11,802 to $32,669 | $2.09 to $5.77 |
| labor | $25,932 to $36,189 | $4.58 to $6.39 |
| maintenance parts and service | $10,747 to $22,265 | $1.90 to $3.93 |
| utilities | $2,109 to $3,973 | $0.37 to $0.70 |
| **total** | **$73,559 to $139,277** | **$13.00 to $24.60** |

| Line | Category | Quantity a year | Cost a year | Source |
|---|---|---|---|---|
| Silicon wafers, 100 mm, prime, 500 um, with 100 nm thermal oxide (12 coupons of 20 x 20 mm each) | consumables bought | 484.7 (wafers) | $12,903 to $23,014 | University Wafer: ID 1066 at $26.62 (order site) and $47.48 (web store), 2026; BOM G31 range $20 to $60 |
| Lab supplies: gloves, wipes, IPA, labeled archive boxes for tested forests | consumables bought | 5,660.6 (forests) | $2,830 to $8,491 | assumption |
| Hydrogen, UHP, small cylinder (60 ft3, safety option B) | consumables bought | 34.5 (cyl_hydrogen) | $2,072 to $3,452 | no price for a small cylinder found; UT Arlington stockroom 2025 (Airgas resale): UHP size 200 $60.20, size 300 $65.46. Upper end assumed |
| Argon, UHP, size 300 (336 ft3) | consumables bought | 39.6 (cyl_argon) | $2,144 to $3,161 | UT Arlington 2025 (Airgas): $79.86; Caltech-Airgas 2016: UHP size 200 $54.18. Contents: airgas.com AR UHP300 |
| Ethylene, small cylinder (a quarter of a size 300, 108 ft3) | consumables bought | 2.5 (cyl_ethylene) | $752 to $1,603 | UT Arlington 2025: $465.03 (EYUHP300); Caltech-Airgas 2016: CP grade size 300 $298.41, research grade size 80 $636.00 |
| BYU Chemistry Stores order fee per cylinder | consumables bought | 76.6 (cylinders) | $919 to $1,532 | chem.byu.edu/fs-dashboard/chem-stores: 'a fee of $20/order or 20% gas cost (whichever sum is least)' |
| Cylinder rental, 7 cylinders on site all year (H2, C2H4, 2 Ar in use, 1 % O2 in Ar, a spare H2 and Ar) | consumables bought | 2,555.0 (year) | $562 to $1,278 | $0.22 a cylinder-day (Caltech-Airgas 2016) to $0.50 (Penn State General Stores after a year) |
| Quartz carriers worn out (chipped notches), 5 % of the set a year | consumables bought | 7.3 (hotel_carriers) | $292 to $876 | assumption; price BOM R8. Breakage at transfers is in the simulated parts (F16) |
| Detector calibration gas kit (50 % LEL H2 in air, 34 L, regulator) | consumables bought | 1.0 (year) | $365 to $365 | RKI 81-F004RK-LV at Transcat, $365 |
| CNT waste bags and sealed containers | consumables bought | 1.0 (year) | $100 to $300 | assumption; BYU's ULM procedure names no charge for routine pickups (risk.byu.edu) |
| Indenter punches: tungsten carbide rod cut and lapped, two a year | consumables bought | 2.0 (year) | $30 to $110 | BOM M13 and M13b ($15 to $55) |
| Catalyst films: BYU cleanroom evaporator time | consumables made in-house | 363.5 (evap_hours) | $10,906 to $29,082 | assumption: internal cleanroom rates not found; placeholder until the substrate run (design/substrate/) lands |
| Evaporation sources: Fe and Al2O3 pellets, crucible wear | consumables made in-house | 121.2 (batches) | $606 to $2,424 | assumption |
| Scribing: diamond scribe tips, tape, solvents | consumables made in-house | 5,816.4 (coupons) | $291 to $1,163 | assumption |
| operator: 564 h | labor | 563.8 (person-hours) | $7,667 to $10,777 | BYU Physics undergraduate RA wage tiers, Fall 2026: $13.60 to $17.75 an hour (physics.byu.edu/undergraduate/ras). BYU payroll benefit rates 2026: hourly students 0.0 %, students subject to FICA 7.7 % (finserve.byu.edu) |
| trained operator (gas): 108 h | labor | 108.1 (person-hours) | $4,659 to $7,329 | same as technician (assumption: EHS will want staff, not students, on the hydrogen and ethylene lines) |
| operator (cleanroom trained): 303 h | labor | 302.9 (person-hours) | $4,120 to $5,791 | same as operator |
| technician: 73 h | labor | 73.1 (person-hours) | $3,152 to $4,959 | low: BLS median for chemical technicians, May 2025, $29.03 an hour (bls.gov/ooh); high: a BYU lab manager posting, $73,000 to $95,000 a year (builtin.com copy, closed Jun 2026) over 2,080 h. BYU regular staff benefit rate 48.5 % (finserve.byu.edu, 2026) |
| researcher: 143 h | labor | 142.7 (person-hours) | $4,023 to $4,401 | BYU Physics PhD RA stipend 2026-27: $29,328 (year 1) to $32,084 (year 4) for 20 h a week for 52 weeks (physics.byu.edu/graduate/handbook); students carry no benefit rate |
| H22 (2 outside campaigns a month x 2 h), researcher rate: 48 h | labor | 48.0 (person-hours) | $1,354 to $1,481 | BYU Physics PhD RA stipend 2026-27: $29,328 (year 1) to $32,084 (year 4) for 20 h a week for 52 weeks (physics.byu.edu/graduate/handbook); students carry no benefit rate |
| H21 (4 trained people x 8 h a year), operator rate: 32 h | labor | 32.0 (person-hours) | $435 to $612 | BYU Physics undergraduate RA wage tiers, Fall 2026: $13.60 to $17.75 an hour (physics.byu.edu/undergraduate/ras). BYU payroll benefit rates 2026: hourly students 0.0 %, students subject to FICA 7.7 % (finserve.byu.edu) |
| H23 (4 walk-throughs a year x 2 h), technician rate: 8 h | labor | 8.0 (person-hours) | $345 to $543 | low: BLS median for chemical technicians, May 2025, $29.03 an hour (bls.gov/ooh); high: a BYU lab manager posting, $73,000 to $95,000 a year (builtin.com copy, closed Jun 2026) over 2,080 h. BYU regular staff benefit rate 48.5 % (finserve.byu.edu, 2026) |
| technician (vendor service): 1 h | labor | 1.2 (person-hours) | $178 to $296 | assumption: UR and MiR service is quote-only (UR offers two on-site preventive visits a year in its plans; no price published) |
| parts used in repairs (simulated failures) | maintenance parts and service | 1.0 (simulation) | $5,752 to $12,249 | data/failure_modes.csv parts ranges; failure counts simulated |
| planned maintenance: parts per task and outside services (simulated counts) | maintenance parts and service | 1.0 (simulation) | $4,203 to $8,748 | tools/maintenance.csv service_usd (ping E) and data/maintenance_ops.csv parts; task counts simulated |
| maintenance supplies, yearly (ping E's list: MC2, MC17, MC18, MC19, MC20, MC21, MC22, MC23, MC24, MC25, MC26, MC28, MC30) | maintenance parts and service | 1.0 (year) | $793 to $1,268 | tools/bom-consumables.csv (ping E), quantities as listed there |
| Make-up air: conditioning and moving 750 cfm | utilities | 1.0 (year) | $1,650 to $3,000 | simulation/power-utilities README (run 5, claude/simulation-wave) |
| Electricity | utilities | 9,175.3 (kwh) | $459 to $973 | Provo City Power FY27 general service energy charge $0.05/kWh (plus demand charges); Utah commercial average 10.57 cents (EIA Table 5.6.A, Sep 2026) |

## hotel 72, weeknights only: 3,685 tested forests a year

| Category | Per year | Per tested forest |
|---|---|---|
| consumables bought | $15,605 to $30,085 | $4.24 to $8.17 |
| consumables made in-house | $7,815 to $21,631 | $2.12 to $5.87 |
| labor | $21,766 to $30,131 | $5.91 to $8.18 |
| maintenance parts and service | $9,406 to $19,478 | $2.55 to $5.29 |
| utilities | $2,041 to $3,828 | $0.55 to $1.04 |
| **total** | **$56,633 to $105,153** | **$15.37 to $28.54** |

| Line | Category | Quantity a year | Cost a year | Source |
|---|---|---|---|---|
| Silicon wafers, 100 mm, prime, 500 um, with 100 nm thermal oxide (12 coupons of 20 x 20 mm each) | consumables bought | 320.9 (wafers) | $8,543 to $15,238 | University Wafer: ID 1066 at $26.62 (order site) and $47.48 (web store), 2026; BOM G31 range $20 to $60 |
| Lab supplies: gloves, wipes, IPA, labeled archive boxes for tested forests | consumables bought | 3,684.5 (forests) | $1,842 to $5,527 | assumption |
| Hydrogen, UHP, small cylinder (60 ft3, safety option B) | consumables bought | 23.6 (cyl_hydrogen) | $1,417 to $2,362 | no price for a small cylinder found; UT Arlington stockroom 2025 (Airgas resale): UHP size 200 $60.20, size 300 $65.46. Upper end assumed |
| Argon, UHP, size 300 (336 ft3) | consumables bought | 25.7 (cyl_argon) | $1,395 to $2,056 | UT Arlington 2025 (Airgas): $79.86; Caltech-Airgas 2016: UHP size 200 $54.18. Contents: airgas.com AR UHP300 |
| Cylinder rental, 7 cylinders on site all year (H2, C2H4, 2 Ar in use, 1 % O2 in Ar, a spare H2 and Ar) | consumables bought | 2,555.0 (year) | $562 to $1,278 | $0.22 a cylinder-day (Caltech-Airgas 2016) to $0.50 (Penn State General Stores after a year) |
| BYU Chemistry Stores order fee per cylinder | consumables bought | 50.9 (cylinders) | $610 to $1,017 | chem.byu.edu/fs-dashboard/chem-stores: 'a fee of $20/order or 20% gas cost (whichever sum is least)' |
| Ethylene, small cylinder (a quarter of a size 300, 108 ft3) | consumables bought | 1.5 (cyl_ethylene) | $449 to $957 | UT Arlington 2025: $465.03 (EYUHP300); Caltech-Airgas 2016: CP grade size 300 $298.41, research grade size 80 $636.00 |
| Quartz carriers worn out (chipped notches), 5 % of the set a year | consumables bought | 7.3 (hotel_carriers) | $292 to $876 | assumption; price BOM R8. Breakage at transfers is in the simulated parts (F16) |
| Detector calibration gas kit (50 % LEL H2 in air, 34 L, regulator) | consumables bought | 1.0 (year) | $365 to $365 | RKI 81-F004RK-LV at Transcat, $365 |
| CNT waste bags and sealed containers | consumables bought | 1.0 (year) | $100 to $300 | assumption; BYU's ULM procedure names no charge for routine pickups (risk.byu.edu) |
| Indenter punches: tungsten carbide rod cut and lapped, two a year | consumables bought | 2.0 (year) | $30 to $110 | BOM M13 and M13b ($15 to $55) |
| Catalyst films: BYU cleanroom evaporator time | consumables made in-house | 240.7 (evap_hours) | $7,221 to $19,256 | assumption: internal cleanroom rates not found; placeholder until the substrate run (design/substrate/) lands |
| Evaporation sources: Fe and Al2O3 pellets, crucible wear | consumables made in-house | 80.2 (batches) | $401 to $1,605 | assumption |
| Scribing: diamond scribe tips, tape, solvents | consumables made in-house | 3,851.3 (coupons) | $193 to $770 | assumption |
| operator: 449 h | labor | 448.9 (person-hours) | $6,106 to $8,582 | BYU Physics undergraduate RA wage tiers, Fall 2026: $13.60 to $17.75 an hour (physics.byu.edu/undergraduate/ras). BYU payroll benefit rates 2026: hourly students 0.0 %, students subject to FICA 7.7 % (finserve.byu.edu) |
| trained operator (gas): 83 h | labor | 82.9 (person-hours) | $3,572 to $5,619 | same as technician (assumption: EHS will want staff, not students, on the hydrogen and ethylene lines) |
| technician: 70 h | labor | 70.3 (person-hours) | $3,030 to $4,767 | low: BLS median for chemical technicians, May 2025, $29.03 an hour (bls.gov/ooh); high: a BYU lab manager posting, $73,000 to $95,000 a year (builtin.com copy, closed Jun 2026) over 2,080 h. BYU regular staff benefit rate 48.5 % (finserve.byu.edu, 2026) |
| researcher: 143 h | labor | 142.5 (person-hours) | $4,020 to $4,397 | BYU Physics PhD RA stipend 2026-27: $29,328 (year 1) to $32,084 (year 4) for 20 h a week for 52 weeks (physics.byu.edu/graduate/handbook); students carry no benefit rate |
| operator (cleanroom trained): 201 h | labor | 200.6 (person-hours) | $2,728 to $3,835 | same as operator |
| H22 (2 outside campaigns a month x 2 h), researcher rate: 48 h | labor | 48.0 (person-hours) | $1,354 to $1,481 | BYU Physics PhD RA stipend 2026-27: $29,328 (year 1) to $32,084 (year 4) for 20 h a week for 52 weeks (physics.byu.edu/graduate/handbook); students carry no benefit rate |
| H21 (4 trained people x 8 h a year), operator rate: 32 h | labor | 32.0 (person-hours) | $435 to $612 | BYU Physics undergraduate RA wage tiers, Fall 2026: $13.60 to $17.75 an hour (physics.byu.edu/undergraduate/ras). BYU payroll benefit rates 2026: hourly students 0.0 %, students subject to FICA 7.7 % (finserve.byu.edu) |
| H23 (4 walk-throughs a year x 2 h), technician rate: 8 h | labor | 8.0 (person-hours) | $345 to $543 | low: BLS median for chemical technicians, May 2025, $29.03 an hour (bls.gov/ooh); high: a BYU lab manager posting, $73,000 to $95,000 a year (builtin.com copy, closed Jun 2026) over 2,080 h. BYU regular staff benefit rate 48.5 % (finserve.byu.edu, 2026) |
| technician (vendor service): 1 h | labor | 1.2 (person-hours) | $178 to $296 | assumption: UR and MiR service is quote-only (UR offers two on-site preventive visits a year in its plans; no price published) |
| parts used in repairs (simulated failures) | maintenance parts and service | 1.0 (simulation) | $4,541 to $10,036 | data/failure_modes.csv parts ranges; failure counts simulated |
| planned maintenance: parts per task and outside services (simulated counts) | maintenance parts and service | 1.0 (simulation) | $4,072 to $8,173 | tools/maintenance.csv service_usd (ping E) and data/maintenance_ops.csv parts; task counts simulated |
| maintenance supplies, yearly (ping E's list: MC2, MC17, MC18, MC19, MC20, MC21, MC22, MC23, MC24, MC25, MC26, MC28, MC30) | maintenance parts and service | 1.0 (year) | $793 to $1,268 | tools/bom-consumables.csv (ping E), quantities as listed there |
| Make-up air: conditioning and moving 750 cfm | utilities | 1.0 (year) | $1,650 to $3,000 | simulation/power-utilities README (run 5, claude/simulation-wave) |
| Electricity | utilities | 7,811.6 (kwh) | $391 to $828 | Provo City Power FY27 general service energy charge $0.05/kWh (plus demand charges); Utah commercial average 10.57 cents (EIA Table 5.6.A, Sep 2026) |

## hotel 72, unattended, in-cell evaporator: 5,661 tested forests a year

| Category | Per year | Per tested forest |
|---|---|---|
| consumables bought | $16,471 to $27,573 | $2.91 to $4.87 |
| consumables made in-house | $585 to $16,901 | $0.10 to $2.99 |
| labor | $23,406 to $32,638 | $4.13 to $5.77 |
| maintenance parts and service | $10,747 to $22,265 | $1.90 to $3.93 |
| utilities | $2,109 to $3,973 | $0.37 to $0.70 |
| **total** | **$53,318 to $103,350** | **$9.42 to $18.26** |

| Line | Category | Quantity a year | Cost a year | Source |
|---|---|---|---|---|
| Lab supplies: gloves, wipes, IPA, labeled archive boxes for tested forests | consumables bought | 5,660.6 (forests) | $2,830 to $8,491 | assumption |
| Silicon wafers, 100 mm, prime, bare (21 coupons of 15 x 15 mm each) | consumables bought | 278.5 (wafers) | $6,405 to $6,405 | design/substrate/throughput.py: RVM W100S-1, $23 a wafer in a lot of 25 |
| Hydrogen, UHP, small cylinder (60 ft3, safety option B) | consumables bought | 34.5 (cyl_hydrogen) | $2,072 to $3,452 | no price for a small cylinder found; UT Arlington stockroom 2025 (Airgas resale): UHP size 200 $60.20, size 300 $65.46. Upper end assumed |
| Argon, UHP, size 300 (336 ft3) | consumables bought | 39.6 (cyl_argon) | $2,144 to $3,161 | UT Arlington 2025 (Airgas): $79.86; Caltech-Airgas 2016: UHP size 200 $54.18. Contents: airgas.com AR UHP300 |
| Ethylene, small cylinder (a quarter of a size 300, 108 ft3) | consumables bought | 2.5 (cyl_ethylene) | $752 to $1,603 | UT Arlington 2025: $465.03 (EYUHP300); Caltech-Airgas 2016: CP grade size 300 $298.41, research grade size 80 $636.00 |
| BYU Chemistry Stores order fee per cylinder | consumables bought | 76.6 (cylinders) | $919 to $1,532 | chem.byu.edu/fs-dashboard/chem-stores: 'a fee of $20/order or 20% gas cost (whichever sum is least)' |
| Cylinder rental, 7 cylinders on site all year (H2, C2H4, 2 Ar in use, 1 % O2 in Ar, a spare H2 and Ar) | consumables bought | 2,555.0 (year) | $562 to $1,278 | $0.22 a cylinder-day (Caltech-Airgas 2016) to $0.50 (Penn State General Stores after a year) |
| Quartz carriers worn out (chipped notches), 5 % of the set a year | consumables bought | 7.3 (hotel_carriers) | $292 to $876 | assumption; price BOM R8. Breakage at transfers is in the simulated parts (F16) |
| Detector calibration gas kit (50 % LEL H2 in air, 34 L, regulator) | consumables bought | 1.0 (year) | $365 to $365 | RKI 81-F004RK-LV at Transcat, $365 |
| CNT waste bags and sealed containers | consumables bought | 1.0 (year) | $100 to $300 | assumption; BYU's ULM procedure names no charge for routine pickups (risk.byu.edu) |
| Indenter punches: tungsten carbide rod cut and lapped, two a year | consumables bought | 2.0 (year) | $30 to $110 | BOM M13 and M13b ($15 to $55) |
| Cutting coupons: hand scribe (one-time kit) or a shared dicing saw | consumables made in-house | 5,848.1 (coupons) | $0 to $14,562 | design/substrate/throughput.py: Utah Nanofab saw at $104.72 an hour, 20 to 30 min a wafer of 21 coupons |
| In-cell evaporator: Al2O3 and Fe charge, liners, QCM crystals, filaments | consumables made in-house | 5,848.1 (coupons) | $585 to $2,339 | design/substrate/throughput.py (an assumption there); the evaporator's own upkeep is not counted |
| operator: 681 h | labor | 680.9 (person-hours) | $9,261 to $13,017 | BYU Physics undergraduate RA wage tiers, Fall 2026: $13.60 to $17.75 an hour (physics.byu.edu/undergraduate/ras). BYU payroll benefit rates 2026: hourly students 0.0 %, students subject to FICA 7.7 % (finserve.byu.edu) |
| trained operator (gas): 108 h | labor | 108.1 (person-hours) | $4,659 to $7,329 | same as technician (assumption: EHS will want staff, not students, on the hydrogen and ethylene lines) |
| technician: 73 h | labor | 73.1 (person-hours) | $3,152 to $4,959 | low: BLS median for chemical technicians, May 2025, $29.03 an hour (bls.gov/ooh); high: a BYU lab manager posting, $73,000 to $95,000 a year (builtin.com copy, closed Jun 2026) over 2,080 h. BYU regular staff benefit rate 48.5 % (finserve.byu.edu, 2026) |
| researcher: 143 h | labor | 142.7 (person-hours) | $4,023 to $4,401 | BYU Physics PhD RA stipend 2026-27: $29,328 (year 1) to $32,084 (year 4) for 20 h a week for 52 weeks (physics.byu.edu/graduate/handbook); students carry no benefit rate |
| H22 (2 outside campaigns a month x 2 h), researcher rate: 48 h | labor | 48.0 (person-hours) | $1,354 to $1,481 | BYU Physics PhD RA stipend 2026-27: $29,328 (year 1) to $32,084 (year 4) for 20 h a week for 52 weeks (physics.byu.edu/graduate/handbook); students carry no benefit rate |
| H21 (4 trained people x 8 h a year), operator rate: 32 h | labor | 32.0 (person-hours) | $435 to $612 | BYU Physics undergraduate RA wage tiers, Fall 2026: $13.60 to $17.75 an hour (physics.byu.edu/undergraduate/ras). BYU payroll benefit rates 2026: hourly students 0.0 %, students subject to FICA 7.7 % (finserve.byu.edu) |
| H23 (4 walk-throughs a year x 2 h), technician rate: 8 h | labor | 8.0 (person-hours) | $345 to $543 | low: BLS median for chemical technicians, May 2025, $29.03 an hour (bls.gov/ooh); high: a BYU lab manager posting, $73,000 to $95,000 a year (builtin.com copy, closed Jun 2026) over 2,080 h. BYU regular staff benefit rate 48.5 % (finserve.byu.edu, 2026) |
| technician (vendor service): 1 h | labor | 1.2 (person-hours) | $178 to $296 | assumption: UR and MiR service is quote-only (UR offers two on-site preventive visits a year in its plans; no price published) |
| parts used in repairs (simulated failures) | maintenance parts and service | 1.0 (simulation) | $5,752 to $12,249 | data/failure_modes.csv parts ranges; failure counts simulated |
| planned maintenance: parts per task and outside services (simulated counts) | maintenance parts and service | 1.0 (simulation) | $4,203 to $8,748 | tools/maintenance.csv service_usd (ping E) and data/maintenance_ops.csv parts; task counts simulated |
| maintenance supplies, yearly (ping E's list: MC2, MC17, MC18, MC19, MC20, MC21, MC22, MC23, MC24, MC25, MC26, MC28, MC30) | maintenance parts and service | 1.0 (year) | $793 to $1,268 | tools/bom-consumables.csv (ping E), quantities as listed there |
| Make-up air: conditioning and moving 750 cfm | utilities | 1.0 (year) | $1,650 to $3,000 | simulation/power-utilities README (run 5, claude/simulation-wave) |
| Electricity | utilities | 9,175.3 (kwh) | $459 to $973 | Provo City Power FY27 general service energy charge $0.05/kWh (plus demand charges); Utah commercial average 10.57 cents (EIA Table 5.6.A, Sep 2026) |

## attended hours only: 1,434 tested forests a year

| Category | Per year | Per tested forest |
|---|---|---|
| consumables bought | $6,775 to $12,982 | $4.72 to $9.05 |
| consumables made in-house | $3,216 to $8,901 | $2.24 to $6.21 |
| labor | $16,695 to $22,757 | $11.64 to $15.87 |
| maintenance parts and service | $7,519 to $15,556 | $5.24 to $10.85 |
| utilities | $1,963 to $3,664 | $1.37 to $2.55 |
| **total** | **$36,168 to $63,860** | **$25.22 to $44.52** |

| Line | Category | Quantity a year | Cost a year | Source |
|---|---|---|---|---|
| Silicon wafers, 100 mm, prime, 500 um, with 100 nm thermal oxide (12 coupons of 20 x 20 mm each) | consumables bought | 132.1 (wafers) | $3,515 to $6,270 | University Wafer: ID 1066 at $26.62 (order site) and $47.48 (web store), 2026; BOM G31 range $20 to $60 |
| Lab supplies: gloves, wipes, IPA, labeled archive boxes for tested forests | consumables bought | 1,434.3 (forests) | $717 to $2,152 | assumption |
| Cylinder rental, 7 cylinders on site all year (H2, C2H4, 2 Ar in use, 1 % O2 in Ar, a spare H2 and Ar) | consumables bought | 2,555.0 (year) | $562 to $1,278 | $0.22 a cylinder-day (Caltech-Airgas 2016) to $0.50 (Penn State General Stores after a year) |
| Hydrogen, UHP, small cylinder (60 ft3, safety option B) | consumables bought | 10.3 (cyl_hydrogen) | $621 to $1,035 | no price for a small cylinder found; UT Arlington stockroom 2025 (Airgas resale): UHP size 200 $60.20, size 300 $65.46. Upper end assumed |
| Argon, UHP, size 300 (336 ft3) | consumables bought | 9.7 (cyl_argon) | $524 to $772 | UT Arlington 2025 (Airgas): $79.86; Caltech-Airgas 2016: UHP size 200 $54.18. Contents: airgas.com AR UHP300 |
| BYU Chemistry Stores order fee per cylinder | consumables bought | 20.0 (cylinders) | $240 to $400 | chem.byu.edu/fs-dashboard/chem-stores: 'a fee of $20/order or 20% gas cost (whichever sum is least)' |
| Detector calibration gas kit (50 % LEL H2 in air, 34 L, regulator) | consumables bought | 1.0 (year) | $365 to $365 | RKI 81-F004RK-LV at Transcat, $365 |
| Quartz carriers worn out (chipped notches), 5 % of the set a year | consumables bought | 2.5 (hotel_carriers) | $100 to $300 | assumption; price BOM R8. Breakage at transfers is in the simulated parts (F16) |
| CNT waste bags and sealed containers | consumables bought | 1.0 (year) | $100 to $300 | assumption; BYU's ULM procedure names no charge for routine pickups (risk.byu.edu) |
| Indenter punches: tungsten carbide rod cut and lapped, two a year | consumables bought | 2.0 (year) | $30 to $110 | BOM M13 and M13b ($15 to $55) |
| Ethylene, small cylinder (a quarter of a size 300, 108 ft3) | consumables bought | 0.0 (cyl_ethylene) | $0 to $0 | UT Arlington 2025: $465.03 (EYUHP300); Caltech-Airgas 2016: CP grade size 300 $298.41, research grade size 80 $636.00 |
| Catalyst films: BYU cleanroom evaporator time | consumables made in-house | 99.0 (evap_hours) | $2,971 to $7,924 | assumption: internal cleanroom rates not found; placeholder until the substrate run (design/substrate/) lands |
| Evaporation sources: Fe and Al2O3 pellets, crucible wear | consumables made in-house | 33.0 (batches) | $165 to $660 | assumption |
| Scribing: diamond scribe tips, tape, solvents | consumables made in-house | 1,584.7 (coupons) | $79 to $317 | assumption |
| operator: 301 h | labor | 301.4 (person-hours) | $4,099 to $5,762 | BYU Physics undergraduate RA wage tiers, Fall 2026: $13.60 to $17.75 an hour (physics.byu.edu/undergraduate/ras). BYU payroll benefit rates 2026: hourly students 0.0 %, students subject to FICA 7.7 % (finserve.byu.edu) |
| technician: 67 h | labor | 66.9 (person-hours) | $2,883 to $4,535 | low: BLS median for chemical technicians, May 2025, $29.03 an hour (bls.gov/ooh); high: a BYU lab manager posting, $73,000 to $95,000 a year (builtin.com copy, closed Jun 2026) over 2,080 h. BYU regular staff benefit rate 48.5 % (finserve.byu.edu, 2026) |
| researcher: 143 h | labor | 142.6 (person-hours) | $4,021 to $4,399 | BYU Physics PhD RA stipend 2026-27: $29,328 (year 1) to $32,084 (year 4) for 20 h a week for 52 weeks (physics.byu.edu/graduate/handbook); students carry no benefit rate |
| trained operator (gas): 52 h | labor | 52.4 (person-hours) | $2,258 to $3,553 | same as technician (assumption: EHS will want staff, not students, on the hydrogen and ethylene lines) |
| operator (cleanroom trained): 83 h | labor | 82.5 (person-hours) | $1,123 to $1,578 | same as operator |
| H22 (2 outside campaigns a month x 2 h), researcher rate: 48 h | labor | 48.0 (person-hours) | $1,354 to $1,481 | BYU Physics PhD RA stipend 2026-27: $29,328 (year 1) to $32,084 (year 4) for 20 h a week for 52 weeks (physics.byu.edu/graduate/handbook); students carry no benefit rate |
| H21 (4 trained people x 8 h a year), operator rate: 32 h | labor | 32.0 (person-hours) | $435 to $612 | BYU Physics undergraduate RA wage tiers, Fall 2026: $13.60 to $17.75 an hour (physics.byu.edu/undergraduate/ras). BYU payroll benefit rates 2026: hourly students 0.0 %, students subject to FICA 7.7 % (finserve.byu.edu) |
| H23 (4 walk-throughs a year x 2 h), technician rate: 8 h | labor | 8.0 (person-hours) | $345 to $543 | low: BLS median for chemical technicians, May 2025, $29.03 an hour (bls.gov/ooh); high: a BYU lab manager posting, $73,000 to $95,000 a year (builtin.com copy, closed Jun 2026) over 2,080 h. BYU regular staff benefit rate 48.5 % (finserve.byu.edu, 2026) |
| technician (vendor service): 1 h | labor | 1.2 (person-hours) | $178 to $296 | assumption: UR and MiR service is quote-only (UR offers two on-site preventive visits a year in its plans; no price published) |
| planned maintenance: parts per task and outside services (simulated counts) | maintenance parts and service | 1.0 (simulation) | $3,916 to $7,354 | tools/maintenance.csv service_usd (ping E) and data/maintenance_ops.csv parts; task counts simulated |
| parts used in repairs (simulated failures) | maintenance parts and service | 1.0 (simulation) | $2,811 to $6,934 | data/failure_modes.csv parts ranges; failure counts simulated |
| maintenance supplies, yearly (ping E's list: MC2, MC17, MC18, MC19, MC20, MC21, MC22, MC23, MC24, MC25, MC26, MC28, MC30) | maintenance parts and service | 1.0 (year) | $793 to $1,268 | tools/bom-consumables.csv (ping E), quantities as listed there |
| Make-up air: conditioning and moving 750 cfm | utilities | 1.0 (year) | $1,650 to $3,000 | simulation/power-utilities README (run 5, claude/simulation-wave) |
| Electricity | utilities | 6,259.8 (kwh) | $313 to $664 | Provo City Power FY27 general service energy charge $0.05/kWh (plus demand charges); Utah commercial average 10.57 cents (EIA Table 5.6.A, Sep 2026) |

## One time: spares on the shelf (not in the yearly cost)

| Fault | Part | Spares | Cost |
|---|---|---|---|
| F08 | HeatWave 102746-01 heater | 1 | $2,000 to $5,000 |
| F10 | Alicat MC series (G24 to G28 and C12) | 1 | $1,841 to $1,841 |
| F14 | GSO-100 (M02) | 1 | $745 to $745 |
| F17 | Intel RealSense D405 (R4) | 1 | $360 to $360 |
| F19 | Raspberry Pi 5 (E814) | 1 | $175 to $175 |
| MC12 (ping E) | Spare limit thermocouple (SF8) | 1 | $77 to $85 |
| MC13 (ping E) | Spare in-situ probe thermocouple (M26) | 1 | $80 to $80 |
| MC14 (ping E) | Spare preheater and stage thermocouples (G3 type) | 2 | $155 to $158 |
| MC15 (ping E) | Spare heater thermocouple (G11a) | 1 | $100 to $400 |
| MC16 (ping E) | Aluminum wire, 1.0 mm, 99.999 %, 25 m (thermocouple fixed-point check) | 1 | $222 to $246 |
| MC27 (ping E) | Spare viewport, 4.5 in. CF, Kodial (G17) | 1 | $270 to $270 |
| | **total** | | **$6,025 to $9,361** |
