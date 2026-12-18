# Cross-check of the in-house solver with OpenSees (crosscheck_opensees.py)

Simulation; both solvers run the same model (h = 120 mm, diagonal point-mass inertia in both). This checks the solver, not the model's assumptions.

Pass mark 2 % on every mode and on the gate push: **pass**. OpenSeesPy 3.8.0.0, Python 3.12.16, run 223.7 s.

## as designed

1691 nodes, 297 beams, 901 shells, 295 springs, 334 rigid links.

| Mode | In-house (Hz) | OpenSees (Hz) | Difference |
|---|---|---|---|
| 1 | 3.767 | 3.767 | +0.00 % |
| 2 | 5.593 | 5.591 | -0.03 % |
| 3 | 7.108 | 7.110 | +0.03 % |
| 4 | 11.168 | 11.190 | +0.20 % |
| 5 | 17.959 | 17.959 | +0.00 % |
| 6 | 20.581 | 20.582 | +0.01 % |
| 7 | 22.633 | 22.634 | +0.01 % |
| 8 | 24.638 | 24.654 | +0.06 % |
| 9 | 25.677 | 25.681 | +0.02 % |
| 10 | 26.581 | 26.813 | +0.87 % |
| 11 | 27.654 | 27.696 | +0.15 % |
| 12 | 29.821 | 29.833 | +0.04 % |

Gate face under 150 N along Y: in-house 2.2907 mm, OpenSees 2.2916 mm (+0.04 %).

## recommended

1808 nodes, 335 beams, 947 shells, 327 springs, 368 rigid links.

| Mode | In-house (Hz) | OpenSees (Hz) | Difference |
|---|---|---|---|
| 1 | 4.157 | 4.157 | +0.00 % |
| 2 | 5.271 | 5.271 | +0.00 % |
| 3 | 9.477 | 9.477 | +0.00 % |
| 4 | 9.706 | 9.706 | +0.00 % |
| 5 | 15.044 | 15.072 | +0.19 % |
| 6 | 15.596 | 15.596 | +0.00 % |
| 7 | 16.527 | 16.527 | +0.00 % |
| 8 | 20.996 | 21.008 | +0.06 % |
| 9 | 22.792 | 22.795 | +0.01 % |
| 10 | 30.407 | 30.445 | +0.12 % |
| 11 | 31.889 | 31.953 | +0.20 % |
| 12 | 33.730 | 33.803 | +0.22 % |

Gate face under 150 N along Y: in-house 0.1512 mm, OpenSees 0.1511 mm (-0.05 %).

