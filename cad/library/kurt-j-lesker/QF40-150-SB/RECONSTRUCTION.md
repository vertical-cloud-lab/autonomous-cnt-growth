# QF40-150-SB: Blank flange, stainless, KF40, 0.20 in. thick

Reconstruction 12 of 18 (PR 40, 2026-12-10). Rebuilt from Lesker's printed dimensions, the ISO 2861 (KF) and ISO 1609 (ISO-K) standards and Lesker's own CAD, which the product page serves as a 3D-viewer mesh (<https://www.lesker.com/inline3d/qf40-150-sb.iv3d>): it was measured and scored in `/tmp` and never committed, uploaded or rendered for publication. Method, sources and the family's results: [`../RECONSTRUCTION-KF-ISO.md`](../RECONSTRUCTION-KF-ISO.md). The numbers below are generated into [`part.yaml`](part.yaml) by [`../kf_recon/write_part_yaml.py`](../kf_recon/write_part_yaml.py) from `build.py`, [`../kf_recon/measured.yaml`](../kf_recon/measured.yaml) and the scores.

![render of the reconstruction](render.png)

Frame: the KF40 face at z = 0 facing +z; back face at z = -5.08. Units mm. Bounding box 54.99 x 54.99 x 5.08; volume 9840 mm3. Material: 304 stainless.

## Fit table

| Dimension | Model | u (mm) | Source | Confidence |
|---|---|---|---|---|
| thickness | 5.080 | 0.010 | Lesker KF note: 0.20 in.; mesh 5.080 | high |
| OD | 54.991 | 0.010 | Lesker's mesh (the page prints 2.16 in., 54.86) | high |
| lip groove | 35.052 ID, 41.402 OD, 2.667 deep | 0.010 | Lesker KF note Figure 6C (1.38 in.) and mesh | high |

## Checks against printed numbers

| Check | Stated (mm) | Model (mm) | Difference | Mating | Source |
|---|---|---|---|---|---|
| thickness vs KF note (0.20 in.) | 5.080 | 5.080 | 0.00 % | yes | Lesker KF note |
| OD vs page (2.16 in.) | 54.864 | 54.991 | 0.23 % | yes | Lesker part page |

## Against Lesker's CAD (14 orthographic views, check mesh)

Silhouettes with through-holes kept, rasterized at the stated mm per pixel; the outline distance is the reprojection error of an orthographic view (both ways). Surface distance: 20k points on each surface to the other; median and 95th percentile.

| State | Registration | IoU mean | IoU min | Outline mean (mm) | Outline p95, worst view (mm) | Surface ours to CAD, median / p95 (mm) | CAD to ours, median / p95 (mm) |
|---|---|---|---|---|---|---|---|
| as built | ICP | 0.9988 | 0.9958 | 0.007 | 0.050 | 0.005 / 0.133 | 0.005 / 0.132 |

Per view (as built; 0.05 mm per pixel): +x 0.9958, -x 0.9959, +y 0.9995, -y 0.9996, +z 0.9993, -z 0.9993, (+,+,+) 0.9991, (+,+,-) 0.9992, (+,-,+) 0.9992, (+,-,-) 0.9990, (-,+,+) 0.9990, (-,+,-) 0.9993, (-,-,+) 0.9991, (-,-,-) 0.9991.

## Result

mean IoU 0.9988 (min 0.9958) against Lesker's CAD over 14 views.

Not faithful: none found at this resolution.

## Still guessed

- nothing beyond the CAD's own facet sag

## Datums

| Datum | Origin | Normal | Note |
|---|---|---|---|
| `face` | [0.0, 0.0, 0.0] | [0.0, 0.0, 1.0] | KF40 face |
| `back` | [0.0, 0.0, -5.08] | [0.0, 0.0, -1.0] | back face |

Animation: https://www.youtube.com/watch?v=DSh0u9FwRlE (unlisted; kf_recon/animate_joint.py, motion-checked).

## Sources

- <https://www.lesker.com/part/api/QF40-150-SB.svg>: printed dimensions (schematic, not to scale) (high for the printed numbers)
- <https://www.lesker.com/flanges/flanges-kf-blank/part/qf40-150-sb>: spec table and price (high)
- <https://www.lesker.com/inline3d/qf40-150-sb.iv3d>: the maker's CAD as a tessellated mesh (Lesker's product-page 3D viewer; metadata names Lesker's STEP); measured and scored in /tmp only, never committed, uploaded or rendered for publication (high)
- [`kf_recon/measured.yaml`](../kf_recon/measured.yaml): every dimension measured on Lesker's CAD in stage S2, with its uncertainty (high)
- <https://www.lesker.com/newweb/flanges/flanges_technicalnotes_kf_1.cfm>: KF flange OD, ring-lip counterbore diameter and depth, 0.12 in. rim, 15 deg back taper, blank thickness and lip groove (Figure 6C) (high)
