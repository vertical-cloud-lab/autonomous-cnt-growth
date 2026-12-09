# POC-705: Wheel loads and tip-over margin with heavy parts

| | |
|---|---|
| Subsystem | robotics |
| Status | planned (only if assembly tier 1 is funded) |
| Owner | to be named; plan drafted by Claude (issue 23), 2026-12-09 |
| Traces to | REQ-707, RISK-706 |

## Decision this de-risks

The payload and speed limits for moving instrument parts during assembly. The model's tip-over check
passes for carriers (40 mm margin at 0.3 g) and for 12.5 kg at full reach standing still (52 mm), but
fails for 12.5 kg at full reach with 0.3 g (−79 mm). The wheel polygon in the model is assumed (60 mm
inset from the footprint).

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
