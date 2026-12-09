# Work log: robotics (issue 23)

Newest at the top. One entry per session or agent run. This log records work and working decisions;
approvals are quoted in [`decisions.csv`](../../decisions/decisions.csv) once a person gives them. It is kept inside
`design/robotics/` while other tasks run in parallel, to merge into the shared log later.

## 2026-12-09: Claude, agent run ([Actions run 48254358578](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48254358578))

- **Asked for:** task 7 of the issue 9 kickoff, handed off in issue 23 (the super-Claude workflow,
  approved by Sterling): a UR10e or UR12e on a MiR250, its compatibility, payload, reach, price, lead
  time and safety near hot zones and flammable gas; scope for autonomous assembly; a design-for-X
  review, a proof-of-concept plan, cell renders or an animation of one sample's path, and BOM rows.
- **Changed:**
  - Round 0 (`e39df3e`): first BOM rows, MC250 package with build-up price and options.
  - Round 1 (`74305de`, `a732db2`): cell model `cad/model.py` with UR's ROS 2 kinematics and meshes
    (`d2d53bb`, SHA-256 recorded), six checks, renders; README in the LPBF order.
  - `4de9f8d`: candidate questions SQ-71 to SQ-73, REQ-701 to REQ-715, RISK-701 to RISK-713, POC plans
    POC-701 to POC-706.
  - `9822831`: design-for-X review, safety open items for issue 25, autonomous-assembly scope.
  - `4ab2f16`: literature notes. `572a49b`: decision log, this work log, the touch-calibration
    fallback in POC-702, the distributor quote draft under `outreach/robotics/`.
  - `2697b2a`, `ed8ec84`, `f2b86ff`: README round 2 (UR7e result, precedent, interfaces for the
    autonomy task), a shorter quote draft, cringe-filter and memo-quote fixes.
  - `a0d9b8f`: FXAA for the animation frames. The first animation run used SSAA at 4.3 s a frame and
    would have hit its 50-minute timeout, so it was stopped and rerun (1.5 s a frame).
  - `a87d6be`: outputs in `out/` with `MANIFEST.json` (renders, the MP4 and GIF, checks, the UR7e
    comparison, rev A part files). The MP4 is also on YouTube, unlisted:
    <https://www.youtube.com/watch?v=u57TF-3vG_Y>.
- **Found:**
  - First model run failed three checks: the base turned in place beside benches (route), the wrist
    hit the balance draft shield and the forearm the test door header (interference), and the upper
    arm crossed the growth enclosure face by 8 mm (keep-out). Fixed with docking lanes, a 150 mm
    shield with a 260 x 200 mm opening, a 600 x 700 mm door, and a tray 150 mm out from the face.
    Finger tips at the 1.5 mm threshold were fixed with 6 mm carrier pads. Details in README 4.4.
  - All six checks pass (at `a732db2`, and again at `a0d9b8f` in `check_all.py`). Planted faults fail
    them: `--plant-fault keepout` (keep-out and interference), `pocket` (clearance), `reach` (reach,
    interference and route, rerun at `a0d9b8f`), and `--arm ur7e` (reach at the hotel: 807 to 828 mm
    against a 776 mm limit).
  - Raw docking error reaches 8.2 mm at the carrier against 1.5 mm of pocket clearance, so a
    station-level correction is required, not optional.
  - Tip-over: 40 mm margin on the sample path; a 12.5 kg payload straight out sideways fails at
    0.3 g (−79 mm), so heavy assembly parts move slowly or with the arm folded.
  - Precedent (full text read): Burger et al. 2020 got ±0.12 mm with touch calibration after
    ±10 mm from navigation; A-Lab's arms load box furnaces after cooling.
- **Decided (working):** docking lanes rather than turning beside benches; carrier on 6 mm pads;
  hotel at 916 mm; one quote request to one MiR/UR distributor for every robot line. Bigger choices
  are DEC-701 to DEC-706, all agent-proposed.
- **Unsure / blocked:**
  - Edison refused login (HTTP 403 Forbidden, four tries at 07:54 to 07:55 UTC); the literature pass
    is manual. The Lunt 2024 PDF returned 403 (abstract-only).
  - Prices are listed or estimated, not quoted; vendor pages were read from the runner, not through
    the lab Pi.
  - Station geometry (growth tray, balance, test stage) is a placeholder until issues 19 to 21 set it.
  - The wheel contact polygon (60 mm inset) is assumed; the tip-over margin depends on it.
  - Whether the forest changes between growth and test (SQ-73) needs literature the science task owns.
- **Next:** Sterling sends the distributor draft; Rob answers README section 9; the growth, balance
  and mechanical tasks confirm or change the interfaces in README 4.3; POC-702 once a robot is
  available.
- **Time:** agent about 1.3 h of wall-clock (07:43 to about 09:00 UTC: survey, model and checks,
  renders, documents); person 0 h so far.
