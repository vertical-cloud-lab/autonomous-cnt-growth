# Per-coupon catalyst films against cleanroom lots, in the twin (issue 84)

Status 2026-12-29: complete, 12 paired seeds an arm. **SIMULATED**: the twin's closed loop on child 2's truth, a
model calibrated to the literature, not measurements. Item 3 of [`../README.md`](../README.md).

## The question

With an evaporator in the cell, the closed loop can choose each coupon's Fe and Al2O3 thickness (**per-coupon**).
Without one it picks from catalyst lots made ahead of time in a cleanroom (**lots**). How much taller a forest does
the per-coupon loop find, for an optimizer and for random search? This feeds the call on whether the e-beam
catalyst module is worth its cost.

## Setup

[`twin/policy_loop.py`](../../../../twin/policy_loop.py)'s loop, copied in [`run_lots.py`](run_lots.py) with one change
(the budget each `propose` gets): lab `truth2` (`TwinTruthLab`, child 2's truth), 140 runs in batches of 7, seeds 0
to 11 in every arm (seed s plays hidden landscape s), the same setup as
[`twin/out/policies/prelim_truth2_140*`](../../../../twin/out/policies/). Every arm draws the same per-coupon film
scatter (Fe 4 %, Al2O3 5 %, log) and the same 1.3 % faults, and every run carries three stripes at Fe x 1/1.5, 1 and
1.5 (DEC-201's wedge). The score: the common recommender (one GP for every arm) names its best tested stripe, and its
true expected height over the landscape's true maximum is `rec_frac`.

| Arm | Policy | Fe (nm) | Al2O3 (nm) | Other eight inputs |
|---|---|---|---|---|
| qLogNEI, any film | exact GP, qLogNEI, the optimized search of PRs 107 and 108, pending runs cleared by request id | any, 0.3 to 6 | any, 3 to 40 | chosen |
| qLogNEI, 10 lots | the same, with the cleanroom budget: candidates take a lot's film, each search start is pinned to its lot (every lot gets one), requests snap to the nearest lot | 0.5, 1, 2, 3, 4.5 | 10 or 30 | chosen |
| random, any film | uniform random recipe | any | any | random |
| random, 10 lots | the same, snapped to the nearest lot | lot | lot | random |

The lots are the twin's ten defaults (`twin.facility.DEFAULT_LOTS`), fixed for the whole campaign. A 14-run check
before the grid ([`out/check_films.json`](out/check_films.json)) and every run of the grid confirm it: all 1,680 runs
of each lots arm grew a lot's film, and none of the 1,680 runs of each per-coupon arm did.

## Results

Recommended forest, % of each landscape's tallest; median (25th to 75th percentile) over 12 seeds:

| Arm | 35 runs | 70 runs | 140 runs |
|---|---|---|---|
| qLogNEI, any film | 57 (49 to 62) | 63 (59 to 69) | 72 (65 to 81) |
| qLogNEI, 10 lots | 55 (46 to 59) | 65 (59 to 75) | 69 (64 to 85) |
| random, any film | 9 (6 to 12) | 12 (9 to 16) | 15 (14 to 19) |
| random, 10 lots | 10 (8 to 12) | 14 (11 to 19) | 16 (14 to 26) |

Paired gap, any film minus lots, in percentage points (Wilcoxon signed-rank, two-sided):

| Policy | Runs | Median gap (25th to 75th) | Mean gap (95 % CI) | Any film wins | p |
|---|---|---|---|---|---|
| qLogNEI | 35 | +1.6 (-3.1 to +10.9) | +3.4 (-4.4 to +11.3) | 7 of 12 | 0.47 |
| qLogNEI | 70 | -2.0 (-13.9 to +10.0) | -3.9 (-13.9 to +6.0) | 5 of 12 | 0.62 |
| qLogNEI | 140 | -1.1 (-8.4 to +5.0) | -0.8 (-8.6 to +7.1) | 6 of 12 | 0.85 |
| random | 35 | -0.6 (-2.2 to 0.0) | -1.3 (-2.4 to -0.1) | 2 of 12 | 0.012 |
| random | 70 | -0.5 (-3.1 to -0.1) | -1.4 (-3.7 to +0.8) | 3 of 12 | 0.15 |
| random | 140 | -0.7 (-2.1 to 0.0) | -1.4 (-4.0 to +1.2) | 3 of 12 | 0.15 |

![Choosing each coupon's film did not beat ten cleanroom lots](out/lots_vs_percoupon.png)

- **The lots' ceiling** ([`ceiling.py`](ceiling.py)): with the other eight inputs ideal, the best lot film grows
  97 % of the tallest forest (median; 91 to 100 % over the 12 landscapes). The best film is 2 nm Fe on 30 nm Al2O3 on 7
  landscapes, 3 on 30 on 4, and 3 on 10 on 1. The same search at the oracle's own best film returns 100.00 % on all 12.
- **Films chosen.** Free to choose, qLogNEI went where the oracle's best films are: Fe median 2.4 nm (1.9 to 2.9) over
  its 1,596 runs after the common start, and Al2O3 at the 40 nm edge of the recipe box on 57 % of them. Its final
  recommendations stand on Fe 2.4 nm (stripe; 2.2 to 2.5) and Al2O3 40 nm (23 to 40). The oracle's best films are
  Fe 2.1 to 2.9 nm and Al2O3 15 to 40 nm, at the 40 nm edge on 5 of 12 landscapes. The lots arm used 2/30 (34 % of
  its runs) and 3/30 (27 %) most, and recommended from them on all 12 seeds.
- **Speed.** Median runs until the recommendation first reaches 50, 60 and 70 % of the tallest: 35, 42 and 80 with
  any film; 28, 46 and 74 with lots.
- **Scale of the noise.** The same qLogNEI any-film arm, rerun here on the same 12 seeds, scores 72 % against 80 % in
  the earlier grid ([`twin/out/policies`](../../../../twin/out/policies/), made on another CPU at earlier commits with
  the same search), with a median per-seed difference of 12 points. Last-bit differences change a campaign's path,
  so the -20 to +21 point per-seed gaps here ([`out/tables.md`](out/tables.md)) are the same size as that noise.

## What the gap means

In the twin, choosing each coupon's film finds no taller forest than picking from ten lots within 140 runs. For
qLogNEI the gap is -1 point at 140 runs (p = 0.85), and the 95 % interval of the mean gap stops at +7 points. For
random search, lots are slightly ahead, by about 1 point: snapping puts 10 % of random runs on the 2 and 3 nm Fe
lots over 30 nm Al2O3, while random films land near them (Fe 1.8 to 3.2 nm, Al2O3 25 nm or more) 4 % of the time.
The ceiling says why the films matter so little here: the best lot already grows 97 % of the tallest forest, while
both optimizers stop near 70 %, held back by the other eight settings. Moving from the best lot to the true best
film is worth about 3 % of height, much less than the optimizer is still missing elsewhere.

So the twin gives no case for the evaporator on the speed of finding tall forests. Its case has to rest on what
lots cannot do, which this study does not score: films off a grid chosen in advance, film-dependence questions,
the air break, wedges and gradients.

## Limits

- 140 runs is about 9 days of the cell for qLogNEI (8.8 days median of cell time, run around the clock; 6.5 for
  random). Longer campaigns could separate the arms: the per-coupon ceiling is 100 %, the lots' 97 %.
- The truth is a model calibrated to the literature, not measurements of this instrument. Its best films sit next
  to the default lots (Fe 2 to 3 nm on 30 nm Al2O3) because both come from the same literature, and its height
  changes slowly with the film there (on the five landscapes whose best film has 40 nm Al2O3, the best lot comes
  within 2 to 6 %). If the instrument's height depends more sharply on the film, or its best film lies far from the
  grid, lots cap lower than 97 %.
- The lots stay the twin's ten default films for the whole campaign. A real cleanroom could add lots weeks later
  (the twin's `catalyst_lots` hook; not exercised here).
- Film scatter is identical in all arms: each coupon draws its own Fe and Al2O3 error. A real lot shares one film
  error across its coupons (not modeled).
- Height only. Modulus, recovery or the stated performance score may depend on the film differently. No coupon
  supply limits: every film is always in stock.
- 12 landscapes, one noise draw each. The 95 % interval of the mean gap spans about 16 points at 140 runs (-8.6
  to +7.1), so a smaller real difference would not show.

## Files

| File | What it is |
|---|---|
| [`run_lots.py`](run_lots.py) | the driver: four arms, the pre-grid film check (`--check`), one JSON row per campaign |
| [`ceiling.py`](ceiling.py) | the lots' ceiling per landscape (Sobol, L-BFGS-B and Nelder-Mead on the noise-free truth) |
| [`analyze.py`](analyze.py) | the tables: `out/summary.json`, `out/tables.md` |
| [`figure.py`](figure.py) | the figure and its data: `out/lots_vs_percoupon.png`, `.csv` |
| [`out/rows.jsonl`](out/rows.jsonl) | 48 campaigns: regret curves, every run's film, the recommended film, seeds, timing, versions, pin, commit |
| [`out/ceiling.json`](out/ceiling.json) | every lot film's best height on each landscape, and the controls |
| [`out/summary.json`](out/summary.json), [`out/tables.md`](out/tables.md) | every number above, per seed too |
| [`out/check_films.json`](out/check_films.json) | the 14-run check before the grid |
| [`out/env-freeze.txt`](out/env-freeze.txt) | the Python environment (pip freeze) |
| [`out/SOURCES.md`](out/SOURCES.md), `out/MANIFEST.json` | what each output is and what made it |

## How to regenerate

On the runner, Python 3.14.4, `torch==2.15.0` from the CPU index, then `pip install -r twin/requirements.txt`. The
grid took 1 h 42 min on 3 single-thread workers (4.9 CPU-hours); the ceiling, 2 minutes.

```bash
PYTHONHASHSEED=0 python design/substrate/catalyst-module/twin-lots/run_lots.py --check
PYTHONHASHSEED=0 python design/substrate/catalyst-module/twin-lots/run_lots.py \
    --arms qlognei_percoupon,qlognei_lots,random_percoupon,random_lots --seeds 0-11 --runs 140 --workers 3
PYTHONHASHSEED=0 python design/substrate/catalyst-module/twin-lots/ceiling.py --seeds 0-11 --workers 3
python design/substrate/catalyst-module/twin-lots/analyze.py
python design/substrate/catalyst-module/twin-lots/figure.py --title "Choosing each coupon's film did not beat ten cleanroom lots: both reach about 70 % of the tallest forest"
```

`run_lots.py` skips campaigns already in `out/rows.jsonl`; delete it to rerun all. Each process applies the twin's
portable numerical pin (`twin/repro.py`) and records it in its row. `out/MANIFEST.json` records the commands, the
sources and every output's SHA-256; rewrite it after committing the scripts (keep its `command`), then check it:

```bash
D=design/substrate/catalyst-module/twin-lots
python .claude/skills/provenance/scripts/manifest.py write $D/out --cmd "<the command field of out/MANIFEST.json>" \
    --packages torch,botorch,gpytorch,linear_operator,numpy,scipy,matplotlib,pandas \
    --sources $D/run_lots.py $D/ceiling.py $D/analyze.py $D/figure.py twin/policy_loop.py twin/policies.py \
    twin/acqopt.py twin/surrogates.py twin/facility.py twin/repro.py twin/truth.py twin/truth_growth.py \
    twin/truth_mech.py twin/noise.py twin/physics.py twin/data/truth_noise_params.json twin/out/truth/oracle.json \
    twin/requirements.txt simulation/campaign/virtual_lab.py simulation/campaign/engine.py simulation/campaign/surrogates.py
python .claude/skills/provenance/scripts/manifest.py check $D/out
```
