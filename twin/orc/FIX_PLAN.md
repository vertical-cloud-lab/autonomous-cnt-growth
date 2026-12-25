<!-- Written by twin/orc/fix_plan.py with the plan file; rerun it rather than editing. -->
# The ORC plan for the twin's BO fixes (issue 72, 2026-12-25; not submitted)

Plan file: [`twin-fix-chain.json`](../out/bench/plans/twin-fix-chain.json), cut at commit `d4413c3` (code tree `f935f5ee7f6d5d0e`). It is a chained plan (twin/orc/CHAINS.md): rows checkpoint and resume across 72 h jobs, one core each. Nothing here was submitted.

| Tier | What | Jobs | Rows | Estimated m12 core-hours |
|---|---|---|---|---|
| 1 | the 24 exact-GP one-year rows with both fixes (12 qNIPV, 12 UCB; daily plan), one row a job | 24 | 24 | 3,919 |
| 2 | what the runner could not redo: child 4's virtual-lab grid (17 arms with both fixes, the 10 BO arms' old code) and the physics-mean GP arm on child 2's truth (new and old), packed; child 6's twin year (sparse-GP qNIPV-then-EI, 2 arms x 16 seeds), one row a job | 37 | 380 | 126 |
| 3 | the facility half of step 4: the pending fix alone for a year (qNIPV, UCB), and the old pending matching with and without the new search to day 120, one row a job | 72 | 72 | 1,423 |
| all | | 133 | 476 | 5,467 |

**One-year exact-GP rows with both fixes** ([`pace_both.json`](../out/checks/acqopt/pace_both.json)):

- qNIPV: 47.5 m12 hours a row (range 25.2 to 70.7), 1 job of 72 h, about 463 decisions; a decision costs 221.8 runner CPU-s once the GP's 4,000-reading cap is reached; measured peak 1.13 GB.
- UCB: 279.1 m12 hours a row (range 148.5 to 414.7), 4 jobs of 72 h, about 463 decisions; a decision costs 1298.2 runner CPU-s at the cap; measured peak 1.22 GB.
- Before (the old code, twin/out/checks/pace): qNIPV 69.5 m12 hours and 9.4 GB; UCB 20,878 m12 hours, which no chain of jobs could finish.

**Submitting (from an approval-gated ORC session; twin/orc/BRIEF.md's setup first):**

```bash
# tiers 1 and 2 (the required rows and the redo), 8 GB is ample
TIERS=1,2 TIME=3-00:00:00 CPUS=1 MEM=8G CONSTRAINT=zen3 TWIN_CROSS_CPU=1 \
    bash twin/orc/orc.sh submit twin/out/bench/plans/twin-fix-chain.json
# tier 3 (each fix alone in the facility): its UCB rows on the old pending matching need about 9 GB by day 120;
# submit it after tiers 1 and 2: every chain's next jobs take the last submit's settings (settings.env)
TIERS=3 TIME=3-00:00:00 CPUS=1 MEM=16G CONSTRAINT=zen3 TWIN_CROSS_CPU=1 \
    bash twin/orc/orc.sh submit twin/out/bench/plans/twin-fix-chain.json
bash twin/orc/orc.sh chain twin/out/bench/plans/twin-fix-chain.json      # each plan job's chain, core-hours, each row's day
```

Rows checkpoint every 30 min and resume bit for bit on the same CPU model (twin/tests/test_checkpoint.py, rerun with the new search), so CONSTRAINT must stay the same for a plan's life. Array 16646278 ran the old code; its rows are a "before" comparison only and are not mixed with these.
