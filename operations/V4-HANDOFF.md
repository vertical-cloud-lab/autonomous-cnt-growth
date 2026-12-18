# v4 hand-off: operations, throughput and cost

For the v4 narrated video. It replaces v3's forests-a-year scene (script.md scene 19, `fpy_1` to `fpy_6`) and
the second question (`q2`), and answers Sterling's comments at 8:31, 8:55 and 10:26. Every visual is
SIMULATED (the operations model in this folder), 1920 x 1080, checked whole and uncropped by
`media/figures-v3/style.py` (titles 64 px, other text 48 px or more, nothing within 20 px of the edge, no overlaps).
Clips are unlisted on the BYU Vertical Cloud Lab channel; please add them to the playlist "Autonomous CNT growth
instrument: design progression".

## Clips

| Clip | Video ID | Length | What it shows |
|---|---|---|---|
| [`figures/out/fpy_card.mp4`](figures/out/fpy_card.mp4) | [_SAhEuwI-eI](https://www.youtube.com/watch?v=_SAhEuwI-eI) | 33.2 s | The forests-a-year card, one row at a time: run time, a nonstop year, each loss from largest to smallest, the answer, the fallbacks |
| [`figures/out/typical_week.mp4`](figures/out/typical_week.mp4) | [nDWV_ahPB1Q](https://www.youtube.com/watch?v=nDWV_ahPB1Q) | 28.0 s | A typical simulated week, Monday to Sunday with a clock: the cell's state, the hotel's stock and each person's task |

The first cuts, nnsSZ40sJKI and wFqTvyv85RM (also unlisted), carry the numbers from before ping E's maintenance
schedule was read in (5,900 forests a year). Please leave them out of the playlist; the upload token can't delete them.

The card's nine stages are also stills, `figures/out/cards/forests_per_year_1.png` to `_9.png`, if the editor wants
to time each row to the narration instead (2.6 s each in the clip, 3 s for the first, 6 s for the last).

## Stills

| Still | Title on screen | Pair it with |
|---|---|---|
| [`figures/out/forests_per_year.png`](figures/out/forests_per_year.png) | With a 72-pocket hotel the cell tests about 5,700 forests a year; faults left waiting cost most | ping A's cell render |
| [`figures/out/hotel_footprint.png`](figures/out/hotel_footprint.png) | Three copies of today's plate fit the west bench: 72 pockets in 1,330 x 334 mm | ping A's cell render, zoomed on the west bench |
| [`figures/out/hotel_sweep.png`](figures/out/hotel_sweep.png) | A 72-pocket hotel lasts a weekend and lifts the year from 4,600 to 5,700 tested forests | the hotel plate's render (design/robotics/cad/parts/hotel_rack), shown three times |
| [`figures/out/losses_by_cause.png`](figures/out/losses_by_cause.png) | Faults left waiting for a person cost the most: 1,150 h a year, about 1,000 runs | the robot's pick at the growth tray |
| [`figures/out/typical_week.png`](figures/out/typical_week.png) | A typical week: the cell grows 115 forests; people work 23 h, all between 8 am and 5 pm | the clip's last frame |
| [`figures/out/cost_breakdown.png`](figures/out/cost_breakdown.png) | A tested forest costs $13 to $25 to run; bought wafers, gases and supplies are 32 % of it | a coupon on its quartz carrier |

## Numbers and where each comes from

| Number | Value | Source file |
|---|---|---|
| Tested forests a year, proposed case (72 pockets, nights and weekends) | 5,661 mean; 4,989 to 6,110 in 9 years of 10 | `out/summary.json` (scenarios, "hotel 72, unattended") |
| Hotel as drawn (24 pockets) | 4,576 | same, "base: hotel 24, unattended" |
| Weeknights only / attended only | 3,685 / 1,434 | same |
| Run time | 65.3 min (68.4 min average with the run-to-run spread) | `data/params.yaml` (cycle, from cross-check T1) |
| Lost to faults waiting for a person | 1,150 h a year, about 1,000 runs | `out/results.json` (state_h) |
| Faults that need a person | 75 a year, 1.3 % of runs | `out/summary.json` |
| Lost to maintenance, self-tests and cylinder changes | 593 h a year, about 500 runs; 366 h of it ping E's schedule | `out/results.json` (state_h) |
| Quartz tube swaps (every 50 runs, done at the next staffed hour) | 90 a year, 136 h of cell time | `out/results.json` (maintenance, MT-13) |
| Pockets for a weekend / three-day weekend / four-day break | 61 / 83 / 105 | `out/hotel.md` |
| Carriers for 72 pockets | 146, $5,840 to $17,520 | `out/summary.json` (hotel.design) |
| Hotel footprint, 72 pockets | 1,330 mm along the bench x 334 mm toward the robot (today 430 x 334) | `figures/out/hotel_footprint.json` |
| Person-hours | 1,280 a year, 24.5 a week, all 8 am to 5 pm on weekdays | `out/people.md` |
| Largest manual job | making coupons, 303 h a year | `out/people.md` (H05) |
| Cost a year, proposed case | $73,559 to $139,277 | `out/costs.md` |
| Cost per tested forest | $13 to $25 | `out/costs.md` |
| No faults at all | 7,032 | `out/summary.json` (sensitivities) |
| On-call remote resets | 5,949 | same |
| No spare heater | 5,027 | same |
| MFCs away two weeks with no loaners | 5,451 | same |

## Narration, one line per item

- **Card, stage 1:** "One run takes 65 minutes, because the robot waits for the carrier to cool to 60 degrees. Nonstop, a year holds about 7,700 runs."
- **Stage 2:** "The biggest loss is a fault at night or on a weekend: it waits for the next morning. That costs about a thousand runs."
- **Stage 3:** "Maintenance, the daily self-test and cylinder changes cost about 500. Most of the maintenance is swapping the quartz tube every 50 runs."
- **Stage 4:** "Waiting for a part that isn't on the shelf costs about 300."
- **Stage 5:** "The repairs themselves are short: about 100 runs."
- **Stage 6:** "Runs cut short by a fault: a few dozen."
- **Stage 7:** "With 72 pockets the hotel almost never runs dry."
- **Stage 8:** "That leaves about 5,700 tested forests a year, and between 5,000 and 6,100 in nine years out of ten."
- **Stage 9:** "With the hotel as drawn it's 4,600. Weeknights only, 3,700. With someone present for every run, 1,400."
- **Footprint still:** "Three copies of today's plate, side by side on the west bench, still leave room beside the microscope."
- **Hotel still:** "A weekend is 64 hours with no one to restock. Three copies of today's plate, 72 pockets, cover it. A bigger hotel adds almost nothing."
- **Losses still:** "Most of the lost time is a fault waiting for a person. An on-call person who can reset some faults remotely wins back about 300 forests."
- **Week clip:** "A typical week: people work about 23 hours, all on weekdays between 8 and 5: making coupons, preparing carriers, restocking, and swapping the quartz tube twice. A fault late on Saturday waits until Monday morning."
- **Cost still:** "A tested forest costs 13 to 25 dollars to run. Wafers and gases we buy; the catalyst films we make in BYU's cleanroom."
- **Replacing q2:** "Second: the simulated year gives about 5,700 tested forests, if the hotel holds a weekend's stock and BYU approves unattended runs. What limits it is the stock we can keep in the hotel and the people we have."

## Not for the screen

The fault rates are mostly assumptions (see `data/failure_modes.csv`); say "in the model" when narrating them. The
cleanroom rate for the catalyst films is a placeholder (BYU publishes none). Planned maintenance is ping E's schedule
(`tools/maintenance.csv`); the cell time each task adds beyond its person-hours is this folder's assumption
(`data/maintenance_ops.csv`).
