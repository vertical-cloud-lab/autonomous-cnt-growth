# Work log: robotics (issue 23)

Newest at the top. One entry per session or agent run. This log records work and working decisions;
approvals are quoted in [`decisions.csv`](../../decisions/decisions.csv) once a person gives them. It is kept inside
`design/robotics/` while other tasks run in parallel, to merge into the shared log later.

## 2026-12-11: Claude, integration pass on PR 40 (robotics and safety worker), hand-offs R1 to R3

- **Asked for:** the lead of the PR 40 integration pass: apply reconstruction 16's hand-offs (MiR250, MiR Charge
  48V, ER-FLEX 250 top module) so the robotics model uses them and its checks pass
  (`design/integrated/fidelity/handoffs-pr40.md`, rows R1 to R3).
- **Changed:**
  - `cad/model.py` PARAMS read the top module from `cad/library/enabled-robotics/102450`: arm mount
    x = -247 (was +258; the tower is at the robot's rear), module 95 kg (was 81.5) at (-144.5, 0, 486)
    (was (98, 0, 490)).
  - Stow pose turned 180 deg (base joint pi) so the folded arm lies over the deck; with the base joint at 0 the
    elbow stood 450 mm behind the robot.
  - Transport pod (`cad/parts/transport_pod`): x = 235 on the deck's measured 100 mm M6 grid (was -250, inside the
    tower), bolts at (+/-100, +/-100) (was +/-75 on an assumed 50 mm grid), plate 259 x 218 (was 200 wide), lid
    hinged on the +y edge (the forearm crossed a lid open on -y by 9 mm). New check `pod_mount`.
  - Route hub y 2300 -> 2700: the mechanical dock moved 505 mm west with the arm, and its VL-marker came under the
    hub-to-hotel leg (base 126 mm into it).
  - Tip-over check: the stowed arm with 12.5 kg, the arm straight out in four directions, and a table of the
    REQ-707 limits (largest reach per payload, largest payload and lateral acceleration at full reach).
- **Found:** all eight checks pass (`out/checks.md`). Sample-path tip margin at 0.3 g fell from 24 to 10 mm.
  12.5 kg at full reach with 0.3 g fails except forward (-104 mm rearward, -77/-71 mm sideways); proposed limits
  for REQ-707 are in `out/checks.md` and the integration report. They depend on the module's center of mass
  (an estimate, +/- 36 mm): 36 mm further back shrinks the 2 kg rearward reach from 574 to 355 mm.
- **Not done:** `out/fidelity.md` (MiR250 reconstruction changed in reconstruction 16) and `out/ur7e-reach.md`
  were not re-run; `out/sample_path.mp4` and `.gif` were not re-made and still show rev B before this pass (the
  stills were re-rendered in a second process after the combined `--render` run lost its X server).

## 2026-12-10: Claude, agent run, fidelity task 6 of 11 ([Actions run 48443841817](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48443841817))

- **Asked for:** Sterling, PR 38: make every robotics BOM line faithful (UR12e-1300 and MiR250 from the
  makers' CAD, the MC250's own top module, Hand-E and its UR coupling, MiR Charge 48V, tool changer and
  screwdriver options, and the hotel, carriers, pod, camera bracket and fiducials as drawn parts that mate
  with the real fingers and flanges), model the ISO 9409 flange and the top-module mounting, and re-run the
  reach, tip-over and sample-path checks on the real geometry.
- **Changed:**
  - `cdb0ed3`: library parts for the UR12e-1300 (UR's ROS 2 meshes; flange and base from UR's drawings),
    MiR250 (DFKI mesh and URDF wheel geometry) and D405 (Intel mesh).
  - `ce79992`: Robotiq Hand-E (HND-GRP) and GRP-ES-CPL-077 from the manual's drawings, checked against
    Robotiq's STEP (cached, not committed: Robotiq's site terms forbid redistribution); fingers on the
    Hand-E racks; camera bracket on its M4 accessory holes.
  - `81ab25e`: transport pod on the ER-FLEX deck's M6 grid; hotel finger reliefs widened for the real fingers.
  - `ccbbc0d`: ER-FLEX 250 and MiR Charge 48V part files, the MiR250's 4 x M8 top interface, BOM part
    numbers (McMaster, DigiKey), `cad/fidelity.py`, and the model fixes below. `3c7ddf3`: `cad/turntable.py`.
  - `6efb383`, `c2a68bb`: fingers on the rack's two outer screws (the fastener-access check found the web over
    the middle hole), UR base holes on the ER-FLEX tower top, render fixes. `61aee83`: library renders (the
    Robotiq ones as reconstructions only, since Robotiq's terms forbid publishing its materials) and
    `out/fidelity.md`. The commit with this entry: rev B outputs in `out/` and README rev B.
  - Clip on YouTube, unlisted: <https://www.youtube.com/watch?v=UAZUd5hCEa8> (end effector rebuilt from
    drawings beside the makers' CAD, including Robotiq's STEP; uploaded before the renders were switched to
    reconstruction only, so Sterling may want to remove it).
- **Found:**
  - Fidelity: every bounding-box axis within 0.4 % of the maker's geometry (UR flange 0.36 %, D405 0.21 %,
    MiR250 0.06 %, Hand-E 0.05 %, coupling 0.01 %). The coupling reconstruction is solid where Robotiq's
    part is pocketed (53.1 against 41.4 cm³).
  - The real Hand-E closes along the coupling's dowel axis (UR tool0 x), so the model's tool frame is
    tool0 turned −90° about z; TCP 153.2 mm from the flange (11.0 seat + 100.7 to the racks + 45 fingers, less
    3.5 from the fingertips up to the carrier's mid-plane).
  - With the real geometry the first full run failed interference, keep-out and pockets: an IK branch
    through the bench (fixed with elbow-up joint limits), a VL-marker standing in the west lane (the
    optical station now docks facing the bench), a 6 mm wrist bow toward the growth face during a
    joint-space approach (straight-line moves between vias), and pod pockets too close under the arm
    (pod moved 108 mm back, lid hinged on its long side). Details in README 4.4.
  - Rev B checks all pass: reach (wrist at most 696 mm from the shoulder, limit 1125, with the dock off by
    ±9 mm and ±1.5°), interference (1,346 frames at 1.5 mm), keep-out (23 mm from the growth face), pockets
    (30 of 30; fingers 2.3 mm or more from plates and carriers), tip-over (24 mm margin on the path;
    still −74 mm with 12.5 kg straight out sideways at 0.3 g), clearance (the camera correction is still
    required), route. Planted faults at rev B: `--plant-fault keepout` fails keep-out (−117 mm) and interference;
    `--plant-fault pocket` fails clearance (0.1 mm margin); the reach fault was not re-run.
- **Decided (working):** the reconstructions, not the makers' files, go into the model, so a fresh clone
  runs offline; makers' files only feed the fidelity check and renders. Elbow-up IK limits.
- **Unsure / blocked:** the UR12e's female tool connector is in no public UR mesh (UR's meshes are the
  UR10e's older male connector); the ER-FLEX module's mass split and deck grid pitch are estimates; MiR's
  dimensioned charger drawing and Enabled Robotics' CAD are behind sign-ins (not used); the tool changer
  (R13) and screwdriver (R14) options are not modeled; the pod lid's opening motion is not simulated.
- **Next:** the integration pass applies the BOM rollup and requirement/decision changes listed in the
  PR 38 report; MiR's tip-over chart for the MC250 would replace the module mass estimate.
- **Time:** agent about 3.3 h of wall-clock (00:55 to about 04:15 UTC); person 0 h.

## 2026-12-09: Claude, agent run ([Actions run 48254358578](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48254358578))

- **Asked for:** task 7 of the issue 9 kickoff, handed off in issue 23 (the super-Claude workflow,
  approved by Sterling): a UR10e or UR12e on a MiR250, its compatibility, payload, reach, price, lead
  time and safety near hot zones and flammable gas; scope for autonomous assembly; a design-for-X
  review, a proof-of-concept plan, cell renders or an animation of one sample's path, and BOM rows.
- **Changed:**
  - Round 0 (`e39df3e`): first BOM rows, MC250 package with build-up price and options.
  - Round 1 (`74305de`, `a732db2`): cell model `cad/model.py` with UR's ROS 2 kinematics and meshes
    (`d2d53bb`, SHA-256 recorded), six checks, renders; README in the LPBF order.
  - `4de9f8d`: candidate questions SQ-71 to SQ-73, REQ-701 to REQ-715, RISK-701 to RISK-713, POC plans
    POC-701 to POC-706.
  - `9822831`: design-for-X review, safety open items for issue 25, autonomous-assembly scope.
  - `4ab2f16`: literature notes. `572a49b`: decision log, this work log, the touch-calibration
    fallback in POC-702, the distributor quote draft under `outreach/robotics/`.
  - `2697b2a`, `ed8ec84`, `f2b86ff`: README round 2 (UR7e result, precedent, interfaces for the
    autonomy task), a shorter quote draft, cringe-filter and memo-quote fixes.
  - `a0d9b8f`: FXAA for the animation frames. The first animation run used SSAA at 4.3 s a frame and
    would have hit its 50-minute timeout, so it was stopped and rerun (1.5 s a frame).
  - `a87d6be`: outputs in `out/` with `MANIFEST.json` (renders, the MP4 and GIF, checks, the UR7e
    comparison, rev A part files). The MP4 is also on YouTube, unlisted:
    <https://www.youtube.com/watch?v=u57TF-3vG_Y>.
- **Found:**
  - First model run failed three checks: the base turned in place beside benches (route), the wrist
    hit the balance draft shield and the forearm the test door header (interference), and the upper
    arm crossed the growth enclosure face by 8 mm (keep-out). Fixed with docking lanes, a 150 mm
    shield with a 260 x 200 mm opening, a 600 x 700 mm door, and a tray 150 mm out from the face.
    Finger tips at the 1.5 mm threshold were fixed with 6 mm carrier pads. Details in README 4.4.
  - All six checks pass (at `a732db2`, and again at `a0d9b8f` in `check_all.py`). Planted faults fail
    them: `--plant-fault keepout` (keep-out and interference), `pocket` (clearance), `reach` (reach,
    interference and route, rerun at `a0d9b8f`), and `--arm ur7e` (reach at the hotel: 807 to 828 mm
    against a 776 mm limit).
  - Raw docking error reaches 8.2 mm at the carrier against 1.5 mm of pocket clearance, so a
    station-level correction is required, not optional.
  - Tip-over: 40 mm margin on the sample path; a 12.5 kg payload straight out sideways fails at
    0.3 g (−79 mm), so heavy assembly parts move slowly or with the arm folded.
  - Precedent (full text read): Burger et al. 2020 got ±0.12 mm with touch calibration after
    ±10 mm from navigation; A-Lab's arms load box furnaces after cooling.
- **Decided (working):** docking lanes rather than turning beside benches; carrier on 6 mm pads;
  hotel at 916 mm; one quote request to one MiR/UR distributor for every robot line. Bigger choices
  are DEC-701 to DEC-706, all agent-proposed.
- **Unsure / blocked:**
  - Edison refused login (HTTP 403 Forbidden, four tries at 07:54 to 07:55 UTC); the literature pass
    is manual. The Lunt 2024 PDF returned 403 (abstract-only).
  - Prices are listed or estimated, not quoted; vendor pages were read from the runner, not through
    the lab Pi.
  - Station geometry (growth tray, balance, test stage) is a placeholder until issues 19 to 21 set it.
  - The wheel contact polygon (60 mm inset) is assumed; the tip-over margin depends on it.
  - Whether the forest changes between growth and test (SQ-73) needs literature the science task owns.
- **Next:** Sterling sends the distributor draft; Rob answers README section 9; the growth, balance
  and mechanical tasks confirm or change the interfaces in README 4.3; POC-702 once a robot is
  available.
- **Time:** agent about 1.3 h of wall-clock (07:43 to about 09:00 UTC: survey, model and checks,
  renders, documents); person 0 h so far.
