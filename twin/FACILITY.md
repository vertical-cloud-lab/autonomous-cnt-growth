# The twin's facility: a discrete-event model of the CNT lab (twin child 1)

`twin/facility.py` runs the autonomous CNT instrument, or a conventional lab, for 1 to 10 years. It models the
stations, the robot, the people and their calendar, faults and maintenance, coupons and gas. The truth and the
policy plug in through [`INTERFACES.md`](INTERFACES.md) (v0.2). Every step is an event with its consumption, so
child 3 can price a campaign and child 6 can compare and animate one. The engine is the CNT counterpart of byu-vcl's
`vertical-lab/twin/facility.py` and `campaign.py`; [`PORTING.md`](PORTING.md) lists what changed and what was left
out. Its inputs are the operations model on PR 70 (`operations/`), read as they stand, and the design runs it cites.

```bash
python -m pytest twin/tests -q                                    # smoke test: 1 year, 2 seeds, under a minute
python -m twin.campaign --case proposed --policy random --seed 0 --years 1
python -m twin.throughput run && python -m twin.throughput decade # the grid below (about 25 min on 4 cores)
python -m twin.throughput report && python twin/figures/make_figures.py
python -m twin.records                                           # child 3's per-event records and a daily ledger
python -m twin.calendar                                           # BYU holidays against the operations table
```

## What it models

| Part | How | Source |
|---|---|---|
| Growth cell (1 or 2) | Load 2 min, purge 3, heat at 150 °C/min plus 1 min, reduce 5, the recipe's growth time, cool to 60 °C (37.45 min from 750 °C, scaled by Newton cooling), unload 2; 65.3 min at 750 °C and 10 min of growth. Each run adds 0 to 9.5 % to the purge, heat, reduce and cool | Run 5's S8 cycle with run 1's cool-down (simulation wave); `operations/data/params.yaml` |
| Gas | Each recipe's own flows for the growth step, plus the fixed purge, heat, reduce, cool and viewport flows. Cylinders are checked at each staffed round (1.3 margin) and changed by a trained person | `operations/model/params.py` |
| Sample hotel | 72 pockets (3 plates of 24) and 2 carriers in process, restocked at the 8:30 and 16:30 rounds | DEC-960, DEC-964; operations model |
| Coupons | Cleanroom lots of 48 (4 wafers of 12) on Tuesdays and Thursdays, a request snapping to the nearest lot in the hotel; or the in-cell evaporator coating 7 coupons and a witness in 71 min with 26.5 min of robot time | DEC-304; `design/substrate/out/throughput.md` |
| Film | Fe scatters 4 % and Al₂O₃ 5 % (log-normal) around the target; the at-line ellipsometer reads them to 0.01 nm and 0.05 nm in 65 s with the robot | DEC-251; ping F (`metrology/README.md`) |
| Robot | UR12e on a MiR250: hotel to growth 122.1 s, growth to indenter 135.9 s, indenter to hotel 126.5 s, docking 72.2 s. It parks on its charger between runs | Ping A (`design/robotics/cell/out/checks.md`) |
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

<!-- RESULTS -->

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
- **The evaporator coats only what the policy has queued** (up to 8 requests), so its batches are small: it is busy
  about 54 % of the year and its loading takes the robot to about 29 %. A rule that fills batches would cut both, at
  the cost of requests made further ahead.
- **Faults and maintenance** are the operations model's, which in turn are estimates (`operations/sources.md`).

## What's left

- Run the grid with child 2's truth and child 4's policies once they land (`run_one(case, policy, truth=...)`).
- Deliveries: the facility draws gas and coupons from its own stock and doesn't yet wait on child 3's supply
  model (`twin/supply.py`), so lead times for consumables don't stop runs.
- A case with a narrower approved envelope, to show what sign-off waits cost.
- Shared faults with two cells hold both cells but don't abort the other cell's run (PORTING.md).
