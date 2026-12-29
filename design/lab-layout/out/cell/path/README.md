# S1 with its planned path drawn (issue 112)

**Status (2026-12-29): render of an agent-proposed design, not built.** v5's `s1_cad` clip
([zTOQF2PAaxU](https://youtu.be/zTOQF2PAaxU)) redone under the planned-path rule of the cad-and-visualization skill
(section 5.2): a fresh coupon from the sample hotel to the growth module's load-lock tray, lab layout, 106 s of plan.

**Video (unlisted):** [WxEfLg3L_pQ](https://youtu.be/WxEfLg3L_pQ), 49 s (43 s of motion at 30 fps and a 6 s card).
The MP4 is not committed; its sha256 is in [`clip.json`](clip.json).

![The place on the load-lock tray, with the planned path](S1_path_place.jpg)

## What changed from v5's clip

| v5's `s1_cad` | This clip |
|---|---|
| The robot moved along the plan, but the path wasn't drawn | The tool point's planned path (between the finger tips) and the base's floor path are drawn in 3D: dark blue where the plan has run, orange still to come, with the grip and the place marked |
| Room-wide drive shots and a fixed station shot with a zoom at each grip and place; the place on the tray was filmed past a large dark see-through shape | The camera follows the hand (750 mm away at the grip and the place, 1,350 mm during arm moves, 4,600 mm over the base while it drives), and whatever stands between it and the hand or the carrier is drawn see-through (15 %, eased over 9 frames): the gate valve, the growth enclosure, the balance's draft shield, the wall outlets and, at moments, the arm's own upper arm |
| "Robotiq Hand-E + D405" and "MiR250 base", with nothing saying they are approximate | "Hand-E, approximate", "MiR250, approximate", "Load-lock tray, placeholder" in the frame, and a legend line naming what is approximate |
| Checks run before rendering (the whole plan), but not shown | Every one of the 1,287 frames checked again before any is drawn; each frame shows its closest approach; the last card lists the checks and the problems found |

## What each part is

| Part | Geometry | Approximate? |
|---|---|---|
| UR12e-1300 arm | UR's own link meshes (Universal_Robots_ROS2_Description at d2d53bb, BSD-3-Clause), fetched at run time | no |
| RealSense D405 | Intel's mesh (realsense-ros, Apache-2.0) | no |
| Fingers, V-inserts, camera bracket, carrier, sample hotel, transport pod | this project's design, rev B (`design/robotics/cad/parts/`) | no: they are the design |
| Robotiq Hand-E and GRP-ES-CPL-077 coupling | envelope and mating models from Robotiq's manual and drawings; Robotiq's STEP may not be published (DEC-707) | yes, labeled |
| MiR250 base and ER-FLEX top module | DFKI's community MiR250 mesh with wheels drawn from MiR's drawing; top module reconstructed from Enabled Robotics' drawings | yes, labeled |
| Growth module and the other stations' bought parts | the integrated model with vendor CAD off: reconstructions from the makers' drawings | yes, in the legend |
| Load-lock tray | the growth module's placeholder, flat pads, no locating features | yes, labeled |

## Checks before rendering

`render_path.py check` refuses to hand the frames on unless all of these pass ([`checks.json`](checks.json); one row
per frame in [`frame_checks.csv`](frame_checks.csv)):

| Check | Result | Limit and source |
|---|---|---|
| Whole plan, S1 to S4 (`run.py`, lab layout, re-run at 72e24a1) | PASS: exact collisions at 4,439 of 42,395 samples plus a continuous bound between them, 0 failing pairs, S1 closest 2.3 mm; 96 IK solves, 0 failed; keep-outs, MuJoCo (carrier slip 0.39 mm in S1) and docking pass | the robot cell's own limits ([`../checks.md`](../checks.md)) |
| Every drawn frame, exact distances (check.py's FCL trees and allowed contacts) | PASS: closest 2.29 mm, a finger to the hotel rack at the pick (t = 45.2 s) | 1.5 mm (DAL's motion-replay threshold) |
| Reach at every drawn frame | PASS: shoulder to wrist at most 701 mm | 1,125 mm (95 % of the upper arm plus forearm) |
| Joint limits at every drawn frame | PASS: smallest margin 34 deg (the elbow) | UR12e hardware limits |
| Keep-outs (REQ-704) at every drawn frame | PASS: growth enclosure 22.9 mm (wrist 3), gas cabinet 632 mm (MiR250) | 20 mm and 500 mm |
| Leftover material | not applicable: no cutting | |

## Problems found

The full list, with the numbers, is [`problems.md`](problems.md). In short:

1. **Tight at the pick:** a finger passes 2.3 mm from the hotel rack, 0.8 mm over the threshold and less than MiR's
   3 mm docking error, so this hand-off depends on the wrist D405 correcting for the docking error from the hotel's
   AprilTag (POC-702, DEC-705), which this plan doesn't simulate (it docks exactly).
2. **Tight at the place:** a finger passes 2.3 mm from the growth tray's pads, which are a placeholder; the margin is
   provisional until the tray is designed (IF-01 open).
3. **Tight keep-out:** wrist 3 passes 23 mm from the growth enclosure against REQ-704's 20 mm.
4. **The view:** five items had to be drawn see-through to keep the hand and the carrier in view (listed above);
   v5's fixed station shots filmed the place past one of them.
5. **Approximate or placeholder:** the Hand-E, the MiR250, the stations' bought parts and the load-lock tray (table
   above); the hotel lid opens as a 2 s station event, not an arm motion.

## Rebuild

```bash
export CNT_VENDOR_CAD=off CNT_CELL_LAYOUT=lab MUJOCO_GL=egl PY=/tmp/cadvenv/bin/python   # cad-and-visualization skill
$PY design/robotics/cell/cache_layout.py                                   # about 3 min
$PY -u design/robotics/cell/run.py                                         # about 6 min on 4 cores
$PY design/robotics/cell/render_path.py check                              # about 1 min
for k in 0 1 2; do xvfb-run -a $PY design/robotics/cell/render_path.py frames --part $k/3 & done; wait   # about 7 min
$PY design/robotics/cell/render_path.py finish                             # card, MP4, sheet, stills, problems.md
```

| File | What it is |
|---|---|
| [`checks.json`](checks.json), [`frame_checks.csv`](frame_checks.csv) | the checks before rendering, whole and per frame |
| [`problems.md`](problems.md) | every problem found, by kind |
| [`clip.json`](clip.json) | the MP4's sha256, size, frames, commit and YouTube id |
| [`S1_path_sheet.jpg`](S1_path_sheet.jpg) | 12 frames, start to end |
| [`S1_path_grip.jpg`](S1_path_grip.jpg), [`S1_path_place.jpg`](S1_path_place.jpg) | the frames at the grip and the place |
| [`S1_path_card.png`](S1_path_card.png) | the last card: checks and problems |

![Contact sheet](S1_path_sheet.jpg)
