# POC-706: Assembly tier 1 demonstrations

| | |
|---|---|
| Subsystem | robotics |
| Status | planned (only if tier 1 is funded) |
| Owner | to be named; plan drafted by Claude (issue 23), 2026-12-09 |
| Traces to | REQ-713 |

## Decision this de-risks

Whether to buy the tool changer and screwdriver (BOM R13, R14: $9,500 to $18,000) for autonomous
assembly of the instrument, or stay at tier 0 (kitting and step photos).

## Question and hypothesis

- Question: can the arm fasten the instrument's non-safety screws (M3 to M6 into tapped aluminum and
  T-nuts in extrusion) and carry a helium-leak sniffer along a list of fittings well enough to save a
  person's time?
- Hypothesis: 95 % of M4 to M6 screws into tapped holes seat to torque without help; extrusion T-nuts
  need a jig; the sniffer survey covers 20 fittings in under 10 min.

## Pass/fail criteria (set before running)

| Criterion | Limit | Source of the limit |
|---|---|---|
| Screws seated to torque without help (tapped holes, 50 screws) | ≥ 95 % | agent-proposed |
| Sniffer tip held within 5 mm of each listed fitting | 20 of 20 | agent-proposed |
| Each step photographed and filed in the build record | 100 % | provenance skill |

## Setup

- Equipment: borrowed screwdriver end effector (distributor demo) or a loaner; a sample panel from
  the frame design; the growth task's helium leak detector if it buys one.
- Time: 2 days.

## Method

1. 50 screws into a tapped plate from a kitting tray; record torque curves.
2. 20 T-nut screws in extrusion with and without a jig.
3. Sniffer survey of a mock gas panel with 20 fittings; log the path and dwell times.

## Safety

| Hazard | Consequence | Probability | BYU level | Control |
|---|---|---|---|---|
| Robot motion with a tool | moderate injury | C | I | reduced speed; nobody in the work zone |
| Helium: none (inert, small amounts) | none | A | I | ventilated room |

Gas-line make-up, wiring and interlocks are never robot work (people do them and sign them off).

## Data and analysis

- Raw data: `data/YYYY-MM-DD_screws.csv`, `data/YYYY-MM-DD_sniffer.csv`, photos.

## Results (after running)

Not run.
