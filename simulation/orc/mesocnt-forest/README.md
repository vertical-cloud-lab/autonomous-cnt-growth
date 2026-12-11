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
  tubes** (it clamps 1/sin θ at 1/0.001; a cantilever came out 43 times too stiff) and resets θ0 to
  180 radians after `read_restart`. [`build_lammps.sh`](build_lammps.sh) builds the same release with
  run 9's three-hunk patch, [`../../mesoscale/lammps-patch/`](../../mesoscale/lammps-patch/).
- `in.mesocnt`, `build_forest.py` and the old smoke log were removed (they are in the git history);
  [`job.slurm`](job.slurm) and [`run_smoke.sh`](run_smoke.sh) call the validated driver,
  [`../../mesoscale/mesocnt/forest.py`](../../mesoscale/mesocnt/forest.py), which builds the forest,
  writes the LAMMPS input, runs it and reduces the load-unload curve to a JSON record.
- Energy minimization is not used: `mesocnt` forces are not the exact gradient of its energy (the
  approximate-chain method), so line searches stall. Loading is damped dynamics at 10 K with rate
  checks (half and double speed) and an NVE energy-drift check.

## Steps (for whoever runs it; this repo has no ORC access)

1. `bash build_lammps.sh` on a compute node (about 15 min on 8 cores) after loading a compiler, CMake
   (3.20 or newer) and MPI with `module load` at pinned versions. It prints the potential file's
   SHA-256; it must match the value in the script.
2. Smoke: `sbatch --array=0 --time=00:30:00 --export=ALL,SMOKE=1 job.slurm`. Compare its JSON with
   [`smoke/smoke.json`](smoke/smoke.json) (runner): `E_max_tangent_MPa` and `peak_stress_MPa` within
   10 % (different MPI decomposition, same seed), `nve_check.drift_rel_ke_per_ns` of the same order,
   and `node_steps_per_s` per core at least half the runner's. Stop if any fails.
3. `sbatch --test-only job.slurm`, then `sbatch job.slurm` (tasks 0 to 39; give task 36 12 h and task
   39 24 h with `--time` on a separate submission).

| Item | Value |
|---|---|
| Partition | m12 (`--constraint zen3`), 32 tasks, 32 GB, 6 h per task |
| Tasks | 36 grid (pitch 100, 150, 200, 300 Å × waviness 20, 40, 80 Å × 3 seeds) + 4 checks (half and double rate, 300 K, 32 × 32 tubes) |
| Forest | 16 × 16 tubes, 1 µm tall (128,256 nodes), relaxed 1 ns, load-unload to 30 % strain over 20 ns each way |
| Estimate | about 2.2 h and 70 core-hours per task; about 3,100 core-hours in all (runner speed, 70 % parallel efficiency assumed) |
| Storage | JSON about 1 MB and relaxed frame about 8 MB per task (bring back, about 0.4 GB); trajectories about 160 MB per task on scratch (keep 30 days, don't bring back) |
| Software | Python 3 with numpy (no other packages); LAMMPS from `build_lammps.sh` |

## What to bring back, and the checks

Commit, in a later run, to `simulation/mesoscale/out/forest-orc/<date>/`: every task's JSON, the
`*_relaxed.lammpstrj` frames, the Slurm `.out` files, and `sacct -j <job> --format=JobID,Elapsed,MaxRSS,State`
(job ids and counts only; no user names or home paths). Then rerun
`python simulation/mesoscale/mesocnt/analyze_forest.py --out simulation/mesoscale/out/forest-orc/<date>`.

The round passes when:
- half and double rate change the maximum tangent modulus by less than 10 % (otherwise slow the loading and rerun);
- NVE drift stays below 1 % of the kinetic energy per ns;
- the 32 × 32 forest is within 10 % of the 16 × 16 one (otherwise the box is too small);
- the three seeds give a spread that the power-law fit of modulus against areal density reports as its uncertainty.

## Known limits (see `../../mesoscale/README.md`)

(10,10) single-wall tubes only (the one tabulated potential); real forests are 5 to 30 nm multiwall
tubes. Waviness amplitude over wavelength is 0.01 to 0.05 here, against about 0.1 to 0.2 in grown
forests, because curvature is capped below the kink radius and overlapping shapes are redrawn. Both
need new potential tables and a soft-start builder before the modulus can be compared with
measurements in absolute terms; the dimensionless comparison (bending span over tube spacing) is in
`../../mesoscale/out/forest/`.
