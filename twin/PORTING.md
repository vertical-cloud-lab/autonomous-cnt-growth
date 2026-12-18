# Porting byu-vcl's twin to CNT growth

What came from byu-vcl's `vertical-lab/twin/` (branch `claude/twin-round6`) and what was left out, one section per
twin child. Each child writes its own section; keep all of them when branches merge.

## Policies and surrogates (child 4: `twin/policies.py`, `twin/surrogates.py`, `twin/policy_loop.py`)

**Ported, adapted to one growth run of three Fe stripes:**

| byu-vcl | Here | Change |
|---|---|---|
| `policies.Random` | `random` | a random recipe instead of a random alloy pushed through every step |
| `opt/policies2.Sobol` | `sobol` | the ten growth inputs; scramble from the design stream |
| `opt/policies2.Heuristic` | `heuristic` | reference recipes (BYU's hot-wall recipe, Oliver 2013's standard, a water-assisted recipe) instead of reference alloys; one or two inputs moved 0.1 to 0.3 of their range from one of the two best measured stripes |
| `policies.Tiered` | `tiered` | the screen is the kinetic model at an expert's starting parameters (the CNT stand-in for the open CALPHAD node), passing recipes it predicts grow a 50 µm forest; the proxy is a grower's rule of thumb (750 °C, Fe near 1.5 nm, water near 1:1000 of C₂H₄, some H₂, long growth) instead of a metallurgist's strength proxy; the next 256 are screened when the shortlist runs out, since there is no stopping rule |
| `policies.TieredMis` | `tiered_mis` | each rule-of-thumb weight off by a lognormal factor (σ 0.4, its own stream, seed 91,000 + seed) |
| `policies.CostAware`, `opt/policies2.GPBO` | `cost_aware` | expected improvement per instrument minute instead of per dollar (a placeholder until child 3's econ API), the same distance-penalized batch rule |
| `opt/policies3.GPBO3` (kriging believer for designs in flight) | every GP arm | runs proposed but not back are pending points in the acquisition (`Policy.inflight`) |
| `opt/policies2.make(..., seeding=...)` and `seeding.py` (DAL #275) | `make(..., seeding="cnt7")` | every arm starts from child 5's common seed designs when asked; otherwise each GP arm starts from the campaign run's seven Sobol recipes |

**Added for CNT growth:** qNIPV (exact greedy form, validated against BoTorch's `qNegIntegratedPosteriorVariance`),
qNIPV per cell minute, qLogNEI and UCB (BoTorch, sequential greedy over runs with each run's three stripes as one
q-batch), the physics-informed GP (kinetic-model mean, `surrogates.PIGP`), the hybrid kinetic model plus residual
MLP ensemble, the multi-fidelity arm that chooses per run between in-situ height only and height plus indentation
(two-output GP, exact integrated-variance reduction per minute), qNIPV-then-qLogNEI with a model-based switch rule,
the conventional manual lab (one factor at a time, a week planned at a time by a person), and the campaign run's
long-horizon sparse-GP arms (`simulation/campaign/engine.py`) behind the same interface.

**Left out, and why:**

- *BOFN, pKGFN, BOFN-SAAS and BOFN-blend* (`opt/policies2.BOFN`, `opt/net3.py`, `opt/net6.py`): byu-vcl's chain has
  several purchased steps per alloy (powder, print, PIP, tensile, immersion), so a function network with partial
  evaluation pays off there. A CNT run has one step whose readings come together (height during growth, then
  indentation at line), so the network collapses to two nodes; the multi-fidelity arm's choice between growing only
  and growing plus indenting is that partial evaluation.
- *SAASBO and SAAS-MAP* (`opt/saas6.py`): ten inputs, not 23; BoTorch's dimension-scaled priors are enough here.
  Worth adding if child 2's truth makes several inputs irrelevant.
- *The tiered funnel's Thermo-Calc variants and scale-up arms* (`TieredTC`, `CostAwareTC`, `CostAwareScaleUp`):
  there is no paid simulator node and no gas-atomized scale-up step in CNT growth.
- *The tiered funnel's two ablations* (`TieredScreenOnly`, `TieredProxyOnly`): easy to add if `tiered` turns out
  strong; left out to keep the grid small.
- *The LLM "think" policies* (`opt/think6.py`, `think6_cost.py`): out of scope for this child.
- *Powder reuse, process-setting carry-over and the downstream-step bookkeeping* (`Base.advance`): no counterpart;
  the facility (child 1) owns what happens to a coupon after growth.

## Comparison and presentation (child 6: `twin/report/`)

**Ported, with the rules kept:**

| byu-vcl | Here | What changed |
|---|---|---|
| `like6.py`: days to each target as Kaplan-Meier medians, right-censored at the horizon | `report/stats.py` `km_median`, `km_curve` | Nothing. Targets are heights instead of alloy properties. |
| `like6.py` and `accel.py` (the acceleration factor of self-driving-lab benchmarking): the conventional-over-automated factor, a 95 % paired bootstrap, nearest-rank quantiles, a bound when fewer than half the seeds got there, "who got there first" | `report/stats.py` `factor`, `fmt_factor` | Refuses fewer than 12 seeds per arm (the twin standard). |
| `like3b.py`, `like6.py`: like with like, the same policy in both labs | `report/compare.py` `LIKE`, `POLICY` | Two labs, each with an optimizer and with one-factor-at-a-time sweeps (four arms), and a fifth: the furnace with water set by a bubbler. On the twin, the hand-run lab run by the cell's sparse-GP policy (DEC-688); the cell with child 4's sweeps waits on a fix. |
| `tables6.py` | `compare.tables_md`, written to `report/out/tables.md` | Four sections: throughput, dataset quality, time to the optimum, cost. |
| `figures5.py`: `twin5_four_ways`, `twin5_money` | `report/figures.py`: `time_to_optimum`, `like_with_like`, `cost_by_category`, `labor` | Doumont rules: the title is the message, computed from the numbers; direct labels; one emphasis color; a SIMULATED tag. Each figure is checked for overlapping or clipped text before it is saved. |
| Round 5 notes, "where the automated lab doesn't win" | `report/README.md`, same heading | Same rule: say it plainly. |
| Round 6 notes: money by category, never mixed; per-unit cost with and without capital | `compare.costs`, `figures.fig_costs` | Priced by child 3's `econ.annual`. Labor is reported as GRA-equivalents and undergraduate hours. |
| `video/`: the campaign replay (`figs_anim.py`'s live plot panel, `compose.py`'s encode) | `report/animate.py` | One slice of the response surface fills in, autonomous and conventional side by side, with two still renders from the CAD. |

**Left out, and why:**

- *The alloy targets* (`T1`, `T2` in `bench6.py`). The CNT targets are within 5, 2 and 1 % of the
  true maximum height. The second set is the same percentages of the tallest forest a hot-wall furnace can grow,
  because the conventional lab cannot reach the first set at all.
- *`twin5_decisions.png`* (when people decided). The stand-in campaigns have decision windows but no model of
  people's time. Child 1's facility engine has one, and the twin's rows carry people's hours by task, but they reach
  the report through child 3's labor cost (`labor.png`); a timeline of decisions needs the event log, which the rows
  leave out (`record_events` off). `twin5_idle.png` (idle instrument hours) is ported as `report/figures.py`
  `fig_hours` (`hours.png`): the hours by child 1's facility states, grouped in `compare.STATE_GROUP`.
- *`cloud.py`* (selling the automated lab's idle hours to outside users). Not part of this comparison. It could
  become a broader-impacts number once the facility engine reports idle hours.
- *`trace.py`* (a per-run event trace). Child 1's event records and child 5's rows already hold the events; the
  report reads rows only.
- *The rest of `video/`: the bird's-eye render (`birdseye.py`), the function-network animation (`dag_anim.py`) and the
  chaptered composite.* One session has time for one animation. The
  side-by-side slice carries the message, and the CAD renders stand in for the bird's-eye view.
- *`market6.py`, the used-equipment table by station.* Child 3 applies the used-equipment rule
  (`twin/econ_out/used_trade.csv`); the report doesn't repeat it.
- *Round 6's crucibles, the HPC at scale and outside partners* (printing, HIP and testing houses). CNT growth has no
  scale-up step, no paid simulator and no mail-in steps. The one outside service, the conventional lab's shared
  nanoindenter, is priced by child 3.
