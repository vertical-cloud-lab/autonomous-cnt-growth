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
| [`requirements/requirements.yaml`](../../requirements/requirements.yaml) | Notes headed "Simulation wave (PR 42, 2026-12-11 ...)" on REQ-301, 302, 304, 305, 308, 310, 311, 312, 401, 403, 404, 405, 501, 504, 505, 506, 507, 913, 931, 932; REQ-301 and REQ-304 `not verified`; new REQ-314 (gas analysis), REQ-407 (mass during infiltration), REQ-951 (bench stiffness and anchoring) |
| [`requirements/risks.csv`](../../requirements/risks.csv) | New RISK-312, 313, 314, 525, 526, 527, 601, 602, 925, 926; updated RISK-303, 304, 402, 403, 912, 919 |
| [`decisions/decisions.csv`](../../decisions/decisions.csv) | Proposed DEC-328 to 334, DEC-411, 412, DEC-524, DEC-608 to 613, DEC-957, DEC-986 (run 7's proposed DEC-410 and 411 became DEC-411 and 412, since DEC-410 was taken) |
| [`requirements/questions.yaml`](../../requirements/questions.yaml) | Notes on SQ-01 and SQ-31; SQ-07's measurement and `only_this_instrument` from run 7 |
| [`docs/interfaces.md`](../../docs/interfaces.md) | IF-07, IF-08, IF-11, IF-13, IF-14, IF-20 |
| [`docs/overview.md`](../../docs/overview.md) | Section 3a (one figure per analysis); section 7a item 1 bounded, items 8 to 17 added; questions 91 to 98; a note under question 14 |
| Drafts (nothing sent) | HeatWave question 3, MTI questions 7 and 8, Matheson question 8, Transducer Techniques question 2 in [`design/mechanical/vendor-questions.md`](../../design/mechanical/vendor-questions.md) |
| [`edison/`](edison/README.md) | One login test: the repository's key gets the same 403 as a made-up key |

## Hand-offs by run

Each run's `HANDOFF.md` lists the changes it would make outside its folder. "Applied" means this
pass made the change in the record named; "left" means it changes a design file, a model or the
control code, which belongs to that subsystem's next design round and its own checks.

| Run | Hand-off file | Applied | Left, and why |
|---|---|---|---|
| 1, thermal FEA | [`HANDOFF.md`](../thermal-fea/HANDOFF.md) | overview 7a items 8 to 10; IF-13; REQ-301, 308, 913; RISK-312 to 314; DEC-332, 334 | growth README and BOM notes (G11 margin, G50 coil turns): design round; the simulation skill's pitfalls and `manifest.py`: tooling, not records |
| 2, CFD | [`HANDOFF.md`](../cfd/HANDOFF.md) | REQ-301, 302, 304, 308; overview 7a items 1, 8, 9, 11; MTI's flow question (draft) | POC-301 README, growth README and stage model: design round |
| 3, gas chemistry | [`HANDOFF.md`](../gas-chemistry/HANDOFF.md) | REQ-302, 305, new REQ-314; IF-14; RISK-304, new RISK-925; DEC-330, 612; overview 7a items 1 and 17 | POC-301 README: design round |
| 4, structural | [`HANDOFF.md`](../structural/HANDOFF.md) | new REQ-951; REQ-401, 405, 501; RISK-402, 912, 919, new RISK-926; IF-08, IF-20; DEC-957; overview 7a item 12 | the bench members in `frame.py`, the BOM lines, the UR safety configuration, a new POC and the MTI reconstruction note: design round, after Sterling accepts DEC-957 |
| 5, power and utilities | [`HANDOFF.md`](../power-utilities/HANDOFF.md) | DEC-328, 329, 986; REQ-310, 931, 932; IF-13; HeatWave and Matheson questions (drafts); overview 7a items 13 and 16 | the G84 BOM line (part number and price still to find), the open-below check (control), the UPS bus, missing BOM lines, POC measurements: design round |
| 6, forest mechanics | [`HANDOFF.md`](../forest-mechanics/HANDOFF.md) | REQ-505, 506, 507; RISK-525 to 527; DEC-524; Transducer Techniques question (draft); overview 7a item 14 | mechanical README items 6 and 7 and `calc/sizing.py`'s bending note: design round |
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
| Integration: results reel | [Ny7ET-ujzeM](https://www.youtube.com/watch?v=Ny7ET-ujzeM), 101 s, made by [`reel/make_reel.py`](reel/make_reel.py) from the runs' committed figures (poster: [`reel/out/poster.png`](reel/out/poster.png)); the MP4 (16 MB) is not committed and the script remakes it |
