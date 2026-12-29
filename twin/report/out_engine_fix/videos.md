# What would change in the videos (issue 72, 2026-12-25; the decade and the `c70` year on ORC, 2026-12-29)

Nothing here was re-rendered or uploaded. "Old" is what the published cut shows; "new" is the same quantity with the
campaign engine's search fixed (each pick optimized). The first year was redone on the runner (2026-12-25); the
decade, random search over it and the engine's log-EI year (`c70`, 12 seeds) were redone on ORC (2026-12-29), where
every arm, old and new, is an ORC row and ORC rows are compared only with ORC rows. On the old list ORC reproduces the
published numbers exactly. Numbers: [`summary.json`](summary.json) (runner) and
[`orc/summary.json`](orc/summary.json) (ORC), made by [`twin/report/search_fix.py`](../search_fix.py) and
[`search_fix_orc.py`](../search_fix_orc.py). Child 6's twin year (tier 2 of
[`twin/orc/FIX_PLAN.md`](../../orc/FIX_PLAN.md)) is not redone here.

## Narrated status v4 ([Z0ajEvhfwhA](https://www.youtube.com/watch?v=Z0ajEvhfwhA)) and v5 ([b2hv5sJhPR4](https://www.youtube.com/watch?v=b2hv5sJhPR4))

Both videos show the same card `twin_2` (v4 `cards.py` lines 284 to 310, v5 lines 291 to 317) and say the same
`[twin_2]` line (v4 `script.md` line 231, v5 line 263), with numbers from each folder's `twin_numbers.json`.

| Where | What it says now | Old | New | Status |
|---|---|---|---|---|
| Card `twin_2`, title | "A furnace that sets the water finds the tallest forest more often: 14 of 16 tries, the cell 6" | 14 and 6 of 16 seeds within 5 % of the maximum in 10 years | 14 and **0** of 16 (ORC). With each pick optimized the cell gets within 5 % in none of 16 seeds in ten years; on the old list ORC gives the published 6 of 16. The furnace with a bubbler is unchanged (14 of 16, median day 588), and random search in the cell gets 0 of 16 | **changes**: "the cell 6" becomes "the cell none"; the title's point, that the furnace with a bubbler finds the tallest forest more often, holds and grows |
| Card `twin_2`, bar "the cell" under "Best recipe after 5 years, share of the tallest forest possible:" | "88 %" | 88 % at year 5 | **87 %** (86 to 88) with each pick optimized (ORC); the old list on ORC gives the published 88 % (88 to 89). Paired change -2.7 points (95 % interval -4.5 to -1.2; 1 of 16 seeds better). Random search in the cell: 53 % | **changes** by one point |
| Card `twin_2`, bars "furnace, water set" and "furnace, no water control" | "96 %", "15 %" | 96 %, 15 % | unchanged: the hand-run furnaces sweep one factor at a time and use no Bayesian optimization | not affected |
| Card `twin_2`, lines 1 and 2 | "The gap is how the cell picks recipes: another rule reaches 96 % in a year," / "but its predictions for untried recipes are then off by 157 %." | 96 %, 157 % (log EI from day 0, the engine's `c70` grid, 12 seeds, old list) | **86 %** and **287 %** (ORC, all 12 seeds; the old list on ORC gives the published 96 % and 157 %). The best recipe's paired change is -9.3 points (95 % interval -16.2 to -3.7; 2 of 12 seeds better); the model's error is higher on 11 of 12 seeds, and passes 2,000 % on 3 | **changes**: "another rule reaches 86 % in a year" and "off by 287 %". With the search fixed, the one other rule tested no longer reaches the furnace with a bubbler's level, so these lines no longer support "the gap is how the cell picks recipes" |
| Card `twin_2`, last line | "Where the best recipe also needs the gas preheated on its own, the furnace gets within 5 % in none of 16." | 0 of 16 | unchanged: the hand-run furnace on child 2's truth | not affected |
| Spoken `[twin_2]`, sentence 2 | "If the tallest forest only needs the water set right, a furnace with a bubbler gets within 5 percent of it in 14 of 16 simulated tries, the cell in 6." | 14, 6 | 14, **0** (as the title) | **changes**: "the cell in 6" becomes "the cell in none" |
| Spoken `[twin_2]`, sentence 3 | "The gap is how the cell picks recipes, so that's what we'd tune next." | no number | No number changes. With the search fixed the cell's rule still trails the furnace with a bubbler (87 % against 96 % at year 5; 0 of 16 seeds within 5 % against 14), and log EI from day 0, the one other rule tested, reaches 86 % in a year with a model off by 287 %. How the cell picks recipes is still where the gap is, but no rule run here closes it | holds as a plan; the evidence beside it changes |

Cards and lines that don't rest on the campaign engine:

- Card `twin_1` and the spoken `[twin_1]` ("The cell grows forests 56 percent of the year, the furnace 10, so it tests
  about 18 times as many, at 40 dollars a forest against 267"): child 6's twin year (the twin's own sparse-GP arm in
  child 1's facility), fixed in PR 107. Tier 2 of `twin/orc/FIX_PLAN.md` reran the cell's arm on ORC with both fixes
  (2026-12-29, 14 of 16 seeds; seeds 1 and 15 fail at the sparse GP's first fits). A first look (`compare.py --bench`
  on `twin/out/bench/runs/fix_child6.slice-twin-fix-chain-*.jsonl`): the cell grows forests 56 % of the year (4,951 of
  8,766 hours, median), tests 3,432 forests in year one (3,233 to 3,697) and spends $24 a tested forest without
  capital. The published numbers are 56 %, 3,448 and $24 (old code, runner rows, 12 seeds), so the card's cell numbers
  look unchanged. That's a cross-machine comparison, though, and a first look, not a redone page. The furnace's
  numbers come from child 4's weekly sweeps, which use no Bayesian optimization and were not rerun.
- Card `twin_3` and the spoken `[twin_3]` (ten years, "11 times as many tested forests for 1.7 times the cost"):
  child 3's random policy, not affected.

## Child 6's campaign animation ([GZnuMW4sE18](https://youtu.be/GZnuMW4sE18), earlier cut [Y5r_zh-ujbE](https://youtu.be/Y5r_zh-ujbE))

Seed 1, `twin/report/animate.py`, the autonomous lab on the old list for ten years. Redone here: its first year,
recomputed as `animate.py` does (the old values come out exactly as published in `twin/report/out/anim/animation.json`).

| Where | Old | New (year 1 with each pick optimized) |
|---|---|---|
| Title: "In year one the autonomous lab's map of the furnace's window misses by 85 %; by hand, 219 %" | 85 %, 219 % | 87 %, 219 % (the hand-run lab is unchanged) |
| First week under 50 % (`animation.json`, not on screen) | day 133 | none in year 1 |
| Autonomous lab's on-screen text, day 182 | 1,161 growths, 551 tested / model's typical error here: 66 % | 1,174 growths, 472 tested / model's typical error here: 72 % |
| the same, day 273 | 2,344 growths, 1,316 tested / model's typical error here: 86 % | 2,385 growths, 1,194 tested / model's typical error here: 87 % |
| the same, day 364 | 3,307 growths, 2,263 tested / model's typical error here: 70 % | 3,339 growths, 2,132 tested / model's typical error here: 87 % |

Years 2 to 10 of the animation (its frames from day 371 to day 3,640) were not recomputed: the cell's decade with the
new search now exists on ORC (`rows_orc/auto_y10_s1.json`), but plan B's rows carry no animation snapshots.
