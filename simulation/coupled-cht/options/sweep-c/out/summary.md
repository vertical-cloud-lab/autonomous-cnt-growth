# Option C sweep: generated tables

Written by `analysis.py` from `out/cases_runner_1d.csv` and `out/growth/cases_runner_1d_growth.csv`. Recipe A is BYU's H2/C2H4 1.4 mixture at 1,200 sccm and a 750 C growth furnace, dry, preheat off unless named. Bands are 16 to 84 % over the twin's constants, the coupon temperature (6 K) and the hidden field; one run's own scatter adds 10 % on rate and 13 % on lifetime.

## Heat, flow and chemistry at the coupon

| Case | Coupon, °C (spread over 15 mm, K) | Gas above 700 °C before the coupon, s | Ethylene left, % of carbon | C₂H₂ / CH₄ / C₆H₆, ppm | Tar, % of carbon | Window, °C (peak tension, MPa) | Seals in / out, °C | Heat into the tube, growth / preheat furnace, W |
|---|---|---|---|---|---|---|---|---|
| Recipe A, as PR 87 (preheat 750 °C) | 737.6 (2.0) | 5.37 | 64 | 952 / 47,493 / 2,907 | 3.8 | 615 to 747 (2.8) | 34 / 32 | 49 / 35 |
| Recipe A, preheat off | 737.6 (2.0) | 1.35 | 91 | 456 / 2,802 / 36 | 0.2 | 615 to 747 (2.8) | 22 / 32 | 61 / -3 |
| Growth furnace 700 °C | 687.6 (1.7) | 0.00 | 99 | 94 / 141 / 0 | 0.0 | 576 to 697 (2.6) | 22 / 31 | 52 / -3 |
| Growth furnace 800 °C | 787.5 (2.3) | 1.80 | 76 | 2,066 / 25,747 / 926 | 2.1 | 653 to 797 (3.1) | 22 / 33 | 70 / -4 |
| 300 sccm | 738.0 (1.9) | 8.64 | 55 | 1,478 / 95,002 / 6,845 | 7.0 | 616 to 747 (2.8) | 22 / 26 | 50 / -4 |
| 2,000 sccm | 735.7 (2.2) | 0.32 | 99 | 94 / 73 / 0 | 0.0 | 614 to 747 (2.9) | 22 / 43 | 77 / -3 |
| 300 sccm, preheat 750 °C | 738.0 (1.9) | 27.14 | 36 | 1,572 / 303,947 / 28,049 | 19.9 | 616 to 747 (2.8) | 38 / 26 | 44 / 24 |
| 2,000 sccm, preheat 750 °C | 736.1 (2.2) | 2.37 | 82 | 493 / 9,068 / 291 | 0.8 | 614 to 747 (2.9) | 33 / 43 | 53 / 52 |
| C₂H₄:H₂ 4 (80 % C₂H₄) | 736.8 (2.1) | 0.63 | 98 | 220 / 594 / 5 | 0.0 | 614 to 747 (2.9) | 22 / 36 | 68 / -4 |
| C₂H₄:H₂ 0.25 (20 % C₂H₄) | 736.6 (1.9) | 1.96 | 74 | 303 / 1,698 / 12 | 0.3 | 616 to 747 (2.8) | 22 / 28 | 53 / -3 |
| 60 % Ar | 738.5 (2.0) | 1.04 | 98 | 105 / 144 / 1 | 0.0 | 615 to 747 (2.9) | 22 / 31 | 57 / -4 |
| 60 % He | 737.2 (1.9) | 1.96 | 93 | 312 / 1,022 / 12 | 0.2 | 616 to 747 (2.8) | 22 / 28 | 53 / -4 |
| Water 100 ppm | 737.6 (2.0) | 1.35 | 91 | 456 / 2,801 / 36 | 0.2 | 615 to 747 (2.8) | 22 / 32 | 61 / -3 |
| Water 300 ppm | 737.6 (2.0) | 1.35 | 91 | 456 / 2,800 / 36 | 0.2 | 615 to 747 (2.8) | 22 / 32 | 61 / -3 |

## Growth: species link (primary) and the twin's own law

| Case | Initial rate, µm/min | Catalyst lifetime, min | Terminal height, µm | Twin's own law: terminal height, µm | Within the operating window |
|---|---|---|---|---|---|
| Recipe A, as PR 87 (preheat 750 °C) | 26 (21 to 31) | 4.1 (3.0 to 5.1) | 204 (151 to 277) | 14 (7 to 28) | no |
| Recipe A, preheat off | 31 (25 to 38) | 5.6 (4.5 to 7.1) | 350 (271 to 465) | 294 (220 to 394) | yes |
| Growth furnace 700 °C | 13 (10 to 16) | 7.3 (5.6 to 9.5) | 249 (184 to 332) | 157 (115 to 216) | yes |
| Growth furnace 800 °C | 62 (50 to 76) | 3.8 (3.0 to 4.8) | 395 (289 to 530) | 336 (252 to 455) | yes |
| 300 sccm | 24 (19 to 28) | 2.9 (2.1 to 3.8) | 131 (94 to 180) | 6 (3 to 11) | no |
| 2,000 sccm | 31 (26 to 38) | 6.0 (4.7 to 7.5) | 372 (287 to 493) | 238 (176 to 319) | yes |
| 300 sccm, preheat 750 °C | 16 (13 to 20) | 0.7 (0.5 to 0.9) | 21 (15 to 29) | 2 (1 to 4) | no |
| 2,000 sccm, preheat 750 °C | 29 (23 to 35) | 5.4 (4.2 to 7.0) | 310 (237 to 419) | 185 (116 to 269) | yes |
| C₂H₄:H₂ 4 (80 % C₂H₄) | 44 (36 to 53) | 5.6 (4.5 to 7.1) | 489 (380 to 656) | 323 (250 to 437) | yes |
| C₂H₄:H₂ 0.25 (20 % C₂H₄) | 5 (4 to 6) | 4.3 (3.4 to 5.6) | 42 (32 to 56) | 52 (39 to 70) | no |
| 60 % Ar | 15 (13 to 19) | 5.5 (4.3 to 7.0) | 167 (128 to 221) | 114 (87 to 156) | yes |
| 60 % He | 15 (12 to 18) | 5.4 (4.2 to 6.8) | 156 (119 to 206) | 160 (122 to 215) | yes |
| Water 100 ppm | 81 (69 to 96) | 14.9 (12.2 to 18.1) | 2,415 (1,917 to 3,056) | 2,042 (1,607 to 2,588) | yes |
| Water 300 ppm | 84 (70 to 98) | 17.6 (13.7 to 21.7) | 2,938 (2,207 to 3,641) | 2,452 (1,830 to 3,111) | yes |

## Operating window

518 of 886 cases pass every limit. Cases failing each limit: tar 268, crack 59, unif 0, window 0, seal 0, rate 110.

Limits: tar_life_loss 0.2; c2h4_left 0.5; spread_K 5.0; window_frac 0.5; seal_C 150.0; rate_min 10.0.

Judged with the twin's own law in place of the species link, 67 cases pass (67 on both links). Within the growth BOM's mass flow controllers (full scale, sccm: C2H4 1,000, H2 1,000, AR 2,000, HE 1,000): 477 of the window's cases, 51 of those passing on both links.

The two links' terminal heights agree within 2 times in 63 % of the cases (78 % inside the window); the species link over the twin's law has a median of 1.53, and 3.2 where the preheat is 700 °C or more or the flow 500 sccm or less (382 cases). Sobol settings inside the window, by total flow: 300 to 500 sccm 28 %; 500 to 800 sccm 57 %; 800 to 1200 sccm 79 %; 1200 to 1600 sccm 88 %; 1600 to 2000 sccm 90 %.

Best ten within the window, by median terminal height:

| Furnace, °C | Flow, sccm | Preheat, °C | C₂H₄:H₂ | Dilution | Water, ppm | Coupon, °C | Rate, µm/min | Lifetime, min | Terminal height, µm | Twin's own law, µm |
|---|---|---|---|---|---|---|---|---|---|---|
| 787 | 1,553 | 656 | 3.92 | 15 % He | 210 | 774 | 180 | 13.5 | 4,169 (3,321 to 5,427) | 3570 |
| 797 | 1,253 | off | 2.71 | 14 % He | 289 | 784 | 193 | 12.6 | 4,112 (3,242 to 5,276) | 3647 |
| 795 | 1,656 | 560 | 3.47 | 31 % Ar | 180 | 780 | 166 | 13.6 | 3,866 (3,050 to 4,864) | 2517 |
| 790 | 969 | 552 | 2.83 | 5 % He | 172 | 778 | 188 | 11.1 | 3,560 (2,815 to 4,453) | 1951 |
| 793 | 1,174 | off | 2.21 | 41 % Ar | 274 | 781 | 129 | 13.6 | 3,003 (2,435 to 3,825) | 3012 |
| 750 | 1,200 | off | 1.40 | none | 300 | 738 | 84 | 17.6 | 2,938 (2,207 to 3,641) | 2452 |
| 774 | 947 | 692 | 3.72 | 21 % Ar | 123 | 763 | 133 | 11.9 | 2,853 (2,289 to 3,609) | 991 |
| 737 | 1,111 | off | 1.55 | none | 232 | 725 | 72 | 18.3 | 2,833 (2,198 to 3,607) | 2217 |
| 760 | 810 | off | 2.72 | 8 % Ar | 109 | 748 | 115 | 12.6 | 2,799 (2,262 to 3,416) | 1473 |
| 740 | 1,817 | 516 | 1.80 | 20 % He | 188 | 727 | 69 | 18.4 | 2,696 (2,118 to 3,453) | 1761 |

## Which settings matter (standardized effects on the 512 Sobol cases)

| Response | R² | Strongest settings, in order |
|---|---|---|
| log_H_term_M2 | 0.91 | water, logr, logQ, preheat, preheat^2 |
| log_v0_M2 | 0.95 | logr, Tf, water, dil, logQ |
| log_tau_M2 | 0.88 | water, Tf, logQ, logr, preheat |
| log_M1_over_M2 | 0.55 | logr, logQ, preheat, Tf, preheat^2 |
| tar_share | 0.62 | logQ, Tf, preheat, preheat^2, logr |
| coupon_spread_K | 0.87 | Tf, logQ, logr, He, Tf^2 |

## Termination: run 9's forms with the same rate and lifetime

The twin stops growth when the live fraction falls to f_c (run 9's collective stop). The other forms keep the rate and lifetime and change only how growth ends; each is the ratio to the twin's form at the best-fit constants, applied to the median.

| Case | Twin (collective stop), µm | Stretched exponential, no stop | One lifetime (exponential) |
|---|---|---|---|
| Recipe A, as PR 87 (preheat 750 °C) | 204 | 152 µm (x0.74) | 101 µm (x0.49) |
| Recipe A, preheat off | 350 | 261 µm (x0.74) | 173 µm (x0.49) |
| Growth furnace 700 °C | 249 | 428 µm (x1.72) | 85 µm (x0.34) |
| Growth furnace 800 °C | 395 | 246 µm (x0.62) | 230 µm (x0.58) |
| 300 sccm | 131 | 97 µm (x0.74) | 65 µm (x0.50) |
| 2,000 sccm | 372 | 281 µm (x0.76) | 182 µm (x0.49) |
| 300 sccm, preheat 750 °C | 21 | 16 µm (x0.74) | 11 µm (x0.50) |
| 2,000 sccm, preheat 750 °C | 310 | 234 µm (x0.75) | 152 µm (x0.49) |
| C₂H₄:H₂ 4 (80 % C₂H₄) | 489 | 367 µm (x0.75) | 241 µm (x0.49) |
| C₂H₄:H₂ 0.25 (20 % C₂H₄) | 42 | 31 µm (x0.75) | 21 µm (x0.49) |
| 60 % Ar | 167 | 123 µm (x0.74) | 83 µm (x0.50) |
| 60 % He | 156 | 116 µm (x0.75) | 77 µm (x0.49) |
| Water 100 ppm | 2415 | 1799 µm (x0.74) | 1194 µm (x0.49) |
| Water 300 ppm | 2938 | 2188 µm (x0.74) | 1453 µm (x0.49) |

## Starting recipe: recipe A's ratio at 1,500 sccm, growth furnace 750 °C, preheat off, dry

Within the window on both links; C₂H₄ 875 and H₂ 625 sccm (within the BOM's 1 slm controllers). Coupon 737.1 °C (spread 2.0 K); 0.84 s above 700 °C before the coupon; 96 % of the carbon still ethylene; 268 ppm C₂H₂; 0.05 % of the carbon in tar. Species link: 31 (26 to 38) µm/min, lifetime 5.9 (4.5 to 7.4) min, terminal height 364 (275 to 486) µm. Twin's own law: 248 (188 to 341) µm.

## POC-301's preheat series, predicted in option C (recipe A, 1,200 sccm, furnace 750 °C)

| Preheat, °C | Ethylene left, % | C₂H₂, ppm | C₆H₆, ppm | Rate, µm/min (species / twin's law) | Terminal height, µm, species link | Terminal height, µm, twin's law |
|---|---|---|---|---|---|---|
| off | 91 | 456 | 36 | 31 / 22 | 350 (271 to 465) | 294 (220 to 394) |
| 600 | 90 | 471 | 45 | 31 / 27 | 342 (271 to 453) | 294 (233 to 397) |
| 650 | 88 | 495 | 69 | 30 / 34 | 339 (257 to 453) | 266 (189 to 361) |
| 700 | 80 | 596 | 313 | 29 / 44 | 310 (235 to 402) | 87 (47 to 153) |
| 725 | 73 | 728 | 1,005 | 28 / 48 | 266 (205 to 357) | 34 (17 to 66) |
| 750 | 64 | 952 | 2,907 | 26 / 49 | 204 (151 to 277) | 14 (7 to 28) |

## The model check in Rob's tube furnace (BYU's recipe ratio, 750 °C, 1 in. tube)

| Flow, sccm | Gas at temperature before the catalyst, s | Height at 5.5 min, µm, species link | Height at 5.5 min, µm, twin's law | Terminal, µm, species link | Terminal, µm, twin's law |
|---|---|---|---|---|---|
| 200 | 4.8 | 192 (166 to 221) | 83 (50 to 139) | 357 (295 to 432) | 83 (50 to 139) |
| 325 | 3.0 | 214 (185 to 248) | 275 (175 to 369) | 488 (416 to 584) | 277 (175 to 384) |
| 649 | 1.5 | 235 (204 to 275) | 235 (204 to 275) | 615 (533 to 731) | 616 (530 to 732) |
| 1,000 | 1.0 | 244 (212 to 287) | 150 (130 to 173) | 666 (572 to 789) | 542 (455 to 646) |
| 1,500 | 0.6 | 251 (216 to 294) | 115 (99 to 132) | 693 (595 to 822) | 485 (396 to 586) |

## BYU's own recipe (311/338 sccm H₂/C₂H₄, 649 sccm, 10 ppm water) in option C

| Furnace, °C | Preheat | Coupon, °C | Gas above 700 °C before the coupon, s | Ethylene left, % | Rate, µm/min | Lifetime, min | Terminal height, µm, species link | Twin's law, µm |
|---|---|---|---|---|---|---|---|---|
| 700 | 750 | 688 | 8.2 | 45 | 10 (9 to 13) | 4.8 (3.5 to 6.3) | 126 (101 to 167) | 0 |
| 725 | 750 | 713 | 11.3 | 45 | 17 (14 to 19) | 3.9 (3.0 to 5.1) | 149 (121 to 191) | 1 |
| 750 | 750 | 738 | 11.8 | 46 | 26 (22 to 30) | 3.2 (2.4 to 4.2) | 162 (132 to 202) | 9 |
| 775 | 750 | 763 | 12.1 | 47 | 39 (33 to 45) | 2.5 (1.9 to 3.0) | 170 (137 to 210) | 39 |
| 800 | 750 | 788 | 12.4 | 48 | 57 (49 to 65) | 1.7 (1.3 to 2.1) | 159 (128 to 202) | 70 |
| 700 | off | 688 | 0.0 | 92 | 16 (13 to 19) | 9.8 (7.9 to 12.4) | 414 (331 to 515) | 212 |
| 725 | off | 713 | 3.1 | 83 | 25 (21 to 29) | 8.5 (7.0 to 10.2) | 480 (403 to 578) | 159 |
| 750 | off | 738 | 3.6 | 71 | 35 (30 to 41) | 6.7 (5.5 to 8.1) | 460 (389 to 561) | 133 |
| 775 | off | 763 | 3.9 | 63 | 48 (41 to 55) | 4.8 (3.9 to 5.8) | 411 (340 to 499) | 163 |
| 800 | off | 788 | 4.0 | 57 | 65 (57 to 76) | 2.9 (2.2 to 3.6) | 310 (252 to 385) | 160 |
