# POC-IS-02: in-situ mass of a growing forest (balance noise at growth conditions)

| | |
|---|---|
| Subsystem | in-situ characterization (and the growth reactor's layout) |
| Status | planned (plan written 2026-12-09, before any data) |
| Owner | to be named; plan drafted by the agent run for issue 20, 2026-12-09 |
| Traces to | IS-Q1, IS-Q3 (candidate questions, [`../../options.md`](../../options.md) section 1); REQ-IS-04; RISK-IS-03; DEC-IS-002 |

## Decision this de-risks

Whether the instrument carries an in-situ mass channel (OPT-2). Mass and height together give the
density (porosity) during growth. It is the most expensive in-situ choice to reverse because it sets
the reactor's layout: a hanging substrate cannot be heated by contact with a stage, so it needs
radiant heating (infrared lamps, as in the rapid-thermal reactor of Abdulhafez and Bedewy 2020) or a short hot-wall zone around it, a
vertical port above it, and a quiet gas flow past it. Those are choices for the growth-reactor task
that have to be made before its design freezes.

- **Pass:** the reactor task plans a hang-down position (vertical port, radiant or hot-wall heating of
  the hanging substrate, the side camera seeing it); bom.csv's OPT-2 rows get quotes.
- **Fail:** drop in-situ mass. Fallback for porosity: weigh each substrate before and after growth
  on a 1 µg microbalance that the robot loads, giving whole-forest density from final mass and final
  height (no growth history); IS-Q1 then needs ex-situ density profiles (X-ray at a beamline).

## Question and hypothesis

- **Question:** with a forest-sized sample (a 5 x 5 to 10 x 10 mm catalyst chip) hanging from a
  TGA-class balance at 700 to 780 °C in a flowing growth gas, is the mass noise at or below 10 µg
  (1σ over 10 s), so that the density of 50 to 100 µm layers can be resolved to about 10 %?
- **Hypothesis:** an isothermal TGA balance in steady flow shows 1 to 5 µg of noise; the buoyancy
  and drag step when the gas switches is 10 to 100 µg and is removed by subtracting a blank run. TEOM
  reached below 1 µg on CNT growth (Švrček et al. 2006, abstract), so the physics allows it; the
  question is a hang-down balance with flowing ethylene and hydrogen.

## Pass/fail criteria (set before running)

| No. | Criterion | Limit | Source of the limit |
|---|---|---|---|
| 1 | Blank chip (no catalyst), 750 °C, growth gas flowing: noise | ≤ 10 µg (1σ over 10 s windows) | REQ-IS-04; analysis section 3 (10 % on 100 µm layers of a 1 cm2, 10 mg/cm3 forest) |
| 2 | Blank chip: drift over 10 min | ≤ 20 µg | agent-proposed |
| 3 | Blank-corrected baseline after the gas switches | within ± 10 µg | agent-proposed |
| 4 | Catalyst chip: final mass gain / noise | ≥ 50 | agent-proposed |
| 5 | Catalyst chip: in-situ final mass against weighing on a microbalance after cooling | within 5 % | agent-proposed |
| 6 | Density from final mass and ex-situ height | inside 5 to 200 mg/cm3 (sanity) | agent-proposed: a wide window around the 10 to 100 mg/cm3 the analysis assumes |

## Setup

- **Equipment (existing first):** a TGA at BYU that allows a reactive gas (chemistry, chemical
  engineering or materials facilities; to be asked, open question for Rob), Rob's Fe/Al2O3 catalyst
  chips, and a microbalance for criterion 5. If no TGA allows ethylene, run criteria 1 to 3 in argon
  with 4 % hydrogen and ask the facility about a diluted ethylene mix below its flammability limit.
- **Parts to get:** none for the POC (facility time and consumables). The instrument's own balance
  (bom.csv OPT-2 rows) is quoted only if this passes.
- **Estimated cost and time:** facility time at BYU's internal rate (unknown) plus under $200 of
  consumables; 1 to 2 days.

## Method

1. Blank chip in a platinum or alumina pan (or hung, if the TGA allows): ramp to 750 °C in argon and
   hydrogen at the facility's maximum allowed flow, hold 10 min, switch to the growth mix, hold
   10 min (criteria 1 to 3).
2. Catalyst chip: the same program; growth until the mass stops rising (criterion 4); cool in argon.
3. Weigh the grown chip on the microbalance (criterion 5); measure the forest height ex situ
   (optical profilometer or SEM side view) and compute the density (criterion 6).
4. Repeat 2 and 3 three times if the first passes.

Repeats: 3. Held constant: chip size, catalyst batch, flows, temperature program.

## Safety

| Hazard (BYU checklist category) | Consequence | Probability (A to E) | BYU level (I/II/III) | Control |
|---|---|---|---|---|
| Flammable gas (ethylene, hydrogen) in an instrument not built for it | fire or explosion | D | III | only with the facility manager's approval and SOP; diluted mixes; exhaust vented; leak check |
| Hot furnace (to 800 °C) | burns | C | II | the TGA's own enclosure and interlocks |
| Carbon nanotubes (handling the grown chip) | inhalation of fibers | D | II | handle on the chip only, in a hood; follow BYU's nanomaterial guidance |

A person approves the facility SOP before any run with ethylene or hydrogen: not yet approved.

## Data and analysis

- Raw data: `data/<YYYY-MM-DD>_<run>.csv` (the TGA's export: time, temperature, mass, gas state),
  `meta.yaml` (chip, catalyst, flows, facility, instrument model).
- Analysis: `analyze.py` (to write when data exist): noise and drift in 10 s windows, blank
  subtraction, mass-gain curve, density from mass and ex-situ height.

## Results (after running)

**What we learned:** not run yet.

| Criterion | Limit | Result | Pass/fail |
|---|---|---|---|
| 1 to 6 | as above | | |

Updated in the same pull request: (after the run) DEC-IS-002, REQ-IS-04 source, RISK-IS-03 status,
the open question to the growth-reactor task about a hang-down position.
