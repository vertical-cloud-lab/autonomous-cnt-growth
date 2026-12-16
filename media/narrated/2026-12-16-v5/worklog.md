# Work log: narrated status v5

Run started 00:51 UTC on 2026-12-16 (job 49687279327), from Sterling's request on issue 84 for a v5 that answers
Rob's cold-wall comment on v4 (2:14) and Sterling's seven notes, from the three hand-offs on that issue. Worktree
`/home/runner/work/wt-v5` on the local branch `v5-video-local`, from `origin/claude/video-v3` at 81bb6a0, pushed as
`claude/v5-video`.

## 2026-12-16

- **00:52 to 01:00, reading.** The three hand-offs (child 3's `V5-HANDOFF.md` and `clips.json`, child 2's and
  child 1's `V5-HANDOFF.md`), v4's README, script, build tools and work log, the Edison synthesis on cold and hot
  walls, and the doumont-figures skill. Copied v4's tools into this folder.
- **01:00 to 01:20, clips, script and cards.** Fetched v4's 14 remaining sources and child 2's five uploads through the
  lab Pi's SOCKS tunnel (exit network: Brigham Young University; three got HTTP 403 on the first pass and came through
  on a one-at-a-time retry), and child 3's 16 release assets from GitHub (sha256 match the hand-off's table). Child 1's
  clips and stills, and child 2's figures, are read at their pinned commits (232e6a8, 9891533) with `git show`
  (`br:` sources in `build_video.py`), so no branch is merged. Script: v4's order and lines, Rob's answer in the
  opening and in its own chapter right after the chamber build, every hand-off clip at its v4 time, questions 12 to
  16 from the cold- versus hot-wall study. New cards: Rob's comment, the closest published copy of the cell, the
  preheats that worked against ours, the two tests and the decision rule. The cost cards read `bom/cost.md` at
  9891533 (with the chiller and supports: $303,549 to $475,050).
- **01:00 to 01:20, narration.** Kokoro `af_heart`, split across two processes to use all four cores (scenes 1 to 15
  and 16 to 30; the first was stopped by its exact PID after scene 15 and the two folders merged from the WAVs on
  disk). 113 beats. Four figure lines were reworded so the narrator no longer reads the figure's title
  (`cooling_load`, `hf_coupons`, `hf_window`, `hf_gas`, `cycle_time`), and only those beats were voiced again.
- **01:05 to 01:20, fact check.** A helper checked 13 outside claims against the papers and makers' pages
  (`factcheck.md`). Three lines changed: the transfer-arm study (Li 2016) had no moisture control, so `c_loading`
  now credits the magnetic arm alone, and says "spread" (the paper's standard deviation); Robofurnace's 15 % and its
  group's manual 31 % come from separate studies, so the line says "the same group's manual runs"; de Villoria's
  gas also held helium, and its authors note their tube recipe had years of tuning behind it, which the card and
  the line now say. The robot's crate is credited to Enabled Robotics' unboxing video (child 3's `packaging.md`),
  the one source that shows it. Not in the narration, for the records' owners: Laird Thermal Systems is now Tark
  Thermal Solutions, and the NRC400's 400 W is with Boost Mode on at 20 °C ambient (348 W without); the Gems FS-380
  is a piston flow switch; Momentive recommends 6.8 MPa for fused quartz directly, rather than as a stated safety
  factor on 48 MPa.
