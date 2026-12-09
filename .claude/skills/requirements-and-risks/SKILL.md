---
name: requirements-and-risks
description: Trace the CNT growth instrument from the science questions only it can answer (Rob Davis's test) to measurable requirements, to the BOM lines and tests that meet them, and keep the hazard and project risk register with BYU's risk matrix. Use before any concept or part is chosen, whenever a question, requirement, number or hazard is added or changed, before design freeze and every design review, and when writing the proposal's justification or budget.
---

# Requirements and risks

Rob's question decides what is built: what scientific questions need answering and can **only** be
answered by this custom instrument, rather than by a commercial CVD system? The records below make
that answer checkable. Each design choice traces back to a question, each number names who set it,
and each budget line shows which question it serves.

```
SQ-nn (science question) -> REQ-nnn (measurable requirement) -> design output (CAD part, BOM line,
control code, procedure) -> verification (POC, test, analysis, review) -> result
RISK-nnn (hazard or project risk) -> controls -> REQ-nnn or test that verifies the control
```

Files: `requirements/questions.yaml`, `requirements/requirements.yaml`, `requirements/risks.csv`.
Start from the [templates](templates/); their rows are examples to replace.

## 1. Science questions (`questions.yaml`)

1. Each question says what will be learned, why it matters (with a citation), and
   `only_this_instrument`: the measurement or condition this instrument provides that a commercial
   system does not, specific enough to check (for example "height measured in situ while the gas
   ratio changes mid-run", never "better characterization").
2. **Check the commercial systems** before claiming the gap: list each system checked with its
   product page, the date, what it offers and what it lacks for this question. A question a
   commercial system can answer does not justify custom hardware. Keep it as a capability, or drop it.
3. The questions come from Rob and the collaborators. The agent may propose one (mark the source
   `agent-proposed`), but it is `accepted` only when a named person says so. Quote their words
   verbatim with the date and the link (issue comment, meeting notes).
4. Each question lists the measurements it needs (quantity, range, resolution, rate). These become
   requirements.

## 2. Requirements (`requirements.yaml`)

1. **Measurable:** one requirement, one limit or a clear pass or fail. "Hold the substrate at
   500 to 900 C, uniform to 5 C" can be tested; "good temperature control" cannot.
2. **State the need and leave the solution open:** "measure forest height in situ to 10 um every
   second". A laser displacement sensor is one way to meet it; that choice is a design decision,
   recorded later with its alternatives (provenance skill).
3. **Every number has a source:** a person's own words, a standard and clause, a datasheet, a
   measurement, or `agent-proposed`. An agent-proposed number is a first guess. It stays flagged
   until a person sets or accepts it, because a limit stricter than the science needs drives cost
   and fails good hardware.
4. **Trace both ways:** each requirement traces to at least one question (`traces_to`) or states
   an `enabling` reason (safety, facility, operation, regulatory, proposal). Each accepted question
   has at least one requirement. A requirement that traces to nothing is a candidate for removal.
5. **Verification:** test, inspection, analysis or review, and what will show it (`verified_by`:
   POC-nnn, TP-nnn, a simulation, a review). Physics that is uncertain gets a proof-of-concept test
   before design freeze (proof-of-concept-tests skill).
6. Cover the operating environment and the lab: utilities (power, gases, exhaust, cooling water),
   footprint and access, BYU EHS approvals, unattended operation, data and control interfaces.
7. Every BOM line's `traces_to` names requirements (bom-and-sourcing skill), so each dollar traces
   to a question or an enabling reason.
8. Requirements freeze at design freeze. After that a change needs a decision record (DEC-nnn)
   with the reason, and the checker run again.

## 3. Risks (`risks.csv`)

Two kinds of rows, in one file:

1. **Safety** rows use BYU's Safety & Health Risk Assessment Matrix: consequence (no injury, slight,
   moderate, serious injury, 1 to 3 deaths, many deaths) by probability (A unlikely, B seldom,
   C occasional, D likely, E frequent) gives level I, II or III. Rate before the controls and
   after them (`residual_*`). Use the hazard classes of BYU's Hazard Checklist (fire, explosion,
   exposure, pressure, elevated temperature, shock, laser, crushing and so on).
2. Level II and III hazards need a stronger assessment (what-if analysis, HAZOP or fault tree
   analysis) and a person's review before the part is built or the gas is turned on. Agents never
   mark a safety risk closed or accepted; they propose, a person decides.
3. Start this instrument's register from at least: flammable gas leaks (hydrogen, ethylene), air
   entering a hot tube with hydrogen in it, cylinders and regulators (pressure), hot surfaces and
   quartz breaking from thermal shock, heater mains wiring, in-situ lasers, robot motion near the
   hot zone, nanotube exposure when unloading and cleaning (NIOSH's recommended limit for carbon
   nanotubes and nanofibers is 1 ug/m3 of respirable elemental carbon, 8 h time-weighted average),
   catalyst chemicals, exhaust byproducts (soot, tars), and unattended or overnight runs.
4. **Project** rows (schedule, cost, technical, supplier, approval, people) use severity and
   likelihood 1 to 5 (a simplified FMEA). Severity 4 or 5 needs a control.
5. Each control names the requirement or test that verifies it (`verified_by`). A risk ends as
   `closed` (control in place and verified), `accepted` (a named person accepted what remains) or
   `transferred`, each with the date and the evidence. The instrument does not run with an open
   level II or III risk.

## 4. Check it

```bash
python .claude/skills/requirements-and-risks/scripts/trace_check.py --dir requirements \
    --bom bom/bom.csv --md requirements/trace.md
```

It exits 1 on any error:

- a malformed or duplicate id, or an unknown id anywhere in the chain;
- a question accepted without the person's words or without a commercial check;
- a requirement with no trace and no enabling reason, or an accepted question with no requirement;
- a risk level that disagrees with the BYU matrix, a level II or III hazard without controls, or a
  closed risk without evidence;
- a BOM line that serves no requirement.

It warns on missing hazard classes, agent-proposed numbers and leftover template rows. The summary lists the agent-proposed
numbers waiting for a person, the hazards needing a stronger review, and the BOM cost by science
question, which is the table the proposal's budget justification needs. Run it in every pull request
that touches `requirements/` or `bom/`, and paste its summary into design reviews.

## 5. Review questions (before design freeze)

- Is each requirement measurable, and does each number say where it came from? Has a person looked
  at every agent-proposed limit and said it is not stricter than the science needs?
- Does each accepted question still pass Rob's test after the commercial check?
- Is any requirement unnecessary? What does it cost (from the trace summary)?
- What could go wrong in use, in the build, with a supplier or with an approval? Does each serious
  risk have a control in the design?

## Sources

- Kelvin Chow, minimalQMS rulebook, SOP-004 section 5 and its requirements, risks and G1 checklist
  forms, [minimal-qms-rulebook@55d848d](https://github.com/kelvinchow23/minimal-qms-rulebook/tree/55d848d/sops/SOP-004-design-planning)
  (MIT, see [`../NOTICE.md`](../NOTICE.md)): requirement ids, sources and `agent-proposed`,
  verification methods, the simplified FMEA, end states of a risk, the review questions. Adapted
  here with science questions, the commercial check, BYU's risk matrix and a scripted trace check.
- BYU College of Engineering Safety & Health Risk Assessment Matrix (v2) and Hazard Checklist,
  copies in [byu-vcl@4549479](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/byu-engineering-safety-and-health-risk-assessment-matrix-v2.pdf).
- NIOSH, Current Intelligence Bulletin 65, *Occupational Exposure to Carbon Nanotubes and
  Nanofibers* (2013), DOI [10.26616/NIOSHPUB2013145](https://doi.org/10.26616/NIOSHPUB2013145).
- Rob Davis's question and the candidate measurements: the 2026-12-08 debrief,
  [`meetings/2026-12-08-davis-jensen-debrief/corrected.md`](../../../meetings/2026-12-08-davis-jensen-debrief/corrected.md).
