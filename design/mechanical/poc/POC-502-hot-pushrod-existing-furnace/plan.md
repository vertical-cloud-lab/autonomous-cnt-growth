# POC-502: A quartz pushrod and cold-end load cell in an existing tube furnace

| | |
|---|---|
| Subsystem | mechanical testing |
| Status | planned |
| Owner | to be named by Rob; plan drafted by Claude, 2026-12-09 |
| Traces to | SQ-51, SQ-52, REQ-501, REQ-502, REQ-503, REQ-513, RISK-510, RISK-511, RISK-518 |

## Decision this de-risks

Whether the instrument gets an in-situ probe in the growth zone (cad/model.py: bellows feedthrough on
the end cap, load cell in the cold end inside the gas, fused quartz pushrod inside a quartz reference
sheath) or tests only at-line after a transfer. Cost to reverse is high: the end cap, the flange
plan, the operating procedures and the EHS review all depend on it. **Pass:** keep the probe and
freeze its interface with the growth child (a KF25 port on the downstream end cap, about 450 mm of
reach). **Fail on drift or noise:** keep only the reed (POC-503) in the hot zone and test at-line.

## Question and hypothesis

- Question: at 700 to 800 C, does a fused quartz pushrod read the position of a forest's top to 1 um
  with drift under 1 um/min, while a load cell in the cold end stays in its compensated temperature
  range and reads 0.05 mN?
- Hypothesis: with the pushrod and the sheath both fused quartz (expansion 0.55 ppm/K) and fixed at
  the same cold-end mount, their expansions cancel to first order, as in a dilatometer, leaving under
  1 um/min after 10 min at temperature; a radiation shield at 300 mm keeps the load cell under 50 C.

## Pass/fail criteria (set before running)

| Criterion | Limit | Source of the limit |
|---|---|---|
| Position drift after 10 min at 750 C (pushrod resting on the cup's quartz reference) | under 1 um/min | REQ-503 (agent-proposed) |
| Force noise at 750 C, pushrod in contact with a stiff reference, 100 Hz | under 0.05 mN rms | REQ-501 (agent-proposed) |
| Load cell body temperature at the cold end, furnace at 800 C for 60 min | under 50 C, or inside the cell's compensated range | load cell datasheet; agent-proposed |
| A pre-grown forest indented at 750 C in argon gives a force-depth curve | force at 10 % strain at least 20 times the noise | agent-proposed |
| Helium leak rate of the probe flange and bellows after 1000 strokes | under 1e-8 mbar L/s | REQ-513 (agent-proposed; growth child and BYU EHS set it) |

## Setup

- Equipment (existing first): an existing 1 or 2 in. tube furnace in Rob's lab or a BYU shared one,
  used **with air or argon only** for stages 1 and 2; a helium leak detector (BYU shared, if any).
- Parts to get: the in-situ probe parts in bom.csv (M20, M21, M23, M24, M25, M26, M27, M28) plus an
  end cap that fits that furnace's tube (a one-off adapter; the growth child's end cap later).
- Estimated cost and time: about 3 to 6 thousand dollars of probe parts the instrument reuses;
  about one week of a student's time after parts arrive.

## Method

1. Stage 1, drift: assemble the probe on the furnace's downstream end; pushrod tip resting on a quartz
   flat at the cup. Ramp 25 to 750 C at the furnace's normal rate, hold 60 min, cool; log position
   (stage encoder and laser sensor on the pushrod), force, cold-end and tip thermocouples at 10 Hz.
   Three runs.
2. Stage 2, indentation at temperature in argon: a forest from POC-501's batch in the cup; flat-punch
   compression at 25 C, then at 750 C in argon, same punch and rate; three spots.
3. Stage 3, growth under load (only after a person approves the lab SOP for flammable gas with this
   probe fitted, and the design-for-x safety review): grow on a catalyst chip with the punch resting
   on it at a set force (1, 10, 100 mN); log the punch position as the growth curve.
4. Leak check (helium) after assembly, after stage 2 and after 1000 dry strokes.

Repeats: 3 thermal cycles; 3 spots per temperature. Held constant: ramp rate, gas flow, punch.

## Safety

| Hazard (BYU checklist category) | Consequence | Probability (A–E) | BYU level (I/II/III) | Control |
|---|---|---|---|---|
| elevated temperature: furnace at 750 to 800 C, hot pushrod | moderate injury | C | I | furnace's own guards; probe changes only below 50 C |
| explosion: stage 3 only, flammable gas through a new flange and bellows | serious injury | B | II | stage 3 waits for a person's approval of the SOP and RISK-501 to RISK-503 controls; helium leak check before gas |
| pressure: none (atmospheric, argon) | no injury | A | I | none |
| laser: Class 2 displacement sensor | slight injury | B | I | no direct viewing |

## Data and analysis

- Raw data: `data/<YYYY-MM-DD>_<stage>_<run>.csv` with a sidecar YAML (furnace, gas, set points).
- Analysis: `analyze.py` (to write): drift rate after each hold, force noise spectrum, temperature
  at the cell; force-depth curves at 25 C and 750 C on one plot.

## Results (after running)

**What we learned:** not run yet.
