# Run 11 on BYU's supercomputer (ORC): GPU production for the MLIP study

**Status (2026-12-11):**
- First ORC session: setup and J0 ran (jobs 16288276 and 16289912). J0 passes with TF32 off, which every
  sbatch here sets (`NVIDIA_TF32_OVERRIDE=0`). Results and the sizing from J0 are in
  [`results/README.md`](results/README.md).
- Sterling approved all six production jobs (about 210 GPU-hours) and asked for full provenance and data
  retention (CLAUDE.md, "ORC provenance and data retention"). The scripts now:
  - write `PROVENANCE.json` per run (below, "Provenance");
  - keep restart files, logs and trajectories at stated cadences ("Data kept");
  - submit the whole round in one command, with the big jobs behind an automatic J1 check ("The gate");
  - pack scrubbed bundles with a manifest, and fetch them to the runner, the repo, encrypted artifacts
    and plain Box and OneDrive copies ("Bring back").
- All of this ran on the GitHub runner with a fake Slurm and tiny CPU jobs ([`tests/`](tests/), "Tests on
  the runner"). [`BRIEF.md`](BRIEF.md) is the next ORC session's brief.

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

`orc_mlip.sh size [PICK]` prints this table from J0's measured speeds (`throughput.json`); before J0 it
uses the assumptions in [`size_jobs.py`](size_jobs.py). This is J0's table with TF32 off (job 16289912,
GRACE-2L-OMAT as the J2 pick), which Sterling approved, with the Slurm time limit `submit production`
gives each job:

| job | what | array tasks | steps per run | time per step | hours per run | GPU-hours | Slurm limit |
|---|---|---|---|---|---|---|---|
| j1a | 8 runs (1000 to 1300 K, 2 seeds), k = 10 per ns, 1 per GPU | 8 | 4.0e+06 | 1.3 ms | 1.5 h | 12 | 6 h |
| j1b | 8 runs, k = 2 per ns | 8 | 2.0e+07 | 1.3 ms | 7.3 h | 58 | 16 h |
| j1c | 4 runs (1100 and 1300 K, 2 seeds), k = 0.5 per ns (Hedman's rate) | 4 | 8.0e+07 | 1.3 ms | 29.2 h | 117 | 2 x 24 h |
| j2 | 6 tasks (973, 1073, 1173 K x 2 seeds), 0.5 ns, GRACE-2L-OMAT | 6 | 6.7e+05 | 13 ms | 2.4 h | 14 | 10 h |
| j3 | 3 DeepCNT-22 + 3 GRACE-2L-OMAT | 6 | 1.7e+05 | - | 1.9 / 0.3 h | 6 | 8 h |
| j1x | 4 tasks (1100 and 1300 K, 1 and 0.1 C per ps), ORB-v3-c-inf-MPA | 4 | 3e4 / 3e5 | 8 ms | 0.1 / 0.6 h | 1 | 4 h |
| j1x | the same with GRACE-2L-OMAT | 4 | 3e4 / 3e5 | 7 ms | 0.1 / 0.5 h | 1 | 4 h |
| j1check | the gate: `check_j1.py` on j1a's runs, one CPU core | 1 | | | minutes | 0 (CPU) | 1 h |
| **total** | | | | | | **210** | |

- **One run per card:** J0 measured that sharing a card cuts the total throughput 3.1 to 3.4 times
  (separate processes time-slice the GPU), so `PACK` defaults to 1.
- **Limits about 4 times the expected hours** for the short jobs, so a slow node doesn't cost a rerun,
  while backfill still sees a modest request. A J1 run that reaches its limit stops cleanly 15 minutes
  before it (`MARGIN_S`) and leaves a restart file, so nothing is lost.
- **j1c** runs 29.2 h: segment 1 (24 h) stops on its LAMMPS timer and writes a restart file, and segment
  2 (24 h, `aftercorr`) continues each run from it and ends when the run does (about 5.5 h). If a run
  still isn't done, `submit j1c` again continues it.
- **TF32 on** (job 16288276) would change only j1b (60) and j1c (120), but DeepCNT-22 fails the energy
  check that way, so it stays off.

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
Work stays in `~/cnt_hpc/mlip`, and the repo's partial clone is in `~/autonomous-cnt-growth`. A
**campaign** (`CAMPAIGN`, default `prod1`) is one round of production jobs, kept together in
`~/cnt_hpc/mlip/campaigns/<campaign>/`: `logs/` (Slurm output), `jobs.csv` (every submission with its job
id, dependency, commit and settings), and `j1/`, `j1x/`, `j2/`, `j3/` and `check/` with one directory per
run.

| Action | Where | What it does |
|---|---|---|
| `setup [FAMILY ...]` | login node, 10 min when the environments exist | update to the branch tip (or `REF`), the environments, DeepCNT-22, every model's weights, and `models/models.json` (sha256 of every model file) |
| `smoke` | one L40S, at most 1.5 h | J0; results in `~/cnt_hpc/mlip/smoke/<stamp>/`, with `PROVENANCE.json` |
| `size [PICK]` | login node | the table above from J0's speeds |
| `submit production [PICK ENV]` | 8 Slurm jobs | the whole round with the gate (next section); PICK ENV default `grace-2l-omat grace` |
| `submit gated [PICK ENV]` | 5 Slurm jobs | the check, j1b, j1c (two segments) and j2 only: after j1a ran, or to rerun a failed gate |
| `submit j1a`, `j1b`, `j1c`, `j1check`, or `j2`, `j3`, `j1x PICK ENV` | one Slurm job | one job; `DEP=afterok:<id>` chains it |
| `tree [CAMPAIGN]` | login node | the campaign's jobs as a dependency tree, with Slurm states, the reasons pending jobs wait, and the check's verdict |
| `status [CAMPAIGN]` | login node | the tree, each J1 run's progress, the check's report and the quota |
| `pack [CAMPAIGN] [--all]` | login node | finished runs into scrubbed bundles and the manifest ("Bring back") |
| `fetch [CAMPAIGN]` | **the runner** | pack over the connection, then bring the bundles back ("Bring back") |
| `pack smoke`, `fetch smoke` | | J0's results, the same way |

`submit` is safe to repeat: a job with the same name queued or running is not submitted again, a finished
run is skipped, and an unfinished J1 run continues from its newest restart file. No QOS is set, so ORC
chooses; the L40S partition `m13l` admits `gpu`, `gstandby` and `standby`.

## The gate

`submit production` sends all six jobs at once, and the expensive half starts only if j1a's results pass
the J1 checks. The dependency tree (job ids from `orc_mlip.sh tree`):

```
j1a (8 tasks)
└─ j1check [afterany]            check_j1.py on j1a's 8 runs; exit 0 = pass
   ├─ j1b (8 tasks) [afterok]
   ├─ j1c (4 tasks) [afterok]    segment 1, 24 h
   │  └─ j1c-2 (4 tasks) [aftercorr]   task i continues run i from its restart file
   └─ j2 (6 tasks) [afterok]
j3 (6 tasks)
j1x-orb-v3-c-inf-mpa (4 tasks)
j1x-grace-2l-omat (4 tasks)
```

- **The check** ([`j1check.sbatch`](j1check.sbatch), one CPU core, minutes) runs
  [`check_j1.py`](check_j1.py) on every j1a run. Per run: finished (`PROVENANCE.json` says so,
  `final.data` and `summary.json` exist, no ERROR line); 55 + NADD atoms and NADD carbon added; mean
  temperature within 2 % of the set point after the first 10 ps; TF32 off in every segment; at 1100 and
  1300 K, the first 20 carbon atoms' partition no more networked and no less dissolved than the runner's
  DeepCNT-22 runs at the same temperature (within 2 atoms of the seed spread); and the iron center within
  2 Å of the box center (a run that drifts more is discarded, and more than 2 discarded fails the set).
  It writes `check/j1a/check_j1a.json` and `.md`, with a "Why it failed" list, and exits 1 on a failure.
- **A failed gate:** j1b, j1c (both segments) and j2 are submitted with `--kill-on-invalid-dep=yes`, so
  Slurm cancels them (reason `DependencyNeverSatisfied`) and nothing big starts; `tree` shows them
  cancelled and prints the check's reasons. To go on anyway after reading them, rerun the gate with
  looser settings, for example `J1CHECK_ARGS="--soft partition" orc_mlip.sh submit gated`.
- **`afterany`, not `afterok`, from j1a to the check:** with `afterok`, a crashed j1a task would make
  Slurm cancel the check (or leave it pending, without `--kill-on-invalid-dep`), and no check report would
  say what went wrong. With `afterany` the check always runs once j1a has ended, and a crashed run fails it
  with the reason written down. The gate on the big jobs is the same either way. `CHECK_DEP=afterok`
  restores the literal form.

## Provenance

Every run directory (one J1 run, one J1x, J2 or J3 task, the check, J0) gets `PROVENANCE.json`, written by
[`provenance.py`](provenance.py) through the helpers in [`lib.sh`](lib.sh). It is rewritten at the end
of each job that touches the run, so a j1c run has one segment per 24 h job.

- **Per segment:** the Slurm job id, array job and task, job name, partition, QOS and node list; the node's
  short name, CPU, cores, memory, GPU model, memory and driver, and Slurm features; UTC start and end, the
  elapsed time, the time limit, the exit code and the state (`finished`, `stopped` at the time limit,
  `failed`, or the check's `pass` and `fail`); the commit and whether `simulation/mlip/` had local changes;
  the submit command line and every command the job ran, with arguments; the settings that change
  results or speed (`NVIDIA_TF32_OVERRIDE`, thread counts, `DEVICE`, the cadences); the seed; the restart
  file it continued from; and a copy of the Slurm script as Slurm ran it (`scontrol write batch_script`).
- **The environment lock** (`lib.sh env_lock`): `pip freeze --all`, `conda list --explicit`,
  `module list`, the GPU model, its driver and CUDA version, and the torch, TensorFlow, deepmd-kit,
  LAMMPS and ASE builds with their CUDA and cuDNN. It holds no times, ids or node names, so the same
  environment always gives the same sha256; it is stored once per hash as `env_lock-<first 12 hex>.txt`,
  and the record lists the hashes. J0 adds one per conda environment it used.
- **Inputs:** every file the run read (the input file, scripts, the run table, the model through its
  link, `models.json`), each with its size and sha256, and paths written as `repo:`, `work:` or `run:`
  plus a relative path, never as absolute paths.
- **Outputs:** every file in the run directory, with its size and sha256, and what was dropped, if
  anything, with the reason.
- **Model files:** `setup` writes `models/models.json`, the sha256 of DeepCNT-22 and of every
  foundation-model weight file in the caches, and each J1x, J2 and J3 run lists it as an input.

## Data kept

Everything a job writes stays in its run directory on ORC. Nothing is deleted to save space; a cadence
here is the only thing that limits size. Sizes are estimates for the approved round, from J0's speeds.

| job | kept per run or task | cadence | size, all runs (raw; zstd bundle) |
|---|---|---|---|
| J1 (j1a, j1b, j1c) | `traj_fine.lammpstrj` (every atom's position, `%.4f` Å) | every 500 steps = 1 ps (`TRAJEVERY`; 0 turns it off) | 3.4 GB; about 1.2 GB (j1a 0.2, j1b 1.1, j1c 2.1 GB raw) |
| | `traj.lammpstrj`, the analysis frames | 2 per carbon atom added | 4 MB |
| | numbered restart files `restart.<step>`, all kept, plus one at the end of every segment | every 200,000 steps = 0.4 ns (`RESTARTEVERY`) | 40 MB |
| | `log.lammps.<UTC>` per segment and `lmp.out` (all segments) | thermo every 5000 steps = 10 ps | 16 MB |
| | `data.fe55`, `final.data`, `summary.json`, `analyze.out`, the input, `PROVENANCE.json`, the lock | once | 15 MB |
| J2 | `md_src/out/`: the census JSON and `*_frames.extxyz` (positions, energy and forces) | census every 0.1 ps, JSON every 0.5 ps, a frame every 0.1 ps (`FRAMEPS`) | 0.8 GB; about 0.35 GB |
| J3 | `md_src/out/`: per temperature, the Lindemann index and carbon state, `*_frames.extxyz` | a frame every 0.1 ps (`FRAMEPS`) | 0.1 GB |
| J1x | `md_src/out/`: the partition JSON and frames | a frame every 1 ps | 30 MB |
| all | the code that ran (`md_src/`, `bench/` copies), the Slurm log, `jobs.csv`, the check's report | once | 5 MB |
| **total** | | | **about 4.5 GB raw, 1.7 GB in bundles** |

- **Why these cadences:** 1 ps resolves carbon moving between subsurface, surface and network sites (a
  hop takes picoseconds) and is fine enough for the video, while a J1 frame costs half a second of a
  1113 steps/s run. J2 and J3 frames at 0.1 ps are what a later fine-tuning set (J4) or a reanalysis of
  the gas chemistry needs, and they include forces.
- **A J1 run continued from a restart** appends to both trajectories and to `lmp.out`, and each segment
  writes its own `log.lammps.<UTC>`. Its first frame repeats the restart's step; the analysis dedupes by
  step.
- **J2, J3 and J1x** have no restart files: a task that stops early keeps what it wrote (JSON every 0.5 ps,
  frames), and a resubmitted task moves the unfinished output aside to `earlier-<UTC>/` and starts over.

## Bring back

Three steps, each safe to repeat. The rules are CLAUDE.md's "ORC provenance and data retention".

1. **`orc_mlip.sh pack [CAMPAIGN]` on ORC** ([`pack.py`](pack.py) `pack`):
   - Takes every finished run (its `PROVENANCE.json` says finished, pass, fail or failed, and no segment is
     still open) and the campaign's own files (Slurm logs, `jobs.csv`) that are not yet in a bundle.
     Unfinished runs wait for a later pack; `--all` takes them too, marked as a snapshot.
   - Bundles them per job: `fetch/<campaign>/<campaign>_<job>_<NN>.tar.zst`, each at most 4.5 GB before
     compression (`PACK_MAX_BYTES`). They are plain tar files compressed with zstd (`tar --zstd -xf` or
     `zstd -dc | tar -x` opens them), and each starts with its own file list, with the sha256 of every
     file.
   - Scrubs text files of the ORC username, home paths, the numeric user id (`/run/user/<uid>`, `uid=`)
     and full hostnames (to the short name), then scans every file again. A file that still holds one of
     them is left out and listed as left out. Tar headers carry no owner.
   - Writes `bundles.csv` and the campaign's `MANIFEST.csv`: per file, the job, run state, size and sha256
     on ORC, whether it was scrubbed, the size and sha256 of the copy that left ORC, its bundle, and where
     copies live.
2. **`orc_mlip.sh fetch [CAMPAIGN]` on the runner** ([`pack.py`](pack.py) `fetch`), over the session's
   open connection:
   - Copies `bundles.csv` and `MANIFEST.csv`, then takes one bundle at a time while the runner's disk has
     room for it (`df` before each, with 4 GB to spare); a bundle that doesn't fit stays on ORC for a later
     fetch.
   - Checks each bundle's sha256 against ORC's and every member against the bundle's own list.
   - Puts the small files into the repo, under `results/<campaign>/files/`: the records, locks, scripts,
     summaries, the check, Slurm logs, census JSON, then the LAMMPS logs, within 45 MB per campaign and 5 MB
     per file. Trajectories, restarts, frames and data files never go in the repo.
   - Encrypts each bundle with `age` to two keys into an artifact slot,
     `$RUNNER_TEMP/orc-artifacts/slot-NN/` (each slot under 4.9 GB): the lab's ORC-data key (the repo
     variable `ORC_DATA_AGE_RECIPIENT`, which `orc-data.yml` decrypts with) and the transcript key (CLAUDE.md,
     "Encryption rules for ORC bundles", 2026-12-12). Each slot also gets `MANIFEST.csv.age`, a copy of the
     campaign's `MANIFEST.csv`, whose rows give every bundle's sha256 as a plain file; `orc-data.yml`
     checks each decrypted bundle against it. The workflow uploads the slots after the session (the
     `claude-orc` job has the steps from [`workflow-artifacts.yml`](workflow-artifacts.yml); a session
     cannot upload artifacts itself). Without those steps, the only copies off ORC are the Box and
     OneDrive uploads below; with neither link, fetch brings back the small files only and leaves the
     bundles on ORC. The runner image has no `age`: `orc_mlip.sh fetch` installs the pinned age 1.3.2
     (checksum-verified, the build `claude.yml` uses) into `$RUNNER_TEMP`, and fetch checks for it
     before copying anything.
   - Before any of that, scans every member again on the runner for a home path, a `/run/user` id or a BYU
     hostname. A bundle that fails a check is uploaded nowhere, nothing from it goes into the repo, and it
     stays on ORC.
   - If `BOX_ORC_UPLOAD_LINK` or `ONEDRIVE_ORC_UPLOAD_LINK` is set (Sterling's upload-only request pages:
     Box's File Request for the folder "VCL ORC data", no quota and 150 GB per file, then OneDrive's
     "Request files" as the second copy), uploads the **plain** bundle through each (both folders are
     private and upload-only), with headless Chromium ([`request_upload.py`](request_upload.py); Playwright
     from `UPLOAD_PYTHON`, which `orc_mlip.sh` installs when it is missing). Box's page keeps Submit disabled
     until "I agree to Box's Terms of Service" is ticked; Sterling authorized runs to tick it for uploads to
     his "VCL ORC data" folder (2026-12-12), so the uploader ticks that one box on the Box page and nothing
     on OneDrive's. An upload counts only when the page confirms it; a service that fails once is not tried
     again in the same fetch, and its bundles wait for the next. If a service refuses the runner (HTTP 403
     or 429, a captcha, "unusual traffic"), the same upload goes through the CubXL Pi (the
     blocked-site-search skill's rig: its browser, whose traffic leaves through the Pi's SOCKS tunnel),
     capped at 16 Mbit/s (`PI_UPLOAD_MBPS`) so the Pi's link stays usable. A captcha on the Pi route stops
     that service for the rest of the fetch; it is never solved. The links never leave the runner's
     environment: they are not printed, logged or sent to ORC. `orc_mlip.sh upload-test` sends one small
     file, `ORC_upload-test_<UTC>.txt`, through each link that is set, to try both pages before a fetch.
   - A bundle fetched earlier that lacks a copy (no Box copy, say, or an artifact copy made for the
     transcript key alone, before 2026-12-12) is copied from ORC again for that copy only: its sha256 and
     the scan are checked again, and nothing new goes into the repo.
   - Writes `results/<campaign>/MANIFEST.csv` (a row per file and per bundle), `bundles.csv`,
     `artifacts.csv` (per artifact: the run, its name and the sha256 of the `MANIFEST.csv` inside it) and
     `DATA.md`, the data table for the report (bundle, what, files, size, sha256, and where each copy
     lives), and the folder's `MANIFEST.json` (the provenance skill's `manifest.py`, with `pack.py` as its
     source), which `check_all.py` re-hashes.
3. **Commit** `results/<campaign>/` on the thread's branch (about 30 MB for the approved round).

**Where copies live,** per bundle: on ORC (the run directories and `fetch/<campaign>/`), in an Actions
artifact (`orc-data-NN` of the fetch run, kept 90 days, encrypted to both keys; Sterling's weekly local
task copies them to OneDrive), plain in Box's "VCL ORC data" and on OneDrive when those links are set
(prod1's first OneDrive copies, from before 2026-12-12, are encrypted to the transcript key), and the
small files in this repo. A file counts as kept only where a copy with a matching sha256 is: the manifest
has the sha256 of every file, and `bundles.csv` that of every bundle and of every encrypted copy (age uses
a fresh key each time, so each encrypted copy has its own).

**The public copy** comes later, through `.github/workflows/orc-data.yml` (the lab's `zenodo-dataset.yml`,
CLAUDE.md point 5): it decrypts one artifact with the ORC-data key, checks every bundle against the
`MANIFEST.csv` inside, and fills a Zenodo record, or a public Hugging Face dataset under
`vertical-cloud-lab` past 50 GB, CC-BY-4.0; `artifacts.csv` gives the run, the artifact and the manifest
sha256 that REVIEW.json names. It is the scrubbed bundles (about 1.7 GB, 4.5 GB unpacked,
for the approved round), `MANIFEST.csv`, `DATA.md`, and this folder's code at the recorded commit.
Model weights are not redistributed: DeepCNT-22 is already on Zenodo, and the foundation models come from
their own sources, identified by the sha256 in `models.json`. The ORC originals of scrubbed files (Slurm
logs, records) stay on ORC.

**Public log rules** (CLAUDE.md, BYU supercomputer section):

- Report counts, job ids and tables only.
- Never print the ORC username, home paths or the numeric user id. `pack` scrubs them and `tree` and
  `status` print none.
- Ask before deleting files or cancelling jobs you didn't submit.

## Checks on what comes back

- **J0:**
  - `gpu.json` names an L40S.
  - Every `energy_<model>.json` says PASS.
  - Each `lammps_p<P>_c<n>.log` has a "Performance" line, no ERROR and 20 carbon atoms added.
  - `throughput.json` has every potential.
  - A FAIL in the energy check stops everything after J0 until it is explained. The tolerance allows
    for float32 potentials giving slightly different numbers on a GPU than on a CPU.
- **J1** (checked automatically for j1a by [`check_j1.py`](check_j1.py), the gate below; run it by hand on
  j1b and j1c with `--set j1b`):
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

## Tests on the runner

Run on the GitHub runner, on the CPU, before any of this went to ORC:

- [`tests/run_fake_campaign.sh`](tests/run_fake_campaign.sh) plays the whole round with a fake Slurm
  ([`tests/fakeslurm.py`](tests/fakeslurm.py): `sbatch` with arrays, time limits and `afterok`,
  `afterany` and `aftercorr` dependencies, `--kill-on-invalid-dep`; `squeue`, `sacct`, `scontrol`,
  `scancel`; a scheduler that runs ready jobs and enforces each limit), fake `module`, `conda`, `ssh` and
  `scp`, and tiny versions of all six jobs (J1 runs of 3 to 16 carbon atoms, J2 and J3 of a few
  femtoseconds). The scenarios:
  1. the gate passes and everything runs; j1c's first segment stops on its LAMMPS timer before its
     time limit, and the second continues from the restart file to the end;
  2. the gate fails, and j1b, j1c (both segments) and j2 are cancelled without running;
  3. a j1a task crashes, and the check still runs (`afterany`) and names it;
  4. pack and fetch: planted private strings (a username and a full hostname in a Slurm log) must not
     reach a bundle; bundles split at the size cap; every sha256 checked; age encryption to two test keys,
     each of which decrypts every copy; a second fetch brings nothing new; the Box and OneDrive copies
     through stand-in request pages; and the runner's own scan stopping a bundle with a home path
     ([`tests/check_runner_scan.py`](tests/check_runner_scan.py)).

  [`tests/REPORT.md`](tests/REPORT.md) is its last report. Section 4 was updated for the rules of
  2026-12-12 but not run again (it needs run 11's ML environments); the next test covers those rules.
- [`tests/test_fetch_copies.sh`](tests/test_fetch_copies.sh) tests the copies without Slurm or the ML
  environments: a synthetic campaign, fake `ssh` and `scp`, two test keys and the stand-in pages.
  `upload-test`; a first fetch (both keys, `MANIFEST.csv.age`, the archive workflow's manifest check on a
  decrypted slot, the pinned age installed); prod1's state after its first fetch (each earlier bundle
  copied again for Box, plain, its artifact copy remade to both keys, OneDrive left alone); new runs; Box
  failing and then back.
- [`tests/test_request_upload.py`](tests/test_request_upload.py) runs the Box and OneDrive uploader against
  local stand-in pages ([`tests/mock_request_page.html`](tests/mock_request_page.html)): both flows byte for
  byte with plain bundles; Box's terms box drawn over a hidden input, with Submit disabled until it is
  ticked, ticked and named in the message, while an unrelated checkbox, a hidden terms box and any box on
  OneDrive's page stay unticked; a file's "Uploaded" status alone is not a confirmation; encrypted bundles
  and other files refused; a 403 and a captcha counted as refusals; the Pi route through a stand-in for the
  rig's browser with the rate cap, and a captcha there stopping the upload; neither link is ever printed.

## Files

| File | What |
|---|---|
| [`orc_mlip.sh`](orc_mlip.sh) | the entry point (above) |
| [`lib.sh`](lib.sh), [`provenance.py`](provenance.py) | campaign paths, the environment lock, `PROVENANCE.json`, scrub and scan |
| [`pack.py`](pack.py), [`request_upload.py`](request_upload.py), [`workflow-artifacts.yml`](workflow-artifacts.yml) | bundles, `MANIFEST.csv`, fetch, `artifacts.csv`, `DATA.md`; the plain Box and OneDrive copies; the artifact steps (in the `claude-orc` job) |
| [`tree.py`](tree.py) | the dependency tree with Slurm states |
| [`setup_env.sh`](setup_env.sh), [`fetch_models.sh`](fetch_models.sh), [`prefetch_models.py`](prefetch_models.py) | environments, DeepCNT-22, weights |
| [`smoke_gpu.sbatch`](smoke_gpu.sbatch), [`energy_check.py`](energy_check.py), [`ref_structures.extxyz`](ref_structures.extxyz), [`ref_energies.json`](ref_energies.json) | J0 |
| [`csupply.sbatch`](csupply.sbatch), [`in.csupply.lmp`](in.csupply.lmp), [`make_data.py`](make_data.py), [`analyze_csupply.py`](analyze_csupply.py), [`j1_runs.csv`](j1_runs.csv) | J1 |
| [`check_j1.py`](check_j1.py), [`j1check.sbatch`](j1check.sbatch) | the J1 checks, and the gate job that runs them on j1a |
| [`fm_gas.sbatch`](fm_gas.sbatch), [`melt.sbatch`](melt.sbatch), [`xsupply.sbatch`](xsupply.sbatch) | J2, J3, J1x (they run `../md/gas.py`, `../md/melt.py` and `../md/csupply.py` with `DEVICE=cuda`) |
| [`size_jobs.py`](size_jobs.py) | the sizing table and J1's progress |
| [`tests/`](tests/) | the fake Slurm, the runner tests and their report |
| [`BRIEF.md`](BRIEF.md) | what the next gated ORC session runs, checks and brings back |
