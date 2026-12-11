# Static load cases on the growth bench (statics.py)

Simulation, not measured. Displacements in mm (growth coordinates: +X along the gas flow, +Y away from the robot, +Z up). Every case includes the dead load except S0x and S0y. Nominal parameters (`BenchParams(h=20)`).

| Case | Max deflection (mm) | Substrate dx, dy, dz (mm) | Lens front minus substrate (mm) | Furnace bore minus tube seal (mm) | Rail stress max (MPa) | Plate stress max (MPa) | Joint moment max (N m) | Foot load min / max (N) |
|---|---|---|---|---|---|---|---|---|
| D: dead load | 0.690 | +0.111, -0.139, -0.349 | +0.029, -0.173, +0.013 | +0.086, +0.011, +0.214 | 6.3 | 6.0 | 2.6 | 81 / 480 |
| H1: robot hand-off, 150 N down at the gate face | 0.739 | +0.089, -0.278, -0.446 | +0.049, -0.128, +0.073 | +0.137, +0.133, +0.305 | 10.2 | 10.6 | 2.8 | 82 / 493 |
| H2: robot hand-off, 150 N along +Y at the gate face | 2.381 | +0.248, +1.996, -0.351 | -0.117, -0.273, -0.042 | +0.089, -0.206, +0.215 | 11.8 | 8.4 | 8.4 | 36 / 582 |
| C1: robot collision, 500 N along +Y at the gate face | 8.002 | +0.568, +6.978, -0.354 | -0.460, -0.505, -0.170 | +0.096, -0.713, +0.216 | 31.6 | 19.1 | 26.5 | -136 / 819 |
| C2: robot collision, 500 N along +X at the gate face | 5.510 | +3.392, +1.188, -0.289 | -0.964, -0.082, -0.033 | -0.293, -0.217, -0.031 | 30.6 | 16.7 | 15.2 | -57 / 536 |
| B1: mobile base bump, 1232 N along +Y at the deck's front edge (x = 0) | 19.644 | +1.189, +16.180, -0.358 | -1.239, -0.133, -0.060 | +0.117, -0.723, +0.235 | 79.2 | 46.3 | 64.2 | -365 / 963 |
| L1: leaning, 890 N down at the front edge, left bay mid-span | 1.000 | +0.106, -0.219, -0.310 | +0.044, -0.192, +0.041 | -0.193, -0.121, +0.160 | 26.4 | 17.7 | 4.6 | 169 / 999 |
| L2: leaning, 890 N down at the front right corner | 0.770 | +0.160, -0.283, -0.362 | +0.011, -0.166, +0.028 | +0.051, +0.044, +0.209 | 6.3 | 16.2 | 2.3 | 83 / 1111 |
| L3: leaning, 445 N along +Y at the front edge, left bay | 7.376 | -0.333, +3.842, -0.357 | +0.574, -0.164, -0.011 | +0.099, +0.186, +0.213 | 27.4 | 17.1 | 23.4 | -120 / 742 |
| S1x: 1 g along X on every mass (scale by a_h), with D | 7.910 | +6.964, +0.670, -0.392 | -0.027, -0.102, -0.038 | +0.032, -0.107, +0.065 | 66.6 | 27.8 | 33.2 | -615 / 1054 |
| S1y: 1 g along Y on every mass (scale by a_h), with D | 20.772 | +0.166, +14.942, -0.341 | +0.038, -0.003, +0.025 | +0.066, -0.427, +0.229 | 52.1 | 35.6 | 49.0 | -435 / 1319 |
| S0x: 1 g along X alone (for scaling) | 7.664 | +6.853, +0.809, -0.043 | -0.057, +0.071, -0.051 | -0.054, -0.118, -0.150 | 63.9 | 26.5 | 32.1 | -880 / 574 |
| S0y: 1 g along Y alone (for scaling) | 21.432 | +0.054, +15.081, +0.008 | +0.009, +0.170, +0.012 | -0.020, -0.438, +0.014 | 53.2 | 36.0 | 48.4 | -835 / 839 |

- Bench stiffness at the deck's front edge (x = 0), along +Y: 76.0 N/mm; the base bump at 0.3 m/s then gives 1232 N.
- Weight on the feet: 1630 N. The first foot unloads at a lateral acceleration of 0.30 g along X and 0.16 g along Y (the bench starts to tip). Friction needed against sliding: 1.00 per g (X), 1.00 per g (Y).
