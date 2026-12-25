# The campaign engine's search fix in the stand-ins (issue 72, 2026-12-25)

Made by `twin/report/search_fix.py` from `out/standin_fix/rows/` (this run) and `out/standin/rows/` (child 6's committed rows). Stand-in labs on the campaign run's virtual lab; simulated and preliminary. Medians over seeds with the interquartile range; effects are means of paired differences (new minus old) with paired-bootstrap 95 % intervals.

## The old search reproduces child 6's rows on this runner

- `auto~list`: 16 of 16 seeds identical to the committed rows up to 2 years (every recommendation, quality checkpoint and yearly count).
- `conv_bo~list`: 16 of 16 seeds identical to the committed rows up to 5 years (every recommendation, quality checkpoint and yearly count).

## Year 1, every arm that reaches it

| Arm | Seeds | Best recipe's true height | Within 5 % | Model error, held-out furnace recipes | the same, all ten inputs | Truths inside the 90 % interval (furnace recipes) | Tested forests | Cost per tested forest, with capital (without) |
|---|---|---|---|---|---|---|---|---|
| Cell, optimizer (each pick optimized) | 5 | 81 % (81 % to 85 %) | 0 of 5 | 70 % (67 % to 76 %) | 63 % (59 % to 65 %) | 77 % (75 % to 78 %) | 2,238 (2,204 to 2,299) | $65 ($64 to $66) ($35) |
| Cell, optimizer (old candidate list) | 16 | 86 % (84 % to 87 %) | 0 of 16 | 51 % (48 % to 57 %) | 46 % (45 % to 49 %) | 84 % (81 % to 87 %) | 2,406 (2,301 to 2,516) | $61 ($59 to $63) ($32) |
| Cell, random search | 16 | 52 % (42 % to 61 %) | 0 of 16 | 39 % (38 % to 44 %) | 41 % (40 % to 42 %) | 80 % (76 % to 84 %) | 2,338 (2,243 to 2,406) | $67 ($66 to $69) ($38) |
| Cell, one factor at a time | 16 | 86 % (84 % to 88 %) | 2 of 16 | 128 % (112 % to 170 %) | 199 % (171 % to 245 %) | 65 % (48 % to 70 %) | 3,014 (2,908 to 3,132) | $47 ($46 to $48) ($25) |
| Furnace, water not set, one factor at a time | 16 | 15 % (15 % to 15 %) | 0 of 16 | 155 % (118 % to 196 %) | 328 % (293 % to 352 %) | 84 % (81 % to 91 %) | 249 (245 to 256) | $257 ($248 to $262) ($247) |
| Furnace, water set (bubbler), one factor at a time | 16 | 94 % (90 % to 95 %) | 5 of 16 | 179 % (119 % to 223 %) | 378 % (333 % to 468 %) | 85 % (81 % to 91 %) | 250 (242 to 258) | $257 ($248 to $263) ($248) |
| Furnace, optimizer (old candidate list) | 16 | 15 % (13 % to 15 %) | 0 of 16 | 35 % (33 % to 39 %) | 1,031 % (608 % to 4,617 %) | 81 % (77 % to 85 %) | 200 (192 to 203) | $310 ($306 to $324) ($299) |

## Year 2, every arm that reaches it

| Arm | Seeds | Best recipe's true height | Within 5 % | Model error, held-out furnace recipes | the same, all ten inputs | Truths inside the 90 % interval (furnace recipes) | Tested forests | Cost per tested forest, with capital (without) |
|---|---|---|---|---|---|---|---|---|
| Cell, optimizer (old candidate list) | 16 | 87 % (86 % to 88 %) | 0 of 16 | 64 % (57 % to 67 %) | 49 % (47 % to 51 %) | 67 % (65 % to 74 %) | 3,603 (3,418 to 3,810) | $43 ($42 to $45) ($24) |
| Cell, random search | 16 | 57 % (50 % to 68 %) | 0 of 16 | 38 % (37 % to 42 %) | 38 % (38 % to 40 %) | 83 % (76 % to 86 %) | 2,984 (2,856 to 3,173) | $60 ($57 to $61) ($37) |
| Cell, one factor at a time | 16 | 88 % (86 % to 89 %) | 3 of 16 | 108 % (89 % to 157 %) | 195 % (165 % to 230 %) | 54 % (46 % to 60 %) | 3,710 (3,522 to 3,988) | $42 ($41 to $44) ($24) |
| Furnace, water not set, one factor at a time | 16 | 15 % (15 % to 15 %) | 0 of 16 | 224 % (157 % to 440 %) | 451 % (343 % to 698 %) | 69 % (42 % to 82 %) | 254 (244 to 259) | $257 ($250 to $262) ($248) |
| Furnace, water set (bubbler), one factor at a time | 16 | 94 % (93 % to 96 %) | 9 of 16 | 222 % (129 % to 265 %) | 463 % (361 % to 527 %) | 83 % (71 % to 93 %) | 250 (243 to 258) | $257 ($251 to $264) ($248) |
| Furnace, optimizer (old candidate list) | 16 | 15 % (14 % to 15 %) | 0 of 16 | 35 % (33 % to 37 %) | 1,957 % (713 % to 3,356 %) | 77 % (72 % to 81 %) | 252 (246 to 262) | $258 ($250 to $263) ($249) |

## Effect of the fix (new search minus old list, same seeds)

| Arm, horizon | Best recipe (points of the maximum) | Seeds within 5 % (share) | Model error, furnace recipes (points) | Model error, all inputs (points) | Coverage (share) | Tested forests | Cost per tested forest, with capital |
|---|---|---|---|---|---|---|---|
| Cell, year 1 | -0.6 [-4.4, +3.3]; 3 of 5 better | +0.00 [+0.00, +0.00]; 0 of 5 better, 5 tied | +13.2 [+4.8, +22.0]; 1 of 5 better | +15.6 [+12.0, +19.5]; 0 of 5 better | -0.052 [-0.121, +0.009]; 1 of 5 better | -181 [-210, -152]; 0 of 5 better | +4.74 [+4.07, +5.44]; 0 of 5 better |

## Rankings at year 1

- best recipe's true height, before the fix (16 seeds): Furnace, water set (bubbler), one factor at a time 92 % (leads in 100 % of resamples); Cell, one factor at a time 86 % (leads in 0 % of resamples); Cell, optimizer (old candidate list) 85 % (leads in 0 % of resamples); Cell, random search 51 % (leads in 0 % of resamples); Furnace, water not set, one factor at a time 15 % (leads in 0 % of resamples); Furnace, optimizer (old candidate list) 14 % (leads in 0 % of resamples)
- best recipe's true height, after the fix (5 seeds): Furnace, water set (bubbler), one factor at a time 90 % (leads in 82 % of resamples); Cell, one factor at a time 86 % (leads in 18 % of resamples); Cell, optimizer (each pick optimized) 82 % (leads in 0 % of resamples); Cell, random search 50 % (leads in 0 % of resamples); Furnace, water not set, one factor at a time 15 % (leads in 0 % of resamples)
- Kendall's tau between the orders before and after: 1.00

- model error on held-out furnace recipes (lowest first), before the fix (16 seeds): Furnace, optimizer (old candidate list) 39 % (leads in 72 % of resamples); Cell, random search 40 % (leads in 28 % of resamples); Cell, optimizer (old candidate list) 54 % (leads in 0 % of resamples); Cell, one factor at a time 151 % (leads in 0 % of resamples); Furnace, water not set, one factor at a time 166 % (leads in 0 % of resamples); Furnace, water set (bubbler), one factor at a time 187 % (leads in 0 % of resamples)
- model error on held-out furnace recipes (lowest first), after the fix (5 seeds): Cell, random search 40 % (leads in 100 % of resamples); Cell, optimizer (each pick optimized) 70 % (leads in 0 % of resamples); Furnace, water set (bubbler), one factor at a time 162 % (leads in 0 % of resamples); Cell, one factor at a time 183 % (leads in 0 % of resamples); Furnace, water not set, one factor at a time 187 % (leads in 0 % of resamples)
- Kendall's tau between the orders before and after: 0.60

## Every optimized pick against the list's best on the same model

| Arm | Decisions | Picks | Above the list's best | Equal | Below | Picks from the list | qNIPV gain (ratio, quartiles) | log EI gain (quartiles) | CPU a pick (quartiles) |
|---|---|---|---|---|---|---|---|---|---|
| auto | 1329 | 21393 | 21393 | 0 | 0 | 0 | 1.32 / 1.45 / 1.63 | 0.01 / 0.06 / 0.19 | 0.12 / 0.39 / 0.46 s |

## Whole batches on the same fitted models (twin/out/checks/engine_search)

| Arm and criterion | Decisions | New batch above old | New first pick above old | Batch gain (qNIPV ratio, or log EI per pick) | CPU a decision, old → new (median) |
|---|---|---|---|---|---|
| auto:qnipv | 14 | 13 | 8 | x1.03 | 0.13 → 1.35 s (12 picks) |
| auto:ei | 1 | 1 | 1 | +0.31 | 0.14 → 2.99 s (16 picks) |

## Head to head (same seeds)

- cell (new) minus furnace with bubbler, best recipe at year 1: -8.0 points [-13.1, -2.0]; 1 of 5 better
- cell (old) minus furnace with bubbler, best recipe at year 1: -6.7 points [-9.3, -4.0]; 3 of 16 better
- cell (new) minus furnace (water not set), model error on furnace recipes at year 1: -117.6 points [-195.4, -50.2]; 5 of 5 better
- cell (new) minus cell random search, best recipe at year 1: +32.7 points [+20.4, +45.5]; 5 of 5 better
- cell (new) minus cell random search, model error at year 1: +29.6 points [+23.9, +36.0]; 0 of 5 better

