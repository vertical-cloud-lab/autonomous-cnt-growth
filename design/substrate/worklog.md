# Work log: substrate and catalyst supply

Newest at the top. A work log entry records work and working decisions; it is not an approval (approvals are
quoted in `decisions/decisions.csv`).

## 2026-12-12, later the same run: CAD rev A1, the BOM and the rest of the coupon runs

- **Changed:** `cad/model.py` rev A1 (Lesker C6-1000 crosses and SG0400 gate valve dimensions; the gun on a
  pedestal in a second 10 in. cross; a 6 in. CF spool between the gate valve and the reducer; gun-fit, spool
  bore and arm-stroke checks); `cad/render.py` (two-cross layout, new cameras, forced re-render before each
  screenshot); `bom.csv` (SB01 to SB56, 55 option lines, SB29 dropped); `bom/budget.yaml` scenario updated;
  `out/throughput.md`; README sections 5 to 8; V4-HANDOFF numbers; vendor drafts
  `outreach/vendors/telemark-2026-12-12.md` and `outreach/vendors/kurt-j-lesker-evaporator-2026-12-12.md`.
- **Found:**
  - Telemark's drawing of the 244 (R244-0001): 163.45 x 100.48 x 92.96 mm, 233.7 mm with fittings. It does not
    fit a 10 in. CF tube's 197 mm bore along a diameter, so rev A's 13.25 in. well only worked if the pocket sat
    at one end of the body. Rev A1 puts the gun on a pedestal in a second 10 in. cross with its long axis
    along the arms; the gun-fit check passes with 20.3 mm to spare at pocket offsets of -60, 0 and +60 mm.
  - Throw 373 mm; fall-off across the 13 mm window 0.12 %.
  - All 12 checks pass: interference (no overlap in any configuration), closest travel 3.8 mm, line of sight,
    neighbor masking, QCM clear, spool bore 34.6 mm against 45.7 mm, arm travel 740 mm against a 914 mm stroke,
    gun fit, robot access 35.0 and 29.0 mm.
  - BOM: $136,724 to $181,374; 38 lines fetched, 17 estimated (64 % of the high total). With the science case,
    the request is $915,109 to $1,340,418, under the $1.4M line by $59,582. Labor saved against cleanroom
    coupons is $20,942 to $37,184 a year, a payback of 3.7 to 8.7 years.
  - Coupon runs (coarse mesh, matched catalyst, heater 950 C): quartz 2.0, 4.6, 7.4, 15.6 and 42.7 K at 10, 12,
    15, 18 and 20 mm; SiC 2.1, 3.1, 5.7, 18.8 and 33.0 K; Mo 1.1, 1.4, 2.1, 4.4 and 8.7 K. The 15 mm coupon on
    quartz spans 9.0 K at a 750 C set point and 5.3 K at 1100 C. In the four cases run on both meshes, the medium mesh gives 1 to 14 % less.
- **Failures and fixes:**
  - The first rev A1 shutter pivot put the open paddle into the source cross's wall where the arms meet
    (29.4 mm3, three interference failures). The pivot moved to (30, 65) mm and the paddle swings 90 degrees.
  - Rev A's neighbor-masking check aimed at the web between carriers, so it passed for the wrong reason. It now
    aims at the near edges of both neighbors' windows.
  - The gate valve's flanges and the reducer's small side are both tapped; a spool with clearance holes goes
    between them (SB07).
  - The clip's stills showed the previous segment's camera: pyvista's `screenshot()` did not re-render after
    the camera moved. Fixed by setting `camera_position` and calling `render_window.Render()` before each one.
  - `bom_check` rejected the SQM-160's link (the distributor's domain contains "search", a family-page hint).
    The thickness monitor is now the Lesker STM-2 (SB28), the SQM-160 stays as the alternative, and SB29 was
    dropped.
  - `throughput.py` found no option lines after the notes changed case; the match is now case-insensitive.
- **Commands:**
  - `/tmp/cadvenv/bin/python design/substrate/cad/model.py --out design/substrate/cad/out` (checks, STEP, parts list)
  - `xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python design/substrate/cad/render.py`
  - `python bom/rollup.py`, then `python bom/rollup.py --check`
  - `python .claude/skills/bom-and-sourcing/scripts/bom_check.py design/substrate/bom.csv --model-parts design/substrate/cad/out/parts.txt`
  - `python design/substrate/throughput.py`; `python design/substrate/coupon/trade.py`; `python design/substrate/figs/coupon_trade.py`
- **Self-check:** `check_all.py`, run once over the hub branch (65 min, with the slow lanes also run in parallel):
  44 of 55 checks pass. These include the trace (two warnings on SQ-72 and SQ-73 predate this run), the BOM
  roll-up, all 9 BOMs, the CAD checks of all six models (substrate 12 of 12), the in-situ assembly, interfaces
  (6 pass, 8 open, 0 unexpected), vendors, safety calculations, the bibliography, 82 control tests, memo quotes
  and the new `design/substrate/cad/out` manifest. None of the 11 failures comes from this run: growth's
  assembly replay (the DAQ screws and a hex key hit the DAQ in step 3, also reported by the robotics run) and
  10 of 30 manifests made stale by other runs' source changes (`cad/library` threads and marks, ping E's
  mechanical BOM, the robot cell's code, PR 57). A first single-process attempt hit a 55 min timeout with its
  output buffered; the rerun used `python3 -u`.
- **Visuals:** the concept clip (43 s, unlisted, W8GmTF9kDoo) and the figure clip (16 s, unlisted, 4UJl51RczyE);
  IDs and narration lines in `V4-HANDOFF.md`.
- **Next:** the same as below, plus the vendor drawings the Telemark and Lesker drafts ask for (the pocket's
  position on the gun body and the width of its fittings are still unconfirmed).

## 2026-12-12: agent run (ping I on PR 70, [Actions run 49024076646](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/49024076646))

- **Asked for:** ping I from the super-Claude workflow (run 49023563513): can catalyst-coated coupons be bought
  with a chosen Fe thickness, or does the instrument need its own autonomous evaporator (thermal or e-beam, no
  lithography, robot-loaded, throughput against demand, cost against buying); the optimal coupon size and
  coupons per run (heater zone, robot handling, indenter seat, mask layout) as one IF-01 format; a render or
  clip and a coupon-size figure, uploaded unlisted. Sterling's comments on v3 (9ttOTTqbNMw) at 8:55, 10:46
  and 10:49.
- **Changed:** new folder `design/substrate/` (README, FE driver and fields, trade, CAD model and renderer,
  throughput, figures, BOM, V4-HANDOFF); `bom/rollup.py` (the substrate module) and `bom/budget.yaml` (a
  scenario with the evaporator); appended REQ-201 to REQ-203, RISK-201 to RISK-205, DEC-201 to DEC-203, an
  IF-01 paragraph in `docs/interfaces.md` and questions in `docs/overview.md`; drafts in `outreach/substrate/`.
- **Found:**
  - Vendors: none of 17 sells Fe/Al2O3/Si with a chosen Fe thickness off the shelf; all quote custom work.
    Cheapest route: self-run e-beam at the Utah Nanofab, $2.80 to $4.00 a 15 mm coupon
    (`research/vendor_survey_raw.md`).
  - BYU's process: e-beam (2008 to 2019) or sputtered (2020 to 2026) Al2O3, 4 nm thermal Fe in the group's
    evaporator JIM, lithography and lift-off, vacuum broken between films (`research/literature_raw.md`).
  - Thermal FE (wave model at f041611, rerun): 15 mm coupon 7.1 K across its 13 mm catalyst (medium mesh;
    7.4 K coarse); 20 mm coupon 39.6 K across 18 mm; polished Mo carrier 8.6 K at 20 mm (coarse, 16 mm forest).
  - CAD: the first check run failed on a real fit: a 4-pocket gun envelope (about 207 mm diagonal) does not
    fit a 10 in. CF tube (199 mm bore). Fixed with a 13.25 in. CF source well; also moved the shutter, the
    QCM and the arm rod, made the load-lock rails separate parts and shrank the line-of-sight targets 0.6 mm
    inside the window. All ten checks pass (closest travel 3.8 mm).
  - Throughput: 71 min a batch of 8 (7 coupons and a witness); 989 coupons a week at most against 154 (the
    cell's ceiling) or 113 (operations' simulated year).
  - Operations (ping H) already reads `out/throughput.md`: with the evaporator, $8.47 to $17.24 a tested
    forest against $12.05 to $23.59, and 193 person-hours a year less.
- **Decided (working):** e-beam over thermal (DEC-203); the evaporator as a budget option, DEC-304 kept for
  phase 1 (DEC-202); 15 mm coupon, one a run, on the 44 x 32 x 1.6 mm growth carrier with V-notches
  (DEC-201). All agent-proposed.
- **Unsure / blocked:** vendor CAD for the gun, gate valve, turbo and transfer arm was not used (envelopes
  only); several vendor pages blocked (listed in the survey); the flipper is not modeled; prices for the gun
  and its supply are estimates; the cited theses name students (public works; Sterling to confirm this fits
  the repo's rule on student information).
- **Next:** Rob's answers (`outreach/substrate/rob-questions-2026-12-12.md`); Sterling's call on DEC-201 to
  DEC-203; vendor drawings for the catalog parts; POC-201 (thickness calibration) and POC-203 (100 flips).

## 2026-12-30: sputter-gun alternative (agent)

- **Did:** drafted `sputter-module/` (concept, 51-line BOM, time per coupon, one-robot schedule), POC-204, a quote
  request (not sent) and DEC-205. The e-beam design and the instrument BOM are unchanged.
- **Found:** with a fast load lock, one coupon at a time keeps up with the hot-wall tube (42.6 against 42.8 runs a day).
- **Unsure:** gun price, load-lock pump time, iron rate at low power; no CAD of the gun's fit.
- **Next:** Rob's review; then CAD, and REQ-201 changed to iron only if DEC-205 is accepted.
- **Added the same day:** in-situ ellipsometry and an air-free link as priced add-ons (`options.py`, DEC-206). Then ellipsometry before air became a core requirement (REQ-205, Allen et al. 2026) and the link a later option.
- **After Rob's comments:** no thick silica layer, one angle, a few wavelengths, Film Sense (FS-8 proposed, 370 nm matters
  most). `insitu_se.py` uses its real wavelengths; a quote request is drafted, not sent.
- **Patterned, infiltrated forests are the main case** (Rob): REQ-206, one simple pattern a sample with the iron read on a plain twin
  beside it (DEC-208; pads on the coupon and a separate witness were tried first and dropped), and POC-204 rewritten as a gate
  (clear openings).
- **Dry loading of the tube** (DEC-207) is in the base design; a sealed argon carrier is a priced option. The request totals no
  longer count C20, the cold-wall cell's balance, which had made them $12,000 to $45,000 too high.
- **Patterned alumina test is optional before the deadline** (Rob, 2026-12-30): listed in `proposal/optional-experiments.md`; the design does not assume
  its result.
- **Sputtering is the choice for iron** (Rob, 2026-12-30: "Sputtering is better I think"); no comparison with evaporated iron is planned.
- **Gun changed to a 3 in. Kurt J. Lesker** (Rob; DEC-209), 200 mm above the coupon: about 1,800 runs a target at 4 nm, against 290 for the small gun
  first drafted. `uniformity.py` compares guns, distances, centering, wear and mask edges.
- **Iron range** (Rob, 2026-12-31: 2 nm is reasonable, probably less than 1 nm to over 4 nm): the gun already covered 0.3 to 10 nm; REQ-205 and the Film Sense draft now start at 0.3 nm, not 0.5, with calibration films below 1 nm.

## 2026-12-31: the switch to sputtered iron (agent, issue 119)

- **Decided by Rob and Sterling:** the sputter module replaces the e-beam module (DEC-210; DEC-203 and DEC-204 superseded).
  Full entry in the root [`worklog.md`](../../worklog.md).
- **Did:** CAD of the module from Lesker's drawings with 23 checks, cross-checked against VacuCAD bores in the private
  cache (`sputter-module/cad/`); the lab fit with option C and a 3-D lab render (`sputter-module/fit/`); the module in the
  instrument roll-up; the alumina supply (`sputter-module/alumina_supply.py`); a design-for-X review; banners on this
  folder's e-beam README and on `catalyst-module/`.
- **Found:** it fits (3.86 mm around the gun in its nipple; 8.300 x 5.100 m with option C, 43 of 43 rules). Two layout
  changes came from failed checks (the aperture plate raised to 2.5 mm, the sled lengthened to 200 mm with rails through
  the spool), and two BOM gaps from the lab fit (a 15 ft DC cable, the equipment rack). The robot's place at the load
  lock (`sputter-module/fit/reach.py`) failed as first drawn and passes with a 34 mm cavity and wider finger slots.
  A check that every part is a valid solid found the crystal monitor's tube missing from the model; it now feeds from the
  multiport's upper port, over the aperture plate, and a 23rd check slides the plate and the multiport in along +x.
- **Next:** Rob's questions (sputter README, section 11); quotes; the plate's supports and wrench access in CAD.
- **Iron reproducibility and accuracy** (Rob, 2027-01-01): reliability matters more than absolute accuracy, and 0.2 nm above 4 nm is fine. REQ-205 now has separate targets: run to run 0.02 nm or 1 % (a working number), and absolute 10 % below 1 nm, 0.1 nm to 4 nm, 0.2 nm above. `iron_calibration.py` (simulated): RBS good to 1 % meets the absolute target from 0.3 to 8 nm. MTR15 keeps 12 films: seven thicknesses, then five repeats at 2 nm.
