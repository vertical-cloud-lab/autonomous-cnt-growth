# Yearly operating cost by category

Means over the simulated years; low and high use each line's low and high price. Utilities may be carried by BYU rather than the project.

## base: hotel 24, unattended: 4,757 tested forests a year

| Category | Per year | Per tested forest |
|---|---|---|
| consumables bought | $19,494 to $37,347 | $4.10 to $7.85 |
| consumables made in-house | $9,986 to $27,642 | $2.10 to $5.81 |
| labor | $20,317 to $27,931 | $4.27 to $5.87 |
| maintenance parts and service | $8,548 to $20,698 | $1.80 to $4.35 |
| utilities | $2,078 to $3,906 | $0.44 to $0.82 |
| **total** | **$60,423 to $117,526** | **$12.70 to $24.71** |

| Line | Category | Quantity a year | Cost a year | Source |
|---|---|---|---|---|
| Silicon wafers, 100 mm, prime, 500 um, with 100 nm thermal oxide (12 coupons of 20 x 20 mm each) | consumables bought | 410.1 (wafers) | $10,917 to $19,472 | University Wafer: ID 1066 at $26.62 (order site) and $47.48 (web store), 2026; BOM G31 range $20 to $60 |
| Lab supplies: gloves, wipes, IPA, labeled archive boxes for tested forests | consumables bought | 4,756.9 (forests) | $2,378 to $7,135 | assumption |
| Hydrogen, UHP, small cylinder (60 ft3, safety option B) | consumables bought | 27.1 (cyl_hydrogen) | $1,623 to $2,705 | no price for a small cylinder found; UT Arlington stockroom 2025 (Airgas resale): UHP size 200 $60.20, size 300 $65.46. Upper end assumed |
| Argon, UHP, size 300 (336 ft3) | consumables bought | 33.2 (cyl_argon) | $1,801 to $2,655 | UT Arlington 2025 (Airgas): $79.86; Caltech-Airgas 2016: UHP size 200 $54.18. Contents: airgas.com AR UHP300 |
| Cylinder rental, 7 cylinders on site all year (H2, C2H4, 2 Ar in use, 1 % O2 in Ar, a spare H2 and Ar) | consumables bought | 2,555.0 (year) | $562 to $1,278 | $0.22 a cylinder-day (Caltech-Airgas 2016) to $0.50 (Penn State General Stores after a year) |
| Ethylene, small cylinder (a quarter of a size 300, 108 ft3) | consumables bought | 2.0 (cyl_ethylene) | $598 to $1,277 | UT Arlington 2025: $465.03 (EYUHP300); Caltech-Airgas 2016: CP grade size 300 $298.41, research grade size 80 $636.00 |
| BYU Chemistry Stores order fee per cylinder | consumables bought | 62.3 (cylinders) | $747 to $1,246 | chem.byu.edu/fs-dashboard/chem-stores: 'a fee of $20/order or 20% gas cost (whichever sum is least)' |
| Bump-test gas: hydrogen (SF14) and ethylene (SF15), 34 L each, about a year of monthly tests | consumables bought | 1.0 (year) | $271 to $505 | BOM SF14 $225 to $255 and SF15 $45.79 to $250 |
| Detector calibration gas kit (50 % LEL H2 in air, 34 L, regulator) | consumables bought | 1.0 (year) | $365 to $365 | RKI 81-F004RK-LV at Transcat, $365 |
| Quartz carriers worn out (chipped notches), 5 % of the set a year | consumables bought | 2.5 (hotel_carriers) | $100 to $300 | assumption; price BOM R8. Breakage at transfers is in the simulated parts (F16) |
| CNT waste bags and sealed containers | consumables bought | 1.0 (year) | $100 to $300 | assumption; BYU's ULM procedure names no charge for routine pickups (risk.byu.edu) |
| Indenter punches: tungsten carbide rod cut and lapped, two a year | consumables bought | 2.0 (year) | $30 to $110 | BOM M13 and M13b ($15 to $55) |
| Catalyst films: BYU cleanroom evaporator time | consumables made in-house | 307.6 (evap_hours) | $9,228 to $24,607 | assumption: internal cleanroom rates not found; placeholder until the substrate run (design/substrate/) lands |
| Evaporation sources: Fe and Al2O3 pellets, crucible wear | consumables made in-house | 102.5 (batches) | $513 to $2,051 | assumption |
| Scribing: diamond scribe tips, tape, solvents | consumables made in-house | 4,921.4 (coupons) | $246 to $984 | assumption |
| operator: 357 h | labor | 357.3 (person-hours) | $4,859 to $6,830 | BYU Physics undergraduate RA wage tiers, Fall 2026: $13.60 to $17.75 an hour (physics.byu.edu/undergraduate/ras). BYU payroll benefit rates 2026: hourly students 0.0 %, students subject to FICA 7.7 % (finserve.byu.edu) |
| technician: 73 h | labor | 72.6 (person-hours) | $3,128 to $4,922 | low: BLS median for chemical technicians, May 2025, $29.03 an hour (bls.gov/ooh); high: a BYU lab manager posting, $73,000 to $95,000 a year (builtin.com copy, closed Jun 2026) over 2,080 h. BYU regular staff benefit rate 48.5 % (finserve.byu.edu, 2026) |
| operator (cleanroom trained): 256 h | labor | 256.3 (person-hours) | $3,486 to $4,900 | same as operator |
| researcher: 143 h | labor | 142.7 (person-hours) | $4,023 to $4,401 | BYU Physics PhD RA stipend 2026-27: $29,328 (year 1) to $32,084 (year 4) for 20 h a week for 52 weeks (physics.byu.edu/graduate/handbook); students carry no benefit rate |
| trained operator (gas): 58 h | labor | 58.2 (person-hours) | $2,509 to $3,948 | same as technician (assumption: EHS will want staff, not students, on the hydrogen and ethylene lines) |
| H22 (2 outside campaigns a month x 2 h), researcher rate: 48 h | labor | 48.0 (person-hours) | $1,354 to $1,481 | BYU Physics PhD RA stipend 2026-27: $29,328 (year 1) to $32,084 (year 4) for 20 h a week for 52 weeks (physics.byu.edu/graduate/handbook); students carry no benefit rate |
| H21 (4 trained people x 8 h a year), operator rate: 32 h | labor | 32.0 (person-hours) | $435 to $612 | BYU Physics undergraduate RA wage tiers, Fall 2026: $13.60 to $17.75 an hour (physics.byu.edu/undergraduate/ras). BYU payroll benefit rates 2026: hourly students 0.0 %, students subject to FICA 7.7 % (finserve.byu.edu) |
| H23 (4 walk-throughs a year x 2 h), technician rate: 8 h | labor | 8.0 (person-hours) | $345 to $543 | low: BLS median for chemical technicians, May 2025, $29.03 an hour (bls.gov/ooh); high: a BYU lab manager posting, $73,000 to $95,000 a year (builtin.com copy, closed Jun 2026) over 2,080 h. BYU regular staff benefit rate 48.5 % (finserve.byu.edu, 2026) |
| technician (vendor service): 1 h | labor | 1.2 (person-hours) | $178 to $296 | assumption: UR and MiR service is quote-only (UR offers two on-site preventive visits a year in its plans; no price published) |
| parts used in repairs and planned maintenance (simulated) | maintenance parts and service | 1.0 (simulation) | $8,548 to $20,698 | data/failure_modes.csv and data/maintenance.csv parts ranges; event counts simulated |
| Make-up air: conditioning and moving 750 cfm | utilities | 1.0 (year) | $1,650 to $3,000 | simulation/power-utilities README (run 5, claude/simulation-wave) |
| Electricity | utilities | 8,551.5 (kwh) | $428 to $906 | Provo City Power FY27 general service energy charge $0.05/kWh (plus demand charges); Utah commercial average 10.57 cents (EIA Table 5.6.A, Sep 2026) |

## hotel 72, unattended: 5,854 tested forests a year

| Category | Per year | Per tested forest |
|---|---|---|
| consumables bought | $24,033 to $46,200 | $4.11 to $7.89 |
| consumables made in-house | $12,204 to $33,780 | $2.08 to $5.77 |
| labor | $22,712 to $31,460 | $3.88 to $5.37 |
| maintenance parts and service | $9,476 to $22,708 | $1.62 to $3.88 |
| utilities | $2,115 to $3,987 | $0.36 to $0.68 |
| **total** | **$70,540 to $138,135** | **$12.05 to $23.59** |

| Line | Category | Quantity a year | Cost a year | Source |
|---|---|---|---|---|
| Silicon wafers, 100 mm, prime, 500 um, with 100 nm thermal oxide (12 coupons of 20 x 20 mm each) | consumables bought | 501.2 (wafers) | $13,341 to $23,796 | University Wafer: ID 1066 at $26.62 (order site) and $47.48 (web store), 2026; BOM G31 range $20 to $60 |
| Lab supplies: gloves, wipes, IPA, labeled archive boxes for tested forests | consumables bought | 5,854.5 (forests) | $2,927 to $8,782 | assumption |
| Hydrogen, UHP, small cylinder (60 ft3, safety option B) | consumables bought | 36.1 (cyl_hydrogen) | $2,165 to $3,609 | no price for a small cylinder found; UT Arlington stockroom 2025 (Airgas resale): UHP size 200 $60.20, size 300 $65.46. Upper end assumed |
| Argon, UHP, size 300 (336 ft3) | consumables bought | 40.9 (cyl_argon) | $2,217 to $3,268 | UT Arlington 2025 (Airgas): $79.86; Caltech-Airgas 2016: UHP size 200 $54.18. Contents: airgas.com AR UHP300 |
| Ethylene, small cylinder (a quarter of a size 300, 108 ft3) | consumables bought | 2.7 (cyl_ethylene) | $806 to $1,718 | UT Arlington 2025: $465.03 (EYUHP300); Caltech-Airgas 2016: CP grade size 300 $298.41, research grade size 80 $636.00 |
| BYU Chemistry Stores order fee per cylinder | consumables bought | 79.7 (cylinders) | $956 to $1,594 | chem.byu.edu/fs-dashboard/chem-stores: 'a fee of $20/order or 20% gas cost (whichever sum is least)' |
| Cylinder rental, 7 cylinders on site all year (H2, C2H4, 2 Ar in use, 1 % O2 in Ar, a spare H2 and Ar) | consumables bought | 2,555.0 (year) | $562 to $1,278 | $0.22 a cylinder-day (Caltech-Airgas 2016) to $0.50 (Penn State General Stores after a year) |
| Quartz carriers worn out (chipped notches), 5 % of the set a year | consumables bought | 7.3 (hotel_carriers) | $292 to $876 | assumption; price BOM R8. Breakage at transfers is in the simulated parts (F16) |
| Bump-test gas: hydrogen (SF14) and ethylene (SF15), 34 L each, about a year of monthly tests | consumables bought | 1.0 (year) | $271 to $505 | BOM SF14 $225 to $255 and SF15 $45.79 to $250 |
| Detector calibration gas kit (50 % LEL H2 in air, 34 L, regulator) | consumables bought | 1.0 (year) | $365 to $365 | RKI 81-F004RK-LV at Transcat, $365 |
| CNT waste bags and sealed containers | consumables bought | 1.0 (year) | $100 to $300 | assumption; BYU's ULM procedure names no charge for routine pickups (risk.byu.edu) |
| Indenter punches: tungsten carbide rod cut and lapped, two a year | consumables bought | 2.0 (year) | $30 to $110 | BOM M13 and M13b ($15 to $55) |
| Catalyst films: BYU cleanroom evaporator time | consumables made in-house | 375.9 (evap_hours) | $11,277 to $30,071 | assumption: internal cleanroom rates not found; placeholder until the substrate run (design/substrate/) lands |
| Evaporation sources: Fe and Al2O3 pellets, crucible wear | consumables made in-house | 125.3 (batches) | $626 to $2,506 | assumption |
| Scribing: diamond scribe tips, tape, solvents | consumables made in-house | 6,014.2 (coupons) | $301 to $1,203 | assumption |
| operator: 405 h | labor | 405.4 (person-hours) | $5,514 to $7,751 | BYU Physics undergraduate RA wage tiers, Fall 2026: $13.60 to $17.75 an hour (physics.byu.edu/undergraduate/ras). BYU payroll benefit rates 2026: hourly students 0.0 %, students subject to FICA 7.7 % (finserve.byu.edu) |
| operator (cleanroom trained): 313 h | labor | 313.2 (person-hours) | $4,260 to $5,988 | same as operator |
| technician: 84 h | labor | 83.8 (person-hours) | $3,614 to $5,686 | low: BLS median for chemical technicians, May 2025, $29.03 an hour (bls.gov/ooh); high: a BYU lab manager posting, $73,000 to $95,000 a year (builtin.com copy, closed Jun 2026) over 2,080 h. BYU regular staff benefit rate 48.5 % (finserve.byu.edu, 2026) |
| trained operator (gas): 69 h | labor | 69.3 (person-hours) | $2,989 to $4,702 | same as technician (assumption: EHS will want staff, not students, on the hydrogen and ethylene lines) |
| researcher: 143 h | labor | 142.7 (person-hours) | $4,024 to $4,402 | BYU Physics PhD RA stipend 2026-27: $29,328 (year 1) to $32,084 (year 4) for 20 h a week for 52 weeks (physics.byu.edu/graduate/handbook); students carry no benefit rate |
| H22 (2 outside campaigns a month x 2 h), researcher rate: 48 h | labor | 48.0 (person-hours) | $1,354 to $1,481 | BYU Physics PhD RA stipend 2026-27: $29,328 (year 1) to $32,084 (year 4) for 20 h a week for 52 weeks (physics.byu.edu/graduate/handbook); students carry no benefit rate |
| H21 (4 trained people x 8 h a year), operator rate: 32 h | labor | 32.0 (person-hours) | $435 to $612 | BYU Physics undergraduate RA wage tiers, Fall 2026: $13.60 to $17.75 an hour (physics.byu.edu/undergraduate/ras). BYU payroll benefit rates 2026: hourly students 0.0 %, students subject to FICA 7.7 % (finserve.byu.edu) |
| H23 (4 walk-throughs a year x 2 h), technician rate: 8 h | labor | 8.0 (person-hours) | $345 to $543 | low: BLS median for chemical technicians, May 2025, $29.03 an hour (bls.gov/ooh); high: a BYU lab manager posting, $73,000 to $95,000 a year (builtin.com copy, closed Jun 2026) over 2,080 h. BYU regular staff benefit rate 48.5 % (finserve.byu.edu, 2026) |
| technician (vendor service): 1 h | labor | 1.2 (person-hours) | $178 to $296 | assumption: UR and MiR service is quote-only (UR offers two on-site preventive visits a year in its plans; no price published) |
| parts used in repairs and planned maintenance (simulated) | maintenance parts and service | 1.0 (simulation) | $9,476 to $22,708 | data/failure_modes.csv and data/maintenance.csv parts ranges; event counts simulated |
| Make-up air: conditioning and moving 750 cfm | utilities | 1.0 (year) | $1,650 to $3,000 | simulation/power-utilities README (run 5, claude/simulation-wave) |
| Electricity | utilities | 9,308.5 (kwh) | $465 to $987 | Provo City Power FY27 general service energy charge $0.05/kWh (plus demand charges); Utah commercial average 10.57 cents (EIA Table 5.6.A, Sep 2026) |

## hotel 72, weeknights only: 3,856 tested forests a year

| Category | Per year | Per tested forest |
|---|---|---|
| consumables bought | $16,541 to $31,878 | $4.29 to $8.27 |
| consumables made in-house | $8,164 to $22,597 | $2.12 to $5.86 |
| labor | $18,455 to $25,202 | $4.79 to $6.54 |
| maintenance parts and service | $7,801 to $19,043 | $2.02 to $4.94 |
| utilities | $2,046 to $3,841 | $0.53 to $1.00 |
| **total** | **$53,007 to $102,559** | **$13.75 to $26.60** |

| Line | Category | Quantity a year | Cost a year | Source |
|---|---|---|---|---|
| Silicon wafers, 100 mm, prime, 500 um, with 100 nm thermal oxide (12 coupons of 20 x 20 mm each) | consumables bought | 335.3 (wafers) | $8,925 to $15,918 | University Wafer: ID 1066 at $26.62 (order site) and $47.48 (web store), 2026; BOM G31 range $20 to $60 |
| Lab supplies: gloves, wipes, IPA, labeled archive boxes for tested forests | consumables bought | 3,855.7 (forests) | $1,928 to $5,784 | assumption |
| Hydrogen, UHP, small cylinder (60 ft3, safety option B) | consumables bought | 24.2 (cyl_hydrogen) | $1,453 to $2,422 | no price for a small cylinder found; UT Arlington stockroom 2025 (Airgas resale): UHP size 200 $60.20, size 300 $65.46. Upper end assumed |
| Argon, UHP, size 300 (336 ft3) | consumables bought | 26.9 (cyl_argon) | $1,459 to $2,150 | UT Arlington 2025 (Airgas): $79.86; Caltech-Airgas 2016: UHP size 200 $54.18. Contents: airgas.com AR UHP300 |
| Cylinder rental, 7 cylinders on site all year (H2, C2H4, 2 Ar in use, 1 % O2 in Ar, a spare H2 and Ar) | consumables bought | 2,555.0 (year) | $562 to $1,278 | $0.22 a cylinder-day (Caltech-Airgas 2016) to $0.50 (Penn State General Stores after a year) |
| Ethylene, small cylinder (a quarter of a size 300, 108 ft3) | consumables bought | 1.7 (cyl_ethylene) | $522 to $1,114 | UT Arlington 2025: $465.03 (EYUHP300); Caltech-Airgas 2016: CP grade size 300 $298.41, research grade size 80 $636.00 |
| BYU Chemistry Stores order fee per cylinder | consumables bought | 52.9 (cylinders) | $635 to $1,058 | chem.byu.edu/fs-dashboard/chem-stores: 'a fee of $20/order or 20% gas cost (whichever sum is least)' |
| Quartz carriers worn out (chipped notches), 5 % of the set a year | consumables bought | 7.3 (hotel_carriers) | $292 to $876 | assumption; price BOM R8. Breakage at transfers is in the simulated parts (F16) |
| Bump-test gas: hydrogen (SF14) and ethylene (SF15), 34 L each, about a year of monthly tests | consumables bought | 1.0 (year) | $271 to $505 | BOM SF14 $225 to $255 and SF15 $45.79 to $250 |
| Detector calibration gas kit (50 % LEL H2 in air, 34 L, regulator) | consumables bought | 1.0 (year) | $365 to $365 | RKI 81-F004RK-LV at Transcat, $365 |
| CNT waste bags and sealed containers | consumables bought | 1.0 (year) | $100 to $300 | assumption; BYU's ULM procedure names no charge for routine pickups (risk.byu.edu) |
| Indenter punches: tungsten carbide rod cut and lapped, two a year | consumables bought | 2.0 (year) | $30 to $110 | BOM M13 and M13b ($15 to $55) |
| Catalyst films: BYU cleanroom evaporator time | consumables made in-house | 251.4 (evap_hours) | $7,543 to $20,116 | assumption: internal cleanroom rates not found; placeholder until the substrate run (design/substrate/) lands |
| Evaporation sources: Fe and Al2O3 pellets, crucible wear | consumables made in-house | 83.8 (batches) | $419 to $1,676 | assumption |
| Scribing: diamond scribe tips, tape, solvents | consumables made in-house | 4,023.1 (coupons) | $201 to $805 | assumption |
| operator: 317 h | labor | 317.1 (person-hours) | $4,313 to $6,062 | BYU Physics undergraduate RA wage tiers, Fall 2026: $13.60 to $17.75 an hour (physics.byu.edu/undergraduate/ras). BYU payroll benefit rates 2026: hourly students 0.0 %, students subject to FICA 7.7 % (finserve.byu.edu) |
| researcher: 143 h | labor | 142.6 (person-hours) | $4,020 to $4,398 | BYU Physics PhD RA stipend 2026-27: $29,328 (year 1) to $32,084 (year 4) for 20 h a week for 52 weeks (physics.byu.edu/graduate/handbook); students carry no benefit rate |
| technician: 62 h | labor | 62.3 (person-hours) | $2,686 to $4,226 | low: BLS median for chemical technicians, May 2025, $29.03 an hour (bls.gov/ooh); high: a BYU lab manager posting, $73,000 to $95,000 a year (builtin.com copy, closed Jun 2026) over 2,080 h. BYU regular staff benefit rate 48.5 % (finserve.byu.edu, 2026) |
| operator (cleanroom trained): 210 h | labor | 209.5 (person-hours) | $2,850 to $4,006 | same as operator |
| trained operator (gas): 53 h | labor | 52.8 (person-hours) | $2,275 to $3,579 | same as technician (assumption: EHS will want staff, not students, on the hydrogen and ethylene lines) |
| H22 (2 outside campaigns a month x 2 h), researcher rate: 48 h | labor | 48.0 (person-hours) | $1,354 to $1,481 | BYU Physics PhD RA stipend 2026-27: $29,328 (year 1) to $32,084 (year 4) for 20 h a week for 52 weeks (physics.byu.edu/graduate/handbook); students carry no benefit rate |
| H21 (4 trained people x 8 h a year), operator rate: 32 h | labor | 32.0 (person-hours) | $435 to $612 | BYU Physics undergraduate RA wage tiers, Fall 2026: $13.60 to $17.75 an hour (physics.byu.edu/undergraduate/ras). BYU payroll benefit rates 2026: hourly students 0.0 %, students subject to FICA 7.7 % (finserve.byu.edu) |
| H23 (4 walk-throughs a year x 2 h), technician rate: 8 h | labor | 8.0 (person-hours) | $345 to $543 | low: BLS median for chemical technicians, May 2025, $29.03 an hour (bls.gov/ooh); high: a BYU lab manager posting, $73,000 to $95,000 a year (builtin.com copy, closed Jun 2026) over 2,080 h. BYU regular staff benefit rate 48.5 % (finserve.byu.edu, 2026) |
| technician (vendor service): 1 h | labor | 1.2 (person-hours) | $178 to $296 | assumption: UR and MiR service is quote-only (UR offers two on-site preventive visits a year in its plans; no price published) |
| parts used in repairs and planned maintenance (simulated) | maintenance parts and service | 1.0 (simulation) | $7,801 to $19,043 | data/failure_modes.csv and data/maintenance.csv parts ranges; event counts simulated |
| Make-up air: conditioning and moving 750 cfm | utilities | 1.0 (year) | $1,650 to $3,000 | simulation/power-utilities README (run 5, claude/simulation-wave) |
| Electricity | utilities | 7,929.5 (kwh) | $396 to $841 | Provo City Power FY27 general service energy charge $0.05/kWh (plus demand charges); Utah commercial average 10.57 cents (EIA Table 5.6.A, Sep 2026) |

## hotel 72, unattended, in-cell evaporator: 5,854 tested forests a year

| Category | Per year | Per tested forest |
|---|---|---|
| consumables bought | $17,305 to $29,018 | $2.96 to $4.96 |
| consumables made in-house | $604 to $17,452 | $0.10 to $2.98 |
| labor | $20,098 to $27,785 | $3.43 to $4.75 |
| maintenance parts and service | $9,476 to $22,708 | $1.62 to $3.88 |
| utilities | $2,115 to $3,987 | $0.36 to $0.68 |
| **total** | **$49,598 to $100,951** | **$8.47 to $17.24** |

| Line | Category | Quantity a year | Cost a year | Source |
|---|---|---|---|---|
| Lab supplies: gloves, wipes, IPA, labeled archive boxes for tested forests | consumables bought | 5,854.5 (forests) | $2,927 to $8,782 | assumption |
| Silicon wafers, 100 mm, prime, bare (21 coupons of 15 x 15 mm each) | consumables bought | 287.6 (wafers) | $6,614 to $6,614 | design/substrate/throughput.py: RVM W100S-1, $23 a wafer in a lot of 25 |
| Hydrogen, UHP, small cylinder (60 ft3, safety option B) | consumables bought | 36.1 (cyl_hydrogen) | $2,165 to $3,609 | no price for a small cylinder found; UT Arlington stockroom 2025 (Airgas resale): UHP size 200 $60.20, size 300 $65.46. Upper end assumed |
| Argon, UHP, size 300 (336 ft3) | consumables bought | 40.9 (cyl_argon) | $2,217 to $3,268 | UT Arlington 2025 (Airgas): $79.86; Caltech-Airgas 2016: UHP size 200 $54.18. Contents: airgas.com AR UHP300 |
| Ethylene, small cylinder (a quarter of a size 300, 108 ft3) | consumables bought | 2.7 (cyl_ethylene) | $806 to $1,718 | UT Arlington 2025: $465.03 (EYUHP300); Caltech-Airgas 2016: CP grade size 300 $298.41, research grade size 80 $636.00 |
| BYU Chemistry Stores order fee per cylinder | consumables bought | 79.7 (cylinders) | $956 to $1,594 | chem.byu.edu/fs-dashboard/chem-stores: 'a fee of $20/order or 20% gas cost (whichever sum is least)' |
| Cylinder rental, 7 cylinders on site all year (H2, C2H4, 2 Ar in use, 1 % O2 in Ar, a spare H2 and Ar) | consumables bought | 2,555.0 (year) | $562 to $1,278 | $0.22 a cylinder-day (Caltech-Airgas 2016) to $0.50 (Penn State General Stores after a year) |
| Quartz carriers worn out (chipped notches), 5 % of the set a year | consumables bought | 7.3 (hotel_carriers) | $292 to $876 | assumption; price BOM R8. Breakage at transfers is in the simulated parts (F16) |
| Bump-test gas: hydrogen (SF14) and ethylene (SF15), 34 L each, about a year of monthly tests | consumables bought | 1.0 (year) | $271 to $505 | BOM SF14 $225 to $255 and SF15 $45.79 to $250 |
| Detector calibration gas kit (50 % LEL H2 in air, 34 L, regulator) | consumables bought | 1.0 (year) | $365 to $365 | RKI 81-F004RK-LV at Transcat, $365 |
| CNT waste bags and sealed containers | consumables bought | 1.0 (year) | $100 to $300 | assumption; BYU's ULM procedure names no charge for routine pickups (risk.byu.edu) |
| Indenter punches: tungsten carbide rod cut and lapped, two a year | consumables bought | 2.0 (year) | $30 to $110 | BOM M13 and M13b ($15 to $55) |
| Cutting coupons: hand scribe (one-time kit) or a shared dicing saw | consumables made in-house | 6,038.8 (coupons) | $0 to $15,037 | design/substrate/throughput.py: Utah Nanofab saw at $104.72 an hour, 20 to 30 min a wafer of 21 coupons |
| In-cell evaporator: Al2O3 and Fe charge, liners, QCM crystals, filaments | consumables made in-house | 6,038.8 (coupons) | $604 to $2,416 | design/substrate/throughput.py (an assumption there); the evaporator's own upkeep is not counted |
| operator: 526 h | labor | 526.5 (person-hours) | $7,160 to $10,064 | BYU Physics undergraduate RA wage tiers, Fall 2026: $13.60 to $17.75 an hour (physics.byu.edu/undergraduate/ras). BYU payroll benefit rates 2026: hourly students 0.0 %, students subject to FICA 7.7 % (finserve.byu.edu) |
| technician: 84 h | labor | 83.8 (person-hours) | $3,614 to $5,686 | low: BLS median for chemical technicians, May 2025, $29.03 an hour (bls.gov/ooh); high: a BYU lab manager posting, $73,000 to $95,000 a year (builtin.com copy, closed Jun 2026) over 2,080 h. BYU regular staff benefit rate 48.5 % (finserve.byu.edu, 2026) |
| trained operator (gas): 69 h | labor | 69.3 (person-hours) | $2,989 to $4,702 | same as technician (assumption: EHS will want staff, not students, on the hydrogen and ethylene lines) |
| researcher: 143 h | labor | 142.7 (person-hours) | $4,024 to $4,402 | BYU Physics PhD RA stipend 2026-27: $29,328 (year 1) to $32,084 (year 4) for 20 h a week for 52 weeks (physics.byu.edu/graduate/handbook); students carry no benefit rate |
| H22 (2 outside campaigns a month x 2 h), researcher rate: 48 h | labor | 48.0 (person-hours) | $1,354 to $1,481 | BYU Physics PhD RA stipend 2026-27: $29,328 (year 1) to $32,084 (year 4) for 20 h a week for 52 weeks (physics.byu.edu/graduate/handbook); students carry no benefit rate |
| H21 (4 trained people x 8 h a year), operator rate: 32 h | labor | 32.0 (person-hours) | $435 to $612 | BYU Physics undergraduate RA wage tiers, Fall 2026: $13.60 to $17.75 an hour (physics.byu.edu/undergraduate/ras). BYU payroll benefit rates 2026: hourly students 0.0 %, students subject to FICA 7.7 % (finserve.byu.edu) |
| H23 (4 walk-throughs a year x 2 h), technician rate: 8 h | labor | 8.0 (person-hours) | $345 to $543 | low: BLS median for chemical technicians, May 2025, $29.03 an hour (bls.gov/ooh); high: a BYU lab manager posting, $73,000 to $95,000 a year (builtin.com copy, closed Jun 2026) over 2,080 h. BYU regular staff benefit rate 48.5 % (finserve.byu.edu, 2026) |
| technician (vendor service): 1 h | labor | 1.2 (person-hours) | $178 to $296 | assumption: UR and MiR service is quote-only (UR offers two on-site preventive visits a year in its plans; no price published) |
| parts used in repairs and planned maintenance (simulated) | maintenance parts and service | 1.0 (simulation) | $9,476 to $22,708 | data/failure_modes.csv and data/maintenance.csv parts ranges; event counts simulated |
| Make-up air: conditioning and moving 750 cfm | utilities | 1.0 (year) | $1,650 to $3,000 | simulation/power-utilities README (run 5, claude/simulation-wave) |
| Electricity | utilities | 9,308.5 (kwh) | $465 to $987 | Provo City Power FY27 general service energy charge $0.05/kWh (plus demand charges); Utah commercial average 10.57 cents (EIA Table 5.6.A, Sep 2026) |

## attended hours only: 1,560 tested forests a year

| Category | Per year | Per tested forest |
|---|---|---|
| consumables bought | $7,504 to $14,358 | $4.81 to $9.20 |
| consumables made in-house | $3,477 to $9,625 | $2.23 to $6.17 |
| labor | $13,436 to $17,811 | $8.61 to $11.41 |
| maintenance parts and service | $5,595 to $14,382 | $3.59 to $9.22 |
| utilities | $1,967 to $3,673 | $1.26 to $2.35 |
| **total** | **$31,979 to $59,849** | **$20.50 to $38.36** |

| Line | Category | Quantity a year | Cost a year | Source |
|---|---|---|---|---|
| Silicon wafers, 100 mm, prime, 500 um, with 100 nm thermal oxide (12 coupons of 20 x 20 mm each) | consumables bought | 142.8 (wafers) | $3,801 to $6,780 | University Wafer: ID 1066 at $26.62 (order site) and $47.48 (web store), 2026; BOM G31 range $20 to $60 |
| Lab supplies: gloves, wipes, IPA, labeled archive boxes for tested forests | consumables bought | 1,560.3 (forests) | $780 to $2,341 | assumption |
| Cylinder rental, 7 cylinders on site all year (H2, C2H4, 2 Ar in use, 1 % O2 in Ar, a spare H2 and Ar) | consumables bought | 2,555.0 (year) | $562 to $1,278 | $0.22 a cylinder-day (Caltech-Airgas 2016) to $0.50 (Penn State General Stores after a year) |
| Hydrogen, UHP, small cylinder (60 ft3, safety option B) | consumables bought | 11.0 (cyl_hydrogen) | $661 to $1,102 | no price for a small cylinder found; UT Arlington stockroom 2025 (Airgas resale): UHP size 200 $60.20, size 300 $65.46. Upper end assumed |
| Argon, UHP, size 300 (336 ft3) | consumables bought | 10.6 (cyl_argon) | $574 to $846 | UT Arlington 2025 (Airgas): $79.86; Caltech-Airgas 2016: UHP size 200 $54.18. Contents: airgas.com AR UHP300 |
| Bump-test gas: hydrogen (SF14) and ethylene (SF15), 34 L each, about a year of monthly tests | consumables bought | 1.0 (year) | $271 to $505 | BOM SF14 $225 to $255 and SF15 $45.79 to $250 |
| BYU Chemistry Stores order fee per cylinder | consumables bought | 21.6 (cylinders) | $259 to $432 | chem.byu.edu/fs-dashboard/chem-stores: 'a fee of $20/order or 20% gas cost (whichever sum is least)' |
| Detector calibration gas kit (50 % LEL H2 in air, 34 L, regulator) | consumables bought | 1.0 (year) | $365 to $365 | RKI 81-F004RK-LV at Transcat, $365 |
| Quartz carriers worn out (chipped notches), 5 % of the set a year | consumables bought | 2.5 (hotel_carriers) | $100 to $300 | assumption; price BOM R8. Breakage at transfers is in the simulated parts (F16) |
| CNT waste bags and sealed containers | consumables bought | 1.0 (year) | $100 to $300 | assumption; BYU's ULM procedure names no charge for routine pickups (risk.byu.edu) |
| Indenter punches: tungsten carbide rod cut and lapped, two a year | consumables bought | 2.0 (year) | $30 to $110 | BOM M13 and M13b ($15 to $55) |
| Ethylene, small cylinder (a quarter of a size 300, 108 ft3) | consumables bought | 0.0 (cyl_ethylene) | $0 to $0 | UT Arlington 2025: $465.03 (EYUHP300); Caltech-Airgas 2016: CP grade size 300 $298.41, research grade size 80 $636.00 |
| Catalyst films: BYU cleanroom evaporator time | consumables made in-house | 107.1 (evap_hours) | $3,213 to $8,568 | assumption: internal cleanroom rates not found; placeholder until the substrate run (design/substrate/) lands |
| Evaporation sources: Fe and Al2O3 pellets, crucible wear | consumables made in-house | 35.7 (batches) | $178 to $714 | assumption |
| Scribing: diamond scribe tips, tape, solvents | consumables made in-house | 1,713.6 (coupons) | $86 to $343 | assumption |
| researcher: 143 h | labor | 142.6 (person-hours) | $4,022 to $4,400 | BYU Physics PhD RA stipend 2026-27: $29,328 (year 1) to $32,084 (year 4) for 20 h a week for 52 weeks (physics.byu.edu/graduate/handbook); students carry no benefit rate |
| operator: 215 h | labor | 215.4 (person-hours) | $2,930 to $4,119 | BYU Physics undergraduate RA wage tiers, Fall 2026: $13.60 to $17.75 an hour (physics.byu.edu/undergraduate/ras). BYU payroll benefit rates 2026: hourly students 0.0 %, students subject to FICA 7.7 % (finserve.byu.edu) |
| technician: 35 h | labor | 35.2 (person-hours) | $1,518 to $2,388 | low: BLS median for chemical technicians, May 2025, $29.03 an hour (bls.gov/ooh); high: a BYU lab manager posting, $73,000 to $95,000 a year (builtin.com copy, closed Jun 2026) over 2,080 h. BYU regular staff benefit rate 48.5 % (finserve.byu.edu, 2026) |
| trained operator (gas): 33 h | labor | 33.4 (person-hours) | $1,441 to $2,267 | same as technician (assumption: EHS will want staff, not students, on the hydrogen and ethylene lines) |
| operator (cleanroom trained): 89 h | labor | 89.2 (person-hours) | $1,214 to $1,706 | same as operator |
| H22 (2 outside campaigns a month x 2 h), researcher rate: 48 h | labor | 48.0 (person-hours) | $1,354 to $1,481 | BYU Physics PhD RA stipend 2026-27: $29,328 (year 1) to $32,084 (year 4) for 20 h a week for 52 weeks (physics.byu.edu/graduate/handbook); students carry no benefit rate |
| H21 (4 trained people x 8 h a year), operator rate: 32 h | labor | 32.0 (person-hours) | $435 to $612 | BYU Physics undergraduate RA wage tiers, Fall 2026: $13.60 to $17.75 an hour (physics.byu.edu/undergraduate/ras). BYU payroll benefit rates 2026: hourly students 0.0 %, students subject to FICA 7.7 % (finserve.byu.edu) |
| H23 (4 walk-throughs a year x 2 h), technician rate: 8 h | labor | 8.0 (person-hours) | $345 to $543 | low: BLS median for chemical technicians, May 2025, $29.03 an hour (bls.gov/ooh); high: a BYU lab manager posting, $73,000 to $95,000 a year (builtin.com copy, closed Jun 2026) over 2,080 h. BYU regular staff benefit rate 48.5 % (finserve.byu.edu, 2026) |
| technician (vendor service): 1 h | labor | 1.2 (person-hours) | $178 to $296 | assumption: UR and MiR service is quote-only (UR offers two on-site preventive visits a year in its plans; no price published) |
| parts used in repairs and planned maintenance (simulated) | maintenance parts and service | 1.0 (simulation) | $5,595 to $14,382 | data/failure_modes.csv and data/maintenance.csv parts ranges; event counts simulated |
| Make-up air: conditioning and moving 750 cfm | utilities | 1.0 (year) | $1,650 to $3,000 | simulation/power-utilities README (run 5, claude/simulation-wave) |
| Electricity | utilities | 6,346.7 (kwh) | $317 to $673 | Provo City Power FY27 general service energy charge $0.05/kWh (plus demand charges); Utah commercial average 10.57 cents (EIA Table 5.6.A, Sep 2026) |

## One time: spares on the shelf (not in the yearly cost)

| Fault | Part | Spares | Cost |
|---|---|---|---|
| F08 | HeatWave 102746-01 heater | 1 | $2,000 to $5,000 |
| F09 | Type K probes (G3) and heater thermocouple (G11a) | 2 | $80 to $800 |
| F10 | Alicat MC series (G24 to G28 and C12) | 1 | $1,841 to $1,841 |
| F14 | GSO-100 (M02) | 1 | $745 to $745 |
| F17 | Intel RealSense D405 (R4) | 1 | $360 to $360 |
| F19 | Raspberry Pi 5 (E814) | 1 | $175 to $175 |
| | **total** | | **$5,201 to $8,921** |
