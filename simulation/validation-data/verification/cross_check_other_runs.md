# Cross-check: Runs 10, 9 and 3 digitized the same figures independently

Written by `cross_check_other_runs.py`. Run 9's files are in `simulation/mesoscale/data/growth_curves/`;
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

## Run 3's digitizations of the same gas-chemistry figures

Run 3 (`simulation/gas-chemistry/literature/validation_data/`, files ending `-pi.csv`) digitized
Meshot 2009 Fig. 8 and Norinaga 2008 Figs. 2 and 5 separately. Same columns as above; for
Meshot 2009, Run 10's panel (a) rate is used where it exists, otherwise its panel (d) rate.

| Comparison | Pairs | Mean difference (Run 10 - Run 3) | Largest difference | Median relative difference | Within 1 / 2 combined uncertainties |
|---|---|---|---|---|---|
| Meshot 2009 Fig. 8: growth rate | 25 | -0.0209 um/s | 0.19 um/s | 2.5 % | 92 % / 100 % |
| Meshot 2009 Fig. 8: terminal height | 26 | -0.00346 mm | 0.04 mm | 0.5 % | 100 % / 100 % |
| Meshot 2009 Fig. 8: lifetime | 22 | +0.00909 min | 0.5 min | 1.2 % | 95 % / 100 % |
| Norinaga 2008 Fig. 2: wall temperature | 109 | +0.413 K | 38 K | 0.4 % | 95 % / 100 % |
| Norinaga 2008 Fig. 5: mole fraction | 42 | -0.000165  | 0.011  | 0.8 % | 100 % / 100 % |

Largest differences:

- Meshot 2009 Fig. 8: growth rate, largest: Ts/Tp 775/1070 C: Run 10 3.38, Run 3 3.57 um/s (difference -0.19, combined uncertainty 0.17)
- Meshot 2009 Fig. 8: growth rate, largest: Ts/Tp 825/980 C: Run 10 3.226, Run 3 3.4 um/s (difference -0.174, combined uncertainty 0.179)
- Meshot 2009 Fig. 8: growth rate, largest: Ts/Tp 775/980 C: Run 10 1.59, Run 3 1.76 um/s (difference -0.17, combined uncertainty 0.17)
- Meshot 2009 Fig. 8: terminal height, largest: Ts/Tp 775/1020 C: Run 10 1.05, Run 3 1.09 mm (difference -0.04, combined uncertainty 0.0424)
- Meshot 2009 Fig. 8: terminal height, largest: Ts/Tp 875/980 C: Run 10 3.33, Run 3 3.3 mm (difference +0.03, combined uncertainty 0.0424)
- Meshot 2009 Fig. 8: terminal height, largest: Ts/Tp 725/1000 C: Run 10 1.37, Run 3 1.34 mm (difference +0.03, combined uncertainty 0.0424)
- Meshot 2009 Fig. 8: lifetime, largest: Ts/Tp 775/1020 C: Run 10 5.6, Run 3 6.1 min (difference -0.5, combined uncertainty 0.424)
- Meshot 2009 Fig. 8: lifetime, largest: Ts/Tp 825/980 C: Run 10 16.4, Run 3 16.1 min (difference +0.3, combined uncertainty 0.424)
- Meshot 2009 Fig. 8: lifetime, largest: Ts/Tp 725/900 C: Run 10 8.9, Run 3 8.7 min (difference +0.2, combined uncertainty 0.424)
- Norinaga 2008 Fig. 2: wall temperature, largest: 1373 K series, z = 0.399 m: Run 10 535, Run 3 573 K (difference -38, combined uncertainty 25)
- Norinaga 2008 Fig. 2: wall temperature, largest: 1373 K series, z = 0.3579 m: Run 10 862, Run 3 886 K (difference -24, combined uncertainty 25)
- Norinaga 2008 Fig. 2: wall temperature, largest: 1373 K series, z = 0.0421 m: Run 10 618, Run 3 637 K (difference -19, combined uncertainty 25)
- Norinaga 2008 Fig. 5: mole fraction, largest: C2H4 at 1123 K: Run 10 0.848, Run 3 0.859 (difference -0.011, combined uncertainty 0.0462)
- Norinaga 2008 Fig. 5: mole fraction, largest: C2H4 at 1073 K: Run 10 0.962, Run 3 0.953 (difference +0.009, combined uncertainty 0.107)
- Norinaga 2008 Fig. 5: mole fraction, largest: C2H4 at 1223 K: Run 10 0.446, Run 3 0.455 (difference -0.009, combined uncertainty 0.0244)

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
Run 6's `simulation/forest-mechanics/literature/calibration-data.csv` (rows Pathak2013density) gives
the same Pathak 2013 numbers: 9.11 MPa (6.4-11.8), 20 rising to 31 MPa, 0.15-0.3 MPa, and recovery
63.4 / 39.8 % (edge) and 65.6 / 57.9 % (interior), before / after densification.

## Run 7's transcription of the same kinetics table

Run 7's `simulation/infiltration/literature/data-extract.csv` (source_key Li2008) gives Li et al. 2008
Table 1 as A = 72.4, 13.5 and 4.71e5 m/s, EA = 155.0, 126.0 and 217.0 kJ/mol, k(1368 K) = 8.74e-5,
2.09e-4 and 2.44e-3 m/s and inhibition constants 1.104, 3.269 and 0.5887 for C2H4, C2H2 and C6H6:
identical to `infiltration/pyc_deposition_rate_ethylene_compiled.csv` (Run 7 cites the accepted
manuscript's p. 18, Run 10 the published layout's p. 1099).

## Run 8's ReaxFF reference values from Zou et al. 2012

Run 8's `simulation/md/literature/reference_values.csv` quotes six ReaxFF-against-DFT comparisons
from Zou, van Duin and Sorescu 2012 (Top. Catal. 55, 391; doi 10.1007/s11244-012-9796-0), read
separately from Run 10's `md-mesoscale/zou2012_reaxff_fech_scalars.csv`. The numbers in each pair
(DFT or experiment, and the ReaxFF value, as sets):

- Fe3C heat of formation from the Zou 2012 ReaxFF set (Run 8: kcal/mol): Run 8 [5.94], Run 10 [5.94]: same
- H2 dissociation barrier on Fe(100) (Run 8: kcal/mol): Run 8 [3.87, 4.06], Run 10 [3.87, 4.06]: same
- H2 dissociative chemisorption reaction energy (Run 8: kcal/mol): Run 8 [-16.99, -15.0], Run 10 [-16.99, -15.0]: same
- bcc Fe lattice constant (Run 8: angstrom): Run 8 [2.83, 2.84, 2.86], Run 10 [2.83, 2.84, 2.86]: same
- bcc Fe surface energy (Run 8: kcal/mol): Run 8 [9.78, 9.96, 14.38, 14.5], Run 10 [9.78, 9.96, 14.38, 14.5]: same
- fcc - bcc energy difference (Run 8: kcal/mol): Run 8 [3.17, 3.64], Run 10 [3.17, 3.64]: same

## Run 2's digitization of the MTI furnace profile

Run 2 (`simulation/cfd/literature/mti_profile_digitized.csv`) digitized MTI's temperature-distribution
chart for the OTF-1200X-S separately from Run 10's `furnace/mti_otf1200xs_temperature_profile.csv`. Run 2
gives x from the center in mm, which is (chart cm - 10.5) x 10; Run 10's traced curve is interpolated
to Run 2's positions, and the printed labels are compared directly. Run 2 calls the lower curve 450 C,
Run 10 about 445 C (the chart does not state its set points).

| Comparison | Pairs | Mean difference (Run 10 - Run 2) | Largest difference | Median relative difference | Within 1 / 2 combined uncertainties |
|---|---|---|---|---|---|
| MTI chart, printed labels (both set points) | 10 | +0 C | 0 C | 0.0 % | 100 % / 100 % |
| MTI chart, traced curve (both set points) | 30 | +0.213 C | 1.2 C | 0.0 % | 100 % / 100 % |

- MTI chart, traced curve (both set points), largest: 450 C trace at position = 2 cm: Run 10 429.5, Run 2 428.3 C (difference +1.2, combined uncertainty 2.5)
- MTI chart, traced curve (both set points), largest: 600 C trace at position = 1 cm: Run 10 575.2, Run 2 574.1 C (difference +1.1, combined uncertainty 2.5)
- MTI chart, traced curve (both set points), largest: 600 C trace at position = 19 cm: Run 10 580.6, Run 2 579.6 C (difference +1, combined uncertainty 2.5)

## Run 4's vibration criteria from Amick et al. 2005

Run 4's `simulation/structural/literature/criteria_A.json` (entries with source key
`amick2005evolving`) against Run 10's `vibration/amick2005_vibration_criteria.csv`:

18 of 18 values identical.

| Criterion | Run 4 | Run 10 |
|---|---|---|
| VC-A velocity, um/s (Table 1) | 50 | 50 |
| VC-A velocity, uin/s | 2000 | 2000 |
| VC-B velocity, um/s (Table 1) | 25 | 25 |
| VC-B velocity, uin/s | 1000 | 1000 |
| VC-C velocity, um/s (Table 1) | 12.5 | 12.5 |
| VC-C velocity, uin/s | 500 | 500 |
| VC-D velocity, um/s (Table 1) | 6.25 | 6.25 |
| VC-D velocity, uin/s | 250 | 250 |
| VC-E velocity, um/s (Table 1) | 3.1 | 3.1 |
| VC-E velocity, uin/s | 125 | 125 |
| VC-F velocity, um/s (Table 1) | 1.6 | 1.6 |
| VC-F velocity, uin/s | 62.5 | 62.5 |
| VC-G velocity, um/s (Table 1) | 0.78 | 0.78 |
| VC-G velocity, uin/s | 31.3 | 31.3 |
| VC-A acceleration 4-8 Hz, micro-g | 260 | 260 |
| VC-B acceleration 4-8 Hz, micro-g | 130 | 130 |
| NIST-A displacement 1-20 Hz, nm | 25 | 25 |
| NIST-A velocity 20-100 Hz, um/s | 3.1 | 3.1 |

## Run 5's heater and furnace ratings

Run 5's `simulation/power-utilities/model/stage_heater.py` (`VENDOR`, from HeatWave drawing 102746
rev A1, note 1) and `data/devices.csv` (furnace nameplate) against Run 10's
`thermal/part_ratings_compiled.csv`:

10 of 10 values identical.

| Quantity | Run 5 | Run 10 |
|---|---|---|
| HeatWave 102746 at 800 C, voltage (V) | 6 | 6 |
| HeatWave 102746 at 800 C, current (A) | 8.3 | 8.3 |
| HeatWave 102746 at 800 C, power (W) | 49.8 | 49.8 |
| HeatWave 102746 at 1000 C, voltage (V) | 7.2 | 7.2 |
| HeatWave 102746 at 1000 C, current (A) | 8.9 | 8.9 |
| HeatWave 102746 at 1000 C, power (W) | 64.1 | 64.1 |
| HeatWave 102746 at 1200 C, voltage (V) | 9.3 | 9.3 |
| HeatWave 102746 at 1200 C, current (A) | 9.5 | 9.5 |
| HeatWave 102746 at 1200 C, power (W) | 88.4 | 88.4 |
| MTI OTF-1200X-S rated power (VA against kW) | 1200 | 1200 |
