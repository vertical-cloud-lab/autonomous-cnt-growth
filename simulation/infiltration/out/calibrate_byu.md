# Carbon kinetics calibrated on BYU beam densities (simulation)

Fit to 15 mean densities of 200 um beams (H2 311 sccm, 800-950 C): C2H4 k_s(900 C) = 1.2e-06 m/s (log SD 0.13), Ea = 244 +/- 21 kJ/mol; capping precursor x_M(900 C) = 7.31e-05 (log SD 0.19), E_M = 389 +/- 33 kJ/mol (reaction probability 0.001 and closure porosity 0.05 fixed); RMS 92 kg/m3.

Stages: bulk only (pre-plateau points) k900 1.32e-06 m/s, Ea 245 kJ/mol, RMS 77; precursor only (plateau points) x_M 8.06e-05, E_M 391 kJ/mol, RMS 111.

| T (C) | t (min) | measured (kg/m3) | model (kg/m3) |
|---|---|---|---|
| 800 | 25 | 74 | 71 |
| 800 | 45 | 202 | 176 |
| 800 | 70 | 395 | 357 |
| 850 | 10 | 304 | 108 |
| 850 | 25 | 473 | 455 |
| 850 | 45 | 978 | 1037 |
| 850 | 70 | 1198 | 1342 |
| 850 | 150 | 1278 | 1342 |
| 900 | 10 | 641 | 591 |
| 900 | 25 | 1158 | 1080 |
| 900 | 45 | 1117 | 1080 |
| 900 | 70 | 1252 | 1080 |
| 950 | 10 | 810 | 774 |
| 950 | 25 | 660 | 774 |
| 950 | 45 | 711 | 774 |

Held out (not used in the fit):

| width (um) | H2 (sccm) | n | RMS (kg/m3) | bias (kg/m3) |
|---|---|---|---|---|
| 200 | 311.0 | 11 | 100 | -17 |
| 200 | 396.5 | 11 | 176 | +3 |
| 200 | 492.4 | 12 | 241 | -15 |
| 250 | 311.0 | 10 | 129 | -32 |
| 250 | 396.5 | 10 | 161 | +29 |
| 250 | 492.4 | 11 | 270 | -4 |
| 300 | 311.0 | 10 | 139 | -3 |
| 300 | 396.5 | 10 | 163 | +57 |
| 300 | 492.4 | 11 | 264 | +7 |

Width trend, 300 um over 200 um mean density, 31 matched conditions: measured 0.99, model 0.98.

Radial coating rate at 900 C at the outside gas: model 4.4 nm/min; Bowden 2023 11.1; Roberts 2026 15.1 (0-30 s) and 24.8 (15-30 s).

Mesh check at the optimum (800 C: 0.00 %, 850 C: 0.45 %, 900 C: 0.60 %, 950 C: 0.65 %; mesh 24x36 vs 36x54, surface grading 200).

Run time 735.6 s. Command: `python calibrate_byu.py --gamma 0.001`.
