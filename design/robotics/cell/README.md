# Robot cell: the mobile manipulator, its charging spot, consumables and simulated transfers

**Status (2026-12-12): checked design at `083a02a`, agent-proposed (PR 70, ping A).** Sterling decided on
2026-12-12 to use a mobile base, not a fixed arm (DEC-711), and a custom at-line indenter (DEC-524). This folder
builds the robot cell on those decisions and checks it: a UR12e-1300 on a MiR250 (Enabled Robotics ER-FLEX 250 top
module, Robotiq Hand-E, RealSense D405), an auto-charging parking spot (MiR Charge 48V), cameras, fire
extinguishers, the consumables and every transfer routed physically, an exact collision check of every sample of
the four sequences, and MuJoCo runs of the same sequences.

![The robot cell, CAD render, robot docked on its charger](out/stills/overview.jpg)

## What is in the cell

| What | Model | Where | BOM |
|---|---|---|---|
| Mobile manipulator | UR12e-1300 on a MiR250 with the ER-FLEX 250 top module (bought as the MC250); Robotiq Hand-E on the GRP-ES-CPL-077 coupling; RealSense D405 on the wrist | parks on its charger between runs | R1 to R3 |
| Transport pod | 6 pockets on the deck, lid hinged on the +y edge; forests travel covered (REQ-706) | on the ER-FLEX deck | robotics |
| Auto-charging spot | MiR Charge 48V on the east wall, its center at y = 1302 mm so that its charging plate (192 mm right of the center, as MiR builds it) lies under the docking line at y = 1110 mm; MiR's 2,800 mm of free space in front and 550 mm at each side, a 1.2 m straight docking lane, yellow keep-clear tape. The robot docks with the four pads under its front centered on the plate's four contacts (5.4 mm inside each strip, 2.4 mm at MiR's +/-3 mm docking error), which leaves its bumper 12.6 mm from the face (`dock.py`, DEC-716) | (6821, 1302) mm, wall face | R1, R11, R21 |
| Cameras (as byu-vcl's vertical lab) | 2 overview units (Pi 5 + Camera Module 3 Wide, NW and SE corners) and 5 station units (Pi 5 + HQ Camera, 16 mm lens) at the hotel, load-lock tray, indenter, balance and charger; the charger camera sits at 1.9 m, above the docked robot | see `cell.py` `CAMS` | R15 to R18 |
| Fire extinguishers | Amerex 330 (10 lb CO2, 10-B:C) on the south wall beside the door; Amerex 322 (5 lb CO2, 5-B:C) strapped on the robot's deck | farthest walk 7.0 m (NFPA 10: 9.1 m) | R19, R20 |
| At-line indenter's load shuttle (IF-17) | the seat rides a Zaber X-LSM150A between the punch (y = 470 mm) and the robot's hand-off (y = 600 mm) | south wall, isolation table | M93, M94 |
| Consumables cabinet, sealed CNT waste container, indenter tip rack | carriers, quartz parts, tips; spent forests and wipes | west wall; at-line station | (facility) |

The exit door swings out into the corridor (DEC-715; BYU Facilities and EHS decide).

## The four sequences

| Sequence | What the robot does | Plan time |
|---|---|---|
| S1 fresh coupon: hotel to growth tray | Undocks and drives to the sample hotel; the hotel's lid opens; reads the station's AprilTag with the wrist D405 and picks a fresh coupon's carrier; carries it in the fingers with the arm folded over the deck to the growth module and places it on the extended load-lock tray, which pulls in | 122.1 s |
| S2 grown forest: growth tray to the at-line indenter | The tray comes out; picks the grown forest, places it in the transport pod and closes the pod's lid (forests travel covered, REQ-706); drives to the at-line indenter, picks it from the pod and places it on the shuttle's seat at the load position; the shuttle carries it under the punch | 135.9 s |
| S3 unloading: tested forest to the hotel archive | The shuttle brings the forest back; picks it, places it in the pod, drives to the hotel; the pod's and the hotel's lids open; places it in an archive pocket | 126.5 s |
| S4 docking to charge | Drives to the MiR Charge 48V and docks onto its contacts in MiR's 44 s (MiR250 Specifications p. 5); the pads rest on the contacts, then the CAN handshake starts charging | 72.2 s |

The plan samples every 10 ms: base pose, six joint angles, finger opening, where the carrier is, the stations'
moving parts (load-lock tray, shuttle, lids) and a caption. Every arm move between a station and the pod goes
through a **hub**: the hand rises to at least 1,250 mm and pulls in to within 350 mm of the arm's base axis before
it turns (DEC-712). Each station's hub and vias are solved in one arm configuration, and every straight-line
sample's inverse kinematics is checked.

## Checks (`out/checks.md`)

**Result at `083a02a`: PASS.**

| Check | Result | What was measured | Limit and source |
|---|---|---|---|
| Reach | pass | 96 IK solves (hubs, approaches, picks and places); worst position error 0.000 mm; shoulder to wrist at most 877 mm | under 1125 mm (95 % of the upper arm plus forearm, UR12e-1300 kinematics); errors under 0.1 mm and 0.1 deg |
| Joint limits | pass | smallest margin to a hardware limit 21 deg; fastest joint at 60 % of its limit | UR12e-1300: +/-360 deg (elbow +/-180), 120 deg/s base and shoulder, 180 deg/s elbow and wrists (tech sheet) |
| Exact collision check | pass | 4,779 of 45,728 samples checked (381,668 distance queries), the rest covered by a continuous bound; 0 failing pairs, 0 unresolved intervals; closest approach S1 2.3, S2 2.3, S3 2.3, S4 12.4 | 1.5 mm between any robot part and anything in the cell (DAL's motion-replay threshold); the carrier may touch only the surface it is set on |
| Keep-outs (REQ-704) | pass | closest robot part to the growth enclosure: 23 mm (wrist 3, S1); the gas cabinet: 1723 mm (MiR250 base, S1) | growth enclosure 20 mm, gas cabinet 500 mm (REQ-704) |
| MuJoCo simulation | pass | carrier slip in the fingers at most 0.41 mm; set down within 0.37 mm of the plan; resting in the pod and hotel pockets within 1.76 mm per axis; joint torque at most 9 % of its limit | slip 0.5 mm, set-down 1.0 mm (agent-proposed); in a pocket 2.0 mm per axis (its 1.5 mm clearance plus MuJoCo's contact give); UR12e torque limits 330, 330, 150, 56, 56, 56 N m |
| Charging spot | pass | docked as MiR specifies: the four pads under the robot sit 5.4 mm inside the charger's contact strips (2.4 mm at MiR's worst docking error), the bumper 12.6 mm from the charger (9.6 mm worst); the charging plate's top (about 23 mm) under the robot's 25 mm ground clearance; 2,800 mm free in front; lane 2013 x 780 mm clear; 550 mm free each side; charger camera sees the docked robot: yes | MiR250 Specifications 2023: ground clearance 25 to 28 mm (p. 1), docking +/-3 mm (p. 4), 2,800 mm free in front (p. 5), 550 mm free each side (p. 8); MiRCharge 48V operating guide v1.3: pads on contacts 3 and 6 (pp. 17 to 19); gap over 1.5 mm; worked out in [`dock.py`](dock.py) (DEC-716) |
| Consumables routes (people) | pass | 8 of 8 routes have a path at the clear width they need (table below) | 711 mm on foot (OSHA 1910.37(a)(3)); 860 mm with a cylinder hand truck (agent-proposed) |
| Extinguisher distance | pass | farthest walk to an extinguisher 7.0 m | 9.1 m: NFPA 10 Table 6.3.1.1, a 10-B unit in an ordinary Class B hazard |
| Planted faults | pass | 9 of 9 planted faults caught (listed in `out/checks.md`; `pads` and `centered` are new for the docking fix) | each must make its check fail |

The full tables (cycle times, joints, the 20 closest approaches, MuJoCo, the consumables routing table and the
planted faults) are in [`out/checks.md`](out/checks.md); the raw numbers in [`out/results.json`](out/results.json).

## What failed, and how it was fixed

1. **First full exact check (hub-less plan):** joint moves from the growth tray's approach to the pod swept the
   hand 54 mm into the growth enclosure, the stow after a pod place swept the fingers through the extended
   load-lock tray, the stow at the at-line station went through its front (134 mm), the pod-to-hotel move swept
   the hand low over the west bench, and the MiR250 hit the exit door's leaf (the door swung into the room, in the
   base's turn into the at-line lane). Fixes: hub transfers with joint unwrapping (DEC-712), the tray retracting
   right after the pick, the door swinging out (DEC-715), and the hotel's open lid added as an obstacle.
2. **Second exact check and the first MuJoCo runs:** at the at-line station the folded upper arm swept through
   the enclosure's front posts by up to 225 mm: the robot docked with its arm base 390 mm from them. MuJoCo showed
   more: the place stopped 383 mm short of the seat and the carrier fell to the floor. The hub's inverse kinematics
   had picked a flipped-shoulder solution that stalled at the shoulder's bound, and the planner logged only the
   end points, so its reach check passed. Fixes: one IK branch per station (deepest via first, farthest from the
   bounds), every straight-line sample's error logged and checked, and the at-line dock 250 mm farther from the
   enclosure (DEC-713; the posts are then 707 mm from the arm's base axis, beyond the upper arm's reach).
3. **MuJoCo tracking:** the base lagged up to 533 mm and the wrists saturated, because the joints' passive damping
   exceeded the drives' force limits; with realistic damping the base tracks within 0.8 mm and the joints
   within 0.1 deg. The carrier crept 1.1 mm along the fingers: the model held it by friction alone, while the
   real fingers' V-inserts sit in the carrier's notches (see 6).
4. **Third exact check:** the arm passed everywhere, but the moved dock's VL-marker sat under the drive from the
   open floor to the hotel (0 mm). The open-floor turning point moved to (2300, 2700) mm; a 2-D sweep of every
   open-floor leg keeps 228 mm from everything.
5. **Charging-spot check:** the charger camera stood inside the side clearance at 1.45 m, below the docked robot's
   top (1.51 m with the arm stowed); it moved to 1.9 m.
6. **Final MuJoCo run:** the carrier slipped 1.8 mm in the fingers in S2 and 3.9 mm in S3 (limit 0.5 mm) and was
   set down up to 12 mm off. My stand-in for the notches, flat pads between end walls 0.3 mm away, failed once a
   place left the carrier 0.4 mm off: at the next pick a pad landed outside its wall, the fingers closed on the
   wall, and the carrier turned 12° in the hand. The fingers' 90° V-inserts and the carrier's 90° side notches are
   now modeled as drawn, so closing the fingers centers the carrier, as on the real part (slip now at most
   0.41 mm). The carrier also crept up to 3.5 mm across the pod's floor during drives. A real carrier would not
   slide at the MiR250's 0.4 m/s² (with friction 0.6 it needs about 6 m/s²), so this is most likely MuJoCo's soft
   contacts creeping, and the model had no pocket walls to stop it. With the pod's and hotel's walls as drawn it
   stays within 1.8 mm of its pocket's center along each axis (1.5 mm clearance per side), and the V-notch
   re-centers it at the next pick. The set-down limit (1 mm) now applies for the first second after release and
   throughout on the flat pads of the growth tray and the seat.
7. **Docking (PR 70, ping G):** the v3 video showed the MiR250 stopping 13 mm short of its charger. The 13 mm
   was a stop point typed into the robotics model, and the old check passed for any stop that left the contacts
   somewhere under the robot (about 80 mm of play). The cell also drew the charger with its plate centered, while
   MiR's plate sits 192 mm right of the charger's center, so the drawn robot stood beside the real plate.
   [`dock.py`](dock.py) now places the robot as MiR defines docking: its four pads, which move up and down (MiR250 User
   Guide 2.1, pp. 21 and 110) rest on the plate's four contacts (MiRCharge 48V guide, pp. 17 to 19), at least
   2.4 mm inside each strip even at MiR's +/-3 mm docking error. That stop leaves the bumper 12.6 mm from the
   charger's face; closing the gap to 0 would push the pads 7.2 mm off the short strips. The charger's center moved
   to y = 1302 mm so its plate lies under the robot's centerline (y = 1110 mm). S4 now takes MiR's 44 s to dock and
   S1 its 8 s to undock. The first full re-run then had 24 failing pairs: the new plate counted as an obstacle,
   and the robot's convex hull reaches the floor. The robot drives over the plate by design, so the plate is out
   of the collision check, and the dock check instead tests that the plate's top stays under the robot's 25 mm
   ground clearance (MiR250 Specifications, p. 1). Two new planted faults check the fix: `pads` (the robot stops
   10 mm short) and `centered` (the charger back where it was).

## Consumables and transfers

Every consumable has a home and a route: the robot's transfers are the four checked sequences; the person's
transfers (coupons in, forests out, waste, quartz parts, tips, gas cylinders) are routed on a 20 mm floor grid
with the robot parked on its charger, at the clear width each needs (711 mm on foot, OSHA 1910.37(a)(3); 860 mm
with a cylinder hand truck). The table is in [`out/checks.md`](out/checks.md#consumables-and-transfers).

## Videos (YouTube, unlisted, for the playlist "Autonomous CNT growth instrument: design progression")

| Clip | YouTube (unlisted) | Contact sheet |
|---|---|---|
| S1, MuJoCo | [9RyVLT_7mhc](https://youtu.be/9RyVLT_7mhc) | [sheet](out/clips/S1_mujoco_sheet.jpg) |
| S1, CAD render | [bx2Gw0nLWCc](https://youtu.be/bx2Gw0nLWCc) | [sheet](out/clips/S1_cad_sheet.jpg) |
| S2, MuJoCo | [o91TkiQ8OEA](https://youtu.be/o91TkiQ8OEA) | [sheet](out/clips/S2_mujoco_sheet.jpg) |
| S2, CAD render | [7_H01WRINeQ](https://youtu.be/7_H01WRINeQ) | [sheet](out/clips/S2_cad_sheet.jpg) |
| S3, MuJoCo | [lO0Qz2ncM4U](https://youtu.be/lO0Qz2ncM4U) | [sheet](out/clips/S3_mujoco_sheet.jpg) |
| S3, CAD render | [23vcrfzbx-M](https://youtu.be/23vcrfzbx-M) | [sheet](out/clips/S3_cad_sheet.jpg) |
| S4, MuJoCo | [FRqHgCk-jbk](https://youtu.be/FRqHgCk-jbk) | [sheet](out/clips/S4_mujoco_sheet.jpg) |
| S4, CAD render | [-dZWbfJg10s](https://youtu.be/-dZWbfJg10s) | [sheet](out/clips/S4_cad_sheet.jpg) |
| Cell overview, CAD render | [91M_zJVZ8vA](https://youtu.be/91M_zJVZ8vA) | [sheet](out/clips/overview_cad_sheet.jpg) |
| Charging spot up close, CAD render | [Swgyo0bvYxo](https://youtu.be/Swgyo0bvYxo) | [sheet](out/clips/dock_cad_sheet.jpg) |
| Charging spot up close, MuJoCo | [3u3YUGUWGYU](https://youtu.be/3u3YUGUWGYU) | [sheet](out/clips/dock_mujoco_sheet.jpg) |

Each sequence is shown twice with the same timeline and camera: as simulated in MuJoCo (the carrier where the
physics put it) and as a CAD render of the meshes the collision check posed. Drives, waits and station moves play
faster than real time; the clock shows plan time.

## Run it

```bash
export CNT_VENDOR_CAD=off MUJOCO_GL=egl PY=/tmp/cadvenv/bin/python     # Python 3.12 venv (cad-and-visualization skill)
$PY design/robotics/cell/cache_layout.py          # the integrated cell's meshes, once (about 6 min)
$PY -u design/robotics/cell/run.py                # plan, exact check, MuJoCo, charging spot, routes (about 10 min, 4 cores)
$PY design/robotics/cell/run_faults.py            # each planted fault must fail (about 20 to 30 min)
$PY design/robotics/cell/report.py                # out/checks.md
xvfb-run -a $PY design/robotics/cell/render.py clip --kind cad --seq S1     # and mujoco, S2 to S4, overview, dock
$PY design/robotics/cell/render.py encode --clip S1_cad
```

CAD frames take about 0.5 s each and MuJoCo frames about 1.5 s (software EGL, shadows and reflections off); `--part 0/2` and `--part 1/2` split a clip between two processes (a MuJoCo render holds about 5 GB).

Needs `python-fcl`, `trimesh`, `mujoco`, `shapely`, `scipy`, `pyvista` (and `fast-simplification` for the
render's decimation); MuJoCo renders through software EGL (`libegl1 libegl-mesa0`).

## Files

| File | What it does |
|---|---|
| `cell.py` | The cell: the integrated layout (`cache_layout.py`), the at-line station with its load shuttle, room items, cameras, extinguishers, consumables homes; every number with its source in `CELL` and `ROOM` |
| `plan.py` | Plans S1 to S4 (drives, hubs, straight-line moves, grips, station events) |
| `check.py` | Exact signed distances (python-fcl) for every sample, interval bounds between samples, the REQ-704 keep-outs; forked workers |
| `mujoco_sim.py`, `robot_mjcf.py` | The MuJoCo model (robot, cell, carrier as a free body) and the simulation |
| `routes.py` | Floor routes for people and carts, the extinguisher walking distance |
| `run.py`, `run_faults.py`, `report.py` | Run everything, the planted faults, and `out/checks.md` |
| `render.py` | Stills and 1920 x 1080 clips (MuJoCo and pyvista), contact sheets |
| `render_path.py` | S1 under the planned-path rule (issue 112): the tool and base paths drawn in 3D, a camera that follows the hand, every drawn frame checked again first, problems on the last card; lab layout only ([`../../lab-layout/out/cell/path/`](../../lab-layout/out/cell/path/)) |

## Not covered, and open

- The four sequences are the ones Sterling listed; the full sample path also visits the balance (before and after
  growth), which these sequences skip, so REQ-708's 15 minutes per sample is not checked here.
- The pod and hotel lids open and close as station events (2 s), not arm motions; what opens them is open.
- The plan docks exactly. MiR docks within +/-3 mm and +/-0.5 deg: the dock check allows for the 3 mm (the pads
  keep 2.4 mm on their contacts), and at the stations the wrist D405 reads each station's AprilTag and corrects the
  hand-off (POC-702, DEC-705). The charging plate's 22 mm height is an estimate from MiR's drawings; if it is over
  24 mm the robot's underside would touch it, and the dock check fails.
- MuJoCo measures convex hulls, so its clearances are conservative; the exact check is the authority. Its soft
  contacts let a resting carrier creep during drives (bounded by the pocket walls here); the growth tray's and the
  seat's locating features are not drawn yet, so there the carrier rests on flat pads.
- IF-17 stays open until the mechanical model adopts the shuttle (DEC-714); IF-01 (carrier format) is open, and
  this cell uses the 60 x 30 mm quartz carrier on 6 mm pads.
- The environment is the integrated cell with vendor CAD off (reconstructions); the balance, optical station,
  room and door are other tasks' placeholders.
