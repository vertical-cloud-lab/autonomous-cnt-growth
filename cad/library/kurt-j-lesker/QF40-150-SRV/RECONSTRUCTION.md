# QF40-150-SRV: KF40 centering ring, 304 stainless, FKM (fluorocarbon) O-ring

Reconstruction 12 of 18 (PR 40, 2026-12-10). Rebuilt from Lesker's printed dimensions, the ISO 2861 (KF) and ISO 1609 (ISO-K) standards and Lesker's own CAD, which the product page serves as a 3D-viewer mesh (<https://www.lesker.com/inline3d/qf40-150-srv.iv3d>): it was measured and scored in `/tmp` and never committed, uploaded or rendered for publication. Method, sources and the family's results: [`../RECONSTRUCTION-KF-ISO.md`](../RECONSTRUCTION-KF-ISO.md). The numbers below are generated into [`part.yaml`](part.yaml) by [`../kf_recon/write_part_yaml.py`](../kf_recon/write_part_yaml.py) from `build.py`, [`../kf_recon/measured.yaml`](../kf_recon/measured.yaml) and the scores.

![render of the reconstruction](render.png)

Frame: joint axis +z, joint mid-plane z = 0 (the web's mid-plane); face_a and face_b at z = -+1.968. Units mm. Bounding box 54.38 x 54.38 x 8.00; volume 4804 mm3. Material: 304 stainless ring, FKM (Viton) O-ring.

## Fit table

| Dimension | Model | u (mm) | Source | Confidence |
|---|---|---|---|---|
| lip ID | 38.352 | 0.010 | Lesker's mesh | high |
| lip OD | 40.895 | 0.010 | Lesker's mesh | high |
| lip length | 8.000 | 0.010 | Lesker's mesh (8.001; 8.000 used so the lip clears 2.0 mm-deep standards counterbores); Leybold h = 8 | high |
| web thickness (the joint's face gap) | 3.937 | 0.010 | Lesker's mesh 0.155 in.; Leybold h1 3.9 | high |
| web OD | 42.386 | 0.010 | Lesker's mesh | high |
| O-ring groove in the web OD | 0.572 deep, R 2.41 | 0.050 | Lesker's QF25 and QF50 meshes; applied here by rule (Lesker's model for this size has a plain web) | medium |
| O-ring | AS568 cord 5.334, free ID 1.6 in.; installed squeezed to 3.897 (cross-section area kept) | 0.010 | Lesker's mesh (cord, center) and the AS568 table | high |

## Checks against printed numbers

| Check | Stated (mm) | Model (mm) | Difference | Mating | Source |
|---|---|---|---|---|---|
| lip ID vs Lesker's dimension A | 38.400 | 38.352 | -0.13 % | yes | Lesker part page |
| lip OD vs Lesker's dimension B | 40.900 | 40.895 | -0.01 % | yes | Lesker part page |
| web thickness vs Leybold h1 | 3.900 | 3.937 | 0.95 % | yes | Leybold p. 12 |
| lip length vs Leybold h | 8.000 | 8.000 | 0.00 % | no | Leybold p. 12 |

## Against Lesker's CAD (14 orthographic views, check mesh)

Silhouettes with through-holes kept, rasterized at the stated mm per pixel; the outline distance is the reprojection error of an orthographic view (both ways). Surface distance: 20k points on each surface to the other; median and 95th percentile.

| State | Registration | IoU mean | IoU min | Outline mean (mm) | Outline p95, worst view (mm) | Surface ours to CAD, median / p95 (mm) | CAD to ours, median / p95 (mm) |
|---|---|---|---|---|---|---|---|
| free O-ring (as sold) | ICP | 0.9521 | 0.9190 | 0.177 | 0.479 | 0.148 / 1.464 | 0.111 / 0.428 |
| metal ring only | ICP | 0.9700 | 0.9551 | 0.073 | 1.400 | 0.085 / 1.470 | 0.059 / 0.147 |

Per view (free O-ring (as sold); 0.05 mm per pixel): +x 0.9851, -x 0.9853, +y 0.9191, -y 0.9190, +z 0.9875, -z 0.9875, (+,+,+) 0.9436, (+,+,-) 0.9417, (+,-,+) 0.9428, (+,-,-) 0.9446, (-,+,+) 0.9448, (-,+,-) 0.9428, (-,-,+) 0.9420, (-,-,-) 0.9437.

Per view (metal ring only; 0.05 mm per pixel): +x 0.9602, -x 0.9597, +y 0.9581, -y 0.9587, +z 0.9551, -z 0.9551, (+,+,+) 0.9796, (+,+,-) 0.9792, (+,-,+) 0.9787, (+,-,-) 0.9793, (-,+,+) 0.9789, (-,+,-) 0.9789, (-,-,+) 0.9794, (-,-,-) 0.9793.

## Result

Lesker's printed A and B within 0.13 %; mean IoU 0.9700 (metal) and 0.9521 (with O-ring) against Lesker's CAD.

Not faithful: Lesker's model draws the O-ring at its free 1.6 in. ID, through the metal web (an overlap no real ring has); ours sits it on the groove bottom, so its OD is larger by the stretch.

## Still guessed

- the O-ring's installed shape (a stadium of the same area; real squeeze bulges)
- the lip's lead-in rounds (0.25) and the lip-to-web fillet (0.15 used so the ring clears the flanges' counterbore edges)
- the web groove (by rule from KF25 and KF50)

## Joints

- sits between two KF40 flanges: the lip in both 2.667-deep counterbores, the web sets the 3.937 face gap (models use 4.0, _kf.JOINT_GAP)
- build(installed=True) is the squeezed O-ring assemblies use; installed=False is the free cord (it overlaps the faces of a closed joint)

## Datums

| Datum | Origin | Normal | Note |
|---|---|---|---|
| `mid_plane` | [0.0, 0.0, 0.0] | [0.0, 0.0, 1.0] | joint plane |
| `joint_plane` | [0.0, 0.0, 0.0] | [0.0, 0.0, 1.0] |  |
| `face_a` | [0.0, 0.0, -2.0] | [0.0, 0.0, -1.0] | flange face; kf.JOINT_GAP is the subsystem models' 4.0 until they adopt the 3.937 web |
| `face_b` | [0.0, 0.0, 2.0] | [0.0, 0.0, 1.0] |  |

Animation: https://www.youtube.com/watch?v=DSh0u9FwRlE (unlisted; kf_recon/animate_joint.py, motion-checked).

## Sources

- <https://www.lesker.com/part/api/QF40-150-SRV.svg>: printed dimensions (schematic, not to scale) (high for the printed numbers)
- <https://www.lesker.com/flanges/hardware-kf-centering-rings/part/qf40-150-srv>: spec table and price (high)
- <https://www.lesker.com/inline3d/qf40-150-srv.iv3d>: the maker's CAD as a tessellated mesh (Lesker's product-page 3D viewer; metadata names Lesker's STEP); measured and scored in /tmp only, never committed, uploaded or rendered for publication (high)
- [`kf_recon/measured.yaml`](../kf_recon/measured.yaml): every dimension measured on Lesker's CAD in stage S2, with its uncertainty (high)
- <https://www.leybold.com/content/dam/brands/leybold/downloads/catalogue-chapters-pdf/080_EN_Flange_Fittings.pdf>: another maker's ISO-KF rings (lip length 8, web 3.9), clamp envelopes (ring OD, lug length, width; 2 N m wing nut) and DN25 hose bend limits (pp. 11 to 27) (high (another maker))
- <https://www.lesker.com/newweb/flanges/flanges_technicalnotes_kf_1.cfm>: KF flange OD, ring-lip counterbore diameter and depth, 0.12 in. rim, 15 deg back taper, blank thickness and lip groove (Figure 6C) (high)
