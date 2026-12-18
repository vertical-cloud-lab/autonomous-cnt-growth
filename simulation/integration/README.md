# Simulation wave: integration pass (PR 42, 2026-12-11)

This folder records the integration pass over runs 1 to 10 of the simulation wave
([`../WAVE.md`](../WAVE.md)): how their hand-offs were folded into the shared records, how the
analyses agree with each other and with run 10's published data, and what is left for people. Run 11
(machine-learned potentials, `simulation/mlip/`) was still running on this branch during the pass and
is not covered.

**Everything here is simulation or published data.** The instrument is not built, so no number here
was measured on it. Requirements that the analyses show unmet are marked `not verified` with a note,
never `fail`, and every decision row this pass added is proposed, not accepted.

## Where the results went

| Record | What changed |
|---|---|
| [`requirements/requirements.yaml`](../../requirements/requirements.yaml) | The runs' results as notes on REQ-301, 302, 304, 305, 308, 310, 311, 312, 401, 403, 404, 405, 501, 504, 505, 506, 507, 913, 931, 932; notes headed "Integration cross-check" on REQ-301, 302, 306, 310, 312, 401, 404, 405, 407, 504, 505 (21 existing requirements changed); REQ-301, REQ-304 and REQ-310 `not verified`; new REQ-314 (gas analysis), REQ-407 (mass during infiltration), REQ-951 (bench stiffness and anchoring) |
| [`requirements/risks.csv`](../../requirements/risks.csv) | New RISK-313, 314, 315, 316, 525, 526, 527, 601, 602, 925, 926; updated RISK-303, 304, 402, 403, 912, 919 |
| [`decisions/decisions.csv`](../../decisions/decisions.csv) | Proposed DEC-328 to 334, DEC-411, 412, DEC-526, DEC-608 to 613, DEC-957, DEC-998 (run 7's proposed DEC-410 and 411 became DEC-411 and 412, since DEC-410 was taken) |
| [`requirements/questions.yaml`](../../requirements/questions.yaml) | Notes on SQ-01 and SQ-31; SQ-07's measurement and `only_this_instrument` from run 7 |
| [`docs/interfaces.md`](../../docs/interfaces.md) | IF-07, IF-08, IF-11, IF-13, IF-14, IF-20 |
| [`docs/overview.md`](../../docs/overview.md) | Section 3a (one figure per analysis); section 7a item 1 bounded, items 8 to 17 added; questions 91 to 98; a note under question 14 |
| Drafts (nothing sent) | HeatWave question 3, MTI questions 7 and 8, Matheson question 8, Transducer Techniques question 2 in [`design/mechanical/vendor-questions.md`](../../design/mechanical/vendor-questions.md) |
| [`edison/`](edison/README.md) | One login test: the repository's key gets the same 403 as a made-up key |

## Run 10's loose ends

Run 10's job ended with 88 datasets pushed, three thermal sets awaiting spot checks and five held back for
their references. This pass finished them (helper agents, threads that had not made the files; details in
[`../validation-data/VERIFICATION.md`](../validation-data/VERIFICATION.md)):

- **The three thermal sets** (forest conductivity, forest emissivity, graphite heat capacity): every source
  re-read from its full text. Conductivity: all 38 rows match (notes corrected; the range in the README and
  hand-off is now 0.2 to 1.3 W/(m K)). Emissivity: all 97 rows re-read and no number changed; descriptions
  corrected (Quijada's value is directional, Mizuno's printed pages and supplement added). JANAF graphite cp:
  16 of 16 rows and conversions match with an independent parser.
- **The five held-back sets:** all 22 source keys, 15 DOIs and 12 theses match after 4 reference fixes
  ([`../validation-data/verification/held_back_sets.md`](../validation-data/verification/held_back_sets.md)).
  No CSV changed.
- **A fifth blind re-check** (seed 20261211, 19 datasets, 83 rows): 77 match, 3 within reading uncertainty and
  3 wrong, all fixed. The Bedewy 2011 digitizer had read the fitted line instead of the markers on 80 of 87
  marker rows; the script was fixed and the CSV regenerated. The Gompertz fit rows, which REQ-404's numbers come
  from, are unchanged ([`../validation-data/verification/independent_recheck_batch5.md`](../validation-data/verification/independent_recheck_batch5.md)).
- `check_datasets.py`: 92 datasets, 92 passing (16,334 rows), 0 errors.

## Cross-checks between the analyses

Two checks compared the runs with each other and with run 10's published data, from the committed outputs
and hand calculations (no solver was rerun). Each report gives both values with file and line, the
difference, and which result should move:
[`xcheck-thermal-flow-power/`](xcheck-thermal-flow-power/README.md) (runs 1 to 5, with run 10) and
[`xcheck-forest-growth-md/`](xcheck-forest-growth-md/README.md) (runs 6 to 10 and the growth-kinetics
model). In short, most consequential first; "fixed" means this pass changed the record, and the runs' own
results stay as they are until their owners rerun them.

| No. | Finding | Size | Should move | This pass |
|---|---|---|---|---|
| T1 | REQ-310: run 5's stage cools about three times faster than run 1's | 41.9 min against 51.8 (pick at 100 C) to 71.4 min (50 C); 45 min needs a pick at about 129 C | run 5 (its 27 J/K lump leaves out 52 J/K of plate and posts) | REQ-310 `not verified`; RISK-315; DEC-329; overview item 16, question 91 |
| T2 | Stage heat lost to the flowing gas, left out by runs 1 and 5 | 112 W (run 2) against 14 to 18 W (run 1's stagnant gas); 208 W and 16.5 A for a 750 C substrate, 317 W and 18.1 A for 950 C | runs 1 and 5 | DEC-328 (the 20 V 20 A unit still holds, 10 % margin); HeatWave question 3 asks about 18 A; overview item 13 |
| T3 | The stage's thermal growth, not loaded in run 4 | 210 um per heat-up; 7.7 to 8.8 um during a 10 min growth against REQ-401's 2 um and REQ-405's 0.5 um | run 4 (add the thermal load) | REQ-401, REQ-405, RISK-402, DEC-957, IF-20: read the height against the coupon or carrier |
| T4 | Chiller | 159 to 217 W to the water against 150 W (run 1) and 200 W (run 5) | run 5's water share (0.85 against 0.55 to 0.68) | IF-13, REQ-312, facility file: about 250 W |
| T5 | Button offset and REQ-301's top end | offset 105 K (run 5) against 139 to 174 K (runs 1, 2); 950 C needs a 1192 C set point before convection | run 5 | REQ-301, overview item 8 |
| T6 | Cell pressure | 1 atm (runs 1 to 3) against 88 kPa (run 5, cell vented, G46 at quantity 0) | REQ-306 or the BOM | REQ-302, REQ-306 notes; overview items 1 and 16 |
| T7 | Cell volume | six values, 1.2 to 4.31 L | REQ-306's 1.2 L and the envelope's 1.66 L | IF-12 table; REQ-306 note; the envelope is left for the control owner |
| T8 | Furnace mass | 18 kg (CAD library, run 5) against 35 kg (run 4, MTI's page) | the CAD library and run 5 | listed here |
| T9 | Run 2's cell CFD holds the button at 800 C, not 889 to 924 C | run 3's cell exposure bands undercount the hot gas | runs 2 and 3 (recompute the bands) | listed here |
| T10 | Run 3's recorded input hashes | two files rewritten after reading; no number changes | run 3 (rerun to refresh) | listed here |
| T11 | The baseline recipe file against REQ-310's sizing | 20 C/min ramp and 15 min growth: 89.4 min in the cell (run 5), while REQ-310 rests on S8's pump-and-backfill purge, 150 C/min and 10 min growth | the recipe file (control) | REQ-310 note; left for the control owner |
| F1 | REQ-404's margin assumed 0.03 g/cm3; BYU forests are 4 to 18 kg/m3 | margin 1.6 to 3.5 (300 um, 4 to 9 kg/m3) and 5.3 to 30 (BYU's 1 to 1.3 mm long growths), not about 40; signal-to-noise 0.4 to 2.3 per 10 s, not 13 | run 9's and run 10's hand-offs | REQ-404, RISK-403, overview item 15 |
| F2 | In-situ punch rule for soft BYU-like forests at 750 C | run 6's softest class is 6 to 28 times denser; 0.87 to 1.3 mN on the 0.5 mm punch | run 6 (add a low-density class) | REQ-504: 1 mm in situ; DEC-526 |
| F3 | Softest published modulus | 0.225 MPa (Tong 2005, run 9) against 1.7 MPa (Cebeci 2014, run 10): 7.6 times | run 10 | REQ-504 |
| F4 | Two "BYU recipes" | 1200 sccm (Hutchison) against 649 sccm (2018 to 2024 theses); every BYU recipe since 2013 is 480 to 728 sccm, 1.45 to 2.2 s residence | integration (name the recipe REQ-311 reproduces) | REQ-302, DEC-330, overview item 1: a question for Rob |
| F5 | Buckling ranges and the constraint factor | forces 15 to 41 % low in runs 9 and 10; coverage 18 to 20 of 22 | runs 9 and 10; run 6's central factor to 1.15 | REQ-505, DEC-526 |
| F6 | Dense floating-catalyst forests | 9 to 11 N at onset on the 1 mm punch (Yaglioglu 2012) | run 6 (upper bound) | REQ-505, DEC-526, overview item 14 |
| F7 | REQ-504's small punches have no BOM line | 0.1, 0.25 and 0.5 mm flat, square, wedge, needle | the mechanical BOM | REQ-504 note; left for the design round |
| F8 | Growth-kinetics slope and lifetime against Einarsson's | 2.28 +/- 0.39 eV against 1.5 eV; 109 s against 270 s | growth-kinetics | listed here (no hardware) |
| F9 | Run 7's starting rate ignores the gas-switch transient | 0.1 to 0.8 mg dips, the size of the first-minute gain | run 7 | REQ-407 note |
| F10 | Run 7's tube count | 0.43 times Kane 2018's | run 7 (wording; density 4 to 18 kg/m3) | listed here |
| F11 | Run 6's 750 C knock-down of 0.30 has no source | 0.23 (onset), 0.18 to 0.44 (flow), Bhowmick 2018 | run 6 | REQ-501 note |
| F12 | Run 8's carbon hop barrier | at most 0.47 eV against 0.86 eV (bulk carbon 67 to 183 times too fast) | none (run 8 says so) | listed here |
| F13 | Run 6's table shows NaN for the dense pillar at 80 % | the README's 37 to 70 N is right | run 6 | listed here |

Where they agree is in each report: the preheat residence (0.904 s CFD against 0.881 s by hand), the tube
transit, the button for a 750 C coupon (909 against 889 C), the stage power without convection (115.6 against
123.6 W), the O-ring temperatures, the shared published inputs.

## Hand-offs by run

Each run's `HANDOFF.md` lists the changes it would make outside its folder. "Applied" means this
pass made the change in the record named; "left" means it changes a design file, a model or the
control code, which belongs to that subsystem's next design round and its own checks.

| Run | Hand-off file | Applied | Left, and why |
|---|---|---|---|
| 1, thermal FEA | [`HANDOFF.md`](../thermal-fea/HANDOFF.md) | overview 7a items 8 to 10; IF-13; REQ-301, 308, 913; RISK-313, 314 and 316; DEC-332, 334 | growth README and BOM notes (G11 margin, G50 coil turns): design round; the simulation skill's pitfalls and `manifest.py`: tooling, not records |
| 2, CFD | [`HANDOFF.md`](../cfd/HANDOFF.md) | REQ-301, 302, 304, 308; overview 7a items 1, 8, 9, 11; MTI's flow question (draft) | POC-301 README, growth README and stage model: design round |
| 3, gas chemistry | [`HANDOFF.md`](../gas-chemistry/HANDOFF.md) | REQ-302, 305, new REQ-314; IF-14; RISK-304, new RISK-925; DEC-330, 612; overview 7a items 1 and 17 | POC-301 README: design round |
| 4, structural | [`HANDOFF.md`](../structural/HANDOFF.md) | new REQ-951; REQ-401, 405, 501; RISK-402, 912, 919, new RISK-926; IF-08, IF-20; DEC-957; overview 7a item 12 | the bench members in `frame.py`, the BOM lines, the UR safety configuration, a new POC and the MTI reconstruction note: design round, after Sterling accepts DEC-957 |
| 5, power and utilities | [`HANDOFF.md`](../power-utilities/HANDOFF.md) | DEC-328, 329, 986; REQ-310, 931, 932; IF-13; HeatWave and Matheson questions (drafts); overview 7a items 13 and 16 | the G84 BOM line (part number and price still to find), the open-below check (control), the UPS bus, missing BOM lines, POC measurements: design round |
| 6, forest mechanics | [`HANDOFF.md`](../forest-mechanics/HANDOFF.md) | REQ-505, 506, 507; RISK-525 to 527; DEC-526; Transducer Techniques question (draft); overview 7a item 14 | mechanical README items 6 and 7 and `calc/sizing.py`'s bending note: design round |
| 7, infiltration | [`HANDOFF.md`](../infiltration/HANDOFF.md) | new REQ-407; SQ-07; IF-07, IF-11; DEC-411, 412; question 92 | none |
| 8, reactive MD | [`HANDOFF.md`](../md/HANDOFF.md) | RISK-602; DEC-613; SQ-01; note under overview question 14 | H12 edits `simulation/mlip/`, which run 11 owns: passed to run 11 |
| 9, mesoscale | [`HANDOFF.md`](../mesoscale/HANDOFF.md) | REQ-401, 404; SQ-01; RISK-601; DEC-608 to 611; overview 7a item 15; question 95 | the in-situ notes: design round |
| 10, validation data | [`HANDOFF.md`](../validation-data/HANDOFF.md) | REQ-301, 302, 308, 311, 401, 403, 404, 405, 505, 913; IF-08; overview 7a items 1, 9, 14, 15 | H3 (REQ-515's connector) applies only if run 1 puts the probe's plug within about 20 C of 180 C, and run 1 did not model the plug |

Shared files (`simulation/plan.md`, `simulation/orc/HANDOFF-orc.md`, the work logs) are updated
from the runs' hand-offs in the same pass.

## Videos for the playlist

The upload token can't edit playlists, so these are for Sterling to add to "Autonomous CNT growth
instrument: design progression" (all unlisted):

| Run | Video |
|---|---|
| 1, thermal FEA | [9llcqAjKY5E](https://www.youtube.com/watch?v=9llcqAjKY5E) |
| 2, CFD | [UWSB8qE522E](https://www.youtube.com/watch?v=UWSB8qE522E) |
| 3, gas chemistry | [OWF0ltQAbA4](https://www.youtube.com/watch?v=OWF0ltQAbA4) |
| 4, structural | [xIZ3ji1UkRA](https://www.youtube.com/watch?v=xIZ3ji1UkRA) |
| 5, power and utilities | [nUaNSfll3oI](https://www.youtube.com/watch?v=nUaNSfll3oI) |
| 6, forest mechanics | [LBn3Eg3URN0](https://www.youtube.com/watch?v=LBn3Eg3URN0) |
| 7, infiltration | [6Y7mZ1Fr5BY](https://www.youtube.com/watch?v=6Y7mZ1Fr5BY) |
| 8, reactive MD | [lNUyHCY8pFQ](https://www.youtube.com/watch?v=lNUyHCY8pFQ) |
| 9, mesoscale | [oWmeqKw5QAw](https://www.youtube.com/watch?v=oWmeqKw5QAw), [MVv_7O3JWuM](https://www.youtube.com/watch?v=MVv_7O3JWuM) |
| 10, validation data | [-cetVXF_L0I](https://www.youtube.com/watch?v=-cetVXF_L0I) (only this one; run 10's README explains the older upload) |
| 11, machine-learned potentials (still running during this pass; ids from its commit messages) | [FOtW2JpmjLY](https://www.youtube.com/watch?v=FOtW2JpmjLY), [IDQ7El2zPKY](https://www.youtube.com/watch?v=IDQ7El2zPKY) |
| Integration: results reel | [Ny7ET-ujzeM](https://www.youtube.com/watch?v=Ny7ET-ujzeM), 101 s, made by [`reel/make_reel.py`](reel/make_reel.py) from the runs' committed figures (poster: [`reel/out/poster.png`](reel/out/poster.png)); the MP4 (16 MB) is not committed and the script remakes it |
