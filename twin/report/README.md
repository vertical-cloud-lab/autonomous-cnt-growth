# The autonomous lab against the conventional lab (twin child 6, issue 72)

> **Provisional (issue 72, 2026-12-25).** The Bayesian-optimization arms behind this report (the sparse-GP arms and the campaign engine's stand-ins included) had two faults: runs that had landed stayed pending in the twin's facility (`Policy.inflight()` matched by recipe, not by request), and the acquisition function was scored on a fixed candidate list instead of being optimized. Both are fixed now: the twin's arms in PR 107, and the campaign engine behind the stand-ins on 2026-12-25 (branch `claude/issue-72-20261225-1350`). Redone with the fixed engine: the stand-ins' first year for the cell's optimizer and the first two for the furnace's, on 16 seeds, on the runner (2026-12-25), then every stand-in arm over its full horizon on ORC, the decade included (2026-12-29; section "The campaign engine's search, fixed" below, and the comparison table). Everything else here (the stand-ins' other tables and figures, the twin year) still rests on the old code: treat it as provisional. Status and the full list: [`twin/PROVISIONAL.md`](../PROVISIONAL.md).

> **PRELIMINARY.** Most of this report rests on stand-in campaigns run on the GitHub runner: 16 seeds per arm on the
> campaign run's virtual lab (PR 70), with stand-ins for the twin's facility, truth and policies. A first year on the
> integrated twin (child 5's engine with children 1, 2 and 4's modules, four arms, 12 seeds) ran here too and has its
> own section. Apart from the stand-ins' rows with the fixed engine (ORC, 2026-12-29), the ORC grid hasn't run. Every
> figure says so in its gray tag.

## In short

- The cell tests 14 times as many forests as a hand-run tube furnace in the stand-ins' second year, and 18 times in
  the twin's first year, at about $40 a tested forest against $255 to $267 with capital. It costs more each year
  ($145k against $65k in the stand-ins' second year, with capital).
- In the twin the cell grows forests 56 % of the year and the furnace 10 %; the furnace stands closed outside working
  hours 62 % of the year. The rest of the gap is more forests per growing hour and testing every forest.
- After a year the cell's model misses held-out recipes by 51 % (stand-ins, furnace recipes; 69 % with each pick
  optimized, below) to 64 % (twin, all inputs), the hand-run lab's by 155 % to 528 %. Run by the cell's policy, the
  hand-run lab's model does about as well in the first year, and run by child 4's sweeps the cell's is worse than the
  furnace's (1,381 % against 530 %), so most of that gap is how recipes are chosen.
- Which lab finds the tallest forest first depends on the truth. On the stand-in truth a furnace with a bubbler gets
  within 5 % sooner than the cell's optimizer, with the engine's search fixed too: over ten years (ORC rows) it gets
  there in 14 of 16 seeds, the cell in none with each pick optimized and in 6 on the old list. On child 2's
  truth a single-zone furnace with a bubbler tops out near 85 % of the maximum, and in the twin's first year the
  cell's best recipe is already ahead (65 % against 30 %, or 37 % with child 4's sweep bug fixed).
- Open: the twin covers one year, with a sparse-GP stand-in for the cell's exact-GP policy; child 1's furnace has no
  faults; two bugs (a sparse-GP fit, and child 4's sweep matching, which also costs the furnace) are described below
  for children 4 and 5.

<!-- engine-fix:start -->
## The campaign engine's search, fixed (issue 72, 2026-12-25; the decade on ORC, 2026-12-29)

The stand-ins' optimizer is the campaign engine (`simulation/campaign/engine.py`). It used to pick each run from a
fixed list of 512 or 1,024 Sobol candidates (plus 256 local ones for log EI). It now optimizes every pick over the
continuous recipe space (`search_batch`: twin/acqopt.py's `SparseRun` scores and its multi-start L-BFGS-B), with the
old list still selectable. On this runner the cell's optimizer was rerun both ways on the same 16 seeds for a year
(the longest horizon that fit), and the furnace's for two years. On the old list the reruns reproduce child 6's
committed rows exactly (16 of 16 cell seeds and 16 of 16 furnace seeds). Random search in the cell, on the same seeds
and schedule, is new. Medians over seeds; paired differences (new minus old, same seed) with bootstrap 95 % intervals;
every table is in [`out_engine_fix/tables.md`](out_engine_fix/tables.md).

**The decade, on ORC (2026-12-29).** ORC then ran every stand-in arm on the fixed engine, 16 seeds each, one AMD EPYC
7763 core a row: the cell's optimizer both ways, random search in the cell and the two hand-run furnaces for ten
years, and the cell's sweeps and the furnace's optimizer for five (plan `engine-search-standin.json` and its extra
arms). Over the years both cover, every arm's ORC rows are identical to the runner's (8 arms, 16 of 16 seeds each), so
the year-one numbers further down hold on ORC too. What follows compares ORC rows with ORC rows only
([`out_engine_fix/orc/tables.md`](out_engine_fix/orc/tables.md), made by
[`search_fix_orc.py`](search_fix_orc.py)):

- **With each pick optimized, the cell never gets within 5 % of the tallest forest in ten years** (0 of 16 seeds).
  On the old list it does in 6 of 16, the first on day 1,326 and the last on day 2,566. The furnace with a bubbler
  does in 14 of 16, and random search in the cell in 0 of 16. The cell's best recipe settles a little lower: 87 % of
  the maximum at year 5 (86 to 88) against 88 % (88 to 89), a paired change of -2.7 points (95 % interval -4.5 to
  -1.2; 1 of 16 seeds better), and -3.3 points at year 10 (-5.7 to -1.2). At year 5 the furnace with a bubbler leads
  the cell by 9.0 points (95 % interval 7.8 to 10.2) with each pick optimized, against 6.3 on the old list. The cell
  leads random search by 28.7 points (16 of 16 seeds).
- **The model's extra error fades on furnace recipes but not over all ten inputs.** On held-out furnace recipes the
  new search's model misses by 82 % against 76 % at year 5 (paired +6.5 points, 95 % interval -2.5 to +16.4) and 73 %
  against 72 % at year 10 (+4.4, -6.1 to +15.2), down from +15.9 points in year one. Over all ten inputs it stays
  worse, 77 % against 63 % at year 10 (+11.2, +1.0 to +20.3). Its 90 % intervals also hold fewer truths by then: 32 %
  against 46 % (paired -13.5 points, -21.3 to -6.3). Random search keeps the best map (37 % at year 10, with 82 % of
  truths inside its intervals).
- **Throughput hardly changes:** 3,565 tested forests in year 2 against 3,603 (paired -41, 95 % interval -46 to -35),
  and 3,572 against 3,612 in year 10 (-63, -109 to -23).
- **The furnace run by the optimizer**, over five years: its best recipe stays at 15 % on both searches, the ceiling
  without water control. At year 5 its model misses its own held-out recipes by 50 % with each pick optimized against
  41 % on the old list (paired +67.7 points, 95 % interval +18.1 to +139.9, pulled up by a quarter of the seeds).
- **Every optimized pick still beats the list's best on the same model**, over the whole decade: 285,288 of 285,288
  of the cell's picks (qNIPV by a median factor of 1.47, log EI by 0.15 in log units) and 40,430 of 40,430 of the
  furnace optimizer's, at a median 0.10 and 0.06 CPU-seconds a pick. The picks sit where they did in year one: 43 % of
  the cell's qNIPV picks' inputs are within 0.02 of a bound of the recipe box, against 6 % for the list's best.
- **The engine's log-EI year (`c70`, log EI from day 0: the videos' "another rule"), all 12 seeds.** On the old list
  ORC gives the published numbers exactly: after a year the best recipe is 96 % of the maximum (88 to 97), the
  model misses held-out recipes by 157 % (143 to 180), and 7 of 12 seeds get within 5 %. With each pick optimized the
  best recipe is 86 % (84 to 89), a paired change of -9.3 points (95 % interval -16.2 to -3.7; 2 of 12
  seeds better), and no seed gets within 5 %. The model misses by 287 % (220 to 938), more than on the old list on
  11 of 12 seeds; on 3 seeds its error passes 2,000 % (seeds 3, 2 and 10: 14,714 %, 3,213 % and 2,094 %). With the search
  fixed, log EI from day 0 no longer reaches the furnace with a bubbler's 94 to 96 % in a year: it ends about where the
  cell's optimizer is by year 5 (87 %), with a far worse model
  ([`out_engine_fix/orc/tables.md`](out_engine_fix/orc/tables.md), section "The campaign engine's own grid").

**Year one, on the runner (2026-12-25).**

- **The search works as intended.** Every optimized pick scores higher than the list's best on the same model (54,960
  of 54,960 picks; qNIPV by a median factor of 1.47, log EI by 0.043 in log units), and whole batches score higher on
  the same fitted models ([`twin/out/checks/engine_search/`](../out/checks/engine_search/README.md)). A decision's
  search took a median 9 s on this runner (2 to 13 CPU-seconds by batch size), against 1.6 days between decisions in
  the cell's first year: cheap for the instrument, but a simulated cell year now takes about half an hour, which is
  why only the first year was redone here.
- **The cell's best recipe falls slightly:** 83 % of the maximum after a year, against 86 % on the old list (paired
  change -3.5 points, 95 % interval -6.2 to -0.9). On the way it lags further: after the switch from qNIPV to EI
  (about day 130) the optimized picks leave the best recipe near 45 % at day 200 while the old list's climbs to 67 %
  (paired change -16.0 points, 95 % interval -24.8 to -7.4). The furnace with a bubbler is at 94 % and gets within 5 %
  in 5 of 16 seeds by day 365; the cell in 0 of 16 (old list: 0 of 16). Seed by seed the cell's best recipe trails the
  bubbler furnace's by 10.1 points (95 % interval 6.8 to 13.6; 6.7 on the old list), so on the stand-in truth the cell
  still loses the race to the tallest forest in year one.
- **The cell's model gets worse on furnace recipes:** it misses held-out furnace recipes by 69 % after a year, against
  51 % on the old list (paired change +15.9 points, 95 % interval +8.9 to +23.6), and all ten inputs by 61 % against
  46 % (paired change +15.0 points, 95 % interval +12.7 to +17.6). It still beats the hand-run furnace with the water
  not set (155 %) on the same seeds by 96 points (95 % interval 68 to 128).
- **The likely reason is where the optimized picks go.** 43 % of the qNIPV picks' inputs sit within 0.02 of a bound of
  the recipe box, against 6 % for the old list's picks. The helium share is near a bound in 77 % of picks (4 % on the
  list), the total flow in 68 % (5 %), the alumina thickness in 61 % (5 %), on the low and high faces about equally
  (50 % of those on the low face). The variance criterion's optimum often lies on the box's faces, which the list's
  points rarely reached. Those runs grow fewer forests worth testing (2,226 tested in year one against 2,406, paired
  change -184, 95 % interval -200 to -169) and teach the model less about the recipes in between, so its error rises
  on both held-out sets. That is a property of the criterion, not of the search. Log EI's picks already sat near the
  faces on the old list (36 %, now 39 %).
- **A tested forest costs more:** $66 against $61 with capital in year one (paired change +5.1 dollars, 95 % interval
  +4.7 to +5.5), $35 against $32 without. The year's costs barely change; fewer forests are tested. These use this
  tree's BOM for capital, which is higher than the one in the comparison table below, so compare them with each other
  only.
- **Random search** gives the cell its best map of furnace recipes (39 %) but the worst recipe (52 % of the maximum):
  the optimizer gives up some model accuracy for much better recipes. Random search also fits more runs into the same
  cell time (4,252 in year one against 3,404), since its growth times are shorter on average (the optimizer's log-EI
  picks put the growth time at or near its longest in 98 % of picks). Over ten years random search gets within 5 % in
  0 of 16 seeds and ends at 53 % (the cell's optimizer on the old list: 6 of 16 and 88 %; the furnace with a bubbler:
  14 of 16).
- **The furnace run by the optimizer gets a worse model too** (like with like, 16 seeds). At day 365 it misses its own
  held-out recipes by a median 48 % with each pick optimized against 35 % on the old list, and the same at year 2. A
  quarter of its seeds miss by more than 117 %, which pulls the paired mean up to +83.6 points (95 % interval +23.3 to
  +163.5). It still has the best model on furnace recipes of the like-with-like arms (the cell's optimizer: 69 %), and
  its best recipe stays at the ceiling of a furnace without water control (13 % against 15 %).
- **Not redone yet:** child 6's twin year (tier 2 of [`twin/orc/FIX_PLAN.md`](../orc/FIX_PLAN.md); 28 of its 32 rows
  finished on ORC on 2026-12-29 and are fetched, the other 4 fail at the sparse GP's first fits, see
  [`twin/orc/session-2026-12-29.md`](../orc/session-2026-12-29.md)). The comparison table below has both searches and
  random search, all ORC rows; the rest of this report still uses the old list.

![The cell's best recipe in year one, each pick optimized against the old list, with random search and the two
furnaces](out_engine_fix/fig/best_recipe_year1.png)

![The model's error on held-out furnace recipes in year one](out_engine_fix/fig/model_error_year1.png)

![Seeds within 5 % of the tallest forest over ten years on ORC: none with each pick optimized, 6 on the old list, 14
for the furnace with a bubbler, none for random search](out_engine_fix/orc/fig/within5_decade.png)

![The cell's best recipe over ten years on ORC, both searches, random search and the two
furnaces](out_engine_fix/orc/fig/best_recipe_decade.png)
<!-- engine-fix:end -->

**Why the optimized picks stall, and fixes (2026-12-31).** With each pick optimized, every log-EI batch was one
recipe repeated: the sparse GP's leftover variance doesn't shrink after a pick, so the greedy batch picked the same
point again. The stand-in's peak is also narrow in preheat, and the sparse GP reads it low. The best fix is an
earlier switch to EI, a one-factor sweep around the leader beside EI, and repulsion within each batch. On 12 held-out
seeds at year one it recommends 87.1 %, +5.4 points over the unchanged cell, which ties the old list (86.7 %) and one
factor at a time (86.3 %). It does not beat them. Its search tests a recipe within 5 % on 7 of 12 seeds, but the
recommendation stays on the plateau. Years 5 and 10 are in an ORC plan, not submitted. The report:
[`out_stall/README.md`](out_stall/README.md).

## What is compared

- The autonomous lab is the proposed cell. It is ready on a day drawn from 60 to 100, then runs day and night at the
  operations model's rate (5,661 tested forests a year at a 10-minute growth, PR 70 ping H; fewer at longer growths).
  Each coupon has three Fe stripes, the height is read in situ, and every stripe of 20 µm or more is indented at line.
  Policy: qNIPV, then log EI (the campaign engine's `qnipv_ei`).
- The conventional lab is a hot-wall tube furnace run by hand from day 0, 3 growths a staffed workday (children 1 and
  3; Oliver 2013 gives 2 to 4), Monday to Friday less BYU holidays. One film per substrate, the height read after
  growth, half the forests indented on a shared nanoindenter. No He line, and the gas is heated with the substrate. A
  person plans each sweep of one factor at a time (10 runs) within 0.5 to 3 days. Two versions: **water not set** (it
  scatters around 10 ppm) and **water set by a bubbler** (`conv_w`; child 4's manual policy sweeps water).
- The like-with-like arms run the cell with sweeps, and the furnace (water not set) with the optimizer.
- Every arm has 16 seeds, no stopping rule and heteroscedastic noise. It reports at 1, 2 and 5 years (and a decade for
  the own-policy arms), records every seed in each row, and gives each human step a decision window.
- A growth counts as a forest when any stripe reaches 50 µm, and as tested when any stripe is indented. The cell
  indents stripes from 20 µm, so in its first year it tests a few hundred coupons that don't count as forests; from
  year 2 on the two counts are the same.

## The comparison

Medians over 16 seeds; 10th to 90th percentile for counts, interquartile range otherwise. Every column is ORC rows
(2026-12-29): the autonomous lab on the old candidate list (whose rows, like the two furnaces', are identical to the
runner's rows this table was first made from), with each pick optimized, and with random search, on the same seeds
and schedule (`out_engine_fix/orc/comparison.md`, made by [`search_fix_orc.py`](search_fix_orc.py) with
`compare.py`'s measures).

| Measure | Autonomous lab, old candidate list | Autonomous lab, each pick optimized | Autonomous lab, random search | Furnace, water not set | Furnace, water set (bubbler) |
|---|---|---|---|---|---|
| Forests grown, year 2 | 3,603 (3,289 to 3,841) | 3,565 (3,258 to 3,778) | 1,865 (1,698 to 2,017) | 499 (486 to 516) | 498 (484 to 518) |
| Tested forests, year 2 | 3,603 (3,289 to 3,841) | 3,565 (3,258 to 3,778) | 2,984 (2,716 to 3,216) | 254 (237 to 262) | 250 (232 to 264) |
| Model error on held-out furnace recipes, day 365 | 51 % (48 to 57) | 69 % (60 to 77) | 39 % (38 to 44) | 155 % (118 to 196) | 179 % (119 to 223) |
| the same, year 5 | 76 % (68 to 83) | 82 % (68 to 94) | 39 % (37 to 41) | 446 % (235 to 693) | 319 % (236 to 612) |
| Model error over all ten inputs, day 365 | 46 % (45 to 49) | 61 % (59 to 64) | 41 % (40 to 42) | 328 % (293 to 352) | 378 % (333 to 468) |
| Truths inside the 90 % interval (furnace recipes), day 365 and year 5 | 84 % and 49 % | 78 % and 47 % | 80 % and 80 % | 84 % and 38 % | 85 % and 64 % |
| Seeds within 5 % of the true maximum (2,532 µm) in 10 years | 6 of 16 (median not reached) | 0 of 16 (median not reached) | 0 of 16 (median not reached) | 0 of 16 (median not reached) | 14 of 16 (day 588) |
| within 2 % | 4 of 16 (median not reached) | 0 of 16 (median not reached) | 0 of 16 (median not reached) | 0 of 16 (median not reached) | 5 of 16 (median not reached) |
| within 1 % | 0 of 16 (median not reached) | 0 of 16 (median not reached) | 0 of 16 (median not reached) | 0 of 16 (median not reached) | 0 of 16 (median not reached) |
| Best recipe's true height, year 1 | 2,182 µm (86 %) | 2,089 µm (83 %) | 1,309 µm (52 %) | 376 µm (15 %) | 2,368 µm (94 %) |
| Best recipe's true height, year 5 | 2,240 µm (88 %) | 2,208 µm (87 %) | 1,341 µm (53 %) | 379 µm (15 %) | 2,437 µm (96 %) |
| Year 2 cost, consumables (midpoint, range) | $37.8k ($21.9k to $58.9k) | $37.4k ($21.7k to $58.3k) | $51.7k ($30.2k to $81.0k) | $5.2k ($2.9k to $8.2k) | $5.1k ($2.9k to $8.2k) |
| running (power, cooling, exhaust, cylinders) | $21.9k ($11.7k to $32.9k) | $21.9k ($11.7k to $32.8k) | $24.3k ($13.4k to $36.0k) | $16.0k ($5.6k to $29.1k) | $15.9k ($5.6k to $28.9k) |
| labor | $28.5k ($24.3k to $36.9k) | $28.4k ($24.2k to $36.8k) | $33.7k ($28.6k to $43.8k) | $41.2k ($38.2k to $51.6k) | $41.1k ($38.1k to $51.5k) |
| capital, amortized over 7 years, kept apart | $56.6k ($43.9k to $69.2k) | – | – | $2.3k ($1.8k to $3.3k) | $2.3k ($1.8k to $3.3k) |
| Per tested forest, without capital | $24 ($16 to $36) | $25 ($16 to $36) | $37 ($24 to $54) | $246 ($184 to $351) | $248 ($186 to $354) |
| Per tested forest, with capital | $40 ($28 to $55) | – | – | $255 ($191 to $364) | $257 ($193 to $367) |
| Labor, year 2 | 0.19 GRA-equivalents; 628 undergraduate h | 0.19 GRA-equivalents; 623 undergraduate h | 0.19 GRA-equivalents; 847 undergraduate h | 0.77 GRA-equivalents; 419 undergraduate h | 0.77 GRA-equivalents; 418 undergraduate h |

Random search tests more coupons than it grows forests: the cell indents every stripe from 20 µm, and random recipes
keep growing stripes between 20 and 50 µm, which are tested but don't count as forests (it grows 5,408 times in year
2). The two new columns leave capital blank: `compare.py` now prices it from this tree's BOM, which has grown since
the table was made ($67.9k a year against $56.6k), so it would not compare with the old list's $56.6k.

Costs are child 3's `econ.annual` (`claude/twin-econ` at b96507d, with its sourced cleanroom-evaporator and
shared-indenter rates) applied to each arm's counts; one GRA-equivalent is 20 hours a week for 52 weeks. The furnace
with a bubbler is priced like the one without (the bubbler isn't in child 3's prices). Full tables:
[`out/tables.md`](out/tables.md); every number: [`out/summary.json`](out/summary.json).

Child 3's own runs (`twin/econ_out/` on `claude/twin-econ`) agree on scale. On child 1's facility engine with a random
policy (16 seeds), the cell tests 5,395 forests in year 2 and the hand-run lab 510, at $33 and $201 per tested forest
with capital. A 1,000-forest dataset costs about $40k and 152 days in the cell, against $250k and 1,160 days by hand.
Matching the cell's output by hand would take 16 furnaces and 8.2 GRA FTEs, about $1.07M a year (midpoints, capital
included). The 510 tested by hand comes from the stub policy child 3 ran on child 1's engine, which asks for every
forest to be indented; the weekly 8-hour session on the shared indenter, at 0.75 h a forest, caps that at 10 a week
(`twin/facility.py` `CONVENTIONAL`). Child 1's own summary (`twin/out/throughput/summary.md` at 08cf708, 16 seeds)
uses a stub that indents half and picks each recipe at once: 742 growths and 371 tested per operating year. The
stand-in grows about 506 times a year and tests 254, because the furnace waits while a person plans each sweep. Child
4's hand-run policy, which plans a week at a time, gives about the same on child 1's engine: one runner row (seed 0, a
format test) grew 368 times and tested 183 in its first year from a day-91 start, about 490 and 245 per operating
year.

## The integrated twin's first year

Child 5's twin engine runs child 4's policies on child 1's facility and child 2's truth. Its `initial_twin` rows
weren't pushed by 03:30 UTC, so four arms ran here, one year and 12 seeds each, with child 5's own command and
numerical pin at `db56787` (DEC-686; rows in [`out/twin/rows/`](out/twin/rows/)). The arms are the cell with the
sparse-GP qNIPV-then-EI policy, the hand-run lab with child 4's weekly sweeps, the cell on Sobol recipes as a
reference and, for like with like, the hand-run lab run by the cell's policy (DEC-688). Both labs are ready on a day
drawn from 60 to 100. Seed 1 of the sparse-GP arm failed at its first GP fit (below), so that arm has seeds 0 and 2 to
12.

| Measure | Autonomous lab (child 1's proposed case, sparse-GP policy) | Conventional lab (child 1's conventional case) |
|---|---|---|
| Forests grown, year 1 | 3,448 (3,266 to 3,773) | 378 (368 to 397) |
| Tested forests, year 1 | 3,448 (3,266 to 3,773) | 188 (183 to 198) |
| Model error over all inputs, day 365 | 64 % (58 to 67) | 528 % (463 to 580) |
| Truths inside the 90 % interval (all inputs), day 365 | 79 % | 51 % |
| Seeds within 5 % of the true maximum (10,784 µm, median over seeds) in one year | 0 of 12 (median not reached) | 0 of 12 (median not reached) |
| within 2 % | 0 of 12 (median not reached) | 0 of 12 (median not reached) |
| within 1 % | 0 of 12 (median not reached) | 0 of 12 (median not reached) |
| Best recipe tested, its true height, year 1 | 6,960 µm (65 %) | 3,196 µm (30 %) |
| Year 1 cost, consumables (midpoint, range) | $36.5k ($21.1k to $57.0k) | $3.9k ($2.2k to $6.2k) |
| running (power, cooling, exhaust, cylinders) | $19.8k ($10.4k to $29.9k) | $12.3k ($4.4k to $22.3k) |
| labor | $25.2k ($21.3k to $32.6k) | $31.8k ($29.3k to $39.9k) |
| capital, amortized over 7 years, kept apart | $56.6k ($43.9k to $69.2k) | $2.3k ($1.8k to $3.3k) |
| Per tested forest, without capital | $24 ($15 to $35) | $255 ($191 to $364) |
| Per tested forest, with capital | $40 ($28 to $55) | $267 ($201 to $382) |
| Labor, year 1 | 0.15 GRA-equivalents; 576 undergraduate h | 0.58 GRA-equivalents; 316 undergraduate h |

![every arm at day 365](out/twin/fig/year1_arms.png)

Costs and labor: [`out/twin/fig/cost_by_category.png`](out/twin/fig/cost_by_category.png) and
[`out/twin/fig/labor.png`](out/twin/fig/labor.png); every table: [`out/twin/tables.md`](out/twin/tables.md).
Calendar-driven costs count from each lab's ready day, since in the twin the hand-run lab also waits for the facility
(DEC-687).

In its first year the cell tests 18 times as many forests as the hand-run lab, and its model misses held-out recipes
over all inputs by 64 % against 528 %. Its best recipe reaches 65 % of the tallest forest, against 30 % (37 % with
child 4's sweep bug fixed, below); neither lab gets within 5 % in a year. A tested forest costs $40 against $267 with
capital. The Sobol cell maps best (46 %) but finds less (43 % of the maximum), the same trade between mapping and
optimizing as in child 5's campaign-engine grid below. The twin is close to the stand-ins on throughput and cost per
tested forest (14 times as many tested forests in year 2 there, $40 against $255). On the twin the hand-run lab's
model is worse (528 % over all inputs, against 328 %), and the cell's best recipe after a year is further from the
maximum (65 % against 86 %).

![where each instrument's hours go in year one](out/twin/fig/hours.png)

Where the hours go explains much of the gap in throughput. The cell grows forests 56 % of its first year and the
hand-run furnace 10 %; the furnace stands closed outside people's hours 62 % of the year. That is a factor of 5.4. The
rest is that the cell grows more forests in each hour of growing (0.7 against 0.4) and tests every one, while the
hand-run lab tests half. Both labs first wait about 83 days for the facility. After that, the cell's largest loss is
waiting for a person after a fault: 887 h, 10 % of the year. In a what-if on the Sobol cell (12 seeds;
[`whatif_remote_reset.py`](whatif_remote_reset.py),
[`out/twin/whatif_remote_reset.json`](out/twin/whatif_remote_reset.json)), an on-call person who resets faults
remotely (child 1's `remote_reset`, off in every row here) cuts the Sobol cell's wait from 906 to 583 h. The cell then
tests 5 % more forests (2 to 8 % by seed) for 25 more person hours a year; being on call isn't priced. The rest of the
wait is faults a person must clear in the lab. Child 1's furnace logs no faults, repairs or maintenance, so its hours
are optimistic. Every state is in section 5 of [`out/twin/tables.md`](out/twin/tables.md).

**Like with like.** The hand-run lab was also run by the cell's policy (`conventional+sparse_hybrid`, standing in for
child 5's exact-GP arm, which runs on ORC; DEC-688). It then tests every forest it grows, 386 a year, against 188 with
child 4's sweeps, which indent only some replicates. Its model misses held-out recipes by 70 % (coverage 89 %),
against 528 % with sweeps and 64 % in the cell. So in the first year the map's accuracy follows the policy more than
the lab's pace, as in the stand-ins' like-with-like arms. Two caveats favor this arm's map. Child 1's hand-run
facility accepts the whole recipe box, so this furnace can set He and a separate preheat, which child 4's sweeps hold
fixed. And at 386 runs a year the policy never reaches the 2,000 runs at which it switches from mapping (qNIPV) to
looking for the tallest forest (EI). Its best recipe reaches 25 % of the maximum, against 30 % with sweeps (37 % with
the sweep bug fixed) and 65 % in the cell, and a tested forest costs $151 with capital. Seeds 4, 6 and 13 failed at a
fit the way the cell's seed 1 did, so this arm has seeds 0 to 3, 5, 7 to 12 and 14.

**Child 4's sweeps, with its bug fixed.** The other like-with-like arm, the cell running child 4's hand-run policy, is
left out of the table and figure, because there the policy never adopts a sweep's result. In the cell each run's
recipe, as the policy records it, carries the at-line ellipsometer's measured Fe and AlOx (`entry` in
`twin/surrogates.py`). `Conventional._close_sweep` matches runs to the sweep's levels and baseline exactly, so it
finds none: in a 0.4-year run of seed 0 it closed 81 sweeps and adopted none. The furnace loses some sweeps too (it
adopted 6 of 7). [`diag_sweeps.py`](diag_sweeps.py) reruns both sweep arms, 12 seeds each, with each planned run
tagged with its sweep and level and found by that tag; every sweep then finds all its runs. The cell with child 4's
sweeps grows 3,484 forests in its first year and tests 1,743, the middle replicate of each level. Its model misses
held-out recipes over all inputs by 1,381 % (coverage 22 %), its best recipe reaches 38 % of the maximum, and a tested
forest costs $79 with capital. The furnace's sweeps reach 37 % rather than 30 %, with about the same model error (530
%, coverage 59 %). So with sweeps, nine times the tested forests buys the cell one point of best recipe in its first
year, and a worse map. The table keeps child 4's code as it stands; matching each sweep's runs by what it asked for,
rather than by the recorded recipe, would fix both arms (child 4). Rows, every sweep's close and the comparison's
tables for the fixed arms: [`out/twin/diag_sweeps/`](out/twin/diag_sweeps/).

![child 4's sweeps fixed in both labs, every arm at day 365 (a diagnostic)](out/twin/diag_sweeps/fig/year1_arms.png)

Why seed 1 failed ([`diag_sparse.py`](diag_sparse.py), a diagnostic run under child 5's pin). The first fit, on 7
recipes, sets lengthscales below 1e-4 (on the unit cube) for T_s, x_C2H4 and f_He and 141 for Fe. The three Fe stripes
of each run are then nearly the same inducing point, and the Cholesky of their kernel matrix fails despite its 1e-6
jitter ([`out/twin/diag_sparse_s1_dump.json`](out/twin/diag_sparse_s1_dump.json)). Child 5's `twin/bench.py` already
retries with 10, 100 and 1000 times the jitter, but only for the campaign engine's rows. With that retry seed 1 runs
the year, needing it at 6 of its 11 fits. Every refit starts from the last one (`fit_hypers(..., warm=self.hyp)`), and
through all 11 fits nine inputs keep the first fit's lengthscales; only t_g's moves. The best recipe it tests is one
from day 70, at 34 % of the maximum, against a median 65 % for the other seeds. Its 4,799 tested forests still map the
space well (model error 46 %) ([`out/twin/diag_sparse_s1_retry.json`](out/twin/diag_sparse_s1_retry.json)). So the
retry gets the run past the failure and leaves the optimizer stuck. Seeds 0 and 2, which don't fail, move their
lengthscales between fits ([`out/twin/diag_sparse_s0_trace.json`](out/twin/diag_sparse_s0_trace.json),
[`s2`](out/twin/diag_sparse_s2_trace.json); both rerun their rows exactly), so the freeze is seed 1's. Seed 0 shows a
milder form of it: from its third fit to its last, water's lengthscale stays at 100 to 200, so that model treats
water, which sets the furnace ceilings (below), as nearly irrelevant. A floor on the lengthscales, or a refit that
also tries a cold start, would address the cause. That row isn't used here, since it doesn't come from child 5's code
as it stands.

## Cross-checks on the policy: child 5's and child 4's grids

Child 5's runner grid runs the same campaign engine and virtual lab for the autonomous lab alone: one year from day 0
at the operations model's rate, seven policies, 12 seeds each. Three policies had all 12 seeds at `2a6d898`
([`child5_initial.py`](child5_initial.py), [`out/child5_initial.md`](out/child5_initial.md)):

| Policy (autonomous lab, one year, 12 seeds) | Runs | Model error, all inputs | Truths inside 90 % interval | Best recipe, share of the maximum | Seeds within 5 % |
|---|---|---|---|---|---|
| log EI | 5,854 | 157 % (143 to 180) | 43 % | 96 % (88 to 97) | 7 of 12 |
| UCB | 5,854 | 159 % (137 to 224) | 46 % | 89 % (87 to 97) | 7 of 12 |
| qNIPV (map first) | 5,854 | 42 % (41 to 42) | 88 % | 52 % (41 to 61) | 0 of 12 |

The trade is the policy's: log EI finds the tallest forests within a year but leaves a poor map, and qNIPV maps well
but doesn't look for the top. This report's cell switches from qNIPV to log EI after 129 days and lands between them:
86 % of the maximum and a 46 % error over all inputs at day 365. With each pick optimized it lands at 83 % and 61 %.
It ran about 3,400 runs in its first year to child 5's 5,854.

Child 4's grid on child 2's truth ([`POLICIES.md`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/d42b1c6/twin/POLICIES.md)
at `d42b1c6`) compares the policies alone, with no facility, at 140 runs each: 8 policies and 12 seeds, each seed its
own hidden response. Child 4's sweeps recommend 29 % of the tallest forest, with a held-out error in ln H of 1.95 and
65 % coverage; qNIPV then qLogNEI recommends 67 %, with 0.87 and 88 %. qNIPV alone maps as well as any policy (0.68,
84 %) and recommends under 20 %. No policy gets within 5 % of the maximum by 140 runs. The twin's like-with-like arm
behaves like child 4's qNIPV row, since at 386 runs a year it never reaches the switch to EI. Its map is better than
the sweeps' and its best recipe lower (25 % against 30 % in the twin, or 37 % with
the sweep bug fixed).

## Figures

![throughput](out/fig/throughput.png)

![dataset quality](out/fig/quality.png)

![time to the optimum](out/fig/time_to_optimum.png)

![like with like](out/fig/like_with_like.png)

![cost by category](out/fig/cost_by_category.png)

![labor](out/fig/labor.png)

The same model error over all ten inputs: [`out/fig/quality_all_inputs.png`](out/fig/quality_all_inputs.png).

**Like with like.** Swapping the policies separates the lab from the policy. On furnace recipes at day 365 the model's
error follows the policy: 51 % in the cell with the optimizer and 128 % with sweeps; 35 % in the furnace with the
optimizer and 155 % with sweeps. Those are the old list's; with each pick optimized the cell's optimizer misses by
69 % and the furnace's by 48 %. The furnace run by the optimizer has the best model on its own recipes, but misses by
1,029 % over all ten inputs, because it never varies He or a separate preheat. The best height follows water control:
at year 1, 376 µm (sweeps) and 371 µm (optimizer) in the furnace without it, 2,368 µm with a bubbler, and 2,182 and
2,179 µm in the cell. With each pick optimized the optimizers' best recipes at year 1 come to about 2,090 µm in the
cell and 320 µm in the furnace without water control, so the order holds.

Animation (preliminary, unlisted): [youtu.be/GZnuMW4sE18](https://youtu.be/GZnuMW4sE18). It shows the response surface
filling in on one slice, the autonomous lab against the furnace without water control. On this seed's slice the
hand-run lab's error dips below the cell's from day 1,450 to 2,260; over held-out furnace recipes and 16 seeds it
stays higher.

## Where the autonomous lab doesn't win

- On this truth the tallest forest needs water control but neither He nor a separate preheat
  ([`furnace_ceiling.py`](furnace_ceiling.py),
  [`out/standin/furnace_ceilings.json`](out/standin/furnace_ceilings.json)). The furnace with a bubbler and sweeps
  gets within 5 % of the maximum in 14 of 16 seeds (median day 588) and ends year 5 at 96 %. The cell's optimizer gets
  there in 6 of 16 and levels off at 86 to 88 % (old list; with each pick optimized it ends year one at 83 %). The
  plateau is the policy's: with log EI from day 0, child 5's grid reaches 96 % within a year on the same engine and
  truth (above), but its model misses by 157 % (46 % here). Run count alone doesn't explain it, since the cell's own
  policy stays under 90 % through ten years and about 36,000 runs.
- That depends on the truth. On child 2's truth (`twin/truth.py`, fitted to published growth data; maxima of 9.8 to
  12.1 mm), the furnace compared here, which has no He line, gets within 5 % of the tallest forest on none of 16 truth
  seeds ([`furnace_ceiling_twin.py`](furnace_ceiling_twin.py),
  [`out/twin_truth/furnace_ceilings.md`](out/twin_truth/furnace_ceilings.md)). With a bubbler, a furnace reaches a
  median 85 % of it (67 to 95 %) when the gas is heated with the substrate, and 71 % with the preheat off; without
  water control, 15 to 18 %. An He line adds little (a median 86 %, and 1 of 16 seeds within 5 %). The rest of the gap
  is the separate preheat: child 2's optimum heats the gas 15 to 163 °C below the substrate, which the single-zone
  furnace compared here can't do (one with a separate preheater upstream could). So on that truth the furnace can't
  match the cell's tallest forest, and the comparison of time to the optimum may flip once child 5's twin rows land;
  in the twin's first year the cell's best recipe is already ahead (65 % of the maximum against 30 %, or
  37 % with child 4's sweep bug fixed).
- The cell costs more each year: $145k in year 2 at midpoints with capital ($88k without), against $65k by hand. Its
  advantage is the cost per tested forest.
- The cell needs about 1,040 person-hours in year 2, against 1,290 by hand, and more of them are undergraduate hours
  (628 against 419).
- Its model gets worse after year 1. The error on furnace recipes rises from 51 % at day 365 to 76 % at year 5, on the
  old list (with each pick optimized, on ORC, 69 % at day 365 and 82 % at year 5), and the share of truths inside the
  90 % interval falls from 84 % to 49 % (78 % to 47 %). The steps line up with the campaign engine's refits, which come on
  a doubling schedule. Whether a policy that keeps spending runs on the map holds the error down is untested.
- The furnace runs from day 0; the cell is ready between day 60 and day 100. In the twin both labs wait for the
  facility (a median of 83 days).
- In the twin's first year the cell waits for a person after a fault for 887 h (10 % of the year), more than its
  maintenance, checks, gas changes and unloading together (568 h). Child 1's furnace logs no faults, so the hand-run
  lab's hours are optimistic. An on-call person who resets faults remotely recovers about a third of that wait in a
  what-if (above); the rest needs a person in the lab.
- On its own recipes the furnace's model can be better. Run by the optimizer, it misses furnace recipes by 35 % at day
  365, against 51 % for the cell. With each pick optimized: 48 % against 69 %. In the twin's first year, run by the
  cell's policy, the hand-run lab misses held-out recipes over all inputs by 70 %, against 64 % in the cell (with the
  caveats above).

## Sentences for the proposal

Checked with cringe-filter (proposal context). Every number will move when the ORC grid runs; keep the word
"simulated" with them.

In a simulated comparison (preliminary; 16 seeds per arm), the autonomous lab grows and tests about 3,600 forests a
year. That is 14 times as many as a group growing them by hand in a tube furnace and testing them on a shared
nanoindenter. Each tested forest costs about $40 with the instrument's capital spread over seven years, against about
$250 by hand. The instrument costs more each year, so the saving comes from throughput. After one year, a model
trained on the autonomous lab's data predicts the height of held-out recipes with a typical error of about 50 %; the
hand-run lab's data, with recipes chosen one factor at a time, give about 155 %. Much of that gap is how the recipes
are chosen: run by the instrument's policy, the hand-run lab's model does about as well in the first year. A second
simulation, built from separate models of the facility, the growth physics and the decision policies, gives the same
picture for the first year: about 18 times as many tested forests, at about $40 each against about $270. In that
simulation the instrument grows forests 56 % of the year; the hand-run furnace grows them 10 % of it and stands idle
outside working hours. Run with the hand-run lab's one-factor-at-a-time sweeps, the instrument in that simulation
tests nine times as many forests, yet its map is worse and its best recipe about the same (38 % of the maximum against
37 %). On the first simulation's response, a furnace that can set water finds a taller forest sooner than the
instrument's optimizer: 96 % of the maximum after five years, against 88 %. There, the tallest forest needs water
control but neither He nor a separate preheat. On the second simulation's response, fitted to published growth data,
the tallest forest also needs the gas preheated apart from the substrate, and a single-zone furnace with water control
reaches only about 85 % of it. Pointed only at the tallest forest (log expected improvement), the same simulated
instrument reaches 96 % of the maximum within a year, with a much poorer map. What the instrument adds is the size of
the map of the growth window, the cost of each point on it, recipes a furnace can't run, and the choice between
mapping and optimizing. Which of the two responses holds is itself a question the instrument can settle, since it sets
the preheat apart from the substrate.

## Stand-ins, and where the siblings differ

| Piece | Stand-in here | Sibling | Difference |
|---|---|---|---|
| Truth | `simulation/campaign/virtual_lab.py` (PR 70) | child 2, `twin/truth.py` | Child 2's tallest forests are 9.8 to 12.1 mm, against 2.5 mm here (child 5's note). Compared for what a furnace can reach (on child 2's truth a furnace with a bubbler gets 85 % of the maximum, against 100 % here) and, in the twin's first year, for both labs (above). |
| Policies | the campaign engine's `qnipv_ei` and a one-factor-at-a-time class | child 4, `twin/policies.py` | Child 4's manual policy sweeps water, plans a week at a time and quotes 5 growths a day (Hajilounezhad et al. 2021). |
| Facility | the operations model's rate and the BYU calendar | child 1, `twin/campaign.py` | Child 1 draws the ready day from a triangle with mode 80 (uniform here) and starts on Monday 2028-01-03 (2027-09-01 here, which only shifts holidays). Child 1 doesn't model water control, and it holds the hand-run lab to the same ready day (day 91 for seed 0); here the furnace runs from day 0, as a lab that already exists would. |
| Costs | child 3's `econ.annual` | the same | `cost_standin.py` stays as the cross-check (`costs_standin` in the summary). |

Rows came from four grids, each run from a frozen worktree:

- `ccf54a7`: the autonomous lab's decade;
- `d75bd2a`: the furnace without water control, and the furnace run by the optimizer;
- `f128e7c`: the furnace with a bubbler;
- `fe67d06`: the cell running sweeps. This arm was rerun: before this commit the sweeps took the schedule's four
  repeats after 11,708 runs and ran only their two lowest levels.

[`MANIFEST.csv`](MANIFEST.csv) lists every file with its sha256 and the code that made it.

## Rerun

```bash
export TWIN_ECON_ROOT=/path/to/a/checkout/of/claude/twin-econ   # without it, costs come from cost_standin.py
python twin/report/standin.py --arms auto,conv,conv_w --seeds 0-15 --years 10 --workers 4
python twin/report/standin.py --arms auto_ofat,conv_bo --seeds 0-15 --years 5 --workers 4
python twin/report/compare.py --rows twin/report/out/standin/rows     # out/summary.json, out/tables.md
python twin/report/figures.py                                         # out/fig/*.png; checks text layout
python twin/report/animate.py                                         # out/anim/campaign_side_by_side.mp4
python twin/report/furnace_ceiling.py                                 # the furnace's reach on the stand-in truth
TWIN_TRUTH_ROOT=/path/to/a/checkout/of/claude/twin-truth \
  python twin/report/furnace_ceiling_twin.py --seeds 16              # the same on child 2's truth, 15 min on 4 cores
python -m pytest twin/report/tests -q                                 # statistics and the twin-row reader, seconds
```

When child 5's twin rows land (its `initial_twin` grid of one year and 12 seeds, or the ORC grid), the same scripts
read them directly:

```bash
python twin/report/compare.py --bench twin/out/bench/runs/initial_twin*.jsonl --out twin/report/out/twin
python twin/report/compare.py --bench twin/out/bench/runs/full_twin*.jsonl --out twin/report/out/twin_decade
python twin/report/figures.py --summary twin/report/out/twin/summary.json --fig twin/report/out/twin/fig
python twin/report/figures.py --summary twin/report/out/twin_decade/summary.json --fig twin/report/out/twin_decade/fig
```

`compare.from_twin_row` maps child 5's arms onto this report's: `proposed+nipv_then_lognei` is the autonomous lab,
`conventional+conventional` the conventional lab, and `proposed+conventional` and `conventional+nipv_then_lognei` the
like-with-like pair; the other arms keep their names. Three measures differ from the stand-ins: time to the optimum
follows the best recipe tested so far (judged by the truth) instead of the model's recommendation, the model's error
is over all inputs only, and each seed has its own true maximum. One-year rows get one figure of every arm at day 365
(`year1_arms.png`) instead of the time courses. Child 5 runs the cell's exact-GP arms, `proposed+nipv_then_lognei`
among them, on ORC for one year only (their DEC-674), so its decade grid (`full_twin`, 16 seeds) has no exact-GP
autonomous arm. There, `proposed+sparse_hybrid` takes the autonomous lab's column: the same qNIPV-then-EI policy on
the campaign engine's inducing-point GP, as in the stand-ins. The tables and the headline name it whenever it does,
and it keeps its own name when exact-GP rows are present (DEC-685). An arm with fewer than 12 seeds is left out of
every table and figure and listed in `tables.md`; `--min-seeds 1` is for format tests only.

The twin rows in [`out/twin/rows/`](out/twin/rows/) were made in a checkout of `claude/twin-repro` at `db56787`, whose
CLI reruns itself under child 5's portable pin, and read here:

```bash
python -m twin.bench ids $(for a in proposed+sparse_hybrid conventional+conventional proposed+conventional; do
  for s in $(seq 0 11); do echo twin_${a}_s${s}_1y; done; done) --slice child6 --workers 3
python -m twin.bench ids twin_proposed+sparse_hybrid_s12_1y --slice child6b --workers 1     # seed 1 failed
python -m twin.bench ids $(for s in $(seq 0 11); do echo twin_proposed+sobol_s${s}_1y; done) --slice child6c --workers 1
python -m twin.bench ids $(for s in $(seq 0 11); do echo twin_conventional+sparse_hybrid_s${s}_1y; done) \
  --slice child6d --workers 3                                    # seeds 4 and 6 failed
python -m twin.bench ids twin_conventional+sparse_hybrid_s12_1y twin_conventional+sparse_hybrid_s13_1y \
  --slice child6e --workers 2                                    # seed 13 failed
python -m twin.bench ids twin_conventional+sparse_hybrid_s14_1y --slice child6f --workers 1
# in this repo, with the files copied to twin/report/out/twin/rows/
R=twin/report/out/twin/rows
python twin/report/compare.py --bench $R/initial_twin.slice-child6.jsonl $R/adhoc.slice-child6b.jsonl \
  $R/initial_twin.slice-child6c.jsonl $R/adhoc.slice-child6d.jsonl $R/adhoc.slice-child6e.jsonl \
  $R/adhoc.slice-child6f.jsonl --drop "proposed+conventional=<the reason in tables.md>" --out twin/report/out/twin
python twin/report/figures.py --summary twin/report/out/twin/summary.json --fig twin/report/out/twin/fig
for m in dump retry; do      # why seed 1 of the sparse-GP cell fails (a diagnostic; retry takes about 9 minutes)
  PYTHONHASHSEED=0 python twin/report/diag_sparse.py --repro /path/to/claude/twin-repro --mode $m \
    --out twin/report/out/twin/diag_sparse_s1_$m.json
done
for s in 0 2; do              # the same fits on two seeds that don't fail (about 7 minutes each)
  PYTHONHASHSEED=0 python twin/report/diag_sparse.py --repro /path/to/claude/twin-repro --mode trace --seed $s \
    --out twin/report/out/twin/diag_sparse_s${s}_trace.json
done
# child 4's sweeps with each sweep's runs found by a tag (a diagnostic), both labs, about 7 minutes; then the
# comparison with those rows first, so they replace the comparison's sweep rows
PYTHONHASHSEED=0 python twin/report/diag_sweeps.py --repro /path/to/claude/twin-repro \
  --out twin/report/out/twin/diag_sweeps --seeds 0-11
python twin/report/compare.py --bench twin/report/out/twin/diag_sweeps/rows.jsonl $R/initial_twin.slice-child6.jsonl \
  $R/adhoc.slice-child6b.jsonl $R/initial_twin.slice-child6c.jsonl $R/adhoc.slice-child6d.jsonl \
  $R/adhoc.slice-child6e.jsonl $R/adhoc.slice-child6f.jsonl --out twin/report/out/twin/diag_sweeps/compare
python twin/report/figures.py --summary twin/report/out/twin/diag_sweeps/compare/summary.json \
  --fig twin/report/out/twin/diag_sweeps/fig --diag-sweeps
# what-if: an on-call person resets faults remotely (child 1's remote_reset), the Sobol cell, about 6 minutes
PYTHONHASHSEED=0 python twin/report/whatif_remote_reset.py run --repro /path/to/claude/twin-repro \
  --rows twin/report/out/twin/whatif/remote_reset.jsonl --seeds 0-11 --check 0
python twin/report/whatif_remote_reset.py summary --rows twin/report/out/twin/whatif/remote_reset.jsonl \
  --baseline $R/initial_twin.slice-child6c.jsonl --out twin/report/out/twin/whatif_remote_reset.json
```

On one runner core a decade of the autonomous arm took 4 to 7 minutes a seed (median 351 s), the furnace 23 to 73 s
without water control and about 2 minutes with it. Under child 5's pin a year of the twin took 9 to 13 minutes a seed
for the sparse-GP cell (median 649 s). Sobol recipes took about 1.5 minutes and the hand-run lab 12 to 45 s.
