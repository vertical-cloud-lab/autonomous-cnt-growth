# Porting byu-vcl's lab twin to the CNT instrument

The source is vertical-cloud-lab/byu-vcl, `vertical-lab/twin/` on branch `claude/twin-round6` (the alloy lab's twin
for DAL's science: byu-vcl PRs 394, 397, 400, 427 and 430 to 432), read 2026-12-12 at that branch's head. Each
sibling run on issue 72 adds its own section below for the modules it ported.

## Facility and campaign (twin child 1)

| byu-vcl | CNT twin | What changed |
|---|---|---|
| `facility.py`: `Station`, `Resource` and `Line` (bookings on a calendar, earliest fit, breakdowns from an MTBF and MTTR per station) | `twin/facility.py` (`Facility`, SimPy processes) | The CNT cell is one closed loop of robot transfers and station steps, so it runs as processes (as the operations model on PR 70 does) instead of bookings made when an action is bought. Breakdowns are the operations model's 19 fault modes (per transfer, per run, per hour hot, per calendar hour), with its response times, spares and lead times, instead of one MTBF per station |
| `facility.py`: `PROPOSED`, `VERTICAL`, `DAL256`, `PHYSICAL` station sets | `twin/campaign.py` `CASES` (`Config`) | Proposed cell, in-cell evaporator, SEM on, two cells, 24-pocket hotel, weeknights, staffed hours only, conventional lab, and the operations check |
| `facility.py`: `in_hours`, `next_open` (Mon to Fri or Mon to Sat, 8 to 17) | `twin/calendar.py` | BYU's staffed calendar with holidays generated from BYU's Holidays Policy for any year (the twin runs 5 to 10 years); it matches the operations table for 2027 to 2029 on 19 of 19 days |
| `facility.py`: helpers (`robot`, `operator`) booked with every step | `Facility.robot` (a SimPy `PriorityResource`) and the people model | The UR12e on its MiR250 is a resource with ping A's S1 to S4 times; people are counted, not limited, and answer calls with the operations model's response times (10 to 45 min in staffed hours, else the next morning's round) |
| `facility.py`: external services (Utah, Mines, NSL, Valimet, Ames, Plastometrex), `booking_days`, `turnaround_days`, `per_period` | the conventional lab's weekly nanoindenter session | Everything the autonomous cell needs is at line. Only the conventional lab books a shared instrument |
| round 5 `DECISIONS` and `Decide` (reviews, a weekly meeting, sign-off over $2,000) | `facility.py` `DECISIONS` | The staffed-morning review of the night's runs (operations H02), a weekly meeting, and sign-off for requests outside the person-approved envelope (REQ-104, REQ-920). The conventional lab chooses recipes at a 13:00 review |
| `campaign.py`: `Twin` with two campaigns on one lab and one market; the action network (`sim_*`, `powder`, `print`, `test`, `promote`, ...) | `twin/campaign.py` `run_one` | One campaign per lab. The CNT lab has one action, a growth run at a fidelity (`insitu`, `indent`, `indent_cyclic`, `sem`; `final` in the conventional lab), because each run grows and tests one coupon |
| `campaign.py`: round 3's asynchronous loop (decide when a station frees, a result lands or a day passes) | `Facility.ask` | The policy is asked when a result lands, the hotel is restocked, a cell would wait, and at each staffed round. A queue of about 2 requests a cell (8 with the evaporator) replaces round 4's WIP limit |
| `campaign.py`: `event_log`, `summary`, best-so-far curves | `Facility.events`, `Facility.ledger`, `Facility.summary`, `campaign.best_so_far`, `twin/records.py` | Plus per-day consumption ledgers (INTERFACES.md section 5) and child 3's per-event records |
| `seeding.py`, `repro.py` | child 5 (`twin/seeding.py`) | The engine uses the same stream ids in its own small `Streams` helper |

**CNT-specific, with no byu-vcl counterpart:**

- the sample hotel and its restocking rounds (8:30 and 16:30), coupon lots made in BYU's cleanroom (DEC-304) or
  coated per coupon in the in-cell evaporator, the request snapping to the nearest lot, and the film drawn once per
  lot or coupon and measured by ping F's ellipsometer;
- the growth cycle by step (run 5's S8 cycle with run 1's cool-down, scaled by the recipe's temperature and growth
  time), and each recipe's own gas use, so cylinder changes follow the recipes the policy picks;
- the ready day (triangular, 60 to 100 days), the operating policies of the operations model (unattended,
  weeknights, staffed hours only).

**Left out, and why:**

- *Two campaigns sharing one lab* (`_atom_share`, `isolated=True`, changeovers): the CNT instrument has one campaign.
  The engine can take a second policy later by tagging requests.
- *The market and the stores* (`supply.py`, reorder points, lead times): child 3's (`twin/supply.py`). The facility
  draws coupons and gas from its own stock with the operations model's rules and records every use; it does not yet
  wait on deliveries.
- *The spending plan* that gates actions by budget: no budget limits runs here; child 3 prices the ledger afterwards.
- *Passive multi-day steps and `release_early`* (30-day immersion, furnace fixtures): nothing in the CNT loop sits
  for days.
- *The HPC station, outside users (`cloud.py`), the instruments package, video and narration*: not needed for the
  facility; child 6 makes the animation.
- *Battery charging as a constraint*: the robot parks on its charger between runs (design/robotics/cell/README.md)
  and is busy about 8 % of the time, so docking (S4) is booked after each run but the engine doesn't track the
  battery. `twin/battery.py` replays the battery through a year of the robot's events instead. Its lowest charge is
  97.5 % with one cell and 86 % with two, never near a forced charge.

**Approximations to revisit:**

- With several cells, a shared fault (robot, software, interlock, power, gas panel) holds every cell but does not
  abort the other cells' runs in progress; per-cell parts (heater, thermocouples, flow controllers, pump, camera)
  fail per cell.
- Untested forests waiting for a repaired indenter move to a side rack at the hotel swap, as in the operations
  model, where they hold no pockets; the robot fetches them (one S3-length transfer each).
- The conventional lab takes child 3's `CONV` mid values (3 runs a workday, 60 min of hands-on time a run, half the
  forests indented at 0.75 h each on a shared instrument), so the twin has one conventional lab; the furnace's
  timing and the weekly indenter session are assumptions (facility.py `CONVENTIONAL`) until Rob's group's own
  numbers come in.
