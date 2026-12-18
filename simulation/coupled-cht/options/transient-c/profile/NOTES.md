# Option C's furnace wall profile: a cheap way to measure it, and the uncertainty to carry until then

**Status:** simulated and agent-proposed. Nothing here is measured. Issue 84, part 5 of the transient study
(`transient-c/`), 2026-12-16.

PR 89's steady sweep found that the operating window's low-flow and preheat edges hinge on the furnace wall
profile, which nobody has measured. The 1D model (`../../c_gas1d.py`) holds each MTI furnace's channel at the set
point over the 200 mm heated length (flat half-length a = 100 mm). It then falls as cos² to room temperature at the
insulated body's end (220 mm from the center). This note does three things:

- proposes a thermocouple traverse that measures the profile in an afternoon, for about $60 to $270;
- puts a prior on the profile from what MTI states;
- gives the spread that prior puts on the coupon, the gas and the predicted heights at the four points of
  `../cases.py`, as `out/profile_prior.json` for the twin.

## In short

- **The model's profile is close to what MTI's specification implies, once the spec is read the way it was
  measured.**
  - MTI gives the OTF-1200X-S a "Constant temperature zone: 2.3" (60mm) (±2°C) @ 600 °C".
  - A thermocouple on the tube's axis does not read the wall beside it. It reads the radiative mean of the bore it
    sees: at 750 °C, 20 K below the wall 100 mm from the center, and 60 K above it at 180 mm.
  - Read that way, the modeled profile shows a 70 mm zone. The wall itself would show 90 mm.
  - The prior therefore favors a flat half-length of 75 to 125 mm. The modeled profile (100 mm, cos²) is among the
    three most likely, each with about 16 % of the weight.
- **The coupon's offset from the set point is 13 K (5.5 to 21 K)** at the center point (5th to 95th percentile).
  Most of that spread is the controller's offset: the channel may run hotter or cooler than the set point, taken as
  ±5 K (one standard deviation). The profile's shape alone gives 10.8 to 16.1 K.
- **The shape matters most for the gas.**
  - Time above 700 °C before the coupon: 0.40 to 1.28 s at the center point, against 0.84 s in the model.
  - At the low point (1,000 sccm with the 650 °C preheat), the twin's own growth law gives 53 to 304 µm against the
    model's 162 µm. That is the edge PR 89 flagged.
  - The species link barely moves: 305 to 362 µm at the low point, 366 to 399 µm at the center point.
- **The measurement is a thermocouple traverse.** Slide a long 1/16 in. Type K probe along the tube's axis, through
  a bored-through compression fitting.
  - Read 39 positions with the gas off, then again with 1,000 sccm of argon: about 3.5 h at temperature.
  - It fits POC-301's stage A, which already puts a bare Type K on the axis at the heated zone's exit, or POC-IS-01's
    stage T.
  - Repeat it on each MTI unit when it arrives (a 600 °C pass with the gas off also checks MTI's 60 mm).
- **`fit_traverse.py` turns the readings into the model's profile.** It models the probe, not the wall, and on a
  synthetic traverse it recovers the true profile (a = 55 mm, linear taper, channel 4.0 K cool) as a = 55 mm,
  linear, 4.3 K cool, from 78 readings with 1 K of noise (residual 0.87 K rms).

## The profile family (`family.py`)

The channel wall at distance s from a furnace's center:

- T = T_set + dT for s ≤ a;
- T = T_room + (T_set + dT − T_room) × taper((s − a)/(b − a)) for a < s ≤ b, with b = 220 mm (the body's half-length);
- room temperature beyond b.

The three parameters:

- **a, the flat half-length:** 30, 50, 75, 100, 125 or 150 mm. The heated length is 200 mm, so the model's a is 100.
- **The taper:** cos² (the model's), linear (1 − u), or exponential ((e^(−3u) − e^(−3))/(1 − e^(−3)), which
  reaches room temperature at b like the others).
- **dT, the channel's offset from the set point:** the controller's thermocouple sits by the heater coil, away
  from the tube. It applies only to a furnace that is on.

The same profile is used for both furnaces. `G1.furnace_profile = family.make(a, shape, dT)` sets it in the 1D model.

## The prior (`prior.py`)

**The evidence** is MTI's product page for the OTF-1200X-S (bom.csv G1), fetched 2026-12-16: "Constant temperature
zone: 2.3" (60mm) (±2°C) @ 600 °C".

**How a probe reads.** A small bead on the axis trades radiation with the whole bore. With the gas off it reads the
bore's radiative mean, weighted by the view factor from a point on a cylinder's axis: (1 − u/√(u² + R²))/2 beyond
axial distance u on each side, with R = 22 mm. `fit_traverse.probe_view` and `prior.probe_profile` compute this.
For the modeled profile at 750 °C:

| x from the center | Wall | Probe, gas off | Probe, 1,000 sccm argon |
|---|---|---|---|
| 0 mm | 746 °C | 742 °C | 741 °C |
| 60 mm | 741 °C | 734 °C | 737 °C |
| 100 mm | 724 °C | 704 °C | 713 °C |
| 140 mm | 571 °C | 578 °C | 612 °C |
| 180 mm | 311 °C | 374 °C | 441 °C |

The probe smooths the profile over about one bore radius. The gas, flowing toward +x, carries heat past the
furnace, so downstream the probe reads 30 to 70 K more with the gas on. The gas-on pass tests the model on that
difference.

**The weights.**

- For each of the 18 profiles, the 1D model runs at 600 °C with the growth furnace alone and 50 sccm. A probe's
  reading is then taken along the axis.
- **Zone factor:** exp(−(Z − 60)²/(2 × 25²)), where Z is the length within 2 K of the center reading. The 25 mm
  allows for how MTI measured it (end plugs, no flow, one unit).
- **Center factor:** exp(−max(0, D − 6.5)²/(2 × 3²)), where D is how far the center reading sits below the set
  point. If MTI's "±2 °C" is read against the set point, the center reads within about 2 K of 600 °C. The model has
  no end plugs, so even the modeled profile's center reads 6.5 K low. The factor allows that much, plus 3 K.
- All profiles start equal.
- The controller's offset dT is a normal distribution, mean 0 and standard deviation 5 K, cut at ±10 K (agent
  assumption; the traverse measures it).

| Flat half-length a | Taper | Probe's ±2 K zone at 600 °C | Wall's ±2 K zone | Probe at the center, below the set point | Weight | Zone only | Wall-read |
|---|---|---|---|---|---|---|---|
| 100 mm | cos² (model) | 70 mm | 90 mm | 6.5 K | 0.157 | 0.085 | 0.102 |
| 125 mm | exp | 70 mm | 90 mm | 6.7 K | 0.156 | 0.085 | 0.102 |
| 100 mm | linear | 65 mm | 80 mm | 7.7 K | 0.155 | 0.090 | 0.149 |
| 75 mm | cos² | 60 mm | 70 mm | 9.3 K | 0.110 | 0.092 | 0.169 |
| 125 mm | linear | 85 mm | 105 mm | 5.3 K | 0.103 | 0.056 | 0.042 |
| 125 mm | cos² | 90 mm | 115 mm | 4.8 K | 0.083 | 0.045 | 0.019 |
| 100 mm | exp | 55 mm | 70 mm | 10.4 K | 0.073 | 0.090 | 0.150 |
| 150 mm | exp | 95 mm | 120 mm | 4.5 K | 0.064 | 0.034 | 0.012 |
| 75 mm | linear | 50 mm | 60 mm | 11.7 K | 0.036 | 0.085 | 0.131 |
| 150 mm | linear | 105 mm | 130 mm | 3.8 K | 0.034 | 0.018 | 0.004 |
| 150 mm | cos² | 110 mm | 140 mm | 3.6 K | 0.023 | 0.012 | 0.001 |
| 50 mm | cos² | 40 mm | 55 mm | 14.0 K | 0.006 | 0.067 | 0.076 |
| 75 mm | exp | 40 mm | 50 mm | 17.0 K | 0.000 | 0.067 | 0.027 |
| 50 mm | linear | 30 mm | 45 mm | 19.0 K | 0.000 | 0.045 | 0.011 |
| 30 mm | cos² | 30 mm | 40 mm | 20.2 K | 0.000 | 0.045 | 0.005 |
| 50 mm | exp | 25 mm | 35 mm | 30.1 K | 0.000 | 0.034 | 0.000 |
| 30 mm | linear | 20 mm | 30 mm | 30.1 K | 0.000 | 0.026 | 0.000 |
| 30 mm | exp | 20 mm | 20 mm | 51.7 K | 0.000 | 0.026 | 0.000 |

Two other weightings are kept as sensitivities:

- **Zone only:** without the center factor.
- **Wall-read:** zone and center read off the wall itself, as if the probe touched it. This was the first version
  of this prior. It favors steeper profiles, because every profile's wall zone is 10 to 30 mm longer than what a
  probe shows.

![The probe's reading along the furnace for the 18 profiles](out/figures/profile_family.png)

## From profile to coupon, gas and growth (`sensitivity.py`, `analyze.py`)

1. **The runs.** `sensitivity.py` runs PR 89's case code (`../../sweep-c/run1d.run_case`, imported unchanged) for
   each profile at the four points, with dT = −10, 0 and +10 K. That is 216 runs, with 0 failures
   (`out/runs.csv`). Each run gives:
   - the 1D gas and CRECK chemistry to the coupon;
   - the radiative mean wall temperature T_eff that the coupon sees.
2. **The coupon's temperature.** It sits below the channel (T_set + dT) by two terms.
   - **PR 89's 3D-fitted offset** (`../../sweep-c/out/coupon_fits.json`), evaluated at that channel temperature
     with this run's gas.
   - **A radiative term,** α × (T_eff of the modeled profile − this run's T_eff). The fit was made on the modeled
     profile alone, so a shorter flat zone also leaves the coupon seeing cooler walls.
   - α = 0.387 comes from PR 89's one 3D check. With both flat zones 50 mm shorter, recipe A's coupon moved from
     12.3 to 17.4 K below the set point. The fit's gas term explains 1.2 K of that 5.1 K, and T_eff fell 10.1 K,
     which leaves α = 3.9/10.1.
3. **Growth.** PR 89's growth model (`../../sweep-c/growth.predict`, imported, best-fit constants, draw 0) takes each
   run's gas and coupon temperature. It gives the species link's initial rate and terminal height, and the twin's
   own law's height.
4. **The Monte Carlo.** 20,000 draws (seed 84): (a, taper) by weight, dT from its normal distribution, linear in dT
   between the runs.

**The spread at the four points** (the model's value, then the 5th, 50th and 95th percentiles):

| Output | center | low | high725 | high775 |
|---|---|---|---|---|
| Coupon below the set point, K | 12.9 (5.5, 13.3, 21.0) | 12.2 (4.9, 12.5, 20.1) | 13.4 (5.9, 13.7, 21.6) | 13.4 (5.9, 13.8, 21.7) |
| Gas above 700 °C before the coupon, s | 0.84 (0.40, 0.79, 1.28) | 1.86 (1.19, 1.85, 2.65) | 0.15 (0.00, 0.11, 0.54) | 0.80 (0.43, 0.79, 1.21) |
| Ethylene left at the coupon, % of carbon | 96.0 (91.5, 96.2, 98.9) | 83.3 (76.1, 83.7, 90.8) | 99.3 (98.1, 99.4, 99.9) | 94.2 (88.4, 94.6, 98.4) |
| Acetylene at the coupon, ppm | 268 (120, 259, 465) | 664 (393, 652, 990) | 79 (30, 75, 153) | 395 (160, 378, 732) |
| Tar at the coupon, % of carbon | 0.046 (0.006, 0.042, 0.194) | 0.666 (0.203, 0.641, 1.491) | 0.003 (0.000, 0.002, 0.013) | 0.093 (0.010, 0.083, 0.376) |
| Initial rate, species link, µm/min | 31.5 (27.8, 31.3, 35.2) | 29.9 (26.8, 29.8, 33.0) | 20.8 (18.0, 20.6, 23.6) | 46.3 (41.1, 46.0, 51.2) |
| Terminal height, species link, µm | 383 (366, 381, 399) | 339 (305, 340, 362) | 338 (328, 337, 350) | 452 (428, 450, 473) |
| Terminal height, twin's own law, µm | 257 (234, 257, 311) | 162 (53, 172, 304) | 210 (205, 211, 220) | 317 (279, 315, 394) |

**What drives the spread:**

- **The coupon's offset is mostly dT.** With dT held at 0, the profile's shape alone gives 10.8 to 16.1 K at the
  center point and 10.6 to 14.6 K at the low point.
- **The gas's time above 700 °C is mostly the shape.** With dT at 0 it is still 0.42 to 1.33 s at the center point
  and 1.25 to 2.72 s at the low point.
- **The twin's own law reacts to that time much more than the species link does.** At the low point its height
  runs from 52 to 305 µm on the shape alone, while the species link's stays within 304 to 359 µm. Measuring the
  profile and measuring which growth link holds are separate questions. The traverse settles the first.

**The sensitivities** (5th, 50th, 95th percentiles):

| Prior | Coupon below the set point, center | Height, twin's own law, low point | Height, species link, center |
|---|---|---|---|
| main (probe-read) | 5.5, 13.3, 21.0 K | 53, 172, 304 µm | 366, 381, 399 µm |
| zone only | 6.8, 16.2, 32.3 K | 74, 234, 314 µm | 350, 378, 398 µm |
| wall-read (the first version) | 7.0, 15.1, 23.4 K | 101, 276, 316 µm | 365, 382, 400 µm |

![The spread at the four points](out/figures/profile_spread.png)

**What the twin should take** (`out/profile_prior.json`):

- the profile function and the three tapers;
- the (a, taper) weights, and dT's distribution;
- per point, the percentiles of each output above;
- both sensitivities.

Either draw (a, taper, dT) and set the profile, or carry the per-point percentiles as the uncertainty. Once a
traverse exists, its fit replaces the prior.

## The measurement: a thermocouple traverse

**What it settles:** a, the taper and dT for the furnace measured, in one afternoon (to about 5 mm and 1 K, an agent
estimate).

**Where it fits:**

- **POC-301, stage A,** uses Rob's tube furnace as the MTI unit's stand-in. It already plans a bare Type K on the
  axis at the heated zone's exit, reading the gas at 200, 600 and 1,200 sccm. The traverse slides that same probe
  through the whole furnace.
- **POC-IS-01, stage T,** runs in the same furnace. The traverse can go on the day before its first growth.
- **Each MTI OTF-1200X-S** that option C buys should get the same traverse on arrival, before it is plumbed in.
  That gives the model the profile of the furnaces it will actually run in.

Rob's furnace is not the MTI unit. BYU's tube furnace, as Fagergren 2018 describes it (p. 20, via the repo's
infiltration references), has a 2.54 cm bore and a 30.48 cm heated length: the 1 ft zone POC-IS-01 mentions. So the
traverse there does three things:

- rehearses the method;
- tests the probe model and the family on a real furnace;
- gives a profile shape for a furnace of this kind.

Each MTI unit's own traverse sets the numbers for option C.

**Hardware** (agent estimates for planning; price them with the bom-and-sourcing skill before buying):

| Item | Why | Estimate |
|---|---|---|
| Type K probe, 1/16 in. Inconel 600 sheath, 36 in. long, mini plug | as BOM line G3, but long enough to reach 220 mm past the center from the tube's end | $40 to $90 |
| Bored-through 1/16 in. compression fitting with PTFE ferrules, on a spare port of the downstream end cap | lets the probe slide with the tube sealed; argon only | $15 to $30 |
| Closed-end quartz thermowell, 1/4 in. (optional) | only if the probe must stay out of the gas | $50 to $150 |
| Logger: the LabJack T7 (BOM line G81) or a handheld Type K logger | 1 Hz, cold-junction corrected | on hand, or up to $100 |
| Marks on the sheath every 10 mm, from the fitting's face | position to ±1 mm | none |

The total is about $60 to $270. If the thermowell is used, the readings shift: the fit then needs a well term, so
leave it out unless required.

**Steps:**

1. Use argon only: no hydrogen or ethylene in the tube during the traverse. Follow the furnace's lab procedure.
   Keep the end plugs as they are in a growth run.
2. Record the furnace's heated length, body length and tube bore. Mark the furnace's center on the tube.
3. Heat to 750 °C and hold 30 min after the controller settles. Log the controller's own reading throughout.
4. **Gas off** (or a trickle of 50 sccm or less to keep the tube above room pressure): start at x = +220 mm and step
   toward −220 mm. Use 10 mm steps where |x| ≥ 60 mm and 20 mm steps in between: 39 positions. At each, wait
   2 min, then log 30 s at 1 Hz and keep the mean and standard deviation.
5. **Gas on:** 1,000 sccm of argon. Wait 10 min, then repeat the 39 positions.
6. **Check:** repeat x = +150, +100, 0, −100 and −150 mm on the way back. They should agree within 1 K of the first
   pass.
7. **Optional, on each MTI unit:** a gas-off pass at 600 °C, which checks MTI's 60 mm directly.
8. Write `traverse.csv` with columns x_mm, T_C, sccm, set_C and gas ("Ar"). Then run:
   `python fit_traverse.py traverse.csv --heated <mm> --body <mm> --bore <mm>`.

**Time:** each position takes about 2.25 min with the move, so each pass takes about 90 min. With the heat-up, the
two passes and the check, plan 3.5 h at temperature.

**The 2 min wait:** a 1/16 in. sheathed probe in a radiating tube at 1,000 K settles with a time constant of about
10 s. After a 10 mm step in the steepest taper (about 4 K/mm), 2 min leaves less than 0.1 K of lag. This is an agent
estimate; the 30 s log shows whether the reading is still drifting.

**How the fit replaces the cos² profile** (`fit_traverse.py`):

- **The reading model:** for every (a, taper) on a fine grid (a from 20 to 160 mm in 5 mm steps), the 1D model
  predicts each reading.
  - With the gas off, the probe's view of the bore.
  - With the gas on, the bead's own heat balance between the gas and the bore it sees. The bead is a 1.6 mm sphere,
    with Ranz and Marshall convection and emissivity 0.8 for oxidized Inconel.
- **The fit:** dT is solved by least squares. Each (a, taper) gets a weight exp(−ΔSSE/(2 × 2²)), with 2 K per
  reading.
- **The output:** the best (a, taper, dT), the weights, the residuals, and the line to put in the model,
  `G1.furnace_profile = family.make(a, 'taper', dT)`.
- **Where the fit goes:**
  - the same profile function in the 1D model;
  - the 3D cases' wall boundary condition;
  - the twin, which takes the fit's weights as its new, much narrower prior.
- **If the family misses:** a residual above about 3 K rms means none of the 18 shapes describes the furnace. Then
  fit a smooth wall profile through the same probe model instead. That is not written yet.
- **For a furnace other than option C's,** fit the gas-off rows only. The gas-on model keeps option C's tube and
  square section.

**The demo** (`python fit_traverse.py --demo`, `out/fit_traverse_demo.json`):

- **The traverse:** 39 positions, gas off and 1,000 sccm of argon, at 750 °C. It was made from a known profile
  (a = 55 mm, linear, dT = −4.0 K) with 1 K of reading noise.
- **The fit:** a = 55 mm, linear, dT = −4.3 K, with 0.87 K rms and 2.3 K at worst.
- **What it shows:** the plan has enough positions to tell the tapers apart. It does not test the probe model
  itself, since the same model made the data. The traverse in Rob's furnace does that.

## Limits

- **The prior rests on one line of a product page.**
  - How MTI measured its zone (end plugs, gas, which tube, which unit) is not stated.
  - "±2 °C" may be read against the set point or against the zone's center. The center factor assumes the first.
  - The zone-only sensitivity shows the cost of dropping that assumption: the coupon's offset widens to 6.8 to
    32.3 K.
- **The probe model is the view factor of a point on the axis of an open cylinder.**
  - It treats the quartz as opaque (emissivity 0.75, as the 1D model does) and leaves out conduction along the
    sheath.
  - It uses the 22 mm bore everywhere, including the 70 mm square section in the growth furnace.
- **dT's spread of 5 K is an agent assumption.** It dominates the coupon's offset, and the traverse measures it.
- **α comes from a single 3D check** (a = 50 mm, cos², recipe A with the 750 °C preheat). It is assumed to hold
  for the other tapers, flows and set points.
- **The same profile is used for both furnaces.** Two MTI units could differ. Traverse each one.
- **The growth model's own uncertainty is not included.** Only the best-fit constants are used (draw 0), so the
  spreads here are the profile's share alone. PR 89 gives the growth model's own bands.
- **The 1D model's chemistry along the 3D gas path moved PR 89's heights 6 % or less in 11 of its 12 cases.** It was
  29 % low at 300 sccm without preheat. The low point here is the nearest case to that edge.
- **The demo fit is self-consistent by construction:** the same reading model made and fitted the data. Its
  weights treat readings as independent, so they are overconfident (the weights collapse onto one profile).
  Real probe and position errors are partly shared, so use the fit's residuals to widen the weights.

## Files

| File | What it is |
|---|---|
| `family.py` | the profile family |
| `prior.py` | the probe's reading at 600 °C for each profile, the weights, and α → `out/prior_inputs.json`, `out/prior.log` |
| `sensitivity.py` | 216 runs of PR 89's 1D case code over profiles, dT and the four points → `out/runs.csv`, `out/sensitivity.log` |
| `analyze.py` | coupon temperature, growth and the Monte Carlo → `out/profile_prior.json` (for the twin), `out/spread_runs.csv`, `out/analyze.log` |
| `fit_traverse.py` | fits a measured traverse to the family; `--demo` makes and fits a synthetic one → `out/fit_traverse_demo.json` |
| `figures.py` | the two figures → `out/figures/profile_family.png`, `out/figures/profile_spread.png` (each with a `.json` of its numbers and sources; both pass the style checks) |

Rerun, from `simulation/coupled-cht/options/` (Python 3.12 with Cantera 3.2; `TWIN_ROOT` pointing at a checkout with
the twin's growth truth):

```
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python transient-c/profile/sensitivity.py --workers 1     # about 30 min: 216 runs of the 1D model and CRECK
python transient-c/profile/prior.py                       # seconds
python transient-c/profile/analyze.py                     # seconds
python transient-c/profile/figures.py
python transient-c/profile/fit_traverse.py --demo         # under a minute
```
