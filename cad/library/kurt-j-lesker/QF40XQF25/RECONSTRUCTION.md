# QF40XQF25: Full reducing nipple, stainless, KF40 to KF25, 1.70 in. overall

Reconstruction 12 of 18 (PR 40, 2026-12-10). Rebuilt from Lesker's printed dimensions, the ISO 2861 (KF) and ISO 1609 (ISO-K) standards and Lesker's own CAD, which the product page serves as a 3D-viewer mesh (<https://www.lesker.com/inline3d/qf40xqf25.iv3d>): it was measured and scored in `/tmp` and never committed, uploaded or rendered for publication. Method, sources and the family's results: [`../RECONSTRUCTION-KF-ISO.md`](../RECONSTRUCTION-KF-ISO.md). The numbers below are generated into [`part.yaml`](part.yaml) by [`../kf_recon/write_part_yaml.py`](../kf_recon/write_part_yaml.py) from `build.py`, [`../kf_recon/measured.yaml`](../kf_recon/measured.yaml) and the scores.

![render of the reconstruction](render.png)

Frame: axis +z; the KF40 face at z = 0 (body toward -z), the KF25 face at z = -43.18. Units mm. Bounding box 54.99 x 54.99 x 43.18; volume 14693 mm3. Material: 304 stainless.

## Fit table

| Dimension | Model | u (mm) | Source | Confidence |
|---|---|---|---|---|
| overall length | 43.180 | 0.010 | Lesker drawing 1.70 in.; mesh 43.180 | high |
| KF40 end | lip-style plate: a 2.032-deep socket for the tube and a thin weld lip rising inside the counterbore | 0.010 | Lesker's mesh | high |
| KF25 end | integral flange on the tube | 0.010 | Lesker's mesh | high |
| bore | 22.225 | 0.010 | Lesker's mesh (welded tube ID) | high |

## Checks against printed numbers

| Check | Stated (mm) | Model (mm) | Difference | Mating | Source |
|---|---|---|---|---|---|
| overall length vs drawing (1.70 in.) | 43.180 | 43.180 | 0.00 % | yes | Lesker part page |

## Against Lesker's CAD (14 orthographic views, check mesh)

Silhouettes with through-holes kept, rasterized at the stated mm per pixel; the outline distance is the reprojection error of an orthographic view (both ways). Surface distance: 20k points on each surface to the other; median and 95th percentile.

| State | Registration | IoU mean | IoU min | Outline mean (mm) | Outline p95, worst view (mm) | Surface ours to CAD, median / p95 (mm) | CAD to ours, median / p95 (mm) |
|---|---|---|---|---|---|---|---|
| as built | ICP | 0.9984 | 0.9950 | 0.012 | 0.100 | 0.024 / 0.102 | 0.024 / 0.101 |

Per view (as built; 0.05 mm per pixel): +x 0.9950, -x 0.9951, +y 0.9999, -y 0.9999, +z 0.9976, -z 0.9976, (+,+,+) 0.9990, (+,+,-) 0.9990, (+,-,+) 0.9990, (+,-,-) 0.9991, (-,+,+) 0.9990, (-,+,-) 0.9990, (-,-,+) 0.9990, (-,-,-) 0.9990.

## Result

mean IoU 0.9984 (min 0.9950) against Lesker's CAD over 14 views.

Not faithful: none found at this resolution.

## Still guessed

- weld fillets (not in the CAD)

## Datums

| Datum | Origin | Normal | Note |
|---|---|---|---|
| `large_face` | [0.0, 0.0, 0.0] | [0.0, 0.0, 1.0] | KF40 face |
| `small_face` | [0.0, 0.0, -43.18] | [0.0, 0.0, -1.0] | KF25 face |

## Sources

- <https://www.lesker.com/part/api/QF40XQF25.svg>: printed dimensions (schematic, not to scale) (high for the printed numbers)
- <https://www.lesker.com/flanges/fittings-kf-nipples/part/qf40xqf25>: spec table and price (high)
- <https://www.lesker.com/inline3d/qf40xqf25.iv3d>: the maker's CAD as a tessellated mesh (Lesker's product-page 3D viewer; metadata names Lesker's STEP); measured and scored in /tmp only, never committed, uploaded or rendered for publication (high)
- [`kf_recon/measured.yaml`](../kf_recon/measured.yaml): every dimension measured on Lesker's CAD in stage S2, with its uncertainty (high)
- <https://www.lesker.com/newweb/flanges/flanges_technicalnotes_kf_1.cfm>: KF flange OD, ring-lip counterbore diameter and depth, 0.12 in. rim, 15 deg back taper, blank thickness and lip groove (Figure 6C) (high)
