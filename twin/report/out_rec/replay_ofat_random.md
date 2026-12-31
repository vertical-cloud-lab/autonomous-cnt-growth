Rules that spend no runs, replayed on one factor at a time and random search (year one; `rec/replay.py`, only `sp_lead` among the slow rules, every 28 days).

### `ofat` (16 seeds, its own logs from this runner)

Best recipe tested (true height, which no rule sees): median 86.5 %, 2 of 16 seeds within 5 %.

| Rule | Recommended recipe at year one, median (IQR) | Within 5 % at year one (ever by then) | Paired change vs the default, points (95 % interval), seeds better / worse | Changes in the last quarter, median (of decisions) | Repeats behind the pick, median |
|---|---|---|---|---|---|
| highest sparse-GP mean (the default) (`mean`) | 86.1 % (84.2 to 87.6) | 1 of 16 (2) |  | 4.5 (100) | 2 |
| highest sparse-GP lower bound, mean - 1 sd (`lcb1`) | 86.1 % (84.2 to 87.6) | 1 of 16 (2) | +0.0 (+0.0 to +0.1), 1 / 0 | 5 (100) | 2 |
| highest sparse-GP lower bound, mean - 2 sd (`lcb2`) | 86.1 % (84.6 to 87.6) | 1 of 16 (2) | +0.1 (+0.0 to +0.3), 3 / 0 | 3.5 (100) | 2 |
| corrected mean (own repeats, model noise) (`corr`) | 86.1 % (84.2 to 87.9) | 1 of 16 (2) | +0.1 (+0.0 to +0.2), 1 / 0 | 3 (100) | 2 |
| corrected mean - 1 sd (model noise) (`corr_lcb1`) | 86.1 % (84.3 to 87.9) | 1 of 16 (2) | +0.1 (+0.0 to +0.3), 3 / 0 | 4.5 (100) | 2 |
| corrected mean - 2 sd (model noise) (`corr_lcb2`) | 86.1 % (84.6 to 87.6) | 1 of 16 (2) | +0.1 (+0.0 to +0.3), 3 / 0 | 5 (100) | 2 |
| corrected mean among recipes read at least twice (`corr_min2`) | 86.1 % (84.2 to 87.9) | 1 of 16 (2) | +0.1 (+0.0 to +0.2), 1 / 0 | 3 (100) | 2 |
| corrected mean among recipes read at least 3 times (`corr_min3`) | 85.9 % (84.1 to 86.8) | 1 of 16 (2) | -0.7 (-1.9 to +0.2), 6 / 10 | 3.5 (100) | 4 |
| tallest single reading (`meas_max`) | 83.9 % (81.3 to 84.2) | 2 of 16 (2) | -2.6 (-3.8 to -1.4), 2 / 14 | 0 (100) | 4 |
| corrected mean (pooled noise) (`corrP`) | 86.1 % (84.2 to 87.9) | 1 of 16 (2) | +0.1 (+0.0 to +0.2), 1 / 0 | 5 (100) | 2 |
| corrected mean - 1 sd (pooled noise) (`corrP_lcb1`) | 86.1 % (84.2 to 87.9) | 1 of 16 (2) | +0.1 (+0.0 to +0.3), 2 / 0 | 6 (100) | 2 |
| corrected mean - 2 sd (pooled noise) (`corrP_lcb2`) | 86.1 % (84.6 to 87.6) | 1 of 16 (2) | +0.1 (+0.0 to +0.3), 3 / 0 | 5 (100) | 2 |
| sparse GP refitted with 64 inducing points at the leaders (`sp_lead`) | 85.8 % (84.2 to 87.6) | 1 of 16 (2) | -0.0 (-0.1 to +0.0), 0 / 1 | 1 (4) | 2 |

### `random` (16 seeds, its own logs from this runner)

Best recipe tested (true height, which no rule sees): median 64.4 %, 0 of 16 seeds within 5 %.

| Rule | Recommended recipe at year one, median (IQR) | Within 5 % at year one (ever by then) | Paired change vs the default, points (95 % interval), seeds better / worse | Changes in the last quarter, median (of decisions) | Repeats behind the pick, median |
|---|---|---|---|---|---|
| highest sparse-GP mean (the default) (`mean`) | 52.7 % (49.1 to 59.7) | 0 of 16 (0) |  | 1 (12) | 1 |
| highest sparse-GP lower bound, mean - 1 sd (`lcb1`) | 51.8 % (41.6 to 55.4) | 0 of 16 (0) | -3.8 (-8.6 to +0.3), 2 / 4 | 1 (12) | 1 |
| highest sparse-GP lower bound, mean - 2 sd (`lcb2`) | 45.2 % (42.1 to 55.4) | 0 of 16 (0) | -5.6 (-10.6 to -1.3), 2 / 7 | 2 (12) | 1 |
| corrected mean (own repeats, model noise) (`corr`) | 57.8 % (54.5 to 64.5) | 0 of 16 (0) | +5.6 (+1.5 to +10.9), 6 / 0 | 0.5 (12) | 1 |
| corrected mean - 1 sd (model noise) (`corr_lcb1`) | 57.8 % (55.0 to 64.5) | 0 of 16 (0) | +5.9 (+1.9 to +11.1), 7 / 0 | 1 (12) | 1 |
| corrected mean - 2 sd (model noise) (`corr_lcb2`) | 56.0 % (52.3 to 65.8) | 0 of 16 (0) | +3.2 (-1.7 to +9.5), 5 / 3 | 1 (12) | 1 |
| corrected mean among recipes read at least twice (`corr_min2`) | 57.8 % (55.0 to 64.5) | 0 of 16 (0) | +5.9 (+1.9 to +11.1), 7 / 0 | 1 (12) | 1 |
| corrected mean among recipes read at least 3 times (`corr_min3`) | 57.8 % (55.0 to 64.5) | 0 of 16 (0) | +5.9 (+1.9 to +11.1), 7 / 0 | 1 (12) | 1 |
| tallest single reading (`meas_max`) | 60.8 % (54.4 to 67.7) | 0 of 16 (0) | +6.5 (+1.1 to +12.6), 9 / 4 | 0 (12) | 1 |
| corrected mean (pooled noise) (`corrP`) | 57.8 % (54.5 to 64.5) | 0 of 16 (0) | +5.6 (+1.5 to +10.9), 6 / 0 | 0.5 (12) | 1 |
| corrected mean - 1 sd (pooled noise) (`corrP_lcb1`) | 57.8 % (55.0 to 64.5) | 0 of 16 (0) | +5.9 (+1.9 to +11.1), 7 / 0 | 1 (12) | 1 |
| corrected mean - 2 sd (pooled noise) (`corrP_lcb2`) | 56.0 % (52.3 to 65.8) | 0 of 16 (0) | +3.2 (-1.7 to +9.5), 5 / 3 | 1 (12) | 1 |
| sparse GP refitted with 64 inducing points at the leaders (`sp_lead`) | 50.2 % (43.9 to 65.8) | 0 of 16 (0) | -1.1 (-6.9 to +5.0), 5 / 7 | 1 (4) | 1 |
