# Pore structure on every run, and how repeatable forests are from run to run (issue 122)

**Status (2026-12-31, agent-proposed).** A design study ahead of any design freeze. Every number is agent-proposed until Rob
sets it, and every error estimate is SIMULATED: no drop has touched one of these forests yet. Nothing was bought, quoted
or sent, and no vendor or person was contacted. Rob's group's unpublished results are not used.

**The oil drop is Claude's interpretation, not Rob's words.** Rob's PR 114 mentions an "oil test of pore size" on the
plain twin, with no method; Sterling recalled Rob mentioning "a rotating angle goniometer or something like that". This
study reads them as a drop of oil filmed as it soaks into the twin, and lists both for Rob to confirm (section 12).
Sterling's own words fix the rest: "We'd use cross-sectional SEM to verify pore sizes on a few samples but use a droplet
measurement device."

![The station concept](station/cad/out/station.png)

## Short answers

1. **Can a drop measure pore size on these forests?** Partly, and not through the contact angle. The contact angle is
   set by the top surface's chemistry and solid fraction, not the pore size, and a wetting oil spreads at nearly zero
   angle. What carries the information is how fast the drop soaks in sideways. That speed mostly reports the radius of
   the posts the liquid flows around (single tubes, or bundles of tubes), and weighing (the C72 bench balance, PR 121)
   gives the solid fraction, so together they give the spacing and the gap between tubes that flow sees. Simulated with
   hexadecane, the run-to-run random error of that gap is **8 to 9 %** for every forest type, and **about 14 %**
   absolute once calibrated against SEM cross sections of the same forest type. Before calibration the drop gives no
   absolute pore size: published models of the capillary pressure differ by 3 to 5 times on coated forests and 12 to
   40 times on bare ones. Zhao, Jacob, Stone and Hart (2016) ran a close version of this test, feeding water from a fine
   capillary into coated forests, and fitted the tube pitch.
2. **It needs infiltrated forests.** In Zhao et al.'s test, a bare forest "fractures and shrinks locally as the
   meniscus advances"; 8 nm of coating stopped it. So the likely route is the one Sterling named: infiltrate the twin
   first, then drop. Infiltration narrows the gaps but keeps each tube's center where it was, so weighing before and
   after infiltration separates growth (spacing) from infiltration (carbon added); the gap covers both (section 3).
3. **Where to infiltrate.** A second, small furnace for infiltration only keeps the growth tube free of infiltration
   carbon and keeps 25 to 42 runs a day, for $22,078 to $40,078 in parts. Infiltrating in the growth tube with a
   burn-off after every run costs $4,041 to $8,141 but halves the runs a day (12 to 22). Infiltrating in the growth tube
   without a burn-off, as BYU does now, lets wall carbon build up run after run, which is tube history the instrument
   is meant to control (DEC-262).
4. **The wetted area and density.** The final wetted area gives porosity only on heavily infiltrated forests (7 % error
   at 32 % solid); on as-grown forests it reports height, not porosity (an error of 530 to 860 %). Density comes from
   the balance on every run: 2 % on 500 um twins, 9 % on 50 um twins.
5. **The station: build it, for $12,241 to $15,781 in parts.** No commercial goniometer among the nine surveyed
   publishes an interface the instrument's code could call (only KRUSS names a "Remote Control API", terms not public,
   on a unit estimated at $60,000 to $100,000), and few offer the top view the soak-in speed needs. The built station has
   two USB3 cameras (side, with a telecentric lens and backlight; top, with a ring light), a self-refilling valve
   syringe pump, a 20 mm needle lift and a 200 mm fork stage on a 450 x 450 mm breadboard in a vented box. The robot
   sets the carrier into a nest; two pins lift the twin; a fork carries it to the drop and then past a comb into a
   waste box, so no oiled piece ever goes back (REQ-263). The concept CAD passes 30 collision checks.
6. **SEM on a few samples.** About 6 twins per forest type for the first calibration, in BYU's Electron Microscopy
   Facility: cleaved for height and tube diameter, and epoxy-filled and broad-beam polished for the gaps (section 5).
7. **Repeatability requirement.** REQ-262, beside REQ-206: run-to-run spread at or below 5 % for height and openings
   and 10 % for walls, density, flow spacing and infiltrated carbon, all agent-proposed. Twenty repeat runs show each
   limit at 95 % confidence when the true spread is half the limit, except the density of 50 um forests (about 50 runs).
8. **Optimizer.** An option, off by default, scores repeatability and a density target. In a 16-seed simulation, a
   density target lifts Bayesian optimization's on-target runs from 9 % to 64 %; scoring repeatability from two runs per
   recipe mostly costs height. The twin has no pore size, so a pore-size target cannot be tested yet (section 8).
9. **The cheap first test** uses forests the group already has, a pipette, a phone camera and about 8 h of BYU SEM
   time: about $400 and no equipment (POC-261, section 9).
10. **Budget.** With option C's tube, the request moves from $993,072 to $1,454,029 (PR 121) to **$1,005,313 to
    $1,469,810** with the station, and to $1,027,391 to $1,509,888 with the infiltration furnace. It straddles the
    $1.4 million line either way (section 10).
11. **Reproducibility can lead the science case.** Earlier work showed what moves forest height and density from run
    to run; nobody has measured the run-to-run spread of pore structure or patterned geometry, or separated growth from
    infiltration. A draft for the proposal is in [`proposal/reproducibility-theme.md`](../../proposal/reproducibility-theme.md),
    with a revised SQ-08 (section 7).

## 1. What to measure, and what "reproducible" could mean (item 1)

The three uses Rob named need different numbers. The table puts each next to what is published about its spread
between runs. Sources and tags are in [`literature/spreads-and-sem.md`](literature/spreads-and-sem.md).

| Use | What matters | Read on every run by | Published spread between runs | Limit proposed (REQ-262) |
|---|---|---|---|---|
| Collimators (infiltrated, patterned) | wall width, opening, height, wall reflection, carbon added | top image of the sample; side camera; balance | none published between fabrications; within one sample, height varies "as much as 10-15%" (Westover et al. 2022); wall reflection 0.10 to 0.35 run to run (Olsen 2024 dissertation) | height 5 %, wall 10 %, opening 5 %, carbon added 10 % |
| Ultra-black (as grown, tall) | density, tube diameter, height | balance; side camera | reflectance 0.0083 to 0.010 % between 3 samples, about 11 % (Laughlin 2022 dissertation) | density 10 %, height 5 % |
| Chromatography (infiltrated, then coated) | surface area, flow spacing, development time | drop; balance | development time 2.4 to 2.9 %, Rf within 0.03, 1 to 3 plates a type (Jensen 2012 dissertation, Jensen et al. 2013); a conventional plate's velocity constant 13 % over 37 determinations (Guiochon et al. 1980, Edison, not checked) | flow spacing 10 %, density 10 % |
| Any forest | height, density | side camera, balance | automated furnace: height 15 %, density 23 % (Oliver et al. 2013, RSI); manual furnace 31 % and 63 % over 280 forests (Oliver et al. 2013, ACS Nano); height 4 % with moisture controlled against 20 % without (Li et al. 2016); height 8 to 69 % depending on the recipe, over 95 forests (Lee et al. 2019, Table 1, Edison); number density 12 % over 5 wafers (Meshot et al. 2020) | as above |

**"Reproducible" has three meanings, and the plan uses all three,** in the way HPTLC practice separates its tolerances
(Reich et al. 2008: marker Rf within 0.02 for repeatability, 0.05 for intermediate precision, 0.07 for reproducibility):

- **Repeatability:** the same recipe, run after run, in one campaign. REQ-262 sets this.
- **Intermediate precision:** the same recipe across the things that change between campaigns: a new tube, a new
  catalyst lot, after maintenance, a different week. The study's deliberate changes measure this (section 7).
- **Reproducibility:** between instruments or labs. Out of scope for the build; the open data format (REQ-102) makes it
  possible later.

The run-to-run spread published so far is for height and density. For pore structure, patterned geometry and
infiltrated carbon mass, nothing between runs is published; Rob's group's own records may hold it (section 12).

## 2. The droplet test (item 2)

The model is [`droplet/model.py`](droplet/model.py) (a forward model of the wetted front and a 1,500-draw Monte Carlo
for each forest type); the literature is [`literature/droplet-physics.md`](literature/droplet-physics.md), which reads
in full the papers it relies on and tags the rest.

### 2.1 What each reading can and cannot give

| Reading | What it reports | On as-grown forests | On infiltrated forests |
|---|---|---|---|
| Contact angle (side camera) | the top surface's chemistry and solid fraction (Cassie-Baxter); a wetting oil goes to nearly zero | no pore size | no pore size |
| Soak-in speed: the wetted spot's radius against time (top camera) | the product of permeability and capillary pressure, which for sparse arrays goes as the post radius times ln(1/solid fraction) | the radius of the posts the liquid flows around (tubes or bundles), so the spacing once weighing gives the solid fraction | the coated radius, so the spacing and the gap |
| Final wetted area | the drop's volume over porosity times height | height, not porosity (an error of 530 to 860 %) | porosity, at 39 to 66 % error with 10 nm of carbon and 7 % with 25 nm |
| The balance (C72, before and after growth and infiltration) | mass per area, so density and solid fraction once height is known | 2 % (500 um) to 9 % (50 um) | 2 to 5 % |

The soak-in speed depends mainly on the post radius and only weakly on the spacing (Ishino et al. 2007 found the same
for tall pillars). That is why the drop must be read together with weighing: the balance gives the solid fraction, the
drop gives the radius of the flowing structure, and the two give the spacing. What the drop adds over weighing and a
TEM tube diameter is the structure that flow actually sees, bundles and waviness included; chromatography and the gas
reaching the inside of a forest during infiltration both depend on it.

### 2.2 Liquid and drop volume

**n-Hexadecane** (DEC-263): it wets carbon, has a vapor pressure of about 0.2 Pa so the drop does not dry and pull the
forest together during the test, gives tests of 27 to 68 s at 3 mPa s, and burns off without the silica a silicone oil
leaves near a CVD tool. Water sat on an as-grown film at 165 degrees for 5 min without entering (Boncel et al. 2011), though
Zhou et al. 2019 saw it soak in after about 3 min (Edison, not checked); isopropanol dries in about 1.5 min.

The issue's estimate holds: a 50 um twin's 6 x 13 mm window holds 3.9 uL of pore volume, so 1 uL fills about a quarter
of it. The model picks the volume that leaves a 2 mm wetted radius, so the front is read well inside the window:

| Forest (twin) | Solid fraction | Drop (uL) | Test (s) | Gap, run to run | Gap, after SEM calibration |
|---|---|---|---|---|---|
| Chromatography, as grown, 50 um | 0.6 % | 0.62 | 45 | 9 % (18 % with a 0.02 mg balance) | 15 % |
| Chromatography, infiltrated 10 nm C, 50 um | 7 % | 0.56 | 27 | 9 % | 14 % |
| Collimator, as grown, 500 um | 0.6 % | 6.2 | 44 | 8 % | 14 % |
| Collimator, infiltrated 10 nm C, 500 um | 7 % | 5.7 | 27 | 9 % | 14 % |
| Collimator, infiltrated 25 nm C, 500 um | 32 % | 5.7 | 55 | 9 % | 14 % |
| Ultra-black, as grown, 700 um | 0.4 % | 8.7 | 68 | 9 % | 14 % |

With the needle's own noise only (drop volume, the front's edge in 8 um pixels, height at the drop), the error is 3 to
4 %; the rest is an assumed 8 % per-run model error (bundling and crust differing from run to run), which only the
first test can measure. The as-grown rows hold only if the liquid leaves the forest intact, which it likely does not.

![Expected measurement error](droplet/out/fig_error.png)

### 2.3 Does the liquid pull bare nanotubes together?

Drying is the main driver of densification: freeze-dried arrays formed no cells (Chakrapani et al. 2004), and forests
held wet for more than 5 min did not deform until they dried (Yoshimoto et al. 2019). Hexadecane barely evaporates, so
drying is avoided. But the advancing front itself can damage a bare forest: Zhao et al. 2016 saw it fracture and shrink
as the meniscus passed, and Boncel et al. 2011 saw a "slight depression" where organic liquids entered an as-grown film. Coating
stops it: 8 nm of ALD alumina gave "no densification or cracking", 4 nm gave small cracks (Zhao et al. 2016), and 5 to
30 nm of a polymer also held forests (Sojoudi et al. 2017). No threshold for CVD carbon is published; POC-261 measures
it. So: **treat the drop as destructive on as-grown twins, and plan on infiltrating first.**

### 2.4 The simplest useful version, and the twin is used up

One drop, one top camera, the balance. The side camera adds the drop volume as it leaves the needle (2 % to 1.5 %) and
the contact angle as a check on wetting, but the reading comes from the top view. The twin is used up: it carries oil,
it never returns to the carrier (REQ-263), and an SEM calibration twin is wetted at one end only, so the dry end serves
as its own reference.

## 3. Infiltrate first: where, and what the reading then means (Sterling's follow-up, item 1)

[`infiltration/routes.py`](infiltration/routes.py) compares four routes on option C's growth cycle (34 to 57 min, 25 to
42 runs a day). Starting point: [`simulation/infiltration/`](../../simulation/infiltration/README.md) (BYU infiltrates
at 900 C for about 10 min right after growth at 750 C, Westover et al. 2022; 11 to 25 nm of carbon a minute).

| Route | Added per run | Runs a day | Added parts | Effect on the next growth |
|---|---|---|---|---|
| A. In the growth tube, burn-off after each infiltration | 32 to 67 min | 12 to 22 | $4,041 to $8,141 | every growth starts from the same burned-clean tube; the air step needs an interlock and an EHS review |
| A0. In the growth tube, no burn-off (BYU's practice) | 14 to 35 min | 16 to 30 | $0 | wall carbon builds up run by run, so every growth sees a different tube; option C's windows darken |
| B. In the growth tube, inside a removable liner | 17 to 41 min | 15 to 28 | $1,000 to $2,700 | as A0 between liner changes, then a step change; a person opens the tube every 30 to 40 runs |
| C. A second furnace for infiltration only | 3 to 5 min (the robot) | 25 to 42 | $22,078 to $40,078 | none from infiltration; only the forest's minutes in air between the tubes are new (untested) |

**Proposed (DEC-262): C for the plan, A as the fallback.** C also lets the twin be infiltrated while an ultra-black
sample stays as grown, which no in-tube route allows. A resets the tube's history on every run, which may itself narrow
the spread; the study can test that (section 7). PS50 to PS56 (route C) and PS60 to PS63 (route A) are in
[`metrology/bom.csv`](../bom.csv) at qty 0, with a budget scenario of their own.

**What infiltration does to the reading.** A conformal coating of thickness c leaves each tube's center where it grew,
so the center-to-center spacing s stays the forest's own; the tubes grow fatter (radius a + c) and the gap narrows to
s - 2(a + c). The drop on the infiltrated twin gives a + c and, with the solid fraction from weighing after
infiltration, s; the mass added by infiltration gives c. So each run reports three numbers, and the repeatability
question splits cleanly:

| Number | Read from | Repeatability of |
|---|---|---|
| Spacing s | drop and balance, after infiltration | growth only (if the coating is conformal) |
| Carbon added | balance, before and after infiltration | infiltration only |
| Gap s - 2(a + c), the pore size an application sees | drop and balance | both |

If the coating is thicker at the top (BYU's top seals after about 14 min at 900 C), the drop reads an average weighted
toward the open layers, and the SEM sections at three heights (section 5) show how far the conformal picture holds. A
short, light infiltration (2 to 5 min, 10 to 25 nm on the twin) is closer to conformal than a full one.

## 4. The station (item 3)

The survey is [`station/survey.md`](station/survey.md) (nine commercial lines read on the makers' pages, prices and
lead times with their basis) and the concept is [`station/cad/model.py`](station/cad/model.py) with its checks in
[`station/cad/out/checks.md`](station/cad/out/checks.md).

| | Commercial goniometer | Built station (recommended, DEC-265) |
|---|---|---|
| Price | Ossila $3,000 and Droplet Lab $6,485 (manual or phone-based, no interface); KRUSS, DataPhysics, Biolin, FTA, Kyowa by quote, estimates $15,000 to $100,000 | $12,241 to $15,781 in parts (PS1 to PS32; 16 of 29 lines at fetched prices) |
| Interface the instrument can drive (REQ-101) | none published; KRUSS's DSA100 lists an optional "Remote Control API" whose terms are not public | cameras through VmbPy (BSD-2) or any GenICam library; Zaber ASCII; the pump's serial protocol (open drivers exist); lights from digital outputs |
| Top view of the wetted spot | DataPhysics (TV-VS accessory) and FTA (transparent samples) only | yes, the main reading |
| Lead time | not published; estimate 6 to 20 weeks | Zaber 1 to 5 days; Edmund lenses in stock, backlight 2 to 8 weeks; breadboard 1 to 4 weeks; pump by quote (estimate 2 to 8 weeks) |
| Robot loading | open front; the nest, the twin's removal and the waste are custom either way | built around the robot (below) |

**How it works with the robot.** The mobile manipulator sets the carrier into a nest at the front of the station, from
above, through a clear 70 x 60 x 220 mm column. Two 1.5 mm pins rise 3 mm through holes in the carrier's floor and lift
the twin; a fork of two 0.3 mm tines slides under it (1.7 mm under the twin, 0.7 mm over the carrier); the pins drop and
the fork carries the twin 100 mm into the vented box. The needle comes down to 0.3 mm above the forest at 45 degrees, so
the top camera sees past it, and the pump feeds the drop. Then the fork runs on under a comb tooth that holds the twin
back, and the twin slides off the tines into the waste box. The robot takes the carrier, with the patterned sample
still in it, back to the hotel. The carrier needs two 1.8 mm holes under the twin's place: a change to IF-01 (DEC-264).

**Footprint:** a 450 x 450 mm breadboard on bench S2 east of the at-line enclosure in the current layout (509 x 914 mm
free); to be re-checked once the room is chosen (PR 121, DEC-939).

**Vapor and cleanup.** Hexadecane's vapor pressure is about 0.2 Pa. A wetted 2 mm spot loses about 0.6 ng a second by
diffusion (estimate), so about 70 ng a test; the box is exhausted and the waste box closed. An oiled twin riding back
with the sample would lose about 50 ug a day near clean pieces, which is why REQ-263 forbids it. A person empties the
waste box (gloves, a written procedure); hexadecane burns off clean if a piece is ever baked.

**What the checks show** (exact booleans over every pair of parts, 30 poses of the sequence): no collisions; tines
1.25 mm beside the patterned sample's forest, 1.0 mm beside the pins and 0.75 mm beside the comb; the side camera sees
the drop over 9 rays and the top camera the spot's edge over 12 (one crosses the needle's 0.24 mm shadow, by design).
A planted fault (pins lifting 1 mm instead of 3) fails two checks. Every part is an envelope with its source stated,
not the maker's CAD; no vendor file was used or committed.

## 5. SEM on a few samples (item 4)

The methods review is part B of [`literature/spreads-and-sem.md`](literature/spreads-and-sem.md).

- **Why the side view of a cleaved forest misleads:** it sees about 1 um deep, so tubes behind tubes fill the image and
  a 100 nm spacing looks like 10 nm. Gaps need a plan-view section through a filled forest, or a TEM lamella.
- **As grown:** score and snap for height, alignment and tube diameter only. For gaps, fill the forest with
  solvent-free epoxy under vacuum (or electroplate nickel, as Noyce et al. 2019 did), then cut plan views at 20, 50
  and 80 % of the height by polishing and a broad-beam ion flat mill. Avoid razor cuts, ultramicrotomy and gallium FIB
  on unfilled forests. Check one condition against a FIB lamella in the TEM.
- **Infiltrated:** the broad-beam ion mill is the main tool; its millimeter-wide faces map porosity against height.
  Read coated diameters from snapped faces, not FIB faces, where deposited carbon hid them (Noyce et al. 2019).
- **Images to a pore-size distribution:** 1 to 2 nm pixels (as grown) or 3 to 5 nm (infiltrated), in-lens secondary
  electrons at 1 to 2 kV on the Verios; at least 10 fields at each of 3 heights on a grid; a threshold that keeps the
  TEM tube diameter, reported over a 10 % band; watershed to split touching tubes; nearest-neighbor distances from tube
  centers, local thickness, and a simulated intrusion (PoreSpy's porosimetry filter), which gives the bottleneck sizes a
  liquid front sees; stop when running means move less than 3 % over 3 fields; bootstrap the confidence intervals;
  compare image porosity with weighing.
- **How many:** 6 twins per forest type for the first calibration (low, middle and high drop readings, two each), then
  2 per type each quarter as a check. With four types that is 24 sections to start, about 60 h of SEM and polisher time,
  roughly $2,000 at the facility's rates.
- **How it calibrates the drop:** for each type, fit the SEM gap (the intrusion size) against the drop's gap on the
  6 twins, as a ratio with its uncertainty; apply it to every run of that type; recalibrate when the recipe family
  changes or a quarterly check falls outside two standard deviations. The simulated after-calibration error (14 %)
  assumes 10 % left in that ratio.
- **Twin against patterned sample:** section both pieces of 3 pairs from 3 runs at the same heights. Compare the gap
  distributions inside walls (at least 1 um from an edge, where crowding differs) with the twin far from its edges;
  pass if the median gaps agree within 10 %. If they differ, keep a correction factor and section the sample on a
  fraction of runs.
- **Where:** BYU's Electron Microscopy Facility (Verios, Apreo, Helios FIB-SEM, TF20 TEM, and a JEOL broad-beam ion
  polisher at $15 for 2 h; SEM at $30 an hour for the subsidized colleges), DEC-266. The benchtop SEMs surveyed in
  [`../sem-survey.md`](../sem-survey.md) separate neighboring tubes 80 to 110 nm apart but not the 10 to 50 nm gaps left
  after infiltration; a few sections a month do not justify buying one.

## 6. The repeatability requirement, and how many runs show it (item 5)

**REQ-262** (beside REQ-206, all limits agent-proposed): run-to-run coefficient of variation, after the measurement's
own noise is removed, at or below 5 % for height and opening width and 10 % for wall width, density, flow spacing and
infiltrated carbon. The test is a one-sided 95 % upper confidence bound on the spread from repeat runs
([`repeatability/n_runs.py`](repeatability/n_runs.py)):

| Quantity | Limit | Measurement noise | Runs for an 80 % chance of passing if the true spread is half the limit | ... if it is three quarters |
|---|---|---|---|---|
| Forest height | 5 % | 2 % | 15 | 60 |
| Wall width | 10 % | 5 % | 18 | 72 |
| Opening width | 5 % | 2 % | 15 | 60 |
| Density, 500 um twin | 10 % | 2 % | 11 | 46 |
| Density, 50 um twin | 10 % | 9 % | 48 | 169 |
| Flow spacing (drop) | 10 % | 3 % | 12 | 52 |
| Infiltrated carbon | 10 % | 1 % | 10 | 43 |

Twenty repeat runs cover every row at half the limit except the 50 um density, where the balance's own noise nearly
equals the limit; there the measurement, not the forest, sets what can be shown. REQ-261 (the reading on every run) and
REQ-263 (no oiled piece returns) go with it.

## 7. Reproducibility as a science theme (Sterling's follow-up, item 2)

The draft for the proposal is [`proposal/reproducibility-theme.md`](../../proposal/reproducibility-theme.md); SQ-08 is
revised to match in [`requirements/questions.yaml`](../../requirements/questions.yaml) and
[`science/questions.md`](../../science/questions.md). In short:

- **What earlier work has shown:** height and density vary 15 to 63 % between runs of one recipe; humidity, barometric
  pressure and sample position contribute, and isolating the furnace and automating placement cut the spread by more
  than half (Oliver et al. 2013); controlling moisture took the height spread from 20 % to 4 % (Li et al. 2016); baking
  the reactor cut it sixfold (Lee et al. 2019); an idle reactor gave forests ten times taller (Tomaraei et al. 2022).
- **What nobody has shown:** the run-to-run spread of pore structure, patterned walls and openings, or infiltrated
  carbon, and how much of it comes from growth and how much from infiltration.
- **What this instrument controls or measures that others don't:** the iron read on every coupon before air (REQ-205),
  the alumina lot (REQ-251), minutes in air (REQ-204), a twin beside every sample (REQ-206), the robot placing every
  carrier the same way, the tube's history logged and reset, height during growth, mass and pore structure after every
  run (REQ-261), and infiltration in its own furnace.
- **The study:** 30 repeat runs of one recipe over two weeks (three a day, so day-to-day drift shows); then one
  deliberate change at a time, 10 runs each (humidity, tube history, catalyst lot, preheat temperature, position in the
  tube, minutes in air), each against the 30-run baseline, which detects a shift of about one run-to-run standard
  deviation with 80 % power; then 20 runs with the closed loop correcting and 20 without. About 130 runs, spread over six to eight
  weeks so drift shows, between other work.

## 8. Optimizer option (item 6)

[`twin/repeat_target.py`](../../twin/repeat_target.py) adds a score, off by default and wired into no existing arm, that
subtracts each output's run-to-run spread (net of known measurement noise) and the distance from a target density or,
later, a target flow spacing. [`optimizer/compare.py`](optimizer/compare.py) compares random search, one factor at a
time and Bayesian optimization over 16 truth seeds and 60 runs each; [`optimizer/README.md`](optimizer/README.md) has
the details. No published twin result and nothing on the supercomputer changed.

![Optimizer comparison](optimizer/out/fig_compare.png)

- A density target lifts Bayesian optimization's on-target runs from 9 % to 64 % (better in 15 of 16 seeds), at about a
  third of its height-only pick's height.
- Scoring repeatability from two runs per recipe mostly costs height: two runs estimate a spread poorly, and the twin's
  density spread is the same at every recipe by construction.
- The drop's wetted area cannot steer density (3 % on target); weighing can, with either balance at these heights.
- **What the simulator cannot represent, so this study does not invent it:** pore size (the twin has none; a spacing
  computed from density and tube diameter would add nothing and ignore bundling), infiltration, densification by the
  drop, any difference between twin and sample, recipe-dependent spread (fitted to one recipe), catalyst-film scatter
  and reactor seasoning.

## 9. The cheap first test (item 7)

[`poc/POC-261-droplet-on-existing-forests/`](poc/POC-261-droplet-on-existing-forests/README.md): 12 pieces of forests
the group already has (as grown and infiltrated, about 50 and 500 um, three from one run each), hexadecane and
dodecane from a pipette, a phone or lab camera above, and about 8 h of BYU SEM time. About $400, no equipment. Pass
limits, set before any data: the spot's edge found in 90 % of frames; the soak-in model fits within 3 % of the radius;
the wetted half within 10 % of the dry half in SEM (expected to fail as grown and pass infiltrated); three twins from
one run within 10 %; the two liquids' speeds in the ratio of surface tension over viscosity within 15 %.

## 10. Budget (item 8)

| | Parts | Request with option C's tube | Against $1.4 million |
|---|---|---|---|
| Before this study (PR 121, with the C72 balance) | | $993,072 to $1,454,029 | high end over by $54,029 |
| With the built station (PS1 to PS32, now in every scenario) | +$12,241 to +$15,781 | $1,005,313 to $1,469,810 | high end over by $69,810 |
| Also the infiltration furnace (route C, its own scenario) | +$22,078 to +$40,078 | $1,027,391 to $1,509,888 | high end over by $109,888 |
| Or the burn-off parts instead (route A) | +$4,041 to +$8,141 | not a scenario; about $1,009,000 to $1,478,000 | high end over by about $78,000 |

From [`bom/cost.md`](../../bom/cost.md); parts are budgeted as fabricated equipment, outside the indirect base, and the
personnel rates are placeholders. The request straddles the $1.4 million line in every case; RISK-957 (PR 121) covers
that. The SEM calibration (about $2,000 to start) and liquids are operating costs, not parts.

## 11. Synchrotron X-ray methods (Sterling's follow-up, item 3; an idea, not part of the plan)

Small-angle X-ray scattering averages over millions of tubes without cutting the forest. With a beam of 10 to 100 um it
can be stepped up a forest's height and gives the tube diameter distribution, the alignment and, with X-ray
attenuation, the mass density at each height; Hart's group mapped forests this way (Wang et al. 2007; Bedewy et al.
2009 and 2011), and Meshot et al. 2020 did it on forests from a commercial system. It does not give a unique pore-size
distribution: the gap comes out of a structural model, so it is a check on SEM rather than a replacement (Edison's
review, q3). Nanoscale X-ray tomography (transmission X-ray microscopy or ptychography, voxels of tens of nanometers at
some beamlines) might image the pore network of an infiltrated forest in 3D, though as-grown tubes give little contrast;
no study of a CNT forest was found. Both need beam time through a facility's general-user proposals (APS, NSLS-II,
CHESS, ALS, SSRL), which take months. Worth one proposal once POC-261 has shown which forest types the drop can read.

## 12. Questions only Rob can answer (shortest first, for January 7)

1. Is an oil drop what you meant by the "oil test of pore size"?
2. Did you mean a tilting-stage goniometer (advancing and receding angles)?
3. Which forest types need the pore-structure reading: chromatography, collimators, ultra-black?
4. Does your group have run-to-run records of wall width, opening, density or infiltrated mass?
5. Are the limits in REQ-262 right (5 % height and openings, 10 % walls, density, spacing, carbon)?
6. Would you infiltrate the twin alone, leaving an ultra-black sample as grown?
7. Do bare forests survive an oil front in your experience, and how much carbon stops it?
8. Second infiltration furnace, burn-off in the growth tube, or neither for now?
9. Does your group condition its tube on purpose (seasoning), or burn it clean between runs?
10. Which pore size matters for each use: the gap between tubes, between bundles, or the bottleneck a liquid sees?
11. Should reproducibility lead the proposal's science case, ahead of growth kinetics (SQ-01)?

## 13. Files

| Folder | What | Rerun |
|---|---|---|
| [`droplet/`](droplet/) | forward model, Monte Carlo, error budget, figure | `python droplet/model.py --n 1500; python droplet/figure_error.py` (about 4 min) |
| [`repeatability/`](repeatability/) | repeat runs needed per limit | `python repeatability/n_runs.py` |
| [`infiltration/`](infiltration/) | infiltration routes: time, runs a day, parts | `python infiltration/routes.py` |
| [`station/`](station/) | survey, candidate BOM, concept CAD, checks, render | `python station/cad/model.py` (40 s, CadQuery), `xvfb-run -a python station/cad/render.py` |
| [`optimizer/`](optimizer/) | option comparison on the twin | see [`optimizer/README.md`](optimizer/README.md) (about 5 min) |
| [`literature/`](literature/) | droplet physics, spreads and SEM methods, with sources and BibTeX | |
| [`poc/`](poc/) | POC-261, the cheap first test | |
| [`../../research/edison/2026-12-31-pore-structure/`](../../research/edison/2026-12-31-pore-structure/) | four Edison literature tasks, fetched | |

Records: REQ-261 to REQ-263, RISK-261 to RISK-265, DEC-261 to DEC-266, BOM lines PS1 to PS32 and PS50 to PS63 in
[`../bom.csv`](../bom.csv).
