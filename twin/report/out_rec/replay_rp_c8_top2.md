Rules that spend no runs, replayed on the logs of the fix with the rule and confirmation runs (`rp_c8_top2`), seeds 4 to 15, year one. Here `mean` is the highest sparse-GP mean on these rows' data, not the rows' own pick (the corrected mean − 1 sd, pooled noise, which is `corrP_lcb1`).

Best recipe tested (true height, which no rule sees): median 95.0 %, 6 of 12 seeds within 5 %.

| Rule | Recommended recipe at year one, median (IQR) | Within 5 % at year one (ever by then) | Paired change vs the default, points (95 % interval), seeds better / worse | Changes in the last quarter, median (of decisions) | Repeats behind the pick, median |
|---|---|---|---|---|---|
| highest sparse-GP mean (the default) (`mean`) | 86.9 % (86.6 to 87.6) | 1 of 12 (1) |  | 4.5 (9) | 1 |
| highest sparse-GP lower bound, mean - 1 sd (`lcb1`) | 87.6 % (86.6 to 88.3) | 0 of 12 (0) | -0.4 (-1.7 to +0.6), 7 / 5 | 1.5 (9) | 1 |
| highest sparse-GP lower bound, mean - 2 sd (`lcb2`) | 86.2 % (85.6 to 87.4) | 0 of 12 (0) | -1.5 (-2.9 to -0.2), 4 / 8 | 1 (9) | 1 |
| corrected mean (own repeats, model noise) (`corr`) | 86.4 % (83.9 to 87.4) | 1 of 12 (3) | -2.5 (-4.8 to -0.7), 2 / 10 | 8 (9) | 1 |
| corrected mean - 1 sd (model noise) (`corr_lcb1`) | 85.9 % (84.4 to 87.6) | 1 of 12 (3) | -2.5 (-4.8 to -0.6), 2 / 10 | 7 (9) | 1 |
| corrected mean - 2 sd (model noise) (`corr_lcb2`) | 87.0 % (85.2 to 88.1) | 1 of 12 (2) | -1.5 (-3.7 to +0.3), 3 / 9 | 5 (9) | 6 |
| corrected mean among recipes read at least twice (`corr_min2`) | 86.8 % (86.1 to 88.6) | 1 of 12 (3) | -0.2 (-1.2 to +0.8), 5 / 7 | 5 (9) | 3 |
| corrected mean among recipes read at least 3 times (`corr_min3`) | 86.8 % (86.2 to 88.5) | 1 of 12 (3) | -0.0 (-0.9 to +0.9), 5 / 7 | 4.5 (9) | 4 |
| tallest single reading (`meas_max`) | 87.1 % (86.4 to 88.6) | 1 of 12 (1) | +0.0 (-0.8 to +0.9), 6 / 6 | 0 (9) | 5 |
| corrected mean (pooled noise) (`corrP`) | 85.9 % (84.4 to 87.4) | 1 of 12 (3) | -2.6 (-4.8 to -0.7), 2 / 10 | 7 (9) | 1 |
| corrected mean - 1 sd (pooled noise) (`corrP_lcb1`) | 85.9 % (84.0 to 88.1) | 1 of 12 (2) | -2.2 (-4.5 to -0.2), 2 / 10 | 5.5 (9) | 5.5 |
| corrected mean - 2 sd (pooled noise) (`corrP_lcb2`) | 87.4 % (86.5 to 88.8) | 1 of 12 (2) | +0.0 (-1.2 to +1.1), 6 / 6 | 2 (9) | 4 |
