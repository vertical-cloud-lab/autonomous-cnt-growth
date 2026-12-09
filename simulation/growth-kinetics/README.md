# Growth kinetics with catalyst termination (model A of the simulation plan)

**Status (2026-12-09):** runs on the GitHub runner; fitted to published data; **not validated** on
this instrument, which does not exist yet. Figures are labeled "Simulation". Plan and context:
[`../plan.md`](../plan.md), sections 3, 4 and 6.

## Questions and decisions

| Script | Question | Decides |
|---|---|---|
| [`kinetics.py`](kinetics.py) | Does a kinetic model with catalyst termination fit published in-situ growth curves, and how does growth end? | whether the loop's planner starts from a physics prior; the simulated instrument for the benchmark |
| [`sensor_sizing.py`](sensor_sizing.py) | What sampling interval and height noise let one run measure the termination shape k? | the in-situ height sensor's requirement (in-situ task, issue 20) |
| [`closed_loop.py`](closed_loop.py) | How many runs do a grid, random recipes and a closed loop (with and without the in-situ curve, with a wrong physics prior) need? | whether the closed loop and in-situ height earn their place in the proposal |
| [`plot_closed_loop.py`](plot_closed_loop.py) | (figure) both closed-loop scores in all three benchmark scenarios, from the JSON | the plan's section 6.4 figure |
| [`animate_growth.py`](animate_growth.py) | (visual) three forests growing and terminating, from the fits | figure and video for the proposal and talks |

## Answers (with uncertainty)

- **How growth ends** ([`out/kinetics.txt`](out/kinetics.txt)): the single-lifetime model leaves
  systematic residuals on all 25 curves. A Weibull spread of lifetimes (stretched exponential, shape k)
  is preferred on 24 of 25: k = 0.44 to 0.97, median 0.67, 24 curves with k + 2 se < 1; ΔAICc
  median 88; median RMSE 0.023 µm vs 0.088 µm. No curve shows an abrupt stop within 600 s.
- **Global model** over temperature and pressure (12 parameters, two-stage fit): leave-one-curve-out
  final height error 35 % median (IQR 20 to 70 %, worst 218 %), against 91 % for the nearest
  measured recipe at the same temperature.
- **Sensor** ([`out/sensor_sizing.json`](out/sensor_sizing.json)): for se(k) ≤ 0.03 at k = 0.7,
  noise ≤ 1 % of the final height with sampling every 0.1 lifetime over a run of 7.5 lifetimes,
  or ≤ 0.3 % for runs of 2 to 4 lifetimes. Fisher agrees with Monte Carlo within 5 %.
- **Closed loop** ([`out/closed_loop.json`](out/closed_loop.json),
  [`out/closed_loop_softcliff.json`](out/closed_loop_softcliff.json), figure
  [`out/closed_loop_summary.png`](out/closed_loop_summary.png); plan, section 6.4): 16 campaigns
  of 30 runs per strategy. On the fitted model, the best recipe tested reached 90 % of the best in
  0, 5, 7 and 7 campaigns (grid, random, final-height loop, in-situ loop) at full run-to-run
  scatter, and 0, 5, 7 and 11 at a quarter of it; a deliberately wrong prior got 4 and 6. With a
  softer lifetime cliff, the grid got there in all 16. Differences of a few campaigns are not
  significant at 16 campaigns.

## Checks inside the scripts

- `kinetics.py`: the stretched model at k = 1 equals the single-lifetime model (max difference
  1.8e-15 µm; must be under 1e-9); leave-one-curve-out cross-validation; the repo's
  `growth_kinetics_fit.py` is run on every curve and its verdicts recorded.
- `sensor_sizing.py`: Fisher standard errors compared with Monte Carlo (300 noisy fits) at three
  points; the script fails if they differ by more than 25 %.
- `closed_loop.py`: same initial recipes for every strategy per seed; the grid's best recipe is
  reported (69 % of the optimum) so the grid is not scored below what it could reach.
- `data/digitize_einarsson2008.py`: refuses a PDF whose SHA-256 differs from arXiv:0708.1682v2;
  axis calibration residuals printed (under 0.001 s and 0.001 µm); point count per curve printed.

## What is not modeled

Gas-phase chemistry and heat transfer (models C and D); catalyst particle size distributions
explicitly (the Weibull shape stands in for them); density changes along the height; mechanical
coupling between tubes (model B); the chemistry the instrument will use (ethylene on Fe/Al2O3,
multiwall). The data have no repeated recipes, so run-to-run noise and model misfit are not
separated; the benchmark treats the whole scatter as noise (upper bound) and a quarter of it.

## How to regenerate

Python 3.12 with numpy 2.5.5, scipy 1.18.1, matplotlib 3.11.2, scikit-learn 1.9.1, pymupdf (any
recent), and ffmpeg for the video. From the repository root:

```bash
python simulation/growth-kinetics/data/digitize_einarsson2008.py \
    --out simulation/growth-kinetics/data/einarsson2008_fig3.csv \
    --check-plot simulation/growth-kinetics/data/einarsson2008_fig3_check.png   # downloads arXiv:0708.1682v2
python simulation/growth-kinetics/kinetics.py                                 # 30 s
python simulation/growth-kinetics/sensor_sizing.py                            # 10 s
python simulation/growth-kinetics/closed_loop.py --seeds 16 --runs 30 --noise-scale 1.0 0.25 --tag closed_loop        # 22 min on 4 cores
python simulation/growth-kinetics/closed_loop.py --seeds 16 --runs 30 --noise-scale 0.5 --cliff-n 8 \
    --strategies grid random bo_end bo_insitu --tag closed_loop_softcliff                                            # 7 min
python simulation/growth-kinetics/plot_closed_loop.py                         # 2 s
python simulation/growth-kinetics/animate_growth.py                           # about 10 min; writes out/growth_animation.mp4
```

The video is not in the tree (provenance skill: videos go to YouTube or release assets):
[YouTube](https://www.youtube.com/watch?v=lDpK3gHI_i0) (public, subscribers not notified).
[`out/MANIFEST.json`](out/MANIFEST.json) records the commit, command, versions and hashes of the
committed outputs.

## Source

E. Einarsson, Y. Murakami, M. Kadowaki, S. Maruyama, "Growth dynamics of vertically aligned
single-walled carbon nanotubes from in situ measurements", *Carbon* 46, 923-930 (2008),
[doi:10.1016/j.carbon.2008.02.021](https://doi.org/10.1016/j.carbon.2008.02.021);
preprint [arXiv:0708.1682v2](https://arxiv.org/abs/0708.1682v2). The digitized points are
measurements from that paper's Fig. 3, recovered from the preprint's vector graphics; cite the
paper when using them.
