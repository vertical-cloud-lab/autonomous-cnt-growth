# Design-for-X review: mechanical testing module, concept round 1

Reviewed 2026-12-09 by Claude against the design-for-x skill (sections 1 to 9) on the CAD at this
pull request (`cad/model.py`, report in `cad/out/report.md`). Agents propose; Sterling decides, and BYU
EHS reviews the level II hazards (RISK-501 to RISK-503) before any flammable gas flows past the probe.
"Not checked" is listed at the end.

## 1. Safety

| Hazard | BYU level (before, after controls) | Design controls in this round | Verified by |
|---|---|---|---|
| Flammable gas leak through the probe's bellows, flange or electrical feedthrough (RISK-501) | II, I | all-metal welded bellows (Accu-Glass PHTL-K40-1, M20); KF40 metal flanges; feedthrough in the cold zone (under 60 C); helium leak check after assembly, after each tip change and every 1000 strokes; stroke counter in the control log; the growth child's gas detection and shutoff | REQ-513, TP-513, POC-502 step 4 |
| Air drawn into a hot tube with hydrogen in it through a failed bellows (RISK-502) | II, I | stroke limited by hard stops to the bellows' 25.4 mm rated travel; actuator (DRV225, push only) cannot pull the bellows past its stop; **probe rated for near-atmospheric growth only** (the bellows' axial limit is 22 N; at 1.3 kPa the pressure force would be about 130 N: `cad/model.py` check "bellows axial load"); the growth child's oxygen reading and purge interlock | REQ-513, model check |
| Ignition inside the envelope by the load cell or its wiring during a purge transition (RISK-503) | II, I | only a sealed strain-gauge bridge (a few milliwatts) inside; no motor, switch or heater inside the envelope; purge sequence enforced by the growth system's hardwired interlocks; EHS to say whether the cold end is a classified location | EHS review, TP-513 |
| Hot pushrod and tips (RISK-504) | I, I | tip changes only below 50 C; the probe retracts only into the cold zone during runs; radiation shield at 300 mm keeps the cold end cool | POC-502 step 1 (temperature at the load cell) |
| Nanotube exposure (RISK-505) | I, I | specimens grown to final size (no cutting after growth); at-line station inside a ventilated, purged enclosure (REQ-512); wet-wipe or oxidation cleaning of tips | REQ-512 |
| Lasers (RISK-506) | I, I | Class 2 sensors only (Panasonic HL-G1 series, M05); M36 must also be Class 2 or lower (its choice in POC-503) | datasheets |
| Piezo high voltage (RISK-507) | I, I | 150 V driver (KPC101) with shielded connectors; output off during cable changes | procedure |
| Pinch at the station (RISK-508) | I, I | stage force under 50 N (MTS25 rated 44 N vertical); enclosure door interlocked with stage and robot motion | REQ-510 |
| Pressure loading of the flange at low pressure (RISK-509) | I, I | see RISK-502: probe not used below the rated reactor pressure; the recipe checker refuses a pressure below it while the probe is fitted (instrument-control envelope) | model check |

**Elastomer seals:** the KF40 centering ring at the end cap is fluoroelastomer, rated near 200 C;
the end cap sits about 210 mm beyond the heated length (placeholder geometry), so the growth child
must confirm its temperature (cooled cap or distance). No printed polymer part is anywhere near the
hot zone or a gas line.

## 2. In-situ measurement

| Sensor | Line of sight or path (checked in `cad/model.py`) | Reference |
|---|---|---|
| In-situ force (M02 1 N cell with the M42 overload cartridge, cold end) | mechanical path: punch, quartz pushrod, load cell; checked: pushrod clears the sheath by 2.0 mm (limit 1.0) | calibration weights (M33) through the probe before installation; zero with the punch retracted at temperature |
| In-situ position (stage encoder, DRV225) | quartz pushrod and quartz sheath share one cold mount, so their expansion cancels to first order (dilatometer principle) | touch-off on the cup's quartz reference; drift measured in POC-502 |
| Tip temperature (M26) | thermocouple beside the cup | furnace controller's thermocouple |
| Reed readout (M36) | through the furnace's view port and the quartz tube to the reed tip: **clear** | reference reed with no catalyst on the same clamp (REQ-508) |
| At-line camera (M08, M09) | side view of the forest sidewall: **clear**; backlight path: **clear** | a gauge block of known height in the field (M34) |
| At-line displacement (M05) | to the flag on the arm: **clear** | gauge blocks (M34) |

Windows coat with carbon: the reed readout looks through the hot quartz tube itself. Its signal
through a coated, glowing tube is unknown (POC-503 step 6). The view port is the growth or in-situ
child's part; this module needs one over the reeds.

**Vibration:** indentation and the reed need quiet. The at-line station sits on sorbothane feet (M17);
the control code holds the robot, the mobile base and any pumps still during a test (a supervisor
state, instrument-control skill). Not measured yet.

## 3. Automation (AI native)

- Every channel is software-addressable through a documented interface (REQ-511): Thorlabs Kinesis
  (stages, piezo, LED; documented .NET and serial APIs), LabJack LJM (DAQ), Panasonic HL-G1 serial
  command set, Thorlabs camera SDK. No vendor-only program in the loop. A commercial nanoindenter
  (M90) would break this (no external API found, RISK-516).
- Robot-friendly specimens: one carrier (25.4 mm disc) on a magnetic kinematic base (KB25/M, M16);
  the **robot corridor** (lift 3 mm, slide out 160 mm) is checked clear in the model with the punch
  parked. Still to add in round 2: a grip groove on the carrier, a chamfered lead-in, an AprilTag
  and a carrier id the station reads (REQ-510).
- Safe defaults: the stage stops and the punch retracts on a force above 1.5 times the cell's range,
  by a hardware comparator, without the computer (REQ-513).

## 4. Manufacture

| Custom part | Process and why | Stock (BOM) |
|---|---|---|
| Column, arm, flag, camera and backlight mounts, specimen riser, bend fixture, probe frame and pusher | machined 6061: stiffness and flatness for force measurement; standard bar sizes | M12, XM1 |
| Sheath spool and spider, tip holder, specimen carriers | machined 304: near gas (spool, spider) and magnetic (carriers on the magnetic kinematic base) | M29, XM1 |
| Reference sheath with sample cup | scientific glasswork in fused quartz from stock tube (the only custom quartz part) | M30 |
| Substrate post, reed clamp, radiation shield | machinable ceramic (Macor) or alumina: hot zone | M31 |
| Flat punches | cut and lapped from ground carbide rod; McMaster has 1/16 in (1.59 mm) and 3/32 in (2.38 mm), not 1 and 2 mm (parts lookup), so either grind or change REQ-504's sizes; punches under 0.5 mm come from a specialty maker | M13, M13b |
| Four-point bend fixture | machined (or printed for POC-503 only, away from heat) | M12 |

Standard purchased parts carry everything that seals gas (KF40 tee, clamps, rings, bellows
feedthrough, electrical feedthrough). No custom sealing face is machined.

## 5. Assembly

| Step | Insertion path and flips | Issue found |
|---|---|---|
| Sheath, spider and spool into the tube | slides in along the tube axis from the downstream end before the end cap goes on; no flip | the spool is held in the cap's bore: the cap and the sheath assembly must go on together; write it as one step |
| Pushrod into the sheath, load cell on the pushrod | along the axis from the cold end | the joint between the feedthrough shaft and the load cell must be made **without rotating the shaft** (twisting the bellows); use a clamp collar or a pinned coupling, not a thread (round 2) |
| Electrical feedthrough on the tee's branch | straight on, KF40 clamp | the load cell cable must reach the branch with slack for the 25 mm stroke: a service loop inside the tee (round 2: model the cable) |
| At-line stack (arm, piezo, load cell, tip holder, punch) | top down along the load axis | thread sizes to be set from the load cells' drawings (GSO: threaded ends) |
| Carrier onto the kinematic base | robot, from the front along the checked corridor | none |

Assembly instructions (assembly-instructions skill) are not written in this round; they come before
the first build and are replayed against the model.

## 6. Test

- Each station runs alone: the at-line station needs no gas or heat; the probe runs dry (air or argon,
  no heat) for stroke, leak and force-zero checks before it sees heat (POC-502 order).
- Start-up self-test: load cells read the calibration weight, sensors read a gauge block, the stage
  homes, the force trip fires on a test signal (instrument-control skill).

## 7. Service

| Wears, fouls or drifts | How it comes out |
|---|---|
| Punch tips (carbon deposits, wear) | at-line: unscrew from the tip holder; in situ: with the reactor cold, open the downstream cap and slide the pushrod out (tip bonded or clamped to the pushrod; round 2 decides) |
| Quartz pushrod and sheath (carbon coating) | oxidation burn-off in place (air at about 500 C with no hydrogen in the system, growth child's procedure) or replace (spare M30) |
| Reeds and specimens | consumables, on the clamp and carriers |
| Bellows feedthrough | stroke counter; replace at a set count; KF40 clamp |
| Load cells | recalibrated against M33 every campaign |
| KF40 centering rings | replaced at each probe removal |

## 8. Cost

The custom module's BOM is **$18.6k to $27.6k** (`bom-summary.md`, 2026-12-09; 23 of 46 prices are
agent estimates, mostly McMaster lines whose prices the runner could not read). The commercial
fallback for at-line indentation alone is $185k to $455k (M90, from NSF award totals). Cost target:
none set yet (open question for Rob and Sterling).

## 9. Not checked in this round

1. Bought parts are envelopes from datasheet numbers, not the makers' STEP files: every fit with them
   is unconfirmed (cad-and-visualization skill, section 2.3).
2. No structural check of the C-frame's compliance (needed for displacement accuracy; the
   displacement sensor reads the arm directly, which reduces the dependence).
3. No thermal model of the cold end (POC-502 measures it).
4. Cables, the tee's inner service loop and the reed excitation (M37) are not modeled.
5. The view port, the end cap and its exhaust port belong to the growth and in-situ children: their
   real geometry replaces the placeholders.
6. Fasteners are not modeled; no tool-access check yet.
