# Chained twin rows on ORC: checkpoints across 72 h jobs (issue 72, 2026-12-23)

A twin row used to write nothing until it ended, so a row longer than its job's limit could not run on m12 (72 h).
Rows now checkpoint ([`twin/checkpoint.py`](../checkpoint.py)) and a chained plan runs each row over as many jobs as
it needs. A resumed row is the uninterrupted row, bit for bit, on the same CPU model
([`twin/tests/test_checkpoint.py`](../tests/test_checkpoint.py)). Everything here is simulated.

## Running a chained plan (from an ORC session; nothing here was submitted)

```bash
# on the runner, once the code is committed: cut the plan (a job refuses any other code tree)
python twin/orc/chain_plan.py twin/out/bench/plans/twin-window-1y-ucb.json --name twin-window-1y-ucb-chain --arm ucb
# on ORC (BRIEF.md's setup first): CONSTRAINT is required; TIME is one job's limit, not the row's
TIME=3-00:00:00 CPUS=1 MEM=24G CONSTRAINT=zen3 TWIN_CROSS_CPU=1 \
    bash orc.sh submit twin/out/bench/plans/twin-window-1y-ucb-chain.json
bash orc.sh chain twin/out/bench/plans/twin-window-1y-ucb-chain.json     # jobs, core-hours, each row's day
bash orc.sh pack-ckpt twin/out/bench/plans/twin-window-1y-ucb-chain.json # every checkpoint, for the archive
```

What a chained job does (`twin_slices.sbatch` with `TWIN_CHAIN=1`):

1. Takes its plan job's lock (`PLAN_DIR/chain/lock-<k>`): a second job for the same plan job leaves at once.
2. Asks `twin_orc.py chain-gate`: if the last job's verdict was `done` or `stop`, or every row is done, it leaves.
3. Queues its successor (`orc.sh chain-next`, `--dependency=afterany` on itself, the first submit's
   `settings.env`), so a job killed before its end still has one.
4. Runs the GP check, then the rows with `TWIN_CKPT_DIR`, `TWIN_STOP_FILE`, `TWIN_PLAN_ID` (the plan's name and the
   sha256 of its file) and `TWIN_DEADLINE` (the job's end from `SLURM_JOB_END_TIME` or `squeue %L`, less
   `STAGE_MARGIN_S`, 600 s). Rows save every `TWIN_CKPT_EVERY_S` (1800 s) and keep every checkpoint as
   `ckpt/<run id>/keep/call<N>.bin`. Slurm's warning (`--signal=B:USR1@1800`) reaches the batch shell, which touches
   the stop file; a row stops before its next decision would cross the deadline (1.5 times its longest recent
   decision plus 120 s). The bench runs in the background, so the trap runs at once.
5. At its end, `twin_orc.py chain` lists every new checkpoint with its sha256 in `CHECKPOINTS.csv` (each job's
   `PROVENANCE.json` lists the checkpoint it resumed from and the ones it wrote), adds a line to the plan job's
   ledger `chain/job-<k>.csv` (Slurm job, start and end, elapsed seconds, CPUs, **core-hours**, exit code, calls
   before and after, the row's day, verdict), and writes the verdict: `continue` if any row advanced, `done`, or
   `stop` when no row advanced in a job of at least `CHAIN_MIN_S` (2 x 1800 + 1800 s). A shorter job without progress
   (preempted, a failed GP check) may repeat three times in a row (`CHAIN_SHORT_MAX`); at most 40 jobs a chain
   (`CHAIN_MAX`).

Checked on the runner with stand-ins for `sbatch` and `squeue`: job 1 saved at calls 25, 50 and 75, was warned
(USR1), saved at call 82 and stopped; job 2 resumed at call 82 (the lab re-simulated in 0.6 CPU-s) and finished the
row; job 3's gate ended the chain. The row's hash is the uninterrupted row's (`1e864af1...`), and the ledger,
`CHECKPOINTS.csv` and `PROVENANCE.json` list what the provenance rules ask for
([`twin/tests/test_orc_chain.py`](../tests/test_orc_chain.py) tests the helpers).

Costs: a checkpoint of a qNIPV row near day 103 is 0.07 to 0.15 MB and takes 0.01 s; the journal grows by a few
hundred bytes a call, so a one-year row's last checkpoint is a few MB. Resuming re-simulates the lab from day 0 with
the policy's answers replayed: 0.6 CPU-s at day 101 here, about a CPU-minute at a year. Keeping every checkpoint at
one every 30 min is about 140 files a row a job.

## Whether standby becomes usable

With checkpoints, a preempted job loses only the work since its last save (at most 30 min plus one decision) and the
chain carries on (the successor was queued when the job started). So standby works for rows whose decisions are
short next to the time between preemptions: qNIPV's (seconds to minutes). It does not help a row whose single
decisions run for hours, because no checkpoint can be written inside a decision: UCB with this code (below). For
standby, set `TWIN_CKPT_EVERY_S=600` and keep `CHAIN_SHORT_MAX` at 3 or more. How ORC preempts standby jobs
(cancel, requeue or suspend, and with what grace time) was not checked from here; with `--no-requeue` a requeue
becomes a cancel, which the chain handles.

## The UCB plan and the qNIPV rows

**The 12-row UCB plan, re-cut but not submitted:** `twin/out/bench/plans/twin-window-1y-ucb-chain.json` (one row a
job, `"chain": true`, the code tree of this branch). By the pace model
([`twin/out/checks/pace/`](../out/checks/pace/README.md)) a UCB one-year row with this code needs about 21,000 m12
hours, and past about day 258 one decision takes longer than a 72 h job, so the chain would stop there after about
4,300 m12 hours a row (about 52,000 core-hours for the 12 rows) and the rows would need over 100 GB by day 200. The
plan's `MEM=24G` covers only the first weeks. It should not be submitted as is. The cause is a bug, not the data:
`Policy.inflight()` never clears a run that landed, so the pending set grows by about 16 runs a day. With landed runs
cleared, a UCB one-year row is about 7 m12 hours, one job, no chain needed (and checkpoints would still guard it).

**Comparing with the qNIPV rows of array 16646278** (plan `d3341fc`, code tree `622b4eb1e1499b99`): between that
code and this branch, the twin's code changed by five new econ files the lab does not use (`twin/econ*.py`,
`twin/prices.csv`, `twin/supply.py`), the memory fix (rows bit for bit the same: qNIPV to day 128 here, all seven
exact-GP arms in `twin/out/checks/memory/`) and the checkpoint code (bit for bit, `twin/tests/test_checkpoint.py`).
So UCB rows made with this code on m12 compare directly with those qNIPV rows: same numbers, same CPU model, same
pending-point behavior. If `inflight()` is fixed, the qNIPV rows need a rerun too (about 5 m12 hours a row with the
fix), since the fix changes what every exact-GP arm picks.

**The qNIPV rows themselves:** about 70 m12 hours a row by the model, close to their 72 h limit, at 3 to 10 GB
(their `MEM=320G` is ample). They run the old code without checkpoints, so a row cut at 72 h is lost; on this branch
the same plan re-cut as chained (`chain_plan.py ... --arm qnipv`) would finish in two jobs at most.
