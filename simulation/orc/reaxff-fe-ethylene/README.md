# ReaxFF on BYU's supercomputer: an Fe particle in C2H4/H2 (run 8)

Ready to submit; nothing has run on ORC. This repo's workflow can't reach BYU's supercomputer yet.
Sterling hands this folder to the approval-gated ORC session (described in words on purpose; see
`CLAUDE.md`). The physics, the force-field choice and its limits are in
[`../../md/README.md`](../../md/README.md).

## What it runs

`cases.csv` (written by `make_cases.py`) has 84 tasks. Each is one LAMMPS run of 1 ns after a 5 ps
particle equilibration, with the Islam et al. 2016 C/H/Fe force field. The time step is 0.25 fs,
with QEq at 1e-6. The Fe atoms are held by a Langevin bath, which stands in for the support, and the
C and H by a Nosé-Hoover thermostat.

| Set | Tasks | What | Why |
|---|---|---|---|
| P1 | 0-39 | 973, 1023, 1073, 1123 and 1173 K x 8 seeds; Fe65 in 28 C2H4 + 20 H2 (34 Å box) | Arrhenius slopes of C-H scission and H2 release, and the first C-C scission and dissolution events, which the runner's 60 to 100 ps runs do not reach |
| P2 | 40-47 | particle radius 7.5 and 9.5 Å (Fe~169, Fe~331) at 1023 K x 4 seeds; gas at the same density, molecules in proportion to the surface | size dependence of uptake and carbide formation |
| P3 | 48-63 | at 1023 K: C2H4 x0.5 and x2, H2 x0 and x3, 4 seeds each | poisoning against carbon supply, and the effect of hydrogen |
| P4 | 64-83 | 973 to 1173 K (50 K steps) x 4 seeds; 20 bare C adatoms on Fe65, no gas (30 Å box) | carbon dissolution and carbide formation against temperature, from the state after full dehydrogenation (the runner's set D, 40 ps, extended to 1 ns) |

1023 K is BYU's growth temperature (750 C).

## What it needs

- **Account:** an ORC account in a group with CPU hours. No GPU is needed.
- **Software:** LAMMPS with the REAXFF and QEQ packages. Use ORC's module if it has them
  (`module spider lammps`). Otherwise use the runner's wheel in a Python 3.12 venv:
  `pip install lammps==2025.7.22.4.0 numpy scipy ase` with `module load mpich`. Record which one was
  used. Also needs numpy and scipy for `analyze.py`, `curl` and `sha256sum`.
- **Core-hours:** about 440 for the 84 tasks (300 to 560), plus 1 for the smoke case. One runner core
  (Intel Xeon 6973P-C) ran the 273-atom case at 50 to 90 katom-steps/s, busy to idle, so 1 ns is 3.4
  to 6.3 core-hours. Cost grows with the atom count: 189 to 495 atoms on one core, and 857 atoms (the
  9.5 Å particle) on 4 MPI ranks. Per group, at 5 core-hours per ns for 273 atoms: P1 200, P2 120
  (R 7.5 Å 36, R 9.5 Å 84 at 75 % parallel efficiency), P3 89, P4 31 (85 atoms). Each task asks for 16 h of wall
  time, because the largest one-core tasks (R 7.5 Å, 495 atoms; C2H4 x2, 441 atoms) need up to 11 h.
- **Memory:** 4 GB per single-core task, 8 GB for the 4-rank tasks.
- **Storage:** about 25 MB per task with frames every 1 ps (60 MB for the largest particle), under 2 GB in total.
  Bring back about 2 MB per task.
- **Partition:** `m12` with `--constraint=zen3` (byu-vcl's first ORC run, 2026-12-06). No QOS.

## Steps

1. Check out this repo at the hand-off commit and note the hash.
2. `bash ../../md/ffields/fetch_ffields.sh "$PWD/ffields"` (pinned commit, SHA-256 checked).
3. `sbatch smoke.slurm`. Compare `smoke_orc/` with the runner's `smoke/`:
   - the step-0 potential energy must agree to 1e-6 relative;
   - the "Performance" line, per core;
   - `species.out` keeps 56 C and 152 H;
   - the mean Fe temperature is near 1073 K.
   A mismatch in the energy means a different force field or LAMMPS build. Stop and report it.
4. `sinfo`, then `sbatch --test-only job.slurm`.
5. `sbatch job.slurm` (tasks 0-43 and 48-83, one core each), then
   `sbatch --array=44-47 --ntasks=4 --mem=8G job.slurm`.
6. Bring back, for each task, `runs/<tag>/{log.lammps,species.out,data.fe_c2h4.json,analysis/}` to
   `simulation/orc/reaxff-fe-ethylene/results/<date>/` on a new branch, with a short README: commit,
   environment, job ids, wall time per task, failures. Then summarize over the full 1 ns:
   `python collect_results.py --runs results/<date> --out ../../md/runner/out-orc` and
   `python ../../md/runner/summarize.py --out ../../md/runner/out-orc --twin 1000` (P1 is the
   temperature series; P2 and P3 are compared at 1023 K).

## Checks on what comes back

- Every `species.out` conserves C and H: 56 C and 152 H in the base case.
- The mean Fe temperature is within 2 % of the set point (`metrics.json`, `T_Fe_mean_K`).
- The P1 runs at 973, 1073 and 1173 K reproduce the runner's first 100 ps (`simulation/md/runner/out/`)
  within the seed-to-seed spread.
- Report Arrhenius slopes as ranges (bootstrap over seeds), never as absolute rates. The gas is near
  100 bar.

## Public log rules

Report counts, job ids and tables. Never write the ORC username, home paths or the numeric user ID.
Ask before deleting files or cancelling jobs you did not submit.

## Files

| File | What |
|---|---|
| `build_system.py` | Fe particle (bcc sphere, a = 2.850 Å) in C2H4 and H2, LAMMPS data file plus a json of the counts and partial pressures |
| `in.reaxff` | the LAMMPS input (stage 1: bare particle; stage 2: gas released), shared with the runner's production |
| `make_cases.py`, `cases.csv` | the 84 tasks |
| `job.slurm` | the array job, one task per line of `cases.csv` |
| `run_smoke.sh`, `smoke.slurm`, `smoke/` | smoke case and the runner's reference output |
| `collect_results.py` | copies each task's analysis into the layout `simulation/md/runner/summarize.py` reads, with a `done.json` per task |
