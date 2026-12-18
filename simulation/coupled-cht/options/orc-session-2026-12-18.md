# Option C on ORC: the steady grid (PR 89's brief) and the transients (PR 93's brief), session of 2026-12-18

Issue 84, run 49981721876, folder `~/cnt_hpc/runs/84-49981721876` on ORC, with `C-sweep/` and `D-transient/`, each with
its own worktree of this branch (`repo/`) and a `work` link into the lab group's autodelete scratch. The user's own
autodelete scratch was over its 2,000,000-file limit (2,000,649) and refused new files, so nothing went there.
Everything here is simulated.

## Changes to the briefs' code (this branch)

| Commit | What | Why |
|---|---|---|
| `07b98ea` | `orc/lib.sh` loads the apptainer module (PR 83's change) | apptainer is a module on ORC, not on the PATH |
| `357af4a` | `sweep-c/run3d.py`: a fresh start clears the case folder but keeps what the job script wrote there (`.prov`, `PROVENANCE.json`, `orc_spec.json`, the env locks, `run3d.out`, `.err`, `steady3d.out`, `.err`) | it removed the whole folder, so every case of C and D's prep step lost its provenance record and its open logs |
| `e5b5680` | `transient-c/post_c.py` (and `stress_c.py`) keep one `.frd` block per coupling window; `post.json` records the iteration counts | in steady mode CalculiX writes a block at every implicit iteration (the smoke: 10 blocks for 3 windows), all stamped with the same time; transient mode writes one a window, so only the steady histories and their first row were affected |

## Setup

A separate venv, `~/cnt_hpc/shared/venv-optc`: numpy 2.5.5, scipy 1.18.1, gmsh 4.15.2, cantera 3.2.0, trimesh 5.2.5,
embreex 4.4.0.post1, pandas 3.1.2, PyYAML, matplotlib and Pillow. With the `cht1` venv's gmsh 4.13.1 and numpy, the
coarse mesh came out with 213,935 cells instead of 213,810. With the runner's versions both meshes match
`options/out/mesh/c_*/info.json` (coarse 213,810 cells, hash `6d475e4ef5ef`; medium 487,465, `68f22ed79947`).

## Smoke tests

| Job | Test | Result |
|---|---|---|
| 16501309, 16501311 | the briefs' 50-iteration 3D and prep smokes | failed: the cases write fields every 500 iterations, so iteration 50 had none to read |
| 16501310 | C's 1D chunk, first 20 rows | 27 s |
| 16501360 | C's 3D base case at 500 iterations a block | coupon 737.7 °C, 1.9 K spread, 12.3 K below the set point (the runner: 737.6 °C, 2.0 K); 2,500 iterations, 12.3 min, window stress from CalculiX |
| 16501361 | D's prep case at 500 iterations a block | coupon 737.3 °C, 1.9 K spread, 12.7 K below the set point; 7.8 min |
| 16501362 | D's coupled steady case, 3 windows | 5, 3 and 2 implicit iterations, all converged; both solvers exit 0; 9 min, with the 4,000-ray view factors built once |
| 16501816 | D's coupled load case, 3 windows of 2 s, from that steady state | 4, 3 and 3 iterations; the coupon, reset to room temperature, at 52.9, 70.3 and 84.4 °C |

## The file-limit failure (04:18 to 04:25 UTC)

C's grid started all 300 cases at once when the base list finished. A coarse case holds about 4,750 to 7,000 files
while it runs (decomposed fields of 8 ranks), so the group scratch reached its 2,000,000-file limit. For about seven
minutes every new file was refused ("Disk quota exceeded"). That failed:

- 255 of the 300 grid cases;
- 4 of the 12 mesh cases;
- D's medium prep case, after which Slurm cancelled D's steady, transient and checks lists, which depended on it.

Two other mesh cases (rows 1 and 7) finished but could not create their `PROVENANCE.json`; it was rebuilt from
their closed segment records with `provenance.py`'s `write_record` (05:14). The failed attempts were moved, not
deleted, to `work/failed-attempts/<job>/` outside the campaign folders. The failed rows reran with the grid at most
100 cases at once (a peak near 700,000 files). **Keep any list on this scratch under about 250 cases at once.**

## Jobs

| Part | List | Job | Tasks | State |
|---|---|---|---|---|
| C | base | 16501696 | 5 | all finished (10 to 14 min) |
| C | grid | 16501697 | 300 | 45 finished; 255 failed on the file limit |
| C | grid, the 255 failed rows | 16502530 | 255, at most 100 at once | all finished |
| C | mesh | 16501698 | 12 | 8 finished; 4 failed on the file limit |
| C | mesh, rows 4, 5, 10, 11 | 16502531 | 4 | all finished |
| C | 1d | 16501699 | 8 | all finished (10 to 13 min) |
| C | chem3d (`chem3d.py "orc_*"`) | 16503627 | 1 | finished 05:59: `out/chem3d_orc.csv`, 317 cases |
| C | pre-scan (informational) | 16503628 | 1 | see the results README |
| C | pack | 16503629 | 1 | finished 05:35: 13 bundles, 65,676 files, 45.5 GB → 14.4 GB |
| C | window-stress redo, attempt 1 | 16505460 | 22 | all failed: `post` ran outside the image, where `ccx` is not on the path |
| C | window-stress redo, attempt 2 | 16505581 (row 0), 16505623 (rows 1 to 21) | 1 + 21 | all finished (06:04 and 06:10) |
| C | pack, second pass (the redo's files) | 16505824 | 1 | see the results README |
| D | prep | 16501812 | 2 | row 0 finished; row 1 failed on the file limit |
| D | steady, transient, checks | 16501813, 16501814, 16501815 | 6, 20, 6 | cancelled by Slurm (their dependency failed) |
| D | prep, row 1 | 16502532 | 1 | finished |
| D | steady | 16502533 | 6 | rows 0 to 3 (coarse) finished 05:36 to 05:37 and row 5 (BYU recipe) at 05:48; row 4 (medium) running |
| D | transient | 16502534 | 20 | dependency cleared at 06:13 (see D below); all 20 running |
| D | checks | 16502535 | 6 | tasks 0 to 2, 4 and 5 released at 06:36 and running; task 3 waits on the medium steady case (see D below) |

## C's results

All 317 3D cases (5 base, 300 grid, 12 medium-mesh) and the 8 1D chunks (10,800 rows) finished. The final
iteration counts: 214 cases at 2,000, 73 at 3,000, 27 at 4,000, and 3 at 5,000. Solving took 5.1 to 35.8 min, median 6.8.

**Still moving** more than 0.05 K over the last 200 iterations after the extra blocks: 3 cases, all on the medium
mesh at 2,000 sccm: `orc_med_c3_11` (0.137 K), `orc_med_c3_04` (0.123 K) and `orc_med_c3_05` (0.093 K).

**Window-stress redo.** 22 grid cases kept their thermal result but lost the CalculiX window-stress step to the
file-limit window. `C-sweep/redo_post.py` reruns `run3d.py`'s post step for one case as a new provenance segment
in its case folder, and keeps the case's solve record. Attempt 1 (16505460) failed in every case, because it ran
outside the image, where `ccx` is not on the path. Attempt 2 adds `c3d.sbatch`'s `ccx` wrapper; each case's JSON
records the first error and the failed attempt (`post_redone`). All 22 now have their window stress, 2.48 to
3.16 MPa peak tension on the flat window. Their coupon center and spread did not change (0.0 K). The scripts and
per-case results are in `sweep-c/orc/results/sweepc1/session-2026-12-18/redo/`.

**Mesh check** (the 12 medium-mesh cases against the coarse grid case with the same recipe):

| Recipe | Coupon center, coarse → medium (°C) | Change (K) | Spread, coarse → medium (K) | Window peak tension, coarse → medium (MPa) |
|---|---|---|---|---|
| c3_00 Tf750 Q1200 r1.4 p750 | 737.6 → 737.6 | +0.0 | 1.9 → 2.0 | 2.85 → 2.86 |
| c3_01 Tf700 Q1200 r1.4 p750 | 687.7 → 687.7 | +0.0 | 1.6 → 1.7 | 2.56 → 2.57 |
| c3_02 Tf800 Q1200 r1.4 p750 | 787.4 → 787.6 | +0.2 | 2.3 → 2.3 | 3.16 → 3.17 |
| c3_03 Tf750 Q300 r1.4 poff | 737.7 → 737.6 | -0.1 | 2.0 → 2.0 | 2.86 → 2.86 |
| c3_04 Tf750 Q2000 r1.4 poff | 735.1 → 735.6 | +0.5 | 2.3 → 2.6 | 2.86 → 2.87 |
| c3_05 Tf750 Q2000 r1.4 p750 | 736.0 → 736.4 | +0.4 | 2.1 → 2.3 | 2.85 → 2.86 |
| c3_06 Tf750 Q1200 Ar 0.6 poff | 738.8 → 739.0 | +0.2 | 1.9 → 1.8 | 2.94 → 2.95 |
| c3_07 Tf750 Q1200 He 0.6 poff | 737.8 → 737.3 | -0.5 | 2.1 → 2.1 | 2.81 → 2.82 |
| c3_08 Tf800 Q2000 He 0.6 poff | 787.6 → 787.1 | -0.5 | 2.4 → 2.4 | 3.11 → 3.12 |
| c3_09 Tf700 Q300 Ar 0.6 p750 | 689.2 → 689.2 | +0.0 | 1.5 → 1.5 | 2.65 → 2.66 |
| c3_10 Tf750 Q2000 r0.25 poff | 737.3 → 736.9 | -0.4 | 2.1 → 2.2 | 2.77 → 2.78 |
| c3_11 Tf750 Q2000 r4 poff | 731.9 → 732.0 | +0.1 | 2.8 → 3.0 | 2.90 → 2.91 |

On these 12 recipes the medium mesh moves the coupon's center by at most 0.5 K, its spread by at most 0.3 K and the
window's peak tension by at most 0.01 MPa. The largest changes are at 2,000 sccm, where the medium cases are also
the 3 still moving.

**In the repo** (`options/sweep-c/out/`), as the brief's step 5 lists: every case's JSON summary, coupon map
(`_coupon.npz`), window temperature map (`_window.npz`), gas profile (`_gas_x.csv`), window-stress JSON and 1D inlet
history (`3d/gas1d/`), and the 1D chunks (`out/1d/grid_1d_*.csv`), with chem3d's `out/chem3d_orc.csv`: 1,918 files, 59 MB, against the
brief's "about 60 MB in all". The JSON summaries held the ORC home path and username in their case paths, so these are copies
scrubbed with `provenance.py scrub` (318 files) and scanned clean. The window maps hold only numeric arrays
(`outer`, `inner`). Left out, as the brief says: the window-stress fields (`_window_stress.npz`, 296 files, 838 MB),
which are in the archived bundles.

## D

**Steady** (16502533, started 04:53 UTC). The 4 coarse start states finished at 05:36 to 05:37 UTC (43 to 44 min),
and the BYU-recipe start state at 05:48 (55 min). Each has 40 windows with 50 to 51 implicit iterations, at most 5 in
a window, and none unconverged (`post.json` in each `<name>.meta/`):

| Case | Coupon center (°C) | Coupon top spread (K) |
|---|---|---|
| `orc_tc_s_pre_center` | 728.4 | 1.6 |
| `orc_tc_s_pre_low` | 728.5 | 1.7 |
| `orc_tc_s_pre_high725` | 703.9 | 1.5 |
| `orc_tc_s_pre_high775` | 752.7 | 1.7 |

**The medium-mesh start state (`orc_tc_s_pre_center_medium`, row 4) can't finish in its 4 h limit.** It was in window 1
of 40 at iteration 4 at 06:06 UTC and at iteration 5 at 06:24, about 18 min per coupling iteration. The fluid side
had used 58 s of CPU in 88 min, so the time goes to CalculiX on the medium solid mesh. The view factors are read
precomputed (`*VIEWFACTOR, READ`), so it is the radiation solve itself. The coarse cases took about 50 s per
iteration. At this pace the case's 51 or so iterations need about 16 h, and the limit ends it at 08:53 UTC. The session
left it running, so the record shows the later windows' pace too.

**Transient list released early.** The transient list (16502534) waited on all six steady tasks, but its 20 cases start
only from the 4 coarse start states (or from cold); only one check starts from the medium one. So at 06:13 UTC the
session cleared the list's dependency (a targeted `afterok` on rows 0 to 3 was refused, because those finished
tasks had aged out of Slurm's job table). All 20 started at once.

**Checks list released except the medium check.** ORC's Slurm runs with `kill_invalid_depend`, so when row 4 times out
it would cancel the whole checks list (16502535), which waited on all six steady tasks. Only check 3
(`orc_tc_load_center_medium`) starts from the medium state. The others start from rows 0 and 5, which finished, or
from cold. So at 06:36 UTC the session cleared the dependency of tasks 0 to 2, 4 and 5, and they run. Task 3 still
waits on row 4, and Slurm will cancel it when row 4 ends.

D's case folders sit beside their `.meta` provenance folders, and `pack.py` counts only folders with a
`PROVENANCE.json` as runs. A pack before the last list ends would therefore snapshot running case folders into the
campaign bundle, so D is left whole for a later fetch session.

**At 06:55 UTC:** 8 of the 20 transients had finished, the warm-load (600 s) and switch (300 s) cases at all 4 points,
in 12 to 31 min each; the heat-up, load and cool-down cases were running. Check 4 (`orc_tc_switch_center_byu`) had
finished in 18 min, and checks 0 to 2 and 5 were running. No `post.json` so far had a window that hit 8 iterations
without converging. The medium steady case had reached window 2 (6 iterations in window 1).

Expected ends:

- transients: the heat-up, load and cool-down cases, 2 to 4 h each from 06:13, so about 08:15 to 10:15 UTC.
- checks 0 to 2, 4 and 5: running since 06:36. The longest (1 s windows) could take most of its 16 h limit, so
  expect the end between 10:00 and 22:40 UTC on 2026-12-18.
- the medium case: a later session decides whether it is worth about 16 h on 8 cores (about 130 core-hours, more
  than half of D's 240 allocated). If so, it moves the timed-out folder (and its `.meta`) aside, reruns steady row 4
  with `--time=20:00:00`, and resubmits check 3 (`--array=3`) with `--dependency=afterok:` on the rerun. Otherwise it
  needs a cheaper solid model for the medium mesh, or the medium check is dropped.

## ORC files

Home held 1,829,069 files at the start and 1,863,576 at the end (of 2,000,000). This session's share is about 34,000:
`~/cnt_hpc/shared/venv-optc` (12,681) and the run folder (21,403, nearly all worktrees: C's 8,380 with its outputs,
D's 4,634, the test worktree `D-transient/test-e5b5680` 4,512, `C-sweep/twin-truth` 3,640). The case folders are in
the group's autodelete scratch (220,125 files at the end). The user autodelete scratch was still over its limit
(2,000,649 of 2,000,000). Nothing was deleted. The shared clone `~/autonomous-cnt-growth` was `7820f96` at the start
and the end.

## What a later fetch session needs

1. **D**, after `squeue --me` shows no `transC-*` job:
   - follow PR 93's brief, steps 4 and 5 (`bash orc/pack.sh` with `RUN_DIR=~/cnt_hpc/runs/84-49981721876/D-transient
     CAMPAIGN=transc1`, then run 11's `pack.py fetch transc1 --remote cnt_hpc/runs/84-49981721876/D-transient/work`);
   - use the patched `pack.py` from `C-sweep/repo/simulation/coupled-cht/orc/run11/` (the parallel scan, about 8 times
     faster) or apply `C-sweep/parallel_scan.py` to D's copy;
   - give the fetch its own artifact slots, since a fetch writes its campaign's `MANIFEST.csv.age` into every slot that
     holds bundles;
   - report any window with 8 iterations and no convergence (`post.json` → `coupling.not_converged`);
   - the medium steady case (row 4) is killed at its time limit before `prov end`, so its `.meta/PROVENANCE.json`
     stays unwritten and `pack.py` skips it as not finished. Close its record first (`provenance.py end <case>.meta
     --exit 124 --state failed`, through `lib.sh`'s `prov`), or move the case folder and its `.meta` to
     `work/failed-attempts/16502533/` as this session did for the file-limit failures; then decide on its rerun
     (D, above).
2. **C's analysis** (the brief's step 6) on the runner, from the files above. C is fetched whole (this session), so
   nothing of C is left to fetch.
3. Fetch within days: the group scratch is autodelete too.
