# Sources of `design/substrate/catalyst-module/twin-lots/out/`

Every file here is **Simulation**: made by code in this repo from simulated campaigns on the twin (child 2's truth),
never from a real instrument. The commands and the commit are in [`MANIFEST.json`](MANIFEST.json) and the
[README](../README.md); issue 84, 2026-12-29.

| File | Tag | What it shows | Made by |
|---|---|---|---|
| [`rows.jsonl`](rows.jsonl) | Simulation | 48 campaigns (4 arms x 12 seeds x 140 runs), one JSON object a line: the regret curve, every run's nominal film, the recommended film, decisions, seeds, timing, versions, numerical pin, commit | [`run_lots.py`](../run_lots.py) |
| [`check_films.json`](check_films.json) | Simulation | the 14-run check before the grid: lots arms grow only lot films, per-coupon arms none | `run_lots.py --check` |
| [`ceiling.json`](ceiling.json) | Simulation | the tallest forest each lot film can grow on each of the 12 landscapes, other settings ideal, and the control at the oracle's best film | [`ceiling.py`](../ceiling.py) |
| [`summary.json`](summary.json) | Simulation | every aggregate: quartiles by arm at 35, 70 and 140 runs, paired gaps and Wilcoxon p-values, runs to 50 to 70 %, films chosen, lot use, ceiling, film check, CPU time | [`analyze.py`](../analyze.py) |
| [`tables.md`](tables.md) | Simulation | the same as tables, per seed too | `analyze.py` |
| [`lots_vs_percoupon.png`](lots_vs_percoupon.png) | Simulation | figure: the recommended forest's true height against runs, four arms, medians and 25th to 75th percentiles, the lots' median ceiling | [`figure.py`](../figure.py) |
| [`lots_vs_percoupon.csv`](lots_vs_percoupon.csv) | Simulation | the figure's plotted numbers | `figure.py` |
| [`env-freeze.txt`](env-freeze.txt) | Simulation | the Python environment of the runs (pip freeze), CPU and pin | `pip freeze --all` |
