# Fill when the top seals under each capping-precursor calibration (simulation)

300 µm BYU forest, REQ-312 Ar + C2H4 recipe, 86 kPa. Each column refits BYU's beams (calibrate_byu.py) with the precursor's reaction probability fixed at the value shown, then reruns the reference cases.

| | 1e-3 (central) | 2.5e-5 | 5e-6 |
|---|---|---|---|
| fit RMS (kg/m3) | 92 | 97 | 158 |
| precursor level at the sample, 900 C | 7.3e-05 | 0.00069 | 0.005 |
| precursor E (kJ/mol) | 389 +/- 33 | 403 +/- 44 | 524 +/- 232 |
| C2H4 k_s at 900 C (m/s) | 1.2e-06 | 8.8e-07 | 3.8e-07 |
| C2H4 Ea (kJ/mol) | 244 | 212 | 134 |
| fill at seal, 850 C, hot-wall furnace (BYU-like) | 0.86 (40 min) | 0.83 (44 min) | 0.71 (55 min) |
| fill at seal, 850 C, cold-wall, preheater on | 0.91 (47 min) | 0.87 (50 min) | 0.73 (59 min) |
| fill at seal, 850 C, cold-wall, preheater off | 0.99 (57 min) | 0.99 (65 min) | 0.98 (97 min) |
| fill at seal, 850 C, off minus on | +0.08 | +0.11 | +0.24 |
| fill at seal, 900 C, hot-wall furnace (BYU-like) | 0.76 (13 min) | 0.67 (14 min) | 0.34 (12 min) |
| fill at seal, 900 C, cold-wall, preheater on | 0.80 (15 min) | 0.70 (16 min) | 0.34 (12 min) |
| fill at seal, 900 C, cold-wall, preheater off | 0.97 (20 min) | 0.97 (26 min) | 0.92 (49 min) |
| fill at seal, 900 C, off minus on | +0.16 | +0.26 | +0.58 |

Fill fraction when the top seals (1 = uniform) with the seal time in brackets; the precursor level scales with residence as params.x_matured. Central values only, no Monte Carlo.

Nearest real candidate against the 2.5e-5 fit (PAH with two or more rings, Norinaga-Deutschmann mechanism, BYU recipe, precursor_chem.py):

| hot residence (s) | PAH at 900 C | E (kJ/mol) | PAH / fitted level | z level | z E |
|---|---|---|---|---|---|
| 1 | 0.0017 | 321 | 2.4 | +5.0 | -1.8 |
| 1.5 | 0.003 | 291 | 4.3 | +8.1 | -2.4 |
| 3 | 0.0068 | 234 | 9.8 | +12.7 | -3.6 |

Run time 1.4 s. Command: `python alt_precursor.py`.
