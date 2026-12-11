# QF40-150-6X: 6-way cross, 304L stainless, KF40 flanges, 1.5 in. OD tube, 2.56 in. center to face

Reconstruction 12 of 18 (PR 40, 2026-12-10). Rebuilt from Lesker's printed dimensions, the ISO 2861 (KF) and ISO 1609 (ISO-K) standards and Lesker's own CAD, which the product page serves as a 3D-viewer mesh (<https://www.lesker.com/inline3d/qf40-150-6x.iv3d>): it was measured and scored in `/tmp` and never committed, uploaded or rendered for publication. Method, sources and the family's results: [`../RECONSTRUCTION-KF-ISO.md`](../RECONSTRUCTION-KF-ISO.md). The numbers below are generated into [`part.yaml`](part.yaml) by [`../kf_recon/write_part_yaml.py`](../kf_recon/write_part_yaml.py) from `build.py`, [`../kf_recon/measured.yaml`](../kf_recon/measured.yaml) and the scores.

![render of the reconstruction](render.png)

Frame: center at the origin; six KF40 faces at +-65.024 on x, y and z. Units mm. Bounding box 130.05 x 130.05 x 130.05; volume 78448 mm3. Material: 304L stainless.

## Fit table

| Dimension | Model | u (mm) | Source | Confidence |
|---|---|---|---|---|
| center to face | 65.024 | 0.010 | Lesker drawing 2.56 in.; mesh 65.024 | high |
| tube | 38.100 OD x 34.798 ID (1.5 x 0.065 in.) | 0.010 | Lesker's mesh | high |
| flanges | ring style: bore 36.449 for 1.143, then a 38.354 x 1.270 socket for the tube | 0.010 | Lesker's mesh (P0001506) | high |

## Checks against printed numbers

| Check | Stated (mm) | Model (mm) | Difference | Mating | Source |
|---|---|---|---|---|---|
| center to face vs drawing (2.56 in.) | 65.024 | 65.024 | 0.00 % | yes | Lesker part page |

## Against Lesker's CAD (14 orthographic views, check mesh)

Silhouettes with through-holes kept, rasterized at the stated mm per pixel; the outline distance is the reprojection error of an orthographic view (both ways). Surface distance: 20k points on each surface to the other; median and 95th percentile.

| State | Registration | IoU mean | IoU min | Outline mean (mm) | Outline p95, worst view (mm) | Surface ours to CAD, median / p95 (mm) | CAD to ours, median / p95 (mm) |
|---|---|---|---|---|---|---|---|
| as built | ICP | 0.9968 | 0.9960 | 0.043 | 0.163 | 0.069 / 0.142 | 0.068 / 0.142 |

Per view (as built; 0.081 mm per pixel): +x 0.9964, -x 0.9965, +y 0.9967, -y 0.9968, +z 0.9960, -z 0.9961, (+,+,+) 0.9971, (+,+,-) 0.9971, (+,-,+) 0.9971, (+,-,-) 0.9971, (-,+,+) 0.9971, (-,+,-) 0.9970, (-,-,+) 0.9970, (-,-,-) 0.9970.

## Result

mean IoU 0.9968 (min 0.9960) against Lesker's CAD over 14 views.

Not faithful: none found at this resolution.

## Still guessed

- the inside intersection of the six tubes (modeled as plain cylinder cuts; welds not in the CAD)

## Datums

| Datum | Origin | Normal | Note |
|---|---|---|---|
| `port_+x` | [65.024, 0.0, 0.0] | [1.0, 0.0, 0.0] | KF40 face |
| `port_-x` | [-65.024, 0.0, 0.0] | [-1.0, 0.0, 0.0] | KF40 face |
| `port_+y` | [0.0, 65.024, 0.0] | [0.0, 1.0, 0.0] | KF40 face |
| `port_-y` | [0.0, -65.024, 0.0] | [0.0, -1.0, 0.0] | KF40 face |
| `port_+z` | [0.0, 0.0, 65.024] | [0.0, 0.0, 1.0] | KF40 face |
| `port_-z` | [0.0, 0.0, -65.024] | [0.0, 0.0, -1.0] | KF40 face |

Animation: https://www.youtube.com/watch?v=DSh0u9FwRlE (unlisted; kf_recon/animate_joint.py, motion-checked).

## Sources

- <https://www.lesker.com/part/api/QF40-150-6X.svg>: printed dimensions (schematic, not to scale) (high for the printed numbers)
- <https://www.lesker.com/flanges/fittings-kf-crosses/part/qf40-150-6x>: spec table and price (high)
- <https://www.lesker.com/inline3d/qf40-150-6x.iv3d>: the maker's CAD as a tessellated mesh (Lesker's product-page 3D viewer; metadata names Lesker's STEP); measured and scored in /tmp only, never committed, uploaded or rendered for publication (high)
- [`kf_recon/measured.yaml`](../kf_recon/measured.yaml): every dimension measured on Lesker's CAD in stage S2, with its uncertainty (high)
- <https://www.lesker.com/newweb/flanges/flanges_technicalnotes_kf_1.cfm>: KF flange OD, ring-lip counterbore diameter and depth, 0.12 in. rim, 15 deg back taper, blank thickness and lip groove (Figure 6C) (high)
