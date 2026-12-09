# Work log: simulation

Newest at the top. Kept here rather than in the root `worklog.md` because nine sibling runs work in
parallel (DEC-SIM-006); merge at integration.

## 2026-12-09: agent run ([Actions run 48254354039](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48254354039))

- **Asked for:** task 6 of 10 from the issue 9 kickoff ([issue 22](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/22)):
  simulation plan with a feasibility study for BYU's supercomputer, how each model feeds the loop,
  and one small runnable model with an animation.
- **Changed:** `simulation/` only: `plan.md`; `growth-kinetics/` (data recovery, kinetics fits,
  sensor sizing, closed-loop benchmark, animation); `reactor/` (hand calculations); `orc/` (three
  job scripts with smoke tests and a hand-off note); `literature/` (manual references; Edison
  queries and script); this log and `decisions.csv`.
- **Found:**
  - 25 in-situ growth curves recovered exactly from the vector figure of arXiv:0708.1682v2
    (1,003 of the figure's 1,004 markers; the other is the legend symbol).
  - A spread of catalyst lifetimes beats one lifetime on 24 of 25 curves (k median 0.67).
  - Global model, leave-one-out: 35 % median error on an unseen recipe's final height.
  - Sensor needs ≤ 1 % noise and ≥ 10 samples per lifetime to measure k.
  - Lab-size tube reactors are laminar but buoyancy-dominated at the inlet.
  - LAMMPS's only Fe/C/H ReaxFF file is an Fe/O/water set.
  - ReaxFF costs about 12 katom-steps/s per core and mesocnt about 200 knode-steps/s per core,
    measured on the runner.
- **Decided (working):** DEC-SIM-001 to 006 (all agent-proposed). Tried and dropped: a global fit
  to all points at once (poor local minimum, optimum pressure falling with temperature) and a
  Gaussian ridge of lifetime in ln P (same direction problem); the closed-loop benchmark's first
  run used the highest single observation as the recommendation, replaced by the GP mean plus a
  best-tested score.
- **Unsure / blocked:**
  - Edison refused the repo's API key (403 at login), so no Edison job ran; Sterling needs to
    renew the key.
  - The chemistry the instrument will run is not decided (open question for Rob).
  - ORC allocation and charging are unknown.
  - The global model's cliff sharpness is poorly determined; the benchmark also ran with a
    softer cliff.
- **Next:** POC-S1 (in-situ height in an existing furnace) to test model A on the instrument's
  chemistry; refit on ethylene data; hand the ORC smoke cases to Sterling.
- **Time:** agent about 2 h on literature, data recovery, modeling, job scripts and writing;
  person hands-on 0 h.
