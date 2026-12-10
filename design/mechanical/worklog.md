# Work log: mechanical testing module

## 2026-12-10, fidelity task 11 of 11: TA Instruments DMA 850 and Netzsch TMA ([run 48443894090](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48443894090))

- **Done:** DMA 850 reconstruction (M91) at d47aa93 in `cad/library/ta-instruments/DMA850/`: frame and
  panel, furnace hood and its swing, the 3-point clamp with its moving loop, the film tension clamp, and a
  robot loading path. TA publishes no CAD; dimensions from TA's site guide, shapes from TA's images and
  videos. `build.py` checks it against TA's own CAD images every run (20 checks pass; worst length 0.91 of
  its tolerance). That comparison found the body is 31 cm wide, not the guide's 38 cm.
- **Netzsch TMA 512 Hyperion Supreme (M92):** sources and facts only (no public dimensions, CAD or
  drawing): motorized double furnace hoist, 0.001 to 4 N, 24 x 5 mm 3-point specimens, hydrogen to 100 %
  with the SiC furnace and H2Secure box (brochure pp. 5 and 9); hydrocarbons not mentioned.
- **For automation:** the DMA's furnace opens by hand (RISK-519); specimens thread through the loop
  (foil = span + 30 mm); 3-point only, so REQ-507's four-point mode stays in-house; purge gases air, N2,
  Ar and He only; keep 686 mm of headroom and 31 cm to the wall.
- **Recorded at the integration pass (2026-12-10):** DEC-520 (DMA 850 over Netzsch DMA 242 E and TA
  ElectroForce 3200), DEC-521 (reserve 38 x 47 cm and 686 mm), RISK-519, REQ-507 and REQ-511 notes, the
  new draft `outreach/mechanical/ta-dma850-automation.txt`, two questions added to the Netzsch draft, and
  the TA section of `vendor-questions.md`. Nothing sent.
- **Video:** [Qtq85vf1gns](https://www.youtube.com/watch?v=Qtq85vf1gns) (unlisted, preliminary).

## 2026-12-10, fidelity task 10 of 11: KLA Nano Indenter G200X ([run 48443882198](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48443882198))

- **Done:** G200X with XP head, High Load (10 N) and CSM (M90) at 53b8a4b in `cad/library/kla/G200X/`;
  13 self-checks pass. KLA publishes no CAD or G200X drawing: a pinhole camera fitted to six cabinet
  corners in KLA's brochure render (rms 1.6 px), scaled by the G200 guide's 32 in. width; the Minus K
  isolator checks at 454 x 110 mm against 457 x 117 mm. Stage, tray and head from video frames.
- **Why this model:** the only surveyed indenter with 1 mm or more travel, 10 N and CSM (TI 980: 500 um
  of stroke or less; iMicro: 80 um and 1 N).
- **Found:** the tray sits 22 mm under the head at the test position, so a robot must slide a custom tray
  in along +y at the stage's front limit; lid and tray lock are manual; no API found (RISK-516 stays
  open). The G200 guide's 70 in. height and 102 in. ceiling note describe the older cabinet; the renders
  give 1566 mm closed and the assumed 110 deg lid peaks at 2534 mm.
- **Recorded at the integration pass (2026-12-10):** DEC-519, RISK-520, REQ-510, REQ-511 and REQ-930
  notes; the six G200X questions merged into `outreach/vendors/13-kla-nano-indenter.txt` (questions 6 to
  8). Nothing sent. KLA's public brochure carries a confidential footer: cited for specifications only.
- **Video:** [94gC0-G-V4o](https://www.youtube.com/watch?v=94gC0-G-V4o) (unlisted).

## 2026-12-10, fidelity task 5 of 11: revision B from the part library ([run 48443832819](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48443832819))

- **Done:** the module is revision B (501e5d5, outputs 8a9381e): in-situ probe and at-line station built
  from library parts with real joints; 23 checks pass over 125 parts in three configurations, and four
  planted faults fail as they should. 14 parts with a cached vendor STEP match the reconstructions
  (`cad/out/library_fidelity.md`); 22 have no vendor CAD (Lesker needs a login; Transducer Techniques and
  Omega publish none).
- **Design changes the fidelity forced:**
  - KF50 tee (QF50-200-T) for the in-situ load cell: the 34.3 mm GSO-100 cannot cross a KF40 bore
    (34.8 mm); three QF50XQF40 reducers (DEC-513, supersedes DEC-504's tee size).
  - 13.5 mm of probe reach, set by the tee's branch; 8.5 mm past the working start (DEC-514, REQ-502).
  - 1986K22 return spring for the push-only DRV225: 10.0 N preload at stroke 0, never solid (DEC-515).
  - 24 in. KMQIN-062U-24 thermocouple (the route is 609.6 mm) with an SMPW-K-F jack in the tee; the
    100791 feedthrough as an option needing a fourth port (DEC-516).
  - MB3060/M at-line breadboard for the 490 mm optical axis (DEC-517); 2 mm punch from 8446K22 alumina
    rod, 1.98 mm (DEC-518).
- **Open:** the PEEK 9D body clears the reducer's bore by 0.16 mm only with chamfers not on its drawing
  (RISK-521); the pushrod needs 579 mm against the 305 mm catalog rod (RISK-522); several McMaster
  prices are estimates; the PHTL stem and PAS005 tip threads are not on the drawings.
- **Recorded at the integration pass (2026-12-10):** the decisions and risks above, REQ-502, REQ-504 and
  REQ-509 notes, README STEP name and measured-versus-assumed table.
- **Video:** [Hij8SPk-qTc](https://www.youtube.com/watch?v=Hij8SPk-qTc) (unlisted, preliminary).

## 2026-12-09, round 3 (issue 21, [run 48254349714](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48254349714))

- **Changed:**
  - **`calc/sizing.py`.** The input bases now cite `literature/review.md`, and two ranges were
    widened to match it:
    - buckling onset of un-infiltrated forests is now 5 kPa to 5 MPa (was 50 kPa to 5 MPa);
    - infiltrated modulus is now 20 MPa to 20 GPa (was 1 to 20 GPa), after Roberts et al. 2026 and
      the BYU theses.
  - **In-situ load cell, 10 N to 1 N (DEC-512).** The probe now uses the 1 N cell with a preloaded
    overload cartridge. In the BOM, M02 goes to qty 2, M03 to qty 1, and M42 is new. In the model,
    the probe_load_cell part now points to M02.
  - **README.** Short answer 7 said "at 10 % strain"; the sizing script computes force at buckling
    onset, so the text was corrected.
- **Found:**
  - The softest forests (5 kPa) give only 0.04 mN under a 0.1 mm punch, so they need punches of
    0.5 mm or more.
  - Even a lightly infiltrated forest (20 MPa, 0.5 mm) more than doubles a 25 um foil's bending
    stiffness, so the conclusion that infiltrated forests are easy to resolve holds.
- **Checks:** 16 model checks pass. Trace check: 0 errors, 0 warnings. BOM check: 0 errors. BOM
  total is now $18,574 to $27,636.
- **Unsure:** the overload cartridge is not modeled, and its spring part number has not been read.

## 2026-12-09, rounds 1 and 2 (issue 21, [run 48254349714](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48254349714))

- **Asked for:** task 5 of the issue 9 kickoff (issue 21). Covers Brian's indentation with custom tips,
  Rob's oscillatory loading and foil bending, infiltrated versus un-infiltrated forests, and
  commercial versus custom testers. Deliverables: renders, a DFX review, a POC plan, specimen prep
  and BOM rows.
- **Changed (round 1, commit f8819cf):**
  - `cad/model.py`: 50 parts in two stations, 16 checks, 3 planted faults.
  - `cad/render.py`: 4 stills, MP4 and GIF.
- **Changed (round 2, commits 958a8f8, 164b201, 89b8f5e and this one):**
  - `commercial-survey.md`, written by a subagent from 52 sources.
  - `poc/` with POC-501 to POC-503.
  - `bom.csv` (46 lines) and the generated `bom-summary.md`.
  - `dfx-review.md` and `specimen-prep.md`.
  - `literature/`, by a subagent: 61 DOIs, manual search only, plus ARES added by the lead session.
  - `decisions.csv` (DEC-501 to DEC-511).
  - `vendor-questions.md`, three drafts in `outreach/mechanical/`, and the README.
  - The animation is on YouTube, unlisted, because the design is preliminary:
    https://www.youtube.com/watch?v=zhsnmFVwyRw
- **Checks that failed and how they were fixed:**
  - **Interference.** Four overlaps: the substrate post in the cup bottom, the arm in the carriage,
    the laser sensor in the specimen stack, and the punch in the robot corridor. Fixed by moving or
    shortening the parts, and by adding a "transfer" configuration with the punch parked 10 mm up.
  - **KF40 geometry.** After the switch to KF40, the tee would not build because its tube OD was
    smaller than the bore. The bore was set to 34.8 mm and the rods were replaced by a spool.
  - **Bellows load (new check).** The PHTL-K40-1 is rated 22 N axial, but a KF40-size bellows carries
    about 119 N near vacuum. The new check passes at 80 kPa (9.1 N), and the `low-pressure` fault fails
    it as intended.
  - **Status now.** All 16 checks pass. The BOM check reports 0 errors and 3 warnings: the GSO and
    Edmund links lack part numbers, plus vendor consolidation. The trace check reports 0 errors and
    0 warnings.
- **Found:**
  - No commercial indenter, DMA or TMA is rated for ethylene; the Netzsch TMA 512 is the closest,
    with hydrogen only.
  - Dee et al. 2019 already grew forests under a controlled load with a quartz rod and a load cell.
    SQ-51 is therefore not new; SQ-52, SQ-54 and SQ-55 have no precedent found.
  - The Utah Nanofab TI Premier page lists about 100 uN maximum load, which is too low for POC-501
    unless it has a high-load head.
  - REQ-501's 0.05 mN resolution is not met on paper by the 10 N cell (noise about 0.5 mN, sizing
    estimate).
  - McMaster-Carr prices and CAD are unreadable from the runner, so 23 lines are estimates.
- **Decided (working):** DEC-501 to DEC-511, all agent-proposed.
- **Unsure / blocked:**
  - Edison returns 403.
  - Google Scholar and patents were not searched; the lab Pi was not used.
  - No vendor STEP files yet.
  - The reed readout (M36) and excitation (M37) are not chosen.
  - The in-situ multi-spot move (REQ-504) is not modeled.
  - Every number is agent-proposed.
- **Next:**
  - Rob answers the open questions in the README, section 9.
  - Sterling sends the drafts.
  - Run POC-501.
  - Fetch the vendor STEP files.
  - Choose the in-situ load cell against REQ-501.
  - Submit the Edison queries in a follow-up run.
  - Run a Google Scholar pass through the lab Pi.
- **Time:** about 2 h of agent time across CAD, sourcing, documents and the two subagents; 0 h of
  hands-on time from a person.

## 2026-12-09, round 0 (issue 21, run 48254349714)

- Read CLAUDE.md, the debrief, issues 5 and 9, `reference/policy/` and `proposal/national-priorities.md`
  on PR 15's branch (`claude/issue-11-20261209-0703`, not on `main`).
- Edison: three jobs planned but not submitted (re-written for a follow-up run in `literature/edison/queries.json`): the platform's
  `/auth/login` returned `403 Forbidden` for the repository's key (the endpoint answers 422 to an empty
  request, so it is reachable; the key is refused). Manual literature search instead (literature-search
  skill, section 1).
- Sizing estimate (`calc/sizing.py`): flat-punch forces, the forest's share of bending stiffness on
  25 and 50 um foil, a vibrating foil reed's resonance during growth and infiltration, the bellows
  pressure force on an in-situ probe.
- Candidate questions SQ-51 to SQ-55, requirements REQ-501 to REQ-513, risks RISK-501 to RISK-518
  (`requirements/`); `trace_check.py` passes with warnings (commercial checks pending).
