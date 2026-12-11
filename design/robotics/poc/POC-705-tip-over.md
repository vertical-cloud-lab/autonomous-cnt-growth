# POC-705: Wheel loads and tip-over margin with heavy parts

| | |
|---|---|
| Subsystem | robotics |
| Status | planned (only if assembly tier 1 is funded) |
| Owner | to be named; plan drafted by Claude (issue 23), 2026-12-09 |
| Traces to | REQ-707, RISK-706 |

## Decision this de-risks

The payload and speed limits for moving instrument parts during assembly. The model's tip-over check
passes for carriers (10 mm margin at 0.3 g on the sample path, with the ER-FLEX reconstruction: tower and
arm at the robot's rear, 95 kg module whose center of mass is estimated 145 ± 36 mm behind the robot's
center) and for 12.5 kg at full reach standing still (28 mm toward the rear, the least), but fails for
12.5 kg at full reach with 0.3 g in every direction except forward (−104 mm rearward, −77 and −71 mm
sideways). The proposed REQ-707 limits (`out/checks.md`): with 2 kg, the TCP within 950 mm of the arm's
axis sideways and 570 mm toward the rear; with 12.5 kg, 490 mm sideways and in front of the arm's axis.
Those limits move by hundreds of millimeters within the module's center-of-mass uncertainty, which this
test pins down. The wheel and caster polygon is from DFKI's MiR250 model, casters swung inward.

## Question and hypothesis

- Question: what are the real wheel loads and the tip-over margin of the MC250 with 2, 5 and 12.5 kg
  at the arm's reach, standing and during a protective stop?
- Hypothesis: the model is conservative within 30 mm once MiR's wheel positions replace the assumed
  inset.

## Pass/fail criteria (set before running)

| Criterion | Limit | Source of the limit |
|---|---|---|
| Lightest wheel or caster load during a protective stop with the planned payloads | ≥ 10 % of its static load | agent-proposed |
| Model vs. measured margin | within 30 mm | agent-proposed |

## Setup

- Equipment: the delivered MC250, four floor scales (or load cells under the wheels), weights.
- Cost: scale rental or about $400. Time: 1 day.

## Method

1. Static: weights at 0.5, 1.0 and 1.3 m reach, sideways and forward; read wheel loads.
2. Protective stop from 25 % and 50 % speed with each weight; record the minimum wheel load.
3. Update `support_inset` in `../cad/model.py` from MiR's drawing and rerun the check.

## Safety

| Hazard | Consequence | Probability | BYU level | Control |
|---|---|---|---|---|
| Base tips during the test | serious injury | A | I | tether to a fixed point, people outside the fall zone, start with light weights |

## Data and analysis

- Raw data: `data/YYYY-MM-DD_wheel_loads.csv`.
- Analysis: margin vs. payload and reach, against the model.

## Results (after running)

Not run.
