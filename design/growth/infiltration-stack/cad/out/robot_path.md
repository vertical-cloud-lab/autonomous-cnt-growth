# The robot at the shared lock's lid and the stacked infiltration tube (ping A's model)

**Calculation from CAD, nothing built. Agent-proposed.**

Commands (repo root; the first writes the result, the others add a line under Variants):

```
/tmp/cadvenv/bin/python design/growth/infiltration-stack/cad/robot_path.py
/tmp/cadvenv/bin/python design/growth/infiltration-stack/cad/robot_path.py --plant-fault
/tmp/cadvenv/bin/python design/growth/infiltration-stack/cad/robot_path.py --d-out 76.2
```

Generated 2027-01-01T08:30:25Z (1013 s); `design/robotics/cad/model.py` and option C's model read, not edited; option C's frame (x along the growth gas flow, y from the robot's side -y to the rear), heights above the floor. Robot: UR12e-1300 on the MiR250 (ER-FLEX top module), Hand-E, fingers, D405 on its bracket, plus the D405's USB-C lead and the Hand-E's lead (drawn here). Growth carrier {'carrier_l': 44.0, 'carrier_w': 32.0, 'carrier_t': 1.6, 'grip_gap': 26.58, 'open_gap': 36.0}. Reach limit: shoulder to wrist at most 95 % of the upper arm plus forearm (1184 mm), as ping A's check; motion threshold 1.5 mm.

**One parking spot:** arm base at x = 950, y = -600 (robot center [1197.0, -600.0], heading +x, the body toward the lock and away from the stack).

| Target | Result | Closest approach | Stretch at the hand-off | Worst via | Wrist yaw |
|---|---|---|---|---|---|
| lid | pass | 3.3 mm (finger_1 to carrier at the station, down) | 73.8 % (874 mm) | 82.2 % | 180 |
| upper tube | pass | 2.0 mm (carrier to up_sled_post, down) | 84.4 % (1000 mm) | 87.6 % | 180 |

**Overall: pass.**

## Lid

Reach pass, joints pass (nearest limit 33.9 deg in the replay), motion pass, self-clearance pass; 122 frames; straight-line error 0.0 mm, 0.0 deg. The other wrist yaw (0) gets 3.3 mm (finger_1 to carrier at the station, finger_0 to carrier at the station). Fingers to the lift's prongs: 1.3 mm in this folder's envelope of the fork (CONCEPT.md), not judged here: the shared lock's own fit owns that check (design/substrate/shared-lock/fit/out/reach_lid.md, 1.8 mm with its fork). Closest pairs include the hand-off's own parts: the fingers closing on the carrier and the carrier setting onto its support come within a few mm by design.

| Robot part | Nearest | mm | Phase |
|---|---|---|---|
| finger_1 | carrier at the station | 3.3 | down |
| finger_0 | carrier at the station | 3.3 | down |
| camera | carrier at the station | 23.9 | down |
| carrier | lock_top_flange | 30.9 | grip |
| cable_usb | carrier at the station | 41.5 | down |
| gripper | carrier at the station | 42.9 | down |
| bracket | carrier at the station | 44.0 | down |
| cable_usb | lock_top_flange | 49.1 | down |
| cable_usb | lock_lid_actuator | 52.9 | up |
| gripper | lock_lid_open | 63.9 | down |
| finger_1 | lock_lid_open | 70.1 | down |
| bracket | lock_lid_actuator | 71.1 | down |
| arm_wrist3 | lock_lid_open | 72.3 | down |
| cable_usb | lock_lid_open | 72.6 | down |
| mir250_base (docked) | growth_encl_face | 126.4 | stowed |
| top_module (docked) | c_deck | 79.6 | stowed |
| transport_pod (docked) | c_deck | 429.7 | stowed |
| arm_upperarm | self: top_module | 104.0 | stow to hub |

| Via (carrier bottom, mm) | Position error (mm) | Rotation error (deg) | Shoulder to wrist (mm) | Stretch | Nearest joint limit (deg) |
|---|---|---|---|---|---|
| [856.2, -300.0, 1486.6] | 0.0 | 0.0 | 851.6 | 71.9 % | 89.4 |
| [856.2, 0.0, 1396.6] | 0.0 | 0.0 | 972.9 | 82.2 % | 95.3 |
| [856.2, 0.0, 1236.6] | 0.0 | 0.0 | 874.0 | 73.8 % | 79.4 |

## Upper tube

Reach pass, joints pass (nearest limit 33.9 deg in the replay), motion pass, self-clearance pass; 146 frames; straight-line error 0.0 mm, 0.0 deg. The other wrist yaw (0) gets 0.0 mm (bracket to hood_walls, cable_usb to hood_walls). Closest pairs include the hand-off's own parts: the fingers closing on the carrier and the carrier setting onto its support come within a few mm by design.

| Robot part | Nearest | mm | Phase |
|---|---|---|---|
| carrier | up_sled_post | 2.0 | down |
| finger_1 | up_sled | 2.8 | down |
| finger_0 | up_sled | 2.8 | down |
| finger_1 | carrier at the station | 3.3 | up |
| finger_0 | carrier at the station | 3.3 | up |
| arm_wrist3 | hood_walls | 3.9 | down |
| gripper | hood_walls | 7.4 | down |
| camera | up_drawer_rod | 8.9 | down |
| arm_wrist2 | hood_top | 9.3 | back to hub |
| arm_wrist2 | hood_walls | 9.3 | down |
| finger_0 | up_sled_post | 14.1 | down |
| finger_1 | up_sled_post | 14.1 | down |
| camera | carrier at the station | 24.7 | up |
| cable_usb | up_drawer_rod | 27.0 | down |
| mir250_base (docked) | growth_encl_face | 126.4 | stowed |
| top_module (docked) | c_deck | 79.6 | stowed |
| transport_pod (docked) | c_deck | 429.7 | stowed |
| arm_upperarm | self: top_module | 104.0 | stow to hub |

| Via (carrier bottom, mm) | Position error (mm) | Rotation error (deg) | Shoulder to wrist (mm) | Stretch | Nearest joint limit (deg) |
|---|---|---|---|---|---|
| [754.0, -554.8, 1708.8] | 0.0 | 0.0 | 979.2 | 82.7 % | 108.9 |
| [554.0, -554.8, 1708.8] | 0.0 | 0.0 | 1007.6 | 85.1 % | 113.8 |
| [554.0, -304.8, 1708.8] | 0.0 | 0.0 | 1037.1 | 87.6 % | 119.3 |
| [554.0, -304.8, 1668.8] | 0.0 | 0.0 | 1000.1 | 84.4 % | 112.5 |

## Parking spots tried (arm base, option C frame; full replay at each)

| Arm base x, y | Pass | Lid: closest (mm), worst stretch | Upper tube: closest (mm), worst stretch |
|---|---|---|---|
| 950, -600 | yes | 3.3 (finger_1 to carrier at the station), 82.2 % | 2.0 (carrier to up_sled_post), 87.6 % |
| 1000, -600 | yes | 3.3 (finger_0 to carrier at the station), 82.8 % | 2.0 (carrier to up_sled_post), 88.9 % |
| 950, -650 | yes | 3.3 (finger_0 to carrier at the station), 71.5 % | 2.0 (carrier to up_sled_post), 88.5 % |
| 1000, -650 | yes | 3.3 (finger_0 to carrier at the station), 72.0 % | 2.0 (carrier to up_sled_post), 89.8 % |

## Variants

- `robot_path.py --plant-fault` (planted fault, must FAIL; 2027-01-01T08:38Z): **FAIL** (as it must); lid pass (reach pass, motion pass), closest 3.3 mm (finger_1 to carrier at the station), stretch at the hand 73.8 %, worst via 82.2 % (973 of 1125 mm); upper tube FAIL (reach FAIL, motion FAIL), closest -243.5 mm (arm_wrist2 to hood_walls), stretch at the hand 93.3 %, worst via 96.2 % (1139 of 1125 mm).
- `robot_path.py --dock 856.2 -935` (variant; 2027-01-01T08:44Z): **FAIL**; lid pass (reach pass, motion pass), closest 3.3 mm (finger_0 to carrier at the station), stretch at the hand 80.5 %, worst via 88.3 % (1045 of 1125 mm); upper tube FAIL (reach FAIL, motion pass), closest 2.0 mm (carrier to up_sled_post), stretch at the hand 92.2 %, worst via 95.1 % (1126 of 1125 mm). This is the lab plan's growth dock (docking axis 590 mm in front of option C's face line, design/substrate/shared-lock/fit/reach_lid.py).

## What the check includes and leaves out

- Included: the hood's walls, top, front door, port shutter and its actuator, exhaust duct, gas line, fixed exhaust line, drawer (slide, actuator, cap, rod, sled), frame posts and beams; option C's furnaces, tube, lock, tube arm, side camera, lens, backlight and a drawn camera bracket; the shared lock's open lid, actuator and fork (envelope from CONCEPT.md); a placeholder growth enclosure (face y = -345, east wall x = 672); the robot's D405 and its USB-C lead, and the Hand-E's lead.
- Stretch is shoulder to wrist over the UR12e's 1,184 mm (upper arm plus forearm); the limit is 95 %, 1,125 mm, as ping A's model and the shared lock's fit use.
- Left out: the balance visit between the lid and the tube (a separate dock), the robot's route between docks, the room's walls, people, the sputter module (behind the lock, +y), the lock's pump and gauge tree below the deck, and cable slack beyond the drawn 6 and 5 mm radius tubes.

