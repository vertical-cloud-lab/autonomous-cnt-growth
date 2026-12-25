<!-- Rendered by `python twin/orc/brief.py render` from BRIEF.template.md, twin/out/bench/sizing.json and the plan files; edit the template, not this file. -->
# Brief for an approval-gated ORC session: the CNT twin's grid (ready to post)

> **Provisional (issue 72, 2026-12-25).** The Bayesian-optimization arms behind this brief's hours and memory had two faults: runs that had landed stayed pending in the twin's facility (`Policy.inflight()` matched by recipe, not by request), and the acquisition function was scored on a fixed candidate list instead of being optimized. Both are fixed; until they are redone, treat them as provisional. Status and the full list: [`twin/PROVISIONAL.md`](../PROVISIONAL.md). The plan for the fixed code is [`FIX_PLAN.md`](FIX_PLAN.md).

Sterling: to start the session, post the text between the two rules below as a comment on PR 77, once the stacked
PR from issue 72's resumed child 5 is merged into `claude/twin-repro`, so the session's commits land there. If
another run is still pushing to PR 77, post it on issue 72 instead (CLAUDE.md, "BYU supercomputer"). Begin the
comment with the ORC handle (the usual Claude handle with `-orc` added; named in words here on purpose). Approve the
run in the `byu-rc` environment, then give it the verification code when it asks.

**Size:** tier 1 is about 2,800 ORC core-hours of CPU work, no GPUs (1,600 on the runner's
cores; ORC's cores take 1.73 times the runner's time, as measured in the ORC session of 2026-12-18). Tier 2, which Sterling may add,
is 100,000 more. The table under "Expected hours" breaks it down. With 25 four-core jobs at once, tier 1 takes
about 220 hours of wall time, set by its longest single row (224.1 hours on ORC). Every number is an estimate from rows measured on the runner and on ORC ("The rows the sizes rest on").

**Why ORC:** the twin's model-based arms ask the policy 5,200 times a simulated year (after almost every result). With child 4's daily plan, the asks become 630 plans a year, and a plan costs 3 to 28 CPU-s for a sparse GP and 9 to 39 for an exact GP. Measured inside the facility, many plans are cheaper than that (nothing new has landed). A one-year row of an exact-GP arm takes 5.3 to 129.5 runner-hours, and a decade row of a sparse GP 0.3 to 0.4 runner-hours. The grid's 27 tier-1 rows are far more than the runner's two cores can do. The runner and the first ORC session made the smoke rows and the rows that size the grid; the grid is this brief.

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
   job may ask for with no QOS set: plan `twin-window-1y` needs `--time=20-19:00:00` (its longest row is about 220 hours on ORC). Rows are atomic, so a row longer than the
   limit never finishes and only burns its hours. If the limit is shorter than a plan's `TIME`, cut that plan again on
   the runner for the limit: `python -m twin.bench plan <its experiments> --name <plan> --workers 4 --hours <limit in
   hours / 1.73>` leaves out the rows that can't finish (it lists them as too long). Commit it, submit that, and list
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
   | 1 | `twin-window-1y.json` | the model-based arms with child 4's daily plan (three sparse GPs, qNIPV and UCB), one year, 12 seeds | 24 in 2 jobs | 2,800 | `TIME=20-19:00:00 MEM=24G` |
   | 2 | `twin-decade.json` | the cheap arms and the sparse-GP arms with the daily plan, ten years (reports at 1, 2, 5 and 10), 16 seeds | 0 in 13 jobs | 0 | `TIME=02:00:00 MEM=16G` |
   | 3 | `c70-decade.json` | the campaign engine's seven arms, ten years, 16 seeds | 3 in 4 jobs | 0 | `TIME=02:00:00 MEM=16G` |
   | 4 | `twin-gp-decade.json` | the exact-GP qNIPV and UCB with the daily plan, ten years, 16 seeds | 32 in 5 jobs | 100,000 | `TIME=569-19:00:00 MEM=24G` |
   | 5 | `twin-gp-asis-1y.json` | qNIPV as written (a decision at every ask: what the daily plan costs in quality), one year, 12 seeds | 12 in 3 jobs | 60 | `TIME=13:00:00 MEM=24G` |

   Put each plan's settings in front of its submit, e.g. `ORC_FACTOR=1.73 TIME=... MEM=... bash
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
| orc-smoke | smoke | proposed+qnipv-w24 | 1 | 0.10 | 0.2 | 3.9 | measured in the facility to 200 days, then the plan-cost model x 2.96 |
| **orc-smoke** | | **all** | **1** | longest 0.10 | **0.2** | 3.9 | `TIME=02:00:00 MEM=24G`, 0.2 h of wall with 25 jobs |
| twin-window-1y | 1 | proposed+ucb-w24 | 12 | 129.52 | 2,688.8 | 4.2 | measured in the facility to 120 days, then the plan-cost model x 57.03 (the factor from day 108 on, past the switch to one tabulated posterior) |
| twin-window-1y | 1 | proposed+qnipv-w24 | 12 | 5.34 | 110.8 | 3.9 | measured in the facility to 200 days, then the plan-cost model x 2.96 |
| **twin-window-1y** | | **all** | **24** | longest 129.52 | **2,799.6** | 4.2 | `TIME=20-19:00:00 MEM=24G`, 224.1 h of wall with 25 jobs |
| **twin-decade** | | **all** | **0** | longest 0.00 | **0.0** | 0.0 | `TIME=02:00:00 MEM=16G`, 0 h of wall with 25 jobs |
| c70-decade | 1 | grid | 3 | 0.06 | 0.3 |  | campaign-engine rows to 10 years |
| **c70-decade** | | **all** | **3** | longest 0.06 | **0.3** | 1.6 | `TIME=02:00:00 MEM=16G`, 0.1 h of wall with 25 jobs |
| twin-gp-decade | 2 | proposed+ucb-w24 | 16 | 3560.17 | 98,545.5 | 4.2 | measured in the facility to 120 days, then the plan-cost model x 57.03 (the factor from day 108 on, past the switch to one tabulated posterior) |
| twin-gp-decade | 2 | proposed+qnipv-w24 | 16 | 70.79 | 1,959.5 | 3.9 | measured in the facility to 200 days, then the plan-cost model x 2.96 |
| **twin-gp-decade** | | **all** | **32** | longest 3560.17 | **100,505.0** | 4.2 | `TIME=569-19:00:00 MEM=24G`, 6159.1 h of wall with 25 jobs |
| twin-gp-asis-1y | 2 | proposed+qnipv | 12 | 2.90 | 60.2 | 3.9 | measured in the facility to 105 days, then the plan-cost model x 0.22 |
| **twin-gp-asis-1y** | | **all** | **12** | longest 2.90 | **60.2** | 3.9 | `TIME=13:00:00 MEM=24G`, 5 h of wall with 25 jobs |

How the hours are estimated (`twin/sizing.py` `twin_estimate`; measured rows in `twin/out/bench/runs/`, plan costs in
`twin/out/bench/decision_cost*.json`):

- **Where measured:** this runner (Intel(R) Xeon(R) 6975P-C: two physical cores, four hardware threads), one thread a row under the portable pin (`twin/repro.py`), so CPU seconds are the work. The plan costs were measured two at a time, and the calibration rows ran in two lanes, each pinned to its own physical core. The 120-day `tiny_twin` rows shared the cores with up to three other jobs, so theirs may read high (on the safe side). The rows are listed under "The rows the sizes rest on".
- **The plan-cost model** (`twin/decision_cost.py`, `decision_cost.json`). It uses a ten-year history of the autonomous cell on child 2's truth: 55,000 results and 52,000 asks of the policy over 10 years, ready on day 90.83. With child 4's daily plan (24 h window, 16 runs) the asks become 6,300 plans. A plan was timed at 860 to 87,000 tested stripes: 3.1 to 28.5 CPU-s for the sparse GPs and 8.6 to 39.0 for exact-GP qNIPV and UCB at steady state, with a refit at every 20 % of growth. Past the largest size, the cost follows the last measured segment's power. qNIPV as written (a plan at every ask) has its own plan costs (`decision_cost_asis.json`).
- **Calibrated in the facility.** Each model-based arm's policy seconds are measured inside child 1's facility up to its longest committed row and follow the model beyond it, scaled by the measured over the modeled seconds (qnipv 0.22, qnipv-w24 2.96, ucb-w24 57.03). A factor below 1 means the facility often asks for a plan with nothing new to learn (a catalyst lot changed, a window closed), which child 4's policies answer without a refit; above 1, the arm's plans cost more inside the facility than on the replayed history. Exact-GP ucb-w24 takes the factor only from the part of the row past 512 tested stripes, where child 4's code switches to one tabulated posterior a plan: below it, every candidate is scored jointly with every pending run, a fixed cost the plan-cost model doesn't describe (DEC-677).
- **Cheap arms and the manual lab:** one-year rows (seed 0), extrapolated with their own cost-a-day power law. The scoring adds one exact-GP fit per report year (31 CPU-s, the median over the one-year rows). **Campaign engine:** ten-year rows of sobol, grid, qnipv, qnipv_cost, ucb, ei and hybrid (seed 0). The rows made on the AMD runner record wall seconds only, with three to six rows sharing four cores, so they overstate the work by up to about 1.5 times (kept as margin).
- **ORC:** an ORC core takes 1.73 times the runner's time. This was measured on AMD EPYC 7763 64-Core Processor nodes (m12 (zen3)) in the ORC session of 2026-12-18: the GP check took 81 to 102 s in 8 jobs, against 130 s on the runner (0.62 to 0.78); proposed+qnipv-w24 seed 0 took 611 CPU-s to day 120 against 353 on the runner (1.73; 401 and 402 results by then); proposed+sparse_qnipv-w24 seed 0 took 28 CPU-s to day 120 against 21 on the runner (1.33; 378 and 401 results by then). The sizes take the largest ratio (the safe side). Rows made on ORC count at the seconds they took there. `TIME` covers a plan's longest row on ORC with a fifth to spare plus half an hour, so short plans get short jobs, which Slurm starts sooner and spreads over more nodes; a row whose horizon is more than three times the longest its arm was measured to (or whose arm has no row) gets twice its estimate instead, since a row is atomic and one cut off at `TIME` is lost whole. Jobs are still packed to the fifth-more budget, so the wider limit is slack, not room for more rows. `MEM` covers four rows at their peak (below) with a quarter to spare. If a later session measures a factor above 2, cut the decade plans again before submitting them (`python twin/orc/brief.py plans` after updating `twin/out/bench/orc_factor.json`).
- **Memory:** until issue 72's fix (after PR 102), an exact-GP row kept every model it had fitted, with the n-by-n caches its predictions had built: 6.3 GB at day 120 after 50 fits on the runner, and ORC's first calibration copy of the 200-day row passed 27 GB and was killed at its 32 GB (the finished copy peaked at 74 GB). GPyTorch makes every model a reference cycle, and under Python 3.14 the cycle collector never reached them during a row. Each fit now frees the model it replaces (`twin/surrogates.py`, `release`) and the rows come out the same bit for bit: on the runner, qNIPV with the daily plan stayed under 1.7 GB to day 95 and day 120 (seeds 1 and 0), where it had reached 12.1 and 6.5 GB (`twin/out/checks/memory/`). So a row's memory no longer grows with its horizon: `MEM` takes one plan's measured peak, 3.9 GB for exact-GP qNIPV and 4.2 GB for UCB at any data size (`decision_cost.json`), so about 4.2 GB a row at a year and 4.2 GB at ten years (it was 180 and 2,300 GB). Memory no longer keeps tier 2's exact-GP decade off ORC; CPU time does. A qNIPV decade row is 120 ORC core-hours (5.1 days on one core), or about 13 days if the estimate is 2.6 times low past day 200, as issue 84's session found; a UCB decade row is 6,200 (260 days), far past any job's time limit. Rows made before the fix (every committed exact-GP row, and any made from a plan cut before it) still replay bit for bit; only their recorded peaks read high. These sizes hold only for plans cut on the fixed code: a plan cut before it (every plan now in `twin/out/bench/plans/`, code tree 622b4eb1e1499b99, and issue 84's one-year reruns) runs the old code, whose exact-GP rows still grow (about 180 GB a row at a year), so cut such a plan again first (`orc.sh submit` refuses a plan from another code tree) or keep the memory it was given. The sparse arms were not changed: their decade rows peak at 12 to 20 GB.
- **What is least certain:** decade rows past the largest measured size (they end near 160,000 stripes), and calibrations made on rows of 105 days to 200 days. Rows record their CPU seconds at every plan, so the first fetched decade rows resize the rest (`python -m twin.bench size`).

### The rows the sizes rest on

Every arm the plans run, with the committed rows `twin/sizing.py` takes it from (for the twin, the arm's longest
rows; for the campaign engine, every row of the arm, averaged at each checkpoint). The rows are in
`twin/out/bench/runs/`, and each records its seeds, environment, CPU model and code tree.

| Arm | Rows the sizing uses | Horizon | Seconds a row | Peak a row (GB) | Made on | At commit |
|---|---|---|---|---|---|---|
| twin:proposed+qnipv-w24 | seed 0 | 200 days | 13,366 CPU | 72.0 | AMD EPYC 7763 64-Core Processor | 431fb61 |
| twin:proposed+ucb-w24 | seed 0 | 120 days | 55,846 CPU | 14.3 | AMD EPYC 7763 64-Core Processor | 6a7b648 |
| c70:grid | seeds 0 to 15 (13) | 10 years | 369 CPU | 1.6 | AMD EPYC 7763 64-Core Processor | 27da30b |
| c70:grid | seed 0 | 1 year | 150 CPU | 1.0 | Intel Xeon 6975P-C | a9a0c14 |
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
  rows, the plans bring back about 2 MB. That goes in the repo (`twin/out/bench/runs/`), under CLAUDE.md's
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
