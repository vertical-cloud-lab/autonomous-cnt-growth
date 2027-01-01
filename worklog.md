# Work log

Newest at the top. One entry per working session or agent run. A work log entry records work and
working decisions; it is not an approval (approvals are quoted in `decisions/decisions.csv` and in
release notes).

## 2027-01-01: agent run, issue 119, the shared load lock drawn and checked ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/53100088280))

- **Decided by people:** Rob and Sterling agreed on the shared load lock (DEC-214 option B), quoted in the decision log.
  Rob's other proposals (HiCube, lock pump, building water, rack, infiltration stack) are labeled proposed.
- **Changed:**
  - `design/substrate/shared-lock/`: CONCEPT, a CadQuery model with 38 checks and 5 planted faults, renders, the
    robot's reach at the lid, the room fit, and the process study (transfer, pumps, safety).
  - `operations/maintenance-automation/`: every recurring task, the tube swap, and a recommendation.
  - `design/growth/infiltration-stack/`: Rob's infiltration furnace stacked above the growth furnace, with its CAD
    checks, robot path, heat and cost against route C; PS70 to PS79 (qty 0), PS50 corrected to the 2 in. furnace, and a
    budget scenario; DEC-270 to DEC-277, RISK-267 to RISK-275, REQ-264 to REQ-270.
  - Records: BOM lines SL01 to SL40 and the quantity changes; DEC-215 to DEC-225 and DEC-966 to DEC-969; REQ-207 to
    REQ-210, REQ-923 to REQ-925, REQ-933 and REQ-952 to REQ-958, with REQ-306 rewritten; RISK-215 to RISK-222 and
    RISK-966 to RISK-972; IF-26 to IF-28; the overview, lab layout and sputter README.
- **Checks that failed and how they were fixed:**
  - The first model run hit four interferences (the deck and the pump hose, the lock gauge and the wall, the bypass
    line and the turbo, the gun's head and the wall). Fixed by a deck hole, moving the gauge and the vent, rerouting
    the bypass, and stepping the wall back behind the sputter module.
  - The bypass line's union of tangent cylinders was an invalid solid that "intersected" the whole turbo. Fixed by a
    `pipe()` helper, with check 0 (every part a valid solid) added.
  - The rod-to-sled margin sat exactly at 3.0 mm; the sputter sled was raised 1 mm, to a 21 mm face.
  - From the 700 mm dock the robot needs 1,140 of 1,125 mm; it now docks at the lab plan's 590 mm.
  - The process study moved the tube sled 75 mm aside against the CAD's 45 mm; fixed to 45 (runs a day unchanged).
- **Found:**
  - Option C's request falls to $936,390 to $1,365,313 ($34,687 under $1.4M at the high end).
  - Runs a day: 36 to 43 against option A's 40.
  - The smallest room is 6.05 x 5.80 m.
  - The stacked infiltration furnace fits and keeps option C under $1.4M ($953,861 to $1,396,334), but from the lab
    plan's 590 mm dock its upper tube is 1 mm out of the robot's reach.
  - Option C's furnace lid strikes the side camera's lens at 69.4 degrees (maintenance study).
- **Checked:** `check_all.py` (08:21 to 09:43 UTC, CAD included): 112 pass, 5 fail, 1 skipped.
  - The sputter module's BOM check ran before the shared-lock lines moved into their own BOM; re-run, it passes.
  - Four output manifests (design/integrated/out, design/substrate/catalyst-module/out,
    simulation/power-utilities/out, twin/econ_out) are stale on `main` too. The integrated one also notes
    interfaces.json, regenerated here; its IF-07 line now reads C22 as an option, as DEC-424 made it.
  - The control tests were skipped for want of pytest; run afterwards, 104 pass.
- **Open:**
  - Whether the iron's dose before hydrogen matters (REQ-209, needs an experiment).
  - Facilities' answers on building water.
  - The EHS list in the shared lock's README.
  - The maintenance items are not in the BOM until Sterling accepts them.

## 2027-01-01: PR 123 combined with PR 126 (Raman out), by Sterling's Claude Code session

- **Changed:** `main` merged into PR 123; overlaps in the overview, this log and the generated cost files resolved; roll-up
  regenerated; request numbers in `metrology/pore-structure/` updated.
- **Found:** with the droplet station and without Raman, option C's request is $956,016 to $1,383,348 ($16,652 under $1.4M
  at the high end), and $978,094 to $1,423,426 with the infiltration furnace.

## 2027-01-01: agent run, PR 123 (issue 122 follow-up), the droplet station revised to fit Rob's list in PR 124 ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/53064665796))

- **Asked for:** a follow-up on [PR 123](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/pull/123), written
  by Claude Code from Sterling's earlier prompts (Sterling did not write or review it): fit the droplet station to
  Rob's list in [PR 124](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/pull/124) ("What the test has to
  respect", in `porosity-test.md` at 1e24cf6), checking the rest of that page rather than copying it. In order: make
  the side camera the main reading with PR 124's needle-in-drop method, checked for a forest of finite height in a
  6 x 13 mm window (the front reaching the base and the edges, holding the spot's width, the pump's resolution,
  evaporation and creep); reconcile PR 124's 4 % with this PR's 8 to 9 % and 14 % in one model, the 8 % kept visible
  as an assumption, saying which pore size each number means; redesign the station and its CAD (drop the top camera or
  keep it as an option with a test, temperature control if hexadecane needs it, checks, render, BOM, request range);
  agree on the twin format; update POC-261; fix the text, link PR 124 and list where
  `proposal/reproducibility-theme.md` and PR 124's `lead-questions.md` disagree. PR 124's branch untouched. Follow-up
  (01:16): PR 121 is merged, so merge `main` instead, take the sputter module, the bench balance and the request range
  from there, and repeat none of the 12 questions in PR 121's report.
- **Changed:**
  - `metrology/pore-structure/droplet/side_view.py` and `figure_side_view.py`: a fill model of the 6 x 13 mm window
    (a grid solver corrected for its stepped source, so three grids agree to 0.03 %), the foot's effective radius for
    forests of finite height (an axisymmetric solve), and one 600-run Monte Carlo of three readings (the free drop from
    above, PR 124's circular phase, the needle's whole curve) with the same noise; outputs in `droplet/out/`.
  - `station/cad/model.py` and `render.py` redone: DEC-208's pair with the 1 mm rib, the fork along the gas-flow axis,
    pins on the twin's center line, one side camera north across the twin's width, the backlight south, a vertical
    needle, a fan heater, no top camera; 35 poses checked, the planted fault caught; STEP, checks and render.
  - `metrology/bom.csv`: PS2, PS4, PS8 to PS10 (the top view) to qty 0 as options; PS12 a 100 uL syringe; PS33 to PS35
    (heater, RTDs, relay and a 50 C cutout); notes and CAD names to match; roll-up, BOM summary and trace regenerated.
  - DEC-267 (side view only, whole-curve reading), DEC-268 (the box at 28 C, the syringe jacketed), DEC-269 (DEC-208's
    format in the station); REQ-261 rewritten for the needle method; RISK-261 and RISK-263 revised, RISK-266 (the heater
    stuck on) added.
  - New `metrology/pore-structure/side-view.md`; README sections 1, 2, 4, 9, 10, 12 and 13 rewritten; POC-261
    rewritten; notes in `literature/droplet-physics.md` and `station/survey.md`; IF-01 in `docs/interfaces.md`; the
    overview's row, cost table and a closing section; `bom/budget.yaml`'s note.
  - Merged `main` (026cc0a, PR 121 merged).
  - After the checks, while recounting the report's numbers: POC-261's cost corrected to about $440 to $600 (its own
    lines add up to that; it said about $450); a control-loop estimate in `side-view.md` section 1.3 (one pump step
    moves the foot's radius by about a pixel, so a loop at 10 frames a second should hold the width to 1 to 2 %, and
    the foot spreads easily but hardly shrinks, so the loop aims low); the survey's top-lens item marked optional.
- **Found:**
  - The side view works on filled forests, on paper. A filled window drinks 3.6 to 53 uL in 11 to 17 min; the foot acts
    as a source 0.97 to 0.55 times its size as the forest grows from 50 to 700 um; the front meets the long edges after
    131 to 227 s.
  - The foot's width enters D with a sensitivity of about 0.5 to 0.9, so the whole-curve reading fits the source
    radius instead of taking it from the image; the side camera only has to hold it steady. Pump steps (2.1 nL),
    evaporation (1 to 2 nL) and creep are small; the syringe's thermal expansion (0.11 uL per K) is not, hence 28 C.
  - Gap error on filled forests: about 2 % from the instrument (whole curve), 2 to 7 % for the other readings; 8 to
    10 % run to run once the assumed 8 % model error is in, whatever the reading; 13 to 14 % after SEM calibration for
    the whole curve (13 to 16 % across the three readings).
    PR 124's 4 % is the instrument-only kind. 4V/S errors are within 2 points of the gap's.
  - PR 124's twin format is DEC-208; only this PR's station CAD had the pieces turned 90 degrees.
  - Station parts $10,839 to $14,769 (was $12,241 to $15,781); request with option C $1,003,911 to $1,468,798, with
    the infiltration furnace $1,025,989 to $1,508,876.
  - PR 124's script mixes the transverse permeability prefactor with the parallel constants (about 1.4 % in D).
- **Checked:** `check_all.py` (the PR's copy, run with `/tmp/cadvenv`) on the tree after the merge of `main`, 02:05 to
  03:29 UTC: 111 of 115 pass. The 4 failures are the same stale manifests the last two runs reported
  (`design/integrated/out`, `design/substrate/catalyst-module/out`, `simulation/power-utilities/out`, `twin/econ_out`),
  which any BOM change makes stale. The droplet station's CAD, outside `check_all.py`'s globs: 0 failures over 35
  poses, and the planted fault fails 2 checks. After the last edit to REQ-261, `trace_check.py` 0 errors (the 2
  warnings from before). cringe-filter lint on the new and changed prose: 0 errors once one POC-261 sentence was reworded (one flag stays
  in the survey's original text, which is kept as written). `proposal/canonical.yaml` does not
  exist yet, so the consistency check does not apply. Every number in the final report was recounted from its output
  (the error table from `side_view.json` at full precision, volumes and times from `side_view.md`, costs from
  `metrology/bom.csv` and `bom/cost.md`, `main`'s request from `main`'s `cost.md`). The 0.025 mm grid, run once at
  04:07 UTC (26 min, not kept as an output): time to fill the window 2.917979e-5 m2, against 2.917982e-5 at 0.05 mm
  and 2.917723e-5 at 0.1 mm, so the three grids agree within 0.01 %.
- **Next:** Rob's twelve questions (README section 12); POC-261 with microcapillaries; whether any goniometer maker's
  software can hold a foot's width by pump rate; the carrier drawing adopting the pin holes (IF-01).
- **Time:** agent about 3.5 h (00:50 to 04:20 UTC); person hands-on 0 h.

## 2026-12-31: agent run, issue 122, pore structure on every run and run-to-run repeatability, with PR 121 merged ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/53049707540))

- **Asked for:** Sterling, on [issue 122](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/122): design
  how the instrument measures pore structure on every run and how repeatable it is from run to run. What to measure,
  with published spreads; the droplet test (soak-in speed against pore size, wetted area against porosity, contact
  angle, liquid and volume, densification, simulated error per forest type, the simplest version, whether the twin is
  used up), with a literature search including Edison; a commercial goniometer against a built station, with a concept
  CAD layout; SEM on a few samples; a repeatability requirement beside REQ-206; an optimizer option, off by default,
  compared in simulation with random search and one factor at a time (published results and the supercomputer plan
  untouched, nothing submitted); a cheap first test; the BOM, the request range, the overview and the science
  questions. The oil-drop reading is Claude's interpretation, not Rob's words. Follow-up (23:01): the drop probably
  needs infiltrated forests (compare infiltration in the tube with a burn-off, a removable liner and a separate furnace;
  what infiltration does to the reading; what the repeatability number covers); make reproducibility a main science
  theme; optionally a paragraph on synchrotron SAXS and nano-CT. A watcher checked issue 122 every 2 minutes; no other
  follow-up came.
- **Changed:**
  - Merged PR 121's head twice (0c732e2, then 4f018ab): the droplet reading's solid fraction comes from its bench
    balance (C72).
  - New `metrology/pore-structure/`: README (short answers, sections 1 to 13, eleven questions for Rob); `droplet/`
    (model and error figure); `station/` (survey of nine commercial lines, candidate BOM, a CadQuery concept checked for
    interference over 30 poses, clearances, the comb's catch, line of sight, robot access and footprint, and a render);
    `infiltration/routes.py` (A in the tube with a burn-off, A0 BYU's present practice, B a liner, C a second furnace);
    `optimizer/` (16-seed comparison); `literature/` (two syntheses with bib files); `poc/POC-261-droplet-on-existing-forests/`.
  - `twin/repeat_target.py` with 10 tests: a repeatability and density target, off by default, wired into no arm.
  - `metrology/bom.csv`: PS1 to PS32 (the station, $12,241 to $15,781), PS50 to PS56 (route C, qty 0), PS60 to PS63
    (route A, qty 0); `bom/budget.yaml` gains "Hot-wall tube (option C) + infiltration furnace"; roll-up regenerated.
  - REQ-261 to REQ-263, RISK-261 to RISK-265, DEC-261 to DEC-266; SQ-08 revised in `questions.yaml` and
    `science/questions.md`; Zhao et al. 2016 added to the science bibliography.
  - `proposal/reproducibility-theme.md`: a draft lead for the proposal, causes against what the instrument controls or
    measures, a study of about 130 runs, and how far to claim; cringe-filtered.
  - `docs/overview.md` (a pore-structure row, the SQ-08 row, the cost table and the $1.4M sentence, a closing section)
    and IF-01 in `docs/interfaces.md` (the carrier's two pin holes, open).
  - Edison: four tasks in `research/edison/2026-12-31-pore-structure/`, every artifact fetched, compared with the
    manual reading in its README.
- **Found:**
  - A drop's contact angle carries no pore size. The soak-in speed reports the radius of the posts the liquid flows
    around; with the weighed solid fraction it gives the spacing and the gap. Simulated gap error: 8 to 9 % run to run,
    about 14 % absolute after SEM calibration. Published capillary-pressure models differ 3 to 5 times on coated forests
    and 12 to 40 times on bare ones, so there is no absolute pore size without SEM.
  - The wetted area gives porosity only on heavily infiltrated forests (7 % error at 32 % solid) and is off by 530 to
    860 % on as-grown ones. Bare forests fracture under an advancing liquid front (Zhao et al. 2016), so the twin is
    infiltrated first.
  - Routes: C keeps 25 to 42 runs a day for $22,078 to $40,078; A gives 12 to 22 for $4,041 to $8,141; B 15 to 28 for
    $1,000 to $2,700; A0 16 to 30 with wall carbon building up run after run.
  - Requests: option C $1,005,313 to $1,469,810 (over $1.4M by $69,810 at the high end); with the infiltration furnace
    $1,027,391 to $1,509,888.
  - Optimizer (simulated): a density target lifts Bayesian optimization's runs within 25 % of target from 9 % to 64 %.
  - The first station layout failed 13 interference and line-of-sight checks; redesigned (the twin moves along y, the
    cameras sit along x, the needle is tilted, the nest is outside the enclosure); now 0 failures, and a planted fault
    (a 1 mm pin lift) fails 2.
  - Corrected in this run: DEC-266 (a benchtop SEM resolves the 80 to 110 nm spacing but not the 10 to 50 nm gaps after
    infiltration); route C's risk (RISK-264, not RISK-343); Zhao et al.'s test fed water from a capillary, it was not an
    oil drop.
- **Checked:** `check_all.py` did not finish inside a 50-minute limit (issue 119's run measured 63 minutes), so after the
  last merge (00:40 to 00:55 UTC) the checks this run touches were run one by one: `trace_check.py` 0 errors (the 2
  warnings from before); `bom/rollup.py --check` passes (761 lines); `bom_check.py` 0 errors; vendors pass; safety
  calculations pass; bibliography 67 entries, 0 errors; memo quotes 80 checked, 0 errors; interfaces 6 pass, 8 open,
  0 unexpected; station CAD 0 failures; `twin/tests/test_repeat_target.py` 10 pass; 85 manifests, 4 stale, the same four
  issue 119's run expected (inherited from PR 121; `simulation/power-utilities/out` is stale on `main` too).
- **Next:** Rob's eleven questions (README section 12); POC-261 on existing forests; DEC-262 (the infiltration route);
  the carrier drawing adopting the two pin holes (IF-01); quotes for the station's stages and cameras; an SEM session
  plan with BYU's facility.
- **Time:** agent about 6 h; person hands-on 0 h.

## 2027-01-01: agent run for Rob, Raman out of the base instrument (DEC-424)

- **Asked for:** Rob: "Crystal quality is not so critical for the forest structure work being done here and we can do
  Raman elsewhere on campus if essential." Rob also says BYU has no balance the instrument could use.
- **Changed:** C22, C22a, C22b, C40 to C71 and SF29 to qty 0; DEC-424; REQ-311 and REQ-420 to REQ-423 reworded;
  RISK-420 to RISK-424 and RISK-915 closed, RISK-957 rewritten; `bom/budget.yaml` loses the in-situ Raman scenario, and
  the indenter route no longer adds C22; roll-up, overview, READMEs and in-situ questions follow.
- **Found:** with option C the request is $945,177 to $1,368,579, $31,421 under $1.4M at the high end.
- **Not done:** the Raman CAD, `control/cntctl/raman.py`, its envelope block and I/O lines stay for the option. Renders,
  videos, the lab layout, the digital twin's costs and the sputter module's dated outputs still show or count Raman.

## 2026-12-31: agent run, issue 119, the catalyst module switched from e-beam to sputtered iron, with PR 114 merged ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/53027685105))

- **Asked for:** Sterling, on [issue 119](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/119): switch
  the catalyst module from e-beam to sputtering everywhere on `main`, after Rob's proposal in PR 114 and Sterling's
  agreement (2026-12-31); merge PR 114's head (1479a6e) into a branch from `main`; record the decision and rewrite
  REQ-201; CAD from vendor parts for the fits PR 114 calculated by hand; the module in the lab layout, robot reach,
  services and safety; cost and the request range against $1.4M; the alumina supply; a fair comparison with ultrasonic
  spray; text and outreach; a list of what still says e-beam; the twin's needs as a follow-up (`twin/*.py`,
  `twin/report/`, `twin/orc/` and `simulation/campaign/` off limits). A background watcher checked issue 119 and PR 114
  every 2 minutes for follow-ups and for new commits on PR 114. PR 114 got no new commits; Sterling posted three
  follow-ups on issue 119 (22:34, 22:38 and 23:01): the mobile manipulator is settled; compare Rob's load lock between
  growth and sputtering (one shared lock) with the two drawn locks and the vacuum link; add a robot-loadable
  bench balance to the BOM and the request; and, from a call with Rob, the tidy room as the most likely home and why
  the instrument builds its own sputter module and growth system (text only).
- **Changed:**
  - Merged PR 114 (07e4b53); `decisions.csv` keeps every row from both sides, no duplicate ids.
  - DEC-210 (sputtered Fe on cleanroom Al2O3, Rob and Sterling), DEC-211 (the FS-8 head into the chamber, the at-line
    station to the options), DEC-212 (a few premade Al2O3 thicknesses), DEC-213 (the layout as checked in CAD);
    DEC-203 and DEC-204 marked superseded. REQ-201, REQ-203, REQ-204 and REQ-251 rewritten; RISK-201, 203, 205 and
    207 closed; RISK-202, 206 and 957 rewritten; RISK-208, 209, 211, 212, 213 and 214 added.
  - New `design/substrate/sputter-module/cad/` (model, 23 checks, renders), `fit/` (lab fit and render),
    `alumina_supply.py`, `dfx-review.md`, `e-beam-leftovers.md`; README rewritten around them.
  - Cost: `bom/rollup.py` takes the sputter BOM in place of the e-beam one and prices option C line by line
    (`option_delta`, `scenario_totals`); `bom/budget.yaml`'s scenario is now "Hot-wall tube (option C)"; the sputter
    BOM gained a 15 ft DC cable and the equipment rack the lab fit draws; MTR2 to MTR13 at qty 0.
  - Follow-ups: DEC-717 (the mobile manipulator is settled, Sterling's words; overview questions 11 and 29 and the
    robotics README updated); `load_lock_options.py` with a block layout, README section 6, DEC-214 and a question
    for Rob.
  - Bench balance: `design/in-situ/analysis/bench_balance.py` (sample masses, five balances with fetched prices);
    C72 (Mettler Toledo XPR106DUH), C76 to C78 (ionizer, stone slab on isolators, carrier nest) and three qty 0
    options C73 to C75 in the in-situ BOM; REQ-424; the carrier's mass settled at 4.7 g, 5.0 g with its pieces
    (`sizing.py` S7, IF-07 in `docs/interfaces.md`); the budget note, overview, README and RISK-957 carry the new range.
    `balance_reach.py` checks the robot's hand through the balance's top door, with a plan-view figure; C78's nest
    now holds the carrier 16 mm off center.
  - Call notes (23:01): DEC-939 (the tidy room is the most likely home, not final; supersedes DEC-930 in part);
    `site-requirements.md`, `ROOM-NEEDS.md`, the lab-layout README and the Facilities draft follow it; LL3 and LL4
    renamed "a room with no hood". DEC-210 gains Sterling's reason (the group's sputter tool is not suited to
    automation); the overview, the sputter README (section 1, Rob question 9), the growth options README (question 7)
    and `proposal/national-priorities.md` say why the instrument builds its own sputter module and keeps two
    furnaces, with what the present tools lack left as questions for Rob.
  - Text: root README, `docs/overview.md`, IF-01 in `docs/interfaces.md`, `design/lab-layout/site-requirements.md`
    section 11, banners on the e-beam READMEs and the metrology README; the Telemark and evaporator-chamber drafts
    marked no longer needed, the at-line Film Sense draft superseded, Rob's cold-wall draft partly outdated. The two
    drafts Sterling is sending (Film Sense in-situ, Lesker sputter) are unchanged.
- **Found:**
  - The module fits: 23 of 23 CAD checks, the gun 3.86 mm from the nipple's bore (measured on Lesker's VacuCAD file),
    the beam clear with 1.0 mm a side; two first-layout failures fixed (the plate 1.5 mm from the twin's piece, the
    180 mm sled tipping across the gate valve). The lab with option C: 8.300 x 5.100 m, 43 of 43 rules.
  - Parts $104,937 to $146,137 ($31,788 to $35,238 less than the e-beam module); with option C the request is
    $950,760 to $1,410,067, $10,067 over $1.4M at the high end, before the bench balance (below).
  - Checking the BOM against the lab fit found the listed 3 ft DC cable could not reach the gun and that neither
    module's BOM priced its equipment rack.
  - Robot reach (`fit/reach.py`, ping A's UR12e model placing one carrier in the sled): failed as first drawn (the
    wrist camera on the load lock's wall with a 40 mm cavity; the open blades 0.45 mm from the sled's 4/14 mm finger
    slots). The cavity is now 34 mm and the slots 5/16 mm, both in `P`, and the carrier sits on its 0.8 mm seat; the
    place then passes with 2.0 mm closest (limit 1.5), and a planted fault (docked 1.3 m out) fails.
  - The crystal monitor's tube was missing from the model: one of its cylinders had a negative length, so the union
    was an invalid solid that dropped the riser, and the interference check never saw it. Drawn alone, the riser rose
    from a low port on the -x multiport through the aperture plate, 0.70 mm from the north rail. The monitor now takes
    the upper port (the argon inlet the low one) and its tube runs 4.6 mm over the plate. The interference checks now
    require every part to be a valid solid (the old code fails), and a 23rd check slides the plate and mask, then the
    multiport with the shutter and monitor, in along +x (a planted fault, the monitor's head on the plate, fails).
  - Alumina: 140 to 225 coupons a week at full pace (7 to 11 wafers), $2.17 to $9.30 a coupon before people's time.
  - Rob's shared load lock (`load_lock_options.py`, concept level): one lock for both the tube and the sputter chamber
    (B) costs $5,716 to $8,916 less than the two drawn locks (A) in parts if one long arm moves the sled through both
    chambers ($1,084 to $12,284 more with two arms and a hand-off), keeps the iron metallic and makes 34 to 38 runs a
    day against 40; the vacuum link (C) adds $42,480 to $62,980 and makes 26 to 31. A stays the baseline: B puts the
    tube's gas, soot and forests one gate from the sputter chamber and the gun inside the growth enclosure (DEC-214, open).
  - Bench balance: Sterling's estimates hold. One 6 x 13 mm window of a 50 um chromatography pattern holds about
    0.05 mg of forest and a 500 um collimator about 0.3 mg; the twin's 0.02 mg error is 38 % of the smaller. A
    0.01 mg balance weighs it to 19 to 27 % (typical) and the XPR106DUH (0.002 mg readability, 0.003 mg typical repeatability) to about 8 %; a 1 ug
    microbalance to 2 % at $55,100. With its ionizer, slab and nest the balance adds $42,312 to $43,962, so the
    option C request is $993,072 to $1,454,029, $54,029 over $1.4M at the high end. Air buoyancy on the carrier is
    2.0 mg, so weighing before and after growth in the same air cancels it to about 0.006 mg.
  - The 8.300 x 5.100 m plan already includes a 4 ft fume hood in the north-west corner (option C alone: 6.000 x
    5.100 m, also with the hood), so the tidy room's own hood means none is bought, if it sits where the plan puts it.
  - The robot at the balance (`design/in-situ/analysis/balance_reach.py`, ping A's arm, hand and wrist camera at ping
    A's balance station, the XPR106DUH's 160 x 137 x 159 mm chamber in place of ping A's 260 x 200 mm placeholder):
    the hand goes 90 mm into the chamber. Centered, the D405's bracket meets the wall in all four arrangements; with
    the nest holding the carrier 16 mm off center, away from the camera, it clears by 16 mm (11 and 6 mm with 5 and
    10 mm frames round the opening). A planted 100 x 100 mm opening fails. The door openings and the pan's height are
    assumptions until Mettler's drawing gives them.
- **Checked:** `check_all.py` on the tree after the merge of `main` (21:34 to 22:37 UTC): 112 of 116 pass, none skipped.
  The 4 failures are stale manifests, each expected: `design/integrated/out` (the assembly video's captions read
  `bom/bom.csv` and `bom/cost.md`; this run may not re-render videos), `design/substrate/catalyst-module/out` (the
  e-beam record), `simulation/power-utilities/out` (already stale on `main` since a950d07) and `twin/econ_out` (reads
  the BOM and the budget; `twin/` is off limits here). After the follow-ups (23:00 to 23:40 UTC): `trace_check.py` 0 errors (2 warnings, SQ-72 and SQ-73, from
  before); `bom/rollup.py --check` passes (718 lines); `bom_check.py` 0 errors on the in-situ BOM and on `bom/bom.csv`;
  the manifests of `design/in-situ/analysis/out` and `design/substrate/sputter-module/out` match 5a07c05; memo quotes
  80 checked, 0 errors; every row of `decisions.csv`, `risks.csv` and the in-situ BOM has its header's column count,
  and no id repeats. `check_all.py` on 4f018ab (00:11 to 01:12 UTC, CAD included): 112 of 116 pass, none skipped; the
  same 4 stale manifests fail, and `design/integrated/out` now also lists the in-situ BOM (the balance lines), which
  its video captions read. The first try at 23:16 was cut off by a 55 min timeout before it printed.
- **Next:** Rob's nine questions (sputter README section 11), two on the balance (in-situ `options.md` section 9),
  one on the present furnaces (growth options README, question 7) and DEC-214 (one shared load lock or two); the
  tidy room's plan from Facilities, then the layout and fit checks re-run on it; quotes for the FS-8 head, the
  balance and the module's estimated lines; Mettler's drawing of the XPR106DUH (door openings, pan height) for the reach check, and the balance's door and zero commands in `control/`; the twin's
  balance noise (0.02 mg to about 0.004 mg) and `sputter` route; the plate's supports and wrench access in CAD.
- **Time:** agent about 6 h; person hands-on 0 h.

## 2026-12-31: agent run, issue 72, how the growth cell chooses its final recipe ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/52987446503))

- **Asked for:** Sterling, on [issue 72](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/72): fix
  how the cell's optimizer chooses its final recipe, now that the search is fixed (the best recipe tested reaches
  95.1 % at year one, the recommended one 87.1 %, one factor at a time 86.3 %). Say why the better recipe isn't
  chosen and how much of the gap any rule could close from noisy measurements; replay rules that spend no runs on
  every kept log; test rules that spend runs (confirmation runs counted against the year's total, the sweep following
  a new leader); choose on seeds 0 to 3, confirm on 4 to 15, beside one factor at a time and random search with the
  same rule; check the winner on child 2's truth; re-cut the ORC plan with the winner as a ten-year arm and logs
  that let rules be replayed, not submitted. Keep the full recipe space, options off by default, logs out of git;
  leave `FIX_PLAN.md` and its worktrees alone; no video. A background watcher checked the issue every 2 minutes for
  follow-ups (none came).
- **Changed:**
  - New `twin/report/recrules.py`: corrected posterior from each recipe's own readings, recommendation rules,
    confirmation picks (top-two, knowledge gradient), the full data log (`STANDIN_FULL_LOG`, optional cap), and the
    shadow model that rebuilds kept rows from their GP snapshots.
  - `twin/report/standin.py` `run_arm`: `stall` options `rec`, `rec_opts`, `confirm` (with `watch`), the full log,
    replay of a fix row's own picks (`replay.then`). `twin/report/stall/run_fix.py`: the `rp_*` and `*_c8*` variants.
  - `twin/policies.py` `SparseArm`: `rec`, `rec_opts`, `confirm`; tags `s30sweeprpc8`, `s30sweeprpc8m`,
    `s30sweeprpc8m16`, `s30sweeprpc8mw`; `row_extra()` and `final_picks()`, written by `twin/bench.py` as
    `policy_extra` (with the policy's own final pick scored on the truth) only when set.
    A confirmation request carries its leader, because the twin learns each run's measured film and two runs of one
    request don't match by value (the first child-2 rows matched 0 of 364).
  - New `twin/report/rec/`: `rebuild.py`, `diagnose.py`, `replay.py`, `lrec_trace.py`, `run_rows.py`,
    `summarize.py`, `screen.py`, `compare.py`, `child2.py`, `figures.py`, `cliff.py`, `model_probe.py`. New
    `twin/tests/test_recrules.py` (8 tests).
  - New `twin/report/out_rec/`: README (the report), diagnosis, rebuild, replay, screen, comparison (seeds 4 to 15,
    fresh seeds 16 to 23, pooled) and child-2 tables, three figures, every row (`rows/`).
  - Manifests re-stamped without regenerating, with spot checks in their commands: `twin/out/policies`,
    `design/substrate/catalyst-module/twin-lots/out`, `twin/report/out_engine_fix`.
  - ORC plan: re-cut at `c042be3` (commit `ae97246`, 131 m12 core-hours), then put back to main's version after the
    follow-up (below). Kept: `stall_plan.py` text and `stall_standin.sbatch` writing capped full logs.
    `twin/PROVISIONAL.md`: no card change.
  - Follow-up (Sterling, 19:47 UTC): merged main (the code audit, PR 118); this branch's DEC-631 and DEC-632 clashed
    with the twin economics' and became DEC-638 and DEC-639. Reviewed the audit's two patches (agree with both, not
    applied: each changes committed twin rows). The plan's own command findings are fixed in `stall_plan.py` and
    `stall_standin.sbatch` (R4, R5, R6, R8, R2 wording; outside the code tree), and B's `run_fix.py` docstring is
    corrected, but the plan page wasn't regenerated (no re-cut). The steps left are listed in
    `twin/report/out_rec/README.md` section 6. Section 5's child-2 rows are marked provisional (O2 changes all six, Q
    the three at seed 2). Q on the stand-in, checked on the runner: 17 whole rows (13
    a year, 4 half a year) with the patch applied logged no cold refit (smallest share 0.97 against the patch's 0.01),
    and two patched/unpatched pairs match apart from `timing` (`twin/report/rec/q_standin_check.py`).
  - Full data logs and decision logs: pre-release `rec-logs-2026-12-31` (not in git).
- **Found:** no rule beats one factor at a time or closes any of the gap. Seeds 4 to 15: the rule (top-two
  confirmation, 1 run in 8, corrected mean − 1 sd) 85.9 % against one factor at a time's 86.3 % (−0.8, −4.5 to +2.9)
  and the fix's 87.1 %; fresh seeds 16 to 23: 88.2 % against 86.8 % (+1.1, −3.9 to +5.7); all 20: −0.0 (−3.0 to
  +2.9) against one factor at a time, −0.2 (−2.5 to +2.2) against the fix, with 8.2 points between the best recipe
  tested (95.9 %) and the recommended one. On the 16 kept rows the noise floor is 0.2 points on average; the best
  recipe a rule could find was read once on every seed, sits at the preheat cliff (805 to 860 °C) on 14, and the sparse
  GP predicts it 0.26 to 1.53 ln too low on 13, ranking it 879th to 7,654th. The same on the 8 fresh seeds (read once on all 8 with the fix,
  at the preheat cliff on 7). Refitting the year-end model with 1,024 inducing points moves the pick +0.4 points
  (the cliff recipe still ranks around 3,500th); a peak-weighted fit does worse. None of 14 rules that spend no runs
  beats the default (the lower bound ties, −0.5, and changes the pick less). The local exact GP lost seed 0's peak
  because the peak recipe left its candidates after day 154. Child 2, seeds 0 and 2: the rule's own pick 63.0 % and
  70.8 %, equal to or 0.5 below the highest sparse-GP mean. The twin bench had never scored a policy's own pick; the
  twin port first matched no repeat (fixed, tested).
- **Checked:** `twin/tests/test_recrules.py` 8 passed (the measured-film test fails on the old code);
  default paths unchanged: the twin's sparse arm makes the same 48 proposals and recommendation as c0fa957, and the
  stand-in's `auto` row (half a year, seed 1) is identical at c0fa957 and at this branch apart from timing; the new
  child-2 rows match the earlier fixed reruns field for field apart from one more model fit; the three re-stamped
  manifests pass; seed 18's duplicated decision log lines removed and every `.npz` of it checked; both log bundles
  checked with `zstd -t` and their sizes after upload.
- **Decided (working):** the rule for confirmation (DEC-630), the default pick stays (DEC-638), the ORC plan left
  as main's until the audit's fixes are in (DEC-639), the audit's patches reviewed but not applied (DEC-640); the kept rows serve as the base on seeds 4 to 15 (they and the rule's rows replay the same first 30
  days); two near-diverged rebuilds (seeds 11 and 15) kept as hybrids, said so.
- **Unsure / blocked:** `twin/tests/test_sparse_cholesky.py::test_failing_fit_completes[proposed_s1]` fails on this
  Intel runner at c0fa957 too (its fixture factorizes here without the fix), so the stall study's test is
  CPU-dependent. `check_all.py`: 102 pass, 8 skipped, 1 fail (`simulation/power-utilities/out`, stale on main too;
  before the three manifests were re-stamped, 99 pass and 4 fail). Seeds 4 to 15 had confirmed the search fixes before;
  8 fresh seeds were added. Two child-2 seeds can't separate a few points; ORC's 16 can. The twin has no full data
  log yet, so rules can't be replayed on its rows. After merging main, the audit's tests give 15 expected failures and
  1 failure: `test_sparse_arm_conditions_on_runs_in_flight` passes unexpectedly on this Intel runner, at main as well
  (CPU-dependent, like the Cholesky case). `check_all.py` after the merge: the same 102 pass, 8 skipped, 1 fail.
- **Next:** a model that can represent the preheat cliff (warped preheat, inducing points along the cliff, or a
  kernel whose length scale changes across it), then the same comparison. A later run applies the audit's
  two patches, reruns the six child-2 rows, re-cuts the plan with the fixed generator and removes the fixed tests'
  markers (README section 6); then Sterling submits it from an approval-gated ORC session.
- **Time:** agent about 6 h on the diagnosis, rules, runner rows, the twin port and the report; person hands-on 0 h.

## 2026-12-31: agent run, issue 72, why the growth cell's optimizer stalls on the stand-ins, and fixes tested ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/52866241466))

- **Asked for:** Sterling, on [issue 72](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/72): find
  out why the cell's optimizer, with each pick optimized, does worse on the stand-ins than on the old candidate list
  (PR 111's ORC rows), from the kept decision logs and models first; test fixes one at a time, then the best
  combination, at least 12 paired seeds an arm beside one factor at a time and random search, tuned on some seeds and
  confirmed on others, and the winner on child 2's truth; fix the sparse GP's Cholesky failure in four tier-2 rows with
  a test that fails before the fix, and check that working rows don't change; say what a winning rule would change on
  card `twin_2`; leave `FIX_PLAN.md` and its worktrees alone and put what's too big for the runner in a new ORC plan,
  not submitted; keep full decision logs out of git; don't re-render or upload any video. A background watcher checked
  the issue every 2 minutes for follow-ups (none came).
- **Changed:**
  - `simulation/campaign/engine.py`: `build_sparse` (the fit redone with `LS_FLOOR` only where K(Z, Z) fails to
    factorize, then a larger jitter; `FIX_LOG`), `fit_hypers(floor=)`, `SparseGP(jitters=)`; `LeaderSweep`;
    `choose_inducing_top`; `Model(inducing=, refit_obs=, fit_subset=)`; `search_batch(scorer=)`.
  - `twin/acqopt.py` `SparseRun`: `leftover`, `incumbents`/`kind="nei"` (noisy log EI), `repel` (local penalization
    of the batch). `twin/policies.py` `SparseArm`: `switch_runs`, `sweep`, `repel`, and the tags `rp`, `s30`,
    `s30rp`, `s30sweeprp`. Every default path is the old one.
  - `twin/report/standin.py`: the fix options of `run_arm(stall=, replay=, tag=)` (switch, trust region, sweep,
    local recommendation with `keep_last`, inducing and fit options), the best-tested curve and fix logs in rows.
  - New `twin/report/stall/`: `diag_logs.py`, `tp_slice.py`, `batch_distinct.py`, `run_fix.py`, `summarize.py`,
    `figures.py`, `rerun_twin.py`, `dump_cholesky.py`. New `twin/tests/test_sparse_cholesky.py` with four fixtures.
  - New `twin/report/out_stall/`: README (the report), diagnosis JSON, `screen.md`, `confirm.md`, `all16.md`,
    `child2.json`, `twin_reruns.json`, `fix_batch_distinct.json`, two figures, and every runner row (`rows/`).
  - New ORC plan `twin/orc/STALL_PLAN.md` with `stall_plan.py`, `stall_standin.sbatch`,
    `twin/out/bench/plans/stall-standin.json` and `stall-twin.json` (cut at 9e1d271; not submitted).
  - Decision logs of every runner fix row: pre-release `stall-decision-logs-2026-12-31` (not in git).
  - Re-stamped without regenerating (their sources changed only by options that default to the old operations):
    the manifests of `twin/out/policies`, `twin/report/out_engine_fix` and
    `design/substrate/catalyst-module/twin-lots/out`; every file hash is unchanged.
- **Found:** (details and sources in `twin/report/out_stall/README.md`)
  - Why it stalls: every log-EI batch is one recipe repeated (25,360 EI picks on 16 seeds hold 258 distinct recipes);
    at a pick 98 to 100 % of the sparse GP's variance is its leftover, which conditioning can't reduce. The peak is
    narrow (preheat 815 to 910 °C; every seed's year-one best below 620 °C) and the sparse GP reads it 1.4 ln units
    low. Edges, the count column (one year, not cumulative) and reachability are ruled out.
  - Tuning seeds 0 to 3, year one: the earlier switch +4.9 points, repulsion +2.6 (batches go from 1 to 112 distinct
    recipes), NEI +3.0, trust region +0.2, top-weighted inducing points +5.8, the combination of the earlier switch,
    the sweep beside EI and repulsion +6.6 (4 of 4 better).
  - Confirmation seeds 4 to 15, year one: the combination recommends 87.1 % against the unchanged cell's 82.5 %
    (+5.4, 95 % interval +1.7 to +9.2), the old list's 86.7 % and one factor at a time's 86.3 % (+0.3, -2.0 to
    +2.5). No fix beats one factor at a time. Its search tests a recipe within 5 % on 7 of 12 seeds, but the
    recommendation stays on the plateau (0 of 12 within 5 %): the recommendation is now the limit.
  - Child 2's truth (proposed cell, seeds 0 and 2): +8.4 and +7.3 points recommended over ORC's rows; worse model;
    12 % fewer forests tested.
  - Cholesky: the first version (f2ed628) changed a working row (conventional s15); the narrowed fix gives ORC's row
    to its sha256, the failed conventional rows s4 and s13 finish, and the test fails 3 of 5 on main's engine.
  - Repulsion alone on the confirmation seeds: 85.1 %, +2.5 over the unchanged cell (-1.4 to +6.5) and -2.6
    against one factor at a time (-4.5 to -0.9). Its EI picks are 98.4 % distinct recipes (1.0 % unchanged), but
    it tests nothing within 5 % on any of the 12 seeds.
- **Checked:** `check_all.py` at 04:14 UTC (ae27748's tree): 102 pass, 8 skipped (no CadQuery environment for the
  CAD and interface checks, and the control tests), 1 fails: `simulation/power-utilities/out`'s manifest, stale on
  `main` too (`bom/bom.csv` changed since a950d07). `pytest` on `test_sparse_cholesky.py`,
  `test_engine_search.py`, `test_acqopt.py` and `test_policies.py`: 72 passed. The decision-log bundle's sha256 on
  the release matches the local one. The unchanged arm rerun on seeds 0 to 3 with the final code gives the same rows
  through day 365 as the rows made while the first, broader Cholesky fix was in the code (`basecheck.json`).
- **Decided (working):** stopped the repulsion-only confirmation's extra pool tasks and the sticky local
  recommendation on seeds 1 and 3 to free the runner; ORC's own rows of the unchanged cell serve as the base on the
  confirmation seeds (DEC-627); four decisions recorded (DEC-626 to DEC-629).
- **Unsure / blocked:** years 5 and 10, which the request's headline counts, need the ORC plan; the first tuning
  batch's decision logs overwrote one another (their rows are fine); proposed s15's fixture doesn't reproduce its
  failure on main; the runner's stand-in rows drift from ORC's in the last bits (no lean on seeds 0 to 3).
- **Next:** Sterling submits `STALL_PLAN.md` from an approval-gated ORC session; then a recommendation rule that
  follows the search (the gap is 7 points at year one).
- **Time:** agent about 5.5 h on diagnosis, fixes, runner rows, the Cholesky fix and the report; person hands-on 0 h.

## 2026-12-29: agent run, issue 84, Rob's call of 2026-12-28: cold-wall experience and the e-beam catalyst module ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/52423130610), PR 110)

- **Asked for:** Sterling, on [issue 84](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/84):
  record Rob's cold-wall experience (relayed, a paraphrase) as evidence on DEC-301 and DEC-340 without accepting
  anything; list what could be coated and short or arc in options A, B and C and say what carries over at near 1 atm
  with no plasma; look for uptime or idle-time data and show how forests a year and cost move if the cold-wall cell
  is down more; trim the questions for Rob. Then compare four ways to join e-beam catalyst deposition to the loop
  (robot through air, sealed carrier, vacuum link, gun in the growth chamber) on cost, cycle time, contamination and
  what the loop can change; what air exposure does, from the literature; what the loop gains from per-coupon films
  against pre-made lots in the twin (the optimized search of PRs 107 and 108, 12 seeds an arm, and random search);
  whether the evaporator fits option C's layout, the robot's reach, power, vacuum and safety; and one recommendation
  with costs by category. One figure of the recommended layout and sample flow. A background sub-agent watched the
  issue every 2 minutes for follow-ups (none came).
- **Changed:**
  - `design/growth/options/cold-wall-experience/` (new): README (parts that could be coated, by option; which of
    Rob's problems carry over; published uptime proxies; the sensitivity sweep), `availability.py` (operations model
    plus an unplanned-cleaning fault, 200 simulated years a case), `figure.py`, `out/` with its manifest.
  - `design/substrate/catalyst-module/` (new): README (four arrangements, why the gun cannot share the growth chamber,
    air exposure, the twin, the fit, the recommendation), `arrangements.py` and `out/arrangements.*` (parts by
    category, the request with and without the evaporator), `figure.py` and `out/layout_flow.png`, `twin-lots/` (48
    campaigns, the lots' ceiling, figure, manifest), `fit/` (plan check, reach replay, room needs, manifest) and
    `schedule/` (one robot serving the tube and the evaporator: time in air, tube idle, robot load; manifest).
  - `research/edison/2026-12-29-rob-call/` (new): four Edison tasks with every artifact, manual searches, 43
    references, the synthesis.
  - Records: DEC-204 (new, agent-proposed); Rob's experience and preference appended to the evidence of DEC-301,
    DEC-340, DEC-202 and DEC-304; REQ-204 (minutes in air logged); RISK-206, RISK-207, RISK-354, RISK-355, RISK-957
    (new); RISK-343's evidence (the fit check).
  - `outreach/rob-cold-wall-reply.md`: four questions for the January meeting (cringe-filter 0 findings); question 4
    now names the twin's result; a note on the room for Sterling.
  - `design/substrate/README.md`: the stale budget bullet (the evaporator now takes the high end over $1.4M) and a link
    to the catalyst module. `design/lab-layout/site-requirements.md`: section 11 (the evaporator's room, power and
    floor needs, only if funded) and question 5. `docs/overview.md`: a section for this run.
- **Found:**
  - Deposits on wiring carry over to A and B (heater element, leads, beads, thermocouple and connector sit in the
    gas); plasma arcing does not (near 1 atm, 20 V at most in the gas, no gas breaks down below 137 V); an arc at an
    opened lead can hold at 13 to 20 V, so RISK-354 proposes a 12 V limit on the heater supply. Option C has no heater
    wiring in the gas.
  - No published comparison of hot- and cold-wall uptime; the nearest proxy (a 1989 survey) gives cold-wall epitaxy
    67 % available against 87 % for diffusion furnaces, mixed with other differences. One unplanned cleaning every
    125 hot hours costs 8.9 % of the tested forests (5,160 against 5,661 a year).
  - No study isolates an air-break penalty on forests; BYU's recipe already goes through air, and today's plan keeps
    cleanroom coupons in air for days. Nitrogen with 1 ppm O2 still oxidizes 1 nm Fe within minutes. E-beam guns need
    high vacuum, so a gun in the growth chamber is ruled out.
  - Twin: per-coupon films find no taller forest than ten lots in 140 runs (qLogNEI 72 % against 69 %, paired median
    -1.1 points, p = 0.85; random 15 % against 16 %); the best lot already grows 97 % of the tallest forest.
  - Fit: option C alone needs about 6.0 × 5.1 m and C with the evaporator about 8.4 × 5.1 m, against 6.0 × 4.65 m
    drawn; the evaporator adds a 208 V three-phase circuit and a floor-rating question. The robot reaches the tray;
    one finger clearance is 1.29 mm against the robot model's 1.5 mm (a 1 mm change to the tray's reliefs gives 2.29
    mm; not made).
  - Schedule (simulated): batches of 2 coupons and a witness, started about 15 min ahead, keep every coupon under
    120 min in air (worst 68 and 92 min at C's fast and slow ends) with the tube idle no longer than with cleanroom
    coupons; the robot is busy 41 % and 25 % of the time (23 % and 14 % without the evaporator). Batches of 3 coupons
    send a third of the coupons over 120 min at the slow end, so DEC-204 now says batches of 2.
  - With option C the request is $996,201 to $1,502,298 with the evaporator ($102,298 over $1.4M at the high end) and
    $859,476 to $1,320,924 without it.
- **Decided (working):** DEC-204, agent-proposed: propose the separate robot-served module (arrangement 1) as its
  own budget line, justified by the catalyst questions and the cleanroom work it removes; move it to a later phase
  first if quotes or the room say no; keep the vacuum link for later; no nitrogen carrier; no gun in the growth
  chamber. DEC-301 stays open and DEC-340 stays proposed.
- **Unsure or blocked:** Rob's systems ran at low pressure, so how fast carbon builds on A's wiring near 1 atm is
  unmeasured (POC-302). The twin's catalyst response comes from the literature, not this instrument. The fit is plan
  view only (no heights, no swept volume, no drive times), the schedule simulation assumes the drives (1.2 min) and
  leaves out charging and faults, and the evaporator's flipper is still not modeled (RISK-203). The six quote-only evaporator items carry $60,000 to $93,000 of its parts.
- **Next:** Sterling: accept, change or drop DEC-204; send the evaporator quote drafts; ask Facilities section 11's
  questions. Rob (January meeting): the four questions. The tray's finger-relief change and a rerun of the evaporator
  CAD checks; a split-batch air-exposure test in the first build.
- **Time:** about 3 h 20 min of wall clock (01:14 to about 04:35 UTC), inside the 6 h box, with four background agents
  (literature, twin, fit, watcher); the twin used 4.96 CPU-hours and the schedule simulation 2 s.

## 2026-12-29: agent run, issue 72, ORC session: the twin's reruns with the fixed BO submitted, the stand-ins' decade and the `c70` year redone, the old array fetched ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/52413025014))

- **Asked for:** Sterling, on [issue 72](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/72), in an
  approval-gated ORC session: submit plan A (`FIX_PLAN.md` tiers 1 and 2), plan B (the stand-in rows of
  `ENGINE_PLAN.md`) and a cut of the `c70` plan (the 9 missing one-year `ei~opt` rows, plus the old search on all 12
  seeds and the new on seeds 0, 1 and 3 again), each from a worktree at its plan's commit, after a smoke job each and
  a file-count check; fetch array 16646278 (the old code's qNIPV rows) as the "before" record; bring back what
  finishes under the provenance rules; if B and C finish, update the report's tables, `videos.md` and
  `PROVISIONAL.md` with random search everywhere, comparing ORC rows only with ORC rows. A background sub-agent
  watched the issue every 2 minutes for follow-ups (none came).
- **Changed:**
  - `twin/orc/twin_orc.py`, `orc.sh`: `orc.sh submit` makes worktrees only for the tiers and jobs it submits (`TIERS`,
    `JOBS`), and with `TWIN_SPARSE` they are sparse (`twin/orc/sparse-worktree.txt`, `sparse-c70-rerun.txt`).
    `twin_slices.sbatch` runs the GP check without the decision-log variables (`ab5159a`), and `records.py` reads a
    fetch folder's `MANIFEST.csv` by `path` or `file`.
  - New plans: `twin/orc/c70_ei_plan.py` and `twin/out/bench/plans/c70-ei-1y-orc.json` (C, 24 rows), and
    `engine-search-standin-extra.json` (B's arms without an acquisition search, 64 rows).
  - `twin/orc/session-2026-12-29/` holds the setup, smoke, submit, watcher, packing and archive scripts and
    `copies.csv`; `twin/orc/session-2026-12-29.md` is the session's record.
  - Fetched, each with its record folder under `twin/out/bench/orc/` (manifests, sha256, PROVENANCE, logs):
    - D's 10 rows (`twin/out/bench/runs/*.slice-twin-window-1y-qnipv-*.jsonl`);
    - B's 128 rows (`twin/report/out_engine_fix/rows_orc/`);
    - C's 24 rows (`*.slice-c70-ei-1y-orc-*.jsonl`);
    - A's 28 tier-2 rows (`fix_child6.slice-twin-fix-chain-*.jsonl`);
    - the decision logs of A's tier 2, B and C, and a snapshot of A's checkpoints.

    `BUNDLES.csv` and `MANIFEST.csv` are regenerated.
  - `twin/report/search_fix.py`: its page wording moved into `TEXT`, and the row globs are arguments; its page is
    unchanged byte for byte. `search_fix_orc.py` (new) writes `twin/report/out_engine_fix/orc/` (tables, the
    comparison table, summary, four figures).
  - Pages updated: `twin/report/README.md` (the engine-fix section's ORC part, the comparison table with both searches
    and random search, the banner), `out_engine_fix/README.md`, `videos.md` and `twin/PROVISIONAL.md`. The folder's
    manifest is rewritten.
  - `decisions/decisions.csv`: DEC-622 to DEC-625.
- **Found:**
  - Card `twin_2` of the narrated videos changes in three numbers (ORC rows only, with each pick optimized):
    - the cell gets within 5 % of the tallest forest in 0 of 16 seeds in ten years (the card: 6; the furnace with a
      bubbler 14 of 16, random search 0);
    - its best recipe at year 5 is 87 % (the card: 88 %; paired -2.7 points, -4.5 to -1.2);
    - log EI from day 0 reaches 86 % in a year with a model off by 287 % (the card: 96 % and 157 %; paired -9.3
      points, -16.2 to -3.7).

    So the card's "another rule reaches 96 % in a year" no longer supports "the gap is how the cell picks recipes".
  - ORC reproduces the runner exactly: all eight stand-in arms 16 of 16 seeds over the years both cover, C's 12
    old-search rows against child 5's published reports, and its 3 new-search rows against the runner's. So the
    published old-list numbers stand.
  - Over the decade the new search's extra model error fades on furnace recipes (+4.4 points at year 10, -6.1 to
    +15.2) but not over all inputs (+11.2, +1.0 to +20.3). Every optimized pick still scores above the list's best on
    the same model (285,288 of the cell's).
  - Tier 2's first look (cell, both fixes, 14 of 16 seeds): 56 % of the year growing, 3,432 tested forests, $24 a tested
    forest without capital, the same as the card `twin_1` numbers (a cross-machine comparison).
  - Four tier-2 rows fail at the sparse GP's first fits, the bug the report describes for child 5's seed 1. Child 6's
    old-code rows failed on the same seeds; `twin/bench.py`'s jitter retry covers only the campaign engine's rows.
  - Tier-1 job 9 (UCB, seed 4) took about 25 CPU-minutes a pick in its first decision (py-spy), and peaked at 5.2 GB.
  - Array 16646278: 10 rows completed in 40 to 68 h at 82 to 93 GB, and seeds 1 and 2 timed out at 72 h with nothing
    written; kept as the "before" record.
  - Core-hours by 04:39 UTC: 141 CPU (234 billed: ORC bills memory, 2 units an hour for 8 GB); B and C used about half
    their estimates.
  - Tests: the report's 14 and `test_orc_chain`/`test_slices`' 10 pass; ORC's checkpoint tests on an m12 node: 16 passed.
- **Decided (working):** DEC-622 to DEC-625 (how A was submitted under the file limits, A's memory, where a large
  decision-log bundle keeps its per-file list, how the report compares ORC rows); all agent-proposed.
- **Unsure / blocked:** A's tier 1 runs for days yet: the qNIPV rows to about 2026-12-31, the UCB rows to about 2027-01-10.
  Job 9 (UCB, seed 4) took about 25 CPU-minutes a pick in its first decision; if that pace holds it can't finish in
  its chain. Four of tier 2's rows need the sparse-GP fit fixed and a plan of their own. The twin-year pages and card
  `twin_1` are not redone: tier 2's rows only had a first look. No video was re-rendered.
- **Next:** a later ORC session fetches A as `twin/orc/session-2026-12-29.md` says (its chains, rows, decision logs
  and checkpoints) and publishes this session's bundles to Zenodo before the artifacts expire (about 2027-03-29).
  Sterling decides whether to re-render card `twin_2`'s changed numbers and whether to fix the sparse-GP fit.
- **Time:** agent about 3.8 h (01:10 to about 04:55 UTC), one background watcher sub-agent; person hands-on: Sterling's approval of the session (a verification code), nothing else.

## 2026-12-25: agent run, issue 72, the campaign engine's acquisition search fixed and the stand-ins' first year redone ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/51794937612))

- **Asked for:** Sterling, on [issue 72](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/72):
  finish the BO fix in `simulation/campaign/engine.py` (optimize each pick with `twin/acqopt.py`'s `SparseRun`, keep
  the old search selectable, show on the same fitted models that the new picks score higher and what a decision
  costs); time it, then redo what fits in order (child 6's BO stand-in arms old and new on the same 16 seeds, the
  videos' twin numbers, the `c70` rows), the rest as an ORC plan not submitted; a random-search arm for the cell;
  check the year-one claims with their uncertainty; rerun `twin/out/throughput`; update text, figures, manifests and
  `twin/PROVISIONAL.md`; keep every decision's log out of git; leave `FIX_PLAN.md` alone; list the video cards and
  lines that would change without re-rendering. A background sub-agent watched the issue every 2 minutes (no
  follow-ups came).
- **Changed:**
  - `simulation/campaign/engine.py`: `search_batch` (each pick optimized, the old list kept as `search="list"`, each
    pick's objective scaled to order one, `DecisionLog`); `campaign.py` and `twin/acqopt.py` (`SparseRun`'s `stripes`
    argument) to match; `twin/report/standin.py` (`~list` tag, `auto_random`); `twin/bench.py` (`C70_OPT_ARMS`,
    `engine_opt_1y`, `engine_opt_10y`); `twin/tests/test_engine_search.py` (new, 4 tests).
  - `twin/report/out_engine_fix/` (new, with its manifest): the stand-in rows, `summary.json`, `tables.md`, two
    figures, `videos.md`, a README; made by `twin/report/search_fix.py` (new). The interim outputs first committed
    under `twin/report/out/` moved there, so `twin/report/out/`'s manifest still covers only child 6's old-code
    outputs.
  - `twin/out/checks/engine_search/` (new): the same-model probes, `pick_cost.py` and its JSON, README.
  - `twin/orc/engine_plan.py`, `standin_engine.sbatch`, `ENGINE_PLAN.md` and two plan files (not submitted; the `c70`
    estimates calibrated on the rows the runner made).
  - `twin/figures/make_figures.py` (skips the folder's `MANIFEST.json` when writing `SOURCES.md`; it crashed) and
    `twin/figures/out/` regenerated after the throughput rerun (the PNGs byte-identical), with its manifest.
  - `twin/report/README.md` (new section, note, three sentences), `twin/PROVISIONAL.md`, the notes in
    `design/growth/options/twin-ops-cost.md` and both narrated videos' READMEs.
  - `twin/out/throughput/`: rerun (16 seeds, the grid and the decade): every row matches the committed one apart from
    its timing and code identity (counts exactly, floating-point sums to 5e-14 relative, from Python 3.12 to 3.14),
    and `summary.md` is byte-identical, so its numbers stand; its manifest is rewritten.
  - `twin/out/policies/MANIFEST.json`: re-stamped without regenerating (DEC-620; spot check:
    twin/out/checks/acqopt/grid.py truth2 qnipv, seed 0, 140 runs, rerun at d890d14 matches the committed row in every
    field but timing, code identity and versions).
  - Decision logs (out of git): pre-release `engine-search-decision-logs-2026-12-25` (1,324.6 MB, sha256
    `c4063012...`), and a later bundle with the `c70` logs of seed 3, and seed 2's first 183 of 204 decisions (132.7
    MB, sha256 `25508301...`).
- **Found:**
  - No conclusion flips. After a year the cell's best recipe is 83 % of the maximum with each pick optimized against
    86 % on the old list (-3.5 points [-6.2 to -0.9], 16 seeds); it trails the bubbler furnace by 10.1 points seed by
    seed. Its model error on held-out furnace recipes rises from 51 % to 69 % (+15.9 [+8.9 to +23.6]), still far below
    the hand-run furnace's 155 %.
  - Every optimized pick scores higher than the list's best on the same model (54,960 of 54,960); whole batches too,
    on every probed decision. The optimized qNIPV picks sit near the box's bounds (43 % of inputs within 0.02, the
    list 6 %), fewer runs give testable forests, and the best recipe lags after the switch to EI (45 % against 67 % at
    day 200) without fully catching up by day 365.
  - Random search: 52 % of the maximum after a year, model error 39 %; over ten years within 5 % in 0 of 16.
  - The furnace's optimizer with the new search (16 seeds, 2 years): its model misses its own held-out recipes by a
    median 48 % against 35 % on the old list (a quarter of seeds above 117 %), and its best recipe is 13 % against
    15 %.
  - The engine's log-EI year with the new search (`c70_ei~opt`), 3 of 12 seeds, 41 to 82 min a row on the runner (two
    at a time): seed 0 best recipe 89 % against 85 % on the old list, model error 182 % against 133 %; seed 1 82 %
    against 88 %, 303 % against 148 %; seed 3 84 % against 95 %, 14,714 % against 145 %. Seed 2 was stopped at its
    183rd of 204 decisions when the run ran out of time (its partial log is in the later log bundle). Too few to
    compare; the other 9 seeds are in the ORC plan.
  - Tests: none failed. The new `twin/tests/test_engine_search.py` 4 passed; `test_acqopt` and `test_slices` 10;
    `test_smoke` and `test_pending` 19; every quick `test_policies` test (56, over three runs, the 6 sparse-arm ones
    included); `test_repro`'s 12 quick tests and its slow `c70` row bit-for-bit test; the report's tests 14.
    `check_all.py`: 97 pass, 8 skipped (no CadQuery environment for the CAD and interface checks; the control tests'
    dependencies missing), 1 fails: `simulation/power-utilities/out`'s manifest, stale since PR 104 changed
    `bom/bom.csv` on main (this branch doesn't touch `bom/`).
- **Decided (working):** DEC-614 to DEC-621 (the search, the objective scaling, the mode tags, the horizons and the
  ORC plan, random search, what the report says about the cell's picking, where outputs and manifests go, where the
  logs are kept); all agent-proposed.
- **Unsure / blocked:** the cell's years 2 to 10 with the new search (so the decade's "within 5 %" counts, the year-5
  best recipe and the animation past year one), the engine's log-EI year with the new search beyond the 3 seeds made
  here, the rest of the `c70` grid and child 6's twin year are not redone; every page keeps its provisional note.
- **Next:** Sterling reviews the PR and decides whether to submit `twin/orc/ENGINE_PLAN.md`; a later run re-renders
  the videos once the decade is redone.
- **Time:** agent about 6 h (13:50 to about 19:40 UTC), one background watcher sub-agent; person hands-on 0 h.

## 2026-12-25: agent run, issue 72, the BO fixes measured, child 2's results redone, ORC plan re-cut ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/51758137883))

- **Asked for:** Sterling, on [issue 72](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/72): finish
  the BO fix from the stopped retry run (start from `cdc6116`, check steps 1 to 3 rather than redo them), rerun the
  lost truth2 grid (12 seeds an arm, old against new, plus random, Sobol and conventional), commit rows and refresh
  the comment every 30 min, show each fix alone (the pending fix with facility rows: `~recipe`, `~list`, `~old`,
  both), then steps 5 to 7 (redo what fits with random search in every table and plot, narrow the provisional
  notes, save the decision logs, re-cut the ORC plan without submitting it, run the slow checkpoint tests, the twin
  tests and `check_all.py`, report the BoTorch cross-check). One follow-up (09:14): merge `main` (PR 106's notes),
  keep this branch's wording, drop the warning in `twin/policies.py`, keep `engine.py`'s, and list which warned posts
  and files now have redone results. A background sub-agent watched the issue every 2 minutes.
- **Changed:**
  - `twin/out/checks/acqopt/`: the 132-campaign truth2 grid (`grid_truth2/`), its paired effect
    (`effect_truth2.{md,json,png}`), the decision-log summary, the timing ratios, the facility rows for each fix
    alone (`facility_modes.py`, `facility_modes/`, `facility_effect.py`, `facility_effect.{md,json}`,
    `facility_pending.png`), the BoTorch cross-check data and summary (`botorch_summary.py`), UCB's decision costs,
    `pace_both.json` with UCB, and the README for steps 2 to 7.
  - `twin/POLICIES.md` and `twin/out/policies/`: child 2's truth table and figures redone with both fixes (7 arms;
    the physics-mean GP arm moved to ORC), `SOURCES.md`, `env-freeze-truth2.txt`, `MANIFEST.json`.
  - `twin/PROVISIONAL.md`: statuses narrowed. Merged `main` (PR 106) as asked.
  - `twin/orc/FIX_PLAN.md` and `twin/out/bench/plans/twin-fix-chain.json`: the plan, re-cut after the merge.
  - `twin/tests/test_policies.py`: the per-arm speed test times CPU seconds, 180 CPU-s (DEC-699).
  - `twin/out/battery` and `twin/out/records` manifests rewritten after regenerating (battery byte for byte;
    records differ only in last-digit floating point).
  - Decision logs (out of git): pre-release `twin-fix-decision-logs-2026-12-25` (96.4 MB, sha256 `28dff12c...`).
- **Found:**
  - No ranking or recommended arm changes. The optimizers gain 3 to 6 points of height on child 2's truth, each
    interval including zero; UCB's model error rises by 0.10 [0.04, 0.17]. qLogNEI still leads on height and
    qNIPV-then-qLogNEI is still closest to both goals.
  - In the facility the pending fix cuts the pending set from about 131 runs to 2 a decision; alone, it raises
    qNIPV's recommendation by 6.7 points [0.5, 13.2] over 20 operating days (11 seeds). The search fix shows no
    clear effect there on 5 seeds (qNIPV's model error slightly worse, +0.033 [0.005, 0.062]).
  - BoTorch's `optimize_acqf` finds the same picks as the twin's search about half the time, and is higher as often
    as it is lower, at 1.7 to 2.7 times the CPU.
  - UCB decisions with both fixes are expensive: 1,564 CPU-s at the facility's opening backlog, 1,200 at 400 results.
    A one-year UCB row: about 279 m12 hours (was about 20,900); qNIPV about 48 (was 69.5).
  - Tests: slow checkpoint tests 3 of 3 passed with the new search; twin tests 159 of 172, the 13 failures all the
    one-minute wall-time speed test (fixed, DEC-699; all 26 arms pass the new budget). `check_all.py`: 96 pass, 7 skipped (CAD, no
    CadQuery), 2 stale manifests (`simulation/power-utilities/out`, stale on `main` too; `twin/out/throughput`).
- **Decided (working):** DEC-697 (how each fix's effect is measured), DEC-698 (keep the twin's search for now),
  DEC-699 (the speed test's budget); all agent-proposed.
- **Unsure / blocked:** the virtual-lab table, child 6's report, the stand-ins and the narrated videos rest on the
  old code until ORC or a later run redoes them; `twin/out/throughput`'s manifest is stale (its 16-seed decade rerun
  did not fit); `simulation/power-utilities/out`'s manifest is stale on `main` too (`bom/bom.csv` changed).
- **Next:** Sterling reviews the PR and decides on submitting the plan's tiers; a later run redoes child 6's twin
  year and the stand-ins once `simulation/campaign/engine.py` gets the same search, and re-renders the videos.
- **Time:** agent about 5.3 h (08:51 to about 14:15 UTC), one background watcher sub-agent; person hands-on 0 h.

## 2026-12-23: agent run, issue 72, checkpoints for the exact-GP twin rows ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/51260036218))

- **Asked for:** Sterling, on [issue 72](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/72): one PR
  into `main` adding checkpoints to the exact-GP twin rows, so a row can stop at a Slurm limit and carry on in the
  next job (the 12 UCB one-year rows were held at 167 to 834 h each). (1) Time UCB and qNIPV rows before and after
  the memory fix on one CPU, say where the time goes, update the hours a one-year row takes, take speed-ups that keep
  rows bit for bit and list the others. (2) Checkpoint and resume, atomic, refused on another code tree, plan or CPU,
  on an interval and on Slurm's warning. (3) Prove it bit for bit, with tests, sizes and costs. (4) `orc.sh` chains
  jobs, stops on no progress, counts core-hours, keeps every checkpoint; is `standby` usable? (5) Re-cut the 12-row UCB
  plan but don't submit it; are the running qNIPV rows (array 16646278) comparable? A background sub-agent watched
  the issue for follow-ups every 2 minutes; none came. No ORC access in this run; array 16646278 was not touched.
- **Changed:**
  - `twin/checkpoint.py` (new): a journal of every lab-to-policy call with a by-value digest and the policy's pickled
    answer, the policy's state without GPyTorch's prediction caches, the global random states and the timings;
    atomic writes keeping the previous file, every checkpoint kept as a hard link; refused on another code tree,
    plan, CPU model, pin or library version; saves every 30 min, on SIGUSR1 or SIGTERM, a stop file or a deadline.
    `twin/bench.py` opens a row's journal when `TWIN_CKPT_DIR` is set (binding it to the facility through
    `checkpoint.bound`, which leaves `twin/campaign.py` and the manifests that read it alone), records suspended rows
    and exits 3. Tests: `twin/tests/test_checkpoint.py` (6 quick, 3 slow).
  - ORC: `twin_slices.sbatch` runs chained plans (a lock per plan job, a gate, the successor queued at the start,
    the deadline from the job's time left, Slurm's USR1 to a stop file, the bench in the background);
    `twin_orc.py` gained `chain`, `chain-gate`, `chain-status`, `ckpt-progress`, `seconds`, and lists checkpoints in
    `CHECKPOINTS.csv` and `PROVENANCE.json`; `orc.sh` gained chained submits, `chain-next`, `chain` and `pack-ckpt`;
    `twin/ci/twin_slices.py`'s manifest knows suspended rows. `twin/orc/chain_plan.py` re-cuts a plan as chained;
    `twin/orc/CHAINS.md` says how to run one. Tests: `twin/tests/test_orc_chain.py`.
  - Evidence: `twin/out/checks/pace/` (README, probes, data, `pace_model.py`, `pace_1y.json`, `pace.png`).
  - The UCB plan re-cut as `twin/out/bench/plans/twin-window-1y-ucb-chain.json` (not submitted).
- **Found:**
  - Rows stopped and resumed at several calls, killed with SIGKILL between checkpoints, or stopped by SIGUSR1 come
    out bit for bit as the uninterrupted row; so does a three-job dry run of the batch script with stand-ins for
    `sbatch` and `squeue`. A checkpoint is 0.07 to 0.15 MB near day 103 and about 4 MB for a year's state, written in
    0.01 to 0.5 s; resuming re-simulates the lab in 0.6 CPU-s at day 101.
  - The memory fix: qNIPV to day 128 on one CPU, identical hash, 807 to 690 CPU-s, 11.3 to 1.6 GB, the last
    decision 58.8 to 28.0 s. No further speed-up keeps rows bit for bit.
  - **`Policy.inflight()` never clears a landed run:** it compares the proposal with the history's measured
    catalyst film, off by about 0.01 in 96 % of runs. About 425 runs count as in flight at day 120 and 4,230 at day
    365, and every exact-GP decision conditions on them. That, not the data, sets the pace: a one-year qNIPV row
    about 70 m12 hours, a UCB row about 21,000, with one UCB decision longer than a 72 h job past about day 258. With
    landed runs cleared, both would take about 5 to 7 hours, but every exact-GP row would change.
  - `standby` works with checkpoints for rows whose decisions are short (qNIPV), not for UCB on this code.
- **Decided (working):** DEC-691 (the journal), DEC-692 (the chain), DEC-693 (hold the UCB plan), all
  agent-proposed.
- **Unsure / blocked:** the pace model extrapolates past the measured pending counts (UCB's largest is day 104's);
  ORC's standby preemption mode was not checked; the runner-to-m12 factor (1.73) was measured on another runner CPU.
  `check_all.py`: `simulation/power-utilities/out`'s manifest is stale on `main` (`bom/bom.csv` changed in PR 104).
- **Next:** Sterling decides on the in-flight finding (fix and rerun the exact-GP rows, or keep the rows as they
  are); then the UCB plan is re-cut on that code and submitted from an ORC session.
- **Time:** agent about 2 h (05:52 to about 07:50 UTC), with one background watcher sub-agent; person hands-on 0 h.

## 2026-12-23: agent run, issue 72, three clean-ups after PR 102 ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/51214970147))

- **Asked for:** Sterling, on [issue 72](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/72): one PR
  into `main` with three clean-ups after PR 102. (1) Find and fix the exact-GP arms' memory growth (the brief's 6.3 GB
  at day 120, about 180 GB at a year and 2,300 GB at ten), show rows bit for bit the same before and after on the same
  CPU, memory against simulated days before and after, update the brief's memory and size estimates (is the exact-GP
  decade feasible?), and keep issue 84's one-year reruns compatible. (2) BOM line G81a to M4 x 14 for the LabJack T7's
  floor keyholes, with the CAD and the build steps, so the growth assembly's step 3 passes. (3) Regenerate the four
  stale manifests PR 102's report lists with their scripts. Run `check_all.py` in full. A background sub-agent
  watched the issue for follow-ups every 2 minutes; none came.
- **Changed:**
  - **Memory** ([79aed59](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/commit/79aed59)): every
    GPyTorch module registers one of its own bound methods as a `load_state_dict` hook on itself, so each model,
    likelihood, kernel and marginal likelihood is a reference cycle. Under Python 3.14 the cycle collector never
    reached them during a row, so each replaced `SingleTaskGP` stayed alive with its prediction caches (the n-by-n
    covariance and its Cholesky factor): 31 models and 3,716 MB of tensors by day 118 in qNIPV seed 0.
    `twin/surrogates.py` now releases the replaced model's caches and collects at the end of every `ExactGP` and
    `TwoOutput` fit (`release`). `twin/tests/test_memory.py` (6 tests) passes on the fix and fails 5 of 6 on the old
    code. Evidence: [`twin/out/checks/memory/`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/tree/4f5cad9/twin/out/checks/memory)
    (README, probe, traces, rows, figure, policy-grid replays).
  - **Sizing and brief** ([4f5cad9](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/commit/4f5cad9)):
    `twin/sizing.py` caps an exact-GP twin row's peak at its arm's one-plan peak (`decision_cost.json`: 3.9 GB
    qNIPV, 4.2 GB UCB); `python -m twin.bench size` regenerated `twin/out/bench/sizing.*`; `twin/orc/brief.py`
    rewrites the memory bullet and `BRIEF.md` is re-rendered. `MEM` for the one-year exact-GP plan goes from 904G
    to 24G, the exact-GP decade from 11,688G to 24G, the as-is year from 584G to 24G and the smoke plan from 368G
    to 24G (step 2 keeps its 32G floor). CPU estimates are unchanged.
  - **`twin/out/policies`** ([2585ec7](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/commit/2585ec7)):
    its manifest was stale (it lists `twin/surrogates.py`). Seed 0 of all seven exact-GP arms replayed with the fix;
    `policies_regret.py` rewrites every file byte for byte from the committed rows; SOURCES.md says so; new manifest.
  - **T7 screws** ([f5ec365](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/commit/f5ec365)): G81a is
    McMaster-Carr 92095A193 (M4 x 0.7 x 14 mm button head, 18-8, $11.77 for 50, read 2026-12-23 through the lab
    Pi). `design/growth/cad/groups/controls.py` stands the two screws in the shelf at the keyhole lobes with 5.5 mm
    of thread and cuts head room in the T7's floor; step 3 turns the screws in first, lowers the T7 over the heads
    and slides it 7.6 mm into the lobes; `check_assembly.py` learned a multi-segment `path` for that move. The
    library T7 (`cad/library/labjack/T7/build.py`) was left alone so its other users' manifests stay current.
    Rebuilt with their scripts and new manifests: `design/growth/cad/out` and `cad/img`
    ([eed7897](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/commit/eed7897); gas tables and parts
    list byte-identical), `design/growth/build/img` and `ASSEMBLY.md`
    ([35578d7](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/commit/35578d7)). The screws sit under
    the T7, so their label hid the T7's: a step entry's new `label_with` names them on the T7's label ("B3, H80";
    [dfb809a](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/commit/dfb809a)). `bom/summary.md`,
    `requirements/trace.md` and `design/growth/bom-summary.md` regenerated (the BOM total moves $2 to $3); the
    overview's growth total follows.
  - **Manifests:** `twin/econ_out` ([82f9239](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/commit/82f9239):
    capital $56,608 to $67,923 a year, year-2 cost per tested forest $31 to $33, a 1,000-forest dataset $37k to $40k),
    `proposal/strategy/out` ([510a26b](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/commit/510a26b):
    the custom indenter $17,056 to $26,192 with FB2's shop hours, DEC-185; four documents updated) and the option C
    sweep figures ([68a2ca5](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/commit/68a2ca5): PNGs
    byte-identical; the clip made from them too, its manifest refreshed at
    [463c7e7](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/commit/463c7e7)).
  - **Integrated animation** ([0ce0e56](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/commit/0ce0e56)):
    stale after the BOM and step 3 changes, re-rendered with its script (7,465 frames, 3,760 s): 134 of 134 moves
    now meet the visibility targets (growth step 3's H80 was at 62 %; the screws now go into the open shelf). The
    overview says so.
- **Found:**
  - Same row hash before and after on the runner's CPU (AMD EPYC 9V74), exact-GP qNIPV with the daily plan: seed 0 to
    day 120 (`23073f84…`; peak 6.50 GB before, 1.59 GB after) and seed 1 to day 95 (`3fbd55cc…`; 12.12 GB before,
    1.57 GB after). Seven exact-GP arms on the stub lab: identical proposals and fitted hyperparameters for 30
    decisions. Side by side, the fix cost about 5 % more CPU (one `gc.collect()` a fit).
  - The exact-GP decade is no longer kept off ORC by memory (about 4.2 GB a row), but by CPU: a qNIPV decade row is
    about 120 ORC core-hours (5 days on one core, about 13 if 2.6 times low), a UCB decade row about 6,200 (260 days).
  - Issue 84's one-year reruns: the fix changes no row, only the peak a row records, and `python -m twin.repro row`
    replays their rows on the fixed code. Their plans run from their own code tree; a plan cut on `main` before this
    merges must be cut again (`orc.sh submit` enforces it).
  - Policy grid: six exact-GP arms on the virtual lab replay their committed rows exactly under Python 3.14.4 (made
    under 3.12.16). qNIPV then qLogNEI matches in its curve but logs fewer fit seeds, since 2d4786c (before the fix).
    qLogNEI on child 2's truth differs from its row from the first batch, with or without the fix: child 2's truth
    computes differently on this runner's Python or CPU. Not explained here.
  - Pre-existing: under Python 3.14 (forkserver workers), `python twin/policy_loop.py --arms hybrid_ucb` fails in
    its workers because `twin/calendar.py` shadows the standard library's `calendar`; `python -m twin.policy_loop`
    works.
- **Checked:** `check_all.py` in full with the CAD environment (02:57 to 04:17 UTC, from 2585ec7 as later commits
  landed): 103 checks, 99 pass, 3 fail, 1 skipped. Every BOM, CAD model (growth, in-situ, mechanical, robotics,
  safety, substrate), assembly replay (growth, step 3 included, and in-situ), interface, vendor, safety, bibliography
  and memo check passes; trace has 0 errors (2 old warnings, SQ-72 and SQ-73). The three fails are manifests:
  `design/integrated/out` (re-rendered afterwards, above), `simulation/power-utilities/out` (below) and
  `simulation/coupled-cht/options/sweep-c/out/clip`, stale once its figures were regenerated (rebuilt
  byte-identical, manifest refreshed). After those, 73 of 74 manifests pass; the one left is the power budget's.
  The skipped control tests ran in the CAD venv with pytest, jsonschema and event-model added: 104 passed. Twin tests: 141 of 142; the failure is `test_every_arm_runs_20_decisions_under_a_minute[qnipv_botorch]`,
  116.5 s under load (it failed the same way in PR 102); run again side by side it took 60.0 s on the fixed code
  and 65.1 s on the code before the fix.
- **Decided (working):** DEC-391 (the T7 keyhole mount: M4 x 14, 0.4 mm head gap, slid toward the front left),
  DEC-690 (release and collect in every exact-GP fit; the sizing cap), DEC-185 (FB2 whole in the custom indenter's
  cost). All agent-proposed.
- **Unsure / for Sterling:**
  - `simulation/power-utilities/out` stays stale: its inventory scan stops, by design, while 81 powered-looking BOM
    lines and 54 options have no device row. Regenerating it needs those rows written first.
  - The integrated animation plays each growth part along its one `insert` direction, so the T7 comes straight
    down onto its seat; its 7.6 mm keyhole slide is checked (`check_assembly.py`'s `path`) but not drawn. Teaching
    `animate_assembly.py` the `path` would show it.
  - Measure the 0.4 mm head gap and the 3 mm head room on a real T7 before the build.
  - `cad/library/labjack/T7/build.py`'s comment says `TAB_T` is used by `controls.py`; it no longer is.
  - `media/parts-kit/out/kit.json` and its growth steps still list 92095A190 (no manifest; the kit's own script
    rebuilds it with its clips).
  - Option C sweep figures: the ORC brief's step 6 analysis (coupon refit and growth on the grid) was not run.
  - The sparse-GP arms were not changed; their decade rows still peak at 12 to 20 GB.
  - The `calendar` shadowing above: one line in `policy_loop.py` (drop its own folder from `sys.path`) would fix it.
- **Next:** the power budget's device rows; `path` in the integrated animation; issue 84's ORC rows.
- **Time:** agent about 5.5 h (memory probes and replays about half, CAD rebuilds and checks the rest).

## 2026-12-23: agent run, issue 84's ORC session: `transc1` fetched, the twin's qNIPV one-year rows rerun ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/51214969545))

- **Asked for:** Sterling, on issue 84:
  - fetch option C's transients (`transc1`) before the scratch purge;
  - then rerun the twin's 24 exact-GP one-year rows with enough memory and time. Not the decade plan or tier 2,
    and post the estimate and wait if past 5,000 core-hours.
- **Changed:**
  - `simulation/coupled-cht/options/transient-c/orc/results/transc1/`: the fetch records, the brief's step-5 files
    (`out/`, `cases/`), `compare/`, `partial-post/` and the session's ORC scripts;
  - `transient-c/orc/compare_transc1.py`;
  - `options/orc-session-2026-12-23.md`;
  - `twin/orc/session-2026-12-23.md`, with `pace_1y.py`;
  - `outreach/twin/orc-long-qos-request-2026-12-23.md`, a draft, not sent.
- **Found:**
  - Nothing was purged. 9 bundles (38,031 files, 6.2 GB) were checked and copied to Box, OneDrive and two-key
    artifacts 01 and 02; the new post step's 3 bundles went to artifact 03.
  - No window failed to converge. 7 runs hung in their last window until Slurm's limit, about 720 core-hours.
  - `tc.sbatch` never post-processed the one-way runs, and its `.meta` copies lack the stress summaries (a `cp` name
    clash).
  - Implicit coupling moves no answer by 2 K or 0.3 MPa. ORC's explicit 4 s run matches the runner's within 0.24 K.
  - The medium-mesh case isn't worth its 130 core-hours.
  - The old 24 twin rows all hit the time limit, none the memory limit. A UCB one-year row needs at least 167 h.
- **Decided (working):**
  - qNIPV rows at 3 days and 320 GB on m12 zen3 (array 16646278); the UCB rows held.
  - The missing post steps ran in a shadow campaign of links, so nothing was written into the old campaign.
  - The group scratch root was scrubbed from 32 repo copies; it is still in commit `3ca7faf`.
- **Unsure / blocked:**
  - Whether 72 h is enough for qNIPV: the old rows' memory at 24 h hints at a sharp slowdown past day 200.
  - UCB needs the `long` QOS, checkpoints or a shorter horizon (Sterling).
- **Next:**
  - Fetch 16646278 within days of its end.
  - A Zenodo record for `transc1` (artifacts 01 to 03; redact the group path in `transc1partial`'s provenance files).
  - A watchdog and `max-time-windows` in `coupled.py` before the next coupled campaign.
- **Time:** agent about 1.2 h (03:36 to 04:50 UTC); person hands-on none.

## 2026-12-18: agent run, integration of the open PRs into one PR to main ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/50246075952))

- **Asked for:** Sterling, on PR 70: one integration branch from `main`, `claude/integrate-2026-12-18`, and one
  PR into `main` listing every source PR, merged in this order with merges only: PR 42 (with the MLIP fetch, PR 82);
  PR 70 (with PRs 78, 85, 86 and 88); the twin stack (PRs 73 to 77, 80, 81, 99); the coupled model on ORC (PRs 83,
  100); the option C stack (PRs 87, with PR 91's gas ends, then 89, 90, 92, 93, 94, 101); then PR 46 and PR 65 if
  still useful. PR 79 left out (another session's).
- **Merged:** all 21 source PRs; every head is an ancestor of the branch. PR 65 is kept as the record of the v2
  video (`media/narrated/2026-12-12/`, with a superseded note); PR 46's visibility-planned animation is kept
  (`design/integrated/visibility.py` is cited by `design/build-animations/`). PR 79 was already on `main`
  (2026-12-17). PR 98 (the claude-orc seat retry) was not in the request and stays separate.
- **Conflicts, by hand:**
  - Records (`decisions.csv`, `risks.csv`, `requirements.yaml`, `questions.yaml`, work logs, `twin/PORTING.md`):
    every row, requirement and entry from both sides kept; this log's CRLF endings kept.
  - Colliding ids renumbered, the holder on `main` or PR 70 keeping the number, with every reference updated:
    the simulation wave's DEC-524 (load-cell ranges) to DEC-526, its DEC-987 (branch circuits) to DEC-998 and its
    RISK-312 (substrate temperature) to RISK-316; PR 46's DEC-986 (filming rules) to DEC-999; the Raman's
    IO-44 to IO-50 to IO-50 to IO-56 (the gas ends keep IO-44 to IO-49).
  - Control code: both features kept. F22 `COOLING_LOST` (PR 86) and F23 to F25 (the gas ends); the supervisor
    checks `cooling_ok` and `tube_pressure_ok`; `faults.csv` regenerated.
  - Twin policies (PR 77 and PR 70 both added them): PR 78's final version kept, since PR 77 carries only its
    earlier commits.
  - Documents: both sides' text kept in `docs/interfaces.md` (IF-07, IF-08, IF-12 to IF-14, IF-20, IF-24, IF-25),
    `docs/overview.md`, the POC-301 README (exit-gas sampling step 6, the DEC-340 extension step 7) and the
    cad-and-visualization skill.
  - Generated files rebuilt with their scripts, never merged by hand: `bom/bom.csv`, `bom/cost.md`,
    `bom/summary.md`, the growth and mechanical BOM summaries, `requirements/trace.md`, `control/faults.csv`,
    `operations/out` (identical but for its run time).
- **Coherence:** the overview's intro, section 3 and section 4, the README's "Where it stands" and CLAUDE.md now
  tell one story: option C as the proposed baseline (DEC-340, with DEC-390's fused flat windows and DEC-341's
  starting window), DEC-301's cold-wall cell still open and still what the BOM draws, the mobile base (DEC-711),
  the custom indenter (DEC-524) and at-line Raman (DEC-420). A new last section of the overview summarizes issue
  84's later runs. One slip fixed: IO-44 and IO-45 named PS-1 and PT-1 as GE15 and GE14 (they are GE18 and GE17).
- **Checked:** `check_all.py` with the CAD environment (07:37 to 09:40 UTC, alongside the render): 95 pass, 7 fail,
  1 skipped. Every CAD model check passes. Interfaces: 14 checks, 6 pass, 8 open as documented, 0 unexpected.
  The roll-up is current, trace has 0 errors, and the memo quotes pass. The failures are the growth assembly's
  step 3 (left on `main` on purpose by issue 48) and six stale manifests. Two of those were fixed afterwards by
  regenerating (`design/integrated/out`, `operations/figures/out`); the other four are listed below. A re-run
  of the non-CAD checks on the final tree gives 92 pass and those 4 fail.
  - Control tests: 104 passed; `python -m cntctl interlocks` OK.
  - `check_datasets.py`: 92 of 92.
  - MLIP tests: the uploader 0 failed (27 checks) and the fetch copies 0 failed (51 checks, with age 1.2.1).
  - Coupled model: `tube1d.py check` returns PR 87's model to 1e-13 K, and the `cht1` and `sweepc1` result
    manifests pass.
  - Twin tests: 135 of 136. `qnipv_botorch` misses its 60 s limit under load: 70.5 s here, and 75.5 s on
    PR 70's own tree back to back.
  - The animation re-render (7,497 frames): insertion sweeps clear; the robot still stops at frame 970 (IF-17).
  - No file over 50 MB, nothing from `vendor-cache/`, no ORC bundles.
- **Unsure / for Sterling:**
  - Option C's transients (part D) were still running on ORC; the fetch lands in
    `simulation/coupled-cht/options/transient-c/orc/results/transc1/`, following
    `simulation/coupled-cht/options/orc-session-2026-12-18.md` and that folder's brief, steps 4 to 8.
  - Stale manifests left for follow-ups:
    - `simulation/power-utilities/out`: the power budget predates the hardware PRs 70 and 86 to 94 added; its
      inventory scan lists 81 powered-looking BOM lines and 54 options with no row. The budget needs those
      device rows before it can be regenerated.
    - `proposal/strategy/out`: stale on `main`. Regenerating it moves the custom indenter's cost from $16,810
      to $19,808 to $14,810 to $15,808, which four documents quote.
    - `simulation/coupled-cht/options/sweep-c/out/figures`: C's analysis of the ORC grid (the brief's step 6).
    - `twin/econ_out`: stale on PR 99's head.
  - `bom/budget.yaml` adds C22 in two scenarios although PR 94 put it in the baseline, so those scenarios
    count it twice ($15,000 to $35,000): for Rob.
  - The committed animation is the re-render, not yet uploaded; growth step 3's H80 is the one move below
    the visibility target and has no reason in JUSTIFY.

## 2026-12-16: agent run, issue 84, option C over time ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/49747820753))

- **Asked for:** [issue 84](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/84), Sterling: option
  C over time, aimed where PR 89's steady sweep says it matters. preCICE two-way transients (OpenFOAM gas, CalculiX
  solids) of the heat-up, the gas switch, the cool-down and a cold carrier loaded through the load lock, at the
  window's center and corners; time-dependent gas chemistry with water at 0 to 200 ppm; a literature-based Fe catalyst
  model to decide which chemistry-to-growth link holds; deposition over 100 or more runs and a bake schedule; the
  furnace wall profile's measurement and bounds; the full transient set as ORC jobs; figures and an unlisted clip.
  Branch `claude/option-c-transient`, [PR 93](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/pull/93),
  stacked on PR 89.
- **Changed:**
  - [`simulation/coupled-cht/options/transient-c/`](simulation/coupled-cht/options/transient-c/README.md) (new):
    option C's CalculiX solid model and preCICE driver; 21 two-way runs on the runner (steady starts, cold loads and
    gas switches at all four points, heat-up and cool-down at the center and at two corners, three coupling checks)
    and two one-way comparisons; thermal stress and the load-lock cool-down in CalculiX; a 1D whole-tube transient for the seals; transient CRECK chemistry
    (`chem/`), a fitted catalyst model (`kinetics/`), deposition and bakes (`deposition/`), the profile family, prior
    and traverse fit (`profile/`); whole runs through the catalyst model (`full_run.py`); 15 figures, a 46.5 s clip
    (unlisted, gx0KFKlokAk), the ORC brief and job lists (`orc/`); `runner_runs.json` with every run's exact spec; six
    provenance manifests.
  - DEC-342 to DEC-344 and RISK-350 to RISK-353, all agent-proposed.
- **Checked:** `check_all.py` (11:30 UTC tree, 88dc9a1): 56 checks pass, including the six new manifests. Three fail,
  the same stale manifests as on the base branch (`design/integrated/out`, `operations/out`, `proposal/strategy/out`),
  in folders this branch does not touch; eight were skipped (the CAD and interface checks without a CadQuery
  environment, the control tests without pytest). `trace_check.py`: 0 errors after the new records. The figures pass
  the Doumont checks; the clip passes `check_flicker.py` (0 A-B-A events) and the montage frame checks. Coupling
  checks: 1 s windows put the coupon 14 K warmer at the end of the first 4 s window and 1 to 6 K warmer after it
  (about 1 s ahead at 1 min); doubling the gas iterations moves it 4.1 K at most, at 12 s. Numbers: an independent
  recheck of about 480 numbers against the outputs found 9 problems, all fixed: two overstated claims (the unload's
  3.2 MPa is the most for the carrier and sled, not for every quartz part; the coupon's heat-up changes the forest by
  under 1 % rather than costing it), a reversed heat-flow direction (the coupon warms the gas slightly, not the
  reverse), one rounding slip, three risk rows (RISK-350, 351, 353), a run spec missing its 0.5 relaxation, and runs
  left out of the case table.
- **Found** (all simulated, agent-run, unmeasured):
  - No transient takes the coupon, the window or the seals past a limit: a cold load raises the window flat's peak
    tension to 2.92 to 3.25 MPa at the four points (3.08 at the center; limit 3.5); the unload peaks at 1.0 to 1.4 MPa
    after the stroke (3.2 MPa as a bound); heat-up and cool-down never pass the steady tension by more than 0.01 MPa; the end seals
    stay below 40 °C (22 to 33 °C in the transient 1D tube, up to 39 °C in PR 89's steady model).
  - From cold, the coupon settles 40 to 41 min after the furnace ramp starts (center and two corners); after switch-off
    it falls below 300 °C in 47.5 to 49 min. The 650 °C preheat changes the gas, not the coupon (0.3 K at most).
  - After a cold load the coupon is within 2 K of steady in 5.8 to 6.4 min; the catalyst sees steady gas 43 to 50 s after
    the valve switch (within 1 % at 47 to 55 s). Through the catalyst model the gas's delay costs 4 to 5 % of the
    10-minute forest; the two-way coupon's heat-up shape changes it by under 1 %; its lower level (22.5 to 24.5 K below the set point
    while growing, 10 to 12 K under PR 89's models), 16 to 18 %.
  - The carrier cools to 60 °C in the load lock in 8.1 min in argon and 4.7 min in helium (PR 87: 17.2 and 7.4);
    with the 6.7 min heat step at the center (6.4 to 6.9 min at the four points), option C's run is 34.4 to 45.3 min
    before bakes.
  - Deposition: 2.7 to 27 nm of carbon per run on the hottest wall and 0.64 to 6.4 nm on each window flat at the
    center; the backlight falls 10 % in 1 to 3 runs, so DEC-343 bakes at half the light: 36.5 min per bake, 4.6 to
    36.5 min per run averaged.
  - Neither growth link matches Hart 2006's held-out tube-furnace runs; on lifetime the evidence sides with the
    species link. Water made from O₂ (DEC-303) gives 21 of 100 ppm with ethylene present (RISK-351).
- **Decided (working):** the gas's enthalpy relaxation at 0.95 for transients (0.5 lagged the gas by about 100 s);
  explicit coupling on the runner (4 s windows for the loads and switches, 1 s for the steady starts, 20 and 30 s for
  the heat-up and cool-down), with ORC rerunning everything implicitly; the inlet gas held at its steady 1D temperature
  in every run (at most about 4 W of bias, in the preheated corner's cool-down); the catalyst model fitted
  on seven of the twin's literature sources (Futaba 2005's data was not reached; Nessim 2009 lies outside the model's
  range).
- **Unsure / blocked:** coarse mesh and explicit coupling; the unmeasured furnace wall profile and the coupon's
  offset (12 to 25 K); layering at the switch (not modeled); CRECK's minor species; the catalyst model's water law;
  deposition rates bracketed tenfold. In the three heat-ups CalculiX was killed after its last step (exit 137); their
  results are complete.
- **Next:** the ORC session ([`orc/BRIEF.md`](simulation/coupled-cht/options/transient-c/orc/BRIEF.md): 34 jobs, about
  140 core-hours of work, 240 allocated), shared with PR 89's grid; POC-301's traverse, coupon thermocouple, gas at the
  coupon and heights at 2, 5 and 10 min; ORC also runs what the runner did not (the heat-up and cool-down at 1,700 sccm
  and 725 °C, the warm-carrier loads, the unload at the corners); Sterling and Rob to review DEC-342 to DEC-344.
- **Time:** agent about 4.1 h (07:54 to 12:00 UTC) on simulation, analysis, figures and records; person
  hands-on 0 h.

## 2026-12-16: agent run, issue 84 tube-section study ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/49749484116))

- **Asked for:** [issue 84](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/84) (Sterling's
  question, posted through Claude Code on 2026-12-16): for in-situ imaging in option C's hot-wall tube, should the
  growth section be rectangular or rounded-rectangle quartz instead of round? Compare six sections on imaging,
  heat flow, stress, sealing, the load lock and robot, fouling and sourcing; recommend one with CAD, a BOM delta,
  risks, requirements, a proposed decision and a short clip. Branch `claude/option-c-tube-section`,
  [PR 92](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/pull/92) against PR 87's
  `claude/hot-vs-cold-wall`.
- **Changed:**
  - `design/growth/options/tube-section/` (new): ray tracer, simulated frames and end-on schlieren; CHT meshes
    and cases for six sections; CalculiX and hand checks; sourcing (49 rows, 33 vendors); figures and the clip.
  - `design/growth/options/cad/model_c.py` and `params.yaml`: two polished window flats replace the square
    section; focus shift 0.98 mm from the ray trace. All 17 model checks and the robot hand-off check pass.
  - `design/growth/bom.csv`: GC03 respecified and GC30 (window blanks) added; roll-up regenerated.
  - REQ-390 to REQ-392, RISK-390 and RISK-391, DEC-390 (agent-proposed), IF-04's option C paragraph, and a
    quote request for a glassblower (`outreach/growth/quartz-window-tube-rfq.txt`, draft, not sent).
- **Found (simulated):**
  - With a 0.5 deg backlight a 3 mm forest reads 39.3 um taller through the round wall when its tall side faces
    the camera; 0.1 um through the inset windows. In-focus edge 23.4 um against 11.2 um. With a backlight that
    fills the lens's acceptance the round wall's error is 1 um, but the 13 mm deep forest's edge is 166 um wide.
  - A narrow backlight tilted 0.5, 1 and 2 mrad adds 4.9, 10.4 and 19.8 um front vs back, even through flat
    windows (REQ-392).
  - Vacuum plus heat: 4.73 MPa in the inset windows (margin 1.44 on 6.8 MPa), 4.57 MPa in the rounded
    rectangle, 7.77 MPa at the square section's corners and 8.23 MPa at the fully rectangular tube's (both fail).
  - A rectangle fails on the outside, where a flat meets the corner radius; its 0.5 mm inside radius sits at -28 MPa
    in compression. A converged plane-strain slice (`stress/corner_slice.py`) gives 7.83, 3.55 and 1.78 MPa under
    vacuum for 3, 4 and 5 mm walls, so 4 mm walls would pass. The rectangle's first 3D model (0.5 mm corner
    mesh, 757k nodes) overran the runner's memory and was stopped; a 1 mm corner mesh agrees with the slice.
  - Maxima are now taken within the fine mesh (|x| <= 40 mm): the rounded rectangle's 4.35 MPa vacuum peak sat
    in the coarse mesh at x = 44 mm; the fine mesh and the slice give 3.8 MPa. No other section's peak moved.
  - The section barely moves the coupon (733.1 to 737.6 C at 750 C); the slots cost about 14.5 K against the
    slot-free tube (752.1 C).
  - Across PR 89's operating window the inset windows hold the coupon 12.3 to 14.5 K below the furnace with 2.5
    to 2.9 K across it, and vacuum plus heat stays at 4.71 to 4.77 MPa (margin 1.43).
  - No US or European stock list has rectangular or square fused quartz near 50 mm; 50 x 50 mm is made to order
    in China; polished 2 in. plates cost 25.50 to 135.00 USD.
- **Decided (working):** vacuum (load lock pumped with the inner gate open) is a design case, and the 0.5 psig
  reliefs bound overpressure; the end-on estimate uses the slot-free tube's gas; ids moved from the 380s to the
  390s because the geometry run on this issue uses the 380s.
- **Unsure / blocked:** the backlight's divergence is unpublished (RISK-391); how much fusing bends a polished
  window (RISK-390); drawn flats' real bow; coarse CHT meshes. Made-in-China showed a captcha through the lab Pi,
  and the pass stopped there. No vendor was contacted.
- **Next:** Sterling decides whether to send the quote request; POC-IS-01 measures the backlight's divergence and sets
  its aim; Sterling and Rob accept or reject DEC-390.
- **Time:** agent about 6 h (imaging 1.5 h, heat flow and stress 2 h, sourcing 0.5 h, CAD, BOM and records 1 h,
  write-up and clip 1 h).

## 2026-12-16: agent run, issue 84, option C across the settings ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/49706293694))

- **Asked for:** [issue 84](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/84), Sterling: option
  C's heat transfer, ethylene breakdown and predicted growth across the settings the instrument will tune (flow,
  C₂H₄:H₂ with Ar or He, water, preheat, growth-furnace set point); the full grid as ORC jobs with a brief; growth
  rate and height with uncertainty against BYU's history and the literature; response surfaces, the operating window,
  the twin's first campaigns and the tests in Rob's tube furnace; Doumont figures and an unlisted clip. Branch
  `claude/option-c-sweep`, [PR 89](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/pull/89), stacked on
  PR 87.
- **Changed:**
  - [`simulation/coupled-cht/options/sweep-c/`](simulation/coupled-cht/options/sweep-c/README.md) (new): 886 1D cases
    and 20 at BYU's recipe, 12 3D cases, growth with 400 draws through two chemistry-to-growth links, the 1D-versus-3D
    chemistry check, the window, ranking and POC predictions, nine figures, a 23 s clip, and the ORC brief and jobs.
    Its own `worklog.md` has the timeline.
  - `c_gas1d.py` and `c_case.py` in PR 87's folder: additive hooks (another mixture and flow; a precomputed 1D
    history), defaults unchanged, PR 87's outputs byte-identical.
  - RISK-349 (cause, controls, evidence) and DEC-341 (agent-proposed); a pointer in the options README.
- **Checked:** `check_all.py` on the final tree: 48 checks pass. Three fail, the same stale manifests as on
  the base branch (`design/integrated/out`, `operations/out`, `proposal/strategy/out`), whose sources this branch does
  not touch; the CAD checks and the control tests were skipped (no CadQuery or pytest in this run's environment). The
  sweep's own checks: `c3_00` reproduces PR 87's `c_pre750` and `run1d.py` its `c_chem1d` at recipe A; all 12 3D cases
  settled (coupon probe under 0.05 K per 200 iterations); the nine figures pass the Doumont checks; the clip passes its
  frame checks and `check_flicker.py` (0 A-B-A events). A second agent checked about 240 of the README's numbers
  against `out/`; its 13 small mismatches are fixed (the sweep's `worklog.md`, 05:52).
- **Found:** all simulated (agent-run, unmeasured):
  - The coupon sits 11 to 18 K below the growth furnace in the 12 3D cases (11 to 16 K over the 886 settings) and
    stays uniform within 2.8 K; the window peaks at 2.6 to 3.2 MPa against 7, and the seals stay at 46 °C or cooler.
    So the gas chemistry, not the heat transfer, bounds the window: 518 of 886 settings pass, and the rest fail on tar
    (268), slow growth (110) or over-cracking (59), some on more than one.
  - Window: preheat off (at most 650 °C), 725 to 775 °C, 1,000 to 1,700 sccm at recipe A's ratio, C₂H₄:H₂ 1 to 4.
    There, dry, 21 to 46 µm/min and 310 to 410 µm terminal height (230 to 560 µm with uncertainty); 100 ppm of water
    gives about 7 times that, through the twin's water law.
  - A 750 °C preheat cuts the height 42 % (species link) to 95 % (the twin's own law); the two links agree within
    2 times in 63 % of the settings.
  - The agent-proposed furnace profile: flat zones 50 mm shorter or longer move the species link's height 1.5 to 1.7 times at
    300 sccm or with the preheat, 5 % or less at 1,500 sccm and above; in 3D the shorter flat zone puts recipe A's
    coupon 17 K below the set point instead of 12 K.
  - At BYU's recipe, option C grows 174 µm in 5.5 min against BYU's measured 224 to 633 µm, so absolute heights
    run low.
  - Unlisted clip: https://www.youtube.com/watch?v=LFsrYccUxKg.
- **Decided (working):** DEC-341 proposes the operating window, the starting recipe and the campaign order for
  Sterling and Rob; RISK-349's control keeps the preheat off (at most 650 °C) and the flow at 1,000 sccm or more until
  POC-301 measures otherwise.
- **Unsure / blocked:**
  - which chemistry-to-growth link holds where the gas stays hot (a five-run flow series in Rob's tube decides);
  - the twin's water law, the largest lever on height, with some constants assumed;
  - the agent-proposed furnace wall profile behind the coupon's offset; the coarse mesh; CRECK's split of converted
    ethylene between ethane, methane and tar;
  - the ORC grid is written but not run (Sterling starts the ORC session).
- **Next:** Sterling reviews PR 89 and DEC-341; an ORC session runs `sweep-c/orc/BRIEF.md`; Rob's tube runs the flow
  series and POC-301's preheat sweep with coupon thermocouples.
- **Time:** agent about 4.5 h; person hands-on 0 h.

## 2026-12-16: agent run, issue 84, the gas train's ends for option C ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/49749257980))

- **Asked for:** [issue 84](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/84), Sterling's
  request of 2026-12-16 08:03 UTC ("Btw, did you already account for bubblers or similar at the end? Use a separate
  ping"). The ask:
  - design the exhaust end (bubbler and check valve, relief, flashback arrestor, trap, dilution below the LFL,
    routing);
  - design controlled water addition (0 to 200 ppm), comparing a bubbler, a permeation tube, vapor delivery and
    cylinders;
  - records, interlocks, a failure-modes check, BOM, CAD and an unlisted clip.

  Branch `claude/gas-ends`, [PR 91](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/pull/91) against
  `claude/hot-vs-cold-wall` (PR 87).
- **Changed:** all in `design/growth/gas-ends/` unless named.
  - The Cantera check of DEC-303's O2 line (f02cbdb).
  - Exhaust sizing (eea9b50, then 985860b with the relief and arrestor fitted to data sheets).
  - Water options and design (3f78f8e), and the controls: F10, F23, F24, F25, the envelope, the interlock
    model's P10, the simulator and tests.
  - BOM GE01 to GE18 and GW01 to GW16; REQ-371 to 378, RISK-371 to 376, DEC-370 to 372 and IF-24/25 (f1c0f5b).
  - The failure-modes check (37ec486) and the outreach drafts (41ca1f0).
  - The dry-carrier fix in `control/cntctl/water.py` (18a4558).
  - Figures (f8fab3d), and the README and sources (e8634af).
  - CAD of both ends by a forked agent (98c7a25): 56 parts, 17 checks pass, three stills, a 21 s clip uploaded
    unlisted (https://www.youtube.com/watch?v=1rGPJ8oXWwk); GE19 (bubbler clamp, to source) from its BOM gaps.
- **Found:**
  - At 1,000 to 1,700 sccm the tube sits at 1.15 to 1.29 kPa gauge. The arrestor and the check valve's 0.70 kPa
    crack set most of it (sizing S2).
  - One relief at 0.5 psig is marginal at full scale (6.2 slpm at 4.5 kPa against 6.1 in), so the design has two.
  - Dilution gives 1.6 % of the LFL at the window's top. A failed-open regulator gives 29 to 36 % for about 2 s.
  - DEC-303's dilute O2 makes only 7 to 50 % water in option C.
  - The Dwyer 1950 is not listed for hydrogen (Group B).
  - Instrument-air loss stops the purge (V6 is normally closed).
  - MTI cautions against more than 200 sccm through its quartz tubes.
  - The first water model treated the MFC's flow as wet; fixed (+1.4 %).
  - The cross's bottom face is 49 mm above the deck, so the main outlet takes the rear port and the pump valve
    the bottom one, through a cutout in option C's deck plate (CAD).
- **Decided (working):**
  - Dilution, not burn-off.
  - Open ends with an air gap at the collar.
  - The saturator at 10 °C on argon, with a 50 sccm MFC.
  - Water as a slow variable for the twin, set at the start of the reduce step.
  - The failure-check criteria (P, A, L, D) are agent-proposed.
- **Unsure / blocked:**
  - How Hata 2004 delivered its water: the full text was blocked.
  - The arrestor's low-flow pressure drop, read from a chart.
  - The reliefs' flow near set, from one rated point.
  - A Group B pressure switch.
  - The DMT153 in hydrogen and ethylene.
  - REQ-305's 2,000 ppm.
  - The envelope's gas limits, below the window (PR 87 and PR 89).
  - The collar's place in PR 86's layout.
- **Next:**
  - Sterling sends the drafts in `outreach/gas-ends/`.
  - Rob answers the README's questions 1 to 3.
  - EHS rules on dilution and the two residuals.
  - The safety task adds an air reservoir to V6.
  - Commissioning measures the wall settling time for water.
- **Checks:** a full `check_all.py` run (09:49 to 10:42 UTC, while the CAD commits landed): 55 of 59 checks pass.
  The four failures also fail on `claude/hot-vs-cold-wall`, and none comes from this work: growth assembly step 3
  (the DAQ screws hit the DAQ) and three stale manifests (`design/integrated/out`, `operations/out`,
  `proposal/strategy/out`; this work's BOM lines keep the first one stale). A rerun without CAD on the final tree:
  49 pass and the same three manifests fail. The gas ends have no assembly steps yet (README open item 10).
- **Time:** agent about 5.5 h (research, sizing, controls, records, CAD and media); person hands-on 0 h.

## 2026-12-15: agent run, issue 84 child 1, hot wall versus cold wall (two attempts; [Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/49629553315))

- **Asked for:** [issue 84](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/84), child 1 of 3
  (a super-Claude plan approved by Sterling). Rob's v4 comment at 2:14: "Cold wall reactors are pretty tricky compared
  to hot wall furnaces." The ask:
  - develop option C (hot-wall tube, the Edison synthesis's proposed baseline) and option B (today's cell heated from
    both sides) to the depth of today's cell, including the coupled heat-flow model;
  - write the extended POC-301 and POC-IS-01;
  - record C as the agent-proposed baseline;
  - draft a reply to Rob;
  - hand clips over for v5.
  Branch `claude/hot-vs-cold-wall`, [PR 87](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/pull/87)
  against `claude/video-v3`.
- **Changed:** the first attempt (19:39 to 22:10 UTC) stopped when its allowance ran out. It committed:
  - the shared parameters (a928571);
  - option C's model, STEP and overview still, with DEC-340 (a1bfdd2);
  - option B's model and still (99e664a, fc03c7f);
  - BOM lines GC01-GC29 and GB01-GB21 at qty 0, the BOM delta, the robot hand-off in ping A's planner, cycle time,
    the imaging and fouling plan, POC-301's extension, POC-IS-01's stage T, REQ-341-344, RISK-341-347 and the
    interface notes (c99de20, fbe14eb);
  - the draft reply to Rob (bc4606b);
  - the clip scripts (2498460).

  The retry (22:11 UTC on) committed what the first attempt left uncommitted: the heat-flow runs (6faf342) and the
  loading clip (b8fa6cb). It then:
  - put the results into DEC-340, the new RISK-348 and RISK-349, REQ-302, IF-04, IF-13, POC-301 and the twin
    inputs (9743339);
  - closed option C's tube at the square section's ends and re-ran its 17 checks (9743339, 88bd290);
  - rendered, checked and uploaded (unlisted) the clips, and wrote `design/growth/options/V5-HANDOFF.md`
    (855082b, 88bd290, febfa04, cd3d5d5). The C clips were re-rendered on the closed tube; all four pass v4's
    `check_frames.py` and `check_flicker.py` on every span v5 uses (`clips-checks.json`);
  - added a twelfth question card for Rob (bf10cd0) and a summary in `docs/overview.md` (9fc0c37);
  - restored the CRLF line endings that edits from both runs had stripped from this file and from two rows of
    `decisions/decisions.csv` (23e5afb).
  - made the growth BOM check pass again (fe9b805). The first attempt had put the option lines' part names in
    `cad_part`, which `bom_check.py` matches against the growth cell's own model. They are now in each line's
    notes.
- **Checked:** `check_all.py` on fe9b805: 54 checks pass. Four fail, and each fails the same way on `claude/video-v3`:
  - the growth assembly's step 3, where the DAQ screws hit the DAQ (re-run on the base, same three failures);
  - three stale provenance manifests (`design/integrated/out`, `operations/out`, `proposal/strategy/out`).
  The control tests were skipped, because the CAD venv has no pytest.
- **Found:** all simulated on the coarse mesh, unmeasured
  ([`simulation/coupled-cht/options/`](simulation/coupled-cht/options/README.md)):
  - Spread across a 15 mm coupon: 1.9 K in C (737.7 C at a 750 C furnace), 12.1 K in today's cell and 33.6 K in B
    (865.0 C with both heaters at 950 C).
  - Windows: B's viewport glass scales to 14.1-15.4 MPa against 4-6 allowed, and its top PEEK connector reads
    160-181 C. C's window flat peaks at 2.9 MPa against fused quartz's 7.
  - C's 2 in. preheat tube holds the gas 3.5-4.2 s, so 850 and 950 C over-crack the feed (benzene 3.6 and 11 %).
    C's useful preheat is off to 750 C.
  - The heat-flow mesher found that C's square section, as drawn, left its corners open where it met the round
    tube. The CAD now closes each end with a wall. params.yaml's 60 mm furnace "bore" was a stand-in that the
    square section would not fit; the CAD's MTI cavity (85 x 70 mm) takes it.
- **Decided (working):** C's tube gets flat end walls at the square section (a glassblower's transition replaces
  them). The renders keep `c_loading` framed close on the transfer path, with the whole-module still played
  before it in v5. Clips are committed beside the scripts (each under 1 MB) as well as uploaded unlisted.
- **Unsure / blocked:**
  - DEC-301 against DEC-340 is Rob's and Sterling's (POC-301's decision rule).
  - The 2 in. module's heating cavity needs MTI's confirmation.
  - The B and C mesh checks are packaged for ORC and not run.
  - The draft to Rob is not sent (Sterling sends it).
- **Next:** Sterling reviews PR 87 and the draft reply. v5 cuts the clips in where `V5-HANDOFF.md` says. An ORC
  session runs `simulation/coupled-cht/options/orc/`. POC-301's stage C and POC-IS-01's stage T run in Rob's lab.
- **Time:** agent about 2.5 h (first attempt) plus about 3 h (retry) on CAD, the heat-flow model, records, clips
  and the hand-off; person hands-on 0 h.

## 2026-12-15: v4 mechanical fixes, issue 84 child 2 (agent runs: first attempt and retry, [Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/49629556688))

- **Asked for:** the super-Claude hand-off on [issue 84](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/84)
  (child 2 of 3): act on Sterling's v4 video notes at 1:58 (quartz and cross supports), 2:15 (cooling water), 2:21
  (gate-valve build order) and 4:26 (installation sites) for today's cold-wall cell; branch
  `claude/v4-mechanical-fixes`, [PR 86](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/pull/86) into
  `claude/video-v3`. The first attempt ran out of its allowance at 22:10 UTC; the retry finished in the same job.
- **Changed:** see [`design/v4-mechanical-fixes/README.md`](design/v4-mechanical-fixes/README.md) (index) and its
  [`worklog.md`](design/v4-mechanical-fixes/worklog.md) (minute by minute). In short:
  - supports: V-groove stands, an M8 jack-screw locator and a spring hold-down (`groups/frame.py`), checked by
    `design/growth/analysis/supports.py` (degrees of freedom, roll and lift-off at every build step, Hertz contact on
    the steel and the fused quartz, thermal growth, the quartz tube's 0.13 mm alignment budget);
  - cooling: one continuous 1/4 in. copper coil, compression adapters, a Gems FS-380 flow switch on the heater
    interlock (fault F22), hoses and a Laird NRC400 chiller on the floor (`groups/water.py`,
    `design/growth/analysis/cooling.py`);
  - build order: locator set before the gate valve, a valve rest while its claws go on, the hold-down after the tube
    (`design/growth/build/`, its 19 step pictures re-rendered), and ping B's chamber clip re-rendered in that order;
  - clips (unlisted): chamber `fE42N5_IY8g` (supersedes `AOsjXiKSUSM`), 1:58 `_LMD7ZcmKVo`, 2:15 `W5evawAcsYU`,
    2:21 `Azjds4okdg4`, 4:26 `R8Ag-6mCAMs`, with `design/v4-mechanical-fixes/V5-HANDOFF.md`;
  - sites: `design/lab-layout/site-requirements.md` and a Facilities cover note in `outreach/` (drafts, not sent);
  - records: DEC-360 to DEC-364 (agent-proposed), RISK-320 to RISK-322, IF-13, BOM G50 to G51, G57, G57a, G60 to G60l.
- **Found:**
  - the round cradles held 4 of the cross's 6 degrees of freedom; with the 5 kg valve on, the roll moment is 13.5 N m
    against 3.8 N m of friction (3.5 times over), which is Sterling's 2:21 note;
  - the pumped exhaust bellows pulls 77 N and would lift the inlet stand off its V without the 200 N hold-down;
  - the quartz never touches anything hard by design; on the coupling's steel bore edge it would see 10.8 MPa of
    surface tension, 1.6 times Momentive's 6.8 MPa design stress, so the alignment budget matters;
  - design cooling load 235 W at 950 C (the coupled model scaled), against the chiller's 400 W; the hand upper bound
    (628 W) would exceed it, with POC-302 as the trigger;
  - the chiller does not fit the lab plan's gap between the hood and the growth enclosure (816 mm against 913 mm).
- **Decided (working):** the chamber clip's five longest camera moves are 2.5 times slower (a block in the clip script,
  engine unchanged) because the first render failed v4's flicker check there; the three that still judder are a 0.6 s
  dissolve in the cut clips and skipped in the v5 shot list, rather than a third 45-minute render; the 4:26 shot is
  the lab plan with the items to confirm, then the open-item count.
- **Checked:** `check_all.py` (vendor CAD on): 53 of 59 pass. The two failures from this branch are fixed: IF-09
  no longer counts the floor chiller in the bench footprint, and the growth renders are re-rendered. The other four
  fail on `claude/video-v3` too: step 3's DAQ screws against the T7's vendor model, and three manifests whose
  sources changed before this branch.
- **Unsure / blocked:** 15 McMaster lines have no part number (McMaster returned 403 to the runner and the lab Pi);
  the O-ring stiffness behind the quartz tube's offset limit is an estimate (plus or minus 50 %); nothing is measured.
- **Next:** Sterling: McMaster part numbers from a browser; send the Facilities checklist if he agrees; v5 re-cut
  from `design/v4-mechanical-fixes/V5-HANDOFF.md`.
- **Time:** agent about 5.5 h (first attempt 2.5 h, retry 3 h); person 0 h.

## 2026-12-13: twin child 6 of 6, the autonomous lab against the conventional lab, issue 72 ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/49035378968))

- **Asked for:** vcl-bot's hand-off on [issue 72](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/72), approved by Sterling: compare the autonomous lab
  with the conventional lab (forests grown and tested a year, dataset quality over time, time to the optimum, cost by
  category from child 3's API), with Doumont figures, a short README, a side-by-side campaign animation uploaded
  unlisted, sentences for the proposal and a `twin/PORTING.md` section. Branch `claude/twin-compare`, draft
  [PR 73](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/pull/73) into `claude/video-v3`.
- **Changed:** `twin/report/` (`stats.py`, `standin.py`, `compare.py`, `cost_standin.py`, `figures.py`,
  `animate.py`, `furnace_ceiling.py`, `child5_initial.py`, `manifest.py`, `README.md`, `MANIFEST.csv`, `out/` with
  80 rows, 7 figures and the video; `out/twin/` with 60 twin-engine rows, their summary, 4 figures and the
  sparse-GP diagnostic; `out/twin_truth/`), `diag_sparse.py`, `whatif_remote_reset.py` (with `out/twin/whatif/`), `diag_sweeps.py` (with `out/twin/diag_sweeps/`), `tests/test_report.py`, the child 6 section of
  `twin/PORTING.md`, and DEC-681 to DEC-689. Commits from dc0acde to fc584af and the work-log commit after it.
- **Found** (16 seeds per arm, stand-in labs on PR 70's virtual lab, `twin/report/out/summary.json`):
  - the cell tests 3,603 forests in year 2, the furnace 254; a tested forest costs $40 against $255 with capital
    (child 3's `econ.annual` at b96507d), but the cell costs more a year ($145k against $65k at midpoints);
  - after a year the cell's model misses held-out furnace recipes by 51 %, the furnaces' by 155 to 179 %;
  - on this truth the tallest forest needs water control but neither He nor a separate preheat
    (`furnace_ceiling.py`). A furnace with a bubbler and sweeps gets within 5 % of the maximum in 14 of 16 seeds
    (median day 588), the cell's optimizer in 6 of 16 (it levels off at 86 to 88 %). Child 5's initial grid on the
    same engine shows the plateau is the policy's: log EI reaches 96 % in a year, with a 157 % model error;
  - a stand-in bug: the sweeps took the schedule's four repeats after 11,708 runs and stopped growing forests
    (fixed in fe67d06, arm rerun);
  - the first video's counters showed forests of 50 µm or more beside coupons tested from 20 µm, so tested ran above
    grown in year one. Re-cut and re-uploaded unlisted (youtu.be/GZnuMW4sE18); the first upload can't be deleted with
    the upload token and is no longer linked;
  - by hand, child 1's own summary (08cf708, a stub that indents half and picks each recipe at once) grows 742 times
    and tests 371 a year; the stand-in grows about 506 times and tests 254, because the furnace waits while a person
    plans each sweep, and child 4's policy on child 1's engine gives about the same (one format-test row: about 490
    and 245 per operating year);
  - on child 2's truth the stand-in's furnace finding doesn't hold: the furnace compared here (no He line) gets within
    5 % of the tallest forest on none of 16 truth seeds (`furnace_ceiling_twin.py`, child 2's own oracle search, which it reproduces). With a
    bubbler a furnace reaches a median 85 %, with an He line 86 %; the rest is the separate preheat, which child
    2's optimum sets 15 to 163 °C below the substrate;
  - the integrated twin's first year (child 5's engine at db56787 with its pin, run here because its rows hadn't
    landed; 12 seeds an arm, DEC-686): the cell tests 3,448 forests, the hand-run lab 188; model error over all inputs
    64 % against 528 %; best recipe tested 65 % against 30 % of the maximum; $40 against $267 per tested forest,
    with the furnace's calendar-driven costs counted from its own ready day like the cell's (DEC-687; $274 before);
  - like with like on the twin (DEC-688): run by the cell's sparse-GP policy, the hand-run lab tests all its forests
    (386 a year) and its model misses by 70 % (coverage 89 %), against 528 % with child 4's sweeps and 64 % in the
    cell; its best recipe reaches 25 % of the maximum. Child 1's hand-run facility accepts the whole recipe box, and
    at 386 runs a year the policy never switches from qNIPV to EI, so both favor its map. Seeds 4, 6 and 13 failed
    at a fit like the cell's seed 1;
  - where the hours go in that year (child 1's facility states, `hours.png`): the cell grows forests 56 % of the
    year, the hand-run furnace 10 %, and the furnace stands closed outside people's hours 62 %. The cell's largest
    loss after its ready day is waiting for a person after a fault (887 h); child 1's furnace logs no faults;
  - a what-if on that wait (`whatif_remote_reset.py`: child 1's `remote_reset` switched on as a case at run time,
    the Sobol cell through child 5's bench, 12 seeds, paired with the comparison's Sobol rows; seed 0's baseline
    rerun by the same path matches the CLI row exactly): an on-call person who resets faults remotely cuts the
    wait from 906 to 583 h and adds 5.5 % to the tested forests (2 to 8 % by seed) for 25 more person hours a
    year; the rest of the wait is faults a person must clear in the lab, and being on call isn't priced;
  - child 4's own 140-run grid on child 2's truth (d42b1c6, 8 policies, 12 seeds) agrees with the twin's
    like-with-like arm: its sweeps leave the worst map (ln H error 1.95, coverage 65 %), qNIPV alone among the
    best (0.68, 84 %) with a lower recommended recipe than the sweeps;
  - two bugs for the siblings: seed 1 of `proposed+sparse_hybrid` fails at its first fit (the Cholesky of the
    inducing points in `simulation/campaign/engine.py`, deterministic under the pin), and child 4's hand-run policy
    never adopts a sweep's result in the cell, because the cell's runs carry the measured film and
    `Conventional._close_sweep` matches runs to its baseline exactly (81 sweeps, none adopted; the arm is left out).
  - child 4's sweeps with that bug fixed (`diag_sweeps.py`: each planned run tagged with its sweep and level and
    found by the tag, both sweep arms, 12 seeds; DEC-689): the cell with sweeps tests 1,743 forests, misses
    held-out recipes by 1,381 % (coverage 22 %) and reaches 38 % of the maximum. The bug also hits the furnace:
    fixed, its sweeps reach 37 % rather than 30 %, with about the same model error (530 %). The table keeps
    child 4's code; the README gives the fixed figure beside each 30 %;
  - why seed 1 fails (`twin/report/diag_sparse.py`, under child 5's pin): the first fit, on 7 recipes, sets
    lengthscales below 1e-4 for T_s, x_C2H4 and f_He and 141 for Fe, so each run's three Fe stripes act as one
    inducing point. Child 5's jitter retry (in `twin/bench.py`, for campaign-engine rows only) gets the row through
    the year, but refits start from the last fit, nine inputs keep those lengthscales through all 11 fits, and the
    best recipe stays the one from day 70 (34 % of the maximum, against a median 65 %). Seeds 0 and 2 don't fail
    and their lengthscales move, but in seed 0 water's stays at 100 to 200 from the third fit on;
- **Decided (working):** the like-with-like title is computed from the data; the video counts growths; the ready day
  is uniform on 60 to 100 (child 1 uses a triangle with mode 80); an arm with fewer than 12 seeds is left out of every
  table and figure in code (`compare.seed_floor`). Bigger choices are DEC-681 to DEC-689 (DEC-685: in child 5's
  decade grid the sparse-GP qNIPV-then-EI arm takes the autonomous lab's column, since the exact-GP arm runs on ORC
  for one year only).
- **Unsure / blocked:** whether Rob's furnace sets water (DEC-681), and which truth holds for the preheat; child 3's 510 tested a year by hand comes from
  child 1's random stub policy, which indents every forest up to the weekly session's 10 (traced; child 4's policy gives
  about 245, close to the 254 here); child 5's own twin-engine rows haven't landed and the ORC grid hasn't run, so every number is preliminary, and
  the twin covers one year only; the sweep
  class breaks ties toward the lowest level. `check_all.py` (03:30 UTC): 49 pass and 3 fail, stale manifests in
  `design/integrated/out`, `operations/out` and `proposal/strategy/out`, the same 3 as on `claude/video-v3` at
  64f055d; none is in this branch's files.
- **Next:** when child 5's `initial_twin` and `full_twin` rows land, run the commands in the README's Rerun section
  and drop this run's twin rows; child 4 to match a sweep's runs by what it asked for (as `diag_sweeps.py` does with a
  tag), child 5 or PR 70 to add jitter to the sparse GP's inducing points; operations to weigh a person on call for
  remote resets (about 5 % more tested forests in the what-if, against an on-call cost the twin doesn't price); ask
  Rob whether the group's furnace sets water; drop the stand-ins once children 1, 2 and 4 run inside child 5's engine.
- **Time:** agent about 5 h, 22:38 to about 03:40 UTC. Runner CPU: about 5 CPU-hours of stand-in campaigns, 2.5 of
  twin-engine rows, 1 of furnace ceilings and 1 of diagnostics and what-ifs. Person hands-on 0 h.

## 2026-12-12: Narrated status video for Rob and Brian, issue 63 ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48923131999))

- **Asked for:** [issue 63](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/63): a narrated video (Kokoro, voice `af_heart`) of where the instrument
  stands, for Rob Davis and Brian Jensen, 4 to 6 minutes, with every claim on screen as a real render, plot or clip
  from the repo, ending on the decisions only they can make; uploaded unlisted with chapters; the scripts in
  `media/narrated/2026-12-12/`; a PR; and Sterling's Outlook email draft.
- **Changed:** `media/narrated/2026-12-12/`: script, narration, Whisper check, charts, builder, 1080p re-film driver,
  sources table, upload script, README and chapters. Also `outreach/2026-12-12-narrated-status-rob-brian.txt`
  ([PR 65](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/pull/65)). No MP4 or audio is committed.
- **Found:**
  - First cut [7Iej98dSxaM](https://www.youtube.com/watch?v=7Iej98dSxaM) (6:07, unlisted) went up at 03:52 UTC.
    The revised cut [kiKcnP2ZDz8](https://www.youtube.com/watch?v=kiKcnP2ZDz8) (6:00, unlisted, the issue's exact
    title) went up at 05:03 UTC.
  - The first cut's preheat sentence compared two different numbers: the time near the set point at the top flow
    (0.5 to 0.7 s) and the time in the whole heated zone at today's flow (1.6 s). The revised cut keeps them apart
    (PR 42's `simulation/cfd/README.md`).
  - Whisper round trip on the first narration: four phrases were misheard ("mass during" as "mastering", "at-line"
    as "outline", "bought" as "bot") or dropped ("chemistry"). They were reworded. In the revised narration only
    spelling differs (34 of 920 words: numbers and hyphens).
  - Re-filming PR 46's assembly at 1080p with no text on the frame (steps A8 and A15, and part B) met issue 41's
    visibility targets in every move: 15 of 15, 15 of 15 and 10 of 10. Part C can't be filmed alone, because the
    script returns after part A when part B isn't playing, so it wasn't used. The stills the script writes
    (`still_cell.png` and others) keep their overlays even with the frame text off, so the video uses frames from
    the clean MP4 instead.
- **Decided (working):**
  - Narration at speed 1.08 keeps the length near 6 minutes.
  - PRs 42 and 46 aren't merged, so their visuals come from their branches at pinned commits. `SOURCES.md` gives
    each shot's commit and its on-screen tag.
  - The robot's sample path is split between scenes 1 and 7 so no footage repeats.
- **Unsure / blocked:**
  - PRs 42 and 46 are still open. If either changes, the numbers in scenes 9 to 12 and the footage in scenes 1, 3,
    4 and 7 may need a re-check.
  - The first cut's title ends in "(first cut)", and it still has the preheat sentence fixed above. The upload token
    can't edit or delete videos, so Sterling may want to remove it in Studio.
  - The upload token can't add to the "design progression" playlist either; Sterling can add the video by hand.
  - The ORC MLIP production round was queued at 03:14 UTC (PR 42's thread). The video says only that the
    jobs were queued.
  - The email draft is about 180 words, over cringe-filter's 170-word email budget.
- **Next:** Sterling watches the revised cut, sends the email from `outreach/`, and adds the video to the playlist if
  he wants it there.
- **Time:** agent about 2 h (reading 0.2, script and narration 0.5, charts and builder 0.6, 1080p re-film 0.5,
  mostly waiting on renders, checks and uploads 0.2); person hands-on 0.

## 2026-12-12: twin child 2, the truth models, issue 72 ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/49035372922))

- **Asked for:** the twin's truth models (super-Claude hand-off on [issue 72](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/72), approved by Sterling):
  - growth and property truths with hidden effects, calibrated on Run 10's datasets;
  - the coupled heat-flow hook, heteroscedastic noise per output and fidelity;
  - an oracle with the hidden-truth check, figures against the literature, tests and porting notes.
  - Draft [PR 76](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/pull/76) into `claude/video-v3`.
- **Changed (on `claude/twin-truth`; 3354452, b63dcd2, d3d8537 and 04f09cc):**
  - the truth: `twin/truth.py` (the INTERFACES v0.2 truth call), `truth_growth.py`, `truth_mech.py`, `physics.py` and `noise.py`;
  - the fits and outputs: `calibrate_truth.py`, `oracle.py`, `calibration_report.py` and `truth_figures.py`;
  - `twin/tests/test_truth.py`, `twin/TRUTH.md` and the truth section of `twin/PORTING.md`;
  - `twin/data/` (calibrated constants, plus copies of 34 Run 10 files with their sha256) and `twin/out/truth/` (figures, report, oracle, manifest);
  - DEC-651 to DEC-654.
- **Found:**
  - **Growth fit:** reduced chi-square 2.0 over 560 residuals from 27 datasets.
    - In-situ curves fit to log RMSE 0.07 to 0.28, and BYU's heights to 0.51.
    - Terminal heights in Meshot 2009 and Plata 2009 scatter about 2x.
    - Density falls 1.7x from 3 to 20 min, against 2.9x to 5.1x in Li 2016.
    - Two constants sit at their bounds (p_sat, p_c).
  - **Property fit:** moduli from 1.9 to 895 MPa are matched within a factor of 2.1.
  - **Run-to-run scatter:** sized to Oliver 2013 (15 % height CV, 23 % density CV).
  - **True height maximum:** 10.8 +/- 0.6 mm over 16 seeds, at the hot, carbon-rich, fast-flow corner. That is 3x Meshot 2009's tallest forest, so it is an extrapolation. The campaign run's virtual lab puts its 2.5 mm maximum at the same corner.
  - **Screen check:** the kinetic model at an expert's starting constants ranks recipes at Spearman 0.74 against the truth.
  - **The modulus field:** the punch's column-equivalent reading grows with forest height, so `E_MPa` reports the axial modulus inverted with run 6's layer model (DEC-652).
  - **Engines:** the truth runs inside child 1's engine (one year of `run_one` with `truth=Truth(1)` in 12 s; no warnings). Child 4's `policies.py` and `surrogates.py` pass the static hidden-truth scan.
- **Decided (working):**
  - The oracle file lives in `twin/out/truth/oracle.json`, so one manifest covers every truth output.
  - `twin/PORTING.md` carries child 1's header plus this section only.
  - Decision ids 651 to 654 were chosen to avoid child 3's 631 to 637.
- **Unsure / blocked:**
  - The `perf` objective is a placeholder for Rob (DEC-653).
  - The cell has no data of its own yet.
  - The cyclic forms, the camera's edge effect, the shear-ratio error and the tar fault size are assumed.
  - Child 1's `twin/__init__.py` and child 4's policies are not on this branch, so 2 tests skip until they merge.
- **Next:** merge with the siblings in `claude/video-v3`; run the 2 skipped tests; Rob picks the performance target; replace the carried-over cell constants once the cell grows its first forests.
- **Time:** agent 1.1 h on modules, calibration, oracle, tests, figures and records; person hands-on 0 h.

## 2026-12-12: Twin child 1 of 6, the facility and discrete-event engine, issue 72 ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/49035371921))

- **Asked for:** [issue 72](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/72) (a hand-off from
  the super-Claude workflow, approved by Sterling). The brief:
  - `twin/INTERFACES.md`, which the five sibling runs pin to;
  - a discrete-event CNT lab (`twin/facility.py`, `twin/campaign.py`) with stations, the robot, BYU's staffed
    calendar, faults and maintenance, a ready day between days 60 and 100, decision windows and per-event
    consumption records;
  - a smoke test, a throughput report with a figure, and a `twin/PORTING.md` section.
- **Changed:** branch `claude/twin-facility`, draft PR 75 into `claude/video-v3`. All in `twin/`:
  - `INTERFACES.md` v0.2: recipe space, truth and policy calls, fidelities, events, ledger keys, seed record;
  - `facility.py`, `campaign.py`, `calendar.py`, `stubs.py`, `records.py`, `throughput.py`;
  - `battery.py`, `figures/make_figures.py` and `tests/test_smoke.py` (6 tests);
  - `FACILITY.md`, the `PORTING.md` section, and the results in `out/` and `figures/out/`, each with a
    `MANIFEST.json`.
  - Every row was rerun from one clean commit, 6b2c45d. The last push is 9565100.
- **Found:**
  - **Throughput.** One unattended cell tests about 5,440 forests per operating year (16 seeds, P5 to P95 5,000 to
    5,710). From day 0 that is 4,262 by year 1, 9,657 by year 2, 25,972 by year 5 and 53,336 by year 10.
  - **Conventional lab:** 368 tested a year, with child 3's `CONV` values (3 runs a workday, half the forests
    tested). That makes the cell about 15 times the conventional lab.
  - **Bottleneck.** The growth cell is busy 74 %, the indenter 16 % and the robot 8 %. Faults waiting for a person
    cost about 1,100 h a year, the largest loss.
  - **Agreement with the operations model** (PR 70's `operations/out/summary.json`), twin against ops:
    - its own case: 5,773 against 5,661;
    - 24-pocket hotel: 4,412 against 4,576;
    - weeknights only: 3,513 against 3,685;
    - staffed hours only: 1,389 against 1,434;
    - the cell-hour budget also agrees.
  - **Two cells** need about 144 pockets: with 72 they empty the hotel on weekends and test 10,086 a year; with 144
    they test 11,039.
  - **In-line film measurement** costs the cell about 1.6 min a run, about 2 %.
  - **The approved envelope:** a policy that ignores it falls to about 1,000 a year.
  - **Gas follows the recipes.** The operations model's hydrogen is the midpoint of a base and a high estimate, so
    it is about 3 times the twin's for the same recipe.
  - **Charging never holds the robot up:** the MiR250's lowest charge over a year of its events is 86 % with two
    cells.
  - **Reproducible.** The clean rerun matched 204 of 208 earlier rows bit for bit; the other 4 differ only in the year
    one part is booked. Three `PYTHONHASHSEED` values agree.
  - **Bugs found and fixed:**
    - a starved cell waited on a stale event;
    - forests waiting for the indenter held hotel pockets;
    - on the evaporator route, cells ignored coated coupons whenever no uncoated request was queued, and batches
      were about 2 coupons, each with a witness.
- **Decided (working):**
  - The conventional lab takes child 3's `CONV` mid values, so the twin has one conventional lab.
  - The evaporator coats full batches of 7 when the coated stock falls to 2 a cell.
  - A grow-only request maps between `insitu` and `final`.
  - `twin/seeding.py` and `twin/requirements.txt` are left to child 5.
  - No `decisions.csv` rows: these are modeling choices, not instrument decisions.
- **Unsure / blocked:**
  - The stub truth's cyclic retention is a placeholder until child 2.
  - The conventional furnace timing, the weekly indenter session, the 6 min cyclic block, the SEM's 10 min and the
    `envelope` case's limits are assumptions.
  - After merging `claude/video-v3`, `check_all.py` fails 11 checks: the trace check and 10 stale manifests outside
    `twin/`. They are the same 11 that fail on `claude/video-v3` at bbc5de9, so none come from this work. The four
    `twin/` manifests pass.
- **Next:**
  - Rerun the grid with child 2's truth and child 4's policies.
  - Child 3 regenerates its fixtures from this branch.
  - Measure coupon films between runs or once a lot.
  - Optionally, keep asking for in-envelope work while requests wait for a sign-off.
- **Time:** agent about 1.4 h, 22:38 to 00:00 UTC (reading 0.3, interfaces 0.2, engine and tests 0.5, runs,
  figures and checks 0.4, docs and provenance 0.2); person hands-on 0.

## 2026-12-12: twin child 3, supply and economics with costs by category, issue 72 ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/49035374162))

- **Asked for:** [issue 72](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/72), twin child 3 of 6, handed off by an approved super-Claude run. Port byu-vcl's
  `vertical-lab/twin/supply.py` and `econ.py` (round 6) for the CNT lab as `twin/supply.py` and `twin/econ.py`, with
  every price in `twin/prices.csv` (source URL, UTC read time, estimate flag). Keep four categories apart
  (consumables, running costs, labor, capital), per year and per tested forest. Also: substrates bought against made,
  a reorder point for every stocked item, byu-vcl's used-equipment rule, cost per forest and per dataset, a figure by
  year (autonomous against conventional), an API for children 4 and 6, and a `twin/PORTING.md` section. Branch
  `claude/twin-econ` off `claude/video-v3`, [PR 74](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/pull/74).
- **Changed** (commits bec1b54, 839fc36, 7a967d0, 04ccab3, c6260c5, 8c23c72, c3bf590, cb826ca and 604db1a, with merges of the base):
  - `twin/supply.py`: byu-vcl's market (drift, volatility and shocks; helium shocks matched to USGS), office delay,
    reorder rule and used-equipment rule, for gases, wafers, evaporator charges, liners and crystals, carriers and
    indenter tips.
  - `twin/econ.py`: the four categories per year and per tested forest; labor by role and task; parts per maintenance
    task and failure mode from `operations/`; capital from `bom/bom.csv`; F&A reported apart. It reads child 1's
    INTERFACES v0.2 ledger windows and per-event records, and has `run_cost` (the facility's fidelity names) and `cell_minute_cost` for child 4.
  - `twin/econ_campaign.py`: runs child 1's engine over seeds and years and costs each year.
  - `twin/econ_figures.py`: the two figures, and the helpers child 6 can use.
  - `twin/prices.csv` (54 prices, 26 estimates), `twin/ECON.md`, a `twin/PORTING.md` section, `twin/tests/test_econ.py`
    (28 pass, 1 skipped until child 1's engine is on this branch) and three fixtures from child 1's engine at 9b86364.
  - `twin/econ_out/`: `costs.md`, `facility_cost_by_year.md` and `.csv`, both figures, `reorder_points.csv`,
    `used_trade.csv`, the campaign's runs and `MANIFEST.json`.
  - Decisions DEC-631 to DEC-637 (agent-proposed).
  - `twin/tests/make_fixtures.py`, which rebuilds the fixtures (from child 1's `08cf708`, unchanged in content), and
    `outreach/twin/rate-requests-2026-12-12.md`: drafts, not sent, asking for BYU's cleanroom evaporator rate, a shared
    nanoindenter's rate and a robot service plan.
- **Found:**
  - A steady year (the operations model's): $31 a tested forest ($21 to $43) in the autonomous lab with cleanroom
    coupons, $29 ($21 to $39) with the in-cell evaporator, and $250 ($188 to $357) by hand. Labor is $161 of the $250
    by hand; capital is $10 of the $31.
  - Child 1's engine at 2efb9c4, and again at 6b2c45d with the same results, 16 seeds over 10 years: $35, $31, $31 and $31 a tested forest in years 1, 2, 5 and 10
    in the autonomous lab, and $213, $201, $206 and $204 by hand. Over ten years that is $31.07 against $204.98: 11
    times as many forests for 1.7 times the cost.
  - The per-event records and the ledger windows give the same year within 0.01 %.
  - Making substrates beats buying them: $8.18 a coupon from the cleanroom and $5.84 from the in-cell evaporator, with
    labor and capital, against $10.50 bought coated.
  - With DEC-201's one 15 mm format (21 coupons a wafer), cleanroom coupons cost $4.67 each with labor, less than
    the evaporator's $5.84, so the format decides which made route is cheaper (bears on DEC-202).
  - Used equipment: 20 of 34 lines pass byu-vcl's rule, with an expected saving of $41,303.
  - BYU publishes no rate for its cleanroom's evaporator or a shared nanoindenter; both now come from the University of
    Utah's published rate sheets ($78 and $50 an hour on campus), replacing unsourced $55 and $25. They are the largest
    price in the autonomous lab's cost per tested forest and the third-largest number by hand (`econ.sensitivity`).
  - Reorder points: over 16 seeds and 5 years, no day short in either lab.
  - BYU's federal rate agreement gives a staff fringe of 48.5 %; byu-vcl had assumed 35 %.
  - A first pass counted filters, gaskets, rings and calibrations twice (about $4,500 a year); fixed (DEC-632).
- **Decided (working):**
  - When the engine gives no hours by role and task, they are fit from the ledger's marginals; the fit is within 1 %
    of the event record.
  - Years 3 to 5 and 6 to 10 are even shares of the engine's 2-to-5- and 5-to-10-year windows.
  - The figure shows the cleanroom-coupon arm against the conventional lab; the in-cell evaporator variant (within
    0.4 % over ten years) is in its footnote and the table.
- **Unsure / blocked:**
  - 26 of the 54 prices are estimates, and four of those have no source at all: the conventional lab's hood share,
    O-rings and maintenance, and software.
  - Gas cylinder sizes are stand-ins, from other universities' published contract prices.
  - Child 1's per-event records count `tested` once per core-facility session; a `tested_n` field is asked for.
  - Is it intended that the conventional case waits for the ready day? Asked of child 1.
  - `check_all.py`: the same 11 failures as on the base branch, none from this work: the trace check and 10 stale CAD
    and proposal manifests. The new `twin/econ_out` manifest passes.
- **Next:** child 4 calls `run_cost`, and child 6 uses `cost_by_year` and the figure helpers. When child 1's engine
  changes, rerun the campaign (`python -m twin.econ_campaign --engine <checkout> --seeds 16 --years 10`).
- **Time:** agent about 1.5 h of work (22:38 to 00:05 UTC), then hourly checks of PR 70 and the siblings to 03:55 UTC
  (four merges of the base, the fixtures rebuilt), on porting, sourcing prices, the campaign (9 minutes of CPU),
  figures and the records; person hands-on 0 h.

## 2026-12-12: main merged into issue 59's branch, G46 at the scripted gates, PR 62 ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48921622410))

- **Asked for:** [PR 62](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/pull/62) (Sterling approved
  merging it). The steps:
  - merge `main` (PR 57, issue 48's fidelity gates, and PR 61) without a force-push;
  - resolve the 10 conflicts by hand;
  - make G46's 248A-based fixes pass PR 57's gates (`check_fidelity.py`, `check_mating.py`);
  - rebuild the generated outputs with their scripts;
  - run `check_all.py`, push and report.
- **State:** merged ([5a85d83](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/commit/5a85d83)) and
  pushed with the fixes and rebuilds below. The PR description has a section on the merge, and DEC-989 is cited there.
- **Conflicts, by hand:**
  - `decisions.csv`: both sides added DEC-988. Main's (issue 48's gates) keeps it, issue 59's MKS 248A decision
    is now DEC-989, and the two mentions in issue 59's entry follow.
  - `worklog.md`: every entry is kept, newest on top by when each run started (PR 57's merge run, then issue 59,
    then issue 48), with CRLF line endings kept.
  - `vendor_table.py`: issue 48's rewrite, plus G46's USED entry and a paragraph on MKS's file. The "tight gates
    by hand" section is superseded by the scripted row, as PR 57's merge did for SS-400-3.
  - `vendor_vs_reconstruction.md` and the six manifests: regenerated by their scripts (below), not merged.
- **G46 at the scripted gates:**
  - **Surface gate:** as merged, `outline="cad"` failed only this gate: 0.125 mm on the mounting face and 0.408 mm
    at the collar's top corners. Those are exactly the photos' 0.3 mm corner fillets and 0.5 mm collar chamfer
    against the file's sharp edges; the hand check had excluded points within 0.6 mm of an edge. The variant now draws
    those edges sharp (the default keeps them) and passes with no `fidelity.exceptions`: mating 0.000 mm (13 of 13),
    box 0.000 mm, surface 0.002 mm on mating faces and elsewhere, volume 0.00 %.
  - **`check_mating.py`:** 13 of 13 matched at 0.0000 mm.
  - **`check_dimensions.py`:** issue 48's check of the 10-24 holes' minor diameter was written for the tap-drill bore
    drawn before, and missed by 1.01 mm against the major diameter issue 59 draws. It now checks the major diameter
    (DEC-989). B's note and the probe points of six checks follow the moved features. Result: 19 of 19 pass (worst
    0.010 mm).
  - **G45:** 11 of 11 (worst 0.024 mm).
  - **Records:** `part.yaml` (`tight_gates.scripted`) and `RECONSTRUCTION.md` say so.
- **Vendor table:** `check_fidelity.py --with-default` ran over all 113 cached files, in three processes. MB3030_M
  was missing from this run's cache clone and was fetched again (sha256 matching). Result: 32 pass, 32 explained,
  49 fail; the 112 earlier rows reproduce main's table byte for byte. `before_issue48.json` gains G46 as PR 62 left
  it (FAIL, surface 0.408 mm).
- **`tight_gates.py`:** it called `check_mating.features()`, which PR 57 replaced with `fidelity_gates.census()`, so
  it failed on main too. The old function is now kept in the script, and the README notes that it needs `rtree`. Re-run
  on G46: mating-face surface 0.0008 mm.
- **Rebuilt:** each of the six stale folders was re-run with its recorded command and compared file by file with
  main's: bytes, pixels for images, and for STEP files every geometry entity and each part's color.
  - **Growth** (`cad/out`, `cad/img`, `build/img`): no content change.
    - The parts list and gas tables are byte-identical, and `report.md` differs only in its commit line.
    - The STEP differs only in its timestamp and the order of its color records.
    - Every still and step image differs only in its caption's commit; the GIF also in its palette.
    - Main's files are kept, and the manifests are written at 635bb55 with that reason. Committing them would have
      added about 38 MB with no change in content.
  - **In-situ:** the renders, the orbit and the 12 step images were PR 40's, from before issue 48's library and model
    changes. They are regenerated and committed. Both STEP exports match main's in geometry and color, so they are
    kept.
  - **Mechanical:** the renders and animations were also PR 40's, from before issue 48's changes (the MB3030/M
    breadboard's holes, for one), and are regenerated. The STEP differs in 49 geometry entities (axis directions) and
    is committed.
  - **Crash:** the first in-situ run aborted in VTK's SSAA shader while the CPU and memory were saturated. Run again
    alone, it passed.
- **Checks:** `check_all.py` ran from 03:58 to 04:57 UTC, after the rebuilds: 40 of 42 checks pass.
  - **Passing:** the CAD checks of all five models, the in-situ assembly replay, the interfaces (6 pass, 8 open,
    0 unexpected), vendors, safety calculations, bibliography, memo quotes, 18 of the 19 manifests, and the control tests
    (82 passed: pytest, jsonschema and event-model were installed in the CAD venv this time).
  - **Failing:** the two that issue 48 left on main on purpose: the growth assembly's step 3 (the LabJack T7's screws)
    and `design/integrated/out` (its video waits for PR 46).
  - **`check_dimensions.py --all`:** 87 parts, 962 dimensions, 70 pass and 17 fail, as on main.
  - **Mergeability:** GitHub reports the PR mergeable (clean). Main gained PR 64 during the run (the ORC workflow and
    `CLAUDE.md` only), which merges cleanly.
- **Unsure / for Sterling:**
  - **Tapped holes:** issue 48 draws them at the minor diameter on parts without vendor CAD (Swagelok 6LVV-DPS4-O's
    M5, for one). G46 now draws its 10-24 holes at the major diameter, as MKS's file does (DEC-989, agent-proposed).
  - **Growth files:** main's are kept where the rebuild changed only the caption's commit.
  - **`design/integrated/out`:** stale, as on main; its video waits for PR 46.
- **Time:** agent about 2.2 h; person 0 h.

## 2026-12-11: assembly animation re-filmed so every step is visible, issue 41 ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48713483915))

- **Asked for:** Sterling's issue 41: re-render the animated assembly so every step is visible. Plan the camera
  per step from visibility (depth-buffer scoring of candidate views, eased camera paths, zoom in on small parts
  and fasteners, then pull back), use transparency deliberately (occluders at 10 to 30 % or ghosted, fitted
  parts muted, the active part and its mates in full color, section cuts where the action is inside, a
  legend), measure every frame (at least 70 % of the part and 90 % of its mating features visible while the
  joint is made), keep text readable, add establishing shots, keep the robot path stopping before the IF-17
  clash, write the rules into the cad-and-visualization skill, render with reconstructions only, upload
  unlisted and list the video ID for the playlist.
- **State:** done; the filming rules and the targets' application are agent-proposed (DEC-999) and wait for
  Sterling. Commits d0ceed1 (visibility engine), 2784e5e and 3a5ef69 (planned shots, ghosting, section cuts,
  per-frame metric, skill rules), f6ccd33 (each part's final approach framed), 7cad4e3 (robot path in planned
  segments, DEC-999), 0beb960 (pinned stills, links), 4a87ace (outputs), and the records' commit.
- **How each step is filmed:** `design/integrated/visibility.py` (new) scores 37 to 49 candidate views per
  shot with a depth-only pass at twice the movie's field of view (the frame edge and the text boxes count as
  hiding); `animate_assembly.py` plans a view per step and a close view for each fastener or small part,
  checks it with its ghosts and cuts applied, and replans from the next best if it falls short. Transparency
  language: fitting now (full color, orange outline), what it fits to (full color), already fitted (muted),
  see-through (15 %, gray edges: anything in front, walls, enclosures, qty-0 options), section cut (red
  outline). The robot path is filmed in segments: close at each station, a follow view while driving, with the
  closed pod and the arm's links see-through where they hide the gripper and carrier.
- **Result (full render at 7cad4e3, 4757 s, 7123 frames):** 126 of 127 moves meet both targets in every joint
  frame; 1 is below target with a reason: A3 B106, the E5CC's mounting adapter, whose inner faces (about 30 %
  of its surface) lie against the controller's body once it slides on, so it stays at 68 % while its joint stays
  at 100 %. Over all 1600 joint frames the part is on target in 1593 (the other 7 are B106; median 100 %) and
  the mates in all 1332 frames that have mates (lowest 91 %). Robot path (no joint): gripper and carrier at
  74 % or more in all 329 frames, median 100 % (0 % at the lowest before the path was filmed in segments).
  Table: `design/integrated/out/visibility.md`; every frame: `visibility_frames.csv`; planned shots:
  `camera_plan.json`. The motion check is unchanged: the path stops before the IF-17 clash (frame 970).
- **Video:** [UNrAEQ3AlH4](https://www.youtube.com/watch?v=UNrAEQ3AlH4) (unlisted, 4 min 57 s), uploaded from
  the committed MP4 (the render re-encoded at CRF 25, 21.7 MB; the render's own file is 90 MB); GIF under
  5 MB. Stills: `still_section.png` (step 8, the cross cut open as the stage rises in), `still_ghost.png`
  (step 15, G12 behind the see-through exhaust cross) and a new `still_cell.png` (the robot arriving at the
  growth module, carrier in hand; the overview's caption follows it).
- **Also fixed:** the money box's id column no longer overlaps its text (noted in the PR 40 entry); tags sit
  above the part and its joint; the module total moves above the key when they would overlap.
- **Open:**
  - Sterling adds the new video to "Autonomous CNT growth instrument: design progression" (overview
    question 89, updated); the upload token can't edit playlists.
  - DEC-999 (how the animation films each step) is proposed (DEC-986 on PR 46, renumbered to DEC-999 at
    the 2026-12-18 integration, since main's Lesker VacuCAD decision holds DEC-986).

## 2026-12-11: integration pass of the simulation wave, runs 1 to 10, PR 42 ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48764330663))

- **Asked for:** Sterling's "Integration pass for the simulation wave (runs 1 to 10)" comment on PR 42: finish run 10's
  loose ends, cross-validate the analyses against each other and against run 10's data, fold the results into the
  records (requirements, overview section 7a above all the preheat residence, interfaces, risks, decisions as
  proposed, an "Analyses" section with one figure per analysis), test Edison once, a results reel (unlisted), and the
  PR description with a summary table and merge readiness. Leave `simulation/mlip/` (run 11) alone.
- **Changed:** `requirements/` (notes on 21 requirements, new REQ-314, REQ-407, REQ-951; 11 new risks including
  RISK-315, 6 updated; SQ-01, SQ-07, SQ-31), `decisions/decisions.csv` (18 proposed rows), `docs/interfaces.md`
  (IF-07, 08, 11, 12, 13, 14, 20), `docs/overview.md` (section 3a, 7a item 1 bounded and items 8 to 17, questions 91
  to 98, links re-pointed), `simulation/plan.md`, `simulation/orc/HANDOFF-orc.md`, `simulation/worklog.md` (the ten
  runs' entries merged), `facility/requirements.md`, POC-301's predictions, four vendor drafts (nothing sent), and
  `simulation/integration/` (hand-off status, the Edison test, two cross-check reports, the reel), `simulation/WAVE.md`
  (status line), `design/growth/README.md` (runs a day), and the cad-and-visualization skill's install line (python-fcl).
  Run 10's loose ends in `simulation/validation-data/`: the three thermal sets re-read in full, the five held-back
  sets' references checked (4 fixes), a fifth blind re-check (83 rows; 3 wrong values fixed, among them the Bedewy
  2011 digitizer, which had read the fit line instead of the markers).
- **Found:**
  - The preheat residence (overview 7a item 1) is bounded: 0.90 s mean and 0.66 s within 25 K of the set point at
    1200 sccm (CFD), and the chemistry needs a treatment, not 1 s (768 to 809 C reproduces BYU's 750 C hot-wall
    treatment). BYU's current recipe (649 sccm) already gets 1.63 s; which recipe REQ-311 reproduces is Rob's call
    before the proposed restatement (DEC-330).
  - The cross-checks moved design numbers: REQ-310's cycle is 51.8 to 71.4 min (run 5's stage cools three times too
    fast), the stage needs about 208 W and 16.5 A for a 750 C substrate once its convective loss is counted, the
    stage's thermal growth (7.7 to 8.8 um during a growth) means reading the height against the coupon, the chiller
    needs about 250 W, and REQ-404's 10 ug has a margin of only 1.6 to 3.5 on a 300 um BYU forest (4 to 9 kg/m3).
  - A check of the two summary tables against the runs' files: DEC-957 had the unbraced bench's 0.27 um for the
    braced bench (0.58 um, which misses REQ-405's 0.5 um on an upper floor); fixed, with run 8's interval and four
    wordings. The "about 41 runs a day" of sizing S8 is 20 to 28 with the REQ-310 cross-check.
  - Edison refuses the repository's key exactly as it refuses a made-up key (403), so the key is not accepted.
  - `check_all.py`: 60 of 60 pass, 0 skipped, with the CadQuery environment (Python 3.12, CadQuery 2.8.0), and
    60 of 60 again on the state with `main` merged in (9f219d9); the robotics checks failed with "No FCL Available"
    until python-fcl was installed. `check_datasets.py`: 92 of 92.
- **Decided (working):** results that miss a requirement are `not verified` with a note, never `fail`; run 7's
  DEC-410 and 411 became DEC-411 and 412; the reel's MP4 stays out of git (the script remakes it); `main` merged into the branch
  (PR 47 landed during the pass), keeping both sides of two append-only conflicts, and the wave's branch-circuit
  decision renumbered from DEC-986 (taken by PR 47) to DEC-987 (and to DEC-998 at the 2026-12-18 integration, since main's SS-400-3 decision holds DEC-987).
- **Unsure / blocked:** none of the 18 decisions is accepted; the design-file hand-offs (bench members, BOM lines,
  the envelope's cell volume, POC plans beyond POC-301) are left for each subsystem's next round; the runs' own
  results that the cross-checks say should move stay until their owners rerun them; the reel is not in the playlist
  (the token cannot edit playlists).
- **Next:** Rob's answers on the recipe (REQ-302, REQ-311), REQ-404's basis and the 7a items; Sterling's on the pick
  temperature, the playlist, the Edison key, the vendor drafts and the ORC rounds; run 11's results.
- **Time:** agent about 3.5 h of the 6 h plan (10:31 to about 14:05 UTC), with three helper agents (run 10's checker
  used three forks of itself) and a final table checker; person hands-on 0 h.

## 2026-12-11: main merged into issue 48's branch, SS-400-3 at the tight gates, PR 57 ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48873545390))

- **Asked for:** [PR 57](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/pull/57) (Sterling approved
  merging it): merge `main` (PRs 49, 53, 54, 55, 56, 58, 60) into the branch without a force-push, resolve the 12
  conflicts keeping both sides' intent, make SS-400-3's TraceParts fixes (PR 53) pass issue 48's gates, rebuild the
  generated outputs with their scripts, run `check_fidelity.py`, `check_mating.py` and `check_all.py`, and update the
  PR's before/after table.
- **State:** merged ([c979de3](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/commit/c979de3)) and
  pushed; GitHub reports the PR mergeable.
- **Conflicts, by hand:** `decisions.csv`: both sides added DEC-987; main's (SS-400-3) keeps it and issue 48's gates
  decision is DEC-988 (its two mentions in issue 48's entry follow). `worklog.md`: both sides' entries, newest on
  top; PR 54 left the file with CRLF line endings on main, kept. `vendor_table.py`: issue 48's rewrite, plus main's
  SS-400-3 row (growth G52) and a note on its TraceParts source; main's "tight gates by hand" section, meant for
  until issue 48's scripts merged, is superseded by the scripted row. Swagelok's `_write_yaml.py` (both sides changed
  it, merged cleanly): a rewrite now also keeps `fidelity.exceptions` and `fidelity.mating_faces`, as main's change
  keeps `tight_gates`; every Swagelok part.yaml was regenerated from the merged sources (the twelve others unchanged).
- **SS-400-3 at issue 48's gates:** as merged it failed (tube sockets and threads at 0.100 and 0.0625 mm in diameter,
  surface 0.497 / 0.621 mm, volume -6.02 %): PR 53's exceptions sat in its `tight_gates` block, which the scripts
  don't read, and PR 53 had not applied the 0.25 mm surface gate. They are now `fidelity.exceptions`, each scoped by
  region and face type (tube sockets, the 7/16-20 threads, edge breaks within 0.3 mm of an edge, the internal
  volume), plus one PR 53 did not list: the inside corners between the arms, which MS-01-140's p. 40 art rounds (1.5
  mm, as the model draws them) and the file draws sharp (0.62 mm). Result: explained, with the worst gated mating
  feature 0.001 mm, the box 0.000 mm and the surface 0.040 / 0.225 mm; `check_mating.py` explained (6 of 10 matched,
  4 excepted); `check_dimensions.py` passes its 19 catalog dimensions.
- **Vendor table:** `check_fidelity.py --all-cached --with-default` over all 112 cached files (MB3030_M's Thorlabs
  file was missing from this run's cache clone and was fetched again, sha256 matching). The 111 earlier rows
  reproduce issue 48's table byte for byte; with SS-400-3, 31 pass, 32 explained and 49 fail. The Before column is
  now a committed file, `design/integrated/fidelity/before_issue48.json` (issue 48's before rows, read back from its
  table, and SS-400-3 as merged), so the table can be regenerated. `check_mating.py --all-cached`: 52 pass, 14
  explained, 46 fail. `check_dimensions.py --all`: 87 parts, 962 dimensions, 70 pass and the same 17 fail; 86 have no
  vendor CAD now (69 pass).
- **Rebuilt:** growth, with each folder's recorded command (CNT_VENDOR_CAD=off): `model.py` (33 checks pass; 8911
  pairs, no overlap), the STEP, `report.md` (only the two tee groups change, 25.3 to 25.7 and 16.8 to 17.1 cm3, as in
  PR 53), the gas tables (unchanged), the bench still, `render.py --only all` and the 19 build-step images
  (ASSEMBLY.md unchanged). In-situ and mechanical: the merge changed `cad/library` only in Swagelok's folder and
  `MANUAL_DOWNLOADS.md`; these models load no Swagelok part, and the 17 other parts that use `_swagelok.py` build
  with the same volume and box before and after the merge. Their `model.py --out`, re-run at c979de3 into a
  temporary folder, matched the committed outputs (checks and parts lists identical, reports but for the commit line,
  STEP exports the same solids, volumes and boxes), so their three manifests were written at c979de3 with that reason.
- **Checks:** `check_all.py` (48 min, after the rebuilds): trace, the roll-up, the rolled-up BOM and the six subsystem BOMs, the CAD checks of
  all five models (growth, in-situ, mechanical, robotics, safety), the in-situ assembly replay, the interfaces (6
  pass, 8 open, 0 unexpected), vendors, safety calculations, bibliography, memo quotes and 18 of the 19 manifests
  pass. The two failures are the ones issue 48 left on purpose: the growth assembly's step 3 (the LabJack T7's
  screws, left for Sterling) and `design/integrated/out` (the video waits for PR 46). The cntctl tests were skipped
  (pytest, jsonschema or event-model not installed).
- **Unsure / for Sterling:** the SS-400-3 exceptions are agent-proposed (DEC-987, DEC-988); the inside-corner one is
  new, a reading of catalog art against Swagelok's file. The earlier items in issue 48's entry still stand (the
  LabJack T7 screws, the video once PR 46 is in, 5537T536, DN-T12-A, 63-442, BOM G70).
- **Time:** agent about 1.7 h; person 0 h.

## 2026-12-11: MKS Instruments CAD through the lab Pi, issue 59 ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48870899370))

- **Asked for:** [issue 59](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/59): MKS CAD for G45
  (AA01A13TGAS3B00000) and G46 (0248D-10000SV), and any other MKS or Granville-Phillips part with CAD on mks.com.
  The method is issues 45 and 50's: sign in once with Sterling's mks.com account, cache the files, register their
  sha256, check the reconstructions at issue 48's tight gates, note prices and lead times, and hand the files over
  encrypted.
- **State:** done. DEC-989 is agent-proposed. Nothing was ordered, carted or asked of MKS.
- **How:** the server-rendered family pages were plain-fetched first, and they flag 2D and 3D CAD per part. Then
  plain headed Chrome on Xvfb went through the CubXL Pi (AS6510), driven only by `xdotool` (`scripts/mks/`).
  - It signed in once at 20:43 UTC with no captcha or code prompt.
  - The site showed "You are not authorized to perform this action" over its registration form, but the session
    worked until about 20:51. The form was not filled in and the sign-in was not repeated.
- **Found:**
  - **G46:** no CAD for the 0248D-10000SV itself. The 248D page's gated "3D Model Files" resource links MKS's 248A
    file with 1/4 in. tube compression fittings (`0248A_1-4TUBE.stp`, cached and registered).
  - **Failed downloads:** the per-part STEP of the same-body 0248D-20000SV failed twice with MKS's own error.
  - **G45:** no 3D model or DXF for any AA01A.
  - **145-0025K-24VDC (the Vacuum Sentry that G42 follows):** no CAD.
  - **Granville-Phillips:** none in the BOM.
- **G46 checks:**
  - **Body fixed from the file:** B exactly 3.38 in.; the block and collar a 1.50 in. cube with the parting groove
    at 1.30 in.; the collar screws on a 1.60 in. circle; the 10-24 holes at the major diameter.
  - **New `outline="cad"` variant:** draws the file's coil, coil nut and simplified fittings for the checks. These
    disagree with Figure 3 and the photos, or are simplified.
  - **Tight gates on the variant:** box 0.000 mm, volume -0.02 %, 12 of 13 cylinders at 0.000 mm, mating-face
    surface 0.0008 mm away from edges. The 13th cylinder is a loose internal surface.
  - **Default against the file:** box x +12.04 mm (the finger-tight Swagelok nuts), volume -7.9 %.
- **Outputs:**
  - `cad/library/mks-instruments/*/part.yaml`, G46's `build.py` and `RECONSTRUCTION.md`;
  - `scripts/mks/` and `scripts/traceparts/tight_gates.py` (the MKS 248's mating faces);
  - `sourcing/2026-12-11-mks-pages.md` (prices and availability for issue 51);
  - `outreach/growth/mks-248d-cad-questions.txt` (a draft for Sterling);
  - the fidelity registry and table;
  - the encrypted pre-release `vendor-cad-mks-20261211`.
- **Checks:** `check_all.py` with CadQuery (21:10 to 21:57 UTC) exited 0 with 40 of 41 checks passing; the
  control tests were skipped there (no pytest in the venv) and pass when run separately (82 tests). The fast
  checks re-run on the final tree pass (34 of 34). The interfaces are unchanged (6 pass, 8 known open).
- **Next (Sterling):**
  - decrypt the drop into `cnt-vendor-cad` and delete the pre-release;
  - accept or change DEC-989;
  - send the MKS questions if he agrees;
  - decide whether to complete MKS's registration form, which may be what the site's "not authorized" banner wants.

## 2026-12-11: CAD fidelity gates at hundredths of a millimeter, issue 48 ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48809124755))

- **Asked for:** [issue 48](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/48): tighten
  `check_fidelity.py` and `check_mating.py` from 1 to 2 % to absolute gates (mating 0.025 mm in radius or diameter,
  0.05 mm in position, 0.1 deg in axis; envelope 0.1 mm or 0.1 %; surface max 0.1 mm on mating faces and 0.25 mm
  elsewhere; volume 0.5 %), re-run every cached vendor file, fix what misses, check the parts with no vendor CAD
  dimension by dimension, and carry the changes downstream.
- **State:** done for this run; every reading, exception and CAD-true variant is agent-proposed and waits for
  Sterling (DEC-988).
- **Gates and tools:** `cad/library/fidelity_gates.py` holds the gates, the exception format
  (`fidelity.exceptions` in part.yaml: gates, region, face types, what, kind, reason) and the measurements both
  checkers share: a feature census (cylinders, knife edges, datum planes), exact point-to-surface distances with libigl
  on about 400,000 samples of the maker's faces, and a guard that drops mesh triangles cutting across their own face
  (one on QF50-200-T read as a 23.5 mm miss) and faces with no area (point-sized empty shells in McMaster's screw
  files). `check_dimensions.py` checks parts with no vendor CAD against their drawings (`fidelity.dimension_checks`,
  each with its source). `design/integrated/fidelity/vendor_table.py` writes the before and after table.
- **Vendor files:** all 111 cached vendor files (Lesker, Thorlabs, McMaster-Carr, Edmund, Accu-Glass, AutomationDirect, MEAN WELL, Banner, Robotiq, Agilent, Omron and the rest) re-run at the new gates: 9 passed and 102 failed before; now 31 pass, 31 are explained by listed exceptions and 49 fail, each with a note saying what matches (mostly envelope models of complex products, the cast KF clamps and the valve bodies). The files that contradict their own drawings (QF50XQF40, QF40-150-C, VZCUA38, C41411000, QF25-100-C, and CV0150SVQF's neck) keep the drawing as the default, which the assemblies use, and are compared with a CAD-true variant. The volume gate is skipped where the maker's file is surfaces only. Table: `design/integrated/fidelity/vendor_vs_reconstruction.md`.
- **No vendor CAD:** all 87 library parts with no 3D vendor file are checked dimension by dimension by `check_dimensions.py` (962 dimensions, each at the drawing's tolerance or 0.05 mm, with its source in part.yaml): 70 pass, 17 fail, each a conflict between two of the maker's sources or between a published figure and the evidence the model was fitted to, noted in its part.yaml.
- **Downstream:** one full `check_all.py` run (18:50 to 20:15 UTC, while the last fixes landed) passed every BOM, trace, interface, safety-calculation, bibliography and memo-quote check and the in-situ, mechanical, robotics and safety CAD checks. What the tighter parts changed in the assemblies, each fixed and re-checked: the DIN rail profile turned right way up, so the growth controls' devices take it out of their backs (they had overlapped the rail by 6 to 636 mm3); the leveling mount's hex top 0.5 mm lower, so 6.0 mm of exposed stem keeps the legs at 677.5 mm, on McMaster's cut step; the in-situ BA2 base screw seats on the measured 6.858 mm counterbore floor, and the PH6's spring plunger is an engaged joint in the model and an allowed contact in the assembly replay; the 9D-K40's jackscrew holes clear the PEEK cable in the mechanical model; the safety panel takes the 105 mm WMZT2C10, the duct screws go through the ducts' base slots (BOM E827's placement list), and the enclosure hangs on its feet, 5.461 mm off the wall, in the safety layout and the integrated animation. Regenerated: the safety, in-situ, mechanical and growth outputs and the renders of the six library parts that changed visibly; manifests of renders that still stand say why. `bom/rollup.py --check` passes. Still failing on purpose: the growth assembly's step 3 (LabJack T7, below) and `design/integrated/out` (the video, below).
- **Unsure / for Sterling:** every exception, reading and CAD-true variant is agent-proposed (DEC-988). To
  review first: the 5537T536 exception (its STEP draws each T-nut's spring strip uncompressed, curling 2.7 mm past
  the slot floor, so the strips are left out); DN-T12-A, whose passing model (850 coordinates traced from
  AutomationDirect's STEP) was left out as close to a copy of reserved geometry; the LabJack T7's keyhole mount, which
  needs longer screws (M4 x 14 in place of BOM G81a's M4 x 10) and a lift-and-slide step 3; the safety panel's duct
  ends, which cover the subpanel's stud holes (there before this run); Edmund's 63-442 STEP, which swaps the base's tapped and clearance holes against our reading of its drawing; and BOM line G70, which still cuts the legs to 717.5 mm while the model has had 677.5 mm since the deck was lowered 40 mm (before this run). The Lesker questions draft
  (`outreach/growth/kurt-j-lesker-vacucad-questions.txt`) is ready for Sterling to send.
- **Next:** re-render the assembly video once PR 46 (issue 41's camera rules) is merged,
  since the safety panel's devices moved visibly, and upload it unlisted; the T7 screw change; the cast clamps, valve bodies and envelope models of products that still fail are listed with
  their notes in the vendor table; the subsystem screening reports (mechanical and safety `library_fidelity.md`,
  robotics `fidelity.md`) still use their own 2 % box check.
- **Time:** agent about 6 h (one session plus six sub-agents in worktrees); person 0 h.

## 2026-12-11: Used-market sourcing through the lab Pi, issue 52 ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48816352862))

- **Asked for:** [issue 52](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/52): used, surplus
  and refurbished alternatives for the expensive and long-lead BOM items, searched through the lab Pi with headed
  Chrome and plain automation; no sign-ins, bids, offers, messages or carts; safety-critical sensing stays new;
  `bom/bom.csv` untouched because the issue 51 audit is rewriting it.
- **State:** done; every ranking and recommendation is agent-proposed. Nothing was bought, offered or asked of any
  seller.
- **How:** `rig.sh check` first (exit network AS6510, Brigham Young University). Chrome driven over CDP with
  Playwright: plain loads, typing and scrolling, one shared pace per site. The lead searched robotics while three
  helper agents searched growth and vacuum, gas and safety, and characterization and testing through the same
  browser. 307 page loads, 15:44 to 16:37 UTC, plus a university and government surplus round at 17:07 to 17:13.
- **Blocks:** eBay returned a 403 error page at 15:44, so eBay listings were read through search snippets and
  PicClick; BidSpotter showed a bot check at 15:55, so the MiR250 auction catalog is unread. Two false positives
  (LabX's footer text, Google result snippets) were checked on the screenshot and cleared, and the detector was
  narrowed.
- **Outputs:** `sourcing/2026-12-11-used-market.md`, `sourcing/used-candidates.csv` (145 rows),
  `sourcing/used_savings.py` and 42 listing crops in `sourcing/img/2026-12-11/` (seller names covered, no contact
  details).
- **Found:** rank-1 used candidates could save $16,468 to $21,561 against the BOM's new prices on lines marked
  `consider`, and a further $22,857 to $39,183 where an open question decides (mostly a used UR10e arm on a new
  MiR250, and a HEPA balance enclosure instead of the XPert Nano). Several BOM new prices look off (Hand-E high;
  MiR Charge, MiR250 and XPert Nano low); the list is in the report for issue 51.
- **Working decisions (agent-proposed):** spec match and evidence rank before price; savings count only each
  line's rank-1 `consider` or `check-first` candidate, options excluded; recalibration adders are estimates (Alicat
  $250 plus $136 for supply and cable, Transducer Techniques $200, Vaisala $600); SF13, SF16, SF1, G86, G87 and G56
  stay new.
- **For Sterling:** open any eBay listing by hand before relying on it; the seller questions in the report; whether
  BYU purchasing and the MRI budget allow used items; whether MiR or Enabled Robotics will commission a customer's
  UR arm on a new MiR250.

## 2026-12-11: TraceParts vendor CAD signed in, SS-400-3 compared at the tight gates, issue 50 ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48812118006))

- **Asked for:** [issue 50](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/50): download vendor CAD
  from TraceParts signed in with Sterling's new account, first the 13 Swagelok parts in `cad/library/MANUAL_DOWNLOADS.md`
  and then every other wanted row, at the exact part number and the BOM's configuration; register the files in
  `part.yaml`, check each part at issue 48's tight gates and fix what misses; hand the files to Sterling only as an
  age-encrypted pre-release; stop at any MTCaptcha.
- **State:** stopped early at TraceParts' captchas, as the issue asks; one file obtained and used. Every reading below is
  agent-proposed and waits for Sterling.
- **Browser:** the issue 45 method. Headed Chrome on Xvfb with its own profile in /tmp, through the CubXL Pi tunnel,
  driven only by `xdotool`, with the page read from screenshots by OCR; no CDP, Playwright or stealth. Scripts and
  lessons are in `scripts/traceparts/` (README). Signed in once with no captcha.
- **Downloads and the two stops:**
  - Swagelok SS-400-3: STEP AP214 at 15:24 UTC (a zip with `ss-400-3.stp` and a properties `.txt`).
  - Swagelok SS-400-1-2: "The CAD file delivery of this product has failed" for AP214 and for AP242 (one try each).
  - 15:30 UTC: an MTCaptcha in the download box on the third part. Not solved, not retried; downloads stopped.
  - A search-only pass (no part pages, no downloads): 32 searches 23 to 41 s apart from 15:32 UTC. At 15:46 UTC
    TraceParts showed "Temporarily unavailable" and then a site-wide "CheckPoint" captcha. Not solved, not retried; the
    browser was closed and its signed-in profile deleted.
  - The page counted "0 / 6 CAD downloads from limited catalogs, renews every 24 hours".
- **On TraceParts at the exact part number:** Swagelok SS-400-3 (downloaded), SS-400-1-2 (delivery failed), 6LVV-DPS4-C,
  6LVV-DPS4-O, SS-400-4, SS-400-61 and SS-400-9; IDEC FB1W-111Y, FB1W-111Z, HW1B-M1F10-S and XW1E-BV402M-R (only in
  the RS Americas distributor catalog); Omega KMQIN-062U-24 (DwyerOmega catalog). **Not on TraceParts:** Swagelok
  6LVV-DPLS4, 6LVV-DPS4-CM-2, SS-4C-1/3, SS-4FW-7, SS-CHS8-1/3 and SS-SS4; Agilent KASW025025; Macurco GD-6 and OX-6;
  MKS 0248D-10000SV and AA01A13TGAS3B00000; Alicat's three MFCs; Transducer Techniques GSO-100 and GSO-1K; ER-FLEX,
  MiR250 and MiR Charge 48V; McMaster 14035T22; MTI TQ25D1000. **Not checked:** MK2-M5 and OTF-1200X-S (page errors),
  102746, G200X, DMA850 and TMA512 (the captcha). Each row of `MANUAL_DOWNLOADS.md` now says which.
- **Handed over:** the pre-release `vendor-cad-traceparts-20261211` carries one asset, the tar of the download tree
  (with `MANIFEST-traceparts.md`, the download and search logs) encrypted with age v1.3.2 to Sterling's key: sha256
  `4d2f4bec6a8b49eb8df08f8f99f469ab01ee2bdf254f797aceaf4d82db3f3891` (276,744 bytes). Downloaded back and checked;
  nothing unencrypted left the runner.
- **Registered:** `swagelok/SS-400-3/part.yaml` lists `ss-400-3.stp` (sha256 `eefa2705...`), its `to_part_frame`,
  `fidelity_only` (a simplified envelope: nut fused to the body, no ferrules or thread form, the tube socket at the tube
  OD) and `build_kwargs: {nut: cad}`. The terms quote TraceParts' General Terms of Use, section 5.
- **Fixed from the file** (the catalog gives none of these; they had come from catalog art):
  - each arm's end face is 0.844 mm farther from the center (body flats: max 0.99 mm off, now 0.000 away from edges);
  - the thread relief radius is 0.173 mm smaller, and the relief runs to the stop's plane with a 45 deg lead-in;
  - `to_part_frame` keeps the run axis on the file's (translate z 0, not the box-centering 0.018 mm).
  - The nut's hex differs from the catalog's 9/16 in. (0.064 mm smaller across flats), so the default keeps the catalog
    and `build_kwargs` select a CAD-true variant (`nut='cad'`) for the checks, as issue 45 did for QF50XQF40 (DEC-987).
  - `_swagelok.py`'s `port_body`, `nut` and `tube_port` take per-part options; the defaults leave the other parts as
    they were.
- **Found (CAD-true variant, `scripts/traceparts/tight_gates.py`, issue 48's targets by hand):** box lengths and faces
  0.000 mm; port axes, tube stops, flow bore and nut collar 0.000 mm, thread relief 0.0003 mm; on the mating faces away
  from edges (0.6 mm), stops, body flats, nut flats and nut back faces 0.000 mm. Exceptions, each with its reason in
  `part.yaml`: the tube sockets (+0.050 mm, the library's tube clearance; surface max 0.194 mm, RMS 0.062 mm, from the
  ferrule zone the file fills in), the thread major (-0.031 mm, cosmetic), edge breaks (up to 0.443 mm within 0.6 mm of
  an edge) and the raw volume (-6.0 %, internal detail; -0.12 % with each joint zone filled in both). The default
  variant differs by 0.064 mm in box Y and 0.032 mm per nut flat. `check_fidelity.py` passes and `check_mating.py`
  matches 10 of 10; a made-up joint shows no solid overlaps.
- **Records:** SS-400-3 is class C (i50) in `geometry_sources.py` and the fidelity README; `vendor_table.py` adds its
  row and a section built from `part.yaml` `tight_gates`; `MANUAL_DOWNLOADS.md` section (a) and every wanted row.
  The fidelity table was re-run over all 65 cached files: every earlier row reproduces, and SS-400-3 passes
  (55 pass, 5 explained, 0 fail, 5 not compared).
- **Outputs regenerated:** SS-400-3's reconstruction changed, so the growth model's STEP, report, renders and build-step
  images and the integrated animation were regenerated as their manifests say (CNT_VENDOR_CAD=off). Only the two tee
  groups changed in the growth report (25.3 to 25.7 and 16.8 to 17.1 cm3); the gas cut list, wrench access (80 nuts,
  0 fail), parts list, ASSEMBLY.md and the motion check's results are unchanged. All twelve other Swagelok parts build
  with identical volume and box on main and on this branch, and the in-situ and mechanical models load no Swagelok
  part, so their manifests were rewritten with that reason. Running the three renders at once crashed VTK's shader
  build once (`vtkSSAAPass`); the build-step images were re-run on their own.
- **Checks:** `check_all.py` with the CadQuery venv passes on the final tree: trace, BOMs, the five models' CAD checks, the
  growth and in-situ assembly replays, interfaces, vendors, safety, bibliography, memo quotes and all 19 manifests
  (cntctl tests skipped: pytest, jsonschema and event-model aren't installed). The run before regenerating failed only
  on robotics, because the venv lacked python-fcl (installed; every robotics check passes), and on seven stale manifests.
- **Unsure / for Sterling:**
  - TraceParts' terms say each account is for the person who registered it; this run used Sterling's account from CI,
    as the issue asked. They also bar distributing the data "on any storage medium" without consent: the drop is
    encrypted to Sterling alone, but he may want to delete the release once it is in `cnt-vendor-cad`.
  - SS-400-4 (the union cross) still has the tee's old 8.3 mm arms from the art; its file (on TraceParts, not
    downloaded) would confirm whether it shares the tee's 0.844 mm longer arms.
  - The four IDEC parts are only in a distributor's catalog; check a file is IDEC's before relying on it.
- **Next:** Sterling downloads and decrypts the release, adds SS-400-3 to `cnt-vendor-cad`, deletes the release; the
  ten carried parts and SS-400-1-2 can be fetched by hand (a few per session) or by a later run; accept or change
  DEC-987; once issue 48's scripts merge, re-run them on SS-400-3.
- **Time:** agent about 4 h (30 min on TraceParts, the rest on fixes, checks, regenerated outputs and records); person
  hands-on 0 h.

## 2026-12-11: Lesker VacuCAD files downloaded signed in and compared, issue 45 ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48740349176))

- **Asked for:** [issue 45](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/45): download the
  Kurt J. Lesker VacuCAD files (STP, and DXF where offered) for the 39 Lesker parts in `cad/library/MANUAL_DOWNLOADS.md`,
  signed in with Sterling's account in a plain headed browser driven by `xdotool`. Register them in `part.yaml`, compare
  every reconstruction with them, fix any mating feature off by more than 1 %, and hand the files to Sterling only as an
  age-encrypted pre-release.
- **State:** done; every reading below is agent-proposed and waits for Sterling.
- **Downloads:**
  - Headed Chrome on Xvfb, with its own profile in /tmp, through the CubXL Pi tunnel (exit network: AS6510 Brigham
    Young University). Driven only by `xdotool`, with the page read from screenshots by OCR; no CDP, no Playwright,
    no stealth. Scripts and lessons are in `scripts/lesker_vacucad/`.
  - Signed in once, with no captcha. The dashboard redirect looped, but the session held.
  - **64 files for 34 of 39 parts** (34 STP, 30 DXF), one part at a time, 4 to 7 s apart, between 08:00 and 08:28 UTC.
  - Five part pages offer no VacuCAD file: ASVQF25-24DC, KJL275808, MH-QF-B24, HCUU2528-175S4 and HSS25028125P-7.
  - The real part pages for VPZL-275Q and VZCUA38 were found and their links fixed.
- **Handed over:** the pre-release `vendor-cad-lesker-20261211` carries one asset, the tar of /tmp/lesker encrypted
  with age v1.3.2 to Sterling's key. Its sha256 is `4e109d5f8c32f12ec774980214dd3e4b3878f36463cb138e2b7f11bc3281128b`
  (17,535,352 bytes). Nothing unencrypted left the runner. `cad/library/MANUAL_DOWNLOADS.md` gives each part's status.
- **Registered:** all 64 files are in their `part.yaml` `vendor_cad.files`, each with name and sha256:
  - Every STP has `to_part_frame`. DXFs are listed by hash only (`kind: 2D drawing`).
  - The terms quote Lesker's Use Limitation.
  - The `cad_source.vendor_step` lines now say what was downloaded or that none is offered.
  - The 64 hashes match the download log and the cached files.
- **Tools changed:**
  - `libcad.py` reads a STEP's free shapes through XDE, because Lesker's files list every component twice, and
    skips 2D entries.
  - `register_vendor_cache.py` takes an extra manifest, 2D entries, terms and notes, `--whole` and `build_kwargs`.
  - `fetch_vendor_cad.py` passes over entries with no URL.
  - `check_fidelity.py` handles a surface file that carries a stray solid (CV0150SVQF).
  - The new `check_mating.py` matches every cylinder of 1 mm radius or more and every knife-edge tip between the
    maker's file and ours: radius within 1 %, axis within 1 % of the radius.
  - `vendor_table.py` has the new mating column.
  - `kf_recon/write_part_yaml.py` now carries `fidelity_note` and the source line through, so a re-run no longer
    drops them.
  - `libcad.vendor_shape()` caches each imported file per process. It is a speedup only: a model that rebuilds its
    parts (the growth model's 41-step load path) now imports and hashes each file once.
  - A `part.yaml` file entry can carry `fidelity_only: "<why>"`. `build("auto")` then keeps the reconstruction,
    as it does for `surfaces_only`, while `check_fidelity.py` and `check_mating.py` still compare the file.
    `register_vendor_cache.py` keeps both flags on re-registration.
- **Found:**
  - 34 parts compared: 31 pass, 3 explained, 0 fail. The 3 explained are AGV0250PVIF (air fittings and a closed
    body in the file), QF25-100-C (a simplified channel) and QF50-200-SRV (the O-ring at its free ID).
  - The whole table now has 64 parts: 54 pass, 5 explained, 0 fail and 5 not compared
    (`design/integrated/fidelity/vendor_vs_reconstruction.md`).
  - Mating features over 1 %: four, each in Lesker's file or an open question, so no reconstruction geometry was
    changed:
    - QF50XQF40's file is 3.30 mm shorter than its drawing and spec table.
    - QF40-150-C's groove bottom would sit inside the KF40 flange rim.
    - VZCUA38 is a generic gasket, with its ID 2.19 mm under the part page.
    - QF25-100-C is a channel with no V-groove.
  - Non-mating differences, left as they are:
    - The CF parts' leak-check groove is 0.31 mm larger in radius in Lesker's files.
    - Bolt-hole chamfers.
    - Lesker draws the -SRV O-rings at their free ID.
    - The AGV's tapped holes are at the minor diameter.
    - C41411000's heights (Table 2 against the file) and an internal recess.
    - Thread and fitting detail.
- **Models with Lesker's files standing in:** the growth model's interference check failed on 21 pairs, every KF
  joint and the ISO63 gate ring, with overlaps of 160 to 1900 mm3. Lesker's rings are drawn as sold, with round
  O-rings, and QF40-150-C's groove sits inside the flange rims. With nine files flagged, one pair was left: the
  KF16 clamp QF16-075-C is drawn fully closed, so in a made-up joint its groove flanks sit about 0.55 mm (radially)
  inside both flanges, 35 mm3 each. `check_mating.py` counts cylinders and knife-edge tips, not cone flanks, so only
  the overlap check could see it.
  - Ten files are now marked `fidelity_only` (DEC-986, agent-proposed): the four -SRV rings, QF63-SAVR, QF16-075-C,
    QF40-150-C, QF25-100-C, VZCUA38 and QF50XQF40.
  - The other 23 stand in. CV0150SVQF is surfaces only, so its reconstruction stays in the models too.
- **Decided (working):**
  - Where the default build follows a published drawing and Lesker's file differs, compare a CAD-true variant
    (`build_kwargs`) and keep the default: C41411000, QF50XQF40, and the rings as sold.
  - Committed text gives differences from Lesker's files, never sizes taken from them (as in PR 40).
  - The mating column is filled for the Lesker rows only.
  - The questions for Lesker went to `outreach/growth/kurt-j-lesker-vacucad-questions.txt`, not
    `outreach/vendors/`, which holds issue 9's capability inquiries and is checked against that format.
  - Eight output manifests were rewritten at 79cb3ee with the reason, as PR 40 did. They were stale because
    `cad/library` changed, but no `build.py` changed and those outputs are made with `CNT_VENDOR_CAD=off`.
- **Checks:** `check_all.py` at c3b6940 (11:46 to 12:30 UTC, with the Lesker files cached, so `build("auto")` used the
  23 that stand in): exit 0, 40 pass and 1 skipped (the `cntctl` tests: pytest, jsonschema and event-model aren't
  installed on the runner).
  - Covered: growth 33 of 33, in-situ, mechanical, robotics (8 checks), safety, both assembly replays, the
    interfaces, every BOM against its model's parts list, the trace, the vendors check, the memo quotes and all
    19 output manifests.
  - Fixed on the way:
    - the growth overlaps (the `fidelity_only` flags);
    - `trimesh` and `python-fcl` installed in /tmp/cadvenv for the robotics model;
    - the questions draft moved out of `outreach/vendors/`;
    - the eight manifests rewritten.
- **Unsure / blocked:** Lesker's answers to `outreach/growth/kurt-j-lesker-vacucad-questions.txt` (a draft, for
  Sterling to send).
- **Next:**
  - Sterling decrypts the release in his local session and adds the files to `vertical-cloud-lab/cnt-vendor-cad`.
  - He accepts or changes DEC-986 (which Lesker files stand in for the models) and sends the Lesker questions draft.
  - Decide whether to adopt Lesker's leak-check groove size in `_cf.py`.
- **Time:** agent about 4.7 h: 0.9 h downloads and release, 2 h registration and fidelity, 1.3 h model checks and
  fixes, 0.5 h records.

## 2026-12-11: integration pass of the 18 reconstruction runs, PR 40 ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48671291126))

- **Asked for:** Sterling's "Integration pass for the 18 reconstructions" comment on PR 40: register the private
  vendor CAD cache and compare it with the reconstructions, apply every hand-off in the 18 reports, swap the
  reconstructions into the subsystem models, re-run every check, re-render the stills and the animated
  assembly (unlisted upload), and write the PR description.
- **State:** done except where listed under "Open"; every result is agent-proposed and waits for Sterling or Rob.
  Commits 2749392 (tracker, IGES, `CNT_VENDOR_CAD=off`), db29cdf and 46ee2ab (vendor-file guard), 9300cd5 (shared
  records), fc78acc (cache registered, McMaster fixes), e846a7f (growth, in-situ and mechanical hand-offs),
  f7546bb, 76b654f and 3d2f287 (joints and fixes from the makers' files), ddf279b (robotics and safety),
  d436ca3 (vendor table, replay callout B106), a888e7f (motion check memory), 8f9a405 and e87c9c8 (growth
  outputs), 5d25af5 (animation, interfaces, HeatWave stage), 850b8bf, 140ffe3, f6e5b7a and 3973782 (manifests,
  `MANUAL_DOWNLOADS.md`), d9225b3 and 1c3a152 (overview questions 79 to 90, README), b1c7731 and a08da87 (robotics outputs in one run, with the sample-path animation).
- **Vendor CAD cache (S1):**
  - All 25 cached files registered in their `part.yaml` (`vendor_cad.files`: name, sha256, transform into our
    part frame) with `cad/library/register_vendor_cache.py`; the two surface-only files (Agilent IDP-3 STEP,
    Omron E5CC IGES) are flagged `surfaces_only` and `build("auto")` keeps the reconstruction for them.
  - Guard: after a process loads a vendor file, `libcad` refuses every image, video, CAD or archive write into
    the repo (audit hook plus the CadQuery exporter wrappers); render scripts never load vendor files.
    `cad/library/check_vendor_guard.py` plants six writes (all refused) and fails with `--plant-gap`.
  - `check_fidelity.py` on all 25: 23 pass outright, 2 explained by their `fidelity_note` (2283T1's chain drawn
    as loose links in the file, 5537T536's spring clips), 0 fail. Six fixes from the makers' files: 2283T1 holes 76.2 mm apart,
    91828A251 nut 5.0 mm, IDP-3 exhaust barb (root 9.65, lead-in 2.55; hose starts 18.39 mm out), Z20-10-U
    busbars (2.5 x 10.0, top at 76.4), the gas panel's M5 nylon-insert nut and 8-32 head, Omron registration.
    One conflict kept: 5537T67's boss (the STEP draws it 1.2 mm wider than the viewer model; measure a nut).
  - Committed text gives differences from the makers' files, never their sizes
    (`design/integrated/fidelity/vendor_vs_reconstruction.md`).
- **Hand-offs (S2):** all 63 rows of `design/integrated/fidelity/handoffs-pr40.md` applied, answered or deferred
  with a reason. Highlights:
  - Growth: CF stacks from Lesker's parts, bolt grips through the mating flange and washers, rotatable ports on
    -x, -y, -z, KF gap 3.937 and counterbore 2.667, ISO63 gap 3.914, QF40 joints on QF40-150-SRV, pump moved for
    a once-through S-routed bellows (104.1 mm tightest radius, DEC-327 proposed), MH-QF-B24 drawn as an envelope
    in checks, the E5CC's mounting adapter a separate part fitted from behind (replay step 3, callout B106).
  - In-situ: CF joints made up with the gasket crushed 35 %, stud and bolt engagement checked, the G17 window's
    Kodial glass 4.801 mm behind the knife face for the camera limits, MK2-M5 numbers in IF-07.
  - Mechanical: load-seat nose limit, 6-32 engagement 6.10 mm, thermocouple bend route, SMPW-K-F jack and leads,
    and a `--qf50x cad` option that fails as drawn (measure the reducers, M27b).
  - Robotics and safety: ER-FLEX arm mount at the rear (95 kg, center of mass (-144.5, 486)), transport pod at
    x 235 on the (+/-100, +/-100) grid, tip-over reach limits proposed in REQ-707's note, safety library sheet
    honors fidelity notes, reset button at its `panel_hole` datum; the safety STEP is gzipped.
  - Records: BOM rows (G39 is the Edwards PV40PKA) and re-roll; REQ-514 and REQ-515; RISK-311, 523, 524; IF-01,
    05, 06, 07, 18, 19 and new IF-21 to IF-23; DEC-327, 522, 523, 710, 910, 984 and 985 proposed; outreach
    drafts for HeatWave, NETZSCH, Macurco, KLA and Enabled Robotics, none sent.
- **Checks (S3):**
  - `check_all.py` at d436ca3 (01:45 to 02:37, with the vendor cache present, so `build("auto")` used the makers'
    solids). Every model passed: growth 33/33 with 8911 interference pairs and 4 planted faults; in-situ;
    mechanical; robotics reach, interference, keep-outs, pockets, tip-over, pod mount, clearance and route; safety
    C1 to C11. Both assembly replays (0 failures), the interfaces (6 pass, 8 known open), trace, BOM roll-up,
    vendors, safety calculations, bibliography and memo quotes passed too.
  - It found two kinds of failure, both fixed:
    - the growth BOM against the model's parts list, because the committed list predated the E5CC adapter split
      (regenerated in 8f9a405);
    - seven stale manifests. The growth, HeatWave and integrated outputs were regenerated. The in-situ,
      mechanical and safety manifests were rewritten with the reason, since only `part.yaml` records, libcad's
      vendor path and parts they don't use had changed.
  - Final `check_all.py` at 3973782 (02:51 to 03:36): all 40 checks pass (exit 0). That covers every model, both
    replays, the interfaces (6 pass, 8 known open), every BOM against its model's parts list, the trace, the memo
    quotes and all 19 output manifests.
  - No tracked file matches a cached vendor file, by sha256 in LF and CRLF forms (1993 files hashed).
  - `check_vendor_guard.py`: 6 of 6 planted writes refused.
  - Animation motion check: every insertion sweep, room item and the panel's working space is clear. The robot
    path has 272 contacts under 1.5 mm from frame 970 at the at-line station (IF-17, known), so the render stops
    the path there.
  - The first two motion-check runs died at 5 and 7 GB because the sweeps rebuilt every growth part's collision
    tree (about 5 million triangles, 0.5 GB per million). They now share the robot check's trees (a888e7f) and
    the run fits in 7 GB.
- **Renders (S4), all with `CNT_VENDOR_CAD=off` (no vendor file rendered):**
  - growth stills, the load-grow animation, the bench still and the assembly document (8f9a405);
  - the HeatWave stage (5d25af5);
  - the integrated animation, its stills and GIF (5d25af5), uploaded unlisted as
    [dRmWr3xqKoI](https://www.youtube.com/watch?v=dRmWr3xqKoI). The upload token can't edit playlists, so
    Sterling adds it to the design-progression playlist (overview question 89);
  - the robotics outputs in one run at 1c3a152 (b1c7731), including the sample-path animation with the ER-FLEX
    arm at the rear. Its checks, IK and parts list came out identical to the committed ones, and its STEP parts
    differ only in their timestamps.

  The in-situ, mechanical, robotics and safety stills were redrawn with the reconstructions in S2 (e846a7f,
  ddf279b). The integrated money box's "Steps" label still overlaps its text, as it did before this pass
  (cosmetic).
- **Open (overview questions 79 to 90; PR 40's description):**
  - GD-6 hydrogen listing (REQ-906);
  - MTI's flanges and flammable gas (RISK-311);
  - the coupon against the heated field (IF-01);
  - the single top port (IF-07);
  - tip-over limits and the module's weight (REQ-707, POC-705);
  - the KF50 to KF40 reducer length (M27b);
  - the 5537T67 boss;
  - the G200X lid height;
  - the charger size (DEC-710);
  - seven proposed decisions;
  - two parts without BOM lines (E53-COV17, SMCL);
  - the safety room's robot column (it still stands at the base center);
  - the cell-stand cradles' 0.38 mm gap under the 4.5 in. flanges.

## 2026-12-10: integration pass of the eleven fidelity runs ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48481344973))

- **Asked for:** Sterling's "Fidelity integration pass" comment on PR 38: fold the eleven fidelity reports
  into the shared files (BOM rollup, CAD swaps, interfaces, requirements, risks, decisions, outreach, logs).
- **State:** done; every result below is agent-proposed and waits for Sterling or Rob. Commits 7c3b2ff
  (duplicate BOM lines merged, roll-up), ef388f6 and 0090953 (real furnace, tube and stage in the growth
  model; records), fec02da (growth outputs), 3871cb0 and 931b16c (in-situ), 63a128e and 5925ec2
  (mechanical), 4b1c645 (safety outputs), da4c308 (documents), 06573a7 and ccf5479 (animation code),
  543285e (animation outputs).
- **Main session, after batch 1:**
  - Growth: 19 of 19 model checks; the replay offers the stage and the furnace up as sub-assemblies
    (`as_unit`, new in `check_assembly.py`), 0 failures; all 80 gas nuts take a standard 9/16 in.
    wrench (DEC-326 replaces DEC-318's stubby wrench).
  - In-situ: outputs redrawn with the post stacks 40 mm taller; the replay's bracket screws now slide
    60 mm (the 400 mm default ran into the lowered post base); step images under their own manifest.
  - Mechanical: outputs regenerated against the KF40 ring-lip change; `atline_options.png` draws the
    G200X and DMA 850 beside the custom station to scale (`commercial_options()` was never called).
    Vendor STEPs for the 14 compared parts were fetched to the ignored cache so the fidelity table
    could be re-run (unchanged).
  - Safety: CAD outputs regenerated (stale only through SH6MS10's `used_in`); 22 vendor comparisons re-run.
  - Animation (fork): real fingers, the camera train on its own post stack and a drawn shelf (IF-20),
    the DMA 850 option, the G200X outside the room (no clear floor beside the station), the safety
    panel and 1179F (reconstructions only), money captions read from the BOM. The main session fixed
    the cell still's trigger (the real fingers open to 34 mm, under the old 35 mm test) and cut long
    step titles to the frame, then re-rendered. Restricted vendor files were moved out of
    `cad/vendor-cache/` during the render. Video: [8zQ6chgDsF0](https://www.youtube.com/watch?v=8zQ6chgDsF0) (unlisted).
  - `design/integrated/fidelity/`: the PR's fidelity tables and the two scripts that make them.
  - Numbers carried into the documents that quote them: 750 cfm of exhaust (REQ-931) and six 120 V 20 A
    circuits in `facility/requirements.md`, the safety README and the unsent EHS draft; the 19.7 min purge
    (4.31 L, DEC-983) in the safety README and POC-903's plan; the safety README's cost line. The EHS draft
    gains questions 12 (the 1179F's listing) and 13 (the ADPS switches' gas rating). REQ-310 gets a note and
    `docs/overview.md` question 78: two flow purges would take most of the 45 min run unless REQ-306's pump
    and backfill counts as the purge.
  - `docs/interfaces.md`: IF-05's section says it is fixed; IF-20 has the camera base, tap and shelf numbers.
- **Checks:** `check_all.py` (08:00 run): every model check (growth, in-situ, mechanical, robotics with
  reach and tip-over, safety), the growth replay, interfaces (6 pass, 8 known open), BOM, roll-up, trace,
  control tests, memo quotes pass; it found the in-situ replay failure (fixed) and two stale manifests
  (safety, integrated; regenerated), and a manifest scan before it the mechanical one (regenerated).
  The animation's motion check still fails at frame 964,
  the known IF-17 clash at the at-line station, so the path stops before it.
- **Growth bench (main session, DEC-324 and DEC-325, both proposed):**
  - The real MTI furnace's tube axis is 282.8 mm above its feet, so the deck came down to z = -300 mm
    and the legs to 710 mm (40 mm shorter). The floor, the shelf and the cell height do not move.
  - The furnace stands on a flat 12.7 mm platform (335.7 x 378.0 mm, cut from the G71 offcut) with
    4.5 mm shims under its feet (0 to 9 mm range, so the axis adjusts by +/-4.5 mm).
  - The M8 riser screws (G61b, G61c) and the T-slot riser posts are gone.
  - The controls enclosure moved down 20 mm (center z = -620 mm) to clear the top ring.
  - The interim gas-panel extension (G95) is merged into the panel plate (G73, top at z = 280 mm).
- **Records (this entry's part):**
  - 37 agent-proposed decisions DEC-312 to DEC-325, DEC-407 to DEC-410, DEC-513 to DEC-521, DEC-707 to
    DEC-709, DEC-808 to DEC-811 and DEC-981 to DEC-983, none accepted.
  - Requirement notes or changes for REQ-302, 401, 502, 504, 507, 509, 510, 511, 705, 706, 709, 905, 930,
    931 (750 cfm) and 932.
  - New risks RISK-309, 310, 519 to 522 and 924 (MTI's own words on flammable gas); RISK-904, 906 and 516
    updated, all still open.
  - IF-10 closed in `control/io-list.csv` and the simulated chain; IF-12 closed in `safety_calcs.py`
    (4.3 L purge volume, DEC-983). Its cabinet release check keeps REQ-902's 300 cfm floor (batch 1 had
    450 cfm, the 1179F's own need, which is less conservative).
  - Outreach drafts in `outreach/growth/` (HeatWave, Accu-Glass), `outreach/mechanical/ta-dma850-automation.txt`,
    Netzsch additions, the G200X questions merged into the KLA draft. Nothing sent.
  - `cad/library/MANUAL_DOWNLOADS.md`: the vendor CAD the runs could not fetch.
  - `docs/overview.md`: section 7a (seven conflicts, none resolved) and questions 61 to 77 in section 8.
  - `design/mechanical/README.md`: rev B's measured-versus-assumed table, parts table and STEP name.
- **Checks:** trace check 0 errors (2 old warnings); control tests 82 passed; `safety_calcs.py` passes its
  margins and matches its committed outputs; all 191 `part.yaml` files parse; vendor drafts pass (the KLA
  draft warns at 562 words); memo quotes 0 errors; cringe-filter clean on section 7a and the new questions.

## 2026-12-10: agent run, fidelity task 11 of 11, TA Instruments DMA 850 ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48443894090))

- **Done:** DMA 850 reconstruction (M91) in `cad/library/ta-instruments/DMA850/` at d47aa93; 20 checks
  against TA's CAD images pass and found the body is 31 cm wide, not 38. Netzsch TMA (M92): sources only.
- **Proposed (recorded at the integration pass):** DEC-520, DEC-521; RISK-519 (hood opens by hand).
- **Video:** [Qtq85vf1gns](https://www.youtube.com/watch?v=Qtq85vf1gns) (unlisted, preliminary). Details in `design/mechanical/worklog.md`.

## 2026-12-10: agent run, fidelity task 10 of 11, KLA Nano Indenter G200X ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48443882198))

- **Done:** G200X with XP head, High Load and CSM (M90) in `cad/library/kla/G200X/` at 53b8a4b,
  reconstructed by a camera fit to KLA's renders (no CAD published); 13 checks pass.
- **Proposed:** DEC-519; RISK-520 (no robot loading as sold); the site and loading questions, now merged
  into `outreach/vendors/13-kla-nano-indenter.txt`.
- **Video:** [94gC0-G-V4o](https://www.youtube.com/watch?v=94gC0-G-V4o) (unlisted). Details in `design/mechanical/worklog.md`.

## 2026-12-10: agent run, fidelity task 9 of 11, HeatWave 102746 button heater and stage ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48443873523))

- **Done:** heater reconstructed from HeatWave's drawing (22 checks) and mounted on a stage of Accu-Glass
  catalog parts with modeled joints (36 checks, on Accu-Glass's STEP files and on the reconstructions);
  Accu-Glass files fetched by `stage.py --fetch`, never committed. Commits c1a4a45, 90e315f, 3d71f80.
- **Proposed:** DEC-323 (groove clamp and posts); RISK-309 (connector ratings 250 C and 400 C); POC-302
  temperature logging and crimp pull test; HeatWave and Accu-Glass questions, now drafts in `outreach/growth/`.
- **Video:** [pF-udSdBcPk](https://www.youtube.com/watch?v=pF-udSdBcPk) and the earlier [_r_K6R3EEwI](https://www.youtube.com/watch?v=_r_K6R3EEwI) (unlisted).

## 2026-12-10: agent run, fidelity task 8 of 11, MTI OTF-1200X-S furnace and TQ25D1000 tube ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48443862906))

- **Done:** both reconstructed in `cad/library/mti/` (7633373); MTI publishes no CAD. Casing within 0.8 %
  of MTI's closed and open sizes; edges within 0.9 mm rms of MTI's front photo. MTI's site read through
  the lab Pi's browser.
- **Found:** REQ-302's 1 s residence at 1200 sccm is not met (0.88 s at 750 C, 0.71 s at 1000 C) and MTI
  limits the tube to under 200 sccm; MTI's manual excludes flammable gas from the chamber and tube.
- **Proposed:** DEC-322 (locate on the feet and tube axis, supports +/-5 mm); RISK-310, RISK-924; REQ-302
  conflict in `docs/overview.md` section 7a.
- **Video:** [GMMlsgx45PM](https://www.youtube.com/watch?v=GMMlsgx45PM) (unlisted).

## 2026-12-10: agent run, fidelity task 7 of 11, control and safety hardware ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48443854694))

- **Done:** 43 library parts (reconstructions within 0.31 % of the makers' STEP; hand reconstructions within
  0.30 % of their drawings); panel rev A in a 30 x 24 x 8 in. enclosure (9 of 9 checks); room rev B (11 of
  11). Every catalog line has a part number and link.
- **Proposed:** DEC-808 to DEC-810, DEC-981, DEC-982; REQ-931 to 750 cfm; IF-10 and IF-12 inputs (closed at
  the integration pass). The Dwyer ADPS-08-2-N is rated for air and noncombustible gases only: EHS question.
- **Video:** [zJQVRgogjak](https://www.youtube.com/watch?v=zJQVRgogjak) (unlisted, preliminary). Details in `design/safety/worklog.md`.

## 2026-12-10: agent run, fidelity task 6 of 11, robotics cell rev B ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48443841817))

- **Done:** UR12e-1300, MiR250, ER-FLEX 250, MiR Charge 48V, Hand-E and coupling, D405 in the library
  (within 0.4 % of the makers' geometry); reach, interference, keep-out (23 mm), pockets (30 of 30),
  tip-over (24 mm margin), clearance and route all pass on the real geometry.
- **Proposed:** DEC-707 to DEC-709; REQ-705, REQ-706 and REQ-709 wording.
- **Video:** [UAZUd5hCEa8](https://www.youtube.com/watch?v=UAZUd5hCEa8) (unlisted; its right half shows Robotiq's STEP, so Sterling may
  want to remove it). Details in `design/robotics/worklog.md`.

## 2026-12-10: agent run, fidelity task 5 of 11, mechanical testing module rev B ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48443832819))

- **Done:** in-situ probe and at-line station from library parts with real joints; 23 checks pass, four
  planted faults fail as they should.
- **Proposed:** DEC-513 to DEC-518 (KF50 tee, 13.5 mm reach, return spring, 24 in. thermocouple, MB3060/M,
  1.98 mm punch); RISK-521 (PEEK 9D clearance), RISK-522 (579 mm pushrod).
- **Video:** [Hij8SPk-qTc](https://www.youtube.com/watch?v=Hij8SPk-qTc) (unlisted, preliminary). Details in `design/mechanical/worklog.md`.

## 2026-12-10: agent run, fidelity task 4 of 11, in-situ characterization optics (run link not in its report)

- **Done:** every in-situ line is an exact part or a drawn part that mates with real ones; 13 bought parts
  match their makers' STEP within 2 % (TR6 explained); 12-step assembly replay and 23 model checks pass
  (last commit 7f114a3). IF-05 now passes (lens front 176.0 mm from the forest; 145.8 needed).
- **Proposed:** DEC-407 to DEC-410 (62-932 lens, Alicat purge, studs on the port face, 4.5 in. spacer
  variant); REQ-401 verification basis.
- **Video:** [i9W1bcMf8IA](https://www.youtube.com/watch?v=i9W1bcMf8IA) (unlisted).

## 2026-12-10: agent run, fidelity task 2 of 11, growth gas handling ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48443802477))

- **Done:** gas panel and deck run/vent block from Swagelok, Alicat, Agilent and Lesker library parts; 37
  bent 1/4 in. tube routes with a cut list; interference (6216 pairs), routes, wrench access (80 nuts),
  replay of steps 16 and 17 and BOM reconciliation all pass (a606320, c57380f). Regulators, cylinders and
  cylinder valves not done.
- **Proposed:** DEC-316 to DEC-318 (valve spacers, V8 base plate, stubby wrench). `growth_module.step`
  grew to 68 MB, over GitHub's 50 MB warning: a release asset or envelope export is suggested.
- **Video:** [zRd8Uy0UH6U](https://www.youtube.com/watch?v=zRd8Uy0UH6U) (unlisted).

## 2026-12-10: agent run, fidelity task 1 of 11, growth reaction cell, exhaust and vacuum ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48443792908))

- **Done:** cell and exhaust in `groups/cell.py` and `groups/exhaust.py` from 34 library parts (32 placed,
  MKS G45 and G46 options not placed); model checks 16 of 16, assembly replay 0 failures, `bom_check.py`
  no errors (3eb6630). All reconstructions: Lesker's STEP needs a login, MKS's a sign-in, Agilent's
  download was refused (also through the lab tunnel); the DMT153 checked against Vaisala's STEP.
- **Proposed:** DEC-312 to DEC-315 (IDP3B01, KF40 inlet route, 6-way exhaust cross, 24 in. bellows and the
  pump turned 180 deg). Questions for Rob or Sterling: DMT153 price, low-pressure scope (G45, G46), MKS
  248D downstream, KJL275808's 24 V (now in `docs/overview.md` section 8).
- **Video:** [TQ9IsdOJDV8](https://www.youtube.com/watch?v=TQ9IsdOJDV8) (unlisted).

## 2026-12-10: agent run, fidelity task 3 of 11, growth frame, controls and services ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48443813268))

- **Asked for:** Sterling's comment on PR 38: make the `growth: frame`, `growth: controls` and `growth: services`
  BOM lines faithful (exact McMaster, AutomationDirect and DigiKey parts, drawn plates with real hole patterns,
  real joints), with library parts, a fidelity comparison, a passing assembly replay and an unlisted clip.
- **Frame:** `design/growth/cad/groups/frame.py` builds the bench from `cad/library/mcmaster-carr/` parts
  (5537T902 rails cut in McMaster's 2.5 mm steps, 5537T536 brackets with their screws and drop-in nuts, 5537T67
  end-feed T-nuts, 5537T983 leveling mounts in tapped leg ends, 92095A M6 and M8 button heads). Deck and shelf
  are two plates each (McMaster's largest stocked 6061 plate is 24 x 48 in.) with the seam on a doubled cross
  rail; riser platform from the deck offcut on four tapped rail posts, which now step clear of the top-ring
  rails and the enclosure (the furnace moved 42 mm with fidelity task 1). Checks: screw reach in every slot
  joint (window 5.0 to 8.5 mm), thread engagement in every tapped joint, no overlap inside the compounds, cut
  steps.
- **Controls:** `groups/controls.py` hangs a Saginaw SCE-16H1208LP (AutomationDirect) on two 675 mm rails
  between the back legs (M6 x 12 with 91116A150 oversized washers into T-nuts), SCE-16P12 subpanel, three DIN
  rows (4 WEG CWBS12-33-30C03; Eaton FAZ-C20/C6 and Mean Well HDR-150-24; 16 DN-T12-A, end cover, 2 DN-G10),
  two Omron E5CC in door cutouts, TDK-Lambda Z20-10-U (DigiKey 285-2199-ND) and LabJack T7 on the shelf.
  Contactor, breakers, ground block and end cover are side outlines measured on the makers' STEP files
  (AutomationDirect downloads, not committed); DN-T12-A and DN-EB35 reuse the safety run's models.
- **Working decisions (agent-proposed, for Sterling):** enclosure center x = -830 mm (left bay, clear of the
  riser screws); step 3 lowers the pump, heater supply and DAQ before the deck goes on (it used to slide the
  pump in over the shelf screw heads); CWBS12 drawn to its STEP (137.45 mm deep) rather than the PDF drawing
  (101.2 mm).
- **BOM:** G60 to G61c, G70 to G73 and G80 to G85 rewritten with exact part numbers, links, prices and lead
  times; X2 shop work listed (26 h). 92095A190 (M4 x 10 for the T7) confirmed on McMaster's page after a throttled
  first try ($9.44 per 100). Mean Well's HDR-150 STEP (plain download) now gives the 24 V supply's outline.
- **Checks:** model.py 16 pass; exact pairwise interference over all 79 growth parts: none; bom_check: no
  errors; check_assembly structure, BOM quantities and CAD replay: 0 failures (replay 2 min 52 s with the new
  bounding-box prefilter in check_assembly.py, over 25 min without).
- **Outputs:** `design/growth/cad/out/fidelity_frame_controls.md`, a render.png per library part,
  turntable clip [I9pqTwAadwE](https://www.youtube.com/watch?v=I9pqTwAadwE) (unlisted).

## 2026-12-09: agent run, issue 9 integration ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48380935322))

- **Asked for:** Sterling's comment on [issue 9](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/9):
  merge the kickoff's children into one integration branch, make the subsystems consistent, one
  rolled-up BOM with cost per driving question and the MRI budget against NSF 27-500, `check_all.py`
  clean, an animated assembly from the CAD (unlisted on YouTube), and an overview. PR 37 (license and
  Zenodo) left alone; the child PRs are not closed or edited.
- **Merged** into `claude/integrate-kickoff` from `main` (50749e7), in this order: PR 15 (national
  priorities), PR 36 (science case), PR 30 (solicitation and timeline), PR 31 (growth), PR 35
  (in-situ), PR 29 (mechanical), PR 27 (robotics), PR 32 (control), PR 33 (simulation), PR 28
  (vendors), PR 34 (safety and facility). One textual conflict: `requirements/questions.yaml`, where
  PR 15 left the file empty for the science case; PR 36's version kept.
- **Records consolidated** (DEC-951 to DEC-954): each child's questions, requirements, risks and
  decisions moved into the shared files under `requirements/` and `decisions/`, and the per-folder
  copies deleted. Id map: `REQ-IS-0n` to `REQ-40n`, `RISK-IS-0n` to `RISK-40n`, `DEC-IS-00n` to
  `DEC-40n`, `DEC-SIM-00n` to `DEC-60n`; RISK-803 and RISK-804 classed `other` (trace_check's hazard
  classes). Subsystem questions SQ-31 and up now say which driving question (SQ-01 to SQ-08) they
  refine, and 71 requirement traces gained their driving questions.
- **BOM:** the six subsystem BOMs stay as sources; `bom/rollup.py` writes `bom/bom.csv` and
  `bom/cost.md` and checks both (`--check`). Parts counted twice now have one owner (SF7, SF9,
  E801 to E804 and C23 at qty 0 with a pointer; G85 is four contactors, two in series per heater).
  Baseline parts $214,417 to $354,794; MRI request $0.69M to $1.02M baseline and $0.70M to $1.06M for
  the science case, with placeholder personnel rates (`bom/budget.yaml`, DEC-955).
- **Interfaces:** `design/integrated/check_interfaces.py` (14 scripted checks, run by `check_all.py`)
  and `docs/interfaces.md` (18 items): 3 pass, 2 fixed (the hard-wired chain's parts, the growth
  module's two 120 V circuits in REQ-932, RISK-914 and `facility/requirements.md`), 13 open, IF-17 new
  from the animation's motion check (the robot's top-down place at the at-line station hits the parked
  punch, arm and z-stage).
- **Animation:** `design/integrated/animate_assembly.py` replays the robot's 1346 planned frames
  against the integrated cell at 1.5 mm and sweeps the camera train, post, riser and at-line station
  before drawing anything; the growth steps reuse `check_assembly.py`'s insertion directions. Frames
  0 to 967 are clear; the place at the mechanical station fails, so the path is animated up to the drive
  before it. Placements are DEC-956.
- **Outputs:** `design/integrated/out/assembly.mp4` (92.5 s, rendered at 8678b0a), `assembly.gif` and three
  stills, uploaded unlisted to the lab's YouTube channel (https://www.youtube.com/watch?v=hOU6FQiWI-M);
  `docs/overview.md` with 60 open questions for Rob and Brian (and 8 for BYU offices), each with its
  source line, de-duplicated from the subsystem documents.
- **Checks on the final tree:** `check_all.py` 36 of 36 pass (exit 0, 3 min 46 s); trace check 0 errors,
  2 warnings (SQ-72 and SQ-73 have no commercial check yet); interface check 3 pass, 11 known open, 0
  unexpected; memo quotes 74 checked in 95 files (now including `docs/`), 0 errors.
- **Other fixes:** `check_all.py` now runs every subsystem BOM and assembly replay, the roll-up check,
  the interface check and each task's own self-check; the robotics check needed `python-fcl` in the
  CAD venv; stale manifests (growth build images, in-situ analysis and CAD) regenerated; two DOIs added
  to `science/literature/bib.csv`.
- **Unsure / blocked:** every number added at integration is agent-proposed; the 13 open interfaces
  need decisions by the owners named in `docs/interfaces.md`; all eight driving questions are still
  `proposed` until Rob accepts them.
- **Next:** Rob and Brian answer the open questions in `docs/overview.md` section 8; one carrier format
  (IF-01) first, then the transfer into the cell (IF-02, IF-03) and the at-line place (IF-17).

## 2026-12-09: agent run, issue 11 ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48248704638))

- **Asked for:** [issue 11](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/11):
  work the FY 2028 R&D priorities memo (OSTP/OMB M-26-16), which Brian Jensen pointed out, into the
  instrument and the MRI proposal: source check, mapping, requirements, skills, notes for the issue 9
  children.
- **Changed:**
  - `reference/policy/`: README with the source check; the memo's text by page; NSF's Gold Standard
    Science page (snapshot) and implementation plan (PDF); the April 2025 Statement of NSF priorities
    (snapshot). Commit `1aab42f`.
  - `requirements/`: REQ-101 to REQ-107 and RISK-101 to RISK-103 from the memo and NSF 27-500;
    `questions.yaml` left empty for the science-case work. Commit `6d3aa99`.
  - `proposal/national-priorities.md`: the section-by-section mapping. Commit `2939b99`.
  - `.claude/skills/proposal-consistency-check/scripts/check_memo_quotes.py` (new) and its section in
    the skill; memo checks in mock-reviewer and draft-feedback; the science-case pointer in
    autonomous-prototyping; `check_all.py` runs the memo check; bom-and-sourcing gets an optional
    `origin` column (template, `bom_check.py` summary), the U.S.-made preference and interface
    questions (also in the vendor request template).
  - `outreach/mri-town-hall-questions.md`: draft questions for the NSF MRI town halls of December 9
    and 10 (not sent). `decisions/decisions.csv`: DEC-101, DEC-102. CLAUDE.md and README pointers.
- **Found:**
  - The MRI page links the memo once, as "national R&D priority areas", to
    `https://www.whitehouse.gov/wp-content/uploads/2026/07/White-House-Fiscal-Year-2028-RD-Priorities-Memorandum.pdf`.
    That file is byte-identical to Brian's copy (sha256 `27e3f16f...4de7a`); both extract to the same
    text with pypdf 7.3.1 and pdfminer.six 20260107.
  - NSF 27-500's Introduction names the memo: MRI "contributes to the national priority to Expand
    World-Class R&D Infrastructure for Broad Use ... in particular User Facilities for the S&T
    Ecosystem".
  - NSF writes "SI-enabled workflows" on both the page and the solicitation; probably "AI-enabled",
    not confirmed.
  - NSF 27-500 prohibits voluntary committed cost sharing, so the memo's cost-share practice (p. 13)
    does not carry over.
  - In NSF's usage, mid-scale implementation projects start at $4 million (Mid-scale RI-1, NSF
    24-598), the MRI ceiling, so the memo's "mid-scale instrumentation" sentence supports the case
    but the instrument should not be called mid-scale. CLAUDE.md's National priorities paragraph
    says the mid-scale passage describes the instrument; left as Sterling wrote it, with the caveat
    in the mapping.
  - The quote checker found one wrong page in the first draft of the mapping (a p. 10 quote cited as
    p. 9), now fixed.
  - An independent read of the mapping against the memo (a separate agent, no edits) found
    paraphrases read out of context and inconsistent ratings. Fixed: the p. 6 closed-loop wording
    belongs to user facilities and "large-scale experiments", so REQ-104 now cites "robotics,
    automated laboratories" (p. 6) and p. 5; the memo's question (why AI) overlaps with Rob's (why
    this instrument) without being the same; NSF 27-500 accepts no letters from potential users;
    User Facilities rated strong as NSF's frame; REQ-102 uses community standard formats where they
    exist; REQ-103 and REQ-106 narrowed to commodity devices and to the parts the control code
    commands; REQ-104 states its substrate-loading assumption; four missing fits added (operating
    costs, new datasets, surface and interface chemistry, user fees) and the p. 7 cost-share
    qualifier.
- **Decided (working):** quote style `"..." (p. N)` with a `memo-quotes` marker so quotes are
  machine-checked; page 1 of the memo is a scan with OCR errors, so it is not quoted; the draft
  sentences use "we" and no semicolons after the cringe-filter score flagged them (lint 0 findings,
  score -10.8 log-odds in the proposal context).
- **Unsure / blocked:**
  - Every number in REQ-101 to REQ-107 is agent-proposed (Rob and Sterling set them).
  - The candidate reasons why the science needs a closed loop (mapping, section 3.1) are unchecked
    against the literature; the science-case child does that.
  - Whether infiltrated forests are in scope, who counts as early-career, licenses for the release.
  - The issue 9 children have not been posted yet; their notes are in section 7 of the mapping.
- **Next:** Rob and Sterling read sections 1, 4 and 8 of the mapping and set the numbers; decide on
  the town hall questions; the integration pass applies section 7 to the children's outputs.
- **Time:** agent about 0.6 h (source check, mapping, requirements, skills); person hands-on 0 h.
