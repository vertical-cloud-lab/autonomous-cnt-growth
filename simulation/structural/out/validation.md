# FE code validation (fe/validate.py)

Each element type in `fe/core.py` against a closed-form answer, with the mesh refined. Tolerances apply to the meshes the bench model uses (coarse rows are shown for convergence and allowed to miss).

| Case | Quantity | Mesh | FE | Closed form | Error (%) | Tolerance (%) | Pass |
|---|---|---|---|---|---|---|---|
| V1 cantilever tip load | tip deflection per N (m/N) | 1 elements | 7.5612e-05 | 7.5612e-05 | -0.00 | 0.5 | yes |
| V1 cantilever tip load | tip deflection per N (m/N) | 2 elements | 7.5612e-05 | 7.5612e-05 | -0.00 | 0.5 | yes |
| V1 cantilever tip load | tip deflection per N (m/N) | 4 elements | 7.5612e-05 | 7.5612e-05 | -0.00 | 0.5 | yes |
| V1 cantilever tip load | tip deflection per N (m/N) | 8 elements | 7.5612e-05 | 7.5612e-05 | -0.00 | 0.5 | yes |
| V2 cantilever bending mode 1 | frequency (Hz) | 2 elements | 50.423 | 50.398 | +0.05 | 100 | yes |
| V2 cantilever bending mode 2 | frequency (Hz) | 2 elements | 318.52 | 315.84 | +0.85 | 100 | yes |
| V2b cantilever torsion mode 1 | frequency (Hz) | 2 elements | 290.54 | 283.21 | +2.59 | 100 | yes |
| V2 cantilever bending mode 1 | frequency (Hz) | 4 elements | 50.4 | 50.398 | +0.00 | 1 | yes |
| V2 cantilever bending mode 2 | frequency (Hz) | 4 elements | 316.21 | 315.84 | +0.12 | 2 | yes |
| V2b cantilever torsion mode 1 | frequency (Hz) | 4 elements | 285.04 | 283.21 | +0.64 | 1 | yes |
| V2 cantilever bending mode 1 | frequency (Hz) | 8 elements | 50.399 | 50.398 | +0.00 | 1 | yes |
| V2 cantilever bending mode 2 | frequency (Hz) | 8 elements | 315.87 | 315.84 | +0.01 | 2 | yes |
| V2b cantilever torsion mode 1 | frequency (Hz) | 8 elements | 283.67 | 283.21 | +0.16 | 1 | yes |
| V2 cantilever bending mode 1 | frequency (Hz) | 16 elements | 50.398 | 50.398 | +0.00 | 1 | yes |
| V2 cantilever bending mode 2 | frequency (Hz) | 16 elements | 315.84 | 315.84 | +0.00 | 2 | yes |
| V2b cantilever torsion mode 1 | frequency (Hz) | 16 elements | 283.33 | 283.21 | +0.04 | 1 | yes |
| V3 simply supported beam mode 1 | frequency (Hz) | 4 elements | 249.82 | 249.76 | +0.03 | 100 | yes |
| V3 simply supported beam mode 2 | frequency (Hz) | 4 elements | 1003 | 999.04 | +0.39 | 100 | yes |
| V3 simply supported beam mode 3 | frequency (Hz) | 4 elements | 2288.9 | 2247.8 | +1.83 | 100 | yes |
| V3 simply supported beam mode 1 | frequency (Hz) | 8 elements | 249.76 | 249.76 | +0.00 | 1 | yes |
| V3 simply supported beam mode 2 | frequency (Hz) | 8 elements | 999.3 | 999.04 | +0.03 | 1 | yes |
| V3 simply supported beam mode 3 | frequency (Hz) | 8 elements | 2250.7 | 2247.8 | +0.13 | 1 | yes |
| V3 simply supported beam mode 1 | frequency (Hz) | 16 elements | 249.76 | 249.76 | +0.00 | 1 | yes |
| V3 simply supported beam mode 2 | frequency (Hz) | 16 elements | 999.05 | 999.04 | +0.00 | 1 | yes |
| V3 simply supported beam mode 3 | frequency (Hz) | 16 elements | 2248 | 2247.8 | +0.01 | 1 | yes |
| V3 simply supported beam mode 1 | frequency (Hz) | 32 elements | 249.76 | 249.76 | +0.00 | 1 | yes |
| V3 simply supported beam mode 2 | frequency (Hz) | 32 elements | 999.04 | 999.04 | +0.00 | 1 | yes |
| V3 simply supported beam mode 3 | frequency (Hz) | 32 elements | 2247.8 | 2247.8 | +0.00 | 1 | yes |
| V4 SS plate uniform | center deflection (m) | 4 x 4 | 0.00023339 | 0.00023844 | -2.12 | 100 | yes |
| V5 SS plate central load | center deflection (m) | 4 x 4 | 0.0021989 | 0.0022117 | -0.58 | 100 | yes |
| V6 clamped plate uniform | center deflection (m) | 4 x 4 | 7.1303e-05 | 7.3999e-05 | -3.64 | 100 | yes |
| V7 SS plate mode 1 | frequency (Hz) | 4 x 4 | 95.741 | 99.004 | -3.30 | 100 | yes |
| V4 SS plate uniform | center deflection (m) | 8 x 8 | 0.00023774 | 0.00023844 | -0.29 | 100 | yes |
| V5 SS plate central load | center deflection (m) | 8 x 8 | 0.0022058 | 0.0022117 | -0.27 | 100 | yes |
| V6 clamped plate uniform | center deflection (m) | 8 x 8 | 7.3641e-05 | 7.3999e-05 | -0.48 | 100 | yes |
| V7 SS plate mode 1 | frequency (Hz) | 8 x 8 | 98.075 | 99.004 | -0.94 | 100 | yes |
| V4 SS plate uniform | center deflection (m) | 16 x 16 | 0.0002389 | 0.00023844 | +0.19 | 1.5 | yes |
| V5 SS plate central load | center deflection (m) | 16 x 16 | 0.0022158 | 0.0022117 | +0.19 | 3 | yes |
| V6 clamped plate uniform | center deflection (m) | 16 x 16 | 7.4287e-05 | 7.3999e-05 | +0.39 | 2 | yes |
| V7 SS plate mode 1 | frequency (Hz) | 16 x 16 | 98.649 | 99.004 | -0.36 | 1.5 | yes |
| V4 SS plate uniform | center deflection (m) | 32 x 32 | 0.00023953 | 0.00023844 | +0.46 | 1.5 | yes |
| V5 SS plate central load | center deflection (m) | 32 x 32 | 0.0022223 | 0.0022117 | +0.48 | 3 | yes |
| V6 clamped plate uniform | center deflection (m) | 32 x 32 | 7.4451e-05 | 7.3999e-05 | +0.61 | 2 | yes |
| V7 SS plate mode 1 | frequency (Hz) | 32 x 32 | 98.719 | 99.004 | -0.29 | 1.5 | yes |
| V8 column with a rotational spring | lateral stiffness (N/m) | k = 1000 N m/rad, 2 elements | 30006 | 30006 | +0.00 | 1 | yes |
| V8 column with a rotational spring | lateral stiffness (N/m) | k = 3000 N m/rad, 2 elements | 39273 | 39273 | +0.00 | 1 | yes |
| V8 column with a rotational spring | lateral stiffness (N/m) | k = 10000 N m/rad, 2 elements | 57762 | 57762 | +0.00 | 1 | yes |
| V8 column with a rotational spring | lateral stiffness (N/m) | k = 100000 N m/rad, 2 elements | 87617 | 87617 | +0.00 | 1 | yes |
| V9 rigid link, offset load | deflection at the load (m/N) | 8 elements | 9.6793e-05 | 9.6793e-05 | -0.00 | 0.5 | yes |

49 of 49 rows pass.
