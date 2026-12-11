# Is the capping precursor a real gas-phase species? (simulation)

Simulation, not a measurement. Gas-phase chemistry of BYU's hot-wall C2H4/H2 furnace computed with CRECK C1-C3 HT (Run 3's choice) and cross-checked with CRECK's soot mechanism, compared with the capping precursor that `calibrate_byu.py` fitted to BYU's beam densities: x_M(900 C) = 7.31e-05 (natural-log SD 0.19), E_M = 389 +/- 33 kJ/mol, reaction probability 0.001 fixed. Produced by `precursor_chem.py`.

## Conclusion

- No species or group matches both the fitted level and the fitted temperature dependence (2 SD) at 1.0, 1.5 or 3.0 s.
- Level within 2 SD (any of the three residences): all radicals, cyclopentadienyl C5H5.
- Apparent E within 2 SD of 389 kJ/mol (any of the three residences): phenyl C6H5.
- Soot mechanism: both within 2 SD: none; E within 2 SD: phenyl C6H5.
- Norinaga-Deutschmann mechanism (built for carbon CVD from C2H4): both within 2 SD: none; E within 2 SD: PAH (2+ rings, C >= 10), phenyl C6H5.

**Plain answer (simulation).** At BYU's conditions the gas-phase chemistry does not produce a species with the fitted precursor's level and temperature dependence. The abundant closed-shell products are 100 to 1000 times the fitted level at 900 C and 1.5 s (acetylene 0.0212, aromatics 0.0455, C4H4 + C4H6 + C3H4 0.0175) and rise far more slowly with temperature than 389 kJ/mol: E = 115 kJ/mol for acetylene, 193 for the aromatics, and -118 for the C4/C3H4 group, which is consumed as temperature rises (the C5 rings and fulvene behave the same way). The soot mechanism, which reproduces Norinaga's benzene better, flattens these further: aromatics 46, PAH with 2+ rings -38 and soot-particle lumps 122 kJ/mol (the BINs at 4.04e-06). The radical pool as a whole sits at the fitted level (6.58e-05, 0.90 times) but falls with temperature (E = -70 +/- 20 kJ/mol): the pool is mostly cyclopentadienyl (5.33e-05), which is consumed as temperature rises; H atoms rise (E = 192) but at 2.12e-07. The only single species with E near 389 kJ/mol is phenyl (371 +/- 12; 279 in the soot mechanism), at 4.03e-08, about 1/1800 of the fitted level. Shortening the effective residence to 0.5 s steepens the aromatics (E = 334) but leaves them 191 times too abundant. The mechanism's errors in the sanity checks (per-species medians up to 0.53 in log10, a factor of 3.4, on Norinaga's products at 900 C) are much smaller than these gaps, and where Norinaga's data test the temperature dependence the mechanism is steeper than measured (C2H2 360 against 235 kJ/mol, C4H4 202 against 30 kJ/mol, C6H6 517 against 116 kJ/mol), so the real species are, if anything, flatter still. The Norinaga-Deutschmann mechanism, the one built for carbon CVD from ethylene (benzene within 0.09 in log10 of Norinaga's measurements, against 0.53 for CRECK), is steeper: aromatics 233, PAH with 2+ rings 291 kJ/mol (321 at 1.0 s, within 2 SD of the fit) and the radical pool 227. But the PAH sit at 23 to 93 times the fitted level (1.0 to 3.0 s) and the radicals at 3.3 times with too flat a rise. So the capping precursor, read literally as a gas-phase species whose mole fraction rises 30-fold from 850 to 950 C at about 7e-5 with the assumed reaction probability, is not chemically plausible on this evidence; the closest candidates are the PAH with two or more rings, which would need a reaction probability lower by the same factor (next paragraph).

**What could carry the 389 kJ/mol instead (refits in alt_precursor.md).** (1) The surface step. The fit fixes the precursor's reaction probability, so its E is all in the gas-phase level. If the capping species were an abundant closed-shell molecule whose uptake is reaction-limited, the deposition rate would go as gamma(T) x(T): the aromatics would need gamma of about 2e-06 at 900 C with an activation energy near 196 kJ/mol, acetylene about 3e-06 and 274 kJ/mol (for comparison, the same fit's C2H4 deposition has Ea = 244 +/- 21 kJ/mol). But a species that reacts 622 times more slowly than the fitted one penetrates about 25 times deeper (the penetration depth goes as gamma^-1/2), so it would infiltrate the beam rather than cap it. Refitting the beams with gamma fixed lower (calibrate_byu.py --gamma) bears this out: 2.5e-5 still fits (RMS 97 against 92 kg/m3) and 5e-6 does not (RMS 158). The PAH with two or more rings in the Norinaga-Deutschmann mechanism are the closest case: gamma of about 2.5e-05 with about 97 kJ/mol in the uptake, so 6 times deeper, inside the range that still fits. Both mechanisms rise more steeply with temperature than Norinaga 2008's measured benzene (sanity check 3), so the real PAH may be flatter, which would leave more of the 389 kJ/mol to the uptake. (2) A temperature-dependent step that the lumped precursor absorbs, for example the closure porosity, which the fit holds at 0.05 for every temperature.

**Consequences for params.x_matured (linear in residence and in x_C2H4).** No real candidate scales that way: between 1 and 3 s the aromatics grow as t^0.72, acetylene as t^-0.19 and the radical pool as t^-0.74; with H2 dilution the aromatics go as x_C2H4^1.77 and acetylene as x_C2H4^0.64. In REQ-312's H2-free Ar recipe at 900 C and 1.5 s the aromatics are 0.777 times and acetylene 1.09 times their BYU-recipe levels, against 0.94 from x_C2H4 alone.

## Setup and assumptions

| Item | Value | Source |
|---|---|---|
| Reactor model | isothermal, isobaric plug flow: a gas parcel at the hot-zone temperature for 1.0, 1.5 or 3.0 s (Cantera IdealGasConstPressureMoleReactor, energy off) | assumption; the bracket stands in for the unknown wall profile and gas-heating length |
| Furnace | 24 mm i.d. quartz tube, hot zone about 30 cm, sample at its center | params.MATURED (simulation/infiltration/params.py) |
| Residence before the sample | about 1.5 s; for reference, 15 cm at 900 C and 649 sccm gives 1.24 s with sccm at 0 C and 1 atm, 1.35 s at 25 C and 1 atm | params.MATURED; this script's arithmetic (86 kPa, plug flow) |
| Temperatures | 800 to 950 C in 25 C steps; Arrhenius fits over 850 to 950 C (5 points) | BYU plateau data at 850, 900, 950 C (calibrate_byu.py) |
| Pressure | 86 kPa | standard atmosphere at Provo's 1390 m (calibrate_byu.py P_PROVO; theses say atmospheric) |
| Feed, BYU recipe | H2 311 + C2H4 338 sccm, x_C2H4 = 0.521 | Sypherd 2019 Table 2.1 via calibrate_byu.py |
| H2 dilutions | H2 396.5 and 492.4 sccm with 338 sccm C2H4 give x_C2H4 = 0.460 and 0.407 (as calibrate_byu.py computes them) | Snow 2020 via calibrate_byu.py |
| REQ-312 recipe | 199.5 sccm Ar + 189.9 sccm C2H4, no H2 (x_C2H4 = 0.488), same 86 kPa | requirements.yaml REQ-312 (Wood 2011) |
| sccm convention | mole fractions do not depend on it; only the time-to-length conversion does (0 C, as Run 3's pfr.py; 25 C makes residence 9 % longer) | Run 3 pfr.py docstring |
| Mechanism | CRECK C1-C3 HT (2003 release), 114 species, 1999 reactions; fetched and SHA-256-checked by Run 3's mechanisms.py into a cache outside the repo | Ranzi et al., Prog. Energy Combust. Sci. 38, 468 (2012), doi:10.1016/j.pecs.2012.03.004; Ranzi et al., Int. J. Chem. Kinet. 46, 512 (2014), doi:10.1002/kin.20867; C0-C2 core from Metcalfe et al., Int. J. Chem. Kinet. 45, 638 (2013), doi:10.1002/kin.20802 (the repo README's list) |
| Cross-check mechanism | CRECK TOT_HT_SOOT_452_24041 (soot, PAH and BIN lumps); 452 species, 24041 reactions; thermo element counts rewritten as integers, transport file not used | Pejpichestakul et al. 2019, doi:10.1016/j.proci.2018.06.104 (CRECK TOT_HT_SOOT_452_24041; Run 3's mechanisms.md lists it with the CVI-CVD release) |
| Solver | CVODES (Cantera 3.2.0), rtol 1e-9, atol 1e-20, adaptive preconditioner (GMRES) | Run 3 pfr.Model |
| Radicals | C/H species with an odd H count, plus the carbenes CH2, CH2(S), C3H2 and atomic C; BIN species with a J suffix in the soot mechanism | composition |
| Aromatics | non-BIN C/H species with at least 6 C and H/C at most 1.2, without fulvene, linear C6 and polyynes, plus alkylbenzenes; in CRECK C1-C3 HT: C6H6, C6H5, C10H8 (the heaviest species; Run 3's species map notes it stands for heavier PAH) | composition and CRECK names |

## Candidates, CRECK C1-C3 HT, BYU recipe, 1.5 s, 86 kPa

x_fit = the fitted precursor level at 900 C. E = Arrhenius fit of ln x over 850-950 C with its standard error (curvature only, not mechanism error); local E over 850-900 and 900-950 C. z = distance from the fit in combined standard deviations (level: natural log over 0.19; E: over the root sum of squares of 33 and the SE).

| Candidate | x 850 C | x 900 C | x 950 C | x900 / x_fit | E (kJ/mol) | local E 850-900 / 900-950 | z level | z E |
|---|---|---|---|---|---|---|---|---|
| acetylene C2H2 | 0.0105 | 0.0212 | 0.0287 | 290 | 115 +/- 14 | 154 / 72 | +30.5 | -7.6 |
| vinylacetylene C4H4 | 3.99e-03 | 4.98e-03 | 3.20e-03 | 68.1 | -25 +/- 27 | 49 / -106 | +22.7 | -9.7 |
| 1,3-butadiene C4H6 | 0.0177 | 0.0117 | 4.15e-03 | 160 | -166 +/- 27 | -90 / -248 | +27.3 | -13.0 |
| propyne C3H4-P | 5.93e-04 | 6.05e-04 | 5.02e-04 | 8.27 | -21 +/- 9 | 4 / -45 | +11.4 | -11.9 |
| allene C3H4-A | 2.56e-04 | 2.30e-04 | 1.75e-04 | 3.15 | -45 +/- 8 | -23 / -66 | +6.2 | -12.7 |
| diacetylene C4H2 | 9.43e-05 | 2.61e-04 | 3.55e-04 | 3.57 | 151 +/- 26 | 223 / 74 | +6.8 | -5.6 |
| propene C3H6 | 4.31e-03 | 1.62e-03 | 5.52e-04 | 22.1 | -238 +/- 8 | -215 / -257 | +16.7 | -18.2 |
| H atom | 9.39e-08 | 2.12e-07 | 5.05e-07 | 2.90e-03 | 192 +/- 5 | 178 / 207 | -31.5 | -5.8 |
| methyl CH3 | 9.64e-07 | 1.83e-06 | 3.96e-06 | 0.025 | 160 +/- 7 | 140 / 184 | -19.9 | -6.7 |
| vinyl C2H3 | 7.55e-08 | 1.71e-07 | 2.87e-07 | 2.34e-03 | 153 +/- 9 | 179 / 123 | -32.6 | -6.8 |
| propargyl C3H3 | 1.50e-06 | 2.17e-06 | 2.70e-06 | 0.0296 | 65 +/- 5 | 81 / 53 | -18.9 | -9.6 |
| C4H3 | 8.69e-10 | 2.29e-09 | 3.58e-09 | 3.14e-05 | 161 +/- 19 | 213 / 106 | -55.8 | -6.0 |
| C4H5 | 9.56e-08 | 1.29e-07 | 1.01e-07 | 1.76e-03 | 5 +/- 21 | 65 / -59 | -34.1 | -9.7 |
| cyclopentadiene C5H6 | 8.96e-03 | 6.39e-03 | 2.12e-03 | 87.3 | -163 +/- 32 | -74 / -263 | +24.1 | -11.9 |
| cyclopentadienyl C5H5 | 5.28e-05 | 5.33e-05 | 2.64e-05 | 0.729 | -78 +/- 29 | 2 / -168 | -1.7 | -10.6 |
| fulvene | 2.70e-04 | 2.75e-04 | 1.18e-04 | 3.77 | -95 +/- 35 | 4 / -203 | +7.1 | -10.0 |
| benzene C6H6 | 0.0125 | 0.0396 | 0.0749 | 542 | 204 +/- 17 | 253 / 152 | +33.9 | -4.9 |
| phenyl C6H5 | 6.34e-09 | 4.03e-08 | 1.66e-07 | 5.51e-04 | 371 +/- 12 | 405 / 338 | -40.4 | -0.5 |
| naphthalene C10H8 | 2.17e-03 | 5.89e-03 | 4.82e-03 | 80.6 | 94 +/- 45 | 219 / -48 | +23.6 | -5.2 |
| C3H4 (propyne + allene) | 8.49e-04 | 8.35e-04 | 6.77e-04 | 11.4 | -27 +/- 8 | -4 / -50 | +13.1 | -12.1 |
| C4H4 + C4H6 + C3H4 | 0.0225 | 0.0175 | 8.03e-03 | 240 | -118 +/- 22 | -55 / -186 | +29.5 | -12.6 |
| aromatics (benzene and heavier) | 0.0147 | 0.0455 | 0.0797 | 622 | 193 +/- 20 | 248 / 134 | +34.6 | -5.1 |
| PAH (2+ rings, C >= 10) | 2.17e-03 | 5.89e-03 | 4.82e-03 | 80.6 | 94 +/- 45 | 219 / -48 | +23.6 | -5.2 |
| ring species (aromatics, fulvene, C5 rings) | 0.024 | 0.0522 | 0.082 | 714 | 141 +/- 11 | 171 / 107 | +35.4 | -7.1 |
| all radicals | 6.95e-05 | 6.58e-05 | 3.78e-05 | 0.9 | -70 +/- 20 | -12 / -133 | -0.6 | -11.7 |
| everything except C2H4, H2, CH4, C2H6 | 0.0621 | 0.0931 | 0.12 | 1.27e+03 | 75 +/- 5 | 89 / 60 | +38.5 | -9.3 |
| **fitted precursor** | 1.24e-05 | 7.31e-05 | 3.73e-04 | 1 | 389 +/- 33 | | 0 | 0 |

## Residence bracket, fixed-geometry residence, dilution and REQ-312

The 0.5 s columns are an extra, shorter effective residence (a steep wall ramp would shorten the time at the plateau temperature); the match criteria use 1.0 to 3.0 s only. Time exponent: d ln x / d ln t between 1.0 and 3.0 s at 900 C (calibrate_byu/params assume 1). x_C2H4 exponent: slope of ln x against ln x_C2H4 over the five dilutions at 900 C, 1.5 s (params assume 1). Fixed geometry: residence 1.5 s x 1173 K / T, as for fixed flows and hot length. REQ-312 ratio: x in the Ar recipe over x in BYU's recipe, 900 C, 1.5 s (params.x_matured scales by x_C2H4 only: 0.94).

| Candidate | x900 0.5 / 1.0 / 3.0 s | E 0.5 s | E 1.0 s | E 3.0 s | E fixed geometry | time exponent | x_C2H4 exponent | x900 at x_C2H4 0.460 / 0.407 | REQ-312 / BYU | REQ-312 x at 800 C |
|---|---|---|---|---|---|---|---|---|---|---|
| acetylene C2H2 | 0.0195 / 0.0219 / 0.0178 | 204 | 147 | 58 | 116 | -0.19 | 0.64 | 0.0197 / 0.0182 | 1.09 | 2.10e-03 |
| vinylacetylene C4H4 | 5.63e-03 / 5.45e-03 / 3.63e-03 | 99 | 21 | -127 | -21 | -0.37 | 1.36 | 4.22e-03 / 3.56e-03 | 1.35 | 9.47e-04 |
| 1,3-butadiene C4H6 | 0.0196 / 0.0152 / 6.28e-03 | -44 | -120 | -243 | -159 | -0.80 | 1.19 | 0.0101 / 8.74e-03 | 1.45 | 0.0118 |
| propyne C3H4-P | 7.71e-04 / 6.97e-04 / 4.33e-04 | 52 | 3 | -50 | -17 | -0.43 | 1.30 | 5.17e-04 / 4.39e-04 | 1.39 | 3.54e-04 |
| allene C3H4-A | 3.21e-04 / 2.74e-04 / 1.54e-04 | 25 | -22 | -72 | -41 | -0.52 | 1.23 | 1.99e-04 / 1.70e-04 | 1.38 | 2.09e-04 |
| diacetylene C4H2 | 2.64e-04 / 2.80e-04 / 1.99e-04 | 308 | 203 | 49 | 154 | -0.31 | 1.90 | 2.06e-04 / 1.63e-04 | 3.65 | 1.88e-05 |
| propene C3H6 | 2.87e-03 / 2.13e-03 / 9.23e-04 | -156 | -215 | -250 | -233 | -0.76 | 1.50 | 1.35e-03 / 1.12e-03 | 1.26 | 5.50e-03 |
| H atom | 2.25e-07 / 2.13e-07 / 2.20e-07 | 164 | 181 | 209 | 192 | 0.03 | -0.32 | 2.21e-07 / 2.29e-07 | 0.517 | 1.18e-08 |
| methyl CH3 | 1.59e-06 / 1.69e-06 / 2.28e-06 | 132 | 145 | 187 | 158 | 0.27 | 1.02 | 1.61e-06 / 1.42e-06 | 0.858 | 5.96e-07 |
| vinyl C2H3 | 2.00e-07 / 1.83e-07 / 1.45e-07 | 184 | 165 | 123 | 155 | -0.21 | 0.34 | 1.64e-07 / 1.57e-07 | 0.747 | 8.81e-09 |
| propargyl C3H3 | 3.23e-06 / 2.62e-06 / 1.45e-06 | 130 | 86 | 46 | 69 | -0.54 | 1.35 | 1.84e-06 / 1.55e-06 | 1.69 | 7.60e-07 |
| C4H3 | 2.85e-09 / 2.58e-09 / 1.69e-09 | 272 | 198 | 83 | 164 | -0.39 | 1.69 | 1.86e-09 / 1.51e-09 | 2.1 | 1.29e-10 |
| C4H5 | 2.16e-07 / 1.61e-07 / 8.00e-08 | 84 | 34 | -50 | 10 | -0.64 | 0.96 | 1.15e-07 / 1.02e-07 | 1.01 | 1.88e-08 |
| cyclopentadiene C5H6 | 7.99e-03 / 7.87e-03 / 3.17e-03 | 37 | -87 | -296 | -156 | -0.83 | 0.68 | 5.90e-03 / 5.40e-03 | 0.833 | 1.71e-03 |
| cyclopentadienyl C5H5 | 7.08e-05 / 6.60e-05 / 2.73e-05 | 101 | -9 | -201 | -71 | -0.80 | 0.76 | 4.87e-05 / 4.42e-05 | 1.14 | 1.58e-05 |
| fulvene | 4.03e-04 / 3.58e-04 / 1.35e-04 | 110 | -24 | -208 | -88 | -0.89 | 2.01 | 2.16e-04 / 1.68e-04 | 2.34 | 1.61e-04 |
| benzene C6H6 | 0.0126 / 0.0278 / 0.0635 | 330 | 246 | 144 | 195 | 0.75 | 1.66 | 0.0325 / 0.0263 | 0.734 | 6.60e-04 |
| phenyl C6H5 | 1.43e-08 / 2.88e-08 / 6.57e-08 | 475 | 405 | 331 | 363 | 0.75 | 2.20 | 3.07e-08 / 2.34e-08 | 1.45 | 6.81e-10 |
| naphthalene C10H8 | 1.36e-03 / 4.08e-03 / 6.47e-03 | 382 | 206 | -116 | 88 | 0.42 | 2.61 | 4.29e-03 / 3.09e-03 | 1.06 | 8.33e-05 |
| C3H4 (propyne + allene) | 1.09e-03 / 9.71e-04 / 5.87e-04 | 44 | -4 | -56 | -24 | -0.46 | 1.28 | 7.16e-04 / 6.10e-04 | 1.39 | 5.63e-04 |
| C4H4 + C4H6 + C3H4 | 0.0263 / 0.0216 / 0.0105 | -11 | -78 | -193 | -113 | -0.66 | 1.24 | 0.0151 / 0.0129 | 1.42 | 0.0133 |
| aromatics (benzene and heavier) | 0.014 / 0.0318 / 0.0699 | 334 | 242 | 125 | 184 | 0.72 | 1.77 | 0.0368 / 0.0294 | 0.777 | 7.44e-04 |
| PAH (2+ rings, C >= 10) | 1.36e-03 / 4.08e-03 / 6.47e-03 | 382 | 206 | -116 | 88 | 0.42 | 2.61 | 4.29e-03 / 3.09e-03 | 1.06 | 8.33e-05 |
| ring species (aromatics, fulvene, C5 rings) | 0.0225 / 0.0401 / 0.0733 | 219 | 167 | 101 | 135 | 0.55 | 1.62 | 0.043 / 0.0351 | 0.793 | 2.64e-03 |
| all radicals | 9.11e-05 / 8.14e-05 / 3.61e-05 | 68 | -18 | -136 | -64 | -0.74 | 0.82 | 5.97e-05 / 5.38e-05 | 1.14 | 2.72e-05 |
| everything except C2H4, H2, CH4, C2H6 | 0.0718 / 0.0862 / 0.103 | 113 | 88 | 56 | 74 | 0.16 | 1.30 | 0.0795 / 0.0675 | 0.994 | 0.0244 |

## Cross-check: CRECK soot mechanism (PAH and soot lumps), BYU recipe, 1.5 s

| Candidate | x 850 C | x 900 C | x 950 C | x900 / x_fit | E (kJ/mol) | z level | z E | REQ-312 x 900 C |
|---|---|---|---|---|---|---|---|---|
| acetylene C2H2 | 6.14e-03 | 0.0111 | 0.0119 | 151 | 77 +/- 19 | +27.0 | -8.1 | 0.0111 |
| vinylacetylene C4H4 | 1.65e-03 | 1.96e-03 | 8.17e-04 | 26.8 | -80 +/- 42 | +17.7 | -8.8 | 2.72e-03 |
| 1,3-butadiene C4H6 | 0.0114 | 5.39e-03 | 1.20e-03 | 73.7 | -258 +/- 33 | +23.2 | -13.8 | 7.73e-03 |
| propyne C3H4-P | 3.15e-04 | 2.34e-04 | 1.35e-04 | 3.2 | -99 +/- 12 | +6.3 | -13.8 | 2.89e-04 |
| allene C3H4-A | 1.50e-04 | 9.50e-05 | 4.83e-05 | 1.3 | -132 +/- 11 | +1.4 | -14.8 | 1.22e-04 |
| diacetylene C4H2 | 2.97e-05 | 6.63e-05 | 5.71e-05 | 0.906 | 75 +/- 36 | -0.5 | -6.4 | 1.75e-04 |
| propene C3H6 | 2.92e-03 | 7.46e-04 | 1.95e-04 | 10.2 | -314 +/- 7 | +12.5 | -20.7 | 8.67e-04 |
| H atom | 1.22e-07 | 3.58e-07 | 9.87e-07 | 4.90e-03 | 239 +/- 1 | -28.6 | -4.5 | 2.22e-07 |
| methyl CH3 | 9.93e-07 | 2.09e-06 | 4.85e-06 | 0.0286 | 182 +/- 6 | -19.1 | -6.1 | 1.63e-06 |
| vinyl C2H3 | 7.39e-08 | 1.88e-07 | 2.76e-07 | 2.57e-03 | 151 +/- 19 | -32.1 | -6.2 | 1.68e-07 |
| propargyl C3H3 | 5.85e-07 | 9.22e-07 | 1.07e-06 | 0.0126 | 69 +/- 11 | -23.5 | -9.1 | 1.08e-06 |
| C4H3 | 3.83e-10 | 1.13e-09 | 1.27e-09 | 1.55e-05 | 138 +/- 35 | -59.6 | -5.2 | 2.09e-09 |
| C4H5 | 6.58e-08 | 9.02e-08 | 5.51e-08 | 1.23e-03 | -21 +/- 32 | -36.1 | -8.9 | 1.05e-07 |
| cyclopentadiene C5H6 | 4.91e-03 | 2.30e-03 | 4.93e-04 | 31.4 | -261 +/- 34 | +18.6 | -13.7 | 2.36e-03 |
| cyclopentadienyl C5H5 | 3.09e-05 | 2.26e-05 | 7.28e-06 | 0.309 | -164 +/- 34 | -6.3 | -11.5 | 2.81e-05 |
| fulvene | 7.87e-05 | 5.90e-05 | 1.47e-05 | 0.806 | -192 +/- 45 | -1.2 | -10.4 | 1.10e-04 |
| benzene C6H6 | 0.0214 | 0.0413 | 0.0378 | 565 | 65 +/- 28 | +34.1 | -7.4 | 0.0322 |
| phenyl C6H5 | 9.91e-09 | 4.91e-08 | 1.15e-07 | 6.71e-04 | 279 +/- 25 | -39.3 | -2.6 | 5.84e-08 |
| naphthalene C10H8 | 1.83e-03 | 2.88e-03 | 1.06e-03 | 39.4 | -65 +/- 57 | +19.8 | -6.8 | 3.80e-03 |
| C3H4 (propyne + allene) | 4.64e-04 | 3.29e-04 | 1.84e-04 | 4.49 | -108 +/- 11 | +8.1 | -14.1 | 4.12e-04 |
| C4H4 + C4H6 + C3H4 | 0.0135 | 7.68e-03 | 2.20e-03 | 105 | -208 +/- 29 | +25.1 | -13.4 | 0.0109 |
| aromatics (benzene and heavier) | 0.0272 | 0.048 | 0.0409 | 656 | 46 +/- 28 | +34.9 | -7.9 | 0.0421 |
| PAH (2+ rings, C >= 10) | 2.44e-03 | 4.04e-03 | 1.77e-03 | 55.2 | -38 +/- 52 | +21.6 | -6.9 | 5.47e-03 |
| ring species (aromatics, fulvene, C5 rings) | 0.0322 | 0.0503 | 0.0414 | 688 | 29 +/- 25 | +35.2 | -8.7 | 0.0446 |
| all radicals | 4.73e-05 | 3.55e-05 | 1.95e-05 | 0.486 | -105 +/- 14 | -3.9 | -13.6 | 4.27e-05 |
| soot-particle lumps (BIN) | 1.58e-06 | 4.04e-06 | 4.57e-06 | 0.0553 | 122 +/- 30 | -15.6 | -5.9 | 5.25e-06 |
| everything except C2H4, H2, CH4, C2H6 | 0.0556 | 0.0701 | 0.0558 | 959 | 1 +/- 18 | +37.0 | -10.3 | 0.0678 |

Most abundant PAH with 10 or more C at 900 C, 1.5 s (soot mechanism): C10H8 2.88e-03, BIPHENYL 4.61e-04, C14H10 3.17e-04, C10H10 1.34e-04, C12H8 1.30e-04, FLUORENE 5.53e-05, C10H7CH3 2.42e-05, C16H10 2.30e-05.

Apparent E at 1.0 / 3.0 s (soot mechanism): acetylene C2H2 113 / 10; vinylacetylene C4H4 -6 / -214; 1,3-butadiene C4H6 -196 / -348; propyne C3H4-P -66 / -137; allene C3H4-A -98 / -166; diacetylene C4H2 143 / -44; propene C3H6 -288 / -316; H atom 231 / 232; methyl CH3 166 / 188; vinyl C2H3 179 / 85; propargyl C3H3 99 / 12; C4H3 200 / 10; C4H5 30 / -118; cyclopentadiene C5H6 -179 / -389; cyclopentadienyl C5H5 -86 / -294; fulvene -101 / -319; benzene C6H6 126 / -23; phenyl C6H5 333 / 189; naphthalene C10H8 86 / -268; C3H4 (propyne + allene) -76 / -145; C4H4 + C4H6 + C3H4 -150 / -297; aromatics (benzene and heavier) 108 / -40; PAH (2+ rings, C >= 10) 101 / -220; ring species (aromatics, fulvene, C5 rings) 82 / -48; all radicals -65 / -122; soot-particle lumps (BIN) 208 / -4; everything except C2H4, H2, CH4, C2H6 39 / -60 kJ/mol.

## Cross-check: Norinaga-Deutschmann mechanism (built for carbon CVD from C2H4), BYU recipe, 1.5 s

Norinaga-Deutschmann gas-phase mechanism for carbon CVD, DETCHEM version 1.0 (March 2005), 229 species, 758 reactions (2 irreversible), C and H only, no transport; converted by detchem2ck.py with Ar and N2 added as inerts, one thermo typo fixed and 5 thermodynamically impossible reactions dropped (231 species, 753 reactions; list in mechanisms/cache/norinaga2005_patches.txt); 231 species and 753 reactions as loaded. Fetched and converted by Run 3's mechanisms.py and detchem2ck.py into the cache outside the repo. Norinaga and Deutschmann, Ind. Eng. Chem. Res. 46, 3547 (2007), doi:10.1021/ie061207p; Norinaga, Janardhanan, Deutschmann, Int. J. Chem. Kinet. 40, 199 (2008), doi:10.1002/kin.20302.

| Candidate | x 850 C | x 900 C | x 950 C | x900 / x_fit | E (kJ/mol) | z level | z E | REQ-312 x 900 C |
|---|---|---|---|---|---|---|---|---|
| acetylene C2H2 | 6.08e-03 | 0.0125 | 0.0222 | 171 | 147 +/- 4 | +27.7 | -7.2 | 0.0162 |
| vinylacetylene C4H4 | 1.05e-03 | 1.48e-03 | 1.29e-03 | 20.3 | 23 +/- 19 | +16.2 | -9.6 | 2.96e-03 |
| 1,3-butadiene C4H6 | 0.0181 | 0.0118 | 3.78e-03 | 161 | -176 +/- 30 | +27.4 | -12.5 | 0.0146 |
| diacetylene C4H2 | 6.11e-06 | 1.94e-05 | 4.83e-05 | 0.265 | 234 +/- 7 | -7.2 | -4.5 | 1.28e-04 |
| propene C3H6 | 1.14e-03 | 1.51e-03 | 1.19e-03 | 20.6 | 9 +/- 20 | +16.3 | -9.8 | 1.15e-03 |
| H atom | 1.09e-07 | 1.53e-07 | 2.75e-07 | 2.09e-03 | 103 +/- 11 | -33.2 | -8.1 | 6.92e-08 |
| methyl CH3 | 5.28e-07 | 1.21e-06 | 2.57e-06 | 0.0165 | 179 +/- 2 | -22.1 | -6.3 | 8.18e-07 |
| vinyl C2H3 | 5.01e-07 | 5.60e-07 | 5.57e-07 | 7.66e-03 | 11 +/- 5 | -26.2 | -11.2 | 4.50e-07 |
| propargyl C3H3 | 4.39e-06 | 7.61e-06 | 8.11e-06 | 0.104 | 72 +/- 18 | -12.2 | -8.3 | 1.13e-05 |
| cyclopentadiene C5H6 | 3.25e-04 | 4.12e-04 | 2.95e-04 | 5.63 | -7 +/- 22 | +9.3 | -9.9 | 3.10e-04 |
| cyclopentadienyl C5H5 | 1.54e-05 | 1.44e-05 | 9.28e-06 | 0.197 | -56 +/- 15 | -8.8 | -12.1 | 9.08e-06 |
| benzene C6H6 | 2.57e-03 | 0.0107 | 0.0239 | 146 | 254 +/- 21 | +26.8 | -3.4 | 0.0161 |
| phenyl C6H5 | 2.65e-09 | 1.99e-08 | 8.88e-08 | 2.73e-04 | 398 +/- 16 | -44.2 | +0.3 | 3.60e-08 |
| C4H4 + C4H6 + C3H4 | 0.0191 | 0.0133 | 5.07e-03 | 181 | -150 +/- 25 | +28.0 | -12.9 | 0.0175 |
| aromatics (benzene and heavier) | 5.78e-03 | 0.0212 | 0.0446 | 290 | 233 +/- 19 | +30.5 | -4.1 | 0.0347 |
| PAH (2+ rings, C >= 10) | 6.52e-04 | 2.97e-03 | 8.32e-03 | 40.5 | 291 +/- 15 | +19.9 | -2.7 | 5.53e-03 |
| ring species (aromatics, fulvene, C5 rings) | 6.12e-03 | 0.0217 | 0.0449 | 296 | 228 +/- 18 | +30.6 | -4.3 | 0.035 |
| all radicals | 8.82e-05 | 2.38e-04 | 6.28e-04 | 3.25 | 227 +/- 4 | +6.3 | -4.8 | 5.04e-04 |
| everything except C2H4, H2, CH4, C2H6 | 0.0337 | 0.0505 | 0.0755 | 691 | 93 +/- 1 | +35.2 | -8.9 | 0.0718 |

Apparent E at 1.0 / 3.0 s (Norinaga-Deutschmann): acetylene C2H2 167 / 123; vinylacetylene C4H4 65 / -52; 1,3-butadiene C4H6 -133 / -281; diacetylene C4H2 271 / 183; propene C3H6 29 / -52; H atom 91 / 127; methyl CH3 178 / 182; vinyl C2H3 21 / -18; propargyl C3H3 97 / 10; cyclopentadiene C5H6 18 / -75; cyclopentadienyl C5H5 -41 / -101; benzene C6H6 297 / 192; phenyl C6H5 441 / 344; C4H4 + C4H6 + C3H4 -109 / -247; aromatics (benzene and heavier) 273 / 177; PAH (2+ rings, C >= 10) 321 / 234; ring species (aromatics, fulvene, C5 rings) 264 / 174; all radicals 232 / 194; everything except C2H4, H2, CH4, C2H6 95 / 85 kJ/mol.

## Closest single species (CRECK C1-C3 HT, 1.5 s)

Ranked by the combined distance in level and E: C4H2 (x900 2.61e-04, E 151, z +6.8 / -5.6); C5H5 (x900 5.33e-05, E -78, z -1.7 / -10.6); FULVENE (x900 2.75e-04, E -95, z +7.1 / -10.0); C3H4-A (x900 2.30e-04, E -45, z +6.2 / -12.7); C3H4-P (x900 6.05e-04, E -21, z +11.4 / -11.9); C4H8-2 (x900 4.50e-05, E -288, z -2.6 / -16.6); IC4H8 (x900 9.74e-06, E -140, z -10.9 / -15.3); MCPTD (x900 8.23e-06, E -216, z -11.8 / -15.2).

Ranked by E alone (any level above 1e-8, since the fitted level is tied to the assumed reaction probability): C6H5 (E 371 +/- 12, x900 4.03e-08); C6H6 (E 204 +/- 17, x900 0.0396); C10H8 (E 94 +/- 45, x900 5.89e-03); C4H2 (E 151 +/- 26, x900 2.61e-04); H (E 192 +/- 5, x900 2.12e-07); CH3 (E 160 +/- 7, x900 1.83e-06); C2H3 (E 153 +/- 9, x900 1.71e-07); C2H2 (E 115 +/- 14, x900 0.0212).

## Convergence check (900 C, BYU recipe)

Every candidate and group at 1.0, 1.5 and 3.0 s against a run with rtol 1e-11 and atol 1e-24:

| Variant | max relative difference | CPU (s) |
|---|---|---|
| default: rtol 1e-9, atol 1e-20, preconditioned GMRES | 8.2e-09 | 0.15 |
| looser: rtol 1e-7, atol 1e-16 | 4.8e-07 | 0.07 |
| tighter: rtol 1e-11, atol 1e-24 | 0.0e+00 | 0.31 |
| direct dense solver (no preconditioner) | 2.7e-08 | 0.17 |
| maximum step 1 ms | 1.4e-10 | 0.45 |

Apparent E with the tighter tolerances (default in brackets): acetylene C2H2 114.9 (114.9); aromatics (benzene and heavier) 192.6 (192.6); all radicals -69.8 (-69.8); naphthalene C10H8 93.5 (93.5) kJ/mol. The batch formulation has no spatial step; CVODES picks its own steps within the tolerances, and the 1 ms cap shows the result does not depend on them.

## Sanity check: is the mechanism used correctly?

1. Norinaga et al. 2008 Fig. 5 (doi:10.1002/kin.20302), pure C2H4, 8 kPa, 1173 K, isothermal 0.5 s; Run 3's V1 (simulation/gas-chemistry/out/validation/V1.json): this script's numbers match Run 3's stored model values to a relative 3.9e-10 (same mechanism, same conditions). Against the measurements, log10(model/measured): C2H4 +0.09, H2 -0.46, C2H2 -0.28, CH4 -0.59, C6H6 -0.69, C4H6 +0.19, C4H4 +0.14.
2. Norinaga and Deutschmann 2007 Fig. 8 (doi:10.1021/ie061207p), pure C2H4 (Table 1 feed), 1173 K, 2, 4, 8, 15 kPa, isothermal constant-P parcel at the effective residence time, 95 points: median log10(model/measured) C2H2 -0.30 (median abs 0.30, n 15), C2H4 +0.07 (median abs 0.07, n 16), C4H6 +0.18 (median abs 0.18, n 16), C6H6 -0.53 (median abs 0.53, n 16), CH4 -0.51 (median abs 0.51, n 16), H2 -0.35 (median abs 0.35, n 16). Stated measurement errors: 9 % for gases, 28 % for benzene (p. 3548).
   Soot mechanism on the same points: C2H2 -0.34, C2H4 +0.07, C4H6 +0.13, C6H6 -0.16, CH4 -0.48, H2 -0.31.
   Norinaga-Deutschmann mechanism on the same points: C2H2 +0.13, C2H4 -0.04, C4H6 +0.40, C6H6 +0.09, CH4 -0.20, H2 +0.00.
   Norinaga-Deutschmann on Run 3's V1 (1173 K): matches Run 3's stored values to a relative 7.0e-11; log10(model/measured): C2H4 -0.03, H2 -0.06, C2H2 +0.20, CH4 -0.04, C6H6 -0.01, C4H6 +0.46, C4H4 +0.46.
   Norinaga-Deutschmann, apparent E over 1123-1223 K in Norinaga 2008 Fig. 5, measured / model: C2H2 235 / 344, C2H4 -72 / -70, C4H4 30 / 129, C4H6 -47 / -127, C6H6 116 / 380, H2 152 / 166 kJ/mol.
3. Temperature dependence, Norinaga 2008 Fig. 5 (8 kPa, 0.5 s), apparent E over 1123-1223 K, measured / CRECK C1-C3 HT: C2H2 235 / 360, C2H4 -72 / -39, C4H4 30 / 202, C4H6 -47 / 58, C6H6 116 / 517, H2 152 / 219 kJ/mol (3 points each; different pressure and dilution from BYU's furnace, so this checks the mechanism's temperature dependence, not the BYU numbers).

Run time 51 s (wall). Command: `/tmp/venv-infil/bin/python simulation/infiltration/precursor_chem.py`.
