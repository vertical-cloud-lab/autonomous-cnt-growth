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
- **20:40 to 21:05, the zoom clips' flicker.** The first S1 to S3 zoom renders failed v4's `check_flicker.py` (10
  to 12 A-B-A events each). Two causes, both in `render.py`'s labels, not the zoom:
  - each label keeps its side from one frame to the next (`Labeler.prev`), and a clip split across two processes
    gives each process every other frame, so "Uline H-11220 bench, 35 in." and "Balance (task 4 placeholder)"
    swapped sides on alternate frames;
  - with the arm moving, its labels crowd the station's for a frame or two, so a label hops for one frame.

  `label_track()` now places every frame's labels in order before any frame is drawn, then undoes any label change
  that lasts 4 frames (0.27 s) or less. Counted on the label boxes alone (no render): one-frame label hops fall from
  6, 6 and 13 (S1, S2, S3) to 0, 1 and 0; the one left is in S2's fast pan to the room shot at 37.7 s, outside the
  zoom segments. Fast pans between station shots (S1 at 1.9 to 2.7 s, for example) still trip the check; they are
  ping A's camera blends, and the v4 cut did not use them either.
- **20:45 to 21:05, lathe view and vise.** The lathe setups are now a half-section (front half cut away, seen
  square on), with a smaller chuck and the tool's shank shortened. The vise is sized to the piece (unchanged for
  FP-07), so FP-01, FP-02, FP-03 and FP-04 are not lost in a 6 in. vise. A 2x close-up on the first frame after a
  change of view direction (FP-01's first mill frame) is gone with one extra render on such frames.
- **21:00, the machining clips' flicker.** FP-07's full render (908 frames, 36 s) passes `check_frames.py` but not
  `check_flicker.py`: 28 frames with 5 to 8 blocks, all in the face-mill ops (13 and 15 frames) and the outline (2).
  The flagged blocks move along with the cutter, frame by frame. At 70x the 2.5 in. face mill moves about its own
  width per frame, so each patch it passes shows it for exactly one frame. That is motion, but the check can't tell
  it from flicker. The clips now draw a faint copy of the tool where it was one frame before, whenever it has moved
  more than a quarter of its diameter, so each patch fades out over two frames.
- **21:05, kit inserts.** G1 (the MTI furnace in its crate on a pallet) and SF22 and SF28 (the cabinets) pass both
  checks; uploaded together, unlisted: WDysWWhOxXA (0:00 to 0:04.2 the furnace, 0:04.2 to 0:12.6 the cabinets).
- **21:05 to 21:30, more on the zoom clips.** The S1 and S2 re-renders lost their X display partway (an
  intermittent "bad X server connection" when a render process opens its window; a direct test opening each
  display 120 times never failed). The render scripts now retry each part until all its frames exist. Run on
  S3 (complete), the label fix still left A-B-A events in the span v5 uses (51.4 to 60.2 s). These were labels
  sliding with their anchors while the camera zoomed, then dropping out. Labels now fade out over 5 frames as a
  zoom begins and back in as it ends, held still while they fade, and are hidden while the camera is in close
  (`fade_labels`). Test on S3's frames 760 to 880: 0 failing events (2 small ones, at most 2 blocks).
- **21:20, checks per span.** `check_clips.py` also runs `check_flicker.py --from/--to` on each span listed for a
  clip in [`clips.json`](clips.json), the spans the v5 cut uses (v4's own robot segments, which each hold one
  grip or place). The robot kit (0 to 7.0 s and 10.6 to 17.8 s), the kit inserts (0 to 4.2 s) and the preheater
  (0 to 10.4 s) pass.
- **21:25 to 21:40, all text 48 px or more.** The trigger's rule (doumont-figures: titles about 64 px, all other
  text at least 48 px) caught three places where the clips shrank text to fit: the machining clips' caption
  (down to 40 px) and tag (40 to 32 px), and the preheater overlay's tag (40 px) and "to the pump" (44 px). Both
  now draw every text at 48 px. Where a caption or tag is too long, the clip uses a shorter wording given in the
  script (the tool name drops first), never a smaller font. The machining tag names the tool and the
  time-lapse ("SIMULATED: FreeCAD 1.0.2 CAM's G-code, 70x time-lapse"); the voxel and section grids stay in each
  clip's JSON. The preheater's tag is now "heat and flow model with Cantera (CRECK); schematic"; ping J and
  recipe A (1,200 sccm) are in the hand-off. The preheater re-render passes both checks and replaces the first
  upload: S_SbeP9MX_o (o5g_DOdeqBw is superseded). The machining renders restarted at 21:28 with the 48 px text
  and the tool ghost carried across operation changes; the first attempts had neither.
- **21:32, S3 zoom (lab layout).** 952 frames. check_frames passes. The span v5 uses (51.4 to 60.2 s) passes
  check_flicker: 2 small events of at most 2 blocks. Across the whole clip, check_flicker flags 8 events of 5
  to 18 blocks. Four fall in the zoom-in and zoom-out of zooms v5 does not use (21 s, 24 s, 43 s, 47 s); the
  rest are in pans between stations (28 to 38 s). At 21.5 s the camera track
  ([`S3_cad_zoom_track.json`](../../../design/lab-layout/out/cell/clips/S3_cad_zoom_track.json)) is smooth: the
  distance falls 142, 147, 150, 151, 150 and 147 mm per frame, with no reversal. The flagged blocks are on the
  near bench's legs, which move about one 60 px block per frame there. Two similar dark legs about one block
  apart change places between frames 321 and 323, and the A-B-A test reads that as flicker (block differences
  171 and 185 gray levels against 18 between frames 321 and 323). It is fast motion, not a framing jump.
- **21:42 to 21:50, S1 zoom (lab layout).** 643 frames. check_frames passes, and both spans v5 uses pass
  check_flicker (13.7 to 21.4 s and 31.7 to 38.8 s: 2 small events each). The whole clip has 6 failing events, all
  in the fast camera moves between station shots, none in the zooms (13.8 to 19.0 s and 31.8 to 37.0 s). v4's work
  log found the same in its source clips: "ping F's re-renders flicker only during their fast camera moves between
  shots, so v4 cuts steady spans only." Uploaded unlisted: S1 zTOQF2PAaxU, S3 ApkIm6rVs98.
- **21:45, hand-off table from the records.** [`handoff_table.py`](handoff_table.py) writes the clip table in
  [`V5-HANDOFF.md`](V5-HANDOFF.md) from `clips.json` and `checks.json` (`--check` fails if it is stale).
- **21:50, the hot-wall version of the preheater overlay.** Child 1 pushed DEC-340 (option C proposed as the
  baseline, agent-proposed; DEC-301 open) and a still of option C at 20:20 for this overlay, ahead of hour 3.
  [`preheater_hotwall_clip.py`](preheater_hotwall_clip.py) draws option C in the first overlay's style. A transfer
  arm sets the coupon in the growth furnace, which stays hot all day, and the gate closes. The preheater comes up
  and breaks the gas down, as today. A bar chart compares the time the gas spends in the preheater at 750 °C and
  1,200 sccm: 0.88 s today (ping J's JSON) against 4.1 s in option C's 2 in. tube (REQ-302's note on child 1's
  branch). REQ-302 asks for at least 1 s. The clip ends on child 1's CadQuery still, cropped to its view so every
  label stays at 48 px. There is no acetylene number for option C yet: child 1's heat-flow runs on B and C were
  still going.
- **21:55, MuJoCo zoom queued.** v4's `s1_mujoco` beat shows the same hotel grip and tray place as `s1_cad`. The
  lab layout's MuJoCo run (about 4 min in ping F's results) and S1's MuJoCo clip with zooms run after the lab CAD
  zooms, so the plan file is not rewritten under a running render.
- **22:00, S2 zoom (lab layout) and the hot-wall overlay.** S2: 1004 frames; check_frames passes, and all three
  spans v5 uses pass check_flicker (2.0 to 15.0, 50.8 to 61.8 and 62.7 to 66.9 s). Of its 8 failing whole-clip
  events, 4 fall in the zoom-in and zoom-out of the two zooms v5 does not cut: the place in the pod (19.1 and
  22.1 s) and the grip at the indenter (42.3 and 45.7 s), each 5 to 7 blocks. The rest are camera moves between
  shots. Uploaded unlisted: p6gw5QlqUb0. The hot-wall overlay passes both checks on the whole clip (0 A-B-A
  pictures) and is uploaded unlisted: ZB5DSwBeJZI.
- **22:05, machining outputs moved to `fab/machining/`.** Ping E's `fab/out/MANIFEST.json` and
  `fab/img/MANIFEST.json` list every file under those folders, so a new file there fails `check_all`'s manifest
  check. The machining clips' JSON and key frames now go to `fab/machining/out/` and `fab/machining/img/`, with
  their own manifest.
- **22:10, the MuJoCo zoom needs GLFW here.** The first try stopped at "PyOpenGL found no EGL library": this
  runner has no EGL. With `MUJOCO_GL=glfw` on the Xvfb displays one frame rendered in about 3 s, so the S1
  MuJoCo zoom was restarted that way.
- **22:16 to 22:24, FP-07 (the cell stand), and the setup-end hold.** 908 frames, 36.3 s at 70x, rendered in
  48 min. check_frames passed, but the whole clip had 2 failing check_flicker events (5 and 8 blocks) at 11.68
  and 18.68 s: the tool's last retract showed for 1 or 2 frames before the "clamped again" card. The writer now
  holds the last 3 frames of a setup on the picture before the retract (`END_HOLD`), and
  `machining_clips.py --fix-ends <piece>` applies the same hold to a clip rendered before the change, using the
  caption runs in its JSON. FP-07 then passes on the whole clip (3 small events, none failing) and on both spans
  v5 uses: 0 to 11.72 s (setup A, for `rc_stands`) and 11.72 to 18.72 s (setup B, for the first part of
  `cam_post`). Uploaded unlisted: boOaenDjSWg. [`clip_sheet.py`](clip_sheet.py) takes one frame from the middle of
  each caption, so the sheet shows every setup and operation.
- **22:34 to 22:40, FP-01 (the stage post).** 815 frames, 32.6 s at 10x, rendered in 17 min before the writer
  change, so `--fix-ends FP-01` held its 3 setup ends. It passes check_frames and check_flicker on the whole clip
  (4 small events, none failing) and on the two spans listed for the second part of `cam_post`: the lathe facing
  the end (0 to 2.48 s) and the mill drilling (25.04 to 28.5 s), 5.94 s for v4's 5.93 s. Uploaded unlisted:
  OZpruFlTx6w.
- **22:40, child 1's heat-flow results for option C.** Child 1's branch (23e5afb) now has option C in ping J's
  coupled model: acetylene at the catalyst is 456 ppm with the preheater off and 952 ppm at 750 °C (today's cell:
  29 and 576), and the gas spends 4.2 s in the preheater. RISK-349 (new): at 850 and 950 °C that time over-cracks
  the feed (23 % and 5 % ethylene left of 58 %, 3.6 % and 11 % benzene), so option C's useful preheat is off to
  750 °C. The hot-wall overlay now adds the acetylene chart after the residence chart, and its caption gives the
  limit. The residence for option C is now the model's 4.2 s (REQ-302's note gives 4.1 s from the heated volume),
  so both charts come from one model. Re-rendered (21.5 s), both checks pass on the whole clip, uploaded unlisted:
  gmJlwYDGlGQ (replaces ZB5DSwBeJZI).
- **22:44 to 22:52, S1 MuJoCo zoom (lab layout).** The lab layout's MuJoCo run passed (S1's carrier slips 0.386 mm,
  as in ping F's run), and the clip rendered through GLFW. 643 frames; check_frames passes, and both spans v5 uses
  (13.7 to 21.4 s and 31.7 to 38.0 s) pass check_flicker. Its 5 failing whole-clip events (2.0, 4.1, 9.4, 22.9 and
  29.3 s) are the camera moves between shots, as in the CAD clip. Uploaded unlisted: KGzggkm5WYY.
- **22:58 to 23:02, FP-26 (the purge spacer).** 2196 frames, 87.8 s at 660x, rendered in 90 min, then
  `--fix-ends FP-26` (5 setup ends). check_frames passes. Both spans for `cam_spacer` pass check_flicker: the lathe
  on the 5-1/4 in. bar (0 to 4.96 s) and the mill outline around the port boss (30.0 to 37.0 s). The whole clip
  has one failing event, at 23.0 s in setup A2's roughing (5 blocks, the threshold), outside the spans: at 660x the
  roughing passes go back and forth faster than the frame rate. Uploaded unlisted: at4CcjQcM9U. While FP-26
  finished, FP-02 (not in v4) was paused for 25 min to give it the CPU.
- **22:56, ping A's own-layout S1 zoom.** 686 frames; both zoom spans (16.4 to 21.7 s and 35.5 to 40.9 s) pass
  check_flicker; the 5 failing whole-clip events are the camera moves between shots. Uploaded unlisted:
  ZMrYm-LUOiU, release asset `pingA_S1_cad_zoom.mp4`.
- **23:04 to 23:19, ping A's own-layout S3 and S2 zooms.** S3 (992 frames): the place at 20.3 s and the grip at
  45.5 s pass check_flicker; the grip at 8.6 s and the place at 56.2 s fail on fast motion in the zoom-in and
  zoom-out (8, 8 and 5 blocks). S2 (1030 frames): its second half failed three times on display :197 with "bad X
  server connection", so it was re-rendered on :195 and the clip encoded again from all 1030 frames. Its two grips
  (5.8 and 41.9 s) pass; its two places (17.3 and 55.7 s) fail the same way (8 to 12 blocks). `clips.json` lists
  only the zooms that pass. Uploaded unlisted: S3 HnM4OtwebHA, S2 5pgoudNq1T8 (release assets `pingA_S3_cad_zoom.mp4`
  and `pingA_S2_cad_zoom.mp4`).
- **23:05, FP-04 not rendered.** FP-04 is the mirror half of FP-03 (the stem clamp's -x half), so its clip would
  show the same cuts; the job chain was stopped before it started, to leave the CPU for the checks.
- **23:29 to 23:33, FP-03 and FP-02.** FP-03 (the stem clamp's +x half; 1051 frames, 42.0 s at 80x) passes
  check_frames, and check_flicker everywhere except three stretches of setup A's outline (4.2, 7.4 and 10.5 s; 9, 9
  and 8 blocks). The frames there show the end mill on alternate sides of the part in turn: at 80x it goes around
  the small outline in about two frames, so it seems to hop (temporal aliasing). `clips.json` lists 0 to 4.2 s and
  11.8 to 42.04 s, which pass. Uploaded unlisted: m3z8Qmh1oDo. FP-02 (the stage plate; 920 frames at 20x) passed
  both checks with no A-B-A picture at all, but its title said "from 6 x 6 in. 304 bar": `stock_words` kept only
  the last two of the sheet's three dimensions and called every stock a bar. It now names a sheet or plate by its
  thickness ("0.120 in. 304 sheet"; ping E's other pieces keep their titles), and FP-02 is rendering again.
- **23:34 to 23:53, FP-02 again.** With the title fix, FP-02 reads "from 0.120 in. 304 sheet". 920 frames, 36.8 s at
  20x; check_frames passes and check_flicker finds no A-B-A picture at all. Uploaded unlisted: yLlblYHDZOc (the first
  render, with the wrong title, was never uploaded). Its first try lost the X display at start and the job retried.
- **23:55, release assets.** 16 MP4s on `v5-handoff-clips-2026-12-15`; each local file's sha256 matches GitHub's
  digest for the uploaded asset. The table is in [`V5-HANDOFF.md`](V5-HANDOFF.md), "Release assets".
- **check_all.py.** A full run on a clean checkout of 809b7f7 (CAD checks included) started at 22:58. Under this
  load its first CAD model check (growth) alone ran past 40 minutes. A run without the CAD checks on the working tree
  (23:32): everything passes except three manifests that were already stale on `claude/video-v3`
  (`design/integrated/out`, `operations/out`, `proposal/strategy/out`: their sources changed there after the outputs
  were made; this branch changes none of those sources).
- **00:45, hand-over.** Everything above is committed; the hand-off is [`V5-HANDOFF.md`](V5-HANDOFF.md). Every clip is
  on the lab channel as unlisted (never with a notification) and on the pre-release `v5-handoff-clips-2026-12-15`
  (16 MP4s, sha256 listed). `fab/machining/` has its own provenance manifest. Jobs left on the runner at hand-over:
  only the full `check_all.py` run (CAD checks) on a clean checkout of 809b7f7, which finished at 00:47 (next entry).
- **00:47, the full check_all.py.** On a clean checkout of 809b7f7, with the cached vendor CAD present (as for any
  check), it took 1 h 48 min under this load. All six CAD model checks pass (growth, in-situ, mechanical,
  robotics, safety, substrate), as do the in-situ assembly replay and the interface checks (6 pass, 8 open, 0
  unexpected). It exits 1 on two kinds of finding, none in a file this branch changes:
  - the growth assembly replay fails at step 3: `daq_screws` inserted along -z hit the DAQ (216.9 mm^3, 30 mm
    before seating), and so does the 2.5 mm hex key at both screw positions (`design/growth/build/steps.json`);
  - the three manifests already stale on `claude/video-v3`.

  The non-CAD run on the final tree (41d1e78) gives the same three manifests and passes the new `fab/machining`
  manifest.
