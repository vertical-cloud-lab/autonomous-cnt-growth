# Porting byu-vcl's lab twin to the CNT instrument

The source is vertical-cloud-lab/byu-vcl, `vertical-lab/twin/` on branch `claude/twin-round6` (the alloy lab's twin
for DAL's science: byu-vcl PRs 394, 397, 400, 427 and 430 to 432), read 2026-12-12 at that branch's head. Each
sibling run on issue 72 adds its own section below for the modules it ported.

## Facility and campaign (twin child 1)

| byu-vcl | CNT twin | What changed |
|---|---|---|
| `facility.py`: `Station`, `Resource` and `Line` (bookings on a calendar, earliest fit, breakdowns from an MTBF and MTTR per station) | `twin/facility.py` (`Facility`, SimPy processes) | The CNT cell is one closed loop of robot transfers and station steps, so it runs as processes (as the operations model on PR 70 does) instead of bookings made when an action is bought. Breakdowns are the operations model's 19 fault modes (per transfer, per run, per hour hot, per calendar hour), with its response times, spares and lead times, instead of one MTBF per station |
| `facility.py`: `PROPOSED`, `VERTICAL`, `DAL256`, `PHYSICAL` station sets | `twin/campaign.py` `CASES` (`Config`) | Proposed cell, in-cell evaporator, SEM on, two cells, 24-pocket hotel, weeknights, staffed hours only, conventional lab, and the operations check |
| `facility.py`: `in_hours`, `next_open` (Mon to Fri or Mon to Sat, 8 to 17) | `twin/calendar.py` | BYU's staffed calendar with holidays generated from BYU's Holidays Policy for any year (the twin runs 5 to 10 years); it matches the operations table for 2027 to 2029 on 19 of 19 days |
| `facility.py`: helpers (`robot`, `operator`) booked with every step | `Facility.robot` (a SimPy `PriorityResource`) and the people model | The UR12e on its MiR250 is a resource with ping A's S1 to S4 times; people are counted, not limited, and answer calls with the operations model's response times (10 to 45 min in staffed hours, else the next morning's round) |
| `facility.py`: external services (Utah, Mines, NSL, Valimet, Ames, Plastometrex), `booking_days`, `turnaround_days`, `per_period` | the conventional lab's weekly nanoindenter session | Everything the autonomous cell needs is at line. Only the conventional lab books a shared instrument |
| round 5 `DECISIONS` and `Decide` (reviews, a weekly meeting, sign-off over $2,000) | `facility.py` `DECISIONS` | The staffed-morning review of the night's runs (operations H02), a weekly meeting, and sign-off for requests outside the person-approved envelope (REQ-104, REQ-920). The conventional lab chooses recipes at a 13:00 review |
| `campaign.py`: `Twin` with two campaigns on one lab and one market; the action network (`sim_*`, `powder`, `print`, `test`, `promote`, ...) | `twin/campaign.py` `run_one` | One campaign per lab. The CNT lab has one action, a growth run at a fidelity (`insitu`, `indent`, `indent_cyclic`, `sem`; `final` in the conventional lab), because each run grows and tests one coupon |
| `campaign.py`: round 3's asynchronous loop (decide when a station frees, a result lands or a day passes) | `Facility.ask` | The policy is asked when a result lands, the hotel is restocked, a cell would wait, and at each staffed round. A queue of about 2 requests a cell (8 with the evaporator) replaces round 4's WIP limit |
| `campaign.py`: `event_log`, `summary`, best-so-far curves | `Facility.events`, `Facility.ledger`, `Facility.summary`, `campaign.best_so_far`, `twin/records.py` | Plus per-day consumption ledgers (INTERFACES.md section 5) and child 3's per-event records |
| `seeding.py`, `repro.py` | child 5 (`twin/seeding.py`) | The engine uses the same stream ids in its own small `Streams` helper |

**CNT-specific, with no byu-vcl counterpart:**

- the sample hotel and its restocking rounds (8:30 and 16:30), coupon lots made in BYU's cleanroom (DEC-304) or
  coated per coupon in the in-cell evaporator, the request snapping to the nearest lot, and the film drawn once per
  lot or coupon and measured by ping F's ellipsometer;
- the growth cycle by step (run 5's S8 cycle with run 1's cool-down, scaled by the recipe's temperature and growth
  time), and each recipe's own gas use, so cylinder changes follow the recipes the policy picks;
- the ready day (triangular, 60 to 100 days), the operating policies of the operations model (unattended,
  weeknights, staffed hours only).

**Left out, and why:**

- *Two campaigns sharing one lab* (`_atom_share`, `isolated=True`, changeovers): the CNT instrument has one campaign.
  The engine can take a second policy later by tagging requests.
- *The market and the stores* (`supply.py`, reorder points, lead times): child 3's (`twin/supply.py`). The facility
  draws coupons and gas from its own stock with the operations model's rules and records every use; it does not yet
  wait on deliveries.
- *The spending plan* that gates actions by budget: no budget limits runs here; child 3 prices the ledger afterwards.
- *Passive multi-day steps and `release_early`* (30-day immersion, furnace fixtures): nothing in the CNT loop sits
  for days.
- *The HPC station, outside users (`cloud.py`), the instruments package, video and narration*: not needed for the
  facility; child 6 makes the animation.
- *Battery charging as a constraint*: the robot parks on its charger between runs (design/robotics/cell/README.md)
  and is busy about 8 % of the time, so docking (S4) is booked after each run but the engine doesn't track the
  battery. `twin/battery.py` replays the battery through a year of the robot's events instead. Its lowest charge is
  97.5 % with one cell and 86 % with two, never near a forced charge.

**Approximations to revisit:**

- With several cells, a shared fault (robot, software, interlock, power, gas panel) holds every cell but does not
  abort the other cells' runs in progress; per-cell parts (heater, thermocouples, flow controllers, pump, camera)
  fail per cell.
- Untested forests waiting for a repaired indenter move to a side rack at the hotel swap, as in the operations
  model, where they hold no pockets; the robot fetches them (one S3-length transfer each).
- The conventional lab takes child 3's `CONV` mid values (3 runs a workday, 60 min of hands-on time a run, half the
  forests indented at 0.75 h each on a shared instrument), so the twin has one conventional lab; the furnace's
  timing and the weekly indenter session are assumptions (facility.py `CONVENTIONAL`) until Rob's group's own
  numbers come in.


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


## Reproducibility, benchmarks and scale-out (child 5: `twin/seeding.py`, `twin/repro.py`, `twin/bench.py`, `twin/gpcheck.py`, `twin/sizing.py`, `twin/ci/`, `twin/orc/`)

**Ported:**

| byu-vcl | Here | Change |
|---|---|---|
| `vertical-lab/twin/seeding.py` | `twin/seeding.py` | the streams of INTERFACES section 6 (`np.random.default_rng([master, stream])`, ids 1 to 8); a seed record built once per row that refuses to reseed (no seed switches mid-replay); per-fit torch seeds drawn in order from the torch stream, each fit inside `torch.random.fork_rng`; DAL 275's common seed designs become `cnt7` (two baselines, three literature recipes, two IMSE picks) instead of alloys |
| `vertical-lab/twin/repro.py` | `twin/repro.py` | round 6's portable pin as the default (AVX2 kernels, MKL CBWR COMPATIBLE, one thread, `PYTHONHASHSEED=0`, applied by re-exec); the environment fingerprint and lock; a code-tree hash over `twin/` and `simulation/campaign/` code (outputs, docs, tests and tooling excluded, so committing rows or a plan doesn't change it); rows hashed over their stable fields; `row RUN_ID` reruns a row and compares it bit for bit |
| `bench6.py` | `twin/bench.py` | two engines: the campaign run's (`simulation/campaign/`, wrapped without editing it: fits in `fork_rng`, checkpoint times, a hash of every fit's hyperparameters, a jitter retry only when a factorization fails) and the twin's (child 1's facility, child 4's policies, child 2's truth with its oracle's true maxima, and one exact-GP scorer for every arm's dataset); rows are atomic JSON lines with seeds, environment, code, CPU seconds, peak memory and per-decision cost; experiments; plans packed longest first |
| `gpcheck6.py` | `twin/gpcheck.py` | the same acceptance rule (only `torch_blas` and `torch_math` may differ, every short GP campaign must match); probes of numpy, scipy, torch, a GP fit and the virtual lab |
| `vertical-lab/ci/twin_slices.py`, `.github/workflows/twin-slices.yml` | `twin/ci/` | standard library only; `check-tree`, `manifest` and an idempotent `fold`. The workflow is written to `twin/ci/twin-slices.yml` for Sterling to move to `.github/workflows/` (the App can't edit workflows) |
| `hpc/byu_rc/orc.sh` (its twin path), `twin_orc.py`, `twin_slices.sbatch` | `twin/orc/` | CLAUDE.md's layout (a session folder `~/cnt_hpc/runs/<thread>-<run id>` with its own worktree, one worktree per job), `PROVENANCE.json` per job, `MANIFEST.csv`, a scrub of home paths, the username, the numeric user id and host names, then pack, fetch and fold over the open connection |

**Left out, and why:**

- *Checkpoints inside a row and resuming from them:* a twin row is seconds to an hour at one year, and atomic rows
  with an idempotent fold keep the bookkeeping simple: a job that hits its limit is submitted again and only its
  unfinished rows rerun. Worth adding if the decade rows of the exact-GP arms are kept (`twin/out/bench/sizing.md`).
- *Per-row event logs:* rows carry the per-decision cost curve and every seed; child 1's `twin/records.py` writes
  the event logs when a case asks for them.
- *The pin comparison rounds (AVX-512 against AVX2, rounds 2 to 5) and their tables:* only round 6's conclusion,
  the portable pin, is kept; the other pins stay selectable (`TWIN_PIN`).
- *The alloy rounds' experiments and CALPHAD seeding:* no counterpart in CNT growth; the literature recipes and
  IMSE picks of `cnt7` take the place of DAL 275's Thermo-Calc candidates.
- *The GPU job of byu-vcl's ORC path:* no arm here benefits (small dense algebra, one thread a row, and the
  bit-for-bit replay holds under the CPU pin); see `twin/sizing.py`.

## Truth models (twin child 2: `twin/truth.py`, `truth_growth.py`, `truth_mech.py`, `physics.py`, `noise.py`, `oracle.py`)

| byu-vcl | CNT twin | What changed |
|---|---|---|
| `truth_al.py` `AlTruth`, `truth_cu.py` `CuTruth`: closed forms from powder to tensile bar, plus what the simulators cannot see (nucleants, the open database's errors, a seed-fixed random field over composition) | `twin/truth_growth.py` `GrowthTruth` and `twin/truth_mech.py` `MechTruth`, behind `twin/truth.py` `Truth` (INTERFACES v0.2) | One process instead of a chain: growth kinetics give height, termination, density, alignment and diameter, and the property truth turns those into modulus, buckling stress, recovery and cyclic retention. The constants are fitted to Run 10's literature datasets (27 fitted, `twin/out/truth/calibration.md`) instead of set by hand against reference alloys. The `RandomField` port is kept (vectorized) |
| the open database's errors (`thermo.py` "open" against "truth") | per-reactor offsets on rate and lifetime, and the cell's own random field, seasoning and coupon temperature map | There is no CVD growth database a policy could query. The policies' cheap model is child 4's kinetic model at an expert's starting constants (its `tiered` screen), which misses the hidden effects the same way |
| `physics.py`: atomizer (Lang), Rosenthal melt pools, material properties | `twin/physics.py` | Growth integrals (incomplete gamma), gas fractions and residence, preheat conversion, tube geometry, foam scaling, waviness, M3 indentation and the Pasternak flat punch |
| test noise inside each truth (tensile, hardness, corrosion) | `twin/noise.py` | Heteroscedastic noise per output and fidelity: in-situ camera, final optical, weighing, flat punch (with the inversion's error), recovery, cyclic block and SEM. Run-to-run scatter is sized to Oliver 2013's repeats |
| `oracle.py`: true utilities of reference alloys, the best designs a large search finds, how well the cheap screens rank designs | `twin/oracle.py` | Dense search per truth seed (16 seeds) for height and a stated performance target, thresholds for the time-to-within-1, 2 and 5 % metric, reference recipes (BYU's baseline, Oliver 2013's standard), and the screen's rank correlation |
| `test_twin.py`: the campaigns keep their own truths, runs reproduce | `twin/tests/test_truth.py` | Plus: INTERFACES fields per fidelity, plain-data observations, a policy deciding with the truth booby-trapped, a static scan of policy modules for truth imports and `recipe_actual`, no film re-draw, untouched global RNGs |

**Left out, and why:**

- Atomization, melt pools, lack of fusion, keyholing and hot cracking: no counterpart in CVD growth.
- byu-vcl's simulation actions a policy can buy (`sim_open`, `sim_tc`): not built. The cell's workflow has no cheap
  growth simulator to call per recipe, so the kinetic model enters as a policy's prior (child 4) instead. A
  purchasable simulation step could be added if one is wanted.
- `spaces.py` (composition rules, encode and decode): replaced by the 10-input recipe box, identical to the campaign
  run's `virtual_lab.DIMS`.
- Reference alloy tables: replaced by reference recipes in `twin/out/truth/oracle.json`.
- Not modeled in the truth: carbon infiltration after growth (a later stage of the instrument), catalyst annealing
  time and pretreatment, pressure (the cell runs at 1 atm), gases beyond C₂H₄, H₂, He, Ar and water, and the
  temperature gradient within a stripe (one offset per stripe from ping J's map; the within-stripe spread is read but
  unused).
- Film scatter and hardware faults: the facility's (INTERFACES section 2), so the truth adds neither.
