# Sizing the CNT twin's grids

Made by `python -m twin.bench size` from the committed rows (`twin/out/bench/runs/`) and the decision costs (`twin/out/bench/decision_cost*.json`); the model is in `twin/sizing.py` (`twin_estimate`). Everything is simulated. Hours are CPU core-hours (one thread a row); ORC hours are the runner's times 1.33, ORC's factor measured on AMD EPYC 7763 64-Core Processor nodes (`twin/out/bench/orc_factor.json`); rows made on ORC count at the seconds they took there. No grid needs a GPU.

## The ORC plans (what twin/orc/BRIEF.md submits; rows already committed are left out)

| Order | Tier | Plan | Rows | Runner core-h | ORC core-h | Longest row on ORC (h) | Wall with 25 jobs (h) | TIME | MEM | Peak a row (MB) |
|---|---|---|---|---|---|---|---|---|---|---|
| smoke |  | orc-smoke | 1 | 0.1 | 0.1 | 0.13 | 0.1 | 02:00:00 | 32G | 6,320 |
| 1 | 1 | twin-window-1y | 24 | 39.3 | 52.2 | 3.02 | 3.0 | 09:00:00 | 280G | 56,090 |
| 2 | 1 | twin-decade | 112 | 8.0 | 10.6 | 0.15 | 0.2 | 02:00:00 | 16G | 1,200 |
| 3 | 1 | c70-decade | 3 | 0.2 | 0.3 | 0.10 | 0.1 | 02:00:00 | 16G | 1,644 |
| 4 | 2 | twin-gp-decade | 32 | 1,211.3 | 1,611.0 | 83.11 | 83.1 | 7-18:00:00 | 3536G | 723,198 |
| 5 | 2 | twin-gp-asis-1y | 12 | 45.3 | 60.2 | 5.02 | 5.0 | 13:00:00 | 584G | 118,234 |
| tier 1 | | twin-window-1y, twin-decade, c70-decade | 139 | 47.5 | 63.1 | 3.02 | 3.0 | | | |
| tier 2 | | twin-gp-decade, twin-gp-asis-1y | 44 | 1,256.5 | 1,671.2 | 83.11 | 83.1 | | | |

## The grids (every row, made or not)

| Grid | Engine | Arms | Seeds | Horizons (years) | Rows | Runner core-h | ORC core-h | GPU-h | Longest row on ORC (h) | Wall on ORC with 10 / 25 / 50 four-core jobs (h) | Arms without an estimate |
|---|---|---|---|---|---|---|---|---|---|---|---|
| initial_twin_window | twin | `TWIN_WINDOW_INITIAL` | 12 | 1 | 60 | 40.7 | 54.1 | 0 | 3.02 | 3.0 / 3.0 / 3.0 | none |
| initial_twin_gp_orc | twin | `TWIN_GP_ORC` | 12 | 1 | 12 | 45.3 | 60.2 | 0 | 5.02 | 5.0 / 5.0 / 5.0 | none |
| full_c70_10y | campaign70 | `C70_ARMS` | 16 | 10 | 112 | 16.2 | 21.6 | 0 | 0.27 | 0.5 / 0.3 / 0.3 | none |
| full_twin_10y | twin | `TWIN_DECADE` | 16 | 10 | 160 | 30.5 | 40.5 | 0 | 0.66 | 1.0 / 0.7 / 0.7 | none |
| window_gp_10y | twin | `TWIN_GP_WINDOW` | 16 | 10 | 32 | 1,211.3 | 1,611.0 | 0 | 83.11 | 83.1 / 83.1 / 83.1 | none |
| full_c70_5y | campaign70 | `C70_ARMS` | 16 | 5 | 112 | 10.7 | 14.2 | 0 | 0.18 | 0.4 / 0.2 / 0.2 | none |
| full_twin_5y | twin | `TWIN_DECADE` | 16 | 5 | 160 | 14.2 | 18.9 | 0 | 0.28 | 0.5 / 0.3 / 0.3 | none |
| window_gp_5y | twin | `TWIN_GP_WINDOW` | 16 | 5 | 32 | 457.2 | 608.1 | 0 | 29.67 | 29.7 / 29.7 / 29.7 | none |
| sparse_1y_as_written | twin | `TWIN_SPARSE` | 12 | 1 | 36 | 0.0 | 0.0 | 0 | 0.00 | 0.0 / 0.0 / 0.0 | proposed+sparse_qnipv, proposed+sparse_ucb, proposed+sparse_hybrid |
| sparse_10y_as_written | twin | `TWIN_SPARSE` | 16 | 10 | 48 | 0.0 | 0.0 | 0 | 0.00 | 0.0 / 0.0 / 0.0 | proposed+sparse_qnipv, proposed+sparse_ucb, proposed+sparse_hybrid |
| exact_gp_1y_as_written | twin | `TWIN_EXACT_GP` | 12 | 1 | 96 | 45.3 | 60.2 | 0 | 5.02 | 5.0 / 5.0 / 5.0 | proposed+qlognei, proposed+ucb, proposed+nipv_then_lognei, proposed+mf_qnipv, proposed+pigp_qlognei, proposed+hybrid_ucb, conventional+nipv_then_lognei |
| exact_gp_10y_as_written | twin | `TWIN_EXACT_GP` | 16 | 10 | 128 | 835.7 | 1,111.4 | 0 | 69.46 | 69.5 / 69.5 / 69.5 | proposed+qlognei, proposed+ucb, proposed+nipv_then_lognei, proposed+mf_qnipv, proposed+pigp_qlognei, proposed+hybrid_ucb, conventional+nipv_then_lognei |

## One row, by arm (runner CPU-hours; * past the measured horizon)

| Arm | 1 year | 2 years | 5 years | 10 years | Measured to (years) | Rows | Calibration | Basis | Plan at ten years (s) | Stripes at ten years | Peak memory (MB) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| twin:proposed+random | 0.012 | 0.025* | 0.045* | 0.074* | 1.0 | 1 |  | rows (own power law) |  |  | 1,198 |
| twin:proposed+sobol | 0.013 | 0.026* | 0.048* | 0.080* | 1.0 | 1 |  | rows (own power law) |  |  | 1,200 |
| twin:proposed+heuristic | 0.012 | 0.026* | 0.056* | 0.113* | 1.0 | 1 |  | rows (own power law) |  |  | 1,190 |
| twin:proposed+tiered | 0.012 | 0.026* | 0.048* | 0.084* | 1.0 | 1 |  | rows (own power law) |  |  | 1,198 |
| twin:proposed+conventional | 0.013 | 0.027* | 0.055* | 0.104* | 1.0 | 1 |  | rows (own power law) |  |  | 1,199 |
| twin:proposed+qnipv | 3.772* | 9.178* | 25.328* | 52.229* | 0.287 | 1 | 0.288 | rows to 105 d, then decision_cost x 0.29 | 12.7 | 158,596 | 1,529,756 |
| twin:proposed+qlognei | n/a | n/a | n/a | n/a | None |  |  |  |  |  |  |
| twin:proposed+ucb | n/a | n/a | n/a | n/a | None |  |  |  |  |  |  |
| twin:proposed+nipv_then_lognei | n/a | n/a | n/a | n/a | None |  |  |  |  |  |  |
| twin:proposed+mf_qnipv | n/a | n/a | n/a | n/a | None |  |  |  |  |  |  |
| twin:proposed+pigp_qlognei | n/a | n/a | n/a | n/a | None |  |  |  |  |  |  |
| twin:proposed+hybrid_ucb | n/a | n/a | n/a | n/a | None |  |  |  |  |  |  |
| twin:proposed+sparse_qnipv | n/a | n/a | n/a | n/a | None |  |  |  |  |  |  |
| twin:proposed+sparse_ucb | n/a | n/a | n/a | n/a | None |  |  |  |  |  |  |
| twin:proposed+sparse_hybrid | n/a | n/a | n/a | n/a | None |  |  |  |  |  |  |
| twin:conventional+conventional | 0.004 | 0.009* | 0.014* | 0.021* | 1.0 | 1 |  | rows (own power law) |  |  | 621 |
| twin:conventional+heuristic | 0.004 | 0.009* | 0.014* | 0.021* | 1.0 | 1 |  | rows (own power law) |  |  | 551 |
| twin:conventional+nipv_then_lognei | n/a | n/a | n/a | n/a | None |  |  |  |  |  |  |
| twin:proposed+sparse_qnipv-w24 | 0.041 | 0.083 | 0.212 | 0.496 | 10.0 | 16 |  | rows |  |  | 13,137 |
| twin:proposed+sparse_ucb-w24 | 0.038 | 0.075 | 0.188 | 0.438 | 10.0 | 16 |  | rows |  |  | 19,818 |
| twin:proposed+sparse_hybrid-w24 | 0.042 | 0.081 | 0.207 | 0.470 | 10.0 | 16 |  | rows |  |  | 19,134 |
| twin:proposed+qnipv-w24 | 1.003* | 2.301* | 6.267* | 13.216* | 0.329 | 1 | 0.551 | rows to 120 d, then decision_cost x 0.55 | 14.21 | 158,899 | 723,198 |
| twin:proposed+ucb-w24 | 2.269* | 6.111* | 22.311* | 62.488* | 0.0 |  |  | decision_cost only (no row: uncalibrated) | 51.42 | 158,899 | 4,348 |
| c70:sobol | 0.025 | 0.032 | 0.049 | 0.079 | 10.0 |  |  |  |  |  |  |
| c70:grid | 0.041 | 0.033 | 0.050 | 0.077 | 10.0 |  |  |  |  |  |  |
| c70:qnipv | 0.076 | 0.082 | 0.111 | 0.163 | 10.0 |  |  |  |  |  |  |
| c70:qnipv_cost | 0.057 | 0.097 | 0.134 | 0.200 | 10.0 |  |  |  |  |  |  |
| c70:ucb | 0.065 | 0.076 | 0.112 | 0.169 | 10.0 |  |  |  |  |  |  |
| c70:ei | 0.063 | 0.076 | 0.112 | 0.170 | 10.0 |  |  |  |  |  |  |
| c70:hybrid | 0.047 | 0.070 | 0.102 | 0.156 | 10.0 |  |  |  |  |  |  |

## Experiments in `twin/bench.py`

| Experiment | Engine | Rows | Made | Years | Runner core-h (all rows) | Rows without an estimate |
|---|---|---|---|---|---|---|
| initial | campaign70 | 84 | 38 | 1 | 4.50 | 0 |
| initial_twin | twin | 84 | 7 | 1 | 0.86 | 0 |
| initial_twin_window | twin | 60 | 36 | 1 | 40.71 | 0 |
| initial_twin_gp | twin | 12 | 0 | 1 | 45.26 | 0 |
| tiny_twin | twin | 4 | 4 | 0.3285 | 0.11 | 0 |
| smoke_model | twin | 3 | 2 | 0.3285 | 0.16 | 0 |
| smoke_orc | twin | 4 | 3 | 0.3285 | 0.11 | 0 |
| calib_gp | twin | 1 | 0 | 0.5476 | 0.40 | 0 |
| calib_asis | twin | 1 | 1 | 0.2875 | 0.10 | 0 |
| full | campaign70 | 112 | 109 | 10 | 16.20 | 0 |
| full_twin | twin | 160 | 48 | 10 | 30.46 | 0 |
| full_twin_gp | twin | 32 | 0 | 10 | 1,211.27 | 0 |
| gpcheck | campaign70 | 3 | 3 | 0.0683 | 0.03 | 0 |
| horizon | campaign70 | 2 | 2 | 0.1367 | 0.04 | 0 |
| tiny | campaign70 | 4 | 4 | 0.0102 | 0.02 | 0 |
| scaling | campaign70 | 7 | 7 | 10 | 1.01 | 0 |
