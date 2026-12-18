# Setting up all three at-line tests in parallel

Sterling's comment on the narrated video v3 at 10:31 (question 3, "the indenter can run all three
tests"): "assume we're going to do all of these, and shoot for setting each up in parallel."

The three tests are the ones the question card names (`media/narrated/2026-12-12-v3/cards.py`, key
`q3`): **flat punch, cyclic loading and bending on foil**, all on the custom at-line indenter
(DEC-524, [`design/mechanical/`](../../design/mechanical/README.md)). The in-situ probe and the foil reed
in the reactor are later phases of the mechanical plan and are not in this schedule.

**Status: agent-proposed.** The durations are estimates unless a basis is given in
[`data/setup_tasks.csv`](data/setup_tasks.csv); Rob and Brian should change them. The schedule is
computed by [`schedule.py`](schedule.py), which writes [`out/schedule.json`](out/schedule.json). Durations
count weeks from the go-ahead, whenever that comes. No dates are set for anyone.

## Result

- **All three tests are validated at the bench by week 12 or 13, and run from one recipe file by week
  15.** Flat punch and bending on foil are validated by week 12, cyclic loading by week 13.
- **The critical path is the parts order:** requisition (2 weeks), then the KDC101 servo controller's
  lead time (up to 42 days in the BOM, M01b), then frame assembly, the piezo fit, cyclic calibration and
  validation, and the combined run. That chain is 2 + 6 + 1 + 1 + 1 + 2 + 2 = 15 weeks. The frame's
  calibration (S7) runs beside the piezo fit and is critical too.
- **If the controller ships in 14 days** (the BOM's low estimate), the plan takes 12 weeks, and the
  shop's machining becomes the critical path.
- **Effort: 22.9 person-weeks**, 18.5 of them students' time. Nobody is loaded above one full-time
  person in any week.
- **Growing forests on foil has 7 weeks of slack.** That is the least certain step (SQ-33), so it is
  started in week 0 even though it isn't critical.

To shorten it, order the long-lead controllers (KDC101, KPC101) first and alone. The BOM's alternative
stage (Zaber X-LSM025A, BOM M01) has its controller built in, which would remove the KDC101 from the
path. Brian and Sterling can choose it; this plan leaves the BOM as it is.

## What each test needs

BOM ids are from [`design/mechanical/bom.csv`](../../design/mechanical/bom.csv). Custom parts are
machined in a BYU shop (XM1, 40 h).

| | Flat punch | Cyclic loading | Bending on foil |
|---|---|---|---|
| **Requirement** | REQ-504, REQ-505: compress forests 0.05 to 3 mm tall to 80 % strain, 0.05 mN to 10 N in two ranges, 0.2 µm resolution, 1 kHz | REQ-506: 0.1 to 15 µm at 0.1 to 100 Hz on a static preload, 10⁴ cycles unattended | REQ-507: four-point and three-point bending of 25 and 50 µm foil strips, 0.05 mN and 1 µm resolution, touching only bare foil |
| **Bought hardware** | Z stage MTS25/M-Z8 with KDC101 controller (M01, M01b, M01c); 1 N and 10 N load cells (M02, M03); bridge DAQ, LabJack T7-PRO (M04); laser displacement sensor (M05); camera, telecentric lens and LED backlight (M08 to M10c); breadboard and feet (M11, M17); kinematic bases (M16) | The flat punch's load train, plus the PAS005 piezo (M06) and KPC101 driver (M07) | The 1 N load cell (M02) and laser sensor (M05) from the same frame; foil (M40, M41) |
| **Custom fixtures** | Column, crosshead and arm; punch holder; carbide flat punches 0.1 to 2 mm lapped from rod (M13); 1 mm ruby ball (M14) | Piezo seat in the load train, under preload | Four-point and three-point bend fixture with 2 mm rollers (M15), spans of 10 to 20 mm (DEC-505) |
| **Software** | Stage, load cell, laser and camera drivers, tested on simulated devices first; 1 kHz logging, camera frames time-stamped to 10 ms (REQ-509); the compression routine | The waveform, 1 kHz logging of force and displacement, stop rules for an unattended 10⁴-cycle run | The bend routine: preload, deflection ramp, re-seat checks |
| **Calibration** | Force with dead weights (M33); displacement with gauge blocks (M34); frame compliance with a rigid punch on a rigid flat; punch diameters measured | Piezo amplitude against the laser sensor; the load train's phase lag up to 100 Hz | Spans measured; bare-strip stiffness against beam theory with the measured thickness |
| **Validation (pass criteria agent-proposed)** | A PDMS reference against the flat-punch solution; POC-501's criteria on Rob's forests: force at 10 % strain at least 20 times the noise, under 15 % scatter between 3 spots, conditions apart by at least 3 times the scatter | Loss tangent of a reference elastomer; 100 cycles at 1 Hz on forests (POC-501 step 5); one unattended 10⁴-cycle run | One bare strip re-seated 5 times varies under 1 %; an infiltrated forest changes the stiffness by at least 3 times the paired scatter (POC-503) |

## Who does what

| Who | Tasks | Effort |
|---|---|---|
| Rob Davis | Accept the pass criteria; supply the forests and the growth recipes; review the validations | in review time (R1) |
| Brian Jensen | Write the flat-punch method (P3); review calibration and validation; accept the pass criteria | 0.5 person-weeks plus review |
| A student in Brian's group | Shop drawings (S3); frame assembly and calibration (S5, S7); bend fixture (B3); flat-punch validation (P4) | 5.5 person-weeks |
| A student in Rob's group | Reference forests (P2); foil strips, forests on foil and the bending calibration and validation (B1, B2, B4, B5) | 5.0 person-weeks |
| A software student, with Sterling | Drivers and logging (S6); the piezo fit and cyclic code, calibration and validation (C1 to C4) | 8.0 person-weeks |
| Sterling Baird | Requisition (S1, for Rob's approval); the EHS review (S8); the combined recipe run (I1) | 2.0 person-weeks |
| BYU shop | Custom parts (S4, XM1's 40 h); punches (P1) | 1.5 person-weeks |

## The schedule

Weeks from the go-ahead. "Slack" is how long a task can slip without moving the end.

| Id | Task | Owner | Weeks | Starts in week | Slack |
|---|---|---|---|---|---|
| S1 | Requisition the at-line parts and send them through BYU purchasing | Sterling | 2 | 0 | 0 (critical) |
| S2 | Longest lead time: the KDC101 servo controller, 14 to 42 days | vendor | 6 | 2 | 0 (critical) |
| S3 | Shop drawings of the custom parts | student in Brian's group | 2 | 0 | 3 |
| S4 | Machine the custom parts (XM1, 40 h) | BYU shop | 3 | 2 | 3 |
| S5 | Assemble the frame: Z stage, load cells, laser sensor, camera | student in Brian's group | 1 | 8 | 0 (critical) |
| S6 | Drivers and logging on simulated devices | software student with Sterling | 4 | 0 | 3 |
| S7 | Calibrate force, displacement and frame compliance | student in Brian's group | 1 | 9 | 0 (critical) |
| S8 | Safety review with BYU EHS | Sterling | 3 | 0 | 8 |
| P1 | Cut and lap the flat punches; mount the ruby ball | BYU shop | 2 | 2 | 7 |
| P2 | Grow reference forests in Rob's furnace | student in Rob's group | 3 | 0 | 8 |
| P3 | Write the flat-punch method | Brian Jensen | 2 | 0 | 9 |
| P4 | Validate the flat punch | student in Brian's group | 2 | 10 | 1 |
| C1 | Fit the piezo and driver into the load train | software student with Sterling | 1 | 9 | 0 (critical) |
| C2 | Cyclic code and stop rules | software student with Sterling | 3 | 4 | 3 |
| C3 | Calibrate amplitude and phase lag | software student with Sterling | 1 | 10 | 0 (critical) |
| C4 | Validate cyclic loading | software student with Sterling | 2 | 11 | 0 (critical) |
| B1 | Cut, coat and measure the bare foil strips | student in Rob's group | 2 | 0 | 7 |
| B2 | Grow forests on the foil strips | student in Rob's group | 3 | 2 | 7 |
| B3 | Align the bend fixture | student in Brian's group | 1 | 5 | 5 |
| B4 | Calibrate bending | student in Rob's group | 1 | 10 | 1 |
| B5 | Validate bending | student in Rob's group | 1 | 11 | 1 |
| I1 | Run all three tests from one recipe file on the load shuttle | Sterling | 2 | 13 | 0 (critical) |
| R1 | Rob and Brian review the validations and the pass criteria | Rob Davis and Brian Jensen | 1 | 13 | 1 |

The Gantt chart is [`out/setup_gantt.png`](out/setup_gantt.png).

## What this needs from Rob and Brian

- Change the durations and owners in `data/setup_tasks.csv` where they're wrong, and re-run
  `schedule.py`.
- Name the students (the plan assumes one in each group, plus a software student).
- Accept or change the pass criteria (POC-501 and POC-503; all agent-proposed).
- Overview question 7 (which test answers the science first) no longer sets the order, since all three
  are set up together. It still sets which result is reported first.
- Overview question 56: if BYU already has a nanoindenter, the flat-punch validation can compare
  against it on the same forests.
