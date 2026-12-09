---
name: design-for-x
description: Design rules and a review checklist that make the CNT growth instrument safe (flammable gas, high temperature, lasers, robot motion), manufacturable, easy to assemble, testable, serviceable, automatable and affordable. Use while modeling any custom part or subsystem, before its buildability check and design review, before a subsystem's BOM is final, and when a build or POC finds a part that was hard to make, fit, reach, clean or replace.
---

# Design for X

Apply these **while modeling**, not after. The assembly-instructions skill's buildability check
confirms the assembly rules were met; this skill's review table (section 9) confirms the rest. A
problem found in review costs a redesign; one found on the bench costs a remake, and with flammable
gas it can cost much more.

Numbers here are starting points. The machine, material, datasheet or a test piece decides, and
every number used in the design gets a source (provenance skill).

## 1. Safety first: flammable gas, heat, light, motion

The growth recipes use flammable gases (ethylene, hydrogen) at temperatures above their autoignition
points, so a leak into a hot zone or air into a hot, gas-filled tube can ignite. Design so that no
single failure, and no software bug, makes that happen.

1. **Gas:** read the supplier's SDS for each gas (lower explosive limit in air: about 4 vol% for
   hydrogen and 2.7 vol% for ethylene; check the SDS values) and design to the codes BYU's
   Environmental Health and Safety (EHS) office applies (typically NFPA 55 for compressed gas storage
   and NFPA 45 for labs; EHS decides).
   - Cylinders in a ventilated gas cabinet or approved location, restrained, with a regulator and an
     excess-flow or flow-limiting device sized to the largest flow the recipe needs.
   - Normally closed shutoff valves on every flammable line, which close on loss of power, on a
     gas-detector alarm, on loss of exhaust flow, on over-temperature and on E-stop. These are
     hardwired interlocks, not software (instrument-control skill).
   - Inert purge before heating and after growth, with the purge volume and time in the recipe.
     Check valves and flashback arrestors where backflow or flame could travel.
   - Exhaust to a lab exhaust that EHS approves (burn-off or dilution as they require). Pressure
     relief: a quartz tube is not a pressure vessel; keep it near atmospheric with a bubbler or
     relief on the exhaust side.
   - Metal tubing (stainless, compression fittings) for flammable gas; no plastic tubing in
     flammable service or near heat.
   - A leak test (pressure decay with inert gas, or helium) is a step in the assembly instructions
     and in the start-up checks.
2. **Heat:** growth runs at several hundred °C.
   - Keep elastomer seals cool: O-ring materials have limits far below growth temperature (check the
     compound's rating; fluoroelastomer is typically rated near 200 °C). Use cooled end caps or
     distance.
   - An independent over-temperature cutoff (its own thermocouple and contactor) on every heater.
   - Guards or insulation on surfaces a person can touch, and labels.
   - 3D-printed polymer parts never in the hot zone, on its supports, or where they could melt into a
     gas line.
3. **Light:** an in-situ laser above Class 2 needs BYU's laser safety review (ANSI Z136.1). Enclose
   beam paths, interlock covers, and choose the lowest class that meets the requirement.
4. **Motion:** the arm and mobile base need a risk assessment for the application, not only the
   robot's own ratings (ISO 10218-1 and -2, ISO/TS 15066 for collaborative operation, ANSI/RIA
   R15.08 for mobile robots). Set speed and force limits, safe zones and the arm's safety
   configuration; keep the robot out of the hot zone except through a designed hand-off.
5. **Electrical:** heaters draw high current. Use rated enclosures, fusing, grounding and a lockout
   point; keep mains wiring out of reach of the robot path and away from gas lines.
6. **Record it:** every hazard goes in `requirements/risks.csv` with BYU's Risk Assessment Matrix
   level (I, II or III; requirements-and-risks skill). Level II and III need a stronger assessment
   (what-if analysis or HAZOP) and a person's review before anything is built.

## 2. Design for in-situ measurement

1. **Line of sight** from every in-situ sensor to the substrate at growth temperature, through a
   window whose temperature, coating and refraction are accounted for.
2. Windows coat with carbon: add a purge gas curtain or shutter, and make the window easy to
   reach and replace.
3. Keep sensors cool and still: thermal isolation, and vibration isolation for indentation (pumps,
   fans, the robot). Separate heater power wiring from low-level signals (load cells, photodiodes).
4. Give every measurement a reference: a height step, reference masses, calibration weights for the
   load cell, a thermocouple check point.

## 3. Design for automation (AI native)

1. Every action an experiment needs is software-addressable, and every state that matters is
   measured, not assumed (valve position, door closed, substrate present).
2. Commands are idempotent and have a safe default; the instrument reaches a safe state on loss of
   power, network or the controlling process.
3. Make parts robot-friendly: substrate carriers of one standard size with chamfered lead-ins,
   kinematic or pinned locations, fiducial markers (e.g. AprilTags) where the arm or mobile base
   needs to localize, and grip features the gripper can hold.
4. One recipe format and one log format for every subsystem (instrument-control skill).

## 4. Design for manufacture

1. **Pick the process first.** 3D printing is the default for fixtures, mock-ups and parts away from
   heat and gas. Machining (aluminum 6061; 304 or 316 stainless near gas and heat) for anything
   that needs stiffness, flatness, temperature resistance or a sealing face. Buy standard vacuum and
   gas hardware (KF/CF flanges, compression fittings, viewports) instead of making it.
2. **Design to the machine that will make it.** At an outside shop or online service, read their
   design guide before modeling. In BYU shops, ask what machines and stock they have (draft the
   question for Sterling).
3. **Standard sizes:** stock thicknesses and bar sizes, standard drills and threads, fasteners from
   one family. A custom size is a decision, written down.
4. **Tolerance only what the function needs,** and put those dimensions on a drawing.
5. **Prove a risky feature on a test piece first** (proof-of-concept-tests skill).
6. For the detailed printing and machining rules (overhangs, bridges, heat-set insert bosses, inside
   corner radii, pocket depths, wall thicknesses), follow Kelvin Chow's design-for-x skill linked
   below; they apply unchanged.

## 5. Design for assembly

1. Every part goes in along an unobstructed straight path. Each flip of the assembly is a step and
   needs a stable face to rest on.
2. Fewer parts: keep a part separate only if it must move, be a different material, or come off for
   assembly or service.
3. Fewer fastener kinds: one screw size, head and length per assembly wherever reasonable.
4. Parts locate themselves before they are fastened (pocket, pin, lug); hands hold the tool, not the
   part.
5. A part cannot go in wrong: symmetric so either way works, or keyed so only one way fits. Gas
   fittings that must not be swapped get different sizes or types.
6. Every fastener, fitting and connector is reachable with the real tool, modeled as an envelope
   along its axis (assembly-instructions skill, section 4).

## 6. Design for test

1. Each subsystem can be powered and tested on its own, with inert gas and without heat first.
2. A start-up self-test: every sensor answers and reads plausibly, every valve actuates, every
   interlock trips (instrument-control skill).
3. Test points for signals and pressure; a way to check each sensor against its reference in place.

## 7. Design for service

List the parts that wear, foul, drift or get swapped (quartz tube, windows, thermocouples, O-rings,
heater elements, indenter tips, substrate carriers, gas filters, MFC calibration, pump oil, gripper
fingers) in the subsystem README, then:

1. Each comes out without removing another part, or with the fewest, using the tools that built it.
2. Connect, do not solder or glue, anything that may be replaced.
3. Carbon deposits are expected on every hot surface: plan how the tube and windows are cleaned or
   replaced, and how often.
4. It goes back only one way, and the instrument shows it is right (a check in the self-test).

## 8. Design for cost

1. Off the shelf before custom; one vendor before two (bom-and-sourcing skill).
2. Set a cost target per subsystem from the budget, and report the BOM against it at each review.
3. Prefer parts with public prices and stock; a part only available by quote needs a reason.

## 9. At the design review

Show, in one table per subsystem: each custom part's process and why; each part's insertion path
and any flip; each fastener's tool and whether its size was measured or assumed; the service parts
and how each comes out; each hazard with its BYU level and controls; each in-situ sensor's line of
sight and reference; the robot hand-offs; the cost against target; the POCs and what they showed.
List what was not checked.

## Sources

- Kelvin Chow, design-for-x skill,
  [minimal-qms-playbook@2a4288b](https://github.com/kelvinchow23/minimal-qms-playbook/blob/2a4288b/skills/design-for-x/SKILL.md)
  (MIT, see [`../NOTICE.md`](../NOTICE.md)): sections 4, 5 and 7 adapt its manufacture, assembly,
  service and tool-access rules; its own sources (Protolabs Network design guides, CNC Kitchen,
  SPIROL, Boothroyd, Dewhurst and Knight) are listed there.
- BYU College of Engineering Safety & Health Risk Assessment Matrix and Hazard Checklist, copies in
  [byu-vcl@4549479](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/byu-engineering-safety-and-health-risk-assessment-matrix-v2.pdf).
- Codes named in section 1 (NFPA 55, NFPA 45, ANSI Z136.1, ISO 10218, ISO/TS 15066, ANSI/RIA
  R15.08) are cited by name only; BYU EHS decides which apply. Lower explosive limits are typical
  SDS values; use the supplier's SDS.
- Kelvin Chow's notes (issue 5, point 2): design-for-x principles in the agent's context made the
  generated design better.
