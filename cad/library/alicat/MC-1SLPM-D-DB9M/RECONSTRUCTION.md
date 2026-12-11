# Alicat MC-1SLPM-D-DB9M: reconstruction

Used in `design/growth/bom.csv` G24, G25 and G27 (C2H4, H2 and He, 1 SLPM full scale). Alicat's mid-range MC body (100 SCCM to 20 SLPM) is the same for every
range in it, so this part's geometry is the shared model [`../_mc.py`](../_mc.py): only the gas calibration and
the valve orifice inside differ, and neither changes the outside. The method, evidence, camera fits and
validation are in [`../RECONSTRUCTION.md`](../RECONSTRUCTION.md); per-feature provenance, the fit table with
uncertainties, intrinsics and IoU per view are in [`part.yaml`](part.yaml).

- Envelope 91.1 x 26.7 x 103.3 mm (published, exact); 1/8 in. NPT female ports at A 8.9, B 13.35; 2 x 8-32
  mounting holes in the bottom face at the published C, E, F and G.
- Past that envelope the model reaches x 92.70 (outlet-end plug, 1.6 proud), y −0.25 (keys) and z 108.4
  (DB-9 posts, 5.1 above the top); `part.yaml` gives the bounding box.
- Flow body stainless steel (the spec sheet's wetted materials have no aluminum; the grade is not published); 1.2 lb (published, `mass_g: 544`).
- Features the drawing does not settle (FLOW label, end-face screw heights, housing bottom) are back-projected from
  three photos and corrected for each photo's bias, measured on edges of known position (± 0.2 to 0.5 mm).
- Validation (shape fixed, camera refitted): IoU 0.994 to 0.996 on three product photos, keypoints 1.7 to 3.3 px rms;
  the housing's height checked by structure from motion on a video (76.6 ± 0.5 mm against the drawn 76.14).
- Least certain: the DB-9's position along the top (71.8 ± 0.7 mm, from four units), and the valve can's height, which varies by
  build (56 mm here, as in the drawing and two other photos; the store's generic image shows 69 mm).
