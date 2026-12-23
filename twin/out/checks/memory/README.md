# What the exact-GP rows kept, and the fix (issue 72, after PR 102)

`twin/orc/BRIEF.md` said an exact-GP daily-plan row "keeps what each of its fits leaves behind": 6.3 GB at day 120,
and by the sizing's extrapolation about 180 GB a row at one year and 2,300 GB at ten, while one plan alone stays near
4 GB. Sterling asked (issue 72, 2026-12-23) to find it, fix it, show that rows come out bit for bit the same before
and after on the same CPU, give memory against simulated days before and after, and update the brief. Everything here
is simulated, on the GitHub runner (AMD EPYC 9V74, 4 vCPUs) under the portable pin (Python 3.14.4, torch 2.15.0 CPU,
BoTorch 0.18.1, GPyTorch 1.15.2, one thread).

## What a row kept

- Every GPyTorch module registers one of its own bound methods as a `load_state_dict` hook on itself
  (`gpytorch/module.py`, `self._register_load_state_dict_pre_hook(self._load_state_hook_ignore_shapes)`). The
  module's `__dict__` holds the hook, the hook holds the bound method, and the method holds the module: every
  `SingleTaskGP`, its likelihood, kernel and mean, and the marginal likelihood are reference cycles. Reference counting
  never frees them; only Python's cyclic garbage collector does.
- `ExactGP.fit` makes a new `SingleTaskGP` at every fit (two past `n_fit_max` points: the hyperparameter subset and
  the full model). The model it replaces still holds its `prediction_strategy`: the n-by-n training covariance, its
  Cholesky factor and the other products its first prediction built.
- Under Python 3.14 the collector did not reach those cycles during a row. In the seed-0 row below, the live
  `SingleTaskGP` models went 1, 7, 13, 19, 25, 31 at fits 1, 5, 10, 15, 20 and 25, holding 3,716 MB of tensors by
  day 117.6. One `gc.collect()` freed all but the current model. Why 3.14's collector never got to them during a row
  was not worked out; the fix does not depend on it.

## The fix

`twin/surrogates.py` at [79aed59](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/commit/79aed59):

- `release(model)` sets the model's `prediction_strategy` to `None` (the model rebuilds it, with the same numbers, if
  it predicts again);
- `ExactGP.fit` and `TwoOutput.fit` release the model they replace before the fit allocates, drop their own references
  to the fitted and subset models and the marginal likelihood, and call `gc.collect()` at the end.

No number the policy computes depends on when garbage is freed. `twin/tests/test_memory.py` checks it with automatic
collection switched off: after a second fit only the current model is alive (ExactGP refit, refit on a subset, and not
refit; TwoOutput), and releasing a model changes no prediction bit for bit. It passes 6 of 6; on the code before the
fix 5 of its 6 tests fail.

## The same rows, bit for bit

Each pair ran the same bench row (`B.simulate`, as `python -m twin.bench` does) through [`probe.py`](probe.py), once
on a worktree of `main` at 1014b72 (code tree db889c47e0eb58c2) and once on this branch with the fix (code tree
2295e70dd0231bfd, clean). The probe only reads: it logs memory at every fit and every fifth decision. `row_sha256` is
the hash of everything in a row but its timing, environment and code fields (`twin/repro.py`).

| Row | Fits, decisions | `row_sha256` before | after | Peak before | Peak after | CPU-s before, after |
|---|---|---|---|---|---|---|
| exact-GP qNIPV, daily plan, seed 0, to day 120 | 56, 331 | `23073f84cb7259dc` | same | 6.50 GB | 1.59 GB | 494, 612 |
| exact-GP qNIPV, daily plan, seed 1, to day 95 | 103, 478 | `3fbd55cc9f3277a1` | same | 12.12 GB | 1.57 GB | 1,254, 1,512 |

Fits and decisions are the row's own counts; peaks are the row's `timing.maxrss_mb` (GB of 1,024 MB, as the sizing
uses). Printed by [`figure.py`](figure.py) from the `*.row.json` files here.

- **Every exact-GP arm on the stub lab** ([`stubcmp.py`](stubcmp.py)): qNIPV, qLogNEI, UCB, qNIPV then qLogNEI,
  multi-fidelity qNIPV (TwoOutput), qLogNEI on the physics-mean GP and the hybrid UCB, 30 decisions each: the hashes of
  every proposal (exact floats) and of the last model's fitted hyperparameters agree before and after
  ([`stub_before.json`](stub_before.json), [`stub_after.json`](stub_after.json)).
- A first draft of the fix (without the lines that drop the fit's own references) gave the same two qNIPV hashes.
- **The committed policy grid** (`twin/out/policies`, made at b8e8374 and d4d8875 under Python 3.12.16): seed 0 of
  every exact-GP arm on the campaign run's virtual lab, rerun with the fix through `twin/policy_loop.py`
  ([`policies_replay.py`](policies_replay.py), [`policies_replay.json`](policies_replay.json), the replayed campaigns
  in [`policies_replay/`](policies_replay/)). qNIPV, qLogNEI, UCB, qLogNEI on the physics-mean GP, UCB on the
  kinetic and MLP model and multi-fidelity qNIPV give exactly their committed curves, decisions, seeds and true
  maxima. qNIPV then qLogNEI gives exactly its committed curve but logs fewer fit seeds (43, not 62): since 2d4786c,
  before this fix, a policy keeps its fitted model when nothing new has landed, and the code before the fix logs the
  same 43 here. qLogNEI on child 2's truth differs from its committed row from the first batch on (the seven Sobol
  recipes every GP arm starts with), so the truth's outcomes differ on this runner; the code before the fix makes
  exactly the same row here, so that difference is the environment's (Python 3.14.4 on this CPU against the rows'
  Python 3.12.16), not the fix's. From the committed rows, `twin/figures/policies_regret.py` at the fixed commit
  writes every file in `twin/out/policies` byte for byte the same ([`policies_rows.py`](policies_rows.py) writes
  the rows back as campaign files).
- **UCB with the daily plan** (seed 0, stopped at day 101.8 for time, so no row hash): at its first three fits the
  code before the fix held 0.44, 0.65 and 0.79 GB and the fixed code 0.44, 0.46 and 0.50 GB
  ([`partial_before_ucb_s0.trace.jsonl`](partial_before_ucb_s0.trace.jsonl),
  [`partial_after_ucb_s0.trace.jsonl`](partial_after_ucb_s0.trace.jsonl)). Its proposals are covered by the stub-lab
  comparison and the policy-grid replay above.

## Memory against simulated days

![Memory against simulated days, before and after](memory_vs_day.png)

| Row | Fit | Day | Before: memory (live models) | After: memory (live models) |
|---|---|---|---|---|
| exact-GP qNIPV, daily plan, seed 0 | 1 | 101.5 | 0.44 GB (1) | 0.44 GB (1) |
| exact-GP qNIPV, daily plan, seed 0 | 10 | 104.4 | 1.10 GB (13) | 0.62 GB (1) |
| exact-GP qNIPV, daily plan, seed 0 | 20 | 114.1 | 2.81 GB (25) | 0.71 GB (1) |
| exact-GP qNIPV, daily plan, seed 0 | 28 | 119.7 | 5.62 GB (35) | 0.71 GB (1) |
| exact-GP qNIPV, daily plan, seed 1 | 1 | 64.3 | 0.44 GB | 0.44 GB |
| exact-GP qNIPV, daily plan, seed 1 | 10 | 69.2 | 0.73 GB | 0.58 GB |
| exact-GP qNIPV, daily plan, seed 1 | 20 | 74.6 | 1.65 GB | 0.63 GB |
| exact-GP qNIPV, daily plan, seed 1 | 30 | 84.6 | 3.53 GB | 0.63 GB |
| exact-GP qNIPV, daily plan, seed 1 | 40 | 88.3 | 7.38 GB | 0.65 GB |
| exact-GP qNIPV, daily plan, seed 1 | 50 | 94.2 | 11.33 GB | 0.68 GB |

"Fit" counts `ExactGP.fit` calls as the probe sees them; memory is the process's resident memory just after that
fit, and "live models" the `SingleTaskGP` objects still alive then (seed 0 ran with the census; seed 1 without it,
to keep the old code's run under the runner's 16 GB).

CPU time: run side by side under the same load, seed 1 took 1,254 CPU-s on the old code and 1,319 with a first draft
of the fix (the same collection at every fit), about 5 % more. The fixed rows in the table ran later on a busier
runner (four other jobs on its four cores), so their CPU seconds overstate the cost.

## What it changes downstream

- **Sizing** (`twin/sizing.py`, `python -m twin.bench size`): an exact-GP twin row's peak no longer grows with its
  fits. It is capped at its arm's one-plan peak in `decision_cost.json` (3.9 GB for qNIPV, 4.2 GB for UCB at any data
  size), which the fixed rows stay well under. `MEM` for the one-year exact-GP plan goes from 904G to 24G, and for the
  exact-GP decade from 11,688G to 24G. Rows made before the fix still record their old peaks; the cap covers them.
- **The exact-GP decade** is no longer kept off ORC by memory, but its CPU time is unchanged: a qNIPV decade row is
  about 120 ORC core-hours (5 days on one core; about 13 days if the estimate is 2.6 times low past day 200, as issue
  84's session found), and a UCB decade row about 6,200 (260 days), past any job's time limit
  (`twin/orc/BRIEF.md`, Memory).
- **Issue 84's one-year reruns** make the rows the fixed code would make on the same CPU model: the fix changes when
  memory is freed, not what is computed (shown above on the runner's CPU). Their plans were cut on code tree 622b4eb1e1499b99, so they run from their own
  commit, with the old code and its memory growth, and keep the memory they were given; after this merges, `python -m twin.repro row <run id>` reruns any of their rows on the fixed code
  and compares the same fields (`code`, `versions` and `timing` are not hashed). Only their recorded `maxrss_mb` reads
  high. The fix does change the code tree (db889c47e0eb58c2 to 2295e70dd0231bfd), so a plan cut on `main` before this
  merge must be cut again before `orc.sh submit` takes it, as with any code change.
- **Not changed:** the sparse-GP arms (their models are the campaign engine's, `simulation/campaign/engine.py`); their
  decade rows peak at 12 to 20 GB, and the sizing still extrapolates them as before.

## Files

| File | What |
|---|---|
| [`probe.py`](probe.py) | runs one bench row and logs memory, live models and live tensor bytes (census mode) at every fit |
| [`stubcmp.py`](stubcmp.py) | the stub-lab comparison of every exact-GP arm |
| [`figure.py`](figure.py) | the figure, in the Doumont frame of `media/figures-v3/style.py` |
| `before_*.row.json`, `after_*.row.json` | the rows (as `twin/out/bench/runs/` keeps them) |
| `before_*.trace.jsonl`, `after_*.trace.jsonl` | memory at every fit and every fifth decision (`rss_mb`; census rows also `live_gp`, `tensor_mb`) |
| `stub_before.json`, `stub_after.json` | the stub-lab hashes |
| `partial_before_ucb_s0.trace.jsonl`, `partial_after_ucb_s0.trace.jsonl` | UCB with the daily plan, seed 0, to day 101.8 (stopped; no row) |
| [`policies_replay.py`](policies_replay.py), [`policies_replay.json`](policies_replay.json) | the policy-grid replays against `twin/out/policies`' rows, and the result |
| `policies_replay/after/`, `policies_replay/before/` | the replayed campaigns: every exact-GP arm with the fix, and the two that differ from their rows with the code before it |
| [`policies_rows.py`](policies_rows.py) | writes `twin/out/policies`' rows back as campaign files, for `policies_regret.py` |
| `memory_vs_day.png`, `.json` | the figure and every number on it |

To repeat a pair: `git worktree add /tmp/before 1014b72`, then
`PYTHONHASHSEED=0 python twin/out/checks/memory/probe.py /tmp/before proposed+qnipv-w24 0 120 /tmp/b0 census` and the
same with this checkout as REPO, and compare the printed `row_sha256`. To repeat a policy-grid replay:
`PYTHONHASHSEED=0 python -m twin.policy_loop --arms qnipv --seeds 0 --runs 140 --batch 7 --lab virtual --workers 1
--out /tmp/r` (as a module: under Python 3.14 the worker processes of `python twin/policy_loop.py` find
`twin/calendar.py` before the standard library's `calendar`, which stops `hybrid_ucb`), then
`python -I twin/out/checks/memory/policies_replay.py . /tmp/r`.
