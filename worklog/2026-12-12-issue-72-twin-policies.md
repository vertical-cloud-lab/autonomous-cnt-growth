# Work log entry: issue 72, twin child 4 (policies and surrogates)

A separate file so the six twin branches don't collide in a shared `worklog.md` (the pattern of
[`2026-12-09-issue-18-solicitation-kuali-timeline.md`](2026-12-09-issue-18-solicitation-kuali-timeline.md));
move it into the shared log at the integration pass. No rows in `decisions/decisions.csv`: the choices below
are working decisions inside the twin, not instrument decisions.

## 2026-12-12: agent run, issue 72 child 4 ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/49035376610))

- **Asked for:** [issue 72](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/72), twin child 4 of
  6 (a vcl-bot ping planned by the super-Claude workflow, approved by Sterling):
  - `twin/policies.py` and `twin/surrogates.py`, the CNT counterpart of byu-vcl's `vertical-lab/twin/policies.py`;
  - byu-vcl's heuristics, plus qNIPV, qLogNEI and UCB, multi-fidelity and cost-aware arms, physics-informed and
    hybrid models, a qNIPV-then-optimize schedule, and the conventional manual lab;
  - seeds with a per-fit `fork_rng`, tests, and a preliminary 12-seed regret figure.
- **Changed** (branch `claude/twin-policies`, [PR 78](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/pull/78)):
  - `twin/policies.py`: 26 named arms behind INTERFACES v0.2's `propose(history, budget, rng)`, with
    `make(name, seed, seed_record=...)` for child 5's bench.
  - `twin/surrogates.py`: the data adapter (v0.2 Results; nominal recipe with the measured film, never
    `recipe_actual`), exact BoTorch GPs fitted inside `fork_rng`, the physics-mean GP, the kinetic + MLP hybrid,
    the height-and-modulus GP, and exact greedy integrated-variance reduction. The campaign run's sparse GP and
    kinetic model are imported, not copied.
  - `twin/policy_loop.py`: a closed loop without a clock on three truths (stub, the campaign run's virtual lab,
    child 2's truth), a common recommender, held-out model error, grid mode, and provenance in every row.
  - `twin/figures/policies_regret.py`: aggregates and three figures.
  - Costs inside child 1's facility (child 5's sizing): no refit when nothing new has landed, mean-only and
    chunked predictions, an optional decision window, and, above 512 tested stripes, qLogNEI and UCB on one joint
    posterior per decision with qLogNEI's noisy baseline capped at the 64 best tested stripes
    (`surrogates.tabulate`, `GPArm._greedy_table`).
  - The conventional lab grows baseline replicates while a sweep's results are out, when it has a clock.
  - `twin/tests/test_policies.py`: 56 tests.
  - `twin/POLICIES.md`, child 4's section of `twin/PORTING.md`, and `twin/out/policies/` (rows, aggregates,
    figures, `SOURCES.md`, `MANIFEST.json`).
- **Found** (simulated, preliminary; 12 seeds an arm, 140 runs, equal runs and no clock):
  - On the campaign run's virtual lab (17 arms), qLogNEI recommends 91 % of the tallest forest (median).
    qNIPV-then-qLogNEI reaches 86 % with a model error of 0.70; the dataset builders reach 0.55 to 0.60 and the
    qLogNEI arms 1.16 to 1.33. The conventional sweeps reach 35 % with the worst model (1.66).
  - On child 2's truth (8 arms, each seed its own landscape, maxima 9.8 to 12.1 mm), qLogNEI reaches 74 %,
    qNIPV-then-qLogNEI 67 % (error 0.87), UCB 64 %, the conventional sweeps 29 % (error 1.95), and qNIPV, Sobol
    and random 16 to 19 % (error 0.68).
    - qNIPV-then-qLogNEI comes closest to both goals on both truths.
    - No arm gets within 5 % of the maximum in any seed by 140 runs.
    - The physics-mean GP beats plain qLogNEI on 6 of 12 landscapes and falls far behind on others: its mean is
      the campaign run's kinetic model, not child 2's truth.
  - The decision cost: BoTorch's qLogNEI and UCB recompute the posterior over every candidate batch against every
    conditioning stripe, and incremental qLogNEI adds the pending stripes to its baseline. One joint posterior
    per decision, with the noisy baseline capped at 64 stripes, takes a 16-run decision at 849 stripes from
    728 CPU-s to 11, with the same 16 runs picked.
  - Replays: qLogNEI seed 0 reruns bit for bit on both labs at the final code, as do the conventional sweeps and
    Sobol at earlier commits.
- **Decided (working):**
  - qNIPV picks runs by exact greedy integrated-variance reduction (BoTorch's `qNegIntegratedPosteriorVariance`
    gave the same picks at about 10 times the cost; it stays as the validation arm `qnipv_botorch`, with a test).
  - The cost-aware arms charge cell minutes by default. Child 3's prices make an indentation cost about a cent
    against $8.74 of consumables a run, so dollars barely separate the fidelities; `mf_qnipv_usd` keeps the
    dollar version.
  - qNIPV-then-qLogNEI switches when the GP's mean posterior variance over 256 reference recipes falls to 10 % of
    the prior (or at 2,000 runs), and keeps one run in eight on qNIPV. There is no stopping rule.
  - The conventional lab: one factor at a time around BYU's hot-wall recipe, five levels and two replicates a
    week, the middle replicate indented. These are assumptions for Rob's group to confirm.
  - Campaign seed s plays on child 2's hidden landscape s, so 12 seeds are 12 landscapes.
- **Unsure / blocked:**
  - The conventional lab's sweep design (levels, replicates, factor order) is a guess.
  - The loop has no clock. Time, staffing and stations come from child 1's facility in child 5's bench; these
    comparisons are at equal runs.
  - Child 2's files stay on `claude/twin-truth` until the twin branches merge, so the `truth2` runs and one test
    need that branch on `PYTHONPATH`.
- **Next:**
  - child 5's 1-, 2- and 5-year and decade rows with the window and the tabulated posterior;
  - the modulus error as a metric;
  - merging child 2's files into `twin/`;
  - Rob's group to confirm or correct the conventional lab's sweep design.
- **Time:** about 4.5 hours of a 6-hour budget, 22:38 to about 03:05 UTC. The two 12-seed grids took 1 h 49 min
  and 1 h 21 min of the runner's 4 vCPUs.
- **Checks:**
  - `twin/tests/test_policies.py`: 56 passed in 5 min on the idle runner, with child 2's branch on `PYTHONPATH`.
  - `check_all.py`: every check on this branch's files passes, `twin/out/policies` included. Three manifests of
    other runs on `claude/video-v3` fail as stale (`design/integrated/out`, `operations/out`,
    `proposal/strategy/out`); they are not this branch's to regenerate.
