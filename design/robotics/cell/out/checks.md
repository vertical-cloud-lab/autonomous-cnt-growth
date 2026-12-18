# Robot cell checks: the mobile manipulator's four sequences

Written by `report.py` from `results.json` (commit `d21dda8`, 2026-12-12). Units are millimeters, seconds and degrees. The plan, the exact check, the MuJoCo run and the renders all use the same samples (10 ms apart).

**Result: PASS**.

| Check | Result | What was measured | Limit and source |
|---|---|---|---|
| Reach | pass | 96 IK solves (hubs, approaches, picks and places); worst position error 0.000 mm; shoulder to wrist at most 877 mm | under 1125 mm (95 % of the upper arm plus forearm, UR12e-1300 kinematics); errors under 0.1 mm and 0.1 deg |
| Joint limits | pass | smallest margin to a hardware limit 21 deg; fastest joint at 60 % of its limit | UR12e-1300: +/-360 deg (elbow +/-180), 120 deg/s base and shoulder, 180 deg/s elbow and wrists (tech sheet) |
| Exact collision check | pass | 4,779 of 45,728 samples checked (381,668 distance queries), the rest covered by a continuous bound; 0 failing pairs, 0 unresolved intervals; closest approach S1 2.3, S2 2.3, S3 2.3, S4 12.4 | 1.5 mm between any robot part and anything in the cell (DAL's motion-replay threshold); the carrier may touch only the surface it is set on |
| Keep-outs (REQ-704) | pass | closest robot part to the growth enclosure: 23 mm (wrist 3, S1); the gas cabinet: 1723 mm (MiR250 base, S1) | growth enclosure 20 mm, gas cabinet 500 mm (REQ-704) |
| MuJoCo simulation | pass | carrier slip in the fingers at most 0.41 mm; set down within 0.34 mm of the plan; resting in the pod and hotel pockets within 1.76 mm per axis; joint torque at most 9 % of its limit | slip 0.5 mm, set-down 1.0 mm (agent-proposed); in a pocket 2.0 mm per axis (its 1.5 mm clearance plus MuJoCo's contact give); UR12e torque limits 330, 330, 150, 56, 56, 56 N m |
| Charging spot (MiR's rules) | pass | the four pads under the MiR250's front rest on the station's four contacts, at least 5.4 mm inside each strip's edge, and 2.4 mm at MiR's worst docking error; front bumper 12.6 mm from the station's face (9.6 mm at worst); the plate with its contacts 23 mm high under the robot's 25 mm ground clearance (2 mm to spare; the plate's thickness is an estimate); free space 2800 mm in front and 550 mm each side: clear; marker 1427 and 3573 mm from the walls to its right and left; charger camera sees the docked robot: yes | MiR250 Specifications (2023): docking to a VL-marker +/-3 mm in x and y (p. 4); 2800 mm in front of chargers (p. 5); 550 mm to the sides (p. 8); 700 and 350 mm to walls right and left of the marker (p. 7); ground clearance 25 to 28 mm (p. 1); bumper gap over 1.5 mm |
| Consumables routes (people) | pass | 8 of 8 routes have a path at the clear width they need (table below) | 711 mm on foot (OSHA 1910.37(a)(3)); 860 mm with a cylinder hand truck (agent-proposed) |
| Extinguisher distance | pass | farthest walk to an extinguisher 7.0 m | 9.1 m: NFPA 10 Table 6.3.1.1, a 10-B unit in an ordinary Class B hazard |
| Planted faults | pass | 9 of 9 planted faults caught (table below) | each must make its check fail |

## Cycle times

Plan time from the first motion of a sequence to its last. "Robot" counts driving, arm motion, gripping, fiducial reads and docking settles; "stations" counts the growth tray, the shuttle and the lids; "waits" are placeholders for the growth run and the test, which are not to scale here.

| Sequence | Total | Robot | Driving | Arm | Gripping | Stations | Waits |
|---|---|---|---|---|---|---|---|
| S1 fresh coupon: hotel to growth tray | 122.1 | 109.1 | 74.1 | 24.9 | 1.2 | 12.0 | 10.0 |
| S2 grown forest: growth tray to the at-line indenter | 135.9 | 107.0 | 32.2 | 66.4 | 2.4 | 26.9 | 8.0 |
| S3 unloading: tested forest to the hotel archive | 126.5 | 111.6 | 34.4 | 68.8 | 2.4 | 12.9 | 8.0 |
| S4 docking to charge | 72.2 | 69.2 | 69.2 | 0.0 | 0.0 | 0.0 | 3.0 |
| All four | 456.8 | 397.0 | | | | | |

REQ-310 asks for a run every 45 min; the robot's share of one run (S1 to S4) is 6.6 min of robot time, so transfers are not what limits the run rate. Speeds are agent-proposed and inside the makers' limits (results.json, params).

## Joint limits

| Joint | Range used (deg) | Hardware limit (deg) | Margin (deg) | Fastest (deg/s) | Limit (deg/s) |
|---|---|---|---|---|---|
| shoulder_pan | -180 to 339 | -360 to 360 | 21 | 72 | 120 |
| shoulder_lift | -169 to -6 | -360 to 360 | 191 | 40 | 120 |
| elbow | 87 to 156 | -180 to 180 | 24 | 20 | 180 |
| wrist_1 | -219 to -67 | -360 to 360 | 141 | 36 | 180 |
| wrist_2 | -90 to -90 | -360 to 360 | 270 | 0 | 180 |
| wrist_3 | -30 to 169 | -360 to 360 | 191 | 90 | 180 |

The planner keeps the elbow-up branch (DEC-708): shoulder lift between -180 and 0 deg, elbow between 0 and 180 deg.

## Clearances (exact check)

The 20 closest approaches over all four sequences, one row per robot part and cell item. Negative means overlap. The carrier's contact with the surface it is set on is allowed during the last 20 mm and not listed.

| mm | Sequence | Robot part | Nearest item | t (s) | Step |
|---|---|---|---|---|---|
| 2.3 | S2 | finger | `self:transport_pod_open` | 159.3 | Transport pod on the deck: place |
| 2.3 | S1 | finger | `hotel_rack` | 56.4 | Sample hotel (fresh coupon on its carrier): pick |
| 2.3 | S3 | finger | `hotel_rack` | 374.6 | Sample hotel, archive pocket: place |
| 2.3 | S2 | finger | `self:transport_pod_open` | 220.6 | Transport pod on the deck: pick |
| 2.3 | S3 | finger | `self:transport_pod_open` | 358.4 | Transport pod on the deck: pick |
| 2.3 | S3 | finger | `self:transport_pod_open` | 358.6 | Transport pod on the deck: pick |
| 2.3 | S1 | finger | `hotel_rack` | 56.1 | Sample hotel (fresh coupon on its carrier): pick |
| 2.3 | S1 | finger | `pads_growth` | 108.8 | Growth load-lock tray: place |
| 2.3 | S1 | finger | `pads_growth` | 108.8 | Growth load-lock tray: place |
| 2.3 | S2 | finger | `pads_growth` | 138.7 | Growth load-lock tray (grown forest): pick |
| 2.3 | S2 | finger | `pads_growth` | 138.7 | Growth load-lock tray (grown forest): pick |
| 2.3 | S3 | finger | `hotel_rack` | 374.6 | Sample hotel, archive pocket: place |
| 4.0 | S1 | finger | `loadlock_tray` | 109.0 | Growth load-lock tray: place |
| 4.0 | S1 | finger | `loadlock_tray` | 109.0 | Growth load-lock tray: place |
| 4.0 | S2 | finger | `loadlock_tray` | 138.4 | Growth load-lock tray (grown forest): pick |
| 4.0 | S2 | finger | `loadlock_tray` | 138.4 | Growth load-lock tray (grown forest): pick |
| 4.4 | S2 | finger | `shuttle:seat_block` | 241.2 | Custom at-line indenter, shuttle at the load position: place |
| 4.4 | S2 | finger | `shuttle:seat_block` | 241.2 | Custom at-line indenter, shuttle at the load position: place |
| 4.4 | S3 | finger | `shuttle:seat_block` | 278.0 | Custom at-line indenter (tested forest): pick |
| 4.4 | S3 | finger | `shuttle:seat_block` | 278.1 | Custom at-line indenter (tested forest): pick |

## MuJoCo

MuJoCo 4.1.0, 1051 geoms (1008 meshes), 457 s simulated at 1 ms in 8 min. The MiR250's x, y and heading, the six UR joints, the two fingers, the growth tray and the at-line shuttle are position servos tracking the plan; the carrier is a free body held by the fingers' PEEK V-inserts in its two 90 deg side notches (as drawn; the servo limits the grip to 60 N per finger, friction 0.6) and set on pads, pockets (walls as drawn, 1.5 mm clearance per side) and seats by contact.

| Sequence | Carrier slip in the fingers (mm) | Set-down vs. plan (mm) | Resting in a pocket, per axis (mm) | Closest approach, convex hulls (mm) |
|---|---|---|---|---|
| S1 fresh coupon: hotel to growth tray | 0.41 | 0.33 (tray) | 0.09 (hotel) | 9.0 |
| S2 grown forest: growth tray to the at-line indenter | 0.20 | 0.34 (seat) | 1.75 (pod) | 22.9 |
| S3 unloading: tested forest to the hotel archive | 0.21 | 0.27 (pod) | 1.76 (pod) | 9.1 |
| S4 docking to charge | n/a | n/a | 0.14 (hotel) | 12.3 |

Tracking: base within 0.79 mm and 0.03 deg of the plan, joints within 0.09 deg. Torques at most 16, 14, 4, 2, 0, 5 N m (limits 330, 330, 150, 56, 56, 56). MuJoCo measures distance between convex hulls, so its clearances are lower bounds of the exact ones; near a pocket or a tray the hull of a part with a notch or a relief reads as touching.

## Consumables and transfers

Every consumable and how it moves. The robot's transfers are the four checked sequences; people carry the rest with the robot parked on its charger (the cell's lockout while people work in it). Paths are on the floor plan: every cell item that reaches below 1.8 m is an obstacle (its convex footprint), and "widest" is the narrowest point of the widest route.

| Consumable | Moved by | Route | How often | Checked by |
|---|---|---|---|---|
| Fresh catalyst coupon on its quartz carrier (60 x 30 x 3 mm) | robot | hotel fresh pocket -> growth load-lock tray | one a run | S1: exact check and MuJoCo |
| Grown forest on its carrier | robot | growth tray -> transport pod (lidded) -> at-line indenter's shuttle seat | one a run | S2: exact check and MuJoCo |
| Tested forest on its carrier | robot | shuttle seat -> pod -> hotel archive pocket | one a run | S3: exact check and MuJoCo |
| Battery charge | robot | any station -> MiR Charge 48V | when the battery is low | S4 and the charging-spot check |
| Catalyst coupons, boxed (25 mm Si with catalyst film) | person | door -> cabinet | a box of coupons a week | floor route: 4.5 m, widest 1449 mm (needs 711) |
| Coupons onto clean carriers in the hotel's fresh pockets | person | cabinet -> hotel | up to 24 at a time | floor route: 2.2 m, widest 1201 mm (needs 711) |
| Tested forests out of the hotel's archive pockets | person | hotel -> door | when the archive fills | floor route: 4.1 m, widest 1201 mm (needs 711) |
| Spent forests, wipes and failed coupons to CNT waste | person | hotel -> waste | as made | floor route: 1.4 m, widest 1201 mm (needs 711) |
| CNT waste bin out to EHS pickup | person | waste -> door | when full | floor route: 4.1 m, widest 1449 mm (needs 711) |
| Quartz parts (preheater tube, viewport windows) to the growth module | person | cabinet -> growth | at maintenance | floor route: 3.0 m, widest 1449 mm (needs 711) |
| Indenter tips (punches M13, M13b, M14, M25) at the tip rack | person | cabinet -> atline | when a tip wears | floor route: 1.2 m, widest 1449 mm (needs 711) |
| Gas cylinders (H2, C2H4, Ar) on a hand truck | person with a hand truck | door -> gas_cabinet | when a cylinder empties | floor route: 4.4 m, widest 1063 mm (needs 860) |

Where each person's route ends: **hotel**, in front of the sample hotel on the west bench; **cabinet**, in front of the consumables cabinet; **waste**, beside the sealed CNT waste bin; **growth**, at the growth module's front (load-lock tray, quartz parts); **atline**, at the at-line indenter's open front (tips); **gas_cabinet**, in front of the 1179F gas cabinet doors.

## Planted faults

Each fault is planted in a copy of the cell or the plan, and the check that should catch it is run on the sequence it touches. Every one must fail.

| Fault | Check | Result | What the check found |
|---|---|---|---|
| IF-17 unfixed: no load shuttle, the seat stays under the parked punch | exact check, S2 | caught | 218 failing pairs; worst gripper against mech:atline arm, 0 mm at t = 239.8 s (Custom at-line indenter, shuttle at the load position: place) |
| the at-line dock back at the robotics model's 100 mm gap from the enclosure front | exact check, S2 | caught | 28 failing pairs; worst UR12e forearm against encl front w, -48 mm at t = 210.8 s (Transport pod on the deck: pick) |
| no hub transfers: one joint move from a station's approach to the pod's | exact check, S2 | caught | 112 failing pairs; worst UR12e wrist3 against growth enclosure, -54 mm at t = 140.7 s (Transport pod on the deck: place) |
| the transport pod's lid stays shut while the arm places into it | exact check, S2 | caught | 114 failing pairs; worst camera against self:transport pod, 0 mm at t = 159.3 s (Transport pod on the deck: place) |
| the robot docks 30 mm deeper into the MiR Charge 48V | exact check, S4 | caught | 83 failing pairs; worst mir250 base against charger, 0 mm at t = 452.6 s (S4: drive to the MiR Charge 48V (docking onto the contacts; MiR: up to 44 s)) |
| the Hand-E's force limit is 2 N per finger instead of 60 N | MuJoCo, S1 | caught | with 2 N per finger the carrier slipped 1.2 mm in the fingers and came to rest 0 mm from its planned pose (limits 0.5 mm and 1 mm) |
| a 0.6 x 0.4 m cart parked in the charging lane | charging-spot check | caught | charging lane blocked by planted_cart |
| the robot stops 10 mm short of MiR's docked pose | charging-spot check (pads on contacts) | caught | a pad hangs 4.6 mm off its contact strip at the docked pose (7.6 mm at MiR's worst docking error) |
| the MiR Charge 48V drawn centered on the docking line, as before ping G | charging-spot check (pads on contacts) | caught | a pad hangs 182.5 mm off its contact strip at the docked pose (185.5 mm at MiR's worst docking error) |

## What these checks don't cover

- The pod and hotel lids open and close as station events (2 s each), not as arm motions; who opens them (the arm's fingers or a small actuator) is open.
- The plan docks exactly. MiR docks to a VL-marker within +/-3 mm and +/-0.5 deg; the wrist D405 reads each station's AprilTag and corrects the hand-off (POC-702, DEC-705), which the plan shows as a 1.5 s wait.
- The environment is the integrated cell at this commit with vendor CAD off (reconstructions); the balance, optical station, room and door are other tasks' placeholders (IF-08).
- MuJoCo's robot has no contacts of its own in the dynamics: its clearances are measured, and only the carrier touches the fingers, pads, pockets and seats.
- MuJoCo's contacts are soft: a carrier resting in the pod creeps across the pocket floor while the robot drives (to the pocket wall, 1.8 mm), which a real carrier would not do at the MiR250's 0.4 m/s^2 with friction 0.6. The pocket walls bound it and the V-notch re-centers it at the next pick. The growth tray's and the seat's locating features are not drawn yet, so there the carrier rests on flat pads.

