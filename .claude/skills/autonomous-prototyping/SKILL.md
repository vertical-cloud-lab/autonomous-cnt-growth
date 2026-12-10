---
name: autonomous-prototyping
description: The end-to-end order for prototyping the CNT growth instrument (or one of its subsystems) with agents doing most of the work, from the science questions only this instrument can answer through requirements, concept, proof of concept, detailed design, design-for-X review, BOM and sourcing, assembly instructions, simulation, build, test and release, with a self-check loop that runs every applicable check before anything is handed on. Use at the start of any instrument work, when deciding what to do next, when a request spans several skills, and before handing a design, BOM or document to a person.
---

# Autonomous prototyping

Two sentences from the 2026-12-08 debrief set the rules. Rob Davis asked what scientific questions
can **only** be answered by this custom instrument rather than a commercial CVD system, so every
choice traces back to one. Sterling asked that "the system design is iterative and can check itself
on all sorts of processing and assembly", so every step ends with a check that a script runs. The
protocol is the one Sterling used for digital-alloy-lab's desktop LPBF machine:
concrete parts, a BOM with vendor, part number, link, price and lead time, costing, and rounds of
checks against processing and assembly.

## 1. The order

| Step | Skill | Output | Self-check | Who decides |
|---|---|---|---|---|
| 1. Science questions | requirements-and-risks | `requirements/questions.yaml` | `trace_check.py`; commercial check per question | Rob accepts each question |
| 2. Requirements and risks | requirements-and-risks | `requirements/requirements.yaml`, `risks.csv` | `trace_check.py` | Rob and Sterling set agent-proposed numbers |
| 3. Survey and concept | requirements-and-risks, cad-and-visualization, provenance | `design/README.md`, concept renders, DEC rows | each concept scored against the requirements | Sterling and Rob pick |
| 4. Proof of concept | proof-of-concept-tests | `poc/POC-nnn-<slug>/` | pass criteria written before the data | the result, then a person |
| 5. Detailed design | cad-and-visualization | `design/<subsystem>/cad/model.py`, `out/` | the model's own checks; `manifest.py` | |
| 6. Design-for-X review | design-for-x | review table in the subsystem README | every row answered; level II and III hazards reviewed by a person | Sterling; BYU EHS for safety |
| 7. BOM and sourcing | bom-and-sourcing | `bom/bom.csv`, `bom/summary.md`, drafts in `outreach/vendors/` | `bom_check.py`; `trace_check.py --bom` | Sterling sends drafts; people order |
| 8. Assembly instructions | assembly-instructions | `build/<subsystem>/steps.json` and the generated document | `check_assembly.py --model --bom` | a person walks through it |
| 9. Simulation | simulation | `sim/<study>/` | convergence and a validation case | |
| 10. Control software | instrument-control | `control/` | runs end to end on simulated devices | |
| 11. Build | provenance (build record) | `builds/B<nnn>/` | leak check, electrical check | people build |
| 12. Test | proof-of-concept-tests, instrument-control | test results; `result` fields in `requirements.yaml` | `trace_check.py` | |
| 13. Release | provenance | tag and release notes | `check_all.py` passes | a person approves |

The proposal skills (draft-feedback, mock-reviewer, proposal-consistency-check, proposal-editor)
run beside it on the records as they stand.

**Where the science case is set (step 1), read [`proposal/national-priorities.md`](../../../proposal/national-priorities.md)
first.** NSF 27-500 ties MRI to the FY 2028 R&D priorities memo (OSTP/OMB M-26-16), whose "AI as an
Instrument of Scientific Discovery" asks for "clear justification for why the problem requires
AI-specific methods" (M-26-16, p. 5). That overlaps with Rob's central question without replacing
it: for each science question, `only_this_instrument` says what a commercial system cannot do, and
should also say why the decisions have to be made by a closed loop rather than by a person. The same file lists the memo-derived requirements
(REQ-101 to REQ-107: open interfaces, open data formats, swaps between makers, the closed loop,
outside users, a U.S.-made preference, open release) and what the project must not claim.

Invoke each step's skill when you reach that step, not all of them at the start: after a compaction
only 25K tokens of skills come back (CLAUDE.md, "Context budget"), so re-invoke the current step's
skill then, and keep progress in the step's output files rather than in the conversation.

Simulation goes where the decision it informs is made: hand estimates at the concept, heat and
stress analysis during detailed design, process models alongside the proof of concept. Steps 4 to 10
repeat per subsystem; the subsystems are frozen together at design freeze.

## 2. The self-check loop

Every change goes round this loop before it is handed on:

1. Change the **source** (requirements, model code, `steps.json`, `bom.csv`, control code), never
   a generated file.
2. Run every check that applies:

   ```bash
   python .claude/skills/autonomous-prototyping/scripts/check_all.py
   ```

   It finds what exists and runs the trace check, the BOM check, each model's interference,
   clearance and line-of-sight checks, each assembly replay against its model, and each
   manifest. Checks it cannot run (no CadQuery environment) are reported as skipped, never as
   passed. It exits 1 on any failure.
3. Fix until it passes. A check that never fails is not checking anything, so when adding one, show
   it failing on a planted fault first (as the assembly example's wrong-order file does).
4. **Look** at the result: render it, open the image, and compare it with what was meant. Many
   problems pass every script (a part floating in air, a label on the wrong part, a cable through
   a wall).
5. Write a short round summary in `worklog.md`: what changed, which checks failed and how they
   were fixed, what is still open. DAL's LPBF machine went through ten numbered rounds this way.
6. Only then hand on: to the next step, or to a person with the question they need to answer.

What sends the design back:

- a POC that fails: back to the requirement or the concept;
- a part that cannot be made or bought, or a step that cannot be assembled: back to the model;
- a price or lead time outside the plan: back to the concept;
- a build redline: into the next revision.

## 3. Repo layout

```
requirements/     questions.yaml, requirements.yaml, risks.csv, trace.md (generated)
design/           README.md (the instrument, in the LPBF README's order); <subsystem>/cad/model.py, out/
poc/              POC-nnn-<slug>/ plan, data, analysis, result
sim/              <study>/ inputs, scripts, outputs, README with the question it answers
control/          instrument control software and simulated devices
bom/              bom.csv (one BOM), summary.md (generated), quotes/ (public notes only)
build/            <subsystem>/steps.json and the generated assembly documents
builds/           B<nnn>/ build records
decisions/        decisions.csv
proposal/         proposal text and canonical.yaml
outreach/         drafts for Sterling to send (vendors/, people/); nothing is sent from here
private/          ignored by git: confidential quotes and anything else that must not be public
worklog.md
```

`design/README.md` follows the order of DAL's LPBF README:

1. where it stands, with dated rounds;
2. short answers;
3. what already exists, open-source and commercial, with prices;
4. the concept per subsystem;
5. the requirements, and how the concept meets each;
6. a phased plan with go/no-go points and the commercial fallback;
7. the BOM total as a low-to-high range, with a dated change log;
8. the vendor parts behind the model;
9. open questions for the lab.

## 4. Who decides

Agents prepare; people decide. Kelvin Chow's gates, sized for this lab:

| Gate | Passed when | Approved by |
|---|---|---|
| G0 scope | science questions accepted, scope and budget range agreed | Rob |
| G1 requirements | every agent-proposed number set or accepted; risks listed | Rob and Sterling |
| G2 design freeze | `check_all.py` passes; DFX review done; BOM priced with sources; EHS review of level II and III hazards | Sterling and Rob; BYU EHS |
| G3 verified | built, leak and electrical checks passed, requirements tested | Sterling and Rob |
| G4 released | release notes approved | Sterling and Rob |

Quote each approval verbatim with its link (provenance skill). Never treat silence, a thumbs-up
emoji or an agent's own summary as approval.

## 5. What this repo cannot do, and the hand-offs

| Need | Route |
|---|---|
| Contact a vendor or a person | draft under `outreach/`, say it is ready for Sterling to send |
| Order, quote with commitment, requisition | prepare the list (bom-and-sourcing) and stop |
| Onshape, 3D printing, lab Pis | no credentials here; commit the STEP or STL, then ask Sterling to hand it to a byu-vcl or DAL run (cad-and-visualization skill) |
| BYU HPC | write the job and its inputs here; the hand-off is in the simulation skill |
| Hardware access | none from this repo's runner; everything runs on simulated devices (instrument-control) |
| Build, gas turn-on, safety sign-off | people only; the agent prepares the instructions and the record |

## 6. The proposal clock

NSF's MRI solicitation NSF 27-500 lists a submission window of January 4 to January 29, 2027, with
no limit on proposals per organization. BYU's own routing deadline comes earlier; confirm it with
Sterling.

The proposal needs from the prototyping, in order of need:

1. accepted science questions, each with its commercial check and the reason its decisions need a
   closed loop (`proposal/national-priorities.md`, section 3.1);
2. requirements with numbers;
3. a concept with renders;
4. the BOM total as a range, with itemized vendor quotes for the major items (the solicitation asks
   for them);
5. the work breakdown and phases for the management plan (this skill's steps);
6. the risk register.

Proof-of-concept tests that retire the biggest technical risks strengthen the case for development.

## 7. Lessons from digital-alloy-lab and byu-vcl

1. **One BOM.** DAL's LPBF machine kept side lists (monitoring, electrical, optics, fasteners) and
   then needed a script to reconcile them with `bom.csv`; its completeness audit found model parts
   missing from the BOM. Keep one file and check it against the model.
2. **Vendor sites block runners.** DigiKey and Mouser block even the lab Pi; McMaster's CAD
   downloads return 403 to plain requests; Amazon blocks runners. Record how each price was found
   (`price_basis`) and never invent a part number.
3. **Use the maker's CAD.** Parts drawn from datasheet envelopes did not fit (byu-vcl PR 491);
   treat a margin smaller than the input's uncertainty as a failure.
4. **Fits do not carry over.** A press fit tuned on one printed part was loose on another (byu-vcl
   issue 354); sweep the fit on the part that uses it.
5. **Status lines go stale.** byu-vcl's stirrer README said "not built" after it was built and
   run; date every status line and update it in the same pull request.
6. **Cap memory and push early.** A DAL runner died 86 minutes in, running several solvers at
   once. Run heavy jobs one at a time under `systemd-run --user --scope -p MemoryMax=4G -p MemorySwapMax=0`,
   and push before the token dies at minute 60 (CLAUDE.md).
7. **Check before animating.** Replay motion and assembly with interference checks before
   rendering; a good-looking video of an impossible step is worse than none.
8. **Name the medium.** Sterling rejected stick-figure diagrams. Render from CAD, draw no people,
   and tag each image Real, Render or Simulation.

## Sources

- digital-alloy-lab PR 266, the desktop LPBF design, at
  [811d3c6](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/811d3c6/desktop-lpbf/README.md):
  the README's order, the rounds in [`followup-checks.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/811d3c6/desktop-lpbf/followup-checks.md)
  and the [completeness audit](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/811d3c6/desktop-lpbf/completeness-audit.md)
  (MIT, see [`../NOTICE.md`](../NOTICE.md)). DAL PR 312's `machine-design-visuals` skill at
  [8c6f035](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/8c6f035/.claude/skills/machine-design-visuals/SKILL.md)
  for the memory cap and the 86-minute failure.
- byu-vcl's vial stirrer, the one loop on its main branch that went from survey to built and tested
  hardware, [byu-vcl@4549479](https://github.com/vertical-cloud-lab/byu-vcl/tree/4549479/hardware/vial-stirrer-cubxl),
  and PRs 234, 269 and 491 (MIT). Details are in [`docs/skills-inventory.md`](../../../docs/skills-inventory.md).
- Kelvin Chow's minimalQMS gates G0 to G4 and the agent-driven and balanced levels,
  [minimal-qms-rulebook@55d848d](https://github.com/kelvinchow23/minimal-qms-rulebook/blob/55d848d/sops/SOP-004-design-planning/SOP-004-A02-gates.yaml)
  (MIT), and his notes in issue 5.
- NSF 27-500, [MRI solicitation](https://www.nsf.gov/funding/opportunities/mri-major-research-instrumentation-program/nsf27-500/solicitation),
  read 2026-12-09.
- OSTP and OMB, M-26-16, *FY 2028 Administration R&D Budget Priorities*, July 21, 2026, in
  [`reference/policy/`](../../../reference/policy/README.md); mapped in
  [`proposal/national-priorities.md`](../../../proposal/national-priorities.md).
