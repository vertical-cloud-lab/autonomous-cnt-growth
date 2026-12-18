# Porting byu-vcl's twin to CNT growth

What came from byu-vcl's `vertical-lab/twin/` (branch `claude/twin-round6`) and what was left out, one section per
twin child. Each child writes its own section; keep all of them when branches merge.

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

## Supply and economics (child 3: `twin/supply.py`, `twin/econ.py`, `twin/econ_campaign.py`, `twin/prices.csv`)

**Ported, with the structure kept:**

| byu-vcl | CNT twin | What changed |
|---|---|---|
| `supply.py` `Market`: a daily log-price index per commodity with drift, volatility and shocks that decay with a half-life, and separate random streams for the index and the lead times | `supply.Market`, `Scenario`, `SCENARIOS` (calm, historical, helium shortage, inflation) | One commodity index (helium, with a 0.6 pass-through to the cylinder price). Its shocks match the USGS Grade-A helium price series: +48 % from 2021 to 2022 in the historical scenario, +86 % from 2021 to 2023 in the shortage scenario. Everything else follows general inflation. The CNT lab buys gases, wafers and quartz, not alloy powders. |
| `supply.py` purchasing delay (`OFFICE_*`: median 3 days, a 30-day lapse 8 % of the time) and lognormal lead times | `Market.office_delay`, `Market.lead_time` | Gas skips the office (standing orders with Chemistry Stores); every other item waits for it |
| `round6c.py` reorder point: the 99th-percentile lead time x 1.5 x the daily use | `supply.reorder_rule` | The rule adds the cylinders on the manifold, a yearly set (filters, rings) and the Poisson 99th percentile for counted items. Use is spread over working days for the conventional lab. Orders are whole packs covering 14, 30 or 90 days. `econ.stock_report` replays it with 16 seeds over 5 years and finds no day short in either lab. |
| `round6c.py` used-equipment trade-off (`TRADE`: s/0.20 + d/15 >= 2, at most 30 days late; `P_DUD`, `RECOVERY` by condition) | `supply.TRADE`, `trade_ok`, `used_verdicts` | Same rule and constants. The candidates are this repo's `sourcing/used-candidates.csv` (PR 70), not byu-vcl's `market6.py` listings. The report adds each line's BOM quantity, flags options (quantity 0), and gives the expected saving in dollars. |
| `econ.py` `crf` (straight line, or an annuity at a discount rate) and equipment lives within BYU's 3-10 years | `econ.crf`, `LIFE`, `add_capital` | Capital comes from `bom/bom.csv` by module and budget scenario, with growth and in-situ modules multiplied by the number of cells |
| `econ.py` `PEOPLE` and `hourly`, `HANDS_ON` per step | `econ.hourly`, `ROLES`, `TASKS`, `SKILL_ROLE`, `CAT_TASK` | Rates come from BYU's published pages (stipend, tuition, student wages), BYU's federal rate agreement (fringe 48.5 % staff and 29.6 % faculty, F&A 51.5 %) and BLS OEWS for Provo. byu-vcl had assumed a 35 % staff fringe because it could not read the agreement, so that number may be worth carrying back. Hours come from the facility's own steps, split by role and task. |
| `econ.py` `annual_cost`, `equipment_table`, `station_hours_from_events` | `econ.build`, `Ledger`, `from_facility`, `ledger(records)` | Every cost goes in one of four categories that are never mixed (consumables, running, labor, capital), and every line keeps its price keys. Econ reads child 1's per-day ledger and its per-event records, and costs the same year within 0.01 % either way. |

**Added for the CNT lab:** every price in one file (`prices.csv`, with the page, the time read, and an estimate flag).
Planned maintenance and repairs are priced per task and per failure mode from the operations model (PR 70), with
filters, gaskets, rings, preheat tubes and calibrations itemized so they are not counted twice. There is a choice
of three coupon routes (BYU cleanroom, in-cell evaporator, bought), a conventional lab sized by its people or by an
output, the cost and day of a 1,000-forest dataset, `run_cost` for child 4's cost-aware policy, and
`econ_campaign.py` to cost child 1's engine over 16 seeds and 10 years.

**Left out, and why:**

- **The alloy powder charge bill and the commodity basket** (`charge_bill`, `COMMODITIES` from USGS elements): the CNT
  lab's consumables are gases, wafers, quartz and evaporation charges, and only helium has had real price swings
  (USGS: $210 to $390 per Mcf in 2021-2023).
- **`Stores` inside the campaign loop** (byu-vcl let a stock-out stop a station): child 1's facility already
  changes cylinders and restocks the hotel in its own processes. Econ replays stock separately with the reorder rule
  and found no shortages, so wiring a stock-out into the facility can wait until a scenario needs it.
- **Per-station allocation of shared costs and floor-area charges** (`station_info`, `floor_area`): there is one
  cell here (two in child 1's two-cell case, handled by multiplying the cell modules). BYU does not charge research
  space to grants, and the room's build-out is in the BOM's lab-layout module.
- **A service share of every item's price** (`SVC_A`, `SVC_LOW`, `SVC_ROBOT`): the operations model prices each
  maintenance task's parts and outside services, and the robots carry a published care plan (MiR Care, $4,499 a
  year; UR's is quote-only). The 8-15 % share from Lab Manager stays as a cross-check in `prices.csv`.
- **`load_private`** (byu-vcl read private quotes from an untracked file): this repo is public and holds no quotes.
  Every price here is from a public page or marked an estimate.
- **Productive hours** (`PRODUCTIVE_H`, 1,800 h a year): labor here is costed per hour of work. Graduate time is
  also converted to FTE-equivalents at the appointment's 1,040 h a year (20 h a week).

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
