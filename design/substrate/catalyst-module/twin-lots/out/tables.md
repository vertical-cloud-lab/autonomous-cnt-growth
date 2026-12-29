# Per-coupon films against cleanroom lots: tables

Made by `analyze.py` from `rows.jsonl` and `ceiling.json`. SIMULATED (the twin, child 2's truth). Values are % of each landscape's tallest possible forest; median (25th to 75th percentile) over 12 paired seeds.

## The recommended forest (rec_frac) and the best observed stripe (obs_frac)

| Arm | Seeds | rec_frac 35 runs | rec_frac 70 runs | rec_frac 140 runs | obs_frac 35 | obs_frac 70 | obs_frac 140 |
|---|---|---|---|---|---|---|---|
| qLogNEI, per-coupon | 12 | 57 (49 to 62) | 63 (59 to 69) | 72 (65 to 81) | 56 (49 to 61) | 63 (60 to 66) | 75 (68 to 78) |
| qLogNEI, lots | 12 | 55 (46 to 59) | 65 (59 to 75) | 69 (64 to 85) | 52 (44 to 59) | 65 (59 to 72) | 70 (62 to 82) |
| random, per-coupon | 12 | 9 (6 to 12) | 12 (9 to 16) | 15 (14 to 19) | 9 (6 to 12) | 12 (9 to 16) | 15 (14 to 19) |
| random, lots | 12 | 10 (8 to 12) | 14 (11 to 19) | 16 (14 to 26) | 10 (8 to 12) | 14 (11 to 19) | 16 (14 to 25) |

## Paired gap, per-coupon minus lots (percentage points of the tallest forest)

| Policy | Runs | Median gap (25th to 75th) | Mean gap (95 % CI) | Per-coupon wins | Wilcoxon p (two-sided) |
|---|---|---|---|---|---|
| qlognei | 35 | +1.6 (-3.1 to +10.9) | +3.4 (-4.4 to +11.3) | 7 of 12 | 0.470 |
| qlognei | 70 | -2.0 (-13.9 to +10.0) | -3.9 (-13.9 to +6.0) | 5 of 12 | 0.622 |
| qlognei | 140 | -1.1 (-8.4 to +5.0) | -0.8 (-8.6 to +7.1) | 6 of 12 | 0.850 |
| random | 35 | -0.6 (-2.2 to -0.0) | -1.3 (-2.4 to -0.1) | 2 of 12 | 0.012 |
| random | 70 | -0.5 (-3.1 to -0.1) | -1.4 (-3.7 to +0.8) | 3 of 12 | 0.151 |
| random | 140 | -0.7 (-2.1 to -0.0) | -1.4 (-4.0 to +1.2) | 3 of 12 | 0.151 |

Same for the best observed stripe (obs_frac):

| Policy | Runs | Median gap (25th to 75th) | Per-coupon wins | Wilcoxon p |
|---|---|---|---|---|
| qlognei | 35 | -0.3 (-4.0 to +13.8) | 6 of 12 | 0.569 |
| qlognei | 70 | -0.6 (-15.3 to +7.7) | 5 of 12 | 0.519 |
| qlognei | 140 | +5.8 (-1.4 to +8.3) | 9 of 12 | 0.470 |
| random | 35 | -0.4 (-2.2 to -0.0) | 3 of 12 | 0.052 |
| random | 70 | -0.6 (-3.3 to -0.1) | 3 of 12 | 0.129 |
| random | 140 | -0.7 (-2.2 to -0.0) | 3 of 12 | 0.151 |

## Runs until the recommended forest first reaches 50, 60 and 70 % of the tallest

Median over the paired seeds (a seed that never reaches it counts as more than 140); in brackets, the seeds that reach it within 140 runs.

| Arm | 50 % | 60 % | 70 % |
|---|---|---|---|
| qLogNEI, per-coupon | 35 (12 of 12) | 42 (11 of 12) | 80 (10 of 12) |
| qLogNEI, lots | 28 (12 of 12) | 46 (11 of 12) | 74 (8 of 12) |
| random, per-coupon | >140 (0 of 12) | >140 (0 of 12) | >140 (0 of 12) |
| random, lots | >140 (0 of 12) | >140 (0 of 12) | >140 (0 of 12) |

## Each seed at 140 runs (rec_frac, %)

| Seed (landscape) | qLogNEI any film | qLogNEI lots | Gap | Random any film | Random lots | Gap | Lots' ceiling |
|---|---|---|---|---|---|---|---|
| 0 | 59 | 59 | +1 | 10 | 11 | -1 | 91 |
| 1 | 78 | 86 | -8 | 18 | 20 | -2 | 100 |
| 2 | 60 | 68 | -8 | 14 | 14 | -0 | 96 |
| 3 | 69 | 85 | -15 | 13 | 13 | -0 | 95 |
| 4 | 84 | 82 | +2 | 9 | 12 | -3 | 97 |
| 5 | 86 | 65 | +21 | 16 | 15 | +1 | 98 |
| 6 | 74 | 70 | +4 | 22 | 25 | -3 | 98 |
| 7 | 67 | 87 | -20 | 15 | 17 | -2 | 96 |
| 8 | 71 | 62 | +8 | 15 | 14 | +0 | 94 |
| 9 | 79 | 62 | +17 | 26 | 27 | -1 | 96 |
| 10 | 56 | 65 | -9 | 49 | 44 | +5 | 97 |
| 11 | 92 | 95 | -3 | 18 | 30 | -12 | 100 |

## Films the qLogNEI per-coupon arm chose (nm)

| What | Fe median (25th to 75th; range) | Al2O3 median (25th to 75th; range) |
|---|---|---|
| Its runs after the common start (1596 runs) | 2.37 (1.87 to 2.89); 0.30 to 5.00 | 40.00 (18.41 to 40.00); 3.0 to 40.0 |
| The run behind its final recommendation (12 seeds) | 2.35 (1.73 to 2.48); 1.31 to 2.86 | 40.00 (22.88 to 40.00); 17.5 to 40.0 |
| The recommended stripe's own Fe (wedge x 1/1.5, 1, 1.5) | 2.40 (2.24 to 2.48); 1.88 to 2.67 | |
| The landscapes' best films (oracle x_star, 12 landscapes) | 2.34 (2.25 to 2.64); 2.10 to 2.89 | 38.03 (28.71 to 40.00); 15.1 to 40.0 |
| The lot grid | 0.5, 1, 2, 3, 4.5 | 10, 30 |

Share of its runs with Al2O3 between the lots (12.5 to 24 nm): 16 %; over 30 nm: 62 %; under 10 nm: 12 %.

The qLogNEI lots arm's most-used lots (Fe/Al2O3 nm, share of its runs after the common start): 2.0/30.0 34 %, 3.0/30.0 27 %, 2.0/10.0 15 %, 3.0/10.0 11 %; its final recommendations came from 3.0/30.0 (7), 2.0/30.0 (5).

## The lots' ceiling (ceiling.py)

The tallest forest the ten lots can grow with the other eight inputs ideal, as % of each landscape's tallest. The search covers every film a lot puts under a stripe (the lot's Fe and the wedge's Fe x 1/1.5 and 1.5); the control is the same search at the oracle's own best film.

| Landscape | Lots' ceiling % | Best lot film (Fe/Al2O3 nm) | Lot's own Fe only % | Oracle's best film (Fe/Al2O3 nm) | Control % |
|---|---|---|---|---|---|
| 0 | 91.3 | 3/10 | 91.3 | 2.45/15.1 | 100.00 |
| 1 | 99.8 | 3/30 | 99.8 | 2.89/32.8 | 100.00 |
| 2 | 96.4 | 3/30 | 96.4 | 2.67/40.0 | 100.00 |
| 3 | 94.7 | 2/30 | 94.7 | 2.24/19.9 | 100.00 |
| 4 | 97.3 | 2/30 | 97.3 | 2.31/39.7 | 100.00 |
| 5 | 98.1 | 3/30 | 98.1 | 2.63/36.3 | 100.00 |
| 6 | 97.8 | 2/30 | 97.8 | 2.17/40.0 | 100.00 |
| 7 | 95.5 | 3/30 | 95.5 | 2.72/18.2 | 100.00 |
| 8 | 94.2 | 2/30 | 94.2 | 2.31/40.0 | 100.00 |
| 9 | 95.6 | 2/30 | 95.6 | 2.26/40.0 | 100.00 |
| 10 | 96.9 | 2/30 | 96.9 | 2.36/40.0 | 100.00 |
| 11 | 99.8 | 2/30 | 99.8 | 2.10/31.6 | 100.00 |

Median ceiling 96.6 % (range 91.3 to 99.8 %); with each lot's own Fe only, 96.6 % (91.3 to 99.8 %): the best film is a lot's own film on every landscape, so the wedge's outer stripes add nothing to the ceiling.
qLogNEI, lots at 140 runs reached 71 (66 to 87) % of the lots' ceiling.
random, lots at 140 runs reached 16 (15 to 26) % of the lots' ceiling.

Film check over every run: qLogNEI, per-coupon 0 of 1680 runs on a lot's film (as required); qLogNEI, lots 1680 of 1680 runs on a lot's film (as required); random, per-coupon 0 of 1680 runs on a lot's film (as required); random, lots 1680 of 1680 runs on a lot's film (as required).

CPU time: campaigns 4.87 h, ceiling 0.08 h.
