# Run 11 on BYU's supercomputer (ORC): GPU production for the MLIP study

**Status (2026-12-11, first ORC session):**
- Setup and J0 ran (jobs 16288276 and 16289912); no production slice has been submitted.
- J0 passes with TF32 off, which every sbatch here now sets (`NVIDIA_TF32_OVERRIDE=0`). With TensorFlow's
  default TF32, DeepCNT-22 failed the energy check.
- Results, the sizing from J0 and the next session's steps are in [`results/README.md`](results/README.md).
- Every script here ran on the GitHub runner first, on the CPU and at small size. The LAMMPS input for J1
  ran both fresh and resumed from a restart file there. The runner numbers are in [`../results/`](../results/).
- [`BRIEF.md`](BRIEF.md) is what was posted to start the approval-gated ORC session (described in words on
  purpose).

## Why GPUs, and what each job answers

The runner can follow a 55-atom Fe particle for about 100 ps with DeepCNT-22, or 10 ps with a
foundation potential that has hydrogen. Catalyst deactivation needs carbon fed within a factor of 10 to
100 of Hedman et al.'s 0.5 C per ns, which means tens to hundreds of nanoseconds per trajectory. The gas
chemistry needs nanoseconds with hydrogen. One L40S does either in hours to days.

| Job | Script | Question (Q-S1 in [`../../plan.md`](../../plan.md)) | Potential |
|---|---|---|---|
| J0 smoke | [`smoke_gpu.sbatch`](smoke_gpu.sbatch) | does every candidate give the runner's energies and forces on the GPU, and how fast is each on the production systems? Its speeds replace the assumptions below | all six used here |
| J1 carbon supply | [`csupply.sbatch`](csupply.sbatch), [`in.csupply.lmp`](in.csupply.lmp), [`j1_runs.csv`](j1_runs.csv) | above what carbon feed rate per particle does carbon stop dissolving and start covering the particle, and how does that threshold move with temperature? | DeepCNT-22 (Fe-C, no H) |
| J1x cross-check | [`xsupply.sbatch`](xsupply.sbatch) | does a second potential give the same partition as DeepCNT-22 at the runner grid's condition (1 C per ps) and a 10 times slower feed? | ORB-v3-c-inf-MPA (the best carbon-on-iron values of the foundation potentials) and GRACE-2L-OMAT (the J2 pick: J1x also checks that J2's potential gives J1's partition without H) |
| J2 gas | [`fm_gas.sbatch`](fm_gas.sbatch) | what C2H4 and H2 do on Fe55 at 973 to 1173 K: decomposition, carbon delivered per ns, and whether H removes surface carbon | the picked foundation potential (H-capable) |
| J3 melting | [`melt.sbatch`](melt.sbatch) | is the particle solid, surface-melted or liquid at growth temperatures, with 0, 10 and 17 at% C? | DeepCNT-22 and the pick |
| J4 fine-tune (optional) | not written; see the fine-tuning plan in [`../README.md`](../README.md) | one potential with DeepCNT-22's carbon and a foundation model's hydrogen | MACE multihead fine-tuning |

## Sizing (L40S GPU-hours)

`orc_mlip.sh size [PICK]` prints this table. Before J0 it uses the assumptions in
[`size_jobs.py`](size_jobs.py). After J0 it uses J0's measured speeds (`throughput.json`), and the J1
packing that gave the most steps per GPU-second. Table as of 2026-12-11, before J0, with GRACE-2L-OMAT
as the J2 pick:

| job | what | array tasks | steps per run | time per step | hours per run | GPU-hours |
|---|---|---|---|---|---|---|
| j0 | smoke test, every candidate | 1 | 3 x 10^4 (LAMMPS) + 400 per potential | | at most 1.5 h | 1.5 |
| j1a | 8 runs (1000 to 1300 K, 2 seeds), k = 10 per ns, 4 per GPU | 2 | 4.0e+06 | 4.8 ms | 5.3 h | 11 |
| j1b | 8 runs, k = 2 per ns, 4 per GPU | 2 | 2.0e+07 | 4.8 ms | 26.4 h (2 x 24 h) | 53 |
| j1c | 4 runs (1100 and 1300 K, 2 seeds), k = 0.5 per ns (Hedman's rate), 4 per GPU | 1 | 8.0e+07 | 4.8 ms | 105.6 h (5 x 24 h) | 106 |
| j2 | 6 tasks (973, 1073, 1173 K x 2 seeds), 0.5 ns, GRACE-2L-OMAT | 6 | 6.7e+05 | 28 ms | 5.1 h | 31 |
| j3 | 3 DeepCNT-22 + 3 GRACE-2L-OMAT | 6 | 1.7e+05 | - | 1.9 / 1.3 h | 9 |
| j1x | 4 tasks (1100 and 1300 K, 1 and 0.1 C per ps), ORB-v3-c-inf-MPA through ASE | 4 | 3e4 / 3e5 | 17 ms | 0.1 / 1.4 h | 3 |
| j1x | the same with GRACE-2L-OMAT | 4 | 3e4 / 3e5 | 14 ms | 0.1 / 1.1 h | 3 |
| **total** | | | | | | **about 220** |

- **J1 assumptions:** 2.5 ms per step for one 65-atom DeePMD run on an L40S, scaled linearly to the
  run's mean size (95 atoms). Four runs share a card at 1.3 times the time per step each. A
  100-atom DeePMD step is mostly kernel-launch latency, so one run leaves the GPU mostly idle. J0
  measures 1, 2, 4 and 8 runs per card.
- **J2 depends on the pick:**
  - GRACE-2L-OMAT: 31 GPU-hours.
  - SevenNet-MF-ompa: below 1,000 atom-steps/s, so 306 GPU-hours. Cut it to 0.1 ns, or distill
    first (the fine-tuning plan).
- **Survey numbers behind the assumptions** ([`../literature/survey.md`](../literature/survey.md),
  section 4), in atom-steps/s on an L40S:
  - GRACE-1L: 1.5 x 10^4.
  - ORB v3: 8 x 10^3.
  - MatterSim and MACE: 6 to 8 x 10^3.
  - SevenNet-MF-ompa: below 10^3.
- **Measured on the runner's CPU:**
  - DeepCNT-22 in LAMMPS: 13 steps/s (65 atoms, one shared core).
  - DeepCNT-22 through ASE: 0.08 to 0.1 s per step.
- **j1c is the most expensive slice and the most useful one:**
  - It is the only rate within a factor of 10 of Hedman et al.'s 0.5 per ns.
  - Its runs continue from restart files, so it can go in 24-hour pieces on `standby`.
  - Order: j1a, then j1b, then j1c.

## Environments

[`setup_env.sh`](setup_env.sh) builds one conda environment per family on a login node: `mlip-deepmd`,
`mlip-orb`, `mlip-grace`, `mlip-sevenn` and `mlip-mace`, plus `mattersim` and `chgnet` on request. It
uses the package versions the runner benchmarked ([`../env/`](../env/)), with two exceptions:

- **torch 2.14.1 from the CUDA 12.6 index:**
  - torch 2.15.0, the runner's version, has CUDA wheels only for CUDA 13.2.
  - That is newer than the L40S nodes' 580 driver, which supports CUDA 13.0.
  - byu-vcl's GPU smoke test ran the cu126 build on these nodes.
- **DeePMD with deepmd-kit 3.2.1's own GPU extras:**
  - On ORC, pip resolved TensorFlow 2.21.0 (the runner's version) with the CUDA 12.9 libraries
    (2026-12-11).
  - `lammps[mpi]` 2025.7.22.2.0 and `mpich` 5.0.2.
  - deepmd-kit 3.2.1 needs LAMMPS 2025.7.22.2 exactly: the .4 build loads the plugin but stops with
    "All pair coeffs are not set" (found on the runner, 2026-12-11).
- **No TF32 on the GPU:** every sbatch sets `NVIDIA_TF32_OVERRIDE=0`.
  - DeepCNT-22 is a float32 TensorFlow model, and TensorFlow's default TF32 matrix products on the L40S
    moved its energy on the Fe55 + 20 C check structure by 6 meV/atom, and a force by 0.42 eV/Å.
  - With TF32 off it matches the runner within 0.0005 meV/atom and 0.0001 eV/Å, at the same speed.
  - GRACE turns TF32 off itself, and torch leaves it off by default.
- **The login node's own GPU is in Prohibited compute mode,** so [`prefetch_models.py`](prefetch_models.py)
  hides it for its CPU check.

J0's energy check is what shows these changes don't matter:
[`energy_check.py`](energy_check.py) against [`ref_energies.json`](ref_energies.json), the runner's
values on [`ref_structures.extxyz`](ref_structures.extxyz) (Fe54 with an octahedral C, Fe55 with 20 C,
Fe55 with 8 C2H4 and 6 H2). The tolerances are 10^-3 eV/atom and 0.05 eV/Å. Model weights download on
the login node ([`prefetch_models.py`](prefetch_models.py)), because compute nodes have no internet.
DeepCNT-22 comes from Zenodo and is checked against the runner's sha256 ([`fetch_models.sh`](fetch_models.sh)).

## How to run it

Everything goes through [`orc_mlip.sh`](orc_mlip.sh) on a login node, called over the gated session's
SSH connection as `ssh orc 'bash -lc "bash ~/autonomous-cnt-growth/simulation/mlip/orc/orc_mlip.sh <action>"'`.
Work stays in `~/cnt_hpc/mlip`, and the repo's partial clone is in `~/autonomous-cnt-growth`.

| Action | Where | What it does |
|---|---|---|
| `setup [FAMILY ...]` | login node, 30 to 60 min | clone or update to the branch tip (or `REF`), the environments, DeepCNT-22, every model's weights |
| `smoke` | one L40S, at most 1.5 h | J0; results in `~/cnt_hpc/mlip/smoke/<stamp>/` |
| `size [PICK]` | login node | the table above from J0's speeds |
| `submit j1a`, `j1b`, `j1c` | GPU array | a J1 set: PACK runs per card, resumed from restarts when resubmitted |
| `submit j2 PICK ENV`, `submit j3 PICK ENV` | GPU array | J2 and J3 with the picked potential and its environment |
| `submit j1x PICK ENV` | GPU array | J1x with a second potential (ORB-v3-c-inf-MPA in `orb`, then GRACE-2L-OMAT in `grace`; one job per potential) |
| `status` | login node | the queue, this work's jobs (`sacct`), each J1 run's progress and the quota |
| `pack smoke`, `j1`, `j2`, `j3` | login node | the small results as one tarball, home paths, the username and the user id scrubbed |
| `fetch smoke`, `j1`, `j2`, `j3` | **the runner** | pack over the connection, copy, unpack into `results/<what>/<stamp>/` |

`submit` is safe to repeat:

- A set with a job queued or running is not submitted again.
- A J1 run with `final.data` is skipped.
- An unfinished J1 run continues from its newest restart file.

No QOS is set, so ORC chooses; the L40S partition `m13l` admits `gpu`, `gstandby` and `standby`.

## Checks on what comes back

- **J0:**
  - `gpu.json` names an L40S.
  - Every `energy_<model>.json` says PASS.
  - Each `lammps_p<P>_c<n>.log` has a "Performance" line, no ERROR and 20 carbon atoms added.
  - `throughput.json` has every potential.
  - A FAIL in the energy check stops everything after J0 until it is explained. The tolerance allows
    for float32 potentials giving slightly different numbers on a GPU than on a CPU.
- **J1:**
  - Temperature holds the set point within 2 %, and the atom count rises by exactly NADD.
  - The first 20 carbon atoms at k = 10 per ns reproduce the runner's partition at 1 to 4 C per ps
    within the seed spread ([`../results/csupply_grid.md`](../results/csupply_grid.md)). On the runner
    at 1100 and 1300 K and 2 or 4 C per ps, 16 to 20 of the first 30 carbon atoms were dissolved and none
    were in networks of 5 or more.
  - A run whose particle leaves the deposition shell (center drift above 2 Å) is discarded.
- **J1x:** 60 carbon atoms added in each task. At 1 C per ps, set its partition (dissolved, C-C bonded,
  networks) beside the runner's DeepCNT-22 rows at the same temperature
  ([`../results/csupply_grid.md`](../results/csupply_grid.md)). A difference larger than the two seeds'
  spread there means the J1 numbers depend on the potential, and that goes in the report.
- **J2:**
  - C and H counts are conserved.
  - The census at 1 ps matches the runner's 10 ps run at the same temperature within the seed spread.
- **J3:**
  - The Lindemann index of the carbon-free particle crosses 0.1 within 100 K of the runner's estimate.
  - Carbon should lower the melting point. If it raises it, report that as a failure of the potential.

## Bring back

`orc_mlip.sh fetch <what>` unpacks into `results/<what>/<stamp>/` in this folder, with the commit,
`jobs.txt` (job ids, submit times and commits), the environment freezes and the Slurm logs. Review
it, then commit it on the thread's branch:

- **J0:** everything (JSON, logs, `throughput.json`, `sizing.json`).
- **J1:** per run, `summary.json`, `final.data`, the thermo lines of each `log.lammps`, and the tail of
  `lmp.out`. Trajectories only with `TRAJ=1` (about 1 MB per run); one per condition is enough for the
  video.
- **J1x, J2, J3:** the JSON per task. Frames only with `TRAJ=1`.

Public log rules (from [`../../orc/HANDOFF-orc.md`](../../orc/HANDOFF-orc.md) and `CLAUDE.md`):

- Report counts, job ids and tables only.
- Never print the ORC username, home paths or the numeric user id. `pack` scrubs them, and `fetch`
  warns if any is left.
- Ask before deleting files or cancelling jobs you didn't submit.

## Files

| File | What |
|---|---|
| [`orc_mlip.sh`](orc_mlip.sh) | the entry point (above) |
| [`setup_env.sh`](setup_env.sh), [`fetch_models.sh`](fetch_models.sh), [`prefetch_models.py`](prefetch_models.py) | environments, DeepCNT-22, weights |
| [`smoke_gpu.sbatch`](smoke_gpu.sbatch), [`energy_check.py`](energy_check.py), [`ref_structures.extxyz`](ref_structures.extxyz), [`ref_energies.json`](ref_energies.json) | J0 |
| [`csupply.sbatch`](csupply.sbatch), [`in.csupply.lmp`](in.csupply.lmp), [`make_data.py`](make_data.py), [`analyze_csupply.py`](analyze_csupply.py), [`j1_runs.csv`](j1_runs.csv) | J1 |
| [`fm_gas.sbatch`](fm_gas.sbatch), [`melt.sbatch`](melt.sbatch), [`xsupply.sbatch`](xsupply.sbatch) | J2, J3, J1x (they run `../md/gas.py`, `../md/melt.py` and `../md/csupply.py` with `DEVICE=cuda`) |
| [`size_jobs.py`](size_jobs.py) | the sizing table and J1's progress |
| [`BRIEF.md`](BRIEF.md) | what the gated ORC session runs, checks and brings back |
