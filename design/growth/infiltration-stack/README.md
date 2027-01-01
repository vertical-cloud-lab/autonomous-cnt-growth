# Infiltration furnace stacked above the growth furnace, loaded by the robot (issue 119)

Rob's proposal (issue 119 comment, 2027-01-01): "The robot takes the forest out of the load lock, weighs it and sets
it in the upper tube, about 5.5 ft above the floor and 12 in. to the side of the growth tube. The furnace then slides
over the sample, so this tube needs no load lock, transfer arm or pump." This folder draws it on option C (the
hot-wall tube, DEC-340 and DEC-390) with option B's shared lock (DEC-214), checks the robot's path, the heat between
the furnaces, and compares it with route C as PR 123 costed it (DEC-262). **Stack proposed (Rob); all geometry and
numbers he did not state are agent-proposed. Calculation from CAD, nothing built or bought.**

## Result

It fits, with the changes listed under "What changed from Rob's sketch". Numbers: [`cad/out/report.md`](cad/out/report.md)
(CAD checks), [`cad/out/robot_path.md`](cad/out/robot_path.md) (robot), [`out/heat.md`](out/heat.md) (heat),
[`out/compare.md`](out/compare.md) (cost and pace against route C). Record changes to make:
[`records-proposals.md`](records-proposals.md).

**Robot (ping A's model with the wrist camera, its USB-C cable and the Hand-E's lead; the hood's walls, top,
shutter and duct; a placeholder growth enclosure; option C's side camera, backlight and bracket; the gas and exhaust
lines).** One parking spot serves both hand-offs: arm base at x = 950, y = -600 mm in option C's frame, heading +x
(robot center 1,197 mm east of the growth zone; docking axis 255 mm in front of option C's face line).

| Target | Closest approach | Nearest surroundings | Stretch (shoulder to wrist; limit 1,125 mm) |
|---|---|---|---|
| Shared lock's lid (pick) | 3.3 mm, fingers to the carrier as they come down (by design) | USB-C cable to the top flange 49 mm, to the lid's actuator 53 mm | 874 mm at the hand-off, 973 mm worst on the path |
| Upper tube (place and pick) | 2.0 mm, carrier to the sled's post as it sets down (by design) | wrist 3 to the hood's +x wall 3.9 mm, gripper 7.4 mm, camera to the drawer rod 8.9 mm, wrist 2 to the hood top 9.3 mm | 1,000 mm at the hand-off, 1,037 mm worst on the path |

The wrist camera must face away from the hood (wrist yaw 180 deg): with it toward the hood its bracket and cable
hit the hood's wall. **This spot is 335 mm closer to the growth face than the lab plan's dock** (docking axis 590 mm
off the face line, `design/substrate/shared-lock/fit/reach_lid.py`): it needs the floor in front of the lock, east of
the growth enclosure, free for the robot's body (its +y edge at y = -310, 35 mm behind the face line). From the lab
plan's dock (arm base x = 856.2, y = -935, variant `--dock 856.2 -935`) the lid still passes (1,045 mm, as the
shared lock's fit finds, 1,051 mm) but the upper tube is just out of reach: 1,092 mm at the hand-off and 1,126 of
1,125 mm at the approach 40 mm above it, with the same 3.9 mm to the hood. So either the lab layout reserves the
closer spot, or the upper tube moves about 50 mm toward the robot, or the approach drops to 20 mm above the sled
(estimates, not run). The fingers pass the lift's prongs at 1.3 mm in
this folder's envelope of the fork; the shared lock's own fit, with the fork as drawn there, gets 1.8 mm (it owns
that check). Planted fault: the hood's +x wall 45 mm further out, over the gripper's path; the check fails, as it
must (robot_path.md).

| | Stacked (this folder) | Route C (PR 123) |
|---|---|---|
| Parts | 17,471 to 31,021 USD | 22,078 to 40,078 USD (22,180 to 40,180 with PS50 corrected) |
| Growth runs a day | 25 to 42 (unchanged) | 25 to 42 (unchanged) |
| Upper tube cycle | 15 to 36 min per forest | (not computed in routes.py) |
| Robot time added per run | 3 to 5 min (two hand-offs) | 3 to 5 min |
| Forest in room air, lid to infiltration tube | about 3 to 6 min, then the tube's Ar purge | about 3 to 6 min, then the lock's pump-down |
| New floor space | none (above the growth furnace) | a bench with its own load lock |

## What is drawn

[`cad/model.py`](cad/model.py) (CadQuery, `build(p, state)` returns named parts with BOM ids) imports option C's
growth side from `design/growth/options/cad/model_c.py` unchanged, drops the parts option B removes (robot door,
adapter, shelf, y arm), and adds:

- **The upper furnace:** a second MTI OTF-1200X-S 2 in. module (the same reconstruction as option C's furnaces,
  `cad/library/mti/OTF-1200X-S`) on a carriage with two guide rails; it slides 400 mm along x between "run" (over
  the sample at x = 150 mm) and "park" (toward the gas end, sample 213 mm outside its end cap). Tube axis 1,676.4 mm
  above the floor (5.5 ft) and 304.8 mm (12 in.) **in front of** the growth tube (toward the robot).
- **Why front:** from a dock in front of the lock the arm reaches a carrier 5.5 ft up only within about 650 mm of its
  shoulder in plan, so a rear tube (about 1,000 mm away) is out of reach; the rear also holds option C's side camera
  and the growth lid's swing (hinges at the rear, up to 291 mm above the axis).
- **The upper tube:** fixed 50 x 44 mm quartz, 1,000 mm, with KF50 couplings. Gas end (-x): Ar, C2H4, H2 in. Loading
  end (+x): a **drawer**: the KF50 cap rides a telescopic slide and carries option C's quartz sled (GC17) on a 10 mm
  alumina rod, so opening it (404 mm stroke) sets the carrier 90 mm past the tube's sealed end (the shut cap's face), outside the hood. No fixed
  shelf (the cap sweeps where one would stand). The slide and its actuator sit behind the tube, out of the robot's
  way. The exhaust leaves from a stub on the fixed coupling, so no gas line moves.
- **Frame and hood:** 40 mm T-slot posts and beams carry a 12.7 mm aluminum plate (the hood's floor) 1,344 mm above
  the floor. The hood (2 mm aluminum, polycarbonate front door) has a 4 in. duct from its top to the ceiling
  (1,003 mm of room above the hood), a port with a shutter in its +x wall for the drawer, a door switch and an
  exhaust flow switch (as SF20 and SF19) and a detector at its top (route C's PS55).
- **Shared lock's lid:** drawn as an envelope from `design/substrate/shared-lock/CONCEPT.md` (top flange, lid
  open 100 deg, fork, carrier) until the main run's lock CAD lands.

States: `run` (furnace over the sample, drawer shut), `park` (furnace parked, drawer shut: the robot visits the
lock's lid), `load` (furnace parked, drawer open: the robot places or picks at the upper tube).

## What changed from Rob's sketch, and why

1. **90 mm out, not 3 in.** At 76.2 mm the gripper body clears the hood's wall by 4.7 mm; at 90 mm by 18.5 mm
   (check limit 10 mm). Rob to confirm.
2. **A drawer instead of a shelf.** A fixed shelf outside the tube would stand where the cap sweeps; the rod carries
   the sled instead (sag 0.03 mm, 0.24 mm under the gripper's 5 N).
3. **The drawer's slide and actuator go behind the tube.** In front (the first two layouts) they were in the arm's
   path.
4. **Exhaust from the fixed coupling**, not from the moving cap.
5. **A ventilated hood** around the upper furnace, because it runs ethylene and hydrogen at 900 C above head
   height, with the same interlocks the growth enclosure has.
6. **PS50 is the wrong furnace:** its part number is the 1 in. tube model (as G1); the upper tube needs the 2 in.
   model (GC01's OTF1200XS50V110), +102 USD.

## Checks

`python cad/model.py` writes [`cad/out/report.md`](cad/out/report.md): interference in the three states, the
drawer's sweep (9 points), Rob's numbers, the growth lid's sweep (0 to 104 deg), option C's side camera and
backlight fields, the lock lid's corridor, the O-ring distances from the furnace's end caps, the sample outside the
parked furnace, the rod's sag, the sled in the bore, the gripper to the hood wall, the upper lid's service angle,
the hood under the ceiling, and the head-strike height. `--plant-fault` moves the hood's floor and rear wall
200 mm further back, over the growth lid's swing, and the check must fail.

`python cad/robot_path.py` loads ping A's robot model unchanged (UR12e on the ER-FLEX tower, Hand-E, D405 on its
bracket), adds the camera's USB-C cable and the Hand-E's lead, and replays stow, hub, approach, hand-off and back at
the shared lock's lid and at the upper tube, against the whole scene (option C, the stack, the hood, a placeholder
growth enclosure). It scans parking spots and keeps the one with the most clearance. `--plant-fault` moves the
hood's +x wall 45 mm out over the gripper's path, and the check must fail.

`python heat.py` and `python compare.py` write [`out/heat.md`](out/heat.md) and [`out/compare.md`](out/compare.md).
`xvfb-run -a python cad/render.py` draws the renders.

## Heat (summary of out/heat.md)

The growth furnace at 750 C has a shell of about 61 C (run 5's model; MTI says under 70 C); the upper furnace at
900 C faces down with its controller base, taken as 30 to 45 C. The hood's floor sits between them, 160 mm above the
growth lid and overlapping only its front 64 mm; it settles at 22.6 to 24.5 C. The growth furnace's loss changes by
0.4 to 0.8 W of 189 W and its shell by 0.08 to 0.16 K, less than a 0.5 K change in room temperature does, so the
upper furnace cannot disturb the growth temperature control. The side camera warms by 0.01 to 0.04 K. **No shield
is needed beyond the hood's floor; leave its underside bare aluminum; no water.** Open, needs measurement: the MTI
lid's top temperature and vent air at 750 C, the upper base's underside at 900 C, the loading-end coupling's O-ring
at 900 C (no thermal block possible there), and the sample's cooling time.

## Pace, minutes in air and what stops (summary of out/compare.md)

The upper tube's cycle (drawer, 5-volume Ar purge, slide, infiltration, slide back and purge while cooling, drawer)
is 15 to 36 min against the growth tube's 34 to 57 min, so with infiltration run in parallel the growth tube never
waits: 25 to 42 runs a day, as route C. The robot adds two hand-offs a run (3 to 5 min, as route C) and parks at one
spot for both. The forest spends about 3 to 6 min in room air between the lock's lid and the drawer (via the
balance), the same as route C; the difference is that the drawer lets air into the whole upper tube, which the
purge and an O2 check (REQ-905) clear before heating. If the upper furnace is down, growth goes on; if the growth
furnace is down, stored forests can still be infiltrated; a robot fault or a gas alarm stops both, as in route C.
Servicing the upper furnace is work at 1.3 to 2.0 m over the growth enclosure.

## Open questions

For Rob:
1. Is 90 mm out (not 3 in.) acceptable?
2. Should every forest be infiltrated, or only the twins (the upper tube's pace has room either way)?
3. Weigh before infiltration at the balance (Rob's order), or after only? Skipping the first weighing cuts the
   forest's time in air to about 1 to 2 min.
4. Open the drawer at 200 C (3.4 min of cooling) or 60 C (up to 11.6 min)? Depends on the finger inserts' limit.

For BYU safety (EHS):
1. Is a ventilated hood with a flow switch, a door switch and a detector at its top enough for ethylene and
   hydrogen at 900 C at 1.3 to 2.0 m, and what exhaust rate (100 cfm assumed)?
2. Air enters the upper tube every run (no load lock): is a 5-volume Ar purge with an O2 reading at or below 1 %
   before the flammable valves open acceptable (REQ-905)?
3. The hood's floor overhangs the aisle at 1,344 mm: padding and marking, or carry the enclosure's face up to it?
4. Service of the upper furnace from a step platform above a running growth enclosure.

## Files

- `cad/model.py`, `cad/robot_path.py`, `cad/render.py`: CAD, robot path, renders
  (`cad/out/render_overview.png`, `cad/out/render_side.png`, `cad/out/render_lid.png`).
- `cad/out/report.md`, `cad/out/info.json`, `cad/out/robot_path.md` (the STEP, `cad/out/infiltration_stack_revA.step`,
  comes from `python cad/model.py` without `--no-step`; this run skipped it for time),
  `cad/out/robot_path.json`, `cad/out/planted_fault_cad.md`, `cad/out/render_*.png`.
- `heat.py`, `compare.py`, `out/heat.md`, `out/heat.json`, `out/compare.md`, `out/compare.json`.
- `records-proposals.md`: BOM lines, decisions, risks and requirements to add.
