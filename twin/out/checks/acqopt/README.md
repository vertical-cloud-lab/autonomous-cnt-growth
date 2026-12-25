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
it, and checking that it reaches the same values on the same models, is listed as follow-up work in the report.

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
pending runs. The counts and median gains are in that file and in the report on issue 72.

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

About 37 CPU-s of each is the GP fit, which a decision does only when the hyperparameters are refitted (27 % of
decisions in the facility probe). The search grows with the GP's conditioning set until it reaches its cap of
4,000 readings at about 414 results, then stays level. UCB's costs are in [`pace_both.json`](pace_both.json) and the
report on issue 72.

## Each fix alone, and the effect on results (step 4)

**In the clockless loop the pending fix changes nothing.** In `twin/policy_loop.py` every batch lands before the
next decision, so there is never a pending run to clear. On the stub lab, 42 runs, seed 0
([`variants.py`](variants.py), [`data/variants_stub.json`](data/variants_stub.json)), `~old` and `~list` give
identical rows, and so do `~recipe` and both fixes, for all 11 BO arms. In the loop, "each fix alone" therefore
reduces to the old list against the new search; the pending fix acts only in the facility, whose rows are in the
ORC plan (`fix_modes_1y`, `fix_modes_120d`).

**The paired 12-seed comparison** on child 2's truth is in [`effect_truth2.md`](effect_truth2.md)
([`effect.py`](effect.py)): old against new on the same seeds for qNIPV, qLogNEI, UCB and qNIPV-then-qLogNEI, with
bootstrap intervals and how often the ranking and the recommended arm change.

## Full logs (step 6)

Every new-search decision of the grids and probes was logged with `TWIN_DECISION_LOG` (`twin/acqopt.py`
`DecisionLog`): per decision an `.npz` with the candidates and their acquisition values, the starts, every optimizer
evaluation (the trace), the picks and the pending runs; a `decisions.jsonl` line with the seeds (fit, acquisition,
sampler), values, iterations, statuses and CPU seconds; and the fitted model's state every 10 decisions
(`model_d*.pt`). They are kept out of git, in a GitHub pre-release asset; see the report on issue 72 for the tag,
file names, sizes and sha256.

## ORC re-timing (step 7)

[`pace_both.py`](pace_both.py) re-times a one-year row with both fixes from the facility probe (decisions a day,
results a day, refit share) and the measured decision costs. qNIPV, daily plan: about 48 m12 hours a row (25 to 71
over 1.2 to 2.6 decisions a day and ORC's factor of 1.33 to 1.73). That fits in one 72 h job, at a measured peak of
1.15 GB. The old code needed 69.5 m12 hours and 9.4 GB at day 365. The plan is
`twin/out/bench/plans/twin-fix-chain.json`, and the brief is [`twin/orc/BRIEF.md`](../../../orc/BRIEF.md).

## Reproduce

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python twin/out/checks/acqopt/search_check.py truth2 10 0-1 qnipv,ucb,qlognei,pigp_qlognei,cost_aware,hybrid_ucb,mf_qnipv data/search_check_truth2_k10.jsonl
python twin/out/checks/acqopt/search_check.py truth2 10 0-1 sparse_qnipv,sparse_ucb,sparse_ei data/search_check_truth2_k10_sparse.jsonl
TWIN_PIN=portable PYTHONHASHSEED=0 python twin/out/checks/acqopt/decision_cost.py qnipv data/cost_qnipv_both.json 100:0 200:0 400:0 400:16
python twin/out/checks/acqopt/variants.py stub 42 0 data/variants_stub.json qnipv qlognei ucb nipv_then_lognei pigp_qlognei cost_aware hybrid_ucb mf_qnipv sparse_qnipv sparse_ucb sparse_ei
TWIN_DECISION_LOG=/tmp/declog/grid_truth2 TWIN_DECISION_LOG_MODEL_EVERY=10 \
  python twin/out/checks/acqopt/grid.py truth2 140 0-11 4 /tmp/grid/truth2 \
  qnipv,qnipv~old,random,sobol,conventional,qlognei,qlognei~old ucb,ucb~old,nipv_then_lognei,nipv_then_lognei~old
python twin/out/checks/acqopt/effect.py /tmp/grid/truth2 twin/out/checks/acqopt
python twin/out/checks/acqopt/summarize.py && python twin/out/checks/acqopt/pace_both.py
```

**Provenance.** This runner: INTEL(R) XEON(R) PLATINUM 8573C (4 vCPUs), Python 3.14.4, torch 2.15.0+cpu, BoTorch
0.18.1, GPyTorch 1.15.2, SciPy 1.18.1, NumPy 2.5.5. The grid's workers loaded the code of `5450171` (the search and
the pending fix; the later commits change only checks, tests and the bench) at 07:26 UTC and kept it. Rows record
the commit current when they finished and `dirty: true` while files under `twin/` were uncommitted; no file the rows
import changed between `5450171` and this branch's head. Rows reproduce only on the same CPU model
(`twin/out/checks/cross_cpu/`), so every old-against-new pair here was made on this runner, not taken from the
committed rows made on AMD.
