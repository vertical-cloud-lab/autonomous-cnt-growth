# Robotics: a mobile arm for sample transfer and autonomous assembly

**Status (2026-12-09, round 2):** concept, modeled and self-checked; no person has reviewed it, nothing
is quoted and nothing is built. Every number marked agent-proposed waits for Rob or Sterling. The
distributor quote request is drafted for Sterling to send
([`outreach/robotics/`](../../outreach/robotics/README.md)).

**Revision:** B (not released). Issue 23, task 7 of the kickoff in issue 9; rev B is fidelity task 6 of 11
(PR 38): every robotics part rebuilt from its maker's CAD or dimensioned drawings, checked against them in
[`out/fidelity.md`](out/fidelity.md), and the cell's checks re-run on that geometry.

![Cell overview: UR12e on MiR250 at the growth load-lock tray](out/cell_overview.png)

*Render, not a photo. Stations other than the sample hotel are placeholders for the growth (issue 19),
characterization (issue 20) and mechanical testing (issue 21) tasks. The animation of one sample's path
is [`out/sample_path.mp4`](out/sample_path.mp4) (GIF: [`out/sample_path.gif`](out/sample_path.gif);
rev A on YouTube, unlisted because it's a concept with placeholder stations: <https://www.youtube.com/watch?v=u57TF-3vG_Y>).
Rev B's end effector, rebuilt from drawings beside the makers' CAD, turns on a turntable in
<https://www.youtube.com/watch?v=UAZUd5hCEa8> (unlisted).*

## 1. Where it stands

| Round | Date | What changed | Checks |
|---|---|---|---|
| 0 | 2026-12-09 | First BOM rows: MC250 (UR12e-1300 on MiR250) with a build-up price, options for a fixed arm, McMaster's FANUC CRX and FANUC's IMR250 | `bom_check.py` 0 errors |
| 1 | 2026-12-09 | Cell model with UR's own arm meshes and kinematics, six checks, one sample's path, renders. The first run failed interference, keep-out and route; fixed by docking lanes along each bench, a load-lock tray that sticks out 150 mm, a shallower balance shield, a taller and nearer test-stage door, and carrier pads (section 4.4). The [work log](worklog.md) has the details | all six pass ([`out/checks.md`](out/checks.md)); each also shown failing on a planted fault |
| 3 | 2026-12-10 | Rev B, fidelity: library parts in `cad/library/` for the UR12e-1300, MiR250, ER-FLEX 250 top module, MiR Charge 48V, Robotiq Hand-E and GRP-ES-CPL-077 coupling, and D405, each from the maker's CAD or drawings (bounding boxes within 0.4 %, [`out/fidelity.md`](out/fidelity.md)); fingers, camera bracket, hotel, transport pod, carriers, fiducials and VL-markers drawn to mate with them; BOM lines with McMaster and DigiKey part numbers. The checks found an IK branch through the bench, a VL-marker in the west lane, a wrist bow at the growth face, and pod pockets the arm could not reach; all fixed (section 4.4) | all seven pass on the real geometry ([`out/checks.md`](out/checks.md)); `bom_check.py` 0 errors |
| 2 | 2026-12-09 | Precedent read in full text ([`literature/`](literature/README.md)); touch calibration added to POC-702 as the fallback; decisions DEC-701 to DEC-706 ([`decisions.csv`](../../decisions/decisions.csv)); UR7e-920 reach check; animation of one sample's path; distributor quote draft | `bom_check.py` 0 errors, `trace_check.py` 0 errors, model checks pass ([`out/MANIFEST.json`](out/MANIFEST.json)) |

## 2. Short answers

1. **What the arm and base let the instrument answer.** By itself the robot answers no science
   question, and the proposal shouldn't claim it does. It does three things a commercial CVD system
   plus a person can't do at the scale the science needs. These are candidate questions for the
   science-case task (issue 17) to accept, merge or drop ([`requirements/questions.yaml`](../../requirements/questions.yaml)):
   - **SQ-71, one forest, growth to mechanics.** Every forest goes from substrate library to
     balance, reactor, balance and mechanical test with nobody touching it. Transfers are timed
     and logged, so the growth-to-mechanics map can rest on hundreds of forests rather than a
     handful carried by hand.
   - **SQ-72, substrate as a loop variable.** The closed loop can pick the next run's substrate and
     catalyst thickness from a library, Rob's "substrate type" variable (debrief 03:13). Without
     robotic loading, that variable needs a person at every run. The memo mapping's REQ-104 already
     assumes "robotic or magazine substrate loading".
   - **SQ-73, controlled time to test.** The delay and atmosphere between the end of growth and the
     mechanical test are set by the recipe rather than by who is in the lab. This matters only if the
     forest changes in that interval, which the literature has to show first.
2. **Arm: UR12e-1300.** This is the UR10e under its new name ("mechanically unchanged", UR FAQ):
   12.5 kg payload, 1300 mm reach, ±0.05 mm repeatability. Payload doesn't drive the choice, since a
   carrier weighs 12 g. Reach and the assembly work do. The model solves every hand-off with the
   base parked at three times MiR's docking tolerance. The cheaper UR7e-920 fails that check at
   the sample hotel (wrist 807 to 828 mm from the shoulder against a 776 mm limit), so it would
   need a rearranged layout as well as giving up assembly (section 4.5, DEC-702). UR's 2026 g-Series (UR17g-1300, IP65,
   tool-flange data) is an upgrade path, not needed here.
3. **Base: MiR250, bought as MiR's MC250 mobile cobot.** That's a MiR250 with a UR arm on Enabled
   Robotics' top module, which includes the arm's power, a shared e-stop, marker calibration and one
   programming interface. Its sheets list a 186 kg base payload, 4.5 h operating time (100 to 10 %)
   and a 40 min charge (20 to 80 %). They name the UR10e, so the quote has to confirm the UR12e-1300
   with a CB7 controller.
4. **Accuracy.** MiR docks to a VL-marker within ±3 mm and ±0.5°. At 600 mm reach that's up to
   8 mm at the carrier, against 1.5 mm of pocket clearance. A wrist camera reads a fiducial at each
   station and corrects the hand-off to within 0.5 mm (REQ-702, agent-proposed). That correction is
   the riskiest assumption in the cell and the first proof-of-concept test (POC-702). The proven
   fallback is touch calibration: Liverpool's mobile robotic chemist went from ±10 mm and ±2.5°
   after navigation to ±0.12 mm and ±0.005° with a 6-point touch calibration at each station
   (Burger et al. 2020, [doi:10.1038/s41586-020-2442-2](https://doi.org/10.1038/s41586-020-2442-2)).
   The UR12e's built-in force-torque sensor can do the same touches (DEC-705).
5. **Cost.** The robotics lines total **$128,330 to $211,347** (qty > 0, [`bom.csv`](bom.csv),
   checked 2026-12-09). Most of it is the MC250 placeholder, $110,000 to $170,000, which is a
   build-up of listed prices and not a quote. A fixed arm on a pedestal instead saves about $30,000 to
   $60,000 (base, top module, charger), but then every station has to sit within one arm's reach.
   That conflicts with isolating the indenter from vibration and keeping heat and gas apart. Sterling
   chose the mobile base on 2026-12-12 (DEC-711, which accepts DEC-701).
6. **Lead time.** The MC250 is estimated at 60 to 120 days and is the long-lead item for
   robotics. It should be ordered in the award's first quarter.
7. **Safety.** "Collaborative" now means a collaborative *application*, judged by risk assessment
   (ISO 10218-2:2025, which absorbed ISO/TS 15066; U.S. adoption ANSI/A3 R15.06-2025). A
   mobile manipulator is an IMR Type C under ANSI/A3 R15.08-2-2023, and R15.08-3-2026 covers its use.
   Force limiting doesn't make a hot, sharp or CNT-laden payload safe. So the cell keeps the robot
   physically out of the hot zone and the gas enclosure: the growth system presents its tray outside
   the enclosure face, and the arm never crosses that face (closest 22 mm in the model; a UR safety
   plane enforces it at PLd). Neither UR arms nor MiR bases are rated for hazardous (classified)
   locations, so the whole route has to be unclassified space; BYU EHS decides that. Hazards for the
   safety task (issue 25) are in [`safety-open-items.md`](safety-open-items.md).
8. **Autonomous assembly of the instrument.** This is realistic with the same arm in three tiers
   ([`autonomous-assembly.md`](autonomous-assembly.md)):
   - **Tier 0 (no extra hardware):** kitting, photographing every build step for the build record,
     and re-fitting station fixtures.
   - **Tier 1 (optional, $9,500 to $18,000):** a tool changer and a screwdriver for fastening
     non-safety parts, plus carrying a helium-leak sniffer probe along a list of fittings.
   - **Tier 2 (out of scope):** gas-line make-up, wiring and interlocks. People do these and sign
     them off.

   Present this as a demonstration of autonomous prototyping, not as robotics research.
9. **National priorities.** Robotics is where the instrument meets the memo's "Integration of AI with
   Scientific Instrumentation" most directly: agencies should propose "investments in robotics,
   automated laboratories" (M-26-16, p. 6). The "Robotics" mission line (p. 4) fits only as a use,
   since this project does no robotics research (section 7). UR and MiR both have documented open
   interfaces (REQ-101). Both are made in Denmark and the FANUC alternative in Japan, so REQ-106's
   U.S.-made preference has no equivalent candidate yet (open item).

## 3. What already exists

| System | What it is | Price | Fit here |
|---|---|---|---|
| MiR MC250 (MiR250 + UR arm, Enabled Robotics top module) | Off-the-shelf mobile cobot; [MiR page](https://mobile-industrial-robots.com/products/mir-go/enabled-robotics-MC250), [spec one-pager](https://www.airhydropower.com/media/documents/mir/AHP-MiR-Mobile-Cobot-1-pager%5B2%5D.pdf) | On request | **Baseline** (R1) |
| MiR250 + UR12e-1300, own integration | Same parts, our own top module and safety integration | UR12e $44,636 to $55,669 listed; MiR250 about $30,000 MSRP (aggregator) | Fallback if the MC250 can't take a UR12e (R1a, R1b) |
| FANUC IMR250 (MiR250 + CRX-10iA) | FANUC's mobile manipulator on the same base; [FANUC page](https://crx.fanucamerica.com/cobot-devices/imr250) | "Starting price" $159,615 on a U.S. distributor listing | Second quote (R1d) |
| FANUC CRX-10iA/L from McMaster-Carr | 10 kg, 1418 mm reach; [McMaster 7714N12](https://www.mcmaster.com/7714N12/) | Not rendered for the runner; $46,026 to $50,723 in Vention's guide | Puts the arm on the project's main vendor (R1c) |
| MiR600 + UR20/UR30 (MC600) | Heavier mobile cobot, 1350 x 910 mm footprint | On request | Too big for a lab aisle |
| UR12e on a pedestal | Fixed arm (McMaster lists UR-compatible bases, R12) | Arm only | Fallback if the base is cut (DEC-701) |
| Self-driving labs with mobile manipulators | KUKA KMR iiwa in the Liverpool "mobile robotic chemist"; mobile robots between unmodified shared instruments; A-Lab's arms loading box furnaces | Research systems | Precedent; see [`literature/README.md`](literature/README.md) |

## 4. The concept

### 4.1 The cell and one sample's path

One mobile cobot serves every station in the room ([top view](out/cell_top.png)):

1. **Sample hotel** (robotics): a 24-pocket tray of catalyst-coated substrates on carriers, under a lid.
2. **Microbalance** (characterization task): mass before and after growth, for porosity with height
   (debrief 03:33). It has an automatic draft-shield top door.
3. **Growth load lock** (growth task): the robot sets the carrier on a tray that the growth system
   pushes out 150 mm beyond its enclosure face. The growth system then pulls the tray in, closes and
   purges the load lock, and moves the carrier into the hot zone with its own transfer rod.
4. **Microbalance** again, then the **mechanical test stage** (mechanical testing task): indentation
   or three-point bending, inside an enclosure with an automatic door.
5. Back to the **hotel** (archive), then the **charger**.

The animation follows exactly this path: [`out/sample_path.mp4`](out/sample_path.mp4). Each pose in it
passed the interference check at 1.5 mm before any frame was drawn.

### 4.2 Hardware

| Part | Choice | Why |
|---|---|---|
| Arm | UR12e-1300 (R1) | Reach with margin at every station; payload for assembly tier 1; ROS 2 driver and RTDE interface; Sterling's choice (debrief 09:09) |
| Base | MiR250 (R1) | 800 x 580 mm, fits lab aisles (80 cm passages); 250 kg payload; docks to VL-markers at ±3 mm |
| Top module | Enabled Robotics ER-FLEX 250 (product 102450), inside the MC250 (R1) | Arm on a 297.5 mm long tower at the robot's rear, 836 mm up (UR base at x = −247 mm from the robot's center, reconstruction 16); a 482 x 552 mm load deck in front of it at 357 mm with M6 fixing threads on a 100 mm grid (spec sheet: 51.6 x 56 cm); arm power, shared e-stop; bolts to the MiR250's 4 x M8 top interface |
| Gripper | Robotiq Hand-E on the GRP-ES-CPL-077 coupling, in the HND-ES-UR-KIT (R2) | Parallel, 50 mm stroke, IP67, UR+; the -077 coupling plugs into the UR12e's female wrist connector; closes on the carrier's notches, never on the forest |
| Fingers | Custom 6061 fingers on the Hand-E racks (3 x M3, 2 dowels), PEEK V-inserts (R3) | Center the carrier within ±2 mm capture; PEEK is rated to 249 °C for a warm carrier |
| Wrist camera | RealSense D405 (R4) on a bent 5052 bracket on the Hand-E's M4 accessory holes (R5) | 7 to 50 cm stereo, looking along the fingers; reads the station fiducial and the carrier's 2D code |
| Carrier | Fused quartz 60 x 30 x 3 mm with two edge notches and a 25 mm substrate pocket (R8) | One carrier for every station, including the hot zone; material to be agreed with the growth task |
| Hotel, pod | 6061 pocket plates with finger reliefs; polycarbonate lids on McMaster 1586A22 hinges (R9, R10) | Forests travel covered (CNT exposure); the pod (6 pockets) bolts to four of the ER-FLEX deck's M6 holes (100 mm grid, pod centered at x = 135 mm in front of the tower), its lid hinged on the long side so the open lid clears the camera |
| Charger | MiR Charge 48V (R11) | Away from the gas cabinet |

### 4.3 Interfaces the other tasks need to meet

These numbers are agent-proposed and come out of the model's checks. Each is an open question to the
named task.

| Interface | Number | Task |
|---|---|---|
| Load-lock tray presented outside the enclosure face | at least 150 mm out, top at 1050 mm, carrier on 6 mm pads | growth (issue 19) |
| No robot part inside the enclosure face plane | at least 20 mm margin (UR safety plane) | growth, safety |
| Balance draft-shield opening, shield height | 260 x 200 mm opening, 150 mm tall, pan at 850 mm | characterization (issue 20) |
| Mechanical-test enclosure door, stage depth | 600 x 700 mm opening, stage at most 300 mm behind the door plane, at 950 mm | mechanical (issue 21) |
| Carrier support at every station | three-point or pad support 6 mm tall, 20 mm wide across the carrier (finger relief) | all |
| Station fiducial | one 40 mm AprilTag per hand-off, pose in the station's CAD | all |
| Docking lane | 100 mm gap along the bench front, straight approach from beyond the bench end; a station partway along a lane (the optical station here) docks facing the bench, with its VL-marker against the bench front, so no marker stands in a lane | facility (issue 25) |
| Gas cabinet | at least 500 mm from every robot part; placed away from the route (northeast corner here) | safety (issue 25) |
| Robot commands and status | only through documented interfaces: UR RTDE or the UR ROS 2 driver, and MiR's REST API (REQ-714); the scheduler and drivers are the autonomy task's | autonomy (issue 24) |
| Hand-off handshake | the station reports ready (tray out, carrier at or below 60 °C, door open) before the robot moves in, and the robot reports clear before the station moves (REQ-704, REQ-705) | autonomy (issue 24), growth, mechanical |
| Transfer record | one entry per transfer: carrier code, station, time, dock pose, fiducial correction, gripper width and force, in the run record's format (REQ-710) | autonomy (issue 24) |

### 4.4 What the checks found, and the fixes

| Check | First run | Fix |
|---|---|---|
| Route | The base turned in place beside benches (a 494 mm turning radius against a 390 mm offset) | Straight docking lanes along each bench front, entered from beyond the bench end; turns only in open floor |
| Interference | The wrist hit the balance's 300 mm draft shield; the forearm hit the test enclosure's door header | A 150 mm shield with a 260 x 200 mm opening; a 600 x 700 mm door with the stage 300 mm behind it |
| Keep-out | The upper arm crossed the growth enclosure face by 8 mm | The tray sticks out 150 mm instead of 110 mm (closest approach now 22 mm) |
| Interference | Finger tips came 1.5 mm from the tray and the stage | The carrier sits on 6 mm pads and the V-inserts reach 2 mm under it (4 mm clearance) |
| Interference, keep-out (rev B) | With the real tool frame the IK took a flipped-shoulder branch (q2 near −198°) and reached through the bench and the balance shield | Elbow-up joint limits in the IK (q2 in [−180°, 0], q3 in [0, 180°]) |
| Interference (rev B) | The optical station's VL-marker, on the floor ahead of a robot docked along the west lane, stood in the lane to the hotel (−40 mm) | That station docks facing the bench, its marker against the bench front (20 mm from the passing robot) |
| Keep-out (rev B) | A joint-space move from the approach via to the hand-off bowed the wrist 6 mm toward the growth face (17 mm against 20) | Straight-line moves between via points (UR MoveL) |
| Pockets (rev B) | Pod pockets nearest the tower: the forearm met the tower (−25 mm) and two were out of reach; the closed lid sat over every pocket; a lid hinged at the back stood where the camera goes | Pod moved 108 mm back on the deck grid; the check opens the lid; lid hinged on the long side |
| Pockets, interference (ER-FLEX reconstruction, PR 40) | The tower and the arm base are at the robot's rear (x = −247 mm), not the front: the pod at x = −250 sat inside the tower; the stow pose put the elbow 450 mm behind the robot; the mechanical dock moved 505 mm west and its VL-marker came under the hub-to-hotel leg (base 126 mm into it); with the pod at x = 135 the forearm met the top module (−38 mm) and the IK missed the near column by 23 mm, and a lid open on −y stood in the forearm's path (−9 mm) | Arm mount, module mass and center of mass read from the reconstruction; pod at x = 235 on the measured 100 mm grid (plate 218 mm wide, bolts at ±100), lid hinged on +y; stow pose turned 180° to fold over the deck; route hub moved from y = 2300 to 2700 |

### 4.5 Checks ([`out/checks.md`](out/checks.md))

Rev B, on the makers' geometry (UR12e meshes, Robotiq Hand-E and coupling, D405, MiR250 and ER-FLEX, real
fingers and camera bracket):

| Check | Result | Planted fault that makes it fail |
|---|---|---|
| Reach (IK at every via point, base at ±9 mm and ±1.5° off the dock) | pass; wrist at most 708 mm from the shoulder (limit 1125) | docks 1.3 m from the benches (`--plant-fault reach`) |
| Interference (every frame of the path, 1,367 frames, 1.5 mm) | pass; closest: V-insert to the growth pads 2.3 mm, base to the charger 12.8 mm when docked, base to the optical VL-marker 21 mm passing in the lane | the keep-out fault also fails it |
| Keep-out (growth enclosure face, gas cabinet) | pass, 23 mm from the face (wrist 3), 774 mm from the gas cabinet | tray drawn inside the enclosure (`--plant-fault keepout`): fails at rev B (−117 mm; interference fails too) |
| Pockets (all 24 hotel and 6 pod pockets: IK, fingers open and closed, arm links) | pass; fingers 2.4 mm open and 2.3 mm closed from the plates and the other carriers; arm links 4 mm or more from the pod and the top module | no planted fault; the first rev B run failed it (pod too near the tower, lid closed over the pockets: 4.4) |
| Tip-over (0.3 g lateral at every frame; support polygon from the wheel and caster geometry, casters swung inward; ER-FLEX 95 kg with its center of mass 145 mm behind the robot's center) | pass, 10 mm margin on the sample path; 22 mm stowed with 12.5 kg | 12.5 kg straight out passes static in every direction (28 mm toward the rear, the least) but **fails with 0.3 g except forward (−104 mm rearward, −77 and −71 mm sideways)**: the proposed REQ-707 limits on reach, payload or acceleration are in `out/checks.md` |
| Pod mount (bolts on the ER-FLEX deck's 100 mm M6 grid; plate and open lid on the load deck) | pass; bolts on the holes, plate 198 mm from the tower and 26 mm from the deck's front edge | none |
| Placement clearance | pass after camera correction; **8.2 mm raw docking error exceeds the 1.5 mm pocket clearance** | pocket clearance 0.6 mm (`--plant-fault pocket`): fails at rev B (0.1 mm margin) |
| Route (footprint along every drive) | pass, 100 mm on the docking lanes | docks moved 1.3 m out (reach fault) |
| UR7e-920 instead of UR12e | **fails** at the hotel (rev A geometry): wrist 807 to 828 mm from the shoulder against a 776 mm limit ([`out/ur7e-reach.md`](out/ur7e-reach.md)) | a second fault that fails the reach check (`--arm ur7e`) |

Fasteners: straight head and hex-key paths are clear for the finger screws (outer two of the rack's three; the
web covers the middle hole), the bracket's M4 screws and the camera's M3 screws (`cad/parts/fingers`,
`cad/parts/camera_bracket`).

### 4.6 Measured vs. assumed

| Dimension | Source | Status |
|---|---|---|
| UR12e kinematics, link meshes | UR's ROS 2 description at `d2d53bb` (SHA-256 in `out/checks.md`) | maker's data |
| UR12e payload, reach, temperature, IP54 | UR12e-1300 tech sheet, updated Nov 2026 | maker's data |
| MiR250 footprint, mass, docking tolerance | MiR250 specification page, read 2026-12-09 | maker's data |
| MC250 height 840 mm, 147 to 174 kg, 4.5 h | distributor sheets | to confirm with the quote |
| MC250 top module: tower 836 mm, deck 357 mm, footprint 800 x 580; tower at the rear, arm base at x = −247 ± 6, deck grid 100 mm | ER-FLEX 250 spec sheet; reconstruction 16 (`cad/library/enabled-robotics/102450`, calibrated renders and video) | heights maker's data; layout measured; mass 95 ± 3 kg from the spec sheet's weights, its center of mass estimated at x = −145 ± 36, z = 486 ± 43 mm (the tower and deck split is not published) |
| MiR250 top interface 4 x M8 at (±235, ±145) | MiR250 User Guide 2.1, fig. 15.1 | maker's data |
| Hand-E and coupling geometry, finger and accessory hole patterns | Robotiq's STEP (cached, not committed) and the Hand-E manual's drawings | maker's data; reconstruction within 0.05 % |
| Wheel and caster contacts | DFKI's MiR250 URDF, casters swung inward by their 38 mm trail | open-source model of the maker's robot; MiR's own drawing would confirm it |
| Station geometry | placeholders | other tasks |

## 5. Requirements

Proposed robotics requirements REQ-701 to REQ-715 are in
[`requirements/requirements.yaml`](../../requirements/requirements.yaml), with risks in
[`requirements/risks.csv`](../../requirements/risks.csv). They use the 7xx block so they merge into
`requirements/` without clashing. `trace_check.py --dir requirements --bom
design/robotics/bom.csv` passes.

## 6. Phased plan

| Phase | When | Go/no-go | Fallback |
|---|---|---|---|
| 0. Proof of concept on borrowed hardware | before the proposal if possible, else month 1 | POC-701 reach mock-up; POC-702 docking plus fiducial correction within 0.5 mm; POC-703 carrier grip and placement ([`poc/`](poc/README.md)) | If the camera correction fails: touch calibration with the arm's force-torque sensor (also in POC-702), a kinematic docking plate at each station, or a fixed arm |
| 1. Quotes | December 2026 to January 2027 | MC250 with UR12e-1300 confirmed; second quote (FANUC IMR250); itemized quotes for the proposal | MiR250 plus our own top module |
| 2. Order | award month 1 | 60 to 120 day lead | |
| 3. Commission at the stations | months 4 to 6 | 200 transfers in a row without a failure (REQ-701) and the EHS risk assessment signed | Person loads the reactor; robot serves the balance and the test stage |
| 4. Closed loop | after the growth and test stations work | the loop chooses the substrate (SQ-72) | |
| 5. Assembly tier 1 | optional | screwdriver and leak-survey demos | Tier 0 only |

## 7. What not to claim

These follow the memo mapping's section 4.

- No robotics research: the arm and base are commercial. The contribution is in what they let the
  instrument measure.
- Not "fully autonomous": people change gas cylinders, approve the operating envelope, sign off
  safety, and load the hotel.
- Not a user facility.

## 8. Vendor parts behind the model

Library parts live in `cad/library/<vendor>/<part number>/` (`part.yaml` with the source of every feature
and its confidence, `build.py`, `render.png`); this project's own parts in [`cad/parts/`](cad/parts/).
Makers' files are fetched to the gitignored `cad/vendor-cache/` and never committed. The comparison of each
reconstruction against its maker's geometry is [`out/fidelity.md`](out/fidelity.md).

| Model part | BOM line | Geometry source | Fidelity |
|---|---|---|---|
| `ur12e_arm` | R1 | UR's ROS 2 meshes and kinematics at `d2d53bb` (BSD-3); tool flange (ISO 9409-1-50-4-M6) and base from UR's dimensioned drawings | 0.36 % (wrist 3 diameter); base 0.02 % |
| `mir250_base` | R1 | DFKI's `mir_robot` mesh (BSD-3) and wheel geometry; MiR's spec page and user guide | 0.06 % |
| `top_module` | R1 | ER-FLEX 250 from Enabled Robotics' spec sheet | heights and footprint as drawn (0 %); no public CAD |
| `coupling`, `hand_e_gripper` | R2 | Robotiq's STEP (cached) and the manual's drawings; the model uses the reconstruction | 0.01 % and 0.05 % |
| `d405_camera` | R4 | Intel's `realsense-ros` mesh (Apache-2.0) | 0.21 % |
| `charger` | R11 | MiR Charge 48V dimensions from IDEC's product page | 0 % on the published size; no public CAD |
| `fingers`, `camera_bracket`, `fiducials`, `vl_markers`, `carrier`, `hotel_rack`, `transport_pod` | R3, R5, R6, R7, R8, R9, R10 | this project's drawings, mated to the parts above (STEP in `out/parts/`) | checked by fit: [`out/checks.md`](out/checks.md) |

## 9. Open questions for the lab

These are for Rob and Sterling; vendor questions are in the
[quote draft](../../outreach/robotics/mir-ur-mobile-cobot-quote-request.txt).

1. **Rob:** do SQ-71 to SQ-73 match what you want to learn, and which should the proposal lead
   with? Whether to carry a robot at all is settled: Rob and Sterling are aligned on a mobile
   manipulator (Sterling, 2026-12-31, DEC-717).
2. **Decided (Sterling, 2026-12-12, DEC-711; reaffirmed 2026-12-31, DEC-717): a mobile base, not a
   fixed arm,** with an auto-charging parking spot. The UR12e-1300 and the MiR250 stay agent-proposed. The cell built on it (consumables, collision checks, MuJoCo runs) is [`cell/`](cell/README.md).
3. **Rob:** how big are the substrates (the model assumes 25 mm squares on a 60 x 30 mm carrier),
   and can a quartz carrier go into the hot zone, or must the substrate go in alone?
4. **Rob:** how many forests a week does the science need? That sets the transfer rate and whether
   one robot is enough.
5. **Sterling:** is autonomous assembly tier 1 worth $9,500 to $18,000, or is tier 0 enough for the
   demonstration?
6. **Sterling:** where will the instrument live (room, aisle widths, doors), so the layout and the
   route can be rechecked?
7. **Rob:** should the robot also carry samples to instruments outside the cell (an SEM or a Raman
   in a shared facility)? Sharing instruments is the strongest case for a mobile base in the
   literature (Dai et al. 2024), and it would change the route and the battery budget.

## Files

| Path | What it is |
|---|---|
| [`bom.csv`](bom.csv) | Robotics BOM rows (DAL LPBF format) |
| [`cad/model.py`](cad/model.py) | The cell model and its checks; the source of everything in `out/` |
| [`cad/parts/`](cad/parts/) | This project's drawn parts (fingers, camera bracket, carrier, hotel, transport pod, fiducial plate, VL-marker), each with `build.py` and `render.png` |
| [`cad/fidelity.py`](cad/fidelity.py), [`out/fidelity.md`](out/fidelity.md) | Reconstruction against the makers' geometry |
| [`cad/render_library.py`](cad/render_library.py), [`cad/turntable.py`](cad/turntable.py) | Part renders; the end-effector clip (on YouTube, unlisted: <https://www.youtube.com/watch?v=UAZUd5hCEa8>) |
| `../../cad/library/{universal-robots, mobile-industrial-robots, enabled-robotics, robotiq, intel-realsense}/` | Library parts for R1, R2, R4 and R11 |
| [`out/`](out/) | Renders, the animation, `checks.md`, part STEP files, `MANIFEST.json` |
| [`requirements/`](../../requirements/) | Candidate questions SQ-71 to SQ-73, requirements REQ-701 to REQ-715, risks |
| [`poc/README.md`](poc/README.md) | Proof-of-concept test plan (reach, docking and fiducial correction, grip, warm carrier, tip-over) |
| [`dfx-review.md`](dfx-review.md) | Design-for-X review |
| [`safety-open-items.md`](safety-open-items.md) | Robot hazards handed to the safety task |
| [`autonomous-assembly.md`](autonomous-assembly.md) | Scope for the robot assembling the instrument |
| [`literature/`](literature/README.md) | Precedent, with how each source was read |
| [`worklog.md`](worklog.md), [`decisions.csv`](../../decisions/decisions.csv) | Provenance for this task (to merge into the shared logs) |
| [`../../outreach/robotics/`](../../outreach/robotics/README.md) | Draft quote request to a MiR/UR distributor, for Sterling to send |

## How to regenerate

```bash
export PIP_TIMEOUT=600 PIP_RETRIES=2
/opt/hostedtoolcache/Python/3.12.*/x64/bin/python3 -m venv /tmp/cadvenv
/tmp/cadvenv/bin/pip install "cadquery==2.8.0" pyvista pillow imageio imageio-ffmpeg trimesh manifold3d python-fcl scipy
python cad/library/fetch_vendor_cad.py                                                     # makers' files into cad/vendor-cache/ (optional)
/tmp/cadvenv/bin/python design/robotics/cad/model.py --out design/robotics/out              # checks + STEP
/tmp/cadvenv/bin/python design/robotics/cad/fidelity.py                                      # out/fidelity.md
xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python design/robotics/cad/render_library.py  # render.png files
xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python design/robotics/cad/model.py \
    --out design/robotics/out --render --animate                                             # renders
python .claude/skills/bom-and-sourcing/scripts/bom_check.py design/robotics/bom.csv \
    --model-parts design/robotics/out/parts.txt
```
