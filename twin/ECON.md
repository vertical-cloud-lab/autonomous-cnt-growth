# Twin supply and economics (child 3 of 6, issue 72)

**Status, 2026-12-12 23:58 UTC:** built and tested (30 tests pass; 1 is skipped until child 1's engine is on this branch, and it passes in a trial merge with child 1's `6b2c45d`). The results come from two sources: the operations model's steady year, and child 1's engine at `6b2c45d`, 16 seeds over ten years. Open: four prices with no source, BYU's own rates for its cleanroom evaporator and a shared nanoindenter (priced at the University of Utah's published rates until then; drafts in `outreach/twin/`), and the coupon format (under "Choices").

`twin/prices.csv`, `twin/supply.py`, `twin/econ.py`, `twin/econ_campaign.py` and `twin/econ_figures.py` price what
the twin's lab does. Each cost is reported per year and per tested forest in four categories that are never mixed:
**consumables**, **running costs**, **labor**, and **capital** (amortized, kept apart). Results are in
[`econ_out/costs.md`](econ_out/costs.md) (the operations model's steady year) and
[`econ_out/facility_cost_by_year.md`](econ_out/facility_cost_by_year.md) (child 1's engine, 16 seeds, 10 years).

```
python -m twin.econ all                    # prices -> econ_out/: costs.md, summary.json, lines.csv, figure
python -m twin.econ_campaign --engine DIR  # run child 1's engine over seeds and years, cost every year
python -m pytest twin/tests/test_econ.py -q
python twin/tests/make_fixtures.py --engine DIR  # rebuild the tests' fixtures from child 1's engine (seed 0, two years)
```

## Prices

[`prices.csv`](prices.csv) has one row per price or rate, with these columns: key, item, category, subcategory,
value, unit, low, high, source, time read (UTC), estimate (yes/no) and note. The source is the page the price was
read from. If that page refused the runner, it is the archived copy or public filing that was read instead; the
note names it, with a short excerpt. Rows copied from the BOM say `bom:<id>`, and a test fails if they drift from
`bom/bom.csv`. Rows with no page are marked `estimate=yes`, and their note says what they assume. The code asks
for prices only by key, and a test fails on any key that is not in the file.

## API (for child 6's comparison and child 4's cost-aware policy)

| Call | Returns |
|---|---|
| `econ.from_facility(summary, window="1y", since=None, events=None, route=None)` | a `Ledger` for one window of child 1's run (`Facility.summary()` or `campaign.run_one(...)[0]`); `route="bought"` prices the same coupons as bought |
| `econ.facility_years(summary)` | one `Ledger` a year (years 3 to 5 and 6 to 10 split evenly from the summary's windows) |
| `econ.cost_by_year([summary, ...])` | {year: {category, `total`, `tested`, `per_tested`: (mean, p10, p90)}} over seeds |
| `econ.annual(arm)`, `econ.horizon(arm, years)`, `econ.dataset_cost(arm, n_tested)` | the operations model's steady year, years 1 to n with the ready day and a 60-day ramp, and the day and cost of a dataset |
| `econ.conventional_activity(gra_h_week, ugrad_h_week)`, `econ.conventional_for(n_tested)` | the conventional lab sized by its people, or by an output |
| `econ.run_cost(gas_sl, cell_min, fidelity, route, arm)` | one run's variable cost, its time cost (the cell's fixed cost a minute x its minutes) and their total. `fidelity` takes the facility's names (`insitu`, `indent`, `indent_cyclic`, `sem`; `final` and `indent` in the conventional lab) and maps the others as the facility does. In the conventional lab, `final` charges the core SEM (0.25 h) and `indent` adds the shared indenter (0.75 h). `person_min` gives the minutes a fidelity adds; their cost is already inside the time cost. A 68-minute cleanroom-coupon run costs $30.39 at `insitu` (variable $9.85) and $30.40 at `indent`; by hand, $80.41 at `final` and $117.91 at `indent`. The variable part leaves out the consumables that do not scale with a run (filters, gaskets, O-rings, preheat tubes, carrier breakage, waste: about $0.65 a run); they are in the time cost, and runs x the run cost is the steady year within 0.1 % |
| `econ.measurement(arm, fidelity)`, `econ.fidelity_for(arm, fidelity)` | what a fidelity adds outside the cell, and the fidelity a lab actually runs |
| `econ.sensitivity(arm, route)` | each price, BOM or parts range and (by hand) CONV value alone at its low and high end: the steady year's cost per tested forest, largest swing first |
| `econ.unit_costs(route)`, `econ.cell_minute_cost(arm)` | USD a standard liter of each gas, a coupon, a carrier use, an indentation, a kWh; the fixed cost of a cell minute |
| `supply.Market(scenario, seed)`, `supply.reorder_rule(item, daily_use)`, `econ.stock_report(arm, seeds, years)` | daily prices and lead times, a reorder point, and a seeded stock replay |
| `supply.used_verdicts()`, `supply.trade_ok(s, d)` | the used-equipment trade-off for every BOM line with a used candidate |
| `econ_figures.stacked_by_year(ax, years_by_arm)`, `econ_figures.per_tested_bars(ax, ledgers)` | the two panels of the cost figure |

A `Ledger` has `.lines` (category, subcategory, item, quantity, unit, low, middle, high, the price keys, and the
role, task and hours of labor lines), `.totals()`, `.per_tested()`, `.labor_table()` (role by task: hours and
low, middle, high cost), `.gra_fte()`, `.undergrad_hours()` and `.to_dict()`.

## What econ reads from the facility (child 1's twin/INTERFACES.md v0.2, section 5)

`econ.INTERFACES = "0.2"`. Econ reads the per-day ledger's flat keys through `summary()["windows"]`, and ignores
keys it does not know. A test fails if a key in the fixtures is not costed.

| Ledger key | How econ costs it |
|---|---|
| `gas_sL.Ar`, `.H2`, `.C2H4`, `.He` | standard liters over each cylinder's usable liters (`supply.CYL`), times the cylinder price plus the Chemistry Stores fee |
| `cylinders.*` | kept as a check; cost follows the liters, so a part-used cylinder at a window's end is not a whole one |
| `coupons_produced.*`, `wafers`, `cleanroom_evaporator_h` | wafers bought; BYU cleanroom hours at the IML rate (an estimate); sources a cleanroom batch |
| `coupons.made_evaporator_witness`, `target_nm.*` | the in-cell evaporator's batches (one witness a batch); liners, Fe and Al2O3 charges and QCM crystals wear per batch (BOM SB24 to SB31) |
| `carrier`, `indenter_tip`, `qcm_crystal` | uses; econ applies the wear (a carrier per 788 uses, a punch per 2,500 indentations). The ledger's `qcm_crystal` (1/40 a batch) is not used, because batches come from the witnesses |
| `energy_kWh` | at the electricity rate, plus the cell's standby draw while ready and not running (0.6 kW, operations), which the ledger leaves out |
| `person_min.*` with `person_h_skill` | hours by role and task (below) |
| `parts.<MT or F id>`, `counts["fault.F16"]` | each task or repair at the operations model's part range; filters, gaskets, rings, preheat tubes and calibrations are itemized under consumables and calibration, the rest are maintenance parts and spares |
| `core_indenter_h`, `core_sem_h` | the conventional lab's core-facility hours |
| `robot_min` | not costed (the robots' energy is in the standby draw; their service is a yearly plan) |

**Skills to roles** (operations/data/labor_rates.csv): operator and cleanroom operator are `undergrad`; trained
gas operator and technician are `staff`; researcher is `gra`; PI is `pi`; vendor field service is bought, so it is
a running cost (service contracts), not labor.

**Categories to tasks:** stock is `stocking`; load is `loading`; prep is `substrate_prep` (coupon making stays
apart from the conventional path's `hands_on` growth, measurement and testing); maintain is `maintenance`; repair
is `repair` (add it to maintenance for the requested split; it is kept apart so repairs show); review is
`data_review`; decide is `decisions`; handson is `hands_on`. Training (operations H21, 32 h a year) is not in the
facility model, so econ adds it.

**Hours by skill and task.** The summary gives hours by skill for the whole run and minutes by category for each
window. Econ fits the cross table by iterative proportional fitting from the pattern of which skill does which
step, and the fit lands within 1 % of the event record's labor cost. If `record_events=True`, pass `events=` to
use the record's exact split. A ledger key `person_min_by.<skill>|<category>` (requested from child 1) would make
the split exact in every window.

**Per-event records** (`twin/records.py` on child 1's branch) are also accepted: `econ.ledger(records, arm)`.

## Choices that set the numbers (each traced in prices.csv or the code)

- **Capital:** straight line over each BOM module's life: 7 years for the instrument modules (5 for control, 10 for
  safety, layout and the evaporator). The amount comes from `bom/bom.csv` (the `Baseline` scenario, or `Science case
  + catalyst evaporator` for the evaporator route). Growth and in-situ modules are multiplied by the number of
  cells, and the mechanical module by the number of indenters. Capital is charged in full every year, including
  before the facility is ready. A discount rate turns on the annuity factor (`crf`).
- **Labor rates:** GRA = (stipend + two semesters of tuition) / 1,040 h; undergraduate = wage x (1 + the student
  fringe); staff = technician wage x 1.485; PI = a public faculty aggregate x 1.296, counted as an opportunity cost;
  shop = the BOM's shop rate. F&A (51.5 % of MTDC) is reported beside the totals, not in them.
- **The conventional lab** is sized by its people's hours (`CONV` in econ.py: 3 runs a workday at most, half the
  forests tested, SEM heights at the core facility, the shared indenter by the hour) or, with `conventional_for`, by
  an output. Child 1's engine now uses the same values.
- **Stock:** reorder at max(1.5 x mean use x the 99th-percentile lead, the Poisson 99th percentile of that lead's
  demand) + the cylinders on the manifold + a yearly set. Order whole packs covering 14 days (gas), 30 days, or 90
  days (slow movers). Gas skips the purchasing office's delay (standing orders); everything else waits for it. The
  stock replay ran 16 seeds x 5 years in both labs with no day short.
- **Used equipment:** byu-vcl round 6's rule: s/0.20 + d/15 >= 2, and at most 30 days later. s and d are the expected
  saving and days sooner after the risk of a dud (P_DUD and RECOVERY by the listing's condition).
- **Rates BYU does not publish:** BYU's cleanroom evaporator hour and a shared nanoindenter's hour are priced at the
  University of Utah's published rates (Nanofab e-beam, $78 an hour on campus; EMSAL Hysitron TI Premier, $50), with
  Utah's off-campus academic rates ($120.12 and $77) as the high ends, and marked estimates. They are the largest price
  in the autonomous lab's cost per tested forest and the third-largest number in the conventional lab's
  (`econ.sensitivity`).
- **Coupon format:** the cleanroom route follows the operations model (20 mm coupons, 12 a wafer, 48 a four-wafer
  batch). The substrate table adds the same route with DEC-201's one 15 mm format (agent-proposed): 21 a wafer and
  84 a batch, with the coupon-making hours scaled by batches. Per coupon with labor and capital, the 20 mm cleanroom
  route costs $8.18, the 15 mm route $4.67, the in-cell evaporator $5.84 and bought coated coupons $10.50. So the
  format, not the evaporator, decides which made route is cheaper: if DEC-201 is adopted, the evaporator's case
  (DEC-202) rests on its science (films made in the cell, to the recipe) rather than its cost.

## Seeds

| Stream | Seed |
|---|---|
| market price index (`supply.Market`) | 30,000 + s |
| market lead times | 40,000 + s |
| lead-time quantiles (`supply.lead_quantile`) | 50,000 |
| stock replay demand (`econ.stock_report`) | 60,000 + s |
| facility runs (`econ_campaign`) | child 1's master seed s (its seed record: ready day, faults, policy, truth) |

s runs from 0 to 15. No stream is reseeded mid-replay.
