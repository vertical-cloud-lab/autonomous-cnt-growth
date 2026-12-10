# POC-303: Which Al2O3 barrier lets BYU's catalyst grow forests on thin stainless foil?

| | |
|---|---|
| Subsystem | growth (catalyst preparation and substrates) |
| Status | planned |
| Owner | to be named; plan drafted by Claude (agent), 2026-12-09 |
| Traces to | SQ-33, REQ-307, RISK-305, DEC-304 |

## Decision this de-risks

DEC-304 keeps catalyst preparation off the instrument (BYU's cleanroom) and adds thin 316 foil
(25 and 50 um, G67 and G68) as a substrate for Rob's foil-bending idea (SQ-33). Iron in a stainless
substrate diffuses into or alloys with the catalyst unless a barrier stops it; the barrier method
(e-beam, sputtered or ALD Al2O3) decides which BYU tool the catalyst recipe needs and whether ALD
belongs in the proposal. Cheap to reverse in hardware, costly in schedule if found late.

- **Pass:** foil goes into REQ-307 with the winning barrier; the best method becomes the foil recipe.
- **Fail with every barrier:** keep foil out of the first build; SQ-33 moves to a later phase or
  uses a forest grown on Si and transferred.

## Question and hypothesis

- Question: on 25 and 50 um 316 foil, which Al2O3 barrier (30 nm e-beam, 30 nm sputtered, or ALD if
  BYU has access) under BYU's Fe layer gives a forest close to the Si reference grown in the same run,
  and does the foil stay flat enough for the carrier?
- Hypothesis: ALD or sputtered Al2O3 (conformal, dense) gives at least half the Si height; e-beam
  Al2O3 on a rolled foil surface gives patchy growth.

## Pass/fail criteria (set before running)

| Criterion | Limit | Source of the limit |
|---|---|---|
| Forest height on foil vs Si in the same run | at least 50 % | agent-proposed (Rob to set) |
| Catalyst area covered by aligned forest | at least 80 % | agent-proposed |
| Foil flatness after growth, 20 x 20 mm piece | bow below 0.5 mm (sits on the carrier, robot can place it) | agent-proposed, from the 3 mm load clearance in the model |
| Forest stays attached after handling and one transfer by tweezers | no visible delamination | agent-proposed |

## Setup

- Equipment (existing first): BYU cleanroom e-beam and sputter tools for Al2O3 and Fe (which tools,
  and whether ALD is available, are open questions for Rob); Rob's tube furnace for growth (hot-wall,
  so the result does not depend on POC-301).
- Parts to get: G67 and G68 (McMaster 316 shim rolls, prices to be read by a person; McMaster blocks
  the runner); optionally 18-8 full-hard foil (McMaster 2316K303) as a second alloy. About $100 to
  $200; one week including deposition.

## Method

1. Clean foil (solvent, then a short anneal in Ar/H2 if Rob's practice calls for it); cut 20 x 20 mm.
2. Deposit the three barrier variants with Fe from one Fe run; include Si pieces in every deposition.
3. Grow foil and Si side by side in one run with BYU's recipe, 10 min at 750 C, three runs.
4. Measure height (SEM or optical side view), coverage (top photo), bow (height gauge or profilometer),
   and attachment after handling.
5. Option B check (only if POC-302 fails): Joule-heat a 10 x 40 mm, 25 um strip (sizing S6: about 52 W,
   17 A at 3 V bare) and map its temperature with thermocouples or an IR camera; target +-10 C over the
   central 10 mm (agent-proposed).

Repeats: 3 runs. Held constant: Fe thickness, growth recipe, furnace position.

## Safety

| Hazard (BYU checklist category) | Consequence | Probability (A-E) | BYU level (I/II/III) | Control |
|---|---|---|---|---|
| Fire and explosion: H2 and C2H4 in Rob's furnace | 1-3 deaths | A | II | Existing furnace SOP; leak check; Ar purge |
| Cutting: foil edges | slight injury | C | I | Cut-resistant gloves; deburr |
| Exposure: CNT handling | moderate injury | B | I | NIOSH REL 1 ug/m3 (CIB 65): hood, wet wipe, gloves |
| Other: cleanroom chemicals | moderate injury | A | I | BYU cleanroom rules and training |

## Data and analysis

- Raw data: `poc/POC-303-foil-substrates/data/<YYYY-MM-DD>_<run>.csv` with deposition records
  (tool, thickness, rate) and SEM and photo files by sample.
- Analysis: `poc/POC-303-foil-substrates/analyze.py`, producing `height_by_barrier.png`.

## Results (after running)

**What we learned:** not run yet.

| Criterion | Limit | Result | Pass/fail |
|---|---|---|---|
