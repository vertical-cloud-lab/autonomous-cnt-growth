# v5 hand-off: video and animation fixes from Sterling's notes on v4

For the v5 re-cut of the narrated status video. v4 is [Z0ajEvhfwhA](https://www.youtube.com/watch?v=Z0ajEvhfwhA)
(script and tools in [`../2026-12-13-v4/`](../2026-12-13-v4/)). This folder holds the clips that issue 84's child 3
(branch `claude/v4-video-fixes`) made for Sterling's notes at 0:53, 1:33 and 4:59, and the preheater overlay for
2:22. Child 1 (`claude/hot-vs-cold-wall`) and child 2 (`claude/v4-mechanical-fixes`) hand over their own clips in
their own folders.

## The clips, and what each replaces

Every clip is uploaded unlisted and attached to the release `v5-handoff-clips-2026-12-15` under the file name given.
The repo commits contact sheets and key frames, not MP4s.

Cut only the spans listed:
- Each span was checked on its own with v4's [`check_flicker.py`](../2026-12-13-v4/check_flicker.py).
- The machining spans start where a caption changes, and every caption inside them stays on screen at least
  2.48 s, so a cut never flashes a caption (the v4 glitch at 3:07).
- Rows marked "not in v4" are clips no v4 beat uses (ping A's own cell layout, chamber parts v4 does not show), for
  a v5 that adds them.

[`clips.json`](clips.json) has the same entries in v4's `clips.json` form, with a sentence on what each clip shows.
[`checks.json`](checks.json) has the full check results.

<!-- clip table: start (handoff_table.py) -->
| v4 time | Replaces (v4 beat) | New clip (release asset) | YouTube, unlisted | Spans to cut (s) | Checks |
|---|---|---|---|---|---|
| 0:52.23 to 1:03.75 | `kit_robot` | kit_robot_crate: [`robotics-robot.mp4`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/download/v5-handoff-clips-2026-12-15/robotics-robot.mp4) | [RLeaGVdaUSM](https://www.youtube.com/watch?v=RLeaGVdaUSM) | 0 to 7, 10.6 to 17.8 | **PASS**: frames OK; each span passes check_flicker; whole clip passes |
| about 0:36.7 to 0:41.2 | `kit_growth` (its first span, `kit_full` 55.5 to 60.0: the MTI quartz tube's carton) | kit_inserts: [`kit-inserts.mp4`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/download/v5-handoff-clips-2026-12-15/kit-inserts.mp4) | [WDysWWhOxXA](https://www.youtube.com/watch?v=WDysWWhOxXA) | 0 to 4.2 | **PASS**: frames OK; each span passes check_flicker; whole clip passes |
| 2:21.89 to 2:28.56 | `rc_furnace` (follows it, or plays over it) | preheater: [`preheater.mp4`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/download/v5-handoff-clips-2026-12-15/preheater.mp4) | [S_SbeP9MX_o](https://www.youtube.com/watch?v=S_SbeP9MX_o) | 0 to 10.4 | **PASS**: frames OK; each span passes check_flicker; whole clip passes |
| 2:21.89 to 2:28.56 | `rc_furnace` (the hot-wall version: use it where v5 presents option C, DEC-340, as the baseline) | preheater_hotwall: [`preheater_hotwall.mp4`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/download/v5-handoff-clips-2026-12-15/preheater_hotwall.mp4) | [gmJlwYDGlGQ](https://www.youtube.com/watch?v=gmJlwYDGlGQ) | 0 to 21.52 | **PASS**: frames OK; each span passes check_flicker; whole clip passes |
| 4:47.24 to 5:03.69 | `s1_cad` (`lab_S1_cad`, same spans) | S1_cad_zoom: [`S1_cad_zoom.mp4`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/download/v5-handoff-clips-2026-12-15/S1_cad_zoom.mp4) | [zTOQF2PAaxU](https://www.youtube.com/watch?v=zTOQF2PAaxU) | 13.7 to 21.4, 31.7 to 38.8 | **PASS**: frames OK; each span passes check_flicker; whole clip: 6 failing events, all outside the spans |
| 5:03.69 to 5:14.91 | `s1_mujoco` (`lab_S1_mujoco`, same spans) | S1_mujoco_zoom: [`S1_mujoco_zoom.mp4`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/download/v5-handoff-clips-2026-12-15/S1_mujoco_zoom.mp4) | [KGzggkm5WYY](https://www.youtube.com/watch?v=KGzggkm5WYY) | 13.7 to 21.4, 31.7 to 38 | **PASS**: frames OK; each span passes check_flicker; whole clip: 5 failing events, all outside the spans |
| 5:14.91 to 5:30.19 | `s2_tray` and `s2_seat` (`lab_S2_cad`, same spans) | S2_cad_zoom: [`S2_cad_zoom.mp4`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/download/v5-handoff-clips-2026-12-15/S2_cad_zoom.mp4) | [p6gw5QlqUb0](https://www.youtube.com/watch?v=p6gw5QlqUb0) | 2 to 15, 50.8 to 61.8, 62.7 to 66.9 | **PASS**: frames OK; each span passes check_flicker; whole clip: 8 failing events, all outside the spans |
| 5:30.19 to 5:35.26 | `s3_cad` (`lab_S3_cad`, same span) | S3_cad_zoom: [`S3_cad_zoom.mp4`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/download/v5-handoff-clips-2026-12-15/S3_cad_zoom.mp4) | [ApkIm6rVs98](https://www.youtube.com/watch?v=ApkIm6rVs98) | 51.4 to 60.2 | **PASS**: frames OK; each span passes check_flicker; whole clip: 8 failing events, all outside the spans |
| 1:27.22 to 1:39.40 | `rc_stands` (reaction-chamber build clip 3.62 to 15.80) | rc_stands_FP-07: [`FP-07.mp4`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/download/v5-handoff-clips-2026-12-15/FP-07.mp4) | [boOaenDjSWg](https://www.youtube.com/watch?v=boOaenDjSWg) | 0 to 11.72 | **PASS**: frames OK; each span passes check_flicker; whole clip passes |
| 2:51.15 to 2:59.10 | `cam_post`, its first part (`cam_FP-07` 0 to 7.95) | cam_post_FP-07: [`FP-07.mp4`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/download/v5-handoff-clips-2026-12-15/FP-07.mp4) | [boOaenDjSWg](https://www.youtube.com/watch?v=boOaenDjSWg) | 11.72 to 18.72 | **PASS**: frames OK; each span passes check_flicker; whole clip passes |
| 2:59.10 to 3:05.03 | `cam_post`, its second part (`cam_FP-01` 0 to 5.95) | cam_post_FP-01: [`FP-01.mp4`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/download/v5-handoff-clips-2026-12-15/FP-01.mp4) | [OZpruFlTx6w](https://www.youtube.com/watch?v=OZpruFlTx6w) | 0 to 2.48, 25.04 to 28.5 | **PASS**: frames OK; each span passes check_flicker; whole clip passes |
| 3:05.03 to 3:17.03 | `cam_spacer` (`cam_FP-26`, where v4's 0.1 s caption flashed at 3:07) | cam_spacer_FP-26: [`FP-26.mp4`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/download/v5-handoff-clips-2026-12-15/FP-26.mp4) | [at4CcjQcM9U](https://www.youtube.com/watch?v=at4CcjQcM9U) | 0 to 4.96, 30 to 37 | **PASS**: frames OK; each span passes check_flicker; whole clip: 1 failing event, all outside the spans |
| not in v4 | not in v4 (a chamber part v4 does not show): the heater stage plate | machining_FP-02: [`FP-02.mp4`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/download/v5-handoff-clips-2026-12-15/FP-02.mp4) | [yLlblYHDZOc](https://www.youtube.com/watch?v=yLlblYHDZOc) | 0 to 36.8 | **PASS**: frames OK; each span passes check_flicker; whole clip passes |
| not in v4 | not in v4 (v4 cut only the lab layout's clips); ping A's S1 for a v5 that shows ping A's layout | pingA_S1_cad_zoom: [`pingA_S1_cad_zoom.mp4`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/download/v5-handoff-clips-2026-12-15/pingA_S1_cad_zoom.mp4) | [ZMrYm-LUOiU](https://www.youtube.com/watch?v=ZMrYm-LUOiU) | 16.4 to 21.7, 35.5 to 40.9 | **PASS**: frames OK; each span passes check_flicker; whole clip: 5 failing events, all outside the spans |
| not in v4 | not in v4 (v4 cut only the lab layout's clips); ping A's S2 for a v5 that shows ping A's layout | pingA_S2_cad_zoom: [`pingA_S2_cad_zoom.mp4`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/download/v5-handoff-clips-2026-12-15/pingA_S2_cad_zoom.mp4) | [5pgoudNq1T8](https://www.youtube.com/watch?v=5pgoudNq1T8) | 5.7 to 11.1, 41.9 to 47.2 | **PASS**: frames OK; each span passes check_flicker; whole clip: 7 failing events, all outside the spans |
| not in v4 | not in v4 (v4 cut only the lab layout's clips); ping A's S3 for a v5 that shows ping A's layout | pingA_S3_cad_zoom: [`pingA_S3_cad_zoom.mp4`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/download/v5-handoff-clips-2026-12-15/pingA_S3_cad_zoom.mp4) | [HnM4OtwebHA](https://www.youtube.com/watch?v=HnM4OtwebHA) | 20.3 to 25.6, 45.4 to 50.7 | **PASS**: frames OK; each span passes check_flicker; whole clip: 7 failing events, all outside the spans |
| not in v4 | not in v4 (a chamber part v4 does not show): the stem clamp's +x half | machining_FP-03: [`FP-03.mp4`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/download/v5-handoff-clips-2026-12-15/FP-03.mp4) | [m3z8Qmh1oDo](https://www.youtube.com/watch?v=m3z8Qmh1oDo) | 0 to 4.2, 11.8 to 42.04 | **PASS**: frames OK; each span passes check_flicker; whole clip: 3 failing events, all outside the spans |
<!-- clip table: end -->

[`handoff_table.py`](handoff_table.py) writes the table from `clips.json` and `checks.json`; `--check` fails if the
table is stale. To check a clip again, run
`python media/narrated/v5-handoff/check_clips.py <clip.mp4> ...`. It runs v4's `check_frames.py` and
`check_flicker.py` on the whole clip and on each span `clips.json` lists for it.

## 0:53, the parts kit: crates and pallets, as each maker ships

Sterling: "funny to see a MiR 250 coming out of a cardboard box. Would be a crate on a pallet."

Ping G's kit renderer drew every line as a kraft carton. It now draws each large item the way its maker ships it,
from the table in [`media/parts-kit/shipping.py`](../../parts-kit/shipping.py). [`packaging.md`](packaging.md)
quotes each maker's public page, says which packaging is assumed, and lists the pages that refused the runner.

- **MC250 (MiR250 with the ER-FLEX top module and the UR12e):** comes assembled, arm folded, in a crate of stacked
  pallet collars on a EUR pallet. The makers state this: Enabled Robotics' unboxing video, and MiR's own MiR250
  crate. The clip lifts the lid off, then each collar.
- **MTI OTF-1200X-S furnace:** the package size is MTI's; the plywood crate on a pallet is assumed.
- **Labconco XPert Nano enclosure:** a carton on a pallet; Labconco states this.
- **Matheson gas cabinet:** a carton on a pallet; this is assumed.
- **MiR Charge 48V and Agilent IDP-3 pump:** cartons, as in v4; their makers ship them that way.

The robot kit's summary board now plays instead of being held as a still. v4 held it to avoid flicker; depth peeling
in the kit renderer now draws the see-through walls in the right order.

The kit-inserts clip can also replace v4's first `kit_growth` span. There the narration names the MTI furnace, but
the picture shows the quartz tube's carton.

## 1:33, the machining: CAM toolpaths cutting the stock

Sterling: "you should be showing the machining with OpenCAM or similar software, similar to the custom LPBF
machining visualizations."

The clips follow digital-alloy-lab's LPBF chapter: the stock in its fixture for each setup, the cut taken from the
model op by op, and the finished part. [`fab/machining_clips.py`](../../../fab/machining_clips.py) draws them.

- **Milling:** the G-code that ping E's FreeCAD 1.0.2 CAM job posted for each setup is cut on a voxel model of the
  stock, so the stock is removed where the program cuts. The vise and its parallels are drawn to each piece's size.
- **Turning** (FP-26 and FP-01 start on the lathe): [`fab/lathe.py`](../../../fab/lathe.py)'s programs are cut on a
  section of the bar ([`fab/lathe_sim.py`](../../../fab/lathe_sim.py)). The section is revolved and the front half cut
  away so the bore shows.
- **What else is on screen:** a faint copy of the tool where it was one frame before, so a fast tool reads as motion
  rather than flicker; the operation and tool (48 px, the emphasis color); the machine clock; and a SIMULATED tag
  naming the tool chain and the time-lapse.
- **Captions:** each stays on screen for 2.5 s or more: at least 62 frames (2.48 s) at 25 frame/s, counted in
  frames (`check_captions`).
- **Setup ends:** the last 3 frames of each setup hold the picture from before the tool's last retract, so the
  retract cannot show for a frame or two before the next card (FP-07's first render failed `check_flicker.py` on
  that).
- **The 0.1 s caption at 3:07:** v4's `cam_spacer` (from 3:05.03) played ping E's `cam_FP-26` from its start, and a
  caption flashed about 2 s in. v4's README had already fixed one such flash, made by cutting just after a caption
  change. The new FP-26 clip that replaces `cam_FP-26` holds every caption at least 2.48 s. Both of its listed
  spans start at a caption change, and every caption inside them shows for at least 2.48 s, so neither the clip
  nor the cut can flash a caption.
- **Spans:** `cam_spacer` (12.0 s, "would need a five-and-a-quarter-inch bar") gets FP-26's lathe on the 5-1/4 in.
  bar (0 to 4.96 s), then the mill cutting the outline around the port boss (30.0 to 37.0 s), the 2.4 h of milling
  that ping E's [`fab/README.md`](../../../fab/README.md) gives as the reason to buy or simplify the part. The groove
  too narrow for the 3 mm blade is not programmed, so no clip shows it. `cam_post` (13.88 s) gets FP-07's setup B
  (7.0 s) and then FP-01's lathe facing (2.48 s) and mill drilling (3.46 s), for "two lathe operations and one mill
  setup". `rc_stands` (12.18 s) gets FP-07's setup A (11.72 s; hold its last frame 0.46 s).
- **Whole clips:** FP-07 and FP-01 pass `check_flicker.py` from end to end. FP-26 has one failing event outside its
  spans, at 23.0 s in setup A2's roughing: 5 blocks, the threshold. At 660x the lathe's roughing passes go back and
  forth faster than the frame rate. FP-03 fails three times in setup A's outline (4.2, 7.4 and 10.5 s, 8 to 9
  blocks): at 80x the end mill goes around the small outline in about two frames there, so it seems to hop between
  two sides of the part on alternate frames. Its listed spans skip that stretch. A lower time-lapse for that one
  operation, or frames taken at a rate that is not a multiple of the loop time, would fix it.

| Piece | What | Stock | Setups | Machine time | Time-lapse | Clip (unlisted) |
|---|---|---|---|---|---|---|
| FP-07 | cell stand (2 per instrument; v4's `rc_stands` step) | 4 x 4 in. 6061 bar | 3 mill | 19.1 min | 70x | boOaenDjSWg |
| FP-01 | stage post (3) | 1/4 in. 304 rod | 2 lathe, 1 mill | 1.3 min | 10x | OZpruFlTx6w |
| FP-26 | purge spacer, 2.75 in. CF double knife edge (2) | 5-1/4 in. 304L round bar | 2 lathe, 3 mill | 2.9 h | 660x | at4CcjQcM9U |
| FP-03 | stem clamp half, +x (not in v4) | 1/2 x 1 in. 304 bar | 4 mill | 22.4 min | 80x | m3z8Qmh1oDo |
| FP-04 | stem clamp half, -x: FP-03's mirror | 1/2 x 1 in. 304 bar | 4 mill | about 22 min | | not rendered |
| FP-02 | stage plate (not in v4) | 0.120 x 6 x 6 in. 304 sheet | 1 mill | 5.2 min | 20x | yLlblYHDZOc |

Contact sheets, one frame per caption: [`FP-07`](../../../fab/machining/img/FP-07_sheet.jpg),
[`FP-01`](../../../fab/machining/img/FP-01_sheet.jpg), [`FP-26`](../../../fab/machining/img/FP-26_sheet.jpg),
[`FP-03`](../../../fab/machining/img/FP-03_sheet.jpg), [`FP-02`](../../../fab/machining/img/FP-02_sheet.jpg). The JSON beside each (`fab/machining/out/`) lists every
operation, caption and setup end with its time.

## 4:59, robot transfers: zoom in at the grip and the place, then back out

Sterling: "these kinds of pick and place workflows could really use a step where it zooms in and then zooms back out
for the cross module transfer."

Ping A's renderer ([`design/robotics/cell/render.py`](../../../design/robotics/cell/render.py), `clip --zoom`) now
adds a zoom at every grip and every place:
- The camera blends from the station shot toward the gripper in 1.8 s, holds 0.5 s past the event, and blends back
  out in 1.8 s, all on one camera path.
- The path is in each clip's `*_zoom_track.json`, one camera per frame.
- Labels fade out as a zoom begins and come back when it ends.
- A label change that would last 4 frames or less is undone.

Each v4 robot segment holds one grip or one place, so v5 can keep v4's segment times.

`check_flicker.py` flags two things over a whole zoom clip, both outside the spans v5 uses:
- **Fast motion in four zooms v5 does not cut.** These are the zoom-in and zoom-out of S2's place in the pod
  (19.1 and 22.1 s) and grip at the indenter (42.3 and 45.7 s), and of S3's place in the pod and grip from it
  (21.1 to 24.5 s and 43.2 to 46.3 s). Each event covers 5 to 8 blocks.
  - **Cause:** at the zoom's top speed, near objects (the benches' legs) cross about one 60 px block per frame at
    15 fps. Two similar legs change places between frames, and the A-B-A test reads that as flicker. The camera
    track is smooth there (numbers in the [work log](worklog.md), 21:32).
  - **If v5 wants one of these zooms:** check the span first. A slower zoom (`ZOOM_IN_S` and `ZOOM_OUT_S` in
    `render.py`, now 1.8 s) lowers the speed.
- **The fast camera moves between station shots.** v4's source clips have these too. v4's
  [work log](../2026-12-13-v4/worklog.md) says "ping F's re-renders flicker only during their fast camera moves
  between shots, so v4 cuts steady spans only".

The spans v5 uses pass.

**`s1_mujoco`** (5:03.69 to 5:14.91) shows the same grip and place in MuJoCo's physics. `S1_mujoco_zoom.mp4` has the
same zooms at the same times as `S1_cad_zoom.mp4`, from a fresh run of the lab layout's MuJoCo simulation (result
PASS; the carrier slips 0.386 mm in S1, as in ping F's run). Both spans v5 uses pass `check_flicker.py`. Its 5
failing whole-clip events are the camera moves between shots, at the same times as in the CAD clip. This runner
has no EGL, so MuJoCo drew through GLFW on the X display (`MUJOCO_GL=glfw`).

The lab-layout clips (ping F's plan, `CNT_CELL_LAYOUT=lab`) are the ones v4 cut from. Ping A's own cell layout has
the same zooms, for a v5 that shows ping A's layout; no v4 beat uses them. Their release assets carry a `pingA_` prefix,
because the lab layout's clips have the same file names:
- **S1** (`pingA_S1_cad_zoom.mp4`, ZMrYm-LUOiU): both zooms pass `check_flicker.py`.
- **S3** (`pingA_S3_cad_zoom.mp4`, HnM4OtwebHA): the place at 20.3 s and the grip at 45.5 s pass. The grip at 8.6 s
  and the place at 56.2 s fail on fast motion in the zoom-in and zoom-out (8, 8 and 5 blocks), as in the lab
  layout's S2 and S3, so `clips.json` lists only the two that pass.
- **S2** (`pingA_S2_cad_zoom.mp4`, 5pgoudNq1T8): the two grips, at 5.8 s and 41.9 s, pass. The two places, at
  17.3 s and 55.7 s, fail the same way (8 to 12 blocks), so `clips.json` lists only the grips.

In all three layouts' clips, the zooms that fail do so only in their zoom-in and zoom-out, at the dolly's top speed.
A slower zoom (`ZOOM_IN_S` and `ZOOM_OUT_S` in `render.py`) is the fix to try before v5 uses one of them.

## 2:22, the preheater's role

Where the tube furnace first appears (v4 `rc_furnace`, 2:21.89 to 2:28.56), the overlay says what it does:
- The MTI tube furnace heats the gas on its way to the cell, so the gas reaches the catalyst partly broken down, as
  in a hot-wall furnace.
- The coupon has its own heater.
- In ping J's coupled model, acetylene at the catalyst is 29 ppm with the furnace off and 576 ppm at 750 °C. The
  model is BYU recipe A at 1,200 sccm, with Cantera and the CRECK mechanism.
- The coupon is at 779 °C either way.

[`preheater_clip.py`](preheater_clip.py) reads these numbers from ping J's committed results. The clip is a
10.4 s schematic, tagged as one. It can follow the furnace shot or play over it.

**The hot-wall version** ([`preheater_hotwall_clip.py`](preheater_hotwall_clip.py), 21.5 s) is for a v5 that
presents option C as the baseline. Child 1's DEC-340 proposes option C; it is agent-proposed, and DEC-301 stays open
for Rob and Sterling. The clip shows option C in the same style:
- A transfer arm sets the coupon on its quartz sled in a second MTI furnace, which stays at the recipe's 750 °C all
  day. The arm backs out and the inner gate closes.
- Today's MTI furnace still preheats the gas.
- A bar chart gives the time the gas spends in the preheater at 750 °C and 1,200 sccm: 0.88 s in today's 1 in. tube
  against 4.2 s in option C's 2 in. tube. REQ-302 asks for at least 1 s.
- A second chart gives acetylene at the catalyst with the preheater off and at 750 °C: 29 to 576 ppm in today's cell,
  456 to 952 ppm in option C. Option C's growth furnace already heats the gas on its way to the coupon (1.35 s above
  700 °C), so the preheater doubles the acetylene there rather than raising it twentyfold.
- The caption then gives the limit child 1's model found (RISK-349): at 850 °C and above, the 2 in. tube over-cracks
  the feed into tar and soot, so option C's useful preheat is off to 750 °C.
- It ends on child 1's CadQuery still of option C (`c_overview.png` at a1bfdd2). The still is cropped to its view,
  so every label stays at 48 px.

All the option C numbers come from child 1's runs of ping J's coupled model
(`simulation/coupled-cht/options/out/options_summary.csv` on `claude/hot-vs-cold-wall` at 23e5afb); today's cell's come
from ping J's own runs of it. The charts are tagged SIMULATED, the schematic and the still RENDER. The first upload
(ZB5DSwBeJZI, 17 s, residence chart only) was made before child 1's heat-flow results were in; use
`gmJlwYDGlGQ`. Child 1's draft narration for its heat-flow beat says the same: "Above 750 degrees that cracks too
much ethylene, so its preheat stops there."

## Release assets

The pre-release [`v5-handoff-clips-2026-12-15`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/tag/v5-handoff-clips-2026-12-15)
holds every MP4 above. Each file's sha256 was checked against GitHub's digest for the uploaded asset.

| File | `clips.json` entries | YouTube, unlisted | Bytes | sha256 |
|---|---|---|---|---|
| [`FP-01.mp4`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/download/v5-handoff-clips-2026-12-15/FP-01.mp4) | `cam_post_FP-01` | OZpruFlTx6w | 684,220 | `c9bdc269d60ab759793feacbf4507daea6482bfbef3d6267084e0a9b52c7ebda` |
| [`FP-02.mp4`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/download/v5-handoff-clips-2026-12-15/FP-02.mp4) | `machining_FP-02` | yLlblYHDZOc | 651,804 | `6097e47768054296227081cf6512bdc292d72ebcee2a415a19267d8697a16df6` |
| [`FP-03.mp4`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/download/v5-handoff-clips-2026-12-15/FP-03.mp4) | `machining_FP-03` | m3z8Qmh1oDo | 1,220,491 | `beff83d8a9043e56da112c53ca5adacb125263f48094fb3602499c099833c800` |
| [`FP-07.mp4`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/download/v5-handoff-clips-2026-12-15/FP-07.mp4) | `rc_stands_FP-07`, `cam_post_FP-07` | boOaenDjSWg | 1,351,602 | `55659fd056f9b67856ee9b4e235f8724109bb555e26d6bc7d45d135099273a7c` |
| [`FP-26.mp4`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/download/v5-handoff-clips-2026-12-15/FP-26.mp4) | `cam_spacer_FP-26` | at4CcjQcM9U | 2,349,258 | `6aa0afe94e9c7be7ae8650ece3aa936e7d7a62e669dd21d362a327d3aa88fab8` |
| [`kit-inserts.mp4`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/download/v5-handoff-clips-2026-12-15/kit-inserts.mp4) | `kit_inserts` | WDysWWhOxXA | 684,895 | `740f3629ab35176dc1a63e144d78b2e887fcd68bdeba16b5deba01247ceb892f` |
| [`pingA_S1_cad_zoom.mp4`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/download/v5-handoff-clips-2026-12-15/pingA_S1_cad_zoom.mp4) | `pingA_S1_cad_zoom` | ZMrYm-LUOiU | 7,428,070 | `de6de605b1e5a529f94be900d59cd7c379e7a7f395ac19d3464f39e66a2cddeb` |
| [`pingA_S2_cad_zoom.mp4`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/download/v5-handoff-clips-2026-12-15/pingA_S2_cad_zoom.mp4) | `pingA_S2_cad_zoom` | 5pgoudNq1T8 | 10,046,020 | `a359c4294c5ccc802bf722639e1a4eeb4fd1e350487eac18137b635129f3e3bf` |
| [`pingA_S3_cad_zoom.mp4`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/download/v5-handoff-clips-2026-12-15/pingA_S3_cad_zoom.mp4) | `pingA_S3_cad_zoom` | HnM4OtwebHA | 9,919,958 | `6cfcded241e1f4ed9717882d4aecb50d0af5a953557820e97676679f232a2d88` |
| [`preheater.mp4`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/download/v5-handoff-clips-2026-12-15/preheater.mp4) | `preheater` | S_SbeP9MX_o | 478,062 | `fe6270bd3a954280892a3ed919dca0fc0e2d145aad4713a9617feb16752d89c4` |
| [`preheater_hotwall.mp4`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/download/v5-handoff-clips-2026-12-15/preheater_hotwall.mp4) | `preheater_hotwall` | gmJlwYDGlGQ | 1,327,221 | `0b745c3b529691610a5b5e09252b362b3d7ad3cd22a71e2fb4e5962af5c98c70` |
| [`robotics-robot.mp4`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/download/v5-handoff-clips-2026-12-15/robotics-robot.mp4) | `kit_robot_crate` | RLeaGVdaUSM | 1,326,595 | `4666e713aea7dd7e282c33d10fc2ea42ba872f54096db74bd97490b8d5fe6644` |
| [`S1_cad_zoom.mp4`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/download/v5-handoff-clips-2026-12-15/S1_cad_zoom.mp4) | `S1_cad_zoom` | zTOQF2PAaxU | 8,273,988 | `d41d9a81bec9b6eee6828b23c5886cec960820beb076b491565f865cea539545` |
| [`S1_mujoco_zoom.mp4`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/download/v5-handoff-clips-2026-12-15/S1_mujoco_zoom.mp4) | `S1_mujoco_zoom` | KGzggkm5WYY | 9,960,030 | `cfff0b19a4202977bbec679935cba64735f5aac9e88229bdbdac6826cab75a8e` |
| [`S2_cad_zoom.mp4`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/download/v5-handoff-clips-2026-12-15/S2_cad_zoom.mp4) | `S2_cad_zoom` | p6gw5QlqUb0 | 12,171,075 | `6f3182da01df817533b124b456b675a0ad9bd833a01a4c6ca73931d682e7abe8` |
| [`S3_cad_zoom.mp4`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/download/v5-handoff-clips-2026-12-15/S3_cad_zoom.mp4) | `S3_cad_zoom` | ApkIm6rVs98 | 10,441,672 | `0fa268f21c4136ba44324184bb32e910de50dbb6b8ab487943899812a41783a7` |

## Not done

- **MuJoCo zooms for S2 and S3:** v4 uses only `s1_mujoco` (5:03.69 to 5:14.91), which `S1_mujoco_zoom.mp4` replaces.
  S2's and S3's MuJoCo clips were not re-rendered with zooms.
- **Eight zooms that fail on fast motion:** the lab layout's S2 (pod place, indenter grip) and S3 (pod place and
  grip), and ping A's S2 (both places) and S3 (first grip, last place). No v4 beat uses them, and `clips.json` does
  not list them. A slower zoom (`ZOOM_IN_S`, `ZOOM_OUT_S`) is the fix to try before v5 uses one.
- **Machining:** FP-04 (FP-03's mirror half) was not rendered. FP-03's first outline aliases at 80x (4.2 to 11.8 s,
  not listed). The groove on FP-26 that is too narrow for the 3 mm blade is not programmed, so no clip shows it.
- **Option C's build:** if Rob and Sterling settle DEC-301 on option C, scene 4's cell build (1:27 to 2:51) needs a
  build animation of option C. Child 1's hand-off notes this; no clip here covers it.

## Re-making a clip

| Clip | Command (from the repo root) |
|---|---|
| Kit | ping G's `media/parts-kit/kit_render.py` (see its README); the packaging comes from `media/parts-kit/shipping.py` |
| Machining | `CNT_FAB_SCRATCH=/tmp/cnt-fab python fab/machining_clips.py FP-07`: MP4 to the scratch folder, JSON to `fab/machining/out/`, key frame to `fab/machining/img/`. Then `python media/narrated/v5-handoff/clip_sheet.py fab/machining/out/FP-07.json fab/machining/img/FP-07_sheet.jpg` and `manifest.py write fab/machining` (the manifest records the command). A clip rendered before the setup-end hold: `python fab/machining_clips.py --fix-ends FP-07` |
| Zoom | `CNT_CELL_LAYOUT=lab CNT_VENDOR_CAD=off python design/robotics/cell/render.py clip --kind cad --seq S1 --zoom`, then `encode --clip S1_cad_zoom` and `sheet --clip S1_cad_zoom` (drop `CNT_CELL_LAYOUT` for ping A's layout). For MuJoCo, first `CNT_CELL_LAYOUT=lab CNT_VENDOR_CAD=off python design/robotics/cell/run.py --no-exact --out /tmp/lab_mj_run` (it writes the simulation record under `design/robotics/cell/build/lab/`), then `clip --kind mujoco --seq S1 --zoom` with `MUJOCO_GL=glfw` (or `egl` where it exists) |
| Preheater | `python media/narrated/v5-handoff/preheater_clip.py`; the hot-wall version `preheater_hotwall_clip.py` (reads child 1's still from commit a1bfdd2, so fetch `claude/hot-vs-cold-wall` first; its option C numbers are written into the script, with their source at 23e5afb) |

The kit, machining and zoom clips need Python 3.12 with CadQuery and PyVista, and an X display (`xvfb-run`); see the
cad-and-visualization skill. The preheater clips need only Pillow and ffmpeg.
