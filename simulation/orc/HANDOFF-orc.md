# Hand-off: simulation jobs for BYU's supercomputer (ORC)

**Status (2026-12-09):** ready for Sterling to decide; nothing has run on ORC. This repo's workflow
has no ORC credentials. byu-vcl has a gated ORC workflow that only Sterling starts and approves
(described here in words on purpose; see the simulation skill, section 4). Every job below ran as
a smoke case on the GitHub runner first; its log is committed beside it.

## What to run, in order

| Job | Folder | Smoke case (run first) | Production | Request | Core-hours | Bring back |
|---|---|---|---|---|---|---|
| Closed-loop sweep | [`closed-loop-sweep/`](closed-loop-sweep/) | none needed (the runner ran 16 seeds) | 12 array tasks | 28 cores, 16 GB, 1 h each | about 100 at most | `out_sweep/*.json`, `*.png` |
| Mesoscale forest compression | [`mesocnt-forest/`](mesocnt-forest/) | `SMOKE=1`, array task 0, 30 min | 12 array tasks | 32 cores, 24 GB, 12 h each | about 2,000 | each run's `press.txt`, `log.lammps`, the last frame of `forest.lammpstrj` |
| ReaxFF, Fe particle in C2H4/H2 | [`reaxff-fe-ethylene/`](reaxff-fe-ethylene/) | `NSTEPS=2000`, array task 0, 30 min | 16 array tasks, **only after an Fe/C/H force field is chosen** | 32 cores, 16 GB, 24 h each | about 6,100 | `species.out`, `log.lammps`, trajectory every 50,000 steps |

Total for the first round: about 8,000 core-hours.

## Steps for whoever runs it

1. Check out this repo at the hand-off commit (the 7-character hash in the PR comment that hands
   it off), and note it in the run record.
2. Environment: a Python 3.12 venv with `numpy scipy scikit-learn matplotlib` for the sweep; for
   LAMMPS, either ORC's own module (`module spider lammps`; it needs the REAXFF, QEQ and MESONT
   packages) or the wheel the runner used (`pip install lammps==2025.7.22.4.0`, an unofficial
   build that needs an MPICH runtime: `module load mpich/<version>`). Record which.
3. `sinfo` to confirm the partitions (m9, m12 with `--constraint zen3`), then
   `sbatch --test-only job.slurm` for each job.
4. Smoke cases first; compare the `Performance` line and outputs with `smoke/log.smoke` here. Nodes
   differ from runners (glibc, Python build), so a mismatch stops the hand-off.
5. Production jobs one at a time. No QOS given means `normal`, which is not preempted; if
   `standby` is used, checkpoint and keep the time limit short.
6. Bring back the files listed above to `simulation/orc/<job>/results/<date>/` on a new branch,
   with a short README: commit, environment, job ids, wall time per task, and any failures.

## Checks on what comes back

- Closed-loop sweep: the 1.0-noise, fitted-cliff task must reproduce the runner's
  `simulation/growth-kinetics/out/closed_loop.json` medians within the seed-to-seed spread.
- Mesocnt: total energy drift during the relaxation under 1 % per ns with the thermostat off (add
  a 50 ps NVE check run); force on the plane is zero before contact; the run is repeated at half
  and double the compression rate, since a rate this high inflates the force.
- ReaxFF: temperature holds the set point; `species.out` conserves the C and H counts; the
  production force field reproduces its paper's test case (adsorption energy of C or C2H4 on Fe)
  before any production run.

## Public log rules

Report counts, job ids and tables. Never the ORC username or home paths. Ask before deleting files
or cancelling jobs you did not submit.
