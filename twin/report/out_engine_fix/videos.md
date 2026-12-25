# What would change in the videos (issue 72, 2026-12-25)

Nothing here was re-rendered or uploaded. "Old" is what the published cut shows; "new" is the same quantity with the
campaign engine's search fixed (each pick optimized), where this branch redid it on the runner. "Not redone" means it
needs rows the runner could not finish in this session: the cell's years 2 to 10 with the new search are in
[`twin/orc/ENGINE_PLAN.md`](../../orc/ENGINE_PLAN.md) and child 6's twin year is tier 2 of
[`twin/orc/FIX_PLAN.md`](../../orc/FIX_PLAN.md). Numbers: [`summary.json`](summary.json), made by
[`twin/report/search_fix.py`](../search_fix.py).

## Narrated status v4 ([Z0ajEvhfwhA](https://www.youtube.com/watch?v=Z0ajEvhfwhA)) and v5 ([b2hv5sJhPR4](https://www.youtube.com/watch?v=b2hv5sJhPR4))

Both videos show the same card `twin_2` (v4 `cards.py` lines 284 to 310, v5 lines 291 to 317) and say the same
`[twin_2]` line (v4 `script.md` line 231, v5 line 263), with numbers from each folder's `twin_numbers.json`.

| Where | What it says now | Old | New | Status |
|---|---|---|---|---|
| Card `twin_2`, title | "A furnace that sets the water finds the tallest forest more often: 14 of 16 tries, the cell 6" | 14 and 6 of 16 seeds within 5 % of the maximum in 10 years | not redone. The same count at day 365, redone: furnace with a bubbler 5 of 16, the cell 0 of 16 with each pick optimized (0 of 16 on the old list) | the decade is in the ORC plan |
| Card `twin_2`, bar "the cell" under "Best recipe after 5 years, share of the tallest forest possible:" | "88 %" | 88 % at year 5 | not redone. At year 1, redone: 83 % with each pick optimized against 86 % on the old list (paired -3.5 points, -6.2 to -0.9) | year 5 is in the ORC plan |
| Card `twin_2`, bars "furnace, water set" and "furnace, no water control" | "96 %", "15 %" | 96 %, 15 % | unchanged: the hand-run furnaces sweep one factor at a time and use no Bayesian optimization | not affected |
| Card `twin_2`, lines 1 and 2 | "The gap is how the cell picks recipes: another rule reaches 96 % in a year," / "but its predictions for untried recipes are then off by 157 %." | 96 %, 157 % (log EI from day 0, the engine's `c70` grid, 12 seeds, old list) | not redone on this runner (the engine's `ei~opt` year is in the ORC plan); 3 of its 12 seeds finished here, too few to compare (seed 0: best recipe 89 % against 85 %, model error 182 % against 133 %; seed 1: best recipe 82 % against 88 %, model error 303 % against 148 %; seed 3: best recipe 84 % against 95 %, model error 14,714 % against 145 %, against the old list on the same seeds) | in the ORC plan |
| Card `twin_2`, last line | "Where the best recipe also needs the gas preheated on its own, the furnace gets within 5 % in none of 16." | 0 of 16 | unchanged: the hand-run furnace on child 2's truth | not affected |
| Spoken `[twin_2]`, sentence 2 | "If the tallest forest only needs the water set right, a furnace with a bubbler gets within 5 percent of it in 14 of 16 simulated tries, the cell in 6." | 14, 6 | not redone (as the title) | the decade is in the ORC plan |
| Spoken `[twin_2]`, sentence 3 | "The gap is how the cell picks recipes, so that's what we'd tune next." | no number | No number changes. "How the cell picks" means its rule (qNIPV, then EI), and with the search fixed the rule still trails in year one: the cell's best recipe is 83 % against the bubbler furnace's 94 %. Whether another rule still does better needs the engine's log-EI year with the new search (ORC plan). | holds; the year-five and ten-year counts it sits beside are not redone |

Cards and lines that don't rest on the campaign engine:

- Card `twin_1` and the spoken `[twin_1]` ("The cell grows forests 56 percent of the year, the furnace 10, so it tests
  about 18 times as many, at 40 dollars a forest against 267"): child 6's twin year (the twin's own sparse-GP arm in
  child 1's facility), fixed in PR 107 but not redone; tier 2 of `twin/orc/FIX_PLAN.md`.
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

Years 2 to 10 of the animation (its frames from day 371 to day 3,640) need the cell's decade with the new search,
which is in the ORC plan.
