---
name: proof-of-concept-tests
description: Plan, run and record small proof-of-concept (POC) tests that de-risk the hard-to-reverse parts of the CNT growth instrument before a subsystem's detailed design, BOM or quotes are final. Use when a subsystem concept has been picked but not detailed, when a choice would be expensive to undo (reactor type, chamber and optical access, gas set, pressure regime, where mechanical testing happens, robot reach), or when a requirement's number has no measurement behind it.
---

# Proof-of-concept tests

Generated designs are complicated, and some missteps are hard to reverse once parts are ordered or
built. Find those decisions early, and settle each one with the smallest test that can answer it.
A POC that fails cheaply is a good result: it changed the design before the money was spent.

## 1. Rank what needs a test

1. List the subsystem's open decisions (from `decisions/decisions.csv` and the concept notes).
2. Score each: **cost to reverse** once ordered or built (low, medium, high) and **uncertainty**
   (do we have a measurement, a datasheet or prior art that settles it?).
3. Test the high-cost, high-uncertainty decisions first. A decision that is cheap to reverse needs no
   POC: decide it, record the reason, move on.
4. A simulation can stand in for a POC only when the model has been checked against data in the same
   regime (simulation skill). Say which, and why.

Decisions that are usually hard to reverse for this instrument (candidates, not decisions):

| Subsystem | Hard-to-reverse choice | Candidate POC | Example pass criterion (set the real number before running) |
|---|---|---|---|
| Growth | Hot-wall tube furnace vs. cold-wall reactor with a heated substrate | Grow forests in an existing lab furnace at several substrate positions and compare with a heated-stage run if one is available | Forest height varies by less than the spread the science questions can tolerate |
| Growth | Tube or chamber size, pressure regime (atmospheric vs. low pressure) | Check that the in-situ optics, indenter and robot hand-off fit the candidate envelope in CAD, then a gas-flow and temperature check in the real tube | Optics have line of sight to the substrate at growth temperature; the robot can reach the load position |
| In-situ characterization | Optical height measurement through a window at growth temperature (laser triangulation, reflectivity or imaging) | Measure a known step or a growing forest through a heated quartz window with a bandpass filter at the laser line | Height resolution and rate meet the REQ; thermal glow does not swamp the signal |
| In-situ characterization | Porosity from deposited mass | Weigh substrates before and after growth on a lab microbalance; compare with height × area | Mass resolution is at least 10× finer than the smallest forest mass expected (from height and a literature density) |
| Mechanical testing | Indenter inside the growth zone vs. transfer to a cool stage | Flat-punch indentation of an existing forest at room temperature with a load cell on a linear stage; then the same near growth temperature if the first passes | Load signal clears noise at the strain range of interest; tip and fixture survive the temperature |
| Mechanical testing | Three-point bending of forests on thin stainless foil | Bend bare foil, foil with forest, and foil with infiltrated forest in a small printed or machined fixture | Stiffness difference from the forest is at least 3× the run-to-run scatter |
| Gas handling and safety | Gas set (ethylene, hydrogen, inert, water vapor) and manifold layout | Pressure-decay leak test of the assembled manifold with inert gas only; interlock trip tests | Leak rate below the limit in the lab SOP; every interlock closes the gas valves |
| Robotics | Arm model, gripper and mobile-base docking | Mock up the furnace load port (printed dummy) and test reach and placement with the arm, or first in the digital twin | Placement repeatability within the substrate holder's tolerance, measured over at least 10 cycles |
| Control (AI native) | Control architecture and which interlocks are hardware | Dry-run a recipe from an agent session on simulated devices; pull power and network mid-run | Fail-safe state reached every time (gas off, heat off, robot stopped) |

## 2. Write the plan before running

One folder per test, `poc/POC-nnn-<slug>/`, starting from [`templates/poc-plan.md`](templates/poc-plan.md).
Fill these before anything is bought or switched on:

- **Decision it de-risks** and what happens on pass and on fail.
- **Question** in one sentence, and the **hypothesis** with numbers.
- **Traces to:** the science question (SQ), requirement (REQ) and risk (RISK) it serves.
- **Pass/fail criteria** with numbers and their source. A number the agent proposed is marked
  `agent-proposed` until Sterling or Rob accepts it. Never move the criteria after seeing the data;
  if they were wrong, say so in the result and write new ones for a second run.
- **Minimal setup:** existing equipment first (Rob's lab, BYU shared facilities, a loaner or vendor
  demo, drafted under `outreach/`), then a short parts list in the BOM's columns with `poc` in
  `notes`. Estimate cost and time.
- **Method:** steps, instruments, sample count (three repeats where cheap), and what is held constant.
- **Safety:** hazards by BYU's Safety & Health Hazard Checklist categories and their controls.
  Flammable gas, surfaces above 60 °C, lasers above Class 2, or robot motion near people need the
  design-for-x safety review and a lab SOP approved by a person before the test runs.
- **Data and analysis:** where raw files go, their names and metadata, and the script and plot that
  answer the question.

## 3. Run it small

- Use the smallest setup that answers the question. Borrow before buying; mock up before machining.
- The agent never orders parts (bom-and-sourcing skill) and never runs hazardous hardware on its own
  (instrument-control skill). A person runs anything with gas, heat, lasers or robot motion.
- Record as you go in the test's `results.md` (provenance skill): date, who ran it, settings, raw
  data paths, photos, surprises.

## 4. Close it out

1. Compare the result with the criteria written beforehand: pass, fail or inconclusive.
2. Update what the result touches, in the same pull request: the decision (`decisions.csv`), the
   requirement's number and its source (`source: POC-nnn`), the risk's status, and the subsystem
   design. Add findings to the findings list.
3. Write what was learned in two or three sentences at the top of `results.md`, including for a
   failed or abandoned test.

## Gate: before a subsystem's BOM is final

- Every high-cost decision in the subsystem has a passed POC, or a recorded reason none is needed
  (a datasheet, prior art, or a validated simulation), linked from the decision log.
- Every POC that failed has its consequence recorded in the design.
- No pass/fail criterion is still `agent-proposed` without a person's acceptance.

## Sources

- Kelvin Chow's notes on generative hardware (this repo, issue 5, point 1): proof-of-concept tests
  before the full build, because some missteps are hard to reverse.
- "Test pieces" in Kelvin Chow's design-for-x skill,
  [minimal-qms-playbook@2a4288b](https://github.com/kelvinchow23/minimal-qms-playbook/blob/2a4288b/skills/design-for-x/SKILL.md)
  (MIT, see [`../NOTICE.md`](../NOTICE.md)): make a small piece of any feature not yet proven, cut
  from the real model, tried with the real tool.
- `agent-proposed` limits that are questioned before they are frozen: SOP-004 section 5 of
  [minimal-qms-rulebook@55d848d](https://github.com/kelvinchow23/minimal-qms-rulebook/blob/55d848d/sops/SOP-004-design-planning/SOP-004-design-planning.md) (MIT).
- BYU College of Engineering Safety & Health Hazard Checklist and Risk Assessment Matrix, copies in
  [byu-vcl@4549479](https://github.com/vertical-cloud-lab/byu-vcl/tree/4549479).
