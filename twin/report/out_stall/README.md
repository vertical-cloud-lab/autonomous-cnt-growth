# Why the growth cell's optimizer stalls on the stand-ins, and what fixes it (issue 72, 2026-12-31)

Simulated and preliminary. These are child 6's stand-in labs (`twin/report/standin.py`) on PR 70's virtual lab
(`simulation/campaign/virtual_lab.py`), with the campaign engine's sparse GP (`simulation/campaign/engine.py`). The
question came from the ORC rows of PR 111: with each pick optimized, the cell did worse than on the old candidate list
(0 of 16 seeds within 5 % of the tallest forest in ten years, against 6 of 16), and worse than one factor at a time
(7 of 16 by year 5).

<!-- RESULTS -->

## 1. Diagnosis, from the logs and models already kept

Sources: the year-one decision logs of the cell's optimizer, 16 seeds (pre-release
[`engine-search-decision-logs-2026-12-25`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/tag/engine-search-decision-logs-2026-12-25),
the same runs ORC reproduced bit for bit), with the sparse GP rebuilt from every tenth logged model
([`../stall/diag_logs.py`](../stall/diag_logs.py) → [`diag_logs.json`](diag_logs.json), summary in
[`diag_summary.json`](diag_summary.json)); the noise-free truth along each input
([`../stall/tp_slice.py`](../stall/tp_slice.py) → [`tp_slice.json`](tp_slice.json)); and the picks of every log-EI
batch ([`../stall/batch_distinct.py`](../stall/batch_distinct.py) → [`ei_batch_distinct.json`](ei_batch_distinct.json)).

![The tallest forests need 815 to 910 °C preheat; every seed's year-one search stopped below 620 °C](fig/tp_slice.png)

| Suspect | What the data show | Verdict |
|---|---|---|
| Picks pile up on near-repeats | Every log-EI batch is one recipe grown 16 to 112 times: the median batch holds 1 distinct recipe on every one of the 16 seeds, and the year's 25,360 EI picks hold 258 distinct recipes (1.0 %; picks closer than 0.01 of the unit cube in every input count as one); the median spread within a batch is 2e-5 ([`ei_batch_distinct.json`](ei_batch_distinct.json), [`../stall/batch_distinct.py`](../stall/batch_distinct.py)). At a pick, 98 to 100 % of the predicted variance is the sparse GP's leftover (`os - |phi|^2`), which the kriging-believer update can't reduce, so EI is the same after each pick and the optimizer returns to the same point. The old candidate list masked each chosen candidate, which forced distinct recipes; that is why it did better | **supported: the main cause** |
| Picks pile up at the edges | 21 to 52 % of EI picks sit on a bound (median 36 %), mostly growth time (94 %), AlOx (66 %), ethylene (63 %) and He (57 %). The true optimum is on the upper bound of growth time, ethylene and AlOx, so these edges are right | ruled out as a cause |
| The sparse GP is a poor fit near the best recipes | It fits the incumbent well (top-1 % error near zero) but reads the true optimum's stripes 1.0 to 2.1 ln units low (median 1.4), with sd 0.43 to 0.85; 99.2 to 100 % of its variance there is the leftover, so the 384 inducing points don't cover the peak. Its preheat lengthscale (0.41 to 1.39, median 0.73) is 4 to 14 times the peak's width (0.10 of the range). Noise variance 0.012 to 0.074 | **supported** (inducing points, lengthscales); constraints and output transform not implicated |
| qNIPV runs too long, or EI stops exploring | EI stops exploring: no EI run in year one is within 10 % of the tallest on any seed (0 of 1,328 to 1,728 a seed); every seed's best recipe has preheat at 0.11 to 0.60 of its range. Switching at day 30 instead of 129 gets to the plateau sooner (+4.9 points at year 1 on seeds 0 to 3) but stops there too | **supported** for EI; the late switch costs time, not the ceiling |
| The recommendation is a poor choice among the recipes tested | On the unchanged cell the best recipe tested beats the recommended one by 0 to 4 points (median 0.9) at year one: the search, not the score, is short. It matters once the search finds better recipes: with a sweep beside EI the best tested reaches 93 % (median) while the recommendation stays at 87 % | not the cause on the unchanged cell; **the next limit** once the search is fixed |
| Later years test few new forests | The column counts forests tested in that year alone, not cumulatively (`compare.py` `count_in_year`): 16,455 by year 5. EI favors the longest growth time (cycle 100 against 65 min), so the cell runs about 3,580 runs a year against random search's 5,300 | ruled out |
| The optimum is out of reach, or too narrow for any method | One factor at a time gets within 5 % on 7 of 16 seeds by year 5, so it is reachable. It is narrow: 0 of 100,000 random recipes are within 5 % (best 79 %), 2.3 % within a box of half-width 0.1 around it, 29 % within 0.05. Through the optimum, preheat must be 815 to 910 °C, ethylene and growth time within 4 % of their tops, water 0.87 to 0.96 | reachable but narrow |

<!-- FIXES -->

## 2. Fixes one at a time, on the tuning seeds

Each fix branches from the logged campaign (the cell's optimizer, each pick optimized, the same year-one logs) at its
switch to log EI: the logged decisions are replayed up to there, so every fix and the unchanged arm start the log-EI
phase from the same state, and only that phase is simulated again ([`../stall/run_fix.py`](../stall/run_fix.py)
`VARIANTS`). The unchanged arm (`base`) was rerun the same way on this runner. Seeds 0 to 3 were used to choose; seeds
4 to 15 were kept for the confirmation (section 3).

| Fix | What it changes | Candidate from the request |
|---|---|---|
| `switch30` | log EI from day 30 of operation instead of day 129 | an earlier switch |
| `repel` | each EI pick penalized near the batch's earlier picks (local penalization, radius 0.1 of the unit cube; `twin/acqopt.py` `SparseRun(repel=)`) | added: the diagnosed batch collapse |
| `nei` | noisy log EI (the greedy form of qLogNEI on this model, 32 incumbents) in place of log EI | qLogNEI in place of EI |
| `tr` | a TuRBO-style trust region around the leader for the EI search | a trust region |
| `ind_top` | half the inducing points among the tallest readings, refitted at the branch and every 12,000 readings | better-placed inducing points |
| `sweep`, `sweep_m` | a quarter of each EI decision's runs sweep one input at a time around the leader (`engine.LeaderSweep`); `_m` moves the sweep's center to each input's tallest measured level | a final one-factor sweep around the leader, run all along |
| `rec_local` | the recommendation re-read by an exact GP on the 300 readings nearest the leaders (`standin.LocalRecommend`) | exact GP on a well-chosen subset |
| `fit_top` | hyperparameters fitted on readings weighted to the tallest (half of the 400 from the top 10 %) | added: the fit near the best recipes |

Year one, seeds 0 to 3. Each fix is paired with the unchanged arm rerun here. ORC's rows of the other arms are on the
same seeds. The full table, with half a year as well, is in [`screen.md`](screen.md).

| Arm | Recommended recipe, median | Paired change vs unchanged, points (95 % interval); seeds better / worse | Within 5 % by year one | Best recipe tested, median (seeds within 5 %) |
|---|---|---|---|---|
| unchanged (`base`) | 81.8 % | | 0 of 4 | 84.2 % (0) |
| `switch30` | 87.3 % | +4.9 (+0.6 to +8.6); 3 / 1 | 0 of 4 | 87.7 % (0) |
| `repel` | 87.6 % | +2.6 (-0.5 to +6.7); 3 / 1 | 0 of 4 | 88.9 % (0) |
| `nei` | 85.9 % | +3.0 (-1.6 to +7.5); 2 / 2 | 0 of 4 | 87.1 % (0) |
| `tr` | 84.2 % | +0.2 (-3.3 to +4.3); 2 / 2 | 0 of 4 | 84.4 % (0) |
| `ind_top` | 87.2 % | +5.8 (-0.6 to +12.1); 3 / 1 | 1 of 4 | 88.3 % (1) |
| `sweep` | 82.6 % | +0.4 (-3.2 to +4.1); 2 / 2 | 0 of 4 | 90.0 % (0) |
| `sweep_m` | 85.1 % | +2.8 (-3.1 to +8.6); 2 / 2 | 0 of 4 | 87.6 % (0) |
| `s30_sweep` (switch + sweep) | 87.5 % | +5.2 (+1.5 to +9.0); 4 / 0 | 0 of 4 | 93.1 % (1) |
| `s30_sweep_m_fit` (2 seeds) | 85.3 % | +1.1; 1 / 1 | 1 of 2 | 91.9 % (1) |
| `s30_sweep_rl` (2 seeds) | 85.7 % | +1.5; 1 / 1 | 1 of 2 | 94.1 % (1) |
| **`s30_sweep_rp`** (switch + sweep + repulsion) | 86.8 % | **+6.6 (+3.6 to +9.6); 4 / 0** | 1 of 4 | **95.7 % (2)** |
| ORC: unchanged cell | 83.4 % | +0.2 (-2.1 to +1.8); 3 / 1 | 0 of 4 | |
| ORC: old candidate list | 82.3 % | -0.3 (-4.4 to +3.8); 2 / 2 | 0 of 4 | |
| ORC: one factor at a time | 84.2 % | +3.3 (-5.9 to +12.1); 2 / 2 | 1 of 4 | |
| ORC: random search | 50.5 % | -33.4 (-49.0 to -17.5); 0 / 4 | 0 of 4 | |

What the tuning seeds show:
- **The earlier switch is the strongest single fix** (+4.9 points, 3 of 4 seeds better), but its recommendation
  stops at 87 %. It reaches the plateau sooner and stays there, as the diagnosis predicted.
- **Repulsion removes the mechanism.** With it, every log-EI batch holds as many distinct recipes as it has picks (112
  of 112, against 1 unchanged; [`fix_batch_distinct.json`](fix_batch_distinct.json)). On its own that is worth
  +2.6 points (3 of 4 better).
- **NEI** (+3.0) and the **trust region** (+0.2) do little on their own. **Better-placed inducing points** (+5.8,
  interval -0.6 to +12.1) give the only single-fix seed within 5 % (seed 1).
- **The sweep beside EI** raises the best recipe tested (90 % against 84 %) but not the recommendation (+0.4), unless
  it starts early. With the earlier switch it gives +5.2 on all 4 seeds, and the best tested reaches 93 %.
- **The local recommendation** found the peak and then lost it. On `s30_sweep_rl` seed 0 it recommended 96 to 98 %
  from day 150 to day 270, then 87 to 88 %, while the best tested stayed at 98.6 %. The likely cause (not checked
  directly): its candidates are the 32 highest sparse-GP means and the stripes of the 32 tallest readings, and the
  peak's stripe can drop out of both as noisy plateau readings pile up. A version that keeps its last
  recommendation among the candidates is tried in section 3.
- **The combination of the earlier switch, the sweep and repulsion** (`s30_sweep_rp`, chosen at 01:55 UTC from its
  parts' first rows) is best: +6.6 points on all 4 seeds. Its best recipe tested is within 5 % on 2 of 4 seeds, and
  seed 0 recommends 98.3 % at year one. It went to the confirmation seeds.


## 3. The combination on the confirmation seeds

TBD_CONFIRM

## 4. The sparse GP's Cholesky failure in four tier-2 rows

`twin_proposed+sparse_hybrid` s1 and s15 and `twin_conventional+sparse_hybrid` s4 and s13 failed at a hyperparameter
fit on a campaign's first 12 to 60 readings. Some lengthscales went to 1e-7 to 1e-5 while others went past 100 (iron
141, growth time 159, unit cube), so a run's stripes looked identical to the model and K(Z, Z) could not be factorized
even with its jitter.

**The fix** (`simulation/campaign/engine.py` `build_sparse`): only when that factorization fails, which is where main
raised, is the fit redone from a cold start with every lengthscale at least 0.01. Only if K(Z, Z) still fails is the
jitter raised 10, 100 and 1,000 times. Every time it acts is recorded (`engine.FIX_LOG`; the rows' `fix_log` and
`cholesky_fix_log`). Any model that main's code could build is left exactly as it was.

**The test** ([`../../tests/test_sparse_cholesky.py`](../../tests/test_sparse_cholesky.py)) replays each failing fit
from the data the row's model was handed. The data were captured by [`../stall/dump_cholesky.py`](../stall/dump_cholesky.py)
under the portable pin.
- On main's engine (72e24a1), proposed s1, conventional s4 and conventional s13 raise "not positive-definite".
- Proposed s15 does not fail there: its failing fit is warm-started from earlier fits that the fixture doesn't hold,
  so it only checks that the fit completes.
- With the fix, 5 of 5 pass. One of them checks that a fit with a collapsed lengthscale whose K(Z, Z) still
  factorizes is left alone.

**Rows that already worked are unchanged.** The first version of the fix (f2ed628) floored every collapsed fit, and
that changed one: `twin_conventional+sparse_hybrid` s15 found its best recipe (0.196 of the tallest) on day 122.7,
against ORC's 0.123 on day 248.7. Main's code on this runner reproduced ORC's row exactly, so the change was the
fix's. The narrowed fix (4f03218) gives ORC's row again, identical down to the row's sha256, and its fix log is empty.
None of the stand-in rows that record the fix log show it acting.

**The rows that failed now finish.** Rerun on this runner with the fix, the two conventional rows complete their
year. In s4 the fix acted once, at a fit on 21 readings whose smallest lengthscale was 8e-7 (374 model fits, 387
results). In s13 it also acted once, at 12 readings and 1.5e-7 (376 fits, 384 results). The two proposed rows take about
half an hour each on ORC, and hours on this runner under the study's load.

The four rows themselves are in the ORC plan.


## 5. Child 2's truth

TBD_CHILD2

## 6. Card `twin_2` of the v4 and v5 videos

TBD_CARD

## 7. Left for ORC (not submitted)

TBD_ORC

## How the rows were made, and what to watch for

- **Machines.** Every fix row here ran on this GitHub runner (AMD EPYC 9V74, 4 vCPUs, Python 3.14.4, torch 2.15.0).
  The stand-in rows are not pinned, so the log-EI phase drifts in the last bits between this runner and ORC (EPYC
  7763). On seeds 0 to 3 the unchanged arm rerun here differs from ORC's row by up to 3.4 points per seed at year
  one, with no lean (+0.2 points on average, 95 % interval -2.1 to +1.8). On the confirmation seeds ORC's own rows of
  the unchanged arm serve as the base, beside ORC's old list, one factor at a time and random search.
- **The runner reproduces itself.** The trust region's first four rows, which ran before a bug that kept it off was
  fixed (an empty option dict counted as off), equal the unchanged arm's rows decision by decision through day 365
  ([`rows/screen_tr_off/`](rows/screen_tr_off/)).
- **One mixed set of logs.** In the first tuning batch every fix wrote its decision log to the same folder name, so
  the logs of the 1-year rows of `switch30`, `sweep`, `s30_sweep`, `ind_top`, `tr` (off), `nei`, `sweep_m` and
  `s30_sweep_m_fit` overwrote one another in `declog_screen/`. Their rows are unaffected (a row never reads its own
  log); every later run names its folder after the fix.
- **Year one only.** Every runner row stops at year one (one row takes 10 to 35 minutes on this runner under the
  study's load). The request's headline is within 5 % by year 5 and year 10; those need the ORC plan.
- **Full decision logs** of every fix row are in the pre-release TBD_RELEASE, not in git.

## Files

- [`../stall/diag_logs.py`](../stall/diag_logs.py), [`../stall/tp_slice.py`](../stall/tp_slice.py): the diagnosis.
- [`../stall/run_fix.py`](../stall/run_fix.py): every fix (`VARIANTS`), branched from the logged campaign at the fix's
  switch so the fixes and the unchanged arm (`base`) start from the same state; `--declog -` runs a fix from day 0.
- [`../stall/summarize.py`](../stall/summarize.py), [`../stall/figures.py`](../stall/figures.py): tables and figures.
- [`../stall/rerun_twin.py`](../stall/rerun_twin.py), [`../stall/dump_cholesky.py`](../stall/dump_cholesky.py),
  [`../../tests/test_sparse_cholesky.py`](../../tests/test_sparse_cholesky.py): the sparse GP's Cholesky failure.
- [`../../orc/STALL_PLAN.md`](../../orc/STALL_PLAN.md): what is left for ORC (not submitted).
