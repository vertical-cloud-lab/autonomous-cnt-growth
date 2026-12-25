# The two BO fixes, checked (issue 72, 2026-12-25)

*Simulated.* Sterling's request on issue 72 named two faults in every Bayesian-optimization (BO) arm of the twin on
`main` up to `ade0b72`. This page shows what was changed and the evidence that each change works, what each one
does to the results, and what the ORC rows will cost now. The results pages these faults touched are listed in
[`twin/PROVISIONAL.md`](../../../PROVISIONAL.md).

| Fault | Fix | Decision |
|---|---|---|
| Landed runs stayed pending: `Policy.inflight()` matched by recipe, but the history carries the measured film | every request carries `req_id`; the facility passes its open requests (`budget["open_requests"]`); a run leaves the pending set on its result or fault, when the facility no longer holds it, or after 14 days or 200 decisions with no word (`twin/policies.py`, `twin/facility.py`) | DEC-694 |
| The acquisition function was never optimized: the arms scored a fixed list of 192 to 1,024 candidates | [`twin/acqopt.py`](../../../acqopt.py): multi-start L-BFGS-B over the continuous recipe space for every BO arm, with the film pinned to each lot in stock; differential evolution only for `catalyst_lots`' exclusion constraint | DEC-695 |
| The old code must stay selectable | mode tags on the arm name: `~old` (both old paths), `~list` (old candidate list only), `~recipe` (old pending matching only); `qnipv~old` replays `main` at `ade0b72` bit for bit on the same CPU ([`old_identity_main_ade0b72.json`](old_identity_main_ade0b72.json) against [`old_identity_branch_old.json`](old_identity_branch_old.json), 12 arms) | DEC-696 |

## Pending runs (step 2)

[`twin/tests/test_pending.py`](../../../tests/test_pending.py) covers every way a run can end: a result, a fault, a run
snapped to another lot or measured off its proposal, a request the facility drops before it starts, and one that
never reports back (it expires by the clock, or by decisions when there is no clock). It also checks that the old
matching is unchanged, and, end to end in child 1's facility, that the policy's pending set equals what the
facility holds.

In a real facility row (qNIPV, daily plan, seed 0, both fixes, to day 109.8;
[`data/facility_qnipv-w24_s0_both.calls.jsonl`](data/facility_qnipv-w24_s0_both.calls.jsonl)), the pending set
equaled the facility's open requests at every one of the 35 calls: 115 at the first decision (the backlog queued
before the cell was ready), 2 by day 104. Of 285 requests, 274 landed, 8 faulted and 3 were still open, with none
dropped or expired. The old code counted about 425 runs in flight at day 120 and 4,230 at day 365
([`../pace/README.md`](../pace/README.md)).

## The acquisition search (step 3)

**What is optimized.** A run is one design in the unit cube (ten inputs). Its three stripes are fixed functions of
that design (the Fe wedge), so each acquisition scores a run's three stripes jointly. There is no slot encoding:
one variable per input (facebook/Ax issue 727). On the cleanroom route the Fe and Al₂O₃ films are pinned to a lot
in stock and the other eight inputs are optimized for each lot; on the evaporator route and in the clockless loop
all ten are free.

**How.** The old candidate list is still scored. Its best 8 runs, and the best run of every lot, start L-BFGS-B
(scipy; all starts in one problem, as BoTorch's `gen_candidates_scipy` does). Gradients come from torch autograd
where the acquisition is written in torch: exact-GP qNIPV, BoTorch's qLogNEI and qUCB, the sparse-GP scores and EI
per minute. The PI-GP's kinetic mean, the hybrid's MLP ensemble and the two-output GP are partly numpy, so they get
batched finite differences. The best 2 end points are polished for up to 200 more iterations. The pick is the
best of the optimized starts and the list, so it never scores below the old pick on the same model. Differential
evolution is used in one place only: the film choice in `catalyst_lots`, which must stay at least 0.05 (unit range)
from every lot in stock and from every film already chosen, a non-convex constraint. There are no random restarts,
so a checkpointed row resumes bit for bit.

**byu-vcl issue 591** (the same work for the alloy twin, in progress on 2026-12-25) takes the same approach:
gradients where the inputs allow, a genetic algorithm only for nonlinear constraints (its n-choose-k element limits),
no slot encoding. Its code is for alloy compositions, so nothing was copied. Its thread adds two things. Sterling
found the same never-cleared pending designs there, and he asked for library optimizers rather than hand-written
ones: Ax where the problem fits, otherwise BoTorch's `optimize_acqf` and its mixed variants. Here the optimizer is
scipy's L-BFGS-B driven the way BoTorch's `gen_candidates_scipy` drives it, the acquisition functions are BoTorch's
(qLogNEI, qUCB) or this repo's (qNIPV, the sparse scores), and the genetic algorithm is scipy's
`differential_evolution`. A run's three stripes come from one design and the film is pinned per lot. That maps onto
`optimize_acqf_mixed` with one `fixed_features` entry per lot and an input transform for the stripes. Switching to
it is follow-up work; whether it would find better picks was checked first.

**Against BoTorch's `optimize_acqf`** ([`botorch_check.py`](botorch_check.py),
[`data/botorch_check_truth2.jsonl`](data/botorch_check_truth2.jsonl), summary in
[`botorch_check_summary.json`](botorch_check_summary.json)): child 2's truth, seed 0, 140 runs, every third decision
(6 decisions, 42 picks an arm). Each pick's acquisition, with the same earlier picks and pending runs, was handed to
`optimize_acqf` (q = 1, 8 restarts from 768 raw samples, its default L-BFGS-B, the same bounds), and the campaign
went on with the twin's pick. Neither optimizer is better. Counting a pick as the same when the two values are within
1 % of BoTorch's gain over the best raw start:

| Arm | Same | The twin's search higher | BoTorch's higher | Worst shortfall, share of BoTorch's gain | CPU a pick, twin → BoTorch (median) |
|---|---|---|---|---|---|
| qNIPV | 19 of 42 | 10 | 13 | 32 % | 0.51 s → 0.86 s |
| UCB | 17 of 42 | 14 | 11 | 90 % | 0.83 s → 2.23 s |
| qLogNEI | 30 of 42 | 6 | 6 | 40 % | 1.21 s → 2.40 s |

Both are multi-start local searches. In 29 to 60 % of the picks they stop at different local optima, each the higher
one equally often (30 picks each over the three arms); the median difference is zero. UCB's shortfall of 90 % is of
a small gain: UCB's acquisition moves by about 1 % from the raw starts (the grid's median gain is ×1.014). BoTorch's restarts
cost 1.7 to 2.7 times the CPU.
Taking the better of the two would buy a little more acquisition value for about three times the search cost; it
was not done.

**On the same fitted model** ([`search_check.py`](search_check.py): child 2's truth, decision 10, 207 stripes,
seeds 0 and 1; [`summary.md`](summary.md)): the search beat the old list's best in every check, for every arm.

![search vs list](search_vs_list.png)

| Arm | First pick: old list → new search (seed 0; seed 1) | Whole 7-run batch, joint value: old → new (seed 0; seed 1) |
|---|---|---|
| qNIPV (variance removed) | 0.00055 → 0.00089; 0.00055 → 0.00085 | 0.0035 → 0.0053; 0.0034 → 0.0053 |
| UCB | 1.45 → 1.67; 1.41 → 1.53 | 1.63 → 1.92; 1.52 → 1.69 |
| qLogNEI (log EI) | −3.08 → −2.48; −3.69 → −2.19 | −2.23 → −1.72; −2.60 → −1.37 |
| PI-GP qLogNEI | −0.45 → −0.15; −2.45 → −1.58 | 0.25 → 0.48; −0.98 → −0.40 |
| EI per cell minute | 0.0081 → 0.0114; 0.0014 → 0.0029 | |
| hybrid UCB | 9.83 → 10.15 | |
| sparse qNIPV | 0.0031 → 0.0039; 0.0011 → 0.0013 | |
| sparse UCB | 10.047 → 10.054; 8.81 → 8.84 | |
| sparse EI (log EI) | −1.87 → −1.15; −2.51 → −1.11 | |

**Over every logged decision of the grid** ([`declog_summary.py`](declog_summary.py),
[`declog_summary_truth2.json`](declog_summary_truth2.json)): every pick of every decision the 12-seed truth2 grid
made with the new search scored above the old list's best on the same model, with the same earlier picks and
pending runs: 1,596 of 1,596 picks in each arm (228 decisions, 12 campaigns), none tied or below.

| Arm | Gain over the list's best (median; quartiles) | Picks the polish improved | Starts ending at the best value (median) | Picks with a nonzero optimizer status | CPU a pick (median) |
|---|---|---|---|---|---|
| qNIPV | ×1.44 (1.30 to 1.61) | 6.5 % | 1 of 8 | 0 | 0.37 s |
| UCB | ×1.014 (1.009 to 1.024) | 92 % | 1 of 8 | 16 | 0.97 s |
| qLogNEI | +1.18 in log EI (0.77 to 1.79) | 99.7 % | 2 of 8 | 4 | 1.49 s |
| qNIPV, then qLogNEI | +1.36 in log EI (1.11 to 1.90) | 74 % | 2 of 8 | 0 | 1.29 s |

The gain is a ratio of acquisition values for qNIPV and UCB and a difference of log EI for the qLogNEI arms (EI
three times higher is +1.1). A nonzero status means L-BFGS-B stopped before its convergence test (an iteration
limit or a failed line search) in 16 and 4 of 1,596 picks; those picks are still the best point found. The decision logs these come from are described under step 6.

**Converged.** With the first pick at 1, 2, 4, 8, 16 and 32 starts (80 iterations), 16 of the 17 checks reach within
1 % of the best value found by 8 starts, the default. The exception is qLogNEI seed 1, where 16 starts found a
better optimum (log EI −2.00 against −2.19 with 8; the list's best was −3.69). With 8 starts and 10 to 320
iterations, every check is within 1 % by 10 iterations: the iteration budget is not what limits the search.
In the grid, typically 2 of the 8 starts end at the best value, so the starts matter more than the iterations.

**What a decision costs** ([`decision_cost.py`](decision_cost.py), this runner, one CPU thread; 16-run daily plan):

![decision cost](decision_cost.png)

| Results the model has seen | qNIPV, old list | qNIPV, new search | Peak memory, new |
|---|---|---|---|
| 100 | 41 CPU-s | 51 CPU-s | 0.59 GB |
| 200 | 43 | 64 | 0.77 GB |
| 400 | 69 | 242 | 1.14 GB |
| 800 | | 251 | 1.15 GB |

UCB with both fixes, measured in this run on an AMD EPYC 7763 runner ([`data/cost_ucb_both.json`](data/cost_ucb_both.json)):
100 results, 99.7 CPU-s (fit 36.7, search 62.9), 0.78 GB; 200 results, 176.8 CPU-s (fit 36.3, search 139.6), 0.86 GB.
UCB's search costs more than qNIPV's because its 16 picks each run a polished search (92 % of picks improved by the
polish, against 6.5 % for qNIPV).

About 37 CPU-s of each is the GP fit, which a decision does only when the hyperparameters are refitted (27 % of
decisions in the facility probe). The search grows with the GP's conditioning set until it reaches its cap of
4,000 readings at about 414 results, then stays level. UCB's costs are in [`pace_both.json`](pace_both.json) and the
report on issue 72.

## Each fix alone, and the effect on results (step 4)

**In the clockless loop the pending fix changes nothing.** In `twin/policy_loop.py` every batch lands before the
next decision, so there is never a pending run to clear. On the stub lab, 42 runs, seed 0
([`variants.py`](variants.py), [`data/variants_stub.json`](data/variants_stub.json)), `~old` and `~list` give
identical rows, and so do `~recipe` and both fixes, for all 11 BO arms. In the loop, "each fix alone" therefore
reduces to the old list against the new search; the pending fix acts only in the facility.

**The search fix, in the loop: no ranking or recommended arm changes.** The paired 12-seed comparison on child 2's
truth (140 runs; [`effect_truth2.md`](effect_truth2.md), [`effect.py`](effect.py), the rows in
[`grid_truth2/`](grid_truth2/)) reran the old code on the same seeds on this runner, so the pairs differ only by the
fix:

![effect of the search fix](effect_truth2.png)

| Arm | Height, % of the tallest: old → new (median) | Mean change [95 % interval] | Seeds better | Model error: old → new | Mean change [95 % interval] | Seeds better |
|---|---|---|---|---|---|---|
| qNIPV, then qLogNEI | 71 → 77 | +6.0 [−2.3, 15.1] | 8 of 12 | 0.90 → 0.94 | +0.04 [−0.04, 0.12] | 5 of 12 |
| qLogNEI | 75 → 80 | +3.1 [−4.6, 10.7] | 8 of 12 | 1.37 → 1.43 | +0.09 [−0.09, 0.26] | 6 of 12 |
| UCB | 68 → 72 | +3.6 [−3.1, 9.2] | 9 of 12 | 0.95 → 1.03 | +0.10 [0.04, 0.17] | 2 of 12 |
| qNIPV | 18 → 15 | −4.1 [−9.3, 1.3] | 4 of 12 | 0.68 → 0.68 | −0.02 [−0.05, 0.01] | 7 of 12 |

Random search (15 %, model error 0.68), the Sobol design (16 %, 0.69) and the conventional lab (29 %, 1.88) are the
same rows in both. In 4,000 resamples of the seeds, qLogNEI leads on height in 72 % (66 % with the old code) and
qNIPV-then-qLogNEI comes closest to both goals in 76 % (71 %). Kendall's tau between the old and new orders is 0.81
by height and 1.00 by model error; the only move is qNIPV dropping below the Sobol design and random search on
height, which it was never optimizing. UCB's model error is the one change whose interval excludes zero. A likely
reason, not tested here, is that optimized UCB picks sit nearer the model's maximum and teach it less elsewhere.

**The pending fix, in the facility** ([`facility_modes.py`](facility_modes.py), [`facility_effect.py`](facility_effect.py),
[`facility_effect.md`](facility_effect.md), the rows and every decision's pending count in
[`facility_modes/`](facility_modes/)). Child 1's facility through the bench's `twin` engine, exact-GP qNIPV with the
daily plan (16 runs, 24 h window), from day 0 to each seed's ready day plus 20 operating days (about 280 forests
tested). Each mode reruns the same seed, so the pairs differ only by the code path. Rows: the pending fix alone (`~list`) and both faults (`~old`) on 11 paired seeds (0 to 11 but 4); both fixes on 5 seeds (0, 1, 2, 3, 11), as many as fit in this run (a both-fixes row took 1,200 to 2,500 CPU-s here, against 400 to 1,000 with the old list); random search on the same seeds as the reference. Seed 4 is left out in every mode: the facility's argon ran out and no stripe was measured in the window. `~recipe` (the search fix with the old pending matching) did not fit: its pending set grows past 100 runs and the new search conditions on every one; it is in the ORC plan's tier 3.

![pending set by decision](facility_pending.png)

| What the pair isolates | Seeds | Recommendation, % of the max | Model error (RMSE of ln H) | Best recipe tested, % of the max | Forests tested | Runs pending at a decision (mean) |
|---|---|---|---|---|---|---|
| The pending fix alone (old list): `~list` − `~old` | 11 | +6.7 [0.5, 13.2]; 7 of 11 | −0.003 [−0.023, 0.021]; 6 of 11 | +3.9 [−1.0, 8.6]; 8 of 11 | 0 [−2, 2] | −127 [−141, −112] |
| The search fix, with the pending fix: both − `~list` | 5 | −8.0 [−20.2, 2.8]; 2 of 5 | +0.033 [0.005, 0.062]; 1 of 5 | −6.8 [−14.9, 0.9]; 1 of 5 | +6 [2, 13] | 0 [−2, 1] |
| Both fixes: both − `~old` | 5 | +0.4 [−8.3, 10.0]; 3 of 5 | +0.020 [−0.009, 0.045]; 1 of 5 | −1.3 [−6.9, 4.5]; 2 of 5 | +6 [2, 11] | −127 [−150, −99] |

Each cell: the mean change over the paired seeds [bootstrap 95 % interval]; seeds better. Per-mode medians, with
random search on the same seeds as the reference, are in [`facility_effect.md`](facility_effect.md).

- **The pending fix works as designed.** The pending set each decision conditions on now equals what the facility
  holds: a median of 2 runs a decision (4 with both fixes), against 131 with the old matching, which never cleared a
  run that landed with its measured film.
- **Alone, it helps qNIPV a little over the first 20 operating days.** The model's recommendation rises by 6.7
  points of the maximum [0.5, 13.2], better in 7 of 11 seeds, and the best recipe tested by 3.9 [−1.0, 8.6]; the
  model's error does not change. With the old code, qNIPV's recommendation was no better than random search's on
  the same seeds (medians 23.7 % and 23.8 %); with the pending fix it is 31.5 %.
- **The search fix does not help qNIPV here (5 seeds)**, as in the loop, where qNIPV's acquisition is the model's
  variance, not height: recommendation −8.0 [−20.2, 2.8], better in 2 of 5 seeds; best recipe tested −6.8
  [−14.9, 0.9]. Its model error is slightly worse, +0.033 [0.005, 0.062] in ln H, better in 1 of 5; with 5 seeds
  that is tentative. One possible reason, not tested: optimized variance-reduction picks sit at the edges of the
  box, away from where the held-out recipes are. It tested a few more forests in all 5 seeds (+6 [2, 13] of about
  280).
- A year with each fix alone, and the old pending matching with the new search, are ORC rows (tier 3 of
  [`twin/orc/FIX_PLAN.md`](../../../orc/FIX_PLAN.md)).

## Full logs (step 6)

Every new-search decision of the grids and probes was logged with `TWIN_DECISION_LOG` (`twin/acqopt.py`
`DecisionLog`): per decision an `.npz` with the candidates and their acquisition values, the starts, every optimizer
evaluation (the trace), the picks and the pending runs; a `decisions.jsonl` line with the seeds (fit, acquisition,
sampler), values, iterations, statuses and CPU seconds; and the fitted model's state every 10 decisions
(`model_d*.pt`). They are kept out of git, in this repo's pre-release [`twin-fix-decision-logs-2026-12-25`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/tag/twin-fix-decision-logs-2026-12-25):
`twin-fix-decision-logs-2026-12-25.tar.zst` (96.4 MB, sha256
`28dff12ccc5d4228f0e54695fb67fdc26ed340d4126dec895458fb5135bcfd7e`; 1,415 files, 111.2 MB plain) and
`LOGS_MANIFEST.csv` (every file's size and sha256). It holds the truth2 grid's 48 new-search campaigns, the facility
rows by mode (with partial logs of three jobs stopped before their rows: both fixes seeds 5 and 10, `~recipe`
seed 0), and the row files. Made with [`pack_logs.py`](pack_logs.py).

## ORC re-timing (step 7)

[`pace_both.py`](pace_both.py) re-times a one-year row with both fixes from the facility probe (decisions a day,
results a day, refit share) and the measured decision costs ([`pace_both.json`](pace_both.json)):

- **qNIPV, daily plan:** about 48 m12 hours a row (25 to 71 over 1.2 to 2.6 decisions a day and ORC's factor of
  1.33 to 1.73), one 72 h job, measured peak 1.15 GB. The old code: 69.5 m12 hours and 9.4 GB at day 365.
- **UCB, daily plan:** about 279 m12 hours a row (149 to 415), four chained 72 h jobs, measured peak 1.25 GB. Its
  decisions cost far more than qNIPV's: 1,564 CPU-s at the facility's opening backlog (9 results, 115 open
  requests; [`data/cost_ucb_both_9_115.json`](data/cost_ucb_both_9_115.json)) and 1,200 CPU-s at 400 results with
  16 pending, almost all of it the search (16 picks, 92 % of them improved by the polish). The old code: about
  20,900 m12 hours and 837 GB by day 365, because no landed run ever left its pending set.

The plan, re-cut after merging `main` ([`twin/orc/FIX_PLAN.md`](../../../orc/FIX_PLAN.md),
`twin/out/bench/plans/twin-fix-chain.json`; not submitted): 133 jobs, 476 rows, about 5,467 m12 core-hours. Tier 1,
the 24 exact-GP one-year rows (12 qNIPV, 12 UCB): 3,919. Tier 2, what this runner could not redo (child 4's
virtual-lab grid, the physics-mean GP arm on child 2's truth, child 6's twin year): 126. Tier 3, each fix alone in
the facility (a year, and the old pending matching with and without the new search to day 120): 1,423. `MEM=8G`
covers tiers 1 and 2, `MEM=16G` tier 3. Rows checkpoint and resume bit for bit with the new search
(`twin/tests/test_checkpoint.py`'s slow tests, 3 of 3 passed on 2026-12-25).

## Reproduce

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 TWIN_PIN=portable PYTHONHASHSEED=0
cd twin/out/checks/acqopt
# step 3: the search against the list, its convergence and cost (Intel runner, 5450171)
python search_check.py truth2 10 0-1 qnipv,ucb,qlognei,pigp_qlognei,cost_aware,hybrid_ucb,mf_qnipv data/search_check_truth2_k10.jsonl
python search_check.py truth2 10 0-1 sparse_qnipv,sparse_ucb,sparse_ei data/search_check_truth2_k10_sparse.jsonl
python decision_cost.py qnipv data/cost_qnipv_both.json 100:0 200:0 400:0 400:16
python variants.py stub 42 0 data/variants_stub.json qnipv qlognei ucb nipv_then_lognei pigp_qlognei cost_aware hybrid_ucb mf_qnipv sparse_qnipv sparse_ucb sparse_ei
# this run (AMD EPYC 7763): UCB's costs and the BoTorch cross-check
python decision_cost.py ucb data/cost_ucb_both.json 100:0 200:0 400:16
python decision_cost.py ucb data/cost_ucb_both_9_115.json 9:115
python botorch_check.py truth2 140 0 qnipv,ucb,qlognei data/botorch_check_truth2.jsonl 3
python botorch_summary.py data/botorch_check_truth2.jsonl botorch_check_summary.json
cd -
# step 4, the loop: 132 campaigns, about 3.4 h on 4 vCPUs
TWIN_DECISION_LOG=/tmp/declog/grid_truth2 TWIN_DECISION_LOG_MODEL_EVERY=10 \
  python twin/out/checks/acqopt/grid.py truth2 140 0-11 4 twin/out/checks/acqopt/grid_truth2 \
  qnipv,qnipv~old,random,sobol,conventional,qlognei,qlognei~old ucb,ucb~old,nipv_then_lognei,nipv_then_lognei~old
git show ade0b72:twin/out/policies/rows_truth2_140.jsonl > /tmp/committed_rows_truth2_140.jsonl
python twin/out/checks/acqopt/effect.py twin/out/checks/acqopt/grid_truth2 twin/out/checks/acqopt --boot 4000 \
  --committed /tmp/committed_rows_truth2_140.jsonl \
  --title "Optimizing the acquisition changes no ranking: the optimizers gain 3 to 6 points, within the seeds' spread"
python twin/out/checks/acqopt/timing_ratio.py twin/out/checks/acqopt/grid_truth2 twin/out/checks/acqopt/data/loop_timing_ratio.json
python twin/out/checks/acqopt/declog_summary.py /tmp/declog/grid_truth2 --out twin/out/checks/acqopt/declog_summary_truth2.json
# step 4, the facility: one process per list of ARM:SEED jobs (each row about 7 to 40 CPU-min); claims stop doubles
TWIN_DECISION_LOG_BASE=/tmp/declog/facility_modes TWIN_DECISION_LOG_MODEL_EVERY=10 \
  python twin/out/checks/acqopt/facility_modes.py twin/out/checks/acqopt/facility_modes 20 \
  proposed+qnipv~list-w24:0 proposed+qnipv~old-w24:0 proposed+qnipv-w24:0 proposed+random:0  # ... seeds 0 to 11
python twin/out/checks/acqopt/facility_effect.py twin/out/checks/acqopt/facility_modes twin/out/checks/acqopt --boot 4000
# step 5: child 2's truth table and figures, from the untagged campaigns
mkdir -p /tmp/truth2_new && for f in twin/out/checks/acqopt/grid_truth2/*.json; do
  case "$(basename "$f")" in *~*) ;; *) ln -sf "$PWD/$f" /tmp/truth2_new/;; esac; done
python twin/figures/policies_regret.py /tmp/truth2_new twin/out/policies
# step 6: the decision logs, packed for a release asset
python twin/out/checks/acqopt/pack_logs.py /tmp/declog /tmp/logs_out --rows twin/out/checks/acqopt/grid_truth2
# step 7: re-time and re-cut (nothing is submitted)
python twin/out/checks/acqopt/pace_both.py && python twin/orc/fix_plan.py
```

**Provenance.** Steps 2 and 3's checks (`search_check`, qNIPV's `decision_cost`, `variants`) ran on 2026-12-25
before 08:45 UTC on a runner with an INTEL(R) XEON(R) PLATINUM 8573C, with the search of `5450171`. Everything
from step 4 on ran later that day on a runner with an AMD EPYC 7763 (4 vCPUs), Python 3.14.4, torch 2.15.0+cpu,
BoTorch 0.18.1, GPyTorch 1.15.2, SciPy 1.18.1, NumPy 2.5.5. The grid's workers loaded the code of `cdc6116` at
08:53 UTC and kept it until 12:15. The facility rows ran between 08:55 and 13:50; each records the commit current
when it started and `dirty: true` while files under `twin/` were uncommitted. Up to the merge of `main` at 13:01
every commit had `cdc6116`'s code tree; the merge added only a comment to `simulation/campaign/engine.py`, so a row
started after it records a code tree that differs from the code it ran by that comment. Every old-against-new
pair here was made on this one runner. The committed rows made with Python 3.12.16 differ seed by seed from this
runner's reruns of the same old code (8 to 14 points of height; [`effect_truth2.md`](effect_truth2.md), platform
check), so no pair mixes the two.
