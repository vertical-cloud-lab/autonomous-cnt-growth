# Cross-check: thermal FEA, CFD, gas chemistry, structural and power (runs 1 to 5, with run 10)

**Status: integration pass, 2026-12-11. A check of simulations against each other and against published data.
Nothing here was measured on this instrument.** Every number carries its kind: **[sim]** a simulation result,
**[hand]** a hand calculation (in a run or in `crosscheck.py`), **[pub]** published or maker's data, **[design]** a
design record (requirement, interface, BOM, CAD parameter, envelope).

Base: commit `4f49204` of `claude/simulation-wave` (the tip when this pass started). The integration commits after
it (`b9c5876`, `48f96bd`, `ae90604`) copy some of these runs' numbers into `requirements/requirements.yaml`,
`docs/interfaces.md` and `docs/overview.md`; where that bears on a finding it is said below. No solver was rerun:
every comparison uses the committed outputs and hand calculations.

**Re-run on the integration branch (2026-12-11, after the records were updated):** only the line numbers of citations into `requirements/` and `docs/` moved; no value changed. The forest script now cites REQ-302 by its id line, since the integration pass re-wrapped that requirement's text.

![Cross-check summary (simulation)](out/fig_crosscheck.png)

*Figure (simulation and hand calculation, not measured): left, substrate cool-down in run 1 (FEA, extrapolated
past 30 min) and run 5 (lumped model), with the latest pick that still gives a 45 min run (REQ-310); middle, stage
power against substrate temperature in runs 1 and 5, the same corrected for run 2's convection (triangles), and
what the BOM's 10 A supply can deliver (dotted); right, the stage stack's thermal growth relative to the cell
through run 1's heat-up, with the 10 min growth step shaded.*

## What was compared

| Table | Pair | What flows between them |
|---|---|---|
| A | run 2 (CFD) into run 3 (gas chemistry) | profiles file and hashes, preheat residence, tube transit, cell bands, hold-up, cell volume, pressure |
| B | run 2 against run 1 (thermal FEA) | stage-to-gas heat, button and coupon temperatures, boundary temperatures, coupon position |
| C | run 1 against run 5 (power and utilities) | stage power and current, button offset, heat to water, chiller, heat capacity, cool-down, REQ-310, pressure |
| D | run 1 temperatures into run 4 (structural) | stage thermal growth against REQ-401 and REQ-405, stand growth, furnace axis against the 0.5 mm tube clearance, furnace mass |
| E | run 5 against run 4 and run 10 (validation data) | pump, HeatWave operating points, connector current, furnace holding power |
| F | every design record | the cell's gas volume |

Each table row gives both values with file:line, the difference, whether it is inside the stated uncertainties, and
if not, which result should move and the corrected value. The tables are generated (below, between the markers);
`out/crosscheck.json` holds every row and every hand calculation with its inputs.

## Inconsistencies, ranked by design consequence

1. **REQ-310 (45 min a run): with run 1's cool-down it fails unless the robot may pick at about 130 C; run 5's
   cool step is a third of run 1's.**
   Run 5 [sim]: 13.7 min to 50 C, a 41.9 min run. Run 1 [sim]: 10 min to 200 C and 24 min to 100 C; its tail
   extrapolated [hand] (time constant 19.9 min) reaches 50 C at 43.5 min. With run 1's cool-down in run 5's cycle
   [hand]: **71.4 min** with the robot picking at 50 C, 51.8 min at 100 C; 45 min needs a pick at about **129 C**
   (17.2 min of cooling). *Run 5 should move:* its 27 J/K lump [hand, agent-proposed] leaves out the plate and posts
   (52 J/K more, hand calculation from run 4's CAD masses) that run 1 resolves. Run 1's stagnant gas makes its tail
   slow by an amount no run computed (natural convection in Ar is left out), so the two bracket the step; to save
   REQ-310 the real cool-down would have to be 2.5 times faster than run 1's for a 50 C pick, or 1.4 times for a
   100 C pick (run 1's simulated 24 min, no extrapolation). A heater-off cool-down in Ar added to POC-302 settles it.
   Consequence: overview question 91 (the pick temperature, in `ae90604`) now has a number to answer against, about
   130 C or hotter, or the stage needs active cooling (a gas jet, a lighter carrier, cooled posts). If run 1's
   cool-down holds, the envelope's `robot_pick_below_C` (60 C, a placeholder), the recipe's "below 50 C" and run 5's
   50 C unload cannot stand with REQ-310. The recipe file itself still has a 20 C/min ramp and a 15 min growth (run
   5: 89.4 min in the cell); REQ-310 rests on run 5's S8 steps (pump-and-backfill purge, 150 C/min,
   10 min growth), so the recipe should move to them (table C). Run 1 supports S8's 60 s settle: its substrate is
   within 5 K of steady at the first output after the ramp.

2. **The stage loses far more heat to the gas than runs 1 and 5 assume (G84 supply, G11b connector, the HeatWave
   current, REQ-301).** Run 2 [sim]: 112 W from the stage to the gas with the button at 800 C. Run 1's FEA treats
   the gas as a stagnant conductor: at least 14 W (BYU A, 750 C set point) or 18 W (H2/Ar, 950 C) [hand, lower
   bound from its Raithby-Hollands cases]. Run 5 [sim]: 25 % of 124 W. Run 1's own hand calculation puts 69 W into
   the gas at 750 C (27 W/m2K over 36 cm2), the same size as run 2, so the FEA is the outlier. *Runs 1 and 5 should
   move.* Corrected [hand: run 2's
   per-part heat scaled to run 1's part temperatures by (T - 42 C)^1.25, replacing run 1's gas share]: **208 W and
   16.5 A for a 750 C substrate** (run 1 116 W, 12.3 A; run 5 124 W, 12.9 A) and **317 W and 18.1 A at 17.6 V for
   950 C** (run 1 191 W). Consequences: the BOM's 10 A supply (G84) fails in every model, as runs 1 and 5 already
   said; run 5's 20 V 20 A replacement still holds, with 10 % current margin at 950 C; the BeCu connector (G11b)
   and the feedthrough's power pins (G12), both rated 20 A [pub], keep 17 and 10 %. The HeatWave draft (question 3,
   as updated in `ae90604`) quotes 13 to 16 A; it should ask about 18 A continuous in 1 atm H2. At a fixed set point the correction is an upper estimate (the carrier would
   run cooler); holding the substrate temperature needs more. Run 1's radiation runs high in its own vacuum check
   (96.2 W [sim] against HeatWave's 64.1 W at 1000 C [pub]; an alumina emissivity near 0.24 matches); its
   emissivity-0.30 cell case is 8.8 W lower at the 950 C set point, small beside the convection.

3. **The stage's thermal growth moves the forest's base by four times REQ-401's noise during one growth (REQ-401,
   REQ-405, run 4's hand-offs No. 8 and 9).** Hand calculation from run 1's part temperatures and run 10's expansion
   coefficients: the substrate rises **210 um** relative to the cross's center on each heat-up, and **7.7 to 8.8 um
   during the 10 min growth step** (0.63 to 0.75 um/min), against REQ-401's 2 um (1 sigma) and REQ-405's 0.5 um
   over the first 5 um, which the drift uses up within a minute. Run 4 applied no thermal load; *run 4 should add
   it.* The cell stands grow 56 um in all and 8.9 um during the growth (their top warms 3.0 K then, taking run 1's
   adapter flanges as the proxy), which a deck-mounted camera would see and the stand-carried camera that run 4
   recommends does not; that bracket in turn grows 2.3 um per K per 100 mm of 6061 between the cradle and the
   camera's axis. Consequence: read the height against the coupon's top edge or the carrier in every frame (a
   reference on the cell or the camera fails both requirements), or start growth only after the stack settles.

4. **The chiller (IF-13): run 1's 150 W is too small, and run 5's 200 W (the figure IF-13 adopts in `ae90604`) is
   at its limit.** With run 2's convection, heat to the water [hand]: **159 to 197 W** while infiltrating at a 900 C
   substrate (REQ-312, 30 to 120 min) and **175 to 217 W** at 950 C, using run 1's coil shares (55 % with the coil
   bare to 68 % with four turns on the stage arm). Run 5's water share (0.85) is too high against run 1's 0.55 to
   0.68 (*run 5 should move*); it happened to offset run 5's low heater power. A chiller of about 250 W at 20 C
   leaves margin, or POC-302 measures the stage's convective loss before one is bought. At 1 L/min the water rises
   217 W / (0.0167 kg/s x 4180 J/kg K) = 3.1 K [hand].

5. **Where the coupon sits, and the button offset (REQ-301).** Run 1 centers the coupon; the design and run 2 put
   it 4 mm toward the viewport, which in run 2 [sim] widens the coupon's range from 78 to 172 K and raises the
   button 34 K. Button minus substrate at a 750 C substrate: run 5 105 K, run 1 159 K, run 2 139 K centered and
   174 K off center [sim]; *run 5 should move* (its 0.1 mm gas gap leaves out the button's 1.35 mm recess). The
   spread over the central 16 mm with the coupon centered is 21 K in run 1 and 49 K in run 2: two stage models that
   differ in how the button heats the carrier, not resolvable on paper; POC-302's carrier thermocouples decide. Run
   1 needs a 1192 C set point for a 950 C substrate [hand, interpolated], 8 K under the button's 1200 C rating, with
   the coupon centered in stagnant gas; the off-center coupon and run 2's convection both raise it, and no run
   computed both, so **REQ-301's 950 C top end is not confirmed**.

6. **Cell pressure (REQ-306, REQ-301, REQ-302, REQ-304).** Runs 1, 2 and 3 use 1 atm (REQ-306: 760 Torr by
   default; REQ-301: 1 atm). Run 5 uses 88 kPa because the BOM vents the cell through its check valve and the
   downstream pressure valve G46 is an option at quantity 0 [design]. One side must move. If G46 is built, run 5's
   purge-out at 1000 sccm lengthens from 14.1 to 16.2 min and its cycle from 41.9 to 44.0 min [hand], before the
   cool-down correction of item 1. If the cell runs at Provo's ambient, REQ-306 should say so, and runs 2 and 3's
   times shrink 13 %: REQ-302's 0.66 s within 25 K becomes 0.58 s, the hold-up 77 s becomes 67 s, the 7.1 s tube
   transit 6.2 s [hand].

7. **The cell's gas volume differs across the records (IF-12, REQ-306, the control envelope).** 1.2 L (REQ-306's
   leak-rate conversion), 1.66 L (envelope placeholder for the old 1 m hot-wall tube), 1.93 L (run 2's meshed cell),
   2.92 L (IF-12's component sum, run 5), 2.95 L (safety README), 4.31 L (IF-12 table, DEC-983, a conservative bound
   for the purge). The envelope's 1.66 L and REQ-306's 1.2 L should move to the cell's volume (REQ-306's 4 mTorr/min
   means 2.4 times the leak in 2.92 L as in 1.2 L); 2.92 and 4.31 L are consistent if each is labeled with its use.

8. **Furnace mass: 18 kg (CAD library, run 5) against 35 kg (run 4, MTI's product page) [pub].** Run 4's is the
   maker's page for this model; the CAD library and run 5's shell heat capacity should move (run 4's hand-off
   No. 20). Consequence small: only run 5's furnace heat-up and cool-down change; its holding power does not.

9. **Run 2's fixed stage temperatures.** Run 2's cell CFD holds the button at 800 C, while a 750 C coupon needs
   889 to 924 C (runs 1 and 2 agree on this). Run 3's cell exposure bands therefore undercount the hot gas near the
   stage; recompute them with the button near 910 C before quoting them. Run 2's walls (30 against run 1's 52 C),
   window (50 against 90 C) and tube tip (42 against 250 C) matter little (table B).

10. **Run 3's input hashes.** Run 3 recorded 18 run 2 files by SHA-256; two (`summary_base-m4.json`,
    `summary_purge200-m4.json`) were rewritten by run 2 after run 3 read them. The hot-exposure values run 3 used are
    unchanged (largest difference 0 s, checked here), so no number moves; rerunning `cell_exposure.py` refreshes the
    hashes.

Close, but inside its margin: **the furnace axis against the 0.5 mm tube clearance.** The furnace body and its
platform rise up to 145 um [hand, upper bound: shell at run 5's 61 C] less the stands' 56 um, 89 um net, plus run
4's 309 um collision deflection on the recommended bench [sim]: 398 of 500 um, 102 um left. Set the shims with the
furnace hot.

## Where the runs agree

- Run 3's final results ran on run 2's committed `profiles.csv` v1.1 (SHA-256 `f74e70c2...`, identical) [sim].
- Preheat: 0.904 s in the heated zone (run 2) against 0.881 s (hand calculation), 0.804 against 0.833 s within
  50 K (run 3); tube transit 7.14 against 7.2 s; the cell's time above 600 C (0.106 s) and hold-up (77.1 s) are
  the same file [sim].
- Through-flow heat in the cell 0.15 W, so run 1's no-inflow cell is justified [hand on sim].
- Button for a 750 C coupon, both centered: 909 C (run 1) against 889 C (run 2), 20 K apart, well inside the
  spread of run 2's contact and emissivity brackets (873 to 1069 C, coupon off center); coupon range with the
  coupon centered 74.5 against 77.6 K [sim].
- Stage power for a 750 C substrate 115.6 W (run 1) against 123.6 W (run 5), current 12.3 against 12.9 A, both
  without run 2's convection; both say the 10 A supply stalls (586 and 480 C substrate) [sim, hand].
- Button for a 900 C substrate (REQ-312): 1122 against 1123 C [sim].
- KF O-ring on the tube 31.5 C (run 1) against 30 to 50 C (run 2), both far below the 204 to 210 C FKM ratings
  [sim, pub].
- HeatWave's vacuum operating points (49.8, 64.1 and 88.4 W at 800, 1000 and 1200 C) are the same in run 5 and run
  10 [pub]; the scroll pump is the same IDP-3 on 60 Hz in runs 4 and 5 (53.3 Hz forcing) [pub].
- IF-12's 2.92 L, the safety README's 2.95 L and run 2's 1.93 L meshed cell are consistent once the gate valve,
  tube, tee and lines are added [design, sim].
- The furnace's gas load for the 1200 sccm BYU A feed at 750 C: 31.4 W by run 5's constant-cp formula against
  35.3 W from run 1's cp(T) table at run 2's mass flow [hand], 13 % apart and 17 to 19 % of run 5's 189 W hold
  [sim]; the gas gives the heat up before the cell, so it is furnace load, not chiller load.

## Hand calculations (all in `crosscheck.py`, results in `out/crosscheck.json` under `hand_calculations`)

- **Equal substrate temperature:** run 1's set points are heater thermocouple temperatures; its steady cases at
  550, 750, 950, 1100 and 1200 C are interpolated linearly in substrate temperature (`run1_interpolated_750C_substrate`).
- **Run 2's convection on run 1's stage:** run 2's per-part heat to the gas (button and stem 66.8 W, carrier
  39.1 W, coupon 6.0 W) times ((T1 - 42 C)/(T2 - 42 C))^1.25 at run 1's part means; run 1's own gas share is bounded
  below by its Raithby-Hollands increment over (f - 1); above 950 C that bound is scaled with the button's
  temperature (`run2_convection_on_run1_stage`).
- **Current:** HeatWave's V/I at 800, 1000 and 1200 C [pub] fitted as R(T), quadratic, as run 5 does; I = (P/R)^0.5.
- **Cool-down tail:** least-squares fit of ln(T - 22 C) over run 1's 18 to 30 min, extrapolated
  (`run1_cooldown_extrapolation`); REQ-310 cycle = run 5's cycle - its cool step + max(cool step, run 1's time)
  (`req310_cycle_corrected`).
- **Thermal growth:** posts, plate, alumina stem and button above the stage flange minus the cross's lower arm, with
  run 10's 304 and alumina expansion coefficients at run 1's part temperatures, steady and through the heat-up
  history; variant b runs the posts from their maximum and the flange (`stage_thermal_drift`).
- **Stand and furnace axis:** 260 mm 6061 stand from room to run 1's KF adapter temperature; furnace body
  (282.8 mm, carbon steel 12e-6/K, agent-proposed) and platform at run 5's shell temperature (`stand_growth`,
  `furnace_axis_rise`).
- **Stage heat capacity:** run 4's CAD masses times specific heats near 700 C (alumina and quartz 1.1, steel
  0.55 J/g K).
- **Furnace gas load:** run 5's molar cp constants applied to BYU A, and run 1's cp(T) for BYU A integrated from
  22 to 750 C times run 2's inlet mass flow (`furnace_gas_load_byuA_1200sccm_750C`).

The inputs this script adds itself are in the block marked `HAND-CALCULATION INPUTS`; numbers that exist only in
prose are read from the stating line by `prose()` and fail loudly if that line changes.

## Limits, and what was not checked

- The corrected stage power is a scaling of run 2 onto run 1's temperatures, not a coupled solution; run 1's gas
  share is a lower bound. A coupled run (run 2's plume with run 1's stage) would settle items 2, 4 and 5.
- The drift uses part means (heat-up maxima scaled by each part's steady mean-to-maximum ratio) and approximate
  stack lengths from run 1's geometry; expansion coefficients carry about 11 %. Run 1's heat-up ramps at 100 C/min;
  the growth window is taken as 5 to 15 min after the ramp ends. The stands are not in run 1: their top is taken
  at the KF adapter flanges' temperature (an upper bound).
- Run 1's cool-down starts from a 779 C substrate, run 5's from 750 C (under a minute's difference).
- Not checked: the viewport glass's stress under run 2's convection (REQ-308; only the two runs' glass boundary
  temperatures were compared); the PEEK stage connector under run 2's convection (run 1 gives it 144 C, at its
  glass transition, with the heater at 1200 C); the fish-spine beads and the BeCu inline connector's temperature (no
  run models them); the camera bracket's own geometry; a second model of the furnace's holding power; run 4's frame
  under thermal load; run 3's chemistry at 88 kPa or with a hotter stage (only the scaling is stated).

## Files

- `crosscheck.py`: reads the runs' committed outputs, writes everything below. Rerun from the repository root:
  `python simulation/integration/xcheck-thermal-flow-power/crosscheck.py` (numpy, matplotlib).
- `out/crosscheck.json`: every row (values, sources, kinds, verdicts), the hand calculations and the run 3 hash
  audit.
- `out/tables.md`: the tables below.
- `out/fig_crosscheck.png`: the figure above (simulation and hand calculation).

## Tables

<!-- BEGIN TABLES (crosscheck.py) -->

### A. Run 2 (CFD) into run 3 (gas chemistry)

Which run 2 outputs run 3's final results used, and the residence and hold-up each assumed.

| Quantity | Run 2 value (file:line) | Run 3 value (file:line) | Difference | Within the stated uncertainties? | If not, which should move, and the corrected value |
|---|---|---|---|---|---|
| profiles.csv version used | 1.1 [sim] `simulation/cfd/out/profiles.csv:1` | 1.1 [sim] `simulation/gas-chemistry/out/cfd_rerun/cfd_rerun.json:4` | none | yes | Same version (1.1, 13 cases). |
| profiles.csv SHA-256 | f74e70c2cb8b (hashed now) [sim] `simulation/cfd/out/profiles.csv` | f74e70c2cb8b (recorded by run 3) [sim] `simulation/gas-chemistry/out/cfd_rerun/cfd_rerun.json:3` | none | yes | Identical: run 3's chemistry on run 2's field ran on the committed file. |
| Run 2 files run 3 recorded by hash (18 files: tube profiles, exposure walks, cell summaries) | 18 committed [sim] `simulation/cfd/` | 16 of 18 match [sim] `simulation/gas-chemistry/out/cfd_rerun/tube_rtd.json, simulation/gas-chemistry/out/cfd_rerun/tube_variants.json, simulation/gas-chemistry/out/cell/cell_exposure.json` | 2 hashes differ | yes (values) | 2 stale: run 2 rewrote summary_base-m4 and summary_purge200-m4 at 893347f after run 3 read them at 70cf57f; the hot-exposure times run 3 used are unchanged (largest difference 0.0e+00 s, checked here); only the purge case's tracer fields changed, which run 3 does not use. Rerun `cell_exposure.py` to refresh the hashes; no number moves. |
| Preheat: gas time in the 200 mm heated zone, 1200 sccm BYU A, 750 C | 0.904 s (exposure walk) [sim] `simulation/cfd/tube/out/exposure_byuA-1200sccm-750C-medium.json:16` | 0.881 s (66.0 cm3 over the flow at 750 C, 1 atm; REQ-302 note and simulation/reactor method) [hand] `requirements/requirements.yaml:235` | -0.0227 s (-3 %) | yes (2.6 %) | Agree: plug flow over the heated volume misses only the profile ends (run 2's own reading). |
| Preheat: time within 50 K of the set point | 0.804 s (exposure walk, with diffusion) [sim] `simulation/cfd/tube/out/exposure_byuA-1200sccm-750C-medium.json:43` | 0.833 s (run 3's own nominal plug flow) [sim] `simulation/gas-chemistry/out/cfd_rerun/cfd_rerun.csv:9` | +0.0288 s (+4 %) | yes | Run 3's nominal wall model holds the gas 4 % longer than run 2's walk and 8 % longer than run 2's bulk (0.773 s in the same row); run 3 carries the difference as a stated −0.11 decade term on methane (`simulation/gas-chemistry/README.md:432`). No change. |
| Preheat: time within 25 K of the set point (REQ-302's 1 s) | 0.664 s [sim] `simulation/cfd/tube/out/exposure_byuA-1200sccm-750C-medium.json:34` | 0.88 s (REQ-302 note counts the heated zone, not 25 K) [hand] `requirements/requirements.yaml:235` | - | n/a (different definitions) | Both say REQ-302 fails at 1200 sccm; quote 0.66 s (within 25 K) or 0.90 s (heated zone), not 0.88 s, with the definition stated. |
| Tube transit, inlet to cell (gas switch delay, REQ-304) | 7.14 s [sim] `simulation/cfd/tube/out/exposure_byuA-1200sccm-750C-medium.json:7` | 7.2 s (run 3 plug flow, S2 sweep) [sim] `simulation/gas-chemistry/out/sweeps/S2_flow.csv:8` | +0.0605 s (+1 %) | yes | Agree within 2 %. |
| Gas temperature entering the cell (tube outlet, x = -32 mm) | 42.1 C [sim] `simulation/cfd/out/profiles.csv:754` | run 2's cell field (run 3 holds the tube's exit gas in run 2's cell temperature bands; no inlet temperature of its own) [sim] `simulation/gas-chemistry/README.md:393` | - | yes | Consistent: run 3 takes the cell's temperatures from run 2. Run 1's 250 C tube tip (table B) would warm it to 60 to 90 C (run 2's estimate), below any band run 3 counts (100 C and up). |
| Cell: time above 600 C per parcel | 0.106 s [sim] `simulation/cfd/cell3d/out/summary_base-m4.json:260` | 0.106 s (600-700 plus 700-750 band) [sim] `simulation/gas-chemistry/out/cell/cell_exposure.json:94` | +0 s (+0 %) | yes | Run 3 took run 2's bands exactly. |
| Cell: hold-up (mass of gas over mass flow) at 1200 sccm | 77.1 s [sim] `simulation/cfd/cell3d/out/summary_base-m4.json:229` | 77.1 s [sim] `simulation/gas-chemistry/out/cell/cell_exposure.json:32` | +0 s (+0 %) | yes | Same file (hash matches). |
| Cell gas volume | 1.93 L (meshed domain) [sim] `simulation/cfd/cell3d/out/summary_base-m4.json:224` | 1.9 L (quoted from run 2) [sim] `simulation/gas-chemistry/README.md:389` | rounding | yes | Same domain. See table F for the other volumes in the records. |
| Substrate temperature the cell field assumes | 750 C (coupon held at 750 C) [sim] `simulation/cfd/cell3d/out/summary_base-m4.json:5` | 750 C [sim] `simulation/gas-chemistry/out/cell/cell_exposure.json:142` | +0 C (+0 %) | yes | Same. But run 2 held the button at 800 C, while a 750 C coupon needs about 889 to 924 C (runs 1 and 2, table B): a hotter stage lengthens the cell's hot exposure (not recomputed). |
| Cell pressure | 101,325 Pa [sim] `simulation/cfd/cell3d/cell_case.py:237` | 101,325 Pa [sim] `simulation/gas-chemistry/scripts/pfr.py:28` | 0 | yes | Both 1 atm. Run 5 uses 88 kPa (table C): if the cell vents to Provo ambient, every run 2 and run 3 time shrinks by 13 %. |

### B. Run 2 (CFD) against run 1 (thermal FEA of the cell)

Run 1 treats the cell gas as a stagnant conductor (natural convection only as a Raithby-Hollands multiplier on k); run 2 solves the buoyant flow with the stage at fixed temperatures.

| Quantity | Run 1 value (file:line) | Run 2 value (file:line) | Difference | Within the stated uncertainties? | If not, which should move, and the corrected value |
|---|---|---|---|---|---|
| Heat from the hot stage to the gas | 14.4 W (lower bound: run 1's Raithby-Hollands increment 16.0 W over (f-1) = 1.11, BYU A, 750 C set point) [hand] `simulation/thermal-fea/out/cell/coarse/byuA_750_bare_RH.json:22` | 111.9 W (button and stem 66.8, carrier 39.1, coupon 6.0; button 800 C, carrier 720 C) [sim] `simulation/cfd/cell3d/out/summary_base-m4.json:29` | +97.5 W (+677 %) | no | Run 1 should move. Its stagnant-gas model (+6.4 W for convection at 950 C) cannot carry the plume run 2 resolves (mesh +-1.5 %). Run 2's per-part heat scaled to run 1's part temperatures, (T - 42 C)^1.25: 88 W at the 750 C set point and 115 W at 950 C. Corrected heater power = run 1's power - its own gas share (H2/Ar, >= 14 / 18 W) + that: about 156 W at 750 C and 221 W at 950 C (against 82 and 124 W). At a fixed set point this is an upper estimate (the carrier and coupon would run cooler); holding the substrate temperature instead needs a higher set point and more power. |
| Heater button for a 750 C coupon | 909.3 C (thermocouple set point, interpolated in run 1's steady cases (hand)) [sim] `simulation/thermal-fea/out/cell/coarse/h2ar60_950_bare.json:193` | 889.3 C (run 2's coupon model, coupon centered as in run 1; 924 C with the coupon at y = 4 mm) [sim] `simulation/cfd/cell3d/out/coupon_conduction_base-m4.json:18` | -20 C (-2 %) | yes | Agree within 20 K like for like (run 2's contact and emissivity brackets span 873 to 1069 C, coupon off center). The design's 4 mm offset adds 34 K in run 2. Both are far above the 800 C button run 2's CFD used (README section 6 already says so) and above run 5's 855 C (table C). |
| Gas entering the cell, and the heat the through-flow carries | no inflow (stagnant gas; Re about 10 at 1200 sccm) [sim] `simulation/thermal-fea/README.md:406` | 41.9 C (exhaust 37.5 C: the through-flow takes 0.15 W (mdot cp dT, cp 2158 J/kg K from run 1's handcalc)) [sim] `simulation/cfd/cell3d/out/summary_base-m4.json:6` | - | yes | Run 1's neglect of the through-flow is justified: it carries well under 1 W. What run 1 misses is the plume inside the cell (row 1). |
| Coupon temperature range, coupon centered on the button | 74.5 K (950 C set point, coupon at 779 C) [sim] `simulation/thermal-fea/out/cell/coarse/h2ar60_950_bare.json:184` | 77.6 K (coupon mean 750 C) [sim] `simulation/cfd/cell3d/out/coupon_conduction_base-m4.json:22` | +3.11 K (+4 %) | yes | Agree within 4 %. Run 2's statement that the two are 'the same order' holds only for this like-for-like pair. |
| Spread over the central 16 mm (forest footprint), coupon centered | 20.9 K (950 C set point, 779 C coupon; 11.8 K at the 750 C set point) [sim] `simulation/thermal-fea/out/cell/coarse/h2ar60_950_bare.json:195` | 48.5 K [sim] `simulation/cfd/cell3d/out/coupon_conduction_base-m4.json:24` | +27.6 K (+132 %) | no | Neither should be quoted alone for REQ-301 (10 K band): the two stage models differ in how the button heats the carrier (run 1: a 1.35 mm gas-filled recess and a rim contact; run 2: full-face contact at 1500 W/m2K). POC-302's carrier thermocouples decide. |
| Coupon position (y, toward the viewport) | 0 mm (centered) [sim] `simulation/thermal-fea/cell/geometry.py:237` | 4 mm (as in design/growth/cad/model.py (forest at y = 4)) [sim] `simulation/cfd/README.md:428` | 4 mm | no | Run 1 should move (or say so): the design puts the coupon 4 mm toward the viewport, which run 2 finds widens the coupon range from 78 to 172 K and raises the button 34 K. Run 1's 21 K footprint spread is for a centered coupon. |
| Quartz tube tip temperature (gas side of the cell inlet) | 249.8 C (950 C set point, irradiated by the stage, preheater off) [sim] `simulation/thermal-fea/out/cell/coarse/h2ar60_950_bare.json:124` | 41.9 C (fixed wall in the cell CFD) [sim] `simulation/cfd/README.md:439` | -208 C (-83 %) | no (bounded) | Run 2 already bounds it: 60 to 90 C gas in the tube's last 25 mm. No design consequence. |
| Cell walls (cross) | 52.1 C (range 29-112 C) [sim] `simulation/thermal-fea/out/cell/coarse/h2ar60_950_bare.json:36` | 29.9 C (fixed) [sim] `simulation/cfd/README.md:438` | -22.2 C (-43 %) | no (small effect) | Run 2's fixed walls are 22 K below run 1's mean; plume speed scales with the root of the stage-to-wall difference (1.5 %). No change needed. |
| Viewport glass | 90 C (min 46 C) [sim] `simulation/thermal-fea/out/cell/coarse/h2ar60_950_bare.json:201` | 49.9 C (fixed) [sim] `simulation/cfd/README.md:439` | -40.1 C (-45 %) | no (small effect) | Affects only the purge study's near-window buoyancy; the purged-sleeve verdict (below 1e-6) has decades of margin. |
| Film coefficient on the coupon top (referred to the 42 C inlet gas) | - (run 1 uses gas conduction, not a film coefficient) [sim] `simulation/thermal-fea/README.md:57` | 20.8 W/m2K (face mean; carrier 24.4 W/m2K) [sim] `simulation/cfd/cell3d/out/htc_base-m4.csv` | n/a | n/a | Run 1's hand calculation (`simulation/thermal-fea/out/handcalc/handcalc.json`, stage_loss) puts 69 W into the gas at 750 C in BYU A (with Raithby-Hollands, walls at 47 C, `simulation/thermal-fea/handcalc.py:115`), 27 W/m2K over its 36 cm2: the same size as run 2's. Run 1's FEA uses neither, which is row 1's gap. |
| KF O-ring on the quartz tube | 31.5 C (preheater off) [sim] `simulation/thermal-fea/out/cell/coarse/h2ar60_950_bare.json:222` | 50 C (30 to 50 C, preheater at 600 to 1000 C) [sim] `simulation/cfd/README.md:62` | +18.5 C (+59 %) | yes | Both far below the 204 to 210 C FKM ratings (run 10). Agree. |
| Tube outlet position | -32 mm (-44/2 - 10) [sim] `simulation/thermal-fea/cell/geometry.py:190` | -32 mm [sim] `simulation/cfd/out/profiles.csv:754` | 0 | yes | Same geometry. |

### C. Run 1 (thermal FEA) against run 5 (power and utilities)

Run 5's 750 C is a substrate temperature (its table's `t_sub_c`, button 855 C); run 1's 750 and 950 C are heater thermocouple set points (substrate 638 and 779 C). Rows compare at the same substrate temperature by interpolating run 1's steady cases.

| Quantity | Run 1 value (file:line) | Run 5 value (file:line) | Difference | Within the stated uncertainties? | If not, which should move, and the corrected value |
|---|---|---|---|---|---|
| What '750 C' means | set point (thermocouple) (substrate 638 C) [sim] `simulation/thermal-fea/out/cell/coarse/h2ar60_750_bare.json:25` | substrate (button 855 C) [sim] `simulation/power-utilities/out/stage_heater_nominal.json:283` | - | - | Different quantities: compare at equal substrate temperature (next rows). Recipes, REQ-301 and run 2 mean the substrate. |
| Stage power to hold a 750 C substrate | 115.6 W (H2/Ar 60/40, set point 909 C, interpolated here) [sim] `simulation/thermal-fea/out/cell/coarse/h2ar60_{550,750,950,1100,1200}_bare.json` | 123.6 W (Ar 400/H2 200/C2H4 100; BYU-type 1200 sccm: 146 W) [sim] `simulation/power-utilities/out/stage_heater_nominal.json:267` | +8.04 W (+7 %) | yes (between themselves) | Agree within 7 % on different gases, but both rest on weak convection (run 5's gas share 25%; run 1 stagnant). With run 2's convection (table B): about 208 W (uncertain both ways, see table B). |
| Supply current for a 750 C substrate | 12.3 A (run 1's 116 W through HeatWave's R(T) at 909 C) [hand] `simulation/validation-data/thermal/part_ratings_compiled.csv:56` | 12.9 A [sim] `simulation/power-utilities/out/stage_heater_nominal.json:272` | +0.528 A (+4 %) | yes | Both exceed G84's 10 A. With run 2's convection: about 208 W and 16.5 A (interpolated between the corrected 750 and 950 C set points); a 950 C substrate (set point 1192 C; run 1's 191 W, 317 W with run 2's convection): 18.1 A at 17.6 V. Run 5's 20 V 20 A supply covers all; the BeCu connector's 20 A rating too; HeatWave's 9.5 A (vacuum, 1200 C) does not, so the button's current limit is the open question. |
| Where the BOM's 10 A supply runs out (substrate temperature) | 585.8 C (run 1's power meets 10 A x R(T) at a 681 C set point; 10.7 A needed at the 750 C set point) [hand] `simulation/thermal-fea/out/cell/coarse/h2ar60_{550,750,950,1100,1200}_bare.json` | 480 C (stalls) [sim] `simulation/power-utilities/out/output.json:66` | -106 C (-18 %) | no | Run 5's model loses more heat at low temperature than run 1's, so it stalls about 100 K lower; both say G84 (Z20-10-U) cannot hold REQ-301's 750 C substrate, so the disagreement changes no decision. |
| Button (thermocouple) minus substrate at a 750 C substrate | 159.3 K (1.35 mm gas-filled recess; interpolated here) [sim] `simulation/thermal-fea/out/cell/coarse/h2ar60_{550,750,950,1100,1200}_bare.json` | 104.6 K (flat face, gas gap 0.10 mm (simulation/power-utilities/model/stage_heater.py:73)) [sim] `simulation/power-utilities/out/stage_heater_nominal.json:266` | -54.7 K (-34 %) | no | Run 5 should move: its gap (0.10 mm, 0.02 to 0.5) leaves out the button's 1.35 mm recess that run 1 found carries most of the drop; run 2's coupon model gives 139 K centered and 174 K at y = 4 mm. Corrected button for a 750 C substrate: about 909 C. Effect on current small (R rises 1 %). |
| Button for a 900 C substrate (REQ-312 infiltration) | 1,122 C (H2/Ar 60/40, 170 W; interpolated here) [sim] `simulation/thermal-fea/out/cell/coarse/h2ar60_{550,750,950,1100,1200}_bare.json` | 1,123 C (Ar/C2H4, 139 W) [sim] `simulation/power-utilities/out/stage_heater_nominal.json:518` | +1.54 C (+0 %) | yes | Agree within 2 K at 900 C (run 5's low-conductivity Ar/C2H4 widens its gap drop), 78 K under the button's 1200 C rating. |
| Heat to the cooling water at a 750 C substrate (hold) | 63.9 W (bare coil, interpolated here) [sim] `simulation/thermal-fea/out/cell/coarse/h2ar60_{550,750,950,1100,1200}_bare.json` | 105.1 W (0.85 x 124 W; peak in run_model 105 W) [sim] `simulation/power-utilities/out/run_model.json:13` | +41.2 W (+64 %) | no | Run 5 should move its share: run 1's coil takes 55% of the heater power (bare; 55% at 950 C), not 0.75 to 0.95; the rest leaves the cell's outside to the room. |
| Chiller (IF-13) rating each run recommends | 150 W (covers 129 W worst case) [sim] `simulation/thermal-fea/README.md:20` | 200 W (covers 127 W peak) [sim] `simulation/power-utilities/README.md:198` | +50 W (+33 %) | no (if run 2 is right) | Run 1's 150 W should move. With run 2's convection the heater power rises to about 287 W for a 900 C substrate (REQ-312, 30 to 120 min) and 317 W for 950 C (REQ-301's top); at run 1's coil shares (55% bare to 68%, four turns on the stage arm) the water takes 159 to 197 W and 175 to 217 W. Run 5's 200 W (the integration pass's IF-13 figure) is at its limit; about 250 W at 20 C leaves margin, or POC-302 measures the stage's convective loss first. |
| Stage heat capacity (first column: hand calculation from run 4's CAD masses) | 33.4 J/K (button, carrier, clamps, screws, coupon from run 4's CAD masses x cp near 700 C (alumina, quartz 1.1; steel 0.55 J/g K); plate and posts add 52 J/K more) [hand] `simulation/structural/out/masses.md:55` | 27 J/K (20 to 35 J/K, agent-proposed) [hand] `simulation/power-utilities/model/stage_heater.py:81` | -6.4 J/K (-19 %) | partly | The button-plus-carrier lump is at the top of run 5's range; the plate and posts (in run 1's model, not run 5's) double it and set the slow tail of the cool-down (next rows). |
| Cool-down, heater off in Ar: time to 200 C | 10 min (from the 950 C set point (779 C substrate)) [sim] `simulation/thermal-fea/out/cell/transients.json:62` | 5.33 min (from the 750 C substrate, 1000 sccm Ar) [sim] `simulation/power-utilities/out/timeseries_run_fast.csv:188` | -4.67 min (-47 %) | no | Run 5's lump cools about twice as fast once the stage is below about 300 C. |
| Cool-down: time to 100 C | 24 min [sim] `simulation/thermal-fea/out/cell/transients.json:64` | 8.83 min [sim] `simulation/power-utilities/out/timeseries_run_fast.csv:209` | -15.2 min (-63 %) | no | Run 5 should move (it lumps 27 J/K; run 1 resolves the posts, plate and shield that feed heat back). |
| Cool-down: time to 50 C (the recipe's unload condition, REQ-310) | 43.5 min (run 1's tail extrapolated (tau 19.9 min; 77.8 C at 30 min)) [hand] `simulation/thermal-fea/out/cell/coarse/cooldown_950_ar_dt30.json` | 13.7 min (recipe until below 50 C (simulation/power-utilities/model/run_model.py:145)) [sim] `simulation/power-utilities/out/timeseries_run_fast.csv:238` | -29.8 min (-69 %) | no | Run 5 should move: the cool step is set by the stage, not by the 14.1 min purge-out. Run 1's stagnant gas makes its tail slow by an unknown amount (natural convection in Ar is left out); the two runs bracket the step. |
| REQ-310 cell time per run (limit 45 min) | 71.4 min (run 5's cycle with run 1's cool-down to 50 C; 52 min if the robot may pick at 100 C; 45 min needs a pick at 129 C (17.2 min of cooling)) [hand] `simulation/thermal-fea/out/cell/coarse/cooldown_950_ar_dt30.json` | 41.9 min (cool step 14.1 min; 10.5% of samples over 45 min) [sim] `simulation/power-utilities/out/run_model.json:302` | -29.4 min (-41 %) | no | With run 1's cool-down REQ-310 fails by 7 to 26 min (pick at 100 or 50 C) unless the robot may pick at about 129 C or hotter, or the stage is cooled (gas jet, lighter carrier, cooled posts). Natural convection in Ar, which run 1 leaves out, would have to make the cool-down 2.5 times faster than run 1's for a 50 C pick, or 1.4 times for a 100 C pick; a heater-off cool-down in POC-302 settles it. Run 1 starts 29 K hotter (779 C substrate), worth under a minute. The unload limit (envelope `robot_pick_below_C` 60, a placeholder; overview question 91) is the number to settle. |
| Heat step: the recipe file against run 5's S8 cycle (REQ-301 ramp, REQ-310 growth) | 20 C/min ramp, 15 min growth (run 5's baseline cycle with these steps: 89.4 min in the cell) [design] `control/recipes/baseline-grow-and-indent.yaml:27` | 150 C/min ramp, 10 min growth (S8 heat step 5.83 min (ramp plus 60 s settle); cycle 41.9 min) [sim] `simulation/power-utilities/model/run_model.py:202` | - | no | The recipe file should move to S8's steps: its 20 C/min is under REQ-301's 100 C/min and its 15 min growth (`control/recipes/baseline-grow-and-indent.yaml:34`) over REQ-310's 10 min, and it still names the furnace boat. Run 1 supports S8's settle: its substrate is within 5 K of steady at 600 s, the first output after its 100 C/min ramp ends. |
| Cell pressure | 101,325 Pa (gas tables) [sim] `simulation/thermal-fea/literature/properties.yaml:2718` | 88,000 Pa (Provo ambient plus the check valve) [sim] `simulation/power-utilities/model/stage_heater.py:66` | -1.33e+04 Pa (-13 %) | no | The records decide, and they disagree with the BOM: REQ-306 says 760 Torr by default (`requirements/requirements.yaml:341`) and REQ-301 1 atm, but the downstream pressure valve G46 is an option at quantity 0 (`bom/bom.csv:83`), so the cell vents through the check valve at about 88 kPa, as run 5 assumes. If G46 is built, run 5 should move: its purge-out at 1000 sccm lengthens from 14.1 to 16.2 min and its cycle from 41.9 to 44.0 min. If the cell runs at ambient, REQ-306 should say so and runs 2 and 3 move: residence and hold-up times shrink 13% (REQ-302's 0.66 s becomes 0.58 s; the hold-up 77 s becomes 67 s) and run 3's partial pressures by the same factor. Run 1's temperatures barely change (gas conduction does not depend on pressure). |
| Stage cools below 60 C after a mains loss (REQ-932 UPS) | 37.4 min (run 1's tail extrapolated) [hand] `simulation/thermal-fea/out/cell/coarse/cooldown_950_ar_dt30.json` | 12 min [sim] `simulation/power-utilities/README.md:53` | -25.4 min (-68 %) | no | Run 5 should move; the UPS hold times (1.3 to 3.6 h at end of life with margin, `simulation/power-utilities/out/run_model.json:1538`) still exceed it, so no change to SF12. |

### D. Run 1 temperatures into run 4 (structural): thermal growth and drift

Run 4 applied no thermal load; it lists thermal drift as not modeled and asks run 1 for it. Estimated here from run 1's part temperatures (steady means and the heat-up history of part maxima, scaled to means by each part's steady mean-to-max ratio) and run 10's expansion coefficients.

| Quantity | Run 1 / hand value (file:line) | Run 4 value (file:line) | Difference | Within the stated uncertainties? | If not, which should move, and the corrected value |
|---|---|---|---|---|---|
| Thermal loads applied in the structural model | not applicable [sim] | none [sim] `simulation/structural/README.md:227` | - | - | Run 4 should add the drift below to its imaging budget (or run 1 to its hand-off). |
| Substrate rise relative to the cross center, steady 950 C set point | 210.2 um (posts 154, stem 57, button 54 up; -Z arm 68 down; CTE +-11 %) [hand] `simulation/thermal-fea/out/cell/coarse/h2ar60_950_bare.json:146` | - (not modeled) [sim] | - | - | Each run moves the forest's base about a quarter of a millimeter relative to the cell, and hence relative to a reference edge on the cell (run 4's handoff No. 8). |
| Substrate drift during a 10 min growth step (S8 cycle) | 7.73 um (t = 857 to 1457 s of run 1's heat-up; 0.6 um/min mid-window; 9 um and 0.8 um/min if the posts follow their slow foot) [hand] `simulation/thermal-fea/out/cell/coarse/heatup_950_dt20.json` | 2 um (REQ-401, 1 sigma) [design] `requirements/requirements.yaml:561` | 3.9 to 4.4 x REQ-401 | no | Against REQ-401's 2 um the drift is 3.9 to 4.4 times too large if height is read against a cell-fixed reference; it cancels if the forest's base (the coupon's top edge) is in every frame. REQ-405 (0.5 um over the first 5 um): 0.6 to 0.8 um per minute uses the 0.5 um within a minute of incubation. Run 4's reference edge should be on the carrier or coupon, not the cell. The drift is largest during the ramp (213 um in the first 10 min). |
| Cell stand vertical growth (camera on the deck vs on the stands) | 55.9 um (260 mm 6061, top at 41 C (the KF adapters; upper bound, stands not in run 1)) [hand] `simulation/thermal-fea/out/cell/coarse/h2ar60_950_bare.json:99` | camera carried by the stands (run 4's recommendation) [sim] `simulation/structural/HANDOFF.md:26` | - | - | Common to cell and a stand-carried camera, so run 4's choice removes it; a deck-mounted camera would see it, 8.9 um of it during the 10 min growth (the adapters warm 3.0 K then; run 1's heat-up). A stand-carried bracket grows 2.3 um per K per 100 mm of 6061 between the cradle and the camera's axis, so it must change by well under 1 K during a growth, or the height is read against the coupon's edge (run 4's hand-off No. 9; bracket geometry not drawn yet). |
| Furnace bore axis against the cell axis (0.5 mm tube clearance) | 88.6 um (furnace body and 1/2 in. platform rise 145 um (shell 61 C, run 5; platform 11 um) minus the stand's 56 um; upper bound) [hand] `simulation/power-utilities/out/furnace_nominal.json:110` | 309.5 um (500 N collision, recommended bench) [sim] `simulation/structural/out/checks.json:270` | sum 398 of 500 um | yes (margin shrinks) | Sum 398 um against 500 um: still clear on the recommended bench, about 102 um left. The furnace stays hot all day, so this offset is set once; the shims (+-4.5 mm, `design/growth/cad/groups/frame.py:392`) should be set with the furnace hot. As designed (0.71 mm collision) it fails anyway. |
| Furnace mass | 18 kg (MTI manual, S50-LVT (same family); also run 5's furnace.py) [pub] `cad/library/mti/OTF-1200X-S/RECONSTRUCTION.md:22` | 35 kg (MTI product page, used by run 4) [pub] `simulation/structural/out/masses.md:8` | +17 kg (+94 %) | no | Run 4's 35 kg is the maker's page for this model; the CAD library and run 5 still say 18 kg. Only run 5's heat-up and cool-down of the shell (5000 J/K, `simulation/power-utilities/model/furnace.py:45`) would change; holding power does not. Update the CAD library (run 4's handoff No. 20). |

### E. Run 5 (power) against run 4 (structural) and run 10 (validation data)

| Quantity | Run 5 value (file:line) | Run 4 / Run 10 value (file:line) | Difference | Within the stated uncertainties? | If not, which should move, and the corrected value |
|---|---|---|---|---|---|
| Scroll pump model and line frequency | Agilent IDP-3 (IDP3B01) (115 V 60 Hz, 2.0 A running) [pub] `simulation/power-utilities/data/devices.csv:4` | 3200 rpm (53.3 Hz) (IDP-3 manual, 60 Hz) [pub] `simulation/structural/README.md:150` | none | yes | Same pump on 60 Hz mains; 53.3 Hz forcing is consistent with run 5's 115 V 60 Hz nameplate. |
| HeatWave 102746 vacuum operating points (800, 1000, 1200 C) | 49.8, 64.1, 88.4 W [pub] `simulation/power-utilities/model/stage_heater.py:54` | 49.8, 64.1, 88.4 W [pub] `simulation/validation-data/thermal/part_ratings_compiled.csv:56` | 0 | yes | Identical (run 10 checked 10 of 10). Run 5's fit is within 3.0 % (`simulation/power-utilities/out/stage_heater_checks.json:15`); run 1's vacuum check runs hot (96.2 W at 1000 C, `simulation/thermal-fea/out/cell/coarse/vacuum_1000_button.json`) unless the alumina emissivity is about 0.24, so run 1's powers are upper bounds on radiation; its emissivity-0.30 cell case is 8.8 W lower at the 950 C set point. |
| Stage current against the inline connector (G11b) and heater rating | 12.9 A (BYU-type 1200 sccm 14.1 A; infiltration 900 C 12.3 A) [sim] `simulation/power-utilities/out/stage_heater_nominal.json:272` | 20 A (BeCu connector; heater rated 1200 C (simulation/validation-data/thermal/part_ratings_compiled.csv:54)) [pub] `simulation/validation-data/thermal/part_ratings_compiled.csv:67` | 7.1 A margin | yes | Under the connector's rating (30 % margin at the BYU-type flow; with run 2's convection 16.5 A for a 750 C substrate and 18.1 A for 950 C, 17 and 10 % margin; the feedthrough's power pins (G12) are also rated 20 A, `simulation/validation-data/thermal/part_ratings_compiled.csv:71`); the button element's own current limit is not published (HeatWave's 9.5 A at 1200 C is for vacuum). |
| Furnace holding power at 750 C | 188.8 W [sim] `simulation/power-utilities/out/furnace_nominal.json:73` | 162 to 324 W (no MTI figure; run 5's check against Carbolite's holding ratios scaled to the MTI) [hand] `simulation/power-utilities/README.md:125` | - | - | No second model of the furnace in the wave; only its gas load can be checked (next row). |
| Furnace gas load: 1200 sccm BYU A heated to 750 C | 31.4 W (run 5's formula (constant molar cp) applied here to BYU A) [hand] `simulation/power-utilities/model/run_model.py:303` | 35.3 W (run 2's mass flow x run 1's cp(T) for BYU A, integrated from room to 750 C) [hand] `simulation/cfd/cell3d/out/summary_base-m4.json:13` | +3.97 W (+13 %) | yes | Agree within 13% (ethylene's cp rises with temperature). Either adds 17% to 19% to the furnace's 750 C hold; the gas gives the heat up again before the cell (run 2: 42 C at the tube outlet), so it is furnace and tube load, not cell or chiller load. |

### F. Cell gas volume in the records

Volumes for the cell (with or without lines) that different files use.

| Volume | Value (file:line) | Ratio | Which should move |
|---|---|---|---|
| run 2 CFD domain: cross, gate nipple to the closed gate, top nipple, exhaust adapter; stage and tube removed | 1.93 L [sim] `simulation/cfd/cell3d/out/summary_base-m4.json:224` | 1.00 x run 2 | Cell only, as meshed: right for the plume, hold-up and switching. |
| run 3, from run 2 | 1.9 L [sim] `simulation/gas-chemistry/README.md:389` | 0.99 x run 2 | Same as run 2. |
| run 5's purge-out (6 volumes), = IF-12's text | 2.92 L [design] `simulation/power-utilities/model/run_model.py:165` | 1.52 x run 2 | Consistent with run 2: 1.93 L plus the gate valve body, preheat tube, tee and lines (IF-12's components) is about 2.9 L. Keep for REQ-310's purge-out. |
| IF-12 text: cross 1.48, gate valve 0.60, tube 0.25, exhaust 0.20, top 0.10, lines 0.3 | 2.92 L [design] `docs/interfaces.md:209` | 1.52 x run 2 | The component estimate; keep. |
| safety README | 2.95 L [design] `design/safety/README.md:216` | 1.53 x run 2 | Within 1 % of IF-12's 2.92 L; keep. |
| IF-12 table, DEC-983: the purge calculation | 4.31 L [design] `docs/interfaces.md:35` | 2.24 x run 2 | A conservative bound (1.48 x IF-12's component sum) for the flammable-gas purge; fine for safety, but state that REQ-310's cycle uses 2.92 L (run 5: 48.7 min with 4.31 L). |
| control envelope: placeholder for a 46 mm x 1 m hot-wall tube | 1.66 L [design] `control/envelope.yaml:38` | 0.86 x run 2 | Should move to IF-12's value (the hot-wall tube is gone). |
| REQ-306 leak-rate conversion | 1.2 L [design] `requirements/requirements.yaml:343` | 0.62 x run 2 | Should move to the cell's volume (it sizes the leak check). |

<!-- END TABLES -->
