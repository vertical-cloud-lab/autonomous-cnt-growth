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
| Row G (mesoscale forest structure and compression) | Speed "~200 knode-steps/s per core measured" → "2.4 to 3.6 million node-steps/s per core with the tube ends declared (run 9; the first input flagged every node as an end)". Cost "12 forests ≈ 2,000 core-hours" → "phase 1 about 270 core-hours (up to about 1,100 if kinks slow it fourfold, as on the runner), phase 2 about 2,300 at the runner's speed and possibly ten times that (orc/mesocnt-forest/README.md, step 4)". Add to the validation column: "beam-theory checks V1 to V5 pass with run 9's LAMMPS patch; runner loading was rate-dominated; the 100 nm rate extrapolation held on a held-out case to 0.04 %; 200 nm tubes kink at slow rates and failed a prediction scaled from 100 nm (0.77 times), so each height is measured on its own". | Corrected speed, plan and status. |
| Q-S1 row, "needs" column | Append: "Run 9: height alone cannot separate a collective from a synchronous stop; areal mass at 13 % of the final areal mass per 10 s separates all six hypotheses." | Quantifies "in-situ mass for density". |
| ORC table near line 149 (mesoscale forest compression) | Smoke "9 tubes (459 nodes) ..., about 200 knode-steps/s per core" → "16 tubes (1,616 nodes), see orc/mesocnt-forest/smoke/smoke.json"; production → "phase 1: 11 rate-convergence tasks, two of them second seeds (about 270 core-hours); phase 2: 14 tasks at 200 nm (about 2,300 at the runner's speed; time set from phase 1)". | Matches the rebuilt folder. |

## Supercomputer hand-off (`simulation/orc/HANDOFF-orc.md`, shared)

Row "Mesoscale forest compression" (line 13): replace the production cell "12 array tasks" with
"phase 1: `--array=0-6,9-10 --time=12:00:00 --export=ALL,PHASE=1` and `--array=7-8 --time=24:00:00 --export=ALL,PHASE=1`; then phase 2: `--array=0-13
--export=ALL,PHASE=2,LOAD_NS=<from phase 1>`", the resources cell "32 cores, 24 GB, 12 h each" with
"32 cores, 32 GB; 12 h (phase 1); phase 2 set from phase 1's measured speed (6 h per task at the runner's
speed, up to four times that if kinks slow it)", the core-hours "about 2,000" with "about 270 + 2,300 at
the runner's speed", and what to bring back "each run's `press.txt`, `log.lammps`, the last frame of
`forest.lammpstrj`" with "each task's JSON and `*_relaxed.lammpstrj`, the Slurm `.out` files and
`sacct` lines (orc/mesocnt-forest/README.md)". Reason: the folder was rebuilt on the validated driver;
the old input had the tube-end bug and would have been rate-dominated.

## Decisions and risks (`decisions/decisions.csv`, `requirements/risks.csv`)

Proposed records, all `agent-proposed`, with the next free ids in the simulation (6xx) block when this
was written (other runs of the wave may propose the same ids; the integration pass renumbers):

| Id | Record | Supersedes | Evidence |
|---|---|---|---|
| DEC-608 | Termination models: fit height and areal mass jointly with the six hypotheses of `termination/models.py`; the stretched exponential stays the default for mass-type data (absorbance), and an abrupt stop (M1s) must be allowed for height data. Options: stretched exponential only (DEC-602); single lifetime; the six-model set. Why: Einarsson's curves are absorbance, which tracks areal mass, where M2 and M4 give the same stretched form (identity checked); the direct height curves of Vinten 2010 and Meshot 2020 stop abruptly (M1s ahead of the stretched form by ΔAICc 27 and 35 for Vinten and Meshot Fe). Traces to SQ-01, Q-S1. | DEC-602 | README 2.1 to 2.3, `out/termination/` |
| DEC-609 | Mesoscale forest compression: near-critical Langevin damping, a rate-convergence round (phase 1) before production with each height's series measured on its own (200 nm tubes came in at 0.77 times the L² prediction from 100 nm; 16-tube seed spread 5 to 45 %, so phase 1 repeats two tasks with a second seed), and the mean stress over 1 to 2 % strain reported beside the peak. Options: the plan's 10 ps damping and 6 to 8 ns loading; quasi-static minimization (stalls). Traces to SQ-04, Q-S2. | | `out/forest/rate_series.json` |
| DEC-610 | Drop waviness as a production-grid parameter until a builder holds it (binned harmonic rest angles or grown-in shapes). Why: `angle_style mesocnt` has no natural curvature (V5), so wavy tubes straighten in about a nanosecond at near-critical damping. | | `out/validation/validation.json` (V5) |
| DEC-611 | Run LAMMPS `mesocnt` only with run 9's three-hunk patch to `angle_mesocnt.cpp`. Why: stock bending forces are not the gradient of the energy near straight (cantilever 44 times too stiff, columns 5 to 7 times). | | `lammps-patch/`, V2 and V3 |
| RISK-403 (existing; add to its consequence) | "The fallback (weigh before and after growth) gives one mass per run, which M1s matches for any value through its free initial density, so it cannot separate a collective from a synchronous stop (run 9, README 2.3). A series of interrupted growths can, at 4 to 7 runs per curve (Li 2016)." | | README 2.2, 2.3 |
| RISK-601 | Project risk (simulation): mesoscale mechanics built on (10,10) single-wall tubes, small forests and rate-limited loading mislead the mechanical module's design. Likelihood medium, impact medium. Controls: phase 1 rate convergence; size and seed checks in phase 2; dimensionless comparison with measured forests; multiwall potential tables if they appear. | | README 4 and 6 |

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

## Work log entry (for `worklog.md`, newest at the top)

```markdown
## 2026-12-11: agent run 9 of the simulation wave ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48719933493))

- **Asked for:** mesoscale forest compression with LAMMPS `mesocnt`, the supercomputer production
  round, population and collective growth-termination models fitted to published curves, which in-situ
  measurements discriminate them, validation with uncertainty (PR 42, simulation wave hand-off).
- **Changed:** `simulation/mesoscale/` (new: termination models and fits, `mesocnt` validation, forest
  driver, rate test, analysis, animation, LAMMPS patch, digitized data, literature) and
  `simulation/orc/mesocnt-forest/` (rebuilt on the validated driver, two-phase plan, smoke case run).
- **Found:** three bugs in LAMMPS `angle_style mesocnt` (patched; stock 44 times too stiff in a
  cantilever); the old ORC input marked every node as a tube end; runner forest loading is
  rate-dominated; height alone cannot separate a collective from a synchronous stop, height plus areal
  mass separates all six hypotheses (48 of 48); absorbance growth curves track mass, not height; with the
  right punch, REQ-501's 1 N covers 20 of 22 measured as-grown forests; at the sweep's rate, forest stress
  scales linearly with tube density to 2 % strain and as n_A^1.2 at 10 % (seed spread 1 to 8 %); 200 nm
  tubes kink at slow rates and came in at 0.77 times a prediction scaled from 100 nm (written before
  the run), but second seeds moved 16-tube forests' mean stress by 5 to 45 % (the 100 nm one kinked
  where the first did not), so the test is inconclusive; phase 1 now measures each height on 256 tubes, with a second seed, and
  extends the 200 nm series.
- **Decided (working):** forests loaded by damped dynamics (minimizers stall on `mesocnt`); most of the
  sweep's slow, seed, size and temperature runs skipped for a rate test (two sweep and three rate-case
  second seeds run at the end, the slowest stopped for time); waviness dropped from the production grid
  (`agent-proposed`, HANDOFF.md).
- **Unsure / blocked:** Edison refused the key (403); ACS, AIP, RSC, Wiley and ScienceDirect full text
  blocked or behind a captcha (not solved); no quasi-static number for 200 nm tubes on a runner (an
  exact three-point fit gives about 0.013 MPa, untested).
- **Next:** Sterling hands `simulation/orc/mesocnt-forest/` phase 1 to a byu-vcl ORC run; Sterling and
  Rob decide the REQ-404 basis and the REQ-501/504 punch rule.
- **Time:** agent about 4.9 h (05:21 to about 10:15 UTC) on literature, validation, simulation and writing; person hands-on 0 h.
```
