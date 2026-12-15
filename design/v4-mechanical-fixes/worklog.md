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
