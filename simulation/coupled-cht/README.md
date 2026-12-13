# Coupled heat, flow, chemistry and stress model of the reaction cell

Ping J on PR 70. Sterling asked three things after the v3 video:

> I worry a bit about uniform heating of the substrate given the heater underneath. Maybe that's just typical of CNT
> growth runs though, given that we are flowing new gas in constantly that isn't hot to begin with.

> Did you already run CalculiX for stress and heat analysis, as well as CFD and such? Not sure if you can combine
> both, but that would be ideal given the mix of heating and gas flow considerations, especially where the gas
> mixture and the gas flow rates are a variable that will be tuned.

> You can be iterative in swapping things back and passing data back and forth between different simulation
> methods at specific time steps even.

The simulation wave (PR 42, branch `claude/simulation-wave`) ran the heat (CalculiX, run 1), the gas flow (OpenFOAM,
run 2) and the chemistry (Cantera, run 3) separately, each with assumptions standing in for the others. This folder
combines them. Nothing in PR 42's folders was edited; its meshes, properties and results were reused by reading them.

All numbers are simulated. Cases ran on the coarse mesh on the GitHub runner unless a row says otherwise.

## Answers

**1. Is the uneven heating typical?** Partly.

- **The offset is typical:** a coupon running well below its heater is normal in cold-wall reactors (literature
  table below). Ours is larger than most: in BYU recipe A at a 950 °C set point the coupon's center sits at 779 °C,
  171 K below the heater. Most of that falls across the 1.35 mm gas pocket between the button's recessed face and
  the quartz carrier (ping C's thermal-cut figure).
- **The spread across a 20 mm coupon is large:** its corners run 60 K colder than its center, and only its middle
  8 mm square stays within ±5 K. Published cold-wall stages report a few kelvin across the sample, and vendors
  specify ±2 to ±8 K.
- **Why:** the corners sit 14.1 mm from the center, beyond the 25.4 mm button's 12.7 mm radius, so the carrier under
  them overhangs the heater. The incoming gas is cold (42 °C entering the cell with the preheater off) and tilts the
  field by about 8 K, colder upstream, but the heater's size sets most of the spread.
- **What helps most is a smaller coupon:** a 10 mm coupon on the same heater spans 7.5 K, and its ±5 K square is
  9 mm, nearly all of it. Its corners sit 7.1 mm from the center, inside the heater element's 9.15 mm radius.
- **What else helps:** a SiC carrier cuts the 20 mm coupon's spread to 41 K, and putting the 1 in. heater's element
  in a 2 in. alumina button with a SiC carrier, to 32 K (table in [Coupon uniformity](#coupon-uniformity)). A 2 in.
  heater with a matching heated field was too slow to finish here; it is in the ORC list of 20 coupon and heater
  cases.

**2. Can the heat, flow and stress be combined?** Yes, in two ways, both done here:

- **One model with everything in it:** OpenFOAM's `chtMultiRegionSimpleFoam` solves the gas and 13 solid regions
  together, with radiation (fvDOM) and gas properties from Cantera.
- **Two solvers coupled both ways:** OpenFOAM solves the gas and CalculiX the solids (with exact view-factor
  radiation). Through preCICE they swap surface temperatures and heat fluxes every 20 s of the heat-up and iterate
  until they agree, on average 2.2 times per 20 s window. CalculiX then gives the thermal stress.
- **Where coupling changes the answer:**
  - Against run 1 (CalculiX alone, with assumed convection), the resolved gas takes 13 K off the coupon (765 against
    778 °C at 15 min) and makes the heater draw 9 % more (138 against 126 W).
  - It also cuts the viewport glass's hot-to-cold difference from 49 to 41 K, and so its peak tension from about
    9 to 7.9 MPa. That is still above the 4 to 6 MPa long-term allowable, so run 1's verdict on the glass stands.
  - A one-way map of the OpenFOAM model's temperatures into the same stress model gave 4.6 MPa and would have
    passed the glass. The OpenFOAM model's 24-direction radiation under-heats the glass's center; the coupled
    model's CalculiX side uses exact view factors.

**3. What do the gas mixture and flow do?** A design-of-experiments sweep over C₂H₄, H₂, Ar and He fractions,
water, total flow and the heater and preheater set points is running on the runner (8 cases, main effects); the
64-case sweep that fits a full response surface is written for BYU's supercomputer (ORC). Results:
[Design of experiments](#design-of-experiments).

## What is modeled

**Geometry:** the growth cell as drawn (`design/growth/`): a water-cooled DN63CF six-way cross with the viewport
(Accu-Glass VPZL-450, 7056 glass in a Kovar sleeve), the gate valve, the quartz preheat tube on the inlet and the
exhaust tee. The HeatWave 102746 stage (`cad/library/heatwave-labs/102746/`): alumina button with its recessed face,
the heater layer, the Mo shield, stem, clamp, posts, plate and the PEEK connector. On the button, a
44 × 32 × 1.6 mm quartz carrier with a 20 × 20 × 0.5 mm Si coupon (bare, or with a 1 mm forest). The geometry
module is run 1's (`mesh/geometry.py`, extended with the design variants), meshed with gmsh as one conformal
tetrahedral mesh: 313,000 cells on the coarse level, 731,000 on the medium.

**Physics, single model** ([`cht/case.py`](cht/case.py)):
- Gas: laminar, buoyant, steady, at 1 atm. Mixture properties (cp, viscosity, conductivity against temperature)
  are fitted from Cantera (gri30 transport, with CRECK's helium) for each recipe ([`props.py`](props.py)).
- Solids: conduction with temperature-dependent properties from run 1's property file.
- Radiation: fvDOM in the gas, 24 directions, gray surfaces with run 1's emissivities. The button's recess is a
  sealed 1.35 mm gas pocket with no room for flow; it is a conducting region with the gas's conductivity plus the
  radiation across it.
- Heater: the heater layer held at the set point. The water coil and the room are the outside boundaries (run 1's
  coefficients); the gas enters at 42 °C (run 2's tube exit with the preheater off) or at the preheater's
  temperature.

**Physics, coupled both ways** ([`precice/`](precice/)):
- Fluid participant: `buoyantSimpleFoam` on the gas region only, 20 pseudo-steady iterations per 20 s window. The
  cell's gas holds 2 to 3 J/K, against more than a kilojoule per kelvin in the steel, and its flow adjusts in
  seconds, so a steady gas in each window is a good model of a heat-up that takes minutes.
- Solid participant: CalculiX on all the solids, quadratic tetrahedra (49,412 nodes), transient, with cavity
  radiation between all gas-wetted faces (8,576 faces, view factors traced with 2,000 rays per face).
- Exchange: CalculiX sends the wall temperature, OpenFOAM sends the heat flux. Serial-implicit coupling with IQN-ILS
  acceleration, nearest-neighbor mapping, convergence at 0.2 % in temperature and 3 % in heat flux, at most 6
  iterations per window. Solver image: OpenFOAM v2412, preCICE 3.5.0, the official OpenFOAM adapter 1.4.0 and
  CalculiX adapter 2.20 ([`docker/Dockerfile`](docker/Dockerfile)).

**Chemistry** ([`chem/loop.py`](chem/loop.py)): the CRECK C1-C3 mechanism (run 3's) on the computed temperature
field. The preheat tube is a plug-flow reactor; the cell is split into 24 temperature bins, each a stirred volume
with the gas volume the model puts at that temperature. It gives the species reaching the catalyst and the heat the
reactions release or take up in each bin, which the model can feed back as a source term.

## Validation

| Check | This model | Reference |
|---|---|---|
| Run 1's recipe (H₂/Ar 60/40, 1200 sccm, forest, 950 °C): coupon center | 773.0 °C | 778.6 °C (run 1) |
| same: heater power | 120.6 W | 124.0 W (run 1) |
| Gas entering the cell, BYU A at 1200 sccm, preheater off | 42 °C (an input) | 41 to 43 °C (run 2) |
| Coupon range, coupon centered, quartz carrier | 60 K | 78 K (run 2's carrier conduction model) |
| Coupon range, SiC carrier | 41 K | 63 K (run 2) |
| Offset from heater to substrate | 171 K | up to 50 K for a chip clamped to a 1 in. button in a 6-way cross (Dee 2015) |

- **Run 1:** the 5.6 K and 3 % differences come from the gas: run 1 assumed film coefficients, this model computes
  them.
- **Run 2:** its two-layer conduction model of the carrier and coupon took film coefficients from the gas-only CFD
  and held the coupon's mean at 750 °C. This model solves the heater, the pocket under the carrier, the carrier and
  the gas together, and puts less of the spread on the coupon.
- **Dee 2015:** the chip there is clamped to the heater, with no carrier and no gas pocket under it, so its offset is
  smaller.
- **Convergence:** 3,000 iterations. Over the last 200 the coupon center moved 0.2 K and a corner probe 1.2 K, and
  the heater's power matches the heat leaving through the walls and the gas to within 5 %.
- **Mesh:** the medium mesh (731,000 cells) of the BYU A case is running on the runner; the medium and fine meshes
  for both recipes are in the ORC campaign (below).

## Coupon uniformity

The early table for ping I is [`out/uniform_zone.csv`](out/uniform_zone.csv) (every case, surface, shape and
size), summarized in [`out/uniform_zone_summary.csv`](out/uniform_zone_summary.csv); [`out/README.md`](out/README.md)
explains the columns. "±5 K square" is the largest centered square whose every point lies within 5 K of the square's
own mean.

| Case (BYU A, 950 °C set point) | Heater | Coupon center | Coupon range | ±5 K square | ±10 K | ±20 K |
|---|---|---|---|---|---|---|
| 1 in. button, quartz carrier (as drawn, coupon centered) | 130 W | 779 °C | 60 K | 8 mm | 12 mm | 15 mm |
| SiC carrier | 174 W | 729 °C | 41 K | 10 mm | 13 mm | 16 mm |
| 2 in. alumina button, 1 in. heated field, SiC carrier | 196 W | 730 °C | 32 K | 11 mm | 14 mm | 17 mm |
| 10 mm coupon, quartz carrier | 131 W | 778 °C | 7.5 K | 9 mm (of 10) | 9 mm (of 10) | 9 mm (of 10) |

Squares are tested in whole millimeters inside the sampled grid, so 9 mm is the largest a 10 mm coupon can show;
its whole top lies within 5.0 K of its mean (776 °C). The 10 mm case was stopped at 2,000 iterations to
free the runner for the sweep; its coupon range had stayed within 0.5 K since iteration 1,500.

![](out/figures/uniform_zone_variants.png)

![](out/figures/coupon_byua_950_coarse_bare.png)

![](out/figures/section_byua_950_coarse_bare.png)

## Two-way heat-up

The run 1 recipe, ramped at 100 °C/min to 950 °C ([`out/coupled/heatup_h2ar60.json`](out/coupled/heatup_h2ar60.json)):

| At 15 min | Both ways | Run 1 (CalculiX alone) |
|---|---|---|
| Coupon center | 765 °C | 778 °C |
| Heater | 138 W | 126 W |
| Viewport glass, hottest point | 68 °C | 77 °C |
| Viewport glass, hottest minus coldest | 41 K | 49 K |
| Fastest heating of the glass's center | 6.5 °C/min (at 10 min) | 8.0 °C/min |
| PEEK connector | 48 °C | 60 °C |

- The coupon trails run 1 by 13 to 24 K throughout the ramp, and settles 13 K lower.
- The 45 windows took 32 min on the runner (2 gas processes, 2 CalculiX threads, sharing the machine).
- The run stops at 15 min. Run 1's glass difference peaked at 20 min, only 1.6 K above its 15 min value; the ORC job
  runs the coupled heat-up to 30 min.

![](out/figures/heatup_heatup_h2ar60.png)

## Viewport, seals and flanges

Stress uses run 1's viewport model (`stress/viewport_stress.py`, copied and adapted): the VPZL-450 glass in its
Kovar sleeve on the CF flange, loaded with the temperatures of each model mapped onto it.

| Temperatures from | Glass max − min | Peak glass tension, Kovar sleeve | Free disc |
|---|---|---|---|
| OpenFOAM model alone, steady, mapped one way | 19.6 K | 4.6 MPa | 5.5 MPa |
| Both ways, 5 min | 4.4 K | 0.9 MPa | 0.9 MPa |
| Both ways, 10 min | 27.5 K | 5.4 MPa | 5.9 MPa |
| Both ways, 15 min | 41.4 K | **7.9 MPa** | 8.6 MPa |
| Run 1 (CalculiX alone), steady | 44.2 K | 8.3 MPa | |
| Run 1, 20 min (its heat-up peak) | 50.6 K | 9.3 MPa | |

- The long-term allowable for glass is 4 to 6 MPa (SCHOTT TIE-33). The peak sits at the glass's rim on the vacuum
  side, at the seal.
- The peak follows the glass's hot-to-cold difference at about 0.19 MPa per K in every case, as run 1 found.
- Metal parts at 15 min: 30 MPa von Mises in the Kovar and 6 MPa in the flange (run 1, steady: 43 to 49 and 20 to
  54 MPa).
- Seals at 15 min, against their limits: PEEK connector 48 °C (glass transition 143 °C), feedthrough flange 27 °C
  (250 °C), FKM O-rings at most 24 °C (204 °C), gate valve 22 °C (120 °C), CF gaskets 28 °C (450 °C). Run 1's
  steady values are higher (PEEK 110 °C) because the flanges keep warming for hours; all stay inside their limits.

![](out/figures/viewport_stress.png)

## Cantera in the loop

Running: the BYU A recipe with the preheater on (gas leaving the tube at 750 °C), with the reaction heat fed back
into the gas model for two rounds. Baseline, preheater off (`out/chem/byua_950_coarse_bare.json`):

- The cell holds 2.24 L of gas, and the gas spends 90 s in it on average, but only 1.9 mL of it is above 700 °C.
  The gas spends 0.02 s that hot.
- The reactions take up 0.003 W net: no feedback on the temperatures is needed for recipe A without the preheater.
- At the catalyst: 29 ppm acetylene and 96 ppm of carbon species other than ethylene.

## Design of experiments

Running on the runner: 8 cases, a two-level fractional design ([`doe/design.py`](doe/design.py),
[`doe/runner_design.csv`](doe/runner_design.csv)) over seven variables: the heater set point (850 or 950 °C), total
flow (600 or 1200 sccm), the C₂H₄ fraction (0.20 or 0.58), the He fraction (0 or 0.30), the Ar share of the rest (0
or 0.5; H₂ makes up the remainder), water (0 or 500 ppm) and the preheater (off, or gas entering at 727 °C). Each
case starts from the converged baseline. [`doe/fit.py`](doe/fit.py) gives the main effect of each variable on the coupon's uniformity,
temperature, the residence time, the carbon reaching the catalyst and the seal and glass temperatures. The 64-case
design for the full quadratic surface is [`doe/orc_design.csv`](doe/orc_design.csv).

## Published cold-wall reactors

[`literature/cold-wall-uniformity.md`](literature/cold-wall-uniformity.md) tabulates 33 sources (search log:
[`literature/search-log.md`](literature/search-log.md)). In short:

- **Offsets of tens of kelvin are typical, and careful groups measure them:** about 20 K for a substrate on a heated
  Si platform (Hart 2006), up to 50 K at 1000 °C for a chip clamped to a 1 in. button heater in a 6-way cross like
  ours (Dee 2015).
- **Spreads of tens of kelvin across a 10 to 20 mm substrate are not reported or accepted.** A recent model of a
  cold-wall CNT reactor gives a few kelvin (Aurenzi 2025), and heater vendors specify ±2 to ±8 K over their heated
  face.
- **What others did:** a heater larger than the substrate, a better holder, heat from both sides, and calibrating the
  substrate temperature in place.
- Edison Scientific refused the repository's key for literature jobs ("Permission denied"), as on 2026-12-09, so
  the survey is from manual searches; the queries are kept in [`literature/edison/`](literature/edison/).

## The large sweep on ORC

[`orc/`](orc/) holds ready-to-run SLURM jobs and [`orc/BRIEF.md`](orc/BRIEF.md), the brief for an approval-gated ORC
session (Sterling starts one; this run did not):

| List | Cases | What |
|---|---|---|
| base | 2 | the two baselines, 3,000 iterations |
| mesh | 4 | medium and fine meshes of both baselines |
| rays | 2 | fvDOM with 48 and 96 directions |
| sweep | 64 | the response-surface design, 1,500 iterations each |
| coupons | 20 | coupon side 10 to 20 mm × quartz or SiC carrier × 1 in. or 2 in. heated field, 3,000 iterations each |
| coupled | 1 | the two-way heat-up to 30 min on the medium solid mesh |

Sized at about 130 core-hours of compute (about 260 allocated), from the 861 s × 4 vCPU a coarse 3,000-iteration case
took on the runner. Every job writes `PROVENANCE.json` and the campaign a `MANIFEST.csv`, per CLAUDE.md's ORC rules;
a coarse case keeps 125 MB raw (47 MB packed), the campaign about 4 GB, so one Zenodo record.

## What failed, and how it was fixed

- **Steady two-way coupling diverged.** Solving the solids as steady in each exchange, with explicit coupling, blew
  up in the second exchange: CalculiX's Newton iterations swung 1,800 K under the first, unsettled gas fluxes. The
  transient coupling converges in every window, so the steady state is reached by running the heat-up longer (the
  ORC job goes to 30 min).
- **Helium broke the mass flow.** The inlet mass flow used gri30, which has no helium, so four of the eight runner
  DOE cases would have stopped at setup. The mass flow now uses the same species set as the property fits (gri30
  plus CRECK's helium); the existing cases' flows are unchanged (15.352 mg/s for recipe A).
- **The 2 in. button kept the 1 in. heated field.** The element's radius was tied to the recess's radius, which had
  to stay at the 1 in. size so the carrier rests on the button's face. The element now has its own radius. The 2 in.
  case with a 36.6 mm heated field was then stopped at 793 of 3,000 iterations to free the runner for the sweep; it
  is in the ORC coupons list.
- **The heat-up clip** first showed the whole cell, where the heated zone is a dot, and its tag ran off the frame.
  It is now a close-up of the stage with part outlines, and frames fall on round clock times.
- **A first draft of the section figure** said "only the last millimeter heats up". Sampling the field gave 767 °C
  at 0.3 mm above the coupon, 604 °C at 5 mm and 237 °C at 30 mm, so the title now states those numbers.

## Files

| Path | What |
|---|---|
| `mesh/geometry.py`, `mesh/make_mesh.py` | Run 1's cell geometry with the variants (coupon size, carrier, button and heated-field radius); conformal gmsh mesh |
| `props.py` | Gas mixture properties and mass flow from Cantera |
| `cht/case.py`, `cht/post.py`, `cht/zone_table.py` | Single-model CHT case, its post-processing and the uniform-zone tables |
| `precice/` | Two-way coupling: fluid and solid participants, view factors, run script, post-processing |
| `chem/loop.py`, `chem/mechanisms.py` | Cantera on the computed field, and the source-term feedback |
| `stress/viewport_stress.py`, `stress/oneway_map.py` | Run 1's viewport stress model, adapted; the one-way map |
| `doe/` | Designs (runner and ORC), case specs and the fit |
| `viz/` | Section samples, figures (ping C's style module), the heat-up clip |
| `orc/` | SLURM jobs, Apptainer definition, provenance tools, brief |
| `literature/` | Cold-wall survey, sources and search log |
| `out/` | Results: case summaries, coupon fields, tables, figures, stress, coupled histories |

Rerun a case: `python mesh/make_mesh.py --level coarse --bare`, then `python cht/case.py '<spec json>'`,
`python cht/post.py <case>` and `python cht/zone_table.py`. Two-way: `python precice/run_coupled.py <name> --src
<converged case> --spec '<json>'`, then `python precice/post_coupled.py <name>`. Cases run in the `cnt-cht:2412-ob`
image built from `docker/Dockerfile` (`CHT_RUNNER=apptainer` on ORC).

## Limits

- Coarse mesh for everything on the runner; mesh sensitivity is being checked (above).
- The gas is laminar and steady within each window; the heater layer is held at its set point (the real controller
  regulates the thermocouple, which sits in the button).
- Gray radiation, with run 1's emissivities; the glass is opaque in the model, which run 1 found overstates its
  stress by about 8 %.
- The two-way run stops at 15 min; seals and flanges keep warming for hours (run 1's steady values are the
  conservative ones).
- The stress model is run 1's, with its reconstructed sleeve and weld; glass stress 0.5 mm or more from the seal does
  not depend on the weld's corners.
