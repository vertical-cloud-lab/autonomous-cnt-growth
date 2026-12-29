# Does the catalyst evaporator fit option C's lab layout?

Issue 84. A plan-view fit of the robot-loaded e-beam catalyst evaporator (`design/substrate/`) next to option C's
hot-wall growth module, served by ping A's mobile robot (MiR250, UR12e, Hand-E), plus a reach check at the
evaporator's load lock. Status 2026-12-29: complete for issue 84's question, not reviewed by a person; every
arrangement here is agent-proposed.

## Answer

**Not in today's 6.0 x 4.65 m room.** Option C alone already does not fit: with C in place of ping A's
enclosure, 17 of 28 plan rules pass. C's face stands 1.25 m out from the north wall, 0.5 m further than ping A's
enclosure's. That brings its dock and VL-marker far enough south that the robot's 1,450 mm corridor and 1,800 mm turn
circles on the travel line hit C's marker and the at-line's.

**What it takes:**

| Arrangement | Smallest room found (25 mm steps, one side at a time) | Area | Plan rules |
|---|---|---|---|
| Today's lab plan (ping A's enclosure) | 6.000 x 4.650 m | 27.9 m2 | 31 of 31 pass |
| Option C alone | 6.000 x 5.100 m (W +450 mm) | 30.6 m2 | 31 of 31 pass |
| **Option C + evaporator (`south_mid`)** | **8.375 x 5.100 m** | **42.7 m2** | **43 of 43 pass** |
| same, charger kept on the lab plan's docking line | 8.550 x 5.100 m | 43.6 m2 | pass |
| same, turbo moved to the back port | 8.375 x 5.100 m | 42.7 m2 | pass |
| same, rack moved out of the evaporator's VL-marker zone | 8.900 x 5.100 m | 45.4 m2 | pass |

The width is set by C (its VL-marker against the travel line's corridor). The length is set by the robot's turn at the
at-line indenter's lane entry, which must clear the east wall and the charger.

**What moves in `south_mid`** (agent-proposed; drawn in [`out/plan_fit.png`](out/plan_fit.png), polygons in
[`out/plan_fit.json`](out/plan_fit.json)):

- The evaporator stands on the south wall between bench S1 (hotel, balance) and bench S2, robot side north, transfer
  arm pointing west along the wall: x 1,975 to 4,368 mm, y 0 to 697 mm (the turbo is the part that sticks out most).
- Its 19 in. rack (ST-6 HV supply, sweep, controllers) stands just east of it (x 4,409 to 5,009), front to the north,
  with 914 mm clear in front. HV cable run 1.9 m, within the 15 ft (4.57 m) cable kit.
- Bench S2 (at-line indenter), the door and the extinguisher move 2.55 m east (door at x 6,896 to 7,811).
- The chiller stands on the west wall (x 0 to 559, y 1,900 to 2,738), hoses along the walls, about 6.7 m each way.
- Option C stays on the north wall, 100 mm further east than for C alone (x 1,337 to 4,467, face at y 3,849), so the
  robot's turn at C's lane entry clears the chiller. Gas cabinet 45 mm east of C, consumables in the north-east corner.
- The waste bin moves from beside bench S1 (where the evaporator now is) to beside the consumables.
- The charger's docking line moves north of the travel line (y 3,050 instead of 2,000), so the robot's turn at the
  at-line entry passes under it. Keeping it at 2,000 costs 175 mm of length.

**The evaporator's dock** is at (3,090, 887) mm, heading west, docking axis 500 mm from the frame's face, VL-marker
at x 2,523 to 2,640, lane entry (4,940, 2,397) on the travel line. Its VL-marker zone, wall spacing, lane clearance,
corridors and turn circles all pass. One reading to confirm: the evaporator's own turbo and rack sit inside its own
VL-marker zone (440 and 543 mm deep across the lane), deeper than the lab plan's benches do (130 mm). Like
`check_layout.py`, the check excludes a station's own body. If MiR's rule is read strictly, either move the turbo to the
process cross's back port (same room, depths 273 and 396 mm) or move the rack out of the zone (8.9 m room).

## The robot at the load lock ([`out/reach.md`](out/reach.md))

`reach.py` loads ping A's robot model (`design/robotics/cad/model.py`, unchanged) and the evaporator's CAD
(`design/substrate/cad/model.py`), as `design/growth/options/robot_check_c.py` does for option C. It docks the robot
beside the load lock as the plan does and replays a place at the near and far tray slots (carriers 1 and 8). The
carrier bottom sits 1,009 mm above the floor.

| Check | Result |
|---|---|
| Reach, both slots, also with the base at 3x MiR's docking tolerance (9 mm, 1.5 deg) | pass: shoulder to wrist 684 mm at most, limit 1,125 mm |
| Joint limits | pass: 53 deg or more from every limit |
| Clearance through the place | **fails by 0.2 mm**: the fingers' V-inserts come 1.29 mm from the inner wall of the tray's finger reliefs with the carrier seated, and ping A counts anything under 1.5 mm as contact |

The fix belongs in the tray, not the layout: start the finger reliefs 5 mm inside the carrier's edge instead of 4
(`tray_shape()` in `design/substrate/cad/model.py`), which gives 2.29 mm by geometry. That file is outside this folder,
so neither the change nor a rerun was done ([`out/finger_detail.json`](out/finger_detail.json)). The hand also has to
rise to a hub 300 mm out from the load lock, at 1,250 mm (ping A's DEC-712 idea, agent-proposed here), before it
turns toward the slot. Without the hub the wrist hit the gate valve's body.

## What the room must provide ([`out/fit.md`](out/fit.md) has the table with sources)

- **Power:** one 208 V three-phase circuit for the ST-6, sized for 23 A continuous (a 30 A breaker by the agent's
  reading of the 125 % rule; BYU Facilities sizes it), with its receptacle at the rack. Two 120 V 20 A circuits for
  the chiller, the scroll pump, the turbo supply and the controllers.
- **Cooling water:** none from the building at catalyst-film powers (about 1 kW beam). The 1.4 kW recirculating
  chiller covers the gun's 2 gpm. A sustained 6 kW beam would need building process water.
- **Exhaust and gases:** no process gas and no hood. The scroll pump exhausts to the room exhaust (agent-proposed).
  Dry N2 for the two vent valves, compressed air for the gate valve, lid and shutter.
- **Floor:** about 306 kg on the frame's 0.61 m2, so 5.0 kPa (104 psf) under it. That is about the 100 psf a lab
  floor is often designed for (an assumption, not BYU's figure), so Facilities should confirm the room's rating.
  The rack adds about 150 kg and the chiller about 80 kg (both assumptions).
- **HV and X-ray zone:** a keep-out 500 mm around the evaporator's hardware (red dashed in the plan). The robot
  enters it only to dock at the evaporator, and only with HV off. HV is enabled only through the hardware chain
  (chamber closed, below 1e-4 Torr, water flowing, enclosure shut) plus a robot-clear input, for example a light
  curtain across the dock (agent-proposed). The source viewport faces the wall with its leaded cover. Dose survey at
  first power-up (RISK-201, RISK-205). No other dock and no other trip enters the zone: the nearest passes 1,077 mm
  from the hardware.

## Assumptions (all in `out/fit.json` with their sources)

- **Frame:** the T-slot frame stands 40 mm outside the hardware, and the transfer arm gets a 120 mm wide post. The
  turbo's TC 400 drive reaches 118 mm from its axis (Pfeiffer manual).
- **Rack:** 600 x 800 mm, about 150 kg.
- **Chiller:** 559 x 838 mm, the TEquipment listing, possibly the shipping size. It needs 305 mm of air space front
  and back.
- **Clearances:** 914 mm in front of the rack, by analogy to NEC 110.26. The HV keep-out is 500 mm.
- **Masses:** the gun, transfer arm, drives, frame and scroll pump masses are estimates (the CAD gives the vacuum
  hardware's 186 kg).
- **Layout moves:** the charger and waste-bin moves are agent-proposed.

## Not done

- **Other places for the evaporator** were judged by hand, not scripted:
  - The north wall needs the evaporator's 2.4 m plus its VL-marker zone and lane beside C and the gas cabinet: about
    8.4 to 9.2 m, so it is not smaller.
  - East of the door, the evaporator's lane entry and turn push the room to about 9.5 m.
  - The west wall turns the robot north and needs W above about 5.4 m and the hood moved.

  So `south_mid` is the smallest arrangement checked, not proven the smallest possible.
- **Plan-view rules only.** Heights are not checked (the gate valve's actuator tops out at 1,383 mm). Neither is the
  robot arm's swept volume between stations, or trip times.
- **Rack under bench S1.** Putting the ST-6 and controllers on bench S1's lower shelf would take the rack off the
  south line. By estimate it saves at most about 70 mm, because the evaporator's own VL-marker zone (it ends at
  x 4,940) also holds bench S2's marker back. Its service-space question is open.
- **The tray's finger-relief change** above (design/substrate).

## Run

```
CNT_VENDOR_CAD=off python design/substrate/catalyst-module/fit/fit.py            # plan check, search, out/ (about 1 min)
CNT_VENDOR_CAD=off python design/substrate/catalyst-module/fit/fit.py --quick    # skip the search
CNT_VENDOR_CAD=off python design/substrate/catalyst-module/fit/reach.py          # reach and clearance (about 4 min)
CNT_VENDOR_CAD=off python design/substrate/catalyst-module/fit/reach.py --finger-detail
```

You need Python 3.12 with CadQuery (see the cad-and-visualization skill), shapely, trimesh, python-fcl and
matplotlib. `fit.py` and `arrangements.py` import the lab plan's `design/lab-layout/layout.py` and `check_layout.py`
unchanged. They read option C from `design/growth/options/cad/out/info_c.json` and the evaporator from its CAD. The
evaporator's parts are cached in `out/evap_parts.json` with the model's sha256.
