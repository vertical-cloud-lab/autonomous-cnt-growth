# POC-704: Hand-off of a warm carrier

| | |
|---|---|
| Subsystem | robotics |
| Status | planned |
| Owner | to be named; plan drafted by Claude (issue 23), 2026-12-09 |
| Traces to | REQ-705, REQ-708, RISK-702 |

## Decision this de-risks

How cool the carrier must be before the growth system presents the tray, which sets the robot's
waiting time and the throughput (REQ-708). The limit protects the finger inserts, the gripper (UR12e
ambient 0 to 50 °C; Hand-E limits to confirm) and the forest.

## Question and hypothesis

- Question: how long does a quartz carrier take to fall from the growth temperature to 60 °C in the
  load lock under inert gas, and what insert temperature does a 10 s grip produce at 60, 100 and
  150 °C carrier temperature?
- Hypothesis: about 10 to 20 min to 60 °C in still argon (lumped estimate to be replaced by a
  measurement); PEEK inserts stay below 60 °C for a 10 s grip on a 100 °C carrier.

## Pass/fail criteria (set before running)

| Criterion | Limit | Source of the limit |
|---|---|---|
| Insert surface temperature after a 10 s grip | ≤ 60 °C | agent-proposed (PEEK well below its limit; gripper body stays cool) |
| Gripper body temperature after 20 grips at the tested carrier temperature | ≤ 40 °C | Hand-E operating range to confirm on Robotiq's datasheet |
| Cool-down time to the chosen pick temperature | ≤ 15 min | REQ-708 budget (agent-proposed) |

## Setup

- Equipment: Rob's existing tube furnace for heating a carrier (no flammable gas needed: inert gas
  or air only), a thermocouple reader, a borrowed gripper or the fingers alone on a fixture.
- Cost: under $300 (thermocouples, inserts). Time: 1 day.

## Method

1. Heat a carrier to 750 °C in inert gas, cool in the closed tube, log its temperature.
2. With a thermocouple in an insert, grip carriers at 60, 100 and 150 °C for 10 s; log insert and
   gripper body temperatures; 3 repeats each.

## Safety

| Hazard | Consequence | Probability | BYU level | Control |
|---|---|---|---|---|
| Hot surfaces (above 60 °C) | moderate injury (burn) | C | I | tongs and heat-resistant gloves; lab SOP approved by a person |
| Furnace at 750 °C | moderate injury | B | I | Rob's furnace SOP; no flammable gas in this test |

## Data and analysis

- Raw data: `data/YYYY-MM-DD_cooldown.csv`, `data/YYYY-MM-DD_grip.csv`.
- Analysis: cool-down curve with a fit; insert temperature vs. carrier temperature.

## Results (after running)

Not run.
