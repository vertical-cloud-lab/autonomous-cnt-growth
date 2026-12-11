# MH-QF-B24: Flex hose (hydraulically formed bellows), stainless, KF25 flanges, 24 in. overall, 1 in. ID, 0.008 in. wall

Reconstruction 12 of 18 (PR 40, 2026-12-10). Rebuilt from Lesker's printed dimensions, the ISO 2861 (KF) and ISO 1609 (ISO-K) standards and Lesker's own CAD, which the product page serves as a 3D-viewer mesh (<https://www.lesker.com/inline3d/mh-qf-b24.iv3d>): it was measured and scored in `/tmp` and never committed, uploaded or rendered for publication. Method, sources and the family's results: [`../RECONSTRUCTION-KF-ISO.md`](../RECONSTRUCTION-KF-ISO.md). The numbers below are generated into [`part.yaml`](part.yaml) by [`../kf_recon/write_part_yaml.py`](../kf_recon/write_part_yaml.py) from `build.py`, [`../kf_recon/measured.yaml`](../kf_recon/measured.yaml) and the scores.

![render of the reconstruction](render.png)

Frame: axis +z; end_a face at z = 0, end_b at z = 609.6 (straight); swept(path) bends it along a path. Units mm. Bounding box 39.88 x 39.88 x 609.60; volume 38576 mm3. Material: 316L or 321 stainless bellows (Lesker: stainless), 304 stainless KF25 ends.

## Fit table

| Dimension | Model | u (mm) | Source | Confidence |
|---|---|---|---|---|
| face to face | 609.600 | 0.010 | Lesker page 24 in.; mesh 609.592 | high |
| convolutions | 103 at 5.5 pitch, crest OD 36.0, root ID 26.1, wall 0.203 | 0.020 | Lesker's mesh (crest count, pitch, radii); page 0.008 in. wall | high |
| ends | stub KF25 flange, 19.996 long: 15 deg taper onto a 27.2 neck, 30 deg cone to the 37.5 cuff | 0.020 | Lesker's mesh | high |
| minimum centerline bend radius | 81.0 single, 121.0 repeated | 5.000 | rule: Leybold DN25 hose inside radius (63, 103) plus half the 36.0 OD; Lesker publishes none | medium |

## Checks against printed numbers

| Check | Stated (mm) | Model (mm) | Difference | Mating | Source |
|---|---|---|---|---|---|
| face to face vs page (24 in.) | 609.600 | 609.600 | 0.00 % | yes | Lesker part page |
| ID vs page (1 in.) | 25.400 | 25.400 | 0.00 % | yes | Lesker part page |
| wall vs page (0.008 in.) | 0.203 | 0.203 | -0.10 % | no | Lesker part page |

## Against Lesker's CAD (14 orthographic views, check mesh)

Silhouettes with through-holes kept, rasterized at the stated mm per pixel; the outline distance is the reprojection error of an orthographic view (both ways). Surface distance: 20k points on each surface to the other; median and 95th percentile.

| State | Registration | IoU mean | IoU min | Outline mean (mm) | Outline p95, worst view (mm) | Surface ours to CAD, median / p95 (mm) | CAD to ours, median / p95 (mm) |
|---|---|---|---|---|---|---|---|
| as built | ICP | 0.9823 | 0.9475 | 0.145 | 0.837 | 0.034 / 0.218 | 0.032 / 0.203 |

Per view (as built; 0.381 mm per pixel): +x 0.9819, -x 0.9829, +y 0.9919, -y 0.9917, +z 0.9475, -z 0.9488, (+,+,+) 0.9878, (+,+,-) 0.9876, (+,-,+) 0.9887, (+,-,-) 0.9890, (-,+,+) 0.9889, (-,+,-) 0.9891, (-,-,+) 0.9880, (-,-,-) 0.9887.

## Result

mean IoU 0.9823 (min 0.9475) against Lesker's CAD over 14 views.

Not faithful: convolutions are toroidal arcs at the measured crest and root radii; the mesh's are faceted.

## Still guessed

- the bend limit is another maker's (Leybold DN25 hose); Lesker publishes none

## Hand-offs for integration

- design/growth exhaust.py routes the 609.6 mm bellows over a 545.2 mm drop as an 80.4 mm bow whose smallest centerline bend radius is 59.6 mm, under the 81.0 mm single-bend limit (121.0 for repeated flexing); info['bellows'] computes it but no check gates it. Take up the 64 mm by axial compression (10.6 % of the length; Lesker's compression limit not published) or widen the offset, and add the check

## Datums

| Datum | Origin | Normal | Note |
|---|---|---|---|
| `end_a` | [0.0, 0.0, 0.0] | [0.0, 0.0, 1.0] | KF25 face, straight hose |
| `end_b` | [0.0, 0.0, -609.6] | [0.0, 0.0, -1.0] | KF25 face, straight hose |

## Sources

- <https://www.lesker.com/part/api/MH-QF-B24.svg>: printed dimensions (schematic, not to scale) (high for the printed numbers)
- <https://www.lesker.com/flanges/bellows-kf-hydraulicallyformed/part/mh-qf-b24>: spec table and price (high)
- <https://www.lesker.com/inline3d/mh-qf-b24.iv3d>: the maker's CAD as a tessellated mesh (Lesker's product-page 3D viewer; metadata names Lesker's STEP); measured and scored in /tmp only, never committed, uploaded or rendered for publication (high)
- [`kf_recon/measured.yaml`](../kf_recon/measured.yaml): every dimension measured on Lesker's CAD in stage S2, with its uncertainty (high)
- <https://www.leybold.com/content/dam/brands/leybold/downloads/catalogue-chapters-pdf/080_EN_Flange_Fittings.pdf>: another maker's ISO-KF rings (lip length 8, web 3.9), clamp envelopes (ring OD, lug length, width; 2 N m wing nut) and DN25 hose bend limits (pp. 11 to 27) (high (another maker))
