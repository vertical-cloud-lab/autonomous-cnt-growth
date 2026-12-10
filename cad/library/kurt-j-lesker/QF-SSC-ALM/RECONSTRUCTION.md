# QF-SSC-ALM: Single claw clamp for ISO63 to ISO100, aluminum, M8 screw (4 per joint)

Reconstruction 12 of 18 (PR 40, 2026-12-10). Rebuilt from Lesker's printed dimensions, the ISO 2861 (KF) and ISO 1609 (ISO-K) standards and Lesker's own CAD, which the product page serves as a 3D-viewer mesh (<https://www.lesker.com/inline3d/qf-ssc-alm.iv3d>): it was measured and scored in `/tmp` and never committed, uploaded or rendered for publication. Method, sources and the family's results: [`../RECONSTRUCTION-KF-ISO.md`](../RECONSTRUCTION-KF-ISO.md). The numbers below are generated into [`part.yaml`](part.yaml) by [`../kf_recon/write_part_yaml.py`](../kf_recon/write_part_yaml.py) from `build.py`, [`../kf_recon/measured.yaml`](../kf_recon/measured.yaml) and the scores.

![render of the reconstruction](render.png)

Frame: the ISO-F face of the mating flange at z = 0 (datum f_face); the claw's nose radial outward toward -x into the ISO-K flange's back groove; screw axis along z at x = 9.073. Units mm. Bounding box 23.88 x 16.89 x 40.64; volume 8366 mm3. Material: aluminum claw, stainless M8 hex-head screw and washer.

## Fit table

| Dimension | Model | u (mm) | Source | Confidence |
|---|---|---|---|---|
| claw outline | 16.891 wide; nose 13.589 above the heel; top 20.701 | 0.010 | Lesker's mesh | high |
| screw | M8 x 1.25, 34.925 long (1.375 in.), hex 12.548 A/F | 0.030 | Lesker's mesh and spec table | high |
| seat in the ISO63-K back groove | 0.135 inward of the bolt axis within the 8.4 hole; nose 0.323 above the groove floor on its 0.38 corner chamfers; 0.057 clear of both walls | 0.020 | computed (seat()); groove from F0450XQF63 (reconstruction 11) | high |
| heel lift off the F face | 0.554 at the 3.914 ISO63 gap | 0.020 | computed | high |

## Checks against printed numbers

| Check | Stated (mm) | Model (mm) | Difference | Mating | Source |
|---|---|---|---|---|---|
| screw length vs Pfeiffer single claw (M8 x 35) | 35.000 | 34.925 | -0.21 % | no | Pfeiffer C26 |
| claw radial length vs Pfeiffer 23.5 | 23.500 | 23.876 | 1.60 % | no | Pfeiffer C26 (another maker) |

## Against Lesker's CAD (14 orthographic views, check mesh)

Silhouettes with through-holes kept, rasterized at the stated mm per pixel; the outline distance is the reprojection error of an orthographic view (both ways). Surface distance: 20k points on each surface to the other; median and 95th percentile.

| State | Registration | IoU mean | IoU min | Outline mean (mm) | Outline p95, worst view (mm) | Surface ours to CAD, median / p95 (mm) | CAD to ours, median / p95 (mm) |
|---|---|---|---|---|---|---|---|
| Lesker's three pieces (claw, washer, screw) | Lesker's frame (known turn) | 0.9991 | 0.9983 | 0.004 | 0.050 | 0.001 / 4.903 | 0.000 / 0.021 |

Per view (Lesker's three pieces (claw, washer, screw); 0.05 mm per pixel): +x 0.9997, -x 0.9998, +y 1.0000, -y 1.0000, +z 0.9997, -z 0.9995, (+,+,+) 0.9989, (+,+,-) 0.9989, (+,-,+) 0.9984, (+,-,-) 0.9983, (-,+,+) 0.9985, (-,+,-) 0.9985, (-,-,+) 0.9988, (-,-,-) 0.9988.

## Result

mean IoU 0.9991 (min 0.9983) against Lesker's CAD over 14 views.

Not faithful: none at the claw; the seat height depends on F0450XQF63's groove chamfers.

## Still guessed

- the claw is straight (as Lesker draws it); a real ISO claw nose may be curved to the groove

## Hand-offs for integration

- standards/vacuum_flanges.py ISO['ISO63']['gap'] 8.0 vs the 3.914 web (see QF63-SAVR)

## Datums

| Datum | Origin | Normal | Note |
|---|---|---|---|
| `f_face` | [0.0, 0.0, 0.0] | [0.0, 0.0, 1.0] | tapped ISO-F face; bolt axis at x = 0, the claw reaches toward -x (flange center) |

## Sources

- <https://www.lesker.com/part/api/QF-SSC-ALM.svg>: printed dimensions (schematic, not to scale) (high for the printed numbers)
- <https://www.lesker.com/flanges/hardware-iso-clamps/part/qf-ssc-alm>: spec table and price (high)
- <https://www.lesker.com/inline3d/qf-ssc-alm.iv3d>: the maker's CAD as a tessellated mesh (Lesker's product-page 3D viewer; metadata names Lesker's STEP); measured and scored in /tmp only, never committed, uploaded or rendered for publication (high)
- [`kf_recon/measured.yaml`](../kf_recon/measured.yaml): every dimension measured on Lesker's CAD in stage S2, with its uncertainty (high)
- <https://www.lesker.com/newweb/flanges/flanges_technicalnotes_iso_1.cfm>: ISO centering ring (Table 1: ISO63 lip OD 2.756, ID 2.63, thickness 0.154 in.), ISO-K flange (Table 2) and ISO-F bolt circle (Table 3) (high)
- <https://www.idealvac.com/files/literature/19_Pfeiffer_Adixen_Alcatel_Vacuum_Components_Flanges_And_Fittings.pdf>: another maker's clamp envelope, ISO-K DN63 flange, ring and single claw (M8, 35 and 23.5 mm) (high (another maker))
