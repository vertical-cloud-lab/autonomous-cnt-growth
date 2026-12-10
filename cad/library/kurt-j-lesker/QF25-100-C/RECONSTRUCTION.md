# QF25-100-C: Clamp, cast aluminum, KF25, hinged, wing nut

Reconstruction 12 of 18 (PR 40, 2026-12-10). Rebuilt from Lesker's printed dimensions, the ISO 2861 (KF) and ISO 1609 (ISO-K) standards and Lesker's own CAD, which the product page serves as a 3D-viewer mesh (<https://www.lesker.com/inline3d/qf25-100-c.iv3d>): it was measured and scored in `/tmp` and never committed, uploaded or rendered for publication. Method, sources and the family's results: [`../RECONSTRUCTION-KF-ISO.md`](../RECONSTRUCTION-KF-ISO.md). The numbers below are generated into [`part.yaml`](part.yaml) by [`../kf_recon/write_part_yaml.py`](../kf_recon/write_part_yaml.py) from `build.py`, [`../kf_recon/measured.yaml`](../kf_recon/measured.yaml) and the scores.

![render of the reconstruction](render.png)

Frame: joint axis +z, joint mid-plane z = 0; wing nut and swing bolt on +y (bolt along +x, nut on +x), hinge on -y; the two halves split by the plane x = 0. Lesker's file frame is this one turned +90 deg about z, then +90 deg about x (inches). Units mm. Bounding box 62.80 x 83.80 x 16.00; volume 22013 mm3. Material: cast aluminum (clamp), stainless or zinc-plated steel (bolt, pins, washer, wing nut).

## Fit table

| Dimension | Model | u (mm) | Source | Confidence |
|---|---|---|---|---|
| ring OD | 52.000 | 0.030 | Lesker's QF25-100-C model (an envelope in inches: ring, ears, bolt line, simplified nut) | high |
| ring width (along the joint axis) | 16.000 | 0.030 | Lesker's QF25-100-C model (an envelope in inches: ring, ears, bolt line, simplified nut) | high |
| groove lip diameter (where the flank bears) | 31.800 | 0.500 | rule: the QF16/QF50 lip-to-flange-OD offset (Lesker's QF25 has a plain bore) | medium |
| groove bottom diameter | 42.700 | 0.500 | rule from QF16/QF50 | medium |
| groove flank angle | 14.5 deg (+-0.2) | - | QF16 and QF50 meshes, slope 0.2586 on both; flange taper 15 deg, so the flank bears at its lip edge | high |
| hinge pins (two, through a link) | 3.24 dia., 14.00 apart, 30.00 from the axis | 0.300 | pin line from Lesker's QF25; pin, link and spacing follow QF16 (rule) | medium |
| swing-bolt pivot | 34.00 from the axis, 7.00 off the split plane | 0.030 | Lesker's QF25-100-C model (an envelope in inches: ring, ears, bolt line, simplified nut) | medium |
| wing nut | hub 10.95 to 8.95 dia., 10.00 tall; wings to 23.50 above the washer | 0.500 | QF16's nut (rule); the video shows a two-wing nut, Lesker's QF25 model a single wing | medium |

## Checks against printed numbers

| Check | Stated (mm) | Model (mm) | Difference | Mating | Source |
|---|---|---|---|---|---|
| ring OD vs Leybold clamping ring a (KF25) | 55.000 | 52.000 | -5.45 % | no | Leybold p. 15 (another maker) |
| length over the lugs vs Leybold b | 72.000 | 73.300 | 1.81 % | no | Leybold p. 15 (another maker) |
| width vs Leybold c | 16.000 | 16.000 | 0.00 % | no | Leybold p. 15 (another maker) |

## Against Lesker's CAD (14 orthographic views, check mesh)

Silhouettes with through-holes kept, rasterized at the stated mm per pixel; the outline distance is the reprojection error of an orthographic view (both ways). Surface distance: 20k points on each surface to the other; median and 95th percentile.

| State | Registration | IoU mean | IoU min | Outline mean (mm) | Outline p95, worst view (mm) | Surface ours to CAD, median / p95 (mm) | CAD to ours, median / p95 (mm) |
|---|---|---|---|---|---|---|---|
| as built (4.0 mm seat gap) | Lesker's frame (known turn) | 0.8723 | 0.7804 | 0.960 | 7.484 | 0.202 / 4.130 | 0.172 / 2.904 |
| wing nut turned 90 deg on its bolt to Lesker's pose | Lesker's frame (known turn) | 0.9524 | 0.9433 | 0.390 | 2.400 | 0.185 / 3.500 | 0.157 / 1.164 |

Per view (as built (4.0 mm seat gap); 0.05 mm per pixel): +x 0.7804, -x 0.7804, +y 0.8298, -y 0.8298, +z 0.8966, -z 0.8966, (+,+,+) 0.8916, (+,+,-) 0.9082, (+,-,+) 0.8912, (+,-,-) 0.9085, (-,+,+) 0.9086, (-,+,-) 0.8914, (-,-,+) 0.9081, (-,-,-) 0.8915.

Per view (wing nut turned 90 deg on its bolt to Lesker's pose; 0.05 mm per pixel): +x 0.9433, -x 0.9433, +y 0.9602, -y 0.9602, +z 0.9521, -z 0.9521, (+,+,+) 0.9520, (+,+,-) 0.9537, (+,-,+) 0.9517, (+,-,-) 0.9540, (-,+,+) 0.9542, (-,+,-) 0.9518, (-,-,+) 0.9537, (-,-,-) 0.9519.

## Video: https://www.youtube.com/watch?v=yZifIk3e-po

### Independent cameras (from the photos alone)

SuperPoint (4096 keypoints at 1600 px, inside the SAM 2.1 masks dilated 10 px) and LightGlue matches between each view and its 4 neighbors on both sides of the loop (128 pairs), COLMAP incremental mapping and bundle adjustment (pycolmap 4.2.1); nothing from either CAD model enters the cameras. Registered 32 / 32 views, 3185 points, mean reprojection error 1.395 px, mean track length 5.02. Intrinsics: SIMPLE_RADIAL, k1 fixed at 0, f = 4766.8 px, principal point (960, 540) fixed at the image center. Loop: 360.2 deg over the 32 steps (the loop closes); 24 steps of 8.9 deg and 8 of 18.31 deg, as if the spin had 40 positions 9 deg apart and the clip shows 32. Placement: each model gets one 7-DoF placement of the whole SfM model (rotation, translation, scale), fitted to 16 of the 32 silhouettes at half resolution (Nelder-Mead), started from the fallback cameras' centers scaled by the focal-length ratio; intrinsics and the cameras' poses relative to each other stay as SfM found them.

Over all 32 views, this model: IoU mean 0.9232, median 0.9328, min 0.7773; contour (reprojection) error 6.51 px mean (0.651 mm), 95th percentile 23.61 px (mean over views); the 3185 SfM points lie 0.537 mm (median) and 1.903 mm (90th percentile) from this model. Lesker's CAD, placed the same way: IoU mean 0.8438, min 0.6344, contour 12.78 px (1.257 mm), points 0.71 / 4.418 mm.

| Reference view | Timestamp (s) | IoU | Reprojection, contour mean / p95 (px) | Contour mean (mm) | Lesker's CAD IoU / contour (px) |
|---|---|---|---|---|---|
| v29 (front-on) | 3.19 | 0.9273 | 5.1 / 14.58 | 0.511 | 0.8256 / 11.86 |
| v01 (oblique) | 0.17 | 0.9311 | 6.38 / 18.2 | 0.639 | 0.9179 / 7.78 |
| v06 (edge-on) | 0.71 | 0.8121 | 13.45 / 78.62 | 1.34 | 0.6595 / 23.94 |

### Silhouette-fitted cameras (the earlier fallback, kept for comparison)

These differ from the independent cameras by 2.93 deg (median) and 5.64 deg (max) in orientation after the best common rotation.

turntable video, 32 distinct views (one turn), 1920 x 1080 (4K stream, area-downscaled). Cameras: silhouette fallback: a uniform-step turntable fitted to Lesker's mesh over all 32 masks (SAM 2.1), not independent of Lesker's CAD; superseded for scoring by the independent SfM cameras below (SIFT SfM had fragmented on the polished part; SuperPoint + LightGlue registers all 32 views). Intrinsics: f = 5000 px (range 3500 to 7000), principal point (960, 540), k1 = 0 (f trades off with distance (near weak perspective); k1 not observable); turntable step 11.23 deg, elevation 25.3 deg, distance 489 mm. Feature check: 5213 triangulated points (two-view reprojection 1.06 px mean) lie 1.179 mm (median) and 4.284 mm (90th percentile) from this model.

Over all 32 views: IoU mean 0.8862, median 0.9052, min 0.6593; contour (reprojection) error 9.97 px mean (0.979 mm), 95th percentile 3.026 mm (mean over views). Lesker's CAD through the same cameras: IoU mean 0.825, contour 1.441 mm.

| Reference view | Timestamp (s) | IoU | Reprojection, contour mean / p95 (px) | Contour mean (mm) | Lesker's CAD IoU |
|---|---|---|---|---|---|
| v29 (front-on) | 3.19 | 0.9057 | 6.87 / 16.38 | 0.673 | 0.8148 |
| v01 (oblique) | 0.17 | 0.8758 | 11.25 / 30.36 | 1.101 | 0.8751 |
| v06 (edge-on) | 0.71 | 0.765 | 16.57 / 88.48 | 1.625 | 0.6333 |

Files: kf_recon/video/QF25-100-C/ (cameras.json, score_ours.json, score_lesker.json, sfm_summary.json, independent_ours.json, independent_lesker.json); frames and masks in /tmp only.

## Result

mean IoU 0.8723 against Lesker's CAD over 14 views (0.9524 with the nut in Lesker's pose).

Not faithful: the hinge link reaches about 1.5 mm further than Lesker's envelope; Lesker's nut is a single wing.

## Still guessed

- the hinge link, pins, swing bolt, washer and wing nut (QF16 rules scaled to Lesker's QF25 lines; the video confirms the two-wing nut and the hinge layout)
- the groove (Lesker's QF25 model has a plain bore): lip and bottom diameters from the QF16/QF50 offsets to the flange OD
- the casting's draft and the hidden faces inside the ears (not in the mesh)
- the swing-bolt thread form (modeled plain at the measured diameter)

## Joints

- closes over two KF25 flange tapers and a QF25-100-SRV centering ring at the 4.0 mm face gap; the flank bears at its lip edge (clamp_contact clearance 0.000)
- wing nut hand tight (Leybold: 2 N m maximum); about 35 mm of radial room on +y to turn it
- closing: each half turns about its own hinge pin; the link lets the halves ride outward (animate_joint.py found 1.0 mm3 rim overlap without it)

## Datums

| Datum | Origin | Normal | Note |
|---|---|---|---|
| `mid_plane` | [0.0, 0.0, 0.0] | [0.0, 0.0, 1.0] | joint plane; the faces sit at -/+ kf.JOINT_GAP / 2; wing nut at the +y end |
| `joint_plane` | [0.0, 0.0, 0.0] | [0.0, 0.0, 1.0] |  |
| `wing_nut` | [23.3, 34.0, 0.0] | [1.0, 0.0, 0.0] | top of the wing nut's hub on the swing-bolt axis; the bolt runs along +x |
| `hinge` | [0.0, -30.0, 0.0] | [0.0, 0.0, 1.0] | hinge link center, pins along z |

## Sources

- <https://www.lesker.com/part/api/QF25-100-C.svg>: printed dimensions (schematic, not to scale) (high for the printed numbers)
- <https://www.lesker.com/flanges/hardware-kf-clamps-machined/part/qf25-100-c>: spec table and price (high)
- <https://www.lesker.com/inline3d/qf25-100-c.iv3d>: the maker's CAD as a tessellated mesh (Lesker's product-page 3D viewer; metadata names Lesker's STEP); measured and scored in /tmp only, never committed, uploaded or rendered for publication (high)
- [`kf_recon/measured.yaml`](../kf_recon/measured.yaml): every dimension measured on Lesker's CAD in stage S2, with its uncertainty (high)
- <https://www.leybold.com/content/dam/brands/leybold/downloads/catalogue-chapters-pdf/080_EN_Flange_Fittings.pdf>: another maker's ISO-KF rings (lip length 8, web 3.9), clamp envelopes (ring OD, lug length, width; 2 N m wing nut) and DN25 hose bend limits (pp. 11 to 27) (high (another maker))
- <https://www.youtube.com/watch?v=yZifIk3e-po>: 32-view turntable of the part (John Morris Group); silhouettes and feature points; frames in /tmp only (high for shape)
