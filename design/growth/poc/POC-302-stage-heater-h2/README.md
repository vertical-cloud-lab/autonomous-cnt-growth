# POC-302: Does a 1 in. radiative button heater survive and hold temperature in 1 atm H2/C2H4?

| | |
|---|---|
| Subsystem | growth |
| Status | planned |
| Owner | to be named; plan drafted by Claude (agent), 2026-12-09 |
| Traces to | REQ-301, REQ-312, REQ-313, RISK-302, RISK-309, DEC-305, DEC-323 |

## Decision this de-risks

DEC-305 puts the substrate on a 1 in. radiative button heater (HeatWave 102746 class, G11) on the
bottom flange. It is quote-only with a long lead (estimated 6 to 14 weeks), it sets the stage flange and
the carrier, and its vendor rates it in O2, not in hydrogen or hydrocarbons. Sizing S5 estimates a few
hundred watts at 900 C once 1 atm of H2 is present, most of it lost to the gas (for a 50 mm body; redo it
for the 1 in. button when the drawing arrives).

- **Pass:** order G11 and G12 as quoted.
- **Fail (power, life or deposits):** switch to a pyrolytic BN/graphite heater of the kind used in
  MOCVD under H2 (Momentive Boralectric class, quote), or to option B (Joule-heated foil or Si strip),
  and update the stage flange in the model.

## Question and hypothesis

- Question: at 1 atm in 50 % H2/Ar with growth-level C2H4, does the heater reach and hold a substrate
  temperature of 950 C within its rating, ramp at 100 C/min, and survive repeated runs without
  carbon deposits that short or degrade it?
- Hypothesis: it reaches 950 C at under 80 % of rated power, the substrate-to-heater thermocouple
  offset stays below 30 C and repeats within 5 C, and resistance drifts less than 5 % over 20 cycles.

## Pass/fail criteria (set before running)

| Criterion | Limit | Source of the limit |
|---|---|---|
| Substrate temperature reached in 1 atm 50 % H2/Ar, 1200 sccm | 950 C at no more than 80 % of rated power | REQ-301 range; 80 % margin agent-proposed |
| Ramp rate, 25 to 750 C | at least 100 C/min | REQ-301 |
| Substrate surface vs heater thermocouple offset at 750 C, three runs | offset below 30 C, repeatable within +-5 C | REQ-301 (+-5 C); offset limit agent-proposed |
| Element resistance drift over 20 cycles to 900 C, including 2 h total at growth composition | below 5 % | agent-proposed |
| Carbon deposit on the heater after the cycles | none that changes insulation resistance below 1 MOhm | agent-proposed |
| Accu-Glass 100800 feedthrough (vacuum face) and 100970 PEEK connector body, steady state with the substrate at 950 C in 1 atm 50 % H2/Ar | at or below 250 C | Accu-Glass ratings (cad/library/heatwave-labs/102746/part.yaml, mating) |
| HeatWave 101470 inline power connections, same condition | at or below 400 C | HeatWave rating, given for vacuum (same part.yaml) |
| Stem clamp and post temperatures, same condition | logged; no published limit (asked of HeatWave in outreach/growth/) | fidelity task 9 |
| Pull test of the 101000 T-3 socket crimped on 16 AWG OFE copper folded double, three samples, before installation | holds Accu-Glass's stated pull force; if Accu-Glass gives none, the pull-out force a wire-connector standard (UL 486A-486B) gives for 16 AWG, read from the standard before the test | Accu-Glass asked in outreach/growth/; agent-proposed until then |

## Setup

- Equipment (existing first): ask HeatWave, through the vendor task (issue 26), whether this heater has
  been run in H2 or hydrocarbons and whether a demo unit can be lent. If not, this test is the heater's
  acceptance test: buy one G11 only after POC-301 passes.
- Test chamber: the 6-way cross (G10) with blanks and the viewport, or a smaller KF cross, on the pump
  (G40), MFCs (G24 to G27) and gauge (G43).
- Temperature: a Type K thermocouple cemented to a Si coupon on the carrier, cross-checked against the
  melting point of an aluminum dot (660.3 C) seen through the viewport, and an optical pyrometer
  (borrow).
- Stage as modeled (DEC-323, `cad/library/heatwave-labs/102746/stage.py`): the 102746-01 in its groove clamp on
  three posts on the custom 100800 flange, 100970 connector, 101470 power connections in 101471-01 beads.
  Fine-gauge Type K thermocouples (spot-welded or cemented) on the stem clamp, one post, the 100970 body, the
  100800's vacuum face and each 101470, logged with the rest (added 2026-12-10, integration pass).
- Estimated cost: the heater itself (quote) plus about $300 in thermocouples and cement; two weeks.

## Method

0. Pull-test three crimped 101000 samples (16 AWG folded double); install only if all three hold.
1. Bake out in Ar; record power vs temperature in Ar at 1 atm (100 C steps to 950 C), with the clamp,
   connector and flange temperatures at each step; stop a step if the 100800 or 100970 reaches 230 C or a
   101470 reaches 380 C (20 C under the ratings, agent-proposed).
2. Repeat in 50 % H2/Ar, holding 950 C until the connector and flange temperatures change by less than 2 C in
   10 min; then with growth composition (BYU recipe C2H4 fraction) for 10 min at 750 C.
3. Calibrate the substrate offset at 650, 750 and 900 C (three runs each).
4. Cycle 20 times to 900 C; measure element resistance and insulation resistance cold after every five
   cycles; photograph the heater.

Repeats: 3 for the offset; 20 cycles for life. Held constant: carrier, coupon, flows, cooling water.

## Safety

| Hazard (BYU checklist category) | Consequence | Probability (A-E) | BYU level (I/II/III) | Control |
|---|---|---|---|---|
| Fire and explosion: H2 in the cell with a 950 C heater | 1-3 deaths | A | II | Leak check (rate of rise) and Ar purge before H2; normally closed gas valves; exhaust to the building exhaust; SOP and review by the safety task (issue 25) |
| Shock: heater supply | serious injury | A | I | Supply interlocked by the over-temperature controller (G83) and contactor (G85); covered terminals |
| Elevated temperature: cell walls | moderate injury | C | I | Cooling coil and flow switch (G50, G51); signs; cool below 60 C before touching |
| Pressure: cylinders | serious injury | A | I | Existing BYU cylinder handling; regulators in the safety task's scope |

A person approves the SOP before the first H2 test: name, date and place to be recorded here.

## Data and analysis

- Raw data: `poc/POC-302-stage-heater-h2/data/<YYYY-MM-DD>_<run>.csv` (power, voltage, current,
  thermocouples, flows, pressure) on one time base.
- Analysis: `poc/POC-302-stage-heater-h2/analyze.py`, producing `power_vs_temperature.png` (Ar vs
  H2/Ar) and `cycle_drift.png`.

## Results (after running)

**What we learned:** not run yet.

| Criterion | Limit | Result | Pass/fail |
|---|---|---|---|
