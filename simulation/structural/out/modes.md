# Modes of the growth bench (modes.py, nominal parameters)

Simulation, not measured. Model: 5510 nodes, 3870 shells, 670 beams, 166.1 kg in total. Parameters: `BenchParams()` in bench_model.py (bracket joint 3000 N m/rad, pad 5e+06 N/m vertical and 200000 N/m horizontal, swivel pinned, plates on rails: bearing).

| Mode | f (Hz) | Effective mass X / Y / Z (%) | Kinetic energy by part |
|---|---|---|---|
| 1 | 4.08 | 0 / 84 / 0 | cell 29 %, gas panel 22 %, deck 22 % |
| 2 | 5.96 | 62 / 0 / 0 | cell 36 %, deck 25 %, furnace 14 % |
| 3 | 7.17 | 27 / 0 / 0 | gas panel 41 %, cell 26 %, deck 17 % |
| 4 | 10.93 | 1 / 1 / 0 | gas panel 53 %, deck 18 %, controls 11 % |
| 5 | 17.04 | 4 / 0 / 0 | pump 97 %, shelf 1 %, cell 1 % |
| 6 | 19.63 | 0 / 8 / 0 | pump 90 %, shelf 6 %, cell 2 % |
| 7 | 22.65 | 0 / 0 / 0 | camera 98 %, gas panel 1 %, cell 0 % |
| 8 | 23.97 | 0 / 0 / 0 | gas panel 87 %, cell 10 %, camera 2 % |
| 9 | 24.96 | 0 / 0 / 10 | camera 49 %, cell 32 %, gas panel 8 % |
| 10 | 25.82 | 0 / 0 / 9 | camera 47 %, cell 30 %, pump 9 % |
| 11 | 26.27 | 0 / 0 / 8 | pump 69 %, shelf 14 %, cell 10 % |
| 12 | 29.53 | 0 / 0 / 11 | cell 75 %, deck 14 %, gas panel 3 % |
| 13 | 31.34 | 0 / 0 / 12 | cell 64 %, deck 17 %, camera 4 % |
| 14 | 33.12 | 0 / 4 / 2 | controls 49 %, shelf 20 %, frame 8 % |
| 15 | 37.48 | 6 / 0 / 1 | shelf 51 %, controls 25 %, frame 12 % |
| 16 | 41.34 | 0 / 0 / 0 | pump 97 %, shelf 2 %, frame 0 % |
| 17 | 44.54 | 0 / 1 / 13 | shelf 29 %, controls 22 %, gas panel 18 % |
| 18 | 45.43 | 0 / 1 / 22 | shelf 23 %, furnace 18 %, controls 16 % |
| 19 | 50.30 | 0 / 0 / 1 | gas panel 82 %, controls 9 %, deck 3 % |
| 20 | 51.60 | 0 / 0 / 3 | gas panel 46 %, furnace 22 %, deck 14 % |
| 21 | 55.17 | 0 / 0 / 0 | gas panel 37 %, controls 21 %, shelf 18 % |
| 22 | 58.72 | 0 / 0 / 0 | shelf 26 %, controls 26 %, pump 19 % |
| 23 | 59.69 | 0 / 0 / 0 | shelf 68 %, pump 18 %, frame 6 % |
| 24 | 63.13 | 0 / 0 / 0 | shelf 63 %, pump 23 %, frame 7 % |
| 25 | 64.26 | 0 / 0 / 1 | shelf 54 %, pump 30 %, frame 6 % |
| 26 | 66.58 | 0 / 0 / 0 | camera 99 %, shelf 0 %, gas panel 0 % |
| 27 | 72.60 | 0 / 0 / 0 | pump 89 %, shelf 6 %, controls 3 % |
| 28 | 78.27 | 0 / 0 / 1 | gas panel 33 %, deck 20 %, furnace 15 % |
| 29 | 81.69 | 0 / 0 / 0 | gas panel 57 %, furnace 12 %, deck 10 % |
| 30 | 85.05 | 0 / 0 / 0 | gas panel 81 %, controls 9 %, deck 3 % |

Mesh convergence (plate size h; the rails take the plate's grid lines):

| h (mm) | Nodes | Modes 1 to 8 (Hz) | Largest change vs the finest, modes 1 to 12 (%) |
|---|---|---|---|
| 60 | 2605 | 3.96, 5.81, 7.09, 10.97, 17.05, 19.61, 22.65, 24.96 | 4.69 |
| 45 | 3436 | 3.98, 5.85, 7.11, 10.95, 17.04, 19.61, 22.65, 24.57 | 4.12 |
| 30 | 5510 | 4.08, 5.96, 7.17, 10.93, 17.04, 19.63, 22.65, 23.97 | 1.65 |
| 20 | 9099 | 4.15, 6.04, 7.22, 10.92, 17.04, 19.63, 22.64, 23.84 | 0.00 |
