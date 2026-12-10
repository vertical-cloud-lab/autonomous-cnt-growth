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
   - **Observations:** 74 points and 109 edge lines (LSD segments, polygon edges and edge-refined lines).
     Three of the lines are the fixed walls' top faces in S1, where they stand against the dark interior
     or the background. They give the wall thickness. Four are the window's edges in S1, which fix its
     width. Twenty-six are edges in N1 and S2c: the purple panels' outlines, the lid's top and slant
     edges, N1's cabinet verticals and S2c's window, refined from the model's projection by
     `refine_lines.py` (0.01 to 0.37 px rms).
   - **Fixed enclosure inset.** The enclosure's outer face (walls, purple tiles and rear corner) sits
     `w_in` inside the cabinet's side. In S1 the enclosure's rear-right edge steps in where it meets the
     cabinet's top.
   - **Result:** reduced chi-square 1.08 on 309 degrees of freedom. Before the window's, N1's and S2c's
     lines were added (1.19 on 249), putting the tiles and corner on the cabinet's plane instead gave
     1.44, with S1 at 4.3 px rms instead of 2.9.
   - **Scale and datum:** W = 813 mm is the only scale. The 44 mm plinth anchors z. The isolator's catalog
     width checks the scale to 0.71 %. That uncertainty is common to every length, so the fit table gives
     each dimension with and without it.
4. **Uncertainty.** The statistical part comes from the Jacobian. The systematic part is half the largest
   change among leave-one-view-out refits and a free-aspect refit of S1 (`jackknife.py`). A departure
   within the scatter expected from dropping the view, √(σ_refit² − σ_full²), counts as statistical, not
   systematic. `dimensions.py` carries both through to every reported dimension.
5. **Frame.** The gantry frame was back-projected from S1 through the five fitted cameras onto the
   isolator's top plane and the frame's front cylinder (`measure_frame.py`). This gives an arc front of
   radius 514 mm, a 599 mm base, and an arch 562 mm wide and 256 mm tall. Their errors include the
   platform plane's height and the change in S1's camera when the model gained the enclosure's inset
   (4.8 mm on the radius).
6. **CAD and validation.** `build.py` takes the fitted values. `validate_views.py` projects its triangles
   through every fitted camera and compares silhouettes with a threshold mask (S1) or SAM 2.1 masks. In
   the video frames the operator is masked with a box prompt and left out.

## Results

| View | IoU | Outline, model to reference (median) | Reprojection rms / max | Edge lines rms | Intrinsics |
|---|---|---|---|---|---|
| S1, KLA open render | 0.980 (open lid alone 0.992) | 2.0 px | 2.99 / 6.7 px | 1.09 px | f 8003 ± 169, c (1642, 1211) |
| S2c, KLA closed render | 0.968 | 1.0 px | 1.64 / 3.6 px | 0.91 px | f 1681 ± 71 |
| N1, NSYSU photo | 0.939 | 2.0 px | 1.76 / 3.4 px | 0.80 px | f 349 ± 9, c (298, 233), k1 −0.025 |
| V1, video frames 4688 to 4762 | 0.922 to 0.957 | 38 to 43 px | 1.25 to 3.41 / 4.8 px | 4.5 to 5.9 px | f 2128 ± 22 (SfM 2104), k1 −0.094 |

S1's largest point errors are the fixed wall's tile corners FaR and F3R (6.7 px each), which are
partly hidden.

The video frames score lower on IoU and outline distance for two reasons. Most of their reference outline
comes from SAM artifacts (the strap, the frame's bottom row, the operator's hair). Their seam lines also
carry 6 px because the seam band is ambiguous.

Against the targets (1 % envelope and mating, 2 % other visible features):

- **Within target (`fit/dimensions.yaml`):**
  - Width 813 ± 5.7 (from the isolator cross-check).
  - Closed height at the hinge knuckles 1624 ± 5 (0.32 %), lid top 1602 ± 10, lid peak at the fitted
    angle 2339 ± 6.
  - Enclosure floor 887 ± 6, hinge axis (y 805 ± 4, z 1617 ± 5), isolator top, position and width
    (457.1 ± 3.3).
  - Robot-loading opening between the fixed walls: 677.4 ± 2.2 mm (0.33 %). The walls are 67.8 ± 1.1 mm
    thick.
  - Isolator height: 105.4 ± 1.8 mm (1.7 %).
  - Window width: 335.5 ± 3.7 mm (1.1 %; 2.4 % before the window's edges were added), and its center.
  - Lid angle in S1 (80.00 ± 0.24°), lid lip and slant, the lid side's bottom edge (179.6 ± 3.3 mm,
    1.9 %), the wall's split edge, door latch, and the frame's width, arc and arch.
- **Not within target:**
  - Depth: 885 ± 16 mm, 1.8 % (2.5 % before the inset, 2.2 % before N1's and S2c's lines).
  - Lid top depth: 473 ± 14 mm (2.9 %). Like the depth, it shrinks by 27 mm when S1 is dropped.
  - Lid rear-edge height: 170 ± 6 mm (3.4 %), mostly statistical (± 5.4): the edge is short in every
    view.
  - Window height: 110.2 ± 5.6 mm (5.1 %). Dropping the video shortens it by 7 mm.
  - Tile border: 24.9 ± 1.2 mm (4.7 %). Without the video it is 22.7 mm: the real instrument's plain
    panels may have a wider border than the render's tile grid.
- **With the scale's 0.71 % added**, everything above that met its target still does. That includes the
  lid top (0.93 %), the lid side's bottom edge (1.98 %), the loading opening (± 5.3 mm, 0.78 %), the
  closed height (0.78 %) and the hinge axis (0.77 %).
- **The task's two items:**
  - **Open lid** (4 % before): now 0.992 IoU above the hinge, and its top row lands on the render's exactly.
  - **Isolator height** (6 % before): 105.4 ± 1.8 mm (1.7 %), not the catalog's 117.

## What the evidence pins down

- **The lid's side profile and hinge.** Six vertices are fitted, and the hinge axis sits 9 mm behind and
  15 mm above the lid's top-rear corner (knuckles on top). The lid opens to 80.0° in KLA's render.
- **The fixed enclosure.**
  - Each wall has its own split edge, 57 mm above the lid's, which the lid laps.
  - The walls are 67.8 ± 1.1 mm thick.
  - The outer face, with its purple tiles and the enclosure's rear corner, is 10.0 ± 1.1 mm inside the
    cabinet's side. The closed lid's side panel laps it, flush with the cabinet.
  - The fit gets this from three edges in S1 (both walls' inner top edges and the left wall's outer one),
    the right wall's tile corners and the rear-right edge.
  - The robot-loading opening between the walls is 677.4 mm.
- **The isolator.** It is 457.1 × 105.4 mm and sits 21 mm left of center, 240 mm behind the front. Its
  width matches the Minus K BM-8 catalog to 0.1 %, which independently checks the 813 mm scale to 0.71 %.
- **The window.** It is 336 ± 4 mm wide and centered on the cabinet (1.2 ± 1.8 mm off), from its edges
  in S1 and S2c together with the video.
- **The frame.** It has an arc front, and the arch has the width and height given above.
- **The camera of KLA's video.** f = 2104 px by self-calibration. Without the ambiguous seam lines, the
  joint fit's own estimate of f agrees with it (2108 ± 23).

## What is still guessed or unresolved

- **Depth.** KLA's renders disagree: 854 mm without S1, 885 mm with it (829 and 871 before the inset, and
  849 without S1 before N1's and S2c's lines). In the video, the enclosure's rear-right edge shows beside
  the operator's head and favors 899 to 907 mm. It only fits if the clip's focal length moves 6 to 8 %
  from its self-calibration, and it raises the reduced chi-square to 1.3 to 1.6, so it is left out
  (`fit/crosschecks.yaml`). The video's other rear edges are too blurred or hidden to refine (4.5 to 6 px
  rms). The vendor question (footprint) settles it.
- **Lid-up video frame (0:58.8).** It does not agree with KLA's render on the right wall's panel layout.
  The real panels are plain where the render's are tiled, and may differ in border too. It is a cross-check
  only, so the real lid's opening angle is not measured. With its slanted front edge added, the fit's
  reduced chi-square rises to 4.0: the frame's edge disagrees with S1's wall edges.
- **Not visible in any view.** The frame's depth and back, the isolator's depth (catalog 508), the gas
  strut mounts, the lid's stop (110° assumed), the controller bay and the rear panel.
- **Video only.** The head, stage and tray come from KLA's video close-ups and are low confidence.

## Hand-offs for integration (not edited here)

- `docs/interfaces.md` IF-18 (indenter loading), with the new values from the datums:
  - The loading opening spans x ±338.7 mm (677.4 ± 2.2 mm wide, 67.8 mm walls), from the enclosure
    floor (z 887.0) to 1943.8 mm.
  - The tray load position and loading path are at x −8.5 (the frame's center line), y 375.6, z 1169.3.
  - The tip axis is at (−53.5, 510.6, 1206.8).
  - The isolator top is at z 992.4, x −21.1.
- REQ-930 (ceiling): the lid peaks at 2671 mm at the assumed 110° stop and at 2339 mm at the fitted 80.0°.
  The first is 80 mm above the G200 guide's 102 in, so the real stop matters (vendor question).
- `design/integrated/animate_assembly.py` comments "813 x 915 footprint". It is now 813 × 885 (± 16).
- `design/integrated/fidelity/geometry_sources.py` (kla/G200X note): add the joint fit, SfM and per-view IoU.
- No change to BOM M90 (price and part unchanged) or to any requirement value.

## Reproduce

```bash
cd fit
python sfm_clip.py FRAMES_DIR OUT_DIR          # pycolmap on the slider frames (frames from the video, /tmp only)
python refine_lines.py N1 IMAGE "T1R-T2R:0.1:0.9,..." --overlay /tmp/n1.png   # edge lines for annotations.yaml (image in /tmp only)
python fit_views.py annotations.yaml --params "$(python -c "import yaml;print(','.join(yaml.safe_load(open('fit_result.yaml'))['params']))")" --init fit_result.yaml --out fit_result.yaml
python jackknife.py --save /tmp/jk             # leave-one-view-out refits -> jackknife.yaml
python measure_frame.py fit_result.yaml /tmp/jk/no_S2c.yaml /tmp/jk/no_N1.yaml /tmp/jk/no_V1.yaml fit_result_free_aspect_S1.yaml > frame_from_S1.yaml
python dimensions.py                            # fit table with uncertainty -> dimensions.yaml
python crosschecks.py                           # sensitivity refits -> crosschecks.yaml
python validate_views.py fit_result.yaml annotations.yaml validation_prompts.yaml validation.yaml --side /tmp/side
cd .. && python build.py --check && python build.py --turntable /tmp/g200x.mp4
```
