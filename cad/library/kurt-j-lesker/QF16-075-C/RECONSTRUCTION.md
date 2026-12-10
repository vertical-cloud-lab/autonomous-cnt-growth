# QF16-075-C: Clamp, cast aluminum, KF16 (also KF10), hinged, wing nut

Reconstruction 12 of 18 (PR 40, 2026-12-10). Rebuilt from Lesker's printed dimensions, the ISO 2861 (KF) and ISO 1609 (ISO-K) standards and Lesker's own CAD, which the product page serves as a 3D-viewer mesh (<https://www.lesker.com/inline3d/qf16-075-c.iv3d>): it was measured and scored in `/tmp` and never committed, uploaded or rendered for publication. Method, sources and the family's results: [`../RECONSTRUCTION-KF-ISO.md`](../RECONSTRUCTION-KF-ISO.md). The numbers below are generated into [`part.yaml`](part.yaml) by [`../kf_recon/write_part_yaml.py`](../kf_recon/write_part_yaml.py) from `build.py`, [`../kf_recon/measured.yaml`](../kf_recon/measured.yaml) and the scores.

![render of the reconstruction](render.png)

Frame: joint axis +z, joint mid-plane z = 0; wing nut and swing bolt on +y (bolt along +x, nut on +x), hinge on -y; the two halves split by the plane x = 0. Lesker's file frame is this one turned +90 deg about z. Units mm. Bounding box 58.70 x 71.50 x 16.00; volume 19482 mm3. Material: cast aluminum (clamp), stainless or zinc-plated steel (bolt, pins, washer, wing nut).

## Fit table

| Dimension | Model | u (mm) | Source | Confidence |
|---|---|---|---|---|
| ring OD | 42.400 | 0.030 | Lesker's QF16-075-C model (detailed) | high |
| ring width (along the joint axis) | 16.000 | 0.030 | Lesker's QF16-075-C model (detailed) | high |
| groove lip diameter (where the flank bears) | 22.400 | 0.030 | Lesker's QF16-075-C model (detailed) | high |
| groove bottom diameter | 32.400 | 0.030 | Lesker's QF16-075-C model (detailed) | high |
| groove flank angle | 14.5 deg (+-0.2) | - | QF16 and QF50 meshes, slope 0.2586 on both; flange taper 15 deg, so the flank bears at its lip edge | high |
| hinge pins (two, through a link) | 3.24 dia., 14.00 apart, 24.30 from the axis | 0.030 | Lesker's QF16-075-C model (detailed) | high |
| swing-bolt pivot | 26.70 from the axis, 7.00 off the split plane | 0.030 | Lesker's QF16-075-C model (detailed) | high |
| wing nut | hub 10.95 to 8.95 dia., 10.00 tall; wings to 23.50 above the washer | 0.030 | Lesker's QF16-075-C model (detailed) | high |

## Checks against printed numbers

| Check | Stated (mm) | Model (mm) | Difference | Mating | Source |
|---|---|---|---|---|---|
| ring OD vs Leybold clamping ring a (KF16) | 45.000 | 42.400 | -5.78 % | no | Leybold p. 15 (another maker) |
| length over the lugs vs Leybold b | 63.000 | 63.000 | 0.00 % | no | Leybold p. 15 (another maker) |
| width vs Leybold c | 16.000 | 16.000 | 0.00 % | no | Leybold p. 15 (another maker) |

## Against Lesker's CAD (14 orthographic views, check mesh)

Silhouettes with through-holes kept, rasterized at the stated mm per pixel; the outline distance is the reprojection error of an orthographic view (both ways). Surface distance: 20k points on each surface to the other; median and 95th percentile.

| State | Registration | IoU mean | IoU min | Outline mean (mm) | Outline p95, worst view (mm) | Surface ours to CAD, median / p95 (mm) | CAD to ours, median / p95 (mm) |
|---|---|---|---|---|---|---|---|
| as built (4.0 mm seat gap) | Lesker's frame (known turn) | 0.9890 | 0.9835 | 0.149 | 4.400 | 0.007 / 0.575 | 0.004 / 0.184 |

Per view (as built (4.0 mm seat gap); 0.05 mm per pixel): +x 0.9973, -x 0.9972, +y 0.9979, -y 0.9979, +z 0.9923, -z 0.9923, (+,+,+) 0.9835, (+,+,-) 0.9835, (+,-,+) 0.9841, (+,-,-) 0.9840, (-,+,+) 0.9842, (-,+,-) 0.9844, (-,-,+) 0.9835, (-,-,-) 0.9835.

## Video: https://www.youtube.com/watch?v=2Os3C5cARsw

### Independent cameras (from the photos alone)

SuperPoint (4096 keypoints at 1600 px, inside the SAM 2.1 masks dilated 10 px) and LightGlue matches between each view and its 4 neighbors on both sides of the loop (128 pairs), COLMAP incremental mapping and bundle adjustment (pycolmap 4.2.1); nothing from either CAD model enters the cameras. Registered 32 / 32 views, 2618 points, mean reprojection error 1.38 px, mean track length 5.27. Intrinsics: SIMPLE_RADIAL, k1 fixed at 0, f = 4491.6 px, principal point (960, 540) fixed at the image center. Loop: 360.0 deg over the 32 steps (the loop closes); 24 steps of 8.89 deg and 8 of 18.32 deg, as if the spin had 40 positions 9 deg apart and the clip shows 32. Placement: each model gets one 7-DoF placement of the whole SfM model (rotation, translation, scale), fitted to 16 of the 32 silhouettes at half resolution (Nelder-Mead), started from the fallback cameras' centers scaled by the focal-length ratio; intrinsics and the cameras' poses relative to each other stay as SfM found them.

Over all 32 views, this model: IoU mean 0.9444, median 0.9442, min 0.9268; contour (reprojection) error 5.02 px mean (0.524 mm), 95th percentile 19.24 px (mean over views); the 2618 SfM points lie 0.66 mm (median) and 2.126 mm (90th percentile) from this model. Lesker's CAD, placed the same way: IoU mean 0.948, min 0.9321, contour 4.8 px (0.497 mm), points 0.64 / 2.105 mm.

| Reference view | Timestamp (s) | IoU | Reprojection, contour mean / p95 (px) | Contour mean (mm) | Lesker's CAD IoU / contour (px) |
|---|---|---|---|---|---|
| v29 (front-on) | 3.19 | 0.9327 | 4.74 / 13.0 | 0.494 | 0.9377 / 4.39 |
| v01 (oblique) | 0.17 | 0.9507 | 4.1 / 11.59 | 0.429 | 0.9518 / 3.98 |
| v05 (edge-on) | 0.58 | 0.9372 | 3.96 / 11.74 | 0.416 | 0.9373 / 3.96 |

### Silhouette-fitted cameras (the earlier fallback, kept for comparison)

These differ from the independent cameras by 2.7 deg (median) and 5.18 deg (max) in orientation after the best common rotation.

turntable video, 32 distinct views (one turn), 1920 x 1080 (4K stream, area-downscaled). Cameras: silhouette fallback: a uniform-step turntable fitted to Lesker's mesh over all 32 masks (SAM 2.1), not independent of Lesker's CAD; superseded for scoring by the independent SfM cameras below (SIFT SfM had fragmented on the polished part; SuperPoint + LightGlue registers all 32 views). Intrinsics: f = 3500 px (range 2500 to 7000), principal point (960, 540), k1 = 0 (f trades off with distance (near weak perspective); k1 not observable); turntable step 11.19 deg, elevation 35.4 deg, distance 359 mm. Feature check: 7125 triangulated points (two-view reprojection 0.94 px mean) lie 0.857 mm (median) and 3.309 mm (90th percentile) from this model.

Over all 32 views: IoU mean 0.9246, median 0.9353, min 0.7931; contour (reprojection) error 6.48 px mean (0.672 mm), 95th percentile 2.333 mm (mean over views). Lesker's CAD through the same cameras: IoU mean 0.9271, contour 0.657 mm.

| Reference view | Timestamp (s) | IoU | Reprojection, contour mean / p95 (px) | Contour mean (mm) | Lesker's CAD IoU |
|---|---|---|---|---|---|
| v29 (front-on) | 3.19 | 0.9279 | 5.24 / 12.98 | 0.538 | 0.9345 |
| v01 (oblique) | 0.17 | 0.9548 | 3.72 / 12.97 | 0.387 | 0.9545 |
| v05 (edge-on) | 0.58 | 0.8389 | 10.25 / 24.0 | 1.074 | 0.8371 |

Files: kf_recon/video/QF16-075-C/ (cameras.json, score_ours.json, score_lesker.json, sfm_summary.json, independent_ours.json, independent_lesker.json); frames and masks in /tmp only.

## Result

mean IoU 0.9890 against Lesker's CAD over 14 views.

Not faithful: corner views 0.984: a band of about 0.15 mm along one side of the outline, at the ears' split faces: Lesker draws the halves 0.10 to 0.17 mm further closed (half rings to Lesker's surface: median 0.003, p95 0.18 mm; the pins, link and bolt tails inside holes have no counterpart in Lesker's shells).

## Still guessed

- the casting's draft and the hidden faces inside the ears (not in the mesh)
- the swing-bolt thread form (modeled plain at the measured diameter)

## Joints

- closes over two KF16 flange tapers and a QF16-075-SRV centering ring at the 4.0 mm face gap; the flank bears at its lip edge (clamp_contact clearance 0.000)
- wing nut hand tight (Leybold: 2 N m maximum); about 35 mm of radial room on +y to turn it
- closing: each half turns about its own hinge pin; the link lets the halves ride outward (animate_joint.py found 1.0 mm3 rim overlap without it)

## Datums

| Datum | Origin | Normal | Note |
|---|---|---|---|
| `mid_plane` | [0.0, 0.0, 0.0] | [0.0, 0.0, 1.0] | joint plane; the faces sit at -/+ kf.JOINT_GAP / 2; wing nut at the +y end |
| `joint_plane` | [0.0, 0.0, 0.0] | [0.0, 0.0, 1.0] |  |
| `wing_nut` | [24.0, 26.7, 0.0] | [1.0, 0.0, 0.0] | top of the wing nut's hub on the swing-bolt axis; the bolt runs along +x |
| `hinge` | [0.0, -24.3, 0.0] | [0.0, 0.0, 1.0] | hinge link center, pins along z |

## Sources

- <https://www.lesker.com/part/api/QF16-075-C.svg>: printed dimensions (schematic, not to scale) (high for the printed numbers)
- <https://www.lesker.com/flanges/hardware-kf-clamps-machined/part/qf16-075-c>: spec table and price (high)
- <https://www.lesker.com/inline3d/qf16-075-c.iv3d>: the maker's CAD as a tessellated mesh (Lesker's product-page 3D viewer; metadata names Lesker's STEP); measured and scored in /tmp only, never committed, uploaded or rendered for publication (high)
- [`kf_recon/measured.yaml`](../kf_recon/measured.yaml): every dimension measured on Lesker's CAD in stage S2, with its uncertainty (high)
- <https://www.leybold.com/content/dam/brands/leybold/downloads/catalogue-chapters-pdf/080_EN_Flange_Fittings.pdf>: another maker's ISO-KF rings (lip length 8, web 3.9), clamp envelopes (ring OD, lug length, width; 2 N m wing nut) and DN25 hose bend limits (pp. 11 to 27) (high (another maker))
- <https://www.youtube.com/watch?v=2Os3C5cARsw>: 32-view turntable of the part (John Morris Group); silhouettes and feature points; frames in /tmp only (high for shape)
