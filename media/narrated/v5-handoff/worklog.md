# Work log: v5 hand-off, video and animation fixes (issue 84, child 3)

Run started 19:38 UTC on 2026-12-15 (job 49629558464), from the super-Claude workflow's ping 3 on issue 84. Worktree
`/home/runner/work/wt-video` on the local branch `v4-video-fixes-local`, from `origin/claude/video-v3` at 81bb6a0,
pushed as `claude/v4-video-fixes`.

## 2026-12-15

- **19:38 to 19:45, reading.** The Edison synthesis on cold and hot walls (81bb6a0: option C as the baseline,
  option B as the challenger), the v4 README, script, clips and work log. Where Sterling's notes land in v4, from
  `out/final/timeline.json`: 0:53 is `kit_robot` (0:52.2 to 1:03.8, ping G's kit cut at 314.1 to 319.6 s and a
  held summary board); 1:33 is `rc_stands` (1:27.2 to 1:39.4, ping B's chamber build); 2:21.9 to 2:28.6 is
  `rc_furnace` (the tube furnace "sits on shims"); 3:07 is `cam_spacer` (3:05.0 to 3:17.0); 4:59 is `s1_cad`
  (4:47.2 to 5:03.7), and the other trips are `s2_tray`, `s2_seat` and `s3_cad` (5:14.9 to 5:35.3).
- **19:45 to 20:00, set-up.** Python 3.12 venv with CadQuery 2.8, PyVista 0.49, MuJoCo, ffmpeg and xvfb. First push
  (11fbb0e) and PR 85 against `claude/video-v3`. A helper looked up how each large item ships, from the makers'
  public pages only (no sign-ins, no forms, no one contacted); its findings are in [`packaging.md`](packaging.md).
- **20:00 to 20:20, crates.** `shipping.py` (named so it does not shadow the PyPI `packaging` module that PyVista
  imports) holds what each large line ships in. The MC250 ships as one robot in Enabled Robotics' collar crate on a
  EUR pallet, so the kit now assembles it (ER-FLEX on the MiR250, the UR12e in the robot model's stow pose) and
  lifts the lid and then each collar. The summary table shows it assembled too. Depth peeling is on for the
  translucent covers (v4 held the robot kit's summary board as a still because it flickered).
- **20:00 to 20:20, machining.** `fab/machining_clips.py` cuts ping E's posted G-code into a voxel model of the
  stock, setup by setup, with the piece turned over between setups and a clock of machine time; a 6 in. vise now
  holds the stock below the cuts. Mill setups only: FP-01 and FP-26 start on the lathe, which it does not simulate.
- **20:00 to 20:20, preheater.** `preheater_clip.py` (10.4 s) reads ping J's results: acetylene at the catalyst
  29.4 ppm with the furnace off, 576.1 ppm with the gas leaving the tube at 750 °C, coupon center 778.5 °C. Both v4
  checks pass (`check_clips.py`). Uploaded unlisted: o5g_DOdeqBw.
- **20:15, zoom.** `render.py clip --zoom` adds a zoom at each grip and place, along the base shot's own line of
  sight. The lab plan was rebuilt with `run.py --no-mujoco --no-exact --out /tmp/lab_run` (plan only; the committed
  results are untouched). S1 has one grip (frames 242 to 250, the hotel) and one place (512 to 520, the growth tray).
