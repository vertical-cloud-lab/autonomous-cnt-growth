# The stand-ins with the campaign engine's search fixed (issue 72, 2026-12-25; ORC rows, 2026-12-29)

Simulated and preliminary. Child 6's stand-in labs (`twin/report/standin.py`) rerun with
`simulation/campaign/engine.py`'s new acquisition search, which optimizes each pick of the greedy batch over the
continuous recipe space (`search_batch`), against the same arms on the old candidate list, on the same seeds and the
same runner. The section "The campaign engine's search, fixed" in [`../README.md`](../README.md) says what it shows.

- [`tables.md`](tables.md): every table (each arm at each horizon it reaches, the paired effects, the best recipe
  along year one, where the picks sit, whole batches on the same fitted models, the head-to-head claims).
- [`summary.json`](summary.json): every number in the tables and the README section.
- [`videos.md`](videos.md): the cards and spoken lines of the narrated videos and the campaign animation that would
  change, with old and new numbers.
- `fig/best_recipe_year1.png`, `fig/model_error_year1.png`: the two figures.
- `rows/`: one JSON per stand-in row. Untagged arms (`auto`, `conv_bo`) use the new search; `~list` arms use the
  old candidate list (these reproduce child 6's committed rows in `../out/standin/rows/` exactly); `auto_random` is
  random search in the cell. `auto_y1_s1_anim.npz` is seed 1's animation record for year one.
- `rows_orc/`: the 128 stand-in rows ORC made on 2026-12-29 (plan B of
  [`../../orc/ENGINE_PLAN.md`](../../orc/ENGINE_PLAN.md), `engine-search-standin.json`, 64 rows, and its extra arms
  without an acquisition search, `engine-search-standin-extra.json`, 64 rows): the cell's optimizer on both searches,
  random search in the cell and the two furnaces for ten years, the cell's sweeps and the furnace's optimizer for
  five, 16 seeds each. Every row matches the runner's row of the same run over the years both cover.
- `orc/`: [`tables.md`](orc/tables.md), [`comparison.md`](orc/comparison.md) (the report's comparison table with both
  searches and random search), `summary.json`, and the figures (`fig/within5_decade.png`,
  `fig/best_recipe_decade.png`, and the year-one pair redrawn from ORC rows), made by
  [`../search_fix_orc.py`](../search_fix_orc.py) from `rows_orc/` and the `c70` ORC rows
  (`twin/out/bench/runs/*.slice-c70-ei-1y-orc-*.jsonl`). ORC rows are compared with ORC rows only.

The furnace arms and the cell's sweeps (`auto_ofat`) run one factor at a time and use no Bayesian optimization, so
they are read from child 6's rows (`../out/standin/rows/`), as are the cell optimizer's ten-year rows on the old list
(reported at years 5 and 10 only, as child 6's).

Rebuild (4 vCPUs; a cell year with the new search takes 25 to 33 minutes a row with four rows at once):

```
export CAMPAIGN_DECISION_LOG=/tmp/declogs OMP_NUM_THREADS=1
for s in $(seq 0 15); do
  python twin/report/standin.py --arms auto --seeds $s --years 1 --workers 1 --out twin/report/out_engine_fix/rows --anim-seeds 1
  python twin/report/standin.py --arms auto~list --seeds $s --years 2 --workers 1 --out twin/report/out_engine_fix/rows --anim-seeds ''
  python twin/report/standin.py --arms conv_bo --seeds $s --years 2 --workers 1 --out twin/report/out_engine_fix/rows --anim-seeds ''
  python twin/report/standin.py --arms conv_bo~list --seeds $s --years 5 --workers 1 --out twin/report/out_engine_fix/rows --anim-seeds ''
  python twin/report/standin.py --arms auto_random --seeds $s --years 10 --workers 1 --out twin/report/out_engine_fix/rows --anim-seeds ''
done
python twin/report/search_fix.py
```

The decision logs (`CAMPAIGN_DECISION_LOG`) are kept out of git, in the pre-release
[`engine-search-decision-logs-2026-12-25`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/tag/engine-search-decision-logs-2026-12-25).

The ORC part: the rows, PROVENANCE files, Slurm logs and decision logs came back in the bundles listed in
`twin/out/bench/orc/BUNDLES.csv` (plans `engine-search-standin`, `engine-search-standin-extra`, `c70-ei-1y-orc`; how
they were made is in [`../../orc/session-2026-12-29.md`](../../orc/session-2026-12-29.md)). With plan B's bundles
unpacked in `/tmp/orc-declogs` (for the per-pick table) and the `c70` slices in `twin/out/bench/runs/`:

```
python twin/report/search_fix_orc.py
```
