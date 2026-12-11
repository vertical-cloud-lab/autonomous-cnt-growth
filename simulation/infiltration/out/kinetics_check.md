# C2H4 deposition kinetics: the beam calibration against published and BYU coating rates (simulation)

All values are first-order surface rate constants in BYU's recipe (x_C2H4 = 0.521, 86 kPa), hydrogen inhibition 0.545 (Li 2007, K = 1.104) applied to the H2-free sources.

This run's fit: k_s(900 C) = 1.20e-06 m/s (log SD 0.13), Ea = 244 +/- 21 kJ/mol.

| source | k_s at 900 C (m/s) | ratio to the fit |
|---|---|---|
| Li 2008, A 72.4 m/s, Ea 155 kJ/mol, with inhibition | 4.96e-06 | 4.1 |
| Norinaga 2006, 15 kPa, 0.25-1 s, carried to 44.8 kPa (order 0.60-0.71) | 1.54e-06 to 3.47e-06 | 1.3 to 2.9 |
| Roberts 2026, 0-30 s, radial 15.1 nm/min | 4.11e-06 | 3.4 |
| Roberts 2026, 15-30 s, radial 24.8 nm/min | 6.74e-06 | 5.6 |
| Bowden 2023, 2-15.5 min, radial 11.0 nm/min | 3.00e-06 | 2.5 |

Li 2008 over the fit at 800 C: 9.7; at 950 C: 2.8 (the activation energies differ: 244 against 155 kJ/mol).

If the beams sat 35 C above the controller, as in Hart 2006's 22 mm tube, Li 2008 at the true temperature would be 6.6 times the fit: the offset widens the gap rather than closing it.

Cross-check on another CNT assembly and precursor (Faraji 2015, stacked aligned CNT sheets, C2H2 at 800 C and 4.0 kPa, no H2): measured radial coating 0.39 nm/min (0-60 min) and 0.58 nm/min (60-120 min) against 3.6 nm/min from Li 2008's C2H2 rate constant (9.94e-06 m/s): 0.11 and 0.16 of it. Faraji's dissertation (single 20 um sheets, same CVI, TEM diameters at 0 to 80 min) gives 0.30, 0.10, 0.35, 0.30, 0.59 nm/min over successive intervals (0.12 of Li 2008 over 0-80 min). So the BYU beam fit and Faraji's sheets both coat more slowly than the classical pyrocarbon kinetics, while BYU's short-forest radial rates (Roberts, Bowden) come within a factor of about 1.6 of Li 2008.

Figure: out/fig_kinetics_check.png. Command: `python kinetics_check.py`.
