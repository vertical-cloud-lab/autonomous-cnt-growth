# transc1 against the runner's transients

Written by `orc/compare_transc1.py` from the runner's `out/` and ORC's `orc/results/transc1/out/`. Settling times are interpolated between samples. Runner: explicit coupling, 4 s windows for the loads and the switch, 20 s and 30 s for the heat-up and cool-down. ORC: serial-implicit (IQN-ILS), 2 s windows for the loads and the switch, 10 s and 20 s for the heat-up and cool-down, 4,000 rays.

## Cold carrier into the hot zone

| Point | Within 2 K of steady (min), runner / ORC | Window flat's lowest outer temperature (°C), runner / ORC | Window flat's peak tension (MPa), runner / ORC | Sled peak (MPa), runner / ORC | ORC iterations per window, max (not converged) |
|---|---|---|---|---|---|
| center (1,500 sccm, 750 °C) | 6.05 / 5.97 | 544.3 at 60 s / 544.0 at 58 s | 3.08 at 100 s / 3.06 at 120 s | 2.74 / 2.80 | 4 (0) |
| 1,000 sccm, 650 °C preheat | 6.06 / 5.98 | 544.3 at 60 s / 543.9 at 58 s | 3.08 at 100 s / 3.06 at 120 s | 2.74 / 2.79 | 4 (0) |
| 1,700 sccm, 725 °C | 6.34 / 6.26 | 527.9 at 64 s / 527.6 at 60 s | 2.92 at 100 s / 2.91 at 120 s | 2.62 / 2.66 | 4 (0) |
| 1,700 sccm, 775 °C | 5.75 / 5.69 | 560.7 at 56 s / 560.4 at 56 s | 3.25 at 100 s / 3.22 at 120 s | 2.86 / 2.93 | 4 (0) |

## Warm carrier (ORC only; the runner did not run it)

| Point | Within 2 K of steady (min) | Window flat's lowest outer temperature (°C) | Window flat's peak tension (MPa) | Sled peak (MPa) |
|---|---|---|---|---|
| center (1,500 sccm, 750 °C) | 5.28 | 565.6 | 3.01 | 1.50 |
| 1,000 sccm, 650 °C preheat | 5.30 | 565.3 | 3.01 | 1.51 |
| 1,700 sccm, 725 °C | 5.57 | 547.6 | 2.85 | 1.49 |
| 1,700 sccm, 775 °C | 5.00 | 583.7 | 3.17 | 1.50 |

## Gas switch, cool-down and heat-up

| Point | Switch: coupon step (K), runner / ORC | Cool-down: below 300 °C (min), runner / ORC | Heat-up: within 2 K of steady (min), runner / ORC | Heat-up overshoot (K), runner / ORC |
|---|---|---|---|---|
| center (1,500 sccm, 750 °C) | -1.76 / -1.88 | 47.17 / 47.13 | 40.26 / 39.83 | 0.09 / 0.03 |
| 1,000 sccm, 650 °C preheat | -0.86 / -0.94 | 47.26 / 47.22 | 40.28 / 39.83 | 0.08 / 0.04 |
| 1,700 sccm, 725 °C | -2.31 / -2.45 | – / 45.56 | – / 38.84 | – / 0.03 |
| 1,700 sccm, 775 °C | -2.08 / -2.24 | 48.69 / 48.65 | 41.23 / 40.83 | 0.13 / 0.03 |

## Checks at the center's cold load (against ORC's implicit 2 s run)

| Run | Window | Ran to (s) | Within 2 K (min) | Coupon, largest difference (K, at s) | after 40 s | Window flat's lowest, largest difference (K) |
|---|---|---|---|---|---|---|
| `orc_tc_load_center_w1` | implicit, 1 s | 600 | 5.93 | 1.99 at 3 | 1.84 at 71 | -0.78 |
| `orc_tc_load_center_w4` | implicit, 4 s | 600 | 6.06 | -3.42 at 80 | -3.42 at 80 | 1.46 |
| `orc_tc_load_center_explicit` | explicit, 4 s (the runner's scheme) | 600 | 6.07 | -11.42 at 4 | -3.75 at 56 | 2.54 |
| runner `tc_load_center` (ORC minus runner) | explicit, 4 s | 480 | – | 11.45 at 4 | 4.10 at 54 | -2.43 |

ORC's explicit 4 s run against the runner's (the same scheme, ORC's 4,000 rays): the coupon's largest difference is 0.24 K, at 72 s. So the first seconds' difference between the runner and ORC's base run is the coupling scheme, not the rest of the setup.

## One-way against two-way (ORC's cold loads)

| Run | Within 2 K (min) | Coupon, largest difference from two-way (K, at s) | Window flat's lowest, largest difference (K) |
|---|---|---|---|
| center_frozen | 4.48 | 72.83 at 62 | 18.72 |
| center_radiation | 5.94 | -40.60 at 64 | 7.52 |
| low_frozen | 4.49 | 73.23 at 62 | 18.87 |
| low_radiation | 5.98 | -40.23 at 64 | 7.57 |
| high725_frozen | 4.64 | 71.88 at 64 | 18.63 |
| high725_radiation | 6.22 | -41.69 at 68 | 7.70 |
| high775_frozen | 4.31 | 73.26 at 60 | 18.63 |
| high775_radiation | 5.65 | -39.85 at 60 | 7.29 |

## Other checks

- BYU-style switch (hydrogen alone first, `orc_tc_switch_center_byu`): coupon step -1.00 K, from 727.49 °C.
- Heat-up at 10 °C/min (`orc_tc_heatup_center_r10`): within 2 K of steady at 75.38 min, overshoot 0.03 K.
- Medium-mesh steady start: 4 of 40 windows before the 4 h limit (to 4 s): coupon 729.43 °C against the coarse run's 728.67 °C at the same time (728.37 °C at its end).
