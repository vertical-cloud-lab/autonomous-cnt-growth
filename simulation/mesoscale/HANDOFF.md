# Run 9 hand-off: changes outside this run's folders

Run 9 edited only `simulation/mesoscale/` and `simulation/orc/mesocnt-forest/`. These are the changes
it suggests elsewhere, for the integration pass. Each gives the target, the change and the reason;
none has been made.

## Requirements and questions (`requirements/`)

| Target | Change | Reason |
|---|---|---|
| `requirements.yaml`, REQ-404 `evidence` (value unchanged) | Add: "Run 9 (`simulation/mesoscale/README.md`, section 2.3): for SQ-01's termination hypotheses, mass noise up to about 13 % of the final areal mass per 10 s sample separates all six (about 390 µg on 1 cm² for a 1 mm, 0.03 g/cm³ forest in 40 min; about 13 µg for a 100 µm, 0.01 g/cm³ forest). Monte Carlo at 10 µg: 48 of 48 correct." | REQ-404 is the highest-risk requirement (RISK-403). Its 10 µg is about right for thin, sparse forests and has a margin of about 40 for millimeter forests. **Decision for Sterling and Rob:** keep 10 µg (thin forests in scope) or state it relative to the forest's areal mass, which lowers RISK-403. |
| `requirements.yaml`, REQ-401 `evidence` | Add: "Run 9: the hardest height-separable pair (supply-limited against anchored population decay) needs 17 µm at 1 Hz, or 2 µm every 15 s. Height alone cannot separate a collective stop from a synchronous one at any noise or rate (8 of 8 Monte Carlo runs misassigned)." | Margin of about 8 in noise and 15 in rate for SQ-01; and the reason in-situ mass (REQ-404) is needed, not just better height. |
| `requirements.yaml`, REQ-504 (and REQ-501 `evidence`) | Keep REQ-501's 0.1 mN to 1 N, and add to REQ-504 that the punch is chosen per forest: 1 or 2 mm for soft forests (moduli near 0.2 MPa), 0.1 to 0.5 mm for forests that buckle at 0.85 to 2.5 MPa. Add as evidence: "Run 9 (`out/forest/punch_coverage.csv`): for 20 of 22 measured as-grown forests 20 µm or taller, at least one REQ-504 punch keeps the smallest signal (force at 1 % strain or at buckling) at 1 mN or more and the largest force at 1 N or less. The exceptions are Misra 2011's densest floating-catalyst forest taken to 50 % strain (29.6 MPa: 1.45 N on the 0.25 mm punch)." | Run 9's punch table (`out/forest/punch_forces.csv`): buckling or plateau stresses of 0.85 to 2.5 MPa (6 forests) need 0.17 to 0.49 N on the 0.5 mm punch, 0.67 to 1.96 N on 1 mm and 2.7 to 7.9 N on 2 mm; moduli of 0.23 to 355 MPa (21 forests) give 0.018 mN at 1 % strain on the 0.1 mm punch for the softest (under the 0.1 mN floor) and 11 N on 2 mm for the stiffest. No single punch covers the range at 1 N; the set does. **Decision for Sterling and Rob:** a selection rule (above), or a second load cell of about 10 N for the 1 and 2 mm punches. |
| `questions.yaml`, SQ-01 | Note under the question (or its evidence field): "Run 9: discriminating the hypotheses needs height and areal mass on the same run (simulation/mesoscale/README.md, 2.3). Published in-situ absorbance curves (Einarsson, 25 of 25; Xiang 2007), which track areal mass, show the number of growing tubes falling with a spread of lifetimes, which M2 and M4 predict alike; direct height curves often stop abruptly (Vinten 2010, Meshot 2020); Li 2016's falling density needs fewer tubes, not slower ones." | Traceability from SQ-01 to evidence. |

## Simulation plan (`simulation/plan.md`)

| Target | Change | Reason |
|---|---|---|
| Table of models, row B (population or collective growth kinetics) | Status "**year 1**" → "**run 9 (done)**: `mesoscale/termination/`"; validated against "40 published curves; Li 2016 height and density of the same growths". | Model B now exists, fitted and tested. |
| Row G (mesoscale forest structure and compression) | Speed "~200 knode-steps/s per core measured" → "2.4 to 3.6 million node-steps/s per core with the tube ends declared (run 9; the first input flagged every node as an end)". Cost "12 forests ≈ 2,000 core-hours" → "phase 1 about 435, phase 2 about 2,300 core-hours (orc/mesocnt-forest/README.md)". Add to the validation column: "beam-theory checks V1 to V5 pass with run 9's LAMMPS patch; runner loading was rate-dominated". | Corrected speed, plan and status. |
| Q-S1 row, "needs" column | Append: "Run 9: height alone cannot separate a collective from a synchronous stop; areal mass at 13 % of the final areal mass per 10 s separates all six hypotheses." | Quantifies "in-situ mass for density". |
| ORC table near line 149 (mesoscale forest compression) | Smoke "9 tubes (459 nodes) ..., about 200 knode-steps/s per core" → "16 tubes (1,616 nodes), see orc/mesocnt-forest/smoke/smoke.json"; production → "phase 1: 7 rate-convergence tasks; phase 2: 14 tasks at 200 nm, about 2,700 core-hours together". | Matches the rebuilt folder. |

## Supercomputer hand-off (`simulation/orc/HANDOFF-orc.md`, shared)

Row "Mesoscale forest compression" (line 13): replace the production cell "12 array tasks" with
"phase 1: `--array=0-6 --time=12:00:00 --export=ALL,PHASE=1`; then phase 2: `--array=0-13
--export=ALL,PHASE=2,LOAD_NS=<from phase 1>`", the resources cell "32 cores, 24 GB, 12 h each" with
"32 cores, 32 GB; 12 h (phase 1), 6 h (phase 2; 24 h for task 12)", the core-hours "about 2,000" with
"about 435 + 2,300", and what to bring back "each run's `press.txt`, `log.lammps`, the last frame of
`forest.lammpstrj`" with "each task's JSON and `*_relaxed.lammpstrj`, the Slurm `.out` files and
`sacct` lines (orc/mesocnt-forest/README.md)". Reason: the folder was rebuilt on the validated driver;
the old input had the tube-end bug and would have been rate-dominated.

## Decisions and risks (`decisions/decisions.csv`, `requirements/risks.csv`)

Proposed records (next free ids in the simulation block):
- Decision: mesoscale forest compression runs at near-critical Langevin damping, after a rate-convergence
  round, and reports the mean stress over 1 to 2 % strain alongside the peak. Basis: `out/forest/rate_series.json`.
- Decision: drop waviness as a parameter of the `mesocnt` production grid until a builder holds it
  (V5: `angle_style mesocnt` has no natural curvature, so sparse forests straighten).
- Decision: run LAMMPS `mesocnt` only with run 9's patch (stock bending forces wrong near straight).
- Risk (project, simulation): mesoscale mechanics surrogates built on (10,10) tubes and rate-dominated
  or straightened forests mislead the design of the mechanical module. Mitigation: phase 1, the
  dimensionless comparison with measured forests, MWCNT potential tables. Likelihood medium, impact medium.

## In-situ subsystem (`design/in-situ/`, for its owner)

Consider an optical transmission channel (laser through the forest and a quartz substrate, photodiode
below) beside the telecentric height camera. Absorbance tracks the areal mass of thin forests (up to
roughly 0.1 mg/cm²; Einarsson 2008 reached absorbance 4 at about 30 µm of SWCNT film), which is where
REQ-404's 10 µg microbalance is marginal; together with height it gives the height and mass pair that
separates all six termination hypotheses (README section 2.3). It needs a transparent substrate and
optical access from below; the mass extinction must be calibrated against weighed forests.

## Overview (`docs/overview.md`, section 7a or the questions list)

Add one question for Sterling and Rob: "REQ-404's 10 µg in-situ mass noise is the highest-risk
requirement. Run 9 finds the termination question needs about 13 % of the forest's final areal mass per
10 s sample: about 390 µg on a 1 mm forest, 13 µg on a 100 µm sparse one. Which forests does the science
case need in-situ mass for?"

## Outreach (draft only)

`lammps-patch/README.md` ends with a draft upstream issue for the LAMMPS developers (angle_mesocnt
force prefactor, `read_restart` angle units, `single()`). If Sterling wants to send it, copy it to
`outreach/` for him; nothing was posted.

## Not changed, for the record

- `simulation/growth-kinetics/` (run 5) was read, not edited. Its stretched-exponential model A is
  M4's height curve; run 9's refit of Einarsson's curves gives a Weibull shape median of 0.60 (0.35 to
  0.85) against run 5's 0.67, because run 9 frees the onset time and profiles the noise.
- `simulation/orc/reaxff-fe-ethylene/` (run 8) untouched.
