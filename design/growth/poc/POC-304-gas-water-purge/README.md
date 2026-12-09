# POC-304: Do the water source, run/vent switching and purge meet their numbers?

| | |
|---|---|
| Subsystem | growth (gas handling) |
| Status | planned |
| Owner | to be named; plan drafted by Claude (agent), 2026-12-09 |
| Traces to | SQ-32, SQ-35, REQ-304, REQ-305, REQ-306, RISK-304, DEC-302, DEC-303 |

## Decision this de-risks

DEC-303 makes water by burning a dilute O2/Ar mix with H2 in the preheater (the Robofurnace method:
0.5 % O2 in He gave 50 to 10,000 ppm, Oliver et al. 2013, Rev. Sci. Instrum. 84, 115105,
[doi:10.1063/1.4826275](https://doi.org/10.1063/1.4826275)) instead of a bubbler; DEC-302 makes the cell
vacuum-tight so a small pump can purge it and check it for leaks. Both set gas-panel plumbing (medium
cost to reverse) and rest on hand estimates (sizing S2 to S4).

- **Pass:** freeze the gas panel layout and the hygrometer choice.
- **Fail on water:** add the bubbler option with a dew-point check, or a second O2 mix (0.1 %) for the
  low end.
- **Fail on switching time:** shorten dead volume (move the run/vent valve next to the tube inlet) or
  raise the minimum flow in REQ-304.
- **Fail on purge or leak rate:** find and fix leaks (the 25.0 mm tube in a 1 in. coupling is the
  first suspect, G14) before any H2.

## Question and hypothesis

- Question: does the O2 mix give the water the hygrometer reads, can the gas composition at the
  substrate be stepped in 5 s, and do pump-and-backfill purges reach 10 ppm O2 in 3 minutes?
- Hypothesis: measured water is within 20 % of 2 x O2 fed from 10 to 1000 ppm; the 90 % step time is
  under 5 s at 600 sccm or more; three pump-and-backfill cycles reach 10 ppm O2 in under 3 minutes
  (sizing S4).

## Pass/fail criteria (set before running)

| Criterion | Limit | Source of the limit |
|---|---|---|
| Water measured vs fed (2 x O2), 10 to 1000 ppm, preheat 750 to 850 C with excess H2 | within +-20 % | agent-proposed; method from Oliver et al. 2013 |
| Dry baseline water after bake and purge | below 10 ppm | REQ-305 |
| Composition step, 10 to 90 % at the cell outlet, at 600 sccm or more | 5 s or less | REQ-304 |
| O2 after purge (pump-and-backfill) | below 10 ppm within 3 min | REQ-306 |
| Rate of rise, isolated at 1 Torr, 10 min | below 4 mTorr/min | REQ-306 |

## Setup

- Equipment (existing first): borrow a trace O2 analyzer and, if BYU has one, an RGA that can sample
  at 1 atm through a capillary; otherwise a thermal-conductivity binary-gas sensor at the cell outlet
  with a He tracer step.
- Parts: the BOM's MFCs (G24 to G28), run/vent valve (G34), hygrometer (G44), pump, valve, gauge and
  fittings (G39 to G49), the furnace and tube (G1, G2) and the cross (G10) or a KF stand-in. No
  POC-only parts beyond the borrowed analyzers. One to two weeks once parts arrive.

## Method

1. Leak check the assembled gas panel and cell: pressure decay with Ar, then rate of rise at 1 Torr.
2. Purge tests: flow purge at 2 slm Ar, then three pump-and-backfill cycles to 10 Torr; log O2.
3. Dry baseline: bake the cell at 100 C under Ar flow; log the hygrometer to steady state.
4. Water: preheat at 750, 800 and 850 C with H2 at 50 % of total flow; step the O2 mix for 10, 100 and
   1000 ppm targets; log water against the stoichiometric value.
5. Switching: with He as tracer in Ar, switch run/vent at 600, 1200 and 2000 sccm; record the 10 to
   90 % time at the outlet.

Repeats: 3 per setting. Held constant: total flow, cell temperature, cooling water.

## Safety

| Hazard (BYU checklist category) | Consequence | Probability (A-E) | BYU level (I/II/III) | Control |
|---|---|---|---|---|
| Explosion: O2 mix and H2 on one panel | 1-3 deaths | A | II | O2 only as 1 % in Ar; at the worst setting (50 sccm of mix in 250 sccm total) the mixed gas holds 0.2 % O2, far below the limiting O2 for H2 (agent estimate; safety task, issue 25, to confirm); check valves on every line; inert-only runs first |
| Fire: H2 leak | 1-3 deaths | A | II | Leak checks first (steps 1 and 2) before any H2; H2 detector and interlocks per the safety task |
| Pressure: cylinders and the evacuated cell | serious injury | A | I | Regulators set below the MFC rating (145 psig); viewport and quartz tube shielded |
| Elevated temperature: furnace | moderate injury | C | I | As POC-301 |

A person approves the SOP before the first H2 or O2-mix test: name, date and place to be recorded here.

## Data and analysis

- Raw data: `poc/POC-304-gas-water-purge/data/<YYYY-MM-DD>_<test>.csv` (MFC setpoints and readbacks,
  hygrometer, O2, pressure, valve states) on one time base.
- Analysis: `poc/POC-304-gas-water-purge/analyze.py`, producing `water_fed_vs_measured.png`,
  `step_response.png` and `purge_o2.png`.

## Results (after running)

**What we learned:** not run yet.

| Criterion | Limit | Result | Pass/fail |
|---|---|---|---|
