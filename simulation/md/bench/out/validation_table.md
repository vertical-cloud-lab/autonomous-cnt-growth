| Quantity | Unit | Reference | Islam 2016 (C/H/Fe) | Shin 2015 (C/H/O/Fe/S/Cr) | Aryanpour 2010 (LAMMPS Fe_O_C_H) |
|---|---|---|---|---|---|
| bcc Fe lattice constant | Å | 2.855 (expt, 0 K); 2.83-2.85 (DFT) | 2.85 | 2.84 | 2.84 |
| bcc Fe cohesive energy | eV/atom | 4.28 (expt) | 4.34 | 4.43 | 4.49 |
| bcc Fe bulk modulus | GPa | 170 (expt); 182-200 (DFT) | 147 | 163 | 167 |
| fcc minus bcc energy | eV/atom | 0.158 (DFT, Zou 2012 training) | 0.111 | 0.137 | 0.145 |
| Fe vacancy formation | eV | 2.0-2.2 (DFT); 1.6-2.2 (expt) | 2.51 | 2.77 | 2.88 |
| Fe(100) surface energy | J/m² | 2.54 (DFT PBE) | 2.32 | 2.57 | 2.67 |
| Fe(110) surface energy | J/m² | 2.50 (DFT PBE) | 2.19 | 2.42 | 2.52 |
| graphite cohesive energy | eV/atom | 7.37 (expt) | 7.5 | 8.64 | 8.64 |
| diamond minus graphite | eV/atom | 0.02 (expt) | 0.0276 | 0.0467 | 0.0467 |
| C2H4 + H2 -> C2H6 | eV | -1.41 (expt, 298 K enthalpies) | -1.41 | -1.22 | -1.22 |
| C2H4 -> C2H2 + H2 | eV | +1.81 (expt, 298 K enthalpies) | 1.92 | 1.95 | 1.95 |
| 2 CH4 -> C2H4 + 2 H2 | eV | +2.10 (expt, 298 K enthalpies) | 1.65 | 1.66 | 1.66 |
| C in bcc Fe, solution energy vs graphite (relaxed site) | eV | 0.58-0.74 (DFT); 0.60-0.78 (expt) | 0.615 | 1.34 | 8.62 |
| C in bcc Fe, migration barrier | eV | 0.86 (DFT); 0.87 (expt) | 0.394 | 0.0356 | 3.08e-08 |
| Fe3C formation vs bcc Fe + graphite | eV/atom | +0.01 (DFT); +0.05 (expt) | -0.116 | -0.0357 | -0.205 |
| H in bcc Fe, tetrahedral, vs ½ H2 | eV | 0.22-0.24 (DFT, no ZPE) | 0.453 | 0.34 | 2.93 |
| C on Fe(110) vs C atom | eV | -7.60 (PW91); -6.99 (RPBE) | -7.67 | -8.03 | -7.59 |
| C on Fe(100) hollow vs C atom | eV | -7.1 (RPBE) | -8.01 | -8.44 | -8.24 |
| H on Fe(110) vs H atom | eV | -3.02 (PW91); -2.88 (expt) | -2.85 | -2.94 | -2.8 |
| C2H4 on Fe55 (flat, best site) | eV | -1.72 (C09-vdW-DF) | -2.12 | -1.26 | n/a |
| C2H2 on Fe55 (flat, best site) | eV | -3.58 (C09-vdW-DF) | n/a | -2.75 | n/a |

Reproduction check: the same Islam 2016 parameters run in LAMMPS by a third party (Mun et al. 2021, arXiv:2109.01712, Tables 4, 8 and 10):

| Quantity | Mun et al. 2021, ReaxFF column | This run | Difference |
|---|---|---|---|
| bcc Fe lattice constant (Å) | 2.85 | 2.85 | -0.0 % |
| bcc Fe cohesive energy (eV/atom) | 4.345 | 4.34 | -0.0 % |
| bcc Fe bulk modulus (GPa) | 156.3 | 147 | -5.8 % |
| Fe vacancy formation (eV) | 2.52 | 2.51 | -0.6 % |
| H in bcc Fe, dilute heat of solution (eV) | 0.44 | 0.453 | +3.0 % |

The bulk modulus here is from an energy-volume fit; Mun et al. used elastic constants. Their Table 8 also lists the C dilute heat of solution (ReaxFF 1.05 eV against their reference 1.1 eV) with a reference state the table does not state, so it is not compared here.

Zou et al. 2012 test cases with Islam 2016 (published values: Zou 2012 ReaxFF; DFT or expt):

| Quantity | Zou 2012 ReaxFF | DFT or expt | Islam 2016 |
|---|---|---|---|
| fcc minus bcc (kcal/mol) | 3.17 | 3.64 | 2.57 |
| Surface energy ratio (100)/(110), per surface atom | 1.456 | 1.470 | 1.486 |
| Fe3C heat of formation (kcal/mol per Fe3C) | +5.94 | +4.14 (QM), +4.37 (expt) | -10.66 (relaxed cell), -8.24 (measured cell) |
| H2 dissociation on Fe(100), reaction energy (kcal/mol) | -16.99 | about -15 | -17.67 |
| H2 dissociation on Fe(100), barrier along the restrained path, from the first point (kcal/mol) | 4.06 | 3.87 | 3.65 at H-H 2.10 Å; with the point at 1.05 Å, which sits 4.9 kcal/mol above both neighbors: 5.49; the highest point is -2.74 kcal/mol relative to gas H2 |

H binding by site and coverage (Zou 2012, Fig. 4; vs ½ H2, eV):

| Surface | Site | Coverage | QM | Zou 2012 ReaxFF | Islam 2016 |
|---|---|---|---|---|---|
| (100) | Top | 11% | 0.198 | 0.601 | 0.507 |
| (100) | Bridge | 11% | -0.338 | -0.09 | -0.331 |
| (100) | Hollow | 11% | -0.379 | -0.352 | -0.360 |
| (100) | Top | 25% | 0.232 | 0.607 | 0.516 |
| (100) | Bridge | 25% | -0.318 | -0.285 | -0.327 |
| (100) | Hollow | 25% | -0.379 | -0.352 | -0.349 |
| (100) | Bridge | 100% | -0.238 | -0.218 | -0.290 |
| (100) | Hollow | 100% | -0.399 | -0.452 | -0.076 |
| (110) | Top | 25% | 0.01 | 0.769 | 0.623 |
| (110) | Short bridge | 25% | -0.514 | -0.116 | -0.221 |
| (110) | Long bridge | 25% | -0.66 | -0.466 | -0.093 |
| (110) | 3-fold | 25% | -0.709 | -0.466 | -0.490 |

Mean absolute difference from QM: 0.23 eV (0.17 eV without top sites); from Zou 2012 ReaxFF: 0.13 eV.

C hop in bcc Fe (Islam 2016). The symmetric octahedral site is not a minimum: C relaxes 0.29 Å off center.
- Relative to the off-center minimum (4x4x4 cell): symmetric octahedral site +0.36 eV, relaxed tetrahedral site (the saddle in DFT) +0.39 eV, highest point of the pinned octahedral-tetrahedral line +0.59 eV. The 5x5x5 cell moves the line's points by at most 0.01 eV.
- Straight-line drag between two neighboring off-center minima (4x4x4 cell, 13 points, hop 0.93 Å): highest point 0.47 eV (upper bound on the hop barrier).
- An ASE climbing-image NEB through LAMMPSlib (neb_c_bcc.py) did not converge: its images left the path, so it gives no barrier (out/islam2016_neb_not_converged.json).
