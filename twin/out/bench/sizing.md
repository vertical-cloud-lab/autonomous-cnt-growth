# Sizing the CNT twin's grids

Made by `python -m twin.bench size` from the committed rows (`twin/out/bench/runs/`) and the decision costs (`twin/out/bench/decision_cost*.json`); the model is in `twin/sizing.py` (`twin_estimate`). Everything is simulated. Hours are CPU core-hours (one thread a row); ORC hours are the runner's times 0.73, ORC's factor measured on AMD EPYC 7763 64-Core Processor nodes (`twin/out/bench/orc_factor.json`); rows made on ORC count at the seconds they took there. No grid needs a GPU.

## The ORC plans (what twin/orc/BRIEF.md submits; rows already committed are left out)

| Order | Tier | Plan | Rows | Runner core-h | ORC core-h | Longest row on ORC (h) | Wall with 25 jobs (h) | TIME | MEM | Peak a row (MB) |
|---|---|---|---|---|---|---|---|---|---|---|
| smoke |  | orc-smoke | 1 | 0.1 | 0.1 | 0.07 | 0.1 | 01:00:00 | 32G | 6,320 |
| 1 | 1 | twin-window-1y | 60 | 44.6 | 32.5 | 1.65 | 1.7 | 04:00:00 | 280G | 56,090 |
| 2 | 1 | twin-decade | 160 | 468.9 | 342.3 | 8.64 | 8.6 | 18:00:00 | 80G | 16,201 |
| 3 | 1 | c70-decade | 109 | 17.9 | 13.1 | 0.16 | 0.2 | 01:00:00 | 16G | 1,190 |
| 4 | 2 | twin-gp-decade | 32 | 1,210.7 | 883.8 | 45.60 | 45.6 | 3-20:00:00 | 3536G | 723,198 |
| 5 | 2 | twin-gp-asis-1y | 12 | 82.3 | 60.1 | 5.01 | 5.0 | 11:00:00 | 584G | 118,234 |
| tier 1 | | twin-window-1y, twin-decade, c70-decade | 329 | 531.5 | 387.9 | 8.64 | 8.6 | | | |
| tier 2 | | twin-gp-decade, twin-gp-asis-1y | 44 | 1,293.0 | 943.9 | 45.60 | 45.6 | | | |

## The grids (every row, made or not)

| Grid | Engine | Arms | Seeds | Horizons (years) | Rows | Runner core-h | ORC core-h | GPU-h | Longest row on ORC (h) | Wall on ORC with 10 / 25 / 50 four-core jobs (h) | Arms without an estimate |
|---|---|---|---|---|---|---|---|---|---|---|---|
| initial_twin_window | twin | `TWIN_WINDOW_INITIAL` | 12 | 1 | 60 | 44.6 | 32.5 | 0 | 1.65 | 1.7 / 1.7 / 1.7 | none |
| initial_twin_gp_orc | twin | `TWIN_GP_ORC` | 12 | 1 | 12 | 82.3 | 60.1 | 0 | 5.01 | 5.0 / 5.0 / 5.0 | none |
| full_c70_10y | campaign70 | `C70_ARMS` | 16 | 10 | 112 | 18.5 | 13.5 | 0 | 0.16 | 0.3 / 0.2 / 0.2 | none |
| full_twin_10y | twin | `TWIN_DECADE` | 16 | 10 | 160 | 468.9 | 342.3 | 0 | 8.64 | 8.6 / 8.6 / 8.6 | none |
| window_gp_10y | twin | `TWIN_GP_WINDOW` | 16 | 10 | 32 | 1,210.7 | 883.8 | 0 | 45.60 | 45.6 / 45.6 / 45.6 | none |
| full_c70_5y | campaign70 | `C70_ARMS` | 16 | 5 | 112 | 11.9 | 8.7 | 0 | 0.11 | 0.2 / 0.1 / 0.1 | none |
| full_twin_5y | twin | `TWIN_DECADE` | 16 | 5 | 160 | 119.7 | 87.4 | 0 | 1.95 | 2.2 / 1.9 / 1.9 | none |
| window_gp_5y | twin | `TWIN_GP_WINDOW` | 16 | 5 | 32 | 456.8 | 333.5 | 0 | 16.28 | 16.3 / 16.3 / 16.3 | none |
| sparse_1y_as_written | twin | `TWIN_SPARSE` | 12 | 1 | 36 | 0.0 | 0.0 | 0 | 0.00 | 0.0 / 0.0 / 0.0 | proposed+sparse_qnipv, proposed+sparse_ucb, proposed+sparse_hybrid |
| sparse_10y_as_written | twin | `TWIN_SPARSE` | 16 | 10 | 48 | 0.0 | 0.0 | 0 | 0.00 | 0.0 / 0.0 / 0.0 | proposed+sparse_qnipv, proposed+sparse_ucb, proposed+sparse_hybrid |
| exact_gp_1y_as_written | twin | `TWIN_EXACT_GP` | 12 | 1 | 96 | 82.3 | 60.1 | 0 | 5.01 | 5.0 / 5.0 / 5.0 | proposed+qlognei, proposed+ucb, proposed+nipv_then_lognei, proposed+mf_qnipv, proposed+pigp_qlognei, proposed+hybrid_ucb, conventional+nipv_then_lognei |
| exact_gp_10y_as_written | twin | `TWIN_EXACT_GP` | 16 | 10 | 128 | 1,521.9 | 1,111.0 | 0 | 69.44 | 69.4 / 69.4 / 69.4 | proposed+qlognei, proposed+ucb, proposed+nipv_then_lognei, proposed+mf_qnipv, proposed+pigp_qlognei, proposed+hybrid_ucb, conventional+nipv_then_lognei |

## One row, by arm (runner CPU-hours; * past the measured horizon)

| Arm | 1 year | 2 years | 5 years | 10 years | Measured to (years) | Rows | Calibration | Basis | Plan at ten years (s) | Stripes at ten years | Peak memory (MB) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| twin:proposed+random | 0.008 | 0.017* | 0.033* | 0.058* | 1.0 | 1 |  | rows (own power law) |  |  | 1,198 |
| twin:proposed+sobol | 0.009 | 0.018* | 0.035* | 0.064* | 1.0 | 1 |  | rows (own power law) |  |  | 1,200 |
| twin:proposed+heuristic | 0.008 | 0.018* | 0.043* | 0.097* | 1.0 | 1 |  | rows (own power law) |  |  | 1,190 |
| twin:proposed+tiered | 0.008 | 0.017* | 0.036* | 0.068* | 1.0 | 1 |  | rows (own power law) |  |  | 1,198 |
| twin:proposed+conventional | 0.009 | 0.019* | 0.043* | 0.087* | 1.0 | 1 |  | rows (own power law) |  |  | 1,199 |
| twin:proposed+qnipv | 6.860* | 16.699* | 46.113* | 95.119* | 0.287 | 1 | 0.525 | rows to 105 d, then decision_cost x 0.53 | 12.7 | 158,596 | 1,529,756 |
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
| twin:proposed+sparse_qnipv-w24 | 0.180* | 0.542* | 2.495* | 8.389* | 0.329 | 2 | 0.302 | rows to 120 d, then decision_cost x 0.30 | 26.8 | 158,899 | 16,201 |
| twin:proposed+sparse_ucb-w24 | 0.124* | 0.378* | 2.102* | 8.663* | 0.329 | 1 | 0.21 | rows to 120 d, then decision_cost x 0.21 | 47.12 | 158,899 | 10,693 |
| twin:proposed+sparse_hybrid-w24 | 0.147* | 0.446* | 2.667* | 11.841* | 0.329 | 1 | 0.25 | rows to 120 d, then decision_cost x 0.25 | 57.37 | 158,899 | 9,496 |
| twin:proposed+qnipv-w24 | 0.999* | 2.293* | 6.255* | 13.200* | 0.329 | 1 | 0.551 | rows to 120 d, then decision_cost x 0.55 | 14.21 | 158,899 | 723,198 |
| twin:proposed+ucb-w24 | 2.265* | 6.102* | 22.298* | 62.471* | 0.0 |  |  | decision_cost only (no row: uncalibrated) | 51.42 | 158,899 | 4,348 |
| c70:sobol | 0.036 | 0.047 | 0.069 | 0.116 | 10.0 |  |  |  |  |  |  |
| c70:grid | 0.041 | 0.054* | 0.079* | 0.133* | 1.0 |  |  |  |  |  |  |
| c70:qnipv | 0.076 | 0.101 | 0.137 | 0.208 | 10.0 |  |  |  |  |  |  |
| c70:qnipv_cost | 0.069 | 0.103 | 0.145 | 0.223 | 10.0 |  |  |  |  |  |  |
| c70:ucb | 0.065 | 0.085* | 0.116* | 0.175* | 1.0 |  |  |  |  |  |  |
| c70:ei | 0.063 | 0.083* | 0.113* | 0.172* | 1.0 |  |  |  |  |  |  |
| c70:hybrid | 0.047 | 0.062* | 0.084* | 0.128* | 1.0 |  |  |  |  |  |  |

## Experiments in `twin/bench.py`

| Experiment | Engine | Rows | Made | Years | Runner core-h (all rows) | Rows without an estimate |
|---|---|---|---|---|---|---|
| initial | campaign70 | 84 | 38 | 1 | 4.77 | 0 |
| initial_twin | twin | 84 | 7 | 1 | 0.61 | 0 |
| initial_twin_window | twin | 60 | 0 | 1 | 44.58 | 0 |
| initial_twin_gp | twin | 12 | 0 | 1 | 82.32 | 0 |
| tiny_twin | twin | 4 | 4 | 0.3285 | 0.11 | 0 |
| smoke_model | twin | 3 | 2 | 0.3285 | 0.17 | 0 |
| smoke_orc | twin | 4 | 3 | 0.3285 | 0.11 | 0 |
| calib_gp | twin | 1 | 0 | 0.5476 | 0.40 | 0 |
| calib_asis | twin | 1 | 1 | 0.2875 | 0.19 | 0 |
| full | campaign70 | 112 | 3 | 10 | 18.49 | 0 |
| full_twin | twin | 160 | 0 | 10 | 468.93 | 0 |
| full_twin_gp | twin | 32 | 0 | 10 | 1,210.73 | 0 |
| gpcheck | campaign70 | 3 | 3 | 0.0683 | 0.03 | 0 |
| horizon | campaign70 | 2 | 2 | 0.1367 | 0.05 | 0 |
| tiny | campaign70 | 4 | 4 | 0.0102 | 0.03 | 0 |
| scaling | campaign70 | 7 | 3 | 10 | 1.16 | 0 |
