# Uncertainty sweep of the braced and anchored bench R0 (study_recommended.py)

Simulation, not measured. R0 = diagonals D1, floor anchors, gas panel knees, 30 x 60 rails under the cell stands; one input changed at a time; plate mesh h = 30 mm.

| Configuration | f1 to f6 (Hz) | First three modes (part, direction) | Gate face along Y (N/mm) | Substrate under 150 N push (mm) | Furnace bore minus tube seal under 500 N, Y (mm) | First foot unloads at (g), X / Y |
|---|---|---|---|---|---|---|
| R0 nominal | 14.2, 18.6, 20.7, 21.9, 23.4, 23.5 | 14.2 gas panel Y; 18.6 pump X; 20.7 cell Y | 983 | 0.150 | -0.307 | 0.16 / 0.13 |
| joint 0.5 kN m/rad | 14.0, 18.5, 20.3, 21.7, 23.2, 23.4 | 14.0 gas panel Y; 18.5 pump X; 20.3 cell Y | 949 | 0.155 | -0.318 | 0.15 / 0.13 |
| joint 20 kN m/rad | 14.4, 18.6, 21.4, 22.2, 23.5, 23.9 | 14.4 gas panel Y; 18.6 pump X; 21.4 cell Y | 1041 | 0.141 | -0.292 | 0.17 / 0.13 |
| joint rigid | 14.6, 18.7, 21.9, 22.3, 23.6, 24.3 | 14.6 gas panel Y; 18.7 pump X; 21.9 cell Y | 1105 | 0.133 | -0.276 | 0.17 / 0.13 |
| joint translation 5e6 | 13.5, 18.4, 18.6, 20.6, 22.9, 23.2 | 13.5 gas panel Y; 18.4 pump Y; 18.6 pump Y | 827 | 0.179 | -0.334 | 0.14 / 0.13 |
| brace ends 5e6 N/m | 12.3, 17.0, 18.0, 18.8, 22.8, 23.3 | 12.3 gas panel Y; 17.0 cell Y; 18.0 cell X | 732 | 0.202 | -0.317 | 0.16 / 0.12 |
| brace ends 1e8 N/m | 15.0, 18.6, 22.1, 22.4, 23.6, 24.7 | 15.0 gas panel Y; 18.6 pump X; 22.1 cell Y | 1092 | 0.135 | -0.304 | 0.17 / 0.15 |
| anchor rotation 5e3 N m/rad | 14.1, 18.5, 19.6, 21.1, 23.0, 23.4 | 14.1 gas panel Y; 18.5 pump X; 19.6 cell Y | 919 | 0.160 | -0.308 | 0.15 / 0.12 |
| anchor rotation 1e5 N m/rad | 14.3, 18.6, 21.6, 22.2, 23.4, 24.1 | 14.3 gas panel Y; 18.6 pump X; 21.6 cell Y | 1030 | 0.143 | -0.307 | 0.16 / 0.13 |
| bearing 2e7 | 14.2, 18.6, 20.4, 21.8, 23.3, 23.5 | 14.2 gas panel Y; 18.6 pump X; 20.4 cell Y | 922 | 0.160 | -0.340 | 0.16 / 0.13 |
| plates composite | 14.8, 18.7, 22.4, 22.9, 24.1, 25.2 | 14.8 gas panel Y; 18.7 pump X; 22.4 camera X | 1359 | 0.108 | -0.196 | 0.18 / 0.14 |
| furnace 18 kg | 14.2, 18.6, 21.3, 22.1, 23.5, 23.9 | 14.2 gas panel Y; 18.6 pump X; 21.3 cell Y | 983 | 0.150 | -0.307 | 0.16 / 0.13 |

Range over the sweep: first mode 12.3 to 15.0 Hz; gate face 732 to 1359 N/mm; cell against the furnace bore under 500 N 0.196 to 0.340 mm (clearance 0.5 mm).

Bases of the bounds:

- R0 nominal: study.R0 at h = 30
- joint 0.5 kN m/rad: findings_A 4.2: low end
- joint 20 kN m/rad: findings_A 4.2: high end
- joint rigid: bound
- joint translation 5e6: agent-proposed bound
- brace ends 5e6 N/m: agent-proposed bound (nominal 2e7: two M6 screws per end in T-nuts)
- brace ends 1e8 N/m: agent-proposed bound
- anchor rotation 5e3 N m/rad: agent-proposed bound (nominal 2e4: base plate on two anchors)
- anchor rotation 1e5 N m/rad: agent-proposed bound
- bearing 2e7: agent-proposed bound
- plates composite: bound
- furnace 18 kg: repo part.yaml (S50-LVT manual) instead of MTI's 35 kg

Run time 117 s.
