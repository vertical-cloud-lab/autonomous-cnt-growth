# Requirement checks against the published data (Run 10)

Written by `requirement_checks.py` from the CSVs in this folder. Arithmetic on published values only;
the definitions are in the script's docstring. Agent-derived, for the hand-offs H8 to H10, H13 and H14 in
`../../HANDOFF.md`.

## A. REQ-401: frames per growth and per stop at 1 Hz, and 2 um against the terminal height

| source | curve | H_f_um | growth_s | rate_max_um_s | plateau | stop_s | frames_growth_1Hz | frames_stop_1Hz | two_um_pct_of_Hf |
|---|---|---|---|---|---|---|---|---|---|
| Hart 2006 thesis | Fig. 7-10 bx111 (signal lost) | 1608 | 1230 | 1.67 | False | 315 | 1230 |  | 0.12 |
| Hart 2006 thesis | Fig. 7-10 bx125 (stopped) | 211 | 675 | 0.55 | False | 105 | 675 |  | 0.95 |
| Hart 2006 thesis | Fig. 7-10 bx101 (stopped) | 603 | 1530 | 0.57 | False | 375 | 1530 |  | 0.33 |
| Hart 2006 thesis | Fig. 7-10 bx124 (stopped) | 109 | 525 | 0.57 | False | 315 | 525 |  | 1.83 |
| Hart 2006 thesis | Fig. 7-10 bx122 (signal lost) | 2028 | 1395 | 1.92 | False | 300 | 1395 |  | 0.10 |
| Hart 2006 thesis | Fig. 7-10 bx126 (stopped) | 923 | 615 | 1.94 | True | 150 | 615 | 150 | 0.22 |
| Hart 2006 thesis | Fig. 7-11 bx106 (stopped) | 476 | 360 | 3.56 | True | 225 | 360 | 225 | 0.42 |
| Hart 2006 thesis | Fig. 7-11 bx107 (signal lost) | 950 | 1095 | 1.72 | False | 285 | 1095 |  | 0.21 |
| Hart 2006 thesis | Fig. 7-11 bx108 (signal lost) | 334 | 495 | 1.44 | False | 75 | 495 |  | 0.60 |
| Hart 2006 thesis | Fig. 7-11 bx109 (stopped) | 394 | 930 | 0.66 | True | 285 | 930 | 285 | 0.51 |
| Hart 2006 thesis | Fig. 7-11 bx114 (signal lost) | 1305 | 945 | 1.91 | False | 210 | 945 |  | 0.15 |
| Hart 2006 thesis | Fig. 7-11 bx116 (signal lost) | 1244 | 1005 | 1.73 | False | 255 | 1005 |  | 0.16 |
| Hart 2006 thesis | Fig. 7-12 bx111 (signal lost) | 1594 | 1215 | 1.66 | False | 300 | 1215 |  | 0.13 |
| Hart 2006 thesis | Fig. 7-12 bx097 (signal lost) | 836 | 810 | 1.25 | False | 210 | 810 |  | 0.24 |
| Hart 2006 thesis | Fig. 7-12 bx100 (stopped) | 423 | 870 | 0.55 | False | 195 | 870 |  | 0.47 |
| Hart 2006 thesis | Fig. 7-13 bx102 (signal lost) | 1139 | 795 | 1.86 | False | 225 | 795 |  | 0.18 |
| Hart 2006 thesis | Fig. 7-13 bx110 (signal lost) | 1382 | 1005 | 1.81 | False | 240 | 1005 |  | 0.14 |
| Hart 2006 thesis | Fig. 7-13 bx111 (signal lost) | 1599 | 1185 | 1.69 | False | 300 | 1185 |  | 0.13 |
| Hart 2006 thesis | Fig. 7-13 bx112 (signal lost) | 1329 | 1320 | 1.37 | False | 405 | 1320 |  | 0.15 |
| Hart 2006 thesis | Fig. 7-13 bx115 (signal lost) | 1114 | 1110 | 1.35 | False | 285 | 1110 |  | 0.18 |
| Plata 2009 thesis | preheat 860 C | 938 | 558 | 2.94 | False | 186 | 558 |  | 0.21 |
| Plata 2009 thesis | preheat 920 C | 1975 | 612 | 3.84 | False | 114 | 612 |  | 0.10 |
| Plata 2009 thesis | preheat 970 C | 1512 | 282 | 7.25 | True | 84 | 282 | 84 | 0.13 |
| Plata 2009 thesis | preheat 1040 C | 541 | 66 | 12.62 | False | 24 | 66 |  | 0.37 |
| Plata 2009 thesis | preheat 1200 C | 522 | 60 | 13.22 | True | 18 | 60 | 18 | 0.38 |
| Meshot 2008 | Tp 1010 C, Ts 825 C | 1528 | 312 | 6.33 | True | 78 | 312 | 78 | 0.13 |
| Meshot 2008 | Tp 1040 C, Ts 825 C | 1188 | 202 | 7.87 | True | 68 | 202 | 68 | 0.17 |
| Meshot 2008 | Tp 1070 C, Ts 825 C | 747 | 84 | 11.45 | True | 32 | 84 | 32 | 0.27 |
| Meshot 2008 | Tp 1120 C, Ts 825 C | 554 | 56 | 12.49 | True | 16 | 56 | 16 | 0.36 |
| Bedewy 2009 | self-termination | 1476 | 312 | 6.45 | True | 78 | 312 | 78 | 0.14 |
| Bedewy 2009 | gas-induced termination | 805 | 132 | 7.81 | True | 27 | 132 | 27 | 0.25 |
| Bedewy 2009 | temperature-induced termination | 493 | 66 | 8.57 | True | 12 | 66 | 12 | 0.41 |
| Li 2016 | Fig. 3a inset | 21 | 45 | 1.10 | False | 0 | 45 |  | 9.60 |
| Li 2016 | Fig. 3a main | 1853 | 1743 | 2.17 | False | 602 | 1743 |  | 0.11 |
| Meshot 2020 | Fig. 6b Fe | 1674 | 12300 | 0.17 | True | 2100 | 12300 | 2100 | 0.12 |
| Meshot 2020 | Fig. 6b Fe/Mo | 768 | 12000 | 0.12 | True | 1200 | 12000 | 1200 | 0.26 |

- Meshot 2009 (no curves; summary table): fastest average rate 18.9 um/s at Ts/Tp 875/1120 C with terminal height 0.45 mm, so about 24 s of growth, 24 frames at 1 Hz; shortest lifetime 1.1 min (66 frames) at Ts/Tp 875/1120 C.
- Curves: 36; ending in a plateau: 14.
- Shortest growth time among the curves: 45 s; fewest frames in a stop that ends in a plateau: 12; largest share of H_f that 2 um represents: 9.60 %.
- Fastest rate among the curves: 13.22 um/s (Plata 2009 thesis, preheat 1200 C), so the forest top moves at most that far between 1 Hz frames.

## B. REQ-302: where the preheat optimum falls, and the residence time behind it

| source | condition | preheat_range_C | preheat_at_tallest_C | tallest_mm | rate_max_over_min | residence |
|---|---|---|---|---|---|---|
| Meshot 2009 | Ts 675 C | 980-1070 | 1020 | 0.4 | 1.8 | under 0.1 s, 4 mm ID pipe, 70 mm coil (p. 2478) |
| Meshot 2009 | Ts 725 C | 900-1120 | 1000 | 1.37 | 10.9 | under 0.1 s, 4 mm ID pipe, 70 mm coil (p. 2478) |
| Meshot 2009 | Ts 775 C | 980-1070 | 980 | 2.62 | 2.2 | under 0.1 s, 4 mm ID pipe, 70 mm coil (p. 2478) |
| Meshot 2009 | Ts 825 C | 900-1120 | 1020 | 3.67 | 22.1 | under 0.1 s, 4 mm ID pipe, 70 mm coil (p. 2478) |
| Meshot 2009 | Ts 875 C | 980-1120 | 980 | 3.33 | 5.9 | under 0.1 s, 4 mm ID pipe, 70 mm coil (p. 2478) |
| Plata 2009 thesis | Ts fixed (see CSV) | 860-1200 | 920 | 3.6 | 5.4 | about 130 ms transit, 75 mm heated zone of a 4 mm ID tube |
| Meshot 2008 | Ts 825 C | 1010-1120 | 1010 (lowest tested) | 1.53 |  | heated pipe before the chamber (not stated in the letter) |
| Nessim 2009 thesis | growth zone 475 C, 15 min | off, 650-770 | 750 | 0.000597 | 8.5 | not stated; about 0.8 s per 10 cm of heated length at 750 C (agent-derived, CSV notes) |
| Hart 2006 thesis | Figs. 7-10 to 7-13 | see CSV |  |  |  | heated pipe: about 1000 C in about 0.1 s at 27.4 V (thesis p. 276); tube furnace: 22 mm ID |

For Nessim 2009 the ratio column is the height ratio at 15 min (tallest with preheat over no preheat),
a mean-rate ratio at fixed time; for the others it is the ratio of the fastest to the slowest average
growth rate across the preheat temperatures tested.

Sensitivity of the terminal height to the preheat above the optimum (Meshot 2008, Ts 825 C), against
the published run-to-run spread:

- 1010-1040 C: 1.53 to 1.19 mm, 0.74 % of the lower-Tp height per C
- 1040-1070 C: 1.19 to 0.75 mm, 1.23 % of the lower-Tp height per C
- 1070-1120 C: 0.75 to 0.55 mm, 0.52 % of the lower-Tp height per C
- run-to-run height CV, Oliver 2013 (RSI): 15 % (automated tube furnace (Robofurnace), n = 26); 31 % (manual tube furnace (data of Oliver et al. 2013 ACS Nano), n = not given)

## C. REQ-501 and REQ-505: stress each REQ-504 punch reaches, against published stresses

| punch_mm | area_mm2 | max_stress_1N_MPa | max_stress_10N_MPa | min_stress_0p05mN_kPa |
|---|---|---|---|---|
| 0.1 | 0.0079 | 127 | 1.27e+03 | 6.37 |
| 0.25 | 0.0491 | 20.4 | 204 | 1.02 |
| 0.5 | 0.1963 | 5.09 | 50.9 | 0.255 |
| 1 | 0.7854 | 1.27 | 12.7 | 0.0637 |
| 2 | 3.1416 | 0.318 | 3.18 | 0.0159 |

Force each punch needs to reach the published stress (N):

| source | what | stress_MPa | density_g_cm3 | T_C | F_N_0.1mm | F_N_0.25mm | F_N_0.5mm | F_N_1mm | F_N_2mm |
|---|---|---|---|---|---|---|---|---|---|
| Abadi2012 | maximum stress at 20-30 um depth, in-bulk (1.0 MPa on the edge) | 1.3 |  |  | 0.0102 | 0.0638 | 0.255 | 1.02 | 4.08 |
| Abadi2013 | stress at the first drop (delamination and vertical cracks start) | 0.885 |  |  | 0.00695 | 0.0434 | 0.174 | 0.695 | 2.78 |
| Abadi2013 | forest-substrate tensile adhesion strength, reported range 0.2-0.4 MPa | 0.3 |  |  | 0.00236 | 0.0147 | 0.0589 | 0.236 | 0.942 |
| Pathak2013 | plateau stress, reported range 0.15-0.3 MPa increasing with loading ra | 0.225 |  |  | 0.00177 | 0.011 | 0.0442 | 0.177 | 0.707 |
| Poelma2014 | maximum stress before collapse, at a critical strain of about 4.8 % | 0.85 |  |  | 0.00668 | 0.0417 | 0.167 | 0.668 | 2.67 |
| Bhowmick2018 | critical stress for first buckle (sigma_A) | 27.2 | 0.225 | 25 | 0.214 | 1.34 | 5.34 | 21.4 | 85.5 |
| Bhowmick2018 | critical stress for first buckle (sigma_A) | 6.26 | 0.225 | 750 | 0.0492 | 0.307 | 1.23 | 4.92 | 19.7 |
| Bhowmick2018 | stress at 12.5% strain in cyclic compression (sigma_f) | 23.9 | 0.225 | 25 | 0.188 | 1.17 | 4.69 | 18.8 | 75.1 |
| Bhowmick2018 | stress at 12.5% strain in cyclic compression (sigma_f) | 22.3 | 0.225 | 25 | 0.175 | 1.09 | 4.38 | 17.5 | 70.1 |
| Bhowmick2018 | stress at 12.5% strain in cyclic compression (sigma_f) | 10.4 | 0.225 | 750 | 0.0817 | 0.511 | 2.04 | 8.17 | 32.7 |
| Bhowmick2018 | stress at 12.5% strain in cyclic compression (sigma_f) | 4.1 | 0.225 | 750 | 0.0322 | 0.201 | 0.805 | 3.22 | 12.9 |

Softest published forest modulus here: 1.7 MPa (Cebeci 2014, 1 vol. %, Berkovich tip). Force at 1 % strain: 0.134 mN (0.1 mm punch), 0.834 mN (0.25 mm punch), 3.34 mN (0.5 mm punch), 13.4 mN (1 mm punch), 53.4 mN (2 mm punch); the in-situ resolution in REQ-501 is 0.05 mN.

## D. REQ-403 and REQ-405: the height range, and the first 5 um

Tallest forest in each dataset here, against the 6 mm of REQ-403:

| source | tallest_um | share_of_6mm_pct |
|---|---|---|
| Meshot 2009 (table) | 3670 | 61 |
| Plata 2009 thesis (summary table) | 3604 | 60 |
| Hart 2006 thesis | 2028 | 34 |
| Hart2006thesis (kinetics compilation) | 2000 | 33 |
| Plata 2009 thesis | 1975 | 33 |
| Li2016 (kinetics compilation) | 1933 | 32 |
| Li 2016 | 1853 | 31 |
| Meshot2020 (kinetics compilation) | 1700 | 28 |
| Meshot 2020 | 1674 | 28 |
| Meshot 2008 | 1528 | 25 |
| Bedewy 2009 | 1476 | 25 |
| BYU baseline | 1300 | 22 |
| Hasegawa2008 (kinetics compilation) | 1200 | 20 |
| Stadermann2009 (kinetics compilation) | 1000 | 17 |
| Geohegan2003 (kinetics compilation) | 750 | 12 |
| Nessim 2009 thesis | 2 | 0 |

The tallest published forest here is 3.67 mm (Meshot 2009 (table)), 61 % of the 6 mm range.

Early growth rate (mean between 2 % and 10 % of the terminal height) and what it means for the first
5 um of REQ-405. The digitized curves cannot resolve 5 um themselves, so this assumes growth starts
at the early rate; a slower onset gives more frames.

| source | curve | early_rate_um_s | s_first_5um | frames_first_5um_1Hz | Hz_for_10_frames |
|---|---|---|---|---|---|
| Hart 2006 thesis | Fig. 7-10 bx111 (signal lost) | 1.43 | 3.5 | 3.5 | 2.9 |
| Hart 2006 thesis | Fig. 7-10 bx125 (stopped) | 0.09 | 57.8 | 57.8 | 0.17 |
| Hart 2006 thesis | Fig. 7-10 bx101 (stopped) | 0.40 | 12.4 | 12.4 | 0.8 |
| Hart 2006 thesis | Fig. 7-10 bx124 (stopped) | 0.29 | 17.1 | 17.1 | 0.58 |
| Hart 2006 thesis | Fig. 7-10 bx122 (signal lost) | 2.70 | 1.8 | 1.8 | 5.4 |
| Hart 2006 thesis | Fig. 7-10 bx126 (stopped) | 1.64 | 3.0 | 3.0 | 3.3 |
| Hart 2006 thesis | Fig. 7-11 bx106 (stopped) | 2.54 | 2.0 | 2.0 | 5.1 |
| Hart 2006 thesis | Fig. 7-11 bx107 (signal lost) | 1.69 | 3.0 | 3.0 | 3.4 |
| Hart 2006 thesis | Fig. 7-11 bx108 (signal lost) | 0.15 | 33.7 | 33.7 | 0.3 |
| Hart 2006 thesis | Fig. 7-11 bx109 (stopped) | 0.53 | 9.5 | 9.5 | 1.1 |
| Hart 2006 thesis | Fig. 7-11 bx114 (signal lost) | 1.39 | 3.6 | 3.6 | 2.8 |
| Hart 2006 thesis | Fig. 7-11 bx116 (signal lost) | 1.66 | 3.0 | 3.0 | 3.3 |
| Hart 2006 thesis | Fig. 7-12 bx111 (signal lost) | 1.42 | 3.5 | 3.5 | 2.8 |
| Hart 2006 thesis | Fig. 7-12 bx097 (signal lost) | 2.23 | 2.2 | 2.2 | 4.5 |
| Hart 2006 thesis | Fig. 7-13 bx102 (signal lost) | 2.03 | 2.5 | 2.5 | 4.1 |
| Hart 2006 thesis | Fig. 7-13 bx110 (signal lost) | 3.68 | 1.4 | 1.4 | 7.4 |
| Hart 2006 thesis | Fig. 7-13 bx111 (signal lost) | 2.84 | 1.8 | 1.8 | 5.7 |
| Hart 2006 thesis | Fig. 7-13 bx112 (signal lost) | 1.18 | 4.2 | 4.2 | 2.4 |
| Hart 2006 thesis | Fig. 7-13 bx115 (signal lost) | 1.19 | 4.2 | 4.2 | 2.4 |
| Plata 2009 thesis | preheat 860 C | 0.96 | 5.2 | 5.2 | 1.9 |
| Plata 2009 thesis | preheat 920 C | 2.93 | 1.7 | 1.7 | 5.9 |
| Plata 2009 thesis | preheat 970 C | 6.72 | 0.7 | 0.7 | 13 |
| Plata 2009 thesis | preheat 1040 C | 7.21 | 0.7 | 0.7 | 14 |
| Plata 2009 thesis | preheat 1200 C | 6.96 | 0.7 | 0.7 | 14 |
| Meshot 2008 | Tp 1010 C, Ts 825 C | 7.64 | 0.7 | 0.7 | 15 |
| Meshot 2008 | Tp 1040 C, Ts 825 C | 6.79 | 0.7 | 0.7 | 14 |
| Meshot 2008 | Tp 1120 C, Ts 825 C | 11.07 | 0.5 | 0.5 | 22 |
| Bedewy 2009 | self-termination | 6.56 | 0.8 | 0.8 | 13 |
| Bedewy 2009 | gas-induced termination | 4.30 | 1.2 | 1.2 | 8.6 |
| Bedewy 2009 | temperature-induced termination | 6.57 | 0.8 | 0.8 | 13 |
| Li 2016 | Fig. 3a inset | 0.11 | 44.8 | 44.8 | 0.22 |
| Meshot 2020 | Fig. 6b Fe | 0.15 | 33.6 | 33.6 | 0.3 |
| Meshot 2020 | Fig. 6b Fe/Mo | 0.05 | 97.7 | 97.7 | 0.1 |

- Curves: 33. Early rate 0.05 to 11.1 um/s (median 1.69).
- At 1 Hz the first 5 um fall in 0.5 to 98 frames (median 3.0); 17 of 33 curves give fewer than 3.
- Ten frames over the first 5 um need up to 22 Hz (median 3.4 Hz).

## E. REQ-311: how many runs a 25 % height match and a 20 % G/D match need

Chance (%) that the means of n runs on each side fall within the tolerance of each other when the
instrument reproduces BYU's process exactly, from published run-to-run spreads (height: Oliver 2013, same
recipe in a manual tube furnace and in an automated one; G/D: Meshot 2020, five consecutive runs in an
automated reactor, as no manual-furnace G/D spread is published; normal approximation):

| criterion | case | cv_byu_pct | cv_instrument_pct | P_within_n1 | P_within_n3 | P_within_n5 | P_within_n10 | n_for_95pct |
|---|---|---|---|---|---|---|---|---|
| height within 25 % | manual BYU furnace, automated instrument (Oliver 2013) | 31 | 15 | 53 | 79 | 90 | 98 | 8 |
| height within 25 % | both at the manual-furnace spread (Oliver 2013) | 31 | 31 | 43 | 68 | 80 | 93 | 12 |
| G/D within 20 % | both at Meshot 2020's runs 2-5 spread | 7 | 7 | 95 | 100 | 100 | 100 | 1 |
| G/D within 20 % | both at Meshot 2020's runs 1-5 spread (first-run drift) | 17 | 17 | 59 | 85 | 94 | 99 | 6 |

- BYU's own manual furnace (Fagergren 2018, one recipe): sample-average beam heights from 224 to 633 um, a ratio of 2.8.
- Meshot 2020 (cold-wall LPCVD, five consecutive runs): growth rate 2.4 to 3.8 um/min, rising with each run.
- Meshot 2020 Fig. 2e: wafer-map mean G/D 12.5, 18.2, 19.3, 16.9, 20.0 in runs 1 to 5 (CV 17 %, or 7 % without run 1); across each wafer the G/D CV was 14 to 18 %, so a single Raman spot adds that spread unless G/D is averaged over a map.

## F. REQ-305, REQ-306 and REQ-506: published conditions against the required ranges

| requirement | required | published | verdict |
|---|---|---|---|
| REQ-305 water, ppm | 5 to 2000 | 15 to 450 (Li 2016 Fig. 8); 0 to 99 (Hasegawa2008); 15 to 450 (Li2016); 10 to 15 (Oliver 2013, during growth) | covered above 5 ppm; Hasegawa 2008's 0 ppm (no water added) is below the range |
| REQ-306 pressure, Torr | 10 to 800 | 760 (Hart2006thesis); 765 (Hasegawa2008); 760 (Li2016); 60 (Meshot2020); 750 (Stadermann2009) | covered |
| REQ-506 oscillation, Hz | 0.1 to 100 | 1 to 50 (Pathak 2012 SI Fig. S1) | covered |
