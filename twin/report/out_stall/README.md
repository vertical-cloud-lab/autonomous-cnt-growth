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
batch ([`ei_batch_distinct.json`](ei_batch_distinct.json)).

![The tallest forests need 815 to 910 °C preheat; every seed's year-one search stopped below 620 °C](fig/tp_slice.png)

| Suspect | What the data show | Verdict |
|---|---|---|
| Picks pile up on near-repeats | Every log-EI batch is one recipe grown 16 to 112 times. Across the 16 seeds, the year's 25,360 EI picks hold 367 distinct recipes (1.4 %, at 0.01 of the unit cube); the median spread within a batch is about 1e-5. At a pick, 98 to 100 % of the predicted variance is the sparse GP's leftover (`os - |phi|^2`), which the kriging-believer update can't reduce, so EI is the same after each pick and the optimizer returns to the same point. The old candidate list masked each chosen candidate, which forced distinct recipes; that is why it did better | **supported: the main cause** |
| Picks pile up at the edges | 21 to 52 % of EI picks sit on a bound (median 36 %), mostly growth time (94 %), AlOx (66 %), ethylene (63 %) and He (57 %). The true optimum is on the upper bound of growth time, ethylene and AlOx, so these edges are right | ruled out as a cause |
| The sparse GP is a poor fit near the best recipes | It fits the incumbent well (top-1 % error near zero) but reads the true optimum's stripes 1.0 to 2.1 ln units low (median 1.4), with sd 0.43 to 0.85; 99.2 to 100 % of its variance there is the leftover, so the 384 inducing points don't cover the peak. Its preheat lengthscale (0.41 to 1.39, median 0.73) is 4 to 14 times the peak's width (0.10 of the range). Noise variance 0.012 to 0.074 | **supported** (inducing points, lengthscales); constraints and output transform not implicated |
| qNIPV runs too long, or EI stops exploring | EI stops exploring: no EI run in year one is within 10 % of the tallest on any seed (0 of 1,328 to 1,728 a seed); every seed's best recipe has preheat at 0.11 to 0.60 of its range. Switching at day 30 instead of 129 gets to the plateau sooner (+4.9 points at year 1 on seeds 0 to 3) but stops there too | **supported** for EI; the late switch costs time, not the ceiling |
| The recommendation is a poor choice among the recipes tested | On the unchanged cell the best recipe tested beats the recommended one by 0 to 4 points (median 0.9) at year one: the search, not the score, is short. It matters once the search finds better recipes: with a sweep beside EI the best tested reaches 93 % (median) while the recommendation stays at 87 % | not the cause on the unchanged cell; **the next limit** once the search is fixed |
| Later years test few new forests | The column counts forests tested in that year alone, not cumulatively (`compare.py` `count_in_year`): 16,455 by year 5. EI favors the longest growth time (cycle 100 against 65 min), so the cell runs about 3,580 runs a year against random search's 5,300 | ruled out |
| The optimum is out of reach, or too narrow for any method | One factor at a time gets within 5 % on 7 of 16 seeds by year 5, so it is reachable. It is narrow: 0 of 100,000 random recipes are within 5 % (best 79 %), 2.3 % within a box of half-width 0.1 around it, 29 % within 0.05. Through the optimum, preheat must be 815 to 910 °C, ethylene and growth time within 4 % of their tops, water 0.87 to 0.96 | reachable but narrow |

<!-- FIXES -->

## Files

- [`../stall/diag_logs.py`](../stall/diag_logs.py), [`../stall/tp_slice.py`](../stall/tp_slice.py): the diagnosis.
- [`../stall/run_fix.py`](../stall/run_fix.py): every fix (`VARIANTS`), branched from the logged campaign at the fix's
  switch so the fixes and the unchanged arm (`base`) start from the same state; `--declog -` runs a fix from day 0.
- [`../stall/summarize.py`](../stall/summarize.py), [`../stall/figures.py`](../stall/figures.py): tables and figures.
- [`../stall/rerun_twin.py`](../stall/rerun_twin.py), [`../stall/dump_cholesky.py`](../stall/dump_cholesky.py),
  [`../../tests/test_sparse_cholesky.py`](../../tests/test_sparse_cholesky.py): the sparse GP's Cholesky failure.
- [`../../orc/STALL_PLAN.md`](../../orc/STALL_PLAN.md): what is left for ORC (not submitted).
