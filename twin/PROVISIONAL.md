# What rests on the twin's Bayesian-optimization arms, and whether it has been redone

Issue 72, 2026-12-25. Two faults sat in every Bayesian-optimization (BO) arm of the twin on `main` up to `ade0b72`:

1. **Landed runs stayed pending.** `Policy.inflight()` (`twin/policies.py`) matched each proposed run with the
   history by recipe, but the history carries the catalyst film the lab *measured*, about 0.01 off the proposal in
   unit terms in 96 % of runs (`twin/out/checks/pace/README.md`). In child 1's facility almost no run ever left the
   pending set: about 425 runs counted as in flight at day 120 and 4,230 at day 365, and every exact-GP decision
   conditioned on them. This fault only acts where results land after the next decision: the facility's rows (the
   bench's `twin` engine, ORC's twin rows, child 6's twin year). In `twin/policy_loop.py` every batch lands before
   the next decision, and the sparse-GP arms (`sparse_*`) and the campaign engine never pass pending runs, so it
   does not touch them.
2. **The acquisition function was never optimized.** The GP arms scored 512 Sobol plus up to 256 local candidates,
   `mf_qnipv` 192, the sparse arms 512 or 1,024; there was no `optimize_acqf` anywhere in `twin/`. This touches
   every BO arm in every loop: the exact-GP and PI-GP arms, `nipv_then_lognei`, `cost_aware`, `hybrid_ucb`,
   `mf_qnipv`, the sparse arms, the campaign engine's arms (`simulation/campaign/engine.py`, which the stand-ins
   and the `c70` rows use), and the film choice in `GPArm.catalyst_lots`.

<!-- engine-fix:start -->
**The campaign engine, fixed on 2026-12-25.** PR 107 fixed the twin's arms; `simulation/campaign/engine.py` kept the
fixed list until branch `claude/issue-72-20261225-1350`, which optimizes each pick over the continuous recipe space
(`search_batch`; the old list stays selectable as `search="list"`, and reproduces child 6's rows exactly). Redone with
it on the runner: the stand-ins' first year for the cell's optimizer and the first two for the furnace's (16 seeds),
random search in the cell (new); see [`twin/report/README.md`](report/README.md), section "The campaign engine's
search, fixed", and [`twin/report/out_engine_fix/`](report/out_engine_fix/tables.md). The rest (the stand-ins past
those years and the `c70` grid) was planned in [`twin/orc/ENGINE_PLAN.md`](orc/ENGINE_PLAN.md); on 2026-12-29 ORC
ran the stand-ins and the `c70` grid's log-EI year (below), not the rest of that grid. The raw
record of every optimized decision (the list and its values, every start and where it ended, the optimizer's path, the
picks, and the sparse GP every tenth decision) is kept out of git, in the pre-release
[`engine-search-decision-logs-2026-12-25`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/tag/engine-search-decision-logs-2026-12-25)
(the size and sha256 of every file in its `LOGS_MANIFEST.csv`).

**On ORC, 2026-12-29** ([`twin/orc/session-2026-12-29.md`](orc/session-2026-12-29.md)): plan B of `ENGINE_PLAN.md` and
its extra arms ran every stand-in arm on the fixed engine, the cell's optimizer both ways, random search and the two
furnaces for ten years and the cell's sweeps and the furnace's optimizer for five (16 seeds each). Every ORC row matches
the runner's row of the same run over the years both cover. With each pick optimized the cell gets within 5 % of the tallest forest in 0 of 16
seeds in ten years (6 of 16 on the old list, 14 of 16 for the furnace with a bubbler), and its best recipe at year 5 is
87 % (88 % on the old list); see the section in [`twin/report/README.md`](report/README.md), its comparison table (now
with both searches and random search) and [`twin/report/out_engine_fix/orc/`](report/out_engine_fix/orc/tables.md).
On the engine's log-EI year (`c70`, all 12 seeds) ORC's old-list rows give the published 96 % and 157 %; with each
pick optimized log EI reaches 86 % of the maximum in a year, with a model off by 287 %.
<!-- engine-fix:end -->

Each page below carries a "Provisional" note at its top until its results are redone with both fixes; the note
comes off only then. Non-BO arms (random, Sobol, grid, heuristic, tiered, the conventional sweeps) are unaffected,
but tables that rank them against BO arms are not.

## Pages and docs

| Page | Rests on | Status |
|---|---|---|
| [`twin/POLICIES.md`](POLICIES.md) (results tables) and its figures in `twin/out/policies/` | child 4's 140-run grid in `policy_loop.py`: fault 2 | **child 2's truth: redone** with both fixes (7 of 8 arms, 12 seeds, 2026-12-25; the physics-mean GP arm is in the ORC plan); the virtual lab's table and figures: provisional |
| [`twin/report/README.md`](report/README.md) and `twin/report/out/` (tables, headline, `child5_initial.md`, the sweep diagnostic) | child 6's twin year (sparse-GP qNIPV then EI in the facility) and the stand-ins (campaign engine's sparse arms): fault 2; the twin year's GP arms also fault 1 | provisional, except the section "The campaign engine's search, fixed", [`twin/report/out_engine_fix/`](report/out_engine_fix/tables.md) and the comparison table: **redone** with the fixed engine (2026-12-25 on the runner: the cell's first year, the furnace optimizer's first two, random search; 2026-12-29 on ORC: every stand-in arm over its full horizon, ten years for the cell's optimizer on both searches, and the comparison table with both searches and random search) |
| [`twin/out/bench/sizing.md`](out/bench/sizing.md), `sizing.json` | exact-GP row costs measured with fault 1 | provisional; the rows with both fixes are re-timed in [`twin/orc/FIX_PLAN.md`](orc/FIX_PLAN.md) (2026-12-25), this page is not rewritten |
| [`twin/orc/BRIEF.md`](orc/BRIEF.md) and its template | the same sizes | provisional; the plan for the fixed code is [`twin/orc/FIX_PLAN.md`](orc/FIX_PLAN.md) |
| [`twin/out/checks/pace/README.md`](out/checks/pace/README.md) | measures the old code by design | stays as the "before" record |
| [`design/growth/options/twin-ops-cost.md`](../design/growth/options/twin-ops-cost.md) | quotes child 6's twin year (56 % of hours growing) and "qNIPV then EI" | provisional until the twin year is redone (tier 2 of `FIX_PLAN.md`); its note says so since 2026-12-25 |
| [`outreach/twin/orc-long-qos-request-2026-12-23.md`](../outreach/twin/orc-long-qos-request-2026-12-23.md) (a draft, never sent) | UCB rows of 167 to 834 h, which come from fault 1 | hold; premise changed: with both fixes a UCB year is about 279 m12 hours in 4 chained 72 h jobs (`FIX_PLAN.md`), so the plan needs no long QOS |
| `twin/orc/session-2026-12-14.md`, `-18.md`, `-23.md` | BO rows run or sized on the old code | a note at the top (PR 106); otherwise not edited |
| the work log, the slice status pages | records of what ran | historical; not edited |
| `twin/policies.py`, `simulation/campaign/engine.py` (warning comments from PR 106) | the code itself | `policies.py`'s removed in PR 107, whose fix replaces that code; `engine.py`'s removed on 2026-12-25 with its own fix (`search_batch`) |

## Figures

- `twin/out/policies/prelim_truth2_140_{curves,dots,tradeoff}.png` (with their `.csv`, `.json` and `_summary.json`):
  **redone** with both fixes on 2026-12-25 (7 arms; the physics-mean GP arm dropped until ORC reruns it).
- `twin/out/policies/prelim_virtual_140_*.png` (with their `.csv`, `.json` and `_summary.json`): child 4's grid,
  still the old code.
- `twin/report/out/twin/fig/year1_arms.png`, `hours.png`, `labor.png`, `cost_by_category.png`, and
  `twin/report/out/twin/diag_sweeps/fig/year1_arms.png`: child 6's twin year (the cell runs a sparse BO arm).
- `twin/report/out/fig/throughput.png`, `quality.png`, `quality_all_inputs.png`, `time_to_optimum.png`,
  `like_with_like.png`, `labor.png`, `cost_by_category.png`, and the animation frames in `twin/report/out/anim/`:
  the stand-ins (campaign engine's sparse arms).
- `twin/out/checks/pace/pace.png`: the old code's pace, kept as the "before".
- `twin/report/out_engine_fix/fig/best_recipe_year1.png` and `model_error_year1.png`: **new**, the stand-ins' first
  year with the fixed engine (2026-12-25).
- `twin/report/out_engine_fix/orc/fig/within5_decade.png`, `best_recipe_decade.png` (and the year-one pair redrawn
  from ORC rows): **new**, the stand-ins' decade with the fixed engine, every arm an ORC row (2026-12-29).

## Videos (none re-rendered or uploaded here)

- Child 6's campaign animation, unlisted: [youtu.be/GZnuMW4sE18](https://youtu.be/GZnuMW4sE18) (and the earlier
  cut [Y5r_zh-ujbE](https://youtu.be/Y5r_zh-ujbE)): the autonomous lab is the campaign engine's sparse
  qNIPV-then-EI arm.
- Narrated status v4, final [Z0ajEvhfwhA](https://www.youtube.com/watch?v=Z0ajEvhfwhA) (first complete cut
  [MpSZt2qkWVc](https://www.youtube.com/watch?v=MpSZt2qkWVc)): its twin cards (`media/narrated/2026-12-13-v4/twin_numbers.json`)
  quote child 6's twin year (3,448 tested forests, 56 % growing, $40 a tested forest) and the stand-ins (best recipe
  88 % by year 5; 6 of 16 seeds within 5 %; log EI 96 %).
- Narrated status v5, final [b2hv5sJhPR4](https://www.youtube.com/watch?v=b2hv5sJhPR4) (first complete cut
  [ji1BwoavwBE](https://www.youtube.com/watch?v=ji1BwoavwBE)): the same twin cards
  (`media/narrated/2026-12-16-v5/twin_numbers.json`).

The cost-only cards (child 3's ten-year costs, `twin/econ_out/`) use the random policy on child 1's facility and
are not affected.

The exact cards and spoken lines that would change, with old and new numbers (the first year redone on the runner,
the decade and the `c70` year on ORC): [`twin/report/out_engine_fix/videos.md`](report/out_engine_fix/videos.md).
Card `twin_2` changes in three places: "the cell 6" becomes none (0 of 16), "88 %" becomes 87 %, and "96 %" and
"157 %" become 86 % and 287 %. The stall study of 2026-12-31 ([`twin/report/out_stall/README.md`](report/out_stall/README.md))
found no rule that beats one factor at a time at year one, so it adds no change to the card. Nor did the
recommendation study of the same day ([`twin/report/out_rec/README.md`](report/out_rec/README.md)): no rule for the
final pick, with or without confirmation runs, beats one factor at a time at year one, so it adds no change either.
The cell's five- and ten-year numbers with its fixes and that rule await [`twin/orc/STALL_PLAN.md`](orc/STALL_PLAN.md).

## Proposal numbers

None. `proposal/` (the national-priorities mapping, the shared-use plan, the strategy pages, the timeline) quotes
no twin result, and `proposal/canonical.yaml` does not exist yet. A future proposal sentence that cites the twin
should cite only redone results.

## ORC rows made on the old code

Array 16646278 (the twin's exact-GP qNIPV one-year rows, plan `d3341fc`), the 2026-12-14 tier-1 rows (`twin-decade`
sparse rows, `twin-window-1y*`, `c70-decade`) and the calibration rows all ran with both faults. They stay as "before"
comparisons and are not mixed with new rows. Array 16646278's results were fetched on 2026-12-29 (10 rows; seeds 1 and 2 were cut
at 72 h and wrote nothing) and stay that "before" record. On 2026-12-29 ORC ran the fixed engine's stand-in rows (plan B
of [`twin/orc/ENGINE_PLAN.md`](orc/ENGINE_PLAN.md) and its extra arms, all fetched), the `c70` log-EI year on all 12
seeds, both searches (`c70-ei-1y-orc.json`, cut from `engine-search-c70.json`; the rest of that plan was not
submitted), and tiers 1 and 2 of [`twin/orc/FIX_PLAN.md`](orc/FIX_PLAN.md) (chained, still running; tier 2's single
rows finished, 28 of 32, and are fetched; tier 3 not submitted). See
[`twin/orc/session-2026-12-29.md`](orc/session-2026-12-29.md).

## Not affected

`twin/econ_out/`, `twin/out/throughput/`, `twin/out/battery/`, `twin/out/records/`, `twin/figures/out/` (child 1's
facility with the random policy), `twin/out/truth/` (child 2's truth and oracle), and the determinism checks in
`twin/out/checks/cross_cpu/`, `integration/`, `memory/` and `orc/` (they show the old code reproduces itself, which
still holds).

`twin/out/throughput/` was rerun on 2026-12-25 with the fixed code (16 seeds, the grid and the decade): every row
matches the committed one apart from its timing and code identity (integers exactly, floating-point sums to 5e-14
relative: the rerun ran on Python 3.14, the committed rows on 3.12), and `summary.md` is byte-identical, so its
numbers stand; its manifest is rewritten.
