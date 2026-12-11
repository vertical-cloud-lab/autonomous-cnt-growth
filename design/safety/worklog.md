# Work log: safety, facility and shared use

Newest at the top. One entry per working session or agent run. Entries record work and working
decisions; they are not approvals. Approvals, when people give them, are quoted in
[`decisions.csv`](../../decisions/decisions.csv).

## 2026-12-11: Claude, integration pass on PR 40 (robotics and safety worker), hand-offs R4 and R5

- **Asked for:** the lead of the PR 40 integration pass: rows R4 and R5 of
  `design/integrated/fidelity/handoffs-pr40.md` (reconstructions 6 and 15).
- **Changed:**
  - `cad/library_parts.py --check`: a part past 2 % whose part.yaml gives a `fidelity_note` counts as
    explained, as in `cad/library/check_fidelity.py` (listed on its own line, kept out of the gate);
    `fidelity` rows may give the reference as `drawing_mm` or `published_mm`; `fidelity` may be a list, a
    mapping (Waveshare) or a sentence.
  - The same check loads no vendor file under `CNT_VENDOR_CAD=off`, so the committed sheet carries no
    number measured on a maker's file; `--out` writes the sheet elsewhere (the vendor gate runs into
    `/tmp`). A registered file missing from the cache now reads "not cached in this run", not "not
    published".
  - `cad/model.py` C10 measures the E-stops and the reset button at their `panel_hole` datum, not at the
    bounding-box center (reconstruction 15's HW1B-M1F10-S read 1202 mm there; the hole is at 1200).
  - Regenerated `out/cad/` (library sheet, panel, room) with `CNT_VENDOR_CAD=off`.
- **Found:** room 11 of 11 pass (C10: all four operators at 1200 mm), panel 9 of 9, `--plant-fault` exits 1.
  Library check exit 0: hand reconstructions within 0.30 % of their drawings; GD-6 and OX-6 explained (2.36 %:
  the plate is drawn at its measured 104.0 mm against the size line's '4 in.' trade size). Against the makers'
  files (in `/tmp`; only McMaster's 2283T1 and 7592T663 are in this run's cache): 7592T663 within 2 %, 2283T1
  explained by its `fidelity_note` (the maker's file hangs the chain lock below the rack). The sheet committed
  before this pass gave reconstruction-vs-vendor figures for 18 parts measured in fidelity task 7; this run's
  cache lacks those files and the committed sheet now carries no vendor figures.
  `out/cad/safety_layout_revB.step` grew from 6.5 to 30.1 MB: the new IDEC E-stop and box reconstructions and the
  Macurco detectors (with their printed text) are 60,000 STEP lines each. The main session then made model.py gzip
  it (`safety_layout_revB.step.gz`, 4.8 MB), as the growth and mechanical models do.
- **Not done:** the robot envelope in the room (a column at the base center) still stands for the arm; the
  robotics model now puts the arm at the robot's rear (x = -247 mm).

## 2026-12-10: fidelity task 7 of 11, control and safety hardware ([Actions run 48443854694](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48443854694))

- **Asked for:** Sterling's PR 38 comment: model the `control and safety` lines and every `safety-*`
  line as real parts (vendor CAD first, then drawings), lay them out on real DIN rail and panels, place
  them in the room, give every catalog line an exact part number and product link, and report fidelity.
- **Library (43 folders):**
  - 18 reconstructions measured from the makers' STEP files (`cad/library_parts.py --regenerate`):
    PLC and modules, switch, contactors, Banner safety modules, Mean Well supplies, terminals, pressure
    switch.
  - 25 drawn from drawings and tables: enclosure, subpanel, rail, duct, breakers, Pi case, tower light,
    detectors, E-stop and boxes, gas cabinet, valves, check valve, brackets, signs, HEPA enclosure and
    canopy, battery.
  - No vendor STEP is committed (AutomationDirect, Banner, Mean Well, Matheson and McMaster forbid
    redistribution); `cad/vendor-cache/` holds them locally.
  - Fidelity (`out/cad/library_fidelity.md`): reconstruction vs vendor STEP at most 0.31 %; hand
    reconstructions vs their drawings at most 0.30 %.
- **Panel (`cad/panel.py`):** rev A in the 30 x 24 x 8 in. enclosure, with three rails, duct and the
  battery tray.
  - Joints modeled: DIN clips on the rail flanges, Banner bus plugs in their neighbors, screws through
    free rail slots and duct holes into tapped subpanel holes (the thread engagement is a listed joint),
    and the tray on its flange.
  - All 9 checks pass: 79 joints and 0 clashes; 37.8 C inside at 72 W.
- **Room (`cad/model.py`) rev B:** library parts placed by their datums.
  - New checks: NEC 110.26 working space, reach to E-stops, and O2 monitor height; 11 of 11 pass.
  - The turntable now swings only over the open walls.
- **BOMs:** `bom.csv` SF1 to SF39 and `control/bom-control.csv` E801 to E831 carry exact part numbers,
  links, prices and lead times, plus model part names in `cad_part`.
  - Panel screws are Thorlabs SH6MS10, the same part as the in-situ line C26.
  - The SI-RF-A actuator (SF33) and the battery fuse holder and fuse (SF38, SF39) were read on DigiKey.
  - McMaster 71695K14 (SF32, 4S box) comes from a search-result copy of McMaster's table and needs
    confirming on the page.
  - Still without a part: SF35 (base stand, by quote) and E828 (the custom tray).
- **Working decisions (not approvals):**
  - The WMZ breakers' DIN clip slider is drawn flush with the drawn 80 mm height.
  - The PSD25 hex corners are kept out of its revolved profile.
  - M6 screws are used because the head must span the rail's 6.3 mm slot.
- **Video:** [zJQVRgogjak](https://www.youtube.com/watch?v=zJQVRgogjak) (unlisted, preliminary): the
  panel and room stills and turntables. Its frames cite 1f99374, the pre-rebase hash of 3684419
  (identical `design/safety/`).
- **For the integration pass** (files this task may not edit), see the PR 38 report:
  - the `bom/bom.csv` rollup of E817 to E831 and SF31 to SF39;
  - REQ-931's exhaust total (750 cfm);
  - each library part's `used_in`.

## 2026-12-09: agent run for issue 25 ([Actions run 48254369675](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48254369675))

- **Asked for:** Task 9 of the issue 9 kickoff ([issue 25](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/25)):
  - hydrogen and ethylene handling, high temperature, lasers and robot motion;
  - BYU EHS review steps;
  - lab space and utilities;
  - a shared-use and broad-access plan.

  Outputs:
  - a hazard analysis on BYU's risk matrix, with a detection and interlock BOM;
  - `facility/requirements.md`;
  - `proposal/shared-use-plan.md`, given a cringe-filter pass.
- **Changed:** see [PR 34](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/pull/34).
  - **Round 1 (9d4c474):** `requirements.yaml` (REQ-901 to REQ-941), `risks.csv` (RISK-901 to
    RISK-923, RISK-951 to RISK-956), `safety_calcs.py`.
  - **Round 2 (9d4c474):** hydrogen orifice 0.006 → 0.004 in.
  - **Round 3:**
    - 457c017: `bom.csv` and the inert-gas oxygen check;
    - 0bf39be: `interlocks.md` and `poc-plan.md`;
    - b9fc400: `README.md`;
    - 3d65923: `facility/requirements.md` and `proposal/shared-use-plan.md`;
    - fba7eeb: `outreach/byu-ehs-safety-prereview.txt`.
  - **Then:** `dfx-review.md`, `sources.md`, this log and `decisions.csv`.
  - **Layout model** (`cad/model.py`, 1f55eff to ff2533c):
    - round 1 failed check C2: the O2 monitor on the wall stuck into the 1.2 m robot path;
    - round 2 moved it beside the door, and moved the ceiling detector to the drawn side wall above
      the cabinet;
    - all 8 checks pass, and `--plant-fault` (HEPA station in the path) exits 1;
    - rendering is now opt-in (`--render`), so `check_all.py` runs the checks headless; it passes.
    - a 12 s turntable went to YouTube as unlisted (preliminary): https://www.youtube.com/watch?v=akDC7QfWnTM.
- **Found:**
  - **Round 1:** the cabinet margin failed. A 0.006 in. hydrogen orifice releases 109.9 slpm, which
    is 31.9 % of LFL in a 300 cfm cabinet exhaust; the check is at most 25 %.
  - **Round 2:** with a 0.004 in. orifice the release is 48.8 slpm (14.3 % of LFL), and the margin
    passes. The planted fault (0.014 in. orifice, 100 cfm cabinet) still fails.
  - **Round 1:** the laser NOHD screening overstated the Class 2 hazard (4.7 m). Round 2 averaged the
    beam over the 7 mm limiting aperture, which gives no NOHD below about 0.98 mW.
  - **Round 3:** a whole size 300 argon cylinder in the closed 126 m3 room leaves 19.38 % O2, under
    OSHA's 19.5 %. So the room O2 monitor became a BOM line (SF16) and a margin in `safety_calcs.py`,
    and the planted fault exits 1.
  - **Inventory:** at 10 runs a day of the highest 2009 flows, the options give a permit-free
    inventory of 168 cu ft (B) or 108 cu ft (C). Option A (694 cu ft) needs a permit.
  - **Detection limits:** at 150 cfm, an exhaust-stream detector sees only hydrogen leaks above
    17 slpm (warn). The pressure-decay test (about 1 sccm) covers the gap.
  - **BOM:** 32 lines, $24,006 to $51,810, 7 vendors; `bom_check` 0 errors.
  - **Trace:** `trace_check --dir design/safety --bom design/safety/bom.csv` gives 0 errors and
    0 warnings.
  - **Shared-use plan:** cringe-filter 0.2.0, proposal context, 0 errors. The style score went from
    +22.4 to +3.6 after converting bold lead-in bullets to prose and cutting possessives.
  - **Memo quotes:** M-26-16 quotes were checked against the PDF text (pp. 6, 7, 10). The NSF
    April 18, 2025 statement was quoted from its page.
  - **2009 capstone:** the report's link (physics.byu.edu thesis 170) was confirmed from its title
    page.
- **Decided (working):**
  - ids in the 9nn range;
  - DEC-970 onward, because the vendor task (issue 26) already uses DEC-901 to DEC-906;
  - safety requirements and risks kept in `design/safety/` so the parallel branches merge cleanly;
  - BOM ids SF for hardware and XS for services; no facility lines in the BOM, so no dollar value
    is attached to BYU's contribution;
  - interlock signal names taken from the control task's `interlocks.py` (issue 24).
- **Unsure / blocked:**
  - **Edison:** returned 403 at login, so its queries are not run (`edison/README.md`).
  - **McMaster:** blocked the runner and then the lab Pi (403), so its lines carry no part number.
  - **Kele and Airgas:** did not load by plain fetch.
  - **Prices:**
    - US prices for SF11 and SF20 were seen only on regional DigiKey sites;
    - the OX-6 link is from a search extract;
    - the GD-6 price is from Kele and Zoro, not Airgas.
  - **Code edition:** the Utah IFC 2024 adoption was read on UpCodes; EHS confirms the edition.
  - **Agent-proposed:** every number and every risk rating, until a person reviews them.
- **Next:**
  - Sterling sends the EHS draft.
  - Rob picks inventory option B or C and says whether unattended runs belong in the proposal.
  - The growth task gives the furnace current and zone count (SF7, SF9); the control task adds the
    new chain inputs; the in-situ task decides on Class 3B.
  - Run POC-901 and POC-902 first.
- **Time:** agent about 1.5 h on this run's research, calculations and writing; no hands-on time.
