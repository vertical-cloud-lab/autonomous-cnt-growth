# Work log: v4 mechanical fixes (issue 84, child 2)

Run started 19:39 UTC on 2026-12-15 (job 49629556688), from the super-Claude hand-off on issue 84. Worktree
on the local branch `claude/v4-mechanical-fixes`, from `origin/claude/video-v3` at 81bb6a0.

## 2026-12-15

- **19:39 to 20:00, reading.** The Edison cold- versus hot-wall synthesis (81bb6a0), the v4 README, script,
  clips and work log, ping B's chamber clip and the growth model. Mapped the four notes to v4 beats with
  `out/final/timeline.json`: 1:58 is `rc_gaskets` (chamber clip 30.5 to 43.0 s, the cross on its stands while
  the stage flange is bolted), 2:15 is `rc_coil` to `rc_gate` (the coil is ten separate rings in
  `groups/cell.py`, joined to nothing), 2:21 is `rc_gate` (the valve on the front arm), 4:26 is `floor_area`.
- **First reading of 1:58 and 2:21 together:** the cross rests in two round cradles (`groups/frame.py`, 0.5 mm
  over the flange radius), which hold it up and sideways but leave it free to roll about its own axis. The gate
  valve hangs about a quarter meter off that axis, so its weight rolls the cross. The fix for both is one
  support scheme that holds each degree of freedom once.
- **20:00 to 20:35, 1:58 and 2:21 supports.** `analysis/supports.py`: the constraint matrix for the cross on the
  old cradles (rank 4: roll and slide along the axis left to friction) and on the new scheme (two 90° V-grooves and
  X and Y jack screws 0.15 mm off the -Z port's flange: rank 6, none redundant); statics at every build step; Hertz
  line contact against the onset of yield (Johnson, *Contact Mechanics*, 1985, section 4.2: p0 = 1.67 × yield) with a
  factor of 2; the quartz tube's bending and its alignment budget at the coupling. CAD in `groups/frame.py`: V-groove
  stands, two locator posts with M8 jack screws, a spring hold-down on stand A. Commits 48a358b and f3931e8.
- **20:35 to 21:05, 2:15 cooling water and 4:26 site checklist.** `groups/water.py`: the coil as one 1/4 in. tube
  (3.56 m), compression adapters, a Gems FS-380 flow switch on the return, hoses, a Laird NRC400 chiller.
  `analysis/cooling.py`: heat load (design 235 W at 950 °C from the coupled model, 628 W upper bound), pressure drop
  (0.22 to 0.33 bar against 0.88 bar), switch set point. Fault F22 COOLING_LOST in `control/` (pytest 35 passed).
  `design/lab-layout/site-requirements.md` and the Facilities cover note (drafts). Commit a7dbd27.
- **21:05 to 21:37, model check and the chiller's place.** The full growth model check failed once: the chiller on
  the shelf crossed the frame's middle front post (91 cm³). Laird's manual (section 9, fig. 6) asks for 0.4 m of
  clear air in front and behind and 0.25 m at the sides, so the shelf would not do anyway. The chiller now stands on
  the floor beside the growth enclosure, with hoses under the deck and out the bench's left end (2.2 m each run).
  In Rob's lab plan the gap between the hood and the enclosure is 816 mm, 97 mm short of the chiller plus its side
  clearances: a new row in the site checklist. DEC-360 to DEC-364 and RISK-320 to RISK-322 (agent-proposed).
  The chamber clip re-cut in the new order. Commit f433962.
- **21:37 to 21:45, checks and figures.** The roll check now counts the valve rest's reaction: with the rest in, the
  roll moment is -1.28 N m against 2.99 N m of friction (holds); with it out, -13.46 against 3.83 (the old cradles
  roll, so the locator carries it). Figures `cooling_load.png` and `site_checklist.png`. Quick render of the chamber
  clip: 52 of 52 steps meet ping B's part and mate targets. Commit 8495f11.
- **21:45 on, render and hand-off.** Full chamber render (`reaction_chamber.py`, CNT_VENDOR_CAD=off) and
  `check_all.py` in parallel; `cut_clips.py` cuts the per-note clips from the render's step frames and writes
  v5's `SHOTS` lines; `V5-HANDOFF.md`.

## 2026-12-15, retry (same job, another seat)

The first attempt ran out of its allowance at 22:10 with the full chamber render, a growth-model rebuild and the
assembly check still running on the runner. The retry started at 22:10, picked those up, and carried on.

- **22:10 to 22:20, reading.** This log, `V5-HANDOFF.md`, PR 86, the first attempt's progress comment and the three
  running jobs (render at step 37 of 52).
- **22:20 to 22:30, 1:58 quartz contact.** The brief asked for contact (Hertz) stress against fused quartz's allowable
  with a safety factor; `supports.py` had the steel contacts but not the quartz. Now: the quartz rests only on soft or
  broad supports (O-ring, fiber liner, a flat on the heater's flat rim). The one hard contact the design could drift
  into, the tube on the coupling's steel bore edge (1.16 N on 5 mm), gives 18 MPa (Hertz line contact) and, sliding
  as it heats, 10.8 MPa of surface tension (2 mu p0, Johnson 1985, section 7.2): 4.4 times under the 48 MPa design
  strength, 1.6 times the 6.8 MPa design stress. So the alignment budget and the feeler-gauge step are what keep the
  tube safe. 12 of 12 checks pass. Commit 04f9bb6.
- **22:20 to 22:25, BOM.** G57a (the chiller's hose ends) fully specified: CPC PLCD22006, the valved in-line insert
  that mates the NRC400's PLCD16006 bodies; DigiKey returned a 403 challenge, so Zoro (the flow switch's vendor) from a
  search snippet. The McMaster lines stay to-source: McMaster's pages are scripted and returned nothing to a plain
  fetch or to the fetch tool, and search snippets gave conflicting part numbers. Commit 4dd6c60.
- **22:25 to 22:35, 4:26 still.** `site_plan_figure.py`: the lab plan with the eight things Facilities must confirm
  (room length, width and ceiling, door, hood airflow, the gas cabinet's outside wall, seven 20 A circuits, the
  chiller's gap). The chiller's gap is 816 mm against the 913 mm it needs. The 4:26 clip is now this plan (8 s) and
  the open-item count (6 s); uploaded unlisted as R8Ag-6mCAMs.
- **22:27, first full render done:** 5,949 frames, 238.0 s, 52 of 52 steps on target. v4's `check_flicker.py` failed
  it in five camera moves (0:57, 1:52, 1:57, 2:01 and 3:11; up to 80 blocks). By eye: on a long move the frame
  posts near the camera shift by more than half their width per frame (steps 14, 24, 25, 26 and 44). A `slow_moves`
  block in the clip script makes those moves 2.5 times the engine's default time (at most 5.5 s); the engine is
  unchanged. Re-render started 22:33. Commit d873f3f.
- **22:34, growth model rebuilt** (vendor CAD off, as the committed outputs are): 33 checks pass. The assembly check
  the first attempt ran with vendor CAD off failed on the DAQ's screws, which pass with vendor CAD on; the committed
  `check_assembly.txt` (vendor CAD on) had one failure before this branch, the limit controllers against the
  controls box. Neither is in the parts this branch changed.
- **23:17, second full render done:** 6,351 frames, 254.0 s, 52 of 52 steps on target. Three moves still fail the
  flicker check (steps 25, 26 and 44; up to 16 blocks): the same judder, smaller. Rather than a third 45-minute
  render, `cut_clips.py` now finds each failing move (check_flicker's events, widened to the run of frames whose
  picture band changes by more than 2 gray levels per frame) and replaces it with a 0.6 s dissolve in the cut
  clips, and leaves it out of the v5 shot list. All three cut clips pass (the 2:15 clip: 31.7 s to 25.2 s); the
  full clip keeps the three moves, noted in V5-HANDOFF.md and the build-animations README. Commit b209ab8.
- **23:19, ASSEMBLY.md's 19 step pictures re-rendered** at cc3cd6a (vendor CAD off); step 11 now shows the coil
  connected to the chiller. Image manifest rewritten with the model's own sources. Commit 034afe3.
- **23:29, uploads (unlisted, no notify):** full chamber clip fE42N5_IY8g (254.0 s, superseding AOsjXiKSUSM),
  1:58 _LMD7ZcmKVo (39.0 s), 2:15 W5evawAcsYU (25.2 s), 2:21 Azjds4okdg4 (14.7 s); 4:26 was R8Ag-6mCAMs (14.0 s).
  The first try failed: YouTube refuses titles over 100 characters (the chamber's was 103).
- **23:45, growth assembly replay re-run** (vendor CAD on, `check_assembly.py` with the BOM and the model), because
  `steps.json` changed on this branch and the committed `check_assembly.txt` predated it. The new parts insert
  cleanly (the locator at step 6, the chiller at step 11, the hold-down at step 15). Three failures remain, all in
  step 3: the DAQ's two M4 screws from above hit the LabJack T7's vendor model, and so do the hex key's two
  positions. The base, `claude/video-v3` at 81bb6a0, gives the same three in a separate worktree (00:09). So they come from
  the vendor cache, which now has the T7 (it mounts through floor keyholes, left for Sterling as before), not from
  this branch. The old report's one failure, the limit controllers against the controls box, passes on both.
  `check_assembly.txt` updated to this run.
- **00:14, `check_all.py` done** (started 22:40, vendor CAD on): 53 of 59 checks pass. Two failures were this
  branch's, now fixed:
  - IF-09 measured the bench over every growth part, so the chiller and hoses beside the enclosure made it 2250 mm,
    against the robotics enclosure's 1800 mm. It now leaves them out: 1470 × 642 mm as before, `interfaces.json`
    unchanged, 0 unexpected failures in 14.
  - The growth renders (`design/growth/cad/img`) were stale after the model changed. Re-rendered at ab5b7db; their
    manifest check passes.

  The other four fail on the base too:
  - the growth assembly replay, step 3's DAQ screws (above);
  - the stale manifests of `design/integrated/out`, `operations/out` and `proposal/strategy/out`, whose sources (the
    robotics, in-situ and safety models, `tools/bom-consumables.csv`, `design/mechanical/bom.csv`) changed before
    this branch.

  Also passing: all six CAD model checks, control tests (83), every BOM check, the safety calculations and the memo
  quotes. Commit 0315cd9.
