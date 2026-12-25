# Sizing the CNT twin's grids

> **Provisional (issue 72, 2026-12-25).** The Bayesian-optimization arms behind these sizes had two faults: runs that had landed stayed pending in the twin's facility (`Policy.inflight()` matched by recipe, not by request), and the acquisition function was scored on a fixed candidate list instead of being optimized. Both are fixed; until they are redone, treat them as provisional. Status and the full list: [`twin/PROVISIONAL.md`](../../PROVISIONAL.md). The rows with both fixes are re-timed in [`twin/orc/FIX_PLAN.md`](../../orc/FIX_PLAN.md).

Made by `python -m twin.bench size` from the committed rows (`twin/out/bench/runs/`) and the decision costs (`twin/out/bench/decision_cost*.json`); the model is in `twin/sizing.py` (`twin_estimate`). Everything is simulated. Hours are CPU core-hours (one thread a row); ORC hours are the runner's times 1.73, ORC's factor measured on AMD EPYC 7763 64-Core Processor nodes (`twin/out/bench/orc_factor.json`); rows made on ORC count at the seconds they took there. No grid needs a GPU.

## The ORC plans (what twin/orc/BRIEF.md submits; rows already committed are left out)

| Order | Tier | Plan | Rows | Runner core-h | ORC core-h | Longest row on ORC (h) | Wall with 25 jobs (h) | TIME | MEM | Peak a row (MB) |
|---|---|---|---|---|---|---|---|---|---|---|
| smoke |  | orc-smoke | 1 | 0.1 | 0.2 | 0.17 | 0.2 | 02:00:00 | 24G | 4,009 |
| 1 | 1 | twin-window-1y | 24 | 1,618.3 | 2,799.6 | 224.06 | 224.1 | 20-19:00:00 | 24G | 4,348 |
| 2 | 1 | twin-decade | 0 | 0.0 | 0.0 | 0.00 | 0.0 | 02:00:00 | 16G | 0 |
| 3 | 1 | c70-decade | 3 | 0.2 | 0.3 | 0.10 | 0.1 | 02:00:00 | 16G | 1,644 |
| 4 | 2 | twin-gp-decade | 32 | 58,095.4 | 100,505.0 | 6,159.09 | 6,159.1 | 569-19:00:00 | 24G | 4,348 |
| 5 | 2 | twin-gp-asis-1y | 12 | 34.8 | 60.2 | 5.02 | 5.0 | 13:00:00 | 24G | 4,009 |
| tier 1 | | twin-window-1y, twin-decade, c70-decade | 27 | 1,618.5 | 2,799.9 | 224.06 | 224.1 | | | |
| tier 2 | | twin-gp-decade, twin-gp-asis-1y | 44 | 58,130.2 | 100,565.2 | 6,159.09 | 6,159.1 | | | |

## The grids (every row, made or not)

| Grid | Engine | Arms | Seeds | Horizons (years) | Rows | Runner core-h | ORC core-h | GPU-h | Longest row on ORC (h) | Wall on ORC with 10 / 25 / 50 four-core jobs (h) | Arms without an estimate |
|---|---|---|---|---|---|---|---|---|---|---|---|
| initial_twin_window | twin | `TWIN_WINDOW_INITIAL` | 12 | 1 | 60 | 1,619.4 | 2,801.6 | 0 | 224.06 | 224.1 / 224.1 / 224.1 | none |
| initial_twin_gp_orc | twin | `TWIN_GP_ORC` | 12 | 1 | 12 | 34.8 | 60.2 | 0 | 5.02 | 5.0 / 5.0 / 5.0 | none |
| full_c70_10y | campaign70 | `C70_ARMS` | 16 | 10 | 112 | 12.6 | 21.8 | 0 | 0.27 | 0.5 / 0.3 / 0.3 | none |
| full_twin_10y | twin | `TWIN_DECADE` | 16 | 10 | 160 | 26.0 | 45.1 | 0 | 0.67 | 1.1 / 0.7 / 0.7 | none |
| window_gp_10y | twin | `TWIN_GP_WINDOW` | 16 | 10 | 32 | 58,095.4 | 100,505.0 | 0 | 6,159.09 | 6159.1 / 6159.1 / 6159.1 | none |
| full_c70_5y | campaign70 | `C70_ARMS` | 16 | 5 | 112 | 8.3 | 14.4 | 0 | 0.18 | 0.4 / 0.2 / 0.2 | none |
| full_twin_5y | twin | `TWIN_DECADE` | 16 | 5 | 160 | 11.6 | 20.1 | 0 | 0.29 | 0.5 / 0.3 / 0.3 | none |
| window_gp_5y | twin | `TWIN_GP_WINDOW` | 16 | 5 | 32 | 20,864.4 | 36,095.4 | 0 | 2,197.98 | 2198.0 / 2198.0 / 2198.0 | none |
| sparse_1y_as_written | twin | `TWIN_SPARSE` | 12 | 1 | 36 | 0.0 | 0.0 | 0 | 0.00 | 0.0 / 0.0 / 0.0 | proposed+sparse_qnipv, proposed+sparse_ucb, proposed+sparse_hybrid |
| sparse_10y_as_written | twin | `TWIN_SPARSE` | 16 | 10 | 48 | 0.0 | 0.0 | 0 | 0.00 | 0.0 / 0.0 / 0.0 | proposed+sparse_qnipv, proposed+sparse_ucb, proposed+sparse_hybrid |
| exact_gp_1y_as_written | twin | `TWIN_EXACT_GP` | 12 | 1 | 96 | 34.8 | 60.2 | 0 | 5.02 | 5.0 / 5.0 / 5.0 | proposed+qlognei, proposed+ucb, proposed+nipv_then_lognei, proposed+mf_qnipv, proposed+pigp_qlognei, proposed+hybrid_ucb, conventional+nipv_then_lognei |
| exact_gp_10y_as_written | twin | `TWIN_EXACT_GP` | 16 | 10 | 128 | 642.4 | 1,111.4 | 0 | 69.46 | 69.5 / 69.5 / 69.5 | proposed+qlognei, proposed+ucb, proposed+nipv_then_lognei, proposed+mf_qnipv, proposed+pigp_qlognei, proposed+hybrid_ucb, conventional+nipv_then_lognei |

## One row, by arm (runner CPU-hours; * past the measured horizon)

| Arm | 1 year | 2 years | 5 years | 10 years | Measured to (years) | Rows | Calibration | Basis | Plan at ten years (s) | Stripes at ten years | Peak memory (MB) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| twin:proposed+random | 0.011 | 0.022 | 0.038 | 0.065 | 10.0 | 16 |  | rows |  |  | 2,508 |
| twin:proposed+sobol | 0.011 | 0.022 | 0.038 | 0.065 | 10.0 | 16 |  | rows |  |  | 2,508 |
| twin:proposed+heuristic | 0.011 | 0.022 | 0.051 | 0.133 | 10.0 | 16 |  | rows |  |  | 2,427 |
| twin:proposed+tiered | 0.011 | 0.021 | 0.037 | 0.062 | 10.0 | 16 |  | rows |  |  | 2,508 |
| twin:proposed+conventional | 0.011 | 0.024 | 0.059 | 0.171 | 10.0 | 16 |  | rows |  |  | 2,556 |
| twin:proposed+qnipv | 2.900* | 7.056* | 19.468* | 40.151* | 0.287 | 1 | 0.221 | rows to 105 d, then decision_cost x 0.22 | 12.7 | 158,596 | 4,009 |
| twin:proposed+qlognei | n/a | n/a | n/a | n/a | None |  |  |  |  |  |  |
| twin:proposed+ucb | n/a | n/a | n/a | n/a | None |  |  |  |  |  |  |
| twin:proposed+nipv_then_lognei | n/a | n/a | n/a | n/a | None |  |  |  |  |  |  |
| twin:proposed+mf_qnipv | n/a | n/a | n/a | n/a | None |  |  |  |  |  |  |
| twin:proposed+pigp_qlognei | n/a | n/a | n/a | n/a | None |  |  |  |  |  |  |
| twin:proposed+hybrid_ucb | n/a | n/a | n/a | n/a | None |  |  |  |  |  |  |
| twin:proposed+sparse_qnipv | n/a | n/a | n/a | n/a | None |  |  |  |  |  |  |
| twin:proposed+sparse_ucb | n/a | n/a | n/a | n/a | None |  |  |  |  |  |  |
| twin:proposed+sparse_hybrid | n/a | n/a | n/a | n/a | None |  |  |  |  |  |  |
| twin:conventional+conventional | 0.004 | 0.009 | 0.014 | 0.020 | 10.0 | 16 |  | rows |  |  | 1,894 |
| twin:conventional+heuristic | 0.004 | 0.009 | 0.014 | 0.020 | 10.0 | 16 |  | rows |  |  | 1,709 |
| twin:conventional+nipv_then_lognei | n/a | n/a | n/a | n/a | None |  |  |  |  |  |  |
| twin:proposed+sparse_qnipv-w24 | 0.032 | 0.066 | 0.166 | 0.385 | 10.0 | 16 |  | rows |  |  | 13,137 |
| twin:proposed+sparse_ucb-w24 | 0.030 | 0.060 | 0.147 | 0.340 | 10.0 | 16 |  | rows |  |  | 19,818 |
| twin:proposed+sparse_hybrid-w24 | 0.033 | 0.064 | 0.162 | 0.365 | 10.0 | 16 |  | rows |  |  | 19,134 |
| twin:proposed+qnipv-w24 | 5.339* | 12.266* | 33.514* | 70.790* | 0.548 | 1 | 2.964 | rows to 200 d, then decision_cost x 2.96 | 14.21 | 158,899 | 4,009 |
| twin:proposed+ucb-w24 | 129.517* | 347.827* | 1270.510* | 3560.170* | 0.329 | 1 | 57.026 | rows to 120 d, then decision_cost x 57.03 (calibrated from day 108, past the switch to one tabulated posterior) | 51.42 | 158,899 | 4,348 |
| c70:sobol | 0.020 | 0.025 | 0.038 | 0.062 | 10.0 |  |  |  |  |  |  |
| c70:grid | 0.041 | 0.026 | 0.038 | 0.059 | 10.0 |  |  |  |  |  |  |
| c70:qnipv | 0.076 | 0.064 | 0.087 | 0.128 | 10.0 |  |  |  |  |  |  |
| c70:qnipv_cost | 0.045 | 0.076 | 0.105 | 0.157 | 10.0 |  |  |  |  |  |  |
| c70:ucb | 0.065 | 0.058 | 0.086 | 0.130 | 10.0 |  |  |  |  |  |  |
| c70:ei | 0.063 | 0.058 | 0.086 | 0.131 | 10.0 |  |  |  |  |  |  |
| c70:hybrid | 0.047 | 0.053 | 0.079 | 0.120 | 10.0 |  |  |  |  |  |  |

## Experiments in `twin/bench.py`

| Experiment | Engine | Rows | Made | Years | Runner core-h (all rows) | Rows without an estimate |
|---|---|---|---|---|---|---|
| initial | campaign70 | 84 | 38 | 1 | 4.29 | 0 |
| initial_twin | twin | 84 | 7 | 1 | 0.75 | 0 |
| initial_twin_window | twin | 60 | 36 | 1 | 1,619.41 | 0 |
| initial_twin_gp | twin | 12 | 0 | 1 | 34.80 | 0 |
| tiny_twin | twin | 4 | 4 | 0.3285 | 0.10 | 0 |
| smoke_model | twin | 3 | 3 | 0.3285 | 8.98 | 0 |
| smoke_orc | twin | 4 | 3 | 0.3285 | 0.10 | 0 |
| calib_gp | twin | 1 | 1 | 0.5476 | 2.15 | 0 |
| calib_asis | twin | 1 | 1 | 0.2875 | 0.08 | 0 |
| full | campaign70 | 112 | 109 | 10 | 12.58 | 0 |
| full_twin | twin | 160 | 160 | 10 | 26.04 | 0 |
| full_twin_gp | twin | 32 | 0 | 10 | 58,095.37 | 0 |
| gpcheck | campaign70 | 3 | 3 | 0.0683 | 0.03 | 0 |
| horizon | campaign70 | 2 | 2 | 0.1367 | 0.04 | 0 |
| tiny | campaign70 | 4 | 4 | 0.0102 | 0.01 | 0 |
| scaling | campaign70 | 7 | 7 | 10 | 0.79 | 0 |
