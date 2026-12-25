# Brief for an approval-gated ORC session: the CNT twin's grid (ready to post)

> **Provisional (issue 72, 2026-12-25).** The Bayesian-optimization arms behind this brief's hours and memory had two faults: runs that had landed stayed pending in the twin's facility (`Policy.inflight()` matched by recipe, not by request), and the acquisition function was scored on a fixed candidate list instead of being optimized. The fixes are in progress on issue 72; until they are redone, treat them as provisional. Status and the full list: [`twin/PROVISIONAL.md`](../PROVISIONAL.md).

Sterling: to start the session, post the text between the two rules below as a comment on PR 77, once the stacked
PR from issue 72's resumed child 5 is merged into `claude/twin-repro`, so the session's commits land there. If
another run is still pushing to PR 77, post it on issue 72 instead (CLAUDE.md, "BYU supercomputer"). Begin the
comment with the ORC handle (the usual Claude handle with `-orc` added; named in words here on purpose). Approve the
run in the `byu-rc` environment, then give it the verification code when it asks.

**Size:** tier 1 is about {{TOTAL_ORC_H}} ORC core-hours of CPU work, no GPUs ({{TOTAL_RUNNER_H}} on the runner's
cores; {{ORC_SPEED}}). Tier 2, which Sterling may add,
is {{TIER2_ORC_H}} more. The table under "Expected hours" breaks it down. With 25 four-core jobs at once, tier 1 takes
about {{WALL_25}} hours of wall time, set by its longest single row ({{LONGEST_H}} hours on ORC). {{SIZE_BASIS}}

**Why ORC:** {{WHY_ORC}}. {{WHO_MEASURED}}; the grid is this brief.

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
   job may ask for with no QOS set: plan {{LONG_PLAN}} needs {{LONG_TIME}}. Rows are atomic, so a row longer than the
   limit never finishes and only burns its hours. If the limit is shorter than a plan's `TIME`, cut that plan again on
   the runner for the limit: `python -m twin.bench plan <its experiments> --name <plan> --workers 4 --hours <limit in
   hours / {{ORC_FACTOR}}>` leaves out the rows that can't finish (it lists them as too long). Commit it, submit that, and list
   the rows left out. Also report the CPU models and features per partition (`sinfo -o "%P %f"`).
1. **Setup** (login node; compute nodes have no internet): `bash $RUN_DIR/repo/twin/orc/orc.sh setup`. It builds
   the conda environment `cnt-twin` (Python 3.14.4, torch 2.15.0 CPU, `twin/requirements.txt`) once and prints the
   versions. Then `conda activate cnt-twin && cd $RUN_DIR/repo && python -m twin.repro env`: the pin must read
   `portable` with no problems. Report the versions and the CPU.
2. **Smoke test** (about 15 minutes): `TIME=01:00:00 MEM={{SMOKE_MEM}} bash twin/orc/orc.sh submit
   twin/out/bench/plans/orc-smoke.json` (the 16 GB default is too little: on 2026-12-14 the exact-GP row's four
   worker processes went past it).
   Each task first runs the GP determinism check against the runner's reference (`twin/out/checks/gpcheck.json`,
   made on an {{REF_CPU}}). Read the verdict at the top of each task's log in `$RUN_DIR/logs/`:
   - **"match", or "Accepted"** (byu-vcl's rule): ORC computes what the runner computed. Go on.
   - **"GP check exit 1 ... no rows made here", with only `torch_blas`, `torch_math` and `gp_fit` in its "probe groups
     that differ"** and a CPU of another model than the reference's: this is the known cross-CPU caveat. torch's
     CPU kernels give different last bits on AMD EPYC and Intel Xeon even under the portable pin, so a GP
     campaign's fits, and then its decisions, drift from the runner's (`twin/out/checks/cross_cpu/README.md`). Report it, submit the smoke plan
     again with `TWIN_CROSS_CPU=1` in front, and use `TWIN_CROSS_CPU=1` for every submit from then on. Rows made
     there replay bit for bit on ORC's CPU model, not on the runner's.
   - **Anything else** (numpy, scipy, OpenBLAS or the virtual lab differs, the pin has problems, versions differ):
     **stop and report.** The pin is not in force there, and the grid must not run.

   Report the check's seconds: ORC's factor is those seconds over the runner's {{GPCHECK_S}} s. Then fetch the smoke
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
{{PLAN_TABLE}}

   Put each plan's settings in front of its submit, e.g. `ORC_FACTOR={{ORC_FACTOR}} TIME=... MEM=... bash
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

{{HOURS_TABLE}}

How the hours are estimated (`twin/sizing.py` `twin_estimate`; measured rows in `twin/out/bench/runs/`, plan costs in
`twin/out/bench/decision_cost*.json`):

{{HOURS_NOTES}}

### The rows the sizes rest on

Every arm the plans run, with the committed rows `twin/sizing.py` takes it from (for the twin, the arm's longest
rows; for the campaign engine, every row of the arm, averaged at each checkpoint). The rows are in
`twin/out/bench/runs/`, and each records its seeds, environment, CPU model and code tree.

{{ROWS_TABLE}}

## Cross-CPU: what replays bit for bit, and where

Under the portable pin, a row replays bit for bit on a machine with the same CPU model as the one that made it
(recorded in each row's `env.cpu`). Between AMD EPYC and Intel Xeon CPUs, torch's CPU kernels (matrix products and
elementwise math) differ in the last bits, and a GP campaign's fits and then its decisions drift. On this runner (an {{REF_CPU}}), the three GP rows made on an AMD EPYC
9V45 under the same pin and code all reran differently. byu-vcl's own kernel probe agrees: it matches its AMD
reference in numpy, scipy, OpenBLAS and whole GP fits, and not in torch's BLAS and math. The evidence and what was
tried are in `twin/out/checks/cross_cpu/README.md`. Rows from different CPUs are still valid replicates of their
seeds, and every row records its CPU. Step 2 therefore accepts a node of another model only when nothing but torch's
arithmetic differs, and step 6 reruns ORC's rows on ORC's own CPU model.

## What comes back, and where it goes

- **Rows:** one JSON line per run (seeds, environment, code tree and commit, CPU seconds, peak memory, the cost of
  every decision, the reports at 1, 2, 5 and 10 years, the best-so-far curve). By the measured sizes of the committed
  rows, the plans bring back about {{DATA_MB}} MB. That goes in the repo (`twin/out/bench/runs/`), under CLAUDE.md's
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
