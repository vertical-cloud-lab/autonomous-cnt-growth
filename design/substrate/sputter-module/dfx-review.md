# Design-for-X review: the sputter module (draft)

Issue 119, 2026-12-31. Agent-proposed, for Sterling and Rob; the level II hazard needs BYU EHS. It follows the
design-for-x skill's review table (section 9) and covers the module as drawn in [`cad/model.py`](cad/model.py) and
priced in [`bom.csv`](bom.csv). Nothing is built, so every "how" below is a plan.

## 1. Custom parts: process and why

| Part (BOM) | Process | Why, and what to watch |
|---|---|---|
| Load lock body, 232 x 110 x 34 mm cavity (SB47) | 6061 machined from plate; O-ring lid groove; KF ports | aluminum is light and easy to machine. **Watch:** the 6 in. CF face that mates to the gate valve needs a stainless knife edge, so either an explosion-bonded aluminum-to-stainless flange or a welded 304 body. The $3,000 to $6,000 estimate may be low for either; ask in the quote |
| Sled, rails (SB49) | 6061 sled 200 x 60 x 8 mm with the pocket and PEEK pads; 304 rails in the cross and the spool; rails machined into the load lock (SB47) | **Watch:** the PEEK pads run on bare 6061 in the load lock, which wears over 29,000 passes a year; hard-anodize those rails or press in 304 strips. The model checks the gaps (2.5 mm to every fixed part), not the wear |
| Mask, 0.1 mm, two 6 x 14 mm openings (SP10, set of 24) | photo-etched or laser-cut 304 shim, on spacer strips under the aperture plate | a thin mask keeps sharp edges (section 2 of the README). **Watch:** a 0.1 mm sheet must stay flat to hold 0.3 mm over the coupon; spring tabs let it lift, not scrape (RISK-212). Prove flatness on a test piece first |
| Aperture plate, 24 x 36 mm opening (SP15) | 1 mm 304, laser-cut, with flats for the snouts | standard sheet; the 2.5 mm gap to the coupon is the tight one |
| Shutter disk, 50 mm, and chimney, 89 mm (SP09) | 304 sheet; the chimney clamped to the gun's front body | the chimney keeps the target out of the windows' and the gate valve's sight (checked) and lifts out with the gun |
| Two 10 in. CF end flanges with ports tilted for 70 degrees (SP12) | welded by a vacuum vendor | **Watch:** a 0.1 degree tilt error moves the beam's spot about 1.3 mm along the coupon (head about 250 mm from the spot; 0.44 mm across the beam, divided by cos 70 degrees), against 1.5 mm of margin at each end. Either the flanges carry a +-0.1 degree tolerance or the head adapters (SP13) tilt; adapters that tilt are cheaper |
| Snouts, OD 14 / ID 10 mm (SP14) | 304 tube, ending 100 mm from the spot | keep iron off the windows (no line of sight from the target, checked) |
| Frame (SB53) | T-slot aluminum | adjustable, standard parts; holds the cross axis 1,000 mm above the floor |

## 2. Assembly paths

| Part | Path | Checked |
|---|---|---|
| Gun, with its 6 in. to 2.75 in. reducer and stem coupler | straight down the 6 in. nipple, 3.86 mm a side | yes: 293 mm of lift in 9 steps |
| Sled and carrier | along the transfer axis, through the gate valve and spool | yes: 36 positions |
| Load lock lid | swings 100 degrees on its pneumatic hinge (SB48); the robot reaches in from above | yes: the robot's whole place, arm and camera included, 2.0 mm closest after the cavity went to 34 mm and the finger slots to 5 and 16 mm ([`fit/out/reach.md`](fit/out/reach.md)) |
| Shutter disk | the drive (SP17) is a 2.75 in. CF feedthrough, too small to pass the 50 mm disk, so the disk goes on its rod while the -x multiport is off the cross, and goes in with the flange along +x | yes: 13 positions with the crystal monitor, 4.6 mm closest (the monitor's tube to the aperture plate) |
| Mask and aperture plate | along +x through the -x arm before the multiport, the mask hung under the plate (the plate is wider than the 6 in. nipple's 97 mm bore) | yes: 13 positions, 11.5 mm closest (the north rail); the plate's supports are not drawn |
| Crystal monitor head and tube | on the -x multiport, its tube from the upper port, in with the flange along +x. The tube was missing from the model until issue 119's check of valid solids; drawn, it rose from a lower port through the plate, so the monitor now takes the upper port (DEC-213) | yes, with the shutter disk; its water lines outside are not drawn |

## 3. Fasteners and tools

CF bolts, KF clamps and T-slot screws, sized from their standards, not measured. Not checked: wrench access to the 6 in.
CF bolts at the top of the nipple with the gun's body and hoses in place, and to the 10 in. CF bolts beside the
ellipsometer arms.

## 4. Service parts

| Part | How often (estimate) | How it comes out |
|---|---|---|
| Iron target (SP03) | about every 1,800 runs at 4 nm, or 45 days at 40 runs a day | vent; unbolt the 6 in. CF flange at the top of the nipple; lift the gun out (checked); change the target on the bench; new copper gasket |
| Chimney and shutter disk | clean at each target change; iron builds up and can flake onto the coupon | the chimney comes out with the gun; the disk off its rod |
| Masks (SP10) | swap at each target change (about 7 um of iron builds up over 1,800 runs at 4 nm) | through an end flange (path not checked) |
| Windows (SP13) | when the ellipsometer's reading of bare alumina drifts | the snouts are the first shield; the head and window come off their 2.75 in. port |
| Crystal (SB30) | when the monitor reports the crystal's end of life | its feedthrough |
| Load lock lid O-ring (SB48) | on a leak, or yearly | Viton cord in a groove |
| Sled pads and rails | inspect at each target change | the sled comes out through the load lock |
| Gate valve (SB33) | about 29,000 cycles a year (40 runs a day, open and shut); its rated life is not checked | maker's service |
| Turbo, scroll pump (SB34, SB39) | the makers' intervals | standard |
| Argon trap (SP20) | the maker's interval | standard |

## 5. Hazards

| Hazard | Level (BYU) | Controls |
|---|---|---|
| Up to 1,000 V DC on the gun, its cable and the target (RISK-208) | II, I after controls | hardware interlock chain: process pressure, gun water flow (SP06), connector cover, gun in its lowered stop; HN cable; grounded chamber; lockout during a target change. Needs EHS review before power-up |
| Strong permanent magnets in the gun (RISK-214) | I | non-magnetic tools for the target change; a warning sign on the gun and its stand |
| Pinch points: load lock lid, gate valve, shutter drive, all pneumatic (RISK-213) | I | the lid and valve move only when the cell is clear or a person holds an enable; flow restrictors; a lockable air dump valve; covers |
| Argon in the room (at most about 41 sccm) and the cover's purge gas | covered by the room's oxygen monitor (SF16) | section 6 of the README |
| Hydrogen near the purged cover at the tube | covered by option C's design | cover vented at the top; the tube's load lock keeps its inert purge before the door opens (REQ-905) |
| X-rays | none | no 10 kV source; no survey needed (the e-beam's RISK-205 is closed) |

## 6. In-situ sensors

| Sensor | Line of sight | Reference |
|---|---|---|
| FS-8 heads, 70 degrees (MTR1) | 90 rays from head to twin to head clear every part (checked) | each coupon's own Al2O3 read before the Fe; calibration films read in the chamber and by RBS (RISK-202) |
| Crystal monitor (SB28, SB30) | its view of the target is **not checked** | the FS-8 reading sets its tooling factor |
| Capacitance manometer (SP05) | none needed | the full-range gauges at base pressure |

## 7. Robot hand-offs

The robot places one growth carrier, turned 90 degrees, in the sled's pocket in the open load lock and takes it out
again: blade clearance in [`cad/out/report.md`](cad/out/report.md), the arm's reach in
[`fit/out/reach.md`](fit/out/reach.md). The carrier then goes to the tube's shelf, already checked for option C.

## 8. Cost

No cost target is set per subsystem (overview, question 36). The module is $104,937 to $146,137 in parts, 21 % of
the baseline's high end. Twenty-six of its 58 lines with a quantity are estimates; the largest are the transfer arm
(SB32), the custom flanges (SP12), the load lock (SB47) and the FS-8 head (MTR1, counted in metrology).

## 9. Proof of concept

- POC-204, whether openings of 5 to 200 um stay clear under blanket iron: not run (RISK-209).
- A mask flatness test piece: proposed above.
- Iron at 20 W on a 3 in. target: a question for the maker, then a commissioning test.

## 10. Not checked

The plate's supports; the crystal monitor's view of the target and its water lines outside;
wrench access to the CF bolts; the gate valve's cycle life; the flanges' angle tolerance; and anything that needs the
real parts (pump-down time, the rate at low power, target drift, the twin against its sample).
