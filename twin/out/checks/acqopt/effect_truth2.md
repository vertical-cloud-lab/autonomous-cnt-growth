### What the acquisition search changed: truth2, 140 runs, paired by seed

New minus old at the last checkpoint, on each arm's seeds ("Seeds better" counts them). The interval is a bootstrap 95 % interval of the mean change over seeds; p is the Wilcoxon signed-rank test. The rankings below use the 12 seeds every arm has.

| Arm | Height, % of the tallest: old → new (median) | Mean change [95 % interval] | Seeds better | p | Model error: old → new | Mean change [95 % interval] | Seeds better | p | Policy CPU s, old → new |
|---|---|---|---|---|---|---|---|---|---|
| qNIPV, then qLogNEI | 71 → 77 | +6.0 [-2.3, 15.1] | 8 of 12 | 0.233 | 0.90 → 0.94 | +0.04 [-0.04, 0.12] | 5 of 12 | 0.339 | 519 → 565 |
| qLogNEI | 75 → 80 | +3.1 [-4.6, 10.7] | 8 of 12 | 0.380 | 1.37 → 1.43 | +0.09 [-0.09, 0.26] | 6 of 12 | 0.380 | 452 → 518 |
| qNIPV | 18 → 15 | -4.1 [-9.3, 1.3] | 4 of 12 | 0.233 | 0.68 → 0.68 | -0.02 [-0.05, 0.01] | 7 of 12 | 0.233 | 127 → 192 |
| UCB | 68 → 72 | +3.6 [-3.1, 9.2] | 9 of 12 | 0.204 | 0.95 → 1.03 | +0.10 [0.04, 0.17] | 2 of 12 | 0.021 | 341 → 471 |

**Platform check** (the same old code and seeds: committed rows against this runner's reruns):

| Arm | Height: committed → rerun (median) | Mean seed-by-seed difference | Error: committed → rerun | Mean difference |
|---|---|---|---|---|
| qNIPV, then qLogNEI | 67 → 71 | 14.0 points | 0.87 → 0.90 | 0.12 |
| qLogNEI | 74 → 75 | 10.8 points | 1.24 → 1.37 | 0.19 |
| qNIPV | 18 → 18 | 7.7 points | 0.68 → 0.68 | 0.04 |
| UCB | 64 → 68 | 9.5 points | 0.87 → 0.95 | 0.10 |

**Rankings** (median over seeds; non-BO arms use the same rows in both):

| | Old code | New code |
|---|---|---|
| By height | qLogNEI, qNIPV, then qLogNEI, UCB, conventional lab, qNIPV, Sobol design, random | qLogNEI, qNIPV, then qLogNEI, UCB, conventional lab, Sobol design, random, qNIPV |
| By model error | random, qNIPV, Sobol design, qNIPV, then qLogNEI, UCB, qLogNEI, conventional lab | random, qNIPV, Sobol design, qNIPV, then qLogNEI, UCB, qLogNEI, conventional lab |
| Closest to both bests | qNIPV, then qLogNEI | qNIPV, then qLogNEI |

Seeds resampled 4000 times (one resample for every arm):

| | Old code | New code |
|---|---|---|
| Leads on height | qLogNEI 66%; qNIPV, then qLogNEI 34%; UCB 0% | qLogNEI 72%; qNIPV, then qLogNEI 26%; UCB 2% |
| Leads on model error | random 47%; qNIPV 46%; Sobol design 6% | qNIPV 46%; random 40%; Sobol design 14% |
| Closest to both bests | qNIPV, then qLogNEI 71%; UCB 29% | qNIPV, then qLogNEI 76%; UCB 24% |

Kendall's tau between the old and new orders: 0.81 by height, 1.00 by model error; the whole height order is the same in 14% of resamples.
