# QF50XQF40: Full reducing nipple, KF50 to KF40, 304L stainless, 1.5 in. OD tube

Reconstruction 12 of 18 (PR 40, 2026-12-10). Rebuilt from Lesker's printed dimensions, the ISO 2861 (KF) and ISO 1609 (ISO-K) standards and Lesker's own CAD, which the product page serves as a 3D-viewer mesh (<https://www.lesker.com/inline3d/qf50xqf40.iv3d>): it was measured and scored in `/tmp` and never committed, uploaded or rendered for publication. Method, sources and the family's results: [`../RECONSTRUCTION-KF-ISO.md`](../RECONSTRUCTION-KF-ISO.md). The numbers below are generated into [`part.yaml`](part.yaml) by [`../kf_recon/write_part_yaml.py`](../kf_recon/write_part_yaml.py) from `build.py`, [`../kf_recon/measured.yaml`](../kf_recon/measured.yaml) and the scores.

![render of the reconstruction](render.png)

Frame: axis +z; the KF50 face at z = 0 (body toward +z), the KF40 face at z = L = 43.18. Units mm. Bounding box 74.93 x 74.93 x 43.18; volume 27341 mm3. Material: 304L stainless.

## Fit table

| Dimension | Model | u (mm) | Source | Confidence |
|---|---|---|---|---|
| overall length | 43.180 | 0.010 | Lesker drawing 1.70 in. (Lesker's CAD is 39.878: they disagree) | medium |
| bore | 33.909 | 0.010 | drawing: 1.5 in. OD x 0.083 in. wall tube (Lesker's CAD 34.798, 0.065 wall) | medium |
| KF40 end | ring-style plate (bore 36.449, 1.270-deep socket) | 0.010 | Lesker's mesh | high |
| KF50 end | lip-style plate, 5.08 thick | 0.010 | Lesker's mesh | high |

## Checks against printed numbers

| Check | Stated (mm) | Model (mm) | Difference | Mating | Source |
|---|---|---|---|---|---|
| overall length vs drawing (1.70 in.) | 43.180 | 43.180 | 0.00 % | yes | Lesker part page |
| overall length vs Lesker's CAD | 39.878 | 43.180 | 8.28 % | yes | Lesker's mesh |

## Against Lesker's CAD (14 orthographic views, check mesh)

Silhouettes with through-holes kept, rasterized at the stated mm per pixel; the outline distance is the reprojection error of an orthographic view (both ways). Surface distance: 20k points on each surface to the other; median and 95th percentile.

| State | Registration | IoU mean | IoU min | Outline mean (mm) | Outline p95, worst view (mm) | Surface ours to CAD, median / p95 (mm) | CAD to ours, median / p95 (mm) |
|---|---|---|---|---|---|---|---|
| as built | ICP | 0.9360 | 0.8725 | 0.674 | 3.250 | 0.094 / 3.017 | 0.081 / 2.520 |
| reconstruction(**CAD_TRUE), Lesker's 3D-model length 39.878 and bore 34.798 | ICP | 0.9983 | 0.9946 | 0.014 | 0.150 | 0.020 / 0.143 | 0.018 / 0.143 |

Per view (as built; 0.05 mm per pixel): +x 0.8725, -x 0.8731, +y 0.8755, -y 0.8755, +z 0.9883, -z 0.9882, (+,+,+) 0.9537, (+,+,-) 0.9538, (+,-,+) 0.9538, (+,-,-) 0.9537, (-,+,+) 0.9538, (-,+,-) 0.9538, (-,-,+) 0.9538, (-,-,-) 0.9538.

Per view (reconstruction(**CAD_TRUE), Lesker's 3D-model length 39.878 and bore 34.798; 0.05 mm per pixel): +x 0.9946, -x 0.9946, +y 0.9998, -y 0.9990, +z 0.9967, -z 0.9968, (+,+,+) 0.9993, (+,+,-) 0.9994, (+,-,+) 0.9993, (+,-,-) 0.9994, (-,+,+) 0.9994, (-,+,-) 0.9994, (-,-,+) 0.9994, (-,-,-) 0.9994.

## Result

mean IoU 0.9360 (min 0.8725) against Lesker's CAD over 14 views.

Not faithful: 3.30 mm longer and 0.89 mm smaller bore than Lesker's CAD, by choice (the drawing); reconstruction(**CAD_TRUE) builds the CAD's version (IoU 0.998 against it).

## Still guessed

- which of the drawing (43.18 long, 0.083 wall) and the CAD (39.878, 0.065 wall) the shipped part matches; the model follows the drawing

## Hand-offs for integration

- mechanical model: the drawing's 43.18 length is kept; if the shipped part matches Lesker's CAD (39.878), the stack shortens by 3.30 mm: build(**CAD_TRUE) gives that version; measure the part on arrival

## Datums

| Datum | Origin | Normal | Note |
|---|---|---|---|
| `face_kf50` | [0.0, 0.0, 0.0] | [0.0, 0.0, -1.0] |  |
| `face_kf40` | [0.0, 0.0, 43.18] | [0.0, 0.0, 1.0] |  |

## Sources

- <https://www.lesker.com/part/api/QF50XQF40.svg>: printed dimensions (schematic, not to scale) (high for the printed numbers)
- <https://www.lesker.com/flanges/fittings-kf-reducers/part/qf50xqf40>: spec table and price (high)
- <https://www.lesker.com/inline3d/qf50xqf40.iv3d>: the maker's CAD as a tessellated mesh (Lesker's product-page 3D viewer; metadata names Lesker's STEP); measured and scored in /tmp only, never committed, uploaded or rendered for publication (high)
- [`kf_recon/measured.yaml`](../kf_recon/measured.yaml): every dimension measured on Lesker's CAD in stage S2, with its uncertainty (high)
- <https://www.lesker.com/newweb/flanges/flanges_technicalnotes_kf_1.cfm>: KF flange OD, ring-lip counterbore diameter and depth, 0.12 in. rim, 15 deg back taper, blank thickness and lip groove (Figure 6C) (high)
