# Run 11 on ORC: what came back

One row per ORC session, newest last. The first session (2026-12-11) checked the setup and its speeds
(J0, the first table). The second (2026-12-12) submitted the production round `prod1` and brought back
what had finished: j1a, J3, J1x and the J1 check, in [`prod1/`](prod1/) (the second table, and
"Production round `prod1`" at the end).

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

**Production rounds:**

| date (UTC) | commit (`REF`) | campaign and jobs | J1 check of j1a | what came back |
|---|---|---|---|---|
| 2026-12-12 | `7820f96` | `prod1`: j1a **16307095**, j3 **16307096**, j1x **16307097** (ORB-v3-c-inf-MPA) and **16307104** (GRACE-2L-OMAT), j1check **16307105**, j1b **16307106**, j1c **16307107** then **16307108**, j2 **16307112** | **PASS** (job 16307105, 05:24 UTC): 8 of 8 runs finished with 135 atoms, mean temperature within 0.6 % of the set point, TF32 off, Fe center drift at most 0.23 Å | 5 bundles, 124.8 MB, 573 files: j1a's 8 runs, J3's 6 tasks, J1x's 8 tasks, the check and the campaign's logs. 185 small files are in [`prod1/files/`](prod1/files/). Copies: the session's Actions artifact `orc-data-01` and OneDrive; **not Box** (below). The table is [`prod1/DATA.md`](prod1/DATA.md). j1b, j1c and j2 were still running |
| 2026-12-14 | `7820f96` on ORC (unchanged); fetched from `4dd9957` on the runner | `prod1`, second fetch (issue 72's ORC session, run 49308360949): j1b **16307106** (8 of 8), j1c **16307107** then **16307108** (4 of 4), j2 **16307112** (6 of 6), all COMPLETED | j1b **PASS**, j1c **PASS** (`check_j1.py` on ORC: every run finished with 135 atoms, mean temperature within 0.4 % of the set point, TF32 off, Fe center drift at most 0.24 Å); J2: C 60, H 160 and Fe 55 in the first and last of 5,000 frames of all 6 runs (500 ps each) | 4 new bundles, 1.5 GB: j1b's 8 runs, j1c's 4 runs (both segments), j2's 6 tasks and the campaign's new files; 361 small files in the repo. The first session's 5 bundles copied again for their Box copy and an artifact copy to both keys. Every bundle: Actions artifact `orc-data-01` of run 49308360949 (9 bundles, 1.6 GB, to the ORC-data key and transcript key, `MANIFEST.csv.age` inside), Box (plain), OneDrive (plain; the first five keep their 2026-12-12 `.age` copies). Nothing is left on ORC to fetch. The upload pages' check needed a fix first (below) |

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

## Next ORC session (written 2026-12-11)

Superseded on 2026-12-11 (evening): Sterling approved all six jobs, about 210 GPU-hours, with full provenance
and data retention. The next session runs [`../BRIEF.md`](../BRIEF.md): setup at the new `REF`, `size`,
`submit production` (j1a, j3 and j1x now; j1b, j1c and j2 behind the automatic J1 check on j1a), the
optional full J0 with TF32 off, then `fetch prod1` for whatever has finished. The results of that round go
in `prod1/` here, with `MANIFEST.csv` and `DATA.md` ([`../README.md`](../README.md), "Bring back").

**The J2 note from this session is fixed:** a resubmitted J2, J3 or J1x task now moves its unfinished output
aside to `earlier-<UTC>/` in the run directory instead of deleting it, and every task keeps its frames and
JSON as it goes.

## Production round `prod1` (2026-12-12)

**Setup at `7820f96`** (02:17 to 02:26 UTC, run detached on the login node): the five environments exist,
`deepcnt-22.pb: OK`, 15 of 15 models "loaded", 12 model files hashed into `models/models.json`, and "setup
done".

**Size and submit:** `size grace-2l-omat` from `smoke/latest` (job 16289912) gave the 210 GPU-hours of
the sizing table above. `submit production grace-2l-omat grace` sent the nine jobs at 03:14 UTC, and
`scontrol` showed every dependency as intended: the check `afterany:16307095_*`; j1b, j1c and j2
`afterok:16307105`; j1c-2 `aftercorr:16307107_*`.

**J0 with TF32 off for all nine potentials: not run.** At 03:15 the `m13l` queue had 16 running and 118
pending jobs, and Slurm put j1a's start at 06:47 UTC, so the optional J0 was skipped, as the brief allows.
j1a in fact started at 03:19.

**What ran** (all on `m13l`, NVIDIA L40S, driver 580.196.11, commit `7820f96` with no local changes in
`simulation/mlip/`, `NVIDIA_TF32_OVERRIDE=0` in every GPU record):

| job | tasks | started (UTC) | wall time per task | sized from J0 |
|---|---|---|---|---|
| j1a, DeepCNT-22 in LAMMPS | 8 | 03:19 to 04:22 | 61.5 to 63.7 min (8.00 ns, 80 C added) | 1.5 h |
| j3, DeepCNT-22 | 3 | 04:22 to 04:26 | 5.8 to 6.6 min (0.002 s per step) | 1.9 h (assumed, not timed by J0) |
| j3, GRACE-2L-OMAT | 3 | 04:27 to 04:29 | 17.9 to 20.0 min | 0.3 h |
| j1x, ORB-v3-c-inf-MPA | 4 | 04:31 to 04:44 | 9.0 to 10.1 min at 1 C/ps; 65.7 to 67.0 min at 0.1 C/ps | 0.1 / 0.6 h |
| j1x, GRACE-2L-OMAT | 4 | 04:45 to 04:50 | 6.9 to 7.4 min at 1 C/ps; 42.2 to 42.8 min at 0.1 C/ps | 0.1 / 0.5 h |
| j1check (CPU, `m8`) | 1 | 05:24:49 | 2 s for the check itself; 67 s as a Slurm job | minutes |

At j1a's speed (about 1,060 steps/s per run, all costs included), a j1b run takes about 5.2 h and a j1c
run about 21 h, inside its first 24 h segment if the speed holds as the particle grows.

**The J1 check of j1a: PASS** ([`prod1/files/check/j1a/check_j1a.md`](prod1/files/check/j1a/check_j1a.md)):

| run | finished | atoms | mean T (K) | TF32 off | dissolved / networks at 20 C (runner) | Fe center drift (Å) |
|---|---|---|---|---|---|---|
| T1000_k10_s101 | yes | yes (135) | 1001.4 | yes | not compared | 0.201 |
| T1100_k10_s101 | yes | yes (135) | 1098.5 | yes | 12 / 0 (11 to 16 / 0) | 0.221 |
| T1200_k10_s101 | yes | yes (135) | 1198.8 | yes | not compared | 0.227 |
| T1300_k10_s101 | yes | yes (135) | 1293.3 | yes | 17 / 0 (11 to 15 / 0) | 0.222 |
| T1000_k10_s102 | yes | yes (135) | 1001.8 | yes | not compared | 0.202 |
| T1100_k10_s102 | yes | yes (135) | 1100.6 | yes | 14 / 0 (11 to 16 / 0) | 0.157 |
| T1200_k10_s102 | yes | yes (135) | 1199.4 | yes | not compared | 0.174 |
| T1300_k10_s102 | yes | yes (135) | 1300.4 | yes | 15 / 0 (11 to 15 / 0) | 0.167 |

T1300 seed 101 has 17 dissolved against the runner's 11 to 15. The check allows more dissolved carbon, not
less, so it passes.

**J1x against the runner's DeepCNT-22 rows** (the README's J1x check; partition at 60 C, one seed each;
the runner's rows are [`../../results/csupply_grid.md`](../../results/csupply_grid.md)):

| T (K) | feed (C/ps) | potential | dissolved | C-C bonded | in networks ≥5 C | first network at |
|---|---|---|---|---|---|---|
| 1100 | 1 | DeepCNT-22 (runner, seed 11) | 19 | 41 | 0 | none by 60 C |
| 1100 | 1 | GRACE-2L-OMAT | 16 | 43 | 5 | 53 C |
| 1100 | 1 | ORB-v3-c-inf-MPA | 11 | 49 | 28 | 41 C |
| 1300 | 1 | DeepCNT-22 (runner, seed 11) | 15 | 44 | 5 | 56 C |
| 1300 | 1 | GRACE-2L-OMAT | 19 | 40 | 8 | 41 C |
| 1300 | 1 | ORB-v3-c-inf-MPA | 11 | 49 | 21 | 52 C |
| 1100 | 0.1 | GRACE-2L-OMAT | 16 | 44 | 5 | 52 C |
| 1100 | 0.1 | ORB-v3-c-inf-MPA | 10 | 50 | 17 | 37 C |
| 1300 | 0.1 | GRACE-2L-OMAT | 12 | 48 | 5 | 39 C |
| 1300 | 0.1 | ORB-v3-c-inf-MPA | 7 | 53 | 6 | 40 C |

- The runner has one DeepCNT-22 seed at 1 C/ps, so the spread used here is that of its two seeds at
  4 C/ps, the only feed where both seeds reached 60 C: 8 (1100 K) and 11 (1300 K) atoms in networks, and 2
  dissolved atoms at both temperatures.
- **GRACE-2L-OMAT** at 1 C/ps: networks +5 and +3 against DeepCNT-22, within the spread; dissolved −3 at
  1100 K and +4 at 1300 K, just beyond the 2-atom spread and in opposite directions. By the same rule this
  goes in the report too, for dissolved carbon only.
- **ORB-v3-c-inf-MPA** at 1 C/ps: 28 and 16 more atoms in networks and 8 and 4 fewer dissolved than
  DeepCNT-22, outside the spread at both temperatures. By the README's rule this goes in the report: with
  ORB-v3-c-inf-MPA, more of the carbon forms networks and less dissolves, so the J1 numbers depend on the
  potential.
- One seed per row, so these are indications, not measured differences.

**J3, melting** (Fe55 with 0, 6 and 11 C, heated from 700 to 1900 K in 50 K steps of 10 ps; three
estimates of the melting point from the same run, in K):

| potential | C | Lindemann index jump | first Lindemann index above 0.1 | caloric jump |
|---|---|---|---|---|
| DeepCNT-22 | 0 | 1375 | 1250 | 1175 |
| DeepCNT-22 | 6 | 1325 | 1250 | 1175 |
| DeepCNT-22 | 11 | 1525 | 1200 | 1525 |
| GRACE-2L-OMAT | 0 | 1425 | 1100 | 1575 |
| GRACE-2L-OMAT | 6 | 1125 | 1150 | 875 |
| GRACE-2L-OMAT | 11 | 1325 | 1200 | 1475 |

- The README's J3 checks are not settled by this round. Its first check compares the carbon-free particle
  with "the runner's estimate", and no runner melting estimate for Fe55 is committed. The three estimates
  of one run differ by up to 475 K, so carbon's effect depends on the estimate chosen.
- By the Lindemann-jump and caloric estimates, DeepCNT-22 with 11 C melts 150 to 350 K higher than
  without carbon. The README's rule counts a raised melting point against the potential. By the first
  crossing of 0.1, it melts 50 K lower.
- This needs run 11's own analysis, possibly with longer holds per temperature. No verdict is drawn here.

**Copies** ([`prod1/DATA.md`](prod1/DATA.md)): fetch took 05:51 to 05:55 UTC. All five bundles passed the
sha256 checks and are on ORC (`fetch/prod1/`), in this session's Actions artifact `orc-data-01` (encrypted
with age 1.3.2, the workflow's pinned build, installed on the runner for fetch) and on OneDrive (each
upload confirmed by the page). **None is on Box yet.** After a file is chosen, Box's request page keeps
Submit disabled until a checkbox reading "By checking this box you agree to Box's Terms of Service" is
ticked. [`../request_upload.py`](../request_upload.py) does not tick it, so the first upload timed out at
"send", and the session skipped Box for the other four bundles. Nothing was submitted to Box. Ticking
that box agrees to Box's terms, which is Sterling's decision.

**Since then (2026-12-12):** Sterling authorized runs to tick that box for uploads to his "VCL ORC data"
folder, and the copy rules changed (CLAUDE.md, "Encryption rules for ORC bundles"): artifact copies are
encrypted to two keys, the lab's ORC-data key and the transcript key, with `MANIFEST.csv.age` in each slot,
and the Box and OneDrive copies are plain. The artifact above, made for the transcript key alone and with
no manifest, can't go through `orc-data.yml`. `pack.py` and `request_upload.py` now follow the new rules
([`../tests/REPORT.md`](../tests/REPORT.md)), and the next fetch session ([`../BRIEF.md`](../BRIEF.md))
copies these five bundles to Box plain and re-encrypts them to both keys in its own artifact; OneDrive
keeps its five encrypted copies. `prod1/DATA.md` was regenerated with the new table (the same
`bundles.csv` and `MANIFEST.csv`, plus the line with `MANIFEST.csv`'s sha256).

**The folder's `MANIFEST.json` was written twice.** fetch writes it with `manifest.py` and no `--sources`,
so the dirty check covers the whole repo. This job's workflow leaves its own uncommitted edits to
`CLAUDE.md` and a skill file in the checkout, so the first manifest said "dirty", and `check_all.py`
failed on it. It was rewritten with the sources that made the folder (`pack.py`, `orc_mlip.sh` and
`request_upload.py`, unchanged since `7820f96`), with the same 193 files and hashes:
`python .claude/skills/provenance/scripts/manifest.py write simulation/mlip/orc/results/prod1 --cmd "bash simulation/mlip/orc/orc_mlip.sh fetch prod1" --sources simulation/mlip/orc/pack.py simulation/mlip/orc/orc_mlip.sh simulation/mlip/orc/request_upload.py`.
`pack.py` now passes `--sources simulation/mlip/orc/pack.py` itself, and the manifest was re-recorded that
way on 2026-12-12 at the commit with the new rules, with the same 193 files and only `DATA.md` regenerated.

**Still running or waiting at the end of the session:** j1b, j1c (both segments) and j2. Slurm's start
estimates, from time limits and usually pessimistic: j1b's waiting tasks 06:47 UTC on 2026-12-12, j1c's
14:00 UTC on 2026-12-13, j2's last four 15:00 UTC on 2026-12-14. A later ORC session brings them back with
`orc_mlip.sh fetch prod1`; finished runs that are already in a bundle are not packed again.

## Second fetch of `prod1` (2026-12-14, issue 72's ORC session)

- **Upload check fixed before the fetch** (`4dd9957`): Box's request page shows "Keep window open until you see a success
  message" while an upload runs. That line names "success", so `request_upload.py` took it as the confirmation and closed
  the browser at once; a large bundle would have been cut off and recorded as sent. The wait now skips such instruction
  lines and needs the real one ("Success! Your file has been submitted."); two stand-in tests cover it (27 of 27 pass).
  The first upload test of this session had reported Box on that line; the rerun with the fix confirmed on the real one.
- **Upload test:** Box confirmed by the page ("Success! Your file has been submitted."), Terms of Service box ticked; OneDrive
  confirmed by the page ("We'll let Sterling Baird know that you uploaded files."). Direct from the runner, no Pi needed.
- **J1 checks** of j1b and j1c: [`prod1/files/check/j1b/`](prod1/files/check/j1b/) and
  [`prod1/files/check/j1c/`](prod1/files/check/j1c/) (both PASS).
- **J2:** atoms conserved in every run (C 60, H 160, Fe 55, first and last frame). The census at 1 ps could not be set beside
  the runner's 10 ps run: that run's census is not committed on this branch (`md/out/` holds only the carbon-supply runs).
  At 1 ps, 27 to 29 of the 30 C2H4 are intact and 2 to 4 C sit on the iron; at 10 ps, 19 to 22 intact and 13 to 22 C on
  the iron; at 500 ps, 0 to 4 intact, 12 to 15 bare C and 6 to 9 dissolved, at every temperature (973, 1073, 1173 K).
- **What's left:** nothing of `prod1` is on ORC unfetched. Publishing (CLAUDE.md point 5) is a later step.
