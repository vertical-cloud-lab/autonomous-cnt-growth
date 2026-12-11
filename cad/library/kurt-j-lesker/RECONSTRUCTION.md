# Kurt J. Lesker CF (ConFlat) hardware: ultra-high-fidelity reconstruction

Reconstruction 11 of the ultra-fidelity series (PR 40, method in [`../RECONSTRUCTION.md`](../RECONSTRUCTION.md)).
Scope: the 15 CF parts the instrument uses: C6-0450, FN-0275, F0275X000N, RF450X275, F0450XQF40,
F0450XQF63, GA-0275, GA-0450, VZCUA38, HBS25028138, HBS31224200, HCUU2528-175S4, HSS25028125P-7,
VPZL-275Q and VPZL-450. Lesker's STEP files need an account, and runs never sign in, so every part is
rebuilt as parametric CadQuery from the evidence below. (Update, 2026-12-11, issue 45: Lesker's VacuCAD STP files were since downloaded
signed in, registered by hash in each `part.yaml` and compared with these reconstructions; the differences are in
[`vendor_vs_reconstruction.md`](../../../design/integrated/fidelity/vendor_vs_reconstruction.md).) The shared CF geometry is in [`_cf.py`](_cf.py): knife
edge, recess, holes, grooves, rotatable flanges, installed gaskets, bolt-set hardware and joint checks.
Each part folder has `build.py`, `part.yaml` (sources by id, every number with its uncertainty, views,
deviation, datums, hand-offs), `render.png` and a short `RECONSTRUCTION.md`.

Status: complete for the 2026-12-10 run (stages below). The KF and ISO parts in this folder are a separate
reconstruction ([`RECONSTRUCTION-KF-ISO.md`](RECONSTRUCTION-KF-ISO.md)).

## Stages (2026-12-10, UTC)

| Stage | Time | Result |
|---|---|---|
| S0 setup | 14:07 to 14:25 | Worktree, Python 3.12 CadQuery env and the vision stack: OpenCV 5.1, PyTorch CPU, pycolmap 4.2.1, LightGlue, SAM 2.1 and Depth Anything V2 |
| S1 sources | 14:25 to 14:31 | Pages and drawings fetched; Lesker's viewer meshes and renders decoded (check-only) |
| S2 video | 14:30 to 15:03 | Thorlabs and AVS clips fetched through the lab network. OD over bolt circle measured on four 2.75 in. flanges; joint gap and bolt protrusion could not be measured |
| S4 CAD | 14:35 to 15:10 | `_cf.py` and all 15 `build.py` |
| S4b joints | 15:10 to 15:40 | [`check_cf_joints.py`](check_cf_joints.py) writes [`CF-JOINTS.md`](CF-JOINTS.md) |
| S5 validation | 15:40 to 16:22 | 3D deviation from Lesker's meshes, orthographic cameras of Lesker's renders, hex chamfers fixed |
| S6 renders, clip | 16:23 to 16:33 | [`render_cf.py`](render_cf.py), 15 `render.png` and an unlisted clip |
| S7 records | 16:35 to 17:00 | 15 `part.yaml`, 15 part notes and this file |
| S8 refinement | 17:12 to 17:45 | Six details where a part's own mesh disagreed with ours, each measured and fixed (below); records, renders and this file regenerated |

## Sources

| Id | Source | What it gives | Confidence |
|---|---|---|---|
| S1 | Lesker part pages, e.g. <https://www.lesker.com/flanges/fittings-cf-crosses/part/c6-0450> (each part's is in its `part.yaml`) | Spec tables: nominal OD, thickness, bolt circle, holes, tube OD, Dim A, gasket OD x ID x t, bolt length and thread, viewport view area and window thickness | High for the printed numbers, which are rounded (Dim A 4.12 for 4.125 in.) |
| S2 | Lesker drawings: `https://www.lesker.com/part/api/<PN>.svg`, plus `.../product_drawings/Dwg-HD-CF-QF-ADAPTER.svg`, `Dwg-HD-CF-ISO-ADAPTER.svg`, `dwg-ft-vpzl-275q.svg` and `dwg-ft-vpzl-450.svg` | Labeled dimensions and topology. **Not to scale**: on F0275X000N the x and y scales differ by 27 %, and the bolt and stud drawings are one generic picture | High for labels, none for proportions |
| S3 | Lesker's web 3D viewer models, `https://www.lesker.com/inline3d/<pn>.iv3d` (13 of the 15 parts) | Lesker's own CAD as a mesh, served to every visitor without a login. **Used only as a check reference, like a photo: kept in `/tmp`, never committed, rendered or published.** Planar levels are exact; radii come from vertex clusters, to 0.01 mm | High; medium where a model is simplified |
| S4 | Lesker renders, `https://www.lesker.com/inline3D/<PN>.png` (1000 x 1000) | Reference views for the camera fit and the silhouette check (check-only) | High |
| S5 | Lesker CF technical note, <https://www.lesker.com/newweb/flanges/flanges_technicalnotes_conflat_1.cfm> | Tighten in a star pattern "until the flange faces meet"; no torque spec; how fixed and rotatable flanges are built | High |
| S6 | ISO/TS 3669-2:2007 preview, <https://cdn.standards.iteh.ai/samples/40193/23f8dd30d29c4641b876d6ca6d00f7b0/ISO-TS-3669-2-2007.pdf> | The knife-edge standard: recess 48.30 (+0.2/0) and 82.50; knife 41.90 (+-0.1) and 77.20; tip 0.65 +-0.05 below the face; inner floor 1.2 +-0.1; outer flank 20 deg; inner flank 2 to 40 deg; gasket 2 +-0.1 | High |
| S7 | ISO 3669:2017 preview, <https://cdn.standards.iteh.ai/samples/65135/6631015c98ef418aab7c2df1adf51a5e/ISO-3669-2017.pdf> | Symbols; original ConFlat flanges are compatible even where they fall outside some ISO tolerances | High |
| V1 | Thorlabs, "Working with CF Vacuum Flanges", <https://www.youtube.com/watch?v=AtKg32AAPTU>: flange faces at 12:11.33, 14:27.67 and 14:30.33; joints at 15:29.67, 15:55.33, 16:20.00 and 19:38.67 | OD over bolt circle 1.1757, 1.1740 and 1.1760 (+-0.004 to 0.006); recess 1.902 to 1.904 in.; holes 0.264 to 0.266 in. | High for the ratios; the flanges are not identified as Lesker's |
| V2 | AVS, "Attaching Conflat Type Flanges", <https://www.youtube.com/watch?v=wR4axVaKAMw> at 00:33.00 and 01:08.50 | OD over bolt circle 1.1736 +-0.0061; the camera, from two plane poses | High for the ratio |
| P1 | Lesker product photo, <https://www.lesker.com/newweb/images/product_photos/Photo-HD-FC_F0275X000N_full.jpg> | OD over bolt circle 1.1891 +-0.0065, which is the catalog's 2.75 in. | Medium (a catalog photo) |

No third-party photo, frame, video, mesh or render is committed. Each one is cited by URL, with timestamps for video.

## Method

1. **Lesker's meshes as measurements (S3).** The viewer's FinalMesh files were decoded with a port of its
   public scripts. Each feature comes from the mesh itself:
   - planar levels from the vertex z values
   - radii from vertex clusters
   - hole axes from circle fits at mid-depth
   - profiles from half-sections through the axis

   Two of Lesker's models are simplified: the C6-0450's fixed flanges and the F0450XQF40's CF face have no knife
   edge. There the detail comes from Lesker's detailed models of the same size and from ISO/TS 3669-2.
2. **Video and photo (V1, V2, P1).** Each 2.75 in. flange face seen in the clips is rectified with a DLT
   homography from its six bolt-hole centers to the 2.312 in. bolt circle (RMS 0.17 to 0.47 px). The OD edge is
   then fitted in plane coordinates. The ratio of OD to bolt circle separates 2.720 in. (1.1765) from 2.750 in.
   (1.1894) without knowing the camera. The same homographies give each shot's focal length (Zhang constraint).
3. **Parametric CAD (`_cf.py`, `build.py`).** Every number is a named constant with its source. The datums and
   APIs of the earlier models are kept, so callers keep working.
4. **Joints (`check_cf_joints.py`).** For made-up joints (faces meet, S5) the check computes:
   - knife penetration, copper left between the tips, crush, gasket-to-wall clearance and the hand-tight gap
   - bolt protrusion past the nut and thread engagement, with Lesker's 0.032 in. washers

   The installed gasket is pressed by both knives, with its copper volume kept.
5. **Validation.**
   - 3D deviation: `build()` is tessellated and registered onto Lesker's mesh by point-to-plane ICP. Distances
     run from Lesker's vertices, which lie on the true surface, to ours.
   - Camera of each Lesker render: fitted on Lesker's mesh alone. Our model is drawn through that camera and
     scored by silhouette IoU and contour error.
   - A focal-length scan showed the renders are orthographic. With the pose refit at each fixed f, the IoU
     rises monotonically from f = 1,200 to 40,000 px (C6-0450 0.907 to 0.993; HBS31224200 0.892 to 0.989). The
     orthographic model reaches 0.994 to 0.999 for Lesker's own mesh.

## Fitted dimensions (mm, with uncertainty)

| Dimension | DN40CF (2.75 in.) | DN63CF (4.5 in.) | Uncertainty | Evidence |
|---|---|---|---|---|
| OD, Lesker's flanges | 69.088 (2.720 in.) | 113.538 (4.470 in.) | +0.76 / -0.03 | S3; V1 and V2 give 2.713 to 2.719 in. (+-0.010 to 0.014); P1 and the catalog say 2.75 |
| OD, the viewports (another maker's flanges) | 69.847 (2.7499 in.) | 114.300 (4.500 in.) | +-0.01 | S3 |
| Thickness, fixed flange | 12.700 | 17.272 | +-0.005 | S3, S1 |
| Rotatable bolt ring thickness | 12.700 | 19.050 | +-0.005 | S3 |
| Bolt circle | 58.725 | 92.151 | +-0.01 | S3, S1 |
| Clearance holes | 6 x 6.731, 0.508 x 45 deg chamfers both ends | 8 x 8.433, 0.508 chamfers (F0450XQF40 and F0450XQF63: 0.254; VPZL-450: none) | +-0.01 | S3, S1; V1 0.264 to 0.266 in. |
| Knife-edge diameter | 41.910 | 77.216 (VPZL-450: 76.736) | +-0.01 | S3; ISO 41.90 / 77.20 +-0.1 |
| Knife tip below the face | 0.660 (rotatable ring 0.635) | 0.660 | +-0.005 | S3; ISO 0.65 +-0.05 |
| Inner floor below the face | 1.168 (VPZL-275Q 1.295) | 1.168 | +-0.005 | S3; ISO 1.2 +-0.1 |
| Knife flanks | outer 20 deg to the face, inner 20 deg to the axis (VPZL-275Q inner 0) | same | +-0.5 deg | S3, S6 |
| Seal recess diameter | 48.260 (VPZL-275Q 48.311) | 82.550 | +-0.01 | S3; ISO 48.30 +0.2/0, 82.50; V1 1.902 to 1.904 in. |
| Recess depth at the wall | 1.816 | 1.631 | derived | S3, S6 |
| Leak-check grooves | 2 on +-x, r 2.362, 0.787 deep; the same two on a rotatable bolt ring | 2 on +-y, r 2.070, 0.787 deep | +-0.02 | S3, S6; FN-0275's rotatable ring 0.785 deep |
| Socket-floor relief groove | an arc r 0.378 centered on the socket wall 0.378 below the floor, then a 32 deg flank back to the wall, 1.09 below the floor | same | +-0.005; flank +-2 deg | S3 circle fits (FN-0275's sockets, F0450XQF63's), rms 0.003 |
| OD groove at mid-thickness | an arc r 0.508 cut 0.254 deep (0.883 wide) | an arc r 1.016 cut 0.254 deep (1.344 wide); VPZL-450 r 1.041; VPZL-275Q none | +-0.005 | S3 circle fits, rms 0.001 to 0.007 |
| Bore; tube socket | 36.576; 38.357 x 7.391 | 61.976; 63.754 x 7.747 | +-0.01 | S3 |
| Tube OD x wall | 38.100 x 1.651 | 63.500 x 1.651 | +-0.01 | S3, S1 |
| Gasket GA (OFHC) | 48.136 x 36.833 x 2.032 | 82.319 x 63.652 x 2.032 | +-0.01 | S3, S1 |
| Gasket VZCUA38 (annealed) | 48.133 x 39.192 x 2.032 | | catalog (S1, S2) | Lesker's mesh is a generic 48 x 37 x 2 gasket, which its page and drawing contradict |
| Bolt set | 1/4-28 x 34.925; head 9.525 x 3.962; nut 11.113 x 5.556; washers 12.700 x 6.731 x 0.813 | 5/16-24 x 50.800; head 12.700 x 5.156; nut 12.700 x 5.556; washers 14.288 x 8.331 x 0.813 | +-0.01 to 0.02 | S3 |
| Hex chamfers | 30 deg cone, bearing circle AF x cos 30 on the head's outer face and both nut faces | same | +-0.02, +-0.5 deg | S3 vertex profiles |
| Blind 1/4-28 holes (RF450X275) | tap drill 5.367 to 11.976 deep plus a 118 deg point; full thread 9.525 | | +-0.01 | S3 |

Center-to-face and overall lengths come from S3 planar levels (+-0.005); the catalog values are these rounded:

| Part | Length (mm) | Inches | Catalog (in.) |
|---|---|---|---|
| C6-0450 | 104.775 | 4.125 | 4.12 |
| FN-0275 | 125.197 | 4.929 | 4.93 |
| F0450XQF40 | 49.657 | 1.955 | 1.95 |
| F0450XQF63 | 109.601 | 4.315 | 4.31 |

The viewports' glass:
- VPZL-450: glass 63.477 x 3.632, its vacuum face 4.801 behind the knife face. The Kovar sleeve has a flat shoulder level with
  the glass's air face, a 0.508 neck and a 0.508 lip over the glass's vacuum face. The neck turns into the lip through arcs of
  r 1.393 (outer) and 1.376 (inner), fitted on Lesker's model.
- VPZL-275Q: window 44.323 x 3.175 at z 8.915 to 12.090; view bore 36.068 (the catalog's view area of 1.40 in.
  is 35.56).

## Validation per reference view

The reference view is Lesker's render of each part (S4, 1000 x 1000 px). The camera is orthographic, with square
pixels, no skew or distortion, and the principal point at the image center. Its scale and pose are fitted on
Lesker's own mesh. Contour error is the symmetric distance between silhouette edges, in pixels.

| Part | Render scale (mm/px) | IoU, Lesker's own mesh | IoU, ours | Contour error, ours: mean / p95 / max (px) | 3D: Lesker's vertices to ours, mean / p95 / max (mm) | Within 0.1 mm |
|---|---|---|---|---|---|---|
| C6-0450 | 0.363 | 0.9976 | 0.9933 (0.9972 simplified as Lesker's) | 0.82 / 1.40 / 6.4 | 0.128 / 0.372 / 1.75 (0.091 / 0.259 / 1.66) | 54.3 % |
| F0275X000N | 0.099 | 0.9990 | 0.9987 | 0.18 / 1.00 / 1.0 | 0.005 / 0.013 / 0.28 | 99.2 % |
| F0450XQF40 | 0.168 | 0.9990 | 0.9913 (0.9989 simplified as Lesker's) | 1.12 / 2.20 / 2.8 | 0.048 / 0.363 / 0.80 (0.021 / 0.132 / 0.79) | 84.2 % |
| F0450XQF63 | 0.195 | 0.9983 | 0.9981 | 0.24 / 1.00 / 1.4 | 0.041 / 0.212 / 0.81 | 85.0 % |
| FN-0275 | 0.159 | 0.9991 | 0.9986 | 0.15 / 1.00 / 1.0 | 0.028 / 0.194 / 0.72 | 90.2 % |
| GA-0275 | 0.068 | 0.9959 | 0.9931 | 0.25 / 1.00 / 2.0 | 0.015 / 0.041 / 0.05 | 100.0 % |
| GA-0450 | 0.117 | 0.9945 | 0.9926 | 0.24 / 1.00 / 2.0 | 0.019 / 0.057 / 0.06 | 100.0 % |
| HBS25028138 | 0.043 | 0.9983 | 0.9941 | 0.44 / 1.40 / 2.8 | 0.010 / 0.023 / 0.11 | 96.8 % |
| HBS31224200 | 0.060 | 0.9980 | 0.9969 | 0.20 / 1.00 / 2.0 | 0.008 / 0.015 / 0.16 | 97.0 % |
| RF450X275 | 0.162 | 0.9982 | 0.9979 | 0.23 / 1.00 / 1.4 | 0.013 / 0.062 / 0.79 | 96.9 % |
| VPZL-275Q | 0.100 | 0.9973 | 0.9970 | 0.38 / 1.00 / 2.8 | 0.022 / 0.148 / 0.66 | 92.8 % |
| VPZL-450 | 0.163 | 0.9984 | 0.9985 | 0.21 / 1.00 / 1.4 | 0.016 / 0.048 / 0.77 | 97.0 % |
| VZCUA38 | 0.068 | 0.9954 | 0.8826 | 4.05 / 12.06 / 16.6 | 0.441 / 1.095 / 1.10 | 61.2 % |

Reading the table:
- **Agreement:** on 11 of 13 parts, our model is within 0.005 IoU of Lesker's own mesh in Lesker's own render
  (within 0.003 on 9).
- **C6-0450 and F0450XQF40:** Lesker's models of these parts leave features out. With those features turned off
  in ours (the numbers in parentheses), the gaps close to 0.0004 and 0.0001.
- **VZCUA38** is low by design. Lesker's viewer shows a generic gasket for it, and ours follows its page and
  drawing (ID 39.19, not 37.0).
- **Hex chamfers:** the orthographic fit found them. Lesker's heads and nuts leave a bearing circle of
  AF x cos 30. The earlier model started the cone on the across-flats circle and left the 5/16-24 set plain.
  The fix took the bolt sets' IoU from 0.976 and 0.975 to 0.994 and 0.997. It also took the p95 distance from
  Lesker's surface to ours from 0.115 and 0.119 mm to 0.027 and 0.033 mm.
- **Refinement (S8).** Reading each remaining difference off Lesker's meshes found six details the first build had wrong or
  left out:
  - The two adapters' holes have 0.254 x 45 deg chamfers, not the 0.508 of Lesker's other DN63 flanges.
  - The OD groove is a shallow arc, 0.254 deep: radius 0.508 on DN40 and 1.016 on DN63. The first build had a 0.445 semicircle.
  - A rotatable bolt ring has the fixed flange's two leak-check grooves (FN-0275).
  - The VPZL-275Q has no OD groove.
  - The VPZL-450's glass sleeve has flat shoulders and two arcs at its neck. The first build had cones and a square corner
    there, 0.5 mm off over about 390 of Lesker's vertices.
  - Every tube socket has a relief groove at its floor, the same on DN40 and DN63: an arc r 0.378, then a 32 deg flank.
    Earlier notes put the DN63 one at 0.178 x 0.6; the direct profile corrects that.

  The registration now also takes the turn by whole hole pitches that fits best, so the leak-check grooves line up as well as the
  holes (before, they could sit one or two pitches apart). Share of Lesker's vertices within 0.1 mm of ours:
  - F0450XQF63: 64 to 85 %
  - F0450XQF40: 48 to 84 % (82 to 92 % drawn as Lesker simplifies it)
  - F0275X000N: 97 to 99 %
  - FN-0275: 86 to 90 %
  - RF450X275: 96 to 97 %
  - VPZL-450: 89 to 97 % (p95 0.227 to 0.048 mm)

  F0450XQF63's IoU rose from 0.9976 to 0.9981. The joint table did not change, and all 23 in-situ checks pass.
- **Remaining 3D differences** are listed, with where they are, in each `part.yaml` (`deviation_3d.remaining`). Outside the features Lesker's simplified models leave out (C6-0450, F0450XQF40), no part has more than 0.9 % of Lesker's
  vertices more than 0.3 mm from ours.

## Intrinsics

- **Lesker's renders:** orthographic (f effectively infinite), with square pixels and no skew or distortion. The
  scale per part is in the table above (0.043 to 0.363 mm/px). The principal point is at the image center: the
  fitted offset is -0.5 +-0.1 px in every view, which is the half-pixel convention, so the viewer centers each
  model.
- **V1 (Thorlabs, 1920 x 1080):** pinhole, square pixels, principal point at the center (959.5, 539.5), k1 = 0
  assumed. One plane per shot, so f is weakly constrained in the near-telephoto shot:
  - 14:27.67: f = 13,860 px (p16 to p84: 11,613 to 18,868)
  - 14:30.33: f = 14,350 px (11,926 to 19,859)
  - 12:11.33: f = 7,436 px (6,928 to 8,098)
- **V2 (AVS, 1920 x 1080):** f = 2,753 px (2,577 to 2,964), from two plane poses seen by the same static camera;
  horizontal field of view 38.4 deg.
- **P1 (800 x 800):** f = 8,441 px (7,042 to 11,652), a long-lens product shot.
- **Not applicable:** COLMAP self-calibration and SfM, because no clip had a camera moving around a static part.
  pycolmap, LightGlue, SAM 2.1 and Depth Anything V2 were installed and smoke-tested.

## Joints

All 9 gasket joints and 10 bolted joints that the instrument makes with these parts pass ([`CF-JOINTS.md`](CF-JOINTS.md)).

**Made up (faces meet):**
- Each fixed knife sits 0.356 mm into the 2.032 mm copper, leaving 1.321 mm between the tips (35 % crush).
- A rotatable DN40 knife ring sits 0.381 mm in.
- The VPZL-450's knife is 0.24 mm (radial) inside the cross's, and the gasket still seats on both.

**Bolts and studs:**

| Part | Joint | Past the nut | Engagement |
|---|---|---|---|
| HBS31224200 | through two fixed DN63 flanges | 9.07 mm (8.6 threads) | through, nut |
| HBS31224200 | through a rotatable bolt ring | 7.30 mm | through, nut |
| HBS25028138 | DN40 joints | 2.34 mm (2.6 threads) | through, nut |
| HSS25028125P-7 | into the RF450X275 | 3.68 mm | 9.00 of the 9.525 mm full thread (1.42 D) |
| HCUU2528-175S4 | in situ | 4.19 mm | 22.0 of 22.5 mm |

**Before tightening:** the hand-tight gap is 0.711 mm (0.737 with a rotatable DN40 ring). V1's made-up joints
at 19:38.67 are filmed too obliquely to measure the gap, and no clip shows a bolt tip past its nut.

## What the evidence pins down

- Every planar level, radius, hole pattern and clocking of the 13 parts Lesker models, to 0.01 mm, and their
  agreement with ISO/TS 3669-2 (knife tip 0.660 below the face, 20 deg flanks, floor 1.168).
- The center-to-face and overall lengths (the catalog's are rounded).
- Which C6-0450 ports rotate (-x, -y, -z), and how a rotatable flange is built (bolt ring plus knife ring).
- The blind tapped holes: drill, point and full-thread depth.
- The bolt-set hardware, including the hex chamfers and Lesker's 0.032 in. washers.
- The edge details part by part: hole chamfers (0.508, 0.254 or none), the OD groove's arc (or none) and which faces carry leak-check grooves.
- The tube sockets' relief grooves, and the VPZL-450 glass sleeve's shoulders and bend.
- The viewports' own flange profiles, and their glass and window sizes and positions.

## Still guessed

- **OD of a delivered DN40 flange.** Lesker models 2.720 in. and four video flanges measure 2.713 to 2.719 in.,
  but its catalog and one product photo say 2.75 in. No physical part was measured. Nothing mates on the OD.
- **What is not modeled:** the thread form (drawn at the major diameter, as Lesker's models do), weld beads and
  the glass-to-metal seal fillets. No mating part depends on them.
- **HSS25028125P-7 and HCUU2528-175S4:** socket depth and cup point. Lesker has no model of these; they follow
  the ASME B18.3 form.
- **VPZL-450 clear view.** The modeled glass is 63.48 across; the page says 65.0 (kept as `VIEW_SPEC`).
- **How the copper really flows when crushed.** The model fills the gap to the recess wall first, then the bore.
- **The C6-0450's DN63 rotatable rings:** their leak-check grooves, chamfers and OD groove follow Lesker's detailed DN40 rotatable ring and DN63 fixed flanges, because Lesker's cube model draws its rings plain.

## Hand-offs for the integration pass (not edited here)

- **`design/growth/cad/model.py`:** `cross_c2f` 104.648 -> 104.775; nipple length 125.197; `gv_adapter_len`
  109.601; `exh_adapter_len` (and the inlet adapter) 49.657. Until then the growth model's interference check
  fails: the stage flange overlaps the cross by 499 mm3.
- **`design/growth/cad/groups/cell.py`:**
  - Bolt grip per port, from the C6-0450 DATUMS notes: 19.05 through the rotatable rings on -x, -y and -z,
    17.272 through fixed flanges. Until then the hardware groups overlap the rings by 1298 mm3.
  - Gasket kinds per joint: `('rotatable', 'fixed')` and `('fixed', 'VPZL-450')`.
  - Lesker's 0.813 mm washers instead of `F.washer_t` (0.065 in. USS).
  - The stud's engaged part at the 5.367 tap drill, not 5.41. `STUD_ENGAGE` 9.0 is fine.
- **C6-0450 rotatable ports** are -x, -y and -z. The earlier model had -z and +x.
- **`cad/library/standards/vacuum_flanges.py`** should build its CF flanges from `_cf.py` (knife profile, OD
  2.720 and 4.470, holes and grooves), so every caller shares one profile.
- **KF/ISO reconstruction:**
  - QF63-SAVR's lip (70.5) does not fit the F0450XQF63's 70.004 counterbore (98 mm3 overlap).
  - QF-SSC-ALM is drawn for a rim groove, but the ISO-K flange's groove is on its back face (111 mm3).
- **`design/in-situ/cad/model.py`:**
  - `VP.JOINT_GAP` 0.711 is the hand-tight gap. A made-up joint has 0 with the installed VZCUA38
    (`reconstruction(installed=True, kinds=('VPZL-275Q', 'fixed'))`).
  - The viewport bolts' engagement changes slightly (21.5).
  - The purge spacer (`design/in-situ/cad/parts/purge_spacer/build.py`) still draws the old generic knife
    (`RECESS_H` 1.0, `KNIFE_H` 0.25, `JOINT_GAP` 0.55).
- **VPZL-450:** camera standoff and field-of-view checks should put the glass 4.801 mm behind the knife face and
  make it 63.48 mm across. With these parts, `check_interfaces.py` regenerates IF-05 as "needs 145.9 (flange face 118.0)" and
  IF-06 with an aperture radius of 31.7 (35.5 before), both still passing. The regenerated
  `design/integrated/out/interfaces.json` is outside this folder and was not committed.
- **Other files using these lengths:** `design/integrated/check_interfaces.py` and
  `cad/library/heatwave-labs/102746/stage.py`.
- **Self-check (`check_all.py`, last run 17:40 to 18:00 UTC, on `38865c4`):**
  - Every growth-CAD interference it reports is one of the hand-offs above: the hardware groups against the rotatable rings
    (1298 mm3 each), the stage flange (498.7), the gate valve's ring (98.3) and claws (110.9), and the viewport and reducer
    hardware (3.9 to 18.7).
  - Two failures are unrelated to this folder: gas_metering_valve against gas_brackets (234 mm3), and the robotics check, which
    needs the FCL library.
  - Interfaces: 6 pass, 8 open, 0 unexpected.
  - Growth assembly: step 8 (the stage sub-assembly meets the cross, 498.7 mm3) is the `cross_c2f` hand-off; step 3
    (limit controllers against the controls box) is unrelated.
  - The S8 refinement only removes material (chamfers and grooves), except the VPZL-450's sleeve, which stays inside its
    own bore, clear of the flange and the glass. So it cannot add an interference.
- **BOM:** no part number changes. The VZCUA38 and VPZL-275Q lines can link their own part pages (now in their
  `part.yaml`). No requirement or interface record was changed here.

## Note for Sterling

Lesker serves its viewer meshes (`.iv3d`) and renders to every visitor without a login, while its STEP and
DXF files need one. This run used the meshes and renders only as check references, like photos: decoded in
`/tmp`, never committed, uploaded, rendered or published. I did not review Lesker's site terms for this use;
please confirm it is acceptable before relying on it beyond checks.

## Renders and clip

[`render_cf.py`](render_cf.py) draws each part's `render.png` (whole part and quarter section) from `build.py`
alone (regenerated after S8). The turntable clip ends on a made-up DN63CF joint in section. It was cut before S8, whose
changes (chamfers and grooves no more than 0.4 mm deep) are below the clip's resolution. It is up as an unlisted preliminary cut:
<https://www.youtube.com/watch?v=-6j2-gpASfE> (video ID `-6j2-gpASfE`, for the playlist "Autonomous CNT growth
instrument: design progression").
