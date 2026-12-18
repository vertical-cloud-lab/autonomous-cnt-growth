# Validation against published infiltration (simulation)

## V1: Si LPCVD into BYU forests, Hutchison et al. 2010

No holes. Observed: "only the top 20 um or so of the forest is solidly filled".

| arrangement | spacing (nm) | order | H (um) | top seals (min) | solid depth, porosity <= 0.10 (um) | <= 0.20 (um) | bottom porosity |
|---|---|---|---|---|---|---|---|
| hex | 500 | 1 | 170 | 156 | 6.5 | 16.3 | 0.48 |
| hex | 500 | 1 | 400 | 156 | 5.4 | 13.0 | 0.72 |
| hex | 500 | 0.5 | 170 | 155 | 11.3 | 26.5 | 0.45 |
| hex | 500 | 0.5 | 400 | 156 | 10.3 | 22.3 | 0.70 |
| hex | 600 | 1 | 170 | no | 0.0 | 9.5 | 0.45 |
| hex | 600 | 1 | 400 | no | 0.0 | 6.9 | 0.68 |
| hex | 600 | 0.5 | 170 | no | 0.0 | 16.9 | 0.40 |
| hex | 600 | 0.5 | 400 | no | 0.0 | 13.0 | 0.65 |
| random | 500 | 1 | 170 | no | 0.0 | 0.0 | 0.40 |
| random | 500 | 1 | 400 | no | 0.0 | 0.0 | 0.63 |
| random | 500 | 0.5 | 170 | no | 0.0 | 0.0 | 0.36 |
| random | 500 | 0.5 | 400 | no | 0.0 | 0.0 | 0.58 |
| random | 600 | 1 | 170 | no | 0.0 | 0.0 | 0.48 |
| random | 600 | 1 | 400 | no | 0.0 | 0.0 | 0.63 |
| random | 600 | 0.5 | 170 | no | 0.0 | 0.0 | 0.45 |
| random | 600 | 0.5 | 400 | no | 0.0 | 0.0 | 0.58 |

3 um square vapor-access holes, 170 um forest (axisymmetric unit cell). Observed: filled top to bottom.

| spacing (nm) | pitch (um) | max porosity at end | filled top to bottom |
|---|---|---|---|
| 500 | 5.0 | 0.007 | True |
| 500 | 5.4 | 0.013 | True |
| 500 | 5.8 | 0.020 | True |
| 600 | 5.0 | 0.203 | False |
| 600 | 5.4 | 0.217 | False |
| 600 | 5.8 | 0.229 | False |

## V2: CH4 CVI of carbon-fiber bundles weighed in situ, Devlin et al. 1990

| T (C) | phi0 | max rel. diff. vs Currier closed form | porosity 24 h, model | reported |
|---|---|---|---|---|
| 1015 | 0.008 | 0.0001 | 0.238 | 0.27 |
| 1030 | 0.009 | 0.0004 | 0.117 | 0.13 |
| 1050 | 0.013 | 0.0004 | 0.031 | 0.14 |
| 1070 | 0.015 | 0.0004 | 0.007 | 0.17 |
| 1090 | 0.020 | 0.0047 | 0.000 | 0.069 |

Refit Ea 363 kJ/mol (report: 364). Pass (closed form within 0.5 %): True.

## V3: Si LPCVD depth profile in a 400 um BYU forest, Song 2011

Measured coated diameter 48 nm at the top to 40 nm at the bottom; k_s fixed by the top value.

| spacing (nm) | d0 (nm) | order | phi0 | phi end | RMS (nm) | bottom diameter model / measured (nm) | coating bottom/top model / measured |
|---|---|---|---|---|---|---|---|
| 100 | 8 | 1 | 0.57 | 2.89 | 13.0 | 25.0 / 40 | 0.42 / 0.80 |
| 100 | 8 | 0.5 | 0.58 | 5.08 | 10.7 | 26.3 / 40 | 0.46 / 0.80 |
| 100 | 10 | 1 | 0.70 | 2.85 | 12.6 | 25.5 / 40 | 0.41 / 0.79 |
| 100 | 10 | 0.5 | 0.72 | 4.92 | 10.3 | 26.9 / 40 | 0.44 / 0.79 |
| 125 | 8 | 1 | 0.37 | 2.00 | 7.4 | 31.9 / 40 | 0.60 / 0.80 |
| 125 | 8 | 0.5 | 0.37 | 2.68 | 4.7 | 34.8 / 40 | 0.67 / 0.80 |
| 125 | 10 | 1 | 0.45 | 1.96 | 7.0 | 32.4 / 40 | 0.59 / 0.79 |
| 125 | 10 | 0.5 | 0.45 | 2.61 | 4.4 | 35.3 / 40 | 0.67 / 0.79 |
| 150 | 8 | 1 | 0.25 | 1.45 | 3.4 | 37.2 / 40 | 0.73 / 0.80 |
| 150 | 8 | 0.5 | 0.25 | 1.73 | 1.2 | 40.3 / 40 | 0.81 / 0.80 |
| 150 | 10 | 1 | 0.31 | 1.42 | 3.1 | 37.6 / 40 | 0.73 / 0.79 |
| 150 | 10 | 0.5 | 0.31 | 1.68 | 1.0 | 40.6 / 40 | 0.81 / 0.79 |

Run time 24.7 s. Command: `python validate_published.py`.
