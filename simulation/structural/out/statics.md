# Static load cases on the growth bench (statics.py): nominal parameters (`BenchParams(h=20)`), bench as designed

Simulation, not measured. Displacements in mm (growth coordinates: +X along the gas flow, +Y away from the robot, +Z up). Every case includes the dead load except S0x and S0y.

| Case | Max deflection (mm) | Substrate dx, dy, dz (mm) | Lens front minus substrate (mm) | Furnace bore minus tube seal (mm) | Rail stress max (MPa) | Plate stress max (MPa) | Joint moment max (N m) | Foot load min / max (N) |
|---|---|---|---|---|---|---|---|---|
| D: dead load | 0.696 | +0.102, -0.142, -0.359 | +0.031, -0.173, +0.014 | +0.079, +0.011, +0.200 | 6.4 | 6.1 | 2.7 | 96 / 540 |
| H1: robot hand-off, 150 N down at the gate face | 0.746 | +0.081, -0.281, -0.456 | +0.051, -0.128, +0.075 | +0.129, +0.132, +0.290 | 10.4 | 10.7 | 3.1 | 97 / 553 |
| H2: robot hand-off, 150 N along +Y at the gate face | 2.247 | +0.231, +1.883, -0.360 | -0.108, -0.273, -0.040 | +0.082, -0.203, +0.200 | 11.9 | 8.3 | 8.9 | 51 / 641 |
| C1: robot collision, 500 N along +Y at the gate face | 7.560 | +0.532, +6.606, -0.363 | -0.433, -0.506, -0.168 | +0.088, -0.701, +0.201 | 31.3 | 17.3 | 27.9 | -142 / 876 |
| C2: robot collision, 500 N along +X at the gate face | 5.258 | +3.257, +1.118, -0.298 | -0.924, -0.083, -0.031 | -0.300, -0.204, -0.046 | 29.4 | 15.2 | 16.2 | -32 / 593 |
| B1: mobile base bump, 1268 N along +Y at the deck's front edge (x = 0) | 19.099 | +1.144, +15.720, -0.366 | -1.210, -0.133, -0.061 | +0.108, -0.717, +0.220 | 80.7 | 43.6 | 69.7 | -393 / 1030 |
| L1: leaning, 890 N down at the front edge, left bay mid-span | 1.030 | +0.097, -0.220, -0.321 | +0.045, -0.192, +0.043 | -0.198, -0.122, +0.147 | 27.1 | 18.0 | 5.4 | 166 / 1056 |
| L2: leaning, 890 N down at the front right corner | 0.777 | +0.151, -0.286, -0.372 | +0.013, -0.166, +0.030 | +0.044, +0.044, +0.195 | 6.4 | 16.2 | 2.4 | 98 / 1107 |
| L3: leaning, 445 N along +Y at the front edge, left bay | 6.952 | -0.315, +3.599, -0.366 | +0.549, -0.164, -0.010 | +0.091, +0.178, +0.199 | 27.2 | 15.6 | 24.7 | -108 / 799 |
| S1x: 1 g along X on every mass (scale by a_h), with D | 8.599 | +7.516, +0.758, -0.424 | -0.082, -0.097, -0.041 | +0.098, -0.119, +0.048 | 72.5 | 28.8 | 39.8 | -715 / 1204 |
| S1y: 1 g along Y on every mass (scale by a_h), with D | 21.819 | +0.090, +15.743, -0.353 | +0.128, -0.005, +0.011 | +0.065, -0.390, +0.217 | 58.6 | 36.4 | 58.2 | -491 / 1499 |
| S0x: 1 g along X alone (for scaling) | 8.353 | +7.413, +0.900, -0.065 | -0.113, +0.076, -0.055 | +0.018, -0.130, -0.152 | 69.8 | 27.6 | 38.5 | -1005 / 664 |
| S0y: 1 g along Y alone (for scaling) | 22.475 | -0.013, +15.884, +0.006 | +0.097, +0.169, -0.003 | -0.014, -0.401, +0.017 | 58.2 | 36.8 | 59.0 | -950 / 959 |

- Bench stiffness at the deck's front edge (x = 0), along +Y: 80.5 N/mm; the base bump at 0.3 m/s then gives 1268 N.
- Weight on the feet: 1781 N. The first foot unloads at a lateral acceleration of 0.29 g along X and 0.17 g along Y (the bench starts to tip). Friction needed against sliding: 1.00 per g (X), 1.00 per g (Y).
