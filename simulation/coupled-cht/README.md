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
- **The substrate run's 15 mm coupon (DEC-201)** spans 12.1 K. Its proposed 13 mm catalyst square spans 10.5 K,
  just outside REQ-301's ±5 K (DEC-201 cites 7.1 K from the still-gas thermal model); a 12 mm square spans 9.8 K and
  a 10 mm square 8.6 K. On the medium mesh spreads come out about 3 K wider, so a 10 to 12 mm catalyst square is
  the safer reading.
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

**3. What do the gas mixture and flow do?** An 8-case sweep over C₂H₄, He, Ar and H₂ fractions, water, total
flow and the heater and preheater set points ([Design of experiments](#design-of-experiments)):

- **The set point and the gas's conductivity set the coupon's spread.** Going from 850 to 950 °C widens it by 16.4 K;
  argon in place of hydrogen narrows it by 9.1 K. Preheating the gas to 727 °C narrows it by 1.7 K, less than the
  preheated cases' spreads drifted while they settled (up to 3.5 K), so the cold inflow barely affects how even the
  coupon is.
- **The preheater sets the chemistry:** it adds 219 ppm of acetylene at the catalyst on average. Fed back into the
  model, the reactions' heat (0.02 W for recipe A with the preheater on) changes no temperature
  ([Cantera in the loop](#cantera-in-the-loop)).
- **With the preheater on, the inlet seals run too hot:** for recipe A at 1200 sccm with the gas leaving the tube
  at 750 °C, the coupling that grips the quartz tube settles at 299 °C and the inlet KF40 centering ring at
  240 °C, against 204 °C for their FKM O-rings. These are upper bounds for a preheater whose hot zone ends right at
  the coupling ([Seals with the preheater on](#seals-with-the-preheater-on), RISK-312).
- The 64-case sweep that fits a full response surface is written for BYU's supercomputer (ORC).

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
- **Mesh:** the BYU A case on three meshes ([`out/mesh_study.csv`](out/mesh_study.csv),
  [`cht/mesh_study.py`](cht/mesh_study.py)):

  | Quantity | Extra-coarse, 136,000 cells | Coarse, 313,000 | Medium, 731,000 | Coarse against medium |
  |---|---|---|---|---|
  | Heater power | 128.5 W | 130.2 W | 130.2 W | same |
  | Coupon center | 769.8 °C | 778.6 °C | 779.8 °C | 1.2 K lower |
  | Coupon spread | 58.9 K | 59.7 K | 62.7 K | 3.0 K narrower |
  | ±5 K square | 8 mm | 8 mm | 10 mm | 2 mm smaller |
  | ±10 K square | 12 mm | 12 mm | 13 mm | 1 mm smaller |
  | Viewport glass, hottest | 59.7 °C | 58.3 °C | 56.8 °C | 1.5 K warmer |

  - The coupon's center converges: extrapolated from the three meshes to 780.0 °C, 0.2 K above the medium mesh's
    779.8 °C, with a grid convergence index of 2.0 K (Celik 2008 procedure, observed order capped at 2 in the index).
    The heater's power converges to within 0.02 W.
  - The spread and the uniform zone don't converge monotonically: the spread barely moves from extra-coarse to
    coarse and then grows by 3.0 K. So read the coarse mesh's spreads as about 3 K low and its zone sizes as about
    2 mm small. Comparisons between cases on the same mesh (every table here) are less affected.
  - The medium case has a local defect: 122 of its 460,267 gas cells, beside the two stage posts at 225° and 315°,
    38 to 48 mm below the coupon, run far too fast (up to 1,360 m/s) even with the velocity cap, while 99.9 % of the
    gas stays under 0.81 m/s. Its PEEK connector, next to those posts, reads 71.5 °C against 65.6 °C on the coarse
    mesh and isn't trusted. ORC's brief asks for those cells to be fixed before the fine mesh runs.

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
| 15 mm coupon, quartz carrier (DEC-201) | 130 W | 781 °C | 12.1 K | 10 mm | 14 mm (of 15) | 14 mm (of 15) |
| 10 mm coupon, quartz carrier | 131 W | 778 °C | 7.5 K | 9 mm (of 10) | 9 mm (of 10) | 9 mm (of 10) |

Squares are tested in whole millimeters inside the sampled grid, so 9 mm is the largest a 10 mm coupon can show;
its whole top lies within 5.0 K of its mean (776 °C). The 10 mm case was stopped at 2,000 iterations to
free the runner for the sweep; its coupon range had stayed within 0.5 K since iteration 1,500. The 15 mm case ran
1,500 iterations from the baseline's temperatures; its center moved 0.5 K over the last 200, and its hottest point
(783 °C) sits 8 mm off center, downstream and to one side (x = +5.4, y = +6.1 mm).

For DEC-201's 15 mm coupon ([`out/cht/byua_950_sub15_zone.csv`](out/cht/byua_950_sub15_zone.csv)):

| Centered square on the 15 mm coupon | 10 mm | 12 mm | 13 mm (DEC-201's catalyst square) | 14 mm |
|---|---|---|---|---|
| Hottest minus coldest | 8.6 K | 9.8 K | 10.5 K | 11.8 K |
| Largest departure from its own mean | 4.7 K | 5.5 K | 6.0 K | 7.0 K |

![](out/figures/coupon_sizes.png)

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

### Seals with the preheater on

With the preheater on, the inlet's seals run hot. Steady, BYU recipe A at 1200 sccm, heater at 950 °C
([`out/cht/byua_950_pre.json`](out/cht/byua_950_pre.json) against
[`out/cht/byua_950_coarse_bare.json`](out/cht/byua_950_coarse_bare.json); settling fit in
[`out/seals/byua_950_pre_settling.json`](out/seals/byua_950_pre_settling.json)):

| Part, hottest point | Preheater off | Gas leaving the tube at 750 °C: at 5,100 iterations | Settled (fit) | Limit |
|---|---|---|---|---|
| Lesker QF40XVC100 coupling around the quartz tube (FKM O-ring) | 31 °C | **298 °C** | **299 °C** | 204 °C (FKM, continuous) |
| Inlet KF40 centering ring (FKM O-ring) | 31 °C | **239 °C** | **240 °C** | 204 °C |
| Inlet CF-to-KF40 adapter | 36 °C | 237 °C | 238 °C | |
| Quartz tube, inside the cell | 140 °C | 360 °C | 361 °C | |
| CF cross (chamber body) | 84 °C | 96 °C, still rising 2 K per 1,000 iterations | | copper gaskets |
| Exhaust KF40 centering ring | 33 °C | 35 °C | 36 °C | 204 °C |
| PEEK connector | 66 °C | 67 °C | | 143 °C (glass transition) |
| Viewport glass | 58 °C | 63 °C | 64 °C | |

- **The inlet hardware settles slowly.** The coupon settles within a few hundred iterations, but the coupling read
  253 °C at 1,500 iterations, 262 °C at 1,700, 292 °C at 3,400 and 298 °C at 5,100. The four readings fit an
  exponential approach with a settling constant of 970 iterations to within 0.03 K (`cht/settling.py`). Fitted to
  the first three, it had predicted 297.6 °C at 5,100. The earlier figure, 253 °C, came from stopping at 1,500
  iterations. ORC's sweep now runs 5,000 iterations and checks every part between its last two saves.
- **The sweep's four preheated cases** (gas leaving the tube at 727 °C, not 750 °C) ran on to 3,000 iterations.
  Fitted over their saves at 1,000, 2,000 and 3,000 iterations ([`out/seals/`](out/seals/)), their couplings settle
  at 244, 247, 261 and 274 °C (doe02, 03, 05 and 08), all above FKM's 204 °C, and their inlet KF40 rings at
  191, 197, 201 and 221 °C. Only doe08's ring (950 °C set point, 1200 sccm) is over 204 °C. A three-point fit
  has no spare points, so these are estimates; recipe A's three-point estimate was 0.2 K off.
- **Settled, the coupling's O-ring would run 95 K above FKM's continuous rating, and the centering ring 36 K
  above it.** The coupling grips the quartz tube, which carries the hot gas: the gas and the inlet face's radiation
  give the tube 44 W there, and the tube passes it to the steel.
- **These are upper bounds for a furnace right at the inlet.** The model starts the 750 °C gas at the coupling's
  upstream face, and that face radiates into the tube as a black disc at 750 °C. A preheater whose hot zone ends
  some way upstream delivers cooler gas and less radiation, and the real values depend on that distance, which the
  design doesn't fix yet.
- **Agent-proposed fix, for Sterling to accept (RISK-312):**
  - a water-cooled inlet adapter, or a cooled stand-off between the preheater and the coupling, as the firm fix;
  - FFKM (perfluoroelastomer) O-rings as a partial one: DuPont rates Kalrez 7075 to 327 °C
    ([DuPont](https://www.dupont.com/products/kalrez-7075.html)), only 28 K above the coupling's settled 299 °C;
  - a thermocouple on the coupling in POC-302 with the preheater on.

![](out/figures/inlet_seals.png)

## Cantera in the loop

BYU recipe A at 1200 sccm with the preheater on (gas leaving the tube at 750 °C), heater at 950 °C
([`out/chem/byua_950_pre_loop.csv`](out/chem/byua_950_pre_loop.csv), [`chem/loop.py`](chem/loop.py)):

1. The single model converges with the preheated inlet (1,500 iterations).
2. Cantera takes its gas temperatures: the preheat tube as a plug-flow reactor at 750 °C (0.88 s), then the cell
   in 24 temperature bins, each a stirred volume holding the gas the model puts at that temperature. It gives the
   species reaching the catalyst and the heat the reactions release or take up in each bin.
3. That heat goes back into the gas model as a source (an OpenFOAM coded source, by temperature bin), and the
   model runs 200 more iterations.
4. Cantera runs again on the new field.

| | Pass 1 (iteration 1,500), no reaction heat | Pass 2 (1,700), reaction heat fed back | Control (1,700), no reaction heat |
|---|---|---|---|
| Heater | 130.28 W | 130.19 W | 130.15 W |
| Coupon center | 778.6 °C | 778.5 °C | 778.6 °C |
| Coupon spread | 60.5 K | 61.5 K | 61.6 K |
| Heat released by the reactions | 0.02 W | 0.02 W | |
| Acetylene at the catalyst | 576 ppm | 576 ppm | |
| Methane | 2,875 ppm | 2,876 ppm | |
| Ethane | 33,961 ppm | 33,962 ppm | |

- **The loop converges in one pass.** The reactions release 0.02 W against the heater's 130 W. The control run
  continues pass 1 for the same 200 iterations without the reaction heat
  ([`out/chem/loop/byua_950_pre_ctrl_cht.json`](out/chem/loop/byua_950_pre_ctrl_cht.json)). It lands within 0.1 K
  and 0.04 W of pass 2, so the 1.0 K the spread grew between the passes comes from the 200 extra iterations. The species change by less than 0.02 %. So for this recipe, and for the sweep's (at most 0.01 W), the
  two-way loop gives the same answer as running Cantera once on the finished field.
- **Preheater off** ([`out/chem/byua_950_coarse_bare.json`](out/chem/byua_950_coarse_bare.json)): 29 ppm
  acetylene, 0.5 ppm methane and 8.5 ppm ethane reach the catalyst, and the reactions take up 0.003 W. The cell
  holds 2.24 L of gas for 90 s on average, but only 1.9 mL of it is above 700 °C.
- **Preheater on:** most of the change happens in the tube. At the catalyst: ethane 33,962 ppm, methane 2,876,
  propene 2,789, acetylene 576 and vinylacetylene 48 ppm. The methane falls inside the 1,140 to 16,900 ppm Plata
  measured in growth runs (ping C's figure).

![](out/figures/chem_preheat.png)

## Design of experiments

Eight cases on the runner, a two-level fractional design ([`doe/design.py`](doe/design.py),
[`doe/runner_design.csv`](doe/runner_design.csv)) over seven settings: the heater set point (850 or 950 °C), total
flow (600 or 1200 sccm), the C₂H₄ fraction (20 or 58 %), the He fraction (0 or 30 %), the Ar share of the rest (0
or 50 %; H₂ makes up the remainder), water (0 or 500 ppm) and the preheater (off, or gas leaving the tube at
727 °C). Each case starts from the converged baseline and runs 1,000 iterations; over the last 200 the coupon's
probes moved at most 1.2 K, and the gas peaks at 0.7 to 0.85 m/s. The inlet hardware of the four preheated cases
settles slowly ([Seals with the preheater on](#seals-with-the-preheater-on)), so they ran on to 3,000 iterations and
the table gives them there; their chemistry is from iteration 1,000. Between 1,000 and 3,000 iterations their
coupon centers moved 1.1 to 2.2 K and their spreads up to 3.5 K (doe03), so smaller effects than that on the coupon are
within the solver's drift; ORC's sweep runs every case to 5,000 iterations. Results: [`out/doe/cases.csv`](out/doe/cases.csv);
main effects: [`out/doe/effects.json`](out/doe/effects.json) ([`doe/fit.py`](doe/fit.py)). All 20 mm coupon,
quartz carrier.

| Case | Set point | Flow, sccm | C₂H₄ | He | Ar share | Water | Preheat | Spread | ±5 K square | Center | Heater | Acetylene | Inlet coupling | Glass max − min |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| doe01 | 850 °C | 600 | 20 % | 30 % | 50 % | 500 ppm | off | 44.4 K | 12 mm | 707.6 °C | 99.3 W | 2 ppm | 31 °C | 13.0 K |
| doe02 | 850 °C | 600 | 58 % | 30 % | 0 % | 0 | 727 °C | 46.4 K | 9 mm | 703.2 °C | 105.7 W | 388 ppm | 234 °C | 13.1 K |
| doe03 | 850 °C | 1200 | 20 % | 0 % | 50 % | 0 | 727 °C | 39.9 K | 13 mm | 707.7 °C | 96.8 W | 101 ppm | 238 °C | 14.4 K |
| doe04 | 850 °C | 1200 | 58 % | 0 % | 0 % | 500 ppm | off | 48.7 K | 9 mm | 704.3 °C | 107.6 W | 3 ppm | 31 °C | 13.5 K |
| doe05 | 950 °C | 600 | 20 % | 0 % | 0 % | 500 ppm | 727 °C | 67.5 K | 8 mm | 783.9 °C | 136.2 W | 216 ppm | 250 °C | 14.8 K |
| doe06 | 950 °C | 600 | 58 % | 0 % | 50 % | 0 | off | 54.6 K | 12 mm | 777.1 °C | 120.1 W | 46 ppm | 31 °C | 18.9 K |
| doe07 | 950 °C | 1200 | 20 % | 30 % | 0 % | 0 | off | 67.8 K | 7 mm | 781.7 °C | 134.5 W | 14 ppm | 31 °C | 14.6 K |
| doe08 | 950 °C | 1200 | 58 % | 30 % | 50 % | 500 ppm | 727 °C | 55.0 K | 10 mm | 779.4 °C | 124.1 W | 237 ppm | 265 °C | 17.5 K |

Main effects: the change in a response when one setting goes from its low to its high level, averaged over the
others.

| Response | Average | Largest effects |
|---|---|---|
| Coupon spread (hottest minus coldest) | 53 K | set point +16.4 K; Ar share −9.1 K; C₂H₄ −3.7 K; water +1.7 K; preheater −1.7 K |
| ±5 K square | 10 mm | Ar share +3.5 mm; set point −1.5 mm; He −1.0 mm |
| Coupon center | 743 °C | set point +75 K; every other setting within 4.2 K |
| Heater power | 116 W | set point +26 W; Ar share −11 W |
| Gas residence in the cell (volume over flow) | 137 s | flow −93 s (183 s at 600 sccm, 91 s at 1200) |
| Time spent in gas above 700 °C | 0.024 s | set point +0.027 s; flow −0.014 s |
| Acetylene at the catalyst | 126 ppm | preheater +219 ppm; C₂H₄ +85 ppm; flow −74 ppm; He +69 ppm; Ar share −59 ppm |
| Heat released by the gas reactions | 0.002 W | at most 0.01 W in any case |
| Viewport glass, hottest minus coldest | 15.0 K | set point +3.0 K; Ar share +2.0 K; C₂H₄ +1.6 K |
| PEEK connector | 66 °C | set point +5 K; at most 69 °C, against 143 °C |
| Inlet coupling (FKM O-ring) | 139 °C | preheater +216 K at 3,000 iterations; settled, 244 to 274 °C in the four preheated cases, against 204 °C |

What the sweep says:

- **The set point and the gas's conductivity set the spread, not the gas's temperature.** Going from 850 to
  950 °C widens the 20 mm coupon's spread by 16.4 K. Hydrogen and helium conduct heat well: the two 950 °C recipes
  with 20 % C₂H₄ and no argon spread 68 K each, the two with 58 % C₂H₄ and argon 55 K each. Preheating the gas to
  727 °C narrows the spread by 1.7 K and raises the center by 0.9 K, within the solver's drift.
- **The preheater changes the chemistry and heats the inlet seal.** It adds 219 ppm of acetylene at the catalyst
  on average. With gas leaving the tube at 727 °C, the inlet coupling settles at 244 to 274 °C in the four
  preheated cases, against 204 °C for its FKM O-ring ([Seals with the preheater on](#seals-with-the-preheater-on)).
- **The reactions don't heat the cell.** At most 0.01 W against 97 to 138 W from the heater, so the chemistry
  responds to the temperatures and not the other way round (as the loop below confirms).
- **Glass stress across recipes:** the glass's hot-to-cold difference in the single model runs 13.0 to 18.9 K.
  Scaled by the coupled model's result for run 1's recipe (7.9 MPa where the single model gives 19.6 K), that is
  roughly 5.2 to 5.5 MPa for the 850 °C recipes, inside the 4 to 6 MPa long-term allowable, and 5.8 to 7.6 MPa
  for the 950 °C ones. The scaling assumes run 1's ratio holds for every recipe; ORC's coupled job checks one.
- **Limits of eight runs:** the design estimates main effects only. Each is mixed with two-factor interactions
  (D = AB, E = AC, F = BC, G = ABC, with A to G the settings in the table's order), and eight runs for eight
  coefficients leave no error estimate. The 64-case design for the full quadratic surface is
  [`doe/orc_design.csv`](doe/orc_design.csv), written for ORC.

![](out/figures/doe_effects.png)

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
| sweep | 64 | the response-surface design, 5,000 iterations each (the inlet seals settle slowly with the preheater on) |
| coupons | 20 | coupon side 10 to 20 mm × quartz or SiC carrier × 1 in. or 2 in. heated field, 3,000 iterations each |
| coupled | 1 | the two-way heat-up to 30 min on the medium solid mesh |

Sized at about 200 core-hours of compute (about 400 allocated), from the 861 s × 4 vCPU a coarse 3,000-iteration case
took on the runner. Every job writes `PROVENANCE.json` and the campaign a `MANIFEST.csv`, per CLAUDE.md's ORC rules;
a coarse case keeps 125 MB raw (47 MB packed), the campaign about 4 GB, so one Zenodo record.

## What failed, and how it was fixed

- **The outlet let preheated gas back in.** The outlet carries a buoyant exchange flow: 34 of its 57 faces draw
  gas back in, twice the inlet's mass flow. That gas took the inlet's temperature. With the preheater off (42 °C)
  this changed nothing, but with it on, 750 °C gas came in at the exhaust and heated the exhaust tee to 463 °C.
  Gas drawn back from the unheated exhaust line now enters at 315 K, and the five preheated cases were rerun from
  the start. Every preheater number in this folder is from the rerun.
- **The medium mesh ran away twice.** The first try (mapped temperature, velocity and pressure) clamped the gas at
  its 285 K floor by iteration 60; the second (mapped temperature only, lower under-relaxation) diverged near
  iteration 260. Rerunning from iteration 250 and writing every iteration found it: a few gas cells beside a stage
  post below the heater, at about (−19, −19, −42) mm, reached 68 to 1,334 m/s, where the converged gas peaks at
  0.8 m/s. The medium mesh's worst cells there are more skewed than the coarse mesh's (1.58 against 1.24). The
  third try caps the gas speed at 2 m/s (OpenFOAM's `velocityDampingConstraint`); `cht/post.py` reports the peak
  speed and the cells at the cap, so a converged case shows the cap idle. ORC's mesh list carries the same cap.
- **The chemistry loop failed four times before it ran.**
  - The tube step handed Cantera a dictionary where it needed an array of mass fractions.
  - OpenFOAM v2412 calls the coded source `scalarCodedSource` (not `coded`) and requires `codeCorrect` and
    `codeConstrain` blocks.
  - The continuation never wrote its last iteration (its write interval was longer than the continuation), so the
    second chemistry pass read the first pass's field and reported no change.
  - The old decomposition's partial time folders made the restart start from the wrong time.

  All four are fixed, and a rerun now clears an old case's results before it starts.
- **The inlet seals were read before they had settled.** The first preheated numbers (coupling 253 °C, KF40 ring
  189 °C) came from stopping at 1,500 iterations, where the coupon's probes had settled. A control run for the
  chemistry loop showed the coupling still rising 9 K per 200 iterations. Run on to 5,100 iterations, it reached
  298 °C, and a fit over four saves gives 299 °C settled. `cht/post.py` now compares every part between the last
  two saves, and ORC's sweep runs 5,000 iterations. The runner sweep's four preheated cases, first read at 1,000
  iterations, ran on to 3,000 for the same reason.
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
| `cht/mesh_study.py` | Two- or three-mesh study: differences, observed order and convergence index (Celik 2008) |
| `cht/settling.py` | Settled temperatures of slow parts from a case saved at several iterations (`out/seals/`) |
| `precice/` | Two-way coupling: fluid and solid participants, view factors, run script, post-processing |
| `chem/loop.py`, `chem/mechanisms.py`, `chem/loop_summary.py` | Cantera on the computed field, the source-term feedback, and the loop's iteration table |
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

- Coarse mesh for the sweep and the variants on the runner: spreads read about 3 K low and zone sizes about 2 mm
  small against the medium mesh (above); ORC's mesh list adds a fine mesh.
- The gas is laminar and steady within each window; the heater layer is held at its set point (the real controller
  regulates the thermocouple, which sits in the button).
- Gray radiation, with run 1's emissivities; the glass is opaque in the model, which run 1 found overstates its
  stress by about 8 %.
- The two-way run stops at 15 min; seals and flanges keep warming for hours (run 1's steady values are the
  conservative ones).
- With the preheater on, the inlet is the furnace's exit: 750 °C gas and a 750 °C black face radiating into the tube,
  right at the coupling. The inlet seal temperatures are upper bounds until the preheater's position is fixed.
- The CF cross was still warming at the last save with the preheater on (96 °C, 2 K per 1,000 iterations); its
  copper gaskets take far more, but its settled value isn't known.
- The stress model is run 1's, with its reconstructed sleeve and weld; glass stress 0.5 mm or more from the seal does
  not depend on the weld's corners.
