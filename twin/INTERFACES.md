**Version: twin-interfaces v0.1 (2026-12-12, twin child 1).** Siblings pin to a version: write
`INTERFACES = "0.1"` in your module and check it against `twin.INTERFACES_VERSION`. A change that breaks a
caller bumps the minor version (0.2, ...) and gets a line in the change log at the end. Fields can be added
without a bump; callers must ignore fields they don't know.

# Twin interfaces: what the facility, truth, policy and economics modules promise each other

The CNT twin is a discrete-event lab (`twin/facility.py`, `twin/campaign.py`, child 1) that asks a
**policy** (child 4) for recipes, grows them on the facility's stations, asks a **truth** (child 2) what
each run would show, and writes **event** and **consumption** records that the **economics** (child 3)
turns into dollars and hours. Everything is seeded from one master seed (the seed record, section 6).
Port notes (what came from byu-vcl's `vertical-lab/twin/` and what was left out) are in
[`PORTING.md`](PORTING.md).

Units everywhere: time in **hours** from day 0 at 00:00 (local time, no daylight saving), lengths in the
unit named in the field, gas volumes in **standard liters (sL, 0 °C and 1 atm)**, energy in **kWh**,
money only in child 3's module. Day 0 is a Monday; its date is a parameter (`start_date`, default
2028-01-03) so BYU's holiday calendar can be applied.

## 1. The recipe space

A recipe is the 10 inputs of the campaign run's virtual lab
([`simulation/campaign/virtual_lab.py`](../simulation/campaign/virtual_lab.py), `DIMS`), in this order,
as a `dict` keyed by name or a `numpy` row in this order. `twin.recipe` re-exports `DIMS`, `NAMES`,
`to_unit`, `from_unit` and `gas` from there, so the campaign run's code plugs in unchanged.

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
1 − C₂H₄ − H₂; He = `f_He` × inert; Ar = the rest. A coupon carries **three Fe stripes** at
`Fe`/w, `Fe` and `Fe`·w with w = 1.5 (DEC-201; `virtual_lab.stripes()`), so one run gives three
related observations. Policies work in the unit cube (`to_unit`); the facility and the truth take
physical values.

## 2. The truth call (child 2)

```python
obs = truth.sample(recipe, rng, fidelity="indent", stripes=None) -> Observation
truth.expected(recipe) -> dict          # noise-free targets, for scoring only (never shown to a policy)
truth.fault_prob(recipe) -> float       # chance this run is lost (default: virtual_lab NOISE["p_fault"])
```

`recipe` is one physical recipe (10 values). `rng` is a `numpy.random.Generator` the facility owns (the
`truth` stream, section 6); the truth draws all its noise from it and from nothing else. `fidelity` says
which measurements the run gets (section 3). `Observation` is a `dict` (a dataclass is fine if it has
`to_dict()`); every field below is present, `NaN` where not measured:

| Field | Shape | Unit | Measured at fidelity | Meaning |
|---|---|---|---|---|
| `ok` | scalar bool | - | all | False if the run was lost to a fault (then every field is NaN) |
| `t_read_min` | (4,) | min | all | in-situ reading times, 25, 50, 75 and 100 % of `t_g` |
| `H_um` | (3, 4) | µm | all | in-situ height of each stripe at each reading (camera) |
| `terminated` | (3,) bool | - | all | growth had stopped before `t_g` (seen from the in-situ curve) |
| `t_term_min` | (3,) | min | all | estimated termination time; NaN if still growing |
| `rho_g_cm3` | scalar | g/cm³ | indent, sem | coupon-average density (mass-weighted over the stripes) |
| `S_align` | (3,) | - | sem | Hermans orientation parameter |
| `d_o_nm` | (3,) | nm | sem | outer tube diameter |
| `E_MPa` | (3,) | MPa | indent, sem | flat-punch indentation modulus (NaN on stripes under 20 µm) |
| `R_recovery` | (3,) | - | indent, sem | height recovery after the punch, 0 to 1 |
| `cyc_retention` | (3,) | - | indent with `cyclic`, sem | modulus after N cycles over the first cycle's |
| `sigma` | dict field → array | same as field | all | per-observation 1σ noise for each measured field (heteroscedastic) |

`truth.expected(recipe)` returns the noise-free versions keyed `logH`, `H`, `logrho`, `logE`, `R`, `S`,
`d_o` (as `virtual_lab.Truth.targets`) plus `cyc_retention`. The oracle (`twin/oracle.py`, child 2) owns
the true maxima and the "hidden-truth" check; the facility never calls it.

## 3. Fidelity and the policy call (child 4)

| Fidelity | Stations after growth | Gives | Cost driver |
|---|---|---|---|
| `insitu` | none: carrier goes to the archive pocket | heights and termination | cell time only |
| `indent` | at-line indenter (DEC-524), punch + recovery | + modulus, recovery, density | + about 15 min of indenter, a tip use |
| `indent_cyclic` | indenter, punch + cyclic block | + cyclic retention | + about 30 min more |
| `sem` | indenter, then benchtop SEM (if the facility has one) | + diameter, alignment | + SEM time |

```python
batch = policy.propose(history, budget, rng) -> list[Request]
policy.observe(result)            # optional: told about each finished run as it lands
```

- `history`: `list[Result]`, every finished run of this campaign in the order results landed. A `Result` is
  `dict(run_id, request, obs, t_start_h, t_result_h)`. The policy sees observations, never the truth.
- `budget`: `dict(n=..., t_now_h=..., horizon_h=..., runs_done=..., runs_inflight=..., fidelities=[...],
  station_free_h={station: hours until free}, approved_box=(lo, hi) or None)`. `n` is how many requests the
  facility will take now (the hotel's free fresh pockets; at most `n` are used). `fidelities` lists what
  this facility can do (no `sem` without the SEM). `approved_box` is the operating envelope a person has
  approved (REQ-104, REQ-920); a request outside it waits for the next decision window (section 4).
- `rng`: the policy's own `numpy.random.Generator` (the `policy` stream). Torch fits seed from it with a
  per-fit `torch.random.fork_rng()` and `torch.manual_seed(seed_record.fit_seed(i))` (section 6).
- `Request`: `dict(recipe=<10 physical values>, fidelity=<str>, tag=<str, optional>, priority=<float, optional>)`.

A policy may return fewer than `n` (or none: the facility asks again when a run lands, a pocket frees, or
a day passes). No stopping rule: the facility keeps asking until the horizon.

## 4. Facility events (child 1 writes, children 3, 5 and 6 read)

Every booking of a station, the robot or a person is one `Event`:

| Field | Type | Meaning |
|---|---|---|
| `t0_h`, `t1_h` | float | start and end (hours from day 0) |
| `station` | str | `hotel`, `growth`, `indenter`, `metrology`, `evaporator`, `sem`, `robot`, `person`, `cleanroom` |
| `unit` | int | which unit of the station |
| `what` | str | the step: `grow`, `heat`, `purge`, `cool`, `indent`, `cyclic`, `measure_film`, `evaporate`, `transfer_S1`..`S4`, `charge`, `restock`, `carrier_prep`, `make_coupons`, `review`, `meeting`, `signoff`, `repair`, `maintain`, `selftest`, `leaktest`, `cylinder_change`, `idle_fault` |
| `run_id` | int or None | the run it served |
| `person` | dict or None | `dict(skill=..., task=..., minutes=...)` for hands-on time |
| `wait_h` | float | time it waited for a person, a part or a decision window |
| `fault` | str or None | failure-mode id (`operations/data/failure_modes.csv`, F01..F19) or maintenance id (MT-xx) |

Station names are fixed (the list above); a facility without a station never writes it. **Decision
windows** (ported from byu-vcl round 5's `DECISIONS`): `review` (the staffed-morning review of the night's
runs and the queue, 8:30, H02), `meeting` (weekly, Friday 13:00) and `signoff` (a request outside the
approved envelope waits for the next review at least 2 h after it was proposed). The conventional lab's
recipes are all chosen at reviews.

## 5. Economics hooks: consumption per event (child 3 reads)

Each `Event` that consumes something carries `use: dict`, with these keys (absent means zero):

| Key | Unit | Written by |
|---|---|---|
| `gas_sL` | dict `C2H4`, `H2`, `Ar`, `He`, `N2_purge` → sL | `grow` (from the recipe's flows and times), `purge`, `cool`, `leaktest` |
| `coupons` | dict `bought`, `made_cleanroom`, `made_evaporator` → count | `grow` (one per run) |
| `wafers` | count | `make_coupons`, `evaporate` |
| `target_nm` | dict `Fe`, `Al2O3` → nm × coupons deposited | `evaporate` (the evaporator route) |
| `qcm_crystal`, `indenter_tip`, `carrier`, `quartz_tube`, `o_ring`, `filter` | uses (fractions allowed) | the step that wears it |
| `energy_kWh` | kWh | every powered station step |
| `cooling_water_L` | L | `grow`, `evaporate` |
| `person_min` | dict task → minutes; tasks are `stock`, `load`, `maintain`, `repair`, `review`, `decide`, `handson`, `prep` | every human step |
| `robot_min` | min | transfers and charging |
| `parts` | list of (part id, qty) | `repair`, `maintain` |

`twin.facility.Ledger` sums these per day and per year; child 3 prices them and keeps capital separate.

## 6. The seed record

One master seed per replicate. Every random stream is a `numpy.random.Generator` built once, at the
start, as `np.random.default_rng([master, STREAM[name]])` with these fixed ids, and never re-seeded
during a run (no seed switches mid-replay):

| Stream | id | Used for |
|---|---|---|
| `facility` | 1 | cycle-time spread, robot times, people's response times |
| `failures` | 2 | failure-mode draws and repair times |
| `readiness` | 3 | the day the facility is ready |
| `truth` | 4 | every measurement and run-to-run scatter |
| `policy` | 5 | the policy's own choices |
| `supply` | 6 | lead times, prices (child 3) |
| `torch` | 7 | the base for per-fit torch seeds: `fit_seed(i) = int(rng_torch.integers(2**31))` drawn in order |

`SeedRecord` (in `twin/seeding.py`, child 5 may extend it) is written into every result file:
`dict(master, streams={name: id}, numpy, torch, botorch, python, commit, interfaces=INTERFACES_VERSION)`.
Arms that are compared share master seeds (common random numbers): the facility and failure streams
then give the same breakdowns to every policy, as byu-vcl's twin does.

## 7. Standards every module keeps (the lab's twin standards)

- At least 12 seeds per arm, ideally 16.
- A 5-year horizon reported at 1, 2 and 5 years; a 10-year run for the time to within 1, 2 and 5 % of
  the true maximum. No stopping rule. Heteroscedastic noise.
- The facility is ready at day `R`, drawn once per replicate from a triangular distribution on
  [60, 100] days with mode 80 (the `readiness` stream). No run starts before `R`.
- Human steps happen in staffed hours (8 am to 5 pm, Monday to Friday, minus BYU holidays) and in their
  decision windows.
- Used equipment is bought only if at least 20 % cheaper and at least 15 days sooner than new (child 3).
- Stock follows a reorder-point rule: reorder when stock on hand plus on order falls below the expected
  use over the lead time plus a safety stock (child 3; the facility consumes, child 3 restocks).

## Change log

- v0.1 (2026-12-12): first version, child 1.
