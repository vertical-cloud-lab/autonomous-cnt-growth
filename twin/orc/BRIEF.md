<!-- Rendered by `python twin/orc/brief.py render` from BRIEF.template.md, twin/out/bench/sizing.json and the plan files; edit the template, not this file. -->
# Brief for an approval-gated ORC session: the CNT twin's grid (ready to post)

Sterling: to start the session, post the text between the two rules below as a comment on PR 77, once the stacked
PR from issue 72's resumed child 5 is merged into `claude/twin-repro`, so the session's commits land there. If
another run is still pushing to PR 77, post it on issue 72 instead (CLAUDE.md, "BYU supercomputer"). Begin the
comment with the ORC handle (the usual Claude handle with `-orc` added; named in words here on purpose). Approve the
run in the `byu-rc` environment, then give it the verification code when it asks.

**Size:** tier 1 is about 390 ORC core-hours of CPU work, no GPUs (530 on the runner's
cores; ORC's cores take 0.73 times the runner's time, as measured in the ORC session of 2026-12-14). Tier 2, which Sterling may add,
is 940 more. The table under "Expected hours" breaks it down. With 25 four-core jobs at once, tier 1 takes
about 8.6 hours of wall time, set by its longest single row (8.6 hours on ORC). Every number is an estimate from rows measured on the runner and on ORC ("The rows the sizes rest on").

**Why ORC:** the twin's model-based arms ask the policy 5,200 times a simulated year (after almost every result). With child 4's daily plan, the asks become 630 plans a year, and a plan costs 3 to 28 CPU-s for a sparse GP and 9 to 39 for an exact GP. Measured inside the facility, many plans are cheaper than that (nothing new has landed). A one-year row of an exact-GP arm takes 1.0 to 2.3 runner-hours, and a decade row of a sparse GP 8.4 to 11.8 runner-hours. The grid's 329 tier-1 rows are far more than the runner's two cores can do. The runner and the first ORC session made the smoke rows and the rows that size the grid; the grid is this brief.

**Sharing the session.** Two other briefs are waiting for ORC. They live on other threads, and each commits its
results to its own branch:

| Brief | Where | When | Size | Folder on ORC |
|---|---|---|---|---|
| This brief: the twin's grid | `twin/orc/BRIEF.md` on `claude/twin-repro` (PR 77) | any time | as above | `~/cnt_hpc/runs/<thread>-<run id>` (`twin/` under it with the other brief) |
| The coupled heat, flow and chemistry campaign for the reaction cell (ping J) | [`simulation/coupled-cht/orc/BRIEF.md`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/claude/video-v3/simulation/coupled-cht/orc/BRIEF.md) on `claude/video-v3` (PR 70) | any time | about 200 core-hours of CPU (about 400 allocated), 93 cases, no GPUs, 4 to 6 h of wall time once it starts (its `orc/README.md`, "Sizing") | its own run folder (`cht/` under it with this brief), worktree at the commit that has `simulation/coupled-cht/orc/`; shared installs in `~/cnt_hpc/shared` |
| The MLIP fetch (run 11, round `prod1`: j1b, j1c and j2) | [`simulation/mlip/orc/BRIEF.md`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/claude/simulation-wave/simulation/mlip/orc/BRIEF.md) on `claude/simulation-wave` (PR 42) | once j2's last tasks end, estimated by Slurm at 15:00 UTC on 2026-12-14 (posting earlier fetches what has finished and lists the rest) | a fetch, no new compute: about 1.5 GB of new bundles, plus the first session's five (125 MB) copied to Box again; encrypted artifact copies and plain Box and OneDrive copies, as its brief says | `~/cnt_hpc/mlip/` (its campaign, made before the one-folder-per-session rule); runs `orc_mlip.sh` from a checkout of `claude/simulation-wave` |

- **The twin and the coupled-heat-flow campaign can share one session.** Give each its own folder under the
  session's run folder, each with its own `repo` worktree: the twin's at `claude/twin-repro`, ping J's at
  `claude/video-v3`. Then `RUN_DIR=~/cnt_hpc/runs/<thread>-<run id>/twin` for every `orc.sh` command, and
  `.../cht` for ping J's scripts. The twin's jobs take longest, so submit them first.
- **Commit each brief's results on its own thread's branch.** A session started from PR 77 pushes the twin's rows
  to `claude/twin-repro`. Ping J's results go on a new `claude/*` branch from `claude/video-v3`, with a PR into it
  (CLAUDE.md, "Opening a new PR from a run started on a PR").
- **Keep the MLIP fetch in its own session on PR 42.** Its brief, checkout, result files and upload steps belong to
  that thread, and its waiting j1c and j2 tasks run scripts from the shared clone's working tree at `7820f96`.
  Nothing here checks out, pulls or resets that clone: `orc.sh setup` and `submit` only fetch the twin's branch into
  it and add worktrees, as ping J's scripts do. Step 0 checks that its HEAD is unchanged.

---

**ORC run: the CNT twin's benchmark grid (`twin/`, PR 77).** Work in your run folder
`~/cnt_hpc/runs/<thread>-<run id>` with a worktree of `claude/twin-repro` at the commit this brief was posted from
(CLAUDE.md, "BYU supercomputer"). If this session also carries ping J's campaign, use `<run folder>/twin` as the
twin's folder (`RUN_DIR`), and keep ping J's in `<run folder>/cht`. Every step goes through `twin/orc/orc.sh`, whose
header lists its commands. It keeps each plan in its own folder under `$RUN_DIR/twin/`, with one worktree per job at
the plan's commit.

0. **Check:** `ssh -O check orc`, and `git -C ~/autonomous-cnt-growth rev-parse --short HEAD` (the MLIP's waiting
   tasks run from that clone; report the hash, and report it again at the end: it must not change). Then the time
   limits: `sinfo -h -o "%P %l"` and `sacctmgr -nP show qos format=name,maxwall`. Report the longest `--time` a CPU
   job may ask for with no QOS set: plan `twin-decade` needs `--time=20:00:00` (its longest row is about 9 hours on ORC). Rows are atomic, so a row longer than the
   limit never finishes and only burns its hours. If the limit is shorter than a plan's `TIME`, cut that plan again on
   the runner for the limit: `python -m twin.bench plan <its experiments> --name <plan> --workers 4 --hours <limit in
   hours / 0.73>` leaves out the rows that can't finish (it lists them as too long). Commit it, submit that, and list
   the rows left out. Also report the CPU models and features per partition (`sinfo -o "%P %f"`).
1. **Setup** (login node; compute nodes have no internet): `bash $RUN_DIR/repo/twin/orc/orc.sh setup`. It builds
   the conda environment `cnt-twin` (Python 3.14.4, torch 2.15.0 CPU, `twin/requirements.txt`) once and prints the
   versions. Then `conda activate cnt-twin && cd $RUN_DIR/repo && python -m twin.repro env`: the pin must read
   `portable` with no problems. Report the versions and the CPU.
2. **Smoke test** (about 15 minutes): `TIME=01:00:00 MEM=32G bash twin/orc/orc.sh submit
   twin/out/bench/plans/orc-smoke.json` (the 16 GB default is too little: on 2026-12-14 the exact-GP row's four
   worker processes went past it).
   Each task first runs the GP determinism check against the runner's reference (`twin/out/checks/gpcheck.json`,
   made on an Intel(R) Xeon(R) 6975P-C). Read the verdict at the top of each task's log in `$RUN_DIR/logs/`:
   - **"match", or "Accepted"** (byu-vcl's rule): ORC computes what the runner computed. Go on.
   - **"GP check exit 1 ... no rows made here", with only `torch_blas`, `torch_math` and `gp_fit` in its "probe groups
     that differ"** and a CPU of another model than the reference's: this is the known cross-CPU caveat. torch's
     CPU kernels give different last bits on AMD EPYC and Intel Xeon even under the portable pin, so a GP
     campaign's fits, and then its decisions, drift from the runner's (`twin/out/checks/cross_cpu/README.md`). Report it, submit the smoke plan
     again with `TWIN_CROSS_CPU=1` in front, and use `TWIN_CROSS_CPU=1` for every submit from then on. Rows made
     there replay bit for bit on ORC's CPU model, not on the runner's.
   - **Anything else** (numpy, scipy, OpenBLAS or the virtual lab differs, the pin has problems, versions differ):
     **stop and report.** The pin is not in force there, and the grid must not run.

   Report the check's seconds: ORC's factor is those seconds over the runner's 130 s. Then fetch the smoke
   plan (step 5) and rerun its rows (step 6).
3. **Submit, in this order** (`orc.sh submit` is safe to repeat; it submits only jobs with runs left).
   **Files first:** each job is a worktree of about 3,900 files, made at submit, and home has a 2M-file limit
   that every session on the account shares (1.82M were used on 2026-12-14, when 21 coupled-cht cases writing at
   once ran it out). Put the grid's plans in ORC's autodelete scratch (20 TiB, its own 2M-file limit) through a
   link, so every path stays under the run folder: `AD=/nobackup/autodelete/usr/$USER/cnt_hpc/runs/<thread>-<run
   id>; mkdir -p $AD/twin && ln -s $AD/twin <run folder>/twin-ad && ln -s <run folder>/twin/repo $AD/twin/repo`,
   then `RUN_DIR=<run folder>/twin-ad` for the grid's submits and `ORC_RUN_DIR='$HOME/cnt_hpc/runs/<thread>-<run
   id>/twin-ad'` for their fetches (single quotes: ORC's shell expands `$HOME`; a `~` there is not expanded).
   The autodelete space purges files left unread for a while, so fetch within days. Check the limits with
   `orcquota` (it prints the username: read the numbers only).


   | Order | Plan | What | Rows | ORC core-hours | Settings |
   |---|---|---|---|---|---|
   | 1 | `twin-window-1y.json` | the model-based arms with child 4's daily plan (three sparse GPs, qNIPV and UCB), one year, 12 seeds | 60 in 5 jobs | 32 | `TIME=05:00:00 MEM=280G` |
   | 2 | `twin-decade.json` | the cheap arms and the sparse-GP arms with the daily plan, ten years (reports at 1, 2, 5 and 10), 16 seeds | 160 in 13 jobs | 340 | `TIME=20:00:00 MEM=80G` |
   | 3 | `c70-decade.json` | the campaign engine's seven arms, ten years, 16 seeds | 109 in 4 jobs | 13 | `TIME=02:00:00 MEM=16G` |
   | 4 | `twin-gp-decade.json` | the exact-GP qNIPV and UCB with the daily plan, ten years, 16 seeds | 32 in 5 jobs | 880 | `TIME=4-07:00:00 MEM=3536G` |
   | 5 | `twin-gp-asis-1y.json` | qNIPV as written (a decision at every ask: what the daily plan costs in quality), one year, 12 seeds | 12 in 3 jobs | 60 | `TIME=13:00:00 MEM=584G` |

   Put each plan's settings in front of its submit, e.g. `ORC_FACTOR=0.73 TIME=... MEM=... bash
   twin/orc/orc.sh submit twin/out/bench/plans/<plan>.json`, with `TWIN_CROSS_CPU=1` if step 2 needed it.
   `ORC_FACTOR` sets when a job stops starting rows (`TIME` less the longest row and a quarter hour); without it an
   older `orc.sh` assumes 1.5, which for the decade plans leaves a quarter hour. Tier 1 is orders 1 to 3; submit
   tier 2 (order 4 on) only if Sterling's comment asks for it. Set no QOS (ORC chooses). Keep one plan on one CPU
   model where you can (`CONSTRAINT`: `zen3` asks for m12's AMD nodes; `sinfo -o "%P %f"` lists the features), so
   its rows can be rerun on a node like the one that made them. If ORC's factor from step 2 is above 2, say so
   before submitting the decade plans: their longest rows may not fit the limit.
   No GPU job: the arms that would gain from one (the exact GPs) run on the CPU only in child 4's code, and a GPU
   row would not replay bit for bit against the CPU pin (DEC-674).
4. **Watch:** `bash twin/orc/orc.sh status <plan>` shows the queue and what each job has left. A task that failed,
   was cancelled or hit its limit is fixed by running `submit` again: rows are atomic, so only unfinished rows
   rerun. Read a failed task's log in `$RUN_DIR/logs/`. Don't cancel jobs you didn't submit in this session.
5. **Bring back** (on the runner, in this repo's checkout, per plan, as plans finish):
   `ORC_RUN_DIR='$HOME/cnt_hpc/runs/<thread>-<run id>' bash twin/orc/orc.sh fetch twin/out/bench/plans/<plan>.json`
   (add `/twin` to `ORC_RUN_DIR` if the twin has its own subfolder).
   It packs on ORC (rows, each job's `PROVENANCE.json`, environment lock, GP check and manifest, the plan's
   `MANIFEST.csv`, scrubbed logs), copies the tarball over the open connection, folds the rows into
   `twin/out/bench/runs/` with `twin/ci/twin_slices.py fold`, and keeps the manifest, commit and logs in
   `twin/out/bench/orc/<plan>/<stamp>/` with the bundle's sha256. Check `df -h` first.
6. **Check:**
   - rerun three fetched rows, one of each kind: a campaign row, a cheap twin row, and a twin row with the daily
     plan. The smoke plan's rows are the cheapest. If the runner's CPU model is the one in the rows' `env.cpu`,
     run `python -m twin.repro row <run id> <fetched rows file>` on the runner; it must exit 0 (bit for bit).
     Otherwise run them on ORC on a node like the one that made them:
     `CONSTRAINT=<as for the plan> bash twin/orc/orc.sh rerun twin/out/bench/plans/<plan>.json <run id> ...`. Each
     line of the job's log must say `"identical": true`;
   - on the runner: `python -m twin.bench status`, then `python -m twin.bench size`,
     `python twin/orc/brief.py render` and `python -m twin.bench_figures`;
   - commit the rows, the sizing, the brief and the figures on the thread's branch.
7. **Report** in the thread:
   - rows made and left per plan;
   - the GP check's verdict and ORC's factor;
   - the CPU models the rows were made on;
   - the three reruns;
   - the shared clone's HEAD before and after;
   - the figures;
   - the data table CLAUDE.md asks for (what, size, sha256, where each copy lives).

Rules: no QOS; keep the thread short (counts, job ids, tables); never print the ORC username, home paths or the
numeric user id; ask before deleting anything you didn't make.

---

## Expected hours

| Plan | Tier | Arm | Rows | Runner core-h a row | ORC core-h, all its rows | Peak a row (GB) | Basis |
|---|---|---|---|---|---|---|---|
| orc-smoke | smoke | proposed+qnipv-w24 | 1 | 0.10 | 0.1 | 706.2 | measured in the facility to 120 days, then the plan-cost model x 0.55 |
| **orc-smoke** | | **all** | **1** | longest 0.10 | **0.1** | 6.2 | `TIME=02:00:00 MEM=32G`, 0.1 h of wall with 25 jobs |
| twin-window-1y | 1 | proposed+ucb-w24 | 12 | 2.27 | 19.8 | 4.2 | the plan-cost model alone (no row in the facility yet) |
| twin-window-1y | 1 | proposed+qnipv-w24 | 12 | 1.00 | 8.8 | 706.2 | measured in the facility to 120 days, then the plan-cost model x 0.55 |
| twin-window-1y | 1 | proposed+sparse_qnipv-w24 | 12 | 0.18 | 1.6 | 15.8 | measured in the facility to 120 days, then the plan-cost model x 0.30 |
| twin-window-1y | 1 | proposed+sparse_hybrid-w24 | 12 | 0.15 | 1.3 | 9.3 | measured in the facility to 120 days, then the plan-cost model x 0.25 |
| twin-window-1y | 1 | proposed+sparse_ucb-w24 | 12 | 0.12 | 1.1 | 10.4 | measured in the facility to 120 days, then the plan-cost model x 0.21 |
| **twin-window-1y** | | **all** | **60** | longest 2.27 | **32.5** | 54.8 | `TIME=05:00:00 MEM=280G`, 1.7 h of wall with 25 jobs |
| twin-decade | 1 | proposed+sparse_hybrid-w24 | 16 | 11.84 | 138.3 | 9.3 | measured in the facility to 120 days, then the plan-cost model x 0.25 |
| twin-decade | 1 | proposed+sparse_ucb-w24 | 16 | 8.66 | 101.2 | 10.4 | measured in the facility to 120 days, then the plan-cost model x 0.21 |
| twin-decade | 1 | proposed+sparse_qnipv-w24 | 16 | 8.39 | 98.0 | 15.8 | measured in the facility to 120 days, then the plan-cost model x 0.30 |
| twin-decade | 1 | proposed+heuristic | 16 | 0.10 | 1.1 | 1.2 | 1 row to 1 year, its own power law past it |
| twin-decade | 1 | proposed+conventional | 16 | 0.09 | 1.0 | 1.2 | 1 row to 1 year, its own power law past it |
| twin-decade | 1 | proposed+tiered | 16 | 0.07 | 0.8 | 1.2 | 1 row to 1 year, its own power law past it |
| twin-decade | 1 | proposed+sobol | 16 | 0.06 | 0.7 | 1.2 | 1 row to 1 year, its own power law past it |
| twin-decade | 1 | proposed+random | 16 | 0.06 | 0.7 | 1.2 | 1 row to 1 year, its own power law past it |
| twin-decade | 1 | conventional+conventional | 16 | 0.02 | 0.2 | 0.6 | 1 row to 1 year, its own power law past it |
| twin-decade | 1 | conventional+heuristic | 16 | 0.02 | 0.2 | 0.5 | 1 row to 1 year, its own power law past it |
| **twin-decade** | | **all** | **160** | longest 11.84 | **342.3** | 15.8 | `TIME=20:00:00 MEM=80G`, 8.6 h of wall with 25 jobs |
| c70-decade | 1 | qnipv_cost | 15 | 0.22 | 2.4 |  | campaign-engine rows to 10 years |
| c70-decade | 1 | qnipv | 15 | 0.21 | 2.3 |  | campaign-engine rows to 10 years |
| c70-decade | 1 | ucb | 16 | 0.18 | 2.1 |  | campaign-engine rows to 1 year, past it the ten-year curve of qnipv |
| c70-decade | 1 | ei | 16 | 0.17 | 2.0 |  | campaign-engine rows to 1 year, past it the ten-year curve of qnipv |
| c70-decade | 1 | grid | 16 | 0.13 | 1.6 |  | campaign-engine rows to 1 year, past it the ten-year curve of sobol |
| c70-decade | 1 | hybrid | 16 | 0.13 | 1.5 |  | campaign-engine rows to 1 year, past it the ten-year curve of qnipv |
| c70-decade | 1 | sobol | 15 | 0.12 | 1.3 |  | campaign-engine rows to 10 years |
| **c70-decade** | | **all** | **109** | longest 0.22 | **13.1** | 1.2 | `TIME=02:00:00 MEM=16G`, 0.2 h of wall with 25 jobs |
| twin-gp-decade | 2 | proposed+ucb-w24 | 16 | 62.47 | 729.7 | 4.2 | the plan-cost model alone (no row in the facility yet) |
| twin-gp-decade | 2 | proposed+qnipv-w24 | 16 | 13.20 | 154.2 | 706.2 | measured in the facility to 120 days, then the plan-cost model x 0.55 |
| **twin-gp-decade** | | **all** | **32** | longest 62.47 | **883.8** | 706.2 | `TIME=4-07:00:00 MEM=3536G`, 45.6 h of wall with 25 jobs |
| twin-gp-asis-1y | 2 | proposed+qnipv | 12 | 6.86 | 60.1 | 1493.9 | measured in the facility to 105 days, then the plan-cost model x 0.53 |
| **twin-gp-asis-1y** | | **all** | **12** | longest 6.86 | **60.1** | 115.5 | `TIME=13:00:00 MEM=584G`, 5 h of wall with 25 jobs |

How the hours are estimated (`twin/sizing.py` `twin_estimate`; measured rows in `twin/out/bench/runs/`, plan costs in
`twin/out/bench/decision_cost*.json`):

- **Where measured:** this runner (Intel(R) Xeon(R) 6975P-C: two physical cores, four hardware threads), one thread a row under the portable pin (`twin/repro.py`), so CPU seconds are the work. The plan costs were measured two at a time, and the calibration rows ran in two lanes, each pinned to its own physical core. The 120-day `tiny_twin` rows shared the cores with up to three other jobs, so theirs may read high (on the safe side). The rows are listed under "The rows the sizes rest on".
- **The plan-cost model** (`twin/decision_cost.py`, `decision_cost.json`). It uses a ten-year history of the autonomous cell on child 2's truth: 55,000 results and 52,000 asks of the policy over 10 years, ready on day 90.83. With child 4's daily plan (24 h window, 16 runs) the asks become 6,300 plans. A plan was timed at 860 to 87,000 tested stripes: 3.1 to 28.5 CPU-s for the sparse GPs and 8.6 to 39.0 for exact-GP qNIPV and UCB at steady state, with a refit at every 20 % of growth. Past the largest size, the cost follows the last measured segment's power. qNIPV as written (a plan at every ask) has its own plan costs (`decision_cost_asis.json`).
- **Calibrated in the facility.** Each model-based arm's policy seconds are measured inside child 1's facility up to its longest committed row and follow the model beyond it, scaled by the measured over the modeled seconds (qnipv 0.53, sparse_qnipv-w24 0.30, sparse_ucb-w24 0.21, sparse_hybrid-w24 0.25, qnipv-w24 0.55). The factor is below 1 because the facility often asks for a plan with nothing new to learn (a catalyst lot changed, a window closed), and child 4's policies answer those without a refit.
- **Cheap arms and the manual lab:** one-year rows (seed 0), extrapolated with their own cost-a-day power law. The scoring adds one exact-GP fit per report year (22 CPU-s, the median over the one-year rows). **Campaign engine:** ten-year rows of sobol, qnipv and qnipv_cost (seed 0); grid, ucb, ei and hybrid from their one-year rows, scaled past a year by the ten-year curve of their kind (Sobol for grid, qNIPV for the GP arms). The rows made on the AMD runner record wall seconds only, with three to six rows sharing four cores, so they overstate the work by up to about 1.5 times (kept as margin).
- **ORC:** an ORC core takes 0.73 times the runner's time. This was measured on AMD EPYC 7763 64-Core Processor nodes (m12 (zen3)) in the ORC session of 2026-12-14: the GP check took 83 to 95 s in 3 jobs, against 130 s on the runner (0.64 to 0.73). The sizes take the largest ratio (the safe side). Rows made on ORC count at the seconds they took there. `TIME` covers a plan's longest row on ORC with a fifth to spare plus half an hour, so short plans get short jobs, which Slurm starts sooner and spreads over more nodes; a row whose horizon is more than three times the longest its arm was measured to (or whose arm has no row) gets twice its estimate instead, since a row is atomic and one cut off at `TIME` is lost whole. Jobs are still packed to the fifth-more budget, so the wider limit is slack, not room for more rows. `MEM` covers four rows at their peak taken to the row's horizon (below) with a quarter to spare. If a later session measures a factor above 2, cut the decade plans again before submitting them (`python twin/orc/brief.py plans` after updating `twin/out/bench/orc_factor.json`).
- **Memory:** an exact-GP daily-plan row keeps what each of its fits leaves behind: 6.3 GB at day 120 after 50 fits on the runner, and ORC's first calibration copy of the 200-day row passed 27 GB and was killed at its 32 GB, while one plan alone stays near 4 GB at any data size. So `MEM` takes each row's peak to its horizon: about 55 GB a row at a year, and 710 GB at ten years. Tier 2's exact-GP decade therefore needs more than an m12 node's 512 GB a row, and can't run until child 4's exact-GP code frees what a fit leaves; the sparse arms grow far less.
- **What is least certain:** decade rows past the largest measured size (they end near 160,000 stripes), and calibrations made on rows of 105 days to 1 year. Rows record their CPU seconds at every plan, so the first fetched decade rows resize the rest (`python -m twin.bench size`).

### The rows the sizes rest on

Every arm the plans run, with the committed rows `twin/sizing.py` takes it from (for the twin, the arm's longest
rows; for the campaign engine, every row of the arm, averaged at each checkpoint). The rows are in
`twin/out/bench/runs/`, and each records its seeds, environment, CPU model and code tree.

| Arm | Rows the sizing uses | Horizon | Seconds a row | Peak a row (GB) | Made on | At commit |
|---|---|---|---|---|---|---|
| twin:proposed+sparse_qnipv-w24 | seeds 0 to 1 (2) | 120 days | 43 CPU | 0.6 | AMD EPYC 7763 64-Core Processor, Intel Xeon 6975P-C | 6a7b648, cd99929 |
| twin:proposed+sparse_ucb-w24 | seed 0 | 120 days | 27 CPU | 0.5 | AMD EPYC 7763 64-Core Processor | 6a7b648 |
| twin:proposed+sparse_hybrid-w24 | seed 0 | 120 days | 32 CPU | 0.5 | AMD EPYC 7763 64-Core Processor | 6a7b648 |
| twin:proposed+qnipv-w24 | seed 0 | 120 days | 353 CPU | 6.2 | Intel Xeon 6975P-C | cd99929 |
| twin:proposed+ucb-w24 | none (the plan-cost model alone) | | | | | |
| twin:proposed+random | seed 0 | 1 year | 30 CPU (8 simulation) | 1.2 | Intel Xeon 6975P-C | 3e989d2 |
| twin:proposed+sobol | seed 0 | 1 year | 30 CPU (9 simulation) | 1.2 | Intel Xeon 6975P-C | 3e989d2 |
| twin:proposed+heuristic | seed 0 | 1 year | 29 CPU (8 simulation) | 1.2 | Intel Xeon 6975P-C | 3e989d2 |
| twin:proposed+tiered | seed 0 | 1 year | 30 CPU (8 simulation) | 1.2 | Intel Xeon 6975P-C | 3e989d2 |
| twin:proposed+conventional | seed 0 | 1 year | 20 CPU (10 simulation) | 1.2 | Intel Xeon 6975P-C | 3e989d2 |
| twin:conventional+conventional | seed 0 | 1 year | 12 CPU (1 simulation) | 0.6 | Intel Xeon 6975P-C | 3e989d2 |
| twin:conventional+heuristic | seed 0 | 1 year | 16 CPU (1 simulation) | 0.5 | Intel Xeon 6975P-C | 3e989d2 |
| c70:grid | seed 0 | 1 year | 150 CPU | 1.0 | Intel Xeon 6975P-C | a9a0c14 |
| c70:ucb | seeds 0 to 11 (12) | 1 year | 238 wall (no CPU record) |  | AMD EPYC 9V45 | 901fc19 |
| c70:ucb | seed 1 | 800 runs | 117 wall (no CPU record) |  | AMD EPYC 9V45 | 901fc19 |
| c70:ucb | seed 0 | 400 runs | 48 CPU | 0.5 | Intel Xeon 6975P-C | 67c99fa |
| c70:ei | seeds 0 to 11 (12) | 1 year | 234 wall (no CPU record) |  | AMD EPYC 9V45 | 901fc19 |
| c70:ei | seed 0 | 400 runs | 43 CPU | 0.6 | Intel Xeon 6975P-C | 67c99fa |
| c70:hybrid | seed 0 | 1 year | 175 CPU | 1.2 | Intel Xeon 6975P-C | a9a0c14 |
| c70:sobol | seed 0 | 10 years | 425 wall (no CPU record) |  | AMD EPYC 9V45 | 901fc19 |
| c70:sobol | seeds 0 to 1 (2) | 60 runs | 14 CPU | 0.4 | AMD EPYC 7763 64-Core Processor | 6a7b648 |
| c70:qnipv | seed 0 | 10 years | 760 wall (no CPU record) |  | AMD EPYC 9V45 | 901fc19 |
| c70:qnipv | seeds 0 to 11 (12) | 1 year | 285 wall (no CPU record) |  | AMD EPYC 9V45 | 901fc19 |
| c70:qnipv | seed 1 | 800 runs | 96 wall (no CPU record) |  | AMD EPYC 9V45 | 901fc19 |
| c70:qnipv | seed 0 | 400 runs | 43 CPU | 0.5 | Intel Xeon 6975P-C | 67c99fa |
| c70:qnipv | seeds 0 to 1 (2) | 60 runs | 17 CPU | 0.4 | AMD EPYC 7763 64-Core Processor | 6a7b648 |
| c70:qnipv_cost | seed 0 | 10 years | 812 wall (no CPU record) |  | AMD EPYC 9V45 | 901fc19 |
| twin:proposed+qnipv | seed 0 | 105 days | 488 CPU | 6.3 | AMD EPYC 7763 64-Core Processor | 6a7b648 |

## Cross-CPU: what replays bit for bit, and where

Under the portable pin, a row replays bit for bit on a machine with the same CPU model as the one that made it
(recorded in each row's `env.cpu`). Between AMD EPYC and Intel Xeon CPUs, torch's CPU kernels (matrix products and
elementwise math) differ in the last bits, and a GP campaign's fits and then its decisions drift. On this runner (an Intel(R) Xeon(R) 6975P-C), the three GP rows made on an AMD EPYC
9V45 under the same pin and code all reran differently. byu-vcl's own kernel probe agrees: it matches its AMD
reference in numpy, scipy, OpenBLAS and whole GP fits, and not in torch's BLAS and math. The evidence and what was
tried are in `twin/out/checks/cross_cpu/README.md`. Rows from different CPUs are still valid replicates of their
seeds, and every row records its CPU. Step 2 therefore accepts a node of another model only when nothing but torch's
arithmetic differs, and step 6 reruns ORC's rows on ORC's own CPU model.

## What comes back, and where it goes

- **Rows:** one JSON line per run (seeds, environment, code tree and commit, CPU seconds, peak memory, the cost of
  every decision, the reports at 1, 2, 5 and 10 years, the best-so-far curve). By the measured sizes of the committed
  rows, the plans bring back about 6 MB. That goes in the repo (`twin/out/bench/runs/`), under CLAUDE.md's
  50 MB a campaign, with no Zenodo record needed.
- **Provenance per job:** `PROVENANCE.json` (job id, array task, partition, node type and CPU, start and end UTC,
  commit, command line, pin, the environment lock's sha256, and every input and output with size and sha256) and
  `env-lock.txt` (`pip freeze`, `conda list --explicit`, `module list`); the plan's `MANIFEST.csv` lists every file
  and where each copy lives. These come back in the tarball and stay in `twin/out/bench/orc/<plan>/<stamp>/`.
- **Logs:** scrubbed of home paths, the username, the numeric user id and host names by `twin_orc.py scrub` before
  packing; rows are scanned and a mention fails the pack.
- **ORC scratch:** working space only. A plan counts as kept once its fold is committed and the bundle's sha256 is in
  the repo.

## How the results fold in

`twin/ci/twin_slices.py fold` appends each fetched row whose run id isn't already in
`twin/out/bench/runs/<experiment>.jsonl` (idempotent, so a second fetch adds only new rows). Everything downstream
reads those files: the sizing (`python -m twin.bench size`), the figures (`python -m twin.bench_figures`) and child
6's comparison (`twin/report/compare.py`, through its `from_bench`).
