# KLA Nano Indenter G200X (BOM M90): reconstruction

The commercial at-line nanoindenter, the fallback if the custom tester isn't built. It is configured
with the XP head, the High Load option (10 N) and CSM, the only configuration that meets M90's
"1 mm or more travel, 0.1 mN to 10 N, CSM" (`part.yaml`, `why_this_model`). KLA publishes no CAD. The
model is rebuilt by one joint fit over KLA's renders, real footage in KLA's video (structure from motion)
and a facility photo. Every dimension's source, value and uncertainty is in `part.yaml`. The method is in
[`RECONSTRUCTION.md`](RECONSTRUCTION.md) and the scripts are in [`fit/`](fit/README.md).

![G200X reconstruction, lid open](render.png)

| File | What it is |
|---|---|
| `build.py` | CadQuery model. `build(source)` is the library interface (`libcad.part("kla/G200X")`); `build_parts(config)` gives the named parts for `closed`, `open` and `load`; `datums()` / `DATUMS`; `check()` |
| `part.yaml` | sources (sha256, video timestamps), fitted dimensions with uncertainty, intrinsics, features, conflicts, utilities, robot loading, datums, IoU and error per view, video |
| `RECONSTRUCTION.md` | method, results, what the evidence pins down and what is still guessed, hand-offs |
| `fit/` | joint fit, SfM, edge-line refinement, fit table, validation and cross-checks ([`fit/README.md`](fit/README.md)) |
| `render*.png` | renders (not photos) of the committed model; `render_kla_camera.png` is our model through the camera fitted to KLA's open render |
| `vendor-questions.md` | draft questions to add to the existing KLA draft in `outreach/vendors/` (not sent) |

```bash
python build.py --check                      # 14 checks; exits 1 on any failure
python build.py --render out.png --config load --view inside
python build.py --step g200x_closed.step --config closed
python build.py --turntable /tmp/g200x.mp4   # 30 s, about 5.5 min on the runner
```

Units are mm. The frame's origin is on the floor at the center of the lower cabinet's front face, with
+x to the operator's right, +y into the cabinet and +z up.

**How faithful it is.** Through the fitted cameras, the model's silhouette has these IoUs:

- 0.980 against KLA's open render, and 0.992 over the open lid alone.
- 0.968 against the closed render.
- 0.939 against NSYSU's photo.
- 0.92 to 0.96 against the video frames, with the operator left out.

The reprojection errors are 1.3 to 3.4 px rms. The width (32 in, from the G200 site guide) is the scale,
and the Minus K isolator's catalog width confirms it to 0.71 %. In that scale, these are all within 1 %:

- the heights and the hinge axis;
- the isolator's position and width;
- the robot-loading opening between the fixed walls, 677.2 ± 2.3 mm (walls 67.9 ± 1.1 mm thick, their
  outer face 10.1 mm inside the cabinet's side).

The isolator's height is 105.3 ± 1.8 mm (1.7 %) and the window's width 335.7 ± 3.7 mm (1.1 %). With the
scale's own 0.71 % added, all of these still meet their targets. The depth does not meet 1 %:
886 ± 16 mm (1.8 %), because KLA's renders disagree, and the footprint is a vendor question. The stage,
tray and head come from video close-ups and have low confidence.

**For the robot.** With the lid up, the front of the enclosure is open across its whole inner width.
The tray, however, sits 22 mm under the head at the test position, so a robot can't place samples
top-down. It has to slide the tray in along +y at the stage's front travel limit (datums
`loading_path` and `tray_load_position`). The lid, the tray lock and the thumb screws are all manual,
and KLA publishes no API (RISK-516).

Turntable (unlisted): https://www.youtube.com/watch?v=yiVjjMAfZ4Q (the stage 6d model; the later stages moved no edge by more
than 3.4 mm; the stage 6a clip _93d5PPuw9A is superseded)
