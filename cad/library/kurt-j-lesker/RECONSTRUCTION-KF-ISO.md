# Kurt J. Lesker KF (ISO-KF) and ISO-K hardware: ultra-high-fidelity reconstruction

Reconstruction 12 of 18 (PR 40), following [`../RECONSTRUCTION.md`](../RECONSTRUCTION.md). It covers 18 parts:
the clamps QF16-075-C, QF25-100-C, QF40-150-C and QF50-200-C; the centering rings QF16-075-SRV, QF25-100-SRV,
QF40-150-SRV, QF50-200-SRV and QF63-SAVR; the nipples and reducers QF25XQF16, QF40XQF25 and QF50XQF40; the
QF40-150-6X cross; the QF50-200-T tee; the QF40-150-SB blank; the MH-QF-B24 bellows; the QF-SSC-ALM claw clamp;
and the QF40XVC100 quick-connect. This file is the shared method and source log. Each part's folder has its own
short `RECONSTRUCTION.md` with its fit table.

Status: complete (2026-12-10): S1 sources [`e976aaf`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/commit/e976aaf), S2 measurement [`33a2cd8`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/commit/33a2cd8), S3 models [`d119136`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/commit/d119136) and [`a15f1a7`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/commit/a15f1a7), S4 validation [`8847e00`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/commit/8847e00) to [`01a6100`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/commit/01a6100), S5 records [`6789ab2`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/commit/6789ab2) to [`e63e029`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/commit/e63e029).

## Sources (stage S1, 2026-12-10)

Third-party images, pages and files are kept in `/tmp` on the runner and are never committed. They are cited
here by URL.

| No. | Source | What it gives | Confidence |
|---|---|---|---|
| 1 | Lesker, KF technical note, Figure 6C, <https://www.lesker.com/newweb/flanges/flanges_technicalnotes_kf_1.cfm> | KF10 to KF50 in inches: flange OD; ring-lip counterbore diameter; 0.10 in. counterbore depth; 0.12 in. rim; 15° back taper (from the face plane); the blank's 0.20 in. thickness and its annular lip groove (inner diameters 0.24, 0.44, 0.79, 1.38 and 1.82 in.) | high (the maker's drawing) |
| 2 | Lesker part pages (spec tables) and the `https://www.lesker.com/part/api/<PN>.svg` drawings | Printed dimensions only. The SVGs are schematic and not to scale: for QF50XQF40 the flange OD to bore ratio drawn is 4.2, against 2.2 in the printed numbers. Twelve of the 18 parts return Lesker's placeholder SVG | high for the printed numbers |
| 3 | Lesker's product-page 3D viewer meshes, `https://www.lesker.com/inline3d/<pn>.iv3d` (public, no sign-in; FinalMesh format) | The maker's own geometry for all 18 parts. Each file's metadata names its source as Lesker's STEP, for example `.../Web Drawings/Flanges/QF/CLAMPS/QF40-150-C.stp`. Decoded with a port of the viewer's own loader. Used **only for checks** (measured dimensions, silhouette IoU, surface distance), like vendor CAD: never committed, uploaded or rendered for publication | high (maker's CAD, tessellated) |
| 4 | Leybold Full Line Catalog 2025/02, Flanges and Fittings, <https://www.leybold.com/content/dam/brands/leybold/downloads/catalogue-chapters-pdf/080_EN_Flange_Fittings.pdf>, pp. 11 to 17 | ISO-KF centering ring: lip OD d, ID d1, lip length h = 8 mm, spacer h1 = 3.9 mm. O-ring cord s = 5 mm and ID d. Outer centering ring. Clamping ring (ADC 12 cast aluminum): ring OD a, lug length b and width c, with a maximum wing-nut torque of 2 N m. Recess diameters 12.2, 17.2, 26.2, 41.2 and 52.4 mm | high (DIN 28403 and ISO 2861 maker) |
| 5 | Pfeiffer (Adixen) Flanges and Fittings catalog, C26, copy at <https://www.idealvac.com/files/literature/19_Pfeiffer_Adixen_Alcatel_Vacuum_Components_Flanges_And_Fittings.pdf> | Aluminum clamp A, B and C (KF40: 90 x 70 x 16 mm). ISO-K DN63 flange (95 mm OD, 12 mm thick). ISO-K centering ring DN63 (70, 68, 8 and 4 mm). ISO-K single claw (M8, 35 and 23.5 mm). ISO-F rotatable flange DN63 (110 mm bolt circle, 4 holes of 9 mm, 130 mm OD) | high |
| 6 | Lesker, ISO technical note, Tables 1 to 3, <https://www.lesker.com/newweb/flanges/flanges_technicalnotes_iso_1.cfm> | ISO centering ring (Table 1): ISO63 lip OD 2.756 in. (70 mm), lip ID 2.63 in. (66.8 mm), thickness 0.154 in. (3.9 mm). ISO-K flange (Table 2): ISO63 OD 3.74 in. (95 mm), thickness 0.47 in. (11.94 mm), 3 clamps minimum and 4 optimal, assembly diameter 5.00 in. (127 mm). ISO-F (Table 3): ISO63 OD 130 mm, 4 holes of 9 mm on a 110 mm bolt circle | high (the maker's tables) |
| 7 | Leybold catalog (source 4), p. 12, centering rings | ISO-KF ring lip OD d (17, 26, 41, 52 mm for KF16, 25, 40, 50), ID d1 (16, 25, 40, 50 mm for the aluminum ring; 14, 23, 38, 48 mm for the stainless one), lip length h = 8 mm and web (spacer) h1 = 3.9 mm, the same for every size: the closed KF joint's face-to-face gap | high |
| 8 | Leybold catalog (source 4), p. 15, clamping rings (ADC 12) | Clamp ring OD a: 45, 55, 70, 92 mm; lug-to-lug length b: 63, 72, 90, 113 mm; width c: 16, 16, 16, 20 mm (DN10/16, 20/25, 32/40, 50); maximum wing-nut torque 2 N m. Pfeiffer's KF16 length is 61 mm | high (an envelope, not Lesker's casting) |
| 9 | Leybold catalog (source 4), p. 27, bellows and hoses with flanges | DN25 flexible hose: OD d1 = 33 mm, wall 0.2 mm, smallest inside bend radius 103 mm for repeated bending and 63 mm for a single bend (the table labels it "Max. bending radius (inside)"; it is the limit not to go below). DN16: 22.8 mm, 68.5 and 50 mm. Lesker publishes no bend radius for MH-QF-B24, so these are the bend limits used, flagged as another maker's | medium (same class of hose, not Lesker's) |
| 10 | John Morris Group turntable videos (YouTube, public): Lesker QF25-100-C, <https://www.youtube.com/watch?v=yZifIk3e-po>, and QF16-075-C, <https://www.youtube.com/watch?v=2Os3C5cARsw> (18 s each) | The exact parts on a turntable: silhouettes for IoU, structure from motion for intrinsics and reprojection error, the wing-nut and hinge shapes. Frames stay in `/tmp`; cited by URL and timestamp | high for shape, scale from the mesh |

### Standards facts carried into the model (S1)

- **KF joint gap.** Both makers' rings have a 3.9 mm web (Leybold h1, source 7; Lesker's ISO note gives the same
  0.154 in. for ISO rings, source 6). The earlier model used 4.0 mm; S2 measures Lesker's own rings.
- **ISO63 ring.** Lip OD 70 mm and web 3.9 mm (source 6), not the 70.5 mm lip and 8 mm gap in
  `standards/vacuum_flanges.py`. Reconstruction 11 found the 70.5 mm lip overlapping the 70.004 mm counterbore of
  F0450XQF63 by 98 mm³.
- **ISO-K claw.** ISO-K flanges have no rim groove: the claw grips the flange's chamfered back face (source 5,
  ISO-K single claw). Reconstruction 11 found the old claw overlapping by 111 mm³.
- **Clamp envelopes.** Sources 5 and 8 bound each clamp's ring OD, lug length and width; Lesker's own casting
  (source 3) sets the shape.
- **Bellows bend radius.** Source 9 (DN25 hose, 103 mm inside radius for repeated bending, so about 120 mm on the
  centerline of a 33 mm hose).

## Method (stages S2 to S5)

1. **Measurement (S2).** Lesker's viewer meshes were decoded in `/tmp` and measured with
   [`kf_recon/measure_meshes.py`](kf_recon/measure_meshes.py): radius and axial levels from vertex clusters (vertices
   lie on the true surface, so they carry no chord sag; 0.01 mm), plane sections for the clamps, the claw and the
   quick-connect (0.03 mm). Two files are not in mm: MH-QF-B24 is in meters and QF25-100-C in inches (both fixed by
   the published flange OD and length). Every number, with its uncertainty and whether it is measured or a rule, is
   in [`kf_recon/measured.yaml`](kf_recon/measured.yaml).
2. **Models (S3).** One shared module, [`_kf.py`](_kf.py), builds the ISO-KF flange profile (0.120 in. rim, 15° back
   taper, 2.667 deep counterbore), the plate-, ring- and lip-style flanges, the centering rings with free or installed
   O-rings, and the hinged clamps as nine pieces each (two half rings, hinge link, two hinge pins, pivot pin, swing
   bolt, washer, wing nut). Each part's `build.py` keeps its datums and call signature, so every caller in `design/`
   runs unchanged. All 18 build valid, with no internal overlaps; a KF joint at the models' 4.0 mm gap has zero
   overlap between flanges, ring, O-ring and every clamp piece, and each clamp flank bears on both flange tapers at
   its lip edge ([`kf_recon/joint_sections.png`](kf_recon/joint_sections.png)).
3. **Validation (S4).** [`kf_recon/score_vs_cad.py`](kf_recon/score_vs_cad.py) scores each reconstruction against
   Lesker's mesh: registration (clamps and claw in Lesker's own frame; the rest by ICP over the 24 axis turns),
   silhouettes in 14 orthographic views (the six axis views and the eight corner views; through-holes kept), the outline
   distance both ways (the orthographic reprojection error), and the surface distance both ways from 20k points.
   Numbers only, in [`kf_recon/scores_vs_cad.json`](kf_recon/scores_vs_cad.json). The two clamps with turntable
   videos were also scored through calibrated cameras ([`kf_recon/video/`](kf_recon/video/README.md)). The growth and
   mechanical models were re-run before and after. A KF40 joint animation was motion-checked (64 poses, exact
   booleans) before rendering.
4. **Records (S5).** [`kf_recon/write_part_yaml.py`](kf_recon/write_part_yaml.py) writes each `part.yaml` from
   `build.py`, `measured.yaml` and the scores, and [`kf_recon/write_part_notes.py`](kf_recon/write_part_notes.py)
   writes each part's `RECONSTRUCTION.md` from it.

## Results against Lesker's CAD (14 orthographic views each)

IoU of the silhouettes (mean and minimum over the views), outline distance (mean over views, and the 95th percentile
in the worst view), and surface distance both ways. Pixel size 0.05 mm (0.38 mm for the 610 mm bellows). Lesker's
viewer meshes are coarse on small radii, which puts a floor of about 0.05 mm under every number.

| Part | State scored | IoU mean | IoU min | Outline mean (mm) | Outline p95, worst view (mm) | Surface ours to CAD, median / p95 (mm) | CAD to ours, median / p95 (mm) |
|---|---|---|---|---|---|---|---|
| [QF16-075-C](QF16-075-C/RECONSTRUCTION.md) | as built | 0.9890 | 0.9835 | 0.149 | 4.40 | 0.007 / 0.58 | 0.004 / 0.18 |
| [QF25-100-C](QF25-100-C/RECONSTRUCTION.md) | as built | 0.8723 | 0.7804 | 0.960 | 7.48 | 0.202 / 4.13 | 0.172 / 2.90 |
| [QF25-100-C](QF25-100-C/RECONSTRUCTION.md) | wing nut turned 90 deg | 0.9524 | 0.9433 | 0.390 | 2.40 | 0.185 / 3.50 | 0.157 / 1.16 |
| [QF40-150-C](QF40-150-C/RECONSTRUCTION.md) | as built | 0.9913 | 0.9881 | 0.067 | 0.18 | 0.017 / 2.22 | 0.017 / 1.35 |
| [QF50-200-C](QF50-200-C/RECONSTRUCTION.md) | as built | 0.9906 | 0.9865 | 0.102 | 0.48 | 0.027 / 0.64 | 0.020 / 0.61 |
| [QF16-075-SRV](QF16-075-SRV/RECONSTRUCTION.md) | free O-ring | 0.9727 | 0.9567 | 0.095 | 0.25 | 0.080 / 1.31 | 0.055 / 0.23 |
| [QF16-075-SRV](QF16-075-SRV/RECONSTRUCTION.md) | metal only | 0.9686 | 0.9214 | 0.057 | 1.20 | 0.042 / 1.32 | 0.031 / 0.07 |
| [QF25-100-SRV](QF25-100-SRV/RECONSTRUCTION.md) | free O-ring | 0.9845 | 0.9760 | 0.059 | 0.18 | 0.045 / 0.13 | 0.045 / 0.13 |
| [QF25-100-SRV](QF25-100-SRV/RECONSTRUCTION.md) | metal only | 0.9852 | 0.9690 | 0.035 | 0.11 | 0.039 / 0.10 | 0.039 / 0.11 |
| [QF40-150-SRV](QF40-150-SRV/RECONSTRUCTION.md) | free O-ring | 0.9521 | 0.9190 | 0.177 | 0.48 | 0.148 / 1.46 | 0.111 / 0.43 |
| [QF40-150-SRV](QF40-150-SRV/RECONSTRUCTION.md) | metal only | 0.9700 | 0.9551 | 0.073 | 1.40 | 0.085 / 1.47 | 0.059 / 0.15 |
| [QF50-200-SRV](QF50-200-SRV/RECONSTRUCTION.md) | free O-ring | 0.9181 | 0.8603 | 0.352 | 1.00 | 0.136 / 0.88 | 0.144 / 0.89 |
| [QF50-200-SRV](QF50-200-SRV/RECONSTRUCTION.md) | metal only | 0.9782 | 0.9508 | 0.053 | 0.18 | 0.066 / 0.20 | 0.071 / 0.20 |
| [QF63-SAVR](QF63-SAVR/RECONSTRUCTION.md) | free O-ring | 0.9920 | 0.9634 | 0.408 | 4.91 | 0.050 / 1.59 | 0.022 / 0.28 |
| [QF25XQF16](QF25XQF16/RECONSTRUCTION.md) | as built | 0.9981 | 0.9949 | 0.011 | 0.07 | 0.023 / 0.08 | 0.022 / 0.08 |
| [QF40XQF25](QF40XQF25/RECONSTRUCTION.md) | as built | 0.9984 | 0.9950 | 0.012 | 0.10 | 0.024 / 0.10 | 0.024 / 0.10 |
| [QF50XQF40](QF50XQF40/RECONSTRUCTION.md) | as built | 0.9360 | 0.8725 | 0.674 | 3.25 | 0.094 / 3.02 | 0.081 / 2.52 |
| [QF50XQF40](QF50XQF40/RECONSTRUCTION.md) | Lesker's 3D-model length and bore (CAD_TRUE) | 0.9983 | 0.9946 | 0.014 | 0.15 | 0.020 / 0.14 | 0.018 / 0.14 |
| [QF40-150-6X](QF40-150-6X/RECONSTRUCTION.md) | as built | 0.9968 | 0.9960 | 0.043 | 0.16 | 0.069 / 0.14 | 0.068 / 0.14 |
| [QF50-200-T](QF50-200-T/RECONSTRUCTION.md) | as built | 0.9979 | 0.9940 | 0.030 | 0.18 | 0.085 / 0.19 | 0.091 / 0.21 |
| [QF40-150-SB](QF40-150-SB/RECONSTRUCTION.md) | as built | 0.9988 | 0.9958 | 0.007 | 0.05 | 0.005 / 0.13 | 0.005 / 0.13 |
| [MH-QF-B24](MH-QF-B24/RECONSTRUCTION.md) | as built | 0.9823 | 0.9475 | 0.145 | 0.84 | 0.034 / 0.22 | 0.032 / 0.20 |
| [QF-SSC-ALM](QF-SSC-ALM/RECONSTRUCTION.md) | Lesker's three pieces | 0.9991 | 0.9983 | 0.004 | 0.05 | 0.001 / 4.90 | 0.000 / 0.02 |
| [QF40XVC100](QF40XVC100/RECONSTRUCTION.md) | free O-ring | 0.9981 | 0.9952 | 0.017 | 0.10 | 0.028 / 0.12 | 0.030 / 0.19 |

Reading the low ones:

- **QF25-100-C (0.872; 0.952 with the nut turned).** Lesker's QF25 file is an envelope: a plain bore with no V-groove,
  no hinge link, and a single-wing nut turned 90° from ours. The ring body matches; the rest of our mechanism follows
  Lesker's detailed QF16 and QF50 models, and the turntable video of the real part shows a two-wing nut and the
  link hinge (through the independent video cameras our model scores IoU 0.923 against 0.844 for Lesker's own QF25
  file).
- **Rings (0.918 to 0.985).** Lesker's KF16, KF40 and KF50 files draw the free O-ring at its free AS568 ID, which
  runs through the metal web (an overlap no real ring has); their KF25 file stretches it onto the web's groove, as
  ours does for every size. With the O-ring removed the metal scores 0.969 to 0.985 (thin parts: the outline means
  are 0.035 to 0.073 mm). The remaining surface tail on KF16 and KF40 is our groove floor, where Lesker's ring body
  is trimmed away under its overlapping O-ring and has no surface within 1.3 mm. Lesker's KF16 and KF40 files have
  no web groove at all; the groove there is a rule from their KF25 and KF50 files.
- **QF50XQF40 (0.936; 0.998 for the CAD-true option).** Lesker's drawing says 1.70 in. long with a 0.083 in. wall
  tube; Lesker's 3D model is 39.878 mm long with a 0.065 in. wall. The model follows the drawing by default;
  `reconstruction(**CAD_TRUE)` builds the 3D model's version.
- **QF63-SAVR end-on view (0.963).** Our free O-ring leaves two 0.28 mm see-through rings, to the inner web and to the
  outer ring's ID; Lesker's file is one merged shell there, so those two diameters are rules (the squeezed O-ring
  fills 96 % of the gland).
- **QF-SSC-ALM surface tail (p95 4.9 mm, ours to CAD).** Our screw shank inside the claw's 8.4 mm clearance hole and
  the hole wall have no counterpart in Lesker's open shell; the silhouettes agree to 0.004 mm (IoU 0.9991).
- **QF16-075-C corner views (0.984).** A band of about 0.15 mm along one side of the outline, at the ears' split
  faces: Lesker draws the halves 0.10 to 0.17 mm further closed than our seat at the 4.0 mm gap. The half rings sit
  on Lesker's surface to a median of 0.003 mm (p95 0.18 mm); the surface tail is the pins, link and bolt inside their
  holes, which Lesker's shells do not have.

## Video check (two clamps)

John Morris Group's turntable clips of QF16-075-C (<https://www.youtube.com/watch?v=2Os3C5cARsw>) and QF25-100-C
(<https://www.youtube.com/watch?v=yZifIk3e-po>) are product spins of 32 photos shown as video, so each gives exactly 32
views. Silhouettes come from SAM 2.1. Frames and masks stay in `/tmp`; the scripts, cameras and scores are in
[`kf_recon/video/`](kf_recon/video/README.md).

**Independent cameras (used for the scores).** SuperPoint keypoints inside the masks, LightGlue matches between each
view and its four neighbors on both sides of the loop, then COLMAP incremental mapping and bundle adjustment (pycolmap
4.2.1). All 32 views register on both clips, and nothing from either CAD model enters the cameras. The loop closes (the
32 relative rotations add up to a full turn), but the steps are not equal: 24 of about 8.9° and 8 of about 18.3°, as if
the spin had 40 positions 9° apart and the clip shows 32 of them. SfM leaves one placement of the whole scene open
(rotation, translation and scale: 7 numbers for 32 views). Each model gets its own, fitted to 16 of the 32 silhouettes
at half resolution; the intrinsics and the cameras' poses relative to each other stay as SfM found them.

| | QF16-075-C | QF25-100-C |
|---|---|---|
| Image | 1920 x 1080 (4K stream, area-downscaled) | same |
| Registered views, SfM points, mean reprojection error | 32 / 32, 2618, 1.38 px | 32 / 32, 3185, 1.39 px |
| f, principal point, k1 | 4492 px, (960, 540) fixed, 0 fixed | 4767 px, same, same |
| Loop: sum of the 32 steps; steps | 360.0°; 24 of 8.89°, 8 of 18.32° | 360.2°; 24 of 8.9°, 8 of 18.31° |
| Our model: IoU mean / median / min | 0.944 / 0.944 / 0.927 | 0.923 / 0.933 / 0.777 |
| Our model: contour (reprojection) error, mean | 5.02 px (0.52 mm) | 6.51 px (0.65 mm) |
| SfM points to our model, median / 90th percentile | 0.66 / 2.13 mm | 0.54 / 1.90 mm |
| Lesker's CAD: IoU mean / min | 0.948 / 0.932 | 0.844 / 0.634 |
| Lesker's CAD: contour error, mean | 4.80 px (0.50 mm) | 12.78 px (1.26 mm) |
| SfM points to Lesker's CAD, median / 90th percentile | 0.64 / 2.10 mm | 0.71 / 4.42 mm |
| Fallback cameras vs these (orientation, median / max) | 2.7° / 5.18° | 2.93° / 5.64° |

| Reference view | QF16: view, timestamp: IoU, contour mean / p95 (px) [Lesker's CAD: IoU, contour mean] | QF25: same |
|---|---|---|
| front-on | v29, 3.19 s: 0.933, 4.7 / 13.0 [0.938, 4.4] | v29, 3.19 s: 0.927, 5.1 / 14.6 [0.826, 11.9] |
| oblique | v01, 0.17 s: 0.951, 4.1 / 11.6 [0.952, 4.0] | v01, 0.17 s: 0.931, 6.4 / 18.2 [0.918, 7.8] |
| edge-on | v05, 0.58 s: 0.937, 4.0 / 11.7 [0.937, 4.0] | v06, 0.71 s: 0.812, 13.4 / 78.6 [0.659, 23.9] |

Readings:

- QF16: our model and Lesker's CAD fit the photos equally well (IoU 0.944 against 0.948, contour 0.52 against 0.50 mm,
  SfM points 0.66 against 0.64 mm median). The remaining contour error, about 5 px at 0.10 mm per pixel, is at the level
  of the mask edges on polished aluminum, so the photos do not tell the two apart below about 0.5 mm.
- QF25: our model fits the photos better than Lesker's file (IoU 0.923 against 0.844; SfM points 1.90 against 4.42 mm at
  the 90th percentile). Most of the gap is in the edge-on views: Lesker's QF25 file is an envelope with a single-wing
  nut turned 90° and no hinge link, while the photographed clamp has a two-wing nut posed as in our model (the CAD
  scores' `QF25-100-C:nut90` turns our nut to Lesker's pose instead).
- Edge-on views still score lowest on QF25 because their silhouettes are thin, so a few pixels of edge error is a
  large share of the area.
- The QF25 clamp's opening (groove lip 31.8 mm, ±0.5 mm in radius; Lesker's QF25 file has only a plain bore there) was tested
  against the photos: the clamp rebuilt at seven lip radii and its see-through hole compared with the photographed hole
  through the same cameras ([`lip_scan.json`](kf_recon/video/lip_scan.json), `scan_lip.py`). QF25 reads lip radius
  16.08 to 16.45 mm, depending on the mask set. The control, QF16, whose lip Lesker's detailed CAD pins at 11.20 mm,
  reads 10.68 to 10.76 mm with either mask set. Both clips differ from Lesker's CAD by about 0.5 mm, in opposite
  directions: either the photographed clamps are not dimensionally Lesker's castings, or the hole edge carries a bias
  of that size. The test bounds QF25's lip within its stated ±0.5 mm but not tighter, so the model is unchanged.

**Silhouette fallback (earlier, kept for comparison).** Before LightGlue, SIFT structure from motion broke into
fragments on the polished aluminum, so the first cameras came from a uniform-step turntable (11.19° per photo) fitted to
Lesker's mesh over all 32 views, with SIFT matches triangulated through those cameras as the check. Those cameras are
not independent of Lesker's CAD, and their equal steps are wrong (above), so the independent cameras supersede them.
Their numbers:

| | QF16-075-C | QF25-100-C |
|---|---|---|
| Image | 1920 x 1080 (4K stream, area-downscaled) | same |
| f (px) | 3500 (2500 to 7000 within 0.005 IoU) | 5000 (3500 to 7000) |
| Principal point, k1 | (960, 540), 0 (not observable) | same |
| Turntable step, elevation, distance | 11.19°, 35.4°, 359 mm | 11.23°, 25.3°, 489 mm |
| Triangulated points (two-view reprojection) | 7125 (0.94 px mean) | 5213 (1.06 px) |
| Points to our model, median / 90th percentile | 0.86 / 3.31 mm | 1.18 / 4.28 mm |
| Our model, IoU mean / median / min | 0.925 / 0.935 / 0.793 | 0.886 / 0.905 / 0.659 |
| Our model, contour (reprojection) error mean | 6.48 px (0.67 mm) | 9.97 px (0.98 mm) |
| Lesker's file through the same cameras, IoU mean | 0.927 | 0.825 |

| Reference view | QF16: timestamp, IoU, contour mean / p95 (px) | QF25: timestamp, IoU, contour mean / p95 (px) |
|---|---|---|
| front-on (v29) | 3.19 s, 0.928, 5.2 / 13.0 | 3.19 s, 0.906, 6.9 / 16.4 |
| oblique (v01) | 0.17 s, 0.955, 3.7 / 13.0 | 0.17 s, 0.876, 11.3 / 30.4 |
| edge-on (v05 for QF16, v06 for QF25) | 0.58 s, 0.839, 10.3 / 24.0 | 0.71 s, 0.765, 16.6 / 88.5 |

With those cameras fitted to Lesker's QF16 file, the QF16 numbers could only say that our model is as consistent with
the photos as Lesker's own CAD is; the independent cameras above now say so without that dependence.

## Instrument model checks (before and after this reconstruction)

- **Growth model** (`design/growth/cad/model.py`, run configuration, 8778 pairs): the gate's QF63-SAVR no longer
  overlaps the F0450XQF63 adapter (98.34 to 0 mm³: the ring's lip is 69.596, inside the 70.004 counterbore), and the
  claws no longer overlap its ISO63-K back groove (110.89 to 0 mm³). The straight claw's nose is 16.891 wide, so its
  outer corners reach r 45.06 against the groove's 44.983 outer wall; the claw now sits 0.135 mm inward within its
  bolt-hole play and rests on the groove's 0.38 mm corner chamfers, 0.057 mm clear of both walls
  (`QF-SSC-ALM/build.py` `seat()`). The remaining failures are CF hardware outside this task (cell cross and its port
  bolts, top stack), unchanged.
- **Mechanical model** (`design/mechanical/cad/model.py`): the same 23 passes as before; all six KF joints bear on
  both flange tapers within 0.3 mm; wing-nut hand room clear.
- **Bellows route**: the exhaust group routes the 609.6 mm MH-QF-B24 over a 545.2 mm drop as an 80.4 mm bow whose
  tightest centerline radius is 59.6 mm, under the 81.0 mm single-bend limit (hand-off below).
- **Joint animation** ([`kf_recon/animate_joint.py`](kf_recon/animate_joint.py), clip
  <https://www.youtube.com/watch?v=DSh0u9FwRlE>, unlisted): ring, blank and QF40 clamp onto the QF40-150-6X cross.
  Halves turning about fixed hinge pins clip both flange rims by 1.0 mm³ at 13° open, because the pins sit 6.54 mm
  off the split plane; on the real clamp the link lets the halves ride outward, which the animation does.

## Corrections made along the way

- KF joint gap: the rings' web is 3.937 mm (0.155 in.), not 4.0 mm; the callers keep `_kf.JOINT_GAP` = 4.0 and the
  ring is modeled at 3.937 inside it (hand-off below).
- Clamp groove flank: 14.5° on Lesker's QF16 and QF50 files (slope 0.2586), shallower than the flange's 15° taper, so
  the clamp bears at its lip edge; the old model used 15°.
- QF63-SAVR: S2's web OD (78.064) and outer-ring ID (85.308) were where the free O-ring crosses the face planes in
  Lesker's merged shell; they are now stated rules.
- Bellows bend radius: 81.0 / 121.0 mm on the centerline (S2 wrote 80.7 / 120.7, an arithmetic slip).
- The claw seat: the nose cannot sit on the groove floor (see the growth model above).

## What the evidence pins down, and what is still guessed

Pinned (to 0.01 to 0.03 mm, by Lesker's own CAD, and where printed by Lesker's numbers): every flange profile, the
rings' lip, web and O-ring, the blank, the cross, the tee, the reducers' plates, the bellows' 103 convolutions and
ends, the claw and its screw, the quick-connect's body, nut and O-ring, and the QF16, QF40 and QF50 clamps' ring,
ears, hinge, swing bolt, washer and wing nut.

Still guessed (each flagged in its part's `part.yaml`):

- QF25-100-C's groove, hinge link, pins, swing bolt and nut (QF16 rules on Lesker's QF25 lines; the video agrees on
  the layout, and its hole test cannot settle the lip below about 0.5 mm).
- The web groove on the KF16 and KF40 rings (from the KF25 and KF50 files), and the installed O-ring shapes (a
  stadium of the same cross-section area).
- QF63-SAVR's inner web OD and outer-ring ID (inside Lesker's merged shell).
- QF50XQF40's length and bore (drawing and CAD disagree; the drawing is used).
- The bellows' bend limits (Leybold's DN25 hose; Lesker publishes none).
- The QF40 clamp's groove (Lesker's file has two overlapping shells there; the QF16/QF50 rule is used).
- Threads, weld fillets and casting draft (not in the CAD).

## Hand-offs for integration (not done here: outside `cad/library/kurt-j-lesker/`)

1. `cad/library/standards/vacuum_flanges.py`: set the KF gap to the rings' 3.937 mm and the counterbore depth to
   2.667 mm together with `_kf.JOINT_GAP` (now 4.0, kept so the callers' stacks do not move in this pass), and the
   ISO63 gap to the QF63-SAVR's 3.914 mm (it is 8.0, which leaves each claw's heel 4.64 mm off the valve face instead
   of 0.55).
2. `design/growth/cad/groups/cell.py` can use QF40-150-SRV for the KF40 joints (its 40.895 lip fits the 41.402
   counterbore).
3. `design/growth/cad/groups/exhaust.py`: add a check on `info["bellows"]["min_bend_r"]` against
   `MH-QF-B24.MIN_BEND_R` (81.0; 121.0 for repeated flexing). Today's route bends to 59.6 mm: take up the 64 mm
   excess length by axial compression (10.6 %; Lesker publishes no compression limit) or widen the offset.
4. `design/mechanical`: QF50XQF40's length is the drawing's 43.18 mm; if the part on arrival matches Lesker's 3D model
   (39.878 mm), the probe stack shortens by 3.30 mm (`build(**CAD_TRUE)`).
5. `design/growth` (information): QF40XVC100's B is now Lesker's 3D-model 50.267 mm instead of the page's 50.8 mm,
   so `x_seal0` moved 0.53 mm; the seal-to-furnace check still passes (100.1 mm against 80.0).
6. `design/integrated/fidelity/geometry_sources.py`: the 18 rows can move to "maker's CAD (mesh), measured" with the
   scores in `kf_recon/scores_vs_cad.json`.
7. BOM: no changes (same part numbers).
8. For Sterling: the viewer meshes are public and need no sign-in, but Lesker's terms for them were not found; they
   were treated like vendor CAD (check only, nothing committed, nothing rendered for publication).

## Files

| Path | What |
|---|---|
| [`_kf.py`](_kf.py) | shared ISO-KF flange, ring, O-ring and clamp code |
| `<PN>/build.py`, `part.yaml`, `RECONSTRUCTION.md`, `render.png` | the 18 parts |
| [`kf_recon/measured.yaml`](kf_recon/measured.yaml), [`measure_meshes.py`](kf_recon/measure_meshes.py) | S2 measurements |
| [`kf_recon/scores_vs_cad.json`](kf_recon/scores_vs_cad.json), [`score_vs_cad.py`](kf_recon/score_vs_cad.py) | S4 scores against Lesker's CAD |
| [`kf_recon/video/`](kf_recon/video/README.md) | the video check: scripts, cameras, per-view scores |
| [`kf_recon/joint_sections.png`](kf_recon/joint_sections.png), [`plot_joint_sections.py`](kf_recon/plot_joint_sections.py) | KF joint sections |
| [`kf_recon/kf40_joint.gif`](kf_recon/kf40_joint.gif), [`kf40_joint.png`](kf_recon/kf40_joint.png), [`animate_joint.py`](kf_recon/animate_joint.py) | the motion-checked KF40 joint animation |
| [`kf_recon/write_part_yaml.py`](kf_recon/write_part_yaml.py), [`write_part_notes.py`](kf_recon/write_part_notes.py) | generators of the part records |
