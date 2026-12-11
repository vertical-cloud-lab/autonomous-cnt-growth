# Fill against the preheater's gas residence (simulation)

Cold-wall cell, central inputs, REQ-312 recipe at 86 kPa. The capping precursor scales linearly with the residence (`params.x_matured`), which assumes it forms in the hot gas (README item 1). 0.05 s is the preheater off; 0.71 to 0.99 s is the MTI furnace of docs/overview.md section 7a, item 1; 1.5 s is this folder's preheater-on case.

| T (C) | forest | 0.05 s | 0.71 s | 0.88 s | 0.99 s | 1.5 s | 3 s |
|---|---|---|---|---|---|---|---|
| 900 | 300 µm | 0.97 | 0.89 | 0.87 | 0.86 | 0.81 | 0.67 |
| 900 | 2000 µm | 0.85 | 0.79 | 0.78 | 0.76 | 0.71 | 0.55 |
| 850 | 300 µm | 0.99 | 0.95 | 0.94 | 0.93 | 0.91 | 0.83 |
| 850 | 2000 µm | 0.97 | 0.95 | 0.94 | 0.94 | 0.91 | 0.84 |

Values are the fill fraction when the top seals (1 is a uniform fill).

Run time 2.5 s. Command: `python preheat_residence.py`.
