# Monte Carlo uncertainty (simulation)

1000 paired samples of every uncertain input in params.py (seed 7); 300 um forest; fill = fill fraction when the top seals (1 = uniform fill).

## 900 C substrate

| scenario | fill, median (5-95 %) | seal time, min, median (5-95 %) | initial rate, ug/min on 1 cm2, median (5-95 %) |
|---|---|---|---|
| hot-wall furnace (BYU-like) | 0.68 (0.31-0.86) | 8 (4-16) | 888 (458-2108) |
| cold-wall, preheater on | 0.75 (0.35-0.93) | 10 (4-19) | 741 (376-1833) |
| cold-wall, preheater off | 0.92 (0.78-0.99) | 14 (7-26) | 729 (365-1814) |
| isothermal, no precursor | 0.88 (0.75-0.94) | 13 (6-23) | 875 (450-2080) |

Preheater off minus on, fill at seal: median 0.15 (5-95 % 0.02 to 0.53); P(difference > 0.05) = 0.85.

Largest rank correlations with the fill: preheater off tau -0.69, k_forest -0.42, k_C2H4 -0.32, spacing +0.24; preheater on gamma -0.53, tau -0.43, delta_bl +0.42, tau_on -0.35.

## 850 C substrate

| scenario | fill, median (5-95 %) | seal time, min, median (5-95 %) | initial rate, ug/min on 1 cm2, median (5-95 %) |
|---|---|---|---|
| hot-wall furnace (BYU-like) | 0.83 (0.53-0.93) | 24 (11-47) | 341 (171-856) |
| cold-wall, preheater on | 0.89 (0.59-0.98) | 29 (13-55) | 288 (139-754) |
| cold-wall, preheater off | 0.96 (0.89-1.00) | 36 (16-68) | 286 (138-750) |
| isothermal, no precursor | 0.93 (0.86-0.96) | 31 (14-60) | 339 (169-854) |

Preheater off minus on, fill at seal: median 0.06 (5-95 % 0.01 to 0.34); P(difference > 0.05) = 0.60.

Largest rank correlations with the fill: preheater off tau -0.60, k_forest -0.53, k_C2H4 -0.28, spacing +0.22; preheater on gamma -0.48, tau -0.43, delta_bl +0.43, tau_on -0.31.

Run time 191.0 s. Command: `python uncertainty.py --n 1000 --seed 7`.
