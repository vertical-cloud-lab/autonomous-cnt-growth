# Twin policies and surrogates (child 4, issue 72)

> **Partly redone (issue 72, 2026-12-25).** The Bayesian-optimization arms behind these results had two faults: runs that had landed stayed pending in the twin's facility (`Policy.inflight()` matched by recipe, not by request), and the acquisition function was scored on a fixed candidate list instead of being optimized. Both are fixed. **The child 2 truth table and figures below are redone with both fixes** (7 of their 8 arms; the physics-mean GP arm is not). **The virtual-lab table and figures still rest on the old code and stay provisional** until ORC reruns them (tier 2 of [`twin/orc/FIX_PLAN.md`](orc/FIX_PLAN.md)). What each fix changed: [`twin/out/checks/acqopt/README.md`](out/checks/acqopt/README.md). Status of every affected page: [`twin/PROVISIONAL.md`](PROVISIONAL.md).

What decides the next growth runs in the CNT twin, and the models those decisions learn from. The CNT counterpart
of byu-vcl's `vertical-lab/twin/policies.py` and its round-2 and round-3 policies (`twin/opt/policies2.py`,
`policies3.py`). What was ported and what was left out is in [`PORTING.md`](PORTING.md).

| File | What it holds |
|---|---|
| [`policies.py`](policies.py) | every arm, behind `propose(history, budget, rng)`; `make(name, seed)` |
| [`surrogates.py`](surrogates.py) | what the policies learn from: the data adapter, exact BoTorch GPs, the physics-informed GP, the hybrid model, the height-and-modulus GP, exact greedy integrated-variance reduction |
| [`policy_loop.py`](policy_loop.py) | a minimal closed loop (no facility): stub lab or the campaign run's virtual lab, a common recommender, regret and held-out model error; grid mode for many seeds |
| [`figures/policies_regret.py`](figures/policies_regret.py) | aggregates a grid into `out/policies/` and draws the comparison |
| [`tests/test_policies.py`](tests/test_policies.py) | 48 tests, about 6 min on 4 cores (the one on child 2's truth is skipped until `twin/truth.py` is on the branch) |

## The call

As [`INTERFACES.md`](INTERFACES.md) v0.2 section 3 fixes it:

```python
from twin import policies as P
pol = P.make("qlognei", seed=3, seed_record=sr, seeding=None)   # sr: twin.seeding.SeedRecord (child 5), optional
batch = pol.propose(history, budget, rng)    # list of Request dicts: recipe, fidelity, tag, priority (+ extras)
pol.observe(result)                          # optional, a no-op: propose reads the history
pol.catalyst_lots(history, budget, rng)      # optional, GP arms: the (Fe, Al2O3) films worth a new cleanroom lot
u_best = pol.recommend(history)              # the policy's own best recipe (unit cube)
```

- **History.** `history` is the facility's list of `Result`s, read, never changed. A policy learns from
  `recipe_nominal`, with the metrology station's `film_measured` for Fe and Al₂O₃ when there is one, and never
  reads `recipe_actual` (a test checks it). `surrogates.entry` is the one adapter: it also takes v0.1 Results and
  the virtual lab's records.
- **Budget.** `budget["n"]` is how many requests the facility takes now. `fidelities` limits the fidelity: an arm
  that would indent sends `insitu` when the facility has no indenter. `approved_box` bounds the candidates.
- **Lots.** On the cleanroom route, candidates take the films of the lots in the hotel (`catalyst_lots`). Every
  request is then snapped to the nearest lot (log distance), as the facility snaps it, so an arm scores what will
  actually grow.
- **In flight.** Runs proposed but not back are pending points in every GP arm's acquisition (byu-vcl round 3's
  kriging believer), so a facility that asks again before results land gets different recipes.

## The arms

All arms are named in `policies.POLICIES`. "Data" arms build a dataset; "optimize" arms look for the tallest
forest. Times are a 20-decision run on the stub lab (test `fast` settings) and a 140-run campaign on the virtual
lab (full settings, one core).

| Arm | Goal | What it does | From |
|---|---|---|---|
| `random` | data | a random recipe | byu-vcl `Random` |
| `sobol` | data | a scrambled Sobol design in order | byu-vcl `policies2.Sobol` |
| `grid` | data | a 3-level full factorial over the ten inputs, random order | campaign run |
| `heuristic` | optimize | reference recipes, then one or two inputs moved from one of the two best stripes | byu-vcl `policies2.Heuristic` |
| `tiered`, `tiered_mis` | optimize | screen 256 recipes with the kinetic model at expert parameters, rank the forests by a grower's rule of thumb (correct, or each weight off by a lognormal factor of sigma 0.4), grow the 24 best | byu-vcl `Tiered`, `TieredMis` |
| `cost_aware` | optimize | EI per instrument minute, distance-penalized batches | byu-vcl `CostAware`, `GPBO` |
| `qnipv` | data | integrated posterior variance over 256 reference recipes, reduced exactly and greedily (surrogates.greedy_ipv) | added |
| `qnipv_botorch` | data | the same criterion through BoTorch's `qNegIntegratedPosteriorVariance` (validation; slower) | added |
| `qnipv_cost` | data | qNIPV per cell minute (55.3 min + growth time) | added |
| `qlognei`, `ucb` | optimize | BoTorch `qLogNoisyExpectedImprovement`, `qUpperConfidenceBound` (beta 4) | added |
| `pigp_qnipv`, `pigp_qlognei`, `pigp_ucb` | both | the same on the physics-informed GP (kinetic-model mean) | added |
| `hybrid_ucb` | optimize | UCB on kinetic model + residual MLP ensemble | added |
| `mf_qnipv`, `mf_qnipv_usd` | data | multi-fidelity: grow only, or grow and indent, per run; exact variance reduction of a height-and-modulus GP per minute (or per dollar) | added |
| `nipv_then_lognei`, `pigp_nipv_then_lognei` | both | qNIPV, then qLogNEI (switch rule below) | added |
| `conventional` | optimize | the manual lab: one factor at a time, a week at a time, decided by a person | added |
| `sparse_qnipv`, `sparse_qnipv_cost`, `sparse_ucb`, `sparse_ei`, `sparse_hybrid` | both | the campaign run's inducing-point GP and exact greedy batches (`simulation/campaign/engine.py`), for multi-year campaigns | campaign run |

Every GP arm's first batch is the same seven Sobol recipes (the campaign run's first batch), or child 5's `cnt7`
seed designs with `make(..., seeding="cnt7")`, so no arm's lead is only a warm start (DAL #275).

## Surrogates

- **The GP.** Exact BoTorch `SingleTaskGP`: Matérn-5/2 ARD with BoTorch's dimension-scaled priors, outcomes
  standardized. It models ln(H + 1 µm) of a stripe over the ten inputs, with the tenth input the time of the
  reading. The in-situ readings at 25, 50 and 75 % of the growth time are therefore extra points of the same
  function. Hyperparameters are fit on a seeded subset of at most 600 readings, and the model conditions on up to
  4,000. Past that, use the sparse arms.
- **Physics-informed GP (`PIGP`).** A GP prior whose mean is the kinetic model: the campaign run's 27-parameter
  growth law (Arrhenius rate times stretched-exponential lifetime, with water, carbon-supply and forest terms). It
  is refit by least squares whenever the readings grow by half. The posterior is the kinetic model plus an exact GP
  on its residuals.
  - The mean enters qLogNEI and UCB through an MC objective that adds m(x) to every sample.
  - qNIPV doesn't depend on the mean, so it uses the residual GP.
  - The kinetic model is deliberately not the truth's model. It never sees the truth's parameters (child 2's
    `twin/physics.py` has the shared closed forms that both are written in).
- **Hybrid.** The kinetic model plus a five-member MLP ensemble on its residuals; the spread gives the interval.
- **Height and modulus (`TwoOutput`).** One BoTorch `MultiTaskGP` (ICM) on ln(H + 1) of every stripe and ln E of
  indented stripes, so height-only runs also inform the modulus.

## Seeds and replays

Every random number a policy draws comes from one of these:

- **With a SeedRecord** (child 5's `twin/seeding.py`):
  - its `policy` stream for choices;
  - its `design` stream for candidate sets and Sobol scrambles;
  - `fit_seed()` in order for every torch fit, acquisition and MC sampler.
- **Without one:**
  - `default_rng([seed, 5 or 8, crc32(name)])`;
  - per-fit seeds `derive_seed(seed, crc32(name), decision, purpose)`.
- **An `rng` passed to `propose`** (the facility's policy stream) is adopted on the first call and kept.

Every BoTorch fit and acquisition runs inside `torch.random.fork_rng()` with `torch.manual_seed(that seed)`, so
torch's global generator never moves and a GP row replays bit-identically on CPU. The test moves the global
generator between two replays and compares every proposal bit for bit. Every seed used is in `seed_log`.

A replay across commits: qLogNEI seed 0 on the virtual lab, rerun from a later commit (with the v0.2 changes)
under a different CPU load, matched the grid's row bit for bit (every curve value, all 20 decisions, every seed).

## Cost in the facility: the decision window

Child 1's facility asks the policy for runs whenever a slot frees: about once per result, so 4,023 asks in the
first year (child 5's count). An exact-GP decision costs 10 to 25 CPU-s, so a year-long row costs about 16 to 25
CPU-hours without a window (child 5). Four things cut that on the policy side:

- **No refit without new data.** A GP, hybrid or multi-fidelity arm keeps its fitted model when nothing has
  landed since its last fit (no fit seed is drawn either).
- **Mean-only, chunked predictions.** The recommendation and the local candidates need only the posterior mean, so
  their predictions skip the variances (the means are bit-identical). Every prediction is made in chunks of 4,096
  points, so the predictive covariance never spans every tested stripe (child 5 measured 6 GB at 12,000).
- **An optional decision window.** `make(arm, seed, window_h=24, plan_runs=16)` plans `plan_runs` runs at the
  first ask of a window and serves later asks from that plan, without a fit or an acquisition. A new decision starts
  when:
  - the window closes;
  - the plan runs out;
  - the approved box, the lots in the hotel or the fidelities change.

  The plan does not see results that land inside the window, which is the price of the cheaper rows. With
  16 runs, about a day of one cell, the window takes a year from about 4,000 decisions to about 365. It is off by
  default, and off whenever the budget has no `t_now_h` (the policy loop), so the loop's rows are unchanged.
- **One joint posterior per decision for qLogNEI and UCB.** BoTorch scores each batch of 128 candidate runs on
  the posterior over that batch, the pending stripes and (for qLogNEI) the noisy baseline, computed afresh against
  every conditioning stripe. Incremental qLogNEI also adds every pending stripe to its baseline. At 849 stripes one
  such forward took 1.0 CPU-s with no pending stripes and 5.4 s with 45, and a 16-run decision makes about a
  hundred of them; child 5 stopped one qLogNEI decision at 858 stripes after 30 CPU-min. Above 512 tested stripes
  (`GPArm.TABULATE_ABOVE`), the arm now computes the joint posterior over the candidate stripes, the pending stripes
  and the baseline once (`surrogates.tabulate`) and scores every batch by slicing it. qLogNEI's baseline is capped
  to the 64 tested stripes with the highest posterior mean (`BASELINE_MAX`), which BoTorch then prunes as before;
  a stripe below the top 64 almost never wins the incumbent draw. At 849 stripes with 15 runs in flight, a 16-run
  decision now takes 11 CPU-s for qLogNEI and 10 s for UCB (8 s each when nothing new has landed). The same
  qLogNEI decision on the direct path took 728 CPU-s, and the table path, cap included, picked the same 16 runs.
  With the cap open, the table also draws the same seeds and gives the same acquisition values to round-off
  (1e-12 measured; `test_tabulated_decision_matches_direct`). At or below 512 stripes the direct path runs as
  before, so the committed 140-run rows (at most 420 stripes) replay unchanged.

**Integration check** (a scratch merge of children 1, 2, 4 and 5, not pushed): qLogNEI ran in child 1's facility on
child 2's truth for 4 days, with the facility ready on day 1.

- No errors; 45 results, all usable, every stripe indented; the best height was 3.8 mm by day 4.
- The facility asked 44 times, for 1 or 2 runs each, at about 14 s a decision under the grid's load.
- Multi-fidelity qNIPV (3 days, 37 results), the conventional sweeps in the conventional lab (45 days) and
  qNIPV-then-qLogNEI in the conventional lab (30 days, 33 results) also ran without errors.

## The qNIPV-then-qLogNEI switch rule

The arm switches at the first decision where the GP's mean posterior variance over the 256 reference recipes has
fallen to **10 % of its prior variance**, which means the model explains 90 % of the variance over the recipe
space. The rule uses only the model and never looks at the truth. It also switches at **2,000 runs** at the
latest (the campaign run's `HYBRID_SWITCH_RUNS`). Once switched, it never goes back, and one run in eight stays on
qNIPV so the dataset keeps improving. There is no stopping rule.

On seed 0 of the virtual lab the ratio falls from 0.33 after 7 runs to 0.088 at 105 runs, so the switch comes at
run 105. It falls in steps, when the hyperparameters are refit (0.085 to 0.042 at run 126).

## Cost per fidelity

The cost-aware arms charge **instrument minutes**: the cell's 55.3 min plus the growth time (operations model),
and 15 min of indenter time per indented stripe. `mf_qnipv_usd` charges child 3's marginal consumables instead:

- $8.74 a grown run;
- $0.012 an indentation test (punches cost $67.74 a year for 5,645 tests).

These come from `twin/econ_out/lines.csv` when it is present, otherwise from the snapshot in `ECON_SNAPSHOT`
(claude/twin-econ at 839fc36).

**Finding: the multi-fidelity arm indents almost every run.**

- In minutes, three indentations add 45 min to a 65 min run.
- In dollars, they add about a cent.
- Meanwhile, the modulus model starts far less certain than the height model.

On the virtual lab (seed 0), 136 of the first 140 runs were indented. The dear fidelity of this instrument is the run
itself, not the test, so the cost-aware arms charge cell minutes (a shorter growth is cheaper). The choice not to
indent matters only when the indenter is the bottleneck: the conventional lab's shared indenter, or a cyclic block
much longer than 6 min.

## The conventional lab

`conventional` is how a CNT growth group runs a hot-wall tube furnace today:

- **One factor at a time** around BYU's hot-wall recipe (750 °C, H₂/C₂H₄ 400/700 sccm, 3 nm Fe on 30 nm Al₂O₃,
  5 min), in the order temperature, C₂H₄ fraction, H₂ share, Fe, growth time, water, flow.
- **One sweep a week.** A person plans each sweep in the weekly decision window: five levels across the current
  span, two runs each. The middle replicate of each level goes to the nanoindenter.
- **Adopting results.** When a sweep's results are in, the tallest mean becomes the new baseline. After all seven
  factors the spans halve and the order repeats.
- **Fixed inputs.** Al₂O₃, the He share and the preheat stay fixed (a wafer stock, no He line, no separate
  preheater).
- **No camera.** The lab sees final heights only: its requests are `insitu`, which the facility maps to `final`.
- **No idle furnace (in the facility only).** While a sweep's results are out, free furnace slots grow replicates
  of the current baseline, as a grower makes forests at the best-known recipe for other uses.
  - They are grow-only, so they never hold up the sweep's indentations in the shared weekly session.
  - At most a day's runs of them are out at once, so the next sweep never waits behind them.
  - This happens only when the budget has a clock (`t_now_h`, child 1's facility). The policy loop compares
    policies at equal runs and never fills, so its rows are unchanged; `fill_idle=False` turns the fill off.

In child 1's conventional lab (ready on day 1, seeds 0 to 2, 120 days), the fill takes the lab from 164 forests to
239, about 3 a staffed day (child 3's figure). It completes the same 16 sweeps. Two earlier versions held the next
sweep up and completed fewer:

| Fill runs | Sweeps completed |
|---|---|
| indented, queued freely | 12 |
| grow-only, queued freely | 14 |

*Assumptions for Rob's group to confirm (docs/overview.md open question 12):* five levels, two replicates, one
forest a level indented, and the baseline replicates. The pace belongs to the facility (child 3's CONV: 3 runs a
staffed day). `RUNS_PER_DAY` is set to 3 to match it; Hajilounezhad et al. 2021 quote five for a manual furnace.

## The labs behind the loop

`policy_loop.py` plays the facility's part with no clock: batches of 7 runs, with a run's readings back before the
next batch is chosen. It has three truths, each hidden from the policies.

| `--lab` | Truth | True maximum |
|---|---|---|
| `stub` | an analytic landscape (tests only) | 1,500 µm by construction |
| `virtual` | the campaign run's virtual lab (`simulation/campaign/virtual_lab.py`), one truth for every seed | 2,531.5 µm (`simulation/campaign/out/truth_max.json`) |
| `truth2` | child 2's truth (`twin/truth.py`); seed s plays on hidden landscape s mod 16 | child 2's oracle, per landscape (9.8 to 12.1 mm over the 16) |

On `truth2` the loop draws the deposited film (Fe 4 %, Al₂O₃ 5 % log scatter, the evaporator route) and the 1.3 %
of runs lost to faults from the facility stream (1), and passes the truth its own stream (4). Child 2's files stay
on `claude/twin-truth` until the twin branches merge, so put a checkout of that branch on `PYTHONPATH`.

The full twin (child 1's facility, child 2's truth, these policies, child 3's costs) runs in child 5's bench
(`twin/bench.py`); this loop is for comparing policies quickly and for tests.

## Preliminary results

*Simulated and preliminary.* Every arm is scored the same way, by the loop, not by the arm. The loop fits an exact
GP to the final heights of every tested stripe, then reports two numbers:

- the true height of that GP's best tested stripe, as a share of the true maximum;
- the GP's error on 512 held-out recipes (RMSE of ln(H + 1 µm)), with the coverage of its 90 % intervals.

140 runs is about 9 days of the autonomous lab at child 3's 5,736 runs a year, and about 11 weeks of the
conventional lab at 649 a year. The time axis, horizons of 1, 2 and 5 years, and time to within 1, 2 and 5 % of
the maximum come from child 5's bench with child 1's facility.

### The campaign run's virtual lab: 17 arms, 12 seeds, 140 runs

*Provisional: made with the old code (both faults), not yet redone; ORC tier 2 reruns it.*

Files: [`out/policies/`](out/policies/) (rows, aggregates, [`SOURCES.md`](out/policies/SOURCES.md),
[`MANIFEST.json`](out/policies/MANIFEST.json)).

![trade-off](out/policies/prelim_virtual_140_tradeoff.png)

| Arm | Recommended recipe, % of the tallest (median, quartiles) | Held-out RMSE of ln H | 90 % coverage |
|---|---|---|---|
| qLogNEI | 91 (86–92) | 1.16 | 0.82 |
| EI per cell minute | 90 (84–92) | 1.33 | 0.76 |
| EI, sparse GP (campaign engine) | 86 (82–91) | 0.86 | 0.89 |
| qNIPV, then qLogNEI | 86 (84–90) | 0.70 | 0.87 |
| qLogNEI, physics-mean GP | 85 (82–88) | 1.16 | 0.77 |
| UCB, kinetic + MLP | 85 (82–87) | 1.12 | 0.82 |
| UCB | 85 (82–87) | 0.73 | 0.88 |
| grower's hill-climb | 71 (58–74) | 1.48 | 0.63 |
| conventional lab | 35 (32–36) | 1.66 | 0.57 |
| random | 29 (21–47) | 0.60 | 0.86 |
| qNIPV | 28 (23–36) | 0.55 | 0.87 |
| Sobol design | 27 (20–31) | 0.58 | 0.85 |

The other five arms are in [`prelim_virtual_140_summary.json`](out/policies/prelim_virtual_140_summary.json).

- **qNIPV-then-qLogNEI comes closest to both goals.** Its recommendation is about 6 points behind the best
  optimizer, and its model error (0.70) is close to the dataset builders' (0.55 to 0.60). The qLogNEI arms (plain,
  physics-mean and per cell minute) leave a model about twice as wrong (1.16 to 1.33); UCB's exploration keeps its
  model at 0.73.
- **The conventional sweeps** find 35 % of the tallest forest in 140 runs. Their data, clustered on one-factor
  lines, give the worst model of any arm (1.66, 57 % coverage).
- **Physics-informed and hybrid models do not beat the plain GP here.** They are within the seeds' spread of
  qLogNEI. The physics-mean GP and qNIPV-then-qLogNEI each get within 5 % of the maximum in 3 of 12 seeds; no
  other arm does it in more than 1.
- **No arm is reliably within 5 % of the maximum by 140 runs.**
- **Multi-fidelity qNIPV is scored on height only**, so the modulus data it buys earn it nothing in this table.

![curves](out/policies/prelim_virtual_140_curves.png)

### Child 2's truth: 7 arms, 12 seeds, 140 runs (redone with both fixes)

Seed s plays on child 2's hidden landscape s, so the 12 seeds are 12 landscapes. Their maxima are 9.8 to 12.1 mm,
at the edge of the recipe box (850 °C, 70 % ethylene, 2,000 sccm): much taller than the virtual lab's 2.5 mm, and
harder to reach. Redone on 2026-12-25 with both fixes (issue 72): every Bayesian-optimization arm optimizes its
acquisition over the continuous recipe space (`twin/acqopt.py`). In this loop every batch lands before the next
decision, so the pending-run fix changes nothing here. Files: [`rows_truth2_140.jsonl`](out/policies/rows_truth2_140.jsonl)
and the `prelim_truth2_140` aggregates in [`out/policies/`](out/policies/) (see [`SOURCES.md`](out/policies/SOURCES.md));
the same campaigns, with the old code rerun on the same seeds beside them, are in
[`out/checks/acqopt/grid_truth2/`](out/checks/acqopt/grid_truth2/).

![trade-off](out/policies/prelim_truth2_140_tradeoff.png)

| Arm | Recommended recipe, % of the tallest (median, quartiles) | Held-out RMSE of ln H | 90 % coverage |
|---|---|---|---|
| qLogNEI | 80 (71–85) | 1.43 | 0.83 |
| qNIPV, then qLogNEI | 77 (70–81) | 0.94 | 0.90 |
| UCB | 72 (64–78) | 1.03 | 0.83 |
| conventional lab | 29 (26–33) | 1.88 | 0.67 |
| Sobol design | 16 (13–17) | 0.69 | 0.83 |
| random | 15 (14–18) | 0.68 | 0.85 |
| qNIPV | 15 (10–23) | 0.68 | 0.85 |

- **The picture before the fix holds.** qLogNEI recommends the tallest forests. qNIPV-then-qLogNEI again comes
  closest to both goals: 3 points behind on height, with a model error of 0.94 against the dataset builders' 0.68
  and qLogNEI's 1.43. The conventional sweeps again end lowest of the optimizing arms (29 %), with the worst model
  (1.88, 67 % coverage).
- **What the fix changed, seed by seed** ([`effect_truth2.md`](out/checks/acqopt/effect_truth2.md)): the
  optimizers' recommendations rose by 3 to 6 points on average (qLogNEI +3.1 [−4.6, +10.7], UCB +3.6 [−3.1, +9.2],
  qNIPV-then-qLogNEI +6.0 [−2.3, +15.1]; 95 % intervals over seeds), none of them clear of zero; UCB's model got
  worse (+0.10 [+0.04, +0.17] in RMSE), and qNIPV's is unchanged. No ranking's leader changed.
- **Only qLogNEI gets within 5 % of the maximum by 140 runs, in 1 of 12 seeds.** The decade rows in child 5's bench
  measure how long it takes.
- **The dataset builders are indistinguishable here.** qNIPV, Sobol and random reach the same model error by
  140 runs (0.68 to 0.69).
- **Not redone: qLogNEI on the physics-mean GP.** Its search takes finite-difference gradients (its kinetic mean is
  numpy), about an hour a campaign on the runner, so its 24 rows (new and old) are in the ORC plan. Before the fix
  it reached 68 (52–79) with a model error of 1.33 (the committed rows before this commit).
- **Rows made on another computer differ seed by seed.** The rows these replaced (the old code, made on 2026-12-13
  with Python 3.12 on another runner) and this runner's reruns of the same old code on the same seeds have close
  medians but differ by 8 to 14 points of height seed by seed, as large as the fix's effect. So old and new are
  compared only on one runner.

![curves](out/policies/prelim_truth2_140_curves.png)

## Running it

```bash
python -m pytest twin/tests/test_policies.py -q
python twin/policy_loop.py --policy qlognei --seed 0 --runs 140 --lab virtual
python twin/policy_loop.py --arms random,qlognei,conventional --seeds 0-11 --runs 140 --workers 4 --out /tmp/runs
python twin/figures/policies_regret.py /tmp/runs
PYTHONPATH=<checkout of claude/twin-truth> python twin/policy_loop.py --policy ucb --seed 0 --runs 140 --lab truth2
```

Dependencies: torch (CPU), botorch, gpytorch, scipy, scikit-learn, matplotlib, on Python 3.12.
