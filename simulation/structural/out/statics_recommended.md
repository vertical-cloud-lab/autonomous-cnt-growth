# Static load cases on the growth bench (statics.py): the recommended bench (study.REC: diagonals D1, anchored feet, gas panel knee braces, 30 x 60 stand rails, pump isolation, pedestal post)

Simulation, not measured. Displacements in mm (growth coordinates: +X along the gas flow, +Y away from the robot, +Z up). Every case includes the dead load except S0x and S0y.

| Case | Max deflection (mm) | Substrate dx, dy, dz (mm) | Lens front minus substrate (mm) | Furnace bore minus tube seal (mm) | Rail stress max (MPa) | Plate stress max (MPa) | Joint moment max (N m) | Foot load min / max (N) |
|---|---|---|---|---|---|---|---|---|
| D: dead load | 2.756 | +0.010, -0.014, -0.226 | +0.024, -0.027, +0.008 | -0.006, +0.001, +0.128 | 5.5 | 6.5 | 1.9 | 107 / 530 |
| H1: robot hand-off, 150 N down at the gate face | 2.755 | +0.001, -0.093, -0.292 | +0.030, -0.008, +0.047 | +0.024, +0.079, +0.187 | 7.6 | 8.9 | 2.7 | 107 / 559 |
| H2: robot hand-off, 150 N along +Y at the gate face | 2.755 | +0.008, +0.136, -0.225 | +0.032, -0.061, -0.027 | -0.007, -0.092, +0.126 | 6.5 | 7.2 | 2.3 | 51 / 582 |
| C1: robot collision, 500 N along +Y at the gate face | 2.755 | +0.003, +0.486, -0.223 | +0.051, -0.140, -0.111 | -0.009, -0.308, +0.121 | 10.6 | 9.8 | 3.4 | -295 / 705 |
| C2: robot collision, 500 N along +X at the gate face | 2.757 | +0.420, -0.018, -0.193 | -0.148, -0.009, -0.004 | -0.338, +0.019, -0.051 | 8.1 | 12.1 | 2.8 | -60 / 589 |
| B1: mobile base bump, 6575 N along +Y at the deck's front edge (x = 0) | 3.056 | -0.089, +3.007, -0.213 | +0.093, -0.040, +0.007 | +0.024, -0.520, +0.130 | 83.0 | 18.2 | 25.7 | -4926 / 5199 |
| L1: leaning, 890 N down at the front edge, left bay mid-span | 2.758 | +0.051, -0.010, -0.156 | +0.023, -0.038, +0.009 | -0.302, -0.101, +0.075 | 26.4 | 17.8 | 5.6 | 175 / 1095 |
| L2: leaning, 890 N down at the front right corner | 2.759 | +0.001, -0.031, -0.207 | +0.032, -0.026, +0.002 | -0.001, -0.005, +0.118 | 5.3 | 16.0 | 1.8 | 124 / 1121 |
| L3: leaning, 445 N along +Y at the front edge, left bay | 2.755 | +0.007, +0.108, -0.225 | +0.045, -0.028, +0.009 | -0.007, +0.029, +0.128 | 6.2 | 6.8 | 1.9 | -200 / 636 |
| S1x: 1 g along X on every mass (scale by a_h), with D | 13.874 | +0.576, -0.048, -0.228 | +0.008, -0.013, +0.003 | -0.117, -0.005, -0.011 | 12.3 | 10.6 | 4.8 | -564 / 972 |
| S1y: 1 g along Y on every mass (scale by a_h), with D | 9.278 | +0.001, +0.733, -0.206 | +0.076, -0.033, -0.047 | -0.035, -0.161, +0.139 | 15.0 | 9.6 | 5.4 | -716 / 1134 |
| S0x: 1 g along X alone (for scaling) | 13.643 | +0.566, -0.034, -0.002 | -0.016, +0.014, -0.005 | -0.111, -0.006, -0.139 | 12.9 | 5.9 | 4.3 | -670 / 626 |
| S0y: 1 g along Y alone (for scaling) | 8.878 | -0.010, +0.747, +0.020 | +0.052, -0.006, -0.056 | -0.029, -0.162, +0.012 | 14.2 | 4.3 | 4.5 | -888 / 908 |

- Bench stiffness at the deck's front edge (x = 0), along +Y: 2163.6 N/mm; the base bump at 0.3 m/s then gives 6575 N.
- Weight on the feet: 1812 N. The first foot unloads at a lateral acceleration of 0.16 g along X and 0.13 g along Y (the bench starts to tip). Friction needed against sliding: 1.00 per g (X), 1.00 per g (Y).
