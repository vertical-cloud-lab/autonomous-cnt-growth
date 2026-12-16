# Option C over time: two-way transients, time-dependent chemistry, catalyst kinetics and deposition (issue 84)

**SIMULATED, agent-run, nothing measured (2026-12-16).** Option C is the proposed hot-wall baseline (DEC-340,
agent-proposed; DEC-301 stays Rob's and Sterling's call). This folder is stacked on PR 89's steady sweep
([`../sweep-c/README.md`](../sweep-c/README.md)) and asks what changes over time: when the furnaces heat up, when a
cold carrier is loaded, when the growth gas is switched on, during the cool-down and the unload, and over hundreds of
runs. Every number below comes from a model; the tests that would check them are listed at the end.

PR 89 found that in option C the heat transfer is not the limit (coupon 11 to 16 K below the furnace and uniform
within 3 K, window under 3.5 MPa, seals under 50 °C), that ethylene breakdown sets the operating window (preheat off
or at most 650 °C, growth furnace 725 to 775 °C, 1,000 to 1,700 sccm at recipe A's ratio), and that the window's
low-flow and preheat edges hinge on the unmeasured furnace wall profile and on which chemistry-to-growth link holds.
Those findings chose the cases here.

## In plain words

1. **Over time, the steady window still holds.** No transient takes the coupon, the window or the seals past a limit.
   Loading a cold carrier raises the window flat's peak tension from 2.96 to 3.08 MPa (limit 3.5 MPa, half the
   7 MPa design tension); the cold carrier and sled themselves peak at 2.2 and 2.7 MPa about 30 s after they arrive. On the way out, the
   58 s stroke cools them to about 380 °C, and in the load lock they then peak at 1.0 MPa in argon and 1.4 MPa in
   helium. A carrier dropped straight from the hot zone into helium, which bounds the stroke's own cooling (not
   modeled for stress), reaches 3.2 MPa: the most the carrier, sled or coupon see in a cycle, and still under the
   limit.
   The end seals stay below 40 °C through the whole cycle (22 to 33 °C in the transient 1D tube, up to
   39 °C in PR 89's steady 1D model at the four points, [`deposition/out/deposition.json`](deposition/out/deposition.json);
   FKM is rated to 204 °C). At 1,700 sccm and 775 °C, the
   corner with the least margin, the window flat reaches 3.25 MPa during a load (3.12 MPa at steady); the other two corners peak at 3.08 MPa
   (1,000 sccm with the 650 °C preheat) and 2.92 MPa (1,700 sccm at 725 °C). Heating from
   cold and cooling down are gentler than a load, at the center and at the two corners run: the window's tension
   rises to its steady value (2.96 MPa, or 3.12 MPa at 775 °C) without passing it by more than 0.01 MPa, and falls
   to 0.5 MPa in the first hour of the cool-down.
2. **What the time-dependent picture adds is two delays, and together they cost 4 to 5 %, nearly all of it the gas's.** After a cold carrier
   arrives, the coupon comes within 2 K of its steady temperature in 5.8 to 6.4 min at the four points (6.1 min at
   the center; time constant 57 to 64 s); PR 87's cycle estimate assumed 2 to 5 min. After the valves
   switch to the growth gas, the gas reaches the catalyst at full strength 43 to 50 s later (within 1 % at 47 to
   55 s) at all four points. Built into whole runs through the new catalyst model, the gas's delay costs 4 to 5 % of
   the 10-minute forest at every point and water level (323 against 340 µm at the center, dry); the coupon's two-way
   heat-up changes it by under 1 % (slightly up, against a plain 60 s lag), because the Fe is fully reduced before the
   gas comes on either way. The twin should start
   its growth clock at the valve switch plus 40 s; its 60 s heat-up lag already matches the two-way run.
3. **The run's other times are close to PR 87's estimate, before bakes.** From a cold start the coupon settles 40 to 41 min
   after the furnace ramp begins (3.7 to 3.9 min after it ends) at the three points run. After a run, the carrier cools in the load lock to the robot's
   60 °C in 8.1 min in argon or 4.7 min in helium, against PR 87's lumped 17.2 and 7.4 min. With the longer heat step
   (6.7 min to the recipe's ready signal) and this shorter cool, PR 87's 32.4 to 52.7 min per run becomes 34.4 to
   45.3 min; the bakes (item 6) add 4.6 to 36.5 min per run on average.
4. **The coupon's absolute temperature matters more than any delay.** The two-way model puts the coupon 22.5 to 24.5 K below the furnace set point while it grows, 10 to 12 K
   cooler than PR 89's model at all four points; carried through the catalyst model, that
   alone changes the 10-minute forest by 16 to 18 % at every point (338 against 407 µm at the center, dry). The two models
   differ by about as much as the unmeasured furnace profile's own spread (item 8), so a coupon thermocouple and a furnace traverse (POC-301) are worth more than any refinement of the
   transients.
5. **Two-way coupling matters only in the first minutes after a cold load.** Holding the gas at its steady state (a
   one-way model) overstates the coupon's heating by up to 72 K at 1 min and says it settles 1.5 min early; with the
   gas left out (radiation only) the coupon settles at the same 6.1 min as the two-way run. At steady and through the
   gas switch, the gas moves the coupon by 1 to 2 K: switching to the growth gas cools it 1.6 K at the center (within 1 K of its new value 64 s after the
   switch), 0.7 K at 1,000 sccm with the preheat and 2.0 to 2.1 K at 1,700 sccm.
6. **Deposition: the window flats, not the tube, set the maintenance.** The hottest tube wall gains 2.7 to 27 nm of
   carbon per run at the center (BYU's measured coating rate to Li 2008's), 0.27 to 2.7 µm over 100 runs; each window
   flat gains 0.64 to 6.4 nm per run. That hardly touches the heat transfer (coupon +0.3 K at half the backlight) or
   the chemistry (the walls take under 0.03 % of the carbon fed), but the backlight falls 10 % within 1 to 3 runs and
   half within 1 to 18. Proposed bake (DEC-343): at 850 °C in dry air when the backlight falls to half, ended on the
   camera; 36.5 min per bake, every 1 to 8 runs, so 4.6 to 36.5 min per run, where PR 87 allowed 2 min.
7. **Which growth link holds: neither, as written.** A new catalyst model (Fe reduction, carbon uptake, ripening,
   layer growth and water and H₂ etching; 27 constants fitted on 278 observations from 46 literature conditions) was
   tested with PR 89's two links on Hart 2006's held-out tube-furnace runs. The twin's law gets the rate gain from hot
   gas only at 720 °C and stops growth within about 5 min at 780 to 800 °C, which Hart's forests did not do; the
   species links keep growth going, as measured, but miss the 2.3- to 3.1-fold rate gain. On lifetime the evidence
   sides with the species link, so the window's preheat and low-flow edges are probably drawn too tightly. Measuring
   the gas at the coupon during POC-301's preheat sweep, with heights at 2, 5 and 10 min, would decide it.
8. **The furnace profile:** with it unmeasured, the coupon may sit 5.5 to 21 K below the set point (5 to 95 %) and the
   gas spends 0.4 to 1.3 s above 700 °C before the coupon at the center. A 36 in. Type K traverse in Rob's tube
   furnace (39 positions, gas off and 1,000 sccm argon, about 3.5 h, $60 to $270) measures it; the twin carries
   [`profile/out/profile_prior.json`](profile/out/profile_prior.json) until then.
9. **ORC:** the full transient set is 34 jobs, about 140 core-hours of work (about 240 allocated), 5 to 6 h of wall
   time and about 16 GB raw (4.5 GB compressed); [`orc/BRIEF.md`](orc/BRIEF.md) is ready to post.

## Which cases, and why

| Point | Setting | Why it was picked (from PR 89) | What ran here |
|---|---|---|---|
| **center** | 1,500 sccm at recipe A's ratio (875 C₂H₄, 625 H₂), 750 °C, preheat off, dry | PR 89's starting recipe; its height moves 5 % or less with the furnace profile on the species link (up to 20 % on the twin's own law), so the transients are not swamped by that unknown | two-way: steady, heat-up, cold load, gas switch, cool-down; unload; one-way comparisons; window-size, iteration and relaxation checks; chemistry, kinetics, deposition, profile spread, 1D tube |
| **low** | 1,000 sccm, preheat 650 °C, 750 °C | the window edge that rests on the wall profile, and where the two growth links disagree most; the gas stays hot longest | two-way: steady, heat-up, cold load, gas switch, cool-down; chemistry, kinetics, deposition, profile spread, 1D tube; the warm-carrier load and the implicit reruns on ORC |
| **high725, high775** | 1,700 sccm at 725 and 775 °C | fast gas cools the coupon most; 775 °C gives the hottest window and seals and the most breakdown inside the growth zone; 1,700 sccm is the 1 slm controllers' cap | two-way: steady, cold load and gas switch at both, heat-up and cool-down at 775 °C; chemistry, kinetics, deposition, profile spread, 1D tube at both; the heat-up and cool-down at 725 °C, the warm-carrier loads and the implicit reruns on ORC |
| **water** | 0, 50, 100, 200 ppm at the center | water moves height most in PR 89 (about 7 times at 100 ppm in the twin's links); only how fast it reaches the catalyst is new here | chemistry (fed as water and made from O₂), kinetics, whole runs |

The points are defined once in [`cases.py`](cases.py), with the recipe's timing (arrival, 3.5 min heat, 5 min
reduce, 10 min growth) and the pre-growth gas (argon in place of the ethylene, the same H₂ and total flow).

## 1. Two-way transients with preCICE

**Model** ([`csolid.py`](csolid.py), [`coupled.py`](coupled.py), [`post_c.py`](post_c.py)): ping J's preCICE pair on
option C's coarse mesh (PR 87): OpenFOAM v2412 `buoyantSimpleFoam` for the gas in the growth zone and CalculiX 2.20
(the preCICE adapter) for the tube with its square window section, the quartz sled, the carrier and the coupon,
coupled through preCICE 3.5 on their shared surfaces (temperature one way, heat flux the other). The furnaces act on
the tube's outside as time-varying radiation and film bands; the quartz parts see each other through cavity radiation
from ray-traced view factors. The runner used **explicit coupling** (one exchange per window: 4 s windows with 12 gas iterations each for the
loads and the switch, 1 s with 40 for the steady starts, 20 s and 30 s for the heat-up and the cool-down), with the gas's energy relaxation raised to 0.95 for the transients: at PR 89's 0.5 the gas lagged
the solids by about 100 s ([`out/coupled/tc_load_center_h05.csv`](out/coupled/tc_load_center_h05.csv) never settled
within 2 K). ORC reruns everything with implicit coupling ([`orc/BRIEF.md`](orc/BRIEF.md)). In every run the gas
enters the 3D zone, 250 mm upstream of the coupon, at the temperature PR 89's 1D model gives there at steady:
41 to 51 °C without the preheat, and with the 650 °C preheat 187 °C for the pre-growth gas, 233 °C for the growth
gas and 274 °C for the argon purge. That holds through the heat-up and the cool-down too, where the real inlet
starts cold or cools with the furnaces; the gas carries 0.015 to 0.03 W per kelvin, so this adds at most about
4 W, in the preheated corner's cool-down.

**Steady starts.** In the pre-growth gas the two-way model puts the coupon center at 728.3 °C at the center point
(1.7 K across the coupon) and 752.6 °C at 1,700 sccm and 775 °C (1.8 K), 728.4 °C at 1,000 sccm with the 650 °C preheat (1.7 K) and
703.8 °C at 1,700 sccm and 725 °C (1.5 K): 21 to 22 K below the set point at all four points (21.2 to 22.4 K), against
12 to 14 K in PR 89's models (its 3D model's 12.7 and 13.7 K at the center and at 775 °C; its 1D model's 12.2 and
12.9 K at the other two corners). After the switch to the growth gas the center's coupon sits at 726.5 °C, 10.8 K below PR 89's
3D model (737.3 °C) and 10.6 K below its 1D model (737.1 °C) in the same gas; at the three corners, after their own switches, it sits 10.3 to 11.6 K below the 1D model. The gas is not the cause (it moves the coupon 1 to 2 K in either model); the two models
carry the furnace's light to the parts differently (here, radiation and film bands on the tube's outside and
ray-traced view factors between the quartz parts). The difference is about as large as the furnace profile's own spread
(the coupon 5.5 to 21 K below the set point, part 5), and part 4's optics add that both models treat the quartz as opaque, which may make the coupon
up to 2 K warm. A coupon thermocouple settles it (POC-301); until then the twin should carry the coupon's offset
from the set point as 12 to 25 K.

### Results

| Case (two-way unless noted) | Coupon | Window flat, outer face | Seals and stress |
|---|---|---|---|
| **Cold carrier into the hot zone, center** (22 °C sled, carrier and coupon) | within 5 K at 5.2 min, 3 K at 5.7 min, 2 K at **6.1 min**; 702 °C when the recipe's reduce step starts (3.5 min); spread across the coupon peaks at 9.5 K at 68 s | dips **64 K** (608 to 544 °C) at 60 s as the cold parts soak up the furnace's light, then recovers | window flat tension 2.96 to **3.08 MPa** at 100 s (limit 3.5); sled 2.7 MPa and carrier 2.2 MPa at 32 s; coupon 0.45 MPa |
| same, one-way: gas held at steady | within 2 K at 4.6 min; up to **72 K** warmer than two-way at 1 min | dips 47 K | |
| same, one-way: radiation only | within 2 K at 6.1 min; up to 39 K cooler at 1 min | dips 60 K | |
| **Cold carrier, 1,700 sccm and 775 °C** | within 5 K at 4.9 min, 3 K at 5.4 min, 2 K at **5.8 min**; spread peaks at 10.6 K at 68 s | dips **66 K** (626 to 561 °C) at 56 s | window flat 3.12 to **3.25 MPa** at 100 s; sled 2.9 MPa and carrier 2.2 MPa at 32 s; coupon 0.5 MPa |
| **Cold carrier, 1,000 sccm with the 650 °C preheat** | within 5 K at 5.2 min, 3 K at 5.7 min, 2 K at **6.1 min**, the center's times to within one 4 s window; spread peaks at 9.3 K at 64 s | dips **64 K** (608 to 544 °C) at 60 s | window flat 2.96 to **3.08 MPa** at 100 s; sled 2.7 MPa and carrier 2.1 MPa at 32 s; coupon 0.45 MPa |
| **Cold carrier, 1,700 sccm and 725 °C** | within 5 K at 5.4 min, 3 K at 5.9 min, 2 K at **6.4 min**; spread peaks at 8.5 K at 68 s | dips **62 K** (590 to 528 °C) at 64 s | window flat 2.81 to **2.92 MPa** at 100 s; sled 2.6 MPa and carrier 2.1 MPa at 32 s; coupon 0.41 MPa |
| **Gas switch, center** (pre-growth to growth gas, same total flow) | cools **1.6 K** (728.1 to 726.5 °C), within 1 K of its new value at 64 s | +1 K (608 to 609 °C) | |
| **Gas switch, corners** | cools **0.7 K** at 1,000 sccm with the 650 °C preheat (728.2 to 727.5 °C; the preheated gas is closer to the coupon's temperature), **2.0 K** at 1,700 sccm and 725 °C (703.5 to 701.5 °C, within 1 K at 84 s) and **2.1 K** at 1,700 sccm and 775 °C (752.5 to 750.5 °C, within 1 K at 76 s) | +0.8 to 1.6 K | |
| **Heat-up from cold, center** (the growth furnace ramps at 20 °C/min to 750 °C, reached at 36.4 min; preheat off; pre-growth gas on) | within 5 K of steady at 39.3 min, 2 K at **40.3 min**, 4 min after the ramp ends; spread never above its steady 1.7 K | rises with the furnace without overshoot, to 608 to 704 °C; the difference through the wall grows steadily to its steady 21 K | window flat tension rises steadily to its steady 2.96 MPa, with no overshoot; sled, carrier and coupon stay at 0.26 MPa or less |
| **Furnace cool-down, center** (the growth furnace off and closed; channel time constant 45 min, an agent estimate; argon purge 1,000 sccm) | 726 to 237 °C in 60 min, below 300 °C at 47.5 min; spread falls from 1.7 to 0.4 K | outer face 605 to 204 °C; the difference through the wall falls from 20 to 2 K | window flat tension falls from 2.9 to 0.5 MPa; sled, carrier and coupon peak at 0.26, 0.30 and 0.18 MPa at 5 min |
| **Heat-up from cold, corners** (the same ramp; at 775 °C it ends at 37.7 min) | at 1,000 sccm with the 650 °C preheat, the center's times (its coupon within 0.3 K of the center's throughout: the preheat changes the gas, not the coupon); at 1,700 sccm and 775 °C, within 5 K at 40.3 min and 2 K at **41.3 min**, 3.7 min after the ramp ends; spread at most 1.8 K | as at the center; at 775 °C it rises to 626 to 727 °C and the difference through the wall to its steady 23 K | window flat tension rises to its steady 2.96 MPa (3.12 MPa at 775 °C, passing it by 0.01 MPa at 40 min); sled, carrier and coupon stay at 0.28 MPa or less |
| **Furnace cool-down, corners** (as at the center, from each corner's growth gas) | at 1,000 sccm with the 650 °C preheat, 727 to 238 °C in 60 min, below 300 °C at 47.5 min, as at the center; at 1,700 sccm and 775 °C, 750 to 244 °C, below 300 °C at 49 min; spread falls from 1.6 to 1.8 K to 0.3 to 0.4 K | outer face 605 to 205 °C (623 to 210 °C at 775 °C); the difference through the wall falls from 20.5 K (22.1 K at 775 °C) to about 2 K | window flat tension falls from 2.92 to 0.48 MPa, as at the center (3.08 to 0.50 MPa at 775 °C); sled, carrier and coupon peak at 0.32 MPa or less at 5 min |
| **Unload into the load lock** (CalculiX, radiation and natural convection) | from 379 °C (arriving after the faster, 58 s stroke out at 15 mm/s; 305 °C after the 87 s stroke at 10 mm/s, [`out/transfer.json`](out/transfer.json)) to the robot's 60 °C (REQ-705) in **8.1 min in argon and 4.7 min in helium**; arriving at 730 °C (no cooling on the stroke), 9.2 and 5.6 min. PR 87's lumped estimate was 17.2 and 7.4 min | | carrier and sled peak at 1.0 MPa in argon and 1.4 MPa in helium, 16 to 32 s into the load lock, after the 58 s stroke; straight from the hot zone (no cooling on the stroke; a bound on the stroke itself, which was not modeled for stress) 2.7 MPa in argon and 3.2 MPa in helium, the highest tension the carrier and sled see in a cycle (only the window flat's 3.25 MPa in a load at 775 °C is higher), still under 3.5 MPa; coupon 0.2 to 1.1 MPa |
| **Whole tube, 1D** ([`tube1d_t.py`](tube1d_t.py), all four points, heat-up at 20 °C/min, run, cool-down) | x = 0 within 2 K of steady 37 to 39 min after the ramp starts (the ramps take 35.1 to 37.7 min); cools to 300 °C in 44 to 47 min and 100 °C in 104 to 108 min | | end seals 22 to 33 °C at every point and phase (PR 89's steady 1D model gives 30 to 39 °C at the outlet, [`deposition/out/deposition.json`](deposition/out/deposition.json)) |

**Checks.** Doubling the gas iterations in each coupling window (12 to 24,
[`out/coupled/tc_load_center_n24.csv`](out/coupled/tc_load_center_n24.csv)) moves the coupon by at most 4.1 K, at
12 s, when it is heating at about 7 K/s; by 1.2 K or less after 40 s; and by 0.3 K at 2 min. The window flat's lowest
temperature moves 0.3 K. Shorter coupling windows (1 s instead of 4 s, with 6 gas iterations each, first minute only,
[`out/coupled/tc_load_center_w1.csv`](out/coupled/tc_load_center_w1.csv)) put the coupon 14 K warmer at the end of the first 4 s window and 1 to 6 K warmer after
that (about 1 s ahead at 1 min), and the window flat's dip 1.2 K deeper. So the 4 s runs' settle times may be a few seconds late,
well inside the furnace profile's uncertainty. In all three heat-ups CalculiX was killed after its last step (exit
137); their results run to 3,000 s and end within 0.13 K of the steady runs.

![The coupon after a cold load](out/figures/tc_load.png)
![One-way against two-way](out/figures/tc_coupling.png)
![The gas switch](out/figures/tc_switch.png)
![Stress during a cold load](out/figures/tc_stress.png)
![One whole run through the catalyst model](out/figures/tc_full_run_center_w0.png)
![The carrier in the load lock](out/figures/tc_unload.png)
![Heat-up and cool-down](out/figures/tc_cycle.png)

**What this changes:**

- **The heat step.** The recipe's rule (coupon within 3 °C for 60 s before reducing) is met 6.7 min after a cold
  carrier arrives at the center (6.4 to 6.9 min at the four points), against PR 87's 2 to 5 min. The carrier actually arrives at 210 to 335 °C after the
  58 to 87 s stroke at 15 or 10 mm/s ([`out/transfer.json`](out/transfer.json)); shifting the cold curve to that start saves about 25 to
  45 s (an estimate; ORC's `loadwarm` runs check it). With the recipe's own 3.5 min heat and 5 min reduce, the coupon
  is 26 K cold when the reduce step starts and within 1 K of steady well before the gas switch at 8.5 min; the
  catalyst model says the Fe is fully reduced before the gas comes on either way, so the recipe can stay as written.
- **The twin's timing** (DEC-342, agent-proposed): model the coupon after a load as a first-order lag (time constant
  about 60 s at the center) and start the growth clock at the valve switch plus 40 s.
- **Cycle time** (PR 87's [`cycle-time.md`](../../../../design/growth/options/cycle-time.md)): with the 6.7 min heat
  step and the load-lock cool of 4.7 min (helium) to 8.1 min (argon) in place of PR 87's 2 to 5 and 7.4 to 17.2 min,
  option C's run from place to pick becomes 34.4 to 45.3 min instead of 32.4 to 52.7 min. REQ-310's 45 min is met
  except in argon at the slow end. The bakes add 4.6 to 36.5 min per run on average (DEC-343, RISK-352).
- **Where one-way modeling is enough:** at steady and through the gas switch the gas moves the coupon by 2 K or
  less, so PR 89's steady model is adequate there. The heat-up and cool-down take 40 to 60 min against the parts'
  1 min time constant, so a solids-only transient is probably enough for them too, though only two-way runs were
  made. For anything in the first 3 minutes after a load (thermal shock, the first reduction), use the two-way model
  or the radiation-only one, never a gas field frozen at steady.
- **The preheat changes the gas, not the coupon.** At 1,000 sccm with the 650 °C preheat the gas takes 0.4 W from
  the tube in the growth zone instead of 5.7 W at the center, yet the coupon loads within one 4 s window of the
  center's times and settles 0.1 K away: the coupon and the gas exchange about 0.02 W at steady at every point (the
  coupon warms the gas slightly), so the furnace's light sets its temperature. The preheat's effect on growth is all chemistry (parts 2 and 3).

## 2. Time-dependent gas chemistry ([`chem/`](chem/NOTES.md))

Transient Cantera 3.2 (CRECK) along PR 89's 1D tube: the inlet history is a tanks-in-series chain with Taylor-Aris
dispersion (checked against the dispersion model's analytic step response), and each parcel's chemistry is marched
along its own temperature history. In-solver chemistry with a reduced mechanism was not needed for timing: the delay
is set by the cold inlet, not by the reactions. Results ([`chem/NOTES.md`](chem/NOTES.md), Table 1):

- **Steady gas about 50 s after the switch.** At the center the first ethylene reaches the catalyst 27 s after the
  valve switch, within 5 % at 50 s and within 1 % at 55 s; across the four points and both ways of switching, 43 to
  50 s and 47 to 55 s. Most of the delay is the 0.6 m of tube near room temperature at the inlet (about 31 s of 38 s
  at the center). Acetylene follows ethylene within about 2 s, benzene 2 to 3 s later.
- **The first minutes deliver less, and slightly cleaner, gas.** The first 60 s carry as much ethylene as 21 s of
  steady flow; over a run the switch costs the equivalent of 39 s of ethylene and 43 s of tar.
- **Water fed as water** reaches the catalyst within 10 % of its set level at 51 to 81 s (50 ppm), 50 to 73 s
  (100 ppm) and 49 to 67 s (200 ppm), against 47 s for the gas itself: the steel line and cold quartz hold it back
  for seconds, not minutes; after a wet run they bleed it back to 0.4 ppm within 5 min (0.4 ppm within 10 min if
  the walls hold more than expected), under REQ-305's 10 ppm dry baseline within minutes.
- **Water made from O₂ (DEC-303) mostly does not become water with ethylene present** (RISK-351): 21 ppm of a 100 ppm
  target at the center, with 20 ppm of O₂ left at the catalyst and the tar raised 25 to 62 %.
- **Layering is the largest unknown** (RISK-350): the argon purge is 40 % denser than the growth gas (a 34 % density
  contrast), so in the
  horizontal tube the growth gas could run along the top of the cold inlet 7 to 11 times faster than the mean flow
  at the center.
  A purge of 2 parts argon to 1 part helium in place of the ethylene matches the growth gas's molar mass within
  0.5 % (DEC-344, agent-proposed).

![Growth gas at the catalyst after the switch](chem/out/figures/chem_switch.png)

## 3. Catalyst and surface kinetics over a run ([`kinetics/`](kinetics/NOTES.md))

`kinetics/catalyst.py` follows one Fe film through a run: reduction by H₂ (and oxidation if the water-to-H₂ ratio
passes the Fe/FeO line), ripening and loss of particles (slowed by water), incubation, a carbon layer on each
particle class that competes with uptake (Puretzky 2005's scheme as Einarsson 2008 restates it) and is etched by H₂
and water, too much water oxidizing the catalyst, and the forest height. It was fitted on Meshot 2008 and 2009,
Bedewy 2009, Plata 2009, Hart 2006, Li 2016 and BYU's published heights (rms log error 0.07 to 0.72 by source); Hart
2006's tube-furnace runs were held out for the link test, and Nessim 2009 and Futaba 2005 were not used (see the
notes for why).

| Point (dry, BYU's offsets) | Peak rate, µm/min | Lifetime t_c, min | Height in the 10 min step, µm | Terminal height, µm |
|---|---|---|---|---|
| center | 49 (32 to 74) | 18.1 | 407 (257 to 586) | 655 (397 to 1216) |
| low | 49 (32 to 75) | 18.3 | 407 (256 to 585) | 662 (352 to 1101) |
| high725 | 31 (20 to 44) | 19.7 | 260 (167 to 364) | 451 (276 to 894) |
| high775 | 76 (49 to 116) | 16.0 | 616 (382 to 884) | 899 (555 to 1550) |

These are 16 to 84 % bands over parameter draws. This model's terminal heights run 1.3 to 2.0 times PR 89's species link and 2.1 to 4.1 times the twin's
law (its 10-minute heights, 1.5 to 1.6 and 2.5 to 3.9 times); water at 100 ppm gives 2.3 times the dry height in the 10 min step (2.6 times
terminal), against about 7 times in the twin's links.

**The link test.** On Hart 2006's held-out runs (platform 810 °C, gas pretreated about 3 s at 720 to 800 °C), the
measured rate rose 2.3 to 3.1 times over fresh gas and growth did not stop within 10 min. The twin's law matched the
gain only at 720 °C and stopped growth after 6.3, 3.8 and 2.3 min at 760, 780 and 800 °C. Both species links kept
growth going but predicted 0.56 to 0.83 times the fresh rate, because CRECK turns 25 to 47 % of the carbon into ethane
and methane in Hart's hydrogen-rich tube.

![Neither link matches Hart's pretreated runs](kinetics/out/figures/kinetics_link_test.png)

### One whole run ([`full_run.py`](full_run.py))

The coupon history from the two-way load and switch, the gas at the catalyst from part 2 (shifted to the recipe's
gas-on at 510 s) and the catalyst model, together:

| Point, water | Coupon while growing (two-way) | Whole run, µm (16 to 84 %) | Gas as a step at the switch, µm | Coupon as a 60 s lag, gas as a step, µm | PR 89's coupon temperature (kinetics example), µm | The gas's delay costs | The two-way coupon level costs |
|---|---|---|---|---|---|---|---|
| center, dry | 726.5 °C | **323** (209 to 465) | 340 | 338 | 407 at 737.1 °C | 5.0 % | 17.0 % |
| center, 50 ppm | 726.5 °C | **672** (515 to 1022) | 709 |  | 848 at 737.1 °C | 5.2 % |  |
| center, 100 ppm | 726.5 °C | **732** (551 to 1122) | 771 | 767 | 922 at 737.1 °C | 5.1 % | 16.8 % |
| center, 200 ppm | 726.5 °C | **748** (569 to 1165) | 788 |  | 942 at 737.1 °C | 5.1 % |  |
| low (1,000 sccm, 650 °C preheat), dry | 727.5 °C | **329** (203 to 479) | 344 | 343 | 408 at 737.8 °C | 4.4 % | 15.9 % |
| 1,700 sccm, 725 °C, dry | 701.5 °C | **205** (132 to 288) | 214 | 213 | 260 at 712.1 °C | 4.2 % | 18.1 % |
| 1,700 sccm, 775 °C, dry | 750.5 °C | **492** (311 to 724) | 514 | 510 | 616 at 762.1 °C | 4.3 % | 17.2 % |

Read across a row: the gas's delay (whole run against the gas as a step) costs 4 to 5 % everywhere; the two-way
coupon's heat-up shape against a plain 60 s lag changes the height by under 1 %; and the two-way coupon's lower
level (against PR 89's) costs 16 to 18 %. Nearly all of the delay's cost is the 40 s the gas takes to reach the
catalyst, partly won back while the purge front leaves at the end of the step. Every row uses its own point's two-way load and gas switch. Every whole run
ends the growth step at 10 min: the valves switch back, and the coupon cools with a 60 s time constant as it is
pulled out, as in `kinetics/examples.py`.

## 4. Deposition over many runs ([`deposition/`](deposition/NOTES.md))

Carbon on the tube wall and the window flats from PR 89's 1D tube and CRECK gas, with Li 2008's published pyrolytic
carbon rates as the high bound and a tenth of them (which matches BYU's measured coating rates, Fagergren 2018) as the
low bound; optics of a thin carbon film on the flats between a soot-like and a graphite-like film.

| Point | Wall peak, nm per run | Peak after 100 runs | Whole tube after 100 runs | Each flat, nm per run |
|---|---|---|---|---|
| center | 2.7 to 26.7 | 0.27 to 2.67 µm | 13 to 133 mg | 0.64 to 6.4 |
| low | 2.5 to 25.3 | 0.25 to 2.53 µm | 16 to 156 mg | 0.59 to 5.9 |
| high725 | 1.8 to 17.5 | 0.18 to 1.75 µm | 9 to 87 mg | 0.43 to 4.3 |
| high775 | 4.0 to 39.6 | 0.40 to 3.96 µm | 20 to 198 mg | 0.94 to 9.4 |

- **Heat transfer:** the flats' film warms the coupon 0.04 K at a 10 % backlight drop and 0.28 K at 50 % (2.2 K at
  most if they went fully black); a darker tube bore warms the gas 0.13 K or less and cools the seals 0.4 K or less.
- **Optical access** (PR 87's [imaging and fouling plan](../../../../design/growth/options/imaging-and-fouling.md)):
  the flats sit 81 to 89 K cooler than the furnace at the four points and get about a quarter of the wall's peak, but a few nm is enough
  to dim the backlight: 10 % within 1 to 3 runs, half within 1 to 18 runs.
- **Chemistry:** the walls take 82 to 250 ppm of the carbon fed; ethylene supplies 94 to 100 % of the deposit.
- **Bake schedule** (DEC-343, agent-proposed): trigger when the backlight falls to half (PR 87's 10 % trigger would
  mean a bake after every run or two); at 850 °C, an argon purge of six tube volumes at 2 slm, dry air until the
  camera sees the backlight within 2 % of clean (capped at 30 min, plan on 10), then the same purge: 36.5 min per bake.
  At the low, middle and high deposition rates that is a bake every 8, 3 or 1 runs, 4.6 to 36.5 min per run averaged.
  The flats set the bake's length: clearing them at 850 °C takes 0.75 min at Smith 1982's oxidation rate, 7.5 min at
  a tenth of it. The twin carries a runs-since-bake counter
  ([`deposition/out/twin_fouling.json`](deposition/out/twin_fouling.json)). A forest flake that leaves its iron on the
  wall is not cleared by air: that tube needs a wet clean or a swap.

![The backlight through the window flats](deposition/out/figures/flats_transmission.png)

## 5. The furnace wall profile ([`profile/`](profile/NOTES.md))

An 18-member family of wall profiles (flat half-length 30 to 150 mm; cos², linear or exponential taper), weighted
by how well each matches MTI's stated constant-temperature zone (60 mm within ±2 °C at 600 °C) when read the way an
axial thermocouple reads it (the bore's radiative mean, not the wall beside it), with the controller's offset from
the set point as a normal with a 5 K standard deviation, run through PR 89's 1D tube and both growth links (216
runs). Read that way, the modeled profile (100 mm, cos²) shows a 70 mm zone and is among the three most likely shapes:

| Output (model value; 5th, 50th, 95th percentile) | center | low |
|---|---|---|
| Coupon below the set point, K | 12.9 (5.5, 13.3, 21.0) | 12.2 (4.9, 12.5, 20.1) |
| Gas above 700 °C before the coupon, s | 0.84 (0.40, 0.79, 1.28) | 1.86 (1.19, 1.85, 2.65) |
| Tar at the coupon, % of carbon | 0.05 (0.006, 0.04, 0.19) | 0.67 (0.20, 0.64, 1.49) |
| Height, species link, µm | 383 (366, 381, 399) | 339 (305, 340, 362) |
| Height, twin's own law, µm | 257 (234, 257, 311) | 162 (53, 172, 304) |

The coupon's spread comes mostly from the controller offset; the gas's time above 700 °C mostly from the profile's
shape; the twin's law reacts far more than the species link at the low corner. **The traverse:** a 36 in. sheathed
Type K probe through a bored-through fitting, logged on the LabJack T7 already in the BOM, 39 positions with the gas
off and then with 1,000 sccm of argon, about 3.5 h at temperature, in POC-301 stage A or POC-IS-01 stage T, then on
each MTI unit as it arrives; [`profile/fit_traverse.py`](profile/fit_traverse.py) recovered a synthetic profile
(55 mm, linear, 4.0 K cool) as 55 mm, linear, 4.3 K cool, from 78 readings with 1 K of noise (0.87 K rms
residual).

![The profile's spread](profile/out/figures/profile_spread.png)

## 6. ORC

[`orc/BRIEF.md`](orc/BRIEF.md): 34 jobs of 8 cores in four lists (`prep` 2, `steady` 6, `transient` 20, `checks` 6),
every transient at all four points with serial-implicit coupling (IQN-ILS), shorter windows and 4,000 rays, plus
checks of window size, coupling scheme, mesh and the BYU-style switch. About **140 core-hours of work, 240
allocated**, 5 to 6 h of wall time at 20 or more jobs at once, about 16 GB raw (4.5 GB compressed); with PR 89's
steady grid the shared session is about 370 core-hours of work (580 allocated). Sized from the runner's own timings,
plus or minus 50 %. Nothing was submitted.

## Tests that would settle the rest

| Test | Where | What it settles |
|---|---|---|
| Thermocouple traverse, gas off and 1,000 sccm argon | POC-301 stage A or POC-IS-01 stage T in Rob's tube furnace; each MTI unit on arrival | the wall profile (RISK-353), so the coupon offset and the window's low-flow edge stop resting on a prior |
| Coupon thermocouple through a cold load and a gas switch | POC-301 | the 5.8 to 6.4 min settling, the 57 to 64 s time constant and the 0.7 to 2.1 K step at the switch (the two-way model) |
| Gas at the coupon by GC-MS or a residual gas analyzer, water by hygrometer, during POC-301's preheat sweep (off, 650, 700, 750 °C) | POC-301 | the chemistry mechanism (CRECK turns 25 to 47 % of the carbon into methane, ethane and propane in hydrogen-rich gas), water released by hot quartz, and DEC-303's water from O₂ (RISK-351) |
| Heights at 2, 5 and 10 min in the same sweep (in-situ or interrupted) | POC-301, POC-IS-01 | which growth link holds: the twin's law predicts a lifetime cliff above 650 °C, the species links none |
| A tracer step at the switch (argon purge against the matched-density purge), timed at the coupon | POC-301 | layering (RISK-350, DEC-344) |
| Backlight through the flats over the first ten runs and bakes, and edge detection at half the light with neutral-density filters | POC-IS-01 | the deposition rate on the flats, the bake's length and the 50 % trigger (DEC-343, RISK-352) |

## Where the model is uncertain

- **Mesh and coupling:** all two-way runs used PR 87's coarse mesh and explicit coupling, with 4 s windows for the loads and
  the switch
  (1 s windows move the coupon by 14 K at the end of the first 4 s window and by 1 to 6 K, about 1 s, after it; doubling the gas
  iterations, by up to 4 K at 12 s); ORC reruns them implicitly with shorter windows and one medium-mesh load.
- **The furnace wall profile** is agent-proposed (part 5), and the coupon's absolute temperature moves with it more
  than with anything modeled here.
- **The inlet gas** enters the 3D zone at its steady temperature in every run, even while the furnaces heat or cool;
  that puts at most about 4 W into the gas (the preheated corner's cool-down), while the coupon and the gas exchange
  about 0.02 W at steady and 0.4 W at most during a heat-up.
- **The switch's gas properties** change everywhere in the gas domain at once in the two-way run (one gas, not a
  front), so its 0.7 to 2.1 K step arrives up to about 50 s early; the size is the point.
- **Chemistry:** CRECK, the closest of five mechanisms in the repo's gas-chemistry run, but mechanisms differ 10 to
  100 times on minor species below 800 °C and CRECK underpredicts benzene 2.5 to 17 times; plug flow without
  layering.
- **Catalyst model:** fitted on other groups' reactors and carried to option C by BYU's offsets; the water law and
  ripening energy are partly assumed; terminal heights have wide upper bands.
- **Deposition:** rates bracketed tenfold, one modeled wall profile, no soot particles, no first-run-after-bake effect.

## Records (all agent-proposed, for Sterling and Rob)

- **DEC-342:** option C's run timing for the recipe and the twin (coupon lag, growth clock at switch plus 40 s).
- **DEC-343:** the bake schedule (850 °C, dry air, triggered at half the backlight, ended on the camera).
- **DEC-344:** a purge of matched density (2 Ar : 1 He in place of the ethylene) before the growth gas.
- **RISK-350:** layering at the gas switch. **RISK-351:** water made from O₂ under-delivers with ethylene present.
  **RISK-352:** the flats' fouling and the bakes' time cost. **RISK-353:** the unmeasured furnace wall profile.

## Figures and clip

Every figure follows the Doumont frame (`.claude/skills/doumont-figures/SKILL.md`): its JSON lists its inputs, every
number it shows and the style checks (all pass); [`out/figures/SOURCES.md`](out/figures/SOURCES.md) tags each one.
The clip, [`out/clip/transient_c.mp4`](out/clip/transient_c.mp4) (46.5 s, silent), animates the cold load from the
two-way run and then holds seven figures (the stress in a load and an unload, the switch, the whole run, the cycle,
the link test, the backlight and the profile). It passes `media/narrated/2026-12-13-v4/check_flicker.py` (0 A-B-A
events) and the montage frame checks in `clip_tc.py`, and is on YouTube as a preliminary, unlisted cut:
https://www.youtube.com/watch?v=gx0KFKlokAk (it replaces AWIqF3vjSi0 and Iwy8y_ToRPw, earlier cuts without the
stress still and the corners' switches).
The figure and clip folders each have a `MANIFEST.json` (provenance skill).

## Files and rerun

| Path | What |
|---|---|
| [`cases.py`](cases.py) | the four points, the recipe timing, the gases |
| [`steady3d.py`](steady3d.py), `out/steady3d/` | OpenFOAM steady references (PR 89's model) at the center and 775 °C |
| [`csolid.py`](csolid.py), [`coupled.py`](coupled.py), [`post_c.py`](post_c.py), `out/coupled/` | the preCICE pair and its per-window results |
| [`oneway_c.py`](oneway_c.py) | the one-way comparisons (gas frozen at steady; radiation only) |
| [`stress_c.py`](stress_c.py), `out/stress/` | CalculiX thermal stress in the quartz parts at chosen times |
| [`unload_c.py`](unload_c.py), [`transfer.py`](transfer.py), `out/unload/`, `out/transfer.json` | the stroke out and the cool-down in the load lock |
| [`tube1d_t.py`](tube1d_t.py), `out/tube1d/` | the whole tube over the cycle, seals |
| [`section_c.py`](section_c.py), [`figures_tc.py`](figures_tc.py), [`clip_tc.py`](clip_tc.py), `out/figures/`, `out/clip/` | close-ups, figures and the clip |
| [`full_run.py`](full_run.py), `out/full_run/` | one whole run through the catalyst model |
| [`summary_tc.py`](summary_tc.py), `out/summary.json` | every number in the tables above |
| `chem/`, `kinetics/`, `deposition/`, `profile/` | parts 2 to 5, each with its own `NOTES.md` |
| `orc/` | the ORC brief, job lists and Slurm script |

**Rerun** (from `simulation/coupled-cht/`, Python 3.12 with Cantera 3.2, Docker image `cnt-cht:2412-ob` with
OpenFOAM v2412, preCICE 3.5 and the CalculiX 2.20 adapter; `CHT_RUNS` is the scratch folder for the runs, about
1 GB). The exact spec of every two-way run, its run time and the stress and unload cases are in
[`runner_runs.json`](runner_runs.json), and the session's timeline in the repo's
[`worklog.md`](../../../../worklog.md); in the order they ran:

```
export CHT_RUNS=<scratch> OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
CHT_NP=3 python options/transient-c/steady3d.py doe/steady3d.csv --only 0       # and the 775 C row
python options/transient-c/coupled.py <name> --spec '<runner_runs.json: coupled.<name>.spec>'   # each run in order
python options/transient-c/post_c.py <name> --ref tc_s_pre_<point>   # the switches: --ref tc_load_<point>; the cool-downs: no --ref
python options/transient-c/oneway_c.py tc_load_center --mode radiation
python options/transient-c/oneway_c.py tc_load_center --mode frozen --gas-from tc_s_pre_center
python options/transient-c/stress_c.py <name> --times <runner_runs.json: stress_times_s> --parts TUBE SLED CARRIER COUPON
python options/transient-c/unload_c.py tc_s_pre_center --gas AR|HE --t-end 2400 [--stroke-C 379]
python options/transient-c/stress_c.py unload_tc_s_pre_center_<AR|HE>[_stroke379] --times 0 4 8 16 32 60 120 240 480 --parts SLED CARRIER COUPON
python options/transient-c/transfer.py; python options/transient-c/tube1d_t.py
for w in 0 50 100 200; do python options/transient-c/full_run.py center --water $w --draws 100; done
for w in 0 50 100 200; do python options/transient-c/full_run.py center --water $w --draws 100 --variant instant_gas; done
for w in 0 100; do python options/transient-c/full_run.py center --water $w --draws 100 --variant lag60; done
python options/transient-c/full_run.py <low|high725|high775> --water 0 --draws 100   # and --variant instant_gas|lag60
python options/transient-c/summary_tc.py
python options/transient-c/figures_tc.py
python options/transient-c/clip_tc.py
```

The two-way runs took 3 to 25 min each on the runner's 4 cores, two at a time. Parts 2 to 5 rerun from their own
`NOTES.md`.
