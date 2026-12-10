# KLA Nano Indenter G200X (BOM M90): reconstruction

The commercial at-line nanoindenter, the fallback if the custom tester isn't built. It is configured
with the XP head, the High Load option (10 N) and CSM, the only configuration that meets M90's
"1 mm or more travel, 0.1 mN to 10 N, CSM" (`part.yaml`, `why_this_model`). KLA publishes no CAD, so
this model was rebuilt from KLA's renders with a fitted camera. Every dimension's source and
confidence is in `part.yaml`.

![G200X reconstruction, lid open](render.png)

| File | What it is |
|---|---|
| `build.py` | CadQuery model. `build(source)` is the library interface (`libcad.part("kla/G200X")`); `build_parts(config)` gives the named parts for `closed`, `open` and `load`; `datums()` / `DATUMS`; `check()` |
| `part.yaml` | sources (sha256, video timestamps), key dimensions with confidence, features, conflicts, utilities, robot loading, datums, fidelity numbers, video |
| `render*.png` | renders (not photos) of the committed model |
| `vendor-questions.md` | draft questions to add to the existing KLA draft in `outreach/vendors/` (not sent) |

```bash
python build.py --check                      # 13 checks; exits 1 on any failure
python build.py --render out.png --config load --view inside
python build.py --step g200x_closed.step --config closed
python build.py --turntable /tmp/g200x.mp4   # 30 s, about 2.5 min on the runner
```

Units are mm. The frame's origin is on the floor at the center of the lower cabinet's front face, with
+x to the operator's right, +y into the cabinet and +z up.

**How faithful it is.** Rendered from the camera fitted to KLA's brochure render, the model's
silhouette overlaps KLA's with an IoU of 0.962: 0.985 for the lower cabinet, 0.974 for the upper
enclosure and 0.926 for the open lid. The cabinet width is the only documented dimension (32 in, from
the G200 site guide). Everything else is photogrammetry, accurate to 1 to 4 % on the cabinet and
enclosure. The stage, tray and head come from video frames and have low confidence.

**For the robot.** With the lid up, the front of the enclosure is open across its whole inner width.
The tray, however, sits 22 mm under the head at the test position, so a robot can't place samples
top-down. It has to slide the tray in along +y at the stage's front travel limit (datums
`loading_path` and `tray_load_position`). The lid, the tray lock and the thumb screws are all manual,
and KLA publishes no API (RISK-516).

Turntable (unlisted): https://www.youtube.com/watch?v=94gC0-G-V4o
