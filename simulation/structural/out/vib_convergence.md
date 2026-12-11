# Convergence of the floor response in modes and frequency grid (vib_convergence.py)

Simulation. A: upper floor, VC-A envelope, damping 0.005, worst of the three floor axes. vib.py uses 80 modes and 3000 points.

| Bench | Modes (highest, Hz) | Grid points | Image Z (um) | Image X (um) | Top port Z (mm/s2) | Largest change against 120 modes (%) |
|---|---|---|---|---|---|---|
| as designed | 40 (122) | 3000 | 20.523 | 15.210 | 153.97 | 0.01 |
| as designed | 60 (186) | 3000 | 20.523 | 15.210 | 153.97 | 0.00 |
| as designed | 80 (245) | 3000 | 20.523 | 15.210 | 153.98 | 0.00 |
| as designed | 80 (245) | 12000 | 20.523 | 15.209 | 153.98 | 0.00 |
| as designed | 120 (346) | 3000 | 20.523 | 15.210 | 153.98 | 0.00 |
| recommended | 40 (134) | 3000 | 5.688 | 3.740 | 147.01 | 0.00 |
| recommended | 60 (199) | 3000 | 5.688 | 3.740 | 147.02 | 0.00 |
| recommended | 80 (255) | 3000 | 5.688 | 3.740 | 147.02 | 0.00 |
| recommended | 80 (255) | 12000 | 5.688 | 3.740 | 147.75 | 0.50 |
| recommended | 120 (343) | 3000 | 5.688 | 3.740 | 147.02 | 0.00 |

Run time 24.3 s.
