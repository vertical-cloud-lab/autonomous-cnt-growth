# What options B and C change in the digital twin, in operations and in cost

> **Provisional (issue 72, 2026-12-25).** The twin numbers quoted here (56 % of the year's hours growing; the optimizer) come from child 6's twin year, whose Bayesian-optimization arm had two faults: runs that had landed stayed pending in the twin's facility (`Policy.inflight()` matched by recipe, not by request), and the acquisition function was scored on a fixed candidate list instead of being optimized. Both are fixed in code (the twin's arms in PR 107; the campaign engine behind the stand-ins on 2026-12-25), but the twin year has not been redone (tier 2 of [`twin/orc/FIX_PLAN.md`](../../../twin/orc/FIX_PLAN.md)), so treat them as provisional. Status and the full list: [`twin/PROVISIONAL.md`](../../../twin/PROVISIONAL.md).

Issue 84, child 1. Agent-proposed. The twin (issue 72; `twin/` on its children's branches, numbers in
[`media/narrated/2026-12-13-v4/twin_numbers.json`](../../../media/narrated/2026-12-13-v4/twin_numbers.json)) and the
operations model ([`operations/`](../../../operations/README.md)) were built for today's cell (option A). Neither
has been re-run for B or C. This page lists the inputs that change, the direction each one pushes, and where the
number comes from, so that an issue 72 run can make the change. Nothing below is a result of the twin.

## Twin and operations inputs

| Input | Today's cell (A) | Option B | Option C | Basis |
|---|---|---|---|---|
| Run time, place to pick at 60 C (`operations/data/params.yaml`, `cycle.scenarios`) | 65.29 min (`pick_60C`) | 69 to 77 min | 32 to 53 min | [`cycle-time.md`](cycle-time.md) |
| Runs a day, back to back | 22 | 19 to 21 | 27 to 44 | same |
| Cost of changing the growth temperature between runs | none: the button ramps at 100 C/min or faster (REQ-301) | none | the growth furnace must settle at each new set point: about 20 to 40 min per 100 C step (agent estimate), so the optimizer should batch runs by temperature, or the twin should charge the settle time | MTI furnace (thermal mass of a split tube furnace); to be measured at commissioning |
| Coupon temperature against the controlling thermocouple | 169.5 K below the heater (780.5 C at 950 C) with 12.1 K across a 15 mm coupon | 85 K below both heaters at 950 C (865.0 C), but 33.6 K across the coupon | 12.3 K below the furnace (737.7 C at 750 C), 1.9 K across the coupon; MTI's uniform zone +-2 C over 60 mm at 600 C | coupled model, unmeasured ([`simulation/coupled-cht/options/`](../../../simulation/coupled-cht/options/README.md)); POC-301 measures A and B (REQ-344) |
| Preheat range the optimizer may use | off to 1000 C (REQ-302) | same | off to 750 C: 850 and 950 C over-crack the feed in the 2 in. tube (RISK-349) | coupled model's chemistry, unmeasured |
| Preheat residence at 1200 sccm | 0.88 s at 750 C | 0.88 s | 4.1 s at 750 C (4.2 s in the coupled 1D model) | REQ-302 note |
| Window cleaning | manual viewport cleaning (operations' maintenance list) | the same, more often if the hotter gas makes more tar | an automated air burn-out, about 20 min of furnace time every N runs; N from POC-IS-01 stage T | [`imaging-and-fouling.md`](imaging-and-fouling.md) |
| Water as a tuned variable (issue 84's gas ends) | DEC-303's O2 line, not built | same as A | 0 to 300 ppm per run (envelope), set from a 10 C saturator at about 2 % above 50 ppm; a slow variable: the walls take 5 to 15 min (estimate) to settle, so set it at the start of the reduce step, batch runs by water level, and fit on the logged delivered water and its sigma, not the set point | [`../gas-ends/out/water_options.md`](../gas-ends/out/water_options.md) W3 to W5; DEC-371 |
| Chiller and cooling-water faults | yes (IF-13) | yes | none | `model_c.py` (no cooled cell) |
| New failure modes | | top heater (a second G11) | sled jams or chips, arm coupling slips, door or inner gate fails to seal, burn-out interlock trips | RISK-344, RISK-346; probabilities unknown, to be added to `operations/data/failure_modes.csv` as assumptions |

**Direction (not a twin result):** option C roughly doubles the runs a day where the twin's lab is limited by
cell time, which the v4 twin says it is for 56 % of the year's hours. It adds a temperature-batching constraint
that the twin's optimizer (qNIPV then EI) does not have today, and it removes most of the cell's temperature bias (12.3 K under the set point and 1.9 K across the coupon in the coupled model, against A's 169.5 K and 12.1 K). It also narrows the preheat the optimizer may choose to off to 750 C (RISK-349). Option
B costs a few more minutes a run and keeps A's other inputs. A twin run should change the run time first, then
the batching constraint, then the burn-out downtime, and report each step's effect on tested forests a year and
on the best recipe's percent of optimum.

## Operations

- **Option C adds:** burn-out recipe and its interlock checks (RISK-346); tube inspection and a spare custom tube
  (GC03, two bought); sled inspection and a spare (GC17); seal service for two 4 in. gate valves and the load
  lock's 6 in. CF joints; homing and stall checks for the two arms (GC12, GC22) and their controller (GC23);
  air as a new gas (IF-14), plus helium if the load lock is filled with it to cool the sled faster.
- **Option C removes:** the cooled cell (coil, flow switch, chiller question IF-13), the purged cell viewports
  (C10 x 2, C11, C12), the in-vacuum heater and its connector and crimp tools (G11, G12 lines).
- **Option B adds:** a second heater, flange, supply, limit controller and contactors (GB01 to GB21), and a second
  heater channel in the control I/O and the safety chain (REQ-313's over-temperature limit for each heater).

## Cost

- **Parts** ([`bom-delta.md`](bom-delta.md)): option B adds 5,646 to 9,354 USD to today's cell. Option C adds
  11,875 to 43,272 USD, and 18,300 to 44,400 USD of its added lines are quote placeholders (the arms, their
  drives and controller, the custom tube and sled, the furnace slots). Quotes for GC12, GC13, GC22 and GC23 decide
  most of the spread.
- **Energy:** today's running mean is 1.20 kW (`operations/data/params.yaml`, `energy`). Option C holds two
  furnaces hot all day instead of a button heater during runs. If each holds 750 C at 40 % of a 1.2 kW rating
  (an assumption; the 1 in. module's rating, from `cad/library/mti/OTF-1200X-S/part.yaml`), the mean rises by
  about 0.4 to 0.6 kW: 3,500 to 5,300 kWh, a few hundred USD a year.
- **Gas:** about the same argon per run (one load-lock backfill of about 6 L against today's three backfills of
  the 2.9 to 4.3 L cell). Helium for faster cooling would add about 6 L a run.
- **Labor:** fewer manual viewport cleanings in C; more quartz handling at tube swaps. The operations model's
  maintenance table needs these rows before the twin's ten-year cost is re-run.
