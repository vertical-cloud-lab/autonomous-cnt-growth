# Shared load lock (DEC-214 option B)

Issue 119, 2027-01-01. On 2027-01-01 Rob and Sterling agreed on a load lock shared by the sputter chamber and the
growth tube. Sterling: "we both agreed on the shared load lock design that allows us to perform growth without
exposing the iron to air" (DEC-214, closed as option B). Option A, with two load locks and the robot carrying the
coupon through room air, is superseded but kept in [`../sputter-module/`](../sputter-module/README.md) for reference.

Everything here is **agent-proposed** unless it quotes Rob, Sterling or a maker. Rob's proposals from his comment of
2027-01-01 04:28 UTC are marked **proposed (Rob)** until Rob or Sterling confirms each one. Nothing is built, bought or
quoted, and no vendor has been contacted.

| Folder | What it gives |
|---|---|
| [`CONCEPT.md`](CONCEPT.md) | the hardware by port, and one run step by step: the concept every script here works from |
| [`bom.csv`](bom.csv) | the shared lock's parts, SL01 to SL40 (`python bom/rollup.py` rolls it up with the other BOMs) |
| [`cad/model.py`](cad/model.py) → [`cad/out/report.md`](cad/out/report.md) | CadQuery model of the lock, the sputter cross, the tube's end, both gates, both arms, the lift, the lid, the pumps and the enclosure wall: 38 checks over every step of the motion, five planted faults, STEP |
| [`cad/render.py`](cad/render.py) → [`cad/out/stills/`](cad/out/stills/) | renders (whole arrangement, lock with the carrier presented, the exchange, plan view) |
| [`fit/reach_lid.py`](fit/reach_lid.py) → [`fit/out/reach_lid.md`](fit/out/reach_lid.md) | the robot's arm at the open lid: reach, joints, collisions, fingers against the lift's prongs |
| [`fit/fit.py`](fit/fit.py) → [`fit/out/fit.md`](fit/out/fit.md) | room size with the lab plan's rules |
| [`process/`](process/README.md) | the transfer step by step (pressures, minutes, oxygen and water), runs a day, Rob's pump and cooling proposals checked, the safety case |
| [`../../../operations/maintenance-automation/`](../../../operations/maintenance-automation/README.md) | every recurring task, how much of it the instrument could do itself, the quartz tube swap worked through |
| [`../../growth/infiltration-stack/`](../../growth/infiltration-stack/) | the infiltration furnace above the growth furnace (DEC-262), against route C |

Run (CadQuery needs Python 3.12; see the cad-and-visualization skill):

    python design/substrate/shared-lock/cad/model.py            # checks, report, STEP
    python design/substrate/shared-lock/cad/model.py --fault F1  # planted faults F1 to F5
    python design/substrate/shared-lock/cad/render.py
    python design/substrate/shared-lock/fit/reach_lid.py
    python design/substrate/shared-lock/fit/fit.py
    python3 design/substrate/shared-lock/process/transfer.py
    python3 design/substrate/shared-lock/process/pumps.py

![The whole arrangement](cad/out/stills/01_whole.png)

![The lock with the carrier presented at the open lid](cad/out/stills/02_lock_present.png)

## 1. Short answers

- **Does it fit and work?** In CAD, yes. All 38 checks pass and all five planted faults are caught. The checks cover
  interference in nine configurations of a run, clearances along every sled and lift move, the lid's swing, both gates
  closing, the strokes, the far multiport's ports, the enclosure split and the room kept for a rack. The robot reaches
  into the open lid from a 590 mm dock with 74 mm of reach to spare (from option C's 700 mm dock it does not). The
  smallest room is 6.05 x 5.80 m, against 8.30 x 5.10 m for option A. Nothing is measured yet.
- **One arm or two?** Two arms and two sleds. Option C's 36 in. tube arm keeps the quartz sled on the tube side. A
  24 in. arm on the sputter chamber's far multiport drives an aluminum sputter sled through the sputter gate. A lift
  under the lock carries the carrier between the sleds and up through a powered lid, where the robot loads it from
  above. A single arm through both chambers would keep the tube's gate from closing (Rob's side found this), and the
  tube's sooted sled would travel into the sputter chamber. An 18 in. sputter arm is 11 mm short (planted fault F2).
- **Strokes.** Tube arm 901 of 914 mm. Sputter arm 468 of 610 mm. Lift 186 of 200 mm.
- **Does the iron meet air?** No. It meets argon and vacuum only, from the end of coating to the hydrogen step. It
  still meets oxygen and water, from the chamber's water while it waits, from the lock's leftover air during the bypass
  and from the argon. Whether that dose matters for growth is **open and needs an experiment**: the round trip of
  REQ-209, which only the shared lock allows. It is not settled by a model (Rob's preference).
- **Runs a day.** Option A makes 40 (25 with the slow tube). The shared lock as drawn makes 36 (24). It makes 39 (26)
  with the IDP-3 (G40) kept as the lock pump, and 42 (30) if the forest cools lifted off the sled on the lift's prongs.
  An argon curtain at the lid would give 43 (31), and a 2-slot buffer 48 (35). The details are in
  [`process/out/transfer.md`](process/out/transfer.md) section 5.
- **Cost.** The shared lock's lines (SL01 to SL40) come to $26,331 to $43,474, including Rob's HiCube. They replace:
  - the sputter module's own load lock (SB47, SB48);
  - its turbo set (SB34 to SB39, $23,106), with its foreline hose and two KF40 valves (SB42, SB43, SB46), which the
    HiCube's own foreline and G39 make unnecessary;
  - its chiller (SB45, $7,585);
  - its purged cover;
  - option C's side door and second arm (its second gate, adapter, arm drive and reducer, GC22, the blank top and
    the KF40 adapter);
  - the growth chiller that option C never used (G57 and fittings, $3,278 to $3,340).

  The **option C request falls from $956,016 to $1,383,348 to $936,390 to $1,365,313**, which leaves $34,687 under
  the $1.4M line at the high end ([`bom/cost.md`](../../../bom/cost.md)).
- **Maintenance.** Build in now the recommended items ($5,641 to $14,193 plus 40 to 80 h of software; not yet in the
  BOM). Leave room for a robot tube swap. Leave cleanup, cylinders and opening chambers to people. Section 7 has the
  list.

## 2. The layout

The lock is option C's 6 in. CF cross (GC10) at x = 856.2 mm in option C's growth frame. Its ports are:

- **-x:** option C's stack to the tube, unchanged: the inner gate GC08 and its adapters.
- **+x:** the 36 in. tube arm (GC12).
- **+y:** the sputter gate (SB33), the spool (SB07), a reducer and the sputter module's 10 in. cross, centered
  468 mm behind the lock.
- **-y:** a viewport (SL10) with a small camera (SL37) watching each exchange.
- **+z:** a custom flange with an O-ring face and a powered lid that opens 100 degrees toward +y (SL01).
- **-z:** a 6 to 4.5 in. reducer (SL03) and a lower 4.5 in. cross (SL02). The lower cross carries:
  - the lock pump's line (KF40 adapter SL04, valve G39, hose SL06, pump G40 on the floor);
  - the gauge;
  - the vent, with a diffuser (SL31);
  - the two-stage bypass valve (SL08), whose 3/4 in. line enters the far multiport's lower port;
  - at the bottom, the lift (SL09).

The sputter module's sled runs in rails through the spool into the lock. Its face is at z = 21 mm, the sputter
model's `z_face`, so the sputter module's mask and aperture heights follow it. The tube's quartz sled (GC17) steps
45 mm aside in the lock so the lift's fork passes. The lock holds about 7.5 L.

Top loading follows Rob's proposal: it drops GC22 and one GC13. Option C's second gate (GC08), its ISO adapter
(GC09), the arm's second reducer (GC14), the 6 in. blank (GC11), the PEEK shelf (GC18) and the KF40 adapter (GC19)
come out too. The changes are in the growth BOM's notes.

The sputter module, its HiCube and the lock pump stand outside the growth enclosure, whose wall steps back behind the
sputter module. Only the KF40 adapter passes the wall, in a boot. The robot docks 590 mm from the growth face (the
lab plan's growth dock) and reaches the open lid at 1,051 of its 1,125 mm.

### One run

Condensed from [`process/out/transfer.md`](process/out/transfer.md) section 1. Minutes are estimates, low to high.

| Steps | What happens | Minutes |
|---|---|---|
| 1 | Growth ends; the tube is purged with argon (5 tube volumes); the inner gate opens and the tube arm pulls the forest into the lock; the gate closes | 4 to 9 |
| 2 | Argon flush to the exhaust while the forest cools to 60 C on the sled (2.2 to 5.1 min if lifted onto the prongs instead); the lid opens, the lift raises the forest, the tube sled steps 45 mm aside and the robot takes the forest; the lid closes | 8 to 19 |
| 3 | The lock pump takes the lock to 4 mbar; three argon dilution cycles; the two-stage bypass to 0.05 mbar; a rate-of-rise check; the sputter gate opens, the sputter arm brings the coated coupon over the tube sled, the lift moves it onto the tube sled and the gate closes | 8 to 12 |
| 4 | Purified argon fills the lock; the inner gate opens; the tube arm pushes the coupon into the growth zone and retracts; heat-up in argon until hydrogen starts | 6 to 12 |
| 5 | During growth: flush, lid open, the robot sets the next bare coupon on the lift, pump, dilution, bypass and check, the sputter sled takes it to the gun, argon fill; the coupon is coated and read | off the critical path |

The process study has every sub-step, with pressures and the oxygen and water the iron meets
([`process/out/transfer.md`](process/out/transfer.md)).

## 3. Checks

Model: [`cad/out/report.md`](cad/out/report.md), 38 of 38 pass. The numbers closest to their limits:

| Check | Value | Limit |
|---|---|---|
| fork passing the tube sled's reliefs (lift moves a, c, d, e) | 0.75 mm | 0.75 mm |
| coupon under the fixed mask | 0.30 mm | 0.2 mm |
| tube sled under the parked sputter sled | 4.00 mm | 3.0 mm |
| sputter sled past the spool | 3.97 mm | 3.0 mm |
| tube arm stroke | 901 of 914 mm | |
| lift stroke | 186 of 200 mm | |
| robot's open fingers to the lift's prongs at the grip | 1.8 mm | 1.5 mm |
| robot's reach at the lid | 1,051 of 1,125 mm | |

The fork's 0.75 mm is the relief clearance we chose for the quartz sled, not a margin found. Size the reliefs once
the lift's sideways runout is measured, as the cad-and-visualization skill asks for margins near the input's
uncertainty.

Planted faults, each caught ([`cad/out/faults.json`](cad/out/faults.json)):

| Fault | What is wrong | Caught by |
|---|---|---|
| F1 | sputter sled 5 mm lower | the tube sled's path under it |
| F2 | 18 in. sputter arm | the sputter arm's stroke |
| F3 | prongs outside the tube sled's reliefs | interference in three configurations and the lift moves |
| F4 | tube sled 75 mm aside | the tube arm's stroke |
| F5 | sputter gate's actuator turned up | interference with the lid in two configurations, and the lid's swing |

The reach check fails as it should at a 1,000 mm dock, and also at 700 mm, where the approach needs 1,140 mm
([`fit/out/reach_lid.md`](fit/out/reach_lid.md)).

**Room** ([`fit/out/fit.md`](fit/out/fit.md)). With option C, the shared lock and the sputter module, the lab
plan's 31 rules pass in 6.05 x 5.80 m (35.1 m2). Option C alone needs 6.00 x 5.10 m, and option A needed 8.30 x
5.10 m. The sputter arm is the deepest part, 1,935 mm behind the growth face. Today's room (6.00 x 4.65 m) passes 13
of 39 rules. The fit does not place the sputter module's rack; behind the furnaces is the candidate spot, about 3.4 m
of DC cable from the gun, inside its 4.57 m cable.

## 4. Safety

The safety case is in [`process/safety.md`](process/safety.md):

- **Flammable gas near the lock pump and the gun.** An argon flush of three lock volumes to the lab exhaust is proved
  by a flow switch and a hardwired timer before the lid or the pump's valve may open (REQ-923). Hardwired interlocks
  cover the gates, the valves and the gun's supply (REQ-924). The lock pump sees flammable gas only below a quarter of
  its lower limit (REQ-925).
- **Pump ratings for flammable gas, in the makers' words.** The HiPace and MVP manuals list explosive media as improper
  use. The IDP-3's newer instructions allow flammable gas below a quarter of the lower limit. Vacuubrand's MD 4C EX is
  ATEX rated inside, if BYU EHS asks for that. The HiCube sees only traces of the tube's gas: after the flush the lock
  holds under 0.005 % (tube purged), and three dilution cycles follow before the bypass opens.
- **Soot and loose nanotubes.** Two sleds keep the tube's sled out of the sputter chamber. The forest is lifted out
  before pumping. Venting is soft and the bypass orifice-limited, and the gate opens only at 0.05 mbar. A baffle and a
  catch tray (SL40) catch debris. We would notice through the bare Al2O3 reading, the crystal monitor's idle mass
  gain, the chamber's rate of rise, the supply's arc count and weekly wipes of the lock (REQ-210).

## 5. Pumps and cooling (Rob's proposals, checked)

The numbers are in [`process/out/pumps.md`](process/out/pumps.md).

| Proposal (Rob) | Check | Status |
|---|---|---|
| HiCube 300 Neo on the sputter chamber in place of SB34 to SB39 | 41 sccm of argon is 0.69 hPa L/s, 35 % of the TC 110's 2 hPa L/s; foreline about 3.7 hPa against 15; $10,562 to $11,995 | proposed (Rob), agent agrees (DEC-215, SL20) |
| small oil-free pump on the lock in place of G40 | a 6 mbar or 10 mbar pump cannot reach 4 mbar; keeping the IDP-3 makes 39 runs a day against 36 | proposed (Rob); agent suggests keeping G40 (DEC-216) |
| no growth chiller | option C draws no water line; G57 and fittings ($3,278 to $3,340) out of option C | proposed (Rob), agent agrees (DEC-218) |
| building chilled water for the gun | needs Facilities' answers; if the gun's water is at cathode potential, conductivity decides direct use or a clean loop | proposed (Rob), open (DEC-217, REQ-933) |
| bypass over about 15 s | would need about 8 hPa L/s into the turbo, four times the TC 110's argon rating; 1.9 to 2.6 min with the 3/4 in. line drawn | agent: not feasible as stated (DEC-224) |

**What we need to know about the building water** (for BYU Facilities, shortest first; details in
[`process/README.md`](process/README.md) section 4):

1. Is there process chilled water in or near the room?
2. Its supply temperature over a year, against the room's dew point?
3. Supply and return pressures, and the flow available?
4. Its conductivity, then particles, inhibitors, glycol and pH?
5. The outage schedule?
6. Backflow rules, and whether a drip tray and leak sensor are required?

## 5a. The infiltration furnace above the growth furnace (DEC-262, proposed (Rob))

Drawn and checked in [`../../growth/infiltration-stack/`](../../growth/infiltration-stack/README.md) (DEC-270 to
DEC-277, RISK-267 to RISK-275, REQ-264 to REQ-270; Rob's stack, with agent-proposed details):

- **It fits.** The upper tube sits 1,676 mm above the floor and 305 mm in front of the growth tube, toward the robot; at
  the rear it would be out of reach and would crowd the side camera and the growth lid. A drawer on the tube's end cap
  pulls option C's sled out 90 mm (Rob said about 3 in.; at 76 mm the gripper clears the hood's wall by only 4.7 mm). The
  furnace slides over the sample, and a ventilated hood surrounds it. The CAD checks pass, and a planted fault fails as it
  should.
- **The robot.** The robot path was checked against the hood's walls, top, shutter and duct, a stand-in growth
  enclosure, option C's camera, bracket and backlight, the gas and exhaust lines, and the wrist camera's and gripper's
  cables. One parking spot serves both hand-offs: 874 of 1,125 mm at the lid and 1,000 mm at the upper tube, with 3.9 mm
  from the wrist to the hood's wall. That spot is 255 mm from the growth face. **From the lab plan's 590 mm dock the upper
  tube is 1 mm out of reach (1,126 of 1,125 mm)**, so either the lab plan reserves the closer spot or the tube moves about
  50 mm toward the robot (an estimate, not yet run). The wrist camera must face away from the hood. Checked here with
  this folder's lock CAD: from that closer spot (arm base 93.8 mm further along +x, 255 mm off the face) the lid pick
  passes at 819 of 1,125 mm with 1.8 mm to the prongs ([`fit/out/reach_lid.md`](fit/out/reach_lid.md), variant
  `--dock-gap 255 --dock-dx 93.8`). In plan, the robot's base and tower clear every part of the lock's model, with 50 mm
  to the deck's front edge (bounding boxes from `cad/out/plan_boxes.json`). The lab plan's lane and turning rules
  have not been rerun for that spot.
- **Heat.** The growth furnace's shell runs at 61 C at 750 C. The 12.7 mm aluminum floor between the furnaces stays at
  22.6 to 24.5 C, and the growth furnace's heat loss changes by 0.4 to 0.8 W of 189 W, so no shield or water is needed.
  Still to measure: the loading end's O-ring at 900 C, and the sample's cooling (3.4 to 11.6 min).
- **Cost and pace against route C.** Parts cost $17,471 to $31,021, against route C's $22,180 to $40,180 (PS50 corrected
  to the 2 in. furnace). Growth still makes 25 to 42 runs a day, because the upper tube's cycle (15 to 36 min) is shorter
  than the growth tube's. The robot time added is the same as route C's. The drawer lets air into the tube every run, so
  an argon purge and an O2 reading of 1 % or less come before the flammable gas opens. **Option C with the stacked furnace:
  request $953,861 to $1,396,334, $3,666 under $1.4M; with route C it is $958,570 to $1,405,493.**

## 6. The 10-sample rack (option, quantity 0)

It stays an option. DEC-222 leaves the 2-slot buffer and Rob's rack out of the base, because both keep fresh forests
in the lock while the sputter gate is open. The room is kept: a CAD check holds everything but the lower cross and the
lift out of 150 mm around the lock's axis under its bottom flange. The lock pump stands outside that room.

Adding it later means replacing the lower cross with a rack chamber and lengthening the lift. The mechanism is not
designed. A vertical stack can only be served from its top, so the rack would index the chosen slot under the lift,
on a carousel or a sliding cassette. A 10-slot carousel at a 60 mm pitch would reach about 230 mm (estimate) from the axis on one
side, more than the 150 mm kept, so the pump's line would move about 80 mm then (cheap: a hose). Rob's estimate of
**$21,000 to $42,000 extra** stands and has not been re-priced. The lock's -y port (a viewport now) is the other place
a rack chamber could go, but a chamber there would stand in the robot's 590 mm dock gap.

## 7. Maintenance

The maintenance study ([`operations/maintenance-automation/`](../../../operations/maintenance-automation/README.md);
an idea from Sterling to explore, not a requirement) lists every recurring task with its interval, time and downtime,
and compares five ways of handling each. Its recommendation:

| | As drawn | Recommended | Everything automated |
|---|---|---|---|
| Person-hours a year | 442 | 304 | 276 |
| Downtime from person tasks | 434 h | 134 h | 94 h |
| Runs a year | 8,309 | 9,155 | 9,207 |
| One-time cost | none | $5,641 to $14,193, plus 40 to 80 h of software | $31,550 to $75,311 |

- **Build in now:** a tube cartridge (the spare tube in its own KF50 couplings, leak-tested on the bench), a camera
  slide mount, a short flexible inlet line, a tube-side gauge for an automatic leak check, automatic hydrogen
  changeover, liquid argon, a second soot trap, the lock's catch tray and screen, a lid O-ring insert ring and a
  gripper cleaning station.
- **Leave room for:** lid actuators and a robot tube swap ($15,000 to $40,000), and a spare lock pump.
- **Leave to a person:** cleanup after a broken tube, gas cylinders, opening chambers.

**Quartz tube swap.** As drawn it takes 90 min hands-on and 522 min down. With the cartridge it takes 45 and 476. The
leak check afterwards is a vacuum rate-of-rise on the tube side (3.7 L) through G39 to the lock pump, against 1e-4
mbar L/s with two holds (REQ-953). A broken tube trips F23 and latches the fault (REQ-956). Cleanup is for a trained
technician with a HEPA vacuum and a P100 respirator, about 20 h down.

**A design problem it found:** option C's growth-furnace lid strikes the side camera's lens at 69.4 degrees. The
camera must slide back about 95 mm first (RISK-966, IF-19).

The recommended items are **not in the BOM total** until Sterling accepts them. If accepted, they add $5,641 to
$14,193, less the catch tray already in SL40 (count it once).

## 8. Records

| Record | What changed |
|---|---|
| decisions | DEC-214 closed as option B (quote above); DEC-215 to DEC-224 (process study; Rob's proposals labeled), DEC-225 (this layout), DEC-966 to DEC-969 (maintenance), all pending except DEC-214 |
| requirements | REQ-207 to REQ-210, REQ-923 to REQ-925, REQ-933, REQ-952 to REQ-958 added; REQ-306 rewritten for a tube at the room's pressure and the shared lock; REQ-204 points to REQ-208 |
| risks | RISK-215 to RISK-222 (process), RISK-966 to RISK-972 (maintenance) |
| interfaces | IF-26 (the lock), IF-27 (the robot's way in), IF-28 (utilities); notes on IF-08, IF-13 and IF-19 |
| infiltration stack | DEC-270 to DEC-277, RISK-267 to RISK-275, REQ-264 to REQ-270; PS70 to PS79 (qty 0) and PS50's furnace corrected in `metrology/bom.csv`; a budget scenario in `bom/budget.yaml` |
| BOM | SL01 to SL40 in this folder's [`bom.csv`](bom.csv), checked against the model's own parts (`cad/out/parts.txt`) and rolled up as the module `shared-lock`; SB34 to SB39, SB42, SB43, SB45, SB46, SB47, SB48 and SP21 to SP23 to 0 (SB40's second gauge and SB44's second vent valve now serve the shared lock); SB32 to 24 in.; SP20 to two purifiers; option C quantities for one lock; G57 and its fittings out of option C |

## 9. Open questions

**For Rob** (shortest first):

1. Two sleds, so the tube's quartz sled never enters the sputter chamber: agreed?
2. Keep the IDP-3 (G40) as the lock pump (39 runs a day against 36 with a small diaphragm pump)?
3. A 24 in. sputter arm (an 18 in. one is 11 mm short)?
4. May the forest cool on the lift's prongs (42 runs a day against 36)? This needs a bench test of the prongs' heat.
5. Purified argon for the lock and the tube (two purifiers, $2,481): worth it?
6. The rack or the 2-slot buffer: is the aim hours without the robot, or pace? Both keep fresh forests in the lock
   while the sputter gate is open.
7. Is the round trip of REQ-209 the right experiment for whether the iron's dose matters, and which holds and gases?
8. For the stacked infiltration furnace: is 90 mm out (not 3 in.) OK? May the drawer open at 200 C? Weigh before
   infiltration? Reserve a closer parking spot for the robot, or move the upper tube about 50 mm toward it?

**For BYU safety (EHS)** (shortest first; [`process/safety.md`](process/safety.md) section 3):

1. Argon use in the lock under the room's oxygen monitor.
2. The exhaust tie-in of the lock's flush and the lock pump.
3. Nanotube debris from the lock: wiping, vacuuming and the waste stream.
4. The powered lid beside the robot (pinch point).
5. The building water hookup at the gun, with Facilities.
6. The lock pump: the IDP-3 or a plain diaphragm pump behind the verified flush, or an ATEX pump.
7. The flush-before-pump and flush-before-lid rule, the interlock matrix and the helium test.
8. The gun's 1 kV beside the lock, outside the flammable-gas enclosure.
9. The inner gate as the boundary between the flammable-gas tube and a lock pumped during growth.
10. Cleanup after a broken tube (RISK-971), and whether it needs a written procedure under the respirator program.
11. For the stacked infiltration furnace: the head-strike edge of the hood's floor at 1,344 mm; air in the upper tube
    every run, cleared by a purge and an O2 check; service above a running growth enclosure; whether the hood, its
    switches and a detector at its top suffice for ethylene and hydrogen at 900 C, 1.3 to 2.0 m up, and at what exhaust
    rate (100 cfm assumed).

**Need an experiment, open:** whether the iron's oxygen and water dose before the hydrogen step changes growth
(REQ-209, DEC-223); the forest's cooling on the prongs; how much soot reaches the sputter chamber (REQ-210); the lock's
outgassing after the lid opens, which sets the rate-of-rise limit; the lift's runout against the 0.75 mm reliefs.

**Vendor questions, drafted and not sent** (ready for Sterling to send):

- [`outreach/vendors/kurt-j-lesker-sputter-2026-12-31.md`](../../../outreach/vendors/kurt-j-lesker-sputter-2026-12-31.md),
  questions 6, 10 and 11: the gun's water and whether it is at cathode potential; whether the inner gate seals with the
  tube at room pressure and the lock pumped; a price for the 24 in. arm.
- [`outreach/vendors/pfeiffer-hicube-2027-01-01.md`](../../../outreach/vendors/pfeiffer-hicube-2027-01-01.md): the
  HiCube 300 Neo air cooled at this argon load, sealing gas, the foreline, mounting under the cross, and the control
  interface.
