# Mesoscale CNT forest compression on BYU's supercomputer (production round, run 9)

Flat-punch compression of (10,10) CNT forests with LAMMPS `pair_style`, `bond_style` and
`angle_style mesocnt` (MESONT package). The model, its validation and the runner-scale sweep are in
[`../../mesoscale/`](../../mesoscale/README.md); this folder only builds LAMMPS on the cluster and
runs the production array. Nothing here has run on ORC yet.

## What changed from the first version of this folder (run 9)

- **The old input flagged every interior node as a tube end.** `in.mesocnt` used
  `pair_coeff * * C_10_10.mesocnt 1`, which tells `mesocnt` that type 1 (every node) is a CNT end, and
  the top end was not a type of its own. With the ends declared correctly (types 2 and 3,
  `pair_coeff * * file 2 3`), `mesocnt` runs at 2.4 to 3.6 million node-steps/s per core on the runner,
  against about 0.17 million in the old smoke log, and the forces are those of continuous tubes.
- **Stock `angle_style mesocnt` (stable 30 Sep 2026) gives wrong bending forces on nearly straight
  tubes** (it clamps 1/sin θ at 1/0.001; a cantilever came out 44 times too stiff) and resets θ0 to
  180 radians after `read_restart`. [`build_lammps.sh`](build_lammps.sh) builds the same release with
  run 9's three-hunk patch, [`../../mesoscale/lammps-patch/`](../../mesoscale/lammps-patch/).
- `in.mesocnt`, `build_forest.py` and the old smoke log were removed (they are in the git history);
  [`job.slurm`](job.slurm) and [`run_smoke.sh`](run_smoke.sh) call the validated driver,
  [`../../mesoscale/mesocnt/forest.py`](../../mesoscale/mesocnt/forest.py), which builds the forest,
  writes the LAMMPS input, runs it and reduces the load-unload curve to a JSON record.
- Energy minimization is not used: `mesocnt` forces are not the exact gradient of its energy (the
  approximate-chain method), so line searches stall. Loading is damped dynamics at 10 K with rate
  checks (half and double speed) and an NVE energy-drift check.

## Why the plan has two phases

On the runner, the punch loading turned out to be rate-dominated
([`../../mesoscale/out/forest/rate_series.png`](../../mesoscale/out/forest/rate_series.png)). On one
4 × 4 forest, 200 nm tall, the peak stress was 1.67 MPa with 10 ps Langevin damping at 5 m/s, 0.80 MPa
with 600 ps damping and 0.24 MPa at a quarter of the speed. A 200 nm (10,10) tube's lowest bending mode
has a 7.7 ns period; 10 ps damping makes it relax in about 150 ns, so a 6 ns load never lets the tubes
bend out of the way. At near-critical damping (100 nm tubes, 150 ps), the mean stress over 1 to 2 %
strain comes within 4 % of its extrapolated quasi-static value (0.103 MPa) at 0.125 m/s (16 ns to 2 %),
and a 64 ns case held out of the fit matched the extrapolation to 0.04 % (0.7 % above quasi-static).
The peak is a poor measure at slow rates: the overshoot disappears and it becomes the stress at 2 %.
The 200 nm tubes kinked at every slow rate and did not follow the 100 nm curve scaled by height squared:
1.9 and 1.3 times above it at 1.25 and 0.31 m/s, then 0.77 times at 0.078 m/s, against a prediction
written before that run (0.027 MPa ± 10 %, measured 0.021). Second seeds then moved a 16-tube forest's
mean stress by 5 to 45 % (32 % for 100 nm at 16 ns, where only the second seed kinked), as much as the
miss, so the test was inconclusive at that size. So each height needs its own series on 256 tubes, with a second seed, and the 200 nm one was not converged at 0.078 m/s (51 ns to 2 %): an exact
fit through its three slowest cases puts the quasi-static mean near 0.013 MPa and a 10 % excess near
0.012 m/s, with no case held out to test it. The old plan (1 µm forests, 20 ns per load) would have been rate-dominated, so phase 1 measures the convergence on
the production forest size before phase 2 spends the bulk of the hours.

Phase 1 loads to 2.5 % strain and does not unload, at the same punch speeds as the first version of this
plan (which loaded to 5 % and back): its measure is the mean stress over 1 to 2 %, and the change cuts
the cost of those seven tasks to about a quarter. That margin matters because kinks slowed the
runner's slowest 200 nm case from about 3 million to 0.8 million node-steps/s (4 × 4 forest, one core);
at that slowdown tasks 0 to 6, 9 and 10 still fit their 12 h limit. Two 8 × 8 tasks (7 and 8) extend the
200 nm series to 0.00625 m/s, four times slower than task 2, and repeat task 2's speed as a size check.
Tasks 9 and 10 repeat tasks 2 and 5 with a second seed, to measure the realization spread at 256 tubes.

## Steps (for whoever runs it; this repo has no ORC access)

1. `bash build_lammps.sh` on a compute node (about 15 min on 8 cores) after loading a compiler, CMake
   (3.20 or newer) and MPI with `module load` at pinned versions. It prints the potential file's
   SHA-256; it must match the value in the script.
2. Smoke: `sbatch --array=0 --time=00:30:00 --export=ALL,SMOKE=1 job.slurm`. Compare its JSON with
   [`smoke/smoke.json`](smoke/smoke.json) (runner): `peak_stress_MPa` within 10 % (different MPI
   decomposition, same seed), `nve_check.drift_rel_ke_per_ns` of the same order, and
   `node_steps_per_s` per core at least half the runner's. Stop if any fails. The runner's smoke run
   (2026-12-11, 1,616 nodes, 1 MPI rank, 114 s of LAMMPS wall time) gave a peak of 10.5 MPa, NVE drift
   0.19 % of the kinetic energy per ns, and 1.5 million node-steps/s with other LAMMPS jobs sharing the
   4 vCPUs; on a free core the same driver ran 2.4 to 3.6 million.
3. `sbatch --test-only job.slurm`, then phase 1: `sbatch --array=0-6,9-10 --time=12:00:00 --export=ALL,PHASE=1 job.slurm`
   and `sbatch --array=7-8 --time=24:00:00 --export=ALL,PHASE=1 job.slurm`.
4. From phase 1, pick the slowest punch speed needed: the one at which the mean stress over 1 to 2 %
   strain changes by less than 5 % on a further fourfold slowdown (and say whether the peak converged).
   Phase 2 loads to 10 %, so its `LOAD_NS` is 4 times that task's phase 1 loading time (for example,
   task 1's 50 ns to 2.5 % gives 200 ns to 10 %, the default). If the 20 fs timestep (task 6) matches
   task 1 within 5 % with NVE drift below 1 % of the kinetic energy per ns, add `--dt 0.020`. If the
   200 nm series has not converged by task 8, say so: a converged speed near 0.01 m/s would make
   phase 2's 10 % loads about 2,000 ns each and phase 2 about ten times the table's cost, so the
   options are 100 nm forests (converged at 0.125 m/s on the runner), 2.5 % strain, or a 20 fs step.
   Tasks 9 and 10 against 2 and 5 give the seed spread at 256 tubes; a convergence step smaller than it
   is not resolved, and phase 2's three seeds per pitch should be read against it.
5. Phase 2: `sbatch --array=0-13 --export=ALL,PHASE=2,LOAD_NS=<from step 4> job.slurm`. Set `--time` from
   phase 1's measured speed (the `Performance` line at the end of each task's `.out`), not from the
   table below: at the runner's kinked speed a 16 × 16 task at 200 ns to 10 % and back needs about 17 h
   instead of 4.3 h, and task 12 four times that.
6. A task cut by its time limit keeps its curve: Slurm signals the job 10 minutes early and
   [`job.slurm`](job.slurm) copies `h0.txt`, `load.txt`, `unload.txt`, `nve.txt` and `log.lammps` to
   `results/<date>/<tag>_work/` and prints the command that finishes it (`forest.py` with the task's
   arguments, `--work` that folder and `--analyze-only`; tested on the runner, where it reproduced a
   complete run's curve exactly). The mean over 1 to 2 % needs loading past 2 %.

| Item | Phase 1 | Phase 2 |
|---|---|---|
| Tasks | 11, loading only to 2.5 %: 200 nm in 12.5, 50, 200 ns (0.4, 0.1, 0.025 m/s); 100 nm in 3.125, 12.5, 50 ns (0.8, 0.2, 0.05 m/s); a 20 fs timestep check; 8 × 8 at 200 nm in 200 and 800 ns (0.025, 0.00625 m/s); tasks 2 and 5 again with a second seed | 14: pitch 100, 150, 200, 300 Å × 3 seeds at 200 nm, 10 % strain; 32 × 32 tubes; 300 K |
| Forest | 16 × 16 tubes (25,856 nodes at 200 nm), pitch 200 Å, near-critical damping (600 ps at 200 nm, 150 ps at 100 nm) | same, loading time from phase 1 (default 200 ns to 10 %, 0.1 m/s) |
| Estimate | about 270 core-hours (tasks 2 and 9 about 2.2 h each, task 8 about 3 h); about 1,100 if kinks slow it fourfold | about 2,300 core-hours at the runner's speed; set the time from phase 1 (step 5) |
| Partition | m12 (`--constraint zen3`), 32 tasks, 32 GB; 12 h (tasks 0 to 6, 9 and 10), 24 h (7 and 8) | same; time from phase 1's speed (step 5) |
| Storage | JSON about 1 MB and relaxed frame about 8 MB per task (bring back); trajectories about 160 MB per task on scratch (keep 30 days, don't bring back) | same |
| Software | Python 3 with numpy (no other packages); LAMMPS from `build_lammps.sh` | same |

Estimates use the runner speed (2.4 to 3.6 million node-steps/s per core) and 70 % parallel
efficiency at 32 ranks, about 67 million node-steps/s per task.

## What to bring back, and the checks

Commit, in a later run, to `simulation/mesoscale/out/forest-orc/<date>/`: every task's JSON, the
`*_relaxed.lammpstrj` frames, the Slurm `.out` files, and `sacct -j <job> --format=JobID,Elapsed,MaxRSS,State`
(job ids and counts only; no user names or home paths). Then rerun
`python simulation/mesoscale/mesocnt/analyze_forest.py --out simulation/mesoscale/out/forest-orc/<date>`.

Phase 2 passes when the 32 × 32 forest is within 10 % of the 16 × 16 one (otherwise the box is too
small), NVE drift stays below 1 % of the kinetic energy per ns, and the three seeds' spread is reported as
the uncertainty of the stress against areal density.

## Known limits (see `../../mesoscale/README.md`)

(10,10) single-wall tubes only (the one tabulated potential); real forests are 5 to 30 nm multiwall
tubes. Waviness amplitude over wavelength is at most 0.04 here, against about 0.1 to 0.2 in grown
forests, because curvature is capped below the kink radius and overlapping shapes are redrawn. Both
need new potential tables and a builder that holds waviness before the modulus can be compared with
measurements in absolute terms: `angle_style mesocnt` has no natural curvature, so a sparse forest's
built waviness straightens once the damping lets it (V5), and the waviness axis of the first plan was
dropped. Options: grow the forest in the simulation (tubes added at the base while interacting, as in
Maschmann's frame model), or give each angle its own rest angle (a harmonic angle style with binned
rest angles, losing mesocnt's kink model).
