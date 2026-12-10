# QF63-SAVR: ISO63 centering ring, stainless inner ring, aluminum outer ring, FKM O-ring

Reconstruction 12 of 18 (PR 40, 2026-12-10). Rebuilt from Lesker's printed dimensions, the ISO 2861 (KF) and ISO 1609 (ISO-K) standards and Lesker's own CAD, which the product page serves as a 3D-viewer mesh (<https://www.lesker.com/inline3d/qf63-savr.iv3d>): it was measured and scored in `/tmp` and never committed, uploaded or rendered for publication. Method, sources and the family's results: [`../RECONSTRUCTION-KF-ISO.md`](../RECONSTRUCTION-KF-ISO.md). The numbers below are generated into [`part.yaml`](part.yaml) by [`../kf_recon/write_part_yaml.py`](../kf_recon/write_part_yaml.py) from `build.py`, [`../kf_recon/measured.yaml`](../kf_recon/measured.yaml) and the scores.

![render of the reconstruction](render.png)

Frame: joint axis +z, mid-plane z = 0; face_a and face_b at -+1.957. Units mm. Bounding box 95.00 x 95.00 x 7.92; volume 14566 mm3. Material: 304 stainless inner ring, aluminum outer ring, FKM O-ring.

## Fit table

| Dimension | Model | u (mm) | Source | Confidence |
|---|---|---|---|---|
| lip OD | 69.596 | 0.010 | Lesker's mesh (Table 1 prints 70 nominal) | high |
| lip ID | 66.802 | 0.010 | Lesker's mesh and ISO note Table 1 (66.8) | high |
| web thickness (the ISO joint's gap) | 3.914 | 0.010 | Lesker's mesh; Table 1 0.154 in. | high |
| outer ring OD | 94.996 | 0.010 | Lesker's mesh | high |
| inner web OD and outer ring ID | 75.80, 87.60 | 0.500 | rule: the O-ring squeezed to the web fills 98 % of the gland (Lesker's model is one merged shell there) | medium |
| O-ring | AS568-336 (O-V336), cord 5.334, center 81.686 | 0.020 | Lesker's mesh | high |

## Checks against printed numbers

| Check | Stated (mm) | Model (mm) | Difference | Mating | Source |
|---|---|---|---|---|---|
| lip ID vs ISO note Table 1 (2.63 in.) | 66.802 | 66.802 | 0.00 % | yes | Lesker ISO note |
| web vs Table 1 (0.154 in.) | 3.912 | 3.914 | 0.06 % | yes | Lesker ISO note |
| lip OD vs F0450XQF63 counterbore 70.004 (fits) | 70.004 | 69.596 | -0.58 % | yes | reconstruction 11 |

## Against Lesker's CAD (14 orthographic views, check mesh)

Silhouettes with through-holes kept, rasterized at the stated mm per pixel; the outline distance is the reprojection error of an orthographic view (both ways). Surface distance: 20k points on each surface to the other; median and 95th percentile.

| State | Registration | IoU mean | IoU min | Outline mean (mm) | Outline p95, worst view (mm) | Surface ours to CAD, median / p95 (mm) | CAD to ours, median / p95 (mm) |
|---|---|---|---|---|---|---|---|
| free O-ring | ICP | 0.9920 | 0.9634 | 0.408 | 4.909 | 0.050 / 1.586 | 0.022 / 0.282 |

Per view (free O-ring; 0.059 mm per pixel): +x 0.9634, -x 0.9634, +y 0.9976, -y 0.9971, +z 0.9923, -z 0.9929, (+,+,+) 0.9978, (+,+,-) 0.9978, (+,-,+) 0.9975, (+,-,-) 0.9977, (-,+,+) 0.9976, (-,+,-) 0.9976, (-,-,+) 0.9978, (-,-,-) 0.9979.

## Result

mean IoU 0.9920 (min 0.9634) against Lesker's CAD over 14 views.

Not faithful: end-on IoU 0.963: the free O-ring leaves two 0.28 mm see-through rings, to the inner web and to the outer ring's ID, that Lesker's model hides in one merged shell; elsewhere none found.

## Still guessed

- the inner web OD and the outer ring ID (inside the merged O-ring shell of Lesker's model)

## Hand-offs for integration

- standards/vacuum_flanges.py ISO['ISO63']['gap'] is 8.0; the ring's web is 3.914 (the claw lift then drops from 4.64 to 0.55)

## Datums

| Datum | Origin | Normal | Note |
|---|---|---|---|
| `mid_plane` | [0.0, 0.0, 0.0] | [0.0, 0.0, 1.0] | installed between ISO63 faces at z = -gap/2 and +gap/2 |
| `face_a` | [0.0, 0.0, -1.957] | [0.0, 0.0, -1.0] | web face (closed joint) |
| `face_b` | [0.0, 0.0, 1.957] | [0.0, 0.0, 1.0] | web face (closed joint) |

## Sources

- <https://www.lesker.com/part/api/QF63-SAVR.svg>: printed dimensions (schematic, not to scale) (high for the printed numbers)
- <https://www.lesker.com/flanges/hardware-iso-centeringrings/part/qf63-savr>: spec table and price (high)
- <https://www.lesker.com/inline3d/qf63-savr.iv3d>: the maker's CAD as a tessellated mesh (Lesker's product-page 3D viewer; metadata names Lesker's STEP); measured and scored in /tmp only, never committed, uploaded or rendered for publication (high)
- [`kf_recon/measured.yaml`](../kf_recon/measured.yaml): every dimension measured on Lesker's CAD in stage S2, with its uncertainty (high)
- <https://www.lesker.com/newweb/flanges/flanges_technicalnotes_iso_1.cfm>: ISO centering ring (Table 1: ISO63 lip OD 2.756, ID 2.63, thickness 0.154 in.), ISO-K flange (Table 2) and ISO-F bolt circle (Table 3) (high)
- <https://www.idealvac.com/files/literature/19_Pfeiffer_Adixen_Alcatel_Vacuum_Components_Flanges_And_Fittings.pdf>: another maker's clamp envelope, ISO-K DN63 flange, ring and single claw (M8, 35 and 23.5 mm) (high (another maker))
