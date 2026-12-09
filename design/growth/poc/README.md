# Growth module: proof-of-concept tests

Drafted 2026-12-09 for issue 19, before the BOM is final (proof-of-concept-tests skill). Nothing here
has run. Every pass criterion is **agent-proposed** until Rob or Sterling accepts it, and a person runs
anything with gas, heat or motion.

## Ranking: which decisions need a test first

| Decision (DEC row) | Cost to reverse | Uncertainty | Test |
|---|---|---|---|
| Decoupled cold-wall cell with a hot-wall preheater, instead of a plain tube furnace (DEC-301) | **high**: the cell, gate valve, heater and robot interface follow from it | **high**: no one has grown BYU's catalyst this way; Meshot et al. 2009 and Giannetto et al. 2023 used other catalysts and recipes | [POC-301](POC-301-decoupled-growth/README.md) |
| Radiative button heater in 1 atm H2/C2H4 up to 900 C (DEC-305) | **high**: quote-only part, long lead, sets the stage flange | **high**: substrate heaters are usually rated in vacuum or O2 | [POC-302](POC-302-stage-heater-h2/README.md) |
| Stainless foil substrates and their Al2O3 barrier (DEC-304) | medium: changes catalyst preparation, not hardware | **high** for BYU's catalyst on foil | [POC-303](POC-303-foil-substrates/README.md) |
| Water from dilute O2, run/vent switching, pump-and-backfill purge (DEC-302, DEC-303) | medium: gas panel plumbing | medium: Robofurnace did the water method; the purge and step times are hand estimates (sizing S2-S4) | [POC-304](POC-304-gas-water-purge/README.md) |
| Atmospheric default with a vacuum-tight cell (DEC-302) | low: the pump can be added or left out | low: BYU, Robofurnace and MIT all grow at 1 atm | none; decided, reason in the decision log |
| Catalyst prepared off the instrument, in BYU's cleanroom (DEC-304) | low | low: BYU's standard process | none |

Order: POC-301 and POC-303 can start now in Rob's existing furnace (no new hardware beyond a few
hundred dollars); POC-302 needs the heater (or a vendor loaner); POC-304 runs once the MFCs and
hygrometer arrive, before the cell is assembled. The BOM's long-lead lines (heater, gate valve,
hygrometer) wait for POC-301 and POC-302 (gate in the skill: no high-cost decision without a passed
POC or a recorded reason).
