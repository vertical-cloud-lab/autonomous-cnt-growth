# Stage 3: housing proportions from a hand-held video (SfM)

**Question.** Alicat's drawing makes the black housing 76.14 mm tall; a free camera fit to the S5 product
photo made it 78.1. The housing is the same on every MC body size, so a video of any MC can settle it.

**Source.** V2: ART by ALFA, "Alicat Scientific Mass Flow Controller" (2024-08-17),
https://www.youtube.com/watch?v=J_Qvs3gdSlY, 1920 x 1080, 30 fps. From 1:37 to 3:07 the unit (mini-DIN
top, on a larger flow body than ours) is turned in the hands and seen from the front, both ends, the back and
the top. Frames, masks and the COLMAP models are not committed (third-party video); the keyframe times are
in [`keyframes.json`](keyframes.json) and the SAM 2 point prompts in [`prompts.json`](prompts.json).

## Result

| Quantity | Back face (model 0, 13 views) | Front face (model 1, 4 views) | Adopted |
|---|---|---|---|
| Housing height / width (image-gradient edges, bottom at the flow body's top surface) | 1.2702 (view sd 0.0018) | 1.2701 (view sd 0.0011) | **1.270 ± 0.009** |
| Same, with the SAM mask's lower edge as the bottom | 1.29 to 1.30 | 1.28 to 1.30 | upper bound only |
| Depth / width (top-face silhouettes) | 0.426 (extrapolated to the edge) to 0.446 (0.7 mm below the top) | not measurable | 0.43 ± 0.01, probably low |

With the housing width 60.3 mm, **the housing is 76.6 ± 0.5 mm tall**: the drawing's 76.14 is 1σ away
and the photo fit's 78.1 is 2.7σ away. The model keeps the drawing's 76.14. Front and back faces were
reconstructed in separate models (own scale, poses and planes) and agree to 0.0001.

Why a fit can read 78: the flow body sticks out 7 to 8 mm past the housing at front and back, and its
polished top mirrors the black housing, so a dark band sits under the housing. A mask that takes in that
band (SAM's did, by about 1.1 mm on average) gives height / width 1.29, the 78.1 figure.

![per-view ratio](hw_ratio_per_view.png)

![point cloud](pointcloud_planes_model0.png)

## Method

- **Software:** Python 3.12, torch 2.15 (CPU), pycolmap 4.2.1 (SIFT), SAM 2 (`sam2.1_hiera_tiny`, git
  2b90b9f), OpenCV 5.1, numpy, scipy, matplotlib, ffmpeg 8.0.1.
- **Frames:** 6 fps from 97 to 187 s, the sharpest frame per 0.5 s (Laplacian variance), 175 keyframes.
  The product montage (116.5 to 119.2 s) was skipped at selection; the 11 keyframes where a caption crosses the
  unit (119.3 to 124.0 s) and the first one (97.0 s, under the title) were dropped, leaving 163.
- **Masks:** SAM 2 video predictor with two objects (housing; rest of the unit), positive and negative point
  prompts (hands, the other object). Where a manual page is overlaid (104.3 to 110.0 s, 162.8 to 168.7 s)
  the mask is cut. The 62 measurement frames were re-masked at 1024 px with the image predictor.
- **SfM:** SIFT on the masked frames, one shared SIMPLE_RADIAL camera, exhaustive matching (1,705 verified
  pairs), incremental mapping. The unfiltered run folded the front and back faces onto one plane (SIFT
  matched the repeated logo and text across faces); keeping cross-face pairs only when at most 2 s apart
  fixed it.

| Model | Registered | Points | Mean reprojection error | f (px) | k1 |
|---|---|---|---|---|---|
| 0: back face and top | 28 | 4,532 | 0.429 px | 885.4 | −0.0060 |
| 1: front face | 34 | 782 | 0.757 px | 894.0 | −0.0083 |
| 2: end views | 25 | 634 | 0.541 px | 903 | −0.049 |
| 3: top views under the page overlay | 8 | 210 | 0.514 px | 1208 (weak) | −0.059 |

Intrinsics: f = 885 to 894 px at 1920 x 1080 (about 94° horizontal field of view), principal point fixed at
the center, small barrel distortion.

- **Measurement:** within one model only (each has its own scale). Face plane by RANSAC on the housing's
  points (back: 2,558 points, rms 0.13 mm; front: 381). Only views square to the face (camera foot point
  inside the face, 8 to 17° off the normal), so the outline is the face's own. Top and side edges from image
  gradients within 12 px of the mask, back-projected onto the plane. The bottom is the flow body's top
  surface: its own plane (parallel to the housing face within 0.6°) and its dark-to-bright edge, consistent
  to 0.003 units across views.
- **Uncertainty:** view scatter 0.002; edge placement (± 2 px) ± 0.009; focal length forced 15 % low or
  high moves the ratio ± 0.002; the bottom-edge choice is the largest modeling choice (+ 0.012 to 0.025
  with the mask edge).

Not done: no single model links the front, end and back faces (fast turns, dark ends), so depth came from
silhouettes only; a voxel visual hull was dropped (two bad masks carved the ratio to 1.21). ALIKED with
LightGlue, and VGGT on CPU, were tried afterwards and did not link them either: [`vggt/`](vggt/README.md)
(VGGT agrees at the 5 to 10 % level: depth / width 0.42 ± 0.03 and height / width 1.31 within single depth
maps).

## Files

`grad_m0.json`, `grad_m1.json` (per-view edges and ratios), `fb_edge_m0.json`, `fb_edge_m1.json` (flow-body
edge), `depth_m0.json` (depth slices), the two plots, and the scripts in [`scripts/`](scripts/) in run order:
`select_keyframes`, `run_sam2`, `make_masks`, `colmap_extract_match`, `filter_pairs`, `colmap_map`,
`label_points`, `refine_masks_new`, `fb_edge`, `grad_edges`, `depth_top`, `top_plane`, `focal_test`,
`final_plots` (each takes its paths as arguments, listed at its top).
