# POC-503: Forests on stainless foil: growth, four-point bending and reed resonance

| | |
|---|---|
| Subsystem | mechanical testing (with the growth child for the foil catalyst) |
| Status | planned |
| Owner | to be named by Rob; plan drafted by Claude, 2026-12-09 |
| Traces to | SQ-54, SQ-55, REQ-507, REQ-508, RISK-513, RISK-514 |

## Decision this de-risks

Whether to build Rob's foil-bending test (REQ-507) and the in-situ vibrating reed (REQ-508), and the
specimen format they need (foil thickness, barrier layer, catalyst patch position). Cost to reverse
is medium (a view port on the furnace, specimen tooling, a catalyst step on foil). **Pass:** keep both
and fix the specimen format. **Fail on growth:** foil specimens do not stand for silicon-grown
forests; keep bending for infiltrated forests only. **Fail on sensitivity:** drop bending for
un-infiltrated forests (RISK-513).

## Question and hypothesis

- Question: does bending a forest grown on 25 or 50 um stainless foil measure the forest's own
  stiffness, given that the foil's thickness tolerance alone changes a strip's stiffness by tens of
  percent?
- Hypothesis: a paired measurement (the same strip bare, then with its forest) cancels the foil's
  thickness tolerance; the forest's share is then above 1 % for in-plane moduli above about 0.05 MPa
  (0.5 mm forest on 25 um foil; calc/out/foil_bending_share.png) and very large after infiltration.
  A reed's first resonance (about 80 Hz for 25 um by 15 mm at 750 C) falls as forest mass is added
  and rises as infiltration stiffens it (calc/out/reed_resonance.png).

## Pass/fail criteria (set before running)

| Criterion | Limit | Source of the limit |
|---|---|---|
| Forest height on foil (with alumina barrier) vs a silicon chip in the same run | within 30 % | agent-proposed |
| Foil curl after growth and cooling, 20 mm strip | under 1 mm | agent-proposed (four-point fixture seating) |
| Paired bend stiffness, same bare strip re-seated 5 times (coefficient of variation) | under 1 % | agent-proposed; calc/sizing.py uses 1 % |
| Stiffness change from an infiltrated forest | at least 3 times the paired scatter | skill's example criterion |
| Un-infiltrated forest: in-plane modulus measured, or an upper bound below 0.05 MPa stated | either outcome recorded | agent-proposed |
| Reed resonance at room temperature, repeat readings | 1e-4 relative or better | REQ-508 (agent-proposed) |
| Reed frequency shift vs the shift predicted from the measured areal mass | within 20 % | agent-proposed (checks the model in sizing.py) |

## Setup

- Equipment (existing first): Rob's furnace and catalyst deposition (alumina barrier and iron film,
  as for silicon), BYU's SEM, a microbalance (areal mass), the bench rig (`../README.md`).
- Parts to get: foil (bom.csv M40, M41), bend rollers (M15), a printed or machined four-point fixture
  (span 15 mm, inner span 5 mm; the CAD's `bend_fixture`), a small piezo (M06) for reed excitation.
- Estimated cost and time: under 500 dollars beyond the bench rig; about one week.

## Method

1. Cut 25 and 50 um 304 foil into strips (5 mm by 25 mm) and reed blanks (4 mm by 20 mm) before growth,
   so nothing is cut after growth (RISK-505).
2. Measure every strip bare: thickness (micrometer, 5 points), mass, four-point stiffness (5 seatings);
   every reed: resonance and Q (tap or piezo; laser displacement sensor at 5 kHz or more).
3. Deposit barrier and catalyst through a shadow mask: on strips, the middle 5 mm only (the bend's
   contact points stay bare, REQ-507); on reeds, either near the root (stiffness) or near the tip
   (mass) (README, specimen prep).
4. Grow in Rob's furnace beside a silicon chip with the same catalyst; then infiltrate half of them.
5. Measure again: height, mass, SEM, four-point stiffness, reed resonance.
6. Optional, after POC-502 stage 1: one reed in the furnace at 750 C in argon, read through the tube
   wall, to see the gas damping and the signal through hot quartz.

Repeats: 5 strips per condition (bare-to-forest pairs), 3 reeds per patch position.

## Safety

| Hazard (BYU checklist category) | Consequence | Probability (A–E) | BYU level (I/II/III) | Control |
|---|---|---|---|---|
| cutting: foil edges | slight injury | C | I | cut before growth; gloves |
| exposure: forests on foil handled after growth | moderate injury | C | I | no cutting after growth; handle in a ventilated enclosure |
| fire, explosion: growth in Rob's furnace | serious injury | A | I | Rob's existing approved SOP for that furnace, unchanged |
| laser: Class 2 displacement sensor | slight injury | B | I | no direct viewing |

## Data and analysis

- Raw data: `data/<YYYY-MM-DD>_<strip-or-reed>_<state>.csv` with a sidecar YAML (foil lot, thickness,
  catalyst, growth recipe).
- Analysis: `analyze.py` (to write): paired stiffness change and the forest's in-plane modulus by the
  composite-beam relation in `../../calc/sizing.py` (same function, imported); reed shift against the
  prediction from measured areal mass.

## Results (after running)

**What we learned:** not run yet.
