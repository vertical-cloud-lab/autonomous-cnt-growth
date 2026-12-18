# Optical thickness metrology for the catalyst films (Fe 0.5 to 3 nm on Al2O3 about 10 nm on Si)

Research note, 2026-12-12. Scope: optical methods only (ellipsometry, reflectometry, interferometry and
profilometry, optical deposition monitors), in situ on the evaporator and at-line in the robot cell.
Method: plain WebSearch and WebFetch. Every source was read 2026-12-12. The search budget for this run ran
out partway through, so the last items rest on direct fetches of pages already found (see Gaps).

Conventions used below:
- **Precision** is the 1-sigma repeatability of repeated measurements unless the maker says otherwise.
  **Accuracy** is the maker's stated closeness to a reference. **Display resolution** is the smallest
  printed digit and says nothing about noise. Where a maker gives only a qualitative claim ("sub-angstrom"),
  the table says so.
- Maker specs for "precision on a thin film" are almost always on SiO2 on Si, a transparent film. None of the
  makers publishes precision or accuracy for a 1 to 3 nm metal film. Section A below estimates it.
- [Sn] refers to the numbered source list at the end. "Snippet" means the number was seen only in a search
  result snippet and not on a fetched page.
- "My calc" means my own arithmetic with published optical constants. The script is in Appendix 1.

## Summary table

| Method and model | Precision on few-nm films (sample) | Spot size and mapping | Step needed? | Time per point | Robot-loadable stage? | API | Price new | Lead time | Sources |
|---|---|---|---|---|---|---|---|---|---|
| SE, Woollam alpha 2.0 (400-1000 nm, 190 wavelengths; AOI 65/70/75° manual) | Qualitative only: "sub-angstrom precision" on native oxide | Focused beam "< 1 mm" (footprint about 1 x 2.4 mm at 65°, 1 x 2.9 mm at 70°, 1 x 3.9 mm at 75°: my calc, 1/cos AOI); no mapping stage | No (model-based; measure the bare substrate first) | 5-10 s per spectrum | Yes: horizontal open stage, samples to 200 mm, **automated sample alignment** | CompleteEASE has "an API" (protocol not public); USB | No public price | Not published | S1, S2, S3, S9 |
| SE, Woollam M-2000 (193-1690 nm by model) with auto XY, focusing, auto-align | **0.002 nm** (1σ, 30 repeats, 2 nm SiO2/Si, 65°, 10 s averaging) | 2-5 mm standard; focusing 120-300 µm; 25 x 60 µm on focused base; auto XY 50 to 450 mm | No | 0.05 s minimum; 1-5 s typical | Yes (horizontal bases; auto z, optional auto tip/tilt) | CompleteEASE API | No public price | Not published | S5, S6, S9 |
| SE, Woollam theta-SE (400-1000 nm, 65° fixed) | Qualitative only ("sub-angstrom" sensitivity) | 250 x 600 µm; 300 mm mapping on dual-theta stage | No | 0.61 s fastest; 1-2 s typical | Yes for wafers (vacuum chuck, camera alignment); a 20 mm coupon probably needs a carrier or chuck adapter (my inference) | CompleteEASE; RJ-45 and USB; push-button | No public price | Not published | S4, S9 |
| SE, Woollam RC2 (193-2500 nm; Mueller matrix) | **< 0.005 nm** (SD of 30 static 10 s measurements, nominal 25 nm SiO2/Si) | 3-4 mm standard; focusing 120-300 µm; 25 x 60 µm focused base; auto XY to 300 x 300 mm | No | 0.3 s cycle; 2-10 s typical | Yes (fully automated tip/tilt/z) | CompleteEASE API | No public price | Not published | S7, S8a, S9 |
| Multi-wavelength SE, Film Sense FS-4 / FS-8 (Gen 4; FS-8: 8 LEDs 370-950 nm); FS-1EX adds 2 IR wavelengths | **0.00026 nm** precision, 0.013 nm accuracy (2 nm native oxide/Si); 0.00030 / 0.002 nm (6 nm TiO2/Si); 0.00047 / 0.042 nm (10 nm TiN/Si); FS-8 facility listing: "Typical thickness repeatability: 0.002 nm" | 4 x 9 mm standard; focused 0.8 x 1.9 or 0.25 x 0.55 mm; FS-RT300 R-theta mapping (R 150 mm, motorized Z auto-align): 49 points on 300 mm in 2.5 min; FS-XY150 (no specs found) | No | about 1 s | Yes: open stage, manual height, ±2° tilt (ex situ base); RT300 adds motorized Z | **FS-API over TCP/IP sockets**; browser UI over Ethernet; LabVIEW-compatible | No public price ("price point of single wavelength ellipsometer and spectroscopic reflectometer systems", snippet) | "All Instruments In Stock, Ready to Ship!" | S10-S18, S19 |
| SE, HORIBA Auto SE (440-1000 nm; 70°, also 66° and 61.5°) | ±0.2 Å repeatability on a NIST 15 nm standard | Auto-selected spots 500 x 500 µm down to 25 x 60 µm; automatic XYZ stage; camera FOV 1.33 x 1 mm | No | < 2 s, typically 5 s | Probably (automatic XYZ, vacuum chucks, push-button); travel not stated | Auto-Soft / DeltaPsi2; no public API | No public price | Not published | S21, S22 |
| SE, HORIBA UVISEL Plus (190-885 nm, to 2100 nm with NIR) | ±0.1% of d on NIST 1000 Å SiO2/Si (about ±0.1 nm); Ψ, Δ ±0.01° in air | Pinhole spots 0.05 / 0.1 / 1 mm (or 0.08-1.2 mm); microspots (size not stated); XY 200 x 200 or 300 x 300 mm | No | Data acquisition to 50 ms/point | Partly: automated configuration has only 4 mm manual height adjustment | DeltaPsi2 / Auto-Soft; no public API | No public price | Not published | S23 |
| SE, Semilab SE-2000 (245-1700 nm; goniometer 12.5-90° per SOP, 20-90° per news) | No public number | 500 µm standard; microspot about 0.37 x 0.47 mm at 75° (SE-1000 listing, snippet); 300 mm automatic stage with autofocus and mapping | No | Integration 168-5000 ms per point | Yes for wafers and pieces (ManualLoad position, then stage to center) | No public API | No public price | Not published | S24, S25, S26 |
| Sentech SENpro (SE) and SE 400adv (HeNe laser, multiple fixed angles) | Qualitative: "Sub-Angstrom precision in thickness" (SE 400adv) | Not published | No | "Measurements take only seconds" | Not stated | SpectraRay/4; no public API | No public price | Not published | S27, S28, S29, S30 |
| Laser ellipsometer, Gaertner (L116S and L117 no longer listed; current LSE-USB, LSE-WS Waferskan, LSE-MS microspot), 632.8 nm, 70° | Qualitative: "Sub-Angstrom over most of the measurement range" | 1 mm beam (1 x 3 mm on the sample); small spot 0.25 x 0.75 mm; microspot 15 x 45 µm; Waferskan: 150 mm linear + 360° rotary, up to 1000 points | No, but one wavelength gives only Ψ and Δ, so Fe n,k must be fixed | < 1 s; Waferskan "One second per point including stage travel" | Yes: open hand-positioning table (LSE) or vacuum mapping stage (WS) | Windows program over USB; no public API | "Contact for pricing"; NIST-traceable SiO2 standards $1,495 new, $995 to re-certify | Not published | S31-S36 |
| Imaging SE, Park Systems (Accurion) nanofilm_ep4 | EP4: "Thickness differences of only 0.2 nm ... can easily be detected" (SAM example); older EP3 spec: Δ/Ψ precision 0.002°, thickness relative error 0.001 nm, absolute accuracy < 0.1 nm (SiO2/Si) | Lateral resolution 1 µm (20x, FOV 200 µm), 2 µm (10x, FOV 400 µm), 10 µm (2x, FOV 2 x 2 mm); stitching for larger areas; EP3 had a 90 mm motorized XY stage | No | Focus scan 2-5 s per image (spectroscopic maps longer) | Possible (open frame, Z-lift, alignment sensor) but slow for a 20 mm coupon | EP4Control "automatization tool"; Ethernet; EP3 had a macro language | No public price | Not published | S37, S38, S39 |
| In situ SE, Woollam iSE (400-1000 nm, 190 wavelengths) and M-2000 in situ | Qualitative: "sub-angstrom" sensitivity | about 3 mm beam; ports 60-75° from normal, 1.33" or 2.75" CF; 2.75" viewports included | No | 0.3 s fastest; 1-2 s typical | n/a (on chamber) | CompleteEASE API for "real-time feedback control" | No public price | Not published | S5, S6, S8, S9 |
| In situ SE, Film Sense heads with Auto-Align | "sub-Å thickness precision" for dynamic processes; resolves "sub-monolayer thickness changes for individual ALD cycles" | Adapters for 2.75" or 1.33" CF (windows not included); Auto-Align ±4.5° in about 10 s | No | Fast Mode 3.2 ms for 1 wavelength, +1.6 ms per extra wavelength | n/a | FS-API (LabVIEW-compatible), synchronized Fast Mode | No public price | In stock (maker) | S12, S15, S16, S17 |
| Reflectometer, Filmetrics (KLA) F20 / F20-UV | F20-UV: 1 Å precision (1σ of 100 readings of 500 nm SiO2/Si, averaged over 20 days); accuracy the greater of 0.4% or 10 Å; thinnest 30 Å (thickness only). F20: 150 Å minimum (2007 sheet) | 2007 sheet: spot adjustable 500 µm to 1 cm; current: 1.5 mm, optional down to 20 µm (snippet); optional XY10 mapping stage (snippet) | No | "under a second" (snippet) | Yes: open stage, fiber head above | No public API found | 1998 maker brochure: "F20 systems start at less than $12,000"; used F20-UV listed at $6,500 (snippet) | Not published | S40, S41, S42, S46 |
| Microscope reflectometer, Filmetrics F40-UV | Thinnest film 4 nm (facility page) | Spots 10, 33, 100 µm; manual stage | No | Not stated | Yes (microscope stage) | Not found | No public price | Not published | S45 |
| Mapping reflectometer, Filmetrics F54 (380-1050 nm) | Precision 0.2 nm, accuracy "2 nm or 0.2%", stability 0.05 nm; thinnest about 20 nm (UVX variant 4 nm, snippet) | 17 µm (15x) to 250 µm (5x) with 250 µm aperture; motorized r-theta vacuum stage, 200 mm (EPFL unit) | No | 5 points in 5 s; 56 points in 29 s | Yes (load position, vacuum r-theta) | Not found | No public price | Not published | S43, S44, S47 |
| CSI, Zygo NewView 9000 | Surface topography repeatability 0.08 nm; RMS repeatability 0.008 nm; step height repeatability 0.1% (1σ, verified with 1.8 and 24 µm standards), accuracy 0.3%. Not a thickness spec: reflection phase and film transparency dominate (Section A4) | FOV 0.04 x 0.04 to 17.49 x 17.49 mm; field stitching; motorized XY 150 mm, tilt ±3° | **Yes** (mask edge) | Scan 53-171 µm/s; 1 s acquisition in the repeatability spec | Yes (motorized stage, 89 mm clearance) | Mx software; no public API found | No public price | Not published | S48 |
| CSI, Zygo Nexview NX2 | 0.06 nm; RMS 0.005 nm; step 0.1% / 0.3% (same caveats) | Motorized XY 200 mm or 200 x 325 mm, tilt ±4° | **Yes** | As above | Yes | Mx | No public price | Not published | S49 |
| CSI, Bruker ContourX-100 / ContourX-500 | Blocked (bot check); snippets give only qualitative claims | 150 mm stage; ContourX-500 has encoded XY and auto tip/tilt (snippet) | **Yes** | Not found | ContourX-500 probably | Not found | "available upon quote" (snippet) | Not published | S50, S51 |
| WLI/PSI, KLA Profilm3D | RMS repeatability WLI 1.0 nm, PSI 0.1 nm (facility page) | XY stage 100 x 100 mm | **Yes** | Vertical scan 12 µm/s | Yes | Not found | **Entry price $25,000** (2016 press release) | Not published | S52, S53 |
| Laser confocal, Keyence VK-X1100 (404 nm) | Height repeatability σ 12 nm (50x), 40 nm (20x); the 0.5 nm figure is display resolution | Motorized 100 x 100 mm option | **Yes** | Not useful here | Yes | Not found | No public price (inquiry form); discontinued, replaced by VK-X4100 | Not published | S54 |
| Optical deposition monitor, Intellemetrics IL570 | No thin-metal spec published | Transmission, front-face or back-face reflection; direct or on a witness; through vacuum windows or in-vacuum fibers | No (needs a bare reference) | Continuous | n/a | "directly integrate into your coating chamber control system" | No public price | Not published | S60 |
| Home-built laser + photodiode transmission monitor on a glass witness (633 nm) | My calc: 1 nm metallic Fe cuts transmittance by 12.9% (1.4% per 0.1 nm); at an assumed 0.1% intensity stability that is about 0.01 nm. The same Fe after full oxidation gives only 1.2% | One spot on a witness | No | ms | n/a | Own code | Not priced (Thorlabs pages return no content without JavaScript) | n/a | Section A1, S70-S74 |

**Most robot-friendly at-line option (short answer):** a compact multi-wavelength ellipsometer with an open,
top-loading stage and a documented socket API: the **Film Sense FS-8** (ex situ) with the 0.25 x 0.55 mm
focused-beam option on a Film Sense motorized mapping stage, driven over **FS-API (TCP/IP)**. The same head
family mounts in situ on the evaporator, so one vendor and one software cover both. The spectroscopic
alternatives are the Woollam **alpha 2.0** (automated alignment, single point per placement) or **theta-SE**
(300 mm mapping, 250 x 600 µm spot, 1-2 s per point). Details and caveats are in Section C.

## A. What the physics allows for 1-3 nm Fe and 10 nm Al2O3 (my calculations)

Inputs, all at about 633 nm: Fe n = 2.89, k = 3.07 (Johnson and Christy 1974, interpolated between 617 nm
[2.88, 3.05] and 659 nm [2.92, 3.10]) [S70]; Fe3O4 n = 2.358, k = 0.148 at 630 nm (Querry 1985) [S71]; Si
n = 3.879, k = 0.0164 at 630 nm (Green 2008) [S72]; amorphous Al2O3 n = 1.677 at 640 nm (Boidin 2016) [S73];
fused silica and thermal SiO2 n = 1.4570 at 632.8 nm (Malitson Sellmeier formula, my evaluation) [S78]. Bulk
optical constants are an assumption: ultrathin Fe grows as islands and differs from bulk (Section B4).
Oxidation: Pilling-Bedworth ratio 1.90 for Fe3O4 (2.14 for Fe2O3, 1.7 for FeO) [S74], so 1 nm Fe becomes
about 1.9 nm Fe3O4. Exact thin-film (characteristic-matrix) calculation, script in Appendix 1.

**A1. Transmission through a glass witness (normal incidence, 633 nm, into fused silica).**

| Fe thickness | Relative change in T (metallic Fe) | Same Fe fully oxidized to Fe3O4 |
|---|---|---|
| 0.1 nm | -1.42% | -0.11% (0.19 nm Fe3O4) |
| 0.5 nm | -6.81% | -0.56% |
| 1.0 nm | **-12.94%** | -1.15% (1.9 nm Fe3O4) |
| 2.0 nm | -23.5% | -2.45% |
| 3.0 nm | -32.3% | -3.89% |

Arithmetic check by hand: absorption coefficient alpha = 4 pi k / lambda = 4 pi x 3.07 / 632.8 nm = 0.0610 per
nm, so Beer-Lambert alone gives exp(-0.0610 x 1) = 0.941, a 5.9% drop for 1 nm. That underestimates it,
because a film much thinner than the wavelength sits in the standing-wave field at the air-glass interface.
The first-order thin-film formula dT/T = -(4 pi d / lambda) x eps2 / (n0 + ns), with eps2 = 2nk = 2 x 2.89 x
3.07 = 17.7, gives (0.01986 per nm x 17.7) / (1 + 1.457) = 14.3% for 1 nm, close to the exact 12.9%.
So a laser transmission monitor sees about 1.3% per 0.1 nm of metallic Fe. The 0.1% intensity stability needed
for about 0.01 nm is an assumption to check on the bench (laser plus a reference photodiode, ratio
measurement). Absolute accuracy depends on the ultrathin-Fe optical constants, so it needs calibration (for
example against X-ray reflectivity). Oxide is nearly transparent, so the monitor must read the metal before the
witness sees air.

**A2. Reflectance (normal incidence, 633 nm): interference enhancement works.** 1 nm Fe raises R of Si
under 10 nm Al2O3 (no thick oxide) by 4.8% (relative; 0.342 to 0.359). Under the same 10 nm Al2O3, a Si witness
with 100 nm thermal SiO2 drops from R = 0.087 to 0.027 (-69% relative); with 300 nm SiO2, -58%. This is the
"interference enhancement" or "contrast enhancement" trick of Hilfiker et al. [S61], the UCSB recipe [S63] and
BYU's own Fe work [S65], seen from the reflectometer side.

**A3. Ellipsometric sensitivity (70°, 633 nm).** Δ below is in a convention offset by 180° from the usual one,
and the signs of changes depend on convention; only the sizes of the changes matter.

| Stack | Bare Ψ, Δ | Adding 1 nm Fe: dΨ, dΔ | Per 0.1 nm Fe at 1 nm: dΨ, dΔ |
|---|---|---|---|
| 10 nm Al2O3 / Si | 11.63°, -31.90° | +1.39°, -0.47° | +0.133°, -0.051° |
| 10 nm Al2O3 / 2 nm SiO2 / Si | 12.01°, -36.61° | +1.33°, +0.30° | +0.127°, +0.014° |
| 10 nm Al2O3 / 300 nm SiO2 / Si | 15.61°, -62.12° | +0.62°, +2.94° | +0.064°, +0.264° |

- Al2O3 at 10 nm on Si: 0.1 nm of Al2O3 moves Δ by 0.28°. With a Ψ/Δ repeatability of about 0.015° (M-2000
  spec, 1σ) [S6], one wavelength already resolves about 0.005 nm of Al2O3 and about 0.01 nm of Fe. Precision is
  not the limit.
- **Accuracy is the limit.** With one wavelength there are two numbers (Ψ, Δ) and three unknowns (n, k, d).
  For simulated data of 1.00 nm bulk Fe, a grid fit finds near-perfect matches (rms residual 0.016-0.021°, at
  the level of the grid step) at d = 0.80 nm (n 2.85, k 3.55), 1.00 nm and 1.25 nm (n 2.95, k 2.65): about ±25%
  in thickness. Multi-wavelength data narrow this only partly, because for d much less than the wavelength
  the data depend mostly on the product of thickness and absorption. That is the correlation Hilfiker et al.
  describe [S61].
- **Oxidation changes the signal more than thickness does.** 1 nm metallic Fe gives dΨ = +1.39°, dΔ = -0.47°.
  The same Fe fully oxidized (1.9 nm Fe3O4) gives dΨ = +0.27°, dΔ = -5.32°. If a partly or fully oxidized film
  is fitted as metallic Fe, the best fit is 1.27 nm (half oxidized: 0.5 nm Fe under 0.95 nm Fe3O4) or 1.64 nm
  (fully oxidized) for 1.00 nm of Fe. The residuals are large (0.9-4.5°), so the mismatch is detectable, but
  the model must include the oxide. A 20% low eps2 (n and k each 0.9x bulk) fits as 1.10 nm.

**A4. Optical profilers on these films (phase-shifting, 633 nm, my calc).** An interferometer reads the phase
of the reflected light, not the top surface:
- 1.0 nm Fe on 10 nm Al2O3/Si reads as a **0.74 nm** step (-26%); 3.0 nm reads as 2.21 nm.
- A 10 nm transparent Al2O3 film on Si reads as a **1.25 nm** step (5 nm reads as 0.64 nm; 30 nm as 2.81 nm),
  because the light reflects mainly at the Si interface below the film. A three-phase Airy formula check gives
  1.25 nm both ways, and the first-order expansion gives 1.29 nm.
- Opaque Fe next to SiO2 or Si: the reflection-phase difference (159.9° for Fe against 180.0° for SiO2) puts the
  metal about **17.7 nm** low at 633 nm.
These are the documented effects: phase change on reflection across dissimilar materials (Doi et al. 1997
[S55], Harasaki et al. 2001 [S56] for the shift of the coherence envelope) and fringe-order errors of "around
half the mean wavelength" (Gao et al. 2008, snippet) [S57]. One correction method reduced step errors to
"±5 nm or less" (snippet) [S59]. For transparent films, Bruker's note says a thin-film mode is needed below
about 2 µm (snippet) [S51]. Model-based coherence scanning below the coherence length needs the film index:
"1% error in refractive index" gives about 1% thickness error (snippet) [S58]. Instrument repeatability (0.06-0.08 nm)
is therefore far better than the accuracy these errors allow. An optical profiler needs both an etched or
masked step and a correction model with the same n,k problem as ellipsometry, so it is not a good primary
method here.

## B. Notes per instrument and topic

### B1. Benchtop and mapping spectroscopic ellipsometers

**J.A. Woollam alpha 2.0** [S1, S2, S3]. 400-1000 nm, "Simultaneous collection of 190 wavelengths"; AOI
"65°, 70°, 75° or 90° (straight-through)", set by hand; "5-10 sec." per spectrum (typical); samples "up to 200-mm
diameter and 16-mm thick"; beam "Focused: < 1 mm"; "Automated sample alignment" (2023 brochure); CompleteEASE;
USB. Precision is given only as "very stable, sub-angstrom precision" for dynamic native-oxide measurements. No
mapping stage. Price: "Affordable", quote only. For robot loading, the stage is horizontal and open and the
alignment is automatic, so carrier thickness need not be exact. Check the gripper path against the arms in CAD.

**J.A. Woollam M-2000** [S5, S6]. Spectral ranges from 370-1000 nm (V, 390 wavelengths) to 193-1690 nm (DI, 690
wavelengths). Acquisition "0.05 seconds, minimum", "2-5 seconds, typical" (product page) or "between 1 and 5
seconds" (2015 spec sheet). Beam "2mm to 5mm"; focusing optics 120 µm (X), 220 µm (V), 300 µm (U, D); "25µm x
60µm" on the focused base; camera FOV 2.1 x 1.6 mm, 77 mm working distance. Repeatability: "Thirty repeated
measurements of SiO2 (2nm)/Si at 65° angle and ten second averaging ... δthickness = 0.002nm" (1σ), and
δΨ = δΔ = 0.015° (1σ, empty beam). Bases: fixed 65°, automated 45-90° (horizontal) or 20-90° (vertical);
automated z-height on the horizontal bases; "Fully automated sample alignment (tip/tilt and z-height adjustment)"
option. Automated XY 100 x 100 to 450 x 450 mm (minimum step 2.5 µm). In situ: "Modular source and receiver can
be attached to chamber"; listed processes include e-beam evaporators, sputter, ALD. No public price.

**J.A. Woollam theta-SE** [S4]. 400-1000 nm, 190 wavelengths, "65° fixed for all measurements", spot "Nominal:
250 x 600 μm on sample", "0.61 sec. [Fastest]", "1-2 sec. [Typical]", "patented Dual-Theta rotation stage
enables full, 300 mm mapping", "integrated vacuum pump" to hold the sample, "fast camera alignment uses machine
vision and image recognition", "one RJ-45 network connection and one USB connection", "push-button operation".
For a 0.5-3 nm wedge over 20 mm (0.125 nm/mm), a 0.6 mm spot averages over about 0.075 nm (my calc). A 20-point
line takes about 20-40 s. No public price.

**J.A. Woollam RC2** [S7, S8a]. Dual rotating compensator, full Mueller matrix, 193-2500 nm by model. "Complete
acquisition cycle for SE or full MM data is 0.3 seconds", typically averaged 2-10 s. Precision: "Thirty
consecutive (static) ten second measurements of nominally 25nm SiO2/Si: Standard deviation in thickness <
0.005nm" (2018 spec sheet). Brochure: "Thickness repeatability for a thin oxide film is < 0.005 nm". Standard
beam 3-4 mm; focusing 120-300 µm; "25 by 60 microns" on the focused base; automated XY to 300 x 300 mm;
"Fully automated sample alignment (tip/tilt and z-height adjustment)". More than this project needs: Mueller
matrix data do not help a 1 nm isotropic film much.

**CompleteEASE (Woollam software)** [S9]: "CompleteEASE also features an API to enable custom communication and
real-time feedback control"; recipes "to collect data, automate mapping and analyze your samples". The API's
protocol is not public: ask Woollam for the API document before choosing (draft only, see Gaps).

**Film Sense** (Gen 4: FS-4, FS-8; earlier FS-1, FS-1EX, FS-1UV) [S10-S20].
- FS-4: "4 wavelengths, 450 – 660 nm"; "precision down to 0.0004 nm" for single transparent layers;
  replaces the FS-1. FS-8: "8 wavelengths, 370 – 950 nm" (370, 450, 525, 595, 660, 735, 850, 950 nm per a
  facility listing [S18]). The 370 nm wavelength helps with films "< 10 nm". Gen 4: "4x more intensity",
  precision better by "2x for ex situ, 4x for in situ" than the original FS-1 [S11]. The FS-1EX adds "two
  additional IR wavelengths" for metallic films (TiN, Pt, Ru) [S10, S17].
- Ex situ base: "Beam size on sample: 4 x 9 mm"; focused option "0.8 x 1.9 mm or 0.25 x 0.55 mm"; "65° Angle of
  Incidence"; samples "up to 200 mm dia. and 20 mm in thickness"; "Manual sample loading and height adjustment";
  "Sample tilt with +/-2° range"; footprint "180 x 400 mm", "5 kg"; about 1 s per measurement [S10, S11].
- Published accuracy and precision table [S15] (maker's "typical" values; the page does not define the terms):
  2 nm native oxide on Si, accuracy 0.013 nm, precision 0.00026 nm; 6 nm TiO2 on Si, 0.002 nm and 0.00030 nm;
  10 nm TiN on Si (metal, Drude-Lorentz), 0.042 nm and 0.00047 nm; 70 nm PEALD Al2O3 on Si, 0.042 nm and
  0.001 nm. Limits stated by the maker: "a minimum film thickness (typically 10 nm) is required to obtain
  accurate index of refraction measurements"; "for metallic films, the upper limit is typically 50 nm";
  fitting both thickness and index below 10 nm "is pushing the data analysis limits". Methods for n,k it
  offers: "multi-sample analysis", "combined ellipsometry + transmission", liquid-cell immersion, dispersion
  models.
- Mapping [S13, S18]: FS-RT300, "R (linear) 150 mm" (12 µm resolution), "Theta (rotation) 360°" (0.05°),
  "Motorized Z-stage for sample auto alignment", "Typical time for wafer map: 2.5 minutes" for 49 points on
  300 mm (about 3 s per point including motion, my division). FS-XY150 named, no specs found.
- Software [S14, S12]: browser UI over Ethernet, no install; "Film Sense Application Programming Interface
  (FS-API)" over TCP/IP sockets with messages "exchanged in a simple binary format"; "FS-API interface for
  external software control (LabVIEW™ compatible)". This is the most clearly documented automation interface
  of all the instruments here.
- Price: not published. The maker positions it at "the price point of single wavelength ellipsometer and
  spectroscopic reflectometer systems" (snippet, SelectScience) [S19]. Lead time: "All Instruments In Stock,
  Ready to Ship!" [S11, S12].

**HORIBA Auto SE** [S22] (French page). "Plage spectrale : 440-1000 nm"; goniometer "fixé à 70°", 66° and 61.5°
possible; "Microspot jusqu'à 25 x 60 µm", spots chosen automatically from 500 x 500 µm down; "Temps de mesure :
<2 s, généralement 5 s"; "Répétabilité : NIST 15 nm ± 0,2 Å"; automatic XYZ stage, vacuum chucks, 40 mm Z
clearance; CCD camera "Champ de vision : 1,33 x 1 mm". No public price or API.

**HORIBA UVISEL Plus** [S23]. Phase-modulated; "de 190 à 885 nm", "Jusqu'à 2100 nm avec l'option NIR";
automated goniometer 45-90° in 0.01° steps; "Taille de spot : 0,05 – 0,1 – 1 mm (pinhole)"; "50 ms/point";
repeatability on NIST 1000 Å SiO2/Si "d ± 0,1 %"; Ψ and Δ "±0,01°" in air; automated XY "200x200mm ou 300x300
mm"; in situ mounting on "brides CF35 ou KF40". The automated configuration lists only 4 mm of manual height
adjustment, so a robot would need carriers of consistent height.

**Semilab SE-2000** [S24, S25, S26]. "245 nm–1,700 nm"; "automatic goniometer ... (20-90 degrees)" (news) or
12.5-90° (SOP); "large-area (300 mm) automatic stage with mapping capabilities" with autofocus; "spot size of
500 um"; microspot optics (about 0.365 x 0.47 mm at 75° per an SE-1000 listing; 60 µm ultra-microspot per a 2014
deck, both snippets); integration time "168ms-5000ms". Loading: "ManualLoad" moves the stage out from under the
microspot optics, then load "at center of stage platform". No precision number, price or API found.

**Sentech SENpro and SE 400adv** [S27-S30]. The maker pages give almost no numbers: SE 400adv "Sub-Angstrom
precision in thickness, and per mille accuracy in refractive index"; laser ellipsometers detect changes "smaller
than 0.1 nm"; "Measurements take only seconds"; SpectraRay/4 software. A reseller claims "accuracy of 0.1 Å"
(snippet) [S29]. A facility lists SENpro at "1nm to 5000 nm" (snippet) [S30]. No spot size, price or API.

**Gaertner laser ellipsometers** [S31-S36]. The L116S300 page now returns 404, and L117 is not on the site; the
current lineup is LSE (Stokes, no moving parts), Waferskan, Microspot, Multiwave. LSE-USB: "6328Å HeNe Gas
Laser", "70°", "1mm beam diameter", small spot "0.25 x 0.75 mm", thickness "Sub-Angstrom over most of the
measurement range", "Practically instantaneous", hand table "with tilt and table height adjustment", "Contact
for pricing". Waferskan: "1 mm beam diameter (1x3 mm on wafer at 70°", microspot "15 x 45 micron", "150mm linear
and 360° rotary motion", "One second per point including stage travel", "up to 1000 measurement points", vacuum
hold, no autofocus. Single wavelength means Fe n,k must be fixed from calibration samples and the Al2O3
measured before Fe goes on. Calibration standards: $1,495 new, $995 re-certification (maker home page). Used
L116A listed at US $3,750 (eBay.de, snippet) [S36].

### B2. Imaging ellipsometry (Park Systems / Accurion nanofilm_ep4)

[S37, S38, S39] Lateral ellipsometric resolution by objective (defined at 400 nm): 2x, 10 µm, FOV "2 mm × 2 mm";
5x, 4 µm, 800 µm; 10x, 2 µm, 400 µm; 20x, 1 µm, 200 µm; 50x, 1 µm, 70 µm ("approx. 20 × 20mm" samples
only). Spectral range up to 190-2750 nm by light source; motorized goniometer 38-90°; Z-lift "10 cm travel range,
1 µm repeatability"; alignment sensor (tilt detection 0.001°); focus scans "2 – 5 sec". Mapping of mm-scale areas
is by stitching ("From micro to macro: Stitching of Delta and Psi"); the brochure shows a 5 mm-scale example but
no stage travel. The older EP3 (Cornell sheet, 2013) had "Motorized XYZ stage: travel range 90 mm (X/Y)",
"Delta/Psi precision 0.002 deg", thickness relative error 0.001 nm and absolute accuracy < 0.1 nm on SiO2/Si,
and a macro language "EP³script". Thickness sensitivity on the EP4 flyer: "Thickness differences of only 0.2
nm on different positions on your pattern can easily be detected" (SAM example). Price: not published. For a
wedge that varies over millimeters, micrometer lateral resolution adds nothing a 0.25 mm mapping spot cannot
give, and the throughput is lower; imaging ellipsometry is not needed for this project unless sub-millimeter
structure (dewetted islands, mask-edge shadows) becomes a science question.

### B3. In situ ellipsometry on the deposition chamber

- **Woollam iSE** [S8]: "Typical Port Angle: 60°-75°" from the sample normal; "Port Size: 1.33” or 2.75”"; beam
  about 3 mm; "0.3 sec. [Fastest]", "1-2 sec. [Typical]"; included: source and receiver, control box, tilt-stage
  mounts, calibration base, "2.75” Optical Viewports". The maker says "Data accuracy is not affected by coated
  windows". Examples: "ALD film growth" over the first 25 cycles; optical constants and growth rate of Ta and
  a-Si films. **M-2000 in situ** [S5, S6]: same idea with a wider spectrum, built-in four-quadrant alignment
  detector for chamber mounting.
- **Film Sense in situ** [S12, S16, S17]: CF 2.75" or 1.33" adapters ("windows not included"); Auto-Align "≈ 10
  seconds" with ±4.5° tilt; Fast Mode "3.2 ms for 1 selected wavelength"; "Study fast dynamic processes with
  sub-Å thickness precision"; FS-API for synchronization. Installations: FS-1 on an AJA sputter chamber,
  FS-1/FS-1EX/FS-8 on a Kurt J. Lesker ALD150LX (Al2O3, TiO2, HfO2, TiN; IR wavelengths for TiN, Pt, Ru), FS-1 on
  OkyayTech thermal and plasma ALD reactors (UConn). The Lesker case protects "the analytical port windows" from
  deposition with a precursor-focusing design.
- **HORIBA UVISEL Plus in situ** [S23]: "brides CF35 ou KF40"; switches between in situ and ex situ.
- **ALD Al2O3 precedent** [S69]: Langereis et al. 2009 review: "The growth rate per cycle and the ALD saturation
  curves can be determined directly" by "monitoring the film thickness as a function of the number of cycles";
  covers Al2O3, HfO2, TiO2, Ta2O5, TiN, TaNx; for metallic films "electrical properties can be calculated from the
  Drude absorption". No per-cycle precision in the abstract.
- **Metal growth precedent** [S68]: Colin et al. 2020 review of sputtered ultrathin metals: in situ SE at "an
  angle of incidence of \~70°", every \~2 s at 67 photon energies from 1.6 to 3.2 eV, through "transparent
  viewports"; discontinuous Ag modeled with a Lorentz oscillator, continuous films with Drude. For Fe/Si and
  Mo/Si "the metal layer crystallizes into its equilibrium bcc structure at a critical thickness of \~2 nm" (seen
  in stress and resistivity); Ag percolates at 5.9 nm and is continuous at 12.4 nm on SiO2. SE "accuracy of the
  Drude model close to the onset of conductivity is limited". So 0.5-3 nm Fe is in the regime where its
  optical constants change with thickness.
- **Port requirements for this project's evaporator (my synthesis):** two viewports aimed at the coupon at
  60-75° from its normal, mirror-symmetric, with clear line of sight past the shadow mask and shutter; 2.75" CF is
  the common size; shield or shutter the windows from metal vapor (a metal-coated window cuts intensity, though
  the maker says accuracy holds); calibrate window effects with a reference sample in place (window strain
  birefringence offsets Δ; general knowledge, no source fetched today). In situ SE measures one spot, so it
  gives the rate at one point of a wedge; the at-line map gives the gradient. Measuring the Fe before venting
  avoids the oxidation ambiguity of Section A3.
- Precision during deposition: makers give only "sub-angstrom" or "sub-Å". No public price for any in situ
  system.

### B4. Ellipsometry of ultrathin absorbing films (application notes and papers)

- **Hilfiker et al. 2008**, "Survey of methods to characterize thin absorbing films with Spectroscopic
  Ellipsometry", Thin Solid Films 516(22), 7979-7989, **DOI 10.1016/j.tsf.2008.04.060** [S61]. Abstract: "it is
  difficult to insure unique results for thin absorbing films, such as metals"; methods: "multiple sample
  analysis, interference enhancement, optical constant parameterization", plus simultaneous SE and intensity
  measurements; tested on "a series of Chromium thin films prepared with multiple thicknesses and multiple
  substrate types". Follow-up comparison: Barton and Urban 2017, Thin Solid Films 644, 182-189, DOI
  10.1016/j.tsf.2017.06.060 [S62] (metadata only).
- **BYU's own precedent (Davis group).** AVS 66 (2019), session EL+AS+EM+TF-WeM5, "Optical Constants and Thickness
  of Ultrathin Thermally Evaporated Iron Films" (BYU; R.R. Vanfleet, M.R. Linford, R.C. Davis among the authors)
  [S65]: 2-6 nm Fe catalyst films for CNT growth; standard SE is "inadequate" because optical constants and
  thickness "are not easily separated"; multi-sample analysis of several thicknesses plus a SiO2 underlayer for
  "contrast enhancement". APS Four Corners 2025, session K06.8, "Metrology of Iron Thin Films for CNT growth via
  Ellipsometry" (BYU, R.C. Davis group) [S66, page blocked 403, snippet]: Fe films 2-10 nm "annealed at 300C until
  full oxidation", verified by XPS, to improve SE thickness modeling. Ask Rob for the results; they may be
  unpublished, so do not commit them.
- **Oxidation of ultrathin Fe in air:** Nečas et al. 2009, "Optical Characterization of Ultra-Thin Iron and Iron
  Oxide Films", e-J. Surf. Sci. Nanotechnol. 7, 486-490, DOI 10.1380/ejssnt.2009.486 [S67]: 57Fe films on Si
  oxidized in laboratory air, SE plus spectrophotometry against X-ray reflectometry, "relatively good agreement"
  (numbers in the full text, not read). A snippet notes tabulated Fe constants for few-nm films disagree, often
  blamed on oxidation [S76]. A Woollam-type patent (snippet) says ex situ measurement below about 10 nm is hard
  because of discontinuity and "rapid oxidization upon exposure to air" [S75].
- **Practical recipes:** UCSB wiki [S63]: thermal-oxide witness (about 500-1000 nm), measure the oxide first, then
  fit only a B-spline metal layer thickness for 5-30 nm metal ("reflectivity enhancement"). UPenn page [S64]:
  treat metal as opaque only above "(>50-100nm)"; for thinner films use SE + transmission ("Not for absorbing
  substrates"), interference enhancement ("Great method for absorbing substrates"), or multi-sample analysis.
  Film Sense [S15]: the four n,k methods listed in B1.
- **How people handle it, in short:** (1) fix n,k from a calibration set measured once (multi-sample, with thick
  SiO2 underlayers), then fit thickness only; (2) measure in situ before air exposure; (3) or oxidize fully on
  purpose and model the oxide (the 2025 BYU approach); (4) check against X-ray reflectivity or XPS on a subset.
  Section A3 shows why (1) without (2) or (3) can be off by 25-65%.

### B5. Spectroscopic reflectometry (Filmetrics, now KLA)

- **F20 family** [S40, S41, S42]: 2007 sheet: F20-UV "30 Å to 20 µm" thickness only, "500 Å to 5 µm" with n,k,
  220-850 nm; F20 "150 Å to 50 µm", 400-1000 nm; accuracy "The greater of 0.4% or 10 Å"; precision 1 Å (F20-UV and F20) and 2 Å (F20-NIR), defined as "Standard deviation of 100 thickness readings of 500 nm SiO2 film on silicon substrate",
  averaged over twenty days; stability 0.7 Å (2σ); "Spot Size Adjustable 500 µm to 1 cm"; samples "From 1 mm to
  300 mm diameter and up". Current KLA datasheet (blocked; snippet): standard F20 "15nm-70µm", spot "1.5mm,
  Optional Down to 20µm". At 10 nm Al2O3 the stated accuracy (10 Å) is 10%; 1 nm Fe is below every F20's range.
  The 1998 Filmetrics note [S41] states the general limit: "the minimum single-film thickness that can be measured
  using spectral reflectance is in the 10 Å to 300 Å range", rising to 500-2000 Å if n,k are also wanted.
- **F40-UV** [S45]: microscope-mounted, "down to 4 nm", spots 10, 33, 100 µm, wafers to 200 mm.
- **F54 mapping** [S44, S47, S43]: 380-1050 nm, "\~20 nm — \~40 μm"; spot "250 μm @5x, 17 μm @ 15x"; motorized
  r-theta with vacuum, 200 mm samples (EPFL unit); 5 points in 5 s, 56 points in 29 s; accuracy "2 nm or 0.2%",
  precision 0.2 nm, stability 0.05 nm; load position at (0, 100) mm. UVX variant "4 nm" minimum (snippet). KLA
  pages (blocked) mention mapping "up to 450mm" (snippet).
- **Prices:** "F20 systems start at less than $12,000" (Filmetrics note, © 1998) [S41], firm but 28 years old.
  Used: F20-UV listed at $6,500 (eBay), F20-XT with accessories at $13,999.99 (PicClick) (snippets) [S46]. KLA's
  current pages were blocked. No current list price found.
- **Robot loading:** F20 has an open stage under a fixed fiber head (easy). F54 has a vacuum r-theta stage with a
  load position (easy if the carrier sits flat on the vacuum holes).
- **Verdict for this project:** fine for 10-30 nm Al2O3 with the UV model; not for 0.5-3 nm Fe, except
  indirectly with thick-oxide witnesses (Section A2) and fixed n,k.

### B6. White-light interferometry and optical profilometry

- **Zygo NewView 9000** [S48] (spec sheet SS-0120 08/22): surface topography repeatability 0.08 nm (SmartPSI, 1 s,
  full FOV, 3x3 median); RMS repeatability 0.008 nm, which the footnote says is "sometimes referred to informally as
  'vertical resolution'"; step height repeatability 0.1% (1σ, "verified using 1.8 µm and 24 µm" standards) and
  accuracy 0.3%; lateral resolution 0.34 µm (100x); motorized XY 150 mm, tilt ±3°; max sample height 89 mm.
- **Zygo Nexview NX2** [S49] (SS-0121 08/22): 0.06 nm; RMS 0.005 nm; step 0.1% / 0.3%; motorized XY 200 mm or 200 x
  325 mm, tilt ±4°.
- **Bruker ContourX-100/-500** [S50, S51]: pages blocked (bot check). Snippets: ContourX-100 manual stage,
  ContourX-500 "encoded XY stage, auto tip/tilt optical head"; both 150 mm stage, 100 mm sample height; price
  "available upon quote".
- **KLA Profilm3D** [S52, S53]: "entry price of only $25,000" (press release, 16 Feb 2016); RMS repeatability "WLI
  1.0 nm, PSI 0.1 nm"; XY stage 100 x 100 mm; scan 12 µm/s.
- **Keyence VK-X1100** [S54]: 404 nm laser confocal; height display resolution 0.5 nm but repeatability σ 12 nm
  at 50x and 40 nm at 20x; discontinued (VK-X4100 replaces it). Not usable for nm steps.
- **Documented systematic errors:** phase change on reflection across dissimilar materials (Doi et al. 1997,
  Appl. Opt. 36, 7157, DOI 10.1364/AO.36.007157 [S55]; Harasaki et al. 2001, "Offset of coherent envelope
  position due to phase change on reflection", Appl. Opt. 40, 2102, DOI 10.1364/AO.40.002102 [S56]); fringe-order
  (2 pi) errors (Gao et al. 2008, Meas. Sci. Technol. 19, 015303, DOI 10.1088/0957-0233/19/1/015303 [S57]); a US
  patent title, "Method for rapid, accurate measurement of step heights between dissimilar materials" (US5173746,
  snippet only). Transparent films under about 1-2 µm: the top-surface and interface fringe envelopes merge, so
  a model-based thin-film mode is needed (Bruker AN-583, snippet [S51]; arXiv 2503.06088, snippet [S58]). My
  numbers for this stack are in Section A4. Steps also need a mask edge or etch, which the shadow masks give, but
  the edge is a shadow taper, not a sharp step.

### B7. Laser interferometry and in-situ optical monitors

- **Intellemetrics IL570** [S60]: "Transmission / Front Face Reflection / Back Face Reflection"; "Direct Monitoring
  on the End Product" or "In-Direct Monitoring on a Witness Piece", test-glass changers; "Monitoring from outside
  the chamber via vacuum windows" or with in-vacuum fibers; e-beam evaporation and sputtering. Built for optical
  filter stacks; no metal-film specs or prices. Its etch-monitoring notes say metals "are not transparent until
  very thin" and, for Ti at 670 nm, "the large drop in signal occurs over an etch depth of less than 30nm",
  which matches the useful range of a transmission monitor for Fe (0-30 nm).
- **Inficon and others** (Leybold OMS, Bühler, k-Space): not checked (search budget used up).
- **Home-built:** a laser (633-670 nm), a beamsplitter with a reference photodiode, the glass witness behind a
  shutter, and a signal photodiode through two viewports on opposite sides (or one viewport plus a mirror).
  Sensitivity from Section A1: -12.9% for 1 nm metallic Fe, about -1.3% per 0.1 nm. Calibration and the change
  of ultrathin-Fe optical constants with thickness (B3, Colin et al.) limit accuracy, not noise. Witnesses
  accumulate Fe and need changing; the reading must be taken before air exposure. Part prices not collected
  (Thorlabs pages return empty content to a plain fetch; DigiKey not tried).
- **Precedents:** in situ SE of ultrathin sputtered metals (Colin et al. 2020 [S68]); Ta and a-Si growth rate by
  iSE [S8]; Film Sense on sputter and ALD tools [S12, S17]. A 2010 SPIE paper on in situ electrical and optical
  monitoring of sputtered Al percolation was seen only as a snippet (DOI not verified).

## C. Recommendation for the robot cell (at-line) and the evaporator (in situ)

1. **At-line, robot-loaded:** Film Sense FS-8 (ex situ base, 0.25 x 0.55 mm focused option) on a motorized
   mapping stage, controlled over FS-API. Why: about 1 s per point (a 20-point line across a 20 mm wedge in
   under a minute with motion); documented TCP/IP API and a browser UI; small (180 x 400 mm, 5 kg); stated as in
   stock; maker-published accuracy and precision on 2 nm oxide and 10 nm TiN; 370 nm wavelength for films
   under 10 nm; the same heads mount on 2.75" CF ports for in situ use. Caveats: 8 wavelengths rather than a
   full spectrum; the ex situ base has manual height (use carriers of controlled thickness, or the mapping
   stage's motorized Z); price unknown; whether a focused probe fits on the mapping stage and how a quartz carrier
   sits on its chuck are unconfirmed. Orient the coupon so the short axis of the spot lies along the gradient.
2. **Spectroscopic alternative:** Woollam theta-SE for full maps (vacuum chuck, machine-vision alignment, Ethernet)
   or alpha 2.0 for single points with automated alignment; both run CompleteEASE, whose API exists but is not
   public. Request the API document and a quote before deciding (drafts only, for Sterling to send).
3. **In situ on the evaporator:** a Film Sense in situ head with Auto-Align, or a Woollam iSE, on two 2.75" CF
   ports at 60-75°, measuring Fe before venting. A laser transmission monitor on a glass witness is a cheap
   rate check next to it.
4. **Accuracy plan, whatever is bought:** a one-time calibration set (several Fe thicknesses on Si with about
   100-300 nm thermal SiO2 under the Al2O3, the BYU 2019 approach), cross-checked by X-ray reflectivity or XPS
   (other agents' scope), and a fixed oxidation protocol (measure in situ, or fully oxidize as in the BYU 2025
   work) so the at-line model knows what it is looking at.
5. **Not recommended as primary:** optical profilers and laser confocal (Section A4), imaging ellipsometry (no
   need for µm resolution; slow over 20 mm), reflectometers for the Fe layer (below their range).

## D. Gaps and blocked pages

- **Prices:** no public new price for any ellipsometer (Woollam, Film Sense, HORIBA, Semilab, Sentech, Gaertner),
  the EP4, Zygo, Bruker or Keyence. Firm numbers: Profilm3D $25,000 (2016), F20 under $12,000 (1998), Gaertner
  SiO2 standards $1,495. University purchase records, GSA listings and award notices were not searched (budget
  used up). The 2017 SAM.gov notices for a NIST in situ Woollam system and an M-2000 upgrade showed no price
  in snippets; the fetch failed ("socket hang up") [S77].
- **Lead times:** only Film Sense publishes one ("In Stock").
- **APIs:** CompleteEASE API protocol, HORIBA, Semilab, Sentech, Filmetrics and Zygo automation interfaces not
  documented publicly.
- **Blocked (needs the lab Pi):** KLA datasheet https://kla.com/wp-content/uploads/Filmetrics_Datasheet_-_F20_Q8n.pdf
  (KLA IT security block) and https://www.kla.com/products/instruments/thin-film-reflectometers (empty); Bruker
  https://www.bruker.com/en/products-and-solutions/test-and-measurement/3d-optical-profilers/contourx-100.html and
  the AN-583 page (bot check); University at Buffalo FS-1 page (403); APS 2025 abstract
  https://meetings-archive.aps.org/4cs/2025/k06/8 (403); Film Sense catalog page on environmental-expert.com (403).
  Fetch failures: UNM CHTM news (connection refused), samdaily.us (socket hang up), Thorlabs product pages (no
  content without JavaScript), Semilab product page (parse error), Gaertner L116S300 page (404).
- **Physics:** no published precision or accuracy for 1-3 nm Fe by any optical method was found; my Section A
  numbers use bulk optical constants and one wavelength. The BYU 2019 and 2025 results are the closest precedent.
- **Not checked:** Woollam window-effect calibration details and numbers; Film Sense FS-XY150 and FS-8 performance
  white paper; Sentech and Semilab numeric specs; Inficon, Leybold, Bühler and k-Space optical monitors; window
  birefringence figures.

## Appendix 1. Thin-film calculation (pure Python, run 2026-12-12)

Characteristic-matrix method with N = n - ik (Macleod convention), s and p polarization, 632.8 nm. Results
are in Section A. Core:

```python
import cmath, math
lam = 632.8
N_Fe = complex(2.89, -3.07)      # Johnson & Christy 1974 [S70]
N_Fe3O4 = complex(2.358, -0.148) # Querry 1985 [S71]
N_Si = complex(3.879, -0.0164)   # Green 2008 [S72]
N_SiO2 = complex(1.457, 0)       # Malitson 1965 [S78]
N_Al2O3 = complex(1.677, 0)      # Boidin 2016 [S73]
N_air = complex(1.0, 0)

def matmul(A, B):
    return [[A[0][0]*B[0][0]+A[0][1]*B[1][0], A[0][0]*B[0][1]+A[0][1]*B[1][1]],
            [A[1][0]*B[0][0]+A[1][1]*B[1][0], A[1][0]*B[0][1]+A[1][1]*B[1][1]]]

def rt(layers, N0, Ns, aoi_deg, pol):
    """layers from the ambient side: list of (N, d_nm). Returns r, t, R, T."""
    s0 = N0*math.sin(math.radians(aoi_deg))
    cos_t = lambda N: cmath.sqrt(1 - (s0/N)**2)
    eta = lambda N: N*cos_t(N) if pol == 's' else N/cos_t(N)
    M = [[1, 0], [0, 1]]
    for N, d in layers:
        delta = 2*math.pi*N*d*cos_t(N)/lam
        e = eta(N)
        M = matmul(M, [[cmath.cos(delta), 1j*cmath.sin(delta)/e], [1j*e*cmath.sin(delta), cmath.cos(delta)]])
    e0, es = eta(N0), eta(Ns)
    B = M[0][0] + M[0][1]*es
    C = M[1][0] + M[1][1]*es
    r = (e0*B - C)/(e0*B + C)
    t = 2*e0/(e0*B + C)
    return r, t, abs(r)**2, (es.real/e0.real)*abs(t)**2

def psi_delta(layers, Ns, aoi=70.0):
    rho = rt(layers, N_air, Ns, aoi, 'p')[0] / rt(layers, N_air, Ns, aoi, 's')[0]
    return math.degrees(math.atan(abs(rho))), math.degrees(cmath.phase(rho))

# A1: T of 1 nm Fe on fused silica vs bare -> -12.94 %
T0 = rt([], N_air, N_SiO2, 0, 's')[3]; T1 = rt([(N_Fe, 1.0)], N_air, N_SiO2, 0, 's')[3]
# A3: psi_delta([(N_Fe, 1.0), (N_Al2O3, 10)], N_Si) minus psi_delta([(N_Al2O3, 10)], N_Si)
# A4: apparent step = (phase(coated, top) - phase(bare with an air layer of the same d)) * lam / (4 pi)
```

The fit illustrations in A3 (thickness fitted with bulk Fe constants to simulated data for modified or oxidized
films; grid search over n, k from 0.5 to 6.5 in 0.05 steps at fixed d) use the same functions.

## Sources (all read 2026-12-12)

- S1. J.A. Woollam, alpha 2.0 product page. https://www.jawoollam.com/products/alpha-2-ellipsometer (maker page)
- S2. J.A. Woollam, alpha 2.0 brochure (2023), hosted by the European distributor.
  https://qd-europe.com/fileadmin/Mediapool/products/Woollam/pdf/alpha2_0_brochure_2023.pdf (maker brochure)
- S3. Quantum Design Europe, alpha 2.0 page. https://qd-europe.com/de/en/product/economic-high-precision-table-top-ellipsometer-alpha-se (distributor page)
- S4. J.A. Woollam, theta-SE product page. https://www.jawoollam.com/products/theta-se-ellipsometer (maker page)
- S5. J.A. Woollam, M-2000 product page. https://www.jawoollam.com/products/m-2000-ellipsometer (maker page)
- S6. J.A. Woollam, M-2000 specification sheet (2015), hosted by Boise State.
  https://www.boisestate.edu/coen-imfl/wp-content/uploads/sites/690/2023/12/M-2000_Spec_Sheet_2015.pdf (maker spec sheet)
- S7. J.A. Woollam, RC2 brochure (2018), hosted by the European distributor.
  https://qd-europe.com/fileadmin/Mediapool/products/Woollam/pdf/RC2_Brochure_2018.pdf (maker brochure)
- S8. J.A. Woollam, iSE product page. https://www.jawoollam.com/products/ise-ellipsometer (maker page)
- S8a. J.A. Woollam, RC2 specification sheet (2018), hosted by Northern Arizona University.
  https://nano.nau.edu/Manuals_and_Specs/Ellipsometer_Specs.pdf (maker spec sheet)
- S9. J.A. Woollam, CompleteEASE software page. https://www.jawoollam.com/ellipsometry-software/completeease (maker page)
- S10. Film Sense, home page (products, testimonials). https://www.film-sense.com/ (maker page)
- S11. Film Sense, ex situ multi-wavelength ellipsometer page. https://film-sense.com/film-sense-multi-wavelength-ellipsometer/ (maker spec page)
- S12. Film Sense, in situ monitoring system page. https://film-sense.com/film-sense-in-situ-monitoring-system/ (maker spec page)
- S13. Film Sense, automated mapping systems page. https://film-sense.com/film-sense-automated-mapping-systems/ (maker spec page)
- S14. Film Sense, software page (FS-API). https://film-sense.com/software/ (maker page)
- S15. Film Sense, applications page (accuracy and precision table, capabilities). https://film-sense.com/film-sense-applications/ (maker app data)
- S16. Film Sense, UConn in situ ALD case study. https://film-sense.com/in-situ-ellipsometry-ald/ (maker case study)
- S17. Film Sense, Kurt J. Lesker ALD150LX case study. https://film-sense.com/kurt-j-lesker-ald150lx/ (maker case study)
- S18. Duke SMIF, Film Sense FS-8 / FS-RT300 listing. https://smif.pratt.duke.edu/capabilities/56228 (university facility page)
- S19. SelectScience, FS-1 listing (price positioning). https://www.selectscience.net/product/fs-1-multi-wavelength-ellipsometer (search snippet)
- S20. Omniscan, Film Sense distributor page. https://omniscan.co.uk/products/film-sense (distributor page; no prices)
- S21. HORIBA, spectroscopic ellipsometry overview. https://www.horiba.com/fra/scientific/products/spectroscopic-ellipsometry/ (maker page)
- S22. HORIBA, Auto SE page (French). https://www.horiba.com/fra/scientific/products/detail/action/show/Product/auto-se-1432/ (maker page)
- S23. HORIBA, UVISEL Plus page (French). https://www.horiba.com/fra/scientific/products/detail/action/show/Product/uvisel-plus-1382/ (maker page)
- S24. MIT News, "Semilab SE-2000 spectroscopic ellipsometer at MIT.nano", 25 Sep 2020.
  https://news.mit.edu/2020/semilab-se-2000-spectroscopic-ellipsometer-mitnano-0925 (university news)
- S25. MIT.nano, Semilab SE-2000 SOP. https://web.mit.edu/mitnano-sops/www/sops/ellipsometer-semilab-se2000-sop.pdf (university SOP)
- S26. Semilab microspot figures: UW-Madison SE-1000 listing https://wcnt.wisc.edu/soft-materials-characterization-lab/ellipsometer-semilab-se1000/
  and a 2014 SE-2000 slide deck https://www.slideshare.net/NorSyazreenaAbuTalib/public-se-2000presentation20140120-61356796 (search snippets)
- S27. SENTECH, laser ellipsometry page. https://sentech.com/thin-film-metrology/laser-ellipsometry/ (maker page)
- S28. SENTECH, spectroscopic ellipsometry page. https://sentech.com/thin-film-metrology/spectroscopic-ellipsometry/ (maker page)
- S29. Reseller listing, SE 400adv. https://parts.ttech.vn/laser-ellipsometer-se-400adv-sentech-p127086.aspx (search snippet)
- S30. University of Vienna, SENpro listing. https://nanozentrum.univie.ac.at/en/equipment/sentech-spectroscopic-ellipsometer-senpro (search snippet)
- S31. Gaertner Scientific, home page (models; calibration standard prices). https://gaertnerscientific.squarespace.com (maker page)
- S32. Gaertner Scientific, LSE-USB. https://gaertnerscientific.squarespace.com/lse-usb (maker spec page)
- S33. Gaertner Scientific, Waferskan LSE-WS. https://gaertnerscientific.squarespace.com/lse-ws (maker spec page)
- S34. Gaertner Scientific, Microspot LSE-MS. https://gaertnerscientific.squarespace.com/lse-ms (maker spec page)
- S35. Gaertner Scientific, L116S300 page. https://gaertnerscientific.squarespace.com/l116s300 (404 on fetch; snippet only)
- S36. eBay.de, used Gaertner L116A, US $3,750. https://www.ebay.de/itm/202973128131 (search snippet; used price)
- S37. Park Systems, Accurion EP4 brochure (2023). https://parksystems.com/content/dam/parksystems/product/ellipsometers/ep4/AccurionEP4_20230228E16A4_brochure.pdf (maker brochure)
- S38. Accurion, nanofilm_ep4 flyer, hosted by IFSC-USP. https://www.ifsc.usp.br/multiusuarios/wp-content/uploads/2024/09/ep4_product_flyer.pdf (maker flyer)
- S39. Accurion, Nanofilm EP3 technical specifications (2013), hosted by Cornell CNF.
  https://www.cnfusers.cornell.edu/sites/default/files/Equipment-Resources/EP3%20Technical%20Specs.pdf (maker spec sheet)
- S40. Filmetrics, F20 application sheet (© 2007, Rev. 01.07), hosted by U. Arizona.
  https://nfc.arizona.edu/sites/default/files/2022-02/f20_application_sheet.pdf (maker spec sheet)
- S41. Filmetrics, thin-film measurement tech note (© 1998, Rev. 01.00), hosted by Oregon State.
  https://sites.science.oregonstate.edu/~tatej/TateLabWiki/lib/exe/fetch.php?media=opticalspectrometers%3Afilmetrix_ref_technote.pdf (maker brochure)
- S42. KLA, Filmetrics F20 datasheet. https://kla.com/wp-content/uploads/Filmetrics_Datasheet_-_F20_Q8n.pdf (blocked: needs the lab Pi; numbers from search snippet)
- S43. KLA, thin-film reflectometers page. https://www.kla.com/products/instruments/thin-film-reflectometers (blocked: needs the lab Pi; search snippet)
- S44. EPFL CMI, Filmetrics F54 page. https://www.epfl.ch/research/facilities/cmi/equipment/metrology/filmetrics-f54/ (university facility page)
- S45. NIST CNST NanoFab, Filmetrics F40-UV page. https://www.nist.gov/laboratories/tools-instruments/nanofab-tool-filmetrics-f40-uv-reflectometer (government facility page)
- S46. Used F20 listings: eBay https://www.ebay.com/itm/376252968289 (F20-UV, $6,500) and PicClick
  https://picclick.com/Filmetrics-F20-XT-Thin-Film-Analyzer-with-Software-226674560388.html ($13,999.99) (search snippets; used prices)
- S47. Shanghai Jiao Tong University, F54-XY-200-UVX listing. https://aemd.sjtu.edu.cn/en/platform/943.html (search snippet)
- S48. Zygo, NewView 9000 specifications SS-0120 08/22, hosted by Lambda Photometrics.
  https://www.lambdaphoto.co.uk/pdfs/Zygo/LAMBDA_NewView9000Specs.pdf (maker spec sheet)
- S49. Zygo, Nexview NX2 specifications SS-0121 08/22, hosted by Lambda Photometrics.
  https://www.lambdaphoto.co.uk/pdfs/Zygo/LAMBDA_NexviewNX2_Specs.pdf (maker spec sheet)
- S50. Bruker, ContourX-100 page. https://www.bruker.com/en/products-and-solutions/test-and-measurement/3d-optical-profilers/contourx-100.html (blocked: needs the lab Pi; search snippet)
- S51. Bruker, AN-583 thickness of opaque and transparent films with WLI.
  https://bruker.com/pl/products-and-solutions/test-and-measurement/3d-optical-profilers/resource-library/an-583-thickness-measurements-of-opaque-and-transparent-films-or-coatings-with-wli.html (blocked: needs the lab Pi; search snippet)
- S52. Filmetrics press release via BioSpace, "Filmetrics Announces World's First Affordable Optical Profiler", 16 Feb 2016.
  https://www.biospace.com/filmetrics-announces-world-s-first-affordable-optical-profiler (maker press release)
- S53. PoliFab (Politecnico di Milano), Profilm3D page. https://www.polifab.polimi.it/equipment/optical-profiler-filmetrics-profilm3d/ (university facility page)
- S54. Keyence, VK-X1100 page. https://www.keyence.com/products/microscope/laser-microscope/vk-x100_x200/models/vk-x1100/ (maker spec page)
- S55. Doi, Toyoda, Tanimura, "Effects of phase changes on reflection and their wavelength dependence in optical profilometry",
  Appl. Opt. 36(28), 7157 (1997). DOI 10.1364/AO.36.007157 (paper; metadata via Crossref)
- S56. Harasaki et al., "Offset of coherent envelope position due to phase change on reflection", Appl. Opt. 40(13), 2102 (2001).
  DOI 10.1364/AO.40.002102 (paper; metadata via Crossref)
- S57. Gao et al., "Surface measurement errors using commercial scanning white light interferometers", Meas. Sci. Technol. 19, 015303 (2008).
  DOI 10.1088/0957-0233/19/1/015303 (paper; metadata via Crossref; quote from search snippet)
- S58. arXiv 2503.06088, model-based coherence scanning interferometry of thin films. https://arxiv.org/abs/2503.06088 (search snippet)
- S59. KAIST, phase-change-on-reflection correction for step heights. https://dspace.kaist.ac.kr/handle/10203/81728 (search snippet)
- S60. Intellemetrics, IL570 and applications pages. https://intellemetrics.com/il570/ and https://intellemetrics.com/applications/ (maker pages)
- S61. Hilfiker et al., "Survey of methods to characterize thin absorbing films with Spectroscopic Ellipsometry", Thin Solid Films 516(22),
  7979-7989 (2008). DOI 10.1016/j.tsf.2008.04.060 (paper; metadata via Crossref, abstract via https://science24.com/paper/11672)
- S62. Barton and Urban, "Comparison of three methods for ellipsometry characterization of thin absorbing films", Thin Solid Films 644,
  182-189 (2017). DOI 10.1016/j.tsf.2017.06.060 (paper; metadata only)
- S63. UCSB Nanofab wiki, "Ellipsometer (Woollam) - Measuring thin metals with oxide pre-measurement".
  https://wiki.nanofab.ucsb.edu/wiki/Ellipsometer_(Woollam)_-_Measuring_thin_metals_with_oxide_pre-measurement (university wiki)
- S64. UPenn Singh Center, "Methods on Absorbing Films". https://www.engineering.upenn.edu/~nanosop/VASE_MethodonAbsorbingFilm.htm (university page)
- S65. AVS 66th Symposium (2019), EL+AS+EM+TF-WeM5, "Optical Constants and Thickness of Ultrathin Thermally Evaporated Iron Films" (BYU).
  https://www2.avs.org/symposium2019/Papers/Paper_EL+AS+EM+TF-WeM5.html (conference abstract)
- S66. APS Four Corners Section 2025, K06.8, "Metrology of Iron Thin Films for CNT growth via Ellipsometry" (BYU).
  https://meetings.aps.org/Meeting/4CS25/Session/K06.8 (redirect target blocked 403: needs the lab Pi; search snippet)
- S67. Nečas et al., "Optical Characterization of Ultra-Thin Iron and Iron Oxide Films", e-J. Surf. Sci. Nanotechnol. 7, 486-490 (2009).
  DOI 10.1380/ejssnt.2009.486, https://www.jstage.jst.go.jp/article/ejssnt/7/0/7_0_486/_article (paper; abstract page)
- S68. Colin et al., "In Situ and Real-Time Nanoscale Monitoring of Ultra-Thin Metal Film Growth Using Optical and Electrical Diagnostic Tools",
  Nanomaterials 10(11), 2225 (2020). DOI 10.3390/nano10112225, https://pmc.ncbi.nlm.nih.gov/articles/PMC7697846/ (review paper, full text)
- S69. Langereis et al., "In situ spectroscopic ellipsometry as a versatile tool for studying atomic layer deposition", J. Phys. D 42(7),
  073001 (2009). DOI 10.1088/0022-3727/42/7/073001 (review paper; abstract via iopscience)
- S70. Johnson and Christy, Phys. Rev. B 9, 5056 (1974), DOI 10.1103/PhysRevB.9.5056; data file
  https://raw.githubusercontent.com/polyanskiy/refractiveindex.info-database/master/database/data/main/Fe/nk/Johnson.yml (paper data)
- S71. Querry 1985 (CRDC-CR-85034), Fe3O4 n,k; data file
  https://raw.githubusercontent.com/polyanskiy/refractiveindex.info-database/master/database/data/main/Fe3O4/nk/Querry.yml (report data)
- S72. Green, Sol. Energ. Mat. Sol. Cells 92, 1305 (2008), DOI 10.1016/j.solmat.2008.06.009; data file
  https://raw.githubusercontent.com/polyanskiy/refractiveindex.info-database/master/database/data/main/Si/nk/Green-2008.yml (paper data)
- S73. Boidin et al., Ceramics International 42, 1177 (2016), DOI 10.1016/j.ceramint.2015.09.048; data file
  https://raw.githubusercontent.com/polyanskiy/refractiveindex.info-database/master/database/data/main/Al2O3/nk/Boidin.yml (paper data)
- S74. Wikipedia, "Pilling–Bedworth ratio" (table values). https://en.wikipedia.org/wiki/Pilling%E2%80%93Bedworth_ratio (encyclopedia, secondary)
- S75. US patents 7167241 and 7483148 (thin metal films by combined transmission SE and intensity; thick-oxide witness).
  https://patents.google.com/patent/US7167241 and https://patents.justia.com/patent/7483148 (search snippets)
- S76. arXiv 0803.1599, Fe(001) films, on disagreement of tabulated Fe optical constants. https://www.arxiv.org/pdf/0803.1599 (search snippet)
- S77. SAM Daily archive, 2017 notices for a NIST in situ Woollam ellipsometer and an M-2000 upgrade.
  https://samdaily.us/archive/2017/06-June/10-Jun-2017/FBO-04538893.htm and https://samdaily.us/archive/2017/09-September/17-Sep-2017/FBO-04680484.htm
  (fetch failed; search snippets show no price)
- S78. Malitson, J. Opt. Soc. Am. 55, 1205 (1965), DOI 10.1364/JOSA.55.001205; Sellmeier coefficients from
  https://raw.githubusercontent.com/polyanskiy/refractiveindex.info-database/master/database/data/main/SiO2/nk/Malitson.yml (paper data; n = 1.4570 at 632.8 nm, my evaluation)
