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
   - **Result:** reduced chi-square 1.44 on 249 degrees of freedom.
   - **Scale and datum:** W = 813 mm is the only scale. The 44 mm plinth anchors z. The isolator's catalog
     width checks the scale to 0.81 %. That uncertainty is common to every length, so the fit table gives
     each dimension with and without it.
4. **Uncertainty.** The statistical part comes from the Jacobian. The systematic part is half the largest
   change among leave-one-view-out refits and a free-aspect refit of S1 (`jackknife.py`). A refit that
   leaves a parameter out, or determines it more than 5 times worse than the full fit, does not count for
   it. `dimensions.py` carries both through to every reported dimension.
5. **Frame.** The gantry frame was back-projected from S1 through the five fitted cameras onto the
   isolator's top plane and the frame's front cylinder (`measure_frame.py`). This gives an arc front of
   radius 524 mm, a 600 mm base, and an arch 561 mm wide and 256 mm tall.
6. **CAD and validation.** `build.py` takes the fitted values. `validate_views.py` projects its triangles
   through every fitted camera and compares silhouettes with a threshold mask (S1) or SAM 2.1 masks. In
   the video frames the operator is masked with a box prompt and left out.

## Results

| View | IoU | Outline, model to reference (median) | Reprojection rms / max | Edge lines rms | Intrinsics |
|---|---|---|---|---|---|
| S1, KLA open render | 0.977 (open lid alone 0.992) | 3.0 px | 4.34 / 11.2 px | 1.46 px | f 8136 ± 212, c (1721, 1220) |
| S2c, KLA closed render | 0.972 | 1.0 px | 1.78 / 3.4 px | 1.14 px | f 1663 ± 101 |
| N1, NSYSU photo | 0.944 | 1.0 px | 1.48 / 2.6 px | (points only) | f 351 ± 18, c (305, 230), k1 −0.046 |
| V1, video frames 4688 to 4762 | 0.919 to 0.960 | 33 to 38 px | 1.33 to 3.45 / 4.9 px | 4.4 to 5.7 px | f 2123 ± 25 (SfM 2104), k1 −0.094 |

S1's largest point errors are the fixed wall's two front tile corners (11.2 and 7.4 px). They are partly
hidden and weighted at 8 px.

The video frames score lower on IoU and outline distance for two reasons. Most of their reference outline
comes from SAM artifacts (the strap, the frame's bottom row, the operator's hair). Their seam lines also
carry 6 px because the seam band is ambiguous.

Against the targets (1 % envelope and mating, 2 % other visible features):

- **Within target (`fit/dimensions.yaml`):**
  - Width (813 ± 6.6, from the isolator cross-check), top and closed height (1611 ± 16, 0.98 %), lid peak at
    the fitted angle (2336 ± 15).
  - Enclosure floor (888 ± 10), hinge axis (y 808 ± 6, z 1605 ± 10), isolator top, position and width
    (456.6 ± 3.8).
  - Robot-loading opening between the fixed walls: 678.2 ± 2.6 mm (0.38 %). The walls are 67.4 ± 1.3 mm
    thick.
  - Lid angle in S1 (80.38 ± 0.30°), lid lip and slant, the wall's split edge, door latch, and the frame's
    width, arc and arch.
- **Not within target:**
  - Depth: 871 ± 22 mm, 2.5 %.
  - Lid top depth, rear-edge height and bottom edge: 3 to 4 %.
  - Window: width 338.5 ± 6.8 mm (2.01 %, on the line; KLA's closed render and the video disagree on its
    right edge by 25 mm), height 5.8 %.
  - Tile border: ± 1.4 mm.
  - Isolator height: 105.4 ± 2.1, 2.01 %, on the line.
- **With the scale's 0.81 % added**, the loading opening still meets 1 % (± 6.1 mm, 0.90 %), as do the
  enclosure floor and the isolator. The top, closed height and lid peak go to 1.04 to 1.28 %, and the
  hinge axis to 1.02 to 1.03 %.
- **The task's two items:**
  - **Open lid** (4 % before): now 0.992 IoU above the hinge, and its top row lands on the render's exactly.
  - **Isolator height** (6 % before): 105.4 mm, not the catalog's 117.

## What the evidence pins down

- **The lid's side profile and hinge.** Six vertices are fitted, and the hinge axis sits 14 mm behind and
  5 mm above the lid's top-rear corner. The lid opens to 80.4° in KLA's render.
- **The fixed walls.** Each has its own split edge, 54 mm above the lid's, which the lid laps. They are
  67.4 ± 1.3 mm thick. The top face's outer edge is 11.2 ± 2.2 mm inside the cabinet's side, which
  matches the 12 mm lid panel that laps the wall in the model. The fit gets this from three edges in S1:
  both inner top edges and the left wall's outer one. The robot-loading opening between the walls is
  678.2 mm.
- **The isolator.** It is 456.6 × 105.4 mm and sits 18 mm left of center, 237 mm behind the front. Its
  width matches the Minus K BM-8 catalog to 0.1 %, which independently checks the 813 mm scale to 0.8 %.
- **The frame.** It has an arc front, and the arch has the width and height given above.
- **The camera of KLA's video.** f = 2104 px by self-calibration. Without the ambiguous seam lines, the
  joint fit's own estimate of f agrees with it (2105.5 ± 25).

## What is still guessed or unresolved

- **Depth.** KLA's two renders disagree: 829 mm without S1, 871 mm with it. In the video, the enclosure's
  rear-right edge shows beside the operator's head and favors 885 to 896 mm. It only fits if the clip's
  focal length moves 5 % from its self-calibration, so it is left out (`fit/crosschecks.yaml`). The vendor
  question (footprint) settles it.
- **Lid-up video frame (0:58.8).** It does not agree with KLA's render on the right wall's panel layout.
  The real panels are plain where the render's are tiled, and may differ in border too. It is a cross-check
  only, so the real lid's opening angle is not measured. With its slanted front edge added, the fit's
  reduced chi-square rises to 4.8: the frame's edge disagrees with S1's wall edges.
- **Not visible in any view.** The frame's depth and back, the isolator's depth (catalog 508), the gas
  strut mounts, the lid's stop (110° assumed), the controller bay and the rear panel.
- **Video only.** The head, stage and tray come from KLA's video close-ups and are low confidence.

## Hand-offs for integration (not edited here)

- `docs/interfaces.md` IF-18 (indenter loading), with the new values from the datums:
  - The loading opening spans x ±339.1 mm (678.2 ± 2.6 mm wide, 67.4 mm walls), from the enclosure
    floor (z 887.9) to 1955.6 mm.
  - The tray load position and loading path are at x −4 (the frame's center line), y 371, z 1170.3.
  - The tip axis is at (−49, 506, 1207.8).
  - The isolator top is at z 993.3, x −18.1.
- REQ-930 (ceiling): the lid peaks at 2658 mm at the assumed 110° stop and at 2336 mm at the fitted 80.4°.
  The first is 68 mm above the G200 guide's 102 in, so the real stop matters (vendor question).
- `design/integrated/animate_assembly.py` comments "813 x 915 footprint". It is now 813 × 871 (± 22).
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
