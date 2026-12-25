### Each fix alone in the facility: `proposed+qnipv`, daily plan, the seed's ready day + 20 operating days

Rows per mode (seeds): both fixes 4 (0, 1, 2, 11); pending fix alone (old list) 11 (0, 1, 2, 3, 5, 6, 7, 8, 9, 10, 11); search fix alone (old pending) 0 (none); both faults (main at ade0b72) 11 (0, 1, 2, 3, 5, 6, 7, 8, 9, 10, 11).

Left out, no stripe measured in the window (nothing to model): `twin_proposed+random_s4_104d` (runs_aborted 10, results 10, gas_out_argon 1); `twin_proposed+qnipv~list-w24_s4_104d` (runs_aborted 5, results 5, gas_out_argon 1); `twin_proposed+qnipv~old-w24_s4_104d` (runs_aborted 5, results 5, gas_out_argon 1).

| Mode | model's recommendation, % of max | held-out RMSE of ln H | 90 % interval coverage | best recipe tested, % of max | forests tested | runs pending at a decision (mean) | decisions | row CPU s |
|---|---|---|---|---|---|---|---|---|
| both fixes | 20.5 | 0.572 | 0.855 | 20.0 | 278 | 3 | 36 | 1699 |
| pending fix alone (old list) | 31.5 | 0.559 | 0.871 | 26.7 | 277 | 2 | 35 | 562 |
| both faults (main at ade0b72) | 23.7 | 0.580 | 0.867 | 22.9 | 277 | 131 | 33 | 709 |
| reference: random search (11 seeds) | 23.8 | 0.596 | 0.854 | 21.9 | 282 | 0 | 271 | 41 |

Medians over each mode's seeds. Paired changes (new minus old, on the seeds both have; the interval is a bootstrap 95 % interval of the mean change):

| What the pair isolates | Seeds | Recommendation, % of max | Model error (RMSE ln H) | Coverage | Best tested, % of max | Forests tested | Runs pending (mean) |
|---|---|---|---|---|---|---|---|
| the pending fix, with the old candidate list (list − old) | 11 | +6.7 [0.5, 13.2]; better in 7 of 11 | -0.003 [-0.023, 0.021]; better in 6 of 11 | +0.010 [-0.008, 0.027]; better in 7 of 11 | +3.9 [-1.0, 8.6]; better in 8 of 11 | -0 [-2, 2]; better in 5 of 11 | -127 [-141, -112] |
| the search fix, with the pending fix (both − list) | 4 | -6.5 [-21.7, 5.3]; better in 2 of 4 | +0.035 [-0.000, 0.071]; better in 1 of 4 | -0.018 [-0.045, 0.012]; better in 1 of 4 | -4.6 [-14.8, 1.8]; better in 1 of 4 | +7 [2, 16]; better in 4 of 4 | +1 [-0, 1] |
| both fixes together (both − old) | 4 | +0.5 [-10.4, 11.4]; better in 2 of 4 | +0.016 [-0.015, 0.047]; better in 1 of 4 | -0.017 [-0.032, 0.009]; better in 1 of 4 | -1.5 [-8.8, 5.9]; better in 2 of 4 | +6 [1, 12]; better in 4 of 4 | -129 [-158, -95] |
