# Seismic, SEFA and quartz-tube checks (checks.py)

Simulation, not measured. Plate mesh h = 30 mm.

## Seismic: tipping of the free-standing bench and anchor forces (ASCE 7-22 chapter 13, SDS = 1.05 g)

### as designed

- Mass 182 kg (weight on the feet 1781 N); center of gravity at x, y = -319, 40 mm, 701 mm above the floor.
- Rigid-body tipping of the free-standing bench (with 0.21 g of vertical acceleration acting upward): 0.81 g along X, 0.28 g along Y. The first foot unloads at 0.29 g (X) and 0.17 g (Y).

- A single horizontal push that tips the free-standing bench (rigid body; gate face 1008 mm and deck top 708 mm above the floor): gate face, +Y (away from the robot) 432 N; gate face, -Y (toward the robot) 575 N; gate face, +X 1279 N; gate face, -X 1264 N; deck front edge, +Y (away from the robot) 615 N; deck front edge, -Y (toward the robot) 818 N; deck front edge, +X 1821 N; deck front edge, -X 1800 N. Robot hand-off 150 N, collision case 500 N, a person's push 445 to 890 N.

| Direction, design force | Feet in tension | Largest uplift per foot (N) | Largest compression per foot (N) | Largest shear per foot (N) | Total shear (N) |
|---|---|---|---|---|---|
| X | on grade, rigid (0.32) | 1 | 125 | 977 | 106 | 570 |
| X | on grade, flexible (0.62) | 4 | 428 | 1179 | 206 | 1104 |
| X | upper floor, rigid (0.48) | 3 | 287 | 1085 | 160 | 855 |
| X | upper floor, flexible (1.36) | 5 | 1178 | 1784 | 452 | 2422 |
| Y | on grade, rigid (0.32) | 3 | 119 | 1068 | 101 | 570 |
| Y | on grade, flexible (0.62) | 6 | 293 | 1355 | 196 | 1104 |
| Y | upper floor, rigid (0.48) | 6 | 211 | 1221 | 152 | 855 |
| Y | upper floor, flexible (1.36) | 6 | 980 | 2064 | 430 | 2422 |

### recommended

- Mass 185 kg (weight on the feet 1813 N); center of gravity at x, y = -315, 41 mm, 700 mm above the floor.
- Rigid-body tipping of the free-standing bench (with 0.21 g of vertical acceleration acting upward): 0.81 g along X, 0.28 g along Y. The first foot unloads at 0.16 g (X) and 0.13 g (Y).

- A single horizontal push that tips the free-standing bench (rigid body; gate face 1008 mm and deck top 708 mm above the floor): gate face, +Y (away from the robot) 439 N; gate face, -Y (toward the robot) 586 N; gate face, +X 1295 N; gate face, -X 1294 N; deck front edge, +Y (away from the robot) 625 N; deck front edge, -Y (toward the robot) 834 N; deck front edge, +X 1843 N; deck front edge, -X 1843 N. Robot hand-off 150 N, collision case 500 N, a person's push 445 to 890 N.

| Direction, design force | Feet in tension | Largest uplift per foot (N) | Largest compression per foot (N) | Largest shear per foot (N) | Total shear (N) |
|---|---|---|---|---|---|
| X | on grade, rigid (0.32) | 2 | 141 | 898 | 129 | 580 |
| X | on grade, flexible (0.62) | 2 | 342 | 1040 | 251 | 1124 |
| X | upper floor, rigid (0.48) | 2 | 248 | 974 | 194 | 870 |
| X | upper floor, flexible (1.36) | 6 | 839 | 1390 | 550 | 2465 |
| Y | on grade, rigid (0.32) | 4 | 190 | 834 | 134 | 580 |
| Y | on grade, flexible (0.62) | 4 | 437 | 934 | 261 | 1124 |
| Y | upper floor, rigid (0.48) | 4 | 322 | 877 | 202 | 870 |
| Y | upper floor, flexible (1.36) | 6 | 1085 | 1559 | 572 | 2465 |

## SEFA 8-M work surface (600 lb on the deck) and shelf (200 lb on the shelf)

| Bench | Surface | Load (N) | Deflection relative to the leg tops (mm) | Limit (mm) | Passes |
|---|---|---|---|---|---|
| as designed | deck | 2669 | 0.43 | 2.04 (span 735 mm / 360, at most 3.175 mm) | yes |
| as designed | shelf | 890 | 0.51 | 4.08 (span 735 mm / 180, at most 6.35 mm) | yes |
| recommended | deck | 2669 | 0.35 | 2.04 (span 735 mm / 360, at most 3.175 mm) | yes |
| recommended | shelf | 890 | 0.49 | 4.08 (span 735 mm / 180, at most 6.35 mm) | yes |

## Quartz tube: cell (tube seal) relative to the furnace bore, sideways and vertical

| Bench | Case | Relative motion (mm) | Clearance (mm) | Contact | Bending stress if the seal holds the tube's angle (MPa) | Times the 6.8 MPa design stress |
|---|---|---|---|---|---|---|
| as designed | H2 | 0.214 | 0.5 | no | 0.0 | 0.0 |
| as designed | C1 | 0.712 | 0.5 | yes | 40.8 | 6.0 |
| as designed | C2 | 0.327 | 0.5 | no | 0.0 | 0.0 |
| as designed | S0y x 0.62 | 0.249 | 0.5 | no | 0.0 | 0.0 |
| as designed | S0y x 1.36 | 0.545 | 0.5 | yes | 8.7 | 1.3 |
| recommended | H2 | 0.093 | 0.5 | no | 0.0 | 0.0 |
| recommended | C1 | 0.309 | 0.5 | no | 0.0 | 0.0 |
| recommended | C2 | 0.179 | 0.5 | no | 0.0 | 0.0 |
| recommended | S0y x 0.62 | 0.101 | 0.5 | no | 0.0 | 0.0 |
| recommended | S0y x 1.36 | 0.221 | 0.5 | no | 0.0 | 0.0 |

Cases: H2 150 N hand-off push along +Y at the gate face; C1 500 N collision along +Y there; C2 500 N along +X; S0y the 1 g sideways case scaled to 0.62 g (on grade) and 1.36 g (upper floor). Increments over the dead load (the dead-load offset is shimmed at installation).

Run time 9 s.
