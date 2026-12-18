# Hand calculations against the bench model (handcalc.py)

Same inputs as the FE model (bench_model.BenchParams, geometry.json). Agreement means the hand value brackets or bounds the FE value as stated.

| Check | Hand calculation | FE model | Agrees |
|---|---|---|---|
| first sway mode (Hz) | 3.62 to 4.03 | 3.96 | yes |
| pump bounce on its feet (Hz) | 27.1 (feet in series with the shelf plate; 46.2 on a rigid shelf) | 27.6 | yes |
| camera post rocking (Hz) | 21.8 | 22.6 | yes |
| deck under 600 lb (mm) | 0.71 (simple span; continuity over the middle legs lowers it) | 0.43 | yes |

Sway estimate: story height 587 mm, rail EI 1636 N m2, Y-rail end stiffness 18172 N m/rad, effective mass 156 kg (mode 1).
