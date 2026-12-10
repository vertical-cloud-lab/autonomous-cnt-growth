# QF40XVC100: Adapter, stainless, KF40 flange to 1 in. vacuum coupling (O-ring compression fitting)

Reconstruction 12 of 18 (PR 40, 2026-12-10). Rebuilt from Lesker's printed dimensions, the ISO 2861 (KF) and ISO 1609 (ISO-K) standards and Lesker's own CAD, which the product page serves as a 3D-viewer mesh (<https://www.lesker.com/inline3d/qf40xvc100.iv3d>): it was measured and scored in `/tmp` and never committed, uploaded or rendered for publication. Method, sources and the family's results: [`../RECONSTRUCTION-KF-ISO.md`](../RECONSTRUCTION-KF-ISO.md). The numbers below are generated into [`part.yaml`](part.yaml) by [`../kf_recon/write_part_yaml.py`](../kf_recon/write_part_yaml.py) from `build.py`, [`../kf_recon/measured.yaml`](../kf_recon/measured.yaml) and the scores.

![render of the reconstruction](render.png)

Frame: the KF40 face at z = 0 facing +z; the coupling toward -z, tube entry (datum tube_entry) at z = -50.267. Units mm. Bounding box 54.99 x 54.99 x 50.27; volume 32081 mm3. Material: 304 stainless body and nut, FKM O-ring.

## Fit table

| Dimension | Model | u (mm) | Source | Confidence |
|---|---|---|---|---|
| overall length B | 50.267 | 0.010 | Lesker's mesh (the page prints 2.00 in., 50.8) | medium |
| bore | 25.781 | 0.010 | Lesker's mesh (the page prints 25.9) | high |
| nut | 41.275 OD (1.625 in.), thread 33.693 minor, knurl band | 0.010 | Lesker's mesh | high |
| O-ring | AS568-120 (O-V120), cord 2.616, in the gland at 27.548 center | 0.010 | Lesker's mesh and replacement-part listing | high |

## Checks against printed numbers

| Check | Stated (mm) | Model (mm) | Difference | Mating | Source |
|---|---|---|---|---|---|
| length vs page B (2.00 in.) | 50.800 | 50.267 | -1.05 % | yes | Lesker part page |
| bore vs page A | 25.900 | 25.781 | -0.46 % | yes | Lesker part page |

## Against Lesker's CAD (14 orthographic views, check mesh)

Silhouettes with through-holes kept, rasterized at the stated mm per pixel; the outline distance is the reprojection error of an orthographic view (both ways). Surface distance: 20k points on each surface to the other; median and 95th percentile.

| State | Registration | IoU mean | IoU min | Outline mean (mm) | Outline p95, worst view (mm) | Surface ours to CAD, median / p95 (mm) | CAD to ours, median / p95 (mm) |
|---|---|---|---|---|---|---|---|
| free O-ring | ICP | 0.9981 | 0.9952 | 0.017 | 0.100 | 0.028 / 0.121 | 0.030 / 0.189 |

Per view (free O-ring; 0.05 mm per pixel): +x 0.9952, -x 0.9952, +y 0.9975, -y 0.9975, +z 0.9977, -z 0.9977, (+,+,+) 0.9990, (+,+,-) 0.9990, (+,-,+) 0.9990, (+,-,-) 0.9990, (-,+,+) 0.9990, (-,+,-) 0.9989, (-,-,+) 0.9991, (-,-,-) 0.9991.

## Result

mean IoU 0.9981 (min 0.9952) against Lesker's CAD over 14 views.

Not faithful: 0.53 mm shorter than the page's B (the CAD's length is used).

## Still guessed

- the threads (modeled plain at the measured diameters)

## Hand-offs for integration

- growth model: x_seal0 uses B = 50.267 (Lesker's CAD) instead of the page's 50.8

## Datums

| Datum | Origin | Normal | Note |
|---|---|---|---|
| `kf_face` | [0.0, 0.0, 0.0] | [0.0, 0.0, 1.0] | KF40 face |
| `tube_entry` | [0.0, 0.0, -50.267] | [0.0, 0.0, -1.0] | end of the nut where the 1 in. tube enters |

## Sources

- <https://www.lesker.com/part/api/QF40XVC100.svg>: printed dimensions (schematic, not to scale) (high for the printed numbers)
- <https://www.lesker.com/flanges/adapters-fittings-quickconnects/part/qf40xvc100>: spec table and price (high)
- <https://www.lesker.com/inline3d/qf40xvc100.iv3d>: the maker's CAD as a tessellated mesh (Lesker's product-page 3D viewer; metadata names Lesker's STEP); measured and scored in /tmp only, never committed, uploaded or rendered for publication (high)
- [`kf_recon/measured.yaml`](../kf_recon/measured.yaml): every dimension measured on Lesker's CAD in stage S2, with its uncertainty (high)
- <https://www.lesker.com/newweb/flanges/flanges_technicalnotes_kf_1.cfm>: KF flange OD, ring-lip counterbore diameter and depth, 0.12 in. rim, 15 deg back taper, blank thickness and lip groove (Figure 6C) (high)
