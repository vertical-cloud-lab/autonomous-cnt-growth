# QF25-100-SRV: Centering ring, stainless, KF25, FKM O-ring

Reconstruction 12 of 18 (PR 40, 2026-12-10). Rebuilt from Lesker's printed dimensions, the ISO 2861 (KF) and ISO 1609 (ISO-K) standards and Lesker's own CAD, which the product page serves as a 3D-viewer mesh (<https://www.lesker.com/inline3d/qf25-100-srv.iv3d>): it was measured and scored in `/tmp` and never committed, uploaded or rendered for publication. Method, sources and the family's results: [`../RECONSTRUCTION-KF-ISO.md`](../RECONSTRUCTION-KF-ISO.md). The numbers below are generated into [`part.yaml`](part.yaml) by [`../kf_recon/write_part_yaml.py`](../kf_recon/write_part_yaml.py) from `build.py`, [`../kf_recon/measured.yaml`](../kf_recon/measured.yaml) and the scores.

![render of the reconstruction](render.png)

Frame: joint axis +z, joint mid-plane z = 0 (the web's mid-plane); face_a and face_b at z = -+1.968. Units mm. Bounding box 42.02 x 42.02 x 8.00; volume 3829 mm3. Material: 304 stainless ring, FKM (Viton) O-ring.

## Fit table

| Dimension | Model | u (mm) | Source | Confidence |
|---|---|---|---|---|
| lip ID | 23.494 | 0.010 | Lesker's mesh | high |
| lip OD | 26.036 | 0.010 | Lesker's mesh | high |
| lip length | 8.000 | 0.010 | Lesker's mesh (8.001; 8.000 used so the lip clears 2.0 mm-deep standards counterbores); Leybold h = 8 | high |
| web thickness (the joint's face gap) | 3.937 | 0.010 | Lesker's mesh 0.155 in.; Leybold h1 3.9 | high |
| web OD | 30.028 | 0.010 | Lesker's mesh | high |
| O-ring groove in the web OD | 0.572 deep, R 2.41 | 0.050 | Lesker's QF25 and QF50 meshes | high |
| O-ring | AS568 cord 5.334, free ID 1.1 in.; installed squeezed to 3.897 (cross-section area kept) | 0.010 | Lesker's mesh (cord, center) and the AS568 table | high |

## Checks against printed numbers

| Check | Stated (mm) | Model (mm) | Difference | Mating | Source |
|---|---|---|---|---|---|
| lip ID vs Lesker's dimension A | 23.600 | 23.494 | -0.45 % | yes | Lesker part page |
| lip OD vs Lesker's dimension B | 26.000 | 26.036 | 0.14 % | yes | Lesker part page |
| web thickness vs Leybold h1 | 3.900 | 3.937 | 0.95 % | yes | Leybold p. 12 |
| lip length vs Leybold h | 8.000 | 8.000 | 0.00 % | no | Leybold p. 12 |

## Against Lesker's CAD (14 orthographic views, check mesh)

Silhouettes with through-holes kept, rasterized at the stated mm per pixel; the outline distance is the reprojection error of an orthographic view (both ways). Surface distance: 20k points on each surface to the other; median and 95th percentile.

| State | Registration | IoU mean | IoU min | Outline mean (mm) | Outline p95, worst view (mm) | Surface ours to CAD, median / p95 (mm) | CAD to ours, median / p95 (mm) |
|---|---|---|---|---|---|---|---|
| free O-ring (as sold) | ICP | 0.9845 | 0.9760 | 0.059 | 0.180 | 0.045 / 0.132 | 0.045 / 0.130 |
| metal ring only | ICP | 0.9852 | 0.9690 | 0.035 | 0.110 | 0.039 / 0.103 | 0.039 / 0.106 |

Per view (free O-ring (as sold); 0.05 mm per pixel): +x 0.9938, -x 0.9939, +y 0.9760, -y 0.9760, +z 0.9972, -z 0.9971, (+,+,+) 0.9809, (+,+,-) 0.9812, (+,-,+) 0.9810, (+,-,-) 0.9809, (-,+,+) 0.9810, (-,+,-) 0.9810, (-,-,+) 0.9811, (-,-,-) 0.9810.

Per view (metal ring only; 0.05 mm per pixel): +x 0.9963, -x 0.9963, +y 0.9690, -y 0.9698, +z 0.9971, -z 0.9967, (+,+,+) 0.9835, (+,+,-) 0.9834, (+,-,+) 0.9835, (+,-,-) 0.9835, (-,+,+) 0.9836, (-,+,-) 0.9837, (-,-,+) 0.9832, (-,-,-) 0.9834.

## Result

Lesker's printed A and B within 0.45 %; mean IoU 0.9852 (metal) and 0.9845 (with O-ring) against Lesker's CAD.

Not faithful: Lesker's model stretches the O-ring onto the groove bottom, as ours does.

## Still guessed

- the O-ring's installed shape (a stadium of the same area; real squeeze bulges)
- the lip's lead-in rounds (0.25) and the lip-to-web fillet (0.15 used so the ring clears the flanges' counterbore edges)

## Joints

- sits between two KF25 flanges: the lip in both 2.667-deep counterbores, the web sets the 3.937 face gap (models use 4.0, _kf.JOINT_GAP)
- build(installed=True) is the squeezed O-ring assemblies use; installed=False is the free cord (it overlaps the faces of a closed joint)

## Datums

| Datum | Origin | Normal | Note |
|---|---|---|---|
| `mid_plane` | [0.0, 0.0, 0.0] | [0.0, 0.0, 1.0] | joint plane |
| `joint_plane` | [0.0, 0.0, 0.0] | [0.0, 0.0, 1.0] |  |
| `face_a` | [0.0, 0.0, -2.0] | [0.0, 0.0, -1.0] | flange face; kf.JOINT_GAP is the subsystem models' 4.0 until they adopt the 3.937 web |
| `face_b` | [0.0, 0.0, 2.0] | [0.0, 0.0, 1.0] |  |

## Sources

- <https://www.lesker.com/part/api/QF25-100-SRV.svg>: printed dimensions (schematic, not to scale) (high for the printed numbers)
- <https://www.lesker.com/flanges/hardware-kf-centeringrings/part/qf25-100-srv>: spec table and price (high)
- <https://www.lesker.com/inline3d/qf25-100-srv.iv3d>: the maker's CAD as a tessellated mesh (Lesker's product-page 3D viewer; metadata names Lesker's STEP); measured and scored in /tmp only, never committed, uploaded or rendered for publication (high)
- [`kf_recon/measured.yaml`](../kf_recon/measured.yaml): every dimension measured on Lesker's CAD in stage S2, with its uncertainty (high)
- <https://www.leybold.com/content/dam/brands/leybold/downloads/catalogue-chapters-pdf/080_EN_Flange_Fittings.pdf>: another maker's ISO-KF rings (lip length 8, web 3.9), clamp envelopes (ring OD, lug length, width; 2 N m wing nut) and DN25 hose bend limits (pp. 11 to 27) (high (another maker))
- <https://www.lesker.com/newweb/flanges/flanges_technicalnotes_kf_1.cfm>: KF flange OD, ring-lip counterbore diameter and depth, 0.12 in. rim, 15 deg back taper, blank thickness and lip groove (Figure 6C) (high)
