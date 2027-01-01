# Interfaces between the subsystems

Integration of the issue 9 kickoff, 2026-12-09. The ten tasks ran in parallel, and most of them
designed against placeholders for the others: the safety, mechanical and in-situ tasks drew a 2 in.
hot-wall tube, while the growth task chose a cold-wall cell (a water-cooled 4.5 in. CF six-way cross
fed by a 1 in. preheat tube). This page lists what each subsystem assumes about the others, what the
integration fixed, and what is still open with its options and owner.

[`design/integrated/check_interfaces.py`](../design/integrated/check_interfaces.py) computes each
check from the subsystem models' own parameters, BOMs and documents (nothing is copied), and
`check_all.py` runs it. A check listed below as open does not fail the run; a new failure does, and
so does an open check that starts passing, so this page has to be updated with it. Its last output is
[`design/integrated/out/interfaces.json`](../design/integrated/out/interfaces.json). Planted faults
(`--plant-fault`) make the passing checks fail.

All numbers are agent-proposed unless a source says otherwise. Every open item needs a decision by a
person; the "owner" column names the task folder that should carry the change.

## 1. Status

| Id | Interface | Status | Owner |
|---|---|---|---|
| IF-01 | Sample carrier format | **open**: four formats | growth with robotics, then mechanical and in-situ |
| IF-02 | Carrier transfer into the cell | **open**: no mechanism in any BOM | growth |
| IF-03 | Hand-off height | **open**: 48 mm apart | robotics and growth |
| IF-04 | Window opposite the side viewport (shadow imaging) | **open** | growth and in-situ |
| IF-05 | Lens working distance through the viewport | fixed in the integration pass (Edmund 62-932, 173 mm) | in-situ |
| IF-06 | Camera field inside the viewport aperture | pass | in-situ |
| IF-07 | The cell's single top port | **open**: up to three claimants; the probe now hangs from a KF40 port; infiltration adds up to 155 mg to the balance's load (PR 42); option C's Raman goes through the backlight-side flat instead (issue 84) | growth, in-situ, mechanical |
| IF-08 | One room for the layouts | **open**: 7 x 6 m vs 7 x 5 m; the bench needs a slab on grade (PR 42) | facility (safety task) |
| IF-09 | Growth bench inside both growth enclosures | pass | |
| IF-10 | Interlock inputs: safety matrix vs control I/O list | fixed in the integration pass | control |
| IF-11 | Run-record keys for the integrated hardware | **open**: 7 keys missing, plus 4 from the simulation wave | control |
| IF-11b | In-situ height stream in the run record | pass | |
| IF-12 | Gas volume behind the purge time | fixed in the integration pass: 4.31 L in the calculation; the simulation wave's cross-check found six volumes in the records, two of which should move (PR 42) | safety, control |
| IF-13 | Cooling water for the cell | **proposed** (agent, issue 84): chiller G57 on the floor beside the growth enclosure, one continuous coil G50, flow switch G51 into `cooling_ok` (F22); building water stays the Facilities alternative (checked by `design/growth/analysis/cooling.py` and `groups/water.py`); the simulation wave sized the load at up to about 220 W with the stage's convection (PR 42) | growth and facility |
| IF-14 | Gas set and the in-situ probe's mount (not scripted) | **open**: the O2 mix makes CO with ethylene present (PR 42) | safety, mechanical |
| IF-15 | Hard-wired safety chain hardware | fixed at integration | safety |
| IF-16 | Facility power for the growth module | fixed at integration | facility |
| IF-17 | Robot's place at the mechanical at-line station | **open**: punch, arm and z-stage over the seat; fix proposed and checked in the robot cell (DEC-714: load shuttle), not yet in the mechanical model | mechanical with robotics |
| IF-18 | Loading the at-line nanoindenter (KLA G200X) | **open** (not scripted): tray slides out horizontally, manual lid and lock, no API | mechanical with robotics |
| IF-19 | The furnace lid's sweep | **open** (not scripted): 573.9 mm high during the swing; 442.7 to 500.5 mm deep at rest, up to 110.5 mm behind the base | robotics with growth |
| IF-21 | Robot loading and gas at the NETZSCH TMA (option M92) | **open** (not scripted): hoist motorized, swivel by hand, 33 deg loading corridor | mechanical with robotics and safety |
| IF-22 | Thermocouple plug and jack inside the KF50 tee | **open** (not scripted): mated length 47.65 mm, 180 C limit | mechanical (in-situ probe) |
| IF-23 | Mass flow controller cable (Alicat DB9M) | **open** (not scripted): pinout recorded, about 60 mm for the hood and bend | growth with control |
| IF-20 | Camera mount at the growth deck's edge | **open** (not scripted): drawn shelf, deck taps, no BOM line; the structural FEA proposes carrying it from the cell stands (PR 42) | in-situ with growth |
| IF-24 | Process exhaust to the growth enclosure's exhaust collar | **open** (not scripted): two open ends with an air gap, never sealed to the duct | growth with lab layout and safety |
| IF-25 | Water line into the process gas, and its check at the exhaust cross | **open** (not scripted): mixing tee 150 mm before the inlet cap; hygrometer on the cross | growth with control |
| IF-26 | The shared load lock between the growth tube and the sputter chamber | **proposed** (agent, issue 119; DEC-214 option B agreed, DEC-225's layout proposed): 38 CAD checks pass | substrate with growth |
| IF-27 | The robot's way into the shared lock (top lid) | **proposed** (issue 119): the robot docks 590 mm from the growth face, not 700 | robotics with substrate |
| IF-28 | Utilities at the shared lock and the sputter gun | **open** (not scripted): building water for the gun (REQ-933), the lock pump's exhaust, the argon purifiers, the flush's flow switch | facility with substrate and safety |

## 2. Fixed at integration

- **IF-15, the hard-wired chain was in three BOMs.** The control task (E801 to E804) and the safety
  task (SF1, SF4, SF7, SF9, SF10) listed the same safety controller, contactors, E-stops and
  over-temperature relay, and the growth task listed its own limit controllers (G83) and heater
  contactors (G85). One owner per part now: the safety BOM for the controller and E-stops, the growth
  BOM for the parts its assembly installs in its controls box. Control's E801 to E804 and safety's SF7
  and SF9 are at qty 0, each with a note pointing at the line that counts it.
- **Two contactors in series per heater.** The control task's single-fault analysis
  (`python -m cntctl interlocks`) finds one contactor per heater unsafe, and
  [`design/safety/interlocks.md`](../design/safety/interlocks.md) asks for two in series on each
  high-energy output. The growth module has two heater outputs (the furnace and the stage-heater
  supply), so G85 is now 4 contactors with the safety task's part (WEG CWBS12-33-30C03), and the growth
  assembly's callout B7 shows 4.
- **The dew point sensor** (in-situ C23, qty 0) is counted as the growth module's hygrometer (G44).
- **IF-16, facility power.** The facility requirements carried a 208/240 V 50 A furnace circuit "until
  the growth task fixes the furnace load". The growth task chose a 120 V furnace (G1) and a stage-heater
  supply (G84), so [`facility/requirements.md`](../facility/requirements.md), REQ-932 and RISK-914 now
  say two dedicated 120 V 20 A circuits (agent-proposed until both datasheets are read).
- **IF-05, lens working distance (fidelity integration pass, 2026-12-10).** The in-situ task chose
  Edmund's 62-932 0.5X PlatinumTL bi-telecentric lens (173 mm working distance; DEC-407), so the lens
  front sits 176.0 mm from the forest against the 145.9 mm that the viewport flange (face 118.0 mm from the
  forest), the filters and the 15 mm standoff need. The camera in the animation is now in focus. With Lesker's
  CF hardware rebuilt (reconstruction run 11, PR 40), the VPZL-450's glass sits 4.801 mm behind the knife face
  and is 63.48 mm across, so IF-06's aperture radius is 31.7 mm (was 35.5); the field still fits.
- **IF-10, interlock inputs (same pass).** [`control/io-list.csv`](../control/io-list.csv) now has the six
  safety-matrix inputs (`cooling_ok`, `doors_closed`, `laser_cover_ok`, `purge_supply_ok`, `robot_clear`,
  `supply_ok`, on the XS26-2 and XS16SI's spare safety inputs), the gas task's V1 to V9 outputs and the V1
  and V2 position switches, and the chain function and its exhaustive test take them. The check now
  reads signal names with digits too (`o2_room_ok`).
- **IF-12, purge volume (same pass).** [`design/safety/safety_calcs.py`](../design/safety/safety_calcs.py)
  times the purge on 4.31 L: an equivalent 60.2 mm x 1.41 m cylinder (4.0 L, rounded up from the growth
  module's about 3.6 L with the gate valve open) plus 0.3 L of lines, so 19.7 min at 1 slpm (DEC-983). Two
  flow purges then no longer fit REQ-310's 45 min run, so the run time rests on pump-and-backfill
  (REQ-306).
- **Record ids.** In-situ's REQ-IS-0n, RISK-IS-0n and DEC-IS-00n became REQ-40n, RISK-40n and DEC-40n,
  and simulation's DEC-SIM-00n became DEC-60n, so `trace_check.py` and the proposal consistency check
  accept them (see [`worklog.md`](../worklog.md) for the map).

## 3. Open interfaces

### IF-01 Sample carrier (the most important one)

| Subsystem | Assumes |
|---|---|
| Growth ([`design/growth/cad/model.py`](../design/growth/cad/model.py)) | fused quartz 44 x 32 x 1.6 mm, overhanging a 1 in. button heater so fork tines pass beside it; one 20 x 20 mm Si coupon |
| Robotics ([`design/robotics/cad/model.py`](../design/robotics/cad/model.py)) | fused quartz 60 x 30 x 3 mm, two edge notches for V-inserts, a 25 mm substrate pocket, on 6 mm pads at every station |
| Mechanical ([`design/mechanical/cad/model.py`](../design/mechanical/cad/model.py)) | 25.4 mm disc, 5 mm thick, on a 1 in. kinematic base; 8 mm chip |
| In-situ ([`design/in-situ/cad/model.py`](../design/in-situ/cad/model.py)) | three 4 x 3 mm substrates side by side on a 6 x 20 mm stage, across a 14.2 mm field |

One carrier has to work everywhere: on the stage heater at 950 C in H2 and C2H4, through the 2.5 in.
gate valve, in the robot's gripper, on the balance pan, under the camera and in the mechanical
stations. **Proposed:** start from the growth carrier, because the hot zone is the tightest constraint
(quartz, 1 in. heater, 63.5 mm valve bore), and add the robot's two edge notches to it; the robot
model's gripper and pockets are re-run at 44 x 32 x 1.6 mm. Mechanical replaces its disc with a
kinematic adapter that takes the same carrier, and in-situ sets its substrate row on the 20 mm coupon
(three 4 x 3 mm pieces fit across 20 mm with 1.5 mm gaps, so REQ-402 still holds). Rob's answer to
"coupon size?" (growth question 8, robotics question 3) decides it.

**Heated field (reconstruction run 2, PR 40):** a 20 x 20 mm coupon's corners (28.3 mm across) fall outside
even the drawn 21.3 mm element field of the 1 in. button heater, and a unit like the 2000-style one would leave
18.3 mm. The hot-zone and uniformity assumptions behind the coupon size have to allow for cooler corners, or
the coupon shrinks to about 15 x 15 mm (21.2 mm across; agent-proposed).

**Substrate run (ping I, PR 70; DEC-201, agent-proposed):** the thermal FE model, rerun with the coupon resized,
gives 7.1 K across a 15 mm coupon's 13 mm catalyst square and 39.6 K across a 20 mm coupon's 18 mm square
(quartz carrier, heater at 950 C, medium mesh). Proposed format: one 15 x 15 x 0.5 mm coupon a run in a 15.6 mm
pocket 0.3 mm deep, centered on the 44 x 32 x 1.6 mm growth carrier with the robot's two 90 degree V-notches
(3 mm deep, centered on the 44 mm sides); the at-line seat takes the same carrier (3 pads, 3 edge pins, a spring
pusher, on an XY stage); REQ-402's three substrates become three 4 mm stripes or a wedge on the one coupon. The
catalyst evaporator's deposition carriers share the outline and notches
([`design/substrate/README.md`](../design/substrate/README.md) section 6).

**Catalyst switch (issue 119, 2026-12-31; DEC-210, DEC-213):** the e-beam evaporator and its deposition carriers are
gone. The sputter module coats the coupon face up in its own growth carrier, which sits turned 90 degrees in the
sled's pocket under a fixed mask, so one carrier now serves every station. For patterned runs the carrier's pocket
gets a 1 mm rib that holds the patterned sample and its plain twin, two 7 x 15 mm pieces, to about 0.3 mm each
(DEC-208); the CAD check of the rib, the mask and the robot's blades in the load lock is in
[`design/substrate/sputter-module/cad/out/report.md`](../design/substrate/sputter-module/cad/out/report.md).

**Pore-structure station (issue 122, 2026-12-31, revised 2027-01-01; DEC-264, DEC-269, REQ-263, agent-proposed):** the
droplet station takes the carrier with DEC-208's pair (PR 124's format), lifts the plain twin out on two 1.5 mm pins
that rise 3 mm through two 1.8 mm holes in the pocket's floor, on the twin's center line 4 mm either side of its
center, and slides a fork under it along the gas-flow axis, clear of the rib and 1.4 mm clear of the sample, so the
oiled twin never goes back into the carrier. The holes are drawn only in the station's concept model
([`metrology/pore-structure/station/cad/model.py`](../metrology/pore-structure/station/cad/model.py)); the growth,
sputter-module and robot models do not have them yet, and what two holes under the twin do on the heater and under the
sputter mask is not checked. Open until the carrier drawing adopts them.

### IF-02 and IF-03 Transfer into the cell, and its height

The growth model's checks move a fork 520 mm along +Y through the gate valve and set the carrier on
the heater; the robotics model hands the carrier to a load-lock tray that the growth system "pushes out
150 mm beyond its enclosure face" and then pulls in. Neither BOM has the fork, the tray or its drive,
and the two heights differ: the robot's tray seat is 1059 mm above the floor (tray top 1050 mm plus
pads), the growth stage's carrier seat 1010.7 mm. **Options:** (a) a linear transfer on the growth
module (a magnetically coupled transfer arm, or a motorized fork on a rail with a bellows) whose tray is
the robot's hand-off station, set to one height; (b) a long fork tool on the robot, which puts the arm
inside the enclosure face, which REQ-704 forbids (no robot part past the face plane; hand-off only to a
tray the growth system presents outside it).
Option (a) is the likely one; it adds a BOM line and a check to the growth model.

**Options B and C (issue 84, DEC-340, agent-proposed; the checks above still read today's cell):** option C
([`design/growth/options/`](../design/growth/options/README.md)) is a transfer mechanism by design. Two magnetically coupled arms move a quartz
sled: a 36 in. arm along the tube and an 18 in. arm out through a 4 in. door valve, onto a fixed PEEK shelf at
ping A's hand-off pose. That pose is 75 mm out of the face, with the carrier bottom 1059 mm above the floor, which
sets the tube axis at 1066.6 mm and the deck top at 766.6 mm. Ping A's planner, re-run on that hardware
([`robot_check_c.py`](../design/growth/options/robot_check_c.py), [report](../design/growth/options/cad/out/robot_check_c.md)), reaches the hand-off with the carrier
turned to yaw 0 (long side along the tube) at all four docking corners. It keeps every robot part 29 mm from the
face plane, with 2.0 mm from the carrier to the sled's post and 2.8 mm from the fingers to the sled. Ping A's
growth station has the carrier at yaw 90, so its S1 and S2 poses change, and its carrier part is still
60 x 30 x 3 mm (IF-01). The arms are BOM lines GC12, GC13, GC22 and GC23 at qty 0, so IF-02 stays open until
DEC-340 is settled. Option B keeps today's fork path and its open IF-02 and IF-03.

### IF-04 and IF-05 Side-view height optics on the growth cell

The in-situ channel that ranks first (OPT-1) is a camera and a collimated backlight on opposite sides
of the forest. The growth cell's six ports are taken: inlet and exhaust on the flow axis, stage and top
port on the vertical, and on the remaining axis one viewport (+Y) facing the gate valve (-Y). The
camera fits on the viewport: the field fits the window with the camera axis 6 mm below the cell center
(IF-06 passes). There is no window for the backlight, though, and the lens's 120 mm working distance
puts its front 123 mm from the forest, while the viewport flange face is already 118 mm away and the
filters and the 15 mm standoff need 145 mm. **Options:** a chamber with two more side ports (for
example a 4.5 in. CF spherical cube or an eight-way cross, re-checked in the growth model); a
re-entrant viewport; front lighting through the same window (lower contrast, so POC-IS-01 would test
it); a telecentric lens with about 150 mm or more of working distance (same field). The in-situ task
should re-run its model on the growth cell's geometry once the chamber is chosen.

**Since then:** IF-05 is fixed (section 2): the Edmund 62-932, with 173 mm of working distance, puts the lens
front 176.0 mm from the forest at focus and leaves the filter cell 45.2 mm off the viewport flange (at least
15 mm needed). IF-04, the missing backlight window, is still open.

**Options B and C (issue 84):** option C closes IF-04. The growth furnace has a 24 x 16 mm slot on each side, and
the coupon sits in the round tube between two polished flat windows fused into its sides, so the backlight shines
through the front slot and window and the camera looks through the rear ones. `model_c.py` checks both lines of
sight, and the lens front sits 46.5 mm outside the furnace. The tube-section study
(`design/growth/options/tube-section/`, DEC-390 proposed) replaced the square section of the first model: under
vacuum in the load lock its 44 mm flats reach 7.8 MPa against 6.8 MPa allowed, the inset windows 4.7 MPa
(REQ-391). The windows' bow is held to 2 um over the camera field (REQ-390), and a backlight narrower than the
lens's acceptance is aimed through the far window within 0.5 mrad (REQ-392). Option B leaves IF-04 open, and its top heater's glow sits at the top of the camera's field
(`design/growth/options/imaging-and-fouling.md`). In the coupled heat-flow model, C's window flat peaks at 2.9 MPa
against fused quartz's 7, while B's second heater, in the viewport's view, raises the glass from A's 7.9 MPa to
14.1 to 15.4 MPa against 4 to 6 MPa allowed (RISK-348), so B needs a shield or a sapphire window first.

### IF-07 The single top port

The growth cell has one port above the substrate (a 2.75 in. CF blank on a 100 mm nipple, with a 12 mm
placeholder hole "the mechanical task replaces"). Three things want it: the mechanical in-situ probe
(baseline, 15 BOM lines; designed for the end cap of a hot-wall tube on a KF40 bellows, so it would
mount vertically through a CF-to-KF40 adapter), the in-situ hang-down balance (C20, in the
science-case budget) and the in-situ Raman probe (C22, option). **Options:** the same larger chamber as
IF-04; one tool per run, swapped at the top port; or the probe and the balance on separate cells. This
decides whether SQ-05 (growth under load, weighed) and SQ-01 and SQ-02 (height and mass of the same
forest) can run in the same cell. Since the fidelity runs (2026-12-10), the probe hangs from a 0.3 m
KF chain on a KF40 port (a KF50 tee houses the load cell; 13.5 mm of reach), so on this cell it needs
a 2.75 in. CF to KF40 adapter on the top nipple, and the in-situ task notes that the balance (C20)
cannot share a run with C21 or C22.

**Since the reconstructions (PR 40):** the MK2-M5 balance head (C20, run 10) needs two S35 sockets 80 mm apart
under its mounting face: the sample side at X 39.65, Y -18.29, seat center Z -43.55, and the counterweight side
at X -40.35, same Y and Z, in the head's frame. Only the sample side enters the cell; the counterweight side needs
its own closed tube. Its NW10 purge inlet's sealing face is at X 21.74, Y 8.67, Z -55.03; its two connectors reach X -96.83 and their plugs and cable bends need the space out to X -176.83; it bolts down through four 7.3 mm (M6) holes at X +-74.95, Y -51.22 and 30.56 (two measured on the maker's photos, two mirrored). The in-situ model computes these from the library part's datums (`mk2m5_interface()` in `design/in-situ/cad/model.py`) and checks them.
The GSO-100 load cell in the probe's KF50 tee (run 7) is 34.29 x 22.86 x 16.00 mm (23.01 mm over its labels)
with a low cable exit toward -y and a 25 mm cable stub, which the tee has to take.

**Since the simulation wave (PR 42, run 7, simulation):** carbon infiltration adds about 50 mg (300 um forest)
to 155 mg (1 mm forest) on 1 cm2, so the balance needs its +/-500 mg range (DEC-412, REQ-407), and the hanging
carrier, hook and chip must stay under the head's 5 g capacity less the infiltrated mass: the 44 x 32 x 1.6 mm
quartz growth carrier alone is 4.7 g (5.0 g with its two pieces; `design/in-situ/analysis/out/bench_balance.md`,
which replaces `sizing.md` S7's older 3.6 g), so the balance needs a lighter hanging carrier. The head's movement is
rated to 80 C, so the hang-down needs a standoff from a 900 C chip.

**Options B and C (issue 84):** neither keeps a top port over the growing forest. Option B's second heater takes
the cross's +z port, and option C's growth zone is inside a closed furnace. The probe, the hang-down balance and a
top-down Raman would work at-line or in a separate station. SQ-05 (growth under load) would need option D, a
vertical tube with a cold top window. REQ-308's note records this.

**Option C's Raman (issue 84, agent-proposed, DEC-420 to DEC-423):** Raman needs no top port in option C. The
in-situ head looks through the backlight-side window flat of PR 92 (the flat the 470 nm backlight already uses),
through a 45° short-pass dichroic in a closed box between the furnace's front face and the backlight, with a line
focus 75 µm above the coupon. It assumes: the flats stay polished fused silica, 3 mm thick, at |y| 19.5 to 22.5 mm;
the slot stays 24 × 16 mm at z = −4; the backlight's face stays at y = −195 (the head is 2.55 mm from its housing);
the lid's latch stays at y ≥ −148 and z ≥ 4 and the catch at z ≤ −12 (the snout fits between them); and a light
shield closes the camera side's gap from the furnace's rear face to the lens. The at-line probe (C22b) shares the
spectrometer and laser through a fiber switch. Model and checks: `design/in-situ/raman-c/cad/model_raman.py`.

### IF-08 The room

The safety layout ([`design/safety/cad/model.py`](../design/safety/cad/model.py)) draws a 7 x 6 m
room (42 m2, at least the 40 m2 of REQ-930); the robotics cell ([`design/robotics/cad/model.py`](../design/robotics/cad/model.py))
draws 7 x 5 m. The growth bench (1470 x 642 mm) fits both tasks' growth enclosures (IF-09). The room
is BYU's to assign (Rob's facility question); both models then take its dimensions.

**Since the simulation wave (PR 42):** the growth bench should stand on a slab on grade (VC-D or better). On an
upper floor at the VC-A limit every vibration number rises about eight times: the height camera's image moves
9.6 um RMS as designed (REQ-401 asks 2 um) and the in-situ probe sees 0.88 mN RMS per 10 g of moving mass
(run 4, `simulation/structural/out/vib.md`, `probe_vibration.md`). The at-line compression station needs VC-C
or its own isolation (run 10 H6, from Amick et al. 2005; the mapping from resolution to curve is agent-derived).
Measure the floor at the chosen spot for a day with an accelerometer before the build.

**Since issue 119 (2027-01-01):** with option C, the shared lock and the sputter module on it, the catalyst fit's 31
layout rules pass in a room of at least 6.05 x 5.80 m (35.1 m2; option C alone needs 6.00 x 5.10 m, option A needed
8.30 x 5.10 m). The sputter module adds 1,935 mm behind the growth face, against 1,251 mm for option C alone
([`design/substrate/shared-lock/fit/out/fit.md`](../design/substrate/shared-lock/fit/out/fit.md)). REQ-930's 40 m2
still applies.

### IF-10 Interlock inputs

[`design/safety/interlocks.md`](../design/safety/interlocks.md) has 13 inputs; six are not in
[`control/io-list.csv`](../control/io-list.csv): `cooling_ok` (the cell's cooling-water flow switch,
G51), `doors_closed`, `laser_cover_ok`, `purge_supply_ok`, `robot_clear` and `supply_ok`. The control
task's `endcap_closed` is a hot-wall tube's end cap; on the cold-wall cell its job falls to the gate
valve's closed switch. **Owner:** control, adding the six rows (and the chain function's inputs and
its exhaustive test).

### IF-11 Run-record keys

[`control/data-format.md`](../control/data-format.md) was written for one furnace and three gases. The
integrated hardware also needs: the stage heater (`stage_T_C` and its set point), the He and 1 % O2 mix
MFCs (`he_sccm`, `o2mix_sccm`), the hygrometer (`dewpoint`), the gate valve's state (`gate_closed`),
in-situ mass during growth (`mass_ug`, science-case configuration) and the mechanical probe's force
during growth (`probe_force`). Side-view images go in by reference (the format's own open question 3).
Each is a new key or stream, which the format allows in a minor version.

**Since the simulation wave (PR 42):** four more. Infiltration needs `infiltration_preheater_on` (bool) and the
derived `t_seal_s` and `fill_fraction_at_seal` for the paired preheater experiment (run 7, DEC-411); and the gas
analysis needs a stream per recipe step (`gas_ppm` by species, REQ-314; run 3).

### IF-12 Purge volume

[`design/safety/safety_calcs.py`](../design/safety/safety_calcs.py) times the purge before flammable
gas on a 47 mm ID x 1.2 m tube plus 0.3 L of lines (2.38 L). The growth module holds about 2.92 L with
the same lines: the cross about 1.48 L, the gate valve and its adapter 0.60 L, the preheat tube 0.25 L,
the exhaust adapter and tee 0.20 L, the top nipple 0.10 L (hand estimate from the growth model's
parameters). The purge takes about 23 % longer than the safety calculation says; the safety task re-runs
it with the growth volume (and the interim rule of at least 5 volumes, DEC-607, stays).

**Since the simulation wave (PR 42, integration cross-check):** the records give the cell six volumes. Each is
right for its own use if labeled, except two, which should move to the cell's 2.92 L:

| Volume | Where | Use | Verdict |
|---|---|---|---|
| 1.2 L | REQ-306 | leak-rate conversion (4 mTorr/min at 1 Torr) | should move: in 2.92 L the same rate means 2.4 times the leak |
| 1.66 L | `control/envelope.yaml` | purge check, a placeholder for the old 1 m hot-wall tube | should move |
| 1.93 L | run 2 (CFD) | the meshed gas space of the cross | consistent once the gate valve, tube, tee and lines are added |
| 2.92 L | this section, run 5 | component sum | the cell's volume |
| 2.95 L | safety README | the same sum, rounded differently | consistent |
| 4.31 L | IF-12 table, DEC-983, `safety_calcs.py` | the purge's conservative bound | consistent as a bound |

Source: [`simulation/integration/xcheck-thermal-flow-power/`](../simulation/integration/xcheck-thermal-flow-power/README.md), item 7 and table F.

### IF-13 Cooling water (proposed, issue 84)

The cell is water-cooled and the safety matrix trips the heater on `cooling_ok`. Sterling's note on the v4 video
(2:15) was that the coil was not connected to anything; the growth model now draws the whole circuit
(`design/growth/cad/groups/water.py`, sized in `design/growth/analysis/cooling.py`):

- **Coil (G50):** one 1/4 in. soft copper tube, 3.56 m, up through the deck behind the cross, two turns on each side
  arm (inlet arm first, next to the quartz tube's O-ring coupling, RISK-312), two and a half on the top arm, back down
  through the deck.
- **Chiller (G57):** Laird NRC400, 400 W at 20 C, on the floor beside the growth enclosure (its air needs 0.4 m clear
  front and back and 0.25 m at the sides, manual fig. 6; the lab plan's gap beside the hood leaves 201 mm a side, an open
  item); its pump gives 1 L/min at 0.88 bar against a
  circuit drop of 0.22 to 0.33 bar. Design load 235 W at 950 C (coupled heat-flow model, scaled); the S5 hand bound
  (628 W) would only run the loop warmer. Change trigger: POC-302 measures more than 300 W into the water.
- **Flow switch (G51):** Gems FS-380, 0.15 gpm (0.57 L/min), on the return under the deck, into the safety
  controller as `cooling_ok` (IO-32); fault F22 COOLING_LOST in `control/faults.csv`, tested in
  `control/tests/test_faults.py`.
- **Facility:** one 120 V circuit for the chiller and about 0.4 kW of heat into the room, or building process water
  instead (`design/lab-layout/site-requirements.md`).

**Owner:** growth (agent-proposed; Rob and Sterling confirm the chiller against building water).

**Sized by the simulation wave (PR 42; simulation, two independent models):**

- Thermal FEA (run 1): heat to the coil 28 W at a 550 C set point, 46 W at 750 C and 68 W at 950 C with the copper
  tube wound bare; 82 W if bonded, 94 W with sooted walls, 105 W with the heater at 1200 C; two to four turns on the
  stage arm (for the PEEK connector, DEC-334) add 12 to 24 W, to 129 W at most. At 1 L/min of 20 C water the rise is
  1.9 K or less. Without the coil every seal still stays inside its rating; the coil lowers the PEEK connector by
  20 K and the glass by 17 K.
- Power and utilities (run 5): 51 W mean and 105 W peak on the REQ-310 cycle (Monte Carlo P95 126 W), 127 W while
  infiltrating at 900 C; the G50 coil drops 26 to 41 kPa at 1 L/min.
- Integration cross-check ([`simulation/integration/xcheck-thermal-flow-power/`](../simulation/integration/xcheck-thermal-flow-power/README.md), item 4): run 2's CFD has the stage losing far more heat to the gas than runs 1
  and 5 assume, and run 5's water share (0.85) is high against run 1's 0.55 to 0.68. Together (a hand calculation):
  159 to 197 W to the water while infiltrating at a 900 C substrate and 175 to 217 W at 950 C, a 3.1 K rise at
  1 L/min.
- So: a recirculating chiller of about 250 W at 20 C (200 W is at the limit), or process water at 0.5 to 1 L/min;
  or POC-302 measures the stage's convective loss before one is bought. A thermoelectric
  unit adds 0.3 to 0.6 kW to the room and a compressor unit 0.5 to 0.95 kW (run 5, `data/options.csv`). How the two
  models compare is in [`simulation/integration/`](../simulation/integration/README.md).

**Options B and C (issue 84):** option C has no water-cooled cell. Its only O-rings sit 105 and 115 mm from the
furnace bodies (`model_c.py` checks 100 mm or more), and the coupled model puts the quartz there at 22 to 44 °C
(inlet, by preheat) and 32 °C (outlet) ([`simulation/coupled-cht/options/`](../simulation/coupled-cht/options/README.md)),
so IF-13 closes for C. Option B keeps the cooled cross and IF-13 as it is, and adds heat: its top flange settles
at 104 °C and the second heater's PEEK connector reads 160 to 181 °C, above PEEK's 143 °C glass transition
(RISK-348).

**Since issue 119 (2027-01-01):** option C has no water-cooled cell, so G57, its hose inserts and the coil's fittings
come out in option C (DEC-218, proposed by Rob and checked). IF-13 applies only if the cold-wall cell (DEC-301) is
built. The sputter gun's water is IF-28.

### IF-14 Gas set and probe mount (not scripted)

The growth module runs five gases: C2H4, H2, Ar, He and 1 % O2 in Ar, the last burned with H2 in the
preheater to make water (the Robofurnace method). The safety register covers the flammables and the
inerts; the deliberate oxidizer-and-fuel mixing in the preheater needs its own line in the hazard
review. **Since the simulation wave (PR 42, run 3, simulation):** with ethylene in the same stream, most of the
O2 becomes CO, not water, above about 750 C (39 to 77 % of the dosed oxygen leaves as CO and 28 to 35 % as water):
burn the O2 in H2 before the ethylene joins, or dose water directly, and measure the water after the preheater
(REQ-305). The hazard review should list CO as a product, tens to about 1,500 ppm at 25 to 1000 ppm O2 (RISK-925).
The mechanical in-situ probe's bellows load (rated 22 N axial) and the pressure load on it were
checked for a horizontal tube end cap; mounted vertically on the top port, its weight adds to the
load, so the mechanical model re-runs its bellows check in that pose.

### IF-17 Robot's place at the at-line station (found by the animation's replay)

The integrated animation ([`design/integrated/animate_assembly.py`](../design/integrated/animate_assembly.py))
sets the mechanical task's at-line station (configuration `transfer`, punch parked) with its kinematic
seat at the robotics model's mechanical hand-off point, on a 139 mm placeholder riser, and replays the
robot's 1346 planned frames against the integrated cell at the robotics task's 1.5 mm threshold. The
robot's place comes in 100 mm above the seat and lowers onto it, but the punch, its arm, the load cell,
the piezo and the z-stage carriage sit 18.5 mm and more above the seat at the same spot, so the
fingers, gripper and carrier hit them from frame 968 on
([`motion_check.md`](../design/integrated/out/motion_check.md)). Every frame before the drive to that
station is clear: charger, hotel, balance, growth tray and back to the balance. `check_interfaces.py`
checks the same thing statically (no at-line part in the place's lane above the seat).
**Options:** (a) in `transfer`, raise the punch or swing it aside far enough for the gripper (the
z-stage's travel sets how far); (b) a side-entry place: the robot slides the carrier onto the seat
under the parked punch, which needs finger clearance at the seat; (c) a hand-off pad beside the
station and a short move by the station's own stage. The carrier format (IF-01) decides the seat.
**Owner:** mechanical, with robotics re-planning the place.

**Proposed fix, checked in the robot cell (PR 70, DEC-714, DEC-713; agent-proposed, not accepted):** option (c)
with the seat itself moving: the specimen seat rides a Zaber X-LSM150A (152.4 mm travel) between the test
position under the punch (y = 470 mm) and a load position 130 mm toward the robot (y = 600 mm). The station
moves 130 mm along -y, its base plate grows to 600 x 450 mm, and the seat's top stays at 956.0 mm. The robot
docks 250 mm farther from the enclosure's front than before, so its upper arm cannot reach the front's posts.
[`design/robotics/cell/`](../design/robotics/cell/README.md) checks the place exactly (python-fcl, 1.5 mm, every
sample) and in MuJoCo; planting the fault (no shuttle) makes that check fail. IF-17 stays open until the
mechanical model adopts the shuttle: `check_interfaces.py` still checks the mechanical model's `transfer`
configuration, which has the seat under the punch.

### IF-18 Loading the at-line nanoindenter (not scripted)

The mechanical task's commercial nanoindenter is a KLA G200X (M90, with the XP head, High Load and CSM).
Its sample tray slides out horizontally along the instrument's +y at the stage's front limit, the tray
is 100 mm across while the robot's Hand-E opens 50 mm, the enclosure lid and the tray lock are manual,
and KLA publishes no API (REQ-510, REQ-511, RISK-516). Options and costs are in
[`docs/overview.md`](overview.md) section 7a (custom tray with a gripper tab, a lid actuator, a KLA
automation option if one exists, or a person loads it). **Owner:** mechanical, with robotics.

Datums from the reconstruction (run 3, PR 40; `cad/library/kla/G200X/part.yaml`, instrument frame): the loading
opening spans x +-338.7 from the enclosure floor (z 887.0) to z 1943.8, at y 17.5; the tray's load position is
(-8.5, 375.6, 1169.3), reached along +y from y -400 with the lid up; the tip axis is at (-53.5, 510.6, 1206.8);
the isolator's top is z 992.4 at x -21.1. There is 22 mm of headroom over the tray, so samples cannot be placed
top-down. The footprint is 813 x 885 mm (+-16).

### IF-19 The furnace lid's sweep (not scripted)

The MTI furnace's lid opens upward and back on its rear hinges. Its front edge passes 573.9 mm above the
floor on the way up; at rest it spans 442.7 to 500.5 mm from the base's front edge and reaches up to 110.5 mm
behind the base, so the space behind the furnace stays clear (reconstruction run 1, PR 40; was 571 mm high,
442 mm deep, fidelity task 8). Robot paths stay out of that volume, or the lid opens only in a
service state with the robot locked out (REQ-930). **Owner:** robotics, with growth.

**Since issue 119 (2027-01-01):** the maintenance study found that option C's growth-furnace lid strikes the side
camera's lens at 69.4 degrees of its opening. The camera needs to slide back about 95 mm before the lid opens (RISK-966,
REQ-952; [`operations/maintenance-automation/out/swap_checks.md`](../operations/maintenance-automation/out/swap_checks.md)).

### IF-20 Camera mount at the growth deck's edge (not scripted)

With the 62-932 in focus, the camera's BA2 base overhangs the deck's +y edge, so the animation carries
it on a drawn shelf screwed to the deck (agent-proposed, no BOM line). The deck needs the shelf's
tapped holes (`groups/frame.py`) once the mount is accepted. The integration pass lowered the deck
40 mm (z = -300, DEC-324) for the MTI furnace, so the in-situ post stacks are 40 mm taller (`axis_h`
294 mm; the TR6 still goes at least 20 mm into its PH6). **Owner:** in-situ, with growth.

The animation's check (fidelity integration pass) gives the numbers, in growth coordinates (deck top z = -300 mm,
its +y edge at y = 300 mm):

- the BA2 base spans x = -25.4 to 25.4 mm and y = 279.3 to 355.5 mm, bottom at z = -287.3 mm; its two 1/4-20
  slot-screw taps fall at (0, 292.0) and (0, 342.8), so the outer one is off the deck;
- the drawn shelf is 1/2 in. 6061, x = -60 to 60 mm, y = 180.0 to 365.5 mm, screwed to the deck over 120 mm
  (four 1/4-20 taps in the deck, not yet in `groups/frame.py`), with pockets over any deck-screw heads;
- the TR6 goes 77.5 mm into its PH6 (at least 20 mm) and stops 63.0 mm above the bore's bottom;
- the camera's back reaches 51 mm past the growth model's camera envelope (which ends at y = 341.9 mm) and,
  in the animation's room layout, stands 33 mm from the robotics room's north wall, tight for its cable.

**Options:** add the shelf to the growth BOM and frame (120 x 185.5 x 12.7 mm, about 0.8 kg, from what is left
of the G71 offcut after the furnace platform); the deck itself cannot widen, since G71's 600 mm already uses the
24 in. stock's width. Either way the growth model's camera envelope should grow to the real train.

**Since the simulation wave (PR 42, run 4, simulation):** the deck-edge post is the main source of image motion.
Floor vibration excites the deck's vertical modes (24 to 31 Hz), which rock the post on the deck's edge and move
the camera's view of the substrate by 9.6 um RMS on a VC-A upper floor (4.9 to 20.5 over the damping bounds) and
1.2 um on a VC-D slab, against REQ-401's 2 um and REQ-405's 0.5 um. Bracing the bench without moving the camera
makes it worse (15 um, and 50 um along X), because the cell's sway rises onto the TR6 post's own 22.6 Hz. Proposed
(DEC-957): a 1 in. stainless pedestal on a stiff bracket carried by the cell stands, so camera and substrate move
together, whose first mode with the camera train on it is 55 Hz or more (about 1e7 N/m and 3e4 N m/rad), plus an
in-frame reference edge: 0.27 um on VC-A and 0.034 um on VC-D on the bench as designed, 0.58 and 0.073 um on the braced bench (DEC-957's full set; 0.58 misses REQ-405's 0.5 um on an upper floor). A soft bracket (about 28 Hz) does worse
than today's post (5 to 12 um; `simulation/structural/out/cam_bracket.md`). The integration cross-check ([`simulation/integration/xcheck-thermal-flow-power/`](../simulation/integration/xcheck-thermal-flow-power/README.md),
item 3) adds the stage's own thermal growth, which run 4 did not load: the substrate rises 210 um on each heat-up
and 7.7 to 8.8 um during a 10 min growth step, so the reference edge must be the coupon's top edge or the carrier,
in every frame (a reference on the cell fails REQ-401 and REQ-405), or growth starts after the stack settles. The
stand-carried camera removes the stands' 56 um, not the stage's growth.


### IF-21 Robot loading and gas at the NETZSCH TMA (option M92, not scripted)

The TMA 512 Hyperion Supreme (reconstruction run 5, PR 40; `cad/library/netzsch/TMA512-Hyperion-Supreme`) would
serve as an at-line station only if the robot can load it. Its datums: the sample axis, the deck and the
holder's rim at z 497.5; a loading corridor 33 deg wide at a radius of 37.9 mm; the furnace swing envelope, a
keep-out while the furnaces move; and `overhead_clearance` at 936.6 mm, which sets the shelf or enclosure height.
The hoist is motorized (25.7 mm/s) but the swivel is turned by hand in NETZSCH's video, and at the lift seen the
furnace still covers the holder with an 8.6 mm gap: the robot turns the furnaces about 33 deg itself, or the
hoist lifts further (with 250 mm the neck clears the tip by 58 mm). REQ-510 and REQ-511 apply; the hoist command
and a command-line start are questions for NETZSCH (outreach draft). Gas: a rear H2 inlet with its safety
valves, a left-side KF25 outlet to the H2/O2 sensor, and the exhaust handling, for the hydrogen safety review.
**Owner:** mechanical, with robotics and safety.

### IF-22 Thermocouple plug and jack inside the KF50 tee (not scripted)

The KMQIN-062U-24's molded plug (17.02 x 8.28 x 34.95 mm over its ribs) mates the SMPW-K-F jack (M26b) inside the
probe's KF50 tee (reconstruction run 8, PR 40; `cad/library/omega/KMQIN-062U-24`, datums `mating_face` at
z 631.85 and `clip_hole` at z 627.024 on the default route). The mated length is 47.65 mm; on the default route
the jack is 2.39 mm from the tee wall and 4.05 mm from the cell hub, and its leads leave along +x, away from the
9D branch, so they U-turn inside the tee. Both stay at or below 180 C (REQ-515); the glass-filled nylon outgasses
(RISK-524). **Owner:** mechanical (in-situ probe).

### IF-23 Mass flow controller cable (not scripted)

Each Alicat MC (G24 to G28) takes a DB9M cable: pin 1 analog current, 2 analog out 2, 3 RX or B, 4 analog in,
5 TX or A, 6 analog out, 7 power in, 8 and 9 ground; power through the 2.1 mm DC jack (center positive) or
pin 7 (manual DOC-MANUAL-MPL p. 60; reconstruction run 18, PR 40). The hood and the cable's bend need about
60 mm behind each controller, which the gas panel has. Control's IO-25 carries the same pinout. **Owner:**
growth, with control.

### IF-24 Process exhaust to the growth enclosure's exhaust collar (not scripted)

Issue 84's gas ends (design/growth/gas-ends/README.md). Three lines leave the instrument: the bubbler's 1/2 in.
outlet (GE09), the reliefs' 3/8 in. line (GE16) and the pump's exhaust. Each ends **open, with an air gap,
inside the growth enclosure's exhaust collar**: never clamped or sealed to the duct, so duct suction cannot pull
the tube below the room (F23) and a stopped fan cannot block the outlet (REQ-373). The collar's branch must
draw at least 150 cfm (REQ-931; PR 86's site requirements). At the window's top that holds the exhaust at 1.6 %
of the LFL counted in standard liters at 85.6 kPa (out/sizing.md S6). **Owner:** growth (the lines), with the
lab layout (the collar's place) and safety (the flow switch, REQ-909). **Open:** the collar's position in PR 86's
layout, and the line lengths (2.5 m assumed).

### IF-25 Water line into the process gas, and its check at the exhaust cross (not scripted)

MFC-W (GW01) takes argon from the line ahead of the Ar MFC G26; the saturator's outlet joins the process line
at a 1/4 in. union tee (GW13) 150 mm upstream of the inlet cap's 1/4 in. stub (GC05). The saturator sits lower
than the tee so liquid cannot drain toward the tube (REQ-378). The hygrometer G44 sits on the exhaust cross's
-X port and reads the water that left the tube (F25, REQ-377). Control reads MFC-W (IO-46), the TC-720 (IO-47),
the water valves (IO-48) and the hygrometer (IO-49); water is a recipe step's `water_ppm`. **Owner:** growth
(plumbing) with control (cntctl/water.py, envelope `water`).

### IF-26 The shared load lock between the growth tube and the sputter chamber (proposed, issue 119)

Rob and Sterling agreed on 2027-01-01 that the iron goes from deposition to growth without meeting air (DEC-214,
option B). The layout that the CAD checks pass with (DEC-225, agent-proposed;
[`design/substrate/shared-lock/`](../design/substrate/shared-lock/README.md)) is option C's 6 in. load lock (GC10),
with four ports assigned:

- -x: option C's inner gate and tube, unchanged;
- +x: option C's 36 in. tube arm (GC12), which keeps the quartz sled on the tube side and steps it 45 mm aside in the
  lock;
- +y: the sputter gate (SB33), the spool and the sputter chamber's 10 in. cross. Its 24 in. arm (SB32) on the far
  multiport drives an aluminum sputter sled in rails through the spool into the lock;
- -z: a 6 to 4.5 in. reducer and a lower cross (SL02, SL03) carrying the lift (SL09), the lock pump's line (G39, G40),
  the gauge, the vent and the bypass valve (SL08). The bypass valve's 3/4 in. line runs into the far multiport's
  lower port.

The top port takes a powered lid (SL01) that the robot loads through. The lift carries the carrier between the two
sleds and up through the lid. The sputter sled's face is at z = 21 mm in the growth frame, the sputter model's
`z_face`, so the sputter module's mask and aperture heights follow it. The lock pump and the sputter module stand
outside the growth enclosure; only the KF40 adapter passes its wall, in a boot. Both modules now stop together if the
lock fails (RISK-967 and the process study's RISK-215 to RISK-222). **Owner:** substrate (the lock's parts, the sputter
sled and arm) with growth (the tube arm, the inner gate and the enclosure wall).

### IF-27 The robot's way into the shared lock (proposed, issue 119)

The robot loads a bare coupon and takes a finished forest out through the lid, from above. From the 700 mm dock used
for option C, the approach needs 1,140 mm of reach against the arm's 1,125 mm. From 590 mm (the lab plan's growth
dock, a 300 mm face gap plus 290 mm) it needs 1,051 mm, with 84.6 degrees of joint margin and 1.8 mm between the open
fingers and the lift's prongs ([`fit/out/reach_lid.md`](../design/substrate/shared-lock/fit/out/reach_lid.md)). The
lift rises above the flange only with the lid fully open (100 degrees, hinge toward +y); the lid swing is checked with
the forest held at the "clear" height. **Owner:** robotics (dock and path) with substrate (lid and lift interlock).

The infiltration furnace stacked above the growth furnace (proposed (Rob), DEC-270 to DEC-277) needs the robot to
park 255 mm from the growth face to reach both the lid and the upper tube; from 590 mm the upper tube is 1 mm out of
reach ([`design/growth/infiltration-stack/cad/out/robot_path.md`](../design/growth/infiltration-stack/cad/out/robot_path.md)).
From that spot the lid pick also passes with the shared lock's CAD (819 of 1,125 mm,
[`reach_lid.md`](../design/substrate/shared-lock/fit/out/reach_lid.md)), and the robot's base clears the lock's parts in plan
by 50 mm or more; the lab fit's lane and turning rules have not been rerun with the closer spot (RISK-272).

### IF-28 Utilities at the shared lock and the sputter gun (not scripted)

Rob proposed building chilled water for the gun in place of the SB45 chiller (DEC-217). Option C draws no water line
(DEC-218, G57 out). If the gun's water is at cathode potential, the building water's conductivity decides whether it
can be used directly or needs a clean loop (RISK-219, REQ-933). The lock pump's exhaust and the lock's argon flush go
to the lab exhaust through a check valve (REQ-923). Two point-of-use purifiers (SP20) feed the lock's and the tube's
argon (DEC-220). **Owner:** facility (water, exhaust) with substrate and safety. Facilities' answers on the water's
temperature, pressure, conductivity and outage schedule are open (design/substrate/shared-lock/process/README.md,
section 4).

### Placement used by the animation (agent-proposed)

The growth cell sits 315 mm off its bench's center (the furnace and gas panel are on one side). With
the cell in line with the robot's load-lock tray, the bench would stick 150 mm out of the robotics
task's placeholder enclosure, so the animation re-centers that enclosure (same 1.8 m width) on the
bench and puts the gate-valve face 36 mm behind the enclosure face, where the tray clears it. Whoever
sizes the enclosure (growth with safety, IF-08) should place it from the cell's position. The in-situ
camera train sits on the cell's side viewport on its BA2, PH6 and TR6 post stack, in focus with the
62-932 (IF-05 fixed), on a drawn shelf at the deck's edge (IF-20), without the backlight (IF-04).

## 4. Consistent across the subsystems

- **Hand-off handshake:** robotics (REQ-704, REQ-705), control (the supervisor's states) and safety
  (`robot_clear`, now in the I/O list) describe the same sequence: the station reports ready, the robot
  moves, the robot reports clear.
- **Height measurement and its record:** in-situ's REQ-401 (2 um at 1 Hz), simulation's sizing
  (noise at most 1 % of final height, at least 10 samples per catalyst lifetime) and control's `insitu`
  stream agree.
- **Footprint:** the growth bench fits both enclosures (IF-09), and the robotics model's reach, tipping
  and route checks pass on its placeholder stations; they need re-running once IF-01 to IF-03 set the
  carrier and the hand-off.
- **Exhaust:** REQ-931 is now 750 cfm (the Matheson 1179F cabinet needs 450 scfm through its 8 in.
  collar, plus the enclosure's 150 and the HEPA station's 150); the release check in `safety_calcs.py`
  keeps REQ-902's 300 cfm for the cabinet as its conservative screening value. The facility file, the
  safety README, the safety room model's check C5 and the EHS pre-review draft still say 600 cfm, for the
  safety task to update. The growth module's vent branch and pump exhaust go into the enclosure's branch.
