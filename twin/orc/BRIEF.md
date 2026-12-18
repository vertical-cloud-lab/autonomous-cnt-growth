# Brief for an approval-gated ORC session: the CNT twin's grid (ready to post)

Sterling: to start the session, post the text between the two rules below as a comment on issue 72 (or PR 77).
Begin the comment with the ORC handle (the usual Claude handle with `-orc` added; named in words here on purpose).
Approve the run in the `byu-rc` environment, then give it the verification code when it asks.

**Size:** tier 1 is about {{TOTAL_ORC_H}} ORC core-hours of CPU work, no GPUs ({{TOTAL_RUNNER_H}} on the runner's
cores; ORC's cores are taken as 1.5 times slower until the smoke job measures it). Tier 2, which Sterling may add,
is {{TIER2_ORC_H}} more. The table under "Expected hours" breaks it down. With 25 four-core jobs at once, tier 1 takes
about {{WALL_25}} hours of wall time, set by its longest single row ({{LONGEST_H}} hours on ORC).

**Why ORC:** the twin's model-based arms decide about 4,000 times in a simulated year as written (the facility asks
the policy after almost every result), and one decision costs 5 to 8 CPU-seconds for a sparse GP and 11 to 250 for an
exact GP. With child 4's daily plan (a 24 h decision window, 16 runs a plan) the year's asks become 489 decisions and
a plan costs about what one decision did, so a sparse-GP year takes about an hour and a decade about a day. The
runner made the cheap arms' grid; the model-based arms' rows are this brief.

**Sharing the session.** Two other briefs are waiting for ORC, and one session can carry all three, each in its own
folder (CLAUDE.md, "BYU supercomputer"). The twin's jobs take longest, so submit them first, then the others:

| Brief | Where | When | Size |
|---|---|---|---|
| The coupled heat, flow and chemistry campaign for the reaction cell | [`simulation/coupled-cht/orc/BRIEF.md`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/claude/video-v3/simulation/coupled-cht/orc/BRIEF.md) on `claude/video-v3` (PR 70) | any time | about 130 core-hours of CPU (about 260 allocated), no GPUs, 4 to 6 h of wall time |
| The MLIP fetch (j1b, j1c and j2's results) | [`simulation/mlip/orc/BRIEF.md`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/claude/simulation-wave/simulation/mlip/orc/BRIEF.md) on `claude/simulation-wave` (PR 42) | once j2's last tasks end, estimated at 15:00 UTC on 2026-12-14 | a fetch, no new compute; encrypted bundles per CLAUDE.md |
| This brief: the twin's grid | `twin/orc/BRIEF.md` on `claude/twin-repro` (PR 77) | any time | as above |

If the session starts before 2026-12-14 15:00 UTC, it submits the twin's and the coupled-heat-flow jobs, and the MLIP
fetch waits for a later session (or the same one, if it is still open then).

---

**ORC run: the CNT twin's benchmark grid (`twin/`, PR 77).** Work in your run folder
`~/cnt_hpc/runs/<thread>-<run id>` with a worktree of `claude/twin-repro` at the commit this brief was posted from
(CLAUDE.md, "BYU supercomputer"). Every step goes through `twin/orc/orc.sh`, whose header lists its commands; it
keeps each plan in its own folder under `<run folder>/twin/`, with one worktree per job at the plan's commit.

0. **Check:** `ssh -O check orc`. Then the time limits: `sinfo -h -o "%P %l"` and
   `sacctmgr -nP show qos format=name,maxwall`. Report the longest `--time` a CPU job may ask for with no QOS set:
   plan {{LONG_PLAN}} needs {{LONG_TIME}}. If the limit is shorter, submit that plan with the limit anyway and say so:
   rows are atomic, so a row longer than the limit never finishes, and the thread decides what to drop.
1. **Setup** (login node; compute nodes have no internet): `bash <run folder>/repo/twin/orc/orc.sh setup`. It builds
   the conda environment `cnt-twin` (Python 3.14.4, torch 2.15.0 CPU, `twin/requirements.txt`) once and prints the
   versions. Then `conda activate cnt-twin && cd <run folder>/repo && python -m twin.repro env`: the pin must read
   `portable` with no problems. Report the versions and the CPU.
2. **Smoke test** (about 15 minutes): `TIME=01:00:00 bash twin/orc/orc.sh submit twin/out/bench/plans/orc-smoke.json`.
   Each task first runs the GP determinism check against the runner's reference (`twin/out/checks/gpcheck.json`):
   `accept` must say it matches. If it doesn't, **stop and report**: rows from ORC would not be comparable with the
   runner's, and the grid must not run. Report the check's seconds: ORC's factor is those seconds over the runner's
   112 s. Then fetch the smoke plan (step 5) so the runner can rerun its rows.
3. **Submit, in this order** (`orc.sh submit` is safe to repeat; it submits only jobs with runs left):

   | Order | Plan | What | Rows | ORC core-hours | Settings |
   |---|---|---|---|---|---|
{{PLAN_TABLE}}

   Tier 1 is orders 1 to 3; submit tier 2 (order 4 on) only if Sterling's comment asks for it. Set no QOS (ORC
   chooses). `CONSTRAINT=zen3` asks for m12's AMD nodes if m8's Xeons are slow. If ORC's factor from step 2 is
   above 2, say so before submitting the decade plans: their longest rows may not fit the limit.
   No GPU job: the arms that would gain from one (the exact GPs) run on the CPU only in child 4's code, and a GPU
   row would not replay bit for bit against the CPU pin (DEC-676).
4. **Watch:** `bash twin/orc/orc.sh status <plan>` shows the queue and what each job has left. A task that failed,
   was cancelled or hit its limit is fixed by running `submit` again: rows are atomic, so only unfinished rows
   rerun. Read a failed task's log in `<run folder>/logs/`. Don't cancel jobs you didn't submit in this session.
5. **Bring back** (on the runner, in this repo's checkout, per plan, as plans finish):
   `ORC_RUN_DIR=~/cnt_hpc/runs/<thread>-<run id> bash twin/orc/orc.sh fetch twin/out/bench/plans/<plan>.json`.
   It packs on ORC (rows, each job's `PROVENANCE.json`, environment lock, GP check and manifest, the plan's
   `MANIFEST.csv`, scrubbed logs), copies the tarball over the open connection, folds the rows into
   `twin/out/bench/runs/` with `twin/ci/twin_slices.py fold`, and keeps the manifest, commit and logs in
   `twin/out/bench/orc/<plan>/<stamp>/` with the bundle's sha256. Check `df -h` first.
6. **Check on the runner:**
   - rerun three fetched rows, one of each kind (a campaign row, a cheap twin row, a twin row with the daily plan):
     `python -m twin.repro row <run id>` must exit 0 (bit for bit); the smoke plan's rows are the cheapest to
     rerun;
   - `python -m twin.bench status`, then `python -m twin.bench size` and `python -m twin.bench_figures`;
   - commit the rows, the sizing and the figures on the thread's branch.
7. **Report** in the thread: rows made and left per plan, the GP check's verdict and ORC's factor, the three reruns,
   the figures, and the data table CLAUDE.md asks for (what, size, sha256, where each copy lives).

Rules: no QOS; keep the thread short (counts, job ids, tables); never print the ORC username, home paths or the
numeric user id; ask before deleting anything you didn't make.

---

## Expected hours

{{HOURS_TABLE}}

How the hours are estimated (`twin/sizing.py`, measured rows in `twin/out/bench/runs/`, decision costs in
`twin/out/bench/decision_cost.json`):

{{HOURS_NOTES}}

## What comes back, and where it goes

- **Rows:** one JSON line per run (seeds, environment, code tree and commit, CPU seconds, peak memory, the cost of
  every decision, the reports at 1, 2, 5 and 10 years, the best-so-far curve). About 15 kB a campaign row and
  20 to 60 kB a twin row, so the whole grid is {{DATA_MB}} MB: it goes in the repo (`twin/out/bench/runs/`), under
  CLAUDE.md's 50 MB a campaign, with no Zenodo record needed.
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
