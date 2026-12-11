# Monte Carlo uncertainty (simulation)

1000 paired samples of every uncertain input in params.py (seed 7); 300 um forest; fill = fill fraction when the top seals (1 = uniform fill).

## 900 C substrate

| scenario | fill, median (5-95 %) | seal time, min, median (5-95 %) | initial rate, ug/min on 1 cm2, median (5-95 %) |
|---|---|---|---|
| hot-wall furnace (BYU-like) | 0.72 (0.36-0.85) | 8 (4-16) | 889 (458-2107) |
| cold-wall, preheater on | 0.79 (0.41-0.93) | 10 (5-20) | 741 (377-1841) |
| cold-wall, preheater off | 0.93 (0.86-0.98) | 14 (7-26) | 730 (365-1824) |
| isothermal, no precursor | 0.90 (0.82-0.94) | 13 (6-23) | 876 (450-2087) |

Preheater off minus on, fill at seal: median 0.14 (5-95 % 0.02 to 0.51); P(difference > 0.05) = 0.83.

Largest rank correlations with the fill: preheater off k_forest -0.59, k_C2H4 -0.46, spacing +0.33, tau_off -0.26; preheater on gamma -0.59, delta_bl +0.47, tau_on -0.39, k_forest -0.19.

## 850 C substrate

| scenario | fill, median (5-95 %) | seal time, min, median (5-95 %) | initial rate, ug/min on 1 cm2, median (5-95 %) |
|---|---|---|---|
| hot-wall furnace (BYU-like) | 0.85 (0.59-0.92) | 25 (12-47) | 341 (171-857) |
| cold-wall, preheater on | 0.91 (0.65-0.98) | 30 (14-56) | 288 (139-755) |
| cold-wall, preheater off | 0.97 (0.93-1.00) | 36 (16-68) | 286 (138-751) |
| isothermal, no precursor | 0.94 (0.90-0.96) | 32 (14-60) | 339 (169-855) |

Preheater off minus on, fill at seal: median 0.06 (5-95 % 0.01 to 0.31); P(difference > 0.05) = 0.56.

Largest rank correlations with the fill: preheater off k_forest -0.69, k_C2H4 -0.35, spacing +0.26, tau_off -0.20; preheater on gamma -0.54, delta_bl +0.48, tau_on -0.34, k_forest -0.28.

Run time 188.0 s. Command: `python uncertainty.py --n 1000 --seed 7`.
