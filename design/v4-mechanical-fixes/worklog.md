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
