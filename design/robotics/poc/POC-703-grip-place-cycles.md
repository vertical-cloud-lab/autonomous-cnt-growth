# POC-703: Grip and place the quartz carrier 200 times without a failure

| | |
|---|---|
| Subsystem | robotics |
| Status | planned |
| Owner | to be named; plan drafted by Claude (issue 23), 2026-12-09 |
| Traces to | SQ-71, REQ-701, REQ-710, RISK-704 |

## Decision this de-risks

The carrier, finger and pad interface that the growth, characterization and mechanical tasks build
their stations around (fused quartz 60 x 30 x 3 mm, two edge notches, 6 mm pads, V-inserts that reach
2 mm under the carrier).

## Question and hypothesis

- Question: does a Hand-E with V-insert fingers pick and place the notched carrier from pads and from
  a hotel pocket repeatedly, centering it, without chipping the quartz or disturbing a forest?
- Hypothesis: 200 of 200 succeed with ±2 mm initial misplacement; the carrier's final position
  repeats within 0.2 mm; no chips at 20 N grip force.

## Pass/fail criteria (set before running)

| Criterion | Limit | Source of the limit |
|---|---|---|
| Consecutive successful pick-and-place cycles | 200 of 200 | REQ-701 (agent-proposed) |
| Capture range (initial offset that still centers) | ≥ ±2 mm and ±2° | design value of the V-inserts (agent-proposed) |
| Final placement repeatability | ≤ 0.2 mm (3 sigma) on the pads | agent-proposed, inside REQ-702's 0.5 mm |
| Carrier damage after 200 cycles | no visible chip at 10x | agent-proposed |
| Forest disturbance (with a grown forest on a carrier) | no change in height map above the measurement noise | SQ-71 |
| Carrier code read rate | 200 of 200 | REQ-710 |

## Setup

- Equipment: any UR arm with a Hand-E (borrowed or demo); printed fingers first, machined later.
- Parts (`notes` = `poc`): 4 quartz carriers (R8), finger inserts in PEEK and alumina (R3), pads
  printed in the station's layout. About $600.
- Time: 2 days.

## Method

1. Pick from pads, place on pads, 50 cycles with a random ±2 mm offset added by the arm.
2. Same from and to a hotel pocket, 50 cycles.
3. 100 cycles alternating, at full speed.
4. Repeat 20 cycles with a forest-bearing carrier from Rob's existing furnace; image the forest
   before and after.

## Safety

| Hazard | Consequence | Probability | BYU level | Control |
|---|---|---|---|---|
| Robot motion | moderate injury | C | I | collaborative speed limits; area marked |
| CNT exposure from a dropped forest carrier | moderate injury | B | I | forest cycles inside a ventilated enclosure; wet-wipe cleanup |

## Data and analysis

- Raw data: `data/YYYY-MM-DD_cycles.csv` (cycle, offset in, final pose, grip width, force, code read).
- Analysis: success count, capture-range plot, repeatability.

## Results (after running)

Not run.
