# Uncertainty sweep and bracing study (study.py)

Simulation, not measured. One input changed at a time (part 1), then design options (part 2). Plate mesh h = 30 mm. Static responses are increments over the dead load. Gate face: the carrier seat at the gate valve's face, where the robot hands off.

## Part 1: uncertain inputs, bench as designed

| Configuration | f1 to f6 (Hz) | First three modes (part, direction) | Gate face along Y (N/mm) | Substrate under 150 N push (mm) | Furnace bore minus tube seal under 500 N, Y (mm) | First foot unloads at (g), X / Y |
|---|---|---|---|---|---|---|
| nominal | 4.0, 5.8, 7.2, 10.9, 17.9, 20.6 | 4.0 furnace Y; 5.8 cell X; 7.2 gas panel X | 72 | 2.079 | -0.712 | 0.29 / 0.17 |
| joint 0.5 kN m/rad | 2.8, 4.4, 5.2, 7.1, 17.8, 19.3 | 2.8 furnace Y; 4.4 cell X; 5.2 gas panel X | 38 | 3.977 | -0.881 | 0.26 / 0.19 |
| joint 1 kN m/rad | 3.1, 4.8, 5.9, 8.3, 17.8, 20.5 | 3.1 furnace Y; 4.8 cell X; 6.0 gas panel X | 46 | 3.282 | -0.825 | 0.27 / 0.18 |
| joint 7 kN m/rad | 4.5, 6.4, 8.0, 12.2, 18.0, 20.7 | 4.5 furnace Y; 6.4 cell X; 8.0 gas panel X | 92 | 1.621 | -0.660 | 0.30 / 0.16 |
| joint 20 kN m/rad | 5.3, 7.1, 8.9, 13.4, 18.0, 20.9 | 5.3 cell Y; 7.1 cell X; 8.9 gas panel X | 122 | 1.228 | -0.607 | 0.31 / 0.16 |
| joint rigid | 6.1, 7.8, 9.8, 14.4, 18.1, 21.0 | 6.1 cell Y; 7.8 cell X; 9.8 gas panel X | 155 | 0.963 | -0.557 | 0.32 / 0.16 |
| joint out-of-plane 0.1 | 3.9, 5.8, 7.2, 10.8, 17.9, 20.6 | 3.9 furnace Y; 5.8 cell X; 7.2 gas panel X | 71 | 2.119 | -0.720 | 0.29 / 0.17 |
| joint out-of-plane 1.0 | 4.0, 5.8, 7.3, 11.0, 17.9, 20.6 | 4.0 furnace Y; 5.8 cell X; 7.3 gas panel X | 73 | 2.042 | -0.699 | 0.29 / 0.17 |
| joint translation 5e6 | 3.7, 5.5, 6.9, 10.6, 17.8, 20.4 | 3.7 furnace Y; 5.5 cell X; 7.0 gas panel X | 63 | 2.380 | -0.770 | 0.28 / 0.16 |
| joint translation 1e8 | 4.2, 6.0, 7.4, 11.1, 17.9, 20.7 | 4.2 furnace Y; 6.0 cell X; 7.4 gas panel X | 79 | 1.886 | -0.686 | 0.29 / 0.17 |
| pad shear 5e4 | 3.5, 4.7, 6.1, 10.4, 16.2, 16.8 | 3.5 furnace Y; 4.7 cell X; 6.1 gas panel X | 59 | 2.540 | -0.767 | 0.29 / 0.17 |
| pad shear 1e6 | 4.1, 6.1, 7.7, 11.2, 18.4, 22.5 | 4.1 furnace Y; 6.1 cell X; 7.7 gas panel X | 77 | 1.954 | -0.695 | 0.29 / 0.17 |
| pad vertical 1e6 | 3.8, 5.5, 7.1, 10.9, 17.7, 19.8 | 3.8 cell Y; 5.5 cell X; 7.1 gas panel X | 64 | 2.346 | -0.732 | 0.35 / 0.19 |
| pad vertical 2e7 | 4.0, 5.8, 7.3, 10.9, 17.9, 20.6 | 4.0 furnace Y; 5.8 cell X; 7.3 gas panel X | 74 | 2.028 | -0.709 | 0.27 / 0.16 |
| swivel locked | 4.2, 6.0, 7.5, 11.1, 17.9, 20.7 | 4.2 furnace Y; 6.0 cell X; 7.5 gas panel X | 80 | 1.860 | -0.690 | 0.31 / 0.19 |
| plates composite | 4.2, 6.0, 7.4, 11.2, 18.0, 20.9 | 4.2 furnace Y; 6.0 cell X; 7.4 gas panel X | 81 | 1.849 | -0.508 | 0.30 / 0.17 |
| bearing 2e7 | 3.8, 5.7, 7.1, 10.8, 17.9, 20.6 | 3.9 furnace Y; 5.7 cell X; 7.1 gas panel X | 68 | 2.200 | -0.736 | 0.28 / 0.17 |
| furnace 18 kg | 4.2, 6.1, 7.3, 11.2, 17.9, 20.6 | 4.2 cell Y; 6.1 cell X; 7.3 gas panel X | 72 | 2.079 | -0.712 | 0.30 / 0.16 |
| pump feet 5e4 | 4.0, 5.8, 7.2, 9.5, 10.9, 11.8 | 4.0 furnace Y; 5.8 cell X; 7.2 gas panel X | 72 | 2.079 | -0.712 | 0.29 / 0.17 |
| pump feet 1e6 | 4.0, 5.8, 7.2, 10.9, 22.6, 24.2 | 4.0 furnace Y; 5.8 cell X; 7.2 gas panel X | 72 | 2.079 | -0.712 | 0.29 / 0.17 |
| post joints 5e2 | 4.0, 5.8, 7.2, 10.9, 12.3, 14.5 | 4.0 furnace Y; 5.8 cell X; 7.2 gas panel X | 72 | 2.079 | -0.712 | 0.29 / 0.17 |
| post joints 1e4 | 4.0, 5.8, 7.2, 10.9, 17.9, 20.6 | 4.0 furnace Y; 5.8 cell X; 7.2 gas panel X | 72 | 2.079 | -0.712 | 0.29 / 0.17 |

Bases of the bounds:

- nominal: BenchParams() at h = 30
- joint 0.5 kN m/rad: findings_A 4.2: low end (Kopets' measured brackets back-calculate to 0.15 to 0.64)
- joint 1 kN m/rad: findings_A 4.2 sweep
- joint 7 kN m/rad: findings_A 4.2 sweep
- joint 20 kN m/rad: findings_A 4.2: high end
- joint rigid: bound
- joint out-of-plane 0.1: agent-proposed bound
- joint out-of-plane 1.0: agent-proposed bound
- joint translation 5e6: agent-proposed bound
- joint translation 1e8: agent-proposed bound
- pad shear 5e4: natural rubber pad, G 0.3 MPa class (agent-proposed bound)
- pad shear 1e6: pad slips to steel-on-floor friction contact (agent-proposed bound)
- pad vertical 1e6: agent-proposed bound
- pad vertical 2e7: agent-proposed bound
- swivel locked: swivel friction-locked (bound)
- plates composite: plates bonded to the rails in shear (bound)
- bearing 2e7: agent-proposed bound
- furnace 18 kg: repo part.yaml (S50-LVT manual) instead of MTI's 35 kg page value
- pump feet 5e4: agent-proposed bound
- pump feet 1e6: agent-proposed bound
- post joints 5e2: agent-proposed bound
- post joints 1e4: agent-proposed bound

## Part 2: bracing, base and mounting options

| Configuration | f1 to f6 (Hz) | First three modes (part, direction) | Gate face along Y (N/mm) | Substrate under 150 N push (mm) | Furnace bore minus tube seal under 500 N, Y (mm) | First foot unloads at (g), X / Y |
|---|---|---|---|---|---|---|
| as designed | 4.0, 5.8, 7.2, 10.9, 17.9, 20.6 | 4.0 furnace Y; 5.8 cell X; 7.2 gas panel X | 72 | 2.079 | -0.712 | 0.29 / 0.17 |
| knee braces, top ring | 5.5, 6.9, 8.4, 11.7, 18.1, 21.3 | 5.5 gas panel Y; 6.9 cell X; 8.4 gas panel Y | 133 | 1.122 | -0.584 | 0.34 / 0.16 |
| knee braces, both rings | 7.3, 8.4, 9.8, 14.5, 18.3, 21.7 | 7.3 gas panel Y; 8.4 cell X; 9.8 gas panel Y | 242 | 0.615 | -0.515 | 0.27 / 0.17 |
| diagonals D1 | 8.1, 10.3, 10.6, 16.6, 18.8, 22.5 | 8.1 gas panel Y; 10.3 cell X; 10.6 cell Y | 328 | 0.453 | -0.511 | 0.28 / 0.20 |
| diagonals, all six panels | 8.1, 10.6, 10.8, 16.8, 18.9, 22.5 | 8.1 gas panel Y; 10.6 cell Y; 10.8 cell X | 332 | 0.447 | -0.505 | 0.43 / 0.22 |
| anchored feet | 5.4, 7.7, 8.8, 12.5, 18.6, 22.7 | 5.4 gas panel Y; 7.7 cell X; 8.8 gas panel X | 129 | 1.159 | -0.613 | 0.35 / 0.27 |
| D1 + anchored | 8.9, 18.6, 19.3, 21.1, 22.8, 23.3 | 8.9 gas panel Y; 18.6 pump X; 19.3 cell Y | 757 | 0.194 | -0.459 | 0.16 / 0.13 |
| D1 + anchored + gas knee | 14.2, 18.6, 19.5, 21.2, 22.9, 23.3 | 14.2 gas panel Y; 18.6 pump X; 19.5 cell Y | 757 | 0.194 | -0.459 | 0.16 / 0.13 |
| R0 = D1 + anchored + gas knee + stand rails | 14.2, 18.6, 20.7, 21.9, 23.4, 23.5 | 14.2 gas panel Y; 18.6 pump X; 20.7 cell Y | 983 | 0.150 | -0.307 | 0.16 / 0.13 |
| R0 + knee braces, top ring | 14.4, 18.6, 21.2, 22.1, 23.5, 23.8 | 14.4 gas panel Y; 18.6 pump X; 21.2 cell Y | 1077 | 0.137 | -0.271 | 0.16 / 0.14 |
| R0 + pump isolation kit | 4.2, 5.3, 9.5, 9.7, 14.2, 15.6 | 4.2 pump X; 5.3 pump Y; 9.5 pump X | 983 | 0.150 | -0.307 | 0.16 / 0.13 |
| R0 + pump on the floor | 14.2, 20.8, 21.9, 23.5, 25.8, 30.2 | 14.2 gas panel Y; 20.8 cell Y; 21.9 camera X | 983 | 0.150 | -0.307 | 0.16 / 0.13 |
| recommended: R0 + pump isolation + pedestal post | 4.2, 5.3, 9.5, 9.7, 14.2, 15.6 | 4.2 pump X; 5.3 pump Y; 9.5 pump X | 983 | 0.150 | -0.307 | 0.16 / 0.13 |
| recommended, camera carried by the cell | 4.2, 5.3, 9.5, 9.7, 14.2, 15.6 | 4.2 pump X; 5.3 pump Y; 9.5 pump X | 979 | 0.150 | -0.309 | 0.16 / 0.13 |
| R0 without anchoring (leveling mounts) | 9.2, 10.3, 13.8, 18.2, 18.8, 22.7 | 9.2 cell Y; 10.3 cell X; 13.8 gas panel Y | 365 | 0.408 | -0.357 | 0.28 / 0.20 |

What each option is:

- as designed: BenchParams()
- knee braces, top ring: 45 deg braces, 150 mm legs, under the deck (not in the back-left bay)
- knee braces, both rings: as above, also above the shelf ring
- diagonals D1: back-right and front-left bays and both ends, shelf ring to top ring
- diagonals, all six panels: bound: the back-left one would hit the controls enclosure's hanger rails
- anchored feet: floor-mount base plates bolted to the slab instead of leveling mounts
- D1 + anchored + gas knee: knee braces at the two gas panel posts
- R0 = D1 + anchored + gas knee + stand rails: two 30 x 60 class cross rails under the cell stands
- R0 + pump isolation kit: pump on soft mounts, 9376 N/m per foot (10 Hz vertical)
- R0 + pump on the floor: pump off the bench
- recommended: R0 + pump isolation + pedestal post: Ø1 in. stainless pedestal post for the camera
- recommended, camera carried by the cell: the post's base on a bracket from the cell stands
- R0 without anchoring (leveling mounts): if the slab cannot be drilled

Run time 349 s.
