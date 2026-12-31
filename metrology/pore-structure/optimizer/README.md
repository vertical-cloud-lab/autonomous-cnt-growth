# Optimizer option: score repeatability and a target density (issue 122, item 6)

**Status (2026-12-31): agent-proposed and SIMULATED.** No growth run, droplet test or weighing is behind any number
here. In `twin/`, only two files are new ([`twin/repeat_target.py`](../../../twin/repeat_target.py) and
[`twin/tests/test_repeat_target.py`](../../../twin/tests/test_repeat_target.py)); nothing existing changed. No arm in
`twin/policies.py` calls the new module, so no published twin result changes. Nothing ran on the supercomputer.

Rob's patterned, partly infiltrated forests need "reproducible geometry and pore structure" ([README](../README.md)).
Published optimization studies, and the twin's own arms ([`twin/POLICIES.md`](../../../twin/POLICIES.md)), score
forest height. This folder adds an option, off by default, that also scores run-to-run repeatability and closeness to
a target density (or, once the droplet test exists, a target flow spacing), and tests it in a small simulated
comparison on the twin.

## 1. The option

`twin/repeat_target.py` scores one recipe from its replicate runs (records shaped like `Truth.sample()` output, or
real ones):

score = Hs - w_repeat x R - w_target x T

| Term | What it is | Default |
|---|---|---|
| Hs | the mean over runs and stripes of ln(final height + 1 µm), the quantity the twin's GPs model | always in |
| R | for each output in `repeat_on`, the run-to-run CV net of the known measurement noise, divided by `cv_ref` | height and density; `cv_ref` 0.15 (Oliver et al. 2013's automated-furnace height CV); `w_repeat` 1 |
| T | abs(ln(mean density / target)) / `rho_log_tol`, plus the same for the flow spacing when it is targeted | no target; tolerance ln 1.25 (25 %); `w_target` 1 |

Each term is capped at 3 (a CV of 45 % or a density miss of a factor of 2 costs the most), so a recipe that grows no
forest scores about -9 rather than -30. A cap of 10 put half of the random recipes at -28 to -30; with the cap at 3,
Bayesian optimization's picks on 8 seeds were a little taller (1.2 mm against 0.8 mm, median), within the spread
between seeds. With `enabled=False`, the default, the score is exactly Hs, whatever else is set.

- **The CV, net of measurement noise:** sqrt(max(s^2 - mean measurement variance, 0)) / (c4 x mean), where s is the
  standard deviation over the replicates and c4 corrects its small-sample bias (0.80 for two runs).
  - **Height noise** is the in-situ camera of [`twin/noise.py`](../../../twin/noise.py): a 5 % edge effect and a
    1.6 % reading error per stripe, 0.9 µm, and a 1 % scale error per run.
  - **Density noise** depends on `density_source`.
    - `"weighing"`: the balance (`bal_mg`: 0.02 mg as in the twin, or 0.003 mg) over the twin's 6 x 13 mm window
      (0.78 cm²), plus the height reading in the volume. That is about 6 % on a 500 µm forest of 0.0094 g/cm³ and
      about 55 % on a 50 µm one.
    - `"droplet"`: the solid fraction from the drop's wetted area. Its absolute 1 sigma is 0.032 at 500 µm and
      0.051 at 50 µm, which matches the "phi by drop area, random" column of the droplet error budget
      ([`../droplet/out/error_budget.md`](../droplet/out/error_budget.md); checked in `out/summary.json`,
      `droplet_check`). The twin's forests have solid fractions of 0.004 to 0.04, so this error is one to ten times
      the value it measures.
    - `"record"`: each record's own `sigma["rho_g_cm3"]`.
- **No forest, no density:** density readings from runs under 20 µm are ignored. A recipe with no usable reading
  gets the capped penalty.
- **Pore size.** A `target_pore_nm`, or `"s_flow"` in `repeat_on`, needs a measured flow spacing on every run: the
  record field `s_flow_nm` from the droplet test. Its random noise is 8.5 % per run (3 % instrument and the 8 %
  per-run model error of the droplet error budget) unless the record carries its own sigma. The twin's truth has no
  pore size, so on twin records this raises `NotImplementedError` (section 4). On records that carry the field, the
  spacing is scored like density. An absolute pore target also needs the droplet model's SEM calibration (about 10 %
  systematic after it, much more before it; see the droplet error budget). Repeatability does not.
- **One run cannot show repeatability.** With `w_repeat` above 0, `score` raises `ValueError` on a single run; use
  `w_repeat=0` (the target only) for single runs.

### How to switch it on

```python
from twin.repeat_target import RepeatTarget, score, details
opt = RepeatTarget(enabled=True, target_rho_g_cm3=0.023)                 # repeatability and a density target
opt = RepeatTarget(enabled=True, w_repeat=0.0, target_rho_g_cm3=0.023)   # the target only; works on single runs
opt = RepeatTarget(enabled=True, target_rho_g_cm3=0.023, bal_mg=0.003)   # with a 3 ug balance
score(records, opt)      # records: the replicate runs of ONE recipe
details(records, opt)    # every term: the net and raw CVs, the density miss and its standard error
```

The follow-up is to wire the option into `twin/policies.py` behind an `objective=` keyword, so that the BoTorch arms
model the composite score. That waits for Rob to set the targets, tolerances and weights; the defaults here are
placeholders.

## 2. The comparison

[`compare.py`](compare.py) runs small campaigns on the twin's truth ([`twin/TRUTH.md`](../../../twin/TRUTH.md)). The
truth is never shown to the arms.

- **Landscapes:** 16 truth seeds (0 to 15).
- **Budget:** 60 runs per campaign, at fidelity `indent`: heights from the in-situ camera, density from weighing.
- **Arms.** These are light versions written for this comparison; the twin's BoTorch arms are not used.
  - `random`: random recipes in the 10-input box. It recommends its best-scoring recipe.
  - `ofat` (one factor at a time): it starts from a mid-box reference recipe: 750 °C, 2 nm Fe on 10 nm Al₂O₃,
    20 % C₂H₄, H₂ half of the rest, no He, 50 ppm water, 700 sccm, preheat off, 10 min. It steps each of the ten
    inputs in a grower's order (temperature, C₂H₄, H₂, Fe, time, water, flow, Al₂O₃, He, preheat) through three
    levels a quarter of its range apart, keeps the best and moves on. If runs remain, a second pass uses half the
    step.
  - `bo`: a Gaussian process (scikit-learn, a Matern 2.5 kernel with one length scale per input plus white noise,
    on the unit cube). It chooses by expected improvement over 3000 candidates (a third of them near the five best),
    one recipe at a time after 10 random ones (6 when each recipe gets two runs). It recommends the evaluated recipe
    with the best posterior mean.
- **Configurations.** Every configuration of one arm and seed draws from the same random-number streams.

| Configuration | Score | Runs | Density from |
|---|---|---|---|
| height only (default) | ln(H + 1 µm), option off | 60 recipes x 1 | (not used) |
| target only | option on, `w_repeat=0` | 60 x 1 | 0.02 mg balance; 3 µg balance; drop area |
| target only, 30 x 2 | the same | 30 recipes x 2 runs | 0.02 mg balance |
| option on | repeatability and target | 30 x 2 | 0.02 mg balance; 3 µg balance; drop area |

  The "target only, 30 x 2" configuration separates two effects: the cost of spending runs on replicates (at a fixed
  score) and the effect of the repeatability term (at a fixed allocation).
- **Target density:** 0.023 g/cm³. It is the median noise-free density of forests over 50 µm among 20,000 random
  recipes per seed, pooled over the 16 seeds (middle half 0.014 to 0.036 g/cm³). Rob has not set a target; this is
  a convenient value inside the reachable range.
- **Scoring on the truth.** Each recommended recipe gets 200 runs with the instruments' noise switched off; the
  run-to-run scatter stays. They give its true mean height, its true CVs of height and density, the distance of its
  mean density from the target, the share of its runs within 25 % of the target, and the true composite score (the
  option's formula with true values).
- **References** (not arms). For each seed, 20,000 random recipes are screened on the truth's noise-free values and
  refined by a local search, once for height ("tallest in the truth") and once for height on target ("best on
  target"), then scored the same way.
- **Statistics:** medians over the 16 seeds, with the interquartile range in brackets. The run takes 4.5 to 5 min on
  4 cores.

## 3. Results (SIMULATED)

![A density target lifts Bayesian optimization's on-target runs from 9 to 64 %; two-run repeatability scoring mostly costs height](out/fig_compare.png)

The summary table is [`out/summary.md`](out/summary.md), with every configuration and the paired comparisons. Every
campaign, with its recommended recipe, is in [`out/results.csv`](out/results.csv).

| Arm | Scoring (density by 0.02 mg weighing) | True mean height (mm) | Runs within 25 % of target | True height CV | True composite |
|---|---|---|---|---|---|
| random | height only (default) | 1.1 (0.8 to 1.4) | 47 % (9 to 53) | 14 % (12 to 15) | 3.37 (2.06 to 3.70) |
| random | target only, 60 x 1 | 0.66 (0.52 to 1.41) | 52 % (42 to 60) | 15 % (14 to 18) | 3.24 (2.29 to 3.90) |
| random | option on, 30 x 2 | 0.29 (0.15 to 0.76) | 55 % (39 to 63) | 14 % (12 to 18) | 2.23 (1.33 to 2.90) |
| one factor at a time | height only (default) | 3.8 (3.0 to 4.1) | 44 % (25 to 64) | 17 % (16 to 17) | 4.54 (3.92 to 5.04) |
| one factor at a time | target only, 60 x 1 | 0.85 (0.17 to 2.23) | 60 % (47 to 64) | 13 % (12 to 16) | 3.52 (2.08 to 4.46) |
| one factor at a time | option on, 30 x 2 | 0.19 (0.07 to 0.36) | 48 % (38 to 67) | 13 % (12 to 14) | 1.77 (0.88 to 3.01) |
| Bayesian optimization | height only (default) | 6.0 (5.4 to 6.7) | 9 % (4 to 28) | 18 % (17 to 19) | 3.77 (3.23 to 4.44) |
| Bayesian optimization | target only, 60 x 1 | 2.3 (1.3 to 4.3) | 64 % (55 to 67) | 18 % (17 to 20) | 4.43 (3.76 to 4.81) |
| Bayesian optimization | target only, 30 x 2 | 1.6 (0.4 to 3.1) | 50 % (28 to 61) | 21 % (17 to 26) | 2.89 (2.13 to 3.56) |
| Bayesian optimization | option on, 30 x 2 | 0.82 (0.41 to 1.26) | 61 % (41 to 64) | 14 % (12 to 18) | 3.12 (2.31 to 4.04) |
| reference | tallest in the truth | 10.0 (9.6 to 10.5) | 8 % (2 to 13) | 20 % (20 to 21) | 3.88 (3.47 to 4.27) |
| reference | best on target in the truth | 7.4 (6.2 to 8.0) | 71 % (69 to 72) | 18 % (17 to 20) | 5.95 (5.87 to 5.97) |

The true density CV is 21 to 23 % for every arm, configuration and reference.

1. **Scoring the target changes what Bayesian optimization recommends.** Scoring height only, it recommends the
   tallest forest it finds: 6.0 mm, 59 % of the tallest in the truth. Those forests are 1.7 times too dense (1.4 to
   1.9), and only 9 % of their runs land within 25 % of the target. With the target scored (60 single runs), 64 %
   do, better in 15 of 16 seeds, and the height drops to 2.3 mm, 36 % of the height-only pick (21 to 76 %, paired by
   seed). The truth has on-target recipes at 74 % of the tallest (7.4 mm, with 71 % of runs on target), so most of
   the height loss comes from the search: in 60 runs the optimizer finds the target before it finds the height.
2. **In this twin, two-run repeatability scoring costs more height than it returns.**
   - **The repeatability term, at a fixed allocation** (30 recipes x 2 runs, both scoring the target): it lowers the
     true height CV of the pick by 6 points (paired median; -14 to -2) but keeps 55 % of the height (27 to 102 %).
     The composite barely moves (+0.13, better in 9 of 16 seeds).
   - **Replicates, at a fixed score:** spending the runs as 30 x 2 rather than 60 x 1 costs more. With the target
     only, it keeps 79 % of the height, puts 7 points fewer runs on target and lowers the composite by 1.0 (better in
     4 of 16).
   - **Overall:** the option as specified (repeatability and target, 30 x 2) puts 61 % of runs on target (+34
     points) at 0.82 mm (13 % of the height-only pick). Its composite is slightly below height-only's (-0.34, better
     in 6 of 16 seeds).
   - **Why:** two runs estimate a CV poorly. At the reference recipe the repeatability term's standard deviation
     between pairs of runs is 1.3 in ln-height units, against 0.07 for the height score. And the twin's run-to-run
     density scatter is 21 to 23 % at every recipe the arms picked (19 to 25 % across random forests), so only the
     height CV (11 to 34 % across random forests) can be improved by choosing a recipe. The same scatter means no
     recipe puts more than about 71 % of its runs within 25 % of a target.
3. **Random search and one factor at a time.**
   - **Height only:** random search finds 1.1 mm (11 % of the tallest) and one factor at a time 3.8 mm (38 %). Their
     picks land on the target about half the time by chance (47 % and 44 %), because the target is the median
     density of random forests.
   - **Target scored:** random search's pick changes in only 9 of 16 seeds (52 % on target). One factor at a time
     reaches 60 % on target but drops to 0.85 mm: moving one input at a time, it reaches the target density by giving
     up the inputs that make height.
   - **Full option (30 x 2):** both fall to 0.2 to 0.3 mm and gain little on target (55 % and 48 %). In 3 of 16
     seeds, one factor at a time ends on a recipe whose forests average 25 to 33 µm, under 50 µm in almost every run
     (Bayesian optimization once, at 47 µm).
4. **What measurement noise does.**
   - **Weighing on a 0.02 mg balance or a 3 µg one makes no difference to hitting the target here.** Bayesian
     optimization with the target only puts 64 % of runs on target with the 0.02 mg balance and 66 % with the 3 µg
     one (paired median +0 points, better in 7 of 16). Its picks are 1.3 to 4.3 mm tall (middle half). There the
     0.02 mg balance's own error on the 0.78 cm² window is under 1 %, and the 3 % height reading in the volume
     dominates with either balance. A 50 µm forest is different: at the target density the 0.02 mg balance gives
     22 % and the 3 µg one 4.5 % (55 % and 9 % at the droplet error budget's solid fraction of 0.006). This
     comparison rewards height, so it does not test a short-forest target.
   - **Density from the drop's wetted area cannot steer to a target.** With the target only, Bayesian optimization
     puts 3 % of runs on target (0 to 32 %), against 64 % by weighing (better in only 1 of 16 seeds), no better
     than scoring height alone. With the full option it is 20 %. On these forests the area's error is one to ten
     times the solid fraction, so the score follows noise. The droplet test's job is the flow spacing; the solid
     fraction it needs has to come from weighing.

## 4. What the simulator can't represent yet

- **Pore size.** The truth has no pore size. It holds the forest's density, the tube diameter, the alignment and,
  inside, the active tube number density. An ideal-array spacing computed from those (for example s = d sqrt(pi /
  (4 phi))) would add no information beyond density and diameter. It would also ignore what sets the real flow
  spacing: bundling, waviness and densification. So the pore target raises `NotImplementedError` on twin records
  rather than inventing a spacing. It works on records carrying `s_flow_nm`, once droplet tests exist.
- **Infiltration.** The truth grows as-grown forests only. It has no coating or infiltrated carbon mass, and its
  spacing and density do not change with infiltration. Rob's partly infiltrated forests cannot be simulated, and
  the density target here is an as-grown one.
- **Droplet-induced densification.** A liquid can pull bare tubes into cells as it dries, so the drop may change the
  forest it measures. Neither the truth nor the droplet model has this; the cheap test of
  [README section 7](../README.md) measures it.
- **The twin against the patterned sample.** The plain twin is taken to be what the patterned sample next to it
  grew. Pattern edges, loading and local gas depletion are not modeled. Also, the twin's weighing averages all
  three catalyst stripes (the truth weighs the coupon); only the 0.78 cm² area is the window's.
- **How the run-to-run scatter is set, and on how few data.**
  - **One recipe of one automated furnace:** the run-level scatter (log standard deviations 0.10 on the growth
    rate, 0.13 on the catalyst lifetime and 0.21 on the active tube density) is fitted to the standard recipe of
    Oliver et al. 2013 (26 heights, 15 % CV; 29 densities, 23 % CV;
    [`twin/data/truth_noise_params.json`](../../../twin/data/truth_noise_params.json)).
  - **Spread to other recipes by assumption:** the scatter reaches other recipes only through input scatter
    (temperature 2.5 K, water 15 % plus 2 ppm, flows 1 %), amplified where the response is steep, plus an assumed
    lifetime term at the cliffs.
  - **So** the recipe dependence of the scatter is a model assumption, and the density CV is almost the same at
    every recipe by construction. This option is meant to find recipes with much lower scatter if a real reactor
    has them; the twin cannot say whether it does.
- **Catalyst-film scatter.** Each run here gets the requested film; the twin's facility draws the film scatter, and
  this comparison has no facility. So the run-to-run scatter is understated, most at thin Fe, and the iron
  variation that REQ-206 limits is not in it.
- **Tar faults, reactor seasoning, time and cost.**
  - **Tar faults** (`Truth.fault_prob`) are not drawn, so a recipe that spoils runs is not penalized. The picks'
    fault probabilities are in `results.csv`: under 1 % for all but 6 of the 384 picks. The largest are one
    random-search recipe at 23 % (picked in three configurations) and one Bayesian-optimization pick at 14 %.
  - **Seasoning:** the reactor is always seasoned.
  - **Time and cost:** runs are counted, not timed or costed.
- **The drop as a density gauge** is a Gaussian error on the solid fraction, sized from the error budget, not a
  simulated drop.
- **Weights and target.** The weights (1), the reference CV (15 %), the tolerance (25 %), the cap (3) and the target
  (0.023 g/cm³) are placeholders. A different trade-off moves every number in section 3.

## 5. Follow-ups

- Wire the option into `twin/policies.py` behind `objective=` once Rob sets the targets: density or flow spacing,
  the tolerance, and how much height a point of CV is worth.
- Estimate repeatability from more than two runs per recipe: model the run-to-run variance across recipes (a second
  GP on the log variance of the replicates, or a heteroscedastic GP), or replicate only the leading candidates,
  rather than a two-run CV per recipe.
- Test a short-forest target (a 50 µm chromatography twin, height held rather than rewarded), where the balance's
  noise matters.
- Once droplet tests run, records carry `s_flow_nm` and the pore target is live; SEM on a few samples sets its
  absolute scale.

## 6. Reproduce

From the repository root, with Python 3.12, numpy, scipy, matplotlib, scikit-learn and pytest (set
`PIP_TIMEOUT=600 PIP_RETRIES=2` before installing):

```bash
python -m pytest twin/tests/test_repeat_target.py -q    # 10 tests, under a second
python metrology/pore-structure/optimizer/compare.py    # 16 seeds, 4 workers, 4.5 to 5 min -> out/*.csv, *.md, *.json
python metrology/pore-structure/optimizer/figure.py     # out/fig_compare.png from out/results.csv
```

Seeds fix every random stream, and a second full run reproduced `out/results.csv` exactly. The versions, the
commit and the inputs are in `out/summary.json`.

## Files

| File | What it holds |
|---|---|
| [`twin/repeat_target.py`](../../../twin/repeat_target.py) | the option (`RepeatTarget`, `score`, `details`, the noise models) |
| [`twin/tests/test_repeat_target.py`](../../../twin/tests/test_repeat_target.py) | its tests: off equals the height score, spread scores lower, target closeness, noise removal, the pore error |
| [`compare.py`](compare.py) | the comparison: the lab, the three arms, scoring on the truth, the references, the summaries |
| [`figure.py`](figure.py) | the figure |
| [`out/results.csv`](out/results.csv) | one row per seed, arm and configuration (plus the references), with the recommended recipe and its true outcome |
| [`out/summary.md`](out/summary.md), [`out/summary.csv`](out/summary.csv), [`out/summary.json`](out/summary.json) | medians and interquartile ranges, the paired comparisons, and the run's metadata |
| [`out/fig_compare.png`](out/fig_compare.png) | the figure |
