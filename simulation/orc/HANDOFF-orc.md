# Hand-off: simulation jobs for BYU's supercomputer (ORC)

**Status (2026-12-11):** ready for Sterling to decide; nothing has run on ORC. The ReaxFF and mesocnt rows were updated from runs 8 and 9 of the simulation wave (PR 42); run 11's machine-learned-potential jobs are described in its own folder. This repo's workflow
has no ORC credentials. byu-vcl has a gated ORC workflow that only Sterling starts and approves
(described here in words on purpose; see the simulation skill, section 4). Every job below ran as
a smoke case on the GitHub runner first; its log is committed beside it.

## What to run, in order

| Job | Folder | Smoke case (run first) | Production | Request | Core-hours | Bring back |
|---|---|---|---|---|---|---|
| Closed-loop sweep | [`closed-loop-sweep/`](closed-loop-sweep/) | none needed (the runner ran 16 seeds) | 12 array tasks | 28 cores, 16 GB, 1 h each | about 100 at most | `out_sweep/*.json`, `*.png` |
| Mesoscale forest compression | [`mesocnt-forest/`](mesocnt-forest/) | `SMOKE=1`, array task 0, 30 min | phase 1: `--array=0-6,9-10 --time=12:00:00 --export=ALL,PHASE=1` and `--array=7-8 --time=24:00:00 --export=ALL,PHASE=1`; then phase 2: `--array=0-13 --export=ALL,PHASE=2,LOAD_NS=<from phase 1>` | 32 cores, 32 GB; 12 h (phase 1); phase 2 set from phase 1's measured speed (6 h per task at the runner's speed, up to four times that if kinks slow it) | about 270 + 2,300 at the runner's speed | each task's JSON and `*_relaxed.lammpstrj`, the Slurm `.out` files and `sacct` lines (`mesocnt-forest/README.md`) |
| ReaxFF, Fe particle in C2H4/H2 | [`reaxff-fe-ethylene/`](reaxff-fe-ethylene/) | `sbatch smoke.slurm` (30 min, 1 core) | 84 array tasks (`cases.csv`) | 1 core and 4 GB each (tasks 44-47: 4 cores, 8 GB), 16 h limit each | about 440 (300-560) | `runs/<tag>/{log.lammps,species.out,data.fe_c2h4.json,analysis/}` |

Total for the first round: about 3,100 core-hours (sweep about 100, mesocnt about 270 + 2,300, ReaxFF about 440); mesocnt's phase 2 could take up to ten times its estimate if kinks slow it, so set its time from phase 1.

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
- ReaxFF: the step-0 potential energy of the smoke case matches the runner's to 1e-6 relative;
  `species.out` conserves C and H; the mean Fe temperature is within 2 % of the set point; P1 at
  973/1073/1173 K reproduces the runner's first 60 ps (the window every runner run covers) within
  the seed spread.

## Public log rules

Report counts, job ids and tables. Never the ORC username or home paths. Ask before deleting files
or cancelling jobs you did not submit.
