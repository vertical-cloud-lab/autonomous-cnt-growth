# POC-702: Docking plus fiducial correction reaches 0.5 mm at the carrier

| | |
|---|---|
| Subsystem | robotics |
| Status | planned |
| Owner | to be named (a person runs it); plan drafted by Claude (issue 23), 2026-12-09 |
| Traces to | SQ-71, REQ-702, REQ-701, RISK-707, DEC-701 |

## Decision this de-risks

Whether the mobile base stays (DEC-701). The base, top module and charger cost about $30,000 to
$60,000 more than a fixed arm, and every station's layout assumes the base. If the correction can't
reach 0.5 mm, a pick or place fails at the 1.5 mm pocket clearance.

## Question and hypothesis

- Question: after a MiR250 docks to a VL-marker, does a wrist camera reading one 40 mm AprilTag at the
  station correct the arm's hand-off pose to within 0.5 mm and 0.5° of the station frame?
- Hypothesis: raw docking error is up to ±3 mm and ±0.5° (MiR's figure), which is 8 mm at the
  carrier at 600 mm reach; after correction the residual is under 0.3 mm (1 sigma) at the carrier.

## Pass/fail criteria (set before running)

| Criterion | Limit | Source of the limit |
|---|---|---|
| Carrier position error after correction, 30 dockings, two stations | 95th percentile ≤ 0.5 mm | REQ-702 (agent-proposed) |
| Carrier yaw error after correction | 95th percentile ≤ 0.5° | REQ-702 (agent-proposed) |
| Failed fiducial detections | 0 of 30 under normal lab lighting | agent-proposed |
| Time from docked to corrected pose | ≤ 5 s | REQ-708 budget (agent-proposed) |

## Setup

- Equipment (existing first): a MiR250 and any UR e-Series arm, borrowed (BYU lab, or the
  distributor demo in the quote draft); or a MiR base alone with the camera on a fixed post, which
  tests the docking repeatability part. A dial indicator or a second camera on a fixed stand gives
  the ground truth.
- Parts to get (`notes` = `poc`): RealSense D405 (BOM R4), printed camera bracket (R5), two
  fiducial plates (R6), two VL-markers (R7). About $500 without the robot.
- Estimated time: 1 day of setup and 1 day of runs.

## Method

1. Fix a "station" plate with a tag, a carrier pocket and a dial-indicator target on a bench.
2. Teach the hand-off once with the base docked (touch-off).
3. Drive away 3 m and back, dock, read the tag, correct, and move the TCP to the hand-off. Measure
   the TCP error against the target with the indicator (or the fixed camera). 30 cycles per station,
   two stations, at two lighting levels.
4. Record raw docking error (from the tag) and corrected error.

Held constant: floor, marker, tag size, camera exposure settings. Repeats: 30 per station.

## Safety

| Hazard (BYU checklist category) | Consequence | Probability (A–E) | BYU level (I/II/III) | Control |
|---|---|---|---|---|
| Robot motion: crushing, striking | moderate injury | C | I | reduced speed, operator with the enabling device outside the base's protective field, area marked |

A person approves the lab SOP before the run: (name, date, where recorded).

## Data and analysis

- Raw data: `data/YYYY-MM-DD_<station>_<run>.csv` (docking error from the tag, corrected TCP error,
  timestamps; metadata header with the commit and the camera settings).
- Analysis: `analyze.py` gives the error histograms and the 95th percentiles against the limits.

## Results (after running)

Not run.
