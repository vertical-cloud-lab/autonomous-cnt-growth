# POC-701: Reach and clearance at the station mock-ups

| | |
|---|---|
| Subsystem | robotics |
| Status | planned (digital twin passed; physical spot check not run) |
| Owner | to be named; plan drafted by Claude (issue 23), 2026-12-09 |
| Traces to | REQ-703, REQ-704 |

## Decision this de-risks

Arm model (UR12e-1300 vs. UR7e-920) and the interface numbers given to the other tasks (tray 150 mm
out of the enclosure face, balance shield opening, test door and stage depth). The model's reach,
interference and keep-out checks pass for the UR12e; the UR7e fails at the hotel (shoulder-to-wrist
807 to 828 mm against a 776 mm limit). The simulation stands in for most of this because its inputs are
UR's own kinematics and meshes, with no fitted parameters. The physical check covers what the model
assumes: gripper and camera envelopes, cable dress and the teach pendant's view of the work.

## Question and hypothesis

- Question: does a UR12e on a 840 mm top reach every mocked-up hand-off with the gripper vertical,
  with the clearances the model predicts?
- Hypothesis: yes, with the smallest clearance at the balance shield (camera about 15 mm from the
  wall in the model) and 22 mm from the growth enclosure face.

## Pass/fail criteria (set before running)

| Criterion | Limit | Source of the limit |
|---|---|---|
| Every hand-off reached in the planned orientation | all | REQ-703 |
| Smallest measured clearance (feeler gauge or video) | ≥ 5 mm, and within 5 mm of the model's value | agent-proposed |
| No part beyond the enclosure face plane | 0 crossings | REQ-704 |

## Setup

- Equipment: a borrowed UR e-Series arm on a table at 840 mm (or the delivered MC250); cardboard or
  printed mock-ups of the tray, balance shield and test door, from the STEP files in `../out/parts/`
  and the placeholder dimensions in `../cad/model.py`.
- Cost: under $200 of foam board and printing. Time: half a day.

## Method

1. Build the mock-ups at the model's positions relative to the arm base.
2. Run the IK solutions from `../out/ik.json` at 10 % speed; measure the smallest clearance at each.
3. Compare with `../out/checks.md`.

## Safety

| Hazard | Consequence | Probability | BYU level | Control |
|---|---|---|---|---|
| Robot motion: striking | moderate injury | B | I | 10 % speed, enabling device, nobody inside the reach envelope |

## Data and analysis

- Raw data: `data/YYYY-MM-DD_clearances.csv`, photos.
- Analysis: table of measured against modeled clearances.

## Results (after running)

Not run. Digital twin: pass at commit noted in `../out/checks.md`.
