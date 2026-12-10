# AA01A13TGAS3B00000 reconstruction (run 13, 2026-12-10)

MKS publishes no 3D model of the alpha-Baratron AA01A. The model is rebuilt by feature from MKS's vector
dimensional drawing (Lesker's `DWG-IG-a-baratron-AA01.svg`, the same as MKS's `a-baratron-AA01-DIM.pdf`),
the data sheets, two MKS product images and the D-subminiature standard. Sources and every number are in `part.yaml`.

## Method

- Parsed the drawing's paths and measured each feature in the view's own units. The end view and the
  NW-KF-16 side view are drawn at slightly different scales: 0.8047 mm per unit (the 2.56 in. diameter and the
  1.312 in. jack-screw pitch agree to 0.05 %) and 0.8134 mm per unit (2.94 + 1.59 in.; the KF16 flange then
  measures 30.0 mm). Printed dimensions are used as printed.
- Fitted the D-sub shell outline (trapezoid, 10-degree sides, two corner radii) to the drawn outline at 92
  heights: rms width error 0.05 mm. Fitted the rib's rounded end to the rib-to-shell line in the side view.
- Checked the silhouettes with `kurt-j-lesker/_viewfit.py` at 0.1 mm per pixel, and fitted a pinhole camera
  to each product image's silhouette (Lesker's photo; the cover of MKS's current data sheet).

## What the evidence pins down

Body 65.0 x 74.7 mm; two flat-topped ribs at +-y (flat 23.2 mm wide, tangent to the shell, 42-degree sides,
rounded end near the rear); a 0.9 mm joint between the half-shells at +-x; rear edge round 2.1 mm; label disc
59.9 mm; DA-15 male shell (8 + 7 pins) centered 9.9 mm toward +y, 5.0 mm proud, 4-40 jack screws 33.32 mm
apart; RUN LED at (-12.1, -1.25) and ZERO pin hole at (7.56, -15.4); 12.7 mm port tube; KF16 flange as drawn.

**Datum change.** The 1.59 in. [40.4] extension line lands on the tube end inside the KF16 flange (as in the
straight-tube and NW-KF-25 views), and the drawn KF16 sealing face is 2.5 mm beyond it. The model puts the
face 42.9 mm from the body as drawn, so `rear` moves from z = 115.1 to 117.6 (`kf_face` stays at the origin).
Both product images favor a still longer port with a 15 mm hub on the flange (Lesker photo IoU 0.957 / 0.974 /
0.989 at 40.4 / 42.9 / 45.9 mm; data sheet cover 0.935 / 0.951 / 0.966, still rising at 47.4).

## Still guessed

The KF16 face position (42.9 as drawn, 46 to 48 in the images; measure a unit), whether the flange has the hub,
the joint depth, the connector's insulator and pin depth, the ZERO button depth, and the label artwork.

## Validation

| View | New IoU | New outline mean / p95 (mm) | Old IoU | Old mean / p95 (mm) |
|---|---|---|---|---|
| End view (rear face), drawing | 0.994 | 0.09 / 0.22 | 0.970 | 0.47 / 0.90 |
| NW-KF-16 side view, drawing | 0.990 | 0.13 / 0.50 | 0.952 | 0.63 / 2.50 |
| Lesker product photo, fitted camera | 0.971 | 0.6 / 2.8 | 0.949 | 0.9 / 4.6 |
| MKS data sheet cover, fitted camera | 0.951 | 0.8 / 3.2 | 0.929 | 1.2 / 4.8 |

Residuals: the drawn front face is 0.6 mm short of the printed 2.94 in. and the drawn body is 65.4 mm tall
(the model keeps the printed numbers); the mask's 0.6 mm closing seals the drawn joint gaps; in both images
the flange sits further out and has a hub. Printed and standard dimensions match within 0.01 %.
