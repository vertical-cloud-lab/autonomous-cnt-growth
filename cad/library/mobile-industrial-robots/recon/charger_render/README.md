# Charger product render: vanishing-point calibration

MiR's product render of the MiR Charge 48V (`charger-48v.png`, cited in [`../SOURCES.md`](../SOURCES.md), kept in
`/tmp`) calibrated from vanishing points, then checked against its silhouette. The scripts read the image and intermediate
files from `/tmp/an16/chg/`.
Run them in this order:

1. `lsd_segments.py`: line segments (`lsd_segs.json` holds the numbers);
2. `vp_calib.py`: vanishing points along the unit's width, depth and height, the principal point and the focal
   length (`vps.json`);
3. `measure.py`: camera rotation and center, assuming IDEC's 622 mm front face (this assumption fails);
4. `hyp.py`, `hyp2.py`, `anchors.py`: which readings of IDEC's 237 x 622 x 287 (487 with the plate) fit the image;
5. `chg_measure.py`, `chg_plate.py`, `chg_final.py`: features on their planes with Monte Carlo spreads
   (`chg_final.json`, height anchor);
6. `dock_measure.py`: the same measurements in MiR's docked render, with the robot-calibrated cameras. This one
   failed: the rays meet the end face and the floor at grazing angles, so the result is ill-conditioned.
7. `sil_fit.py` (run with `/tmp/cadvenv/bin/python`): the silhouette check. The target is a SAM 2.1 mask
   (`facebook/sam2.1-hiera-small`, box [480, 95, 1700, 1200], positive points (1000, 400), (900, 1050), (1560, 500),
   (660, 750), (1300, 980), negative points (350, 850), (1450, 1150) on the shadow; mask 1 of 3) plus the copper
   strips. With the camera's rotation and focal length from step 2, it fits IDEC's envelope, a box with free
   proportions (width held at 622), and the committed `build.py` (`sil_fit.json`).

The summary and conclusion are in [`../charger_render_calibration.json`](../charger_render_calibration.json).
