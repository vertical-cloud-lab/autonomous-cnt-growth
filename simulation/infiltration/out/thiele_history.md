# C2H4 Thiele modulus through the fill (simulation)

phi = H sqrt(<S_v k_s> / <D_eff>) for C2H4, central inputs, REQ-312 recipe at 86 kPa; at 0, 50 and 90 % of the time to seal. Below about 1 the C2H4 deposit is reaction-limited (uniform); above it, diffusion-limited. No value at the seal itself: the closing top layer's D_eff goes to zero, so the harmonic mean sends phi to infinity by construction.

| T (C) | forest | scenario | seal (min) | phi at 0 / 50 / 90 % |
|---|---|---|---|---|
| 900 | 300 µm | hot-wall furnace (BYU-like) | 12 | 0.039 / 0.27 / 0.61 |
| 900 | 300 µm | cold-wall, preheater on | 15 | 0.034 / 0.25 / 0.58 |
| 900 | 300 µm | cold-wall, preheater off | 20 | 0.034 / 0.35 / 1.1 |
| 900 | 2000 µm | hot-wall furnace (BYU-like) | 15 | 0.26 / 1.6 / 3 |
| 900 | 2000 µm | cold-wall, preheater on | 32 | 0.13 / 0.95 / 2.2 |
| 900 | 2000 µm | cold-wall, preheater off | 49 | 0.13 / 1.6 / 4.5 |
| 850 | 300 µm | hot-wall furnace (BYU-like) | 40 | 0.023 / 0.18 / 0.44 |
| 850 | 300 µm | cold-wall, preheater on | 47 | 0.021 / 0.17 / 0.44 |
| 850 | 300 µm | cold-wall, preheater off | 57 | 0.021 / 0.21 / 0.74 |
| 850 | 2000 µm | hot-wall furnace (BYU-like) | 45 | 0.16 / 1.1 / 2.5 |
| 850 | 2000 µm | cold-wall, preheater on | 96 | 0.081 / 0.88 / 2.8 |
| 850 | 2000 µm | cold-wall, preheater off | 120 | 0.081 / 1.4 / 4 |

Run time 2.8 s. Command: `python thiele_history.py`.
