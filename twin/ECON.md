# Twin supply and economics (child 3 of 6, issue 72)

Status: work in progress, started 2026-12-12 22:38 UTC. This file is the working note for `twin/supply.py`,
`twin/econ.py` and `twin/prices.csv`; it becomes the results section once they run.

## What these modules do

- `twin/prices.csv`: every price and rate the twin uses, one row each, with the page it was read from, the time it
  was read (UTC), whether it is an estimate, and a note.
- `twin/supply.py` (port of byu-vcl `vertical-lab/twin/supply.py`): the stocked items (gas cylinders, substrates or
  coupons, catalyst targets and evaporation charges, quartz carriers, indenter tips, filters, O-rings and gaskets),
  their lead times, a reorder point for each, and the used-equipment trade-off (buy used only when it is at least
  20 % cheaper and at least 15 days sooner, or the same price and 30 days sooner, or 40 % cheaper at the same date).
- `twin/econ.py` (port of byu-vcl `vertical-lab/twin/econ.py`): cost per year and per tested forest in four
  categories that are never mixed: consumables, running costs, labor, and capital (amortized, reported apart).

## What econ needs from the facility's event log (proposed to child 1 for `twin/INTERFACES.md`)

One consumption record per facility event:

| field | type | meaning |
|---|---|---|
| `t_start_h`, `t_end_h` | float | hours from campaign start on the twin's clock |
| `arm` | str | `autonomous` or `conventional` |
| `station` | str | `hotel`, `growth`, `indenter`, `metrology`, `evaporator`, `sem`, `robot`, `bench`, `gas` |
| `event` | str | `growth_run`, `indent`, `thickness`, `deposition`, `restock`, `cylinder_change`, `maintenance`, `fault`, `review`, ... |
| `forest_id` | str or null | the forest the event belongs to |
| `tested` | bool | the forest got its indentation test in this event |
| `gas_sl` | dict | standard liters by gas: `C2H4`, `H2`, `Ar`, `He`, `purge` |
| `substrates` | dict | coupons used: `bought` (bought coated or bare wafer coupons) and `made` (coated in the autonomous evaporator) |
| `items` | dict | other stocked items used, by `twin/supply.py` key (`quartz_carrier`, `indenter_tip`, `filter`, `oring`, ...) |
| `energy_kwh` | float | electricity drawn during the event |
| `labor_min` | dict | `{role: {task: minutes}}`; roles `gra`, `undergrad`, `staff`, `pi`, `shop`; tasks `stocking`, `loading`, `maintenance`, `data_review`, `decisions`, `hands_on` |
| `outcome` | str | `ok`, `fault`, `scrap` |

`econ.ledger(records)` turns a list of these into costs by category, per year and per tested forest.
`econ.annual(activity)` does the same from yearly counts alone (forests grown and tested, runs, the recipe mix), so
child 6 and the figures can run before the event log exists.
