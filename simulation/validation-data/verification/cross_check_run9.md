# Cross-check: Run 10 and Run 9 digitized the same figures independently

Written by `cross_check_run9.py`. Run 9's files are in `simulation/mesoscale/data/growth_curves/`;
Run 10's are in `simulation/validation-data/growth/`. The two were made separately, with different
scripts and point-finding methods, from the same open copies of the papers.

| Comparison | Pairs | Mean difference (Run 10 - Run 9) | Largest difference | Median relative difference | Within 1 / 2 combined uncertainties |
|---|---|---|---|---|---|
| Li 2016 Fig. 3a main: height | 6 | -0.13 um | 0.38 um | 0.0 % | 100 % / 100 % |
| Li 2016 Fig. 3a inset: height | 6 | +0.0317 um | 0.07 um | 2.2 % | 100 % / 100 % |
| Li 2016 Fig. 8b: height | 21 | +0.492 um | 3.81 um | 0.1 % | 100 % / 100 % |
| Li 2016 Fig. 8d: density | 22 | +0.00727 ug/mm3 | 0.14 ug/mm3 | 0.1 % | 100 % / 100 % |
| Meshot 2020 Fig. 6b: height | 98 | -0.395 um | 5.3 um | 0.2 % | 100 % / 100 % |

Combined uncertainty: the two files' stated reading uncertainties added in quadrature (for Li 2016
Fig. 8, Run 10's larger value for overlapping markers is used throughout).

Largest differences:

- Li 2016 Fig. 3a main: height, largest: main at t = 30.02 min: Run 10 1934, Run 9 1934 um (difference -0.38, combined uncertainty 8.7)
- Li 2016 Fig. 3a main: height, largest: main at t = 9.987 min: Run 10 1030, Run 9 1030 um (difference -0.33, combined uncertainty 8.7)
- Li 2016 Fig. 3a main: height, largest: main at t = 19.987 min: Run 10 1773, Run 9 1773 um (difference -0.3, combined uncertainty 8.7)
- Li 2016 Fig. 3a inset: height, largest: inset at t = 0.2492 min: Run 10 0.73, Run 9 0.66 um (difference +0.07, combined uncertainty 0.29)
- Li 2016 Fig. 3a inset: height, largest: inset at t = 0.3328 min: Run 10 1.34, Run 9 1.29 um (difference +0.05, combined uncertainty 0.29)
- Li 2016 Fig. 3a inset: height, largest: inset at t = 0.1675 min: Run 10 0.08, Run 9 0.03 um (difference +0.05, combined uncertainty 0.29)
- Li 2016 Fig. 8b: height, largest: 120 ppm at t = 19.99 min: Run 10 1355, Run 9 1359 um (difference -3.81, combined uncertainty 14.4)
- Li 2016 Fig. 8b: height, largest: 450 ppm at t = 5.02 min: Run 10 409, Run 9 406.1 um (difference +2.91, combined uncertainty 14.4)
- Li 2016 Fig. 8b: height, largest: 15 ppm at t = 2.98 min: Run 10 62, Run 9 59.1 um (difference +2.9, combined uncertainty 14.4)
- Li 2016 Fig. 8d: density, largest: 120 ppm at t = 10 min: Run 10 25.9, Run 9 26.04 ug/mm3 (difference -0.14, combined uncertainty 0.7)
- Li 2016 Fig. 8d: density, largest: 450 ppm at t = 2.99 min: Run 10 66.1, Run 9 66.02 ug/mm3 (difference +0.08, combined uncertainty 0.7)
- Li 2016 Fig. 8d: density, largest: 15 ppm at t = 2.98 min: Run 10 62.2, Run 9 62.13 ug/mm3 (difference +0.07, combined uncertainty 0.7)
- Meshot 2020 Fig. 6b: height, largest: Fe at t = 15 min: Run 10 167, Run 9 161.7 um (difference +5.3, combined uncertainty 14.9)
- Meshot 2020 Fig. 6b: height, largest: Fe/Mo at t = 195 min: Run 10 699, Run 9 693.8 um (difference +5.25, combined uncertainty 14.9)
- Meshot 2020 Fig. 6b: height, largest: Fe at t = 155 min: Run 10 1195, Run 9 1200 um (difference -4.6, combined uncertainty 14.9)

## Forest mechanics values both runs transcribed

Run 9's `simulation/mesoscale/data/forest_modulus_literature.csv` against Run 10's
`forest-mechanics/forest_mechanics_compiled.csv`, for the rows taken from the same papers:

| Run 9 row | Modulus, MPa (Run 10 / Run 9) | Stress, MPa (Run 10 / Run 9) | Recovery, % (Run 10 / Run 9) |
|---|---|---|---|
| poelma2014_uncoated | 200 / 200 | 0.85 / 0.85 | 2 / 2 |
| abadi2012_LPCVD_70um | 91 /  | 1.3 / 1.3 | 13 /  |
| abadi2013_Al-coated_edge | 75 / 75 | 0.885 / 0.885 | 30 / 30 |
| pathak2013_interior_pillars | 9.11 / 9.11 | 0.225 / 0.15-0.3 | 57.9 / 65.6 |
| pathak2013_edge_pillars | 20 / 20-31 |  /  | 39.8 / 63.4 |

Every modulus and stress agrees (Run 9 gives Pathak 2013's plateau stress as the reported range
0.15-0.3 MPa; Run 10 gives its midpoint, 0.225, with the range in the definition). The Pathak 2013
recovery values differ because the source gives two per pillar type (SI Fig. S8b table: 65.6 and
63.4 % after unloading from the plateau, 57.9 and 39.8 % after densification). Run 9 took the
plateau values; Run 10's `recovery_fraction` holds the post-densification values, and its notes
give both. Neither is an error, but a user comparing the two files should know which is which.
