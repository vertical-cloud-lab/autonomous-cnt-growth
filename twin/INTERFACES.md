**Version: twin-interfaces v0.2 (2026-12-12, twin child 1).** Siblings pin to a version: write
`INTERFACES = "0.2"` in your module and check it against `twin.INTERFACES_VERSION`. A change that breaks a
caller bumps the minor version and gets a line in the change log at the end. Fields can be added without a
bump; callers must ignore fields they don't know. v0.2 is what `twin/facility.py` emits and calls at the
commit that carries it; the change log lists what moved from v0.1.

# Twin interfaces: what the facility, truth, policy and economics modules promise each other

The CNT twin is a discrete-event lab (`twin/facility.py`, `twin/campaign.py`, child 1) that asks a
**policy** (child 4) for recipes, grows them on the facility's stations, asks a **truth** (child 2) what
each run would show, and writes **event** and **consumption** records that the **economics** (child 3)
turns into dollars and hours. Everything is seeded from one master seed (the seed record, section 6).
Port notes (what came from byu-vcl's `vertical-lab/twin/` and what was left out) are in
[`PORTING.md`](PORTING.md); stand-ins for the truth and the policy are in [`stubs.py`](stubs.py).

Units everywhere: time in **hours** from day 0 at 00:00 (local time, no daylight saving), gas in **standard
liters (sL, 0 °C and 1 atm)**, energy in **kWh**, money only in child 3's module. Day 0 is a Monday; its date
is a parameter (`Config.start_date`, default 2028-01-03), so BYU's holiday calendar applies
(`twin/calendar.py`).

## 1. The recipe space

A recipe is the 10 inputs of the campaign run's virtual lab
([`simulation/campaign/virtual_lab.py`](../simulation/campaign/virtual_lab.py), `DIMS`), as a `dict` keyed
by name or a `numpy` row in this order. `twin.recipe` re-exports `DIMS`, `NAMES`, `to_unit`, `from_unit`,
`gas` and `stripes` from there, so the campaign run's code plugs in unchanged.

| # | Name | Meaning | Unit | Low | High | Scale |
|---|---|---|---|---|---|---|
| 0 | `T_s` | substrate (coupon) temperature set point | °C | 650 | 850 | lin |
| 1 | `Fe` | Fe thickness of the middle stripe | nm | 0.3 | 6.0 | log |
| 2 | `AlOx` | Al₂O₃ thickness | nm | 3 | 40 | log |
| 3 | `x_C2H4` | C₂H₄ mole fraction | - | 0.02 | 0.70 | log |
| 4 | `s_H2` | H₂ share of the rest, H₂ at most 60 % | - | 0 | 1 | lin |
| 5 | `f_He` | He share of the inert balance (rest Ar) | - | 0 | 1 | lin |
| 6 | `water` | water in the feed | ppm | 1 | 1000 | log |
| 7 | `Q` | total flow | sccm | 200 | 2000 | log |
| 8 | `T_p` | preheat set point (25 = off) | °C | 25 | 1000 | lin |
| 9 | `t_g` | growth time (carbon gas on) | min | 1 | 45 | log |

Gas fractions follow `virtual_lab.gas()`: C₂H₄ = `x_C2H4`; H₂ = `s_H2` × min(0.6, 1 − `x_C2H4`); inert =
1 − C₂H₄ − H₂; He = `f_He` × inert; Ar = the rest. A coupon carries **three Fe stripes** at `Fe`/1.5,
`Fe` and `Fe`·1.5 (DEC-201; `virtual_lab.stripes()`). Policies work in the unit cube (`to_unit`); the
facility and the truth take physical values.

**Where the catalyst comes from matters.** `Fe` and `AlOx` are set when the coupon is made, not when it
grows:

- `coupon_route="cleanroom"` (DEC-304, the base case): people make **lots** of 48 coupons with one
  (Fe, Al₂O₃) each, on Tuesdays and Thursdays. A request's Fe and Al₂O₃ **snap to the nearest lot in the
  hotel** (log distance) when its run starts (`Result.snapped`). A policy may choose the next lots by
  implementing `policy.catalyst_lots(history, budget, rng) -> [(Fe_nm, AlOx_nm), ...]`; otherwise the
  facility makes the most-requested film that no lot in stock is close to.
- `coupon_route="evaporator"` (design/substrate, agent-proposed): the in-cell evaporator coats each
  coupon to its request in batches of up to 7 (71 min), so requests are committed about 1.5 to 2 h
  before they grow.

Either way the facility draws the **deposited film** (Fe 4 %, Al₂O₃ 5 % log scatter; one draw per lot or
per coupon) and, with the at-line metrology station, measures it (about 0.01 nm Fe).

## 2. The truth call (child 2)

```python
obs = truth.sample(recipe_actual, rng, fidelity="indent") -> dict   # INTERFACES 0.2
truth.expected(recipe) -> dict          # noise-free targets, for scoring only (never shown to a policy)
truth.fault_prob(recipe) -> float       # optional: chance a recipe itself spoils the run (e.g. tar), default 0
```

`recipe_actual` is the run as grown: the facility has already put the **deposited** Fe and Al₂O₃ in it, so
the truth **must not add film-thickness scatter again** (the stub sets `virtual_lab` NOISE `dFe = dAl = 0`).
Everything else (temperature, water and flow scatter, run-to-run and stripe-to-stripe scatter,
measurement noise) stays in the truth. Faults from the hardware are the facility's (operations
`failure_modes.csv`), so the truth must not drop runs on its own (stub: `p_fault = 0`); recipe-caused
failures go through `fault_prob`. `rng` is the facility's `truth` stream; draw all noise from it and from
nothing else. The observation is a `dict`; every field below is present, `NaN` where not measured:

| Field | Shape | Unit | Measured at fidelity | Meaning |
|---|---|---|---|---|
| `ok` | bool | - | all | False if the run was lost (then only `ok` is reliable) |
| `t_read_min` | (4,) | min | all | in-situ reading times, 25, 50, 75 and 100 % of `t_g` |
| `H_um` | (3, 4) | µm | all (`final`: last column only) | height of each stripe at each reading (camera) |
| `terminated` | (3,) bool | - | in situ | growth had stopped before `t_g` |
| `t_term_min` | (3,) | min | in situ | estimated stop time; NaN if still growing |
| `rho_g_cm3` | scalar | g/cm³ | indent and up | coupon-average density (weighed at the indenter) |
| `E_MPa` | (3,) | MPa | indent and up | flat-punch modulus (NaN on stripes under 20 µm) |
| `R_recovery` | (3,) | - | indent and up | height recovery after the punch, 0 to 1 |
| `cyc_retention` | (3,) | - | indent_cyclic, sem | modulus after the cyclic block over the first cycle's |
| `S_align` | (3,) | - | sem | Hermans orientation parameter |
| `d_o_nm` | (3,) | nm | sem | outer tube diameter |
| `sigma` | dict field → array | as the field | all | 1σ noise of each measured field, per observation (heteroscedastic) |

`truth.expected(recipe)` returns the noise-free `logH`, `H`, `logrho`, `logE`, `R`, `S`, `d_o` (as
`virtual_lab.Truth.targets`); child 2 adds `cyc_retention`. The oracle (`twin/oracle.py`, child 2) owns the
true maxima and the hidden-truth check; the facility never calls it.

## 3. Fidelity and the policy call (child 4)

| Fidelity | After growth | Adds | Station time (facility.py `STATIONS`) |
|---|---|---|---|
| `insitu` | carrier straight to the hotel | heights and termination only | none |
| `indent` | at-line indenter (DEC-524): weigh, punch and recovery on 3 stripes | density, modulus, recovery | 15 min |
| `indent_cyclic` | indenter with the cyclic block (POC-501: 100 cycles at 1 Hz) | cyclic retention | 15 + 6 min |
| `sem` | indenter with the cyclic block, then the benchtop SEM (`Config.sem=True` only) | diameter, alignment | + 10 min SEM |
| `final` | conventional lab only: ex-situ final height (cross section or side view), no curve | | person 20 min, core SEM 0.25 h |

In the conventional lab `indent` means the weekly session on a shared nanoindenter (0.75 h of instrument time and
60 min of a person a forest, after the height); the conventional numbers follow child 3's `CONV` mid values.

```python
batch = policy.propose(history, budget, rng) -> list[dict]
policy.observe(result)                                   # optional: each result as it lands
policy.catalyst_lots(history, budget, rng)               # optional: cleanroom lots (section 1)
```

- `history`: the facility's own list of every finished `Result`, in landing order. **Read it, don't
  change it** (it is passed by reference, for speed over 50,000 runs). A `Result` is
  `dict(run_id, request, recipe_nominal, recipe_actual, snapped, film_measured, obs, t_start_h,
  t_result_h, cell, fidelity, gas_sL)`; a run lost to a fault has `obs = {"ok": False}` and a `fault` id.
  `film_measured` is `dict(Fe_nm, AlOx_nm, sigma)` from the metrology station, or `None`. A policy may use
  `recipe_nominal` and `film_measured`, never `recipe_actual` (that is the truth's input).
- `budget`: `dict(n, t_now_h, horizon_h, runs_done, runs_inflight, fidelities, approved_box,
  coupon_route, catalyst_lots, ready_h, staffed_now, interfaces)`. `n` is how many requests the facility
  takes now (at most `n` are used). `fidelities` lists what this facility can do. `catalyst_lots` (cleanroom
  route) lists `dict(lot, Fe, AlOx, n_hotel, n_cabinet)` of the coupons in the hotel. `open_requests` (added
  2026-12-25, no version bump: an added field) lists the `req_id` of every request the facility accepted and has
  not reported back (queued, held for a sign-off, being coated, growing or waiting for a test).
- `rng`: the policy's own `numpy.random.Generator` (the `policy` stream). Torch fits take
  `seed = streams.fit_seed()` inside `torch.random.fork_rng()` with `torch.manual_seed(seed)` (section 6).
- A request is `dict(recipe=<10 physical values>, fidelity=<str>, tag=<str, optional>, req_id=<str, optional>)`.
  The facility keeps the request dict in the run's `Result` (`request`), so a policy that sets `req_id` hears back
  on each request by id: a result (a fault included), or its absence from `budget["open_requests"]` (issue 72,
  2026-12-25: `twin/policies.py` clears its pending runs this way). Values outside the
  box are clipped. A fidelity the facility doesn't offer becomes the nearest it does: `insitu` (grow only) is
  `final` in the conventional lab and `final` is `insitu` in the autonomous one; anything else becomes `indent`.

The facility asks when a result lands, when the hotel is restocked, when a cell would otherwise wait, and
at every staffed round; it keeps about `queue_target` requests queued (2 per cell; 8 with the evaporator).
A policy may return fewer than `n`, or none (then it is asked again when something changes, or after a
day). There is no stopping rule: the facility keeps asking until the horizon.

## 4. Facility events (child 1 writes, children 3, 5 and 6 read)

With `Config(record_events=True)`, `Facility.events` holds one `dict` per booking:

| Field | Type | Meaning |
|---|---|---|
| `t0_h`, `t1_h` | float | start and end (hours from day 0) |
| `station` | str | `growth`, `indenter`, `metrology`, `evaporator`, `sem`, `robot`, `person`, `gas` (cylinder changes), `cleanroom` or `bench` (coupon batches), `furnace` (conventional) |
| `unit` | int | which unit of the station (growth cell number) |
| `what` | str | `run` (one summary record a run, carrying its gas, energy and coupon; `fault` set if it was lost), `fault`, `make_coupons`, `cylinder_change`, `purge`, `heat`, `reduce`, `grow`, `cool`, `indent`, `indent+cyclic`, `measure_film`, `evaporate`, `image`, `transfer_S1`, `transfer_S2`, `transfer_S3`, `transfer_S4`, `transfer_to_hotel`, `fetch_for_test`, `evaporator_load`, `evaporator_unload`, `selftest`, `leaktest`, `maintain`, `signoff`, or a person's task |
| `run_id` | int or None | the run it served |
| `person` | dict or None | `dict(skill, task, minutes)`; `task` is a category of section 5 |
| `wait_h` | float | time it waited (decision windows) |
| `fault` | str or None | fault mode (`F01`..`F19`, `R00` for a recipe fault) or maintenance id (`MT-xx`) |
| `use` | dict or None | consumption (section 5) |

Busy hours by station and day are always kept (`Facility.ledger.busy`), events or not; summary records (`run`, `fault`, `make_coupons`, `cylinder_change`) don't count as busy time. `twin/records.py` turns the events into child 3's per-event records (twin/ECON.md on `claude/twin-econ`): `econ_records(facility)`; samples are in `twin/out/records/`. **Decision windows**
(ported from byu-vcl round 5's `DECISIONS`): the staffed-morning review (operations H02: 8:30, 30 min),
a weekly meeting (Friday 13:00, nominal) and the sign-off of requests outside `Config.approved_box` at the
next review at least 2 h after they were proposed. The conventional lab picks its recipes at a 13:00
review on working days.

## 5. Economics hooks: consumption (child 3 reads)

Every consuming step adds to `Facility.ledger` (per-day sums; `ledger.to_dict(t0_h, t1_h)` totals a window;
`summary()["windows"]["1y"]["use"]` gives years 1, 2, 5 and 10). Keys are flat, `group.item`:

| Key | Unit | Added by |
|---|---|---|
| `gas_sL.Ar`, `gas_sL.H2`, `gas_sL.C2H4`, `gas_sL.He` | sL | each run (recipe flows in the growth step; operations' flows for purge, heat, reduce, cool, viewport purge) |
| `cylinders.argon`, `.hydrogen`, `.ethylene`, `.helium` | cylinders | each change (the people's morning check or an empty cylinder) |
| `coupons.made_cleanroom`, `coupons.made_evaporator`, `coupons.made_evaporator_witness` | coupons used | each run; the witness per evaporator batch |
| `coupons_produced.cleanroom`, `coupons_produced.bare` | coupons made | each coupon batch |
| `wafers` | wafers | each coupon batch (4 per batch) |
| `cleanroom_evaporator_h` | h | each cleanroom batch (3 h of BYU's evaporator) |
| `target_nm.Fe`, `target_nm.Al2O3` | nm × coupons deposited | each evaporator batch |
| `qcm_crystal`, `indenter_tip`, `carrier` | uses | evaporator batches, indentations, runs (wear rates are child 3's) |
| `energy_kWh` | kWh | runs (1.2 kW running, operations), self-tests, the indenter, SEM and evaporator (ASSUMPTION rates) |
| `robot_min` | min | every transfer and docking |
| `person_min.stock`, `.load`, `.maintain`, `.repair`, `.review`, `.decide`, `.handson`, `.prep` | min | every human step (restock, carrier prep, maintenance, repairs, reviews and meetings, conventional hands-on steps, coupon making) |
| `parts.<F or MT id>` | count | each repair that needs a part and each planned maintenance task |
| `core_indenter_h` | h | conventional lab: the shared nanoindenter's session time |
| `core_sem_h` | h | conventional lab: the core facility's SEM for ex-situ heights (0.25 h a forest) |

Person-minutes also come split by skill in `summary()["person_h_skill"]` (operator, cleanroom operator,
trained gas operator, technician, researcher, PI), matching `operations/data/labor_rates.csv`. Capital is not
in the ledger; child 3 amortizes it separately.

## 6. The seed record

One master seed per replicate. Every random stream is a `numpy.random.Generator` built once, at the
start, as `np.random.default_rng([master, STREAM[name], *sub])`, and never re-seeded during a run (no seed
switches mid-replay). The ids are fixed; `twin/seeding.py` is child 5's module (its `SeedRecord`, per-fit torch seeds with `SeedRecord.fit()`, and the common seed designs), and the engine's own `Streams` (`twin/facility.py`) use the same ids:

| Stream | id | Used for |
|---|---|---|
| `facility` | 1 | cycle-time spread, response times, part lead times, film draws (sub 7: lots, sub 8: evaporator) |
| `failures` | 2 | one sub-stream per fault mode and cell (sub 100 × (cell + 1) + mode index), maintenance phases (sub 900 +) |
| `readiness` | 3 | the ready day |
| `truth` | 4 | every observation |
| `policy` | 5 | the policy's own choices |
| `supply` | 6 | lead times and prices (child 3) |
| `torch` | 7 | per-fit torch seeds, drawn in order (`SeedRecord.fit()` in child 5's `twin/seeding.py`) |
| `design` | 8 | Sobol scrambles and candidate sets a policy draws (child 5) |

`twin.campaign.seed_record(master)` is written into every engine result: `dict(master, streams, numpy, simpy,
python, commit, interfaces, rule)`. Compared arms share master seeds (common random numbers), so the ready
day and the failure-mode streams are the same for every policy, as in byu-vcl's twin.

## 7. Standards every module keeps (the lab's twin standards)

- At least 12 seeds per arm, ideally 16.
- A 5-year horizon reported at 1, 2 and 5 years; a 10-year run for the time to within 1, 2 and 5 % of
  the true maximum. No stopping rule. Heteroscedastic noise.
- The facility is ready on day `R`, drawn once per replicate from a triangular distribution on
  [60, 100] days with mode 80 (the `readiness` stream). No run starts before `R`.
- Human steps happen in staffed hours (8 am to 5 pm, Monday to Friday, minus BYU holidays from
  `twin/calendar.py`) and in their decision windows.
- Used equipment is bought only if at least 20 % cheaper and at least 15 days sooner than new (child 3).
- Stock follows a reorder-point rule: reorder when stock on hand plus on order falls below the expected
  use over the lead time plus a safety stock (child 3; the facility's ledger gives the use).

## Change log

- v0.2, additive (2026-12-12 23:15 UTC, child 1): ledger key `core_sem_h`; the conventional lab takes child 3's
  `CONV` mid values (3 runs a workday, half the forests tested by the stub policy); a grow-only request maps between
  `insitu` and `final` instead of becoming `indent`. Nothing renamed or removed, so pins to 0.2 stand.
- v0.2 (2026-12-12, child 1, with the engine): the truth gets the **actual** recipe with the film already
  drawn, and must not add film scatter or drop runs itself; the catalyst routes (lots that snap, or the
  evaporator); `Result` fields; `budget` fields; `history` passed by reference; `catalyst_lots`;
  fidelity `final` and corrected station times (`indent_cyclic` is +6 min, not +30); ledger key names as
  emitted (`coupons_produced.*`, `cylinders.*`, `cleanroom_evaporator_h`, `core_indenter_h`; `N2_purge`,
  `o_ring`, `filter` and `quartz_tube` come through `parts.MT-xx` from planned maintenance instead).
- v0.1 (2026-12-12): first version, child 1.
