# Carbon kinetics calibrated on BYU beam densities (simulation)

Fit to 15 mean densities of 200 um beams (H2 311 sccm, 800-950 C): C2H4 k_s(900 C) = 3.84e-07 m/s (log SD 0.57), Ea = 134 +/- 65 kJ/mol; capping precursor x_M(900 C) = 0.00495 (log SD 0.97), E_M = 524 +/- 232 kJ/mol (reaction probability 5e-06 and closure porosity 0.05 fixed); RMS 158 kg/m3.

Stages: bulk only (pre-plateau points) k900 1.32e-06 m/s, Ea 245 kJ/mol, RMS 77; precursor only (plateau points) x_M 0.00649, E_M 747 kJ/mol, RMS 224.

| T (C) | t (min) | measured (kg/m3) | model (kg/m3) |
|---|---|---|---|
| 800 | 25 | 74 | 86 |
| 800 | 45 | 202 | 203 |
| 800 | 70 | 395 | 393 |
| 850 | 10 | 304 | 162 |
| 850 | 25 | 473 | 504 |
| 850 | 45 | 978 | 988 |
| 850 | 70 | 1198 | 1253 |
| 850 | 150 | 1278 | 1253 |
| 900 | 10 | 641 | 982 |
| 900 | 25 | 1158 | 982 |
| 900 | 45 | 1117 | 982 |
| 900 | 70 | 1252 | 982 |
| 950 | 10 | 810 | 908 |
| 950 | 25 | 660 | 908 |
| 950 | 45 | 711 | 908 |

Held out (not used in the fit):

| width (um) | H2 (sccm) | n | RMS (kg/m3) | bias (kg/m3) |
|---|---|---|---|---|
| 200 | 311.0 | 11 | 179 | +25 |
| 200 | 396.5 | 11 | 236 | +81 |
| 200 | 492.4 | 12 | 262 | +101 |
| 250 | 311.0 | 10 | 180 | -65 |
| 250 | 396.5 | 10 | 192 | +35 |
| 250 | 492.4 | 11 | 266 | +41 |
| 300 | 311.0 | 10 | 197 | -86 |
| 300 | 396.5 | 10 | 191 | +8 |
| 300 | 492.4 | 11 | 258 | -5 |

Width trend, 300 um over 200 um mean density, 31 matched conditions: measured 0.99, model 0.84.

Radial coating rate at 900 C at the outside gas: model 1.4 nm/min; Bowden 2023 11.1; Roberts 2026 15.1 (0-30 s) and 24.8 (15-30 s).

Mesh check at the optimum (800 C: 0.00 %, 850 C: 0.02 %, 900 C: 0.02 %, 950 C: 0.03 %; mesh 24x36 vs 36x54, surface grading 200).

Run time 958.6 s. Command: `python calibrate_byu.py --gamma 5e-06 --tag _gamma5e-6`.
