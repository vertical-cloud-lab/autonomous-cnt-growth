# Kurt J. Lesker KF (ISO-KF) and ISO-K hardware: ultra-high-fidelity reconstruction

Reconstruction 12 of 18 (PR 40), following [`../RECONSTRUCTION.md`](../RECONSTRUCTION.md). It covers 18 parts:
the clamps QF16-075-C, QF25-100-C, QF40-150-C and QF50-200-C; the centering rings QF16-075-SRV, QF25-100-SRV,
QF40-150-SRV, QF50-200-SRV and QF63-SAVR; the nipples and reducers QF25XQF16, QF40XQF25 and QF50XQF40; the
QF40-150-6X cross; the QF50-200-T tee; the QF40-150-SB blank; the MH-QF-B24 bellows; the QF-SSC-ALM claw clamp;
and the QF40XVC100 quick-connect. This file is the shared method and source log. Each part's folder has its own
short `RECONSTRUCTION.md` with its fit table.

Status: work in progress (resumed run, stage S1 done; S2 measurement next). This file is updated at each stage push.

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
