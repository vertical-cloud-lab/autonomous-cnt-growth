# Forest diffusivity: three checks (simulation)

## 1. Kane 2018: TMA in a 1.3 mm BYU forest (ALD penetration)

Kane's forest (sigma 120 um^-2, d 11 nm, TMA at 332 C, Knudsen regime):

| | D (cm2/s) |
|---|---|
| measured (fit to penetration depths), Kane 2018 p. 22 | 0.30 (0.07 to 0.53) |
| model, isotropic chord (tau_k = 1) | 1.32 |
| model, parallel fibers (tau_k = 0.541; Szmyt 2017 Eq. 26) | 2.45 |

Implied tortuosity factor along the tubes: **4.4** (2.5 to 17.7) on Kane's geometry; 14 if the forest had this run's 150 nm spacing and 8 nm tubes.

Kane's fit assumed 600 active sites per um^2 of tube surface, 17 times fewer than the 10,000 um^-2 nucleation density Kane counted on STEM images (Sec. 2.5 against Sec. 4.2; the thesis does not explain the difference). The fitted D scales with the assumed site density, so with the counted density the same depths give 5.0 cm2/s and a tortuosity of **0.26** (0.15 to 1.06), in line with Song 2011 (check 2).

## 2. Song 2011: Si depth profile in a 400 um BYU forest

Measured bottom diameter 40 nm (48 nm at the top). k_s refitted to the top diameter at every tortuosity.

| spacing (nm) | d0 (nm) | order | RMS, tau_k = 1 (nm) | RMS, tau_k = 0.541 (nm) | best tau_k | RMS at best (nm) |
|---|---|---|---|---|---|---|
| 100 | 8 | 1 | 13.0 | 9.3 | 0.08 | 1.0 |
| 100 | 8 | 0.5 | 10.7 | 6.8 | 0.14 | 0.9 |
| 100 | 10 | 1 | 12.6 | 9.0 | 0.08 | 1.0 |
| 100 | 10 | 0.5 | 10.3 | 6.4 | 0.15 | 0.9 |
| 125 | 8 | 1 | 7.4 | 4.1 | 0.21 | 0.9 |
| 125 | 8 | 0.5 | 4.7 | 1.7 | 0.38 | 0.9 |
| 125 | 10 | 1 | 7.0 | 3.8 | 0.22 | 0.9 |
| 125 | 10 | 0.5 | 4.4 | 1.5 | 0.40 | 0.9 |
| 150 | 8 | 1 | 3.4 | 1.1 | 0.45 | 0.9 |
| 150 | 8 | 0.5 | 1.2 | 1.6 | 0.82 | 0.9 |
| 150 | 10 | 1 | 3.1 | 1.0 | 0.48 | 0.9 |
| 150 | 10 | 0.5 | 1.0 | 1.7 | 0.87 | 0.9 |

## 3. BYU 200 um beams at 950 C with C2H4 as the only depositing species

Bulk kinetics from the pre-plateau points (k900 1.32e-06 m/s, Ea 245 kJ/mol), no capping precursor; forest diffusivity divided by tau in both directions.

| tau | 10 min | 25 min | 45 min |
|---|---|---|---|
| measured (kg/m3) | 810 | 660 | 711 |
| 1 | 1682 | 1692 | 1692 |
| 4.5 | 1640 | 1649 | 1649 |
| 30 | 1462 | 1468 | 1468 |
| 300 | 947 | 950 | 950 |
| 3000 | 419 | 421 | 421 |

Run time 132.6 s. Command: `python diffusivity_check.py`.
