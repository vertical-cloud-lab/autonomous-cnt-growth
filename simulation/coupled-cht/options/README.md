# Reactor options B and C in the coupled heat-flow model

Issue 84, child 1. Rob Davis worries that cold-wall reactors are hard to run well. The cold- versus hot-wall study
([`research/edison/2026-12-15-cold-vs-hot-wall/README.md`](../../../research/edison/2026-12-15-cold-vs-hot-wall/README.md))
recommends a hot-wall tube with in-situ imaging (option C) as the baseline and today's cell heated from both sides
(option B) as the challenger. This folder runs ping J's coupled model (this folder's parent) on both layouts with
the shared numbers in [`design/growth/options/params.yaml`](../../../design/growth/options/params.yaml), and sets the
results beside today's cell (option A).

**Question:** for BYU recipe A at 1200 sccm, how hot and how even is the 15 mm coupon in B and C, how much hot gas
does each give the catalyst before it arrives, and do their windows, flanges and seals stay inside their ratings?

All numbers are simulated. Cases ran on the coarse mesh on the GitHub runner (C also on the medium mesh).

**Option C across the settings:** [`sweep-c/`](sweep-c/README.md) (issue 84, a sub-branch of this PR) runs the same model for C over flow, mixture, water, preheat and growth-furnace set point (886 1D cases and 12 3D cases) and carries each case to a predicted growth rate, catalyst lifetime and forest height, with the operating window and the ORC brief for the full grid.

## Results

Every case: BYU recipe A (500 sccm H₂ + 700 sccm C₂H₄, 1200 sccm, 1 atm), 15 mm coupon on the quartz carrier, coarse
mesh. A and B: bottom heater 950 °C. C: growth furnace 750 °C. "Below set point" is the bottom heater's 950 °C for A
and B and the furnace's 750 °C for C. C's 3D case ran at preheat 750 only; the 1D model puts the gas at the coupon
within 0.6 K of that for all four preheats (741.3 to 741.9 °C), so its coupon and window rows hold for all four. The
table is [`out/options_summary.csv`](out/options_summary.csv) (more columns there). A ±5 K square of 14 mm is
the largest the zone tool tests: the whole coupon.

| Case | Preheat | Coupon center, °C | Below set point, K | Spread 15 mm, K | Spread 13 mm, K | ±5 K square, mm | Heater W (bottom / top) | Gas above 700 °C, mL | Time above 700 °C before the coupon, s | Window °C / peak tension MPa | C₂H₂ at the catalyst, ppm |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | off / 750 | 780.5 | 169.5 | 12.1 | 10.5 | 10 | 129.8 | 1.9 | 0.02 / 0.91 | 57.7 hottest / 7.9 | 29 / 576 |
| B1, top 850 °C | off | 846.8 | 103.2 | 27.6 | 24.2 | 5 | 116.6 / 69.3 | 6.4 | 0.084 | 86.9 hottest / 14.1 | 200 |
| B2, top 950 °C | off | 865.0 | 85.0 | 33.6 | 29.5 | 5 | 113.8 / 91.2 | 8.2 | 0.105 | 91.0 hottest / 14.8 | 852 |
| B3, top 950 °C | 750 | 865.0 | 85.0 | 34.4 | 30.1 | 5 | 113.4 / 91.0 | 9.1 | 1.00 | 94.0 hottest / 15.4 | 1,389 |
| C (off) | off | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 1.35 | n/a | 456 |
| C (750) | 750 | 737.7 | 12.3 | 1.9 | 1.7 | 14 | n/a | 288.9 | 5.37 | 615 to 747 / 2.9 | 952 |
| C (850) | 850 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 6.22 | n/a | 3,276 |
| C (950) | 950 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 6.43 | n/a | 4,066 |
| C (750), medium mesh | 750 | 737.6 | 12.4 | 2.0 | 1.7 | 14 | n/a | 288.1 | n/a | 616 to 747 / 2.9 | n/a |

Window column: for A and B the viewport glass's hottest point in the single model and its peak tension (two-way for
A, scaled from it for B). The single model reads the glass's hot-to-cold difference low: 16.9 K for the run 1 recipe
against the two-way model's 41 K, which gives the 7.9 MPa. For C, the window flat's outside face, coldest to hottest,
and its CalculiX peak tension. A's time above 700 °C and acetylene are preheater off / on; B3's time includes the
0.88 s preheat tube. C's gas volume above 700 °C is that of the 3D growth zone (x = -250 to +250 mm); A's and B's
are the whole cell's.

In words:

1. **C is the even one.** The hot-wall tube holds the coupon at 737.7 °C, 12.3 K under the furnace's set point, with
   1.9 K across the 15 mm coupon and 1.7 K across the 13 mm catalyst square. What spread there is runs across the
   flow, toward the two cold slots (the coupon's ±y edges are 1.8 K cooler than its center; upstream and downstream
   edges are within 0.1 K of it). A's coupon runs 169.5 K under its heater with 12.1 K across it.
2. **B runs hotter but less even than A.** With both buttons at 950 °C the coupon reaches 865.0 °C, but the spread
   nearly triples to 33.6 K and the ±5 K square shrinks from 10 to 5 mm. The top button's 25.4 mm face, 8 mm above the
   coupon, fills 72 % of the view from the coupon's center but 46 % from a corner, so the coupon domes: center 865 °C,
   corners 832 to 844 °C. Turning the top button down to 850 °C (B1) brings the center to 846.8 °C and the spread to
   27.6 K, still more than twice A's. Preheating the gas (B3) changes the coupon by under 1 K.
3. **Hot gas before the catalyst.** A has 1.9 mL of gas above 700 °C (0.02 s of it on the way to the catalyst with the
   preheater off; 0.91 s with it on, 0.88 s of that in the preheat tube). B2 has 8.2 mL, 3.6 of the 4.0 mL between the
   two buttons, but the cell is still a stirred tank, so a parcel spends 0.105 s above 700 °C. C's gas spends 1.35 s
   above 700 °C in the growth furnace before it reaches the coupon (1.5 to 1.6 s in the 3D case), whatever the
   preheat; the preheater at 750 °C adds 4.0 s, 5.4 s in all. Its residence in the preheater's 200 mm heated zone is
   4.2 s, against 0.88 s in A's preheat tube (REQ-302 asks for at least 1 s). Between the furnaces the gas cools to
   213 °C (preheat 750; 249 °C at 950) at x = -200: the heated zones are 280 mm apart and the model's furnace walls
   fall to room temperature at the bodies' ends (agent-proposed profile), so the preheater's products cross a cool gap
   before the growth furnace.
4. **Acetylene at the catalyst.** A gives 29 ppm (preheater off) and 576 ppm (on). B's hot gap raises that to 852 ppm
   with the preheater off and 1,389 ppm with it on (200 ppm with the top button at 850 °C). C gives 456 ppm with the
   preheater off, 952 ppm at 750 °C, and then over-cracks the feed: at 850 and 950 °C the 2 in. tube's 3.5 to 3.8 s in
   the preheater leave the gas with 23 % and 5 % ethylene (58 % enters), 26 % and 37 % methane, and 3.6 % and 11 %
   benzene (tar and soot). For C, the preheater's useful range is off to 750 °C.
5. **Windows.** A's viewport glass reaches 7.9 MPa (the parent model's two-way result) against a 4 to 6 MPa allowable.
   B doubles the glass's hot-to-cold difference (31.6 K against A's 16.2 K in the single model), which scales to 14.1
   to 15.4 MPa (B1 to B3). The second button and its 370 to 440 °C shield and plate hang in the middle of the cross,
   in the +y viewport's view, so the glass's center heats while its rim stays near the flange's temperature. B needs a
   shield in the viewport arm (the parent model's fused-silica disc variant) or another window before anything else.
   C's window, the square section's flat behind the slot, has a 615 °C cold spot in a 744 °C wall and peaks at 2.85
   MPa (CalculiX), well under fused quartz's 7 MPa design tension: its low expansion (0.55e-6/K) forgives a 129 K
   difference.
6. **Flanges and seals.** B's top flange reaches 99 to 105 °C (104 °C settled in B2; CF copper gasket and the
   feedthrough insert's 250 °C rating, fine). The PEEK connector on the flange's vacuum face reads 160 to 181 °C (the
   plume from the second button into the top port never settles, so it wanders by ±7 K): above PEEK's 143 °C glass
   transition, under the connector's 250 °C rating, so it needs a ceramic connector or a standoff. B's other seals
   stay cool (exhaust KF ring 44 to 46 °C against A's 33 °C, gate-valve ring 29 to 30 °C). B3's inlet seals are A's:
   299 °C at the coupling and 240 °C at the KF40 ring when settled, over FKM's 204 °C, as the parent model found. C's
   quartz meets its KF50 couplings 100 mm upstream of the preheater and 220 mm past the growth furnace, where the 1D
   model puts the tube at 22 to 44 °C (inlet, by preheat) and 32 °C (outlet, x = +440): the O-rings are cold.

## What is modeled

**Option A** is the parent folder's model of today's cell, unchanged: its 15 mm coupon case
([`../out/cht/byua_950_sub15.json`](../out/cht/byua_950_sub15.json)) and its chemistry
([`../out/chem/`](../out/chem/)).

**Option B** (`geometry.build(top_heater={"gap": 8.0})`, an additive flag: without it the geometry and mesh are
unchanged, checked below): a second HeatWave 102746-01 button hung face down from a 2.75 in. CF power and
thermocouple feedthrough on the top reducer (G18), which replaces the top nipple and blank (params.yaml). Its face is
8.0 mm above the 15 mm coupon's top. Same construction as the bottom stage, mirrored: alumina button with the
recessed face (open to the gas here), the heater layer held at its own set point (region `element_top`), stem, Mo
shield, clamp, plate, three posts to the flange and a PEEK connector on the flange's vacuum face. To pass through the
reducer's 39.88 mm bore, the shield and plate are cut to 19.0 and 19.5 mm radius and the posts stand on a 15 mm
circle (agent-proposed). Everything else is the parent model as it runs option A: 15 mm coupon on the quartz carrier,
BYU recipe A at 1200 sccm, bottom heater 950 °C, water coil, the gas entering at 42 °C (preheater off) or 750 °C
(preheater on, with the exhaust back-flow entering at 315 K), steady, laminar, buoyant, fvDOM with 24 directions.
Mesh `coarse_bare_sub15_topB`: 350,055 cells. B2 (both buttons at 950 °C, preheater off) ran 3,000 iterations from a
uniform start; B1 (top 850 °C) and B3 (top 950 °C, preheater 750 °C) started from B2's field and ran 1,500 and
2,000 iterations; B2 was then continued for 2,000 iterations with every save kept (`optB2c`) for the settling fit.

**Option C** ([`c_mesh.py`](c_mesh.py), [`c_case.py`](c_case.py)): the growth zone of the hot-wall tube, x = -250 to
+250 mm, the whole cross-section. (A half model with the vertical symmetry plane through the axis was tried
first; OpenFOAM's fvDOM radiation crashed on it in the first iteration, because with no absorbing gas a ray entering
through a symmetry plane leaves its cell's equation without a diagonal.)
- Fused-quartz tube 50 × 44 mm with a fused-in square section 50 × 50 × 70 mm (3 mm wall) centered at x = 0; each
  end of the square section is a 3 mm wall with the round bore through it (the square bore's corners lie outside the
  round tube, so something has to close them; agent-proposed).
- Fused-quartz sled 110 × 30 × 3 mm on two 3 mm runners at y = ±6 mm, carrying the 44 × 32 × 1.6 mm carrier (top at
  z = -6.0) with the 15 × 15 × 0.5 mm Si coupon in its 0.3 mm pocket (top at z = -5.8). The runners stop 1.0 mm above
  the floor: a line contact of quartz on quartz conducts little and cannot be meshed.
- Outside: the tube exchanges radiation (effective emissivity 0.675: tube 0.75, channel 0.85, 50 mm in a 60 mm bore)
  and air-gap conduction (k_air / (r ln(30/25)): 15.4 W/m² K at 750 °C, 5.7 at the cold end) with the heater
  channel, whose wall follows this profile: 750 °C over the 200 mm heated length (|x| ≤ 100), then a cos² fall to
  room temperature at the insulated body's end (|x| = 220), in 10 mm bands, one patch each. The cos² has zero slope at the heated zone's end, where the coil stops, and at the
  cold end plug; no measured profile of this furnace family was found, so it is agent-proposed. Beyond |x| = 220 the
  tube is in the room (6 W/m² K and radiation).
- The two viewing slots (24 × 16 mm, centered at x = 0, z = -4 mm): the square section's flat sees the room at 300 K
  (emissivity 0.75, 3 W/m² K of still air) through the 1 mm fused-silica cover. This is the upper bound on the slot's
  loss: the slot's own insulation walls, which fill most of the flat's view, are taken as the room.
- Gas: the BYU recipe A mass flow (15.35 mg/s) enters at x = -250 at the 1D model's temperature there (288 °C with the
  preheater at 750 °C); the outlet at +250 lets back-flow in at the 1D model's 219 °C.
- Mesh `c_coarse`: 213,810 cells (tube 53,660, sled 18,975, carrier 8,664, coupon 2,790, gas 129,721).

**Option C, 1D gas history** ([`c_gas1d.py`](c_gas1d.py)): the whole tube from the inlet coupling (x = -800) to the
outlet coupling (x = +440), 5 mm rings. Each ring's wall exchanges radiation with every other ring of the bore (exact
cylinder ring-to-ring view factors; the couplings are black discs at room temperature), with the furnace channel or
the room outside, with the gas (Nu 3.66 plus the Hausen entry term) and with its neighbors by conduction along the
quartz. Both furnaces use the profile above (the preheater's heated zone is x = -580 to -380, body -700 to -260).
The gas carries 15.35 mg/s (0.045 W/K), so it follows the wall within a few centimeters.

**Option C, chemistry** ([`c_chem1d.py`](c_chem1d.py)): CRECK C1-C3 (the mechanism `chem/loop.py` uses) as a
Lagrangian plug flow along each 1D history: each 5 mm ring is an isothermal constant-pressure batch reactor for the
ring's residence time. [`c_chem3d.py`](c_chem3d.py) repeats it at preheat 750 with the growth zone's history taken
from the 3D case (5 mm slices, mass-weighted temperature, mass over mass flow for the time).

**Window stress, option C** ([`c_window_stress.py`](c_window_stress.py)): CalculiX on the square section plus 40 mm of
round tube each side (C3D10, 1 mm at the slot), with the CHT case's tube temperatures mapped onto it one way; fused
quartz E 72.7 GPa, Poisson 0.17, CTE 0.55e-6/K.

**Viewport stress, option B** ([`b_post.py`](b_post.py)): the single OpenFOAM model's glass temperatures, scaled to
option A's two-way 7.9 MPa by the ratio of the glass's hot-to-cold differences. The parent README found the glass's
peak tension proportional to that difference in every case, and found that the single model's 24-direction
radiation gives the glass less than half of the two-way model's difference, so a direct one-way stress run would
read low.

## Validation and convergence

- **Option B's flag leaves the default model alone.** The original and edited `geometry.py` give the same 30 parts,
  33 volumes and bounding boxes, and the original and edited `make_mesh.py` the same mesh for the 15 mm coupon
  (hash e9f678162983, 311,294 tets); `case.py`'s and `post.py`'s additions act only on a mesh with an `element_top`
  region or a spec with `purgeWrite`.
- **Iterations and the change over the last 200** (coupon center probe): B2 3,000 iterations from a uniform start,
  -0.01 K; B3 2,000 from B2's field, -0.15 K; B1 1,500 from B2's field, -0.16 K; C 3,000 from a uniform 1,000 K,
  -0.01 K (tube probes under 0.02 K).
- **Slow parts in B.** Between B2's iterations 2,500 and 3,000 the top stage was still warming (posts +13.9 K, plate
  +6.6 K, top flange +4.5 K, PEEK connector +2.7 K), and the two heaters' 205 W exceeded the 189 W leaving the
  outside by 8 %. B3, started from B2's field, held its top stage within 0.3 K (flange, connector) and 2.4 K (posts)
  over its last 500 iterations, but at different values (connector 167.0 °C against B2's 172.5 °C, posts 359 against
  364 °C), so B2 was continued for 2,000 iterations with every save and fitted (`b_settling.py`,
  [`out/b/optB2_top950_pre0_settling.json`](out/b/optB2_top950_pre0_settling.json)). Over iterations 3,000 to 5,000
  the top flange settles at 104 °C (98.6 at 3,000; fit rms 0.9 K), the plate at 405 °C, the shield at 441 °C, the
  cross at 97 to 99 °C and the exhaust KF ring at 46 °C, and the viewport glass's hottest point moves within 2 K (91
  to 93 °C), while the coupon center stays within 0.4 K of 865 °C. The PEEK connector does not settle: it reads 178,
  181, 167 and 168 °C at iterations 3,500 to 5,000. The hot gas rising from the second button into the top port
  wanders (a gas probe 60 mm above the coupon swings between 205 and 255 °C), and the steady solver follows it; B3
  lands on the same 167 °C. A transient run would give the connector's time mean; every reading is above PEEK's
  143 °C.
- **B3's inlet** warmed 18 to 20 K over its last 500 iterations (coupling 274 °C, KF40 ring 213 °C at 2,000). B leaves
  everything upstream of the cell as in A, so A's settled preheater-on values (299 and 240 °C, the parent model's
  5,000-iteration settling fit) are the ones to use.
- **C, 1D against 3D.** At the coupon the 1D model's gas (741.7 °C) is 4.0 K above the 3D coupon (737.7 °C) and 8.1 K
  above the 3D gas near the axis (733.6 °C); the 1D model has no slots, whose cold flats pull the coupon down. At the
  outlet (x = +247.5) they agree within 6 K (1D 225.5 °C, 3D 219 to 223 °C). In the vestibule upstream of the heated
  zone the 3D gas heats faster (434 against 329 °C at x = -150): buoyant mixing in the horizontal tube, which the 1D
  model's laminar Nusselt number leaves out. The growth zone's time above 700 °C before the coupon is 1.5 s (slice
  means) to 1.6 s (cell by cell) in 3D against 1.35 s in 1D, and the chemistry on the 3D history gives 889 ppm C₂H₂
  against the 1D history's 952 ([`out/c_chem3d_c_pre750.json`](out/c_chem3d_c_pre750.json)).
- **C's outside heat flows** close: 138.5 W enters the tube from the heated zone and the hot end of the taper,
  134.8 W leaves through the cooler bands (84.9 W), the room beyond the furnace (28.0 W) and the two slots (21.8 W).
  The 3.8 W difference leaves with the gas and as radiation out of the cut ends. A hand check of the slots'
  loss (two 24 × 16 mm flats at their mean 643 °C, emissivity 0.75 to 300 K, plus 3 W/m² K) gives 24 W.
- **C's mesh.** On `c_medium` (487,465 cells, 3,000 iterations from a uniform start, coupon probe +0.02 K over the
  last 200), against the coarse mesh: coupon center 737.6 °C (-0.1 K), spread 2.0 K (+0.1 K; 1.68 K over 13 mm),
  window cold spot 616.2 °C (+1.0 K), peak tension 2.86 MPa (+0.01 MPa), gas above 700 °C 288.1 mL (-0.8 mL)
  ([`out/c_med750.json`](out/c_med750.json), [`out/c_med750_window_stress.json`](out/c_med750_window_stress.json)).
- **Chemistry method.** The plug-flow march of `c_chem1d.py` reproduces `chem/loop.py`'s preheat tube for option A
  (isothermal 750 °C, 0.881 s): 561.3 against 561.4 ppm C₂H₂, 2,848 against 2,850 ppm CH₄.
- **Window stress, C.** CalculiX's 2.85 MPa at the slot center falls between the analytic cold spot in a large plate
  (αEΔT/2 = 2.6 MPa for the 129 K in-plane difference) and the fully restrained bound (αEΔT/(1 - ν) = 6.2 MPa).

## What params.yaml got wrong

- **`option_c.square_section`: "50 x 50 mm outside, 3.0 mm wall, so its bore matches the round tube."** It doesn't:
  the 44 × 44 mm square bore's corners lie 31.1 mm from the axis, outside the round tube's 22 mm bore, so each end
  of the square section needs a closing wall (modeled as a 3 mm quartz wall with the 44 mm round hole through it).
  The CAD now draws the same walls (`design/growth/options/cad/model_c.py`), and params.yaml's comment says so.
- **`option_c.growth_furnace.bore: 60.0`** cannot take that square section: its diagonal is 70.7 mm. A round
  channel would need about 72 mm, or the square section corner radii of about 13 mm or more. The CAD, though,
  uses MTI's heating cavity from the library model (`cad/library/mti/OTF-1200X-S/`: 85 mm wide, 35 mm deep in
  each half, from MTI's module photo), which takes the square section with 17.5 mm to spare at the sides and
  10 mm top and bottom, and its interference checks pass. params.yaml now calls the 60 mm this model's radiation
  channel. The model keeps the 60 mm channel's radiation and air-gap coefficients for the flats; in the real
  cavity the flats face the wall across a wider gap, so their air-gap conduction is lower than modeled. MTI's
  quote for the slotted furnace should confirm the 2 in. module's cavity.
- **`option_c.sled`** gives no plate thickness or runner height. The model uses a 3 mm plate and runners that stop
  1 mm above the round floor (agent-proposed). The comment "step into the square section's flat floor <= 1 mm"
  holds: at y = ±6 mm the round floor is at z = -21.17 mm and the flat floor at -22.0, a 0.83 mm step.
- **`option_b.top_heater`**: "same construction as the bottom stage" can't be literal through the top reducer
  (G18): its bore is 39.88 mm, and the bottom stage's 40 mm Mo shield, 54 mm plate and posts on a 23 mm radius
  don't pass. The model cuts the shield and plate to 19.0 and 19.5 mm radius and puts the posts on a 15 mm radius.
- REQ-302 (preheat residence of at least 1 s), which option A misses at 0.88 s, is met by option C's 2 in. tube
  (3.5 to 4.2 s); params.yaml's preheat sweep to 950 °C then over-cracks the feed (chemistry above).

## Limits

- **Coarse meshes.** On the parent model's mesh study, the coarse mesh reads coupon spreads about 3 K narrow and
  uniform zones about 2 mm small against the medium mesh; B shares that mesh family and has no mesh check of its own
  yet (ORC list below). C's coarse and medium meshes agree within 0.1 K at the coupon (above).
- **Option C's furnace is a boundary condition, not a model.** The channel profile (flat at the set point over the
  heated length, cos² to room temperature over the 120 mm vestibule) is agent-proposed; a thermocouple traverse of
  the real furnace would replace it. The slot is the upper bound on its loss (the room seen directly), so the
  window's cold spot, its stress and the coupon's spread are upper bounds too.
- **Gray, opaque quartz.** Fused quartz transmits below about 3.5 µm, where much of a 750 °C furnace's radiation lies.
  The real coupon sees part of the furnace wall straight through the tube, which pulls it toward the set point, and
  the real window absorbs and loses less than the model's opaque one. Both models (A, B and C) use the same gray
  surfaces, so the comparison between layouts is fairer than the absolute numbers.
- **Option C's heater channel is a round 60 mm stand-in.** The square section's 70.7 mm diagonal does not fit it;
  the CAD's 85 x 70 mm cavity does. The model keeps the 60 mm channel's radiation coefficients and leaves the
  cavity's shape out; see the params.yaml notes above.
- **Option B's viewport stress is scaled, not computed.** The single model's glass temperatures, scaled by A's
  two-way result; a two-way (preCICE) run of B is the check, and is the parent folder's ORC job pattern.
- **Option B3's inlet seals** ran 2,000 iterations from B2's field, short of the parent model's 5,000-iteration
  settling for the preheated inlet; its inlet-seal readings are lower bounds, and option A's settled 299 °C and
  240 °C still describe that inlet (B changes nothing upstream of the cell).
- **Chemistry is gas phase only** (no surface reactions, no soot), on the computed temperatures, as in the parent
  model, and one way (no reaction heat fed back). Option C's plug flow takes the mean gas temperature of each 5 mm
  slice (1D model, checked against the 3D case at preheat 750); the gas near the walls runs hotter and slower than
  the mean, so the real spread of compositions is wider than one plug flow shows.
- **Option C's 3D domain** is the growth zone, x = -250 to +250 mm. The tube at the outlet coupling (x = +440) and the
  inlet coupling (x = -800) comes from the 1D model, which agrees with the 3D case within 6 K at x = +247.5.
- **Steady laminar flow.** The hot-wall tube carries 4.9 cm/s at 750 °C; buoyant rolls in the horizontal tube are
  resolved by the 3D case but would need a transient run to check for unsteadiness. B's top port is unsteady in this
  sense: the plume from the second button wanders, and with it the PEEK connector's reading (validation above).

## Not run here

- C in 3D at preheat off, 850 and 950 °C: the 1D model puts the gas reaching the coupon within 0.6 K of the 750 °C
  case for all four, so only their chemistry differs, and that comes from the 1D histories.
- A two-way (preCICE) run of B for its viewport, and transient runs of B's top-port plume and C's buoyant rolls.
- Mesh checks for B (medium, about 0.8 million cells, and fine) and C (fine): ready for ORC, below.

## Ready for ORC: the mesh checks the runner cannot afford

[`orc/`](orc/) holds the mesh study for both new layouts as Slurm array jobs in the parent campaign's pattern
([`../orc/README.md`](../orc/README.md): its `setup.sh` builds the venv, the Apptainer image and run 11's provenance
tools; each case writes `PROVENANCE.json`; `pack.sh` makes the bundles and `MANIFEST.csv`). Nothing here has run on ORC.

| List | Cases | Question | Script | Limit per task |
|---|---|---|---|---|
| `b_mesh` | B2 on the medium and fine meshes of the cell with the top heater (from a uniform start; 4,000 and 6,000 iterations) | do B's coupon spread and ±5 K square move by more than 2 K and 1 mm from coarse to fine? | `../orc/case.sbatch` (builds each mesh once) | 24 h, 48 GB, 8 cores |
| `c_mesh` | C at preheat 750 on `c_medium` and `c_fine` (about 0.5 and 1.2 million cells; the runner has run `c_medium`, which agrees with coarse within 0.1 K) | does the fine mesh hold that, and the window's peak tension? | [`orc/c_case.sbatch`](orc/c_case.sbatch) | 12 h, 32 GB, 8 cores |

```
python options/orc/specs.py                                    # writes options/orc/specs/{b_mesh,c_mesh}.jsonl
RUN_DIR=~/cnt_hpc/runs/<thread>-<run id> CAMPAIGN=opt1 bash options/orc/submit.sh
```

## How to rerun

From `simulation/coupled-cht/`, in the `cnt-cht:2412-ob` image built from `docker/Dockerfile`, with
`CHT_RUNS=<scratch folder>` and `CHT_NP=3`:

```
python chem/mechanisms.py creck                                  # CRECK C1-C3 into chem/mech-cache/ (once)
# option B
python mesh/make_mesh.py --level coarse --bare --variant '{"sub": [15, 15, 0.5], "top_heater": {"gap": 8.0}}' \
    --name coarse_bare_sub15_topB
python cht/case.py options/specs/optB2.json                      # then optB3.json and optB1.json with
                                                                  #   --mesh-from optB2_top950_pre0 (start from B2)
python options/b_post.py optB2_top950_pre0 && python options/b_chem.py optB2_top950_pre0
python cht/case.py options/specs/optB2c.json --mesh-from optB2_top950_pre0   # B2 continued, every save kept
python options/b_settling.py                                      # settled temperatures of the slow parts
# option C
python options/c_gas1d.py && python options/c_chem1d.py          # 1D history and chemistry, about 1 min
python options/c_mesh.py --level coarse
python options/c_case.py options/specs/c_pre750.json
python options/c_post.py c_pre750 && python options/c_window_stress.py c_pre750
python options/c_chem3d.py c_pre750                               # chemistry on the 3D growth-zone history
python options/c_mesh.py --level medium && python options/c_case.py options/specs/c_med750.json \
    && python options/c_post.py c_med750                         # mesh check
# table and figures
python options/summary.py && python options/figures.py all
```
