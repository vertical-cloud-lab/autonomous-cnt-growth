# The campaign engine's search fix in the stand-ins (issue 72, 2026-12-25)

Made by `twin/report/search_fix.py` from `out_engine_fix/rows/` (this run) and `out/standin/rows/` (child 6's committed rows). Stand-in labs on the campaign run's virtual lab; simulated and preliminary. Medians over seeds with the interquartile range; effects are means of paired differences (new minus old) with paired-bootstrap 95 % intervals.

## The old search reproduces child 6's rows on this runner

- `auto~list`: 16 of 16 seeds identical to the committed rows up to 2 years (every recommendation, quality checkpoint and yearly count).
- `conv_bo~list`: 16 of 16 seeds identical to the committed rows up to 5 years (every recommendation, quality checkpoint and yearly count).

## Year 1, every arm that reaches it

| Arm | Seeds | Best recipe's true height | Within 5 % | Model error, held-out furnace recipes | the same, all ten inputs | Truths inside the 90 % interval (furnace recipes) | Tested forests | Cost per tested forest, with capital | the same, without capital |
|---|---|---|---|---|---|---|---|---|---|
| Cell, optimizer (each pick optimized) | 16 | 83 % (79 % to 85 %) | 0 of 16 | 69 % (60 % to 77 %) | 61 % (59 % to 64 %) | 78 % (73 % to 84 %) | 2,226 (2,134 to 2,306) | $66 ($64 to $68) | $35 |
| Cell, optimizer (old candidate list) | 16 | 86 % (84 % to 87 %) | 0 of 16 | 51 % (48 % to 57 %) | 46 % (45 % to 49 %) | 84 % (81 % to 87 %) | 2,406 (2,301 to 2,516) | $61 ($59 to $63) | $32 |
| Cell, random search | 16 | 52 % (42 % to 61 %) | 0 of 16 | 39 % (38 % to 44 %) | 41 % (40 % to 42 %) | 80 % (76 % to 84 %) | 2,338 (2,243 to 2,406) | $67 ($66 to $69) | $38 |
| Cell, one factor at a time | 16 | 86 % (84 % to 88 %) | 2 of 16 | 128 % (112 % to 170 %) | 199 % (171 % to 245 %) | 65 % (48 % to 70 %) | 3,014 (2,908 to 3,132) | $47 ($46 to $48) | $25 |
| Furnace, water not set, one factor at a time | 16 | 15 % (15 % to 15 %) | 0 of 16 | 155 % (118 % to 196 %) | 328 % (293 % to 352 %) | 84 % (81 % to 91 %) | 249 (245 to 256) | $257 ($248 to $262) | $247 |
| Furnace, water set (bubbler), one factor at a time | 16 | 94 % (90 % to 95 %) | 5 of 16 | 179 % (119 % to 223 %) | 378 % (333 % to 468 %) | 85 % (81 % to 91 %) | 250 (242 to 258) | $257 ($248 to $263) | $248 |
| Furnace, optimizer (each pick optimized) | 16 | 13 % (11 % to 15 %) | 0 of 16 | 48 % (42 % to 117 %) | 750 % (618 % to 1,103 %) | 82 % (75 % to 89 %) | 186 (180 to 194) | $331 ($317 to $341) | $319 |
| Furnace, optimizer (old candidate list) | 16 | 15 % (13 % to 15 %) | 0 of 16 | 35 % (33 % to 39 %) | 1,031 % (608 % to 4,617 %) | 81 % (77 % to 85 %) | 200 (192 to 203) | $310 ($306 to $324) | $299 |

## Year 2, every arm that reaches it

| Arm | Seeds | Best recipe's true height | Within 5 % | Model error, held-out furnace recipes | the same, all ten inputs | Truths inside the 90 % interval (furnace recipes) | Tested forests | Cost per tested forest, with capital | the same, without capital |
|---|---|---|---|---|---|---|---|---|---|
| Cell, optimizer (old candidate list) | 16 | 87 % (86 % to 88 %) | 0 of 16 | 64 % (57 % to 67 %) | 49 % (47 % to 51 %) | 67 % (65 % to 74 %) | 3,603 (3,418 to 3,810) | $43 ($42 to $45) | $24 |
| Cell, random search | 16 | 57 % (50 % to 68 %) | 0 of 16 | 38 % (37 % to 42 %) | 38 % (38 % to 40 %) | 83 % (76 % to 86 %) | 2,984 (2,856 to 3,173) | $60 ($57 to $61) | $37 |
| Cell, one factor at a time | 16 | 88 % (86 % to 89 %) | 3 of 16 | 108 % (89 % to 157 %) | 195 % (165 % to 230 %) | 54 % (46 % to 60 %) | 3,710 (3,522 to 3,988) | $42 ($41 to $44) | $24 |
| Furnace, water not set, one factor at a time | 16 | 15 % (15 % to 15 %) | 0 of 16 | 224 % (157 % to 440 %) | 451 % (343 % to 698 %) | 69 % (42 % to 82 %) | 254 (244 to 259) | $257 ($250 to $262) | $248 |
| Furnace, water set (bubbler), one factor at a time | 16 | 94 % (93 % to 96 %) | 9 of 16 | 222 % (129 % to 265 %) | 463 % (361 % to 527 %) | 83 % (71 % to 93 %) | 250 (243 to 258) | $257 ($251 to $264) | $248 |
| Furnace, optimizer (each pick optimized) | 16 | 14 % (13 % to 15 %) | 0 of 16 | 48 % (45 % to 127 %) | 800 % (584 % to 1,439 %) | 76 % (71 % to 80 %) | 251 (246 to 261) | $258 ($250 to $265) | $249 |
| Furnace, optimizer (old candidate list) | 16 | 15 % (14 % to 15 %) | 0 of 16 | 35 % (33 % to 37 %) | 1,957 % (713 % to 3,356 %) | 77 % (72 % to 81 %) | 252 (246 to 262) | $258 ($250 to $263) | $249 |

## Year 5, every arm that reaches it (none uses the new search: it was run for one year in the cell, two in the furnace)

| Arm | Seeds | Best recipe's true height | Within 5 % | Model error, held-out furnace recipes | the same, all ten inputs | Truths inside the 90 % interval (furnace recipes) | Tested forests | Cost per tested forest, with capital | the same, without capital |
|---|---|---|---|---|---|---|---|---|---|
| Cell, random search | 16 | 53 % (50 % to 68 %) | 0 of 16 | 39 % (37 % to 41 %) | 40 % (38 % to 41 %) | 80 % (78 % to 85 %) | 3,013 (2,841 to 3,132) | – | – |
| Cell, one factor at a time | 16 | 88 % (85 % to 91 %) | 7 of 16 | 123 % (97 % to 169 %) | 211 % (168 % to 268 %) | 43 % (39 % to 48 %) | 3,802 (3,541 to 3,994) | – | – |
| Furnace, water not set, one factor at a time | 16 | 15 % (15 % to 15 %) | 0 of 16 | 453 % (235 % to 695 %) | 771 % (441 % to 1,106 %) | 38 % (21 % to 58 %) | 241 (238 to 250) | – | – |
| Furnace, water set (bubbler), one factor at a time | 16 | 96 % (94 % to 97 %) | 14 of 16 | 319 % (236 % to 612 %) | 595 % (456 % to 1,445 %) | 64 % (45 % to 78 %) | 245 (239 to 249) | – | – |
| Furnace, optimizer (old candidate list) | 16 | 15 % (14 % to 15 %) | 0 of 16 | 41 % (40 % to 43 %) | 884 % (592 % to 1,936 %) | 74 % (62 % to 77 %) | 245 (240 to 251) | – | – |
| Cell, optimizer (old list, child 6's ten-year rows) | 16 | 89 % (88 % to 89 %) | 3 of 16 | 76 % (68 % to 83 %) | 60 % (52 % to 64 %) | 49 % (45 % to 52 %) | 3,598 (3,428 to 3,791) | – | – |

## Year 10, every arm that reaches it (none uses the new search: it was run for one year in the cell, two in the furnace)

| Arm | Seeds | Best recipe's true height | Within 5 % | Model error, held-out furnace recipes | the same, all ten inputs | Truths inside the 90 % interval (furnace recipes) | Tested forests | Cost per tested forest, with capital | the same, without capital |
|---|---|---|---|---|---|---|---|---|---|
| Cell, random search | 16 | 53 % (51 % to 62 %) | 0 of 16 | 37 % (37 % to 40 %) | 38 % (37 % to 39 %) | 82 % (75 % to 85 %) | 2,973 (2,860 to 3,059) | – | – |
| Furnace, water not set, one factor at a time | 16 | 15 % (15 % to 15 %) | 0 of 16 | 552 % (370 % to 666 %) | 853 % (561 % to 1,055 %) | 35 % (20 % to 41 %) | 243 (239 to 249) | – | – |
| Furnace, water set (bubbler), one factor at a time | 16 | 96 % (94 % to 97 %) | 14 of 16 | 390 % (311 % to 476 %) | 1,039 % (575 % to 1,247 %) | 53 % (36 % to 75 %) | 242 (238 to 252) | – | – |
| Cell, optimizer (old list, child 6's ten-year rows) | 16 | 88 % (88 % to 89 %) | 6 of 16 | 72 % (68 % to 82 %) | 63 % (59 % to 73 %) | 46 % (39 % to 51 %) | 3,612 (3,484 to 3,792) | – | – |

Costs are child 3's `econ` (`twin/econ.py`, this tree at 5a4b566) on each seed's own counts at mid prices, then the median over seeds. Capital is this tree's BOM (`bom/bom.csv`), $67.9k a year amortized ($52.3k to $83.4k); the report's comparison table used $56.6k, from the BOM when it was made, so compare the costs with capital within this page only.

## The cell's best recipe along year one (same seeds)

| Day | Each pick optimized | Old candidate list | Paired difference (points) |
|---|---|---|---|
| 150 | 38 % | 46 % | -5.4 [-17.0, +6.9]; 6 of 16 better |
| 200 | 45 % | 67 % | -16.0 [-24.8, -7.4]; 4 of 16 better |
| 250 | 72 % | 82 % | -8.7 [-11.9, -5.7]; 1 of 16 better |
| 300 | 81 % | 85 % | -3.2 [-6.4, -0.1]; 5 of 16 better |
| 365 | 83 % | 86 % | -3.5 [-6.2, -0.9]; 5 of 16 better |

## Effect of the fix (new search minus old list, same seeds)

| Arm, horizon | Best recipe (points of the maximum) | Seeds within 5 % (share) | Model error, furnace recipes (points) | Model error, all inputs (points) | Coverage (share) | Tested forests | Cost per tested forest, with capital |
|---|---|---|---|---|---|---|---|
| Cell, year 1 | -3.5 [-6.2, -0.9]; 5 of 16 better | +0.00 [+0.00, +0.00]; 0 of 16 better, 16 tied | +15.9 [+8.9, +23.6]; 2 of 16 better | +15.0 [+12.7, +17.6]; 0 of 16 better | -0.048 [-0.087, -0.008]; 4 of 16 better | -184 [-200, -169]; 0 of 16 better | +5.06 [+4.65, +5.50]; 0 of 16 better |
| Furnace, optimizer, year 1 | -1.6 [-3.1, -0.4]; 5 of 16 better | +0.00 [+0.00, +0.00]; 0 of 16 better, 16 tied | +83.6 [+23.3, +163.5]; 0 of 16 better | – (see below) | +0.000 [-0.066, +0.063]; 7 of 16 better | -10 [-14, -7]; 1 of 16 better | +15.38 [+10.02, +21.03]; 1 of 16 better |
| Furnace, optimizer, year 2 | -1.1 [-2.6, +0.0]; 7 of 16 better | +0.00 [+0.00, +0.00]; 0 of 16 better, 16 tied | +87.3 [+26.6, +163.8]; 0 of 16 better | – (see below) | -0.029 [-0.097, +0.036]; 6 of 16 better | -0 [-1, +0]; 0 of 16 better, 14 tied | +0.37 [-0.01, +0.97]; 2 of 16 better, 12 tied |

Paired effects are means, so a few seeds with large errors can dominate them; compare them with the medians in the tables above. The furnace's error over all ten inputs is left out: it never varies helium or a separate preheat, so its model extrapolates over those inputs by orders of magnitude on either search (medians of 750 % to 1,957 % at years 1 and 2, and a few seeds far beyond).

## Rankings at year 1

Means over seeds, so a few seeds with large errors move them away from the medians above; "leads in" is the share of bootstrap resamples of the seeds in which the arm comes first.

- best recipe's true height, before the fix (16 seeds): Furnace, water set (bubbler), one factor at a time 92 % (leads in 100 % of resamples); Cell, one factor at a time 86 % (leads in 0 % of resamples); Cell, optimizer (old candidate list) 85 % (leads in 0 % of resamples); Cell, random search 51 % (leads in 0 % of resamples); Furnace, water not set, one factor at a time 15 % (leads in 0 % of resamples); Furnace, optimizer (old candidate list) 14 % (leads in 0 % of resamples)
- best recipe's true height, after the fix (16 seeds): Furnace, water set (bubbler), one factor at a time 92 % (leads in 100 % of resamples); Cell, one factor at a time 86 % (leads in 0 % of resamples); Cell, optimizer (each pick optimized) 82 % (leads in 0 % of resamples); Cell, random search 51 % (leads in 0 % of resamples); Furnace, water not set, one factor at a time 15 % (leads in 0 % of resamples); Furnace, optimizer (each pick optimized) 12 % (leads in 0 % of resamples)
- Kendall's tau between the orders before and after: 1.00

- model error on held-out furnace recipes (lowest first), before the fix (16 seeds): Furnace, optimizer (old candidate list) 39 % (leads in 72 % of resamples); Cell, random search 40 % (leads in 28 % of resamples); Cell, optimizer (old candidate list) 54 % (leads in 0 % of resamples); Cell, one factor at a time 151 % (leads in 0 % of resamples); Furnace, water not set, one factor at a time 166 % (leads in 0 % of resamples); Furnace, water set (bubbler), one factor at a time 187 % (leads in 0 % of resamples)
- model error on held-out furnace recipes (lowest first), after the fix (16 seeds): Cell, random search 40 % (leads in 100 % of resamples); Cell, optimizer (each pick optimized) 70 % (leads in 0 % of resamples); Furnace, optimizer (each pick optimized) 122 % (leads in 0 % of resamples); Cell, one factor at a time 151 % (leads in 0 % of resamples); Furnace, water not set, one factor at a time 166 % (leads in 0 % of resamples); Furnace, water set (bubbler), one factor at a time 187 % (leads in 0 % of resamples)
- Kendall's tau between the orders before and after: 0.73

## Every optimized pick against the list's best on the same model

| Arm | Decisions | Picks | Above the list's best | Equal | Below | Picks from the list | qNIPV gain (ratio, quartiles) | log EI gain (quartiles) | CPU a pick (quartiles) |
|---|---|---|---|---|---|---|---|---|---|
| auto | 2910 | 54960 | 54960 | 0 | 0 | 0 | 1.33 / 1.47 / 1.65 | 0.01 / 0.04 / 0.19 | 0.11 / 0.34 / 0.45 s |
| conv_bo | 1619 | 16190 | 16190 | 0 | 0 | 0 | 1.13 / 1.28 / 1.52 | 0.01 / 0.02 / 0.09 | 0.05 / 0.07 / 0.13 s |

Where the picks sit: the share of a pick's ten inputs within 0.02 of a bound of the recipe box (unit terms; a uniform list puts about 4 % there), the optimized pick against the list's best run at the same pick, with the three inputs most often there (and the optimized picks' share within 0.02 of the low face); then the share exactly on a bound.

- auto, qnipv: optimized 43 %, the list's best 6 % (29,600 picks); most often f_He 77 % (4 %; low face 38 %), Q 68 % (5 %; low face 34 %), AlOx 61 % (5 %; low face 31 %); exactly on a bound 42 % against 0 %
- auto, ei: optimized 39 %, the list's best 36 % (25,360 picks); most often t_g 98 % (96 %; low face 0 %), x_C2H4 71 % (71 %; low face 0 %), AlOx 67 % (61 %; low face 0 %); exactly on a bound 38 % against 28 %
- conv_bo, qnipv: optimized 47 %, the list's best 14 % (2,610 picks); most often f_He 100 % (100 %; low face 100 %), AlOx 63 % (4 %; low face 32 %), Q 61 % (5 %; low face 31 %); exactly on a bound 46 % against 10 %
- conv_bo, ei: optimized 39 %, the list's best 35 % (13,580 picks); most often f_He 100 % (100 %; low face 100 %), AlOx 76 % (68 %; low face 0 %), Q 71 % (59 %; low face 47 %); exactly on a bound 37 % against 29 %

## Whole batches on the same fitted models (twin/out/checks/engine_search)

| Arm and criterion | Decisions | New batch above old | New first pick above old | Batch gain (qNIPV ratio, or log EI per pick) | CPU a decision, old → new (median) |
|---|---|---|---|---|---|
| auto:qnipv | 14 | 14 | 14 | x1.94 | 0.14 → 6.01 s (12 picks) |
| auto:ei | 2 | 2 | 2 | +0.74 | 0.55 → 18.62 s (64 picks) |
| auto:qnipv (before scaling) | 14 | 13 | 8 | x1.03 | 0.13 → 1.35 s (12 picks) |
| auto:ei (before scaling) | 1 | 1 | 1 | +0.31 | 0.14 → 2.99 s (16 picks) |
| conv_bo:qnipv | 4 | 4 | 4 | x3.13 | 0.05 → 1.79 s (10 picks) |
| conv_bo:ei | 17 | 17 | 17 | +0.88 | 0.04 → 2.05 s (10 picks) |

## The campaign engine's own grid: log EI from day 0, a year (child 5's grid; the videos' 96 % and 157 %)

| Search | Seeds | Model error, all inputs | Truths inside 90 % interval | Best recipe, share of the maximum | Seeds within 5 % |
|---|---|---|---|---|---|
| old candidate list (`ei`, child 5's rows) | 12 | 157 % (143 to 180) | 43 % | 96 % (88 to 97) | 7 of 12 |
| the same, on the 3 seeds the new search finished | 3 | 145 % (139 to 146) | 42 % | 88 % (87 to 92) | 1 of 3 |
| each pick optimized (`ei~opt`, this run) | 3 | 303 % (237 to 2,342) | 42 % | 84 % (83 to 87) | 0 of 3 |

Only 3 seeds with both searches, too few for an interval; seed by seed (new against old): seed 0: best recipe 89 % against 85 %, model error 182 % against 133 % (truths inside the 90 % interval 47 % against 42 %); seed 1: best recipe 82 % against 88 %, model error 303 % against 148 % (truths inside the 90 % interval 42 % against 42 %); seed 3: best recipe 84 % against 95 %, model error 14,714 % against 145 % (truths inside the 90 % interval 18 % against 73 %).

## Head to head (same seeds)

- cell (new) minus furnace with bubbler, best recipe at year 1: -10.1 points [-13.6, -6.8]; 1 of 16 better
- cell (old) minus furnace with bubbler, best recipe at year 1: -6.7 points [-9.3, -4.0]; 3 of 16 better
- cell (new) minus furnace (water not set), model error on furnace recipes at year 1: -96.1 points [-127.8, -68.1]; 16 of 16 better
- cell (new) minus cell random search, best recipe at year 1: +30.5 points [+23.0, +38.1]; 16 of 16 better
- cell (new) minus cell random search, model error at year 1: +29.6 points [+23.3, +36.1]; 0 of 16 better

