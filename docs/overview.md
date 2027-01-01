<!-- memo-quotes: M-26-16 -->
# The instrument at a glance

Where the autonomous CNT growth instrument stands after the kickoff's ten tasks were merged (issue 9,
2026-12-09), the eleven fidelity runs were integrated (PR 38, 2026-12-10), the 18 reconstruction runs
were integrated (PR 40, 2026-12-11), the ten analyses of the simulation wave were integrated (PR 42,
2026-12-11; [section 3a](#3a-analyses)), and the open pull requests were merged into one on 2026-12-18:
the narrated-status decisions and the v4 fixes (PR 70), the digital twin (issue 72), the coupled heat-flow
results from ORC (PR 83, PR 100) and issue 84's reactor options (PR 87 to PR 101). Everything here is a
concept: nothing is built, ordered or approved, most numbers are agent-proposed, and every image is a
render, not a photo. The records behind it are
[`requirements/`](../requirements/), [`bom/cost.md`](../bom/cost.md),
[`docs/interfaces.md`](interfaces.md) and [`decisions/decisions.csv`](../decisions/decisions.csv).

**The design as of 2026-12-18.** Each item is a proposal unless a person's decision is named:

- **Reactor: option C is the proposed baseline** (DEC-340, agent-proposed). One 50 mm quartz tube runs
  through two MTI OTF-1200X-S furnaces (preheat and growth). The camera images the forest through a
  polished flat window fused into each side of the round tube at the growth zone (DEC-390, which replaces
  DEC-340's square window section). The robot loads the tube through a load lock with magnetic transfer
  arms. First runs start with the preheat off (DEC-341). The two furnaces, with the preheat set apart from the growth
  zone, will probably stay (Sterling, 2026-12-31), one more reason for a custom system (SQ-31). Option B, today's cell heated from both sides, is
  the challenger, and POC-301's stage C decides between them. DEC-301's cold-wall hybrid stays open for
  Rob and Sterling. Until they decide, the BOM keeps the cell's lines and carries option C's and option B's
  reactor parts at qty 0; the gas train's ends and the water line that issue 84 designed for option C (GE
  and GW lines) are already in it. The animated assembly, most renders and the growth model in section 3
  still show the cell. Details are in the [last section](#added-by-issue-84s-child-1-hot-wall-versus-cold-wall-2026-12-15)
  and [`design/growth/options/`](../design/growth/options/README.md).
- **Robot: a mobile manipulator, settled** (DEC-711, Sterling, 2026-12-12; reaffirmed by Rob and Sterling on
  2026-12-31, DEC-717): an arm on a mobile base with an auto-charging parking spot. The specific arm and base,
  a UR12e-1300 on a MiR250, stay agent-proposed (DEC-702, DEC-703).
- **At-line testing: the custom indenter**, loaded by the robot (DEC-524, Sterling, 2026-12-12). The KLA
  G200X stays at qty 0 as a priced comparison.
- **Raman: not in the base instrument** (DEC-424, Rob, 2027-01-01). Crystal quality is not critical for the forest
  structure work, and Raman can be done elsewhere on campus if a study needs it. The at-line station and the in-situ
  head (DEC-420 to DEC-423) stay drawn and priced as an option at qty 0.
- **Catalyst: sputtered iron on cleanroom alumina** (DEC-210, Rob and Sterling, 2026-12-31). Rob's group makes the
  Al2O3, blanket or patterned, in BYU's cleanroom; a small sputter gun on the instrument adds each coupon's Fe, and a
  Film Sense head reads it as metal before air. It replaces the e-beam evaporator (DEC-203, DEC-204, superseded);
  see the [last section](#changed-by-the-catalyst-switch-issue-119-2026-12-31) and
  [`design/substrate/sputter-module/`](../design/substrate/sputter-module/README.md).

**Animated assembly:** [YouTube (unlisted)](https://www.youtube.com/watch?v=UNrAEQ3AlH4), or
[`design/integrated/out/assembly.mp4`](../design/integrated/out/assembly.mp4)
(GIF: [`assembly.gif`](../design/integrated/out/assembly.gif)), rendered from the subsystems' CAD by
[`design/integrated/animate_assembly.py`](../design/integrated/animate_assembly.py). The growth module
goes together in its 19 checked steps with the real MTI furnace and HeatWave stage, then the cell (the
camera train on its post stack, the mechanical station, the DMA 850 option, the safety panel and gas
cabinet, and the robot with its real finger pair running one sample's planned path, which stops before
the at-line station, IF-17), then the whole instrument exploded by subsystem with each one's cost and
the G200X option outside the room. Paths are checked before rendering
([`motion_check.md`](../design/integrated/out/motion_check.md)). Since PR 40 every bought part is drawn
from our reconstructions of the makers' drawings, files, photos and video; no vendor file is rendered.
Since issue 41 each step is filmed from the view that shows the part and its joint best, planned from a
depth-buffer visibility score, with parts in front see-through and enclosing parts cut open; every frame is
measured, and all 134 moves keep at least 70 % of the part and 90 % of its mating features in view while
the joint is made ([`visibility.md`](../design/integrated/out/visibility.md)); growth step 3's H80, once at 62 %,
is now in full view, since the LabJack T7's keyhole screws go into the open shelf before the T7. The committed MP4
was re-rendered on 2026-12-23 for that change (issue 72); the YouTube cut is issue 41's render. The PR 40 version is
[dRmWr3xqKoI](https://www.youtube.com/watch?v=dRmWr3xqKoI), the PR 38 version is
[8zQ6chgDsF0](https://www.youtube.com/watch?v=8zQ6chgDsF0), and the kickoff
integration's version, with concept parts, is [hOU6FQiWI-M](https://www.youtube.com/watch?v=hOU6FQiWI-M).

![The integrated cell, with the robot arriving at the growth module's load-lock tray, carrier in hand](../design/integrated/out/still_cell.png)

## 1. What it is

One instrument that grows vertically aligned CNT forests, measures them while they grow, and tests
them mechanically, with a robot moving each sample between stations and software that chooses the
next run inside limits a person sets. Rob Davis's test decides what it must do: which questions can
only this instrument answer, rather than a commercial CVD system?

The answer the kickoff gives is **measuring and testing the same forest during and right after its
growth, many times over, without a person in the loop**: height every second (and mass, in the
science-case configuration) while the gas changes mid-run, a probe that loads the forest while it
grows, and a robot that takes it to a balance and an at-line indentation station minutes later. No
commercial CVD system or indenter checked offers that combination (each task's commercial survey is
linked in section 3).

## 2. The driving questions

Eight driving questions came from the science-case task ([`science/questions.md`](../science/questions.md));
the subsystem tasks' candidate questions (SQ-31 and up) refine them. All are `proposed`: Rob accepts,
merges or drops each one ([`requirements/questions.yaml`](../requirements/questions.yaml)).

| Id | Question (short) |
|---|---|
| SQ-01 | What stops a forest from growing: slower growth per tube, or tubes stopping one by one (collective termination)? |
| SQ-02 | How do gas ratios, catalyst thickness and substrate set a forest's density profile, and can a target profile be grown on purpose? |
| SQ-03 | Is catalyst lifetime fixed at the start, or can changing the gases during growth, in response to the measured rate, extend it? |
| SQ-04 | How do growth conditions, through density and structure, set the response to flat and shaped punches and cyclic loads? |
| SQ-05 | When a forest grows against a load, does the load slow each tube or stop some of them? |
| SQ-06 | Grown on thin stainless foil, what stress does a forest exert on its substrate, and what does it add to the foil's stiffness and damping? |
| SQ-07 | How do the density profile and infiltration conditions set how a forest fills, and how do stiffness and strength rise with infiltrated mass? |
| SQ-08 | What makes forests grown to one recipe differ in height, density and pore structure, how much of the spread does each cause explain, and can in-situ measurement and correction narrow it? (revised in issue 122) |

## 3. The subsystems

| Subsystem | Concept | Render | Parts, low to high |
|---|---|---|---|
| **Growth** ([`design/growth/`](../design/growth/README.md)) | **Proposed baseline: option C** (DEC-340, DEC-390): a hot-wall 50 mm quartz tube through two MTI furnaces, flat windows fused into its sides, a load lock and magnetic transfer arms ([`design/growth/options/`](../design/growth/options/README.md)). **Modeled and priced here: today's cell** (DEC-301, open), a hybrid reactor: a tube furnace preheats the gas in a 1 in. quartz tube that ends 10 mm upstream of the substrate, which sits on its own heater in a water-cooled 4.5 in. CF six-way cross (the cold-wall cell). Five mass flow controllers (C2H4, H2, Ar, He, 1 % O2 in Ar, the last burned with H2 to make water), a run/vent valve, a dry pump for purges and leak checks, a side viewport, a top port, and a gate valve for robot loading | ![growth](../design/growth/cad/img/overview.png) | $62,879 to $80,627 |
| **In-situ characterization** ([`design/in-situ/`](../design/in-situ/options.md)) | Side-view telecentric shadow imaging (forest height in a 14 x 11 mm field at up to 53 frames per second); in-situ mass (C20) is the distinctive option, decided by POC-IS-02; Raman, after growth or in situ, is an option at qty 0 (DEC-424) | ![in-situ](../design/in-situ/cad/out/coldwall_closeup.png) | $50,420 to $53,091 |
| **Pore structure** ([`metrology/pore-structure/`](../metrology/pore-structure/README.md), issue 122) | A needle of hexadecane kept in a drop on the filled twin piece, filmed from the side as in a contact angle goniometer (Rob's list in [PR 124](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/1e24cf6/research/proposal-background/porosity-test.md)); the pump holds the drop's foot 1 mm wide and logs what the forest drinks. The uptake rate and the weighed solid fraction give the spacing and the gap between tubes, calibrated against SEM cross sections of a few samples; the plateau gives porosity. No camera above. The oiled twin goes to a waste box and never returns to a vacuum module or the tube (REQ-261 to REQ-263, DEC-261 to DEC-269; agent-proposed) | ![pore-structure station](../metrology/pore-structure/station/cad/out/station.png) | $10,839 to $14,769 |
| **Mechanical testing** ([`design/mechanical/`](../design/mechanical/README.md)) | An in-situ probe through a port, loading the forest in the growth gas, and a custom at-line indentation station (1 N load cell, piezo, laser displacement sensor, camera) with a four-point bend fixture for forests on foil | ![mechanical](../design/mechanical/cad/out/atline_station.png) | $20,589 to $27,492 |
| **Robotics** ([`design/robotics/`](../design/robotics/README.md)) | UR12e-1300 arm on a MiR250 base (MiR's MC250 package), Hand-E gripper, wrist camera, sample hotel, transport pod; one sample's path is planned and checked for reach, collisions, tipping and keep-out | ![robotics](../design/robotics/out/cell_overview.png) | $135,735 to $217,347 |
| **Control and data** ([`control/`](../control/README.md)) | `cntctl`: recipes as data, an operating envelope a person approves, a supervisor with fault codes, simulated devices so the whole workflow runs on the runner, one run record per run, an exhaustively checked interlock chain | ![control](../control/viz/out/baseline-still.png) | $2,442 to $2,522 |
| **Safety and facility** ([`design/safety/`](../design/safety/README.md), [`facility/`](../facility/requirements.md)) | Exhausted gas cabinet with restrictive flow orifices, flammable inventory under 200 cu ft, gas detection, a hard-wired safety controller that trips everything, ventilated enclosure | ![safety](../design/safety/out/cad/safety_layout_still.png) | $29,742 to $44,553 |
| **Catalyst** ([`design/substrate/sputter-module/`](../design/substrate/sputter-module/README.md), [`shared-lock/`](../design/substrate/shared-lock/README.md)) | A 3 in. DC magnetron sputters each coupon's Fe onto Al2O3 made in BYU's cleanroom (DEC-210); a Film Sense head at 70 degrees reads the Fe as metal before air (REQ-205); since issue 119 the sputter chamber opens into option C's load lock (DEC-214 option B), so the iron goes to the tube without meeting air: a lift, a powered lid for the robot, a sputter sled and arm; 38 CAD checks pass | ![catalyst](../design/substrate/shared-lock/cad/out/stills/02_lock_present.png) | $97,860 to $148,803 |
| **Simulation** ([`simulation/`](../simulation/plan.md)) | A growth-kinetics model with catalyst termination fitted to 25 published height curves, used to size the in-situ sensor and to test the closed loop; since PR 42, ten analyses (heat, flow, gas chemistry, structure, power, forest mechanics, infiltration, reactive MD, mesoscale, and a library of published data to check them against), summarized in [section 3a](#3a-analyses) | ![simulation](../simulation/growth-kinetics/out/closed_loop.png) | none (compute) |

Parts are from the roll-up of 2026-12-18 (the catalyst row from 2026-12-31; [`bom/cost.md`](../bom/cost.md)), which
also has the metrology, electronics, fab, tools and lab-layout BOMs. The robotics line is 38 % of the parts total (high
end), almost all of it the MC250 package (a quote placeholder). NSF 27-500 excludes general-purpose equipment (II.A.2), so the arm, the base and the
computers need a reason tied to a measurement, such as moving a forest between growth, in-situ and
test stations without a person touching it ([`proposal/solicitation.md`](../proposal/solicitation.md)).
The vendor survey and the quote drafts are in [`vendors/`](../vendors/) and
[`outreach/vendors/`](../outreach/vendors/), ready for Sterling to send.

## 3a. Analyses

The simulation wave of PR 42 (2026-12-11) ran ten analyses on the concept. Every number is from a
simulation or from published data, not from this instrument, which is not built. How the analyses agree
with each other and with the published data is in [`simulation/integration/`](../simulation/integration/README.md);
each run's own README has its inputs, checks and limits. Run 11 (machine-learned potentials,
[`simulation/mlip/`](../simulation/mlip/README.md)) was still running during the integration pass; its row and
figure are added when it lands.

| Analysis | Key result (simulation) | Validation | What it settles |
|---|---|---|---|
| Thermal FEA, run 1 ([CalculiX](../simulation/thermal-fea/README.md)) | Substrate 63, 112 and 171 K below the heater's thermocouple at 550, 750 and 950 C set points; heater 50, 82 and 124 W; Kodial glass 8.3 to 13.3 MPa against a 4 to 6 MPa allowable, sapphire under 3 % of its strength; PEEK connector 110 C (144 C at 1200 C) | six closed-form cases within 1.25 %; heat balance within 1 %; mesh convergence | REQ-301 not met as drawn (7a item 8); REQ-308's window (item 9); REQ-913 seals pass, PEEK close (item 10) |
| CFD, run 2 ([OpenFOAM](../simulation/cfd/README.md)) | Preheat residence 0.90 s mean, 0.66 s within 25 K of the set point (0.49 to 0.69 s over the furnace-profile brackets); gas at the cell 38 to 43 C; a feed step at the coupon 50 % at 27 s, 90 % at 134 s; a purged 10 mm sleeve keeps the window's gas below 1e-6 | Graetz heat-up within 0.13 % (finest mesh); laminar residence-time distribution within 0.01; Taylor-Aris dispersion within 4 %; conservation | REQ-302 bounded (item 1); REQ-304 not met as designed (item 11); REQ-308 deposits (DEC-333) |
| Gas chemistry, run 3 ([Cantera](../simulation/gas-chemistry/README.md)) | BYU's 750 C hot-wall treatment at a 768 to 809 C setting, Plata's range at 744 to 870 C, three mechanisms within about 10 C; 39 to 77 % of the dosed O2 leaves as CO | four published data sets; CRECK's median error a factor of 1.6 or better, 1.05 to 1.35 on Nessim's and Nakashio's | REQ-302 restatement proposed (DEC-330); REQ-314 gas analysis (new); CO hazard (item 17) |
| Structural, run 4 ([own FE, OpenSees](../simulation/structural/README.md)) | Growth bench first mode 4.0 Hz as designed, 14.2 Hz braced; image motion 9.6 um RMS (4.9 to 20.5) on an upper floor, 0.27 um with the camera carried by the cell (0.58 um on the braced bench) | 49 of 49 closed-form checks; OpenSees modes within 0.9 %; hand calculations; mesh within 1.2 % | REQ-951 (new); REQ-401's camera mount (item 12) |
| Power and utilities, run 5 ([Monte Carlo](../simulation/power-utilities/README.md)) | REQ-310 cycle 41.9 min in its stage model (P95 45.9), but 51.8 to 71.4 min with run 1's cool-down (cross-check); the stage needs 12.9 A for a 750 C substrate (16.5 A with run 2's convection), so the 10 A supply stalls at 480 C; chiller about 250 W at 20 C after the cross-check; every circuit under 16 A | stage model within 3.0 % of HeatWave's in-vacuum points; analytic cases; energy books balance | REQ-310 (item 16); G84 (item 13); seven circuits (DEC-998); IF-13 |
| Forest mechanics, run 6 ([FE](../simulation/forest-mechanics/README.md)) | Buckling onset within the 1 N and 10 N cells for punches up to 1 mm (soft forests) and 0.5 mm (floating catalyst); 80 % strain on a 1.5 mm dense pillar takes 37 to 70 N | Sneddon, Hertz and Timoshenko within 0.7 %; blind check against Lu 2012's indentation plateau | REQ-505's ranges (item 14) |
| Infiltration, run 7 ([CVI model](../simulation/infiltration/README.md)) | With the preheater off, forests up to 2 mm fill uniformly (0.9 or more) to about 880 C; with it on, the fill drops below 0.9 above about 850 C; 50 to 155 mg added per cm2 | analytic Thiele profile within 8e-7; Devlin 1990 within 0.5 %; BYU beams left out of the fit within 100 to 270 kg/m3 RMS | REQ-407 (new); preheater off for infiltration (DEC-411); a +/-500 mg balance (DEC-412) |
| Reactive MD, run 8 ([ReaxFF](../simulation/md/README.md)) | Surface steps on Fe65: C-H scission 0.13 eV (95 % interval 0.05 to 0.20), full dehydrogenation 0.32 eV (0.21 to 0.50), far below the 1.0 to 2.8 eV of forests; the termination mechanism is out of its reach | screen of five force fields against DFT and experiment; Zou 2012's test cases | trends for SQ-01 only (DEC-613) |
| Mesoscale, run 9 ([LAMMPS mesocnt, termination models](../simulation/mesoscale/README.md)) | Height alone cannot separate a collective stop from a synchronous one; height plus mass at 10 ug does (48 of 48 Monte Carlo runs) | mesocnt against five independent answers (patched build within 3 %; stock 44 times too stiff) | REQ-401's 1 Hz (margin about 8); REQ-404's basis (item 15) |
| Validation data, run 10 ([library](../simulation/validation-data/README.md)) | 92 published datasets (growth, gas chemistry, heat, mechanics, infiltration, mass) with source, page and reading uncertainty; maker ratings | spot checks against the sources; [`check_datasets.py`](../simulation/validation-data/check_datasets.py) | the 0.1 s preheat precedent (item 1); REQ-401's 1 Hz; REQ-404's conditions |

**Cross-checks.** Two checks compared the analyses with each other and with run 10's data, using the committed
outputs and hand calculations (no solver was rerun): [`xcheck-thermal-flow-power`](../simulation/integration/xcheck-thermal-flow-power/README.md) (runs 1 to 5) and [`xcheck-forest-growth-md`](../simulation/integration/xcheck-forest-growth-md/README.md) (runs 6 to 10). Each finding
gives both values, the size of the difference and which result should move. The ones that change a design number:
REQ-310's cycle is 51.8 to 71.4 min, not 41.9 (run 5's stage cools three times too fast); the stage loses more heat
to the gas than runs 1 and 5 assume (about 208 W and 16.5 A for a 750 C substrate); the stage's thermal growth
(7.7 to 8.8 um during a growth) needs the height read against the coupon; the chiller needs about 250 W; REQ-404's
10 ug has a margin of only 1.6 to 3.5 on a 300 um BYU forest (4 to 9 kg/m3); soft BYU-like forests need the 1 mm punch in situ;
and BYU's current recipe (649 sccm) already meets REQ-302's 1 s. They are folded into items 1 and 8 to 16 below.

![Cross-check of runs 1 and 5: cool-down against REQ-310, stage power against the 10 A supply, thermal growth (simulation and hand calculation)](../simulation/integration/xcheck-thermal-flow-power/out/fig_crosscheck.png)

| | |
|---|---|
| ![Run 1, thermal FEA](../simulation/thermal-fea/out/figures/cut_h2ar60_950_bare.png) **Run 1, thermal FEA** ([README](../simulation/thermal-fea/README.md)): the cell at a 950 C set point in 60/40 H2/Ar; right, the cool parts on a 20 to 150 C scale. Simulation | ![Run 2, CFD](../simulation/cfd/figures/tube_exposure.png) **Run 2, CFD** ([README](../simulation/cfd/README.md)): time each gas parcel spends within 25 K of the set point (left) and in the 200 mm heated zone (right), against REQ-302's 1 s. Simulation |
| ![Run 3, gas chemistry](../simulation/gas-chemistry/out/figures/dose_vs_preheat.png) **Run 3, gas chemistry** ([README](../simulation/gas-chemistry/README.md)): species leaving the preheater against its setting, with the range Plata measured. Simulation | ![Run 4, structural](../simulation/structural/out/fig_options.png) **Run 4, structural** ([README](../simulation/structural/README.md)): the growth bench's first mode and gate stiffness for each bracing option. Simulation |
| ![Run 5, power and utilities](../simulation/power-utilities/figures/fig_monte_carlo.png) **Run 5, power and utilities** ([README](../simulation/power-utilities/README.md)): Monte Carlo of the REQ-310 cycle, the day's energy, heat to the room and to the cooling water. Simulation | ![Run 6, forest mechanics](../simulation/forest-mechanics/figures/indent_lu2012.png) **Run 6, forest mechanics** ([README](../simulation/forest-mechanics/README.md)): blind check: a forest model fitted to compression only, indented with a 100 um flat punch, against Lu 2012's plateau. Simulation |
| ![Run 7, infiltration](../simulation/infiltration/out/fig_fill_map.png) **Run 7, infiltration** ([README](../simulation/infiltration/README.md)): how full the forest is when its top seals, by forest height and temperature, with the preheater on and off. Simulation | ![Run 8, reactive MD](../simulation/md/runner/out/fig_arrhenius.png) **Run 8, reactive MD** ([README](../simulation/md/README.md)): apparent activation energies of the surface steps on an Fe65 particle (ReaxFF; trends only). Simulation |
| ![Run 9, mesoscale](../simulation/mesoscale/out/termination/discrimination.png) **Run 9, mesoscale** ([README](../simulation/mesoscale/README.md)): which termination hypotheses height alone, and height plus mass, can tell apart. Simulation | ![Run 10, validation data](../simulation/validation-data/growth/out/hart2006_insitu_kinetics.png) **Run 10, validation data** ([README](../simulation/validation-data/README.md)): one of the 92 checked datasets: Hart's in-situ height curves, digitized. Published data |

## 4. Cost and the MRI request

From [`bom/cost.md`](../bom/cost.md) (generated by [`bom/rollup.py`](../bom/rollup.py) from the 13
subsystem BOMs, after removing parts two BOMs both counted):

- **Baseline parts: $455,746 to $685,517** (561 lines with qty > 0, 55 vendors; rolled up on 2027-01-01 after the
  shared load lock (issue 119), with the sputter module, the bench balance and the droplet station, and without Raman, DEC-424). By price basis, 34 % of
  the high total is quote placeholders, 31 % estimates, 30 % fetched list prices, 3 % search snippets and 2 %
  agent-sourced prices.
- **MRI request** (parts, plus development personnel at placeholder rates, other direct costs, and
  indirect costs at 51.5 % on personnel less tuition; parts treated as fabricated equipment):

| Scenario | Parts | Request |
|---|---|---|
| Baseline (today's cold-wall cell) | $455,746 to $685,517 | $932,371 to $1,347,505 |
| Science case: adds in-situ mass (C20) | $467,746 to $730,517 | $944,371 to $1,392,505 |
| Commercial indenter route (adds C20 and M90) | $652,746 to $1,185,517 | $1,129,371 to $1,847,505 |
| **Hot-wall tube (option C), the proposed reactor, with the shared load lock** | $459,765 to $703,326 | **$936,390 to $1,365,313** |
| Option C plus a second furnace for infiltration (PS50 to PS56, DEC-262) | $481,945 to $743,506 | $958,570 to $1,405,493 |
| Option C plus that furnace stacked above the growth furnace, loaded by the robot (proposed (Rob); PS50, PS51, PS53 to PS55, PS70 to PS79) | $477,236 to $734,347 | $953,861 to $1,396,334 |

Every scenario includes the catalyst module (DEC-210, proposed by Rob and agreed by Sterling on 2026-12-31): a
small sputter gun adds the iron to alumina coupons made in BYU's cleanroom, for $97,860 to $148,803 in parts with the
shared load lock ($71,529 to $105,329 for the sputter module and $26,331 to $43,474 for the lock)
([`design/substrate/sputter-module/`](../design/substrate/sputter-module/README.md)). Since issue 119 (2027-01-01) the
sputter chamber and the tube share one load lock (DEC-214 option B, agreed by Rob and Sterling), so the iron never
meets air; its parts (SL01 to SL40, $26,331 to $43,474 with Rob's proposed HiCube) have their own BOM
([`design/substrate/shared-lock/bom.csv`](../design/substrate/shared-lock/bom.csv)),
and the sputter module's own load lock, turbo set, chiller and purged cover come out
([`design/substrate/shared-lock/`](../design/substrate/shared-lock/README.md)).
The e-beam evaporator it replaces was an add-on scenario at $136,724 to $181,374 in parts. The at-line
ellipsometer station becomes an option, because its one head moves into the sputter chamber (DEC-211). Option C
has no C20: its hang-down balance belongs to the cold-wall cell. Every scenario also includes the bench balance the
robot loads, which no BOM had (Sterling's follow-up, 2026-12-31): a Mettler Toledo XPR106DUH with an ionizer, a
stone slab and a carrier nest, $42,312 to $43,962 (C72, C76 to C78;
[`bench_balance.md`](../design/in-situ/analysis/out/bench_balance.md)). Since issue 122, every scenario also has
the built droplet station that reads each run's pore structure on the plain twin, $10,839 to $14,769 (PS1 to PS35,
side view only since PR 124; [`metrology/pore-structure/`](../metrology/pore-structure/README.md)). A second furnace for infiltrating the twin
before the drop has its own scenario; the cheaper fallback, a burn-off in the growth tube (PS60 to PS63, $4,041 to
$8,141), halves the runs a day.

Raman is an option since DEC-424 (Rob, 2027-01-01): C22, C22a, C22b, C40 to C71 and the laser eyewear SF29 are at
quantity 0. That takes $47,895 to $85,450 out of every scenario, and the scenario that added in-situ Raman is gone.

NSF 27-500 allows $100,000 to $4,000,000; above $1.4 million the proposal must also show regional or
national impact and concrete plans for outside users. Without Raman, and with the bench balance and the droplet
station, option C with the shared lock is under that line by $34,687 at the high end and the baseline by $52,495. Option C
with route C's infiltration furnace on its own bench passes it by $5,493; with the same furnace stacked above the growth
furnace (Rob's proposal, issue 119) it stays under by $3,666. The commercial indenter route passes it by $447,505. BYU has no balance the
instrument could use (Rob, 2027-01-01), so C72 stays. The simplest ways to make more room, smallest effort first:

1. A Film Sense quote for the FS-8 head (MTR1, now a $25,000 to $60,000 placeholder).
2. Quotes for the module's estimated lines: the transfer arm SB32 at $9,000 to $16,000, the custom ellipsometer
   flanges SP12 at $4,000 to $8,000 and the load lock SB47 at $3,000 to $6,000.
3. A smaller chiller, since the gun needs about 200 W against SB45's 1.4 kW.
4. Leaving the purged cover (SP21, $1,500 to $4,000) for later.
5. The 0.01 mg Ohaus EXP225/AD (C74), which costs $24,459 less than C72 but gives up the smallest patterned samples
   (27 % error on a 0.05 mg window instead of 8 %).

The personnel rates are placeholders, not BYU's, and the real ones will move the total more than any part; SPO
sets the rates and the base, and Rob decides the request. Voluntary committed cost sharing is prohibited.

## 5. Schedule

From [`proposal/timeline.md`](../proposal/timeline.md) (BYU's internal routing comes before NSF's
window; see the debrief's [`actions.md`](../meetings/2026-12-08-davis-jensen-debrief/actions.md)):

| Date | What |
|---|---|
| Wed Dec 16 | Science questions accepted (gate G0); concept and bought-versus-built split per subsystem; quote requests out |
| **Fri Dec 18** | **Go or no-go for January** (questions accepted, team named, request size and managing unit chosen; otherwise the October 2027 window); SPO's six-week notice for a complex proposal |
| Wed Dec 23 | Kuali record populated; first full draft |
| Mon Jan 4 | NSF window opens; draft-feedback and consistency checks |
| **Thu Jan 7** | Complete draft in Kuali, with quotes and letters in hand |
| **Thu Jan 14** | **Kuali deadline (working):** complete and ready for internal approvals |
| Tue Jan 19 to Fri Jan 22 | BYU routing; SPO's five-day mark is Fri Jan 22 |
| Wed Jan 27 | SPO's recommended submission |
| Fri Jan 29, 5 p.m. | NSF deadline (NSF 27-500) |

## 6. Fit with the national R&D priorities

The FY 2028 priorities memo (M-26-16), which NSF's MRI page links, fits this instrument where it
asks agencies to invest in "robotics, automated laboratories" (p. 6) and to redesign instruments "with open
interfaces, standardized data formats, and cross-vendor interoperability" (p. 6), and to support
sharing "experimental records, negative results, and operational data from laboratory procedures"
(p. 6). NSF's own framing is the priority to "Expand World-Class R&D Infrastructure for Broad Use"
(NSF 27-500's introduction). The fit has a condition: the memo wants AI integrated where it is
needed, "rather than projects that apply AI for incremental gains or without clear justification for
why the problem requires AI-specific methods" (p. 5), so the proposal must say why a closed loop, not
a person, should make the decisions. The full mapping, what not to claim (no user facility, no
foundation model, no "fully autonomous", no cost share) and the seven requirements it implies
(REQ-101 to REQ-107) are in [`proposal/national-priorities.md`](../proposal/national-priorities.md).

## 7. Interfaces still open

The subsystems were designed in parallel against placeholders for each other.
[`docs/interfaces.md`](interfaces.md) lists 26 items (IF-01 to IF-25, and IF-11b): 3 pass, 5 were
fixed at integration, IF-13 has a proposal, and 17 need a decision before design freeze. They are written
against today's cell; option C would close IF-04 with its flat windows and has no top port at the growth
zone, so IF-07's tools would need other routes ([`design/growth/options/`](../design/growth/options/README.md)).
In short:

1. **One sample carrier** (IF-01): four formats today (growth 44 x 32 x 1.6 mm quartz, robotics
   60 x 30 x 3 mm, mechanical a 25.4 mm disc, in-situ several coupons). Everything else hangs on it.
2. **Transfer into the cell and its height** (IF-02, IF-03): no BOM line moves the carrier from the
   robot's tray into the cell, and the tray and the stage seat are 48 mm apart in height.
3. **Side-view optics** (IF-04, IF-05): the cell has one side window, and the lens's working distance
   comes up 22 mm short through the viewport and filters.
4. **The top port** (IF-07): up to three tools want the cell's one top port.
5. **The room** (IF-08): the safety and robotics tasks drew different rooms; facility sets the real one.
6. **Interlocks and data** (IF-10, IF-11): six safety inputs missing from the control I/O list, seven
   run-record keys missing from the data format.
7. **Purge volume, cooling water, gas set** (IF-12, IF-13, IF-14): the purge calculation assumed a
   smaller volume than the module has, the cell's cooling water now has a proposed chiller and coil
   (G57, G50; PR 86), and burning the O2 mix with H2 needs its own line in the hazard review.
8. **Robot's place at the mechanical station** (IF-17, found by the animation's replay): the robot's
   top-down place hits the at-line station's parked punch.
9. **Not scripted yet** (IF-18 to IF-25): loading the commercial nanoindenter, the furnace lid's sweep,
   the camera mount, the TMA option, the thermocouple plug, the mass flow controller cable, and option
   C's exhaust ends and water line (IF-24, IF-25).

## 7a. Conflicts that need Rob's or Sterling's decision

The eleven fidelity runs of 2026-12-10 replaced placeholders with real parts. Seven results conflict
with a requirement, a maker's own limits or another subsystem. Each is written up below with its options
and what they cost; none is decided here. Prices come from the BOMs, and "no price yet" means no source
gives one. The simulation wave of 2026-12-11 (PR 42, [section 3a](#3a-analyses)) bounded item 1 and added items
8 to 17; their numbers are simulation, not measurement, and each names the test that would settle it.

1. **Preheat residence (REQ-302) against the MTI furnace.** REQ-302 asks for at least 1 s of residence
   at 1200 sccm. The MTI OTF-1200X-S (G1) heats 200 mm of the 20.5 mm ID TQ25D1000 tube (G2), or
   66.0 cm3: 0.88 s at 750 C and 0.71 s at 1000 C (0.99 s at 1000 C counting the whole 280 mm liner).
   The requirement's sizing assumed a 22 mm ID tube heated over 305 mm. MTI also limits flow through this
   tube: "The flow rate for gases should be limited to<200 SCCM (or 200ml/min) to reduce thermal shocks
   to the tube". Its manual for this furnace family adds "MTI never suggest you put any noxious,
   explosive or flammable gas into the tube" (RISK-924, for EHS). Options:
   - a furnace with a longer heated zone: meets 1 s, but the deck layout and the gas inlet move (no price
     yet);
   - a larger tube (MTI sells this furnace with a 1 in. or a 2 in. tube): more gas per unit length, but
     new flanges, a new tube seal (G14) and a new inlet (no price yet);
   - a lower flow: 1 s needs about 1,050 sccm or less at 750 C and 850 sccm or less at 1000 C in the
     present tube, below the 1200 sccm BYU flow the requirement copies; no hardware cost;
   - a revised REQ-302 (its 1 s is agent-proposed): no cost, but SQ-31 assumes the gas reaches the set
     preheat temperature, so the number should come from Rob.

   With any of them, the "<200 SCCM" limit stands until MTI answers (question 7 of the unsent
   [`outreach/vendors/11-mti.txt`](../outreach/vendors/11-mti.txt)) or POC-301 shows the tube survives
   (run 2: the gas-driven thermal stress is below 3 MPa even for a sudden cold-gas step, so the gas flow alone
   does not explain the limit). POC-301 now measures the exit gas temperature at 1200 and 600 sccm. **Rob** (the number)
   **and Sterling** (the hardware). Records: [`requirements/requirements.yaml:222`](../requirements/requirements.yaml),
   [`requirements/risks.csv:14`](../requirements/risks.csv), [`design/growth/poc/POC-301-decoupled-growth/README.md:68`](../design/growth/poc/POC-301-decoupled-growth/README.md)

   **Bounded by the simulation wave (PR 42; simulation and published data).** The 1 s is not what the
   chemistry needs. At 1200 sccm and a 750 C setting the gas spends 0.90 s on average in the heated zone
   (CFD, run 2; the hand calculation's 0.88 s), but only 0.66 s within 25 K of the set point (0.49 to 0.69 s
   over the furnace-profile brackets; 2.5 % of the gas gets 1 s), and it cools to 38 to 43 C before the cell.
   What the substrate receives is a treatment: the preheater gives the 1200 sccm feed the treatment of BYU's
   750 C hot-wall recipe at a setting of 768 to 809 C, and Plata's published range at 744 to 870 C (Cantera,
   run 3; three mechanisms within about 10 C). The published preheat effects used about 0.1 s at 920 to
   1020 C (run 10), so 0.7 to 0.9 s is more treatment, not less. A 10 C error in the setting moves methane
   1.6 to 2 times, so the setting's accuracy matters more than the residence. Proposed (DEC-330): replace the
   1 s with "At 1200 sccm and a setting of 850 C or less, deliver to the substrate at least the gas treatment
   of BYU's 750 C hot-wall recipe, judged by the measured gas composition (POC-301), with the setting held
   within 2 C" (5 C as the outer bound, from run 10's literature). It needs no new furnace, tube or lower
   flow, and the gas analysis (REQ-314) shows whether it is met. Infiltration does not need the 1 s either
   (run 7). The integration cross-check ([`xcheck-forest-growth-md`](../simulation/integration/xcheck-forest-growth-md/README.md), item 4) adds a simpler way out: REQ-302's 1200 sccm is
   Hutchison's 700/500 sccm recipe, while BYU's 2018 to 2024 theses use 338/311 sccm (649 sccm at Provo's 86 kPa),
   at which the present tube gives 1.63 s mean residence at 750 C and meets the 1 s as written (every BYU recipe
   since 2013 used 480 to 728 sccm, 1.45 to 2.2 s). So the first
   question for Rob is which recipe REQ-311 reproduces; the restatement matters only at 1200 sccm. Runs 2 and 3
   also assume 1 atm; at 88 kPa their times shrink 13 % (0.66 s within 25 K becomes 0.58 s; [`xcheck-thermal-flow-power`](../simulation/integration/xcheck-thermal-flow-power/README.md), item 6).
   The number is still **Rob's**. Records: [`decisions/decisions.csv:136`](../decisions/decisions.csv),
   [`simulation/cfd/README.md`](../simulation/cfd/README.md), [`simulation/gas-chemistry/README.md`](../simulation/gas-chemistry/README.md)
2. **Robot loading of the commercial nanoindenter (KLA G200X, M90).** *Closed on 2026-12-12: Sterling chose the custom
   at-line indenter (DEC-524), so the G200X is a qty-0 comparison and none of the options below is pursued.* The G200X was the fallback at-line
   indenter (qty 0, $185,000 to $455,000 from NSF award totals; DEC-519 proposes the model). As sold, its
   lid lifts by hand and the tray lock and thumb screws are manual. At the test position the tray sits
   22 mm under the head, so nothing can be placed from above, and the Hand-E gripper's 50 mm stroke cannot
   hold the 100 mm tray. No API was found. So the G200X misses REQ-510 (the robot places carriers) and
   REQ-511 (the instrument's own code runs every channel) (RISK-520). The DMA option (M91) has the same
   problem: its furnace hood opens by hand (RISK-519). Options:
   - the custom at-line station (the present design, about $12k, question 26): meets both by design, with
     IF-17 still open;
   - the G200X with a custom tray that carries a gripper tab and slides in along +y at the stage's front
     limit, plus a lid actuator (no price yet). It needs KLA's answers (questions 6 to 8 of
     `outreach/vendors/13-kla-nano-indenter.txt`, unsent) and either an API or a REQ-101 exception
     (question 58);
   - the G200X loaded by a person: no added hardware, but at-line tests then need someone present.

   **Rob and Sterling**, with question 26. Records: [`requirements/risks.csv:43`](../requirements/risks.csv),
   [`requirements/risks.csv:42`](../requirements/risks.csv), [`requirements/requirements.yaml:935`](../requirements/requirements.yaml)
3. **The in-situ probe's cold end: connector clearance and pushrod length.** The PEEK 9D connector
   (Accu-Glass 100330, M23b, body 1.26 x 0.48 in.) must pass the 33.91 mm bore of the KF50-to-KF40
   reducer (QF50XQF40, M27b). With square corners it hits by 0.17 mm. With 1 mm corner chamfers, which
   its drawing does not show, it clears by 0.16 mm, less than the uncertainty (RISK-521). Separately, the
   cold-end chain needs a 579 mm quartz pushrod, and the listed rod (M24, McMaster 1357T137) is 12 in.
   (305 mm) long (RISK-522). Options:
   - connector: check the part when it arrives (no added cost if it passes), or put a KF40 nipple with a
     1.37 in. bore behind the 9D-K40 (not priced; it lengthens the chain);
   - pushrod: a 24 in. rod (no source or price yet) or two rods joined by a sleeve (POC-502 then
     measures the joint's compliance and drift against REQ-503's 1 um/min).

   **Sterling** (and Rob if the joint costs resolution). Records: [`requirements/risks.csv:44`](../requirements/risks.csv),
   [`requirements/risks.csv:45`](../requirements/risks.csv), [`design/mechanical/bom.csv:30`](../design/mechanical/bom.csv)
4. **Wiring room in the growth controls enclosure.** The 16 x 12 x 8 in. enclosure (AutomationDirect
   SCE-16H1208LP, G80) has no wire duct: its DIN rows leave 10 to 29 mm between them. It hangs in the
   left bay with about 52 mm of height to spare (14 mm under the top ring's corner brackets, 38 mm above
   the shelf ring; DEC-325). Options (from fidelity task 3):
   - a 20 x 16 in. box with 1.5 in. duct (no price yet). A box 4 in. taller does not fit the bay upright, so
     the shelf or the deck moves or the box goes elsewhere on the frame (not modeled);
   - point-to-point wiring in the present box: no added parts, but slower to build, inspect and service,
     and harder to show at the field evaluation that REQ-918 asks for.

   **Sterling**, with whoever wires it (the control and data layer, issue 24). Records:
   [`decisions/decisions.csv:125`](../decisions/decisions.csv), [`design/growth/bom.csv:126`](../design/growth/bom.csv)
5. **The room (IF-08).** Update 2026-12-31: the tidy room, which has a fume hood, is now the most likely home, not
   final (DEC-939); its building and size are not known yet. The safety layout draws 7 x 6 m (42 m2); the robotics layout draws 7 x 5 m
   (35 m2, under REQ-930's 40 m2). The runs have since added space claims: the control panel's NEC 110.26
   working space (914 mm in front of the back-wall panel, clear of the robot path); the G200X fallback,
   813 x 915 mm plus 300 mm at the sides and rear and 900 mm in front, with its lid peaking at 2534 mm or
   less (under the 2700 mm below the 0.3 m detector zone); and the DMA option, 38 x 47 cm with 31 cm to
   the wall and 686 mm of headroom. The exhaust need is now 750 cfm (REQ-931). Options:
   - a room of 42 m2 or more, as the safety layout draws: both models take its dimensions;
   - a 35 m2 room with REQ-930 lowered: the claims above are not yet checked against it.

   The building work is BYU's to fund (DEC-980), so neither option is in the MRI budget, and neither has a price.
   **Rob**, with BYU (questions 44 and 45). Records: [`requirements/requirements.yaml:1663`](../requirements/requirements.yaml),
   [`requirements/requirements.yaml:1676`](../requirements/requirements.yaml)
6. **The exhaust flow switches' gas rating, for BYU EHS.** Three Dwyer ADPS-08-2-N switches (SF19,
   $31.97 to $46.04 each) watch the cabinet, enclosure and process exhaust branches. Dwyer rates the ADPS
   for air and noncombustible gases only, and the cabinet branch could carry hydrogen after a leak.
   Options:
   - EHS accepts the ADPS on all three branches: no added cost;
   - a switch rated for flammable gas on the cabinet branch (no part chosen and no price yet).

   **BYU EHS**, asked through Sterling (question 13 of the unsent `outreach/byu-ehs-safety-prereview.txt`; nothing
   sent). Record: [`design/safety/bom.csv:20`](../design/safety/bom.csv)
7. **The growth bench lowered 40 mm for the real furnace (DEC-324).** The MTI furnace's tube axis is
   282.8 mm above its feet, so the integration pass lowered the deck to z = -300 mm and shortened the legs
   to 710 mm; the floor, the shelf and the cell height do not move. The furnace stands on a flat 12.7 mm
   platform with 4.5 mm shims under its feet (+/-4.5 mm of adjustment), and the controls enclosure moved
   down 20 mm (DEC-325). The other options were raising the cell 40 mm (it moves the robot's load height
   and the gate) and cutting the furnace's feet (it voids MTI's hardware). Cost: none beyond shop time;
   the deck sits 40 mm lower; REQ-930 is unaffected. Agent-proposed, awaiting **Sterling**. Records:
   [`decisions/decisions.csv:124`](../decisions/decisions.csv), [`design/growth/cad/model.py:101`](../design/growth/cad/model.py)
8. **Substrate temperature on the stage as drawn (REQ-301, RISK-316).** Two models agree that the stage as
   drawn misses REQ-301's 5 C. With the 44 x 32 x 1.6 mm quartz carrier the substrate runs 63, 112 and 171 K
   below the heater's thermocouple at 550, 750 and 950 C set points, most of it across the 1.35 mm gas gap of
   the button's recess (thermal FEA, run 1); with the coupon 4 mm off center it spans 172 K at a 750 C mean
   (138 to 190 K over the contact, emissivity and shield brackets) with the button at about 924 C (CFD with
   conduction, run 2). A 950 C substrate needs the heater at about 1190 C, 10 K under its rating. Options
   (DEC-331):
   - accept the offset and calibrate on the coupon at each preheat setting: no cost, but the 5 C uniformity
     is not met;
   - center the coupon: 78 K across it; no cost;
   - a Mo carrier: 5 K across the footprint, but still 138 K low (no price yet);
   - a carrier or insert that fills the button's recess: 870 to 889 C at a 950 C set point (no price yet);
   - a 2 in. button with a SiC carrier and the coupon centered: 11 K (7 K over the central 16 mm), which the
     analyses favor and the thermal FEA has not yet modeled (no price yet).

   The cross-check ([`xcheck-thermal-flow-power`](../simulation/integration/xcheck-thermal-flow-power/README.md), item 5) finds run 5's offset (105 K) too small, since it leaves out the recess, and the
   950 C top end unconfirmed: run 1 needs a 1192 C set point with the coupon centered in stagnant gas, and the
   off-center coupon and run 2's convection both raise it.

   POC-302 measures the offset with thermocouples on the carrier's center and edge. **Sterling** (the
   hardware) and **Rob** (whether a 950 C substrate is needed). Records: [`requirements/requirements.yaml:185`](../requirements/requirements.yaml), [`requirements/risks.csv:16`](../requirements/risks.csv),
   [`decisions/decisions.csv:137`](../decisions/decisions.csv)
9. **The side viewport's glass (REQ-308, RISK-313, RISK-303).** The Kodial viewport (G17) sees the stage and
   carrier, which Lesker's rules for it exclude (no direct thermal radiation; 2 to 3 C/min). In the thermal
   model it ramps at 8.0 C/min and its rim carries 8.3 MPa of tension steady, 9.3 MPa during the heat-up and
   13.3 MPa at a 1200 C set point, against a generic long-term allowable of 4 to 6 MPa (run 1). A cracked
   viewport lets air into a cell with hydrogen in it (RISK-313). Options (DEC-332):
   - sapphire in the same mount: peak 8.2 MPa, under 3 % of its strength, 1.9 C/min (3.0 C/min on a ramp to
     a 1200 C set point); no 4.5 in. CF sapphire viewport verified or priced yet;
   - a loose fused-silica shield disc in front of the Kodial glass: halves the peak to 3.9 to 4.4 MPa, the
     allowable's low edge, so no margin (no price yet);
   - a shutter opened only to image: it blocks REQ-308's side view during growth.

   Separately, deposits: 200 sccm across the open 60 mm window leaves it in 63 % of the tube gas, while a
   purged sleeve of 10 mm bore, 15 to 30 mm long, at 100 to 200 sccm keeps the tube gas below 1e-6 (CFD,
   run 2). Its cost is a field of about +/-62 mm at the coupon (15 mm sleeve) at a numerical aperture of about
   0.05, which the camera and pyrometer optics must be checked against (DEC-333, proposed). **Sterling.**
   Records: [`requirements/requirements.yaml:377`](../requirements/requirements.yaml), [`requirements/risks.csv:17`](../requirements/risks.csv), [`decisions/decisions.csv:138`](../decisions/decisions.csv), [`decisions/decisions.csv:139`](../decisions/decisions.csv)
10. **The PEEK stage connector (RISK-314, REQ-913).** The stage's PEEK connector (rated 250 C, with a glass
    transition from 143 C) reaches 110 C at a 950 C set point and 144 C with the heater at 1200 C (run 1).
    Proposed (DEC-334): two turns of the cooling coil on the stage arm at 40 and 48 mm (about 0.5 m more of the
    G50 tube), which give 85 and 111 C, add 12 to 24 W to the coil and move the substrate and heater power by
    under 1 %. The other options are a radiation shield between the stage plate and the connector, or a
    ceramic-bodied connector (no price yet for either). Every other seal stays at least 150 K inside its
    rating, coil or no coil, and the gate valve's actuator 30 K. **Sterling.** Records: [`requirements/risks.csv:18`](../requirements/risks.csv),
    [`decisions/decisions.csv:140`](../decisions/decisions.csv)
11. **Gas switching at the substrate (REQ-304).** REQ-304 asks for a 10 to 90 % composition step in 5 s
    (agent-proposed, from a 2 s plug-flow transit). In the CFD (run 2) a feed step reaches the cell 7.1 s after
    the mass flow controllers at 1200 sccm, then rises at the coupon 10 % at 0.2 s, 50 % at 27 s and 90 % at
    134 s, because the heater's plume stirs the 1.9 L cell (77 s of flow) like a tank. Options:
    - deliver the feed onto the coupon (the tube end or a nozzle a few millimeters above it), switch run and
      vent at the cell, and fill the gas volume around the stage (not modeled; no price yet);
    - run below about 100 Torr, where the plume stops stirring the cell (a scaling argument, not simulated);
      the pressure regime is POC-301's to test;
    - relax REQ-304 to the step the science questions need (SQ-32, SQ-03, SQ-02), if slower steps answer them.

    **Rob** (the step the science needs) and **Sterling** (the hardware). Records: [`requirements/requirements.yaml:288`](../requirements/requirements.yaml)
12. **The growth bench's stiffness and the camera's mount (REQ-951, REQ-401, IF-20).** As designed, the bench's
    first mode is 4.0 Hz, a 150 N push moves the substrate 2.08 mm, a 500 N robot collision pinches the quartz
    tube, the bench tips at 0.28 g or a 432 N push (RISK-926), and floor vibration moves the camera's view of
    the substrate by 9.6 um RMS on an upper floor (structural, run 4). Proposed (DEC-957): four diagonals,
    floor anchors, knee braces on the gas panel, 30 x 60 rails under the cell stands, and the camera on a 1 in.
    post carried by the cell stands on a bracket whose first mode is 55 Hz or more. That gives 14.2 Hz,
    0.15 mm, 0.31 mm and 0.58 um (0.073 um on a slab; on an upper floor that misses REQ-405's 0.5 um, while the unbraced bench with the cell-carried post gives 0.27 um). Bracing without moving the camera makes the image
    worse (15 um). The cross-check ([`xcheck-thermal-flow-power`](../simulation/integration/xcheck-thermal-flow-power/README.md), item 3) adds the stage's own thermal growth, which run 4 did not load:
    7.7 to 8.8 um during a 10 min growth, four times REQ-401's noise, so the height must be read against the
    coupon's top edge or the carrier in every frame (not a reference on the cell), or growth starts after the
    stack settles. A slab-on-grade room (VC-D) lowers every vibration number about eight times (IF-08). Cost:
    shop parts, not yet in the growth BOM. **Sterling**, with the room (item 5). Records: [`requirements/requirements.yaml:1753`](../requirements/requirements.yaml),
    [`requirements/risks.csv:95`](../requirements/risks.csv), [`decisions/decisions.csv:150`](../decisions/decisions.csv)
13. **The stage heater's supply (G84).** The stage model needs 12.9 A at 9.6 V (124 W DC) to hold a 750 C
    substrate in the growth gas and 15.9 A for 900 C in He/H2; the 20 V 10 A supply in the BOM stalls at
    480 C on the REQ-310 recipe (run 5). Run 1's heater powers are in the same range (124 W at a 950 C set
    point, about 190 W for a 950 C substrate), but both leave out the heat the stage loses to the flowing gas,
    which run 2's CFD resolves: with it, about 208 W and 16.5 A for a 750 C substrate and 317 W and 18.1 A at
    17.6 V for 950 C (cross-check, [`xcheck-thermal-flow-power`](../simulation/integration/xcheck-thermal-flow-power/README.md), item 2; a hand calculation). Proposed (DEC-328): a 20 V 20 A unit of the
    same family (400 W, about 5.0 A at 100 VAC), which still holds with 10 % current margin at 950 C; the fully
    specified part, price and lead time are still to find. Whether the button's element takes about 18 A in
    1 atm of hydrogen is HeatWave's to say (question 3 of the unsent
    [`outreach/growth/heatwave-102746-stage-heater.txt`](../outreach/growth/heatwave-102746-stage-heater.txt)),
    and POC-302 measures it. **Sterling.** Records: [`decisions/decisions.csv:134`](../decisions/decisions.csv), [`design/growth/bom.csv`](../design/growth/bom.csv)
14. **Load-cell ranges for dense forests (REQ-505).** The 1 N and 10 N cells cover buckling onset for flat
    punches up to 1 mm on soft and LPCVD forests and up to 0.5 mm on floating-catalyst forests (forest
    mechanics, run 6). Compressing a dense floating-catalyst forest to 80 % strain takes 37 to 70 N on a
    1.5 mm pillar, and a 2 mm punch on it takes 5 to 23 N, so 10 N does not reach 80 % strain on dense forests
    wider than about 0.6 mm; at 1 N the 2 mm punch reaches only 0.32 MPa (run 10). With a punch chosen per
    forest, 20 of 22 measured forests stay within 1 N in situ (run 9). The cells' own stiffness is not on the
    maker's page (a question in [`design/mechanical/vendor-questions.md`](../design/mechanical/vendor-questions.md)),
    and it is below the stiffest contacts, so displacement must be read at the punch (RISK-525). Options
    (DEC-526):
    - keep 1 N and 10 N and limit dense specimens to about 0.6 mm wide or 50 % strain: no cost;
    - add a 100 N cell at the at-line station (no price yet);
    - a punch-selection rule per forest (REQ-504): no hardware;
    - a second cell of about 10 N in situ for the 1 and 2 mm punches (no price yet).

    The cross-check ([`xcheck-forest-growth-md`](../simulation/integration/xcheck-forest-growth-md/README.md), items 2 and 5 to 7) moves three numbers: with the flat-punch constraint factor of 1.15
    to 1.41 the coverage is 18 to 20 of 22; Yaglioglu 2012's dense forest needs 9 to 11 N at onset on the 1 mm
    punch, so for such forests 10 N runs out at 1 mm; and BYU-like soft forests need the 1 mm punch in situ at
    750 C. The 0.1 to 0.5 mm punches REQ-504 lists have no BOM line.

    **Rob** (which forests need 80 %) and **Sterling**. Records: [`requirements/requirements.yaml:829`](../requirements/requirements.yaml), [`requirements/risks.csv:48`](../requirements/risks.csv), [`decisions/decisions.csv:143`](../decisions/decisions.csv)
15. **What REQ-404's 10 ug is for (in-situ mass).** The termination models (run 9) separate all six
    termination hypotheses with mass noise up to about 13 % of the final areal mass per 10 s sample: about
    390 ug on 1 cm2 for a 1 mm, 0.03 g/cm3 forest grown in 40 min, but about 13 ug for a 100 um, 0.01 g/cm3
    forest. So 10 ug has a margin of about 40 on millimeter forests of that density and about 1 on thin sparse
    ones. But BYU's forests are 4 to 18 kg/m3, not 30 (cross-check, [`xcheck-forest-growth-md`](../simulation/integration/xcheck-forest-growth-md/README.md), item 1): on them the margin is 1.6 to
    3.5 for a 300 um forest and 6.9 to 30 for a 1.3 mm one, and a 10 s sample during growth gains 3.7 to 23 ug
    on 1 cm2, a signal-to-noise ratio of 0.4 to 2.3, so growth curves come from fits over many samples, a larger
    substrate or the optical height. On Bedewy
    2011's cold-wall forest the last 50 to 100 s before the plateau add only 4.5 to 7.7 ug per 10 s, and
    thermobalances shift 0.1 to 1.8 mg when the gas or flow changes (run 10). Options:
    - keep 10 ug absolute and state the conditions (constant total flow and composition, tared at full flow,
      blank run subtracted), with POC-IS-02 measuring the ethylene-switch transient;
    - state the noise relative to the forest's areal mass (13 % per 10 s), which relaxes it for tall forests
      and tightens it for thin ones.

    Infiltration needs range more than noise (REQ-407, +/-500 mg). **Rob.** Records: [`requirements/requirements.yaml:633`](../requirements/requirements.yaml), [`requirements/requirements.yaml:719`](../requirements/requirements.yaml)
16. **The REQ-310 cycle and the cell's volume.** With the purge-out of six volumes of IF-12's 2.92 L at
    1000 sccm Ar and cooling to 50 C for the robot, a run takes 41.9 min (P95 45.9 min; 10.5 % of samples
    over 45 min; run 5), 40.7 min with the cool and purge-out at 2000 sccm, and 48.7 min with a 4.31 L cell.
    The records give the cell six volumes, from 1.2 to 4.31 L (IF-12 lists them with their uses), and the stage's heat
    capacity (20 to 35 J/K, agent-proposed) decides most of the cycle (rank correlation +0.80). The cross-check
    ([`xcheck-thermal-flow-power`](../simulation/integration/xcheck-thermal-flow-power/README.md), items 1, 6 and 7) finds that capacity too small: run 5's lump leaves out the plate and posts (52 J/K
    more), and with run 1's cool-down a run takes 71.4 min with the robot picking at 50 C and 51.8 min at 100 C;
    45 min needs a pick at about 129 C. Run 1 leaves out natural convection in Ar, which would have to make the
    cool-down 2.5 times faster to save a 50 C pick; a heater-off cool-down in POC-302 settles it. The recipe file
    itself still has a 20 C/min ramp and a 15 min growth (89.4 min in the cell); REQ-310 rests on sizing S8's
    faster steps, so the recipe should move to them. Of the cell volumes, REQ-306's 1.2 L and the envelope's 1.66 L should move
    to 2.92 L (IF-12), and runs 1 to 3 assume 1 atm while the BOM vents the cell at the room's 88 kPa (the
    pressure valve G46 is at quantity 0). So REQ-310 is not met as designed (RISK-315). Options: pick hot (about
    130 C, with fingers and a carrier rated for it), cool the stage actively (a gas jet, a lighter carrier, cooled
    posts), or relax REQ-310; the flow for the cool and purge-out (DEC-329): 1000 sccm Ar as in the recipe; 2000 sccm (G26's full scale); pump and
    backfill (REQ-306), which matter less once cooling sets the step. The gripper's pick temperature is
    question 91. **Rob and Sterling.** Records:
    [`requirements/requirements.yaml:422`](../requirements/requirements.yaml), [`decisions/decisions.csv:135`](../decisions/decisions.csv), [`docs/interfaces.md`](interfaces.md) (IF-12)
17. **CO from the O2 mix (IF-14, RISK-925).** With ethylene in the same stream, most of the dosed O2 becomes CO,
    not water, above about 750 C: 39 to 77 % leaves as CO and 28 to 35 % as water, tens to about 1,500 ppm of
    CO at 25 to 1000 ppm O2 (Cantera, run 3). So the recipe's water dose is not what reaches the forest, and CO
    belongs in the hazard review. Options:
    - burn the O2 in H2 before the ethylene joins (a separate premix path; not drawn, no price yet);
    - dose water directly (REQ-305; a source not chosen, no price yet);
    - with either, measure water and CO after the preheater (REQ-314), and a CO monitor at the instrument if
      EHS asks for one.

    **Sterling**, and BYU EHS for the monitor. Records: [`requirements/risks.csv:94`](../requirements/risks.csv), [`requirements/requirements.yaml:314`](../requirements/requirements.yaml), [`requirements/requirements.yaml:534`](../requirements/requirements.yaml)

## 8. Open questions for Rob and Brian

Collected from every subsystem document after the merge and de-duplicated. Each item says who
answers and where it was raised (`path:line` at the integration commit). Nothing here has been sent;
the drafts for Rob, Brian and BYU offices are under [`outreach/`](../outreach/).

Needed first, by the dates in [`proposal/timeline.md`](../proposal/timeline.md):

| By | Questions below |
|---|---|
| Fri Dec 11 | 48 (co-PIs and senior personnel), 49 (instrument manager) |
| Mon Dec 14 | 53 (research security training and SciENcv, each senior person) |
| Wed Dec 16 | 1 (science questions accepted, gate G0), 30 (concept and bought-versus-built split) |
| Fri Dec 18 | 34 (go or no-go), 33 and 35 (request size, managing unit); 29's base-or-arm half was decided on 2026-12-12 (mobile base, DEC-711) |
| Wed Dec 23 (first full draft) | 44 (Instrument Location line), 45 (BYU's commitment to the building work, before routing) |

### Science scope

1. Which of SQ-01 to SQ-08, SQ-31 to SQ-35, SQ-51 to SQ-55 and SQ-71 to SQ-73 (all 21 are still proposed) do you accept, reword or reject as questions only this instrument can answer, not a commercial CVD system, and in what order (DEC-176)? **Rob** (Brian is also asked about SQ-51 to SQ-55). Sources: [`meetings/2026-12-08-davis-jensen-debrief/actions.md:31`](../meetings/2026-12-08-davis-jensen-debrief/actions.md), [`requirements/questions.yaml:6`](../requirements/questions.yaml), [`outreach/mechanical/rob-brian-poc-samples-and-instruments.txt:16`](../outreach/mechanical/rob-brian-poc-samples-and-instruments.txt)
2. Do you accept or reject the simulation plan's candidate questions Q-S1 to Q-S5, each to be tied to an SQ or dropped? **Rob.** Source: [`simulation/plan.md:69`](../simulation/plan.md)
3. Which forests and chemistry come first (multiwall forests from Fe on Al2O3 with ethylene, water-assisted single-wall forests, or both), and what heights, densities, recipes and temperatures does your group grow now? **Rob.** Sources: [`science/questions.md:541`](../science/questions.md), [`simulation/plan.md:348`](../simulation/plan.md), [`design/in-situ/options.md:359`](../design/in-situ/options.md)
4. Is in-situ density (porosity) per layer what you meant, or is weighing the whole forest after growth precise enough, and what range and depth resolution matter (this decides whether in-situ mass, OPT-2, is worth its risk)? **Rob.** Sources: [`meetings/2026-12-08-davis-jensen-debrief/actions.md:36`](../meetings/2026-12-08-davis-jensen-debrief/actions.md), [`design/in-situ/options.md:357`](../design/in-situ/options.md), [`science/questions.md:544`](../science/questions.md)
5. Does carbon infiltration (SQ-07, SQ-34) belong in this instrument or in your existing furnace, and are infiltrated forests as microfabrication templates in scope (which decides whether the proposal claims the microsystem line)? **Rob.** Sources: [`science/questions.md:549`](../science/questions.md), [`design/growth/README.md:244`](../design/growth/README.md), [`proposal/national-priorities.md:313`](../proposal/national-priorities.md)
6. Is growth under load (SQ-05) still worth building for this proposal given Dee et al. 2019, or is it a later extension, and should SQ-51 stay a question or become a capability? **Rob.** Sources: [`science/questions.md:553`](../science/questions.md), [`decisions/decisions.csv:8`](../decisions/decisions.csv), [`requirements/questions.yaml:795`](../requirements/questions.yaml)
7. Which mechanical test comes first (flat punch, cyclic loading or bending on foil), under which condition (at growth temperature, after inert cooling or after air exposure), and which reading answers the science (modulus, buckling onset, recovery, damping, adhesion or rate dependence)? **Rob and Brian** (Brian on punch shapes). Sources: [`science/questions.md:551`](../science/questions.md), [`meetings/2026-12-08-davis-jensen-debrief/actions.md:38`](../meetings/2026-12-08-davis-jensen-debrief/actions.md), [`design/mechanical/literature/review.md:294`](../design/mechanical/literature/review.md)
8. Which growth variables need autonomous control, which decisions inside a run matter (they set DEC-806's declared keys and its 10 s number), and what should a campaign optimize? **Rob.** Sources: [`meetings/2026-12-08-davis-jensen-debrief/actions.md:44`](../meetings/2026-12-08-davis-jensen-debrief/actions.md), [`design/autonomy.md:308`](../design/autonomy.md), [`design/autonomy.md:311`](../design/autonomy.md)
9. Which of the capabilities K1 to K4 carries the science (measuring a forest while it grows, testing it in the growth environment, bending and cyclic tests on foil, or closed-loop campaigns)? **Rob.** Sources: [`vendors/landscape.md:429`](../vendors/landscape.md), [`vendors/landscape.md:79`](../vendors/landscape.md)
10. **Raman decided by Rob on 2027-01-01 (DEC-424): not in the base instrument**; reflectance and mass stay open. The question as asked: Which in-situ measurements beyond height are worth a stream (in-situ Raman for G/D, OPT-5, option C22 at $20,000 to $60,000; reflectance; mass), or is ex-situ Raman after the run enough? **Rob.** *Issue 84 proposes, for option C: Raman after growth at a station beside the load lock for every forest (G/D up the forest's side in about 1.3 min, which serves REQ-311), and the in-situ head designed in now but bought only if a heated-forest test reads G/D to ±10 % in 60 s or less. The model gives about 1.8 min for ±5 % in the middle case, and 1 s to 12 h across the published constants ([`design/in-situ/raman-c/README.md`](../design/in-situ/raman-c/README.md), DEC-420). For Rob: is the growth front's D/G during a run worth about $15k to $25k more, for SQ-01, SQ-03 and SQ-32?* Sources: [`design/in-situ/options.md:363`](../design/in-situ/options.md), [`design/autonomy.md:315`](../design/autonomy.md), [`bom/cost.md:56`](../bom/cost.md)
11. **Settled on 2026-12-31 (DEC-717): the instrument uses a mobile manipulator** ("We're aligned on using a mobile manipulator," Sterling). Still open: which of SQ-71 to SQ-73 the proposal leads with, that is, what the arm and base let the instrument do that it could not do otherwise. **Rob.** Sources: [`design/robotics/README.md:238`](../design/robotics/README.md), [`meetings/2026-12-08-davis-jensen-debrief/actions.md:49`](../meetings/2026-12-08-davis-jensen-debrief/actions.md)
12. How many grown and tested forests does the science need, and over what time (sizing S8 allows about 41 runs a day if the robot keeps up, but the simulation wave's cross-check gives 51.8 to 71.4 min a run, 20 to 28 a day, unless the robot picks the carrier hot: section 7a item 16; and the proposal needs a runs-per-year number)? **Rob** (the runs-per-year number with Sterling). Sources: [`design/autonomy.md:313`](../design/autonomy.md), [`design/growth/README.md:249`](../design/growth/README.md), [`proposal/national-priorities.md:183`](../proposal/national-priorities.md)
13. How sharp is the growth window in your furnace (does height fall off gradually or drop suddenly away from a good recipe), and is the POC-A06 model fair? **Rob.** Sources: [`simulation/plan.md:365`](../simulation/plan.md), [`control/poc-plan.md:238`](../control/poc-plan.md)
14. Is a molecular dynamics aim worth it for this proposal, or only as a small later effort? **Rob.** Sources: [`simulation/plan.md:358`](../simulation/plan.md), [`meetings/2026-12-08-davis-jensen-debrief/actions.md:46`](../meetings/2026-12-08-davis-jensen-debrief/actions.md)
    Run 8 (PR 42): a ReaxFF set good enough exists only for trends ([`simulation/md/README.md`](../simulation/md/README.md)).
    The runner MD gives temperature slopes as ranges (C-H scission 0.13 eV, 95 % interval 0.05 to 0.20 eV;
    carbon stripped of all its H 0.32 eV, 0.21 to 0.50 eV; first-10-ps adsorption -0.08 eV, -0.18 to 0.00 eV),
    and 84 runs of 1 ns on ORC (about 440 core-hours) would tighten them. The mechanism question (nucleation,
    encapsulation) needs the machine-learned potentials (run 11).
15. What does AIST's automatic reactor do today, does Muroga et al. 2026 change how SQ-03 is pitched, which telecentric system did AIST use for the height curves in your 2015 Nanoscale paper, and what did NSF's Missouri forest robot (award 2026847) achieve? **Rob.** Sources: [`science/questions.md:559`](../science/questions.md), [`vendors/landscape.md:439`](../vendors/landscape.md), [`science/questions.md:564`](../science/questions.md)
16. Do you or Brian have, or know of, unpublished growth logs, in-reactor indentation or CI-CNT nanoindentation data that could seed or check the models (kept in `private/`)? **Rob and Brian.** Sources: [`science/questions.md:557`](../science/questions.md), [`design/mechanical/literature/review.md:296`](../design/mechanical/literature/review.md), [`design/mechanical/literature/review.md:298`](../design/mechanical/literature/review.md)

### Design choices

17. Hot-wall tube or cold-wall stage (DEC-301 proposes a hybrid, but the in-situ probe was drawn for a hot-wall tube's end cap), and would you trade some temperature uniformity for a viewing slot? **Rob.** *Updated by issue 84: DEC-340 proposes option C, a hot-wall tube, as the baseline, with flat windows fused into the tube instead of a slot (DEC-390); see the last section.* Sources: [`design/mechanical/README.md:292`](../design/mechanical/README.md), [`decisions/decisions.csv:14`](../decisions/decisions.csv), [`design/in-situ/options.md:365`](../design/in-situ/options.md)
18. Would you accept a used or demonstration commercial CVD core, or should the hot zone be custom from the start? **Rob.** Source: [`vendors/landscape.md:437`](../vendors/landscape.md)
19. Does low-pressure growth matter for any question, or can the two option lines (G45 at $1,200 to $2,500) stay at qty 0 and the probe stay near-atmospheric only? **Rob.** Sources: [`design/growth/README.md:248`](../design/growth/README.md), [`bom/cost.md:52`](../bom/cost.md), [`design/mechanical/README.md:300`](../design/mechanical/README.md)
20. What substrate size and how many per run (growth assumes 20 x 20 mm coupons, robotics 25 mm squares on a 60 x 30 mm carrier), and can a quartz carrier go into the hot zone (this decides interface IF-01)? **Rob.** Sources: [`design/growth/README.md:247`](../design/growth/README.md), [`design/robotics/README.md:243`](../design/robotics/README.md), [`docs/interfaces.md:82`](../docs/interfaces.md)
21. What tolerance on forest height and G/D counts as reproducing your forests (REQ-311 uses ±25 % and ±20 %), and is at least 50 % of the silicon height right for foil in POC-303? **Rob.** Sources: [`design/growth/README.md:238`](../design/growth/README.md), [`requirements/requirements.yaml:470`](../requirements/requirements.yaml), [`design/growth/poc/POC-303-foil-substrates/README.md:34`](../design/growth/poc/POC-303-foil-substrates/README.md)
22. Which BYU tools deposit your Al2O3 and Fe, is there ALD access (and whose ALD work did you see at AVS), and can catalyst be patterned on 25 and 50 um 304 foil with the same tools? **Rob.** Sources: [`design/growth/README.md:240`](../design/growth/README.md), [`design/growth/poc/POC-303-foil-substrates/README.md:42`](../design/growth/poc/POC-303-foil-substrates/README.md), [`design/mechanical/specimen-prep.md:72`](../design/mechanical/specimen-prep.md)
23. Which stainless foil (304 or 316L, 25 or 50 um), and should a reference foil run beside each sample? **Rob.** Sources: [`design/mechanical/README.md:300`](../design/mechanical/README.md), [`design/mechanical/literature/review.md:293`](../design/mechanical/literature/review.md), [`design/growth/README.md:245`](../design/growth/README.md)
24. Do you accept four-point bending (with three-point kept as a setting) instead of your three-point version, so the rollers touch only bare foil (DEC-505)? **Rob.** Sources: [`decisions/decisions.csv:35`](../decisions/decisions.csv), [`design/mechanical/specimen-prep.md:16`](../design/mechanical/specimen-prep.md)
25. Should the in-situ probe stay below about 8.7 kPa over the contact so it does not disturb growth, or perturb growth on purpose? **Rob.** Sources: [`design/mechanical/README.md:294`](../design/mechanical/README.md), [`design/mechanical/literature/review.md:286`](../design/mechanical/literature/review.md)
26. **Decided by Sterling on 2026-12-12 (DEC-524): the at-line station is the custom indenter**, loaded by the robot. The KLA G200X (M90) stays at qty 0 as a priced comparison only, not a fallback route, so section 7a's item 2 is closed. Was: custom (about $12k) or a commercial indenter ($185k to $455k in the mechanical design; $110k to $520k in public records)? Sources: [`design/mechanical/README.md:302`](../design/mechanical/README.md), [`vendors/landscape.md:432`](../vendors/landscape.md), [`decisions/decisions.csv`](../decisions/decisions.csv) (DEC-524)
27. Do you approve the mechanical module's other proposed decisions, DEC-501 to DEC-504, DEC-506 to DEC-509, DEC-511 and DEC-512 (in-situ probe plus at-line station, a probe for near-atmospheric growth only, foil reeds measured before and after growth, the force path, tips, load cell and vendors)? **Rob and Sterling.** Sources: [`decisions/decisions.csv:31`](../decisions/decisions.csv), [`decisions/decisions.csv:42`](../decisions/decisions.csv)
28. Do you approve side-view imaging (OPT-1) as the first in-situ channel (DEC-401), and a proof-of-concept test before committing to in-situ mass (DEC-402)? **Rob and Sterling** (DEC-402: Rob). Sources: [`decisions/decisions.csv:25`](../decisions/decisions.csv), [`decisions/decisions.csv:26`](../decisions/decisions.csv), [`meetings/2026-12-08-davis-jensen-debrief/actions.md:35`](../meetings/2026-12-08-davis-jensen-debrief/actions.md)
29. **Decided by Sterling on 2026-12-12 (DEC-711): a mobile base**, a UR12e-1300 on a MiR250 with an auto-charging parking spot (MiR Charge 48V); the fixed arm is no longer the fallback. Reaffirmed on 2026-12-31 (DEC-717): Rob and Sterling are aligned on a mobile manipulator; the arm and base models stay agent-proposed. The robot cell built on that decision, with its consumables, collision checks and MuJoCo runs, is [`design/robotics/cell/`](../design/robotics/cell/README.md); its four sequences pass an exact collision check of every 10 ms sample and a MuJoCo run, and four agent-proposed decisions there wait for Sterling (DEC-712 to DEC-715: hub transfers, the at-line dock 250 mm back, a load shuttle under the at-line seat for IF-17, the exit door swinging out). Still open: should the robot also carry samples to outside instruments such as an SEM or a Raman? That changes the route and the battery budget. **Rob and Sterling.** Sources: [`design/robotics/README.md:251`](../design/robotics/README.md), [`decisions/decisions.csv`](../decisions/decisions.csv) (DEC-711)
30. Do you approve the concept and the bought-versus-built split per subsystem, which carries the development case (due Wed Dec 16)? **Rob and Sterling.** Source: [`proposal/timeline.md:129`](../proposal/timeline.md)
31. Which options close the 13 open interfaces (of 18), in particular IF-07? IF-07 is the cell's single top port, claimed by the probe, the balance and the Raman probe, and it decides whether SQ-05 and SQ-01 and SQ-02 can run in one cell. **Rob and Sterling.** Also IF-17, found by the animation: the at-line station's parked punch sits over its seat, where the robot places from above. Sources: [`docs/interfaces.md:16`](../docs/interfaces.md), [`docs/interfaces.md:120`](../docs/interfaces.md), [`docs/interfaces.md:172`](../docs/interfaces.md)
32. Does your group already use a data format or an electronic lab notebook that runs should land in? **Rob.** Sources: [`design/autonomy.md:316`](../design/autonomy.md), [`control/data-format.md:182`](../control/data-format.md)

### Budget and proposal

33. Should the request be above or below $1.4 million (DEC-955)? The request comes to $932,371 to $1,347,505 at baseline, $944,371 to $1,392,505 with in-situ mass (the science case) and $936,390 to $1,365,313 with the hot-wall tube (option C) and the shared load lock, all with the sputter module for the iron and the bench balance and without Raman (roll-up of 2027-01-01 after issue 119's shared lock); only the commercial indenter route ($1,129,371 to $1,847,505) crosses the line. Personnel rates are placeholders. **Rob.** Sources: [`proposal/solicitation.md:322`](../proposal/solicitation.md), [`bom/cost.md:216`](../bom/cost.md), [`bom/cost.md:217`](../bom/cost.md)
34. Go or no-go for the January window on Fri Dec 18 (its conditions are in section 5), with Oct 18 to Nov 19, 2027 as the fallback? **Rob.** Sources: [`proposal/timeline.md:131`](../proposal/timeline.md), [`decisions/decisions.csv:13`](../decisions/decisions.csv)
35. Which managing unit or units in Research.gov: Materials Research (MPS), Civil, Mechanical and Manufacturing Innovation (ENG), or both? **Rob.** Source: [`proposal/solicitation.md:324`](../proposal/solicitation.md)
36. What cost target should each subsystem get from the MRI budget (none is set; baseline parts total $246,472 to $367,625)? **Rob and Sterling.** Sources: [`design/growth/dfx-review.md:119`](../design/growth/dfx-review.md), [`design/mechanical/dfx-review.md:109`](../design/mechanical/dfx-review.md), [`bom/cost.md:7`](../bom/cost.md)
37. Which candidate closed-loop reasons in the national-priorities mapping (section 3.1) hold for the questions you accept? **Rob and Sterling.** Source: [`proposal/national-priorities.md:543`](../proposal/national-priorities.md)
38. Is 25 % of time for outside users right (higher if the request exceeds $1.4 million), could a BYU recharge center host user fees, and which colleges, companies or outside groups should be approached for remote recipes (REQ-105)? **Rob and Sterling.** Sources: [`proposal/shared-use-plan.md:139`](../proposal/shared-use-plan.md), [`proposal/shared-use-plan.md:142`](../proposal/shared-use-plan.md), [`design/autonomy.md:322`](../design/autonomy.md)
39. Will you or Sterling attend an MRI town hall (December 9 or 10) or write to the MRI program to ask whether the integrated instrument counts as development? **Rob and Sterling.** Sources: [`proposal/solicitation.md:331`](../proposal/solicitation.md), [`proposal/timeline.md:123`](../proposal/timeline.md), [`outreach/mri-town-hall-questions.md:3`](../outreach/mri-town-hall-questions.md)
40. Should the proposal name Claude or describe the agent generically, and should the Project Description say how generative AI was used to prepare it? **Rob and Sterling.** Sources: [`design/autonomy.md:320`](../design/autonomy.md), [`proposal/solicitation.md:334`](../proposal/solicitation.md), [`proposal/solicitation.md:185`](../proposal/solicitation.md)
41. Do the vendor reply dates (December 22, January 8; DEC-906) fit BYU's internal routing deadline, and should purchasing plan on duty-free entry for a foreign indenter head or Raman system? **Rob.** Sources: [`vendors/landscape.md:445`](../vendors/landscape.md), [`vendors/landscape.md:444`](../vendors/landscape.md), [`decisions/decisions.csv:68`](../decisions/decisions.csv)
42. Which licenses apply to the release (REQ-107, with BYU's technology transfer office), where do released runs go (Zenodo, Materials Data Facility, NOMAD), and when may your group's real records become public? **Rob and Sterling.** Sources: [`proposal/national-priorities.md:547`](../proposal/national-priorities.md), [`control/data-format.md:189`](../control/data-format.md), [`control/data-format.md:176`](../control/data-format.md)
43. Does your group have an ORC account and allocation, and is HPC time charged (the first round is about 8,000 core-hours)? **Rob.** Sources: [`simulation/plan.md:360`](../simulation/plan.md), [`simulation/plan.md:340`](../simulation/plan.md)

### Facility and safety

44. Which building and room go on the Instrument Location line, given that a room which cannot take 600 cfm of exhaust is a weak proposal? **Rob.** Sources: [`proposal/solicitation.md:159`](../proposal/solicitation.md), [`design/safety/README.md:325`](../design/safety/README.md), [`facility/requirements.md:30`](../facility/requirements.md)
45. Will BYU cover the building work (exhaust, circuits, gas cabinet installation), stated in words only, with Physical Facilities' estimate and the department's commitment before routing (DEC-980, RISK-952)? **Rob** (with BYU). Sources: [`decisions/decisions.csv:82`](../decisions/decisions.csv), [`requirements/risks.csv:85`](../requirements/risks.csv), [`design/safety/README.md:113`](../design/safety/README.md)
46. Gas inventory option B (small cylinders swapped every two weeks) or C (a hydrogen generator, $15,000 to $28,000)? And does BYU have a campus gas supplier contract, gas cabinets or detection, and an EHS contact for hydrogen and ethylene? **Rob** (with BYU EHS). Sources: [`design/safety/README.md:322`](../design/safety/README.md), [`decisions/decisions.csv:72`](../decisions/decisions.csv), [`vendors/landscape.md:442`](../vendors/landscape.md)
47. Should the proposal promise unattended or overnight runs before EHS agrees (RISK-953), should EHS be asked now, and who is present in attended mode? **Rob and Sterling.** Sources: [`design/safety/README.md:324`](../design/safety/README.md), [`proposal/shared-use-plan.md:145`](../proposal/shared-use-plan.md), [`design/autonomy.md:318`](../design/autonomy.md)

### People and collaborators

48. Who are the co-PIs and senior personnel (Sterling, Brian Jensen, others), to be named by Fri Dec 11? **Rob.** Sources: [`proposal/solicitation.md:326`](../proposal/solicitation.md), [`proposal/timeline.md:126`](../proposal/timeline.md)
49. Who is the instrument manager who keeps self-tests and training current, and is the position in the development budget (RISK-956)? **Rob and Sterling.** Sources: [`proposal/solicitation.md:329`](../proposal/solicitation.md), [`proposal/shared-use-plan.md:141`](../proposal/shared-use-plan.md), [`design/safety/README.md:326`](../design/safety/README.md)
50. Who in your group runs POC-301, POC-501 to POC-503, POC-901 and POC-903, with Brian on POC-501's indentation? **Rob** (Brian for POC-501). Sources: [`design/growth/poc/POC-301-decoupled-growth/README.md:7`](../design/growth/poc/POC-301-decoupled-growth/README.md), [`design/mechanical/poc/POC-501-indent-existing-forests/plan.md:7`](../design/mechanical/poc/POC-501-indent-existing-forests/plan.md), [`design/safety/poc-plan.md:31`](../design/safety/poc-plan.md)
51. Should the proposal ask Don Futaba's group or AFRL for a development-partner letter, and Matthew Maschmann's group or the Hart group about their codes? And who makes Benji [Maruyama] aware of the project? **Rob.** Sources: [`science/questions.md:561`](../science/questions.md), [`simulation/plan.md:362`](../simulation/plan.md), [`meetings/2026-12-08-davis-jensen-debrief/actions.md:24`](../meetings/2026-12-08-davis-jensen-debrief/actions.md)
52. Who counts as early-career faculty on the team, and how many students per semester? **Rob and Sterling.** Sources: [`proposal/national-priorities.md:545`](../proposal/national-priorities.md), [`worklog.md:107`](../worklog.md)
53. Does any PI or co-PI have an NSF award that ended in the past five years? And has each senior person confirmed research security training within 12 months and SciENcv access by Mon Dec 14? **Rob and Brian** (each senior person). Sources: [`proposal/solicitation.md:163`](../proposal/solicitation.md), [`proposal/timeline.md:127`](../proposal/timeline.md)
54. Who handles vendor interactions (specifications, 3D dimensions and measurements)? **Rob and Sterling.** Sources: [`meetings/2026-12-08-davis-jensen-debrief/actions.md:48`](../meetings/2026-12-08-davis-jensen-debrief/actions.md), [`meetings/2026-12-08-davis-jensen-debrief/actions.md:21`](../meetings/2026-12-08-davis-jensen-debrief/actions.md)

### Other

55. Can POC-301 and POC-303 run in your furnace in December and January, and is there a second or two-zone furnace? Does your current CVD setup have, or could it take, a side window level with the substrate? **Rob.** Sources: [`design/growth/README.md:242`](../design/growth/README.md), [`design/in-situ/options.md:368`](../design/in-situ/options.md), [`control/poc-plan.md:116`](../control/poc-plan.md)
56. Is there a BYU nanoindenter or low-force tester that you or Brian use for POC-501 in December? Is there a TGA or hang-down microbalance that allows a reactive gas for POC-IS-02? **Rob and Brian.** Sources: [`outreach/mechanical/rob-brian-poc-samples-and-instruments.txt:12`](../outreach/mechanical/rob-brian-poc-samples-and-instruments.txt), [`design/mechanical/README.md:301`](../design/mechanical/README.md), [`design/in-situ/options.md:367`](../design/in-situ/options.md)
57. Do you have forests about 0.2 to 2 mm tall from two growth conditions, plus some infiltrated ones? Could a few forests be grown on 25 and 50 um stainless foil next to a silicon chip? **Rob and Brian.** Sources: [`outreach/mechanical/rob-brian-poc-samples-and-instruments.txt:13`](../outreach/mechanical/rob-brian-poc-samples-and-instruments.txt), [`outreach/mechanical/rob-brian-poc-samples-and-instruments.txt:14`](../outreach/mechanical/rob-brian-poc-samples-and-instruments.txt), [`design/mechanical/README.md:296`](../design/mechanical/README.md)
58. Will you set the agent-proposed numbers in 73 of the 89 requirements, starting with REQ-101 to REQ-107, and record any REQ-101 exception as a DEC row (for example a nanoindenter with no interface)? **Rob and Sterling.** Sources: [`requirements/requirements.yaml:9`](../requirements/requirements.yaml), [`requirements/trace.md:29`](../requirements/trace.md), [`requirements/requirements.yaml:38`](../requirements/requirements.yaml)
59. Will you or Sterling accept the agent-proposed POC pass criteria and approve the operating envelope's process limits before any hardware use? **Rob and Sterling.** Sources: [`design/growth/poc/README.md:4`](../design/growth/poc/README.md), [`design/mechanical/poc/README.md:6`](../design/mechanical/poc/README.md), [`control/envelope.yaml:9`](../control/envelope.yaml)
60. Will you review the decision log? Of its 87 rows, only DEC-901 carries a person's approval (Sterling's) and 20 wait on Rob by name; 54 are plain agent-proposed, for example DEC-301 to DEC-311 (growth) and DEC-801 to DEC-807 (autonomy). **Rob and Sterling.** Sources: [`decisions/decisions.csv:14`](../decisions/decisions.csv), [`design/growth/README.md:4`](../design/growth/README.md)

### Added at the integration pass of the fidelity runs (2026-12-10)

Raised by the eleven fidelity runs and not already above. Low-pressure growth (options G45 and G46) is
question 19, the commercial indenter is question 26, and the seven conflicts are in section 7a.

61. Vaisala publishes no DMT153 price (G44's range starts from the discontinued DMT152's $2,767): should the quote request ask for one? **Sterling.** Source: [`design/growth/bom.csv:84`](../design/growth/bom.csv)
62. If low-pressure growth stays in (question 19), would MKS confirm that the 248D valve (G46) works downstream of the cell? MKS's own page classes the 0248D-10000SV as an upstream flow control valve. **Sterling** (to ask MKS; no draft yet). Sources: [`cad/library/mks-instruments/0248D-10000SV/part.yaml:6`](../cad/library/mks-instruments/0248D-10000SV/part.yaml), [`design/growth/bom.csv:83`](../design/growth/bom.csv)
63. The convection gauge (G43, KJL275808) comes without a power supply and takes 24 V from the controls supply (G82, 6.25 A): does the control layer's power budget allow it? **Sterling** (control layer). Sources: [`design/growth/bom.csv:81`](../design/growth/bom.csv), [`design/growth/bom.csv:138`](../design/growth/bom.csv)
64. Does the MTI furnace's nameplate (MTI lists 120 VAC, 20 A, 1.2 kW) match the 20 A furnace breaker (G80c) and REQ-932's circuit? Check it when the furnace arrives. **Sterling** (with BYU's electrical review). Sources: [`design/growth/bom.csv:129`](../design/growth/bom.csv), [`requirements/requirements.yaml:1649`](../requirements/requirements.yaml)
65. Do the stage-heater supply's rear-panel enable (Z20-10-U, G84) and the two AC-side contactors per heater (G85) together meet the interlock design? **Sterling** (safety and control). Sources: [`design/growth/bom.csv:140`](../design/growth/bom.csv), [`design/growth/bom.csv:141`](../design/growth/bom.csv)
66. Do you accept DEC-326? With the real MTI furnace in place (it stands 67 mm further toward +X than its stand-in), a standard 9/16 in. combination wrench swings at least 60 deg at all 80 gas-tube nuts, so the stubby wrench of DEC-318 is no longer needed (both agent-proposed). **Sterling.** Sources: [`decisions/decisions.csv:126`](../decisions/decisions.csv), [`design/growth/cad/out/gas_wrench_access.csv`](../design/growth/cad/out/gas_wrench_access.csv)
67. Where do the clean dry air (60 to 100 psig) for the gas valves' actuators and their six pilot solenoids (G76, no part number yet) come from? **Sterling** (with the control layer). Source: [`design/growth/bom.csv:119`](../design/growth/bom.csv)
68. Where do the inlet KF25 tee's branch (assumed at x = -777 mm, pointing down) and the vent stub (M6, a field run to the exhaust) actually go? The preheater and exhaust layouts should confirm both. **Sterling.** Sources: [`design/growth/cad/groups/gas.py:51`](../design/growth/cad/groups/gas.py), [`design/growth/cad/groups/gas.py:281`](../design/growth/cad/groups/gas.py)
69. `growth_module.step` grew to 68 MB, over GitHub's 50 MB warning. The integration pass commits it gzipped (`growth_module.step.gz`, 10.9 MB) and ignores the raw file, but the 68 MB version is in a606320's history: squash-merge this PR (main then never holds it), or move the STEP to a release asset? **Sterling.** Sources: [`worklog.md:117`](../worklog.md), [`design/growth/cad/out/.gitignore`](../design/growth/cad/out/.gitignore)
70. The TQ25D1000 tube's OD is 25 +/- 0.5 mm: will the tube seal (G14, QF40XVC100) seal across 24.5 to 25.5 mm, or does the cell need a coupling made for that range? **Sterling** (ask Lesker with the quote, or POC-304's leak check). Sources: [`cad/library/mti/TQ25D1000/part.yaml:54`](../cad/library/mti/TQ25D1000/part.yaml), [`design/growth/bom.csv:6`](../design/growth/bom.csv)
71. Is an unlisted gas cabinet acceptable? The Matheson 1179F (SF22) claims no UL or FM listing, its page does not say the access ports close themselves (IFC 5003.8.6), and it needs 450 scfm of exhaust (DEC-981). **BYU EHS**, asked through Sterling (question 12 of the unsent EHS draft). Sources: [`cad/library/matheson/1179F/part.yaml:57`](../cad/library/matheson/1179F/part.yaml), [`decisions/decisions.csv:121`](../decisions/decisions.csv)
72. Three safety lines are still open: SF32's McMaster 71695K14 came from a search-result copy of McMaster's table and needs confirming on its page, SF35 (the Labconco base stand) is by quote, and E828 (the battery tray) has no drawing. Who confirms, quotes and draws them? **Sterling.** Sources: [`design/safety/bom.csv:35`](../design/safety/bom.csv), [`design/safety/bom.csv:38`](../design/safety/bom.csv), [`control/bom-control.csv:29`](../control/bom-control.csv)
73. Would MiR share the MiR250's center-of-gravity chart (not public)? The tip-over check uses DFKI's wheel geometry and an estimate of the module instead. **Sterling** (to ask MiR; no draft yet). Source: [`design/robotics/out/checks.md:161`](../design/robotics/out/checks.md)
74. Do Robotiq's terms, which forbid redistributing its STEP files, cover renders? If so, the unlisted clip `UAZUd5hCEa8` (its right half rendered from Robotiq's STEP) should be deleted by hand, since the upload token cannot delete. **Sterling.** Source: [`worklog.md:91`](../worklog.md)
75. KLA's public G200X brochure carries a "KLA Confidential | Need-to-Know Only" footer on every page. Is citing it for specifications acceptable, or should the proposal cite only KLA's product page? **Sterling.** Source: [`cad/library/kla/G200X/part.yaml:45`](../cad/library/kla/G200X/part.yaml)
76. The upload token cannot edit playlists: will you add the fidelity runs' unlisted clips to "Autonomous CNT growth instrument: design progression" by hand? Their IDs are in the 2026-12-10 entries of the work log; add the earlier rev A room clip `akDC7QfWnTM` and the integration pass's `8zQ6chgDsF0` too, and leave out `wuyqzIKba0g` (made before the camera was corrected). **Sterling.** Sources: [`worklog.md:46`](../worklog.md), [`worklog.md:130`](../worklog.md)
77. Will you send the new vendor drafts: HeatWave and Accu-Glass on the stage heater, TA on the DMA 850's automation, the two added Netzsch questions, and the KLA draft with the G200X questions merged in? Nothing has been sent. **Sterling.** Sources: [`outreach/growth/README.md:1`](../outreach/growth/README.md), [`outreach/mechanical/ta-dma850-automation.txt:1`](../outreach/mechanical/ta-dma850-automation.txt), [`outreach/vendors/13-kla-nano-indenter.txt:1`](../outreach/vendors/13-kla-nano-indenter.txt)
78. Does REQ-306's pump and backfill (below 10 ppm O2 within 3 min) count as REQ-905's purge before any flammable valve opens? With the 4.31 L purge volume (DEC-983), a flow purge takes 19.7 min at 1 slpm, so two flow purges a run would take most of REQ-310's 45 min. **Sterling**, with BYU EHS. Sources: [`requirements/requirements.yaml:422`](../requirements/requirements.yaml), [`design/safety/out/safety_calcs.md:67`](../design/safety/out/safety_calcs.md)

### Added at the integration pass of the reconstruction runs (2026-12-11)

Raised by the 18 reconstruction runs of PR 40 and not already above. PR 40's description has the same list
beside the comparison of the reconstructions with the makers' own CAD.

79. Macurco's GD-6 is listed (UL 2075) for methane only. Will Macurco confirm a hydrogen listing, or does REQ-906 need another detector? **Rob, Sterling and EHS** (draft: [`outreach/safety/macurco-gd6-hydrogen-listing.txt`](../outreach/safety/macurco-gd6-hydrogen-listing.txt), unsent). Source: [`requirements/requirements.yaml:1424`](../requirements/requirements.yaml)
80. Besides the furnace warning in section 7a, item 1, MTI's FL25 page says MTI does not recommend or endorse flammable gases with its flange assemblies, and the H2 and C2H4 recipe runs through both. Does EHS accept them with the growth module's own leak test, or does the preheater need a furnace and flanges rated for flammable gas? **Sterling, with BYU EHS.** Source: [`requirements/risks.csv:15`](../requirements/risks.csv)
81. A 20 x 20 mm coupon's corners (28.3 mm across) fall outside the 1 in. button heater's 21.3 mm element field. Can the hot zone allow cooler corners, or should the coupon shrink to about 15 x 15 mm (agent-proposed)? It goes with question 20. **Rob.** Source: [`docs/interfaces.md:89`](interfaces.md)
82. With the ER-FLEX module reconstructed (arm at the rear, 95 kg), the sample path keeps a 10 mm tip-over margin at 0.3 g. REQ-707's note proposes reach limits by direction and payload: do you accept them? They rest on the module's estimated center of mass, so weigh it (POC-705): 36 mm further back cuts the 2 kg rear limit from 574 to 355 mm. **Rob and Sterling.** Source: [`requirements/requirements.yaml:1095`](../requirements/requirements.yaml)
83. Lesker's drawing gives the QF50XQF40 reducer 43.18 mm face to face, and its 3D model 39.878 mm. At 39.878 the in-situ probe stack comes out 3.30 mm short and the hub's lug hits the shaft screws. Measure the three reducers on arrival, before the probe hub (XM1) is machined. **Sterling.** Source: [`design/mechanical/bom.csv:35`](../design/mechanical/bom.csv)
84. McMaster's STEP draws the 5537T67 T-nut's locating boss 1.2 mm wider than its 3D viewer model, too wide for the rail's 8 mm slot. The model keeps the viewer's 7.78 mm. Measure a nut on arrival. **Sterling.** Source: [`design/integrated/fidelity/vendor_vs_reconstruction.md`](../design/integrated/fidelity/vendor_vs_reconstruction.md)
85. At the assumed 110 deg stop, the G200X lid peaks at 2671 mm. That is above the G200 site guide's 102 in. (2591 mm) and close to the 2700 mm under the detector zone; section 7a's item 5 assumed 2534 mm or less. Question 7 of the KLA draft asks for the real stop. **Sterling** (draft: [`outreach/vendors/13-kla-nano-indenter.txt`](../outreach/vendors/13-kla-nano-indenter.txt), unsent). Source: [`requirements/requirements.yaml:1663`](../requirements/requirements.yaml)
86. IDEC lists MiR's charging station at 237 x 622 x 287 mm, while MiR's own images show 179 x 622 x 345. DEC-710 proposes MiR's numbers for the model. **Sterling.** Source: [`decisions/decisions.csv:130`](../decisions/decisions.csv)
87. Do you accept the decisions this pass proposed? **Sterling, and Rob for DEC-523.** Source: [`decisions/decisions.csv:127`](../decisions/decisions.csv) and the six lines after it.
    - DEC-327: the pump's position, for the bellows route.
    - DEC-522: the GSO load cells' model and datums.
    - DEC-523: the at-line overload stop set by force.
    - DEC-710: the charger's size.
    - DEC-910: the GD-6 plate's size.
    - DEC-984: Lesker's viewer meshes as references.
    - DEC-985: where the private vendor CAD cache may be used.
88. Two parts the models assume have no BOM line yet. One is Omron's E53-COV17 terminal cover, one per E5CC, without which the 100 to 240 VAC terminals are exposed. The other is Omega's SMCL clamp for the thermocouple jack. DigiKey blocks the runner, so who reads their pages and prices them? **Sterling.** Sources: [`design/growth/bom.csv:139`](../design/growth/bom.csv), [`design/mechanical/bom.csv:33`](../design/mechanical/bom.csv)
89. The upload token can't edit playlists: will you add the new assembly video, [UNrAEQ3AlH4](https://www.youtube.com/watch?v=UNrAEQ3AlH4) (unlisted; issue 41, every step filmed for visibility), to "Autonomous CNT growth instrument: design progression"? It follows [dRmWr3xqKoI](https://www.youtube.com/watch?v=dRmWr3xqKoI) (PR 40), which this question asked about before; keep both as design progression or swap, your call. **Sterling.**
90. Will you send this pass's vendor drafts? None is sent. **Sterling.** Sources: [`outreach/growth/heatwave-102746-stage-heater.txt`](../outreach/growth/heatwave-102746-stage-heater.txt), [`outreach/mechanical/netzsch-tma-integration-questions.txt`](../outreach/mechanical/netzsch-tma-integration-questions.txt), [`outreach/robotics/enabled-robotics-mc250-payload-envelope.txt`](../outreach/robotics/enabled-robotics-mc250-payload-envelope.txt)
    - HeatWave's five stage-heater questions.
    - NETZSCH's five TMA integration questions.
    - Macurco's listing (question 79).
    - KLA's isolator question (question 9 of its draft).
    - Enabled Robotics' payload envelope.

### Added at the integration pass of the simulation wave (2026-12-11)

Raised by the ten analyses of PR 42 and not already in section 7a. Nothing has been sent to anyone.

91. What carrier temperature may the robot's fingers pick at? The REQ-310 cycle assumes 50 C; heater off in
    Ar, the substrate is below 150 C at 15 min and 100 C at 24 min (run 1), and 45 min a run needs a pick at
    about 130 C (cross-check; section 7a, item 16). **Sterling.** Source:
    [`simulation/integration/`](../simulation/integration/README.md)
92. Does infiltration belong in this instrument (question 5)? Run 7 finds that a cold-wall cell with the
    preheater off fills forests up to 2 mm uniformly to about 880 C, where a hot-wall furnace like BYU's
    stays uniform only below about 760 to 830 C; the in-situ balance then needs a +/-500 mg range (REQ-407).
    **Rob.** Source: [`simulation/infiltration/README.md`](../simulation/infiltration/README.md)
93. The growth bench's floor: will BYU measure the vibration at the chosen spot for a day before the build
    (IF-08)? On an upper floor at the VC-A limit the camera image moves about eight times more than on a slab.
    **Rob**, with Facilities.
94. Will you send the vendor questions the wave added? HeatWave, the button's maximum continuous current
    (question 3 of [`outreach/growth/heatwave-102746-stage-heater.txt`](../outreach/growth/heatwave-102746-stage-heater.txt));
    MTI, what its <200 sccm limit protects and its rule against flammable gas (questions 7 and 8 of
    [`outreach/vendors/11-mti.txt`](../outreach/vendors/11-mti.txt)); Matheson, standard or actual cfm
    (question 8 of [`outreach/vendors/51-nippon-sanso-matheson.txt`](../outreach/vendors/51-nippon-sanso-matheson.txt));
    Transducer Techniques, the load cells' stiffness and natural frequency
    ([`design/mechanical/vendor-questions.md`](../design/mechanical/vendor-questions.md)). **Sterling.**
95. Run 9 patched LAMMPS's `mesocnt` angle style (force prefactor, restart units, `single()`); its README ends
    with a draft issue for the LAMMPS developers. Send it? **Sterling.** Source:
    [`simulation/mesoscale/lammps-patch/README.md`](../simulation/mesoscale/lammps-patch/README.md)
96. The supercomputer rounds are written and not run: ReaxFF, about 440 core-hours (300 to 560); mesocnt,
    about 270 core-hours for phase 1 and about 2,300 for phase 2; run 11's MLIP jobs are its own. Start them in
    an ORC session? **Sterling.** Source: [`simulation/orc/`](../simulation/orc/)
97. Edison returns 403 to the repository's key, the same answer a made-up key gets, so the key is not
    accepted (not a network block). Check or renew it? **Sterling.** Source:
    [`simulation/integration/edison/README.md`](../simulation/integration/edison/README.md)
98. The upload token can't edit playlists: will you add the simulation wave's videos to "Autonomous CNT growth
    instrument: design progression"? The ids are in [`simulation/integration/README.md`](../simulation/integration/README.md).
    **Sterling.**

### For BYU offices (in unsent drafts)

1. EHS: which code editions apply, how are the control area and maximum allowable quantities treated, and does staying under 200 cu ft of flammable gas avoid an operational permit? [`outreach/byu-ehs-safety-prereview.txt:28`](../outreach/byu-ehs-safety-prereview.txt), [`outreach/byu-ehs-safety-prereview.txt:30`](../outreach/byu-ehs-safety-prereview.txt)
2. EHS: is a hydrogen generator acceptable, and who connects the gas cabinet's sprinkler head and exhaust? [`outreach/byu-ehs-safety-prereview.txt:32`](../outreach/byu-ehs-safety-prereview.txt), [`outreach/byu-ehs-safety-prereview.txt:33`](../outreach/byu-ehs-safety-prereview.txt)
3. EHS: would BYU allow unattended or overnight runs with flammable gas, and what would it need to see first? [`outreach/byu-ehs-safety-prereview.txt:34`](../outreach/byu-ehs-safety-prereview.txt)
4. EHS: the detector levels ("10 % warning, 25 % trip", DEC-975), a fixed oxygen monitor, and whether the inert purge stops on an oxygen alarm. [`decisions/decisions.csv:77`](../decisions/decisions.csv), [`outreach/byu-ehs-safety-prereview.txt:43`](../outreach/byu-ehs-safety-prereview.txt)
5. Laser Safety Officer, electrical and pressure-vessel reviews, and industrial hygiene sampling of nanotube exposure. [`outreach/byu-ehs-safety-prereview.txt:37`](../outreach/byu-ehs-safety-prereview.txt), [`outreach/byu-ehs-safety-prereview.txt:41`](../outreach/byu-ehs-safety-prereview.txt), [`outreach/byu-ehs-safety-prereview.txt:46`](../outreach/byu-ehs-safety-prereview.txt)
6. Facilities: which room has 600 cfm of exhaust to spare, plus fan status as a dry contact, sprinkler and paging paths, and where spare cylinders live. [`facility/requirements.md:112`](../facility/requirements.md), [`outreach/byu-ehs-safety-prereview.txt:48`](../outreach/byu-ehs-safety-prereview.txt)
7. Research Development and SPO: is there still an internal MRI step, does the ten-business-day rule give January 14 or January 7 (DEC-181), and is a complex-proposal notice due Friday, December 18 (DEC-182)? [`proposal/timeline.md:154`](../proposal/timeline.md), [`proposal/timeline.md:156`](../proposal/timeline.md), [`proposal/timeline.md:158`](../proposal/timeline.md)
8. SPO: who signs the operations and maintenance letter (awards 2214708 and 2407868), which equipment threshold applies ($10,000 or $5,000), and what are the current indirect and fringe rates? [`proposal/timeline.md:160`](../proposal/timeline.md), [`proposal/timeline.md:162`](../proposal/timeline.md), [`proposal/timeline.md:165`](../proposal/timeline.md)

### Added by the proposal-strategy run (2026-12-12)

- **Question 35 (managing unit):** select Materials Research first and CMMI second, with CBET as the
  third choice (DEC-184, agent-proposed; [`proposal/strategy/divisions.md`](../proposal/strategy/divisions.md)).
  The MRI program managers on recent awards are Krystle Wilson and Beth Masimore (Materials Research),
  Lesley Sneed (CMMI) and Fangyu Cao (CBET). A draft note to Krystle Wilson is in `outreach/nsf/`,
  unsent. **Rob and Sterling.**
- **Question 7 (which test first):** Sterling decided to set up all three tests in parallel
  (DEC-525). The plan validates all three by week 12 or 13 after the go-ahead, with the KDC101's lead
  time on the critical path ([`proposal/strategy/setup-plan.md`](../proposal/strategy/setup-plan.md)).
  The question now only decides which result is reported first. **Rob and Brian:** check the
  durations, owners and pass criteria.
- **Question 26 (commercial price):** in 11 public purchases since 2016, a commercial nanoindenter cost
  $114,800 to $600,678 (median $295,000). A nanoindenter plus a DMA cost $235,520 to $733,978. The
  custom at-line station's parts and shop time come to $17,056 to $26,192
  ([`proposal/strategy/commercial-indenters.md`](../proposal/strategy/commercial-indenters.md)).

### Added by the operations run (ping H, 2026-12-12)

- **Forests a year:** a one-year simulation of the cell on BYU's staffed calendar gives 5,854 tested
  forests a year (5,174 to 6,332 in 9 years of 10), in place of v3's 4,000 to 5,600. It needs a 72-pocket
  sample hotel (DEC-960, agent-proposed: three copies of today's 24-pocket plate; the layout run places
  it) and BYU's approval for unattended nights and weekends (RISK-953). Weeknights only: 3,856. Attended
  hours only: 1,560 ([`operations/README.md`](../operations/README.md)).
- **What limits it:** faults that wait overnight or over a weekend for a person, 1,140 h a year
  (RISK-960). People work 21 h a week, all between 8 am and 5 pm on weekdays; making coupons is the
  biggest job. A tested forest costs $12 to $24 to run, by category in `operations/out/costs.md`.
- **For Sterling and Rob:** the spare heater (DEC-962), the MiR250's 20,000 h design life (RISK-962),
  Type K probes above 920 °C (RISK-964), and whether the catalyst films stay in BYU's cleanroom
  (DEC-304) or move to the substrate run's in-cell evaporator (about 190 person-hours a year less). *Settled on
  2026-12-31 (DEC-210): the Al2O3 stays in the cleanroom and the Fe moves into the instrument's sputter module.*
- **Maintenance (DEC-965):** the model reads ping E's maintenance schedule
  ([`tools/maintenance.csv`](../tools/maintenance.csv)), with the growth design's quartz tube swap every 50
  runs, the viewport swap every 250 runs and the safety-chain checks. With it the proposed case gives 5,661
  tested forests a year (4,989 to 6,110 in 9 years of 10), 24.5 person-hours a week and $13 to $25 a tested
  forest; the numbers above are from the run before the schedule was read in. The 72-pocket hotel runs along the west bench,
  1,330 x 334 mm (DEC-964). New for Sterling: loaner MFCs for the yearly recalibration (RISK-965; two weeks
  without them costs about 210 forests a year).

### Added by the substrate run (ping I on PR 70, 2026-12-12)

- **Catalyst supply (DEC-202, agent-proposed):** no vendor sells Si with Al2O3 and a chosen Fe thickness off
  the shelf (17 checked; all quote custom work). The cheapest bought route, self-run e-beam at a shared
  nanofab, is about $2.80 to $4.00 a 15 mm coupon and fixes each wafer's Fe weeks ahead. The proposal: keep
  DEC-304 (cleanroom coupons) for phase 1, and add a robot-loaded e-beam catalyst library evaporator as a
  budget option so the loop can choose each coupon's Al2O3 and Fe thickness or lay down a wedge
  ([`design/substrate/README.md`](../design/substrate/README.md)). Its parts are $136,724 to $181,374 (55
  option lines, SB01 to SB56); the scenario "Science case + catalyst evaporator" in
  [`bom/cost.md`](../bom/cost.md) puts the request at $915,109 to $1,340,418, under the $1.4M line at the
  high end. **Sterling:** accept, change, or move it into the baseline. *Superseded on 2026-12-31: the sputter
  module for the iron is in the baseline instead (DEC-210).*
- **Coupon format (DEC-201, IF-01):** one 15 x 15 mm coupon a run (13 mm catalyst square) on the 44 x 32 x
  1.6 mm growth carrier with the robot's V-notches, at every station. The thermal FE model gives 7.1 K across
  the catalyst square against 39.6 K for a 20 mm coupon. **Rob:** is 15 mm acceptable (growth question 8,
  robotics question 3)? Growth, robotics and mechanical would each re-run their models.
- **Catalyst process questions for Rob** (eight, drafted in
  [`outreach/substrate/rob-questions-2026-12-12.md`](../outreach/substrate/rob-questions-2026-12-12.md)):
  which tool makes today's sputtered Al2O3, whether JIM still makes the Fe, how large the Fe spread is,
  whether blanket coupons would do, and whether a thickness wedge is useful.

### Added by issue 84's child 1 (hot wall versus cold wall, 2026-12-15)

- **Reactor baseline (DEC-340, agent-proposed; DEC-301 stays open):** Rob's v4 comment ("Cold wall reactors are
  pretty tricky compared to hot wall furnaces") and the cold- versus hot-wall study lead to a proposal, worked up
  to the depth of today's cell in [`design/growth/options/`](../design/growth/options/README.md):
  - **Option C, proposed baseline:** a hot-wall tube through two MTI furnaces (preheat and growth). The camera
    looks through two slots (the tube-section study below replaces the square window section with flat windows
    fused into the round tube, DEC-390), and the robot loads through a load lock with magnetic transfer arms.
  - **Option B, challenger:** today's cell heated from both sides.

  The coupled heat-flow model ([`simulation/coupled-cht/options/`](../simulation/coupled-cht/options/README.md);
  simulated, unmeasured) gives these spreads across a 15 mm coupon: 1.9 K in C, 12.1 K in today's cell and 33.6 K
  in B. It also limits C's preheat to off to 750 C (RISK-349). C's run is 32 to 53 min against 65, but it needs
  3.1 x 1.4 m of bench (RISK-343) and a quote-only transfer system (RISK-344). POC-301's stage C decides, under
  its decision rule. This updates question 17. **Rob and Sterling:** DEC-301 or DEC-340. **Rob:** the five
  questions about his group's cold-wall systems in
  [`outreach/rob-cold-wall-reply.md`](../outreach/rob-cold-wall-reply.md) (a draft for Sterling to send).

### Added by issue 84's later runs on option C (2026-12-16 to 2026-12-18)

All simulated or designed by agents; every decision below is agent-proposed and waits for Rob and Sterling.

- **The gas train's ends** ([`design/growth/gas-ends/`](../design/growth/gas-ends/README.md); DEC-370 to
  DEC-372): a trap, a check valve, a flashback arrestor and an oil bubbler on the exhaust, two 0.5 psig
  reliefs, a pressure transmitter and a hard-wired pressure switch (F10, F23, F24), and a saturator water line
  checked by the hygrometer (F25). These lines are in the baseline BOM.
- **The operating window** ([`simulation/coupled-cht/options/sweep-c/`](../simulation/coupled-cht/options/sweep-c/README.md);
  DEC-341): ethylene breakdown, not heat transfer, sets it: preheat off or at most 650 C, growth furnace 725 to
  775 C, 1,000 to 1,700 sccm at recipe A's ratio.
- **The preheat geometry** ([`simulation/coupled-cht/options/geometry-c/`](../simulation/coupled-cht/options/geometry-c/README.md);
  DEC-380): no bore, length or set point predicts a taller forest than the preheat off; a 10 mm quartz insert is
  offered as a qty-0 experiment kit.
- **The tube section** ([`design/growth/options/tube-section/`](../design/growth/options/tube-section/README.md);
  DEC-390): flat windows fused into the round tube, for an undistorted side view.
- **Over time** ([`simulation/coupled-cht/options/transient-c/`](../simulation/coupled-cht/options/transient-c/README.md)):
  heat-up, a cold carrier's load, the gas switch, the cool-down and the unload.
- **Raman** ([`design/in-situ/raman-c/`](../design/in-situ/raman-c/README.md); DEC-420): at-line after growth for
  every forest, with the in-situ head designed in. An option since DEC-424, not in the base instrument.
- **On ORC** ([`simulation/coupled-cht/options/orc-session-2026-12-18.md`](../simulation/coupled-cht/options/orc-session-2026-12-18.md)):
  the steady grid came back whole. The transients (part D) were still running when that session ended. A later
  session fetches them into
  [`simulation/coupled-cht/options/transient-c/orc/results/transc1/`](../simulation/coupled-cht/options/transient-c/orc/results/transc1/README.md),
  following that note's "What a later fetch session needs" and the brief's steps 4 to 8
  ([`transient-c/orc/BRIEF.md`](../simulation/coupled-cht/options/transient-c/orc/BRIEF.md)).

### Added by issue 84's run on Rob's call (2026-12-29)

Agent-proposed; nothing below is accepted. Sterling relayed two points from a call with Rob on 2026-12-28 (a
paraphrase, not a quote): cold-wall systems gave Rob's group trouble, and he liked depositing the catalyst by e-beam
in place so the loop can change it.

- **Cold wall against hot wall**
  ([`design/growth/options/cold-wall-experience/`](../design/growth/options/cold-wall-experience/README.md)): Rob's
  deposits on wires carry over to today's cell (A) and to B, whose heater, leads and thermocouple sit in the gas;
  plasma arcing does not (near 1 atm, at most 20 V in the gas); option C has no heater wiring in the gas. No published
  uptime comparison of hot- and cold-wall tools was found. One unplanned cleaning of the cell every 125 hot hours
  would cost 8.9 % of the tested forests. Rob's experience is now evidence on DEC-301 and DEC-340, which stay as they
  were (RISK-354, RISK-355).
- **E-beam catalyst as a module the robot serves**
  ([`design/substrate/catalyst-module/`](../design/substrate/catalyst-module/README.md); DEC-204 proposed): the
  evaporator of `design/substrate/` as its own module, the robot carrying coupons through room air in under 2 h
  (REQ-204; batches of 2 coupons and a witness, 92 min at worst in a schedule simulation), $136,724 to $181,374 in
  parts. A vacuum link to the tube's load lock (+$40,680 to +$56,380) waits for the instrument's own test of time in
  air; a nitrogen carrier is not worth it; a gun in the growth chamber is ruled out. In the twin, choosing each
  coupon's film finds no taller forest than ten cleanroom lots (72 % against 69 % of the tallest after 140 runs, the
  same within the noise), so the case for the module is the catalyst questions it opens (SQ-02, SQ-04, SQ-72) and the
  cleanroom work it removes, not a faster search. With option C, the request is $996,201 to $1,502,298, $102,298 over
  the $1.4M line at the high end (RISK-957), and the room grows to about 8.4 × 5.1 m with a 208 V three-phase circuit
  (RISK-207; C alone needs about 6.0 × 5.1 m, RISK-343). If quotes or the room say no, the evaporator is the first
  module to move to a later phase. **Sterling:** accept, change or drop DEC-204. **Rob:** the four questions in
  [`outreach/rob-cold-wall-reply.md`](../outreach/rob-cold-wall-reply.md). *Superseded on 2026-12-31 by DEC-210; see the next
  section.*

### Changed by the catalyst switch (issue 119, 2026-12-31)

**Decided by Rob and Sterling (DEC-210).** In PR 114, Rob proposed making the alumina beforehand in BYU's cleanroom,
blanket or patterned, and adding only the iron in the instrument with a small sputter gun ("Sputtering is better I
think"). Sterling agreed on 2026-12-31: "You can go ahead and tag and ping wherever you need to get the eBeam module
switched over to sputtering. I agree with that. That makes sense." The e-beam module (DEC-203, DEC-204) is superseded
and stays as a record. Rob's own choices are quoted in DEC-205 to DEC-209; everything else is agent-proposed.

- **The module** ([`design/substrate/sputter-module/`](../design/substrate/sputter-module/README.md)): a 3 in. Lesker
  TORUS gun 200 mm above the coupon, in a 6 in. CF nipple on the e-beam module's 10 in. cross; a shutter on a linear
  drive; a fixed 0.1 mm mask; a Film Sense FS-8 head at 70 degrees that reads the iron as metal before air (REQ-205);
  a load lock and sled for one carrier. All 23 CAD checks pass against Lesker's VacuCAD bores: 3.86 mm around the gun
  in its nipple, a target change by lifting the gun 293 mm (its top at 2.08 m), and the beam clear with 1.0 mm to
  spare.
- **Lab:** 8.300 x 5.100 m with option C, all 43 plan rules passing (the e-beam needed 8.375 x 5.100 m). The robot
  sets a carrier in the load lock with 2.0 mm to spare, once the load lock is 34 mm tall instead of 40 and the sled's
  finger slots are wider ([`fit/out/reach.md`](../design/substrate/sputter-module/fit/out/reach.md)). No 208 V
  three-phase circuit, no 10 kV supply, no X-ray shielding or survey; a shock interlock for up to 1,000 V DC
  (RISK-208).
- **Cost:** $104,937 to $146,137 in parts with dry loading, $31,788 to $35,238 less than the e-beam module. With
  option C and the bench balance the request is $993,072 to $1,454,029, $54,029 over $1.4M at the high end ($10,067
  without the balance; $102,298 with the e-beam module and no balance); taking Raman out (DEC-424) later
  brought it to $945,177 to $1,368,579 (section 4).
- **The at-line ellipsometer station becomes an option** (DEC-211): its one head moves into the sputter chamber.
  Each wafer lot's Al2O3 is mapped in the cleanroom (REQ-251) and each coupon's is read again in the chamber.
- **Alumina coupons:** Rob's group makes them in 4-wafer lots, 140 to 225 a week at full pace (7 to 11 wafers), at
  $2.17 to $9.30 a coupon before people's time. The optimizer picks among two or three premade thicknesses while
  the iron stays free per coupon (DEC-212).
- **Ultrasonic spray** stays a candidate add-on for catalysts of more than one metal. Its iron cannot be measured as
  metal before air, so the base keeps sputtering.
- **Shared load lock, decided** (DEC-214 option B, Rob and Sterling, 2027-01-01): "we both agreed on the shared load
  lock design that allows us to perform growth without exposing the iron to air" (Sterling). Drawn and checked in
  [`design/substrate/shared-lock/`](../design/substrate/shared-lock/README.md): two arms and two sleds, a lift and a
  powered lid the robot loads from above; 38 CAD checks pass and five planted faults are caught; 36 to 43 runs a day
  against option A's 40; the smallest room is 6.05 x 5.80 m. Option A (two load locks) is superseded but kept
  ([comparison](../design/substrate/sputter-module/out/load_lock_options.md)).
- **Bench balance** (Sterling's follow-up, 2026-12-31): the robot's path, the control simulator and bench S1 had a
  balance that no BOM bought. Chosen from the samples: a 50 um chromatography pattern on one 6 x 13 mm window holds
  about 0.05 mg of forest, which a 0.01 mg balance weighs to 19 to 27 % and a Mettler Toledo XPR106DUH (0.002 mg
  readability, 0.003 mg typical repeatability, motorized doors on a documented command) to about 8 %. With an
  ionizer, a stone slab and a carrier nest it adds $42,312 to $43,962 (C72, C76 to C78, REQ-424). The robot's hand
  fits through its top door only if the nest holds the carrier 16 mm off center, away from the wrist camera
  ([`balance_reach.md`](../design/in-situ/analysis/out/balance_reach.md); door openings assumed until Mettler's
  drawing confirms them). The carrier weighs 5.0 g with its pieces, which settles the 3.6 g in
  `sizing.md` S7 against `docs/interfaces.md`'s 5 g ([`bench_balance.md`](../design/in-situ/analysis/out/bench_balance.md)).
- **Location** (Sterling's notes from a call with Rob, 2026-12-31; DEC-939): the tidy room is now the most likely home,
  as an autonomous lab, and it has a fume hood. Not final; its building, room number and dimensions are not known yet.
  The 8.300 x 5.100 m plan already includes a 4 ft fume hood in the north-west corner, so with a hood the room needs
  8.300 x 5.100 m (42.3 m2) for option C and the sputter module, or 6.000 x 5.100 m for option C alone. No hood is
  bought (LL3 and LL4 stay at quantity 0); where the room's own hood stands goes into the layout check
  ([`site-requirements.md`](../design/lab-layout/site-requirements.md)).
- **Why new modules rather than the group's tools** (the same notes): the group's current sputtering tool "is just
  really not suited to automation" (Sterling; DEC-210), so the instrument builds its own. The two-furnace growth
  layout with the preheat controlled on its own will probably stay, which is another reason for a custom system. The
  only furnace the repo knows is the one in BYU's published recipe, a single 1 in. Lindberg/Blue M tube furnace
  (Hutchison 2008); what the group's present furnaces and sputter tool cannot do is a question for Rob.
- **Rob:** the nine short questions in the module's README, section 11 (the ninth asks what the present sputter tool
  lacks), two on the balance (in-situ `options.md`, section 9: a balance BYU already has, and whether density runs
  leave the twin piece off), and one on the present furnaces (growth options README, question 7).

### Added by the pore-structure run (issue 122, 2026-12-31)

Sterling's request: "Design how the instrument measures pore structure on every run, and how repeatable it is from run
to run", with "cross-sectional SEM to verify pore sizes on a few samples" and "a droplet measurement device". Everything
below is agent-proposed and simulated; nothing was bought or sent. Details are in
[`metrology/pore-structure/README.md`](../metrology/pore-structure/README.md).

- **What a drop can measure** (DEC-261): not pore size through the contact angle, which a wetting oil keeps near zero, but
  through how fast the drop soaks in sideways. That speed reports the radius of the posts the liquid flows around, the
  balance (C72) gives the solid fraction, and together they give the spacing and the gap between tubes. Simulated
  run-to-run error of the gap: 8 to 9 %; about 14 % absolute after SEM calibration; no absolute pore size before it,
  because published models differ 3 to 5 times on coated forests and 12 to 40 times on bare ones. Zhao, Jacob, Stone and
  Hart (2016, doi:10.1021/acs.langmuir.6b03661) ran a close version of this test, feeding water from a fine capillary
  into coated forests, and fitted the tube pitch.
- **It needs infiltrated forests** (Sterling's follow-up): Zhao et al.'s bare forests fractured as the water front advanced,
  and 8 nm of coating stopped it. Infiltration keeps each tube's center, so weighing before and after it separates growth
  (spacing) from infiltration (carbon added); the gap covers both, and REQ-262 sets a limit on each.
- **Where to infiltrate** (DEC-262, open): a second small furnace (route C, PS50 to PS56, $22,078 to $40,078) keeps 25 to
  42 runs a day and keeps infiltration carbon out of the growth tube; a burn-off in the growth tube after each run (route
  A, PS60 to PS63, $4,041 to $8,141) gives 12 to 22; a removable liner (B, $1,000 to $2,700) gives 15 to 28; BYU's present
  practice, no burn-off, adds wall carbon every run, the tube history SQ-08 asks about
  ([`routes.md`](../metrology/pore-structure/infiltration/out/routes.md)).
- **The station** (DEC-264, DEC-265): built, for $10,839 to $14,769 since the revision below. Lift pins raise the twin out of the carrier, a fork
  carries it under the needle, and a comb strips it into a waste box, so the oiled piece never travels with the carrier.
  The carrier needs two 1.8 mm holes under the twin for the pins (an IF-01 change). None of the nine commercial
  goniometers surveyed publishes an interface the control code could call.
- **SEM** (DEC-266): BYU's electron microscopy facility for cross sections of about 20 forests a year; a benchtop SEM
  resolves the 80 to 110 nm spacing but not the 10 to 50 nm gaps after infiltration.
- **Repeatability** (REQ-262): run-to-run coefficients of variation at or below 5 % (height, openings) and 10 % (walls,
  density, spacing, carbon added), each shown by a one-sided 95 % upper bound. Twenty repeat runs show every limit for a
  process whose true spread is half the limit (80 % power), except the density of 50 um forests, which needs about 50;
  10 runs against a 30-run baseline detect a shift of about one standard deviation.
- **Reproducibility as a science theme**: a draft lead for the proposal and a study of about 130 runs in
  [`proposal/reproducibility-theme.md`](../proposal/reproducibility-theme.md); SQ-08 is revised to match. An optimizer
  option that steers toward repeatable recipes (`twin/repeat_target.py`) is off by default and wired into no arm.
- **Rob:** the twelve questions in the README, section 12 (revised below).

### Revised for Rob's list in PR 124 (issue 122 follow-up, 2027-01-01)

Rob's list in PR 124's [`porosity-test.md`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/1e24cf6/research/proposal-background/porosity-test.md) asks for a drop brought into contact by a dispenser and filmed from
the side, no camera above (the forest is too black to show the wet front), a liquid that does not evaporate, porosity
for every sample, and a twin in place of the sample. Details in
[`metrology/pore-structure/side-view.md`](../metrology/pore-structure/side-view.md); agent-proposed and simulated.

- **The reading** (DEC-267): PR 124's method, the needle kept in the drop and the foot held 1 mm wide by the pump from
  the side camera, read over the whole curve until the 6 x 13 mm window is full (3.6 to 53 uL in 11 to 17 min). Gap
  error on filled forests: about 2 % from the instrument, 8 to 9 % run to run with an assumed 8 % per-run model
  error, 13 to 14 % after SEM calibration. PR 124's 4 % is the first kind. The plateau gives porosity to 2 to 4 points.
- **The station:** one side camera, no top camera (an option only if POC-261's one-minute check from above sees the
  front), a vertical needle, a 100 uL syringe, the box at 28 C with a jacketed syringe and a hardware cutout (DEC-268),
  35 poses checked. Parts $10,839 to $14,769; request with option C $1,003,911 to $1,468,798.
- **The twin format** (DEC-269): PR 124's two 7 x 15 mm pieces split along the gas flow with a 1 mm rib are DEC-208
  already; the station now uses them, with its lift pins on the twin's center line. The robot's handling is unchanged.
- **POC-261:** glass microcapillaries touched to filled forests the group has, filmed from the side, plus one or two
  minutes of video from above per forest kind.
- **Rob:** the oil drop and the goniometer questions are settled by his list; the README's twelve questions now
  include five where this PR's reproducibility draft and PR 124's `lead-questions.md` disagree (the study, where
  filling happens, SEM's role, which pore size, a density target), and none repeats PR 121's twelve.

### Added by the shared-lock run (issue 119, 2027-01-01)

Rob and Sterling agreed on the shared load lock (DEC-214 option B). Sterling: "we both agreed on the shared load lock
design that allows us to perform growth without exposing the iron to air." Drawn and checked in
[`design/substrate/shared-lock/`](../design/substrate/shared-lock/README.md). Everything else is agent-proposed, and
Rob's proposals are marked proposed until he or Sterling confirms them.

- **Layout** (DEC-225): two arms and two sleds. Option C's tube arm keeps the quartz sled on the tube side, and a 24 in.
  arm moves a sputter sled through the sputter gate. A lift under the lock carries the carrier between the sleds and up
  through a powered lid, which the robot loads from above, docked 590 mm from the growth face. All 38 CAD checks pass
  and all five planted faults are caught. The smallest room is 6.05 x 5.80 m (option A needed 8.30 x 5.10 m).
- **Pace:** 36 runs a day as drawn, 39 with the IDP-3 kept as the lock pump, 42 if the forest cools on the lift's
  prongs, 48 with a 2-slot buffer; option A makes 40.
- **Rob's proposals checked:**
  - The HiCube 300 Neo carries the argon at 35 % of its rating.
  - A 6 or 10 mbar lock pump cannot reach 4 mbar, so the agent suggests keeping G40.
  - Option C needs no chiller (G57 out).
  - Building water for the gun waits on Facilities' answers, conductivity first.
  - A 15 s bypass would need four times the turbo's argon rating; 1.9 to 2.6 min is drawn.
- **Open, needs an experiment:** whether the iron's oxygen and water dose before the hydrogen step changes growth.
  The round trip of REQ-209 measures it, and only the shared lock allows it.
- **Maintenance** (an idea from Sterling, explored in
  [`operations/maintenance-automation/`](../operations/maintenance-automation/README.md)): build in a tube cartridge,
  a camera slide mount, an automatic tube-side leak check and about ten small items ($5,641 to $14,193, not in the
  BOM yet). That cuts person-hours from 442 to 304 a year and person-task downtime from 434 to 134 h. The study also
  found that option C's furnace lid strikes the side camera's lens at 69.4 degrees (RISK-966).
- **Infiltration furnace stacked above the growth furnace** (proposed (Rob), DEC-270 to DEC-277;
  [`design/growth/infiltration-stack/`](../design/growth/infiltration-stack/README.md)): it fits, 305 mm in front of
  the growth tube at 1.68 m, with a drawer, a sliding furnace and a ventilated hood. The heat between the furnaces is
  negligible: the aluminum floor between them stays at 23 to 25 C. It costs $17,471 to $31,021 in parts, against route
  C's $22,180 to $40,180, at the same pace (25 to 42 runs a day). The catch is the robot: from the lab plan's 590 mm dock
  the upper tube is 1 mm out of reach. A parking spot 255 mm from the face serves both the lid and the upper tube, or
  the tube could move about 50 mm toward the robot (not yet run).
- **Questions for Rob and for BYU EHS** are in the shared lock's README, section 9.
