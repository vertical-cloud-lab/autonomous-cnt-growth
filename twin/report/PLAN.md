# Twin report: plan (child 6 of 6, issue 72)

Status: started 2026-12-12 22:38 UTC; this is the working plan for the comparison and presentation part of the CNT
digital twin. `README.md` replaces it once results exist. Everything here is simulated.

## What byu-vcl's twin presentation does, and what carries over

Read on 2026-12-12 from vertical-cloud-lab/byu-vcl, branch `claude/twin-round6` (`vertical-lab/twin/like6.py`,
`tables6.py`, `accel.py`, `like3b.py`; `vertical-lab/notes/twin_round5.md` sections 7 and 8, `twin_round6.md`
section 13; `vertical-lab/out/twin6/README.md`; `docs/digital-twin-findings.md`).

| byu-vcl practice | Here |
|---|---|
| Like with like: the same policy and the same stock rule in both labs, then each lab with its own (four pairings) | Kept: autonomous lab and conventional lab, each with its own policy (the headline), plus the same optimizer in both labs, so the lab's effect and the policy's effect are separate |
| Time to a target as a Kaplan-Meier median over seeds, censored at the horizon (">730" when fewer than half get there) | Kept, for within 5, 2 and 1 % of the true maximum height (the oracle's), censored at the horizon |
| A factor: conventional median over automated median, with a 95 % paired bootstrap interval over the seeds both arms have (nearest-rank quantiles so an infinite draw stays one), and who got there first in each seed | Kept (`stats.py`, ported from `accel.km_median`, `like3b._ratio`, `like6.factor`) |
| A section "where the automated lab doesn't win, plainly" | Kept, in `README.md` |
| Money by category, never mixed: a campaign's own money, the lab's capital (new and used), facility and labor; fixed costs booked from the day each item is online | Kept with Sterling's categories for this repo: consumables, running, labor (GRA FTEs and undergraduate hours, by task) and capital amortized and shown apart; from child 3's `twin/econ.py` |
| Per new alloy tested, fixed costs included | Per tested forest, and per forest grown, capital shown both with and without |
| Counters (lots made, alloys tested), money against the day, idle stretches | Forests grown and tested per year; station utilization comes from child 1 |
| Every number on a figure recounted from the rows; "Everything is simulated" stated once | Kept; figures tagged SIMULATED and PRELIMINARY until the ORC grid runs |
| Alloy targets T1 to T3, the scale-up stages, partners and outside services, crucibles and atomizer turnarounds, the HPC stream, the used-equipment market's per-station table | Left out: no counterpart in a one-cell CNT lab (see `twin/PORTING.md`) |

## Figures (Doumont: one message each, stated as the title; direct labels; one emphasis color, the rest gray)

1. `throughput.png`: forests grown and tested per year, autonomous against conventional, at years 1, 2 and 5 (year 1
   includes the facility's ready day, 60 to 100).
2. `quality.png`: dataset quality against the calendar: model error on held-out recipes (RMSE of ln height against
   the hidden truth) and 90 % interval coverage, median and interquartile band over seeds.
3. `time_to_optimum.png`: share of seeds within 5, 2 and 1 % of the true maximum against the day (Kaplan-Meier), with
   the factor and its interval.
4. `cost_by_category.png`: cost a year and per tested forest by category (consumables, running, labor, and capital
   amortized as its own bar).
5. `labor.png`: person-hours a year by task (stocking, loading, maintenance, data review, decisions, hands-on), as GRA
   FTEs and undergraduate hours.
6. `like_with_like.png` (if the grid has the arms): the same optimizer in both labs, and each lab with both policies.

Animation: a side-by-side campaign of the response surface filling in on a two-input slice (substrate temperature
against Fe thickness, the other inputs at the oracle's best recipe), autonomous left, conventional right, with the
day and the count of forests on screen; uploaded unlisted (preliminary; no notification).

## Inputs and what stands in until each sibling lands

| Needed | From | Until it lands |
|---|---|---|
| Calendar, stations, staffing, events | child 1, `twin/facility.py`, `twin/campaign.py` | the operations model on PR 70 (`operations/out/`: 5,661 tested forests a year proposed, its staffed calendar) for throughput; marked placeholder |
| Hidden truth and true maximum | child 2, `twin/truth_*.py`, `twin/oracle.py` | `simulation/campaign/virtual_lab.py` and its `out/truth_max.json` |
| Policies (autonomous schedule, conventional manual lab) | child 4, `twin/policies.py` | the campaign engine's policies (`simulation/campaign/engine.py`); conventional placeholder stated in the README |
| Costs by category | child 3, `twin/econ.py` (`econ.annual(activity)`) | `operations/out/costs.json` by category; marked placeholder |
| Seeds, grid rows and timings | child 5, `twin/seeding.py`, the runner grid | this folder's own small grid, at least 12 seeds per arm |

## Standards

At least 12 seeds per arm (16 where the grid has them); 5-year horizon reported at 1, 2 and 5 years; the decade run for
time to within 1, 2 and 5 % when it exists; no stopping rule; heteroscedastic noise; seeds recorded in every row.
