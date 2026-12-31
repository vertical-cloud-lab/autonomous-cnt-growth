### `s30_sweep_rp_rebuilt`

Best recipe tested (true height, which no rule sees): median 95.0 %, 8 of 16 seeds within 5 %. The ceiling for a rule that reads only measurements (the tested recipe with the highest expected reading, Monte Carlo): median 94.7 %, 7 of 16 within 5 %.

| Rule | Recommended recipe at year one, median (IQR) | Within 5 % at year one (ever by then) | Paired change vs the default, points (95 % interval), seeds better / worse | Changes in the last quarter, median (of decisions) | Repeats behind the pick, median |
|---|---|---|---|---|---|
| highest sparse-GP mean (the default) (`mean`) | 86.8 % (85.9 to 87.7) | 1 of 16 (1) |  | 7 (9) | 1 |
| highest sparse-GP lower bound, mean - 1 sd (`lcb1`) | 86.5 % (85.4 to 87.6) | 1 of 16 (1) | -0.5 (-1.4 to +0.3), 5 / 11 | 2 (9) | 1 |
| highest sparse-GP lower bound, mean - 2 sd (`lcb2`) | 85.9 % (83.9 to 87.4) | 1 of 16 (1) | -1.2 (-2.2 to -0.2), 5 / 11 | 0.5 (9) | 1 |
| corrected mean (own repeats, model noise) (`corr`) | 83.4 % (81.0 to 85.5) | 0 of 16 (1) | -4.3 (-7.2 to -1.8), 3 / 13 | 1 (9) | 1 |
| corrected mean - 1 sd (model noise) (`corr_lcb1`) | 83.9 % (81.9 to 86.4) | 0 of 16 (1) | -3.7 (-6.7 to -1.1), 4 / 12 | 1 (9) | 1 |
| corrected mean - 2 sd (model noise) (`corr_lcb2`) | 86.0 % (85.0 to 87.3) | 0 of 16 (1) | -1.3 (-3.6 to +0.2), 5 / 10 | 2 (9) | 1 |
| corrected mean among recipes read at least twice (`corr_min2`) | 86.9 % (85.3 to 87.3) | 1 of 16 (1) | -0.6 (-1.5 to +0.1), 5 / 8 | 2 (9) | 2 |
| corrected mean among recipes read at least 3 times (`corr_min3`) | 86.8 % (85.6 to 87.2) | 1 of 16 (1) | -0.3 (-0.7 to -0.0), 5 / 8 | 2 (9) | 4 |
| tallest single reading (`meas_max`) | 86.4 % (82.3 to 87.6) | 1 of 16 (1) | -1.4 (-3.1 to -0.0), 5 / 11 | 0 (9) | 1 |
| corrected mean (pooled noise) (`corrP`) | 84.7 % (81.0 to 86.6) | 0 of 16 (1) | -3.7 (-6.4 to -1.3), 3 / 12 | 1.5 (9) | 1 |
| corrected mean - 1 sd (pooled noise) (`corrP_lcb1`) | 86.0 % (85.5 to 87.4) | 1 of 16 (1) | -0.3 (-0.6 to +0.1), 4 / 10 | 2.5 (9) | 1 |
| corrected mean - 2 sd (pooled noise) (`corrP_lcb2`) | 85.9 % (83.9 to 87.4) | 1 of 16 (1) | -1.0 (-2.0 to -0.0), 5 / 10 | 0.5 (9) | 1 |
| exact GP around each of 8 leaders, best local mean - 1 sd (`loc8`) | 85.2 % (83.2 to 86.4) | 0 of 16 (0) | -3.1 (-5.5 to -1.1), 2 / 14 | 0 (1) | 1 |
| local exact GP on the 300 readings nearest the leaders (the stall study's) (`lrec`) | 85.4 % (80.3 to 86.4) | 0 of 16 (0) | -4.0 (-6.5 to -1.7), 4 / 12 | 0 (1) | 1 |
| sparse GP refitted with 64 inducing points at the leaders (`sp_lead`) | 84.9 % (81.6 to 87.3) | 1 of 16 (1) | -2.3 (-3.9 to -0.9), 3 / 13 | 0 (1) | 1 |

