# Porting byu-vcl's twin to CNT growth

What came from byu-vcl's `vertical-lab/twin/` (branch `claude/twin-round6`) and what was left out, one section per
twin child. Each child writes its own section; keep all of them when branches merge.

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
