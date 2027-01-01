# Lab layout: the robot cell in Rob's lab (two benches and a fume hood)

**Status (2026-12-12): agent-proposed (PR 70, ping F) and checked; nobody has compared it with the real room yet.**
Sterling's comments on video v3 asked for real lab furniture instead of idealized tables and for tighter spacing. He
suggested copying Rob's lab, "sort of two long lab benches and a fumehood" (4:40), as the default (11:08). This folder
lays ping A's robot cell (design/robotics/cell) out that way, with real benches and a real hood. It packs them as
tight as the MiR250's published spacing and the codes allow, then re-runs every one of ping A's checks with ping A's
own scripts.

**Update (2026-12-31, DEC-939):** after a call with Rob, Sterling says the tidy room, a room cleared for the instrument
as an autonomous lab, is now the most likely home, and that it has a fume hood. Rob's lab becomes the fallback. The
plan here keeps its assumed shape until the tidy room is measured; with option C and the sputter module it needs
8.3 × 5.1 m, hood included ([`site-requirements.md`](site-requirements.md)).

**Update (2027-01-01, issue 119):** with the shared load lock that Rob and Sterling agreed on (DEC-214 option B), the
sputter module stands on the growth module's lock instead of at its own robot station, and the plan's 31 rules pass
in 6.05 × 5.80 m (35.1 m²), hood included ([`shared-lock/fit/out/fit.md`](../substrate/shared-lock/fit/out/fit.md)).
The 8.3 × 5.1 m above was option A, with two load locks.

![Floor area before and after: 35.0 m² to 27.9 m²](out/floor_area_before_after.png)

## The plan

Room 6.0 × 4.65 m = **27.9 m²** (ping A: 7.0 × 5.0 m = 35.0 m², 20 % less), ceiling 3.0 m. One robot lane runs
east to west through the middle (y = 2,400 mm); the stations line both sides. The charger's docking line is 400 mm
south of the lane (y = 2,000 mm), which keeps the 2,800 mm MiR asks for in front of a charger clear of the growth
module's docking marker.

| Where | What | Model |
|---|---|---|
| South wall, west | Bench S1 with the sample hotel and the balance | Uline H-11220, 72 × 30 in., top at 35 in. (889 mm), BOM LL1 |
| South wall, middle | Sealed CNT waste container | ping A's placeholder |
| South wall, east of S1 | Bench S2 with the at-line indenter | Uline H-11221, 72 × 36 in., top at 29 in. (737 mm), BOM LL2 |
| South wall, east | Exit door (36 in., swinging out), Amerex 330 extinguisher | |
| North wall, west corner | Fume hood on its base cabinet (Rob's lab has one) | Labconco Protector XStream 4 ft, 110410000 (option LL3, LL4) |
| North wall, middle | Growth module enclosure, load-lock tray facing the lane | ping A's enclosure |
| North wall, east | Gas cabinet | Matheson 1179F (safety SF22) |
| North-east corner | Consumables cabinet | ping A's placeholder |
| East wall | MiR Charge 48V, safety panel | robotics R11; control BOM |

Utilities drawn in the 3-D cell: exhaust drops (gas cabinet, growth enclosure, hood), the five process gas lines
along the north wall at 2.15 m, outlets, and the lane's floor tape. Every dimension and utility the plan depends on is
a checkbox in [`ROOM-NEEDS.md`](ROOM-NEEDS.md), with a short note on the tidy-room option.

## What sets the room's size

`check_layout.py --search` shrinks one side at a time by 25 mm until a rule fails
([`out/layout_search.json`](out/layout_search.json)):

- **Width 4,650 mm** (25 mm to spare): one step narrower and the robot's path enters the 1.0 m zone in front of the
  hood's sash. Without the hood, the width could shrink only another 50 mm before the growth module's
  docking marker enters MiR's 1,450 mm corridor.
- **Length 6,000 mm** (no spare): one step shorter and MiR's 1,800 mm turn circle at the at-line entry hits the
  charger.
- **The charger's docking line** is set by MiR's free space in front of a charger (2,800 mm, over the unit's width
  plus 550 mm each side, as `design/robotics/cell/dock.py` checks it). Any line from about y = 1,880 (the safety panel)
  to 2,125 mm (the growth marker) works; the plan uses 2,000.

## Checks

| Check | Script | Lab plan | Ping A's plan |
|---|---|---|---|
| Plan-view rules (MiR corridor and pivot circle, docking-marker zones and wall spacing, the charger's front space, sides and wall distances, REQ-704 gas keep-out, hood face zone and door distance, NEC 110.26, gas cabinet front, door landing, overlaps) | `check_layout.py` | 31 of 31 pass | (not run) |
| Exact collision check of every sample (FCL distances at every 10th sample, interval bounds between them, 1.5 mm) | ping A's `check.py` via `run.py` | 0 fails and 0 unresolved intervals in 42,395 samples; closest 2.3 mm (S1 to S3), 12.4 mm (S4) | 0 fails in 45,728; same minimums |
| REQ-704 keep-outs | `check.py` | growth face 22.9 mm (limit 20), gas cabinet 604 mm (limit 500) | 22.9 mm, 1,723 mm |
| Reach | `plan.py` | 96 IK solves, wrist at most 873 mm out (limit 1,125) | 877 mm |
| Joint limits | `plan.py` | nearest hardware limit 24° away (elbow) | 21° (shoulder pan) |
| MuJoCo transfers | `mujoco_sim.py` | carrier slip at most 0.39 mm (limit 0.5), set-down within 0.34 mm (limit 1.0) | 0.41 mm, 0.34 mm |
| Charging spot, MiR's rules (ping G's `dock.py`) | `run.py` dock check | passes: pads 5.4 mm inside the contacts (2.4 mm at MiR's ±3 mm docking error), bumper 12.6 mm from the face, 2,800 mm in front and 550 mm each side free | same pads and bumper |
| People's routes and extinguisher travel | `routes.py` | 9 of 9 routes (a hood route added); farthest walk to an extinguisher 6.0 m (limit 9.1 m) | 8 of 8; 7.0 m |
| Planted faults | `run_faults.py` | 9 of 9 caught, the two new dock faults included (pads 4.6 mm off their contacts when the robot stops 10 mm short; 182.5 mm off with the charger drawn centered) | 9 of 9 caught (ping A's record, with the parts-kit run's two dock faults) |
| Clip cameras: none behind the lab's drawn north and west walls | `check_cameras.py` | 0 of 2,912 frames (S1 to S4) | (not run) |
| Clip frames: whole 1920 × 1080, no label alternating between two spots | `check_frames.py` | 6,108 frames in nine clips, all whole; 1 flagged: in S2's MuJoCo clip (frame 575) two labels sit about 30 px off for one frame where the arm's label crowds them (looked at, kept) | (not run) |
| Cycle time S1 / S2 / S3 / S4 | `plan.py` | 105.9 / 130.7 / 115.2 / 71.6 s (423 s) | 122.1 / 135.9 / 126.5 / 72.2 s (457 s) |

S4 includes MiR's 44 s to dock and S1 its 8 s to undock (ping G's fix). `run.py` records HEAD only, so the official
run and the planted faults were re-run after the lab code was pushed. Their results name
[91e9165](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/commit/91e9165) or
[a4fa1d7](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/commit/a4fa1d7); the second adds only the lab's
rendering code (camera and labels) and other runs' folders, so the checks are the same.

Results: [`out/layout_checks.json`](out/layout_checks.json), [`out/cell/results.json`](out/cell/results.json),
[`out/cell/checks.md`](out/cell/checks.md), [`out/room_calcs.json`](out/room_calcs.json).

### What failed, and the fixes

The first exact check on the lab plan found two collisions. Both came from the robot meeting the hotel and the growth
module from a different side than in ping A:

1. **The forearm touched the hotel's open lid (0.0 mm) at the S1 pick.** The hotel part hinges its lid on the plate's
   -x edge, which faced away from ping A's robot; on bench S1 that edge is beside the arm. The lab cell hinges the lid
   on the edge away from the robot (south) instead (DEC-935).
2. **The upper arm entered the growth enclosure by 7.1 mm while stowing in S2.** Here the station is on the robot's
   left (the docking marker's leg must stay out of the lane), so the stow from the pod swings the upper arm toward the
   enclosure. The dock moved 50 mm farther from the face (DEC-936); the closest approach is now 22.9 mm.

Repeated drive poses (zero-angle turns) also gave equal time stamps; the lab's drive poses drop them.

Two more came later:

3. **The at-line standoff planted fault was missed.** The lab cell set the at-line dock from its own plan, which
   overrode the fault's change to the robotics model. The lab dock follows the fault (`lab_cell.ATLINE_STANDOFF`),
   and the fault fails as it should: the forearm enters the at-line enclosure by 43 mm.
4. **The parts-kit run's dock fix (18834c1, DEC-716)** docks the robot with its pads on the charger's contacts and
   hangs the wall unit 192 mm north of its plate, as MiR draws it. Its check adds MiR's 2,800 mm in front of a
   charger. On the lab plan that zone covered 274 mm of the growth module's docking marker, so the charger's docking
   line moved 400 mm south (DEC-938). The trip back to the charger then needs two turn spots on the lane (it turns
   around west of the at-line marker, then leaves the lane at x = 3,200), and the plan's trip search now also tests
   MiR's corridor on every leg. The lab cell takes the charger, its plate and contacts from `dock.py` as they are.
5. **Half a second of S2 and S3 showed a wall from outside.** Ping A's renderer blends two shots by orbiting the look
   point. On the lab plan the room shot and the at-line shot face each other, so the orbit swung the camera behind
   the drawn north or west wall (17 frames in S2, 16 in S3). The lab's renders move the camera in a straight line
   instead (`lab_cell.blend_straight`), and `check_cameras.py` checks every frame's camera.
6. **Labels jumped between frames.** The first lab clips were drawn by two processes (even and odd frames), each
   with its own memory of where each label sat, so in S1 to S3 a label could alternate between two spots from one
   frame to the next (58, 56 and 209 frames). Each clip is now drawn by one process, and the lab's labeler
   (`lab_cell.sticky_labeler`) keeps a label on its side out to 250 px before it tries another side.
   `check_frames.py` then finds one such frame in 6,108: in S2's MuJoCo clip two labels sit about 30 px off for one
   frame where the arm's label crowds them. That clip went up with it.

## Clips

Unlisted on the BYU Vertical Cloud Lab channel, each drawn by one process from the cell as checked.
[`V4-HANDOFF.md`](V4-HANDOFF.md) has what each shows, the numbers with their sources and narration lines.

| Clip | Tag | Video | Length | Contact sheet |
|---|---|---|---|---|
| Overview of the lab plan | RENDER | [NcJe108tX54](https://youtu.be/NcJe108tX54) | 18.9 s | [sheet](out/cell/clips/overview_cad_sheet.jpg) |
| S1 hotel to growth tray | RENDER | [-yQtbAJKs0E](https://youtu.be/-yQtbAJKs0E) | 42.9 s | [sheet](out/cell/clips/S1_cad_sheet.jpg) |
| S2 forest to the at-line indenter | RENDER | [ZpkKmkxU-Rc](https://youtu.be/ZpkKmkxU-Rc) | 66.9 s | [sheet](out/cell/clips/S2_cad_sheet.jpg) |
| S3 forest back to the hotel | RENDER | [t4ZL6yPkBvs](https://youtu.be/t4ZL6yPkBvs) | 63.5 s | [sheet](out/cell/clips/S3_cad_sheet.jpg) |
| S4 back onto the charger | RENDER | [3tzTLpuQo1g](https://youtu.be/3tzTLpuQo1g) | 20.9 s | [sheet](out/cell/clips/S4_cad_sheet.jpg) |
| S1 | SIMULATED | [l1VZjr1746A](https://youtu.be/l1VZjr1746A) | 42.9 s | [sheet](out/cell/clips/S1_mujoco_sheet.jpg) |
| S2 | SIMULATED | [cgtCGNLt4hk](https://youtu.be/cgtCGNLt4hk) | 66.9 s | [sheet](out/cell/clips/S2_mujoco_sheet.jpg) |
| S3 | SIMULATED | [ghMpBBJZLx8](https://youtu.be/ghMpBBJZLx8) | 63.5 s | [sheet](out/cell/clips/S3_mujoco_sheet.jpg) |
| S4 | SIMULATED | [KZIfSn59Rrc](https://youtu.be/KZIfSn59Rrc) | 20.9 s | [sheet](out/cell/clips/S4_mujoco_sheet.jpg) |

## Safety numbers that change with the smaller room

`room_calcs.py` runs `design/safety/safety_calcs.py` with this room (83.7 m³ instead of its 126 m³ candidate):

- a whole size 300 argon cylinder leaves **18.65 % O2** (19.38 % before), under OSHA's 19.5 %, so the fixed O2
  monitor already in the safety BOM (SF16) is required (REQ-922);
- a full hydrogen release through the cylinder's 0.004 in. orifice, well mixed at 6 air changes an hour, reaches
  14.5 % of the lower flammable limit (limit 25 %);
- the five process gas lines need about 21 m of tubing; the growth BOM's G33 buys 18.3 m.

## Decisions for Sterling (agent-proposed)

All nine are in [`decisions/decisions.csv`](../../decisions/decisions.csv); no requirement was edited.

- DEC-930: the layout
- DEC-931: MiR's spacing in place of REQ-709's 100 mm gap
- DEC-932: the hood's place, and its role for CNT handling
- DEC-933: bench models and heights
- DEC-934: the optical placeholder and the DMA 850 option left out of the room
- DEC-935: hotel lid hinges on the edge away from the robot
- DEC-936: growth dock 50 mm farther out
- DEC-937: REQ-930's 40 m² to 28 m²
- DEC-938: the charger's docking line 400 mm south of the lane, for MiR's 2,800 mm in front of it

## Open questions

- **Rob's real room:** length, width, ceiling, door, the benches' sizes and heights, the hood's model and wall,
  which wall is outside or a shaft, exhaust capacity, circuits. `ROOM-NEEDS.md` is the list to measure.
- **MiR's spacing:** whether a station's own bench may lie in its docking marker's 2,400 mm front zone, where the
  500 mm wall spacing is measured from, and whether the charger's 2,800 mm front space spans the unit's width plus
  550 mm each side (as `dock.py` reads it) or only the robot's path (ROOM-NEEDS.md section 7).
- **DEC-960's 72-pocket hotel** (1,042 mm long) would push the balance off bench S1.
- **The charger's circuit:** at up to 35 A of 48 V charge, a 120 V 20 A circuit may be too small for a continuous load;
  208 V is the safer request (ROOM-NEEDS.md section 4).

## Running it

```bash
export CNT_VENDOR_CAD=off MUJOCO_GL=egl PY=/tmp/cadvenv/bin/python   # Python 3.12 with cadquery, fcl, mujoco
$PY design/lab-layout/check_layout.py              # plan view -> out/layout_checks.json
$PY design/lab-layout/check_layout.py --search     # what sets the size -> out/layout_search.json
$PY design/lab-layout/room_calcs.py                # O2, hydrogen, gas lines, exhaust -> out/room_calcs.json
CNT_CELL_LAYOUT=lab $PY design/lab-layout/dump_plan.py && $PY design/lab-layout/dump_plan.py
$PY design/lab-layout/figures.py                   # out/floor_area_before_after.png
export CNT_CELL_LAYOUT=lab                          # ping A's scripts on the lab plan; results in out/cell/
$PY -u design/robotics/cell/run.py --workers 4     # plan, exact check, MuJoCo, charging spot, routes
$PY design/robotics/cell/run_faults.py             # each planted fault must fail
$PY design/robotics/cell/report.py                 # out/cell/checks.md
$PY design/lab-layout/check_cameras.py             # clip cameras -> out/camera_check.json
xvfb-run -a $PY design/robotics/cell/render.py clip --kind cad --seq S1   # one process per clip (no --part split)
$PY design/lab-layout/check_frames.py              # whole frames, no label flicker -> out/frame_check.json
```

`CNT_CELL_LAYOUT=lab` makes ping A's `cell.py` import [`lab_cell.py`](lab_cell.py). It moves each group of the cell
by a rigid transform onto the plan from [`layout.py`](layout.py) and replaces the idealized tables with the benches.
It also adds the hood, walls and utilities, and sets the room, docks and turn spots every script reads. Unset (or `pingA`),
ping A's scripts behave as before and write to their own `out/`.

## Files

| File | What |
|---|---|
| `layout.py` | The plan view: products, MiR and code rules (each with its source), fixtures, docks, turn spots |
| `check_layout.py` | The 31 plan-view rules; `--search` for what sets the size |
| `check_cameras.py` | Every clip frame's camera stays out from behind the drawn walls |
| `check_frames.py` | Every clip frame is a whole 1920 × 1080 image with no label alternating between two spots |
| `lab_cell.py` | Puts ping A's 3-D cell on the plan (install, apply, furniture, utilities, render shots) |
| `room_calcs.py` | Safety numbers for this room, gas line lengths, exhaust totals |
| `dump_plan.py`, `figures.py` | Plan footprints of both layouts and the before/after figure |
| `bom.csv` | LL1 to LL4 (rolled up by `bom/rollup.py`) |
| `ROOM-NEEDS.md` | Every dimension and utility the layout depends on, as a checklist |
| `V4-HANDOFF.md` | Clips, numbers and narration lines for video v4 |
| `worklog.md` | What was done in this run and why |
