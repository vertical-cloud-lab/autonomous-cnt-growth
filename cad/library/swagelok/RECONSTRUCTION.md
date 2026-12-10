# Swagelok parts: ultra-high-fidelity reconstruction (run 14 of 18, 2026-12-10)

Status: **done** for all 13 parts (SS-400-1-2, SS-400-3, SS-400-4, SS-400-9, SS-400-61, SS-4C-1/3,
SS-CHS8-1/3, SS-4FW-7, SS-SS4, 6LVV-DPS4-C, -O, -CM-2 and 6LVV-DPLS4). This file is the method record;
each part's `part.yaml` carries its own sources, per-feature values with uncertainty, intrinsics and
per-view fits (written by `_write_yaml.py` from `build.py`, `_evidence.py` and the BOM). Progress clip
(unlisted): [bHD-Eoygjn4](https://www.youtube.com/watch?v=bHD-Eoygjn4), for the playlist "Autonomous
CNT growth instrument: design progression"; turntable: [`out/turntable.gif`](out/turntable.gif).

## Why no vendor CAD

Swagelok serves 2D and 3D CAD through a configurator and TraceParts, both behind an account. Runs
never sign in. Everything here is rebuilt from Swagelok's public catalogs, product photos, video and
standards. The catalogs, photos and video frames are Swagelok's copyright: read and rendered in `/tmp`
only, cited by URL, page and timestamp, never committed.

## Sources

| Source | What it gives | Confidence |
|---|---|---|
| [MS-01-140 rev AJ](https://www.swagelok.com/downloads/webcatalogs/en/ms-01-140.pdf), Gaugeable Tube Fittings | Tables: A, Ax, D, E, F (p. 14 union, p. 16 bulkhead union, p. 17 male connector, p. 33 elbow, p. 40 tee, p. 46 cross); nut G and L; 1-1/4 turns (p. 70). **The cutaways are vector art**, so the nut, both ferrules, camming mouth, tube stop, threads and the tee, elbow and bulkhead bodies come out as exact polygons | tables exact; art calibrated, below |
| [MS-13-151 rev P](https://www.swagelok.com/downloads/webcatalogs/en/ms-13-151.pdf), Installer's Pocket Guide | Product photos: p. 44 bulkhead union in a panel; p. 45 male connector, identified as the sibling SS-400-1-4 (1/4 NPT, 9/16 in. hex) | real parts; silhouette checks |
| [MS-01-176 rev N](https://www.swagelok.com/downloads/webcatalogs/en/ms-01-176.pdf), Check Valves | C (p. 11) and CH (p. 12) tables and side views | exact; views +-0.3 to 0.4 mm |
| [MS-01-92 rev N](https://www.swagelok.com/downloads/webcatalogs/en/ms-01-92.pdf), Filters | FW table and side view (p. 6) | exact; view +-0.3 mm |
| [MS-01-165 rev P](https://www.swagelok.com/downloads/webcatalogs/en/ms-01-165.pdf), DP valves | H, actuator, handle, mounting (p. 5 table and two side views); options -C, -O, -CM-2, L (p. 8) | exact; views +-0.5 mm |
| [MS-01-142 rev P](https://www.swagelok.com/downloads/webcatalogs/en/ms-01-142.pdf), Metering Valves | S series A, B, E, G, N (p. 5); the drawing is the angle pattern; 0.16 in. maximum panel thickness (p. 4) | exact |
| [MS-01-107 rev W](https://www.swagelok.com/downloads/webcatalogs/en/ms-01-107.pdf) | Straight length before a bend | exact |
| Swagelok product images, `swagelok.com/assets/images/product_images/large/<name>.jpg?impolicy=product` (1024 x 1024) | 6LVV-DPS4-C, SS-SS4, SS-4C-1, SS-4FW-15 (same exteriors as the parts), 6LVV-DPLFR4-P (the lockout handle, VCR ends) | silhouette checks |
| Ideal Vacuum (distributor) stock photos, `idealvac.com/files/images/<name>.jpg` (740 x 740, size not stated) | Tee (`Swagelok-Tee-Union-1`) and cross (`Swagelok-Cross-Union-1`, `Swagelok-Cross-Unions-3`) on the SS-400-3 and SS-400-4 pages; the elbow photo (`Swagelok-90-Degree-Elbow-Union-3`) is a larger size and was not used | supplementary silhouette checks; sized by the nut-scale scan |
| YouTube, Swagelok channels, fetched through the lab Pi (exit network BYU) | [0bjBZNxof6w](https://www.youtube.com/watch?v=0bjBZNxof6w) FEA section, finger-tight at 0:12.5, made up at 0:20.0; [jB_Nyje_HNE](https://www.youtube.com/watch?v=jB_Nyje_HNE) male-connector cutaway render at 2:07.1, "1-1/4 turns" at 2:31.7; [_7IOLogypSM](https://www.youtube.com/watch?v=_7IOLogypSM) nut and ferrules laid out at 0:31.2 and 0:36.2; [c5z9CBRar-Y](https://www.youtube.com/watch?v=c5z9CBRar-Y) gap gauge at 0:38.8 | qualitative: no video states a 1/4 in. fitting, so none sets a dimension |
| US3103373A, US7066496B2 (two-ferrule patents) | Camming-mouth and ferrule angles | angles only |
| ASME B1.1 (7/16-20 UNF, 3/4-20 UNEF), ASME B1.20.1 (1/8-27 NPT) | Thread diameters and NPT lengths | standard |

## Method

1. **Tables first.** Every dimension a catalog table gives (A, Ax, B, D, E, F, G, H, N, panel hole and
   thickness, hex sizes) is matched exactly; `part.yaml` `fidelity` re-measures each on the built solid
   (worst: 0.25 %, the metering valve's knurled handle against E).
2. **Catalog art as a calibrated orthographic camera.** A cutaway is an orthographic projection, so its
   intrinsics are one scale per axis. For the joint (p. 17), least squares on the table dimensions gives
   2.3974 pt/mm axially (D, nut L; residuals +0.023, -0.028 mm) and 2.2804 pt/mm radially (nut across
   corners, tube OD, thread major; +0.021, -0.101, +0.026 mm): the art is 5.1 % longer axially, like a
   non-square pixel. Check not in the fit: the 20 TPI pitch comes out at 1.26 mm against 1.27. Raster
   drawings (500 or 600 dpi renders) were read the same way with a fitted two-scale camera.
3. **Model** (CadQuery, `_swagelok.py` shared joint; one `build.py` per part): threads as 60 deg rings on
   the ASME diameters, the nut's ridges set in the body's grooves; `drawing(advance=1.5875)` gives the
   made-up state (1-1/4 turns), with the ferrules trimmed by the nut's advance rather than deformed. All 13
   parts are valid solids with zero overlap finger-tight and made up.
4. **Validation against every reference view the model was not drawn from.** Sections against the
   cutaway polygons (IoU and outline distance); silhouettes against the drawings (orthographic camera);
   silhouettes against the product photos through a perspective camera (azimuth, elevation, roll, scale,
   offset and 1/distance, coarse grid then Nelder-Mead; masks from SAM 2.1 hiera-small with a box prompt,
   bounded by a threshold mask). Outline (reprojection) error is the symmetric outline distance.
5. **Stock photos of unstated size** (the distributor's tee and cross) were fitted with each nut free to
   turn about its axis (real nuts sit at random angles) and then sized by a nut-scale scan: each nut's
   radial size times g, pose refitted. With the 1/4 in. body, 1/4 in. proportions peak at g = 1.00, 3/8 in.
   at 1.08 and 1/2 in. at 1.16. The tee and cross photos peak at 1.00 to 1.04; the elbow photo at 1.12, so
   it shows a larger elbow and is not used. These views are supplementary: no dimension depends on them.
   The pocket guide's p. 45 male connector was identified the same way (its NPT is 0.81 of the nut's height:
   1/4 NPT, not 1/8) and fitted with a sibling SS-400-1-4 built in `/tmp` by SS-400-1-2's rules.

## Results per reference view

| Part | Reference view | Camera | IoU | Outline RMS |
|---|---|---|---|---|
| joint (all 1/4 in. ports) | MS-01-140 p. 17 cutaway: nut / front ferrule / back ferrule / body socket | ortho, 2.3974 x 2.2804 pt/mm | 0.943 / 0.904 / 0.913 / 0.876 | 0.165 / 0.049 / 0.045 / 0.105 mm |
| SS-400-3 (and -4 by construction) | p. 40 tee cutaway, body section | ortho, 2.286 x 2.249 pt/mm | 0.860 | 0.21 mm (p95 0.40) |
| SS-400-3 | distributor photo Swagelok-Tee-Union-1 (supplementary; nut angles fitted) | az 14.2, el 4.5 deg; orthographic best | 0.926 | 9.9 px = 0.76 mm |
| SS-400-4 | distributor photo Swagelok-Cross-Union-1 (supplementary; nut angles fitted) | az -0.8, el 25.0 deg; orthographic best | 0.929 | 12.1 px = 0.92 mm |
| SS-400-4 | distributor photo Swagelok-Cross-Unions-3 (supplementary; nut angles fitted) | az 15.6, el 15.0 deg; orthographic best | 0.900 | 18.2 px = 1.24 mm |
| SS-400-9 | p. 33 elbow cutaway, body section | ortho, 2.240 x 2.229 pt/mm | 0.872 | 0.25 mm (p95 0.40) |
| SS-400-61 | p. 16 cutaway: body / locknut | ortho, 2.333 x 2.283 pt/mm | 0.868 / 0.816 | 0.18 / 0.26 mm |
| SS-400-61 | MS-13-151 p. 44 photo (397 x 143 px), 7.8 mm panel | weak perspective, orthographic best | 0.948 | 2.3 px = 0.36 mm |
| SS-400-1-2 | p. 17 connector body (a 1/4 NPT connector; only the tube end applies) | as the joint | 0.59 | 1.16 mm |
| SS-400-1-2 | MS-13-151 p. 45 photo of the sibling SS-400-1-4 (supplementary; sibling built by the same rules) | az 2.4, el 18.4 deg; f not identified | 0.952 | 2.1 px = 0.29 mm |
| SS-4C-1/3 | MS-01-176 p. 11 drawing | ortho, 17.94 x 17.49 px/mm | 0.974 | 3.3 px = 0.19 mm |
| SS-4C-1/3 | photo SS-4C-1 | az 34.8, el 13.4 deg; f 15,700 px (6,200 to 31,000) | 0.957 | 5.4 px = 0.35 mm |
| SS-4FW-7 | MS-01-92 p. 6 drawing | ortho, 15.97 x 15.52 px/mm | 0.969 | 4.2 px = 0.26 mm |
| SS-4FW-7 | photo SS-4FW-15 | az 25.0, el -1.4 deg; f 7,000 px (5,300 to 10,600) | 0.981 | 3.0 px = 0.17 mm |
| SS-CHS8-1/3 | MS-01-176 p. 12 drawing | ortho, 13.22 x 13.42 px/mm | 0.966 | 5.4 px = 0.40 mm |
| SS-SS4 | photo SS-SS4 | az 23.4, el 26.4 deg; orthographic best | 0.924 | 7.9 px = 0.57 mm |
| SS-SS4 | photo SS-SS4, panel nut's angle, height and size fitted | az 23.4, el 26.4 deg; orthographic best | 0.926 | 7.7 px = 0.56 mm |
| 6LVV-DPS4-C, -O, -CM-2 | MS-01-165 p. 5 pneumatic drawing | ortho, 10.22 x 10.23 px/mm | 0.986 | 2.3 px = 0.22 mm |
| 6LVV-DPS4-C, -O, -CM-2 | photo 6LVV-DPS4-C | az 28.5, el 10.2 deg; f >= 9,000 px | 0.976 | 4.1 px = 0.44 mm |
| 6LVV-DPLS4 | MS-01-165 p. 5 lockout drawing (locked) | ortho, 10.28 x 10.35 px/mm | 0.969 | 5.2 px = 0.50 mm |
| 6LVV-DPLS4 | photo 6LVV-DPLFR4-P (open; VCR ends excluded) | az 22.5, el 6.0 deg; f not identified | 0.931 | 14.1 px = 1.53 mm |

The ferrules' IoU is low only because they are thin: their outlines sit 0.05 mm off the art, the
deliberate radial clearance that keeps tube, ferrules and body from touching in the model. Photo
intrinsics: no EXIF; f is profiled over the camera distance and reported with the range within 0.002 IoU
of the best; distortion is taken as zero and the principal point is not separable from the part's image
offset, so neither is reported. Mask uncertainty (threshold vs SAM IoU): 0.86 to 0.98 per photo. The
distributor photos fit less well than Swagelok's own (0.90 to 0.93 against 0.93 to 0.98): they are
close-range shots with shadow halos and blown highlights, and their size is inferred, not stated.

## What the evidence pins down, and what is still guessed

- **Pinned (exact or within 0.1 to 0.3 mm):** every catalog dimension (including the S series' 0.16 in.
  maximum panel, MS-01-142 p. 4, which replaced a 3.2 mm estimate); the joint's nut, ferrules, mouth,
  socket and stop (p. 17 art); the tee, elbow and bulkhead bodies (their own cutaways); the C, CH and FW
  bodies and the DP valve's body, bonnet and actuator (drawings, confirmed by the photos); made-up nut
  travel 1.5875 mm (p. 70 and MS-05-62).
- **Medium (0.5 to 1 mm):** SS-400-4's arms (the tee's, no cross art; consistent with two distributor
  photos of a cross at IoU 0.93 and 0.90); the SS-SS4 body block, bonnet and
  handle split (photo only; its drawing is the angle pattern); the 1/2 in. joint of SS-CHS8-1/3 (the 1/4 in.
  joint scaled, no 1/2 in. cutaway read); the SS-400-1-2 hex position (+-0.5 mm: the p. 17 art and the p. 45
  photo of the 1/4 NPT sibling agree within 0.3 mm; the rule is carried over to the 1/8 NPT body); the SS-SS4
  panel nut, 9/16 in. (a size scan on the exact-part photo with the nut's angle and height free: IoU 0.926,
  against 0.919 for 5/8 in.).
- **Guessed:** the -CM-2 switch's shape (photo proportions, +-3 mm;
  no drawing); internal poppets, elements, diaphragms and seats (bores only).
- **Conflicts recorded, not resolved:** (1) the camming-mouth half-angle is 16.7 deg in the catalog art and
  20 deg in the patents' preferred form; the art is used. (2) The lockout handle's open top: the product
  photo shows a full-width rounded top, the closed-and-locked drawing a narrower tapered tab; the model
  follows the drawing, so the upper 11 mm of the open handle is uncertain (heights are the catalog's).

## Rebuild

```bash
/tmp/cadvenv/bin/python cad/library/swagelok/SS-400-3/build.py --step /tmp/SS-400-3.step   # any part
xvfb-run -a /tmp/cadvenv/bin/python cad/library/swagelok/_write_yaml.py --render             # part.yaml + render.png
FFMPEG=$(which ffmpeg) xvfb-run -a /tmp/cadvenv/bin/python cad/library/swagelok/_turntable.py \
    --gif cad/library/swagelok/out/turntable.gif --mp4 /tmp/swagelok.mp4
```

The camera-fit and section scripts ran in `/tmp` against the catalogs and photos (not committed: they need
the third-party images); their results are kept in `_evidence.py`.

## Hand-offs for integration (this run edits only this folder)

- **SS-SS4 maximum panel:** 4.06 mm (0.16 in., MS-01-142 p. 4), not the earlier 3.2 mm estimate. The
  gas panel's 3.175 mm bracket now has 0.9 mm to spare; the datum is renamed `panel_max_est` to
  `panel_max`, and the panel thread runs 0.86 mm further toward the handle. The turntable and the clip
  predate this change.
- **Bulkhead SS-400-61:** the body hex's panel face is now at z = -5.09 from the center (was about -9.41);
  groups/gas.py reads `PANEL_FACE`, so the vent angle moved with it (no interference). Its 6.35 mm default
  panel equals the angle (ANGLE_T).
- **Metering valve SS-SS4:** `drawing()` now defaults to a 1/8 in. panel, so the panel nut sits on the
  bracket's front face; the old default put it inside the bracket (234.37 mm3, the only Swagelok pair in the
  growth model's all-pairs check).
- **Wrench access:** the hex-flats datum (`nut_flats`) is where a wrench bites (z 3.11 to 11.85 from the stop
  finger-tight, 1.59 mm closer made up). `gas.py --wrench`: 80 nuts, 0 fail, smallest arc 60 deg; four arcs
  widened (V1, V2, V3 outlets by 30 deg, TP.c by 45 deg). Cut list unchanged except M7 (243 to 255 mm), which
  comes from the Agilent KF25 adapter's new stop (another run), not from these parts.
- **-CM-2 indicator switch:** the boot and cable stub reach z 130.7 above the flow axis, 56 mm above the
  actuator; allow about 60 mm plus the cable's bend radius above V1 and V2 (and 24 in. of lead to the
  control box).
- **SS-CHS8-1/3:** frame kept (+X along the flow), but the hex flats are now normal to Y; datums gained
  `ports` with the tube stops; insertion D is 22.86 mm.
- **Envelopes changed** (all within the catalog's A): SS-4C-1/3, SS-4FW-7, the tee and elbow arm faces, the
  DP lockout handle (open 83.56, locked 92.2 above the flow axis).
- **Shared module API:** `tube_port()` gained a `depth` argument (how far the flow bore runs past the stop;
  default unchanged, 30 mm). `HEX_TOP` (2.2, legacy) stays only because mks-instruments/0248D-10000SV/build.py
  reads it; removing it in ed87684 broke that build (and, briefly, KASW025025, which the Agilent run fixed).
  Parts outside this folder that import `_swagelok` (KASW025025, the Alicat MC, MKS 0248D) all build.
- **Not from this run, seen while checking:** `design/safety/cad/library_parts.py --check` stops with
  `KeyError: 'drawing_mm'` on macurco/GD-6 and OX-6 (their rows now say `published_mm`); manifests under
  design/*/out are stale because cad/library changed on this branch.
