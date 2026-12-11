# Carbon kinetics calibrated on BYU beam densities (simulation)

Fit to 15 mean densities of 200 um beams (H2 311 sccm, 800-950 C): C2H4 k_s(900 C) = 8.8e-07 m/s (log SD 0.14), Ea = 212 +/- 23 kJ/mol; capping precursor x_M(900 C) = 0.000691 (log SD 0.18), E_M = 403 +/- 44 kJ/mol (reaction probability 2.5e-05 and closure porosity 0.05 fixed); RMS 97 kg/m3.

Stages: bulk only (pre-plateau points) k900 1.32e-06 m/s, Ea 245 kJ/mol, RMS 77; precursor only (plateau points) x_M 0.00115, E_M 384 kJ/mol, RMS 148.

| T (C) | t (min) | measured (kg/m3) | model (kg/m3) |
|---|---|---|---|
| 800 | 25 | 74 | 84 |
| 800 | 45 | 202 | 201 |
| 800 | 70 | 395 | 397 |
| 850 | 10 | 304 | 122 |
| 850 | 25 | 473 | 458 |
| 850 | 45 | 978 | 998 |
| 850 | 70 | 1198 | 1327 |
| 850 | 150 | 1278 | 1327 |
| 900 | 10 | 641 | 613 |
| 900 | 25 | 1158 | 1050 |
| 900 | 45 | 1117 | 1050 |
| 900 | 70 | 1252 | 1050 |
| 950 | 10 | 810 | 806 |
| 950 | 25 | 660 | 806 |
| 950 | 45 | 711 | 806 |

Held out (not used in the fit):

| width (um) | H2 (sccm) | n | RMS (kg/m3) | bias (kg/m3) |
|---|---|---|---|---|
| 200 | 311.0 | 11 | 107 | -18 |
| 200 | 396.5 | 11 | 173 | +17 |
| 200 | 492.4 | 12 | 217 | +13 |
| 250 | 311.0 | 10 | 137 | -63 |
| 250 | 396.5 | 10 | 154 | +10 |
| 250 | 492.4 | 11 | 251 | -10 |
| 300 | 311.0 | 10 | 148 | -54 |
| 300 | 396.5 | 10 | 154 | +15 |
| 300 | 492.4 | 11 | 252 | -24 |

Width trend, 300 um over 200 um mean density, 31 matched conditions: measured 0.99, model 0.92.

Radial coating rate at 900 C at the outside gas: model 3.2 nm/min; Bowden 2023 11.1; Roberts 2026 15.1 (0-30 s) and 24.8 (15-30 s).

Mesh check at the optimum (800 C: 0.00 %, 850 C: 0.01 %, 900 C: 0.01 %, 950 C: 0.01 %; mesh 24x36 vs 36x54, surface grading 200).

Run time 738.6 s. Command: `python calibrate_byu.py --gamma 2.5e-05 --tag _gamma2.5e-5`.
