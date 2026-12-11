# Vendor CAD the agent runs could not fetch

## Status after the PR 40 integration pass (2026-12-11)

**(a) What is cached now.** The private repo `vertical-cloud-lab/cnt-vendor-cad` holds the maker's file for 25 parts. Their rows below are marked **Cached**.

- **19 parts the models use.** Each was compared with its reconstruction in this pass, so each is class C in [`sources_pr40.csv`](../../design/integrated/fidelity/sources_pr40.csv):
  - McMaster-Carr STEP (16): 2283T1, 5537T536, 5537T67, 5537T902, 5537T983, 7592T663, 91292A113, 91828A251, 92095A226, 92095A240, 92095A242, 92095A286, 92095A290, 92196A146, 92196A148 and 92196A151;
  - Agilent IDP3B01 (the `IDP-3 3D Drawing.zip`), TDK-Lambda Z20-10-U (STEP) and Omron E5CC-QX2ASM-800 (IGES).
- **Six McMaster files the models still draw generically.** They give growth BOM lines G99, G58, G97, G96, G98 and G79 their part numbers, and each has a library folder. The gas panel now takes two sizes from them, the M5 nylon-insert nut's 5.0 mm height and the 8-32 head's 6.858 mm:
  - 91292A125, 91292A126, 91292A127 and 91292A128: M5 socket head screws, 12, 16, 18 and 20 mm long;
  - 92196A198: an 8-32 x 7/8 in. socket head screw;
  - 93625A200: an M5 nylon-insert locknut.
  - G59 (M5 x 8 mm) still has no part number.
- **Kurt J. Lesker VacuCAD files (issue 45, 2026-12-11): 34 parts.** Downloaded signed in with Sterling's lesker.com account: 34 STP and 30 DXF files (AGV0250PVIF, C41411000, CV0150SVQF and SE024D3XX offer STP only). Five part pages offer no file: ASVQF25-24DC, HCUU2528-175S4, HSS25028125P-7, KJL275808 and MH-QF-B24. Each `part.yaml` lists its files (name, sha256, `to_part_frame`; DXFs as `kind: 2D drawing`). They reach `cnt-vendor-cad` through Sterling's local session (the encrypted pre-release `vendor-cad-lesker-20261211`); until then only the run that downloaded them had them. The comparison is in [`vendor_vs_reconstruction.md`](../../design/integrated/fidelity/vendor_vs_reconstruction.md).
- **TraceParts (issue 50, 2026-12-11): 1 part.** Signed in with Sterling's traceparts.com account. Swagelok SS-400-3's STEP AP214 came from the Swagelok Company catalog (`ss-400-3.stp`, with its zip and properties `.txt`); its `part.yaml` lists the file as `fidelity_only`, because the file is a simplified envelope (nut fused to the body, no ferrules or thread form, the tube socket at the tube OD). The run then stopped twice, solving and retrying neither: an MTCaptcha in the download box on the third part, and later TraceParts' site-wide captcha during a search-only pass. The per-row results are in the Status column (Swagelok) and at the end of each other row: 10 wanted parts are on TraceParts at the exact part number but were not downloaded (four IDEC parts are only in the RS Americas distributor catalog), one Swagelok part's file delivery failed, 21 are not on TraceParts, and 6 were not checked. TraceParts limits some catalogs to 6 downloads a day, and its terms (section 5) allow the files for computer-aided design or viewing only, so they are never committed or posted. The file reaches `cnt-vendor-cad` through Sterling's local session (the encrypted pre-release `vendor-cad-traceparts-20261211`); the run's scripts are in [`scripts/traceparts/`](../../scripts/traceparts/README.md).
- **Two files have surfaces only.** Agilent's STEP and Omron's IGES have no solids, so their `part.yaml` entries say `surfaces_only: true`. `build("auto")` keeps the reconstruction for them, since interference checks need solids, and `check_fidelity.py` still compares boxes and sections.
- **The cache is for checks only.** Its files are never committed, rendered or published. Renders and exports keep the reconstructions:
  - render scripts never load vendor CAD;
  - `CNT_VENDOR_CAD=off` keeps vendor files out of exports;
  - once a process has loaded a vendor file, `libcad` refuses any image, video, CAD or archive write into the repo (`check_vendor_guard.py` plants six such writes).
- **sha256 values.** The manifest's sha256 values are of the original downloads, which have CRLF line endings. The cache stores the files with LF line endings, and libcad accepts either form.

**(b) What is reconstructed, and how well.** The class and basis of each modeled part come from the registry [`geometry_sources.py`](../../design/integrated/fidelity/geometry_sources.py):
- C: the maker's CAD was used, or was used to check the reconstruction;
- D: a dimensioned drawing, spec table or datasheet;
- P: photos, renders or video;
- S: a standard, estimate or envelope.

The run in brackets is pr40-r1 to pr40-r18 for the PR 40 reconstruction runs, pr40-int for this pass's comparison with the cached file, i50 for issue 50's comparison with Swagelok's STEP from TraceParts, and r1 to r9 for the PR 38 fidelity rounds.

The fit uncertainty is the median relative uncertainty or deviation that the part's `part.yaml` states for its dimensions. The rules are in the script's header. A dimension that is exact to the drawing it was drawn from counts as 0, and "not stated" means `part.yaml` gives no number. Parts with the same class and basis share a row; [`sources_pr40.csv`](../../design/integrated/fidelity/sources_pr40.csv) has one row per part.

The "What it improves" column in the tables further down was written before PR 40. For most parts a maker's file would now check the reconstruction (`check_fidelity.py`) rather than replace it.

**Kurt J. Lesker** (39 parts)

| Part | Class | Basis (run) | Fit uncertainty |
|---|---|---|---|
| AGV0250PVIF | C | drawing and manual, measured on and checked against Lesker's 3D view (pr40-r13) | 0.13 % |
| ASVQF25-24DC | D | drawing and MKS's rebuild video (pr40-r13) | 0.00 % |
| C41411000 | C | Edwards manual Table 2, the rest measured on Lesker's 3D view (pr40-r13) | 0.00 % |
| C6-0450 | C | Lesker drawing and spec table, ISO/TS 3669-2; checked against Lesker's 3D view (IoU 0.993) (pr40-r11) | 0.01 % |
| CV0150SVQF | C | drawing, ports measured on and checked against Lesker's 3D view (pr40-r13) | 0.13 % |
| F0275X000N, FN-0275, GA-0275, GA-0450, RF450X275, VPZL-275Q, VPZL-450 | C | Lesker drawing; checked against Lesker's 3D view (pr40-r11) | 0.01 to 0.03 % |
| F0450XQF40, F0450XQF63 | C | Lesker spec table and ISO/TS 3669-2; checked against Lesker's 3D view (pr40-r11) | 0.01 % |
| HBS25028138, HBS31224200 | C | ASME B18.2 and Lesker page; checked against Lesker's 3D view (pr40-r11) | 0.07 to 0.08 % |
| HCUU2528-175S4 | S | ASME B18.3 set screw at the catalog length; nut and washer from HBS25028138 (pr40-r11) | 0.00 % |
| HSS25028125P-7 | S | ASME B18.3 set screw at the catalog length; nut and washer from HBS25028138 (no 3D view) (pr40-r11) | 0.00 % |
| KJL275808 | D | manual and calibrated photos (pr40-r13) | 0.75 % |
| MH-QF-B24 | C | Lesker spec page and bend rule; checked against Lesker's 3D view (pr40-r12) | 0.00 % |
| QF-SSC-ALM | C | KF/ISO standard and Lesker spec page; checked against Lesker's 3D view (pr40-r12) | 0.91 % |
| QF16-075-C | C | Lesker's 3D view and turntable video (pr40-r12) | 0.09 % |
| QF16-075-SRV, QF25-100-SRV, QF25XQF16, QF40-150-6X, QF40-150-C, QF40-150-SB, QF40-150-SRV, QF40XQF25, QF40XVC100, QF50-200-C, QF50-200-SRV, QF50-200-T | C | KF standard and Lesker spec page; checked against Lesker's 3D view (pr40-r12) | 0.01 to 0.25 % |
| QF25-100-C | C | Lesker's 3D view and turntable video; lip bounded +-0.5 by the photo test (pr40-r12) | 1.17 % |
| QF50XQF40 | C | Lesker drawing (43.18 long; Lesker's CAD has 39.878, selectable in build.py); checked against Lesker's 3D view (pr40-r12) | 0.03 % |
| QF63-SAVR | C | Lesker spec table and ISO note; measured on and checked against Lesker's 3D view (pr40-r12) | 0.01 % |
| SE024D3XX | C | drawing, checked against Lesker's 3D view (pr40-r13) | 0.02 % |
| VZCUA38 | D | Lesker page and drawing (annealed ID 39.19); Lesker's 3D view shows a generic gasket (pr40-r11) | not stated |

**IDEC** (4 parts)

| Part | Class | Basis (run) | Fit uncertainty |
|---|---|---|---|
| FB1W-111Y, FB1W-111Z, XW1E-BV402M-R | D | IDEC vector drawing; video frames (pr40-r15) | 0.00 to 0.03 % |
| HW1B-M1F10-S | D | IDEC catalog drawing; video frames (pr40-r15) | 0.05 % |

**Omron** (1 part)

| Part | Class | Basis (run) | Fit uncertainty |
|---|---|---|---|
| E5CC-QX2ASM-800 | C | maker's IGES cached and compared (pr40-int); Omron vector drawing and video frames (pr40-r15) | 0.00 % |

**TDK-Lambda** (1 part)

| Part | Class | Basis (run) | Fit uncertainty |
|---|---|---|---|
| Z20-10-U | C | maker's STEP cached and compared (pr40-int); TDK-Lambda vector drawing and video frames (pr40-r15) | 0.00 % |

**Enabled Robotics** (1 part)

| Part | Class | Basis (run) | Fit uncertainty |
|---|---|---|---|
| 102450 | D | ER-FLEX spec-sheet drawing; joint fit to brochure renders and unboxing video (tower at the rear) (pr40-r16) | 0.98 % |

**Mobile Industrial Robots** (2 parts)

| Part | Class | Basis (run) | Fit uncertainty |
|---|---|---|---|
| mir-charge-48v | D | IDEC dimensioned image and operating-guide figure; MiR render calibrated by vanishing points (pr40-r16) | 0.50 % |
| mir250 | D | MiR user guide figures and spec; DFKI (third-party) mesh and video as checks (pr40-r16) | 0.53 % |

**Agilent** (2 parts)

| Part | Class | Basis (run) | Fit uncertainty |
|---|---|---|---|
| IDP3B01 | C | maker's STEP cached and compared (pr40-int); drawing S5215 vector paths, Figure 17 renders, COLMAP (pr40-r17) | 0.03 % |
| KASW025025 | S | KF25 and Swagelok standard profiles at Agilent's listed 1.47 in. length; neck and hex estimated (pr40-r17) | 0.00 % |

**McMaster-Carr** (17 parts)

| Part | Class | Basis (run) | Fit uncertainty |
|---|---|---|---|
| 14035T22 | D | McMaster table (r7) | 0.00 % |
| 2283T1, 7592T663 | C | maker's STEP cached and compared (pr40-int); McMaster table (r7) | 0.00 % |
| 5537T536, 5537T67, 5537T983 | C | maker's STEP cached and compared (pr40-int); viewer mesh (r3) | not stated |
| 5537T902 | C | maker's STEP cached and compared (pr40-int); drawing and viewer mesh (r3) | 0.04 % |
| 91292A113 | C | maker's STEP cached and compared (pr40-int); ISO 4762 (r5) | not stated |
| 91828A251 | C | maker's STEP cached and compared (pr40-int); ISO 4032 (r4) | not stated |
| 92095A226, 92095A240, 92095A242, 92095A286, 92095A290 | C | maker's STEP cached and compared (pr40-int); McMaster table (r3) | not stated |
| 92196A146, 92196A148, 92196A151 | C | maker's STEP cached and compared (pr40-int); ISO/ASME screw (r5) | not stated |

**Macurco** (2 parts)

| Part | Class | Basis (run) | Fit uncertainty |
|---|---|---|---|
| GD-6, OX-6 | P | video SfM, keyboard-scaled, plus nine product photos with fitted cameras; validated per view (published height and depth) (pr40-r6) | 0.58 % |

**Swagelok** (11 parts)

| Part | Class | Basis (run) | Fit uncertainty |
|---|---|---|---|
| 6LVV-DPLS4, 6LVV-DPS4-C, 6LVV-DPS4-O | D | Swagelok catalog MS-01-165; photos (pr40-r14) | 0.00 % |
| 6LVV-DPS4-CM-2 | D | Swagelok catalog MS-01-165 with its switch; photos (pr40-r14) | 0.00 % |
| SS-400-1-2, SS-400-4, SS-400-61 | D | Swagelok catalog drawing; cutaways and photos (pr40-r14) | 0.00 to 0.02 % |
| SS-400-3 | C | maker's STEP (TraceParts) cached and compared at issue 48's tight gates by hand; arms and thread relief fixed from it (i50); Swagelok catalog drawing MS-01-140, cutaways and photos (pr40-r14) | 0.00 % |
| SS-4C-1_3 | D | Swagelok catalog MS-01-176; photos (pr40-r14) | 0.00 % |
| SS-4FW-7 | D | Swagelok catalog MS-01-92; photos (pr40-r14) | 0.00 % |
| SS-SS4 | D | Swagelok catalog MS-01-142; photos (pr40-r14) | 0.00 % |

SS-400-9 and SS-CHS8-1/3 were rebuilt the same way (pr40-r14) but are not counted: the first is unused, and the second (SF25) is merged into G112.

**MKS Instruments** (2 parts)

| Part | Class | Basis (run) | Fit uncertainty |
|---|---|---|---|
| 0248D-10000SV (option) | D | manual figure and fitted photos (pr40-r13) | 0.00 % |
| AA01A13TGAS3B00000 (option) | D | drawing and fitted images (pr40-r13) | 0.01 % |

**Alicat Scientific** (3 parts)

| Part | Class | Basis (run) | Fit uncertainty |
|---|---|---|---|
| MC-100SCCM-D-DB9M, MC-1SLPM-D-DB9M, MC-2SLPM-D-DB9M | D | vector drawing, calibrated photos and video SfM (IoU 0.994 to 0.996) (pr40-r18) | 0.06 % |

**Transducer Techniques** (2 parts)

| Part | Class | Basis (run) | Fit uncertainty |
|---|---|---|---|
| GSO-100, GSO-1K | D | maker's drawing; twelve photos of six units calibrated against it (pr40-r7) | 0.92 % |

**Omega (DwyerOmega)** (1 part)

| Part | Class | Basis (run) | Fit uncertainty |
|---|---|---|---|
| KMQIN-062U-24 | D | Omega SMPW and HGJMQIN connector drawings; photo silhouette fits for the molded plug (pr40-r8) | 0.00 % |

**CI Precision** (1 part)

| Part | Class | Basis (run) | Fit uncertainty |
|---|---|---|---|
| MK2-M5 (option) | P | photo-fitted reconstruction (two maker's photos; published 80 mm spacing, NW10 and S35 sizes) (pr40-r10) | 2.28 % |

**Ocean Optics** (1 part)

| Part | Class | Basis (run) | Fit uncertainty |
|---|---|---|---|
| ORP-532-B (option) | D | Ocean drawings CD_ORP-XXX and CD_ORP-LWD-47, plus calibrated photo fits (pr40-r9) | 2.44 % |

**MTI Corporation** (3 parts)

| Part | Class | Basis (run) | Fit uncertainty |
|---|---|---|---|
| FL25 | D | MTI's two FL25 drawings (pr40-r1) | 0.00 % |
| OTF-1200X-S | D | MTI module drawings, photos and a walk-around video (IoU 0.922 to 0.972) (pr40-r1) | 1.90 % |
| TQ25D1000 | D | MTI dimensioned page (pr40-r1) | 0.00 % |

**HeatWave Labs** (1 part)

| Part | Class | Basis (run) | Fit uncertainty |
|---|---|---|---|
| 102746 | D | HeatWave dimensioned drawing; photo and video fits, scored per view (pr40-r2) | 0.45 % |

**KLA** (1 part)

| Part | Class | Basis (run) | Fit uncertainty |
|---|---|---|---|
| G200X (option) | P | joint bundle adjustment over KLA's renders, video (SfM) and NSYSU's photo, silhouette IoU 0.92 to 0.98; width from the site guide (pr40-r3) | 1.09 % |

**TA Instruments** (1 part)

| Part | Class | Basis (run) | Fit uncertainty |
|---|---|---|---|
| DMA850 (option) | P | rev B: brochure images, videos and TA CAD images; site-guide envelope; validation IoU 0.945 / 0.959 (pr40-r4) | 7.69 % |

**NETZSCH** (1 part)

| Part | Class | Basis (run) | Fit uncertainty |
|---|---|---|---|
| TMA512-Hyperion-Supreme (option) | P | NETZSCH renders and videos (camera and silhouette fits), IoU 0.92 to 0.97 closed; site-preparation sheet still wanted (pr40-r5) | 2.19 % |

**(c) Lesker's public 3D viewer.** Lesker serves each part's 3D model to any visitor, with no sign-in, at `https://www.lesker.com/inline3d/<pn>.iv3d` (part number in lowercase, for example `c6-0450.iv3d`).
- Runs 11 to 13 found it and used it as a check reference for 35 parts: 13 CF parts, 18 KF and ISO parts, and 4 valves and gauges.
- The decoded meshes were kept in `/tmp` and never committed, rendered or published.
- Run 11 did not review Lesker's site terms for this use, so Sterling should confirm it is acceptable before it is relied on beyond checks.
- Lesker's STEP and DXF downloads need a sign-in. Issue 45 signed in once with Sterling's account (2026-12-11) and downloaded them; the Lesker rows below say what each page offered.

**(d) Rows closed or changed.**
- **Ocean Optics ORP-532-B: closed.** The ORP-LWD-47 drawing is public (https://www.oceanoptics.com/wp-content/uploads/2026/05/CD_ORP-LWD-47.pdf), and run 9 drew the barrel from it.
- **Agilent IDP3B01: cached.** The `IDP-3 3D Drawing.zip` is in the cache.
- **NETZSCH TMA 512:** the folder now holds a reconstruction fitted to NETZSCH's photos, renders and video (run 5). The site-preparation sheet is still wanted for the height definition, the full hoist travel and the rear connections.

## Files still wanted (list generated 2026-12-10 for PR 38; rows updated 2026-12-11)

When this list was generated (PR 38), nothing in it had been downloaded. Every file below is behind a sign-in, a captcha, a browser-only menu or
a vendor that publishes none, so the runs reconstructed the part instead. **Sterling decides how each one is
obtained** (a person in a normal browser, an account, or a question to the vendor). A run signs in only with an
account Sterling provides for it (Lesker in issue 45, TraceParts in issue 50); no run accepts terms or contacts anyone.

- **Where files go:** the private repo `vertical-cloud-lab/cnt-vendor-cad`, as `<vendor-slug>/<part-number>/<file>`;
  every run clones it read-only into `cad/vendor-cache/` (the library folder's names), which `.gitignore` excludes. Vendor files are never committed (most makers' terms forbid redistribution); the
  library's `build()` uses a cached file when present and falls back to the reconstruction otherwise, and
  `cad/library/check_fidelity.py` compares the two.
- **Product pages** are copied from each part's `part.yaml` (`link`), never typed by hand. Where that link is
  a family, series or category page, the row says so.
- **Generated** from the library on 2026-12-10 (integration pass of the fidelity runs, PR 38).


## Kurt J. Lesker (39)

| Part (where used) | Product page | File needed | Cache path | What it improves | Status (issue 45) |
|---|---|---|---|---|---|
| AGV0250PVIF (growth G16) | https://www.lesker.com/valves/gate-valves-pneumatic-aluminum/part/agv0250pvif | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/AGV0250PVIF/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | Downloaded 2026-12-11, signed in (issue 45): STP only (no DXF offered); registered in `part.yaml` and compared |
| ASVQF25-24DC (growth G42) | https://www.lesker.com/valves/ventvalves-forelineshutoff/part/asvqf25-24dc | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/ASVQF25-24DC/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | No VacuCAD file on the part page (checked signed in, 2026-12-11); asked in `outreach/growth/kurt-j-lesker-vacucad-questions.txt` |
| C41411000 (growth G39) | https://www.lesker.com/valves/anglevalves-block-al-pneu/part/c41411000 | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/C41411000/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | Downloaded 2026-12-11, signed in (issue 45): STP only (no DXF offered); registered in `part.yaml` and compared |
| C6-0450 (growth G10) | https://www.lesker.com/flanges/fittings-cf-crosses/part/c6-0450 | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/C6-0450/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | Downloaded 2026-12-11, signed in (issue 45): STP and DXF; registered in `part.yaml` and compared |
| CV0150SVQF (growth G112) | https://www.lesker.com/valves/exhaust-check-valves-kf-flanged/part/cv0150svqf | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/CV0150SVQF/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | Downloaded 2026-12-11, signed in (issue 45): STP only (no DXF offered); registered in `part.yaml` and compared |
| F0275X000N (growth G20) | https://www.lesker.com/flanges/flanges-cf-304ss/part/f0275x000n | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/F0275X000N/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | Downloaded 2026-12-11, signed in (issue 45): STP and DXF; registered in `part.yaml` and compared |
| F0450XQF40 | https://www.lesker.com/flanges/adapters-flanged-1/part/f0450xqf40 | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/F0450XQF40/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | Downloaded 2026-12-11, signed in (issue 45): STP and DXF; registered in `part.yaml` and compared |
| F0450XQF63 (growth G35) | https://www.lesker.com/flanges/adapters-flanged-1/part/f0450xqf63 | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/F0450XQF63/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | Downloaded 2026-12-11, signed in (issue 45): STP and DXF; registered in `part.yaml` and compared |
| FN-0275 (growth G19) | https://www.lesker.com/flanges/fittings-cf-nipples/part/fn-0275 | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/FN-0275/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | Downloaded 2026-12-11, signed in (issue 45): STP and DXF; registered in `part.yaml` and compared |
| GA-0275 (growth G65) | https://www.lesker.com/flanges/hardware-cf-gaskets/part/ga-0275 | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/GA-0275/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | Downloaded 2026-12-11, signed in (issue 45): STP and DXF; registered in `part.yaml` and compared |
| GA-0450 (growth G63) | https://www.lesker.com/flanges/hardware-cf-gaskets/part/ga-0450 | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/GA-0450/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | Downloaded 2026-12-11, signed in (issue 45): STP and DXF; registered in `part.yaml` and compared |
| HBS25028138 (in-situ C10 (top viewport: 6 per flange)) | https://www.lesker.com/flanges/hardware-cf-boltsets/part/hbs25028138 | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/HBS25028138/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | Downloaded 2026-12-11, signed in (issue 45): STP and DXF; registered in `part.yaml` and compared |
| HBS31224200 (growth G64) | https://www.lesker.com/flanges/hardware-cf-boltsets/part/hbs31224200 | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/HBS31224200/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | Downloaded 2026-12-11, signed in (issue 45): STP and DXF; registered in `part.yaml` and compared |
| HCUU2528-175S4 (in-situ C31: 6 per purge spacer, screwed into its port-face taps; n...) | https://www.lesker.com/flanges/hardware-cf-studs/part/hcuu2528-175s4 | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/HCUU2528-175S4/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | No VacuCAD file on the part page (checked signed in, 2026-12-11); asked in `outreach/growth/kurt-j-lesker-vacucad-questions.txt` |
| HSS25028125P-7 (growth G110) | https://www.lesker.com/flanges/stud-nut-washer-sets/part/hss25028125p-7 | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/HSS25028125P-7/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | No VacuCAD file on the part page (checked signed in, 2026-12-11); asked in `outreach/growth/kurt-j-lesker-vacucad-questions.txt` |
| KJL275808 (growth G43) | https://www.lesker.com/gauges/convection-kjlc-2/part/kjl275808 | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/KJL275808/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | No VacuCAD file on the part page (checked signed in, 2026-12-11); asked in `outreach/growth/kurt-j-lesker-vacucad-questions.txt` |
| MH-QF-B24 (growth G23) | https://www.lesker.com/flanges/bellows-kf-hydraulicallyformed/part/mh-qf-b24 | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/MH-QF-B24/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | No VacuCAD file on the part page (checked signed in, 2026-12-11); asked in `outreach/growth/kurt-j-lesker-vacucad-questions.txt` |
| QF-SSC-ALM (growth G38) | https://www.lesker.com/flanges/hardware-iso-clamps/part/qf-ssc-alm | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/QF-SSC-ALM/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | Downloaded 2026-12-11, signed in (issue 45): STP and DXF; registered in `part.yaml` and compared |
| QF16-075-C (growth G118) | https://www.lesker.com/flanges/hardware-kf-clamps-machined/part/qf16-075-c | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/QF16-075-C/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | Downloaded 2026-12-11, signed in (issue 45): STP and DXF; registered in `part.yaml` and compared |
| QF16-075-SRV (growth G117) | https://www.lesker.com/flanges/hardware-kf-centeringrings/part/qf16-075-srv | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/QF16-075-SRV/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | Downloaded 2026-12-11, signed in (issue 45): STP and DXF; registered in `part.yaml` and compared |
| QF25-100-C (growth G116) | https://www.lesker.com/flanges/hardware-kf-clamps-machined/part/qf25-100-c | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/QF25-100-C/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | Downloaded 2026-12-11, signed in (issue 45): STP and DXF; registered in `part.yaml` and compared |
| QF25-100-SRV (growth G115) | https://www.lesker.com/flanges/hardware-kf-centeringrings/part/qf25-100-srv | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/QF25-100-SRV/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | Downloaded 2026-12-11, signed in (issue 45): STP and DXF; registered in `part.yaml` and compared |
| QF25XQF16 (growth G111) | https://www.lesker.com/flanges/fittings-kf-nipples/part/qf25xqf16 | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/QF25XQF16/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | Downloaded 2026-12-11, signed in (issue 45): STP and DXF; registered in `part.yaml` and compared |
| QF40-150-6X (growth G22) | https://www.lesker.com/flanges/fittings-kf-crosses/part/qf40-150-6x | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/QF40-150-6X/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | Downloaded 2026-12-11, signed in (issue 45): STP and DXF; registered in `part.yaml` and compared |
| QF40-150-C (mechanical in-situ probe) | https://www.lesker.com/flanges/hardware-kf-clamps-machined/part/qf40-150-c | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/QF40-150-C/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | Downloaded 2026-12-11, signed in (issue 45): STP and DXF; registered in `part.yaml` and compared |
| QF40-150-SB (growth G113) | https://www.lesker.com/flanges/flanges-kf-blank/part/qf40-150-sb | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/QF40-150-SB/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | Downloaded 2026-12-11, signed in (issue 45): STP and DXF; registered in `part.yaml` and compared |
| QF40-150-SRV (mechanical in-situ probe) | https://www.lesker.com/flanges/hardware-kf-centering-rings/part/qf40-150-srv | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/QF40-150-SRV/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | Downloaded 2026-12-11, signed in (issue 45): STP and DXF; registered in `part.yaml` and compared |
| QF40XQF25 (growth G47) | https://www.lesker.com/flanges/fittings-kf-nipples/part/qf40xqf25 | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/QF40XQF25/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | Downloaded 2026-12-11, signed in (issue 45): STP and DXF; registered in `part.yaml` and compared |
| QF40XVC100 (growth G14) | https://www.lesker.com/flanges/adapters-fittings-quickconnects/part/qf40xvc100 | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/QF40XVC100/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | Downloaded 2026-12-11, signed in (issue 45): STP and DXF; registered in `part.yaml` and compared |
| QF50-200-C (mechanical in-situ probe) | https://www.lesker.com/flanges/hardware-kf-clamps-machined/part/qf50-200-c | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/QF50-200-C/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | Downloaded 2026-12-11, signed in (issue 45): STP and DXF; registered in `part.yaml` and compared |
| QF50-200-SRV (mechanical in-situ probe) | https://www.lesker.com/flanges/hardware-kf-centering-rings/part/qf50-200-srv | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/QF50-200-SRV/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | Downloaded 2026-12-11, signed in (issue 45): STP and DXF; registered in `part.yaml` and compared |
| QF50-200-T (mechanical in-situ probe) | https://www.lesker.com/flanges/fittings-kf-tees/part/qf50-200-t | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/QF50-200-T/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | Downloaded 2026-12-11, signed in (issue 45): STP and DXF; registered in `part.yaml` and compared |
| QF50XQF40 (mechanical in-situ probe) | https://www.lesker.com/flanges/fittings-kf-reducers/part/qf50xqf40 | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/QF50XQF40/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | Downloaded 2026-12-11, signed in (issue 45): STP and DXF; registered in `part.yaml` and compared |
| QF63-SAVR (growth G37) | https://www.lesker.com/flanges/hardware-iso-centeringrings/part/qf63-savr | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/QF63-SAVR/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | Downloaded 2026-12-11, signed in (issue 45): STP and DXF; registered in `part.yaml` and compared |
| RF450X275 (growth G18) | https://www.lesker.com/flanges/flanges-cf-reducer/part/rf450x275 | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/RF450X275/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | Downloaded 2026-12-11, signed in (issue 45): STP and DXF; registered in `part.yaml` and compared |
| SE024D3XX (growth G41) | https://www.lesker.com/gas-liquid-management/compressedair-solenoid-humphrey-solenoids/part/se024d3xx | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/SE024D3XX/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | Downloaded 2026-12-11, signed in (issue 45): STP only (no DXF offered); registered in `part.yaml` and compared |
| VPZL-275Q (in-situ C10 (camera, backlight and top viewports on the cold-wall p...) | https://www.lesker.com/viewports/viewports-cf-flanged-quartz-fused-silica/part/vpzl-275q | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/VPZL-275Q/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | Downloaded 2026-12-11, signed in (issue 45): STP and DXF; registered in `part.yaml` and compared |
| VPZL-450 (growth G17) | https://www.lesker.com/viewports/viewports-cf-flanged-kodial-glass/part/vpzl-450 | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/VPZL-450/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | Downloaded 2026-12-11, signed in (issue 45): STP and DXF; registered in `part.yaml` and compared |
| VZCUA38 (in-situ C13 (one per CF seal; single use)) | https://www.lesker.com/flanges/hardware-cf-gaskets/part/vzcua38 | STEP (and DXF) from the part page's download tab | `cad/vendor-cache/kurt-j-lesker/VZCUA38/` | replaces the reconstruction drawn from the page's drawing and spec table (flange details medium confidence); `check_fidelity.py` can then compare | Downloaded 2026-12-11, signed in (issue 45): STP and DXF; registered in `part.yaml` and compared |

## IDEC (4)

| Part (where used) | Product page | File needed | Cache path | What it improves | Blocker |
|---|---|---|---|---|---|
| FB1W-111Y (safety SF5) | https://www.digikey.com/en/products/detail/idec/FB1W-111Y/8344363 | STEP from idec.com's product page | `cad/vendor-cache/idec/FB1W-111Y/` | replaces the reconstruction from IDEC's dimensioned datasheet (HW1B bezel and button are low confidence) | idec.com returned Access Denied or a captcha to the runner; the XW1E STEP is a secure download (sign-in). TraceParts (issue 50, searched signed in 2026-12-11): on TraceParts at this part number in the **RS Americas** (distributor) catalog, 'Enclosure 1 Hole Box Yellow'; not downloaded. Check that the file is IDEC's before relying on it. |
| FB1W-111Z (control/bom-control.csv E829 (reset pushbutton station, E815)) | https://www.digikey.com/en/products/detail/idec/FB1W-111Z/8344501 | STEP from idec.com's product page | `cad/vendor-cache/idec/FB1W-111Z/` | replaces the reconstruction from IDEC's dimensioned datasheet (HW1B bezel and button are low confidence) | idec.com returned Access Denied or a captcha to the runner; the XW1E STEP is a secure download (sign-in). TraceParts (issue 50, searched signed in 2026-12-11): on TraceParts at this part number in the **RS Americas** catalog, 'Enclosure 1 Hole Box Beige'; not downloaded. |
| HW1B-M1F10-S (control E815) | https://www.digikey.com/en/products/detail/idec/HW1B-M1F10-S/8344926 | STEP from idec.com's product page | `cad/vendor-cache/idec/HW1B-M1F10-S/` | replaces the reconstruction from IDEC's dimensioned datasheet (HW1B bezel and button are low confidence) | idec.com returned Access Denied or a captcha to the runner; the XW1E STEP is a secure download (sign-in). TraceParts (issue 50, searched signed in 2026-12-11): on TraceParts at this part number in the **RS Americas** catalog, 'Pushbutton, HW Series, Plastic Bezel, Flush, Non-Illum, 1NO, M...'; not downloaded. |
| XW1E-BV402M-R (safety SF4) | https://wolfautomation.com/e-stop-22mm-non-illuminated-2nc | STEP from idec.com's product page | `cad/vendor-cache/idec/XW1E-BV402M-R/` | replaces the reconstruction from IDEC's dimensioned datasheet (HW1B bezel and button are low confidence) | idec.com returned Access Denied or a captcha to the runner; the XW1E STEP is a secure download (sign-in). TraceParts (issue 50, searched signed in 2026-12-11): on TraceParts at this part number in the **RS Americas** catalog, '22mm Emergency-Stop'; not downloaded. |

## Omron (1)

| Part (where used) | Product page | File needed | Cache path | What it improves | Blocker |
|---|---|---|---|---|---|
| **Cached.** E5CC-QX2ASM-800 (growth controls (groups/controls.py)) | https://www.digikey.com/en/products/detail/omron-automation-and-safety/E5CC-QX2ASM-800/7495140 | STEP for the E5CC (Omron product page or DigiKey's CAD models) | `cad/vendor-cache/omron/E5CC-QX2ASM-800/` | replaces the reconstruction from Omron's dimension page in the door cutout | DigiKey and Omron block the runner; no STEP read |

## TDK-Lambda (1)

| Part (where used) | Product page | File needed | Cache path | What it improves | Blocker |
|---|---|---|---|---|---|
| **Cached.** Z20-10-U (growth controls (groups/controls.py)) | https://www.digikey.com/en/products/detail/tdk-lambda-americas-inc/Z20-10-U/3542997 | STEP or outline drawing of the Z+ 200 W (Z20-10-U) | `cad/vendor-cache/tdk-lambda/Z20-10-U/` | replaces the 70 x 83 x 350 mm envelope on the shelf | DigiKey and TDK-Lambda block the runner; no STEP read |

## Enabled Robotics (1)

| Part (where used) | Product page | File needed | Cache path | What it improves | Blocker |
|---|---|---|---|---|---|
| 102450 (robotics R1 (top_module)) | https://mobile-industrial-robots.com/products/mir-go/enabled-robotics-MC250 | ER-FLEX 250 (MC250 top module) STEP from Enabled Robotics' download center | `cad/vendor-cache/enabled-robotics/102450/` | replaces the rebuild from the spec sheet's drawing; the module's mass split, center of mass (81.5 kg, 98 mm forward) and 50 mm deck grid pitch are estimates that feed the tip-over check | the download center is a members area (sign-in); not used. TraceParts (issue 50, searched signed in 2026-12-11): not on TraceParts (searched 'ER-FLEX'). |

## Mobile Industrial Robots (2)

| Part (where used) | Product page | File needed | Cache path | What it improves | Blocker |
|---|---|---|---|---|---|
| MiR Charge 48V (robotics R11 (charger)) | https://mobile-industrial-robots.com/products/applications/mir-charge-48v | MiR's own CAD or dimensioned drawing from the MiR support portal | `cad/vendor-cache/mobile-industrial-robots/mir-charge-48v/` | MiR250: replaces DFKI's open meshes and lets the tip-over check use MiR's COG chart; MiR Charge 48V: replaces the rebuild from published dimensions | MiR's support portal needs a sign-in; not used. TraceParts (issue 50, searched signed in 2026-12-11): not on TraceParts. |
| MiR250 (R1) | https://mobile-industrial-robots.com/products/robots/mir250 | MiR's own CAD or dimensioned drawing from the MiR support portal | `cad/vendor-cache/mobile-industrial-robots/mir250/` | MiR250: replaces DFKI's open meshes and lets the tip-over check use MiR's COG chart; MiR Charge 48V: replaces the rebuild from published dimensions | MiR's support portal needs a sign-in; not used. TraceParts (issue 50, searched signed in 2026-12-11): not on TraceParts (the only hit is an unrelated rod end, R3578.MIR250). |

## Agilent (2)

| Part (where used) | Product page | File needed | Cache path | What it improves | Blocker |
|---|---|---|---|---|---|
| **Cached.** IDP3B01 (growth G40) | https://www.agilent.com/store/en_US/Prod-IDP3B01/IDP3B01 | `IDP-3 3D Drawing.zip` from Agilent's IDP-3 3D model page (https://www.agilent.com/en/promotions/download-idp-3-dry-scroll-pump-3d-model) | `cad/vendor-cache/agilent/IDP3B01/` | replaces the pump reconstruction (inlet, exhaust and feet positions under the deck hole) | the zip returns 403 to the runner and to a real browser on BYU's network through the lab tunnel (the page loads); Agilent's terms forbid redistribution |
| KASW025025 (growth/bom.csv G90) | https://www.agilent.com/store/en_US/Prod-KASW025025/KASW025025 | drawing or STEP of the KF25 to Swagelok adapter | `cad/vendor-cache/agilent/KASW025025/` | replaces an envelope reconstruction | agilent.com returned 403 to the runner (store and family pages). TraceParts (issue 50, searched signed in 2026-12-11): not on TraceParts. |

## McMaster-Carr (24)

| Part (where used) | Product page | File needed | Cache path | What it improves | Blocker |
|---|---|---|---|---|---|
| 14035T22 (safety/bom.csv SF30 (lab door placard)) | https://www.mcmaster.com/14035T22/ | STEP from the product page's CAD menu (a browser download with no direct URL) | `cad/vendor-cache/mcmaster-carr/14035T22/` | replaces the reconstruction from McMaster's table (and, where noted, the 3-D viewer mesh read through the lab Pi) | McMaster blocks the runner; CAD needs browser interaction, and McMaster's CAD terms forbid redistribution (cache only). TraceParts (issue 50, searched signed in 2026-12-11): not on TraceParts (McMaster-Carr has no catalog there). |
| **Cached.** 2283T1 (safety/bom.csv SF26 (qty 4, two racks per inert cylinder, upper and...) | https://www.mcmaster.com/2283T1/ | STEP from the product page's CAD menu (a browser download with no direct URL) | `cad/vendor-cache/mcmaster-carr/2283T1/` | replaces the reconstruction from McMaster's table (and, where noted, the 3-D viewer mesh read through the lab Pi) | McMaster blocks the runner; CAD needs browser interaction, and McMaster's CAD terms forbid redistribution (cache only) |
| **Cached.** 5537T536 (growth G70e: 32 on the frame rings) | https://www.mcmaster.com/5537T536/ | STEP from the product page's CAD menu (a browser download with no direct URL) | `cad/vendor-cache/mcmaster-carr/5537T536/` | replaces the reconstruction from McMaster's table (and, where noted, the 3-D viewer mesh read through the lab Pi) | McMaster blocks the runner; CAD needs browser interaction, and McMaster's CAD terms forbid redistribution (cache only) |
| **Cached.** 5537T67 (growth G70f: 55 nuts for the shelf) | https://www.mcmaster.com/5537T67/ | STEP from the product page's CAD menu (a browser download with no direct URL) | `cad/vendor-cache/mcmaster-carr/5537T67/` | replaces the reconstruction from McMaster's table (and, where noted, the 3-D viewer mesh read through the lab Pi) | McMaster blocks the runner; CAD needs browser interaction, and McMaster's CAD terms forbid redistribution (cache only) |
| **Cached.** 5537T902 (growth G70 to G70d legs) | https://www.mcmaster.com/5537T902/ | STEP from the product page's CAD menu (a browser download with no direct URL) | `cad/vendor-cache/mcmaster-carr/5537T902/` | replaces the reconstruction from McMaster's table (and, where noted, the 3-D viewer mesh read through the lab Pi) | McMaster blocks the runner; CAD needs browser interaction, and McMaster's CAD terms forbid redistribution (cache only) |
| **Cached.** 5537T983 (growth G70g: six legs) | https://www.mcmaster.com/5537T983/ | STEP from the product page's CAD menu (a browser download with no direct URL) | `cad/vendor-cache/mcmaster-carr/5537T983/` | replaces the reconstruction from McMaster's table (and, where noted, the 3-D viewer mesh read through the lab Pi) | McMaster blocks the runner; CAD needs browser interaction, and McMaster's CAD terms forbid redistribution (cache only) |
| **Cached.** 7592T663 (safety/bom.csv SF37 (gas cabinet and lab door)) | https://www.mcmaster.com/7592T663/ | STEP from the product page's CAD menu (a browser download with no direct URL) | `cad/vendor-cache/mcmaster-carr/7592T663/` | replaces the reconstruction from McMaster's table (and, where noted, the 3-D viewer mesh read through the lab Pi) | McMaster blocks the runner; CAD needs browser interaction, and McMaster's CAD terms forbid redistribution (cache only) |
| **Cached.** 91292A113 (mechanical: at-line: MTS25/M-Z8 base to the column (8), arm to the...) | https://www.mcmaster.com/91292A113/ | STEP from the product page's CAD menu (a browser download with no direct URL) | `cad/vendor-cache/mcmaster-carr/91292A113/` | replaces the reconstruction from McMaster's table (and, where noted, the 3-D viewer mesh read through the lab Pi) | McMaster blocks the runner; CAD needs browser interaction, and McMaster's CAD terms forbid redistribution (cache only) |
| **Cached.** 91828A251 (in-situ C9: 2 nuts in the #73-830 backlight's M6 channel for the ba...) | https://www.mcmaster.com/91828A251/ | STEP from the product page's CAD menu (a browser download with no direct URL) | `cad/vendor-cache/mcmaster-carr/91828A251/` | replaces the reconstruction from McMaster's table (and, where noted, the 3-D viewer mesh read through the lab Pi) | McMaster blocks the runner; CAD needs browser interaction, and McMaster's CAD terms forbid redistribution (cache only) |
| **Cached.** 92095A226 (growth G70h: shelf (18) and gas panel (9) to the rails through 1/4...) | https://www.mcmaster.com/92095A226/ | STEP from the product page's CAD menu (a browser download with no direct URL) | `cad/vendor-cache/mcmaster-carr/92095A226/` | replaces the reconstruction from McMaster's table (and, where noted, the 3-D viewer mesh read through the lab Pi) | McMaster blocks the runner; CAD needs browser interaction, and McMaster's CAD terms forbid redistribution (cache only) |
| **Cached.** 92095A240 (growth G70i: deck to the top rails through 1/2 in. plate (28)) | https://www.mcmaster.com/92095A240/ | STEP from the product page's CAD menu (a browser download with no direct URL) | `cad/vendor-cache/mcmaster-carr/92095A240/` | replaces the reconstruction from McMaster's table (and, where noted, the 3-D viewer mesh read through the lab Pi) | McMaster blocks the runner; CAD needs browser interaction, and McMaster's CAD terms forbid redistribution (cache only) |
| **Cached.** 92095A242 (growth G60a: deck to the cell stands) | https://www.mcmaster.com/92095A242/ | STEP from the product page's CAD menu (a browser download with no direct URL) | `cad/vendor-cache/mcmaster-carr/92095A242/` | replaces the reconstruction from McMaster's table (and, where noted, the 3-D viewer mesh read through the lab Pi) | McMaster blocks the runner; CAD needs browser interaction, and McMaster's CAD terms forbid redistribution (cache only) |
| **Cached.** 92095A286 (growth G61b: riser platform to the riser posts (4)) | https://www.mcmaster.com/92095A286/ | STEP from the product page's CAD menu (a browser download with no direct URL) | `cad/vendor-cache/mcmaster-carr/92095A286/` | replaces the reconstruction from McMaster's table (and, where noted, the 3-D viewer mesh read through the lab Pi) | McMaster blocks the runner; CAD needs browser interaction, and McMaster's CAD terms forbid redistribution (cache only) |
| **Cached.** 92095A290 (growth G61c: deck to the riser posts) | https://www.mcmaster.com/92095A290/ | STEP from the product page's CAD menu (a browser download with no direct URL) | `cad/vendor-cache/mcmaster-carr/92095A290/` | replaces the reconstruction from McMaster's table (and, where noted, the 3-D viewer mesh read through the lab Pi) | McMaster blocks the runner; CAD needs browser interaction, and McMaster's CAD terms forbid redistribution (cache only) |
| **Cached.** 92196A146 (mechanical: in-situ: probe cell hub to the PHTL-K40-1 shaft's cross...) | https://www.mcmaster.com/92196A146/ | STEP from the product page's CAD menu (a browser download with no direct URL) | `cad/vendor-cache/mcmaster-carr/92196A146/` | replaces the reconstruction from McMaster's table (and, where noted, the 3-D viewer mesh read through the lab Pi) | McMaster blocks the runner; CAD needs browser interaction, and McMaster's CAD terms forbid redistribution (cache only) |
| **Cached.** 92196A148 (mechanical: in-situ: cell plate lug to the hub (2); at-line: PAS005...) | https://www.mcmaster.com/92196A148/ | STEP from the product page's CAD menu (a browser download with no direct URL) | `cad/vendor-cache/mcmaster-carr/92196A148/` | replaces the reconstruction from McMaster's table (and, where noted, the 3-D viewer mesh read through the lab Pi) | McMaster blocks the runner; CAD needs browser interaction, and McMaster's CAD terms forbid redistribution (cache only) |
| **Cached.** 92196A151 (mechanical: GSO-100 bolt-down, in-situ and at-line (2); torque 7.5...) | https://www.mcmaster.com/92196A151/ | STEP from the product page's CAD menu (a browser download with no direct URL) | `cad/vendor-cache/mcmaster-carr/92196A151/` | replaces the reconstruction from McMaster's table (and, where noted, the 3-D viewer mesh read through the lab Pi) | McMaster blocks the runner; CAD needs browser interaction, and McMaster's CAD terms forbid redistribution (cache only). TraceParts (issue 50, searched signed in 2026-12-11): not on TraceParts (the hits are DIN 2510 studs). |
| **Cached as 91292A126** (part number chosen in PR 40; no model places it yet). Was: no part number yet: design/growth/bom.csv G58, M5 x 0.8 x 16 mm socket head, 18-8 (metering-valve channel to G73) | none: the part number is not chosen, so no page is linked | the part number, from McMaster's table, then its STEP | `cad/vendor-cache/mcmaster-carr/<part number>/` | gives the BOM line a part number, link and price, and the gas group's screw length a checked model | McMaster blocks the runner, so the table could not be read |
| no part number yet: design/growth/bom.csv G59, M5 x 0.8 x 8 mm socket head, 18-8 (V8 to its base plate G93b) | none: the part number is not chosen, so no page is linked | the part number, from McMaster's table, then its STEP | `cad/vendor-cache/mcmaster-carr/<part number>/` | gives the BOM line a part number, link and price, and the gas group's screw length a checked model | McMaster blocks the runner, so the table could not be read |
| **Cached as 93625A200** (part number chosen in PR 40; no model places it yet). Was: no part number yet: design/growth/bom.csv G79, M5 x 0.8 nylon-insert locknut, 18-8 (metering-valve bracket) | none: the part number is not chosen, so no page is linked | the part number, from McMaster's table, then its STEP | `cad/vendor-cache/mcmaster-carr/<part number>/` | gives the BOM line a part number, link and price, and the gas group's screw length a checked model | McMaster blocks the runner, so the table could not be read |
| **Cached as 91292A128** (part number chosen in PR 40; no model places it yet). Was: no part number yet: design/growth/bom.csv G96, M5 x 0.8 x 20 mm socket head, 18-8 (panel-mounted DP valves) | none: the part number is not chosen, so no page is linked | the part number, from McMaster's table, then its STEP | `cad/vendor-cache/mcmaster-carr/<part number>/` | gives the BOM line a part number, link and price, and the gas group's screw length a checked model | McMaster blocks the runner, so the table could not be read |
| **Cached as 91292A127** (part number chosen in PR 40; no model places it yet). Was: no part number yet: design/growth/bom.csv G97, M5 x 0.8 x 18 mm socket head, 18-8 (V9 to its bracket) | none: the part number is not chosen, so no page is linked | the part number, from McMaster's table, then its STEP | `cad/vendor-cache/mcmaster-carr/<part number>/` | gives the BOM line a part number, link and price, and the gas group's screw length a checked model | McMaster blocks the runner, so the table could not be read |
| **Cached as 92196A198** (part number chosen in PR 40; no model places it yet). Was: no part number yet: design/growth/bom.csv G98, 8-32 x 7/8 in. socket head, 18-8 (MFC mounting) | none: the part number is not chosen, so no page is linked | the part number, from McMaster's table, then its STEP | `cad/vendor-cache/mcmaster-carr/<part number>/` | gives the BOM line a part number, link and price, and the gas group's screw length a checked model | McMaster blocks the runner, so the table could not be read |
| **Cached as 91292A125** (part number chosen in PR 40; no model places it yet). Was: no part number yet: design/growth/bom.csv G99, M5 x 0.8 x 12 mm socket head, 18-8 (vent angle and V9 bracket) | none: the part number is not chosen, so no page is linked | the part number, from McMaster's table, then its STEP | `cad/vendor-cache/mcmaster-carr/<part number>/` | gives the BOM line a part number, link and price, and the gas group's screw length a checked model | McMaster blocks the runner, so the table could not be read |

## Macurco (2)

| Part (where used) | Product page | File needed | Cache path | What it improves | Blocker |
|---|---|---|---|---|---|
| GD-6 (safety SF13) | https://www.airgas.com/product/Safety-Products/Monitors-%26-Calibration-Equipment/Gas-Monitors-%26-Sensors/p/AR0GD-6 | a dimensioned drawing or STEP (none published; ask Macurco) | `cad/vendor-cache/macurco/GD-6/` | replaces the box from the manual's size line (4 x 4 1/2 x 2 1/8 in.) and photos; front details are low confidence | Macurco publishes no CAD and no dimensioned drawing. TraceParts (issue 50, searched signed in 2026-12-11): not on TraceParts. |
| OX-6 (safety SF16) | https://www.kele.com/product/sku?kid=OX6 | a dimensioned drawing or STEP (none published; ask Macurco) | `cad/vendor-cache/macurco/OX-6/` | replaces the box from the manual's size line (4 x 4 1/2 x 2 1/8 in.) and photos; front details are low confidence | Macurco publishes no CAD and no dimensioned drawing. TraceParts (issue 50, searched signed in 2026-12-11): not on TraceParts. |

## Swagelok (13)

| Part (where used) | Product page | File needed | Cache path | What it improves | Status (issue 50) |
|---|---|---|---|---|---|
| 6LVV-DPLS4 (growth/bom.csv G87) | https://products.swagelok.com/en/p/6LVV-DPLS4 | STEP from Swagelok's TraceParts portal (named on every product page), or from the distributor (the unsent draft outreach/vendors/54-swagelok-salt-lake.txt asks for STEP models) | `cad/vendor-cache/swagelok/6LVV-DPLS4/` | replaces the reconstruction from Swagelok's catalog drawings; the gas group's routes, insertion depths and wrench check would run on the maker's geometry | Not on TraceParts at this part number (searched signed in on 2026-12-11, issue 50). The unsent distributor draft (outreach/vendors/54-swagelok-salt-lake.txt) remains the route. |
| 6LVV-DPS4-C (growth/bom.csv G32) | https://products.swagelok.com/en/p/6LVV-DPS4-C | STEP from Swagelok's TraceParts portal (named on every product page), or from the distributor (the unsent draft outreach/vendors/54-swagelok-salt-lake.txt asks for STEP models) | `cad/vendor-cache/swagelok/6LVV-DPS4-C/` | replaces the reconstruction from Swagelok's catalog drawings; the gas group's routes, insertion depths and wrench check would run on the maker's geometry | On TraceParts in the Swagelok Company catalog at this part number ('Springless Diaphragm Valve - 6LVV-DPS4-C'). Not downloaded: TraceParts put an MTCaptcha in the download box after SS-400-3, and the run stopped (issue 50). Ready for Sterling's local session (search the part number on traceparts.com, STEP AP214). |
| 6LVV-DPS4-CM-2 (growth/bom.csv G86) | https://products.swagelok.com/en/p/6LVV-DPS4-CM-2 | STEP from Swagelok's TraceParts portal (named on every product page), or from the distributor (the unsent draft outreach/vendors/54-swagelok-salt-lake.txt asks for STEP models) | `cad/vendor-cache/swagelok/6LVV-DPS4-CM-2/` | replaces the reconstruction from Swagelok's catalog drawings; the gas group's routes, insertion depths and wrench check would run on the maker's geometry | Not on TraceParts at this part number (searched signed in on 2026-12-11, issue 50). The unsent distributor draft (outreach/vendors/54-swagelok-salt-lake.txt) remains the route. |
| 6LVV-DPS4-O (growth/bom.csv G34) | https://products.swagelok.com/en/p/6LVV-DPS4-O | STEP from Swagelok's TraceParts portal (named on every product page), or from the distributor (the unsent draft outreach/vendors/54-swagelok-salt-lake.txt asks for STEP models) | `cad/vendor-cache/swagelok/6LVV-DPS4-O/` | replaces the reconstruction from Swagelok's catalog drawings; the gas group's routes, insertion depths and wrench check would run on the maker's geometry | On TraceParts in the Swagelok Company catalog at this part number ('Springless Diaphragm Valve - 6LVV-DPS4-O'). Not downloaded: TraceParts put an MTCaptcha in the download box after SS-400-3, and the run stopped (issue 50). Ready for Sterling's local session (search the part number on traceparts.com, STEP AP214). |
| SS-400-1-2 (growth/bom.csv G53) | https://products.swagelok.com/en/p/SS-400-1-2 | STEP from Swagelok's TraceParts portal (named on every product page), or from the distributor (the unsent draft outreach/vendors/54-swagelok-salt-lake.txt asks for STEP models) | `cad/vendor-cache/swagelok/SS-400-1-2/` | replaces the reconstruction from Swagelok's catalog drawings; the gas group's routes, insertion depths and wrench check would run on the maker's geometry | On TraceParts in the Swagelok Company catalog ('Male Connector (Tapered Thread) - Fractional - SS-400-1-2'), but TraceParts answered 'The CAD file delivery of this product has failed. TraceParts has been informed.' for STEP AP214 and again for AP242 (one try each, issue 50). Try again later, by hand. |
| **Cached.** SS-400-3 (growth/bom.csv G52) | https://products.swagelok.com/en/p/SS-400-3 | STEP from Swagelok's TraceParts portal (named on every product page), or from the distributor (the unsent draft outreach/vendors/54-swagelok-salt-lake.txt asks for STEP models) | `cad/vendor-cache/swagelok/SS-400-3/` | replaces the reconstruction from Swagelok's catalog drawings; the gas group's routes, insertion depths and wrench check would run on the maker's geometry | **Cached (issue 50).** STEP AP214 from TraceParts (Swagelok Company catalog), `ss-400-3.stp`, sha256 `eefa2705...` in its `part.yaml`, marked `fidelity_only` (a simplified envelope). Checked at issue 48's tight gates: the arms, thread relief and lead-in are fixed from it, and the nut is compared as a CAD-true variant (`part.yaml` `tight_gates`). Reaches `cnt-vendor-cad` through Sterling's local session (encrypted pre-release `vendor-cad-traceparts-20261211`). |
| SS-400-4 (growth/bom.csv G88) | https://products.swagelok.com/en/p/SS-400-4 | STEP from Swagelok's TraceParts portal (named on every product page), or from the distributor (the unsent draft outreach/vendors/54-swagelok-salt-lake.txt asks for STEP models) | `cad/vendor-cache/swagelok/SS-400-4/` | replaces the reconstruction from Swagelok's catalog drawings; the gas group's routes, insertion depths and wrench check would run on the maker's geometry | On TraceParts in the Swagelok Company catalog at this part number ('Union Cross - Fractional - SS-400-4'). Not downloaded: TraceParts put an MTCaptcha in the download box after SS-400-3, and the run stopped (issue 50). Ready for Sterling's local session (search the part number on traceparts.com, STEP AP214). |
| SS-400-61 (growth/bom.csv G54) | https://products.swagelok.com/en/p/SS-400-61 | STEP from Swagelok's TraceParts portal (named on every product page), or from the distributor (the unsent draft outreach/vendors/54-swagelok-salt-lake.txt asks for STEP models) | `cad/vendor-cache/swagelok/SS-400-61/` | replaces the reconstruction from Swagelok's catalog drawings; the gas group's routes, insertion depths and wrench check would run on the maker's geometry | On TraceParts in the Swagelok Company catalog at this part number ('Bulkhead Union - Fractional - SS-400-61'). Not downloaded: TraceParts put an MTCaptcha in the download box after SS-400-3, and the run stopped (issue 50). Ready for Sterling's local session (search the part number on traceparts.com, STEP AP214). |
| SS-400-9 (not used in the current layout) | https://products.swagelok.com/en/p/SS-400-9 | STEP from Swagelok's TraceParts portal (named on every product page), or from the distributor (the unsent draft outreach/vendors/54-swagelok-salt-lake.txt asks for STEP models) | `cad/vendor-cache/swagelok/SS-400-9/` | replaces the reconstruction from Swagelok's catalog drawings; the gas group's routes, insertion depths and wrench check would run on the maker's geometry | On TraceParts in the Swagelok Company catalog at this part number ('Union Elbow - Fractional - SS-400-9'). Not downloaded: TraceParts put an MTCaptcha in the download box after SS-400-3, and the run stopped (issue 50). Ready for Sterling's local session (search the part number on traceparts.com, STEP AP214). |
| SS-4C-1/3 (growth/bom.csv G55) | https://products.swagelok.com/en/p/SS-4C-1%252F3 | STEP from Swagelok's TraceParts portal (named on every product page), or from the distributor (the unsent draft outreach/vendors/54-swagelok-salt-lake.txt asks for STEP models) | `cad/vendor-cache/swagelok/SS-4C-1_3/` | replaces the reconstruction from Swagelok's catalog drawings; the gas group's routes, insertion depths and wrench check would run on the maker's geometry | Not on TraceParts at this part number (searched signed in on 2026-12-11, issue 50): the search finds the C series' SS-4C-1 (1 psi), SS-4C-10 and SS-4C-VCR-1, not the 1/3 psi valve. The unsent distributor draft (outreach/vendors/54-swagelok-salt-lake.txt) remains the route. |
| SS-4FW-7 (growth/bom.csv G56) | https://products.swagelok.com/en/p/SS-4FW-7 | STEP from Swagelok's TraceParts portal (named on every product page), or from the distributor (the unsent draft outreach/vendors/54-swagelok-salt-lake.txt asks for STEP models) | `cad/vendor-cache/swagelok/SS-4FW-7/` | replaces the reconstruction from Swagelok's catalog drawings; the gas group's routes, insertion depths and wrench check would run on the maker's geometry | Not on TraceParts at this part number (searched signed in on 2026-12-11, issue 50). The unsent distributor draft (outreach/vendors/54-swagelok-salt-lake.txt) remains the route. |
| SS-CHS8-1/3 (safety/bom.csv SF25) | https://products.swagelok.com/en/c/fixed-pressure/p/SS-CHS8-1%252F3 | STEP from Swagelok's TraceParts portal (named on every product page), or from the distributor (the unsent draft outreach/vendors/54-swagelok-salt-lake.txt asks for STEP models) | `cad/vendor-cache/swagelok/SS-CHS8-1-3/` | replaces the reconstruction from Swagelok's catalog drawings; the gas group's routes, insertion depths and wrench check would run on the maker's geometry | Not on TraceParts at this part number (searched signed in on 2026-12-11, issue 50). The unsent distributor draft (outreach/vendors/54-swagelok-salt-lake.txt) remains the route. |
| SS-SS4 (growth/bom.csv G89) | https://products.swagelok.com/en/p/SS-SS4 | STEP from Swagelok's TraceParts portal (named on every product page), or from the distributor (the unsent draft outreach/vendors/54-swagelok-salt-lake.txt asks for STEP models) | `cad/vendor-cache/swagelok/SS-SS4/` | replaces the reconstruction from Swagelok's catalog drawings; the gas group's routes, insertion depths and wrench check would run on the maker's geometry | Not on TraceParts at this part number (searched signed in on 2026-12-11, issue 50). The unsent distributor draft (outreach/vendors/54-swagelok-salt-lake.txt) remains the route. |

## MKS Instruments (2)

| Part (where used) | Product page | File needed | Cache path | What it improves | Blocker |
|---|---|---|---|---|---|
| 0248D-10000SV (growth G46) | https://www.mks.com/p/0248D-10000SV | 248D 3D model files and the 248D drawing (MKS sign-in) | `cad/vendor-cache/mks-instruments/0248D-10000SV/` | replaces the 248A/B/C envelope assumed to carry over (option G46) | behind an MKS sign-in; runs never sign in. TraceParts (issue 50, searched signed in 2026-12-11): not on TraceParts. |
| AA01A13TGAS3B00000 (growth G45) | https://www.lesker.com/gauges/mks-aa01a-abaratron-capacitance-manometer/part/aa01a13tgas3b00000 | a STEP, if MKS will send one (the dimensional drawing is public and already used) | `cad/vendor-cache/mks-instruments/AA01A13TGAS3B00000/` | confirms the reconstruction of the option G45 manometer | neither MKS nor Lesker lists a 3D model. TraceParts (issue 50, searched signed in 2026-12-11): not on TraceParts. |

## Alicat Scientific (3)

| Part (where used) | Product page | File needed | Cache path | What it improves | Blocker |
|---|---|---|---|---|---|
| MC-100SCCM-D-DB9M (growth/bom.csv G28) | https://store.alicat.com/products/flow-controller?variant=36393697083545 | MC-series STEP (none published; the unsent draft outreach/vendors/55-alicat-scientific.txt asks Alicat for STEP models) | `cad/vendor-cache/alicat/MC-100SCCM-D-DB9M/` | replaces the reconstruction from the datasheet's dimensioned drawing (mounting holes and ports on the gas panel) | no STEP on the product page; alicat.com/support/cad-files/ returned 404. TraceParts (issue 50, searched signed in 2026-12-11): not on TraceParts. |
| MC-1SLPM-D-DB9M (growth/bom.csv G24) | https://store.alicat.com/products/flow-controller?variant=36393697181849 | MC-series STEP (none published; the unsent draft outreach/vendors/55-alicat-scientific.txt asks Alicat for STEP models) | `cad/vendor-cache/alicat/MC-1SLPM-D-DB9M/` | replaces the reconstruction from the datasheet's dimensioned drawing (mounting holes and ports on the gas panel) | no STEP on the product page; alicat.com/support/cad-files/ returned 404. TraceParts (issue 50, searched signed in 2026-12-11): not on TraceParts. |
| MC-2SLPM-D-DB9M (growth/bom.csv G26) | https://store.alicat.com/products/flow-controller?variant=36393697214617 | MC-series STEP (none published; the unsent draft outreach/vendors/55-alicat-scientific.txt asks Alicat for STEP models) | `cad/vendor-cache/alicat/MC-2SLPM-D-DB9M/` | replaces the reconstruction from the datasheet's dimensioned drawing (mounting holes and ports on the gas panel) | no STEP on the product page; alicat.com/support/cad-files/ returned 404. TraceParts (issue 50, searched signed in 2026-12-11): not on TraceParts. |

## Transducer Techniques (2)

| Part (where used) | Product page | File needed | Cache path | What it improves | Blocker |
|---|---|---|---|---|---|
| GSO-100 | https://www.transducertechniques.com/gso-load-cell.aspx (family page) | GSO-series STEP or a full drawing (none published; ask the maker) | `cad/vendor-cache/transducer-techniques/GSO-100/` | replaces the reconstruction from the one GSO drawing image; the KF50 tee choice (DEC-513) rests on the 34.3 mm length | no CAD on the product, support or download pages. TraceParts (issue 50, searched signed in 2026-12-11): not on TraceParts (the hits are DIN 2510 studs). |
| GSO-1K | https://www.transducertechniques.com/gso-load-cell.aspx (family page) | GSO-series STEP or a full drawing (none published; ask the maker) | `cad/vendor-cache/transducer-techniques/GSO-1K/` | replaces the reconstruction from the one GSO drawing image; the KF50 tee choice (DEC-513) rests on the 34.3 mm length | no CAD on the product, support or download pages. TraceParts (issue 50, searched signed in 2026-12-11): not on TraceParts. |

## Omega (DwyerOmega) (1)

| Part (where used) | Product page | File needed | Cache path | What it improves | Blocker |
|---|---|---|---|---|---|
| KMQIN-062U-24 | https://www.dwyeromega.com/en-us/thermocouple-probes-with-molded-miniature-connectors/JMQSS/p/KMQIN-062U-24 | KMQIN probe and miniature plug drawing or STEP (none published) | `cad/vendor-cache/omega/KMQIN-062U-24/` | the plug is a generic miniature connector envelope (low confidence) inside the KF50 tee | no CAD and no dimensions on the product page or data sheet. TraceParts (issue 50, searched signed in 2026-12-11): on TraceParts at this part number in the **DwyerOmega** catalog, 'Quick Disconnect Thermocouples with Miniature Connectors'; not downloaded. |

## CI Precision (1)

| Part (where used) | Product page | File needed | Cache path | What it improves | Blocker |
|---|---|---|---|---|---|
| MK2-M5 Head (in-situ C20 (OPT-2 option)) | https://web.archive.org/web/20170605143216/http://www.ciprecision.com:80/br/view-recording-microbalance-product/mk2-m5-head/ (archived page) | any dimensioned drawing of the MK2-M5 head (none published) | `cad/vendor-cache/ci-precision/MK2-M5/` | replaces a 160 x 180 mm space claim on the top port (option C20) | the maker's site returned 502; only an archived page is linked. TraceParts (issue 50, searched signed in 2026-12-11): not checked: the search page did not load (TraceParts had begun throttling). |

## Ocean Optics (1)

| Part (where used) | Product page | File needed | Cache path | What it improves | Blocker |
|---|---|---|---|---|---|
| **Closed.** ORP-532-B (in-situ C22b (option)) | https://www.oceanoptics.com/accessories/fibers-and-probes/raman-probes/ (series page) | dimensioned drawing of the ORP-LWD-47 lens barrel (the ORP probe body drawing is public) | `cad/vendor-cache/ocean-optics/ORP-532-B/` | replaces the assumed 12.7 x 25 mm barrel (option C22b) and sets the re-entrant viewport's depth | **closed 2026-12-11:** the drawing is public, https://www.oceanoptics.com/wp-content/uploads/2026/05/CD_ORP-LWD-47.pdf, and run 9 drew the barrel from it (Ocean has no per-part page; series page linked) |

## MTI Corporation (2)

| Part (where used) | Product page | File needed | Cache path | What it improves | Blocker |
|---|---|---|---|---|---|
| OTF-1200X-S (growth/bom.csv G1 (qty 1)) | https://mtixtl.com/products/otf-1200x-s?variant=44631001071864 | a STEP or dimensioned drawing of the 1 in. OTF-1200X-S and its tube (none published; the unsent draft outreach/vendors/11-mti.txt asks MTI for STEP models) | `cad/vendor-cache/mti/OTF-1200X-S/` | replaces the photo-fit reconstruction: tube axis 282.8 mm (+4/-1) above the feet, chamber height 216.4 mm against an older 230 mm drawing, the 1 in. module's end-cap bore | no CAD on MTI's product, module or download pages; mtixtl.com blocks the runner (read through the lab Pi). TraceParts (issue 50, searched signed in 2026-12-11): not checked: TraceParts returned 'Temporarily unavailable'. |
| TQ25D1000 (growth/bom.csv G2 (qty 2: one installed, one spare; cut to 750 mm b...) | https://mtixtl.com/products/qztube-25ge-1000 | a STEP or dimensioned drawing of the 1 in. OTF-1200X-S and its tube (none published; the unsent draft outreach/vendors/11-mti.txt asks MTI for STEP models) | `cad/vendor-cache/mti/TQ25D1000/` | replaces the photo-fit reconstruction: tube axis 282.8 mm (+4/-1) above the feet, chamber height 216.4 mm against an older 230 mm drawing, the 1 in. module's end-cap bore | no CAD on MTI's product, module or download pages; mtixtl.com blocks the runner (read through the lab Pi). TraceParts (issue 50, searched signed in 2026-12-11): not on TraceParts. |

## HeatWave Labs (1)

| Part (where used) | Product page | File needed | Cache path | What it improves | Blocker |
|---|---|---|---|---|---|
| 102746 (growth/bom.csv G11 (qty 1)) | https://www.cathode.com/h_uhv.htm (substrate-heater page; no part page) | a STEP of the 102746 (none published; asked in outreach/growth/heatwave-102746-stage-heater.txt) | `cad/vendor-cache/heatwave-labs/102746/` | replaces the reconstruction from the dimensioned drawing; recess depth, thermocouple bore depth and element grooves are low confidence | HeatWave publishes no CAD and no per-part page. TraceParts (issue 50, searched signed in 2026-12-11): not checked: TraceParts' site-wide captcha appeared at this search, and the run stopped. |

## KLA (1)

| Part (where used) | Product page | File needed | Cache path | What it improves | Blocker |
|---|---|---|---|---|---|
| G200X (M90) | https://www.kla.com/products/instruments/nanoindenters/nano-indenter-g200x | G200X site preparation guide and an envelope STEP or drawing (asked in outreach/vendors/13-kla-nano-indenter.txt, question 6) | `cad/vendor-cache/kla/G200X/` | replaces the photogrammetry (1 to 4 %) and the assumed 110 deg lid envelope; settles the robot-loading path | KLA publishes no CAD and no G200X drawing; the G200 guide is a secondhand copy behind a captcha. TraceParts (issue 50, searched signed in 2026-12-11): not checked (the run had stopped at TraceParts' captcha). |

## TA Instruments (1)

| Part (where used) | Product page | File needed | Cache path | What it improves | Blocker |
|---|---|---|---|---|---|
| DMA850 (M91) | https://www.tainstruments.com/dma-850/ | DMA 850 installation drawing (asked in outreach/mechanical/ta-dma850-automation.txt) | `cad/vendor-cache/ta-instruments/DMA850/` | replaces the largest uncertainties: the clamp axis depth (30 mm) and the hood hinge location (25 mm) | TA publishes no CAD; the model is fitted to TA's own CAD images. TraceParts (issue 50, searched signed in 2026-12-11): not checked (the run had stopped at TraceParts' captcha). |

## NETZSCH (1)

| Part (where used) | Product page | File needed | Cache path | What it improves | Blocker |
|---|---|---|---|---|---|
| TMA512-Hyperion-Supreme (M92) | https://analyzing-testing.netzsch.com/en/products/thermomechanical-analysis-tma/tma-512-hyperion-supreme | site-preparation sheet (external dimensions, the height definition, the full hoist travel and the rear connections) (asked in outreach/mechanical/netzsch-tma-growth-gas.txt) | `cad/vendor-cache/netzsch/TMA512-Hyperion-Supreme/` | checks the reconstruction fitted to NETZSCH's photos, renders and video (run 5), and settles the height definition, the full hoist travel and the rear connections | NETZSCH publishes no dimensions, CAD or drawing. TraceParts (issue 50, searched signed in 2026-12-11): not checked (the run had stopped at TraceParts' captcha). |

105 rows.
