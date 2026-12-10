# Charger product render: vanishing-point calibration

MiR's product render of the MiR Charge 48V (`charger-48v.png`, cited in [`../SOURCES.md`](../SOURCES.md), kept in
`/tmp`) calibrated without a silhouette. The scripts read the image and intermediate files from `/tmp/an16/chg/`.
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

The summary and conclusion are in [`../charger_render_calibration.json`](../charger_render_calibration.json).
