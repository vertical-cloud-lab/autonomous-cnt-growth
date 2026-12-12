# Operations: forests a year, people, uptime and cost

This folder answers Sterling's comments on narrated video v3 (YouTube 9ttOTTqbNMw at 8:31, 8:55 and 10:26). It
covers each step that needs a person and when people are there, the cell's reliability and maintenance, the size
of the sample hotel, and the cost of a year, with bought and in-house consumables kept apart. Everything here is
a model: a one-year discrete-event simulation (SimPy) of the cell on BYU's staffed calendar. Every input is in
[`data/`](data/) with its source, and the quotes and URLs are in [`sources.md`](sources.md). Numbers marked
*assumption* there have no source yet.

## The answer

| Case | Tested forests a year (mean) | 9 years in 10 (P5 to P95) | Person-hours a week | Cost a year | Cost per tested forest |
|---|---|---|---|---|---|
| **72-pocket hotel, nights and weekends unattended (proposed)** | **5,854** | **5,174 to 6,332** | **21.1** | **$71k to $138k** | **$12 to $24** |
| 24-pocket hotel as drawn, nights and weekends unattended | 4,757 | 4,282 to 5,068 | 18.7 | $60k to $118k | $13 to $25 |
| 72-pocket hotel with the substrate run's in-cell evaporator (15 mm coupons) | 5,854 | 5,174 to 6,332 | 17.4 | $50k to $101k | $8 to $17 |
| 72-pocket hotel, weeknights only (no weekend runs) | 3,856 | 3,475 to 4,083 | 16.7 | $53k to $103k | $14 to $27 |
| Attended hours only (8 am to 5 pm on staffed days) | 1,560 | 1,426 to 1,638 | 11.6 | $32k to $60k | $20 to $38 |

**v3 said 4,000 to 5,600 forests a year. Use about 5,900 instead (5,200 to 6,300 in 9 years of 10).** That
number needs two things: a hotel that holds a weekend's coupons (72 pockets; today's has 24) and BYU's approval
to run nights and weekends with no one present (RISK-953). Without that approval it is about 1,600, a quarter
as many.

**The limiting factor is a fault at night or over a weekend.** About 1.3 % of runs (77 a year) end in a fault that
needs a person: a dropped carrier, an interlock trip, a software hang the watchdog can't clear, a docking fault.
When that happens after 5 pm the cell sits until the next morning's round. That costs 1,140 h a year, about
1,000 runs. Next come waits for parts that have no spare on the shelf (378 h, mostly the scroll pump and a UR12e
joint), then planned maintenance, self-tests and cylinder changes (383 h together). With no faults at all, the same
cell would test 7,217 forests; with faults three times as often (A-Lab's rate), 3,998.

Where v3's range came from: 200 weekdays of round-the-clock runs at 52 to 71 min a run (a pick at 100 °C or at
50 °C), after a tenth of the weekdays each for maintenance and for faults. The model differs in three ways. It runs
weekends too, which needs the bigger hotel. Each run takes 65 min, because the robot picks the carrier at 60 °C
(REQ-705; cross-check T1). And a fault stops the cell until a person arrives, rather than costing a fixed share of
days.

## How the model works

[`model/des.py`](model/des.py) steps through 2028 (366 days, 8,784 h) one event at a time:

- **Calendar** ([`model/staffing.py`](model/staffing.py), [`data/byu_holidays.csv`](data/byu_holidays.csv)): people
  are there 8 am to 5 pm, Monday to Friday, minus BYU's 13 holiday workdays (BYU Holidays Policy). That gives 248
  staffed days and 2,232 staffed hours, a quarter of the year. Anything that needs a person waits for the next
  staffed hour, and work not finished by 5 pm continues the next morning.
- **Cycle:** 65.3 min a run with the carrier cooled to 60 °C, plus 0 to 9.5 % spread between runs (simulation
  cross-check, run 5). Three robot transfers a run.
- **Hotel:** a person restocks it at 8:30 am and 4:30 pm on staffed days, and whenever it runs empty during staffed
  hours. Each restock swaps the tested carriers for a loaded set (5 min plus 15 s a carrier), and each carrier then
  takes 2 min at the bench: the forest goes to a labeled archive box and the carrier gets a fresh coupon.
- **Coupons** are made by people in BYU's cleanroom, as DEC-304 has it: Al2O3 and Fe films on four 100 mm wafers
  per evaporator pump-down, scribed into 12 coupons of 20 x 20 mm each, so 48 a batch. Two batches on Tuesdays and
  Thursdays keep a stock of up to 240. The substrate run (`design/substrate/`, agent-proposed) instead puts a
  robot-loaded evaporator in the cell. The model runs that as a second case: people cut bare wafers into 21 coupons
  of 15 x 15 mm each and set them in deposition carriers (101 min for four wafers, an assumption), and the
  evaporator coats them by itself, with 6.4 times the capacity the cell needs (`design/substrate/out/throughput.md`).
  The robot time the evaporator takes (9.7 h a week by that file) is not checked against the cell's transfers here.
- **Gas:** use a run comes from the recipe's flows and the cool step (Ar 63 L, H2 7.2 L, C2H4 1.4 L). Cylinders
  follow safety option B (a small 60 ft³ H2 cylinder, a quarter-size C2H4 cylinder, two Ar size 300 in
  parallel). Each morning a person checks whether every cylinder will last to the next staffed morning and changes
  any that won't. A change blocks the cell for about an hour, including the automated leak test.
- **Faults:** 19 failure modes in [`data/failure_modes.csv`](data/failure_modes.csv). Each happens per transfer,
  per run, per hour at temperature, per hour of operation or per calendar hour. For each one the table gives
  whether it stops the run in progress and how often the cell clears it by itself. It also gives the repair time,
  the part, the part's lead time and the spares on the shelf. Indenter faults leave a backlog of untested forests
  instead of stopping growth.
- **Maintenance:** 20 planned tasks in [`data/maintenance.csv`](data/maintenance.csv), from vendor intervals where
  they exist (UR inspection plan, MiR250 periodic tasks, Agilent tip seals, Alicat recalibration, detector
  calibration). Tasks that stop the cell happen only in staffed hours. An automated self-test runs every 24 h
  (REQ-920), and a leak test runs before every unattended stretch and after any gas change (REQ-907).
- **Runs:** 200 simulated years per case ([`model/run_all.py`](model/run_all.py)), with the same random numbers
  across cases so the differences between cases are not noise.

## The sample hotel

| Stretch with no one there | Times in 2028 | Longest | Runs in it at 65.3 min | Pockets needed |
|---|---|---|---|---|
| a night (4:30 pm to 8:30 am) | 196 | 16 h | 15 | 17 |
| a weekend | 44 | 64 h | 59 | 61 |
| a three-day weekend | 6 | 88 h | 81 | 83 |
| a four-day break (Thanksgiving, Christmas, New Year's) | 3 | 112 h | 103 | 105 |

Pockets needed = runs in the stretch plus the two carriers that are out at the growth tray and the indenter
([`out/hotel.md`](out/hotel.md)). BYU has no campus closure between Christmas and New Year's, so the longest stretch
is four days.

**Proposed (DEC-960 and DEC-964, agent-proposed): 72 pockets, as three copies of today's 24-pocket plate (R9) side
by side along the west bench.** That is 1,330 mm along the bench and 334 mm toward the robot, against today's
430 x 334 mm, so the robot reaches no deeper into the bench. Centered where today's plate sits, it spans 2,535 to
3,865 mm along the bench: 135 mm clear of the microscope and of the bench's end
([`figures/out/hotel_footprint.png`](figures/out/hotel_footprint.png)). The robot has to reach 665 mm either side of
the middle, or dock once per plate. One plate of 4 x 18 pockets would be 1,222 x 334 mm; two rows of two plates
(96 pockets) would be 880 x 688 mm, twice as deep. The layout run places it; this folder doesn't change the CAD.
A 72-pocket hotel needs 146 carriers
(two full sets plus two in process: one set in the hotel while the other is unloaded and reloaded at the bench).
At R8's $40 to $120 each, that is $5,840 to $17,520, against 24 carriers in the BOM today.

Why 72 and not more: in the simulation, 72 pockets give 5,854 forests a year and 96 give 5,885; beyond 96 there is
no gain ([`figures/out/hotel_sweep.png`](figures/out/hotel_sweep.png)). The three-day weekends and four-day breaks
can still empty a 72-pocket hotel. There are only nine of them, though, and a fault in that time stops the cell
anyway. A 72-pocket hotel was empty 45 h of the year on average, against 1,632 h for today's 24.

## People: every step that needs one

[`data/manual_steps.csv`](data/manual_steps.csv) lists the 24 manual steps with how often, how long and what skill.
[`out/people.md`](out/people.md) joins them to the hours the simulated year needed. For the proposed case:

| Step | Hours a year | Skill |
|---|---|---|
| Make catalyst coupons in the cleanroom (H05) | 313 | operator trained for the cleanroom |
| Carrier prep at the bench: forest to archive box, clean, new coupon (H04) | 199 | operator |
| Review the runs and approve the next campaign (H02) | 124 | researcher |
| Restock the hotel (H03) | 89 | operator |
| Cell clean-out every 300 runs (H11) | 56 | technician |
| Gas cylinder changes (H06): hydrogen about every 10 days, argon about every 9 | 50 | trained operator (gas) |
| Outside users' first campaigns (H22, not simulated) | 48 | researcher |
| Morning check (H01) | 42 | operator |
| Recover from a fault (H07) and replace a failed part (H08) | 50 | operator to technician |
| Training (H21, not simulated) | 32 | everyone |
| Everything else: robot care, detector bump tests and calibration, MFC recalibration, load cell calibration, supplies, waste, software | 100 | mixed |
| **Total** | **1,104 h a year, 21.1 h a week** | |

That is about half of one full-time person, spread over students and staff, and all of it falls between 8 am and
5 pm on weekdays. Making coupons is the biggest single job. With one batch a make day instead of two, the cell
runs out of coupons and the year drops to 4,882 forests. With the substrate run's in-cell evaporator, the coupon
work becomes cutting bare wafers and filling deposition carriers: 121 h a year, and 17.4 h a week in all.

Two staffing gaps to plan for: students have no classes from Dec 17, 2027 to Jan 4, 2028 (19 days), so staff must
cover the morning rounds then. And faults that need a gas-trained person (interlock trips, cylinder changes) need
someone trained on site every staffed day.

## Reliability and maintenance

Downtime by cause in the proposed case (mean hours a year, including the wait for a person and for a part):

| Fault | Source of the rate | Hours a year |
|---|---|---|
| F01 failed pick or place (0.2 % of transfers, half cleared by a retry) | assumption (REQ-701 asks for 200 transfers in a row) | 317 |
| F06 interlock trip that needs a manual reset (every 720 h) | assumption | 191 |
| F05 control software hang (every 240 h, 70 % cleared by the watchdog) | assumption | 159 |
| F02 MiR250 docking or navigation fault (0.4 % of runs, 60 % cleared) | assumption | 158 |
| F16 carrier broken at a transfer (0.05 % of transfers) | assumption | 157 |
| F11 scroll pump failure (30,000 h, no spare, 7 to 30 days) | assumption | 146 |
| F03 UR12e protective stop that needs a reset | assumption | 118 |
| F04 UR12e joint or controller failure (35,000 h, 10 to 30 days for the part) | third-party paraphrase of UR's joint rating | 102 |
| F12 in-situ camera failure (no spare, 1 to 30 days) | assumption | 78 |
| F08 substrate heater failure (5,000 h at temperature, one spare, 42 to 98 days to reorder) | half of HeatWave's ">10,000 h" in UHV | 74 |

The rest add 100 h together. About 1.3 % of runs end in a fault that needs a person. For comparison, Burger et
al. 2020 discarded 1.6 % of runs in an 8-day campaign and reached 0.5 % per sample after debugging. A-Lab logged
exceptions on 3.9 % of samples over a year and a half. ARES ran up to 25 experiments without intervention.

Planned maintenance takes 204 h of cell time a year, most of it the cell clean-out (every 300 runs, 6 h each,
assumed) and thermocouple replacement (every 1,000 h at temperature, assumed: we found no drift data for Type K in
hydrogen or ethylene). The automated self-tests and leak tests take another 129 h.

## Costs, by category

Mean of the simulated years. The low and high columns use each line's low and high price.
[`out/costs.md`](out/costs.md) has every line with its quantity and source.

| Category | Per year | Per tested forest | Biggest lines |
|---|---|---|---|
| consumables bought | $24,033 to $46,200 | $4.11 to $7.89 | wafers, lab supplies, H2 and Ar cylinders |
| consumables made in-house | $12,204 to $33,780 | $2.08 to $5.77 | evaporator time for the catalyst films (placeholder rate) |
| labor | $22,712 to $31,460 | $3.88 to $5.37 | students' hours (coupons, carrier prep, restocking); staff for gas work and repairs |
| maintenance parts and service | $9,476 to $22,708 | $1.62 to $3.88 | heater, MFC recalibration, load cells, clean-out gaskets |
| utilities | $2,115 to $3,987 | $0.36 to $0.68 | make-up air, electricity |
| **total** | **$70,540 to $138,135** | **$12.05 to $23.59** | |
| total without utilities | $68,425 to $134,148 | $11.69 to $22.91 | |

- **Bought:** wafers with 100 nm thermal oxide ($26.62 to $47.48 each, 12 coupons a wafer) are the largest line.
  Gas is small: 36 small H2 cylinders, 41 Ar cylinders and 3 ethylene cylinders a year, about $7,000 to $11,000
  with rental and Chemistry Stores' order fee.
- **Made in-house:** the catalyst films. BYU's cleanroom rate is not published; $30 to $80 an hour for 3 h a batch
  is an assumption. The labor to make them is in the labor line. With the substrate run's in-cell evaporator the
  made-in-house line uses that run's numbers instead (cutting $0 to $2.49 and sources $0.10 to $0.40 a coupon, bare
  wafers at $23 bought): $604 to $17,452 a year, and $49,598 to $100,951 in all ($8 to $17 a tested forest). That excludes the
  evaporator's capital and upkeep, which its BOM will carry.
- **Labor:** students at $13.60 to $17.75 an hour do most of it. Gas work and repairs are costed at staff technician
  rates with 48.5 % benefits. These are costs if the project pays for the hours; a student already on the project
  would carry them in their time.
- **Maintenance parts and service:** the simulated repairs and planned tasks, priced at each part's range. The
  largest are heater replacements, the yearly recalibration of the six MFCs, load cells after punch crashes and
  the cell clean-outs.
- **Utilities** may fall to BYU: about 9,300 kWh a year and the make-up air.

One-time costs not in the yearly figures: the spares on the shelf ($5,201 to $8,921: a heater, an MFC, a load cell, a wrist
camera, a Raspberry Pi 5 and two thermocouples), the extra hotel plates (two more R9, $600 to $2,000 at R9's shop
estimate) and the extra carriers above.

## What changes the number

Each row changes one input of the proposed case (5,854 forests a year).

| Change | Tested forests a year (mean) | 9 years in 10 | Change from 5,854 |
|---|---|---|---|
| faults 3 times as often (A-Lab-like) | 3,998 | 3,083 to 4,746 | -1,857 |
| faults twice as often | 4,752 | 3,776 to 5,464 | -1,102 |
| one coupon batch a make day | 4,882 | 4,617 to 4,975 | -972 |
| +10 min a run (REQ-306 leak check) | 5,177 | 4,607 to 5,584 | -677 |
| no spare heater on the shelf | 5,200 | 3,856 to 6,244 | -655 |
| cycle: pick at 50 C (71.4 min) | 5,420 | 4,789 to 5,840 | -435 |
| heater lasts 2,000 h hot | 5,561 | 4,372 to 6,295 | -294 |
| maintenance twice as often | 5,698 | 5,092 to 6,156 | -157 |
| BYU 2009's highest H2 and C2H4 flows | 5,839 | 5,209 to 6,316 | -16 |
| people respond in 5 to 15 min | 5,867 | 5,174 to 6,351 | +13 |
| liquid argon dewar | 5,877 | 5,198 to 6,353 | +23 |
| hydrogen generator (no H2 cylinders) | 5,883 | 5,198 to 6,362 | +28 |
| heater lasts 10,000 h hot | 5,894 | 5,317 to 6,307 | +40 |
| maintenance half as often | 5,930 | 5,295 to 6,402 | +76 |
| on-call person resets faults remotely | 6,141 | 5,402 to 6,574 | +286 |
| faults half as often | 6,471 | 5,916 to 6,780 | +616 |
| cycle: pick at 100 C (51.8 min) | 7,129 | 6,318 to 7,726 | +1,275 |
| no faults at all | 7,217 | 7,160 to 7,252 | +1,362 |

What these say: the heater's life matters less than having a spare, because a heater that fails with no spare
stops the cell for 6 to 14 weeks. An on-call person who can reset some faults over the network wins back about
300 forests, since many faults (dropped carriers, interlock trips) still need hands. How often faults happen
matters most, and the fault rates are mostly assumptions.

## What needs Sterling or Rob

1. **Unattended runs.** The 5,900 needs BYU EHS to allow nights and weekends with hydrogen and ethylene and no one
   present (RISK-953, RISK-801). Without it: 1,600 forests a year.
2. **The hotel size.** 72 pockets as three copies of today's plate (DEC-960) and 146 carriers. The layout run
   places it.
3. **A spare heater on the shelf** (DEC-962) and the lead time question for the HeatWave heater (42 to 98 days). Its
   life in 1 atm of H2 and C2H4 is unknown; POC-302 should measure it (RISK-961).
4. **MiR250 design life:** MiR states "5 years or 20,000 hours, whichever comes first". Powered all year, the cell
   uses 20,000 h in about 2.3 years. Worth asking MiR which hours count and budgeting a replacement or overhaul
   (RISK-962).
5. **Thermocouples above 920 °C:** ASTM E608 suggests 920 °C as the upper limit for 1.5 mm Type K probes, and
   REQ-301 asks for 950 °C. Consider Type N or a larger sheath for the high end (RISK-964).
6. **Coupon supply and people over breaks:** about 6 h a week in the cleanroom, by someone trained for it, and staff
   coverage over the students' 19-day winter break (RISK-963).
7. **Hydrogen cylinder changes about every 10 days** with the small cylinder of safety option B. A hydrogen
   generator (option C) removes them but changes the year by only about 30 forests.
8. **The fault rates.** Most are assumptions. The first months of operation should log every fault so this model
   can be refit (REQ-941 already logs downtime).
9. **Where the catalyst films are made.** DEC-304 says BYU's cleanroom; the substrate run proposes an evaporator in
   the cell. The year's forests are the same either way. The difference is about 192 person-hours a year of
   cleanroom work and the evaporator's capital, which the substrate run's BOM will price.

## Files

| Path | What |
|---|---|
| [`data/`](data/) | every input: calendar, params, failure modes, maintenance, manual steps, labor rates, consumables |
| [`model/des.py`](model/des.py) | the one-year simulation of the cell |
| [`model/staffing.py`](model/staffing.py) | the staffed-hours calendar |
| [`model/run_all.py`](model/run_all.py) | the cases, the hotel sweep and the sensitivities; writes `out/results.json` |
| [`model/hotel.py`](model/hotel.py) | hotel sizing from the calendar; writes `out/hotel.md` |
| [`model/costs.py`](model/costs.py) | costs by category; writes `out/costs.md` |
| [`model/report.py`](model/report.py) | person-hours by manual step; writes `out/people.md` |
| [`model/summary.py`](model/summary.py) | the headline numbers; writes `out/summary.json` |
| [`figures/`](figures/) | figures, the forests-a-year card and the two v4 clips (see [`V4-HANDOFF.md`](V4-HANDOFF.md)) |
| [`sources.md`](sources.md) | every source, with quotes and URLs |

To rerun everything (about 8 min on the runner's four CPUs):

```bash
pip install simpy numpy pyyaml matplotlib pillow   # ffmpeg for the clips
python operations/model/hotel.py
python operations/model/run_all.py --n 200
python operations/model/costs.py
python operations/model/report.py
python operations/model/summary.py
python operations/figures/make_figures.py
python operations/figures/cards_and_clips.py
```
