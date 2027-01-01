# Rows proposed for the shared records (maintenance study)

**Every row here is agent-proposed, from an exploratory study** (Sterling's maintenance idea on issue 119, not a
requirement). Nothing below has been added to `requirements/`, `decisions/`, `bom/`, `operations/data/` or `tools/`;
the caller adds what it accepts. The ids are suggestions (the next free ones when this was written); take the next
free ids when adding. The basis for every number is in [`README.md`](README.md), [`tasks.csv`](tasks.csv),
[`out/downtime.md`](out/downtime.md) and [`out/swap_checks.md`](out/swap_checks.md).

## Requirements (`requirements/requirements.yaml`, integration block)

```yaml
- id: REQ-952
  statement: >-
    With the furnaces cold, one trained person swaps the option C quartz tube in 45 min of hands-on
    work or less, without removing the side camera and without breaking a seal on quartz on the
    instrument; the camera returns to its registered position on a kinematic stop.
  traces_to: []
  enabling: operation
  subsystem: integration
  source: "agent-proposed (operations/maintenance-automation, issue 119): 45 min is the study's estimate for the cartridge swap; the lid meets the lens at 69.4 deg (out/swap_checks.md)"
  standard: null
  verification: test
  verified_by: null
  result: null
  result_note: "Demonstrate at the first build; replay the steps with the assembly-instructions skill first."
  evidence: null
- id: REQ-953
  statement: >-
    After any task that opens the tube side of the inner gate, the supervisor runs a vacuum
    rate-of-rise on the tube side (pumped through G39, read by a tube-side gauge) and admits
    flammable gas only after it passes: below 1 mbar within 5 min of pumping, and a steady leak at
    or below 1e-4 mbar L/s (about 1.2 mTorr/min in the 3.7 L tube side), told apart from outgassing
    by two holds.
  traces_to: []
  enabling: safety
  subsystem: integration
  source: "agent-proposed; the limit is REQ-306's number; volume and hold method from out/swap_checks.md; hold and pump times to be set at commissioning"
  standard: null
  verification: test
  verified_by: null
  result: null
  result_note: null
  evidence: null
- id: REQ-954
  statement: >-
    The supervisor has a maintenance state entered only by key. In it the hydrogen and ethylene
    valves are closed and proven closed, the robot is stopped, and F23's low-pressure trip is held
    off only during a leak check; the supervisor cannot leave the state while any tube-side sensor
    (PT-1, PS-1) is valved off.
  traces_to: []
  enabling: safety
  subsystem: control
  source: "agent-proposed (maintenance study); F23 from design/growth/gas-ends/README.md"
  standard: null
  verification: test
  verified_by: null
  result: null
  result_note: null
  evidence: null
- id: REQ-955
  statement: >-
    Every part on the tube side of the inner gate either withstands full vacuum (about -86 kPa gauge
    at BYU) or is valved off, with a position switch read by the supervisor, during a vacuum leak check.
  traces_to: []
  enabling: safety
  subsystem: growth
  source: "agent-proposed; PT-1 (Setra 264, +-12.4 kPa) and PS-1 (4.5 kPa switch) ratings against vacuum not yet checked"
  standard: null
  verification: inspection
  verified_by: null
  result: null
  result_note: null
  evidence: null
- id: REQ-956
  statement: >-
    A broken-tube fault (F23 while gas flows, or the side camera's crack signal) latches: the inner
    gate stays shut, the robot parks outside the furnace zone, the heaters stay off, the on-call
    person is notified, and the procedure keeps the lids latched until the furnaces are cold; only a
    trained person clears it, after a cleanup to a written procedure that follows NIOSH CIB 65's
    controls for carbon nanotubes.
  traces_to: []
  enabling: safety
  subsystem: integration
  source: "agent-proposed (README section 3.6); failure-modes row 5 in design/growth/gas-ends/out/failure_modes.md"
  standard: "NIOSH CIB 65 (2013)"
  verification: test
  verified_by: null
  result: null
  result_note: null
  evidence: null
- id: REQ-957
  statement: >-
    The supervisor plans maintenance windows: tasks that stop growth and fall due within one tube-swap
    interval are done in the swap's window, and the window's tasks, parts and people are listed 48 h
    ahead.
  traces_to: []
  enabling: operation
  subsystem: control
  source: "agent-proposed (maintenance study): recommended case, out/downtime.md"
  standard: null
  verification: test
  verified_by: null
  result: null
  result_note: "Dry run on the simulated devices."
  evidence: null
- id: REQ-958
  statement: >-
    Routine maintenance takes no more than 6 person-hours a week at 40 runs a day, faults excluded,
    and no cylinder running out stops growth.
  traces_to: []
  enabling: operation
  subsystem: operations
  source: "agent-proposed: the recommended case's 5.8 person-hours a week (out/downtime.md); hydrogen changeover B06 and liquid argon B14"
  standard: null
  verification: test
  verified_by: null
  result: null
  result_note: "Check against the maintenance log over the first three months of use."
  evidence: null
```

## Risks (`requirements/risks.csv`)

Project rows carry severity and likelihood (1 to 5). The safety rows leave consequence, probability and level for
rating with BYU's matrix (requirements-and-risks skill).

```csv
RISK-966,project,technical,The growth furnace's lid strikes the side camera's lens when opened,"the lid's sweep reaches the lens at 69.4 deg of its 90 to 104 deg opening (operations/maintenance-automation/out/swap_checks.md)","a broken lens or a camera knocked out of registration; glass near a person's hands",,,,2,4,"camera slide-back mount with a kinematic stop (B02); the swap procedure slides the camera back before unlatching a lid; a label at the latch",,,,REQ-952,open,operations/maintenance-automation/README.md section 3
RISK-967,project,technical,One lock pump serves the lock and the tube's leak check,"Rob's proposal replaces G40 with a lock pump; G39's leak-check line then tees into the same pump","a pump failure stops every run and every leak check until it is repaired",,,,3,2,"trend the lock's pump-down time; leave room for a spare pump on quick KF40 hose ends (B10, G40's price as the proxy)",,,,,open,operations/maintenance-automation/README.md section 4
RISK-968,safety,explosion,PT-1 or PS-1 is damaged by vacuum during a leak check or left valved off afterward,"the Setra 264 reads +-12.4 kPa and PS-1 trips at 4.5 kPa; a vacuum leak check puts about -86 kPa on them; an isolation valve left closed blinds both","the tube's overpressure and lost-back-pressure protection (F10, F23, PS-1) is lost without anyone knowing",,,,,,"vacuum-rated parts, or an isolation valve with a position switch that the supervisor must see open before flammable gas (REQ-954, REQ-955)",,,,REQ-955,open,design/growth/gas-ends/README.md; operations/maintenance-automation/README.md section 3.5
RISK-969,project,technical,Outgassing of the freshly vented tube side and the soot trap element hides or fakes a leak,"after a swap the walls give about 2e-3 mbar L/s after 10 min of pumping (estimate), more than the 1e-4 limit; the trap element's soot adds an unknown amount","false fails stop the instrument for hours; a poorly fitted test could pass a real leak",,,,3,3,"two holds and a slope comparison (REQ-953); measure the rise curves at commissioning and set the hold times from them; change the trap element at a swap when it is near its end",,,,REQ-953,open,operations/maintenance-automation/out/swap_checks.md
RISK-970,project,schedule,The in-place bake runs more often than planned,"DEC-343's deposition rate is a model (bake every 1 to 8 runs); POC-IS-01 has not measured it","maintenance downtime from 1,378 to 3,907 h a year as drawn; 5,587 runs a year instead of 8,309 if the tube bakes every run",,,,4,3,"POC-IS-01 before the reactor design freezes; overlap seven bakes in eight with the lock's exchange (software, about 380 h a year)",,,,,open,operations/maintenance-automation/out/downtime.md
RISK-971,safety,exposure,Cleanup after a broken tube exposes a person to nanotubes and refractory fiber,"shards, loose forest and soot in the furnace chambers and the exhaust tee; the furnaces' fiber insulation disturbed","inhaled carbon nanotubes (NIOSH REL 1 ug/m3 as elemental carbon) or fiber; cuts from quartz",,,,,,"written procedure: cold and locked out, HEPA vacuum and wet wipes, no compressed air or dry sweeping, P100 half-mask under the respirator program, cut-resistant gloves, waste through EHS; a trained technician, not a student alone or the robot (REQ-956)",,,,REQ-956,open,operations/maintenance-automation/README.md section 3.6
RISK-972,project,people,A maintenance window needs two people,"in the recommended case about 10 person-hours of batched work fall into each tube-swap window on average (out/downtime.md)","with one person the windows stretch by about 35 h a year; a task gets skipped",,,,2,3,"plan swap days with two people; the supervisor lists the window's tasks 48 h ahead (REQ-957); split a long window's list across two windows",,,,REQ-957,open,operations/maintenance-automation/out/downtime.md
```

## Decisions (`decisions/decisions.csv`, all pending)

```csv
DEC-966,2027-01-01,growth,How the option C quartz tube is swapped,"(a) as drawn: remove the side camera, release the two O-ring compression seals on the quartz, remake them on the instrument (90 min hands-on, estimate); (b) a cartridge: the spare tube lives in its own pair of KF50 couplings, indexed to the flats and leak-tested on a bench fixture, with a camera slide-back mount and a short flexible inlet line (45 min); (c) a robot swap with lid actuators and a cartridge magazine ($15,000 to $40,000 plus a safety case)",(b) proposed,"halves the hands-on time, moves the hardest seals (O-rings on quartz) to the bench, removes the lid-against-lens collision; (c) saves about 20 h of downtime a year at the planning interval for far more money and a robot handling glass beside hydrogen",REQ-952; RISK-966,pending (Sterling; Rob for the reactor),,operations/maintenance-automation/README.md section 3,
DEC-967,2027-01-01,growth,How the tube side is leak-checked after a swap,"(a) vacuum rate-of-rise through the open inner gate with the lock's gauge; (b) vacuum rate-of-rise on the tube side alone, pumped through G39 to the lock pump, with a tube-side convection gauge; (c) argon pressure decay at 0.5 kPa gauge (under CV-E1's 0.7 kPa cracking pressure)",(b) proposed; pass limit 1e-4 mbar L/s (REQ-306's number); (c) stays the pre-campaign check of the gas lines (REQ-907),"(a) is hidden by the lock's outgassing (3 to 18 times the limit) and needs an exception to the inner-gate interlock; (c) is 1,058 to 2,123 times coarser than the vacuum test and finds only gross leaks; (b) keeps the interlock as proposed and resolves the limit with two holds",REQ-953; REQ-954; REQ-955; RISK-968; RISK-969,pending (Sterling; control and safety owners),,operations/maintenance-automation/out/swap_checks.md,
DEC-968,2027-01-01,operations,Whether maintenance is batched into tube-swap windows,"(a) every task when it comes due (the operations model's way); (b) tasks that stop growth and fall due within one swap interval go into the swap's window",(b) proposed,"the window's cool-down and heat-up are spent anyway; person-task downtime falls from 434 to 134 h a year in the recommended case; costs: two people on swap days and some parts used early (the iron target changes at 55 % of its life if tubes are swapped every 1,000 runs)",REQ-957; RISK-972,pending (Sterling),,operations/maintenance-automation/out/downtime.md,
DEC-969,2027-01-01,integration,How far to automate maintenance,"(a) people do everything as drawn; (b) the recommended built-in items B01 to B17 and their software ($5,641 to $14,193 plus 40 to 80 h); (c) everything feasible, adding A01 to A06 and B10 ($31,550 to $75,311 in all)","(b) now, with room left for A01 to A06 and B10","(b) cuts person time from 442 to 304 h a year and downtime from 2,273 to 1,766 h (about 850 more runs a year); (c) buys another 28 person-hours and 31 h of downtime for $26k to $61k more",REQ-958,pending (Sterling),,operations/maintenance-automation/README.md section 4,
```

## BOM lines (each subsystem's own `bom.csv`, then `python bom/rollup.py`)

For the recommended case. Prices come from existing BOM lines where there is one; the rest are estimates and need a
fully specified part found with the bom-and-sourcing skill before they go in (no family or configurator pages).

| Subsystem BOM | Line | Item | Qty | Vendor and part | Unit price and basis |
|---|---|---|---|---|---|
| growth | GC04 (qty change) | KF50 sealing flange for the 50 mm tube: a second pair for the cartridge | +2 (4 in all) | MTI FL50KF50 | $338.86, fetched 2026-12-15 (BOM) |
| growth | new | Cartridge bench leak-test fixture: two KF50 blanks, clamps and a gauge port | 1 | to source (Lesker or McMaster-Carr) | $150 to $400, estimate |
| growth | new | Flats-indexing jig and carry cradle for the cartridge | 1 | shop-made | $200 to $500, estimate |
| in-situ | new | Camera slide-back mount, about 100 mm of travel, with a kinematic forward stop | 1 | to source | $300 to $900, estimate |
| growth | new | Short flexible inlet line so the inlet cap backs off 10 mm | 1 | to source (Swagelok prices need a login) | $150 to $350, estimate |
| growth | G43 (qty change, or move) | Convection gauge on the tube side of G39 | +1, or move G43 there | Kurt J. Lesker KJL275808 | $573, fetched (BOM) |
| growth | new | Isolation valve with a position switch for PT-1 and PS-1 (only if their ratings need it) | 1 | to source | $0 to $900, estimate |
| growth | GE03 (qty change) | Second tar and soot trap | +1 | Kurt J. Lesker PFI843KF40B | $349, fetched (BOM) |
| growth | GE02 (qty change) | Second soot screen centering ring | +1 | Kurt J. Lesker QF40-SRV-SM | $57.70, fetched (BOM) |
| growth | new | KF40 three-way L-port valve that cannot close both paths, and fittings | 1 | to source | $300 to $900, estimate |
| growth | new | Bubbler camera | 1 | DigiKey SC0261 (as MTR10) plus a lens | $50 to $60 (BOM) plus a lens, estimate |
| safety | new | Hydrogen automatic changeover and pigtails; uses the gas cabinet's third position if free (SF22 holds at most three; otherwise a second cabinet, SF22's $7,014 as the proxy) | 1 | to source | $1,500 to $4,000, estimate; needs the safety task's inventory check |
| safety | new | Liquid argon economizer regulator and standby manifold to the cylinders (dewar rented) | 1 | to source | $500 to $1,500, estimate |
| substrate (shared lock) | new | Lock catch tray, pump-port screen ring (QF40-SRV-SM), lift bellows skirt | 1 set | shop-made; Kurt J. Lesker QF40-SRV-SM | $208 to $558 (screen $57.70 from the BOM; the rest estimates) |
| substrate (shared lock) | new | Lid insert ring with the O-ring in a dovetail groove, and a pre-fitted spare | 2 | shop-made | $100 to $250 each, estimate |
| substrate (sputter module) | change | Border mask carried on the sputter sled (design-time change) | 1 | shop-made | $0 to $500, estimate |
| robotics | new | Gripper cleaning pad and brush station | 1 | to source | $200 to $600, estimate |
| metrology | new | Balance check weight in a carrier-format holder | 1 | to source | $200 to $600, estimate |

Left for later (leave room only): a spare lock pump on quick KF40 hose ends (B10, G40's $3,609 to $3,718 as the proxy),
lid actuators and the robot's tube-swap kit (A01, $15,000 to $40,000), remote bump stations (A02), an ethylene
changeover (A03), an actuated trap diverter (A04), robot cleaning tools (A05) and a multi-crystal QCM (A06).

## Operations model and maintenance list (for their owners)

`operations/data/failure_modes.csv`: a row for option C's tube, in the file's columns (the cold-wall rows do not cover
it):

```csv
F20,quartz tube cracked or broken (option C),50/44 mm fused-quartz tube with window flats (GC03),per_run,,0.0002,1,cell,0,0,0,225,360,160,1,1,28,84,1050,3100,trained operator (gas),assumption,"agent-proposed (operations/maintenance-automation): 1 in 5,000 runs, range 2,000 to 20,000 (thermal shock at 1,000 to 1,700 sccm, RISK-376; handling at swaps). Repair: cleanup 180 min and the cartridge swap 45 min (estimates; up to 360 with damage to check); after: leak check, heat 75 min and one 36.5 min bake (DEC-343). The furnaces cool while the fault waits for a person. One spare cartridge on the shelf; GC03's 28 to 84 day lead (BOM) for the next."
```

`tools/maintenance.csv`: MT-13's "every 50 runs" was the cold-wall cell's preheat tube, which had no bake. For option
C, the tube swap is on condition with a planning figure of 1,000 runs (range 300 to 3,000, estimate; `tasks.csv`
MA-01), and the tasks new to option C and the shared lock are MA-01 to MA-12 and MA-28 to MA-42 in `tasks.csv`.
