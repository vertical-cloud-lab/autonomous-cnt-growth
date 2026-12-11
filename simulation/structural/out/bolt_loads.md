# Bolt loads: bracket-joint screws and brace-end screws (bolt_loads.py)

Simulation, not measured. Screw tension at the worst bracket joint = its largest moment / 17.5 mm (agent-proposed arm; the range is for 30 and 15 mm), one M6 screw and T-nut per gusset leg. Reference: item's permissible groove pull-out force for a standard 30 x 30 profile, 1750 N (McMaster's own value not found). Brace screws: the largest brace or knee axial force shared by two screws per end.

## as designed

| Case | Largest joint moment (N m) | Screw tension (N), range | Joints over 1,750 N | Largest brace force (N) | Per brace screw (N) |
|---|---|---|---|---|---|
| D: dead load | 2.7 | 155 (91 to 181) | 0 of 42 | - | - |
| H2: hand-off 150 N along +Y at the gate | 9.3 | 531 (310 to 620) | 0 of 42 | - | - |
| C1: collision 500 N along +Y at the gate | 29.5 | 1687 (984 to 1968) | 0 of 42 | - | - |
| C2: collision 500 N along +X at the gate | 17.1 | 976 (570 to 1139) | 0 of 42 | - | - |
| L1: leaning 890 N down, front edge | 5.8 | 331 (193 to 386) | 0 of 42 | - | - |
| L3: leaning 445 N along +Y, front edge | 26.4 | 1507 (879 to 1758) | 0 of 42 | - | - |
| B1: mobile base bump 1249 N along +Y | 72.8 | 4161 (2427 to 4854) | 8 of 42 | - | - |
| seismic 0.32 g along X, with D | 13.9 | 792 (462 to 924) | 0 of 42 | - | - |
| seismic 0.32 g along Y, with D | 19.6 | 1121 (654 to 1308) | 0 of 42 | - | - |
| seismic 0.62 g along X, with D | 25.7 | 1467 (856 to 1711) | 0 of 42 | - | - |
| seismic 0.62 g along Y, with D | 38.1 | 2178 (1270 to 2540) | 6 of 42 | - | - |
| seismic 1.36 g along X, with D | 54.8 | 3133 (1827 to 3655) | 8 of 42 | - | - |
| seismic 1.36 g along Y, with D | 84.5 | 4830 (2818 to 5635) | 12 of 42 | - | - |

## recommended

| Case | Largest joint moment (N m) | Screw tension (N), range | Joints over 1,750 N | Largest brace force (N) | Per brace screw (N) |
|---|---|---|---|---|---|
| D: dead load | 1.9 | 109 (63 to 127) | 0 of 46 | 44 (brace) | 22 |
| H2: hand-off 150 N along +Y at the gate | 2.3 | 131 (77 to 153) | 0 of 46 | 152 (brace) | 76 |
| C1: collision 500 N along +Y at the gate | 3.3 | 190 (111 to 222) | 0 of 46 | 511 (brace) | 255 |
| C2: collision 500 N along +X at the gate | 2.8 | 162 (95 to 189) | 0 of 46 | 405 (brace) | 202 |
| L1: leaning 890 N down, front edge | 5.6 | 321 (187 to 375) | 0 of 46 | 56 (brace) | 28 |
| L3: leaning 445 N along +Y, front edge | 1.9 | 107 (62 to 125) | 0 of 46 | 433 (brace) | 216 |
| B1: mobile base bump 6570 N along +Y | 26.4 | 1509 (880 to 1760) | 0 of 46 | 6748 (brace) | 3374 |
| seismic 0.32 g along X, with D | 2.7 | 155 (90 to 180) | 0 of 46 | 325 (brace) | 163 |
| seismic 0.32 g along Y, with D | 2.4 | 136 (80 to 159) | 0 of 46 | 330 (brace) | 165 |
| seismic 0.62 g along X, with D | 3.5 | 199 (116 to 232) | 0 of 46 | 588 (brace) | 294 |
| seismic 0.62 g along Y, with D | 3.8 | 215 (126 to 251) | 0 of 46 | 642 (brace) | 321 |
| seismic 1.36 g along X, with D | 6.4 | 367 (214 to 428) | 0 of 46 | 1256 (brace) | 628 |
| seismic 1.36 g along Y, with D | 7.2 | 410 (239 to 479) | 0 of 46 | 1410 (brace) | 705 |

Run time 6.1 s.
