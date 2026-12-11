# Modes of the growth bench (modes.py, nominal parameters)

Simulation, not measured. Model: 5511 nodes, 3870 shells, 670 beams, 181.5 kg in total. Parameters: `BenchParams()` in bench_model.py (bracket joint 3500 N m/rad, pad 5e+06 N/m vertical and 200000 N/m horizontal, swivel pinned, plates on rails: bearing).

| Mode | f (Hz) | Effective mass X / Y / Z (%) | Kinetic energy by part |
|---|---|---|---|
| 1 | 3.96 | 0 / 86 / 0 | furnace 27 %, cell 26 %, deck 20 % |
| 2 | 5.77 | 73 / 0 / 0 | cell 32 %, furnace 25 %, deck 23 % |
| 3 | 7.23 | 17 / 0 / 0 | gas panel 40 %, cell 27 %, deck 17 % |
| 4 | 10.91 | 1 / 1 / 0 | gas panel 57 %, deck 14 %, furnace 12 % |
| 5 | 17.90 | 3 / 0 / 0 | pump 97 %, shelf 1 %, cell 0 % |
| 6 | 20.61 | 0 / 7 / 0 | pump 90 %, shelf 6 %, cell 2 % |
| 7 | 22.62 | 0 / 0 / 0 | camera 97 %, cell 1 %, gas panel 1 % |
| 8 | 24.19 | 0 / 0 / 4 | cell 46 %, gas panel 38 %, camera 9 % |
| 9 | 24.69 | 0 / 0 / 5 | gas panel 59 %, cell 21 %, camera 11 % |
| 10 | 25.56 | 0 / 0 / 1 | camera 80 %, cell 14 %, furnace 2 % |
| 11 | 27.61 | 0 / 0 / 18 | pump 76 %, shelf 15 %, cell 6 % |
| 12 | 29.00 | 0 / 0 / 5 | cell 71 %, deck 13 %, pump 5 % |
| 13 | 31.17 | 0 / 0 / 16 | cell 67 %, deck 17 %, camera 4 % |
| 14 | 32.66 | 0 / 3 / 1 | controls 57 %, shelf 17 %, frame 8 % |
| 15 | 38.23 | 5 / 0 / 2 | shelf 47 %, controls 29 %, frame 12 % |
| 16 | 40.02 | 0 / 0 / 35 | furnace 57 %, deck 22 %, gas panel 9 % |
| 17 | 43.44 | 0 / 0 / 0 | pump 97 %, shelf 2 %, frame 1 % |
| 18 | 46.07 | 0 / 2 / 0 | shelf 47 %, controls 21 %, pump 12 % |
| 19 | 49.58 | 0 / 0 / 1 | gas panel 44 %, controls 29 %, shelf 8 % |
| 20 | 50.01 | 0 / 0 / 1 | gas panel 89 %, controls 4 %, furnace 3 % |
| 21 | 55.13 | 0 / 0 / 0 | gas panel 53 %, controls 20 %, shelf 12 % |
| 22 | 58.73 | 0 / 0 / 1 | shelf 33 %, controls 24 %, pump 15 % |
| 23 | 62.12 | 0 / 0 / 1 | shelf 88 %, pump 3 %, frame 3 % |
| 24 | 65.24 | 0 / 0 / 0 | pump 53 %, shelf 35 %, frame 7 % |
| 25 | 66.48 | 0 / 0 / 0 | camera 92 %, shelf 3 %, furnace 2 % |
| 26 | 67.49 | 0 / 0 / 2 | shelf 37 %, pump 22 %, furnace 12 % |
| 27 | 72.43 | 0 / 0 / 0 | furnace 31 %, shelf 22 %, deck 15 % |
| 28 | 76.41 | 0 / 0 / 0 | pump 80 %, shelf 9 %, controls 5 % |
| 29 | 77.59 | 0 / 0 / 0 | furnace 34 %, deck 20 %, gas panel 16 % |
| 30 | 80.89 | 0 / 0 / 0 | gas panel 68 %, controls 10 %, furnace 9 % |

Mesh convergence (plate size h; the rails take the plate's grid lines):

| h (mm) | Nodes | Modes 1 to 8 (Hz) | Largest change vs the finest, modes 1 to 12 (%) |
|---|---|---|---|
| 60 | 2606 | 3.86, 5.65, 7.15, 10.99, 17.90, 20.60, 22.63, 24.55 | 4.57 |
| 45 | 3437 | 3.88, 5.69, 7.17, 10.95, 17.90, 20.60, 22.62, 24.43 | 3.08 |
| 30 | 5511 | 3.96, 5.77, 7.23, 10.91, 17.90, 20.61, 22.62, 24.19 | 1.13 |
| 20 | 9100 | 4.02, 5.83, 7.28, 10.87, 17.90, 20.61, 22.62, 24.11 | 1.15 |
| 15 | 14732 | 3.98, 5.76, 7.22, 10.79, 17.89, 20.61, 22.62, 24.01 | 0.00 |
