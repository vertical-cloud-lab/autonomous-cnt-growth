# v5 status video against the planned-path rule (issue 112)

The rule (cad-and-visualization skill, section 5.2): a clip of a robot, machine tool, stage or transfer arm doing
work shows the actual planned path, run by the actual machine or arm, with the actual tool or gripper, workholding,
stock and part, in 3D. In machining clips, material comes off as the tool cuts it. No flat toolpath diagrams or
stand-in tools. The maker's CAD where its license allows, anything approximate labeled, and collisions, reach and
leftover material checked before rendering, with the problems found listed.

Checked 2026-12-29 against the final cut, [b2hv5sJhPR4](https://youtu.be/b2hv5sJhPR4) (26:13), from its shot list
([`build_video.py`](build_video.py) `SHOTS`), its timeline ([`out/final/timeline.json`](out/final/timeline.json)), the
by-eye sheets in [`out/final/`](out/final/) and full-size frames of the source clips (the v5 hand-off release
`v5-handoff-clips-2026-12-15`, child 1's branch at 232e6a8, and the evaporator clip in this repo). Times link to the
video. 12 beats break the rule, 3 break part of it, and the rest show no machine at work.

## Robot transfers (one redone in this issue)

The arm in all of these is UR's own mesh, posed from the checked plan, and the plans passed their exact collision
check before rendering (lab layout: closest approach 2.3 mm against 1.5 mm). What they miss:

| v5 time | Beat | Clip | What breaks the rule |
|---|---|---|---|
| [10:39](https://youtu.be/b2hv5sJhPR4?t=639) to 10:58 | `s1_cad` | S1_cad_zoom ([zTOQF2PAaxU](https://youtu.be/zTOQF2PAaxU)), `design/robotics/cell/render.py`, lab layout | The planned path isn't drawn. The Hand-E is an envelope model (Robotiq's STEP may not be published) but is labeled "Robotiq Hand-E + D405" with nothing saying it's approximate; the load-lock tray, a placeholder with flat pads, isn't labeled as one. The place on the tray is filmed past a large dark see-through shape that covers the right half of the frame, so the carrier is hard to make out under the fingers, and the drives are room-wide shots where the gripper is a few pixels. The check results (and the problems the checks found) aren't in the clip. **Redone:** [WxEfLg3L_pQ](https://youtu.be/WxEfLg3L_pQ) ([`render_path.py`](../../../design/robotics/cell/render_path.py)), below |
| [10:58](https://youtu.be/b2hv5sJhPR4?t=658) to 11:10 | `s1_mujoco` | S1_mujoco_zoom ([KGzggkm5WYY](https://youtu.be/KGzggkm5WYY)) | The same plan and meshes in MuJoCo, with the same gaps: no path drawn, the Hand-E not labeled approximate, the room-wide shots |
| [11:10](https://youtu.be/b2hv5sJhPR4?t=670) to 11:35 | `s2_tray`, `s2_seat` | S2_cad_zoom ([p6gw5QlqUb0](https://youtu.be/p6gw5QlqUb0)) | As `s1_cad`; the shuttle's seat also has no locating features drawn (flat pads) and isn't labeled as a placeholder |
| [11:35](https://youtu.be/b2hv5sJhPR4?t=695) to 11:44 | `s3_cad` | S3_cad_zoom ([ApkIm6rVs98](https://youtu.be/ApkIm6rVs98)) | As `s1_cad` |
| [12:03](https://youtu.be/b2hv5sJhPR4?t=723) to 12:15 | `checks` | lab_S4_mujoco ([KZIfSn59Rrc](https://youtu.be/KZIfSn59Rrc)) | S4's docking in a room-wide MuJoCo shot: the robot is a small part of the frame and no path is drawn |
| [11:44](https://youtu.be/b2hv5sJhPR4?t=704) to 12:03 | `dock_cad` (part) | dock_cad ([Swgyo0bvYxo](https://youtu.be/Swgyo0bvYxo)) | Close and checked (pads 5.4 mm inside the contacts), but the base's docking path isn't drawn, the MiR250 body is DFKI's community mesh with drawn wheels and is labeled "MiR250 base" without "approximate", and the last 5 s are a flat top view |

## Machining clips (left for the shared tool)

Per the issue, these wait for the shared G-code tool a digital-alloy-lab run is building. They do take material off
a voxel model of the stock, from FreeCAD CAM's own G-code, but:

| v5 time | Beat | Clip | What breaks the rule |
|---|---|---|---|
| [1:59](https://youtu.be/b2hv5sJhPR4?t=119) to 2:13 | `rc_machine` | FP-07 ([boOaenDjSWg](https://youtu.be/boOaenDjSWg)), 0 to 11.7 s | The cutter is a plain black cylinder (no flutes, holder or spindle; the caption calls it a 1/2 in. 3-flute carbide end mill), the stock sits on a plain dark block rather than the setup's vise or fixture, and no machine is drawn. No gouge, leftover-material or holder-clearance check is listed |
| [8:23](https://youtu.be/b2hv5sJhPR4?t=503) to 8:36 | `cam_post` | FP-07 and FP-01 ([OZpruFlTx6w](https://youtu.be/OZpruFlTx6w)) | The same renderer: stand-in cutter, no machine or real workholding |
| [8:36](https://youtu.be/b2hv5sJhPR4?t=516) to 8:50 | `cam_spacer` | FP-26 ([at4CcjQcM9U](https://youtu.be/at4CcjQcM9U)) | The same renderer, lathe and mill setups |

## Other machines and transfer arms

| v5 time | Beat | Clip | What breaks the rule |
|---|---|---|---|
| [6:58](https://youtu.be/b2hv5sJhPR4?t=418) to 7:10 | `c_loading` | child 1's `design/growth/options/cad/clips/c_loading.mp4` at 232e6a8 | Option C's loading: the transfer arms are plain rods moving on keyed paths ("not to time"), the robot that sets the carrier on the hand-off shelf isn't drawn, and no collision or reach check is listed (the sled through the inner gate valve's bore, the arms' stroke) |
| [16:42](https://youtu.be/b2hv5sJhPR4?t=1002) to 17:17 | `evap_load`, `evap_dep` | [`design/substrate/cad/out/clip/evaporator_concept.mp4`](../../../design/substrate/cad/out/clip/evaporator_concept.mp4) | "The robot sets 8 deposition carriers ... into the open load lock", but the carriers fly in on their own with no robot; the Nor-Cal transfer arm is a plain cylinder sized from its catalog page, not labeled approximate; no path or check is shown. The tag says "concept", but the parts aren't labeled one by one |
| [16:13](https://youtu.be/b2hv5sJhPR4?t=973) to 16:25 | `c9` (part) | ping C's growth close-up, `closeup_9_indent.mp4` | The station's parts are named and the punch follows the model's depth, but in the close-up the coupon sits on a gray disk with no carrier or shuttle seat (the workholding), the forest is a few black slabs under the punch, and the stage parts are reconstructions not labeled as such |
| [9:44](https://youtu.be/b2hv5sJhPR4?t=584) to 9:48 | `b_fixtures` (part) | ping B's robot-fixtures build clip ([jUmavhdoDDs](https://youtu.be/jUmavhdoDDs)) | A fit check of the V-inserts in the carrier's notches, but it shows a gripper at work: the Hand-E grips with no arm or approach path, and its envelope model isn't labeled approximate |

## Not covered by this rule

- **Assembly by hand** (the chamber build, 2:13 to 5:27, and the other custom pieces, 9:08 to 9:55): parts move
  along their assembly paths with no machine at work, under section 5.1's rules. The fasteners turn with no tool drawn
  ("hands are implied by the parts moving"). If the rule should extend to hand tools in assembly clips (the hex key,
  the torque wrench), that is Sterling's call; it isn't assumed here.
- **No machine at work:** the lab overview (the robot parked), the parts kit and its marks, the figures and cards,
  the gas and heat schematics, the growth close-ups up to cool-down, the floor and site plans, the harness drawings
  and the operations charts.

## Redone here

S1 (a fresh coupon from the hotel to the growth tray, lab layout) is rendered again by
[`design/robotics/cell/render_path.py`](../../../design/robotics/cell/render_path.py), unlisted at
[WxEfLg3L_pQ](https://youtu.be/WxEfLg3L_pQ): the planned tool and base paths drawn in 3D on UR's own UR12e meshes, the
Hand-E, MiR250 and tray labeled as approximate or placeholder, a camera that follows the hand, every frame checked
again before rendering, and the problems found on its last card. Its README, checks and problem list are in
[`design/lab-layout/out/cell/path/`](../../../design/lab-layout/out/cell/path/). The full v5 video is not re-rendered,
and the other robot clips above are not redone.
