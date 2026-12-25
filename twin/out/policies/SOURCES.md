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
| [`rows_truth2_140.jsonl`](rows_truth2_140.jsonl) | Simulation | every campaign of the grid on child 2's truth, one JSON object a line: 7 arms x 12 seeds x 140 runs, redone with both BO fixes (issue 72, 2026-12-25) |
| [`prelim_truth2_140.json`](prelim_truth2_140.json) | Simulation | the child 2 grid aggregated by arm, as `prelim_virtual_140.json` |
| [`prelim_truth2_140.csv`](prelim_truth2_140.csv) | Simulation | the child 2 grid's curves as a table, as `prelim_virtual_140.csv` |
| [`prelim_truth2_140_summary.json`](prelim_truth2_140_summary.json) | Simulation | the child 2 grid per arm at 140 runs, as `prelim_virtual_140_summary.json` |
| [`prelim_truth2_140_dots.png`](prelim_truth2_140_dots.png) | Simulation | figure: every arm at 140 runs on child 2's truth |
| [`prelim_truth2_140_curves.png`](prelim_truth2_140_curves.png) | Simulation | figure: the arms against runs on child 2's truth |
| [`prelim_truth2_140_tradeoff.png`](prelim_truth2_140_tradeoff.png) | Simulation | figure: true height of the recommendation against held-out model error on child 2's truth |
| [`env-freeze.txt`](env-freeze.txt) | Simulation | the Python environment of the figure run (pip freeze); the virtual-lab rows |
| [`env-freeze-truth2.txt`](env-freeze-truth2.txt) | Simulation | the Python environment of the child 2 truth rows redone on 2026-12-25 (pip freeze) |

**How the rows were made.** The grid ran at commit `b8e8374` (the `COMMIT` of the run) with
`python twin/policy_loop.py --arms random,sobol,grid,heuristic,tiered,tiered_mis,conventional,cost_aware,qnipv,qlognei,ucb,pigp_qlognei,hybrid_ucb,nipv_then_lognei,mf_qnipv,sparse_ei,sparse_qnipv --seeds 0-11 --runs 140 --batch 7 --lab virtual --workers 4`,
on 4 vCPUs of a GitHub-hosted runner, between 23:23 and 01:12 UTC on 2026-12-12/13. Later commits change nothing
on this path: qLogNEI, the conventional sweeps and Sobol (seed 0) rerun at later commits matched their rows bit for
bit. The aggregates and figures come from `python twin/figures/policies_regret.py <the rows' folder>` at the commit
in `MANIFEST.json`.

**How the child 2 rows were made (redone 2026-12-25, issue 72).** With both BO fixes (pending runs cleared by request
id; every acquisition optimized over the continuous recipe space, `twin/acqopt.py`), by
`OMP_NUM_THREADS=1 PYTHONHASHSEED=0 python twin/out/checks/acqopt/grid.py truth2 140 0-11 4 twin/out/checks/acqopt/grid_truth2 qnipv,qnipv~old,random,sobol,conventional,qlognei,qlognei~old ucb,ucb~old,nipv_then_lognei,nipv_then_lognei~old`
on a GitHub-hosted runner (AMD EPYC 7763, 4 vCPUs, Python 3.14.4; the versions in `env-freeze-truth2.txt` and each
row; `env-freeze.txt` is the virtual-lab rows' environment),
between 08:53 and 12:15 UTC. The workers loaded the code of commit `cdc6116` (code tree unchanged through this
commit) and kept it; each row records the commit current when it finished, and `dirty: true` because other rows'
files were not yet committed. The untagged campaigns (random, Sobol, conventional, qNIPV, qLogNEI, UCB,
qNIPV-then-qLogNEI) are the rows here, via `python twin/figures/policies_regret.py <their folder> twin/out/policies`;
the `~old` reruns of the old code on the same seeds stay in `twin/out/checks/acqopt/grid_truth2/` for the paired
comparison (`twin/out/checks/acqopt/effect_truth2.md`). Seed s plays on child 2's hidden landscape s (s mod 16), and
its true maximum comes from child 2's oracle (9.8 to 12.1 mm across landscapes 0 to 15).

The rows these replaced (8 arms, made at commit `d4d8875` with Python 3.12.16 on 2026-12-13, the old code) are in git
history. Their eighth arm, qLogNEI on the physics-mean GP, is not redone here: its search takes finite-difference
gradients, about an hour a campaign on this runner; its new and old rows are in the ORC plan (`twin/orc/FIX_PLAN.md`,
tier 2).

**Replays after the table change (the old code; they no longer describe the child 2 rows here).** Commit `8859e62` scores qLogNEI and UCB on one joint posterior per decision
above 512 tested stripes; every row here stays at or below 420. qLogNEI seed 0 rerun at `cf998d5` matched its
rows on both labs: the same curves, decisions, seeds and true maxima. The only uncommitted file then was this
`SOURCES.md`.

**Replays after the memory fix (issue 72, 2026-12-23).** Commit `79aed59` makes every exact-GP fit free the model it
replaces ([`twin/out/checks/memory/`](../checks/memory/README.md)): it changes when memory is freed, not what is
computed. With it, on a GitHub-hosted runner (AMD EPYC 9V74, Python 3.14.4, the rows' numpy, torch and BoTorch),
seed 0 of every exact-GP arm on the virtual lab matched its row here: qNIPV, qLogNEI, UCB, qLogNEI on the
physics-mean GP, UCB on the kinetic and MLP model and multi-fidelity qNIPV in curves, decisions, seeds and true
maxima; qNIPV then qLogNEI in its curve, with fewer fit seeds logged (since `2d4786c` a policy keeps its fitted model
when nothing new has landed; the code before the fix logs the same). qLogNEI seed 0 on child 2's truth no longer
matches here, with or without the fix: the truth's outcomes differ from the first batch on this runner's Python and
CPU. Run on the rows here, `python twin/figures/policies_regret.py` at the fixed commit writes every other file in
this folder byte for byte the same, so only this paragraph and `MANIFEST.json` changed. `env-freeze.txt` is still the first figure
run's environment; the rerun's is in `MANIFEST.json`. Details:
[`twin/out/checks/memory/policies_replay.json`](../checks/memory/policies_replay.json).

**What it is not.** Neither truth is this instrument. The campaign run's virtual lab and child 2's truth are
models built from the literature. There is no clock: child 1's facility gives the time axis in child 5's bench.
140 runs is about 9 days of the autonomous lab at child 3's 5,736 runs a year, and about 11 weeks of the
conventional lab at 649 a year.
