# Work log: safety, facility and shared use

Newest at the top. One entry per working session or agent run. Entries record work and working
decisions; they are not approvals. Approvals, when people give them, are quoted in
[`decisions.csv`](../../decisions/decisions.csv).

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
