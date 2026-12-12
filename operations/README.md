# Operations: forests a year, people, uptime and cost

This folder answers Sterling's comments on narrated video v3 (YouTube 9ttOTTqbNMw at 8:31, 8:55 and 10:26). It
covers each step that needs a person and when people are there, the cell's reliability and maintenance, the size
of the sample hotel, and the cost of a year, with bought and in-house consumables kept apart. Everything here is
a model: a one-year discrete-event simulation (SimPy) of the cell on BYU's staffed calendar. Every input is in
[`data/`](data/) with its source, except the planned maintenance schedule, which is ping E's
[`tools/maintenance.csv`](../tools/maintenance.csv), read as it stands. The quotes and URLs are in
[`sources.md`](sources.md). Numbers marked *assumption* there have no source yet.

## The answer

| Case | Tested forests a year (mean) | 9 years in 10 (P5 to P95) | Person-hours a week | Cost a year | Cost per tested forest |
|---|---|---|---|---|---|
| **72-pocket hotel, nights and weekends unattended (proposed)** | **5,661** | **4,989 to 6,110** | **24.5** | **$74k to $139k** | **$13 to $25** |
| 24-pocket hotel as drawn, nights and weekends unattended | 4,576 | 4,101 to 4,886 | 21.9 | $64k to $119k | $14 to $26 |
| 72-pocket hotel with the substrate run's in-cell evaporator (15 mm coupons) | 5,661 | 4,989 to 6,110 | 20.9 | $53k to $103k | $9 to $18 |
| 72-pocket hotel, weeknights only (no weekend runs) | 3,685 | 3,291 to 3,916 | 19.8 | $57k to $105k | $15 to $29 |
| Attended hours only (8 am to 5 pm on staffed days) | 1,434 | 1,300 to 1,507 | 14.1 | $36k to $64k | $25 to $45 |

**v3 said 4,000 to 5,600 forests a year. Use about 5,700 instead (5,000 to 6,100 in 9 years of 10).** That
number needs two things: a hotel that holds a weekend's coupons (72 pockets; today's has 24) and BYU's approval
to run nights and weekends with no one present (RISK-953). Without that approval it is about 1,400, a quarter
as many.

**The limiting factor is a fault at night or over a weekend.** About 1.3 % of runs (75 a year) end in a fault that
needs a person: a dropped carrier, an interlock trip, a software hang the watchdog can't clear, a docking fault.
When that happens after 5 pm the cell sits until the next morning's round. That costs 1,150 h a year, about
1,000 runs. Next come planned maintenance, self-tests and cylinder changes (593 h together, 366 h of it ping E's
maintenance schedule, led by the quartz tube swap every 50 runs), then waits for parts that have no spare on the
shelf (375 h, mostly the scroll pump and a UR12e joint). With no faults at all, the same cell would test 7,032
forests; with faults three times as often (A-Lab's rate), 3,851.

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
  any that won't. A change takes 75 min for hydrogen or ethylene and 45 min for argon (ping E's MT-40 and MT-31),
  then the automated leak test.
- **Faults:** 19 failure modes in [`data/failure_modes.csv`](data/failure_modes.csv). Each happens per transfer,
  per run, per hour at temperature, per hour of operation or per calendar hour. For each one the table gives
  whether it stops the run in progress and how often the cell clears it by itself. It also gives the repair time,
  the part, the part's lead time and the spares on the shelf. Indenter faults leave a backlog of untested forests
  instead of stopping growth.
- **Maintenance:** ping E's schedule ([`tools/maintenance.csv`](../tools/maintenance.csv), MT-01 to MT-58), read
  directly for its intervals, person-hours and outside-service prices. [`data/maintenance_ops.csv`](data/maintenance_ops.csv)
  adds only what operations decides, with a reason on each row: whether the task stops the cell and for how long
  (a task that opens the cell adds 45 to 60 min of pump-down and a leak test, an assumption), the skill, the manual
  step, the parts per task, and three intervals of its own (tip seals every 913 days, from Agilent's brochure; one
  thermocouple replacement per 2,500 runs, ping E's yearly figure scaled by runs; and the calendar for the two
  tasks ping E ties to events). Of the 58 tasks, 53 are simulated. MT-01 takes no time, MT-31, MT-32 and MT-40
  are part of other steps, and MT-46 never comes due. Three tasks of operations' own (software and backups,
  inventory, waste) are added. A task that stops the cell waits for staffed hours, so one that comes due on a
  weekend is done on Monday morning (the quartz tube's 50 runs become 60 or more). An automated self-test runs
  every 24 h (REQ-920), and a leak test runs before every unattended stretch and after any gas change (REQ-907).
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

Why 72 and not more: in the simulation, 72 pockets give 5,661 forests a year and 96 give 5,695; beyond 96 there is
no gain ([`figures/out/hotel_sweep.png`](figures/out/hotel_sweep.png)). The three-day weekends and four-day breaks
can still empty a 72-pocket hotel. There are only nine of them, though, and a fault in that time stops the cell
anyway. A 72-pocket hotel was empty 47 h of the year on average, against 1,634 h for today's 24.

## People: every step that needs one

[`data/manual_steps.csv`](data/manual_steps.csv) lists the 25 manual steps with how often, how long and what skill.
[`out/people.md`](out/people.md) joins them to the hours the simulated year needed. For the proposed case:

| Step | Hours a year | Skill |
|---|---|---|
| Make catalyst coupons in the cleanroom (H05) | 303 | operator trained for the cleanroom |
| Carrier prep at the bench: forest to archive box, clean, new coupon; the weekly carrier bake (H04, MT-14) | 218 | operator |
| Review the runs and approve the next campaign (H02) | 124 | researcher |
| Cell cleaning: quartz tube swap every 50 runs, viewport every 250, in-situ windows, heater inspection (H11) | 120 | operator; technician for the heater |
| Restock the hotel (H03) | 87 | operator |
| Gas cylinder changes (H06): hydrogen about every 10 days, argon about every 9 | 76 | trained operator (gas) |
| Robot care: UR12e, Hand-E, MiR250 and cameras (H15) | 50 | operator; technician twice a year |
| Recover from a fault (H07) and replace a failed part (H08) | 49 | operator to technician |
| Outside users' first campaigns (H22, not simulated) | 48 | researcher |
| Morning check (H01) | 42 | operator |
| Training (H21, not simulated) | 32 | everyone |
| Everything else: safety-chain checks (H25), detector bump tests and calibration, thermocouples, vacuum and gas train, MFC recalibration, load cells, supplies, waste, software | 131 | mixed |
| **Total** | **1,280 h a year, 24.5 h a week** | |

That is about 0.6 of a full-time person, spread over students and staff, and all of it falls between 8 am and
5 pm on weekdays. Making coupons is the biggest single job. With one batch a make day instead of two, the cell
runs out of coupons and the year drops to 4,873 forests. With the substrate run's in-cell evaporator, the coupon
work becomes cutting bare wafers and filling deposition carriers: 117 h a year, and 20.9 h a week in all.

Ping E's schedule, simulated at this cell's 5,750 runs and 77 cylinder changes a year, takes 361 person-hours
(285 h of tasks and 76 h of cylinder changes). Ping E's own count is 268 h at 2,500 runs and 371 h at 6,250, so
the two agree.

Two staffing gaps to plan for: students have no classes from Dec 17, 2027 to Jan 4, 2028 (19 days), so staff must
cover the morning rounds then. And faults that need a gas-trained person (interlock trips, cylinder changes) need
someone trained on site every staffed day.

## Reliability and maintenance

Downtime by cause in the proposed case (mean hours a year, including the wait for a person and for a part):

| Fault | Source of the rate | Hours a year |
|---|---|---|
| F01 failed pick or place (0.2 % of transfers, half cleared by a retry) | assumption (REQ-701 asks for 200 transfers in a row) | 318 |
| F06 interlock trip that needs a manual reset (every 720 h) | assumption | 191 |
| F02 MiR250 docking or navigation fault (0.4 % of runs, 60 % cleared) | assumption | 164 |
| F05 control software hang (every 240 h, 70 % cleared by the watchdog) | assumption | 162 |
| F16 carrier broken at a transfer (0.05 % of transfers) | assumption | 158 |
| F11 scroll pump failure (30,000 h, no spare, 7 to 30 days) | assumption | 146 |
| F03 UR12e protective stop that needs a reset | assumption | 116 |
| F04 UR12e joint or controller failure (35,000 h, 10 to 30 days for the part) | third-party paraphrase of UR's joint rating | 102 |
| F12 in-situ camera failure (no spare, 1 to 30 days) | assumption | 78 |
| F08 substrate heater failure (5,000 h at temperature, one spare, 42 to 98 days to reorder) | half of HeatWave's ">10,000 h" in UHV | 73 |

The rest add 108 h together. About 1.3 % of runs end in a fault that needs a person. For comparison, Burger et
al. 2020 discarded 1.6 % of runs in an 8-day campaign and reached 0.5 % per sample after debugging. A-Lab logged
exceptions on 3.9 % of samples over a year and a half. ARES ran up to 25 experiments without intervention.

Planned maintenance takes 366 h of cell time a year. Most of it is the growth design's quartz preheat tube swap
every 50 runs (MT-13: 90 swaps, 136 h) and the cell viewport swap every 250 runs (MT-15: 22 swaps, 49 h). Each
opens the cell, so a pump-down and a leak test follow. Ping E's other 51 tasks add about 180 h, none of them large.
The automated self-tests and leak tests take another 147 h. Before ping E's schedule landed, this folder's own
20-task list gave 204 h and 5,854 forests a year. The tube and viewport swaps and the safety-chain checks in ping
E's list cost about 190 forests a year.

## Costs, by category

Mean of the simulated years. The low and high columns use each line's low and high price.
[`out/costs.md`](out/costs.md) has every line with its quantity and source.

| Category | Per year | Per tested forest | Biggest lines |
|---|---|---|---|
| consumables bought | $22,969 to $44,182 | $4.06 to $7.81 | wafers, lab supplies, H2 and Ar cylinders |
| consumables made in-house | $11,802 to $32,669 | $2.09 to $5.77 | evaporator time for the catalyst films (placeholder rate) |
| labor | $25,932 to $36,189 | $4.58 to $6.39 | students' hours (coupons, carrier prep, restocking, cell cleaning); staff for gas work and repairs |
| maintenance parts and service | $10,747 to $22,265 | $1.90 to $3.93 | repair parts (heater, load cells), MFC recalibration, MiR250 wheels, filters |
| utilities | $2,109 to $3,973 | $0.37 to $0.70 | make-up air, electricity |
| **total** | **$73,559 to $139,277** | **$13.00 to $24.60** | |
| total without utilities | $71,451 to $135,305 | $12.62 to $23.90 | |

- **Bought:** wafers with 100 nm thermal oxide ($26.62 to $47.48 each, 12 coupons a wafer) are the largest line.
  Gas is small: 35 small H2 cylinders, 40 Ar cylinders and 3 ethylene cylinders a year, about $6,400 to $11,000
  with rental and Chemistry Stores' order fee. The detectors' bump-test gas is costed in ping E's supplies list.
- **Made in-house:** the catalyst films. BYU's cleanroom rate is not published; $30 to $80 an hour for 3 h a batch
  is an assumption. The labor to make them is in the labor line. With the substrate run's in-cell evaporator the
  made-in-house line uses that run's numbers instead (cutting $0 to $2.49 and sources $0.10 to $0.40 a coupon, bare
  wafers at $23 bought): $585 to $16,901 a year, and $53,318 to $103,350 in all ($9 to $18 a tested forest). That excludes the
  evaporator's capital and upkeep, which its BOM will carry.
- **Labor:** students at $13.60 to $17.75 an hour do most of it. Gas work and repairs are costed at staff technician
  rates with 48.5 % benefits. These are costs if the project pays for the hours; a student already on the project
  would carry them in their time.
- **Maintenance parts and service,** in three lines that don't overlap. Repair parts for the simulated failures:
  $5,752 to $12,249, mostly heaters and load cells after punch crashes. Planned maintenance at the simulated task
  counts: $4,203 to $8,748. That covers the per-task parts in `data/maintenance_ops.csv` (ring sets, filters,
  MiR250 wheels, tip seals, gaskets) and ping E's outside services (the MFC recalibration is the largest). The rest
  of ping E's supplies list, as one yearly line: $793 to $1,268 (wipes, gloves, IPA, bump-test gas, leak detector).
- **Utilities** may fall to BYU: about 9,300 kWh a year and the make-up air.

One-time costs not in the yearly figures: the spares on the shelf ($6,025 to $9,361: a heater, an MFC, a load cell, a wrist
camera and a Raspberry Pi 5 from this folder; the spare thermocouples, the spare viewport and the aluminum wire from
ping E's list), the extra hotel plates (two more R9, $600 to $2,000 at R9's shop estimate) and the extra carriers
above.

## What changes the number

Each row changes one input of the proposed case (5,661 forests a year).

| Change | Tested forests a year (mean) | 9 years in 10 | Change from 5,661 |
|---|---|---|---|
| faults 3 times as often (A-Lab-like) | 3,851 | 2,972 to 4,643 | -1,810 |
| faults twice as often | 4,613 | 3,646 to 5,322 | -1,048 |
| one coupon batch a make day | 4,873 | 4,583 to 4,973 | -788 |
| +10 min a run (REQ-306 leak check) | 5,026 | 4,458 to 5,439 | -635 |
| no spare heater on the shelf | 5,027 | 3,716 to 6,053 | -634 |
| cycle: pick at 50 C (71.4 min) | 5,235 | 4,676 to 5,661 | -426 |
| heater lasts 2,000 h hot | 5,395 | 4,273 to 6,075 | -266 |
| maintenance twice as often | 5,424 | 4,777 to 5,885 | -238 |
| MFCs away 2 weeks a year (no loaners) | 5,451 | 4,836 to 5,912 | -210 |
| BYU 2009's highest H2 and C2H4 flows | 5,635 | 4,995 to 6,069 | -26 |
| people respond in 5 to 15 min | 5,673 | 4,998 to 6,128 | +12 |
| liquid argon dewar | 5,693 | 5,055 to 6,127 | +32 |
| heater lasts 10,000 h hot | 5,705 | 5,064 to 6,135 | +44 |
| hydrogen generator (no H2 cylinders) | 5,710 | 5,058 to 6,200 | +49 |
| quartz tube swapped every 100 runs, not 50 | 5,727 | 5,057 to 6,200 | +66 |
| maintenance half as often | 5,836 | 5,170 to 6,294 | +175 |
| on-call person resets faults remotely | 5,949 | 5,250 to 6,384 | +288 |
| faults half as often | 6,289 | 5,760 to 6,621 | +628 |
| cycle: pick at 100 C (51.8 min) | 6,875 | 6,068 to 7,383 | +1,214 |
| no faults at all | 7,032 | 6,987 to 7,047 | +1,371 |

What these say: the heater's life matters less than having a spare, because a heater that fails with no spare
stops the cell for 6 to 14 weeks. An on-call person who can reset some faults over the network wins back about
290 forests, since many faults (dropped carriers, interlock trips) still need hands. How often faults happen
matters most, and the fault rates are mostly assumptions. Two rows come from ping E's schedule: sending the six
MFCs to Alicat for two weeks with no loaners costs about 210 forests, and swapping the quartz tube every 100 runs
instead of 50 wins back about 70.

## What needs Sterling or Rob

1. **Unattended runs.** The 5,700 needs BYU EHS to allow nights and weekends with hydrogen and ethylene and no one
   present (RISK-953, RISK-801). Without it: 1,400 forests a year.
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
   generator (option C) removes them but changes the year by only about 50 forests.
8. **The fault rates.** Most are assumptions. The first months of operation should log every fault so this model
   can be refit (REQ-941 already logs downtime).
9. **Where the catalyst films are made.** DEC-304 says BYU's cleanroom; the substrate run proposes an evaporator in
   the cell. The year's forests are the same either way. The difference is about 186 person-hours a year of
   cleanroom work and the evaporator's capital, which the substrate run's BOM will price.
10. **MFC recalibration loaners** (RISK-965). Ping E's MT-07 notes that the process stops while the six MFCs are at
    Alicat unless spares are borrowed. The model assumes loaners; two weeks without them costs about 210 forests a
    year. Worth asking Alicat whether it lends or advance-exchanges units; the spares kit holds only one MFC.
11. **The quartz tube swap every 50 runs** (growth design review, MT-13) is now the largest planned task: about 90
    swaps and 136 h of cell time a year, each needing a person and a baked spare tube. If the POC runs show carbon
    builds up more slowly, a longer interval helps (100 runs: about 70 more forests a year).

## Files

| Path | What |
|---|---|
| [`data/`](data/) | every input: calendar, params, failure modes, the maintenance overlay on ping E's schedule, manual steps, labor rates, consumables |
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
