# Alicat MC mid-range body: ultra-high-fidelity reconstruction (no vendor CAD)

Parts: MC-100SCCM-D-DB9M (G28), MC-1SLPM-D-DB9M (G24, G25, G27) and MC-2SLPM-D-DB9M (G26). All three use
the same mid-range body (100 SCCM to 20 SLPM full scale, 1/8 in. NPT female ports), so one parametric
model, [`_mc.py`](_mc.py), draws all three; each part's `build.py` and `part.yaml` point to it. Method:
[`../RECONSTRUCTION.md`](../RECONSTRUCTION.md) (Sterling's brief of 2026-12-10). Run 18 of 18 on PR 40.

**Result.** One parametric model with every feature in Alicat's drawing. Its height is corrected by camera fits to three product photos, the housing's drawn height is confirmed by structure from motion on a video (76.6 ± 0.5 mm against 76.14), and the DB-9's position is measured on four units in two more Alicat photos (x = 71.8 ± 0.7). Features the drawing does not settle (FLOW label, end-face screws, housing bottom, the outlet end's stretched side view) are back-projected from the photos and corrected for each photo's own bias, measured on edges of known position. Validated against three reference photos with the final mesh, shape fixed: IoU 0.994 to 0.996, keypoint reprojection error 1.7 to 3.3 px rms (0.3 to 0.6 mm at the part), silhouette error 0.9 to 1.9 px rms. The previous model scored IoU 0.893 and 4.9 px on S5. All published dimensions are matched exactly, and so are the datums `design/growth/cad/groups/gas.py` uses.

![render](MC-1SLPM-D-DB9M/render.png)

Orthographic views at one scale, with the published W, D, H and A dimensioned from the views' own projection
([`views.png`](views.png), `python _render.py sheet`):

![orthographic views](views.png)

Video (unlisted, our renders only: turntable, then front, top, outlet-end and bottom views): https://www.youtube.com/watch?v=v6XxqSNSKHw (video ID `v6XxqSNSKHw`, for the playlist "Autonomous CNT growth instrument: design progression"). Made with `python _render.py turntable` and `python _render.py still --parallel`. It replaces the preliminary cut `dg8ztLiRevw`, which shows the DB-9 at its old place and a turntable that does not turn (the renderer needed a render call before each off-screen screenshot). It predates the later corrections: the sub-millimeter ones (end screws, label) are not visible at its resolution, but its outlet-end plug is still half a cap (fixed since; [`views.png`](views.png) shows the full one).

Alicat publishes no CAD: alicat.com/support/cad-files/ returned 404 on 2026-12-10, the product pages link
no STEP file, and the unsent draft [`outreach/vendors/55-alicat-scientific.txt`](../../../outreach/vendors/55-alicat-scientific.txt)
asks for one. Nothing below was downloaded behind a sign-in. Third-party photos, frames and video stay in
`/tmp` on the runner and are cited here by URL and timestamp only.

## Sources

| Id | Source | What it gives | Confidence |
|---|---|---|---|
| S1 | Alicat DOC-SPECS-MC-MID rev 6 (July 2025), p. 2, https://documents.alicat.com/specifications/DOC-SPECS-MC-MID.pdf | Dimension table, row 100 SCCM to 20 SLPM (W 91.1, D 26.7, H 103.3, A 8.9, B 13.3, C 3.2, E 23.5, F 3.8, G 56.5 mm; about 1.2 lb; 2 x 8-32 UNC x 0.350 in. deep; 1/8 in. NPT female). Its 10 to 50 SCCM row is a smaller body (84.8 x 26.7 x 99.0, A 8.5), not covered here. The drawing is **vector artwork**, with no raster images in it: 1808 paths in five orthographic views (top, front, left and right side, bottom) plus a vector "representative example" (10 SLPM) in axonometric view. Every circle in it is round, so the scale is uniform, and the horizontal dimensions read at exactly **1 pt = 1 mm** (within 0.2 %). | table: high; artwork: high horizontally |
| S2 | Alicat DOC-SPECS-MC-LOW rev 5, DOC-SPECS-M-MID rev 6, DOC-SPECS-MW-MID, DOC-SPECS-MC-HIGH (same URL pattern) | The meter (no valve) has the same 60.3 mm wide body: so the valve block adds 30.8 mm. LOW reuses the MID artwork at another scale, so the artwork is generic for the family. | high |
| S3 | Alicat operating manual DOC-MANUAL-MPL rev 2 (July 2026), https://documents.alicat.com/manuals/DOC-MANUAL-MPL.pdf, pp. 9, 10, 60 | Power through the power jack *or* the multi-pin connector on top; DB9M (male) pinout: 1 analog current, 2 analog out 2, 3 RX or B, 4 analog in, 5 TX or A, 6 analog out, 7 power in, 8 and 9 ground | high |
| S4 | Alicat store product image MC-1SLPM-D, https://cdn.shopify.com/s/files/1/0353/2573/9139/products/MC-1SLPM-D_7b05c109-a0cd-4b98-968c-f429457100c1.png (552 x 665 px), from store.alicat.com/products/flow-controller.json, the one image for all 10 variants of the store's standard configuration (our three DB9M part numbers among them, each with a USB232-6-DB9M cable and PVPS24U supply). It shows a mini-DIN, so it is generic | Current housing seen from the front, right and above: inset face plate, buttons, logo, valve can and cap, FLOW label recess, outlet port and its two small holes, DC jack; a taller valve can | reference view (connector excluded) |
| S5 | Alicat product image MC-prod-600px, https://www.alicat.com/wp-content/uploads/2024/10/MC-prod-600px.webp (600 x 600 px) | Current MC with a DB-9 male on top (and the DC jack), seen from the front, left and above. The DB-9 is pasted in: the alpha channel has a separate block there, 5.4 mm left of where four real units have it | reference view (connector excluded) |
| S6 | Alicat product family image, https://www.alicat.com/wp-content/uploads/2024/11/mc-model-prod-1200px.webp (1200 x 653 px) | Several MCs with DB-9s at other angles; the right and middle units give the DB-9's position | DB-9 position |
| S7 | Instrumart MC product image, https://www.instrumart.com/assets/mc-series-2020.jpg (928 x 990 px) | Nearly frontal view (locking connector variant): face, valve, flow body proportions | reference view |
| S8 | Alicat gas controller group image, https://www.alicat.com/wp-content/uploads/2025/06/gas-controller-group-prod-1200px.webp (1200 x 602 px) | Three MCs seen nearly from the front: the top-center and lower-left units give the DB-9's position; the lower-right one has a 15-pin connector (posts 35 mm apart) | DB-9 position |
| V1 | YouTube LzN7iJQWUos, Alicat Scientific, "How To - Connect Fitting and Check for Leaks" (2012-02-22, 720p) | Mid-body MC (older black housing) turned in the hand; port and flow-body views, 1:16 to 3:30 | older housing |
| V2 | YouTube J_Qvs3gdSlY, ART by ALFA, "Alicat Scientific Mass Flow Controller" (2024-08-17, 1080p) | Current housing turned in the hand (on a larger flow body): top face with the mini-DIN and DC jack 2:40 to 2:51 (square-on at 2:40 and 2:41), back label 2:39, sides; 1:37 to 3:07 used for structure from motion (stage 3) | current housing |
| V3 | YouTube 7kTbmwezEU8, Alicat Scientific, "Tutorial - Rolamite Valve Swap" (2017-09-21, 1080p) | Valve and electronics removal on a WHISPER body: screw types (9/64 in. hex, T-8 Torx), display board | internals only |

Videos were fetched through the lab Pi (blocked-site-search skill; the tunnel exits through Brigham Young
University's network), one at a time at 3 MB/s, into `/tmp`.

## Method

1. **Sources** (stage 1). The drawing on p. 2 of S1 is vector artwork, so every line and circle was read
   from its paths with PyMuPDF (`get_drawings`), not scaled from pixels. Its five views (top, front, both
   ends, bottom, third-angle) give each feature to about 0.05 mm at 1 pt = 1 mm; horizontals are scaled to
   the table's W and D (SX = 91.1/91.253, SY = 26.7/26.658).
2. **Camera fits** (stage 2). Each reference photo gets a pinhole camera: focal length, pose and principal
   point free (product photos are crops, so the principal point is not the image center), no distortion.
   The fit (scipy `least_squares`, soft-L1 loss) uses keypoints detected automatically (six key rings, the
   display window's corners; the port center read on a 10x grid) and the silhouette (the photo's alpha
   channel, or its white background), compared with the projected model by signed distance in both
   directions. Shape parameters were free in this stage; this is where the drawing's height error showed.
3. **Reconstruction** (stage 3): structure from motion on video V2 (pycolmap, SIFT, SAM 2 masks) measures
   the housing's height to width ratio; see [`validation/sfm/`](validation/sfm/README.md). VGGT and ALIKED +
   LightGlue were tried as a third check ([`validation/sfm/vggt/`](validation/sfm/vggt/README.md)).
4. **Parametric CAD** (stage 4): [`_mc.py`](_mc.py), CadQuery. Features the drawing does not show (the
   DB-9's position and heights, the flow-body screws' heights, the FLOW recess) were back-projected from
   the fitted photos onto their model planes, less each photo's bias on that face, fitted to edges of known
   position ([`validation/label_check.py`](validation/label_check.py),
   [`validation/label_bias.py`](validation/label_bias.py)); the DB-9's position from four units in S6 and S8
   ([`validation/db9_check.py`](validation/db9_check.py)).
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
| S7 (Instrumart; used in no earlier fit) | 3637 ± 46 px | 5.6 px | 1.28 px | 0.995 | **17.59 ± 0.08** | 26.76 ± 0.09 | 103.01 ± 0.10 | 55.82 ± 0.09 |
| S7, drawing as drawn | 2852 ± 38 px | 8.5 px | 1.96 px | 0.993 | 14.72 (fixed) | 24.24 | 100.39 | 53.23 |

(± is the statistical standard deviation from the fit's covariance.) Both photos put the top of the lower
flow-body tier at about 17.6 mm, not the drawn 14.69, and in both the port sits at mid-height of the end
face (8.9 = 17.6 / 2 within 0.1 mm). A third photo, S7, used in no fit until the end of the run, gives
17.59 ± 0.08 with its heights free and fits worse as drawn (keypoints 8.5 against 5.6 px rms): three
photos from two sources within 0.04 mm. So the real body is the drawing with the lower tier 2.913 mm taller
and everything above it raised by the same amount: H = 100.387 + 2.913 = 103.3 mm, the table value. The
housing keeps its drawn height (76.14); S4 agrees within 0.3 mm, while S5's free fit makes it 1.9 mm taller
but then overshoots H by 1.5 mm, which the table rules out. The fits' housing-bottom heights (26.72, 27.15,
26.76) are weakly constrained; read from the edge itself in stage 5, the bottom sits at 27.09 to 27.15.

**The DB-9's position.** The drawing shows the mini-DIN option (connector window centered at x = 62.7), so
the DB-9's place comes from photos. S5 puts its center at x = 66.4 (66.39 ± 0.05 in the shift model), but
S5's alpha channel has a separate block at the connector: it is pasted in. Every other DB-9 unit Alicat
shows puts it further along. [`validation/db9_check.py`](validation/db9_check.py) fits a camera to each unit's display corners and
key centers (focal length and pose free), back-projects the two jack-post tops onto the connector's
mid-plane (y = 13.35), and checks the pose by back-projecting the DC jack's opening onto the top face
(drawn at x = 41.10). A second, pose-free estimate uses the jack and the posts alone: they lie on one line
along x at nearly the same depth, so the posts' 24.99 mm spacing scales the jack-to-connector distance
(exact for a frontal view, high by about 2.4 mm at 30 to 35 degrees off axis, as S5 and the S8 lower-left
unit show).

| Unit | Keypoint rms | Post spacing (24.99) | DC jack x (41.10) | DB-9 center x | Jack-ratio estimate |
|---|---|---|---|---|---|
| S8 top-center (near orthographic, f = 6393 px) | 0.70 px | 25.44 | 41.03 | **72.15** | 72.11 |
| S8 lower-left (dual-valve unit, 32 degrees off axis) | 0.61 px | 25.15 | 41.49 | **71.13** | 73.53 |
| S6 right, housing silhouette fit (IoU 0.995) | 1.05 px | 24.83 | 41.08 | **72.21** | 71.11 |
| S6 right, keypoints only | 0.86 px | 25.01 | 33.55 (pose off) | 70.58 | |
| S6 middle, keypoints only | 1.48 px | 24.66 | 26.21 (pose off) | 71.43 | 72.60 |
| S5 (pasted-in connector) | 1.08 px | 25.13 | 41.30 | 66.38 | 68.71 |
| S8 lower-right (15-pin connector) | 0.70 px | 35.12 | hidden | not used | |

The model takes the mean of the three units whose jack lands on its drawn x: **x = 71.8 ± 0.7** (the four
real units' five estimates span 70.6 to 72.2). None of the four is exactly this configuration (S6 and the S8 top-center unit
sit on larger bodies, the S8 lower-left one is a dual-valve controller), but all share this housing, and the
connector belongs to the housing: its x, measured from the inlet end, assumes the housing sits where the
drawing puts it (x 30.84 to 91.1).

Why the drawing does not settle it: its top view marks the connector with a red callout rectangle (29.7 x
12.95, x 48.0 to 77.7) beside the DC jack's red circle, a zone rather than a cutout. V2 shows the mini-DIN
option's top face square-on at 2:40 and 2:41; mapping the top face's midline from the outlet end (91.1), the
jack (41.1) and the valve-side end (30.84; blurred, ± 15 px) puts the mini-DIN's center at x ≈ 57 ± 2.5
(55.5 to 55.8 from the outlet end and jack alone). So the mini-DIN and the DB-9 sit at different places
inside the callout, 15 mm apart, and neither the drawing nor S4 (mini-DIN) constrains the DB-9. The flange (56.4 to 87.2) stays inside the top panel (32.5 to 89.6). The
D shell (4.6 mm) and the post tops (5.1 mm above the top) are from S5's fit; the other units' post tops
come out 4.53 to 5.37 mm (mean 4.88 ± 0.10 over 8 posts), inside the ± 0.3. The old model had the DB-9 at 52.6.

## Stage 3: structure from motion

The housing is the same on every MC body, so a hand-held video of any current MC can check its height.
V2 (1:37 to 3:07, the unit turned in the hands) went through structure from motion: 175 sharp keyframes,
SAM 2 masks of the unit (hands and table masked out), SIFT features and pycolmap's incremental mapper with
one shared camera. Full record: [`validation/sfm/README.md`](validation/sfm/README.md).

- **Intrinsics** (self-calibrated, 1920 x 1080): f = 885.4 px (back-face model) and 894.0 px (front-face
  model), about 94 degrees horizontal field of view, k1 = −0.006 to −0.008, principal point at the center.
- **Models**: back face and top, 28 images, 4,532 points, mean reprojection error 0.43 px; front face, 34
  images, 782 points, 0.76 px. The first run folded the front and back onto one plane (SIFT matched the
  repeated logo and text across faces); keeping cross-face pairs only within 2 s of each other fixed it.
- **Housing height / width = 1.270 ± 0.009** on both faces (back 1.2702 over 13 views, front 1.2701 over 4,
  separate models), from image-gradient edges back-projected onto the fitted face plane, with the bottom
  at the flow body's top surface. With the width 60.3 mm: **76.6 ± 0.5 mm**. The drawing's 76.14 is 1σ away;
  S5's free-fit 78.1 is 2.7σ away. The model keeps 76.14.
- **Why S5's free fit read 78.1**: the flow body's polished top mirrors the black housing, so a dark band
  sits under the housing. Outlines that take it in give 1.29 (the SAM masks did, by 1.1 mm on average);
  S5's alpha channel likely does the same.
- **Depth / width = 0.43 ± 0.01** from top-face silhouettes (26.7 / 60.3 = 0.443 published): a rough check,
  biased low by the rounded edges. No single model linked the front, ends and back (fast turns, dark ends),
  so there is no face-to-face depth. ALIKED with LightGlue, and VGGT, were tried afterwards (next bullet).
- **VGGT, a third check (CPU).** VGGT-1B (24 frames in about 10 minutes, 10.2 GB) could not register the
  front and back faces in one reconstruction either. On full frames its cameras follow the static table; with
  the background blanked each frame's housing is good (faces at 87 to 92 degrees), but the poses scatter
  across the flip. Within single depth maps it gives depth / width 0.42 ± 0.03 (0.443 published) and height /
  width 1.31 (1.29 to 1.42, against 1.27 above). Its focal length runs 7 to 10 % long: 978 px on full frames
  and 958 px on the flip segment (medians), against 885 to 894. ALIKED + LightGlue + pycolmap folded or split the same frames, except the back face
  alone (f = 886.6 px, as COLMAP). So VGGT agrees at the 5 to 10 % level and does not tighten the numbers
  above; nothing in the model rests on it ([`validation/sfm/vggt/`](validation/sfm/vggt/README.md)).
- **Not run: Depth Anything V2 and MASt3R.** Monocular depth (Depth Anything V2), which the method allows only
  as a prior, had nothing left to inform: every dimension is published, drawn or fixed by the calibrated photo fits,
  and VGGT's per-frame depth maps already gave the single-image check. MASt3R was the alternative to VGGT in
  the brief, and VGGT ran. What stopped every method here was the video itself: the unit is flipped fast, so
  few frames see both faces, and a matching-based method would likely hit the same gap.

![per-view housing height / width](validation/sfm/hw_ratio_per_view.png)

## Stage 4: the model

[`_mc.py`](_mc.py) draws, from the drawing unless noted (full per-feature provenance and confidence in each
`part.yaml` under `reconstruction`):

- **Flow body** (stainless steel: S1's wetted materials are 302, 303, 304, 316L and 430FR stainless with no
  aluminum; it does not say which grade the body is): three blocks, the inlet end block (x 0 to 14.31), the valve block (to 30.84) and
  the main block (to 91.1), each with a 0.25 mm edge break so the seams read as they do in the photos. The
  main block rises to the housing (27.16) with a seam at 17.66. The 1/8-27 NPT ports are drawn as their thread
  envelope (1:16 taper, 10.23 at the face, 10 deep) with a 90° countersink and the 7.47 mm bore beyond. The
  two 8-32 holes are 8.89 deep with a drill point. The bottom carries the 12.95 mm square plate. Each end face
  has two flush socket screws (z 3.8 and 13.9, from three photos; stage 5), and the main block's front has the FLOW recess with the
  arrow and lettering engraved (photos S4, S5, S7, back-projected with their validated cameras:
  [`validation/label_check.py`](validation/label_check.py)). Each photo's own bias is subtracted first: it is
  fitted on the same face to edges of known position (block seam, outlet edge, tier seam, bottom edge), and runs
  −0.04 to −0.88 in x and +0.09 to +0.39 in z ([`validation/label_bias.py`](validation/label_bias.py)). The
  recess spans x 39.7 to 82.1 and z 8.55 to 16.65, with the arrow from 41.6 to 79.8 at z 11.1. The first
  reading, from S5 alone in stage 2 (40.2 to 82.8, 8.8 to 16.2), was within 0.5 mm of these.
- **Valve**: can Ø 26.56 at x = 20.02, flat at x = 30.37 (0.47 clear of the housing), top 56.14, cap seam
  6.99 below the top, two socket screws on top.
- **Housing** (black): 60.26 x 26.7 x 76.14 with r 2.47 vertical edges and full-height channels at the front
  (1.02 deep) and back (1.09) holding the face plate and back plate (r 3.14). It carries the display window
  (r 0.88, recess 0.4), six keys (rounded frustums, 0.25 proud) and the logo (backlight) key, the top cap
  seam, the DC jack (bezel Ø 9.58, 2.0 mm center pin), the end seams, the T8 Torx screws (four per end;
  the lower inlet pair sits behind the valve) and the outlet-end plug (spherical cap, 1.6 proud; until the
  orthographic sheet showed it, only its upper half was modeled, because CadQuery's `makeSphere` defaults to a
  hemisphere; the full cap adds 14 mm³ and changes no validation number).
- **DB-9 male** at x = 71.8 (four units in S6 and S8): flange 30.81 x 12.55, D shell 16.92 x 8.36 with 9
  pins, 4-40 jack posts 24.99 apart; shell top 4.6 and posts 5.1 above the top face (photo S5).

`HOLES`, the port datums (inlet (0, 13.35, 8.9), outlet (91.1, 13.35, 8.9)), the frame and W = 91.1 are
unchanged, so `gas.py` places the MFCs as before. Built with this model, `design/growth/cad/model.py` puts no
MFC in any of its 8778 interference pairs (all 19 checks passed at stage 4; on the branch at 144c03a its
run-configuration check fails on other reconstructions' parts, hand-off 7). New datums: `connector` now
carries an axis, and `power_jack`.

## Stage 5: validation against the reference photos

Each photo's camera refitted with the final mesh, shape fixed (`_validate.py`). The model's DB-9 is left out,
and its region ignored, where the photo shows another connector (S4 mini-DIN, S7 locking connector) or a
pasted-in one (S5); S4's taller valve can is set to its fitted 68.9 mm. mm per px at the part: S5 0.25, S4
0.18, S7 0.13.

| View | Image | Focal length | Principal point | Camera distance | IoU | Keypoint rms (max) | Silhouette rms (median) | Keypoints |
|---|---|---|---|---|---|---|---|---|
| S5, DB-9, short can | 600 x 600 | 2069 ± 23 px | (489, 150) | 522 mm | **0.9944** | 1.70 px (3.17) | 1.26 px (0.49) | 11 |
| S4, store image | 552 x 665 | 8770 ± 143 px | (1501, 1428) | 1600 mm | **0.9960** | 3.33 px (5.68) | 0.94 px (0.52) | 11 |
| S7, Instrumart | 928 x 990 | 4388 ± 32 px | (1131, 400) | 555 mm | **0.9956** | 2.35 px (2.76) | 1.91 px (0.71) | 9 |
| S5, previous model | 600 x 600 | 1912 ± 172 px | (767, -740) | 641 mm | 0.8928 | 4.86 px (8.77) | 10.44 px (2.07) | 11 |

The principal points sit far from the image centers: the photos are crops of larger frames, and S4 (at
1.6 m, nearly orthographic) barely constrains it. Zero distortion was assumed. Per-keypoint errors are in
`validation/validation.json`. S7's display's right corners are left out: a shaded strip inside the window
stops the detector, and my hand readings there were 4 to 9 px off. The four DB-9 units of the stage 2 check
are keypoint-only views of the housing's face (0.6 to 1.5 px rms, `validation/db9_check.json`), and the
housing's silhouette fit on the S6 right unit reaches IoU 0.995.

**Outlet end, from S4.** The housing's outlet end was modeled by stretching the drawing's side view between the
tier top and H, so S4's view of that face tests the stretch (`validation/label_points.json`, back-projected
onto x = 91.1). The face's top edge and bottom seam read 0.52 to 0.82 mm high there, about S4's keypoint
residual (3.3 px at 0.18 mm per px). Less that bias, the four Torx screws sit at z 99.49 and 30.88 (model
99.42, 31.06) and the plug at 50.67 (50.70); across the face the screws read y 8.77 to 9.00 and 17.46 (9.02,
17.68). The seam reads y 13.4 and runs through the plug, where the drawing puts it at 13.86. The drawn inlet
seam (12.785) mirrors that about mid-depth, so one side view may show it mirrored, but S7's inlet end is too
dark to settle it (12.8 to 15.3). Both stay as drawn, inside 2 % of D.

**Housing bottom, from its edge.** The shape-free fits of stage 2 put the housing's bottom at 26.72 (S5) and
26.76 (S7), 0.4 below the drawn 27.16, but that height barely moves their silhouettes. Read directly instead,
the edge between the black housing and the main block, back-projected onto y = 0 and corrected for each
photo's bias (from the same edge checks as the FLOW label, extrapolated from z 0 and 17.66), sits at 27.13
(S4), 27.15 (S5) and 27.09 (S7). Their mean, 27.12, is 0.04 from the model; raw, they read 27.64, 27.42 and
27.12 ([`validation/label_bias.json`](validation/label_bias.json)).

**Flow-body end screws.** Read the same way on the end faces, with each face's bias fitted to its own bottom
edge and port center, the lower screws sit at z 3.79 (S4, outlet), 3.75 (S5) and 3.89 (S7, inlet), and the upper
ones at 13.94, 13.69 and 14.17. Their means, 3.81 and 13.93, are centered on the port axis (8.87 against 8.9).
The model's lower pair moves from 4.2, an earlier reading without the bias check, to 3.8. S5 needed the check
most: its inlet end tilts, reading 0.47 low at the front and 0.46 high at the back.

## Per-dimension fit (model against the evidence)

| Dimension | Published (S1 table) | Drawn (S1) | Photo fits | Model | Uncertainty |
|---|---|---|---|---|---|
| W | 91.1 (3.59 in.) | 91.253 | | 91.1 | exact |
| D | 26.7 (1.05 in.) | 26.658 | | 26.7 | exact |
| H | 103.3 (4.07 in.) | 100.387 | S5 104.80 ± 0.15, S4 103.59 ± 0.44, S7 103.01 ± 0.10 | 103.3 | exact (both roundings: 103.25 to 103.35) |
| A, port height | 8.9 (0.35 in.) | 8.883 | | 8.9 | exact |
| B, port from the front | 13.3 mm and 0.53 in. (both roundings hold for 13.335 to 13.35) | 13.33 to 13.38 | | 13.35 (D/2, centered) | ± 0.05 |
| C, E, F, G (mounting holes) | 3.2, 23.5, 3.8, 56.5 | 3.38, 23.49, 3.84, 56.68 | | 3.2, 23.5, 3.8, 56.5 | exact |
| Lower tier top | | 14.69 | S5 17.58 ± 0.08, S4 17.55 ± 0.11, S7 17.59 ± 0.08 | 17.60 | ± 0.15 |
| Housing bottom | | 24.24 | edge, less each photo's bias: S4 27.13, S5 27.15, S7 27.09 (shape fits, weakly constrained: S5 26.72 ± 0.15, S4 27.15 ± 0.20, S7 26.76 ± 0.09) | 27.16 | ± 0.2 |
| Housing height | 60.3 wide (meter, S2) | 76.14 | SfM (V2) 76.6 ± 0.5; S7 76.25; S4 76.44; S5 78.08 | 76.14 | ± 0.5 |
| Valve can top | | 53.23 | S5 56.32 ± 0.12, S7 55.82 ± 0.09 (S4 68.94, taller can) | 56.14 | ± 0.3 |
| Valve can diameter | | 26.56 | | 26.56 | ± 0.1 |
| Display window | | 44.035 x 32.915 | keypoints 1.7 px rms on S5 | 43.96 x 32.92 | ± 0.1 |
| DC jack x | | 41.10 | S8 41.03, S6 41.08, S8 41.49 (back-projected; the DB-9 check's pose test) | 41.10 | ± 0.3 |
| DB-9 center x | | zone 48.0 to 77.7 (connector callout) | S8 72.15 (jack ratio 72.11), S8 71.13, S6 72.21; S6 keypoints only 70.58, 71.43; S5 66.38 (pasted in) | 71.8 | ± 0.7 |
| DB-9 shell, post tops above H | | | S5 4.58 ± 0.04, 5.10 ± 0.04 (pasted-in connector); four real units' posts 4.53 to 5.37, mean 4.88 ± 0.10 | 4.6, 5.1 | ± 0.3 |
| Flow-body end screws z | | 3.4, 11.2 (short tier) | less each end face's bias: S4 3.79, 13.94; S5 3.75, 13.69; S7 3.89, 14.17 | 3.8, 13.9 | ± 0.25 |
| Housing outlet end: Torx z, plug z | | 99.42, 31.06; 50.70 (side view, stretched) | S4 99.49, 30.88; 50.67 (less the face's 0.5 to 0.8 bias) | 99.42, 31.06; 50.70 | ± 0.2 |
| Housing end seams y (inlet, outlet) | | 12.785, 13.86 | S4 outlet 13.4 (through the plug); S7 inlet 12.8 to 15.3 | 12.785, 13.86 | ± 0.5 |
| FLOW recess x0, x1, z0, z1 | | not drawn | less each photo's bias: S4 39.3, 81.25, 8.2, 16.6; S5 39.8, 82.9, 8.85, 16.7; S7 39.8, 82.3 (older label, z 4.1 to 12.8) | 39.7, 82.1, 8.55, 16.65 | ± 0.5 |

## What the evidence pins down, and what is still guessed

- **Pinned** (published, or vector-drawn and confirmed by photos): the envelope, ports and mounting holes;
  every horizontal feature position and size (housing, channels, plates, display, keys, logo key, valve can,
  screws, DC jack, plug) to about 0.1 mm; the lower tier's height (three photos from two sources within 0.04 mm),
  and with it H; the housing's height (drawn 76.14; structure from motion 76.6 ± 0.5); the display and key
  layout (keypoint errors 0.3 to 0.6 mm); the heights of the outlet end's Torx screws and plug (S4, ± 0.2);
  the housing's bottom edge (27.16; its edge in three photos, bias-corrected, 27.09 to 27.15).
- **Measured, medium confidence**: the DB-9's position (± 0.7, four units) and heights (± 0.3), the
  flow-body end screws' heights (± 0.25, three photos, centered on the port axis), the FLOW label (± 0.5, three photos); the end seams' y (± 0.5: drawn, and S4 reads the outlet one 0.46 nearer mid-depth).
- **Guessed**: which side of the DB-9 the D's wide face is on (no source settles it: the four real units in S6
  and S8 are seen from only 3 to 5° above the top, at 1.8 to 2.2 px per mm, so the two pin rows project within
  half a pixel of each other; S5's connector is pasted in; none of the three videos shows a DB-9 from above;
  and the manual's pinout figure is a bare connector face), its flange thickness (0.8), the display
  recess (0.4), the logo key's height (0.1), the keys' 0.25 (drawn 0.22 to 0.29), the 0.25 edge breaks, seam
  and groove depths, the NPT thread depth (10, above the ASME minimum), and everything inside (flow path,
  sensor, electronics). The valve can's height varies between builds: S1, S5 and S7 show a short can
  (56 mm), the store's generic image (S4, mini-DIN) a 69 mm one. The envelope is the same either way.

## Hand-offs for integration (outside this folder)

1. `cad/library/swagelok/_write_yaml.py`: done on the branch (it no longer lists the Alicat parts and points
   to [`_write_yaml.py`](_write_yaml.py) here).
2. `design/integrated/fidelity/geometry_sources.py` lines 57 to 59 (Alicat, `D r2 DOC-SPECS drawing`):
   update to a reconstruction from the vector drawing, calibrated photos and video SfM (IoU 0.994 to 0.996).
3. `design/growth/cad/groups/gas.py`: placement unchanged. Line 526 labels the MFCs "aluminum body, 316
   wetted", but S1 p. 1 lists no aluminum among the wetted materials (302, 303, 304, 316L and 430FR stainless;
   FKM, alumina ceramic, brass, glass, gold, epoxy, silicone rubber, polyamide, silicon), so the flow body is
   stainless: "stainless flow body" would be right (S1 does not give the grade). The report lists their mass as not modeled; S1 gives 1.2 lb
   (`mass_g: 544` in each part.yaml). Clearance note: the DB-9 now sits at x = 71.8
   (19.2 mm further along the flow than the old model's 52.6, so 19.2 mm lower in the assembly, where x maps
   to -Z) and rises 5.1 mm above the top (was 6.9); the keys stand 0.25 proud of the front face and the
   outlet-end plug 1.6 mm past the outlet face. A DB-9 cable hood and its bend need about 60 mm above each
   MFC's top face, which the layout does not model yet, but there is room: sweeping a 40 x 18 mm column up from
   each DB-9 (and a 14 mm one from each DC jack) through the built assembly, the first part met is at least
   173 mm away (Ar MFC: the preheat tube at 173; He and O2 mix: the inlet cap at 176; C2H4 and H2: nothing
   within 400 mm; [`validation/assembly_clearance.py`](validation/assembly_clearance.py), same numbers on
   the branch at 144c03a).
4. Control and wiring (`control/`, interfaces): the DB9M pinout from S3 p. 60 (1 analog current, 2 analog
   out 2, 3 RX or B, 4 analog in, 5 TX or A, 6 analog out, 7 power in, 8 and 9 ground) and power through
   either the DC jack (2.1 mm, center positive) or pin 7. Each store kit (BOM link) includes a USB232-6-DB9M
   USB-to-serial cable and a PVPS24U 24 V supply, so the cable's DB-9 female hood and the jack plug set the
   clearance above each MFC. Worth an interface entry for the cable.
5. BOM (`design/growth/bom.csv` G24 to G28): no part-number change. A note that the valve can's height
   varies by build (56 or 69 mm, inside the envelope) would help whoever checks a delivered unit. **If G28
   becomes a 50 SCCM unit** (its BOM note, for the low end of REQ-303), Alicat's table puts 10 to 50 SCCM on a
   smaller body: 84.8 x 26.7 x 99.0 mm, port height A 8.5, same mounting holes. This model does not cover it,
   and `gas.py` hard-codes `W_MFC = 91.1` for the run length, so the panel layout would change too.
6. `cad/library/MANUAL_DOWNLOADS.md`: nothing to add; Alicat publishes no model. The unsent draft in
   `outreach/vendors/55-alicat-scientific.txt` asks for one.
7. Branch state, not Alicat: the `HEX_TOP` break (`_swagelok.py` dropped it in ed87684) is fixed by 6494ae7
   (KASW025025 rebuilt for the `_swagelok` API), so the clearance sweep no longer patches it at run time.
   `design/growth/cad/model.py` builds; with this model no MFC is in any interference pair, but its
   run-configuration interference check still fails on parts from other reconstructions (cell cross with the
   stage and gate hardware, gate adapter with the gate, viewport flange, top reducer and top nipple with the
   heater top, metering valve with its brackets).

## Reproduce

```
cd cad/library/alicat
python MC-1SLPM-D-DB9M/build.py --step /tmp/mc.step          # the model (any of the three)
python _render.py still MC-1SLPM-D-DB9M/render.png --label "Alicat MC-1SLPM-D-DB9M (reconstruction)"
python _render.py turntable /tmp/mc_turntable.mp4             # needs ffmpeg (and a display, or xvfb-run)
python _render.py sheet views.png --label "Alicat MC-100SCCM, -1SLPM, -2SLPM-D-DB9M"   # orthographic views
python _validate.py validation/views.json --images <folder with the S4, S5, S7 photos> --json validation/validation.json
python _write_yaml.py                                         # the three part.yaml
```

Software that made the committed files: Python 3.12.16, CadQuery 2.8.0 (cadquery-ocp 7.9.3.1.1), pyvista 0.49.3
(VTK 9.6.2, off-screen under `xvfb-run`), opencv-python-headless 5.1.0.95, SciPy 1.18.1, NumPy 2.5.5, PyMuPDF 2.2
(the drawing's paths), PyYAML 6.0.4 and ffmpeg 8.0.1 (the clip). Structure from motion and VGGT list theirs in
[`validation/sfm/README.md`](validation/sfm/README.md) and [`validation/sfm/vggt/README.md`](validation/sfm/vggt/README.md).

Checked on the final code (2026-12-10): `_validate.py` and `validation/db9_check.py` reproduce the results in
`validation.json` and `db9_check.json` exactly, `_write_yaml.py` rewrites the three `part.yaml` unchanged, and
`_render.py still` reproduces `MC-1SLPM-D-DB9M/render.png` pixel for pixel.
