# v4 hand-off: the lab layout (two benches and a hood)

For the v4 narrated video. It answers Sterling's comments on v3 at 4:40 (idealized lab tables, equipment that could
sit closer, "two long lab benches and a fumehood") and 11:08 (less floor area; Rob's lab as the default, a tidy room as
an option). The clips are RENDER (the cell's CAD posed as checked) or SIMULATED (MuJoCo), 1920 × 1080 at 15 fps.
Every frame was checked by `check_frames.py` (whole 1920 × 1080 images, no label jumping between frames) and
`check_cameras.py` (no camera behind a wall). One frame in S2's MuJoCo clip has two labels about 30 px off; it was
kept. Each clip was also checked by eye on its contact sheet: titles 64 px, other text 48 px, nothing cut, tools and
parts named on screen. They are unlisted on the BYU Vertical Cloud Lab channel; please add them to the playlist "Autonomous CNT growth
instrument: design progression".

## Clips

| Clip | Video ID | Length | What it shows |
|---|---|---|---|
| [`out/cell/clips/overview_cad.mp4`](out/cell/clips/overview_cad_sheet.jpg) (not committed; contact sheet linked) | [NcJe108tX54](https://www.youtube.com/watch?v=NcJe108tX54) | 18.9 s | The lab plan turning slowly with the robot docked on its charger; the hood, both benches, the growth module, gas cabinet, at-line indenter, sample hotel and charger named. Title: the cell fits in 27.9 m², was 35.0 m² |
| [`out/cell/clips/S1_cad.mp4`](out/cell/clips/S1_cad_sheet.jpg) (not committed; contact sheet linked) | [-yQtbAJKs0E](https://www.youtube.com/watch?v=-yQtbAJKs0E) | 42.9 s | S1: the MiR250 backs off its charger, drives to the sample hotel on bench S1, the Hand-E lifts a fresh coupon's carrier, and the robot sets it on the growth module's load-lock tray |
| [`out/cell/clips/S2_cad.mp4`](out/cell/clips/S2_cad_sheet.jpg) (not committed; contact sheet linked) | [ZpkKmkxU-Rc](https://www.youtube.com/watch?v=ZpkKmkxU-Rc) | 66.9 s | S2: the grown forest from the growth tray into the transport pod, the drive to bench S2, and onto the at-line indenter's shuttle, which carries it under the punch |
| [`out/cell/clips/S3_cad.mp4`](out/cell/clips/S3_cad_sheet.jpg) (not committed; contact sheet linked) | [t4ZL6yPkBvs](https://www.youtube.com/watch?v=t4ZL6yPkBvs) | 63.5 s | S3: the tested forest from the indenter back to the hotel's archive pocket |
| [`out/cell/clips/S4_cad.mp4`](out/cell/clips/S4_cad_sheet.jpg) (not committed; contact sheet linked) | [3tzTLpuQo1g](https://www.youtube.com/watch?v=3tzTLpuQo1g) | 20.9 s | S4: back to the charger: two turns on the lane, the diagonal to the charger's docking line 400 mm south of the lane, and MiR's 44 s docking onto the contacts |
| [`out/cell/clips/S1_mujoco.mp4`](out/cell/clips/S1_mujoco_sheet.jpg) (not committed; contact sheet linked) | [l1VZjr1746A](https://www.youtube.com/watch?v=l1VZjr1746A) | 42.9 s | S1 simulated in MuJoCo: the same motion with physics (grip, carrier in the fingers, set-down) |
| [`out/cell/clips/S2_mujoco.mp4`](out/cell/clips/S2_mujoco_sheet.jpg) (not committed; contact sheet linked) | [cgtCGNLt4hk](https://www.youtube.com/watch?v=cgtCGNLt4hk) | 66.9 s | S2 simulated in MuJoCo |
| [`out/cell/clips/S3_mujoco.mp4`](out/cell/clips/S3_mujoco_sheet.jpg) (not committed; contact sheet linked) | [ghMpBBJZLx8](https://www.youtube.com/watch?v=ghMpBBJZLx8) | 63.5 s | S3 simulated in MuJoCo |
| [`out/cell/clips/S4_mujoco.mp4`](out/cell/clips/S4_mujoco_sheet.jpg) (not committed; contact sheet linked) | [KZIfSn59Rrc](https://www.youtube.com/watch?v=KZIfSn59Rrc) | 20.9 s | S4 simulated in MuJoCo |

For the playlist, in this order: NcJe108tX54, -yQtbAJKs0E, ZpkKmkxU-Rc, t4ZL6yPkBvs, 3tzTLpuQo1g, l1VZjr1746A, cgtCGNLt4hk, ghMpBBJZLx8, KZIfSn59Rrc.

## Still

| Still | Title on screen | Pair it with |
|---|---|---|
| [`out/floor_area_before_after.png`](out/floor_area_before_after.png) | Two benches and a hood fit the robot cell in 27.9 m², 20 % less floor than the 35.0 m² plan | the overview clip |

## Numbers and where each comes from

| Number | Value | Source file |
|---|---|---|
| Floor area, lab plan / earlier plan | 27.9 m² (6.0 × 4.65 m) / 35.0 m² (7.0 × 5.0 m), 20 % less | `out/layout_checks.json`, `out/plan_pingA.json` |
| What sets the minimum | width 4.625 m: 25 mm less and the robot's swept area enters the 1.0 m in front of the hood's sash; length 6.00 m: 25 mm less and MiR's 1.8 m turn circle, where it turns toward the at-line station, hits the charger | `out/layout_search.json` |
| Tidy room (no hood) | 4.60 × 6.00 m at the least, only 25 mm narrower than the lab plan's least; the robot's corridor past the growth module's marker and its turn circles set the size | `out/layout_search.json` |
| Plan-view rules | 31 of 31 pass | `out/layout_checks.json` |
| Collision check | 0 failing pairs in 42,395 samples; closest 2.3 mm (S1 to S3), 12.4 mm (S4) | `out/cell/results.json` (exact) |
| Keep-outs | growth module face 22.9 mm (limit 20), gas cabinet 604 mm (limit 500) | `out/cell/results.json` (exact) |
| Carrier slip in the gripper (MuJoCo) | at most 0.39 mm (limit 0.5) | `out/cell/results.json` (mujoco) |
| Docked on the charger | pads 5.4 mm inside the contacts (2.4 mm at MiR's ±3 mm docking error) | `out/cell/results.json` (dock) |
| Charger's docking line | 400 mm south of the lane, so MiR's 2,800 mm in front of the charger stays clear | `layout.py`, DEC-938 |
| Cycle S1 + S2 + S3 + S4 | 423 s on the lab plan, 457 s on the earlier plan | `out/cell/results.json`, `design/robotics/cell/out/results.json` |
| People's routes | 9 of 9; farthest walk to an extinguisher 6.0 m (limit 9.1 m) | `out/cell/results.json` (routes) |
| Planted faults | 9 of 9 caught | `out/cell/planted_faults.json` |
| Clip frames | 6,108 frames in nine clips, all whole 1920 × 1080; 1 with labels out of place for one frame (S2_mujoco frame 575) | `out/frame_check.json` |
| Clip cameras | 0 of 2,912 frames (S1 to S4) with the camera behind a drawn wall | `out/camera_check.json` |
| Benches | Uline H-11220 (72 × 30 in., top at 35 in.), $940 to $960; Uline H-11221 (72 × 36 in., top at 29 in.), $1,100 to $1,120 | `bom.csv` LL1, LL2 |
| Fume hood | Labconco Protector XStream 4 ft, catalog 110410000, an option at $11,411 to $12,750; Rob's lab has one | `bom.csv` LL3 |
| O2 after a whole argon cylinder | 18.65 % (OSHA 19.5 %): the fixed O2 monitor is required in this room | `out/room_calcs.json` |

## Narration, one line per item

- **Overview:** "Planned for Rob's lab, the whole cell fits in about 28 square meters: two lab benches, the fume hood, the growth module and its gas cabinet, and the robot's charger."
- **Still:** "That's 20 percent less floor than our first plan. The robot sets the size: its 1.8 meter turning circle, its 1.45 meter corridor, and a meter of clear floor in front of the hood."
- **S1:** "The robot leaves its charger, picks a fresh coupon from the hotel on the first bench, and sets it on the growth module's tray."
- **S2:** "After growth, it carries the forest across the aisle to the indenter on the second bench."
- **S3:** "Then the tested forest goes back into the hotel's archive."
- **S4:** "And back to the charger. The charger sits 40 centimeters off the lane so the robot has the 2.8 meters MiR asks for in front of it."
- **MuJoCo:** "In the physics simulation the carrier slips at most 0.4 millimeters in the gripper, under the half-millimeter limit."
- **Checks:** "Every motion passed the collision check: 42,395 samples, nothing closer than 2.3 millimeters. And all 9 faults we planted on purpose were caught."
- **Safety:** "A smaller room holds less air: a whole argon cylinder would take the oxygen down to 18.65 percent, so the oxygen monitor is required."
