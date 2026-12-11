# Run 11 on ORC: what came back

One row per ORC session, newest last. Everything here is a check of the setup and its speeds. No
production run has been submitted yet, so there are no science results in this folder.

| date (UTC) | commit (`REF`) | jobs | J0 wall time | `gpu.json` | energy check | LAMMPS logs | `throughput.json` | slices submitted |
|---|---|---|---|---|---|---|---|---|
| 2026-12-11 | `3359f2a` | J0 **16288276**, TensorFlow's default (TF32 on) | 34 min 38 s | PASS: NVIDIA L40S, 46 GB, driver 580.196.11, `m13l`, QOS `gpu` | **FAIL:** DeepCNT-22 6.0 meV/atom and 0.42 eV/Å on Fe55 + 20 C; the other 8 PASS | PASS: 15 of 15 have a Performance line, no ERROR and 20 C added | PASS: DeepCNT-22 at 1, 2, 4 and 8 per card, and all 8 foundation potentials | none |
| 2026-12-11 | `3359f2a` | J0 **16289912**, TF32 off (`NVIDIA_TF32_OVERRIDE=0`), the first slices' three potentials only | 22 min 41 s | PASS (same node) | PASS: DeepCNT-22, ORB-v3-c-inf-MPA, GRACE-2L-OMAT | PASS: 15 of 15 | PASS: DeepCNT-22 at 1 to 8 per card; ORB-v3-c-inf-MPA and GRACE-2L-OMAT | none |

- **Where the files are:**
  - [`smoke/20261211T171112Z/`](smoke/20261211T171112Z/) is job 16288276, with `sizing.json` from TF32 on.
  - [`smoke/20261211T173904Z/`](smoke/20261211T173904Z/) is job 16289912, with `sizing.json` from TF32 off.
  - The folder names are the times `orc_mlip.sh pack` ran. J0's own stamp is in `smoke/stamp.txt`, and
    the commit is in `smoke/commit.txt`.
- **No slices were submitted.** The brief allowed the first slices only if J0 passed, and said to stop at
  the first failed check. Job 16289912 was run only to explain the failure (the README's rule: a FAIL
  "stops everything after J0 until it is explained").
- **Files left out:** both packs held eight `csupply_deepcnt-22_*.json` files. They are byte-identical
  copies of the runner's [`../../md/out/`](../../md/out/), which J0 copies into its work directory, so
  they were left out. The job scripts now drop those copies (below).

## Setup on the login node (15:01 to 16:03 UTC)

**Checkout and environments:**
- A blobless clone (none existed) and a detached checkout of `3359f2a`.
- `orc_mlip.sh setup` ran detached (`setsid nohup`, log in `~/cnt_hpc/mlip/logs/`), because 30 to 60 min
  is too close to the session's 60 min limit on one command.
- The five environments took 49 min:

| environment | versions |
|---|---|
| `mlip-deepmd` | deepmd-kit 3.2.1, LAMMPS 2025.7.22.2.0, TensorFlow 2.21.0 (CUDA 12.9 runtime and cuDNN 9.29 from pip) |
| `mlip-orb` | orb-models 0.7.0, torch 2.14.1+cu126 |
| `mlip-grace` | tensorpotential 0.6.2.2, TensorFlow 2.21.0 |
| `mlip-sevenn` | sevenn 0.13.0, torch 2.14.1+cu126 |
| `mlip-mace` | mace-torch 0.3.17, torch 2.14.1+cu126 |

**The check:**
- `deepcnt-22.pb: OK` (sha256).
- **First pass: 10 of 15 models loaded.**
  - DeepCNT-22, ORB-v3-c-inf-OMAT, ORB-v3-c-inf-MPA, GRACE-2L-OMAT and GRACE-2L-OAM failed with
    "CUDA-capable device(s) is/are busy or unavailable".
  - The login node has its own GPU (a T4) in **Prohibited** compute mode. TensorFlow and ORB's
    `torch.compile` open a CUDA context even for the CPU energy.
- **Second pass:** the same step for `deepmd orb grace` with the GPU hidden
  (`CUDA_VISIBLE_DEVICES= orc_mlip.sh setup deepmd orb grace`). All 15 models report "loaded", and the
  script ends with "setup done". [`../prefetch_models.py`](../prefetch_models.py) now hides the GPU itself.

## Energy check: J0 on the L40S against the runner's CPU values

For each potential: the largest energy difference over the check structures, in meV/atom, and the
largest force-component difference, in eV/Å. The tolerances are 1 meV/atom and 0.05 eV/Å. DeepCNT-22 has
no H, so it skips the C2H4 + H2 structure.

| potential | job 16288276 (TF32 on) | job 16289912 (TF32 off) |
|---|---|---|
| deepcnt-22 | **FAIL**: 6.0174 meV/atom, 0.42407 eV/Å (2 structures) | PASS: 0.0005 meV/atom, 0.00010 eV/Å (2 structures) |
| orb-v3-c-inf-mpa | PASS: 0.0003 meV/atom, 0.00002 eV/Å (3 structures) | PASS: 0.0002 meV/atom, 0.00001 eV/Å (3 structures) |
| orb-v3-c-inf-omat | PASS: 0.0005 meV/atom, 0.00001 eV/Å (3 structures) | not run |
| grace-2l-omat | PASS: 0.0000 meV/atom, 0.00000 eV/Å (3 structures) | PASS: 0.0000 meV/atom, 0.00000 eV/Å (3 structures) |
| grace-2l-oam | PASS: 0.0000 meV/atom, 0.00000 eV/Å (3 structures) | not run |
| 7net-mf-ompa-omat | PASS: 0.0008 meV/atom, 0.00001 eV/Å (3 structures) | not run |
| 7net-omni-mpa | PASS: 0.0008 meV/atom, 0.00001 eV/Å (3 structures) | not run |
| mace-matpes-pbe-0 | PASS: 0.0000 meV/atom, 0.00003 eV/Å (3 structures) | not run |
| mace-mpa-0-m | PASS: 0.0011 meV/atom, 0.00004 eV/Å (3 structures) | not run |

**Why DeepCNT-22 failed with TF32 on:**
- **The environment is right.** On the login node's CPU (GPU hidden), ORC's `mlip-deepmd` reproduces the
  runner's DeepCNT-22 values exactly: 0 difference in energy and forces on both structures.
- **DeepCNT-22 is a float32 TensorFlow graph.** All 22 of its matrix products (16 MatMul, 6
  BatchMatMulV2) are float32. The model is not compressed, and its cutoff is 5 Å.
- **TensorFlow turns TF32 on by default for float32 matrix products on these GPUs** (the L40S is an Ada
  GPU). deepmd-kit's TensorFlow path leaves that default alone, and the LAMMPS plugin uses the same
  runtime. tensorpotential (GRACE) turns TF32 off itself: its log says "TensorFloat-32 execution
  disabled". torch leaves TF32 off for matrix products by default. Those potentials match the runner
  within rounding.
- **The check structure is extreme for DeepCNT-22.** Fe55 + 20 C carries forces up to 147 eV/Å (RMS 36
  eV/Å), so 0.42 eV/Å is 0.3 % of the largest force. That size fits TF32's 10-bit mantissa.
- **Confirmed:** with `NVIDIA_TF32_OVERRIDE=0` (job 16289912), the GPU matches the runner within 0.0005
  meV/atom and 0.0001 eV/Å, at the same speed.
- **What TF32 would have meant for production:** force errors of about 1e-3 relative. That is far below
  DeepCNT-22's own force error on its test set (0.32 eV/Å), but it breaks the like-for-like check against
  the runner. Every sbatch here now sets `NVIDIA_TF32_OVERRIDE=0`. A J1 run continued from a restart has
  to keep the setting it started with.
- **The job's own verdict was wrong:** job 16288276 printed "J0: all steps passed" over DeepCNT-22's FAIL.
  The script only counted an energy check that did not run, not one that said FAIL. It now counts both.

## Speeds

**DeepCNT-22 in LAMMPS** (Fe55 with 20 C added over 20,000 steps of 2 fs, 1100 K, 75 atoms at the end):

| runs per card | steps/s each, TF32 on | total | steps/s each, TF32 off | total |
|---|---|---|---|---|
| 1 | 1079.8 | 1080 | 1112.8 | 1113 |
| 2 | 172.7 | 345 | 173.9 | 348 |
| 4 | 83.4 to 84.6 | 335 | 82.8 to 84.2 | 333 |
| 8 | 40.8 | 326 | 40.3 | 323 |

- **One run per card.** Sharing a card cuts the total by 3.1 to 3.4 times: separate processes time-slice
  the GPU (no MPS here).
- The assumption before J0 was 4 runs per card at 1.3 times the time per step each. That was wrong, and
  `orc_mlip.sh size` now picks 1 per card from J0.
- One run gets 1,080 to 1,113 steps/s, against the assumed 400. A J1 run at the mean size (95 atoms)
  takes 1.3 to 1.4 ms per step.

**Foundation potentials on the J2 system** (Fe55 + 30 C2H4 + 20 H2, 275 atoms, 400 steps of 0.75 fs,
through ASE on the GPU). The last block leaves out the first block's start-up (model load, compilation):

| potential | s per step (last block) | atom-steps/s | s per step with start-up | TF32 off (job 16289912), s per step |
|---|---|---|---|---|
| grace-2l-oam | 0.0130 | 21,230 | 0.0305 | not run |
| grace-2l-omat | 0.0130 | 21,092 | 0.0306 | 0.0130 |
| orb-v3-c-inf-omat | 0.0155 | 17,754 | 0.0670 | not run |
| orb-v3-c-inf-mpa | 0.0156 | 17,655 | 0.0702 | 0.0156 |
| mace-matpes-pbe-0 | 0.0207 | 13,292 | 0.0284 | not run |
| mace-mpa-0-m | 0.0213 | 12,908 | 0.0287 | not run |
| 7net-omni-mpa | 0.1007 | 2,732 | 0.1040 | not run |
| 7net-mf-ompa-omat | 0.1077 | 2,554 | 0.1075 | not run |

## Sizing from J0 (`orc_mlip.sh size grace-2l-omat`)

From job 16289912, the TF32-off J0. ORC's `smoke/latest` and `sizing.json` hold this one now:

| job | what | array tasks | steps per run | time per step | hours per run | GPU-hours |
|---|---|---|---|---|---|---|
| j1a | 8 runs, 1 per GPU | 8 | 4.0e+06 | 1.3 ms | 1.5 h | 12 |
| j1b | 8 runs, 1 per GPU | 8 | 2.0e+07 | 1.3 ms | 7.3 h | 58 |
| j1c | 4 runs, 1 per GPU | 4 | 8.0e+07 | 1.3 ms | 29.2 h (2 x 24 h) | 117 |
| j2 | 6 tasks, grace-2l-omat | 6 | 6.7e+05 | 13 ms | 2.4 h | 14 |
| j3 | 3 DeepCNT-22 + 3 pick | 6 | 1.7e+05 | - | 1.9 / 0.3 h | 6 |
| j1x | 4 tasks, orb-v3-c-inf-mpa | 4 | 3e4 / 3e5 | 8 ms | 0.1 / 0.6 h | 1 |
| j1x | 4 tasks, grace-2l-omat | 4 | 3e4 / 3e5 | 7 ms | 0.1 / 0.5 h | 1 |
| total | | | | | | 210 |

- **With TF32 on** (job 16288276) the table is the same except j1b, 60 GPU-hours (7.5 h per run); j1c,
  120 (30.1 h per run); and the total, 216.
- **The brief's limits for the first slices:** J1a 12 against 25, J3 6 against 20, and J1x 1 and 1
  against 10 each. All are within, but nothing was submitted, because J0 as briefed did not pass.
- **J3's DeepCNT-22 rows** (1.9 h per task) are still the assumption of 25 steps/s through ASE. J0 doesn't
  time that path.
- **j1c** runs 29 h, so each run continues from its restart file in a second 24 h piece
  (`submit j1c` again).

## Changes to the scripts after this session

Verified by the two J0 runs and the second setup pass:
- [`../prefetch_models.py`](../prefetch_models.py) hides every GPU, because the check runs on the
  login node's CPU.
- Every sbatch sets `NVIDIA_TF32_OVERRIDE=${NVIDIA_TF32_OVERRIDE:-0}`.
- [`../smoke_gpu.sbatch`](../smoke_gpu.sbatch) fails the energy step on a FAIL, not only when the check
  does not run.
- J0, J1x, J2 and J3 now delete the copied `md_src/out` before they run, so `pack` brings back only the
  job's own files.
- [`../README.md`](../README.md) and [`../setup_env.sh`](../setup_env.sh) give the TensorFlow version
  pip resolved on ORC: 2.21.0, not 2.18.1.

## Next ORC session

1. `ssh -O check orc`.
2. Update the checkout to the new `REF`
   (`REF=$(git log -1 --format=%H origin/claude/simulation-wave -- simulation/mlip/orc)`) with
   `REF=$REF orc_mlip.sh setup`.
   - The environments exist, so this takes minutes.
   - Expect 15 "loaded" lines and "setup done" without hiding the GPU by hand. That is what this session
     got at `dc70f5e` (17:44 to 17:49 UTC), and ORC's checkout was left at the newest `REF`.
3. Optional, about 35 min on one L40S: a full `orc_mlip.sh smoke` with the fixed scripts, to put all nine
   energy checks with TF32 off on record. The first slices don't need it: job 16289912 checked the three
   potentials they use.
4. `orc_mlip.sh size grace-2l-omat`, then the first slices, about 20 GPU-hours:
   - `submit j1a`: 8 array tasks of one run each, about 1.5 h.
   - `submit j3 grace-2l-omat grace`
   - `submit j1x orb-v3-c-inf-mpa orb`
   - `submit j1x grace-2l-omat grace`
5. A later session brings them back with `fetch j1`, `fetch j3` and `fetch j1x`.
   j1b, j1c and j2 still wait for Sterling's go-ahead on the table above.

**A note for J2 (not a first slice):** `fm_gas.sbatch` deletes its task's `md_src` at the start, so a J2
task resubmitted after hitting its time limit would delete what it wrote before (`gas.py` doesn't resume).
Set `PS` so a task fits `TIME` (2.4 h for 500 ps from the table).
