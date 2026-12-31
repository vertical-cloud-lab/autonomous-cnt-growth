<!-- Written by twin/orc/stall_plan.py with its two plan files; rerun it rather than editing. -->
# The ORC plan for the stall fixes and the recommendation rule (issue 72, 2026-12-31; not submitted)

Plan files: [`stall-standin.json`](../out/bench/plans/stall-standin.json) (the stand-in rows, a Slurm array, `twin/orc/stall_standin.sbatch`) and [`stall-twin.json`](../out/bench/plans/stall-twin.json) (twin bench rows for `orc.sh`), cut at commit `c042be3` (code tree `d1744d5b9c1531a4`). Nothing here was submitted. It is separate from [`FIX_PLAN.md`](FIX_PLAN.md) and [`ENGINE_PLAN.md`](ENGINE_PLAN.md), which are pinned to their own commits; rows from those plans and from this one are kept apart (`rows_orc` there, `twin/report/out_stall/rows_orc` here).

What the runner did, and why these rows are left: [`twin/report/out_stall/README.md`](../report/out_stall/README.md) (the search) and [`twin/report/out_rec/README.md`](../report/out_rec/README.md) (the recommendation).

**Dropped since the cut at `9e1d271`:** `switch30` (one part of the fix on its own; the combination is now the base of every arm, so splitting its gain into parts at ten years changes no choice); `repel` (the same); `ind_top` (the same); `nei, tr, sweep, sweep_m, s30_sweep, s30_sweep_rl, s30_sweep_m_fit and s30_sweep_rp_rlk` (one-year screening arms whose questions the runner answered in the stall study).

**Logs for replaying recommendation rules.** Every stand-in row writes its decision log (`CAMPAIGN_DECISION_LOG`) and its full data log (`STANDIN_FULL_LOG`: every reading, every tested stripe with its run, role and true height, and at every decision the sparse GP's mean, feature variance and leftover variance at the 2,048 stripes with the highest mean + 2 sd plus the 512 highest means, `STANDIN_FULL_LOG_TOP=2048`), so that any rule in `twin/report/rec/replay.py` can be replayed on the rows afterward without new runs. A ten-year row's full log is about 100 MB before compression. The twin rows keep the twin's own logs; a full data log for the twin is not written yet.

| Part | What | Rows | Estimated m12 core-hours | Longest row (m12 h) |
|---|---|---|---|---|
| stand-in | `rp_c8_top2`, 10 years, seeds 0 to 15 | 16 | 33.8 | 2.11 |
| stand-in | `s30_sweep_rp`, 10 years, seeds 0 to 15 | 16 | 33.8 | 2.11 |
| stand-in | `default`, 10 years, seeds 0 to 15 | 16 | 22.6 | 1.41 |
| stand-in | `ofat`, 10 years, seeds 0 to 15 | 16 | 2.1 | 0.13 |
| stand-in | `ofat_c8_top2`, 10 years, seeds 0 to 15 | 16 | 4.3 | 0.27 |
| stand-in | `random_c8_top2`, 10 years, seeds 0 to 15 | 16 | 1.4 | 0.09 |
| twin | the four tier-2 rows that failed (Cholesky), a year | 4 | 2.1 | 0.77 |
| twin | `proposed+sparse_hybrid~s30sweeprpc8` on child 2's truth, a year, seeds 0 to 15 | 16 | 15.4 | 0.96 |
| twin | `proposed+sparse_hybrid~s30sweeprp` on child 2's truth, a year, seeds 0 to 15 | 16 | 15.4 | 0.96 |

Total: 131 m12 core-hours.

**Commands** (from an approval-gated ORC session, in a worktree at the plan's commit; see [`BRIEF.md`](BRIEF.md) for the session rules):

```
sbatch --array=0-95%32 --export=ALL,REPO_DIR="$PWD",PLAN=twin/out/bench/plans/stall-standin.json,OUT_DIR=<run folder>/standin twin/orc/stall_standin.sbatch
bash twin/orc/orc.sh submit twin/out/bench/plans/stall-twin.json
```

The stand-in rows come back to `twin/report/out_stall/rows_orc/` and are compared with ORC's own rows of the old list, one factor at a time and random search in `twin/report/out_engine_fix/rows_orc/` (`python twin/report/stall/summarize.py --rows twin/report/out_stall/rows_orc --seeds 0-15 --days 365.25,730.5,1826.25,3652.5 --orc`). `default` must match those `auto` rows bit for bit; if it does not, say so before comparing anything else. The rules that spend no runs are replayed on the full logs afterward (`python twin/report/rec/replay.py --logs <run folder>/standin/full --out replay.json`), and `python twin/report/rec/diagnose.py` splits each row's gap as the recommendation study did. The full logs are too large for the repository: bundle them per the ORC data rules (CLAUDE.md). The twin rows go to `twin/out/bench/runs/` as usual.

**How the estimates were made:** `default`: ORC's auto rows; `ofat_c8_top2`: ORC's auto_ofat rows scaled to 10 years x 2.00 (runner ratio with the rule over without); `ofat`: ORC's auto_ofat rows scaled to 10 years; `random_c8_top2`: ORC's auto_random rows scaled to 10 years x 1.20 (runner ratio with the rule over without); `rp_c8_top2`: ORC's auto rows (1.41 h at 10 years) x 1.50 (runner ratio of this fix over the unchanged arm); `s30_sweep_rp`: ORC's auto rows (1.41 h at 10 years) x 1.50 (runner ratio of this fix over the unchanged arm); twin rows: the longest tier-2 conventional row that finished (0.21 h) x 1.2; the longest tier-2 proposed row (0.64 h) x 1.5 (the fix's search); the longest tier-2 proposed row that finished (0.64 h) x 1.2.
