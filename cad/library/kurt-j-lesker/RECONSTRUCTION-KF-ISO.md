# Kurt J. Lesker KF (ISO-KF) and ISO-K hardware: ultra-high-fidelity reconstruction

Reconstruction 12 of 18 (PR 40), following [`../RECONSTRUCTION.md`](../RECONSTRUCTION.md). It covers 18 parts:
the clamps QF16-075-C, QF25-100-C, QF40-150-C and QF50-200-C; the centering rings QF16-075-SRV, QF25-100-SRV,
QF40-150-SRV, QF50-200-SRV and QF63-SAVR; the nipples and reducers QF25XQF16, QF40XQF25 and QF50XQF40; the
QF40-150-6X cross; the QF50-200-T tee; the QF40-150-SB blank; the MH-QF-B24 bellows; the QF-SSC-ALM claw clamp;
and the QF40XVC100 quick-connect. This file is the shared method and source log. Each part's folder has its own
short `RECONSTRUCTION.md` with its fit table.

Status: work in progress (stage S1, sources). This file is updated at each stage push.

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
