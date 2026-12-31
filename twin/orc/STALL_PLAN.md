<!-- Written by twin/orc/stall_plan.py with its two plan files; rerun it rather than editing. -->
# The ORC plan for the stall fixes (issue 72, 2026-12-31; not submitted)

Plan files: [`stall-standin.json`](../out/bench/plans/stall-standin.json) (the stand-in rows, a Slurm array, `twin/orc/stall_standin.sbatch`) and [`stall-twin.json`](../out/bench/plans/stall-twin.json) (twin bench rows for `orc.sh`), cut at commit `9e1d271` (code tree `2d5aa62b8a78e94c`). Nothing here was submitted. It is separate from [`FIX_PLAN.md`](FIX_PLAN.md) and [`ENGINE_PLAN.md`](ENGINE_PLAN.md), which are pinned to their own commits; rows from those plans and from this one are kept apart (`rows_orc` there, `twin/report/out_stall/rows_orc` here).

What the runner did, and why these rows are left: [`twin/report/out_stall/README.md`](../report/out_stall/README.md).

| Part | What | Rows | Estimated m12 core-hours | Longest row (m12 h) |
|---|---|---|---|---|
| stand-in | `s30_sweep_rp`, 10 years, seeds 0 to 15 | 16 | 33.8 | 2.11 |
| stand-in | `switch30`, 10 years, seeds 0 to 15 | 16 | 33.8 | 2.11 |
| stand-in | `repel`, 10 years, seeds 0 to 15 | 16 | 33.8 | 2.11 |
| stand-in | `ind_top`, 10 years, seeds 0 to 15 | 16 | 33.8 | 2.11 |
| stand-in | `default`, 10 years, seeds 0 to 15 | 16 | 22.6 | 1.41 |
| stand-in | `ofat`, 10 years, seeds 0 to 15 | 16 | 2.1 | 0.13 |
| stand-in | `nei`, 1 year, seeds 0 to 15 | 16 | 3.4 | 0.21 |
| stand-in | `tr`, 1 year, seeds 0 to 15 | 16 | 3.4 | 0.21 |
| stand-in | `sweep`, 1 year, seeds 0 to 15 | 16 | 3.4 | 0.21 |
| stand-in | `sweep_m`, 1 year, seeds 0 to 15 | 16 | 3.4 | 0.21 |
| stand-in | `s30_sweep`, 1 year, seeds 0 to 15 | 16 | 3.4 | 0.21 |
| stand-in | `s30_sweep_rl`, 1 year, seeds 0 to 15 | 16 | 4.5 | 0.28 |
| stand-in | `s30_sweep_m_fit`, 1 year, seeds 0 to 15 | 16 | 4.5 | 0.28 |
| stand-in | `s30_sweep_rp_rlk`, 1 year, seeds 0 to 15 | 16 | 4.5 | 0.28 |
| twin | the four tier-2 rows that failed (Cholesky), a year | 4 | 2.1 | 0.77 |
| twin | `proposed+sparse_hybrid~s30sweeprp` on child 2's truth, a year, seeds 0 to 15 | 16 | 15.4 | 0.96 |

Total: 207 m12 core-hours.

**Commands** (from an approval-gated ORC session, in a worktree at the plan's commit; see [`BRIEF.md`](BRIEF.md) for the session rules):

```
sbatch --array=0-223%32 --export=ALL,REPO_DIR="$PWD",PLAN=twin/out/bench/plans/stall-standin.json,OUT_DIR=<run folder>/standin twin/orc/stall_standin.sbatch
bash twin/orc/orc.sh submit twin/out/bench/plans/stall-twin.json
```

The stand-in rows come back to `twin/report/out_stall/rows_orc/` and are compared with ORC's own rows of the old list, one factor at a time and random search in `twin/report/out_engine_fix/rows_orc/` (`python twin/report/stall/summarize.py --rows twin/report/out_stall/rows_orc --seeds 0-15 --days 365.25,730.5,1826.25,3652.5 --orc`). `default` must match those `auto` rows bit for bit; if it does not, say so before comparing anything else. The twin rows go to `twin/out/bench/runs/` as usual.

**How the estimates were made:** `default`: ORC's auto rows; `ind_top`: ORC's auto rows (1.41 h at 10 years) x 1.50 (runner ratio of this fix over the unchanged arm); `nei`: ORC's auto rows (0.14 h at 1 year) x 1.50; `ofat`: ORC's auto_ofat rows scaled to 10 years; `repel`: ORC's auto rows (1.41 h at 10 years) x 1.50 (runner ratio of this fix over the unchanged arm); `s30_sweep_m_fit`: ORC's auto rows (0.14 h at 1 year) x 2.00; `s30_sweep_rl`: ORC's auto rows (0.14 h at 1 year) x 2.00; `s30_sweep_rp_rlk`: ORC's auto rows (0.14 h at 1 year) x 2.00; `s30_sweep_rp`: ORC's auto rows (1.41 h at 10 years) x 1.50 (runner ratio of this fix over the unchanged arm); `s30_sweep`: ORC's auto rows (0.14 h at 1 year) x 1.50; `sweep_m`: ORC's auto rows (0.14 h at 1 year) x 1.50; `sweep`: ORC's auto rows (0.14 h at 1 year) x 1.50; `switch30`: ORC's auto rows (1.41 h at 10 years) x 1.50 (runner ratio of this fix over the unchanged arm); `tr`: ORC's auto rows (0.14 h at 1 year) x 1.50; twin rows: the longest tier-2 conventional row that finished (0.21 h) x 1.2; the longest tier-2 proposed row (0.64 h) x 1.5 (the fix's search); the longest tier-2 proposed row that finished (0.64 h) x 1.2.
