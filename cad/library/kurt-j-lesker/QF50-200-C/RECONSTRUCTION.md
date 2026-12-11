# QF50-200-C: KF50 (ISO NW50) clamp, cast aluminum, hinged, wing nut

Reconstruction 12 of 18 (PR 40, 2026-12-10). Rebuilt from Lesker's printed dimensions, the ISO 2861 (KF) and ISO 1609 (ISO-K) standards and Lesker's own CAD, which the product page serves as a 3D-viewer mesh (<https://www.lesker.com/inline3d/qf50-200-c.iv3d>): it was measured and scored in `/tmp` and never committed, uploaded or rendered for publication. Method, sources and the family's results: [`../RECONSTRUCTION-KF-ISO.md`](../RECONSTRUCTION-KF-ISO.md). The numbers below are generated into [`part.yaml`](part.yaml) by [`../kf_recon/write_part_yaml.py`](../kf_recon/write_part_yaml.py) from `build.py`, [`../kf_recon/measured.yaml`](../kf_recon/measured.yaml) and the scores.

![render of the reconstruction](render.png)

Frame: joint axis +z, joint mid-plane z = 0; wing nut and swing bolt on +y (bolt along +x, nut on +x), hinge on -y; the two halves split by the plane x = 0. Lesker's file frame is this one turned +90 deg about z. Units mm. Bounding box 91.97 x 120.77 x 20.00; volume 62854 mm3. Material: cast aluminum (clamp), stainless or zinc-plated steel (bolt, pins, washer, wing nut).

## Fit table

| Dimension | Model | u (mm) | Source | Confidence |
|---|---|---|---|---|
| ring OD | 91.970 | 0.030 | Lesker's QF50-200-C model (detailed) | high |
| ring width (along the joint axis) | 20.000 | 0.030 | Lesker's QF50-200-C model (detailed) | high |
| groove lip diameter (where the flank bears) | 62.000 | 0.030 | Lesker's QF50-200-C model (detailed) | high |
| groove bottom diameter | 80.000 | 0.030 | Lesker's QF50-200-C model (detailed) | high |
| groove flank angle | 14.5 deg (+-0.2) | - | QF16 and QF50 meshes, slope 0.2586 on both; flange taper 15 deg, so the flank bears at its lip edge | high |
| hinge pins (two, through a link) | 3.24 dia., 17.00 apart, 48.30 from the axis | 0.030 | Lesker's QF50-200-C model (detailed) | high |
| swing-bolt pivot | 50.70 from the axis, 8.50 off the split plane | 0.030 | Lesker's QF50-200-C model (detailed) | high |
| wing nut | hub 10.93 to 8.71 dia., 10.00 tall; wings to 23.50 above the washer | 0.030 | Lesker's QF50-200-C model (detailed) | high |

## Checks against printed numbers

| Check | Stated (mm) | Model (mm) | Difference | Mating | Source |
|---|---|---|---|---|---|
| ring OD vs Leybold clamping ring a (KF50) | 92.000 | 91.970 | -0.03 % | no | Leybold p. 15 (another maker) |
| length over the lugs vs Leybold b | 113.000 | 113.000 | 0.00 % | no | Leybold p. 15 (another maker) |
| width vs Leybold c | 20.000 | 20.000 | 0.00 % | no | Leybold p. 15 (another maker) |

## Against Lesker's CAD (14 orthographic views, check mesh)

Silhouettes with through-holes kept, rasterized at the stated mm per pixel; the outline distance is the reprojection error of an orthographic view (both ways). Surface distance: 20k points on each surface to the other; median and 95th percentile.

| State | Registration | IoU mean | IoU min | Outline mean (mm) | Outline p95, worst view (mm) | Surface ours to CAD, median / p95 (mm) | CAD to ours, median / p95 (mm) |
|---|---|---|---|---|---|---|---|
| as built (4.0 mm seat gap) | Lesker's frame (known turn) | 0.9906 | 0.9865 | 0.102 | 0.482 | 0.027 / 0.637 | 0.020 / 0.610 |

Per view (as built (4.0 mm seat gap); 0.075 mm per pixel): +x 0.9999, -x 0.9999, +y 0.9990, -y 0.9990, +z 0.9869, -z 0.9872, (+,+,+) 0.9866, (+,+,-) 0.9866, (+,-,+) 0.9878, (+,-,-) 0.9877, (-,+,+) 0.9876, (-,+,-) 0.9877, (-,-,+) 0.9865, (-,-,-) 0.9865.

## Result

mean IoU 0.9906 against Lesker's CAD over 14 views.

Not faithful: Lesker draws the clamp 0.10 to 0.17 mm deeper (fully closed); ours bears on both tapers at the 4.0 mm face gap.

## Still guessed

- the casting's draft and the hidden faces inside the ears (not in the mesh)
- the swing-bolt thread form (modeled plain at the measured diameter)

## Joints

- closes over two KF50 flange tapers and a QF50-200-SRV centering ring at the 4.0 mm face gap; the flank bears at its lip edge (clamp_contact clearance 0.000)
- wing nut hand tight (Leybold: 2 N m maximum); about 35 mm of radial room on +y to turn it
- closing: each half turns about its own hinge pin; the link lets the halves ride outward (animate_joint.py found 1.0 mm3 rim overlap without it)

## Datums

| Datum | Origin | Normal | Note |
|---|---|---|---|
| `mid_plane` | [0.0, 0.0, 0.0] | [0.0, 0.0, 1.0] | joint plane; the faces sit at -/+ kf.JOINT_GAP / 2; wing nut at the +y end |
| `joint_plane` | [0.0, 0.0, 0.0] | [0.0, 0.0, 1.0] |  |
| `wing_nut` | [28.0, 50.7, 0.0] | [1.0, 0.0, 0.0] | top of the wing nut's hub on the swing-bolt axis; the bolt runs along +x |
| `hinge` | [0.0, -48.3, 0.0] | [0.0, 0.0, 1.0] | hinge link center, pins along z |

## Sources

- <https://www.lesker.com/part/api/QF50-200-C.svg>: printed dimensions (schematic, not to scale) (high for the printed numbers)
- <https://www.lesker.com/flanges/hardware-kf-clamps-machined/part/qf50-200-c>: spec table and price (high)
- <https://www.lesker.com/inline3d/qf50-200-c.iv3d>: the maker's CAD as a tessellated mesh (Lesker's product-page 3D viewer; metadata names Lesker's STEP); measured and scored in /tmp only, never committed, uploaded or rendered for publication (high)
- [`kf_recon/measured.yaml`](../kf_recon/measured.yaml): every dimension measured on Lesker's CAD in stage S2, with its uncertainty (high)
- <https://www.leybold.com/content/dam/brands/leybold/downloads/catalogue-chapters-pdf/080_EN_Flange_Fittings.pdf>: another maker's ISO-KF rings (lip length 8, web 3.9), clamp envelopes (ring OD, lug length, width; 2 N m wing nut) and DN25 hose bend limits (pp. 11 to 27) (high (another maker))
