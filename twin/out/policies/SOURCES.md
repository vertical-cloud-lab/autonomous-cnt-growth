# Sources of `twin/out/policies/`

Every file here is **Simulation**: made by code in this repo from simulated campaigns, never from a real
instrument. The command and the commit of each are in [`MANIFEST.json`](MANIFEST.json); the code is
[`twin/policy_loop.py`](../../policy_loop.py) (the campaigns), [`twin/figures/policies_regret.py`](../../figures/policies_regret.py)
(the aggregates and figures).

| File | Tag | What it shows |
|---|---|---|
| [`rows_virtual_140.jsonl`](rows_virtual_140.jsonl) | Simulation | every campaign of the grid on the campaign run's virtual lab, one JSON object a line: 17 arms x 12 seeds x 140 runs (curves, decisions, seeds, versions, timing) |
| [`prelim_virtual_140.json`](prelim_virtual_140.json) | Simulation | the same grid aggregated by arm: every curve and seed, the final checkpoint, timings, the seeds record |
| [`prelim_virtual_140.csv`](prelim_virtual_140.csv) | Simulation | the curves as a table: arm, seed, runs, true height of the recommendation as a share of the true maximum, observed best, held-out RMSE of ln H (all, forests), 90 % coverage, indentations |
| [`prelim_virtual_140_summary.json`](prelim_virtual_140_summary.json) | Simulation | per arm: medians and quartiles at 140 runs, runs to within 5, 10 and 20 % of the true maximum (censored at 140), median seconds per campaign |
| [`prelim_virtual_140_dots.png`](prelim_virtual_140_dots.png) | Simulation | figure: every arm at 140 runs (true height of the recommendation, held-out model error), median, quartiles and every seed |
| [`prelim_virtual_140_curves.png`](prelim_virtual_140_curves.png) | Simulation | figure: the leading arm, the conventional sweeps, qNIPV, qNIPV-then-qLogNEI, Sobol and random against runs |
| [`prelim_virtual_140_tradeoff.png`](prelim_virtual_140_tradeoff.png) | Simulation | figure: each arm's true height of the recommendation against its dataset's held-out model error |
| [`env-freeze.txt`](env-freeze.txt) | Simulation | the Python environment of the figure run (pip freeze) |

**How the rows were made.** The grid ran at commit `b8e8374` (the `COMMIT` of the run) with
`python twin/policy_loop.py --arms random,sobol,grid,heuristic,tiered,tiered_mis,conventional,cost_aware,qnipv,qlognei,ucb,pigp_qlognei,hybrid_ucb,nipv_then_lognei,mf_qnipv,sparse_ei,sparse_qnipv --seeds 0-11 --runs 140 --batch 7 --lab virtual --workers 4`,
on 4 vCPUs of a GitHub-hosted runner, between 23:23 and 01:12 UTC on 2026-12-12/13. Later commits change nothing
on this path: qLogNEI, the conventional sweeps and Sobol (seed 0) rerun at later commits matched their rows bit for
bit. The aggregates and figures come from `python twin/figures/policies_regret.py <the rows' folder>` at the commit
in `MANIFEST.json`.

**What it is not.** A model of the literature behind the campaign run's virtual lab, not of this instrument; no
clock (child 1's facility gives the time axis in child 5's bench); 140 runs, about 9 days of the autonomous lab at
child 3's 5,736 runs a year and about 11 weeks of the conventional lab at 649 a year.
