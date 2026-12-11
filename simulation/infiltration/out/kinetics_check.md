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

Figure: out/fig_kinetics_check.png. Command: `python kinetics_check.py`.
