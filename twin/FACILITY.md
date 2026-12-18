# The twin's facility: a discrete-event model of the CNT lab (twin child 1)

**Status (2026-12-12):** modeled and run: 16 seeds a case with the stub truth and the random policy, checked
against the operations model. Waiting for child 2's truth and child 4's policies. **Revision:** not released.

`twin/facility.py` runs the autonomous CNT instrument, or a conventional lab, for 1 to 10 years. It models the
stations, the robot, the people and their calendar, faults and maintenance, coupons and gas. The truth and the
policy plug in through [`INTERFACES.md`](INTERFACES.md) (v0.2). Every step is an event with its consumption, so
child 3 can price a campaign and child 6 can compare and animate one. The engine is the CNT counterpart of byu-vcl's
`vertical-lab/twin/facility.py` and `campaign.py`; [`PORTING.md`](PORTING.md) lists what changed and what was left
out. Its inputs are the operations model on PR 70 (`operations/`), read as they stand, and the design runs it cites.

```bash
python -m pytest twin/tests -q                                    # smoke test: 1 year, 2 seeds, under a minute
python -m twin.campaign --case proposed --policy random --seed 0 --years 1
python -m twin.calendar                                           # BYU holidays against the operations table
```

### How to regenerate

From a clean checkout (the results here were made with Python 3.12.16, numpy 2.5.5, scipy 1.18.1, simpy 4.1.2
and matplotlib 3.11.2; child 5's `twin/requirements.txt` pins the same packages for Python 3.14):

```bash
python -m twin.throughput run --procs 4 && python -m twin.throughput decade --procs 4   # about 30 min on 4 cores
python -m twin.throughput report                     # out/throughput/summary.json and summary.md
python twin/figures/make_figures.py                  # figures/out/*.png and *.json (refuses a figure failing its checks)
python -m twin.records                               # out/records/: child 3's per-event records, daily ledgers
python -m twin.battery                               # out/battery/: the robot's battery through a year of its events
```

A rerun skips rows already in `out/throughput/rows_*.jsonl`; delete them to start over. The rows here were all made
at `6b2c45d`. That rerun matched 204 of 208 rows from earlier runs bit for bit. The other 4 differ only in the year
one part (F11) is booked, a change the single event path made before the rerun. Runs under three `PYTHONHASHSEED`
values agree, so nothing depends on set or dict order. Every row carries its seed record (master seed, stream ids, package versions and the commit, marked `+uncommitted` if the engine's code or
inputs had uncommitted edits). Each output folder has a `MANIFEST.json` from
`.claude/skills/provenance/scripts/manifest.py`.

### Checks that must pass

```bash
python -m pytest twin/tests -q
python .claude/skills/provenance/scripts/manifest.py check twin/out/throughput
python .claude/skills/provenance/scripts/manifest.py check twin/figures/out
python .claude/skills/provenance/scripts/manifest.py check twin/out/records
```

## Files

| Path | What it is | Made by |
|---|---|---|
| `INTERFACES.md` | The contract the six twin modules pin to (v0.2) | hand + agent |
| `facility.py` | The engine: stations, robot, people, calendar, faults, maintenance, coupons, gas, the ledger | hand + agent |
| `campaign.py` | One campaign (`run_one`), the facility cases (`CASES`), stub policies, the seed record | hand + agent |
| `calendar.py` | BYU's staffed calendar and holidays for any year | hand + agent |
| `stubs.py` | Stub truth (wraps `simulation/campaign/virtual_lab.py`) and stub policies | hand + agent |
| `records.py` | Child 3's per-event records and a per-day ledger table | hand + agent |
| `throughput.py` | The 16-seed grid, the decade runs, `summary.json` and `summary.md` | hand + agent |
| `battery.py` | Replays the robot's battery through a year of its events | hand + agent |
| `figures/make_figures.py` | The four figures, their JSON and `SOURCES.md` | hand + agent |
| `tests/test_smoke.py` | Smoke and regression tests (one year, two seeds in under a minute) | hand + agent |
| `out/throughput/`, `out/records/`, `out/battery/`, `figures/out/` | Generated; each has a `MANIFEST.json` | the scripts above |

## What it models

| Part | How | Source |
|---|---|---|
| Growth cell (1 or 2) | Load 2 min, purge 3, heat at 150 °C/min plus 1 min, reduce 5, the recipe's growth time, cool to 60 °C (37.45 min from 750 °C, scaled by Newton cooling), unload 2; 65.3 min at 750 °C and 10 min of growth. Each run adds 0 to 9.5 % to the purge, heat, reduce and cool | Run 5's S8 cycle with run 1's cool-down (simulation wave); `operations/data/params.yaml` |
| Gas | Each recipe's own flows for the growth step, plus the fixed purge, heat, reduce, cool and viewport flows. Cylinders are checked at each staffed round (1.3 margin) and changed by a trained person | `operations/model/params.py` |
| Sample hotel | 72 pockets (3 plates of 24) and 2 carriers in process, restocked at the 8:30 and 16:30 rounds | DEC-960, DEC-964; operations model |
| Coupons | Cleanroom lots of 48 (4 wafers of 12) on Tuesdays and Thursdays, a request snapping to the nearest lot in the hotel; or the in-cell evaporator coating 7 coupons and a witness in 71 min with 26.5 min of robot time | DEC-304; `design/substrate/out/throughput.md` |
| Film | Fe scatters 4 % and Al₂O₃ 5 % (log-normal) around the target; the at-line ellipsometer reads them to 0.01 nm and 0.05 nm in 65 s with the robot | DEC-251; ping F (`metrology/README.md`) |
| Robot | UR12e on a MiR250: hotel to growth 122.1 s, growth to indenter 135.9 s, indenter to hotel 126.5 s, docking 72.2 s. It parks on its charger between runs; `battery.py` replays its battery afterwards (4.5 h of work from 100 % to 10 %, 40 min from 20 % to 80 %) | Ping A (`design/robotics/cell/out/checks.md`); `design/robotics/bom.csv` R1 (MiR's MC250 sheet) |
| Indenter | 15 min a forest with its recovery hold; 6 more for 100 cycles | DEC-524; POC-501 plan |
| Benchtop SEM (switch) | 10 min a forest, off in the proposed case | `metrology/sem-survey.md` |
| People | Counted, not limited. They answer a fault in 10 to 45 min in staffed hours, or on the next morning's round otherwise; each task is booked by skill and role | Operations model's response model |
| Calendar | 8 am to 5 pm, Monday to Friday, without BYU holidays, generated for any year | [BYU Holidays Policy](https://policy.byu.edu/view/holidays-policy), approved 14 March 2022, read 2026-12-12; matches the operations table on 19 of 19 days for 2027 to 2029 |
| Faults | 19 modes (per transfer, per run, per hour hot, per hour on the clock), each with its share cleared automatically, remote reset, repair time, spares and lead time | `operations/data/failure_modes.csv` |
| Maintenance | Planned tasks MT-01 onward, with the operations overlay | Ping E's `tools/maintenance.csv`; `operations/data/maintenance_ops.csv` |
| Self-tests | A 10 min self-test every 24 h; a 15 min leak test when the staffed day ends and after a cylinder change or other work on the gas side | Operations model |
| Readiness | No runs before the ready day, triangular between days 60 and 100 (mode 80), from its own seed stream | The lab's twin standard |
| Decision windows | A morning review at 8:30 (30 min); requests outside the person-approved envelope wait for a review at least 2 h later (26 h in the slow case); a weekly meeting on Friday at 13:00; the conventional lab picks recipes at 13:00 | byu-vcl round 5 `DECISIONS`; REQ-104, REQ-920 |
| Conventional lab | A person runs a hot-wall tube furnace in staffed hours: 3 runs a workday, done by 5 pm, 60 min of hands-on time each (load 15 min, heat 30, reduce 10, growth, cool 60, unload 10). Heights ex situ (20 min of a person, 0.25 h of the core facility's SEM). The forests the policy picks (half, in the stub) are indented at a weekly session on a shared nanoindenter (Thursday from 9 am, 0.75 h and 60 min of a person a forest) | Child 3's `CONV` mid values (`twin/econ.py`; Oliver et al. 2013: 2 to 4 runs a workday); furnace timing and the weekly session are ASSUMPTIONS (`facility.py` `CONVENTIONAL`) |

Each event carries its station, start and end, the person's role and task, and what it used: gas by species in
standard liters, coupons, carriers, indenter tips, target material, parts, robot minutes and energy. The `Ledger`
keeps the same uses per day for every key. `twin/records.py` turns the events into child 3's per-event records
(`twin/ECON.md`); samples are in [`out/records/`](out/records/).

Seeds: one master seed per campaign, split into fixed streams (facility 1, failures 2, readiness 3, truth 4,
policy 5, supply 6, torch 7, design 8; the same ids as child 5's `twin/seeding.py`). Each stream is made once and
never re-seeded. Each fault mode and maintenance task has its own sub-stream, and so do the lot films and the evaporator films, so turning the
SEM on, for example, doesn't reshuffle the heater's draws: its failures still come after the same hot hours. The seed
record is in every result.

## Results: 16 seeds a case, stub truth and random policy

From [`out/throughput/summary.md`](out/throughput/summary.md) (all rows in `out/throughput/rows_*.jsonl`).
"Tested a year" is per operating year, from the ready day to the horizon; "by year N" counts from day 0. The ready
day fell between days 63 and 97 (mean 84).

| Case | Tested a year (P5 to P95) | By year 1 | 2 | 5 | 10 | Busiest station | Cell lost most to | Person-h a week |
|---|---|---|---|---|---|---|---|---|
| **Proposed**: 1 cell, 72 pockets, cleanroom coupons, metrology, indenter | **5,443** (5,001 to 5,713) | 4,262 | 9,657 | 25,972 | 53,336 | growth, 74 % | a fault waiting for a person | 21.9 |
| In-cell evaporator coupons | 5,546 (5,195 to 5,825) | 4,310 | 9,858 | 26,462 | | growth, 75 % | a fault waiting for a person | 19.4 |
| Evaporator, benchtop SEM on every forest | 5,495 (5,234 to 5,707) | 4,326 | 9,896 | 26,220 | | growth, 74 % | a fault waiting for a person | 19.3 |
| Two cells, evaporator, 72 pockets | 10,086 (9,832 to 10,281) | 7,820 | 17,775 | 48,124 | | growth, 66 % | hotel empty (weekends) | 26.2 |
| Two cells, evaporator, 144 pockets | 11,039 (10,678 to 11,334) | 8,615 | 19,579 | 52,672 | | growth, 72 % | a shared fault holding both cells | 27.6 |
| 24-pocket hotel as drawn | 4,412 (4,167 to 4,630) | 3,457 | 7,839 | 21,053 | | growth, 61 % | hotel empty | 19.7 |
| Unattended on weeknights only | 3,513 (3,356 to 3,639) | 2,762 | 6,263 | 16,761 | | growth, 49 % | not allowed to run | 17.6 |
| Runs only in staffed hours | 1,389 (1,345 to 1,441) | 1,066 | 2,456 | 6,630 | | growth, 21 % | not allowed to run | 12.6 |
| Proposed, 70 % of requests outside the approved envelope | 1,044 (992 to 1,082) | 812 | 1,852 | 4,980 | | growth, 17 % | waiting for the sign-off | 11.8 |
| **Conventional lab** (half the forests tested; 740 grown a year) | **368** (358 to 376) | 282 | 655 | 1,755 | 3,624 | furnace, 19 % | closed (people's hours) | 27.1 |
| Operations model's own case (its recipe, ready on day 0; 1 year) | 5,773 (5,442 to 6,074) | 5,773 | | | | growth, 76 % | a fault waiting for a person | 23.7 |

![Tested forests a year by case](figures/out/throughput_cases.png)
![Cumulative tested forests over ten years](figures/out/cumulative.png)
![Where the proposed cell's hours go](figures/out/cell_hours.png)
![Station utilization, proposed case](figures/out/utilization.png)

What the runs show:

- **About 15 times the conventional lab.** One unattended cell tests about 5,400 forests a year against about 370.
  By year 5 that is about 26,000 against about 1,800, and by year 10 about 53,000 against about 3,600. Year 1 loses
  the 60 to 100 days before the facility is ready.
- **The engine agrees with the operations model.** Twin against `operations/out/summary.json`, in tested forests a
  year:
  - its own case: 5,773 against 5,661;
  - 24-pocket hotel: 4,412 against 4,576;
  - weeknights only: 3,513 against 3,685;
  - staffed hours only: 1,389 against 1,434.

  The proposed cell's hours split the same way as the operations model's 72-pocket case (twin against ops):
  - growing: 6,246 against 6,461;
  - a fault waiting for a person: 1,106 against 1,150;
  - waiting for a part: 462 against 375;
  - hotel empty: 34 against 47.
- **The growth cell is the bottleneck.** It is busy 74 % of the operating year; the indenter is busy 16 %, the robot
  8 % and the ellipsometer 2 %. Faults left until someone arrives cost the cell about 1,100 h a year, more than any
  other loss. The operations model's sensitivities (remote reset, fewer faults) apply here unchanged.
- **A second cell doubles throughput only with a bigger hotel.** With 72 pockets, two cells empty the hotel over
  weekends and lose about 1,350 cell-hours a year to it. In the operations model's sizing (`operations/out/hotel.md`),
  one cell's 64 h weekend needs 61 pockets, so two cells need about 120. With 144 pockets they test 11,039 a year,
  2.0 times one cell. The shared stations still have room: the indenter is busy 32 %, the robot 28 % and the
  evaporator 22 %.
- **In-line film measurement costs about 2 %.** On the cleanroom route the robot takes each coupon past the
  ellipsometer on its way to the cell (65 s plus a 30 s detour), so the cell waits about 1.6 min a run. Evaporator
  coupons are measured after coating, off the cell's path, which is why that case tests about 100 more a year. The
  robot is idle 92 % of the time, and all coupons of a lot share a film in this model. Measuring coupons between runs,
  or one coupon a lot, would recover it.
- **A policy must stay inside the approved envelope.** When about 70 % of requests fall outside it (T_s above
  800 °C, ethylene fraction above 0.4 or flow above 1,500 sccm, an illustrative envelope), each waits for the 8:30
  review. The cell then spends most of the year waiting for a sign-off and tests about 1,000 forests a year. Child
  4's policies read `budget["approved_box"]`.
- **Charging never holds the robot up.** Replayed through a year of the robot's own events, the MiR250's battery
  never falls below 97.5 % in the proposed case, 89 % with the evaporator and 86 % with two cells. It would have to
  stop for a charge only below 20 % ([`out/battery/battery.json`](out/battery/battery.json)), so the engine's
  robot needs no battery model.
- **People.** The proposed case takes about 23 person-hours an operating week (22 averaged over the 5 years, the
  months before the ready day included), against 24.5 in the operations model. The conventional lab takes about 27,
  nearly all of it the researcher's hands-on time.
- **Gas follows the recipes.** With random recipes the cell uses about 37 argon, 14 hydrogen, 3 ethylene and 2
  helium cylinders a year. The operations model's 72-pocket case gives 39.6 argon, 34.5 hydrogen and 2.5 ethylene,
  because it takes hydrogen and ethylene per run as the midpoint of a base and a high estimate (hydrogen 3 to 11.3 sL
  a run, `operations/model/params.py`). The twin uses each recipe's own flows: for the operations recipe that is 3 sL
  of hydrogen a run, or 11.6 hydrogen cylinders a year (`ops_check`).

## Placeholders and estimates

- **The stub truth and policy.** `twin/stubs.py` wraps `simulation/campaign/virtual_lab.py`; the cyclic retention
  (0.5 + 0.45 × recovery) is a placeholder until child 2's `twin/physics.py`. The random policy picks recipes across
  the whole box, so its growth times (and cycle times) are longer on average than the operations model's fixed
  10 min recipe. Throughput depends on the recipes chosen; child 4's policies will change it.
- **Assumptions in the engine:** the conventional lab (all of `CONVENTIONAL`); the 6 min cyclic block; the SEM's
  10 min; the growth tray straight to the hotel, the SEM legs and fetching a waiting forest timed as S3; the 30 s
  metrology detour; Al₂O₃ read to 0.05 nm; a size 300 helium cylinder; the cool-down scaled by Newton cooling away
  from 750 °C.
- **The default cleanroom lots** (Fe 0.5, 1, 2, 3 and 4.5 nm on 10 or 30 nm Al₂O₃) are a placeholder ladder; a
  policy can choose its own through the `catalyst_lots` hook.
- **The evaporator's batching rule** is the engine's: a batch of up to 7 coupons and a witness starts when the coated
  coupons in the hotel fall to 2 a cell, so batches are full whenever the policy has 7 requests queued (the design's
  22 batches a week assume full batches). The facility keeps 7 plus 4 requests a cell ahead of the cells.
- **The approved envelope** of the `envelope` case is illustrative, not a proposed operating envelope.
- **The conventional lab** records its gas in standard liters but no cylinder changes; child 3 counts those from the
  volume.
- **Faults and maintenance** are the operations model's, which in turn are estimates (`operations/sources.md`).

## What's left

- Run the grid with child 2's truth and child 4's policies once they land (`run_one(case, policy, truth=...)`).
- Deliveries: the facility draws gas and coupons from its own stock and doesn't yet wait on child 3's supply
  model (`twin/supply.py`), so lead times for consumables don't stop runs.
- Measuring coupon films between runs or once a lot (about 2 % more forests), as a supervisor scheduling rule.
- An option for the facility to keep asking for work inside the envelope while other requests wait for a sign-off.
- Shared faults with two cells hold both cells but don't abort the other cell's run (PORTING.md).
