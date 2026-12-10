# POC-501: Indent and compress forests Rob's group already grows

| | |
|---|---|
| Subsystem | mechanical testing |
| Status | planned |
| Owner | to be named by Rob (a student in his group, with Brian Jensen for the indentation); plan drafted by Claude, 2026-12-09 |
| Traces to | SQ-52, SQ-53, REQ-504, REQ-505, REQ-506, REQ-509, REQ-512, RISK-512, RISK-515 |

## Decision this de-risks

Whether the at-line station can be a custom microforce frame (stage, load cell, camera: a few
thousand dollars of parts) or needs a commercial nanoindenter (150 to 400 thousand dollars), and
whether un-infiltrated forests give a usable signal at all (debrief, 03:45: "testing might be tough
on un-infiltrated forests"). **Pass:** the custom frame goes into the design and the commercial
indenter stays an option line (qty 0). **Fail on resolution:** price the commercial fallback as the
at-line instrument. **Fail on un-infiltrated forests:** limit SQ-53 to infiltrated forests and say so.

## Question and hypothesis

- Question: does flat-punch compression of a 0.2 to 2 mm forest, at the force and displacement
  resolution of a 1 N load cell on a motorized stage, separate forests grown under different
  conditions better than the scatter between spots on one forest?
- Hypothesis: un-infiltrated forests of 10 to 100 kg/m3 buckle at 0.05 to 5 MPa
  (agent estimate, to check against review.md), so a 1 mm punch reads 0.04 to 4 N
  (calc/out/sizing.json); at 10 % strain that is at least 20 times the 1 N cell's noise
  (about 0.05 mN with a 24-bit bridge amplifier). Infiltrated forests need the 10 N cell and a
  0.25 mm punch.

## Pass/fail criteria (set before running)

| Criterion | Limit | Source of the limit |
|---|---|---|
| Force at 10 % strain over the noise floor, un-infiltrated forest, 1 mm punch | at least 20 times | agent-proposed |
| Scatter of the compressive modulus between 3 spots on one forest (coefficient of variation) | at most 15 % | agent-proposed |
| Difference in modulus between two growth conditions Rob expects to differ | at least 3 times the spot scatter | agent-proposed |
| Same spot reloaded after unloading: recovered height measurable | to 1 um (stage plus displacement sensor) | REQ-505 |
| Penetration profile with a 0.2 mm needle shows a top crust distinct from the bulk | crust resistance at least 2 times the bulk's | agent-proposed (crust reported in the literature, review.md) |

## Setup

- Equipment (existing first): forests grown in Rob's existing tube furnace (heights about 0.2, 0.5,
  1 and 2 mm; two growth conditions; some carbon-infiltrated); BYU's nanoindenter or microforce
  tester if one exists (commercial-survey.md, "BYU"); an optical microscope for spot positions;
  a sealed jar purged with dry nitrogen to carry fresh forests.
- Parts to get, only if no BYU instrument fits: the bench rig in `../README.md` (bom.csv lines
  M01, M02, M03, M04, M05, M11, M13 with `poc` in their notes).
- Estimated cost and time: no parts if a BYU instrument fits; otherwise about 4 to 6 thousand
  dollars of parts the at-line station reuses (bom.csv). About 3 days of a student's time.

## Method

1. Rob's group grows two batches under two conditions (for example two ethylene-to-hydrogen ratios)
   at 3 heights, on patterned catalyst squares (1.5 mm, as in the CAD) and on full chips.
2. Within 10 minutes of unloading, put half of each batch in the nitrogen jar; leave the rest in lab
   air for 24 h (REQ-512 asks whether that matters).
3. Flat-punch compression to 50 % strain at 1 um/s with a 1 mm punch on full chips and a 2 mm punch on
   the 1.5 mm squares (uniform compression); 3 spots per forest, spaced 3 punch diameters apart.
4. Repeat on one forest with the square punch, the 1 mm sphere and the 0.2 mm needle (full-depth
   penetration at 1 um/s: force against depth is the 'piercing' profile).
5. Cyclic: 100 cycles at 1 Hz between 5 % and 20 % strain on one spot per forest (REQ-506), and a
   small oscillation (1 um, 1 to 50 Hz) on a 10 % preload.
6. Film the sidewall at 30 frames/s with a side camera (REQ-509).
7. Infiltrated forests: the same with the 10 N cell and a 0.25 mm punch.

Repeats: 3 spots per forest, 2 forests per condition. Held constant: punch, rate, preload, temperature,
time from growth to test (logged).

## Safety

| Hazard (BYU checklist category) | Consequence | Probability (A–E) | BYU level (I/II/III) | Control |
|---|---|---|---|---|
| exposure: nanotubes shed by crushed forests and when cleaning the punch | moderate injury | C | I | test in a fume hood or ventilated enclosure; wet-wipe cleaning; nitrile gloves |
| crushing: stage pinch | slight injury | B | I | stage force under 50 N; hands clear during moves |
| laser: Class 2 displacement sensor | slight injury | B | I | no direct viewing; label |

No flammable gas, heat or robot motion in this test.

## Data and analysis

- Raw data: `data/<YYYY-MM-DD>_<forest>_<spot>.csv` (time, force, stage position, sensor position)
  with a sidecar YAML (forest id, growth recipe, height, time since growth, environment, punch).
- Analysis: `analyze.py` (to write): modulus from the loading slope between 2 % and 8 % strain,
  buckling onset stress, recovered height, energy dissipated per cycle, penetration profile; one
  plot per criterion.

## Results (after running)

**What we learned:** not run yet.
