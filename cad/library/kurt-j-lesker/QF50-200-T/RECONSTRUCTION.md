# QF50-200-T: KF50 tee, 304L stainless, 2 in. OD x 0.065 in. wall tube, center to face A = 2.76 in.

Reconstruction 12 of 18 (PR 40, 2026-12-10). Rebuilt from Lesker's printed dimensions, the ISO 2861 (KF) and ISO 1609 (ISO-K) standards and Lesker's own CAD, which the product page serves as a 3D-viewer mesh (<https://www.lesker.com/inline3d/qf50-200-t.iv3d>): it was measured and scored in `/tmp` and never committed, uploaded or rendered for publication. Method, sources and the family's results: [`../RECONSTRUCTION-KF-ISO.md`](../RECONSTRUCTION-KF-ISO.md). The numbers below are generated into [`part.yaml`](part.yaml) by [`../kf_recon/write_part_yaml.py`](../kf_recon/write_part_yaml.py) from `build.py`, [`../kf_recon/measured.yaml`](../kf_recon/measured.yaml) and the scores.

![render of the reconstruction](render.png)

Frame: center at the origin; run along z (faces at +-70.104), branch along -y. Units mm. Bounding box 74.93 x 107.57 x 140.21; volume 73222 mm3. Material: 304L stainless.

## Fit table

| Dimension | Model | u (mm) | Source | Confidence |
|---|---|---|---|---|
| center to face A | 70.104 | 0.010 | Lesker drawing 2.76 in.; mesh 70.104 | high |
| tube | 50.800 OD x 47.498 ID (2 x 0.065 in.) | 0.010 | Lesker's mesh and page | high |
| flanges | ring style KF50: bore 49.276, 51.054 x 1.270 socket | 0.010 | Lesker's mesh (P0001514) | high |

## Checks against printed numbers

| Check | Stated (mm) | Model (mm) | Difference | Mating | Source |
|---|---|---|---|---|---|
| center to face vs drawing (2.76 in.) | 70.104 | 70.104 | 0.00 % | yes | Lesker part page |

## Against Lesker's CAD (14 orthographic views, check mesh)

Silhouettes with through-holes kept, rasterized at the stated mm per pixel; the outline distance is the reprojection error of an orthographic view (both ways). Surface distance: 20k points on each surface to the other; median and 95th percentile.

| State | Registration | IoU mean | IoU min | Outline mean (mm) | Outline p95, worst view (mm) | Surface ours to CAD, median / p95 (mm) | CAD to ours, median / p95 (mm) |
|---|---|---|---|---|---|---|---|
| as built | ICP | 0.9979 | 0.9940 | 0.030 | 0.175 | 0.085 / 0.190 | 0.091 / 0.214 |

Per view (as built; 0.088 mm per pixel): +x 0.9998, -x 0.9998, +y 0.9957, -y 0.9940, +z 0.9950, -z 0.9950, (+,+,+) 0.9988, (+,+,-) 0.9990, (+,-,+) 0.9988, (+,-,-) 0.9989, (-,+,+) 0.9989, (-,+,-) 0.9987, (-,-,+) 0.9989, (-,-,-) 0.9988.

## Result

mean IoU 0.9979 (min 0.9940) against Lesker's CAD over 14 views.

Not faithful: none found at this resolution.

## Still guessed

- weld fillets (not in the CAD)

## Datums

| Datum | Origin | Normal | Note |
|---|---|---|---|
| `face_run_pos` | [0.0, 0.0, 70.104] | [0.0, 0.0, 1.0] |  |
| `face_run_neg` | [0.0, 0.0, -70.104] | [0.0, 0.0, -1.0] |  |
| `face_branch` | [0.0, -70.104, 0.0] | [0.0, -1.0, 0.0] |  |
| `center` | [0.0, 0.0, 0.0] | [0.0, 0.0, 1.0] |  |

## Sources

- <https://www.lesker.com/part/api/QF50-200-T.svg>: printed dimensions (schematic, not to scale) (high for the printed numbers)
- <https://www.lesker.com/flanges/fittings-kf-tees/part/qf50-200-t>: spec table and price (high)
- <https://www.lesker.com/inline3d/qf50-200-t.iv3d>: the maker's CAD as a tessellated mesh (Lesker's product-page 3D viewer; metadata names Lesker's STEP); measured and scored in /tmp only, never committed, uploaded or rendered for publication (high)
- [`kf_recon/measured.yaml`](../kf_recon/measured.yaml): every dimension measured on Lesker's CAD in stage S2, with its uncertainty (high)
- <https://www.lesker.com/newweb/flanges/flanges_technicalnotes_kf_1.cfm>: KF flange OD, ring-lip counterbore diameter and depth, 0.12 in. rim, 15 deg back taper, blank thickness and lip groove (Figure 6C) (high)
