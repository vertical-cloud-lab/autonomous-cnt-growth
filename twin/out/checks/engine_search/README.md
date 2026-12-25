# The campaign engine's acquisition search, old and new on the same fitted models (issue 72, 2026-12-25)

`simulation/campaign/engine.py` used to take each pick of its greedy batch from a fixed list of 512 or 1,024 Sobol candidates (plus 256 local ones for ucb, ei and hybrid): `greedy_batch`, kept as `search="list"`. It now optimizes each pick over the continuous recipe space (`search_batch`, the default): the same list is scored, its best runs start multi-start L-BFGS-B through twin/acqopt.py's `SparseRun` (the differentiable form of the engine's scores, with the stand-in furnace's tied inputs applied inside the score), and the pick is the better of the optimized starts and the list. Each pick's objective is divided by the list's largest absolute value so the optimizer's tolerances see a number of order one (qNIPV's values shrink to 1e-5 as data grows; unscaled, the optimizer stopped at its starts: `data/same_model_auto_unscaled.jsonl`).

## 1. Whole batches on the same fitted model (`same_model.py`)

The stand-in arm runs on the old list's path; at every k-th decision the same fitted sparse GP and the same list go to both searches, and both batches are scored with the same float64 score, picks in order with the variance update after each.

| Arm and criterion | Decisions | New batch scores higher | New first pick scores higher | Median gain (qNIPV ratio, or log EI per pick) | CPU a decision, old → new (median) |
|---|---|---|---|---|---|
| auto:qnipv | 14 | 14 of 14 | 14 of 14 | x1.94 | 0.14 → 6.01 s (12 picks) |
| auto:ei | 2 | 2 of 2 | 2 of 2 | +0.737 | 0.55 → 18.62 s (64 picks) |
| auto:qnipv (before scaling) | 14 | 13 of 14 | 8 of 14 | x1.03 | 0.13 → 1.35 s (12 picks) |
| auto:ei (before scaling) | 1 | 1 of 1 | 1 of 1 | +0.313 | 0.14 → 2.99 s (16 picks) |
| conv_bo:qnipv | 4 | 4 of 4 | 4 of 4 | x3.13 | 0.05 → 1.79 s (10 picks) |
| conv_bo:ei | 17 | 17 of 17 | 17 of 17 | +0.876 | 0.04 → 2.05 s (10 picks) |

## 2. Every decision of the runner's stand-in rows (`pick_cost.py`)

With `CAMPAIGN_DECISION_LOG` set, the engine writes each optimized decision's record; `pick_cost.py` reads them back. The optimized pick never scores below the list's best on the same model, by construction; the question is how often it scores higher, by how much, and at what cost.

| Arm | Batch | Rows | Decisions | Picks | CPU a pick | Wall a pick (4 rows at once on 4 vCPUs) |
|---|---|---|---|---|---|---|
| auto | ei, B = 112 | 16 | 205 | 22,960 | 0.11 s | 0.36 s |
| auto | ei, B = 16 | 15 | 150 | 2,400 | 0.12 s | 0.26 s |
| auto | qnipv, B = 112 | 1 | 1 | 112 | 0.47 s | 0.83 s |
| auto | qnipv, B = 16 | 16 | 1,290 | 20,640 | 0.43 s | 0.60 s |
| auto | qnipv, B = 7 | 16 | 1,264 | 8,848 | 0.50 s | 0.73 s |
| conv_bo | ei, B = 10 | 16 | 1,358 | 13,580 | 0.08 s | 0.15 s |
| conv_bo | qnipv, B = 10 | 16 | 261 | 2,610 | 0.28 s | 0.38 s |

Over the cell's rows, 54,960 of 54,960 optimized picks score higher than the list's best on the same model (0 came from the list); qNIPV by a median factor of 1.47, log EI by 0.043. The optimized qNIPV picks put 42 % of their inputs on a bound of the recipe box (the list's best: 0 %), log EI's 38 % (28 %).

What it costs a row on this runner (4 rows at once on 4 vCPUs): a cell year with each pick optimized took a median 30 min, 29 min of it in the search (16 seeds); the old list's first 2 years took 2.1 min, 1.1 min in the search. The rest of a row (the virtual lab, the sparse GP's fits) is the same either way.

## The raw logs

About 1 GB, kept out of git: the pre-release [`engine-search-decision-logs-2026-12-25`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/tag/engine-search-decision-logs-2026-12-25), one `tar.zst` bundle with `LOGS_MANIFEST.csv` (every file's size and the sha256 of the plain file, then the bundle's own; packed by `twin/out/checks/acqopt/pack_logs.py`, as in PR 107). Per decision: `dNNNNNN.npz` (the list and its values at every pick, every start and where it ended, the optimizer's evaluations, the picks) and a line of `decisions.jsonl` (values, convergence, timings, seeds, data size); every tenth decision the sparse GP's state (`gp_dNNNNNN.npz`).

## Reproduce

```
CAMPAIGN_DECISION_LOG=/tmp/declogs python twin/report/standin.py --arms auto --seeds 0 --years 1 --workers 1 --out /tmp/rows --anim-seeds ''
python twin/out/checks/engine_search/pick_cost.py /tmp/declogs
python twin/out/checks/engine_search/same_model.py auto 0 1 /tmp/same_model_auto.jsonl 12
```
