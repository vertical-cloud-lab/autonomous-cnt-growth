# KLA Nano Indenter G200X reconstruction (Reconstruction 3 of 10, BOM M90)

The commercial nanoindenter is the fallback for the custom tester. KLA publishes no CAD, so the model is
rebuilt from three kinds of image: KLA's product renders, real footage of a G200X in KLA's own video, and a
facility photo from NSYSU. A single fit covers all of them. Sources, every fitted number and its uncertainty,
the intrinsics and the per-view checks are in [`part.yaml`](part.yaml). The scripts and their outputs are in
[`fit/`](fit/README.md).

## Method

1. **Views.** Four sources were used:
   - **S1:** KLA's open-lid render (brochure image 15, 3000 × 2400).
   - **S2c:** KLA's closed render (620 × 450).
   - **N1:** NSYSU's photo of an installed G200X (653 × 511).
   - **V1:** five frames of KLA's video [bgJf_GvulJA](https://www.youtube.com/watch?v=bgJf_GvulJA) at
     3:07.5 to 3:10.5, a slider shot of the closed instrument from the front right (1920 × 1080, fetched
     through the lab Pi).

   Frames and photos stay in `/tmp`.
2. **Structure from motion.** pycolmap (SIFT features, sequential matching, one SIMPLE_RADIAL camera) was
   run on 75 frames of the slider shot. It gave 3126 points at 0.74 px, f = 2104 px and k1 = −0.094. The
   lid-up shot (0:57.5) and a second closed shot gave too little parallax to reconstruct.
3. **Joint fit** (`fit_views.py`):
   - **Model:** 28 parameters (`model_points.py`): cabinet depth and heights, the lid's six-vertex side
     profile, hinge offset, the fixed wall's split edge and thickness, tile border, window, door latch, and
     the isolator's width, height and position.
   - **Cameras:**
     - S1, S2c and N1 each get their own pinhole. S1 also fits its principal point and the lid angle; N1
       fits its principal point and k1.
     - The five frames share the SfM camera and relative poses, plus one similarity for the clip and a 3 %
       focal prior.
   - **Observations:** 74 points and 79 edge lines (LSD segments, polygon edges and edge-refined lines).
     Three of the lines are the fixed walls' top faces in S1, where they stand against the dark interior
     or the background. They give the wall thickness.
   - **Fixed enclosure inset.** The enclosure's outer face (walls, purple tiles and rear corner) sits
     `w_in` inside the cabinet's side. In S1 the enclosure's rear-right edge steps in where it meets the
     cabinet's top.
   - **Result:** reduced chi-square 1.19 on 249 degrees of freedom. With the tiles and corner on the
     cabinet's plane instead, it is 1.44, with S1 at 4.3 px rms instead of 2.9.
   - **Scale and datum:** W = 813 mm is the only scale. The 44 mm plinth anchors z. The isolator's catalog
     width checks the scale to 0.74 %. That uncertainty is common to every length, so the fit table gives
     each dimension with and without it.
4. **Uncertainty.** The statistical part comes from the Jacobian. The systematic part is half the largest
   change among leave-one-view-out refits and a free-aspect refit of S1 (`jackknife.py`). A departure
   within the scatter expected from dropping the view, √(σ_refit² − σ_full²), counts as statistical, not
   systematic. `dimensions.py` carries both through to every reported dimension.
5. **Frame.** The gantry frame was back-projected from S1 through the five fitted cameras onto the
   isolator's top plane and the frame's front cylinder (`measure_frame.py`). This gives an arc front of
   radius 515 mm, a 598 mm base, and an arch 561 mm wide and 256 mm tall. Their errors include the
   platform plane's height and the change in S1's camera when the model gained the enclosure's inset
   (4.8 mm on the radius).
6. **CAD and validation.** `build.py` takes the fitted values. `validate_views.py` projects its triangles
   through every fitted camera and compares silhouettes with a threshold mask (S1) or SAM 2.1 masks. In
   the video frames the operator is masked with a box prompt and left out.

## Results

| View | IoU | Outline, model to reference (median) | Reprojection rms / max | Edge lines rms | Intrinsics |
|---|---|---|---|---|---|
| S1, KLA open render | 0.981 (open lid alone 0.992) | 2.0 px | 2.89 / 6.6 px | 1.02 px | f 8059 ± 183, c (1607, 1200) |
| S2c, KLA closed render | 0.968 | 1.0 px | 1.69 / 3.1 px | 1.06 px | f 1601 ± 85 |
| N1, NSYSU photo | 0.940 | 2.0 px | 1.55 / 2.7 px | (points only) | f 351 ± 16, c (302, 233), k1 −0.040 |
| V1, video frames 4688 to 4762 | 0.923 to 0.959 | 34 to 39 px | 1.32 to 3.44 / 4.9 px | 4.5 to 5.8 px | f 2122 ± 23 (SfM 2104), k1 −0.094 |

S1's largest point errors are the fixed wall's tile corners FaR and F3R (6.6 and 5.9 px), which are
partly hidden.

The video frames score lower on IoU and outline distance for two reasons. Most of their reference outline
comes from SAM artifacts (the strap, the frame's bottom row, the operator's hair). Their seam lines also
carry 6 px because the seam band is ambiguous.

Against the targets (1 % envelope and mating, 2 % other visible features):

- **Within target (`fit/dimensions.yaml`):**
  - Width 813 ± 6.0 (from the isolator cross-check).
  - Closed height at the hinge knuckles 1621 ± 7 (0.45 %), lid top 1598 ± 12, lid peak at the fitted
    angle 2336 ± 10.
  - Enclosure floor 886 ± 8, hinge axis (y 804 ± 5, z 1614 ± 7), isolator top, position and width
    (456.7 ± 3.4).
  - Robot-loading opening between the fixed walls: 676.9 ± 2.4 mm (0.35 %). The walls are 68.1 ± 1.2 mm
    thick.
  - Isolator height: 105.3 ± 1.9 mm (1.8 %).
  - Lid angle in S1 (80.10 ± 0.26°), lid lip and slant, the wall's split edge, door latch, and the frame's
    width, arc and arch.
- **Not within target:**
  - Depth: 884 ± 18 mm, 2.1 % (2.5 % before the inset).
  - Lid top depth, rear-edge height and bottom edge: 2.3 to 4.0 %.
  - Window: width 338.2 ± 8.1 mm (2.4 %), height 5.0 %. KLA's closed render and the video disagree on
    its right edge by 25 mm.
  - Tile border: ± 1.4 mm.
- **With the scale's 0.74 % added**, everything above that met its target still does, except the lid top
  (1.04 %). That includes the loading opening (± 5.5 mm, 0.82 %), the closed height (0.87 %) and the
  hinge axis (0.85 to 0.87 %).
- **The task's two items:**
  - **Open lid** (4 % before): now 0.992 IoU above the hinge, and its top row lands on the render's exactly.
  - **Isolator height** (6 % before): 105.3 ± 1.9 mm (1.8 %), not the catalog's 117.

## What the evidence pins down

- **The lid's side profile and hinge.** Six vertices are fitted, and the hinge axis sits 9 mm behind and
  16 mm above the lid's top-rear corner (knuckles on top). The lid opens to 80.1° in KLA's render.
- **The fixed enclosure.**
  - Each wall has its own split edge, 57 mm above the lid's, which the lid laps.
  - The walls are 68.1 ± 1.2 mm thick.
  - The outer face, with its purple tiles and the enclosure's rear corner, is 10.2 ± 1.1 mm inside the
    cabinet's side. The closed lid's side panel laps it, flush with the cabinet.
  - The fit gets this from three edges in S1 (both walls' inner top edges and the left wall's outer one),
    the right wall's tile corners and the rear-right edge.
  - The robot-loading opening between the walls is 676.9 mm.
- **The isolator.** It is 456.7 × 105.3 mm and sits 20 mm left of center, 239 mm behind the front. Its
  width matches the Minus K BM-8 catalog to 0.1 %, which independently checks the 813 mm scale to 0.74 %.
- **The frame.** It has an arc front, and the arch has the width and height given above.
- **The camera of KLA's video.** f = 2104 px by self-calibration. Without the ambiguous seam lines, the
  joint fit's own estimate of f agrees with it (2105 ± 23).

## What is still guessed or unresolved

- **Depth.** KLA's renders disagree: 849 mm without S1, 884 mm with it (829 and 871 before the inset). In
  the video, the enclosure's rear-right edge shows beside the operator's head and favors 900 to 908 mm. It
  only fits if the clip's focal length moves 5 % from its self-calibration, and it raises the reduced
  chi-square to 1.4 to 1.7, so it is left out (`fit/crosschecks.yaml`). The vendor question (footprint)
  settles it.
- **Lid-up video frame (0:58.8).** It does not agree with KLA's render on the right wall's panel layout.
  The real panels are plain where the render's are tiled, and may differ in border too. It is a cross-check
  only, so the real lid's opening angle is not measured. With its slanted front edge added, the fit's
  reduced chi-square rises to 4.8: the frame's edge disagrees with S1's wall edges.
- **Not visible in any view.** The frame's depth and back, the isolator's depth (catalog 508), the gas
  strut mounts, the lid's stop (110° assumed), the controller bay and the rear panel.
- **Video only.** The head, stage and tray come from KLA's video close-ups and are low confidence.

## Hand-offs for integration (not edited here)

- `docs/interfaces.md` IF-18 (indenter loading), with the new values from the datums:
  - The loading opening spans x ±338.4 mm (676.9 ± 2.4 mm wide, 68.1 mm walls), from the enclosure
    floor (z 885.6) to 1942.8 mm.
  - The tray load position and loading path are at x −7.4 (the frame's center line), y 373.6, z 1167.7.
  - The tip axis is at (−52.4, 508.6, 1205.2).
  - The isolator top is at z 990.9, x −20.4.
- REQ-930 (ceiling): the lid peaks at 2667 mm at the assumed 110° stop and at 2336 mm at the fitted 80.1°.
  The first is 76 mm above the G200 guide's 102 in, so the real stop matters (vendor question).
- `design/integrated/animate_assembly.py` comments "813 x 915 footprint". It is now 813 × 884 (± 18).
- `design/integrated/fidelity/geometry_sources.py` (kla/G200X note): add the joint fit, SfM and per-view IoU.
- No change to BOM M90 (price and part unchanged) or to any requirement value.

## Reproduce

```bash
cd fit
python sfm_clip.py FRAMES_DIR OUT_DIR          # pycolmap on the slider frames (frames from the video, /tmp only)
python fit_views.py annotations.yaml --params "$(python -c "import yaml;print(','.join(yaml.safe_load(open('fit_result.yaml'))['params']))")" --init fit_result.yaml --out fit_result.yaml
python jackknife.py --save /tmp/jk             # leave-one-view-out refits -> jackknife.yaml
python measure_frame.py fit_result.yaml /tmp/jk/no_S2c.yaml /tmp/jk/no_N1.yaml /tmp/jk/no_V1.yaml fit_result_free_aspect_S1.yaml > frame_from_S1.yaml
python dimensions.py                            # fit table with uncertainty -> dimensions.yaml
python crosschecks.py                           # sensitivity refits -> crosschecks.yaml
python validate_views.py fit_result.yaml annotations.yaml validation_prompts.yaml validation.yaml --side /tmp/side
cd .. && python build.py --check && python build.py --turntable /tmp/g200x.mp4
```
