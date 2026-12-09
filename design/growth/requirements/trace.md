# Trace summary

5 science questions, 13 requirements; 0 errors, 8 warnings.

| Question | Status | Requirements | Verified |
|---|---|---|---|
| SQ-31 | proposed | REQ-301, REQ-302, REQ-303, REQ-306, REQ-308, REQ-309, REQ-310, REQ-311 | 0 of 8 |
| SQ-32 | proposed | REQ-301, REQ-303, REQ-304, REQ-305, REQ-306, REQ-308, REQ-309, REQ-310 | 0 of 8 |
| SQ-33 | proposed | REQ-301, REQ-307, REQ-309 | 0 of 3 |
| SQ-34 | proposed | REQ-301, REQ-303, REQ-307, REQ-308, REQ-311, REQ-312 | 0 of 6 |
| SQ-35 | proposed | REQ-303, REQ-305 | 0 of 2 |

## Agent-proposed numbers waiting for a person

- REQ-301: Hold the substrate at any set point from 550 to 950 C in 1 atm of up to 60 % H2 in Ar with C2H4, within 5 C of set point at the substrate after calibration, ramping at 100 C/min or faster.
- REQ-302: Heat the incoming gas in a preheat zone whose temperature is set independently of the substrate, from off (room temperature) to 1000 C, with at least 1 s residence at the BYU flow of 1200 sccm.
- REQ-303: Meter C2H4 and H2 from 20 to 1000 sccm, Ar from 40 to 2000 sccm, He from 20 to 1000 sccm and the water source from 1 to 50 sccm, each to within 1 % of reading class accuracy, each through a documented digital interface the project's code calls directly (REQ-101, PR 15).
- REQ-304: Step the gas composition at the substrate from one recipe to another within 5 s (10 to 90 %) at a total flow of 600 sccm or more.
- REQ-305: Set the water concentration at the substrate from 5 to 2000 ppm and measure it continuously with a hygrometer (frost point -90 to 0 C or better); start no growth until the baseline measured after loading is below 10 ppm.
- REQ-306: Run at 760 Torr by default and at any set point from 10 to 800 Torr within 1 % of reading; pump and backfill the cell to below 10 ppm O2 within 3 min of a load; pass a rate-of-rise leak check (below 4 mTorr/min at 1 Torr, about 1e-4 mbar L/s in 1.2 L) before every run.
- REQ-307: Accept silicon coupons 10 x 10 to 20 x 20 mm (0.5 to 0.7 mm thick), stainless steel foil strips 12.5 to 50 um thick and 10 x 40 mm, and fused quartz coupons, all on one robot-handled carrier.
- REQ-308: Give the growing forest an unobstructed side view (a viewport whose axis passes through the forest's side face, clear aperture 20 mm or more) and an unobstructed top approach (a 2.75 in. CF port on the substrate normal with an 8 mm clear path to the forest top) during growth.
- REQ-309: Load and unload the carrier robotically through a port with at least 60 mm clear bore, with 3 mm clearance or more along the whole path, and no manual step between runs.
- REQ-310: Complete a standard growth run (load, purge, heat, anneal, grow 10 min, cool, unload) in 45 min or less with the preheater already hot, so 25 or more runs a day are possible.
- REQ-311: Reproduce BYU's baseline forest: on the same catalyst wafer and recipe, forest height within 25 % and Raman G/D ratio within 20 % of a forest grown the same week in BYU's existing hot-wall tube furnace.

## BOM cost by science question

| Serves | Lines | Low (USD) | High (USD) | Unpriced lines |
|---|---|---|---|---|
| SQ-31 | 6 | 789 | 999 | 0 |
| SQ-32 | 1 | 300 | 900 | 0 |
| enabling: safety | 8 | 1,623 | 3,823 | 0 |
| shared: SQ-31 + SQ-32 | 18 | 7,538 | 9,346 | 0 |
| shared: SQ-31 + SQ-32 + SQ-33 | 9 | 4,134 | 6,344 | 0 |
| shared: SQ-31 + SQ-32 + SQ-33 + SQ-34 | 6 | 5,037 | 10,837 | 0 |
| shared: SQ-31 + SQ-32 + SQ-33 + SQ-34 + SQ-35 | 1 | 760 | 760 | 0 |
| shared: SQ-31 + SQ-32 + SQ-34 | 4 | 554 | 704 | 0 |
| shared: SQ-31 + SQ-32 + SQ-34 + SQ-35 | 11 | 10,005 | 11,325 | 0 |
| shared: SQ-31 + SQ-33 + SQ-34 | 1 | 500 | 1,500 | 0 |
| shared: SQ-31 + SQ-34 | 1 | 3,396 | 3,396 | 0 |
| shared: SQ-32 + SQ-35 | 2 | 2,650 | 5,450 | 0 |
| shared: SQ-33 + SQ-34 | 2 | 40 | 140 | 0 |
