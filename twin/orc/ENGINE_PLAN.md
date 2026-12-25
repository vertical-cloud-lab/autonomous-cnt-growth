<!-- Written by twin/orc/engine_plan.py with its two plan files; rerun it rather than editing. -->
# The ORC plan for the campaign engine's search fix (issue 72, 2026-12-25; not submitted)

Plan files: [`engine-search-standin.json`](../out/bench/plans/engine-search-standin.json) (child 6's stand-in rows, a Slurm array) and [`engine-search-c70.json`](../out/bench/plans/engine-search-c70.json) (the engine's own BO arms, a bench plan for `orc.sh`), cut at commit `3a02ccd` (code tree `a7fe04c3083fc79d`). Nothing here was submitted. It is separate from [`FIX_PLAN.md`](FIX_PLAN.md), which is pinned to its own commit and is not changed by this plan.

Both parts use the new search: each pick of the greedy batch optimized over the continuous recipe space (simulation/campaign/engine.py `search_batch`). The runner redid the stand-ins' BO arms on 16 seeds to one year (the cell) and two (the furnace with the optimizer); see [`twin/report/out_engine_fix/`](../report/out_engine_fix/tables.md). What follows is what did not fit.

| Part | What | Rows | Estimated m12 core-hours | Longest row (m12 h) |
|---|---|---|---|---|
| stand-in | the cell, new search, 10 years, seeds 0 to 15 | 16 | 54.9 | 3.43 |
| stand-in | the cell, old list (control, same machine), 10 years, seeds 0 to 15 | 16 | 2.6 | 0.16 |
| stand-in | the furnace with the optimizer, new search, 5 years, seeds 0 to 15 | 16 | 3.5 | 0.22 |
| stand-in | the furnace with the optimizer, old list (control), 5 years, seeds 0 to 15 | 16 | 0.3 | 0.02 |
| c70 | `engine_opt_1y`: qNIPV, qNIPV per cell minute, UCB, log EI, hybrid; seeds 0 to 11, a year | 57 | | |
| c70 | `engine_opt_10y`: the same five arms, seeds 0 to 15, ten years | 80 | 1,373.0 (both c70 rows) | 21.52 |

Left out of the c70 plan: 3 rows the runner already made with the new search and the same code (`c70_ei~opt_s0_1y`, `c70_ei~opt_s1_1y`, `c70_ei~opt_s3_1y`; `twin/out/bench/runs/engine_opt_1y.slice-runner-*.jsonl`).

Those rows also calibrate the c70 estimates: they took 4,914 s, 4,797 s and 2,482 s on the runner against 2,073 s, 2,073 s and 2,073 s estimated from the stand-ins' picks (log EI from day 0 makes dearer picks, and every decision is logged), so every c70 row is costed at 2.31 times its pick-based estimate. That scale was measured on log EI only; the other arms may differ.

**Before submitting:** the longest c70 rows (ten years) are estimated at 22 m12 hours each, close to the `TIME=24:00:00` in the command below. Give those jobs more time, or run the ten-year rows as their own jobs with a longer limit, so none is cut off.

Total: 1,434 m12 core-hours (61 stand-in, 1,373 c70). The c70 rows are packed into 41 jobs of 4 rows at a time, about 10 h of wall each by estimate.

**How the estimates were made** (m12 hours, ORC's factor 1.73 on this runner's seconds): an old row's measured seconds without its acquisition, plus the picks a row makes (the engine's schedule: 7 a decision to 560 runs, 16 to 2,000, 112 to 11,708, then 56 designs grown 4 times) times the new search's seconds a pick, measured by acquisition kind on the runner's stand-in rows ([`pick_cost.json`](../out/checks/engine_search/pick_cost.json)). Those were measured with four rows at once on the runner's four vCPUs, so they are on the high side. UCB was not measured; it is costed as log EI. qNIPV picks from 1,024 candidates are costed at 1.1 times the measured 512-candidate picks.

- c70 ei 1y: old rows without acquisition 160 s + 560 ei picks of B7 (ei B7 from B16); 1,440 ei picks of B16 (ei B16 measured); 3,854 ei picks of B112 (ei B112 measured).
- c70 ei 10y: old rows without acquisition 482 s + 560 ei picks of B7 (ei B7 from B16); 1,440 ei picks of B16 (ei B16 measured); 11,708 ei picks of B56 (ei B56 from B112); 9,708 ei picks of B112 (ei B112 measured).
- c70 hybrid 1y: old rows without acquisition 116 s + 3,854 ei picks of B112 (ei B112 measured); 560 qnipv picks of B7 (qnipv B7 measured); 1,440 qnipv picks of B16 (qnipv B16 measured).
- c70 hybrid 10y: old rows without acquisition 452 s + 11,708 ei picks of B56 (ei B56 from B112); 9,708 ei picks of B112 (ei B112 measured); 560 qnipv picks of B7 (qnipv B7 measured); 1,440 qnipv picks of B16 (qnipv B16 measured).
- c70 qnipv 1y: old rows without acquisition 187 s + 560 qnipv picks of B7 (qnipv B7 measured); 1,440 qnipv picks of B16 (qnipv B16 measured); 3,854 qnipv picks of B112 (qnipv B112 measured).
- c70 qnipv 10y: old rows without acquisition 377 s + 560 qnipv picks of B7 (qnipv B7 measured); 1,440 qnipv picks of B16 (qnipv B16 measured); 11,708 qnipv picks of B56 (qnipv B56 from B112); 9,708 qnipv picks of B112 (qnipv B112 measured).
- c70 qnipv_cost 1y: old rows without acquisition 41 s + 560 qnipv picks of B7 (qnipv B7 measured); 1,440 qnipv picks of B16 (qnipv B16 measured); 3,854 qnipv picks of B112 (qnipv B112 measured).
- c70 qnipv_cost 10y: old rows without acquisition 411 s + 560 qnipv picks of B7 (qnipv B7 measured); 1,440 qnipv picks of B16 (qnipv B16 measured); 11,708 qnipv picks of B56 (qnipv B56 from B112); 9,708 qnipv picks of B112 (qnipv B112 measured).
- c70 ucb 1y: old rows without acquisition 168 s + 560 UCB (as EI) picks of B7 (ei B7 from B16); 1,440 UCB (as EI) picks of B16 (ei B16 measured); 3,854 UCB (as EI) picks of B112 (ei B112 measured).
- c70 ucb 10y: old rows without acquisition 481 s + 560 UCB (as EI) picks of B7 (ei B7 from B16); 1,440 UCB (as EI) picks of B16 (ei B16 measured); 11,708 UCB (as EI) picks of B56 (ei B56 from B112); 9,708 UCB (as EI) picks of B112 (ei B112 measured).
- stand-in auto 10y: old row without acquisition 174 s + 50 ei picks of B16 at 0.263 s (ei B16 measured); 6,183 ei picks of B56 at 0.360 s (ei B56 from B112); 9,708 ei picks of B112 at 0.360 s (ei B112 measured); 560 qnipv picks of B7 at 0.726 s (qnipv B7 measured); 1,390 qnipv picks of B16 at 0.600 s (qnipv B16 measured).
- stand-in auto~list 10y: child 6's committed rows (16): 343 s.
- stand-in conv_bo 5y: old row without acquisition 38 s + 179 qNIPV picks at 0.378 s (qnipv B10 measured) + 2,358 EI picks at 0.147 s (ei B10 measured).
- stand-in conv_bo~list 5y: child 6's committed rows (16): 51 s.

**Submitting (from an approval-gated ORC session; twin/orc/BRIEF.md's setup first):**

```bash
# 1. the stand-in rows: one Slurm array task a row, one core each, from a worktree at the plan's commit
sbatch --array=0-63%32 --export=ALL,REPO_DIR="$PWD",PLAN=twin/out/bench/plans/engine-search-standin.json,OUT_DIR="$RUN_FOLDER/standin" twin/orc/standin_engine.sbatch
# 2. the c70 rows: a bench plan; every decision's log goes to the job folder
TIME=24:00:00 CPUS=4 MEM=16G CONSTRAINT=zen3 CAMPAIGN_DECISION_LOG=declogs \
    bash twin/orc/orc.sh submit twin/out/bench/plans/engine-search-c70.json
```

Each stand-in task writes its row, its decision logs (`CAMPAIGN_DECISION_LOG`) and a `PROVENANCE.json` (job, node, start and end, commit, command, environment lock hash, every output's sha256) under `OUT_DIR`. Bring the rows back into `twin/report/out_engine_fix/rows_orc/`, run `python twin/report/search_fix.py` with those rows, and keep the decision logs as CLAUDE.md's ORC data rules say (bundles with sha256 in a manifest, a public archive or the lab's Box folder). Rows made on ORC are compared with ORC rows only: the `~list` control runs on the same machine, so old and new are never mixed across machines in one comparison.
