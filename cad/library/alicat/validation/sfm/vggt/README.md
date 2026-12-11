# VGGT and ALIKED + LightGlue on video V2: a third check of the housing's proportions

Video V2 is YouTube [J_Qvs3gdSlY](https://www.youtube.com/watch?v=J_Qvs3gdSlY) (ART by ALFA, "Alicat Scientific
Mass Flow Controller", 1080p). The frame times used are in [`results.json`](results.json) under `runs`. Frames,
masks, contact sheets and VGGT's raw predictions (`pred.npz`) contain frame pixels, so they stayed on the runner;
this folder holds only numbers, plots of derived data and the scripts.

**Result: VGGT on CPU agrees with the drawing and with the COLMAP models of stage 3 at the 5 to 10 % level, and
does not tighten them. Nothing in the model rests on it.**

| Quantity (W = 60.3 mm, the housing's width) | VGGT | Reference |
|---|---|---|
| Depth / width, front plane to back plane | failed: the front and back views never register in one reconstruction | 0.443 (26.7 / 60.3) |
| Depth / width within one depth map (top face depth over face width), 13 frames | 0.42 ± 0.03 (0.439 over the front or back face's width, 0.410 over the top face's) | 0.443 |
| Height / width within one depth map, 13 frames | 1.31 (subsets 1.29 to 1.42; sd 0.07) | 1.261 drawn, 1.270 ± 0.009 COLMAP |
| Focal length, full frames (px at 1920 x 1080) | median 978 (969 to 997) | COLMAP 885.4 and 894.0 |
| Focal length, background blanked | medians 1695, 1728 and 2015 | |

The ± 0.03 on depth / width is a systematic one: in the same depth map the top face comes out 5 to 8.5 % wider
than the back face, although both are W wide. The 13 frames span 3 s, so their scatter (sd 0.015) understates
the error; an independent subset gives 0.42 from back views and 0.54 from front views. The height / width
values all sit 2 to 12 % above 1.26 to 1.27, which reads as VGGT's per-frame shape distortion; this height is
taken to the housing / flow body mask boundary.

## Runs

VGGT-1B, CPU, fp32, its own 518 x 294 preprocessing, 4 threads. It pins `numpy<2`, so it was installed with
`--no-deps` and ran with numpy 2.5.4 and torch 2.15. Peak memory is 10.2 GB for any batch (the fp32 weights).

| Run | Input | Frames | Wall clock |
|---|---|---|---|
| t4 | full frames | 4 (99.2 to 159.5 s) | 1:41 |
| Ffull8 | full frames | 8 (173.2 to 175.8 s) | 2:35 |
| A24 | background blanked | 24 (99.2 to 180.3 s) | 9:42 |
| B24 | background blanked | every keyframe, 171.8 to 183.0 s | 10:05 |
| F23 | background blanked, new SAM 2 masks | every 6 fps frame, 173.2 to 176.8 s | 9:54 |

Points come from unprojecting VGGT's depth maps with its cameras. Housing pixels are labeled with the SAM 2
masks, and the faces are fitted with RANSAC, sorted by their normals.

## What failed

- **Full frames:** VGGT's cameras follow the static table (they move less than 0.2 degrees between the front,
  back and top views), so the moving unit's faces cannot be fused; each frame's housing is also distorted (top
  and back faces at 65 to 103 degrees).
- **Background blanked** (white outside the unit's masks, as VGGT's README suggests for unwanted pixels): each
  frame's housing is good (faces at 87 to 92 degrees), but the frames do not line up. Back-face normals land 47
  to 161 degrees from the front normal (A24), the front and back planes coincide (B24), and across the flip
  (F23) front minus back gives 0.35 W against the views before the flip and 0.96 W against those after it
  ([`vggt_planes_focal.png`](vggt_planes_focal.png), [`vggt_flip_sideview.png`](vggt_flip_sideview.png)).
  Rescaling each frame about its camera to make the top planes coincide needs factors of 0.97 to 2.41 while the
  widths already agree within 0.99 to 1.06, so the errors are in the poses, not the depth scale.
- **ALIKED + LightGlue + pycolmap:** the keyframes from 150 to 187 s folded onto one plane, front-view points
  sharing it with back-view points (likely through the logo); with the red logo keypoints removed they split
  into four models; the dense flip frames gave one 15 to 16 image model that is geometrically wrong (self-
  calibrated f = 710 px, front plane 84 degrees from the back). The back face alone reconstructs well: 19 images,
  f = 886.6 and 888.5 px, k1 = −0.007, matching COLMAP's 885.4. That stretch of video is nearly degenerate:
  the unit is held still for about 1 s, then flipped fast.

## Scripts (paths as run, under /tmp/vggt)

- VGGT and measurement: `run_vggt.py` (inference, cameras, depth), `faces.py` and `boxframe.py` (face normals,
  box frame), `analyze.py`, `measure.py`, `flip_ratios.py` (cross-frame planes), `within_frame.py` and
  `within_frame_local.py` (single depth map ratios), `write_results.py`, `plots.py`.
- Masks: `sam2_propagate.py`, `mask_util.py`.
- ALIKED + LightGlue fallback: `lg_sfm.py`, `lg_sfm_nored.py`, `lg_sfm_flip.py`, `remap_fixed.py`,
  `sfm_planes.py`, `sfm_planes2.py`.
- Contact sheets for picking frames (their output stays on the runner): `contact_sheet.py`, `flip_sheet.py`,
  `mask_sheet.py`, `mask_sheet2.py`, `overlay_sheet.py`, `seq_sheet.py`.
