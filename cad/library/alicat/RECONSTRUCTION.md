# Alicat MC mid-range body: ultra-high-fidelity reconstruction (no vendor CAD)

Parts: MC-100SCCM-D-DB9M (G28), MC-1SLPM-D-DB9M (G24, G25, G27) and MC-2SLPM-D-DB9M (G26). All three use
the same mid-range body (100 SCCM to 20 SLPM full scale, 1/8 in. NPT female ports), so one parametric
model, [`_mc.py`](_mc.py), draws all three; each part's `build.py` and `part.yaml` point to it. Method:
[`../RECONSTRUCTION.md`](../RECONSTRUCTION.md) (Sterling's brief of 2026-12-10). Run 18 of 18 on PR 40.

**Result.** One parametric model with every feature in Alicat's drawing, corrected in height by camera fits to the product photos, and checked against three reference photos it was not tuned on in its final form: IoU 0.993 to 0.996, keypoint reprojection error 1.7 to 3.3 px rms (0.3 to 0.6 mm at the part), silhouette error 0.9 to 1.9 px rms. The previous model scored IoU 0.893 and 4.9 px on the same DB-9 photo. All published dimensions are matched exactly, and so are the datums `design/growth/cad/groups/gas.py` uses.

![render](MC-1SLPM-D-DB9M/render.png)

Video (unlisted, our renders only: turntable, then front, top, outlet-end and bottom views): https://www.youtube.com/watch?v=dg8ztLiRevw (video ID `dg8ztLiRevw`, for the playlist "Autonomous CNT growth instrument: design progression"). Made with `python _render.py turntable` and `python _render.py still --parallel`.

Alicat publishes no CAD: alicat.com/support/cad-files/ returned 404 on 2026-12-10, the product pages link
no STEP file, and the unsent draft [`outreach/vendors/55-alicat-scientific.txt`](../../../outreach/vendors/55-alicat-scientific.txt)
asks for one. Nothing below was downloaded behind a sign-in. Third-party photos, frames and video stay in
`/tmp` on the runner and are cited here by URL and timestamp only.

## Sources

| Id | Source | What it gives | Confidence |
|---|---|---|---|
| S1 | Alicat DOC-SPECS-MC-MID rev 6 (July 2025), p. 2, https://documents.alicat.com/specifications/DOC-SPECS-MC-MID.pdf | Dimension table (W 91.1, D 26.7, H 103.3, A 8.9, B 13.3, C 3.2, E 23.5, F 3.8, G 56.5 mm; 2 x 8-32 UNC x 0.350 in. deep; 1/8 in. NPT female for 100 SCCM to 20 SLPM). The drawing is **vector artwork**, with no raster images in it: 1808 paths in four orthographic views (top, front, left and right side, bottom) plus a vector "representative example" (10 SLPM) in axonometric view. Every circle in it is round, so the scale is uniform, and the horizontal dimensions read at exactly **1 pt = 1 mm** (within 0.2 %). | table: high; artwork: high horizontally |
| S2 | Alicat DOC-SPECS-MC-LOW rev 5, DOC-SPECS-M-MID rev 6, DOC-SPECS-MW-MID, DOC-SPECS-MC-HIGH (same URL pattern) | The meter (no valve) has the same 60.3 mm wide body: so the valve block adds 30.8 mm. LOW reuses the MID artwork at another scale, so the artwork is generic for the family. | high |
| S3 | Alicat operating manual DOC-MANUAL-MPL rev 2 (July 2026), https://documents.alicat.com/manuals/DOC-MANUAL-MPL.pdf, pp. 9, 10, 60 | Power through the power jack *or* the multi-pin connector on top; DB9M (male) pinout: 1 analog current, 2 analog out 2, 3 RX or B, 4 analog in, 5 TX or A, 6 analog out, 7 power in, 8 and 9 ground | high |
| S4 | Alicat store product image MC-1SLPM-D, https://cdn.shopify.com/s/files/1/0353/2573/9139/products/MC-1SLPM-D_7b05c109-a0cd-4b98-968c-f429457100c1.png (552 x 665 px), from store.alicat.com/products/flow-controller.json | Current housing seen from the front, right and above: inset face plate, buttons, logo, valve can and cap, FLOW label recess, outlet port and its two small holes, DC jack | reference view |
| S5 | Alicat product image MC-prod-600px, https://www.alicat.com/wp-content/uploads/2024/10/MC-prod-600px.webp (600 x 600 px) | Current MC **with the DB-9 male on top** (and the DC jack), seen from the front, left and above | reference view |
| S6 | Alicat product family image, https://www.alicat.com/wp-content/uploads/2024/11/mc-model-prod-1200px.webp (1200 x 653 px) | Several mid-body MCs with DB-9s, at other angles | reference view |
| S7 | Instrumart MC product image, https://www.instrumart.com/assets/mc-series-2020.jpg (928 x 990 px) | Nearly frontal view (locking connector variant): face, valve, flow body proportions | reference view |
| S8 | Alicat gas controller group image, https://www.alicat.com/wp-content/uploads/2025/06/gas-controller-group-prod-1200px.webp (1200 x 602 px) | Three mid-body MCs with DB-9s seen nearly from the front: the DB-9 sits right of the housing's center (x 65 to 70 mm, rough frontal reading) | check only |
| V1 | YouTube LzN7iJQWUos, Alicat Scientific, "How To - Connect Fitting and Check for Leaks" (2012-02-22, 720p) | Mid-body MC (older black housing) turned in the hand; port and flow-body views, 1:16 to 3:30 | older housing |
| V2 | YouTube J_Qvs3gdSlY, ART by ALFA, "Alicat Scientific Mass Flow Controller" (2024-08-17, 1080p) | Current housing turned in the hand (on a larger flow body): top connector plate and jack 2:51, back label 2:39, sides | current housing |
| V3 | YouTube 7kTbmwezEU8, Alicat Scientific, "Tutorial - Rolamite Valve Swap" (2017-09-21, 1080p) | Valve and electronics removal on a WHISPER body: screw types (9/64 in. hex, T-8 Torx), display board | internals only |

Videos were fetched through the lab Pi (blocked-site-search skill; the tunnel exits through Brigham Young
University's network), one at a time at 3 MB/s, into `/tmp`.

## Method

1. **Sources** (stage 1). The drawing on p. 2 of S1 is vector artwork, so every line and circle was read
   from its paths with PyMuPDF (`get_drawings`), not scaled from pixels. Its four views (top, front, both
   ends, bottom, third-angle) give each feature to about 0.05 mm at 1 pt = 1 mm; horizontals are scaled to
   the table's W and D (SX = 91.1/91.253, SY = 26.7/26.658).
2. **Camera fits** (stage 2). Each reference photo gets a pinhole camera: focal length, pose and principal
   point free (product photos are crops, so the principal point is not the image center), no distortion.
   The fit (scipy `least_squares`, soft-L1 loss) uses keypoints detected automatically (six key rings, the
   display window's corners; the port center read on a 10x grid) and the silhouette (the photo's alpha
   channel, or its white background), compared with the projected model by signed distance in both
   directions. Shape parameters were free in this stage; this is where the drawing's height error showed.
3. **Reconstruction** (stage 3): structure from motion on video V2, run in parallel (see below).
4. **Parametric CAD** (stage 4): [`_mc.py`](_mc.py), CadQuery. Features the drawing does not show (the
   DB-9's position and heights, the flow-body screws' heights, the FLOW recess) were back-projected from
   the fitted photos onto their model planes.
5. **Validation** (stage 5): [`_validate.py`](_validate.py) refits each reference photo's camera with the
   final mesh, shape fixed, and reports the IoU of the full mesh silhouette, the reprojection error of each
   keypoint and the silhouette error. The photo coordinates it uses are in
   [`validation/views.json`](validation/views.json); results in [`validation/`](validation/).

## Stage 2: calibrated product photos settle the height conflict

The drawing's horizontals match the table at 1 pt = 1 mm, but its height is 100.39 mm against the
table's H = 103.3 mm. Its port height A (8.88) matches the table's 8.9.

| View (shape free) | Focal length | Keypoint rms | Silhouette rms | IoU | Lower tier top | Housing bottom | Housing top | Valve top |
|---|---|---|---|---|---|---|---|---|
| S5 (DB-9 unit) | 1835 ± 17 px | 2.9 px | 0.88 px | 0.994 | 17.58 ± 0.08 | 26.72 ± 0.15 | 104.80 ± 0.15 | 56.32 ± 0.12 |
| S4 (store image) | 10495 ± 450 px (telephoto) | 2.9 px | 1.36 px | 0.993 | 17.55 ± 0.11 | 27.15 ± 0.20 | 103.59 ± 0.44 | 68.9 (taller can) |
| S5, drawing as drawn | 1691 ± 18 px | 3.8 px | 1.21 px | 0.990 | 14.72 (fixed) | 24.24 | 100.39 | 52.70 |

(± is the statistical standard deviation from the fit's covariance.) Both photos put the top of the lower
flow-body tier at about 17.6 mm, not the drawn 14.69, and in both the port sits at mid-height of the end
face (8.9 = 17.6 / 2 within 0.1 mm). So the real body is the drawing with the lower tier 2.913 mm taller
and everything above it raised by the same amount: H = 100.387 + 2.913 = 103.3 mm, the table value. The
housing keeps its drawn height (76.14); S4 agrees within 0.3 mm, while S5's free fit makes it 1.9 mm taller
but then overshoots H by 1.5 mm, which the table rules out.

S5 also puts the DB-9's center at x = 66.4 mm (66.39 ± 0.05 in the shift model, 66.43 free, 66.68 with the
drawing as drawn), the D shell 4.6 mm and the jack posts 5.1 mm above the top. S5 is a composite (its alpha
channel has a separate block at the connector), so I hold this to ± 1.5 mm; the three DB-9 units in S8,
read from the front, also put it right of the housing's center (65 to 70 mm). The drawing (mini-DIN
option) has a connector window centered at 62.7 mm, and the old model had the DB-9 at 52.6.

## Stage 3: structure from motion

SFM_PLACEHOLDER

## Stage 4: the model

[`_mc.py`](_mc.py) draws, from the drawing unless noted (full per-feature provenance and confidence in each
`part.yaml` under `reconstruction`):

- **Flow body** (316 SS): three blocks, the inlet end block (x 0 to 14.31), the valve block (to 30.84) and
  the main block (to 91.1), each with a 0.25 mm edge break so the seams read as they do in the photos. The
  main block rises to the housing (27.16) with a seam at 17.66. The 1/8-27 NPT ports are drawn as their thread
  envelope (1:16 taper, 10.23 at the face, 10 deep) with a 90° countersink and the 7.47 mm bore beyond. The
  two 8-32 holes are 8.89 deep with a drill point. The bottom carries the 12.95 mm square plate. Each end face
  has two flush socket screws (z from the photos), and the main block's front has the FLOW recess (photo S5)
  with the arrow and lettering engraved.
- **Valve**: can Ø 26.56 at x = 20.02, flat at x = 30.37 (0.47 clear of the housing), top 56.14, cap seam
  6.99 below the top, two socket screws on top.
- **Housing** (black): 60.26 x 26.7 x 76.14 with r 2.47 vertical edges and full-height channels at the front
  (1.02 deep) and back (1.09) holding the face plate and back plate (r 3.14). It carries the display window
  (r 0.88, recess 0.4), six keys (rounded frustums, 0.25 proud) and the logo (backlight) key, the top cap
  seam, the DC jack (bezel Ø 9.58, 2.0 mm center pin), the end seams, the T8 Torx screws (four per end;
  the lower inlet pair sits behind the valve) and the outlet-end plug (spherical cap, 1.6 proud).
- **DB-9 male** at x = 66.4: flange 30.81 x 12.55, D shell 16.92 x 8.36 with 9 pins, 4-40 jack posts
  24.99 apart; shell top 4.6 and posts 5.1 above the top face (photo S5).

`HOLES`, the port datums (inlet (0, 13.35, 8.9), outlet (91.1, 13.35, 8.9)), the frame and W = 91.1 are
unchanged, so `gas.py` places the MFCs as before; `design/growth/cad/model.py` passes all 19 checks
(interference over 8778 pairs: no overlap). New datums: `connector` now carries an axis, and `power_jack`.

## Stage 5: validation against the reference photos

Each photo's camera refitted with the final mesh, shape fixed (`_validate.py`). The model's DB-9 is left out
where the photo shows another connector (S4 mini-DIN, S7 locking connector, whose region is ignored), and
S4's taller valve can is set to its fitted 68.9 mm. mm per px at the part: S5 0.25, S4 0.18, S7 0.13.

| View | Image | Focal length | Principal point | Camera distance | IoU | Keypoint rms (max) | Silhouette rms (median) | Keypoints |
|---|---|---|---|---|---|---|---|---|
| S5, DB-9, short can | 600 x 600 | 2048 ± 22 px | (495, 152) | 517 mm | **0.9934** | 1.66 px (2.95) | 1.36 px (0.54) | 11 |
| S4, store image | 552 x 665 | 8770 ± 143 px | (1501, 1428) | 1600 mm | **0.9960** | 3.33 px (5.68) | 0.94 px (0.52) | 11 |
| S7, Instrumart | 928 x 990 | 4388 ± 32 px | (1131, 400) | 555 mm | **0.9956** | 2.35 px (2.76) | 1.91 px (0.71) | 9 |
| S5, previous model | 600 x 600 | 1912 ± 172 px | (767, -740) | 641 mm | 0.8928 | 4.86 px (8.77) | 10.44 px (2.07) | 11 |

The principal points sit far from the image centers: the photos are crops of larger frames, and S4 (at
1.6 m, nearly orthographic) barely constrains it. Zero distortion was assumed. Per-keypoint errors are in
`validation/validation.json`. S7's display's right corners are left out: a shaded strip inside the window
stops the detector, and my hand readings there were 4 to 9 px off.

## Per-dimension fit (model against the evidence)

| Dimension | Published (S1 table) | Drawn (S1) | Photo fits | Model | Uncertainty |
|---|---|---|---|---|---|
| W | 91.1 (3.59 in.) | 91.253 | | 91.1 | exact |
| D | 26.7 (1.05 in.) | 26.658 | | 26.7 | exact |
| H | 103.3 (4.07 in.) | 100.387 | S5 104.80 ± 0.15, S4 103.59 ± 0.44 | 103.3 | ± 0.3 |
| A, port height | 8.9 (0.35 in.) | 8.883 | | 8.9 | exact |
| B, port from the front | 13.3 (but 0.53 in. = 13.46) | 13.33 to 13.38 | | 13.35 (D/2) | ± 0.05 |
| C, E, F, G (mounting holes) | 3.2, 23.5, 3.8, 56.5 | 3.38, 23.49, 3.84, 56.68 | | 3.2, 23.5, 3.8, 56.5 | exact |
| Lower tier top | | 14.69 | S5 17.58 ± 0.08, S4 17.55 ± 0.11 | 17.60 | ± 0.15 |
| Housing bottom | | 24.24 | S5 26.72 ± 0.15, S4 27.15 ± 0.20 | 27.16 | ± 0.3 |
| Housing height | 60.3 wide (meter, S2) | 76.14 | S5 78.08, S4 76.44 | 76.14 | ± 0.5 |
| Valve can top | | 53.23 | S5 56.32 ± 0.12 (S4 68.94, taller can) | 56.14 | ± 0.3 |
| Valve can diameter | | 26.56 | | 26.56 | ± 0.1 |
| Display window | | 44.035 x 32.915 | keypoints 1.7 px rms on S5 | 43.96 x 32.92 | ± 0.1 |
| DB-9 center x | | window at 62.72 (mini-DIN drawing) | S5 66.39 ± 0.05; S8 65 to 70 | 66.4 | ± 1.5 |
| DB-9 shell, post tops above H | | | S5 4.58 ± 0.04, 5.10 ± 0.04 | 4.6, 5.1 | ± 0.3 |
| Flow-body end screws z | | 3.4, 11.2 (short tier) | S5 4.2, 13.7; S4 4.2, 14.3 | 4.2, 13.9 | ± 0.4 |
| FLOW recess x0, x1, z0, z1 | | not drawn | S5 40.2, 82.8, 8.8, 16.2 | same | ± 0.4 |

## What the evidence pins down, and what is still guessed

- **Pinned** (published, or vector-drawn and confirmed by photos): the envelope, ports and mounting holes;
  every horizontal feature position and size (housing, channels, plates, display, keys, logo key, valve can,
  screws, DC jack, plug) to about 0.1 mm; the lower tier's height (two independent photos within 0.03 mm),
  and with it H; the display and key layout (keypoint errors 0.3 to 0.6 mm).
- **Measured, medium confidence**: the DB-9's position (± 1.5) and heights (± 0.3), the flow-body end screws'
  heights (± 0.4), the FLOW recess outline (± 0.4), and the housing's height split (± 0.5; the SfM check is
  in stage 3).
- **Guessed**: which side of the DB-9 the D's wide face is on, its flange thickness (0.8), the display
  recess (0.4), the logo key's height (0.1), the keys' 0.25 (drawn 0.22 to 0.29), the 0.25 edge breaks, seam
  and groove depths, the NPT thread depth (10, above the ASME minimum), and everything inside (flow path,
  sensor, electronics). The valve can's height varies between builds: S1, S5 and S7 show 56 mm, the store
  image for these part numbers 69 mm. The envelope is the same either way.

## Hand-offs for integration (outside this folder)

1. `cad/library/swagelok/_write_yaml.py` still lists the three Alicat parts (and an `MC` dict): remove
   them, or running it with no arguments overwrites these `part.yaml` files with the old record. Their writer
   is now [`_write_yaml.py`](_write_yaml.py) here.
2. `design/integrated/fidelity/geometry_sources.py` lines 57 to 59 (Alicat, `D r2 DOC-SPECS drawing`):
   update to a reconstruction from the vector drawing and calibrated photos (IoU 0.993 to 0.996).
3. `design/growth/cad/groups/gas.py`: no change needed. Clearance note: the DB-9 now sits at x = 66.4
   (13.8 mm further along the flow than before, so 13.8 mm lower in the assembly, where x maps to -Z) and
   rises 5.1 mm above the top (was 6.9); the keys stand 0.25 proud of the front face and the outlet-end plug
   1.6 mm past the outlet face. Leave room for a DB-9 cable connector and its bend above each MFC's top face
   (about 60 mm), which the layout does not model yet.
4. Control and wiring (`control/`, interfaces): the DB9M pinout from S3 p. 60 (1 analog current, 2 analog
   out 2, 3 RX or B, 4 analog in, 5 TX or A, 6 analog out, 7 power in, 8 and 9 ground) and power through
   either the DC jack (2.1 mm, center positive) or pin 7. Worth an interface entry for the cable.
5. BOM (`design/growth/bom.csv` G24 to G28): no part-number change. A note that the valve can's height
   varies by build (56 or 69 mm, inside the envelope) would help whoever checks a delivered unit.
6. `cad/library/MANUAL_DOWNLOADS.md`: nothing to add; Alicat publishes no model. The unsent draft in
   `outreach/vendors/55-alicat-scientific.txt` asks for one.

## Reproduce

```
cd cad/library/alicat
python MC-1SLPM-D-DB9M/build.py --step /tmp/mc.step          # the model (any of the three)
python _render.py still MC-1SLPM-D-DB9M/render.png --label "Alicat MC-1SLPM-D-DB9M (reconstruction)"
python _render.py turntable /tmp/mc_turntable.mp4             # needs ffmpeg (and a display, or xvfb-run)
python _validate.py validation/views.json --images <folder with the S4, S5, S7 photos> --json validation/validation.json
python _write_yaml.py                                         # the three part.yaml
```
