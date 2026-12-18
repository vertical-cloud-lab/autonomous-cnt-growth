# Work log: lab layout

Newest at the top. This folder keeps its own log: ping F was scoped to `design/lab-layout/` and the layout parts of
`design/robotics/cell/`, so the top-level `worklog.md` wasn't edited.

## 2026-12-12: agent run ([Actions run 49024068840](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/49024068840)), PR 70 ping F

- **Asked for:** the super-Claude workflow's ping F on PR 70, approved by Sterling, answering his comments on video
  v3 at 4:40 ("lazy idealizations of lab tables", tighter spacing, "two long lab benches and a fumehood") and 11:08
  (less floor area; Rob's lab as the default, a tidy room as an option). Five tasks:
  - real benches and a hood in a BOM, with their utilities and clearances;
  - the cell packed into Rob's lab as tight as the robot and the codes allow, with all of ping A's checks re-run;
  - a before-and-after floor-area figure that says what sets the minimum;
  - `ROOM-NEEDS.md`, with a note on the tidy-room option;
  - the overview and S1 to S4 clips (CAD and MuJoCo) on the new layout, uploaded unlisted, and `V4-HANDOFF.md`.
- **Changed:**
  - new in this folder: [`layout.py`](layout.py) (the plan view, every rule with its source),
    [`check_layout.py`](check_layout.py) (31 rules, and `--search` for what sets the size), [`lab_cell.py`](lab_cell.py)
    (puts ping A's 3-D cell on the plan), [`room_calcs.py`](room_calcs.py), [`dump_plan.py`](dump_plan.py),
    [`figures.py`](figures.py), [`bom.csv`](bom.csv) (LL1 to LL4, in `bom/rollup.py`), [`README.md`](README.md),
    [`ROOM-NEEDS.md`](ROOM-NEEDS.md), [`V4-HANDOFF.md`](V4-HANDOFF.md) and this log;
  - `design/robotics/cell/` (ping A's), layout parts only: `cell.py` imports `lab_cell.py` when
    `CNT_CELL_LAYOUT=lab` and writes results to `design/lab-layout/out/cell/`; `render.py` applies the lab's shots,
    labels and titles at the end of the module, and prints lab output paths with `os.path.relpath`;
  - `decisions/decisions.csv`: DEC-930 to DEC-938 appended, all agent-proposed for Sterling to accept.
- **Found:**
  - The first exact check on the lab plan failed twice: the forearm touched the hotel's open lid at the S1 pick
    (fixed by hinging the lid on the edge away from the robot, DEC-935), and the upper arm entered the growth
    enclosure by 7.1 mm while stowing in S2 (fixed by docking 50 mm farther out, DEC-936).
  - The at-line standoff planted fault was missed: the lab cell's own dock overrode it. With the fix, the fault fails
    as it should.
  - The parts-kit run's dock fix
    ([18834c1](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/commit/18834c1)) landed mid-run and was
    taken by rebase. It brought MiR's 2,800 mm free space in
    front of a charger, which covered 274 mm of the growth module's docking marker on the lab plan; the charger's
    docking line moved 400 mm south (DEC-938), and S4 now turns twice on the lane before it leaves it. The lab cell
    first moved ping G's charger meshes a second time and had no group for the new contacts item; both fixed.
  - The first S2 render showed the north wall from outside for half a second: ping A's renderer orbits the camera
    between shots, and on the lab plan the room shot and the at-line shot face each other (17 such frames in S2, 16 in
    S3). The lab's renders now move the camera in a straight line; `check_cameras.py` checks all 2,912 frames' cameras,
    and the CAD clips were rendered again with it.
  - In those clips labels alternated between two spots from one frame to the next (58 frames in S1, 56 in S2, 209 in
    S3): the clips were drawn by two processes, even and odd frames, each with its own label memory. Every clip is
    now drawn by one process, and the lab's labeler keeps a label on its side out to 250 px before it moves it.
    `check_frames.py` checks every frame for this pattern. It first flagged one S3 frame; by eye, that was the robot
    turning in place under a label that stayed put (400 to 550 changed pixels at its scale, where the old alternating
    labels changed about 3,600), so its threshold is 600. On all nine clips it then finds one frame in 6,108: in
    S2's MuJoCo clip (frame 575) two labels sit about 30 px off for one frame and come back, where the arm's label
    crowds them. A re-run of those frames with a logging labeler showed labels pushed by other labels' boxes, not
    only by anchor dots, so holding a label over a dot would not remove it; the clip went up with that frame.
  - All nine clips are uploaded unlisted (IDs in `out/cell/videos.json` and `V4-HANDOFF.md`).
  - All nine planted faults fail as they should on the lab plan, the parts-kit run's two dock faults included (pads
    4.6 mm off their contacts when the robot stops 10 mm short; 182.5 mm off with the charger drawn centered).
  - Ping A's `report.py` stopped on one lab route: the waste-bin trip's two ends are within reach, so `routes.py`
    gives it no width (by design), and the report formatted that as a number. One line now writes "the two ends
    within reach"; ping A's own `checks.md` comes out unchanged.
  - The smaller room needs the fixed O2 monitor (18.65 % O2 after a whole argon cylinder; OSHA 19.5 %), and the five
    gas lines need about 21 m of tubing where the growth BOM buys 18.3 m.
  - REQ-930 asks for 40 m²; this plan holds the cell in 27.9 m² (DEC-937 proposes 28 m²).
  - `run.py` records only HEAD. To give every result a commit that exists on the hub, the official run and all nine
    planted faults were re-run after the push of 91e9165.
  - `check_all.py` steps that touch these files: the BOM roll-up is current, the lab BOM has no errors (one warning:
    Uline has only two lines). The trace check fails on 38 BOM lines in other folders (EL, MC and TL lines with no
    requirement in `traces_to`). Those folders belong to other runs, so their owners fix them.
