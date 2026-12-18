# Non-optical thickness metrology for the Fe / Al2O3 catalyst films

Research note for the autonomous evaporator and the robot cell. Targets: Fe 0.5 to 3 nm on Al2O3 about
10 nm (5 to 30 nm) on Si, 20 mm coupons, thickness wedges made with macro shadow masks. All pages were
read 2026-12-12. Source ids [Sn] point to the numbered list at the end, which gives the URL or DOI and
the kind of source. "Snippet" means the number was seen only in a search-result summary and the page
itself was not opened or was blocked; treat it as unverified. "Computed" and "assessment" mark my own
arithmetic or judgment, not a source. Repeatability and precision are 1σ unless stated; "resolution"
is display or measurement resolution, not accuracy.

Conversions used throughout (computed, bulk densities): 1 nm Fe = 0.787 µg/cm2 = 7.9 mg/m2 =
8.5e15 atoms/cm2. 10 nm Al2O3 = 3.0 to 3.97 µg/cm2 (density 3.0 for amorphous film to 3.97 bulk),
of which Al is 1.6 to 2.1 µg/cm2 (3.5e16 to 4.7e16 Al atoms/cm2).

## Summary table

| Method and model | Precision on few-nm films (with sample) | Step needed? | Mapping; spot or footprint | Time per point or scan | Robot-loadable? (assessment) | API | Price new | Lead time | Sources |
|---|---|---|---|---|---|---|---|---|---|
| **Stylus:** Bruker DektakXT (manual or motorized 150 mm XY) | Spec repeatability "<5Å, 1sigma on 0.1µm step"; resolution 0.1 nm at 6.55 µm range; NIST lists features "down to 5 nm". A 1 nm Fe step is below the reliable limit | Yes (mask edge or lift-off) | Line scans to 55 mm (200 mm stitched); 3D mapping option; tip radius 50 nm to 25 µm | Not stated (speed set per recipe) | Partly: separate enclosure (550 × 585 × 445 mm, 5 kg) over the stage; motorized XY on Advanced; no door automation found | None public (Vision64) | DektakXT-A $75,350 new, "in stock" (distributor listing, snippet) | Not published | S1, S8, S9 |
| **Stylus:** Bruker Dektak Pro (E/S manual 100 mm; A auto 150 mm + theta; A200 200 mm) | "better than 4 Å repeatability" (feature list) vs "a few angstroms to \~1 nm" (FAQ, same page); "5 nm–1 mm step heights". Bruker app note for Dektak profilers (model not named in what I read): 0.5 to 0.9 nm 1σ on a 1.028 µm step; bias up to 2 nm; smallest certified step tested 11 nm | Yes | 55 mm scans (200 mm stitched); multi-site recipes with optical pattern recognition on motorized models | Not stated; app note used up to 1 mm/s | Partly (as above); samples up to 50 mm thick | None stated | No public price | Not published | S2, S3 |
| **Stylus:** KLA Tencor P-7 | 4 Å repeatability (σ of 30 trials, steps ≤ 1 µm); 15 Å reproducibility; vertical linearity 10 Å for steps ≤ 2000 Å | Yes | 150 mm scan without stitching; 3D raster; recipes with 20 sites, feature find, deskew | Scan speed 2 µm/s to 25 mm/s | Partly: motorized XYZ, vacuum chuck, manual theta | None found | No public price | Not published | S4 |
| **Stylus:** KLA Tencor P-17 and P-17 OF (open frame) | 4 Å repeatability (σ of 15 trials); same linearity spec as P-7 | Yes | 200 mm scan; 200 mm XY stage, 2 µm repeatability; OF takes a 240 × 240 mm chuck | 2 to 25,000 µm/s | P-17 OF (open frame, larger chucks) looks easiest to reach; enclosure details not on the sheet | None found | No public price | Not published | S5 |
| **Stylus:** KLA Alpha-Step D-500 (manual) / D-600 (motorized) | "Step-height repeatability of 5A" (D-600); better than 1 Å resolution on the 2.5 µm range | Yes | 55 mm scan (stitching option); D-600 motorized XY to 200 mm wafers | Not stated | D-600 partly | None found | No public price (only used listings) | Not published | S6, S7 |
| **XRR:** Rigaku SmartLab (9 kW rotating anode) / SmartLab SE (3 kW sealed tube) | No 1σ figure found. Polymer film fitted at 1.282 nm (Rigaku app note, snippet). Facility wiki: films "as thin as 4 nm, and possibly thinner" | No | Footprint along the beam 14 mm at θ = 0.2° and 1.4 mm at 2° for a 0.05 mm beam (computed); mapping stage option; Rigaku mapped a 4-inch wafer "at 5 mm intervals" | About 15 min per scan plus 10 to 15 min alignment (facility wiki) | Interlocked enclosure; needs a door actuator or a changer hand-off | LabLinc Studio "Automation" (no public spec) | No public price. Rigaku's own ranges: academic $180k to $350k; thin-film R&D $300k to $600k+ | Not published | S16, S17, S18, S19, S28, S30 |
| **XRR:** Rigaku MiniFlex | Product page lists no XRR (as of 2026-12-12) | n/a | n/a | n/a | ASC-8 eight-position changer | n/a | Benchtop class "around $100,000" (Rigaku blog, generic) | n/a | S16, S20 |
| **XRR:** Bruker D8 Discover | XRR listed; no precision figure on the page | No | "Large area mapping of samples with up to 300 mm size" | Not stated | "Automation interfacing" mentioned only | DIFFRAC.COMMANDER; no API stated | No public price | Not published | S21 |
| **XRR:** Bruker D8 Advance | Page blocked (bot check) | | | | | | | | S21 |
| **XRR:** Bruker D2 PHASER | The D2 PHASER URL now opens the D6 PHASER page: "thin film analysis by grazing incidence diffraction and reflectometry" via Universal-stage attachments. No D2 XRR found | No | Not stated | Not stated | D6 AUTOLOADER, "Up to 5 magazine positions", conveyor-belt option | Not stated | No public price | Not published | S22 |
| **XRR:** Malvern Panalytical Empyrean | XRR listed; no figures | No | Programmable XYZ stage | Not stated | 45-position changer (reflection-transmission spinner; XRR use with it not stated); "<1 microSievert per hour, measured at 10 cm" | None stated | No public price | Not published | S23 |
| **XRR:** Malvern Panalytical X'Pert3 MRD / MRD XL | Lab using an X'Pert MRD Pro: range "around 2 - 200 nm", "Accuracies of \~ 0.2 nm" | No | Wafer mapping to 100 mm (MRD) or 200 mm (XL) | Not stated | No changer on page | None stated | No public price | Not published | S24, S27 |
| **XRR:** Malvern Panalytical Aeris (benchtop; XRR added 2026) | Claims "1 – 200 nm"; app note: 50 nm Ir fitted 50.1 nm vs 49.97 nm reference; no 1σ given | No | Alignment-free, no dedicated stage; footprint not stated | Not stated for XRR | "Compatible with the Aeris 6-position sample changer" | None stated | No public price | Not published | S25, S26 |
| **XRF:** Fischerscope X-RAY XDV-SDD | Gold "down to 2 nm" (application example); SDD gave σ 0.2 nm on 50 nm Au and 0.5 nm on 24 nm Pd (25 × 120 s, 1 mm aperture; snippet) | No | 4 apertures, smallest "approx. Ø 0.25 mm", up to 3 mm; programmable XY table | 120 s per point in the cited test | "Fully automatable" (no interface named); hooded enclosure | WinFTM; no API named | No public price | Not published | S36, S38 |
| **XRF:** Fischerscope X-RAY XDV-µ (polycapillary) | Built for Au/Pd "≤ 0.1 µm"; no nm precision given | No | Spot about 20 µm or 10 µm FWHM (at Mo Kα); programmable XY; Al to U | Not stated | Stage "moves into the loading position automatically, when the protective hood is opened" | WinFTM | No public price | Not published | S37 |
| **XRF:** Fischerscope XDL | No current data retrieved | | | | | | Used XDL 230: €16,800 + VAT (dealer, snippet) | | S39 |
| **XRF:** Bruker M4 Tornado / Tornado Plus (micro-XRF) | Layer analysis with optional XMethod, up to 12 layers (snippet); no nm-film precision found | No | "<20 µm" polycapillary spot; mapping area 190 × 160 mm; air or ≤ 20 mbar | Not quantified here (mapping instrument) | Closed chamber; no robot interface found | None found | University of Copenhagen award, 2021: DKK 3,335,170 ex VAT for a dual-tube Plus with AMICS (about $0.53M at 6.3 DKK per USD, computed) | Not published | S40, S41, S42 |
| **XRF:** Hitachi FT160 (FT160S/FT160/FT160L, W or Mo tube) | "measure nm-scale coatings on features smaller than 50 µm" (no σ given) | No | 30 µm polycapillary beam; wafer holder 4 to 12 inch; pattern recognition finds sites | "double the instrument's throughput" (no seconds) | Door locks during analysis | None found | No public price | Not published | S43 |
| **XRF:** Hitachi EA6000VX | Thin films by FP; no figures | No | 250 × 200 mm mapping stage; 0.2 × 0.2 mm collimator (snippet) | Not stated | Not stated | None found | No public price | Not published | S44 |
| **XRF:** Hitachi FT110A | Not retrieved (Hitachi product pages blocked; see gaps) | | | | | | | | n/a |
| **XRF:** Thermo ARL QUANT'X | Zr coatings 2 to 20 mg/m2 (the Fe mass of 0.25 to 2.5 nm) calibrated with RMSE 0.3 mg/m2 (0.04 nm Fe-equivalent, computed) in 60 s; Fe detection limit 0.3 ng/cm2 (1σ) on air filters | No | Collimators (sizes not given); not a mapping stage | 60 s live (coatings); 300 s per condition (filters) | Autosampler trays (filters) | None found | No public price | Not published | S45, S46 |
| **XRF:** Rigaku NEX DE VS | Thin-film FP; no nm data | No | 1, 3 and 10 mm spots, camera (snippet) | Not stated | Not stated | None found | No public price | Not published | S47 |
| **XRF (fab reference):** Rigaku ONYX 3000 | Ru: σ 0.05 Å at about 1 nm and 0.1 Å at about 0.2 nm, wafer reloaded each time | No | Small-spot EDXRF on wafers to 300 mm | 60 s per site; 9 sites in under 13 min | Fab wafer handling | Not stated | No public price | Not published | S48 |
| **XRF handheld:** Evident Vanta, Bruker S1 TITAN / TITAN | Coating mode up to about 60 µm; no nm data | No | Vanta GX-LTS 1, 3 and 9 mm spots (snippet) | Not stated | Not suited (handheld, open beam) | Not stated | Handheld XRF "$14,000 to $40,000" (Evident, generic) | Not published | S49, S50, S51 |
| **TXRF** (reference only) | Linear to "a few nm" only when the incidence angle is above the film's critical angle (snippet) | No | Wafer tools | | | | | | S52 |
| **QCM:** Inficon SQM-160 | "± 0.37 Å" standard, "± 0.037 Å" high-res at density 1, 0.1 s (= 0.047 / 0.005 Å Fe, computed) | No (in situ) | 2 sensor inputs, 4 more optional | 10 readings/s | In chamber | RS-232 standard; USB or Ethernet cards; LabVIEW example | $4,295 (reseller listing, snippet) | Not published | S53, S63 |
| **QCM:** Inficon SQC-310 / SQC-310C | "±0.015 Å" at density 1, 0.25 s; "± 0.012 Hz" | No | 2 (4 optional) / 4 inputs | 0.1 to 1.0 s | In chamber | RS-232 and USB; Ethernet optional; Windows software | SQC-310C: $7,986.60 regular, $7,187.94 sale (reseller, snippet) | Not published | S54, S64 |
| **QCM:** Inficon IC6 | "±0.00433 Å" at density 1; "+/-0.0035 Hz over 100ms"; Auto-Z | No | Averages up to 8 sensors; 6 sources; CrystalSix, Crystal 12 heads | 10/s | In chamber | USB; Ethernet optional | No public price | Not published | S55 |
| **QCM:** Inficon Cygnus 2 | Same ModeLock figures as IC6; Auto-Z | No | 6 sources; CrystalSix, Crystal 12, RSH-600 rotary listed as accessories | 10 Hz | In chamber | USB; Ethernet optional | No public price | Not published | S56 |
| **QCM:** Inficon IMM-200 | "0.0042 Å (new crystal); 0.0076 Å (crystal @ 4.5 MHz)" at density 1 | No | 1 sensor per unit (one unit per sensor position) | 100 ms | In chamber | Ethernet, 1 RJ45 (protocol not on page) | No public price | Not published | S57 |
| **QCM:** Inficon (ex-Sycon) STM-2 USB | "±0.037 Å" at density 1 | No | 1 sensor | "Ten measurements are taken per second" | In chamber | USB; LabVIEW; Windows software runs up to 8 units | $1,685.25 regular, $1,516.73 sale (reseller, snippet) | Not published | S58, S65 |
| **QCM:** Colnatec Eon / Eon-ID (heated QCM) | Not retrieved (site TLS certificate expired) | No | | | | | No public price | | S68 |
| **QCM consumables:** 6 MHz crystals, sensor heads | Gold 008-010-G10; alloy 750-679-G1 for "high stress applications"; RC-cut not on Inficon's crystal page | | | | | | Gold 10-pack $78.98 + $5.85 tariff (reseller, snippet); heads: no public price | Not published | S59, S66 |
| **Reference:** AFM step height | NIST calibrated AFM on a 1 nm SiC step: 0.986 nm ± 0.015 nm (combined standard uncertainty); NPL service ±0.4 nm on a 10 nm step | Yes (sharp edge) | Scans of µm to about 100 µm (general knowledge) | Minutes per image (general knowledge) | n/a | n/a | Not researched | n/a | S69, S70, S71 |
| **Reference:** XPS overlayer (substrate attenuation) | SiO2 on Si 1.5 to 8 nm: about 1% accuracy under reference conditions, zero offset (CCQM study) | No | Not researched | Not researched | n/a | n/a | Not researched | n/a | S74, S75 |
| **Reference:** RBS (service) | About 1% combined standard uncertainty (k = 1) between labs on a reference implant (snippet); first-principles areal density | No | "Smallest analytical area \~2 mm diameter" | Not stated | Send-out | n/a | Albany: $275 first spectrum + $125 each extra, analysis $150 + $100, minimum $650. Measurlabs: €499 to €569 per sample + €97 per order. EAG: no public price | Measurlabs: 2 to 4 weeks | S76, S77, S78, S79 |
| **Reference:** step-height standards | VLSI quartz steps 8 nm to 8 µm nominal (snippet); NPL calibration ±0.4 nm at 10 nm | n/a | n/a | n/a | n/a | n/a | VLSI: no public price. AppNano 100 or 200 nm SiO2 steps $402 to $534 (no certification stated) | Not published | S70, S72, S73 |

## Notes

### What the numbers mean for 1 nm Fe and 10 nm Al2O3 (assessment)

- **Fe oxidizes and thickens in air.** From handbook densities, the volume per Fe atom grows 2.15× for
  Fe2O3, 2.10× for Fe3O4 and 1.76× for FeO (computed). A 1.0 nm Fe film fully oxidized in air is about
  2 nm thick. Any height method used ex situ (stylus, AFM, XRR) measures the oxide; mass methods (XRF,
  RBS, QCM) count Fe atoms whatever their oxidation state or continuity. A 1 nm film may also be
  discontinuous. The CNT literature reports "nominal" thickness, which is areal density divided by bulk
  density [S12, S13]; XRF and RBS measure that quantity directly.
- **Best fit per job (assessment).** Fe areal density and wedge maps at-line: benchtop XRF (coating or
  micro-XRF type), calibrated against a few RBS-measured witness coupons. Fe and Al2O3 during
  deposition: QCM, with the tooling factor and profile set by XRF/RBS (Fe) and XRR or stylus (Al2O3).
  Al2O3 thickness: XRR (absolute, no standard needed) or a stylus step on a thicker calibration film.
  Stylus profilometry cannot measure a 1 nm Fe step reliably; it is the tool for thick calibration
  films and for the Al2O3 step.

### 1. Stylus profilometry

**Bruker DektakXT** [S1] (spec sheet B516 Rev. A1, 2011): stylus force 1 to 15 mg with the LIS 3
sensor, 0.03 to 15 mg with the N-Lite+ option; "Step Height Repeatability <5Å, 1sigma on 0.1µm step";
"Vertical Resolution 1Å max. (@ 6.55μm range)"; vertical range 1 mm; scan length 55 mm, 200 mm with
stitching; 120,000 points per scan; stages manual 100 mm or motorized 150 mm XY with manual leveling;
max sample thickness 50 mm; 455 W × 550 D × 370 H mm, 34 kg, plus a 5 kg enclosure. NIST's CNST
facility page for its two DektakXTs says they measure features "ranging in height from 1 mm down to
5 nm" with 0.1 nm vertical resolution and 0.03 to 15 mgf force [S8]. Price: a distributor lists a new
DektakXT-Advanced (motorized XY, 3D mapping, stitching, PC, air-isolation feet) at $75,350, "in stock"
[S9, snippet; direct page blocked]. Recharge rates for context: ASU $31/h internal, $65/h academic
self-use [S10].

**Bruker Dektak Pro** [S2]: the product page claims "better than 4 Å repeatability" in its feature
list but "a few angstroms to \~1 nm" in its FAQ; one head covers "5 nm–1 mm step heights"; force 1 to
15 mg (LIS 3) or 0.03 to 15 mg (N-Lite+); scans 55 mm, stitched to 200 mm; stage variants E/S
(manual 100 mm XY), A (automated 150 mm XY with automated 360° theta) and A200 (encoded 200 mm XY);
wafers to 200 mm and samples to 50 mm thick; motorized models run multi-site recipes with manual or
optical pattern-recognition registration and database reporting. No API, remote control or SECS/GEM
is mentioned. Bruker application note AN-579 [S3], written for Dektak profilers in general: a certified 1028 nm step measured 10 times gave
"one sigma repeatability within a tight (0.5nm - 0.9nm) range", worsening with vertical range; load
down to 0.03 mg did not change the result; over two days 99% of results fell within ±2.8 nm; across
six certified steps from 11 nm to 1.028 µm the absolute bias "never exceeds 2nm" and linearity is
"better than 0.1% over 2 decades". The smallest step in the note is 11 nm.

**KLA Tencor P-7** [S4] (spec sheet PS-P7-07/13, 2013): "Repeatability and reproducibility are
defined as standard deviation of 30 trials using best known methods on a well-defined step height";
4 Å repeatability and 15 Å reproducibility for steps ≤ 1 µm (0.10% and 0.25% above 1 µm). UltraLite
LVDC sensor, constant force: 0.5 to 50 mg standard, 0.03 to 50 mg low-force head; vertical resolution
0.01/0.04/0.20 Å (standard head, low/mid/high range); dynamic range 327 µm (standard), 131 µm (low
force) or 1000 µm (extended). Vertical linearity: ±0.5% above 2000 Å and **10 Å for steps ≤ 2000 Å**,
so the spec does not promise better than 1 nm accuracy on a 1 nm step. Scan length 150 mm with no
stitching, 2 µm/s to 25 mm/s; motorized X, Y, Z, manual theta with 45° stops; 2 µm XY repeatability;
vacuum chuck. Standard recipe features: "Feature Detection and Feature Find", deskew, "20 measurement
sites with site naming", automatic export.

**KLA Tencor P-17 and P-17 OF** [S5] (Rev 3, 2020-12-18): repeatability 4 Å / 0.10% and
reproducibility 15 Å / 0.25%, "based on the standard deviation of 15 trials using best known methods
on a typical step height"; same sensor, force and linearity specs as the P-7; 200 mm scans; 200 mm XY
stage with 2 µm repeatability, ±360° theta; chucks 50 to 200 mm universal vacuum, 240 × 240 mm and
200/300 mm on the open-frame P-17 OF; SEMI S2, S8 and S14 compliance; needs house vacuum (500 mmHg at
27 L/min). The open-frame version looks the easiest for a robot to reach, though the sheet does not describe its enclosure (assessment); no API or
SECS/GEM is listed for the benchtop P-17.

**KLA Alpha-Step D-500 / D-600** [S6, S7]: EPFL lists for its D600 "Step-height repeatability of 5A",
1 mm vertical range, 0.03 to 15 mg force, 55 mm scans with stitching, 2 to 8 inch wafers. UT Dallas
lists better than 1 Å resolution on the 2.5 µm range and motorized XY positioning to 0.5 µm on the
D-600 configuration, samples over 200 mm diameter and up to 30 mm tall. A third-party listing ties
the 5 Å figure to a 1 µm step (snippet). WPI's D600 recharge: $18/h internal self-use (snippet) [S11].
No new price found for P-7, P-17 or D-series; only used listings exist [S15].

**Is a 1 nm Fe step on a shadow-mask edge measurable? (assessment).** Not reliably. The best 1σ
repeatability specs (0.4 to 0.5 nm) were set on 0.1 to 1 µm reference steps, so a single scan of a
1 nm step has a signal-to-noise ratio near 2; the P-7/P-17 linearity spec is 1 nm below 200 nm; the
Bruker note shows biases up to 2 nm; Bruker and NIST put the practical floor at 5 nm. On top of that,
the ex-situ step is the oxide (about 2 nm), the water and carbon layers (about 1 nm in the ellipsometry
results of the Seah study [S74]) need not be equal on the two sides of the step, and leveling errors
grow with scan length. A 10 nm Al2O3 step is measurable (about 5% at 1σ from the
specs, computed). A macro mask's edge blur is set by geometry, roughly mask gap × source diameter /
throw distance (for example 0.5 mm × 5 mm / 400 mm, about 6 µm; computed), so a close mask gives a
sharp enough edge for a stylus; a deliberate wedge spreads over mm.

**Papers.** No paper was found that measured a 1 to 5 nm metal step directly by stylus. The usual
route is a thick calibration film: Noda et al. derived the deposition-rate profiles of Mo and Co
behind a slit mask "by growing each metal film for 1 h and measuring the thickness profile by using a
surface profiler (KLA Tencor, Alpha-Step 500)", then deposited for 18 s and 150 s to make nominal
0.2 to 4 nm and 0.2 to 8 nm libraries [S12]; the follow-up Co-Mo work reports only "nominal" profiles
[S13]. Yetik et al. measured lift-off steps of Ru-Mo films by "a profilometer and by atomic force
microscopy (AFM)" for films of 4 to 30 nm, without a precision figure [S14].

### 2. X-ray reflectivity (XRR)

**What precision to expect.** No source gave a 1σ thickness repeatability for a 1 to 2 nm metal film or
a 10 nm Al2O3 film on a named instrument. The closest figures: Fraunhofer IST, using an X'Pert MRD Pro,
states "the detectable layer thickness range is around 2 - 200 nm" and "Accuracies of \~ 0.2 nm are
achieved when determining layer thickness" [S27]; Malvern claims "1 – 200 nm" for the Aeris [S25];
Rigaku's SmartLab note fitted a polymer film at 1.282 nm with 0.402 nm surface roughness (snippet)
[S30]; a university wiki for a Rigaku SmartLab says "films as thin as 4 nm, and possibly thinner",
and that films under 8 nm need a 6 to 8 degree scan [S28]. Fringe arithmetic agrees: the fringe period
is about λ/2t, 8.8° in 2θ for t = 1 nm and 0.88° for 10 nm (computed, Cu Kα). A 1 nm Fe (or 2 nm
oxide) layer shows no full fringe in a normal scan; it changes the envelope of the Al2O3 fringes, so its
thickness correlates with its density, roughness and oxidation in the fit. Expect the 10 nm Al2O3 to
be well determined and the Fe layer to need a constrained model (assessment). Hönicke et al. (PTB)
validate XRR models of nanoscale Al2O3/HfO2 stacks with reference-free GIXRF because XRR alone can be
ambiguous for ultrathin stacks [S33].

**Footprint on a 20 mm coupon (computed, footprint = beam height / sin θ):**

| Beam height | θ = 0.2° | 0.3° | 0.5° | 1.0° | 2.0° | 3.0° |
|---|---|---|---|---|---|---|
| 0.05 mm | 14.3 mm | 9.5 mm | 5.7 mm | 2.9 mm | 1.4 mm | 1.0 mm |
| 0.10 mm | 28.6 mm | 19.1 mm | 11.5 mm | 5.7 mm | 2.9 mm | 1.9 mm |

The Si critical angle at Cu Kα is about 0.22° θ (computed), so the low-angle part of the curve
averages over most of the coupon along the beam, and a 0.1 mm beam overfills a 20 mm coupon below
about 0.3°. Das et al. show that on small samples the spill-over region extends past the critical
angle and has to be corrected [S31]. Across the beam, the width is set by the line focus and slits; a
knife edge lowered to the surface reduces the spot along the beam to "0.5 mm or less, versus the
typical 5 mm or more" (patent, snippet) [S32]. **For a wedge (assessment):** orient the thickness
gradient perpendicular to the plane of incidence and narrow the beam width with a slit, so each scan
averages along the constant-thickness direction; along the beam direction the resolution is the
footprint, several mm at low angle. Rigaku's own XRR map stepped "at 5 mm intervals" on a 4-inch Au
film [S19], so a 20 mm coupon gives a few independent points at best.

**Time and automation.** About 15 min per scan plus 10 to 15 min alignment on a SmartLab [S28]; the
Aeris XRR "requires no alignment and no dedicated sample stage" and works with the 6-position changer
[S25]. Changers: MiniFlex ASC-8 (no XRR) [S20]; Aeris 6 positions [S25]; Empyrean 45 positions (spinner)
[S23]; D6 PHASER AUTOLOADER with up to 5 magazines and a conveyor-belt option [S22]. All of these are
interlocked radiation enclosures; Malvern states "Radiation level less than 1 microSievert per hour,
measured at 10 cm distance" for the Empyrean [S23]. A robot arm would hand off to a changer magazine or
conveyor rather than reach into the goniometer, or the cell needs an actuated door tied to the shutter
interlock (assessment; no maker robot interface found). Software automation: Rigaku SmartLab SE
"Automation" through LabLinc Studio [S17]; Bruker D8 Discover "Automation interfacing" [S21]; no public
API documentation found for any of them.

**Instrument specifics.** SmartLab SE: "3 kW sealed X-ray tube", θ-θ, cross-beam optics that switch
between Bragg-Brentano and parallel beam, HyPix-400 option, "all of the optical alignment is done
automatically under computer control"; its page does not list XRR explicitly [S17]. NIST's SmartLab
(9 kW rotating anode, Eulerian cradle, X-Y-Z stage, wafers to 200 mm) lists XRR for thickness,
roughness and density [S18]. MiniFlex: 600 W, ASC-8, no XRR on the page [S20]. D8 Discover: XRR,
mapping "up to 300 mm" [S21]. D2 PHASER: its URL now opens the D6 PHASER page (GID and XRR
attachments on the Universal stage, up to 1.2 kW) [S22]. Empyrean: XRR, programmable XYZ stage, 45
position changer [S23]. X'Pert3 MRD: "full wafer mapping up to 100 mm (X'Pert³ MRD) or 200 mm (X'Pert³
MRD XL)" [S24]. Aeris: XRR launched 2026 (app note dated 5 June 2026; 50 nm Ir fitted at 50.1 nm vs
49.97 nm reference, roughness 0.34 nm, density 21.1 g/cm3) [S25, S26].

**Prices.** No list price for any model. Rigaku's own guidance (blog, 10 Dec 2025): industrial QC
buyers "opting for benchtop systems around $100,000"; academic labs "often in the $180,000–$350,000
range"; thin-film or battery R&D "resulting in costs of $300,000–$600,000 or more" [S16]. A Texas
State report on a SmartLab purchase is on DTIC but was blocked [S34]. Service rate for scale: LUMS
charges Rs 20,000 (academic) or Rs 40,000 (industry) per XRR sample on a SmartLab SE [S29].

### 3. X-ray fluorescence (XRF)

**Why XRF fits the Fe film (assessment).** XRF intensity scales with areal mass, so it measures the
nominal thickness directly, through any native oxide, and maps a wedge point by point. The numbers:
- Thermo's ARL QUANT'X reached a Fe detection limit of 0.3 ng/cm2 (1σ) on air filters, against
  0.7 ng/cm2 for the EPA IO-3.3 reference method, with 300 s live time per condition under vacuum;
  "The MDLs are reported as 1σ (68% confidence level)" [S46]. 1 nm Fe (787 ng/cm2) is about 2,600
  times that limit (computed). A Si wafer scatters more than a filter, so the limit on a coupon will be
  higher, but not near 787 ng/cm2 (assessment).
- The same instrument calibrated Zr conversion coatings "covering a range from 2 to 20 mg/m2" with 20
  standards, 60 s live time in air, and "The average error (RMSE) over the entire thickness range is
  around 0.3 mg/m2" [S45]. That mass range equals 0.25 to 2.5 nm of Fe, and 0.3 mg/m2 is 0.04 nm of Fe
  (computed).
- Rigaku's ONYX 3000 (a 300 mm fab tool, small-spot EDXRF) measured Ru films of 0 to 1 nm 15 times
  per site with the wafer removed each time: σ 0.047 to 0.068 Å at about 1 nm and 0.26 to 0.30 Å at
  about 0.07 nm, 60 s per site; "the XRF precision of the ONYX 3000 is <0.2 Å for Ru films 1 Å and
  above" [S48]. The calibration was set to the demo wafers' nominal values, so accuracy rests on the
  standards.
- A NIST presentation reported grazing-incidence XRF with 1% (1σ) precision in 20 s on 2 Å Pt and Co
  and 8 Å Ru films (snippet; the NIST link now returns 404) [S80].
- Fischer: XDV-SDD application example "determining the thickness of gold coatings down to 2 nm"
  [S36]; an SDD vs proportional-counter test on 50 nm Au / 24 nm Pd gave σ of about 0.2 nm (Au) and
  0.5 nm (Pd) with the SDD, 25 runs of 120 s, 1 mm aperture (snippet) [S38].
- My estimate from the above: a benchtop SDD instrument should give about 1% (1σ) or better on 1 nm
  Fe in 30 to 120 s per point; accuracy depends on standards (RBS-calibrated Fe films on the same
  Al2O3/Si stack). This is an estimate, not a published number.

**Al2O3 by XRF (assessment).** Al Kα (1.49 keV) needs vacuum or helium, and the Si substrate's Si Kα
(1.74 keV) sits next to it, so 1.6 to 2.1 µg/cm2 of Al on Si will be much less precise than Fe. The
XDV-µ's element range starts at Al [S37]; the M4 Tornado works in air or at up to 20 mbar [S41]. Use
XRR or a stylus step for Al2O3, or put Al2O3 on a non-Si witness coupon for XRF.

**Mapping and spots.** Polycapillary micro-XRF: M4 Tornado "<20 µm" (UQ lists a 20 µm spot, Rh tube
50 kV 30 W, 30 mm2 SDDs, "Maximum Mapping Area: 190 mm x 160 mm", air or up to 20 mbar) [S40, S41];
Fischer XDV-µ about 20 µm or 10 µm FWHM at Mo Kα, SDD 20 or 50 mm2, programmable XY [S37]; Hitachi
FT160 "30 μm beam", wafer holder 4 to 12 inch, pattern recognition ("taught to find measurement
locations automatically, based on shape and pattern"), door locked during analysis, ISO 3497 / ASTM
B568 / DIN 50987 [S43]. Collimated: Fischer XDV-SDD four apertures from "approx. Ø 0.25 mm" to 3 mm,
W microfocus tube, 50 mm2 SDD, six filters, programmable table, "Fully automatable" [S36]; Hitachi
EA6000VX 250 × 200 mm stage with 0.2 × 0.2 mm collimator (snippet) [S44]; Rigaku NEX DE VS 1, 3 and
10 mm spots (snippet) [S47]. A 20 mm wedge mapped at 0.5 mm pitch is 40 points, about 40 min at 60 s
per point (computed); a polycapillary spot is far smaller than needed, so a 0.25 to 1 mm collimated
spot with more counts suits a wedge better (assessment).

**Robot loading.** The XDV-µ stage "moves into the loading position automatically, when the protective
hood is opened" [S37]; the hood still has to be opened. No XRF maker page describes a robot or remote
API; Fischer's WinFTM provides "real-time transmission, evaluation, and export of measurement data"
[S36]. Handhelds (Vanta, TITAN) are not suited to a robot cell or nm films; Evident gives
"$14,000 to $40,000 USD" for handheld XRF generally [S49]; Vanta coating mode covers "0.00 to
approximately 60.00 microns" (snippet) [S50]; Bruker shows no S1 TITAN price [S51].

**Prices.** Only one firm number: the University of Copenhagen's 2021 award for an M4 Tornado Plus
(dual 60 mm2 SDDs, dual tubes with a collimator changer, aperture management, AMICS mineralogy
software, large chamber): DKK 3,335,170 excluding VAT [S42]. That is a top configuration; a thin-film
XRF would be cheaper (assessment). No public price for Fischer, Hitachi, Thermo or Rigaku benchtops; a
used XDL 230 is listed at €16,800 plus VAT (snippet) [S39].

**TXRF** measures contamination far below this range; one study extended its linear range "to
thicknesses of a few nm when using an incident angle higher than the critical angle of the analyzed
film" (snippet) [S52]. Not a production method for these films.

### 4. Quartz crystal microbalance (QCM) during deposition

**Resolution converted to Fe (computed).** Sauerbrey for a 6 MHz AT-cut crystal: 81.5 Hz per µg/cm2,
so 1 nm Fe = 64 Hz, 0.1 nm Fe = 6.4 Hz, and 10 nm Al2O3 = 245 to 324 Hz. The makers' resolution
figures are for density 1; for Fe divide by 7.87: SQM-160 0.047 Å (standard, 0.3 Hz) or 0.005 Å (high
resolution, 0.03 Hz); SQC-310 0.002 Å; IC6, Cygnus 2 and IMM-200 0.0005 Å. These reproduce the makers'
numbers (0.03 Hz gives 0.037 Å at density 1), so they are measurement resolution, not accuracy.

**Model specs.** SQM-160: "± 0.37 Å" standard and "± 0.037 Å" high-res at "tooling/density 100/1,
fundamental frequency 6 MHz, 0.10 s measurement interval"; 2 inputs plus 4 optional; 1.0 to 6.5 MHz;
99 films; RS-232 standard, USB or Ethernet cards; Windows software and a LabVIEW example [S53]. SQC-310:
"±0.015 Å" and "± 0.012 Hz" at 0.25 s; interval 0.10 to 1.0 s; "± 2 ppm total, 0 to 50C"; 2 (4)
inputs, SQC-310C 4; RS-232 and USB, Ethernet optional [S54]. IC6: "±0.00433 Å", "+/-0.0035 Hz over 100ms
sample", 6.0 to 4.5 MHz, averaging up to 8 sensors, up to 6 sources, heads including CrystalSix and
Crystal 12, USB and optional Ethernet, Auto-Z [S55]. Cygnus 2: same ModeLock figures, 10 Hz, rate
averaging up to 30 s for slow materials, 6 sources, Auto-Z, optional Ethernet [S56]. IMM-200: one
sensor, ModeLock, "0.0042 Å (new crystal); 0.0076 Å (crystal @ 4.5 MHz)", 100 ms interval, Ethernet on
one RJ45, 223 × 106 × 35 mm, 0.48 kg; the page claims "lowest rate noise" without a number [S57].
STM-2 USB (formerly Sycon): "±0.037 Å", ten measurements per second, built-in oscillator within 1 m of
the crystal, USB powered, LabVIEW and Windows software for up to eight units [S58]. Colnatec: the
2014 Eon-ID launch describes "temperature-centric technology" and heated QCMs for high-temperature
processes (snippet) [S68]; the maker's site failed on an expired TLS certificate, so no specs.

**Accuracy limits (sources plus assessment).**
- Tooling factor: the crystal sees the flux at its own position. The factor has to be calibrated
  against an ex-situ measurement of a real coupon (XRF/RBS for Fe; XRR or stylus for Al2O3), and it
  changes if the source, its fill level or the geometry changes (assessment).
- Z-ratio: from Neyco's table, Fe density 7.86 and acoustic impedance 25.30, Al2O3 3.97 and 26.28 (×1e5
  g cm⁻² s⁻¹) [S62]; with quartz at 8.83 (the impedance value Inficon cites), the Z-ratio is 0.349 for
  Fe and 0.336 for Al2O3 (computed). The Z correction grows with crystal loading; even 2000 Å of Al2O3 shifts a 6 MHz
  crystal by only about 6.5 kHz (0.1%), so it stays small for these films (computed, assessment). Inficon notes "Often the bulk
  material Z-Ratio is different for a thin film because it is sensitive to process parameters" and
  offers Auto-Z on ModeLock controllers [S61; Auto-Z theory in Rev. Sci. Instrum. 62, 2026 (1991)].
- Density: Al2O3 film density (often below 3.97) enters directly; Fe is closer to bulk (assessment).
- Temperature: "Quartz is also sensitive to heat, able to respond to temperature changes of less than
  one-one hundredth of a degree"; Inficon advises water cooling below 30 °C and "keeping the
  temperature stable, to within 1-2°C" [S60]. Radiant heat from an e-beam or thermal source when the
  shutter opens is the usual source of apparent-rate spikes; at 6.4 Hz per 0.1 nm Fe this sets the
  real noise floor, not the electronics (assessment; no published rate-noise number found).
- Sticking and nucleation: Fe on the crystal's gold or alloy electrode may not condense exactly as on
  Al2O3 at sub-nm coverage (assessment).

**Crystal life with Al2O3.** Inficon sells gold, silver ("for processes with high heat loads") and
alloy crystals ("for optimizing optical and other high stress applications") [S59]; RC-cut crystals do
not appear on that page. Inficon's buffered-crystal patent describes high-stress dielectric failure:
for MgF2 "the crystal ceases to operate at only about 0.30 Mhz of frequency shift", with "a rapid
increase in the apparent or measured deposition rate" before "loss of resonance" [S67]. A trade article
says high-stress dielectrics reach under 2000 Å before failure (snippet, page blocked) [S67]. At 245 to
324 Hz per 10 nm Al2O3 run (computed), even the 2000 Å figure allows about 200 runs per crystal, and
Fe adds 64 Hz per nm (computed). A rotary head (CrystalSix, Crystal 12 or RSH-600, listed on the
Cygnus 2 and IC6 pages [S55, S56]) swaps crystals without venting, which matters for an unattended
evaporator (assessment).

**Measuring a deposition profile with several sensors (assessment).** A QCM only measures flux at its
own position. Options: (1) two to four fixed sensors at different radii just outside the coupon,
each with its own tooling factor, read by an IC6 (up to 8 sensors) [S55], an SQC-310C (4) [S54], an
SQM-160 (2 + 4) [S53] or one IMM-200 per sensor on Ethernet [S57]; (2) one sensor on a linear stage
swept across the substrate plane before deposition to map the flux once per source fill. Neither sees
a gradient made by a shadow mask unless a sensor sits behind an identical mask opening; the wedge
shape itself has to be checked ex situ (XRF map).

**Prices and lead times.** No Inficon list prices. Reseller listings (snippets; direct pages
blocked): SQM-160 $4,295 [S63]; SQC-310C $7,986.60 regular, $7,187.94 sale [S64]; STM-2 $1,685.25
regular, $1,516.73 sale [S65]; 6 MHz gold crystals 008-010-G10, 10 per pack, $78.98 plus $5.85 tariff
[S66]. IC6, Cygnus 2, IMM-200, sensor heads, feedthroughs and Colnatec: no public price. No lead time
was published anywhere.

### 5. Reference methods for calibration

**AFM step height.** NIST's calibrated AFM measured 1 nm steps on 4H-SiC: "an average step height
value of 0.986 nm with a combined standard uncertainty of ± 0.015 nm" (Proc. SPIE 7638, 2010) [S69].
NPL's metrological AFM calibrates steps "± 0.4 nm (10 nm step) to ± 15 nm (0.5 µm step)" [S70]. PTB
reports that AFM step-height calibrations typically carry 1 to 2 nm expanded uncertainty (k = 2),
reduced to 0.3 nm after corrections, with a 0.02 nm standard deviation over 6 repeat sets (snippet;
page now 404) [S71]. These are best cases on clean artifacts; a deposited 1 nm Fe step adds oxide,
contamination and tip-sample effects, and AFM scan ranges (tens of µm) need a sharp edge such as a
lift-off line or a scratch (assessment).

**XPS overlayer thickness.** The CCQM pilot study (Seah et al., Surf. Interface Anal. 36, 1269, 2004)
compared 10 methods on SiO2/Si from 1.5 to 8 nm: rms scatter against NPL data 0.15 nm, half the sets
better than 0.1 nm; zero offsets of about 1 nm for ellipsometry (water and carbon) and about 0.5 nm
for MEIS, NRA, RBS and possibly XRR (adsorbed oxygen); XPS with Si 2p showed no offset, "high
precision" but a scaling constant that needs calibration (abstract via snippets; NPL copy blocked)
[S74]. A 2022 review gives about 1% accuracy for XPS under reference conditions (snippet) [S75]. For
this stack (assessment): Al2O3 of 5 to 10 nm can be measured from Si 2p substrate attenuation, near the
upper limit for Al Kα XPS; 30 nm cannot; a 1 nm Fe layer violates the uniform-overlayer model if it is
islanded, but XPS gives the Fe oxidation state, which no other method here does.

**RBS.** EAG's brochure: RBS "determines areal densities (atoms/cm2) of the constituent elements as a
fundamental solution from first principles"; "Very sensitive for high-z elements. (ppm level)";
"Smallest analytical area \~2 mm diameter"; wafers to 300 mm; thickness needs an assumed density [S76].
Interlab work reports about 1% combined standard uncertainty (k = 1) traceable to an Sb-implanted
reference (snippet) [S79]. Kinematics for 2 MeV He at 170° (computed): Fe surface edge 1.50 MeV, Si
1.13 MeV, Al 1.105 MeV, O 0.72 MeV. The Fe peak sits above the Si edge on zero background, so 8.5e15
Fe/cm2 is easy; the Al signal sits on the Si substrate continuum, so Al2O3 on Si is poor by RBS; use
carbon witness substrates for Al2O3 (assessment). With a 2 mm spot, 5 to 8 points along a 20 mm wedge
are possible. Prices: University at Albany Ion Beam Lab, external: spectrum $275 for the first sample
and $125 each additional, analysis $150 and $100, minimum $650, accelerator time $250/h [S77];
Measurlabs: "499–569 €per sample" plus a "97 € service fee" per order, "2 – 4 weeks after receiving
the samples", samples "10x10-15x15 mm", express €1,400 per sample (snippet) [S78]; EAG publishes no
price [S76].

**Step-height standards.** VLSI Standards' quartz step standards come in nominal heights "8 nm,
18 nm, 44 nm, 88 nm, 180 nm, 450 nm, 940 nm, 1.8 µm, 4.5 µm, 8.0 µm" (2012 datasheet, snippet; the
cached PDF is gone and the maker's site rendered empty); no public price [S72]. AppNano sells 100 and
200 nm SiO2 steps at $402 (bare), $424 (metal-mounted or metal-coated), $512 (quartz-mounted) and up
to $534, with no certification stated [S73]. NPL calibrates 10 nm steps to ±0.4 nm [S70]; NIST's 1 nm
SiC steps are a research artifact in the cited paper [S69]. For a stylus, the smallest certified step
in Bruker's note was 11 nm [S3].

### 6. Gaps and blocked pages

- **No published 1σ for XRR** on 1 to 2 nm metal or 10 nm Al2O3 on a named benchtop or floor
  instrument; IUCr reproducibility article blocked (403) [S35].
- **No paper measuring a 1 to 5 nm metal step by stylus** found; Noda (thick film, scaled) and Yetik
  (4 to 30 nm) are the closest.
- **No new price** for Dektak Pro, P-7, P-17, D-500/D-600, any XRD/XRR model, Fischer, Hitachi,
  Thermo, Rigaku XRF, IC6, Cygnus 2, IMM-200, sensor heads, VLSI standards or EAG RBS. **No lead time**
  published for any item.
- **No QCM rate-noise number** (only resolution), no thermal-drift figure in Hz/°C, no crystal-life
  figure for Al2O3 specifically.
- **No maker robot or remote API documentation** for any stylus, XRR or XRF instrument.
- **Web search budget ran out** mid-task (shared limit), so D8 Advance, M4 Tornado, Hitachi FT110A,
  Colnatec Eon, Empyrean XRR range and handheld thin-film data were not followed up.
- **Blocked: needs the lab Pi** (403, bot check or TLS failure):
  [idealspectroscopy.com DektakXT listing](https://www.idealspectroscopy.com/Characterization-Tools/pl/1284-1292),
  [DTIC AD1025169](https://apps.dtic.mil/sti/pdfs/AD1025169.pdf),
  [IUCr XRR reproducibility](https://www.iucr.org/news/newsletter/volume-16/number-1/reproducibility-in-x-ray-reflectometry),
  [Bruker D8 Advance](https://www.bruker.com/en/products-and-solutions/diffractometers-and-x-ray-microscopes/x-ray-diffractometers/d8-advance-family/d8-advance.html),
  [Bruker M4 Tornado](https://www.bruker.com/m4tornado),
  [Hitachi FT160 page](https://www.hitachi-hightech.com/global/en/products/analytical-systems/coatings/ft160.html),
  [UK Contracts Finder (Exeter micro-XRF)](https://www.contractsfinder.service.gov.uk/notice/97bdd9d5-5708-472c-8dce-4290ddc45d9f),
  [LADD SQM-160](https://www.laddresearch.com/sqm-160-film-thickness-monitor),
  [Ideal Spectroscopy SQC-310C](https://idealspectroscopy.com/Inficon-Inc-SQC-310C-Deposition-Controller/pp/P1013557),
  [IdealVac crystals](https://www.idealvac.com/en-us/pp/P1013569),
  [Inficon crystal catalog 2021 (IdealVac)](https://www.idealvac.com/files/manuals/Inficon_thin_film_crystal-catalog-2021.pdf),
  [photonics.com crystal-life article](https://www.photonics.com/Article.aspx?AID=15653),
  [RSC Analyst RBS article](https://pubs.rsc.org/en/content/articlehtml/2015/an/c4an02316a),
  [NPL eprint 4108 (Seah CCQM)](https://eprintspublications.npl.co.uk/4108/),
  [Colnatec (expired TLS certificate)](https://www.colnatec.com/),
  [Rigaku XRR course PDF at UC (expired TLS certificate)](https://www.eng.uc.edu/~beaucag/Classes/Characterization/ReflectivityLab/X-ray%20thin-film%20measurement%20techniques_V_X-ray%20reflectivity%20measurement.pdf).
  Gone (404): NIST GI-XRF presentation [S80], NIST XRR tutorial PDF
  (https://www.nist.gov/document/tu-24-2pdf), PTB step-height page [S71], VLSI datasheet copy [S72],
  Rigaku SmartLab polymer XRR note [S30]. J-STAGE returned 502 [S75].

## Sources

All read 2026-12-12. Kind of source in brackets.

1. Bruker, DektakXT Specifications, B516 Rev. A1 (2011), copy at Caltech MMRC. https://mmrc.caltech.edu/DektakXT/Manuals/DektakXT%20specifications.pdf [maker spec sheet]
2. Bruker, Dektak Pro product page. https://www.bruker.com/en/products-and-solutions/test-and-measurement/stylus-profilometers/dektak-pro.html [maker page]
3. Bruker, AN-579 Performing Step Metrology with Dektak Stylus Profilers. https://bruker.com/en/products-and-solutions/test-and-measurement/stylus-profilometers/resource-library/an-579-performing-step-metrology-with-dektak-stylus-profilers.html [maker app note]
4. KLA-Tencor, P-7 Stylus Profiler specifications, PS-P7-07/13 (2013), copy at Atatürk University. https://daytam.atauni.edu.tr/wp-content/uploads/2021/02/brosur-profilometre.pdf [maker spec sheet]
5. KLA, Tencor P-17 Product Specifications, Rev 3 2020-12-18, copy at EPFL CMI. https://www.epfl.ch/research/facilities/cmi/wp-content/uploads/2023/11/P-17_Spec_Sheet.pdf [maker spec sheet]
6. EPFL CMI, KLA Tencor D600 equipment page. https://www.epfl.ch/research/facilities/cmi/equipment/metrology/kla-tencor-d600/ [university facility page]
7. UT Dallas research cores, KLA Alpha-Step stylus profiler page. https://cores.research.utdallas.edu/?p=20366 [university facility page]; D-600 "5Å on a 1µm step" from AZoNano equipment listing https://www.azonano.com/equipment-details.aspx?EquipID=401 [third-party listing, snippet]
8. NIST CNST, Dektak XT stylus profilometer page. https://www.nist.gov/node/413396 [government facility page]
9. Ideal Spectroscopy, Bruker DektakXT-Advanced (DXT-A) listing, $75,350. https://www.idealspectroscopy.com/Characterization-Tools/pl/1284-1292 [distributor listing, snippet; direct fetch 403]
10. ASU Core Facilities, Profilometer - Stylus (Bruker Dektak XT) rates. https://cores.research.asu.edu/materials/equipment/profilometer-stylus-bruker-dektak-xt [university recharge rates]
11. WPI Lab Equipment, KLA stylus profilometer (Alpha-Step D600) rates. https://labequipment.wpi.edu/kla-stylus-profilometer [university recharge rates, snippet]
12. Noda S., Sugime H., Osawa T., Tsuji Y., Chiashi S., Murakami Y., Maruyama S., "A simple combinatorial method to discover Co-Mo binary catalysts that grow vertically aligned single-walled carbon nanotubes," Carbon 44(8), 1414-1419 (2006); author copy https://www.photon.t.u-tokyo.ac.jp/~maruyama/papers/05/NodaCoMo.pdf [paper]
13. Sugime H., Noda S., Maruyama S., Yamaguchi Y., "Multiple 'optimum' conditions for Co-Mo catalyzed growth of vertically aligned single-walled carbon nanotube forests," Carbon (author copy, 2008). https://www.photon.t.u-tokyo.ac.jp/~maruyama/papers/08/SugimeCarbon.pdf [paper]
14. Yetik G. et al., "Ultrathin, sputter-deposited, amorphous alloy films of ruthenium and molybdenum," Surf. Coat. Technol. 445, 128729 (2022). doi:10.1016/j.surfcoat.2022.128729; arXiv:2204.04126 [paper]
15. Used-equipment listings, for context only (no new prices found): eBay KLA Tencor Alpha Step 500 at $1,596.72 and P-10 at $5,500 https://www.ebay.com/p/1026984908 , https://www.ebay.com/itm/196961198128 ; CAE listings https://caeonline.com/buy/wafer-testing-and-metrology/kla-tencor-prometrix-alpha-step-d500/9249611 [used-equipment listings, snippets]
16. Rigaku, "How Much Does an X-ray Diffractometer Cost?" (10 Dec 2025). https://rigaku.com/products/x-ray-diffraction-and-scattering/xrd/learning/blog/how-much-does-xrd-cost [maker blog]
17. Rigaku, SmartLab SE product page. https://www.rigaku.com/products/xrd/smartlab-se [maker page]
18. NIST CNST, NanoFab tool: Rigaku SmartLab X-ray diffraction. https://www.nist.gov/laboratories/tools-instruments/nanofab-tool-rigaku-smartlab-x-ray-diffraction [government facility page]
19. Rigaku, B-XRD2030 Evaluation of uniformity of thin film thickness by X-ray reflectivity mapping. https://rigaku.com/products/x-ray-diffraction-and-scattering/xrd/application-notes/b-xrd2030-uniformity-thin-film-thickness [maker app note]
20. Rigaku, MiniFlex product page. https://rigaku.com/products/x-ray-diffraction-and-scattering/xrd/miniflex [maker page]
21. Bruker, D8 DISCOVER product page. https://www.bruker.com/en/products-and-solutions/diffractometers-and-x-ray-microscopes/x-ray-diffractometers/d8-discover-family/d8-discover.html [maker page]; D8 ADVANCE page blocked (see gaps)
22. Bruker, D2 PHASER URL, which now shows the D6 PHASER page. https://www.bruker.com/en/products-and-solutions/diffractometers-and-x-ray-microscopes/x-ray-diffractometers/d2-phaser.html [maker page]
23. Malvern Panalytical, Empyrean product page. https://www.malvernpanalytical.com/en/products/product-range/empyrean-range/empyrean [maker page]
24. Malvern Panalytical, X'Pert3 MRD product page. https://www.malvernpanalytical.com/en/products/product-range/xpert3-range/xpert3-mrd [maker page]
25. Malvern Panalytical, Aeris X-ray reflectometry page. https://www2.malvernpanalytical.com/Aeris/X-ray-reflectometry [maker page]; launch webinar W260707 https://www.malvernpanalytical.com/en/learn/events-and-training/webinars/w260707-aeris-xrr [maker page, snippet]
26. Malvern Panalytical, AN260605 X-ray Reflectometry (XRR) on the Aeris diffractometer (5 June 2026). https://www.malvernpanalytical.com/en/learn/knowledge-center/application-notes/AN260605-xrr-aeris-thin-film [maker app note]
27. Fraunhofer IST, X-ray reflectometry (XRR) service page. https://www.ist.fraunhofer.de/en/expertise/analytics-testing-technology/xrr.html [research institute service page]
28. UT Austin LASE wiki, Rigaku XRD page (SmartLab XRR procedure). https://cloud.wikis.utexas.edu/wiki/spaces/LASEWiki/pages/116490372/Rigaku+XRD [university facility wiki]
29. LUMS Central Labs, SmartLab SE XRD and XRR rate list (July 2025). https://centrallab.lums.edu.pk/sites/default/files/2025-07/SmartLab%20SE%20XRD%20%26%20XRR%20Download%20Rate%20List_0.pdf [university rate sheet]
30. Rigaku SmartLab application note, polymer film on Si fitted at 1.282 nm (one of the notes under https://rigaku.com/applications/bytes/xrd/smartlab/ ; the URL tried, .../244980100, returned 404) [maker app note, snippet]
31. Das A., Singh S. D., Choudhari R. J., Rai S. K., Ganguli T., "Data reduction procedure for correction of geometrical factors in the analysis of specular x-ray reflectivity of small samples," arXiv:1804.00839 (2018). https://arxiv.org/abs/1804.00839 [paper, abstract]
32. US7406153B2, "Control of X-ray beam spot size." https://patents.google.com/patent/US7406153 [patent, snippet]
33. Hönicke P. et al., "Reference-free GIXRF-XRR as a methodology for independent validation of XRR on ultrathin layer stacks and a depth-dependent characterization," J. Vac. Sci. Technol. A 37, 041502 (2019). doi:10.1116/1.5094891; arXiv:1903.01196 [paper, abstract]
34. DTIC AD1025169, Texas State University final report on a Rigaku SmartLab acquisition. https://apps.dtic.mil/sti/pdfs/AD1025169.pdf [government report; blocked 403]
35. IUCr Newsletter 16(1), "Reproducibility in X-ray reflectometry." https://www.iucr.org/news/newsletter/volume-16/number-1/reproducibility-in-x-ray-reflectometry [news article; blocked 403]
36. Helmut Fischer, FISCHERSCOPE X-RAY XDV-SDD product page. https://helmut-fischer.com/products/xrf-instruments/fischerscope-x-ray-xdv-sdd [maker page]
37. Helmut Fischer, FISCHERSCOPE X-RAY XDV-µ data sheet. https://xdv.helmut-fischer.com/files/data-sheet/TDS_XDV-%C2%B5_1007435_en.pdf [maker spec sheet]
38. Helmut Fischer, SDD vs proportional counter on Au/Pd PCB coatings (page "measure thin gold and palladium coatings on PCBs"; the Japanese version fetched did not show the table). https://www.helmut-fischer.com/ja/measure-thin-gold-and-palladium-coatings-on-pcbs [maker app page, snippet]
39. Machineseeker, used Fischerscope X-RAY XDL 230 listing. https://www.machineseeker.com/helmut+fischer-xdl+230/i-23380858 [used-equipment listing, snippet]
40. Bruker, M4 TORNADO product page (bot check on fetch); "<20 µm" spot and XMethod "up to 12 layers" from search snippets. https://www.bruker.com/m4tornado [maker page, snippet]
41. University of Queensland CMM, Bruker M4 Tornado micro-XRF page. https://cmm.centre.uq.edu.au/node/2905 [university facility page]
42. University of Copenhagen contract award, "Acquisition of a M4 Tornado microXRF," published 21 Jan 2022 (award decision 21 Sep 2021). https://www.electronic-supply.dk/procurement/view/148872/acquisition_of_a_m4_tornado_microxrf [award notice via tender aggregator]
43. Hitachi High-Tech Analytical Science, FT160 brochure (2020). https://hha.hitachi-hightech.com/assets/uploads/assets/uploads/documents/FT160_Brochure_EN.pdf [maker brochure]; FT160 product page blocked (see gaps)
44. Hitachi EA6000VX: LabWrench listing https://www.labwrench.com/equipment/32186/hitachi-high-sensitivity-xrf-analyzer-ea6000vx and Hitachi technical report XRF091e https://www.hitachi-hightech.com/file/global/pdf/products/science/appli/ana/xrf/TechnicalReport_XRF091e.pdf [listing and maker report, snippets]
45. Thermo Fisher Scientific, AN41918 Analysis of Coatings and Layers using the ARL QUANT'X EDXRF Spectrometer (2018). https://documents.thermofisher.com/TFS-Assets/CMD/Application-Notes/an-41918-ms-arl-quantx-coatings-layers-an41918-en.pdf [maker app note]
46. Thermo Fisher Scientific, poster PO41389 air filter analysis by EDXRF (ARL QUANT'X vs EPA IO-3.3). https://documents.thermofisher.com/TFS-Assets/MSD/posters/XRF-PO41389-air-filter-analysis-EDXRF.pdf [maker poster]
47. Rigaku, NEX DE VS product page. https://rigaku.com/products/xrf-spectrometers/edxrf/nex-de-vs [maker page, snippet]
48. Rigaku, Application Note RSMD-20101831 "Ultrathin Ru thickness measurement" (ONYX 3000), April 2025. https://rigaku.com/hubfs/2024%20Rigaku%20Global%20Site/Resource%20Hub/Applications%20Library/PDF/152759311134.pdf?hsLang=en [maker app note]
49. Evident, Vanta handheld XRF FAQ. https://ims.evidentscientific.com/en/insights/vanta-handheld-xrf-frequently-asked-questions [maker FAQ]
50. Evident, "Through Thick and Thin: Using XRF to Measure Coating Thickness" https://ims.evidentscientific.com/en/insights/xrf-coating-method-thickness and Vanta GX page https://ims.evidentscientific.com/en/products/xrf-analyzers/vanta-gx [maker pages, snippets]
51. Bruker, S1 TITAN handheld XRF page. https://bruker.com/en/products-and-solutions/elemental-analyzers/handheld-xrf-spectrometers/S1-TITAN.html [maker page, snippet]
52. "Thin Films Characterization by Ultra Trace Metrology," AIP Conf. Proc. 931, 178 (2007). https://www.osti.gov/biblio/21032711-thin-films-characterization-ultra-trace-metrology [paper abstract, snippet]
53. INFICON, SQM-160 Multi-Film Rate/Thickness Monitor product page. https://www.inficon.com/en/products/thin-film-technology/sqm-160 [maker page]
54. INFICON, SQC-310 product page. https://inficon.com/en/products/thin-film-technology/sqc-310 [maker page]
55. INFICON, IC6 product page. https://www.inficon.com/en/products/thin-film-technology/ic6 [maker page]
56. INFICON, Cygnus 2 product page. https://www.inficon.com/en/products/thin-film-technology/cygnus-2 [maker page]
57. INFICON, IMM-200 product page https://www.inficon.com/en/products/thin-film-technology/imm-200 and brochure (2021) https://www.inficon.com/media/3564/download/IMM%20200%20Brochure_US_2021_FNLweb.pdf?latest=1 [maker page and brochure]
58. INFICON, STM-2 USB Thin Film Rate/Thickness Monitor page. https://inficon.com/en/products/thin-film-technology/thickness-monitor-stm-2-usb-thin-film-rate [maker page]
59. INFICON, Quartz Monitor Crystals page. https://www.inficon.com/en/products/thin-film-technology/quartz-monitor-crystal [maker page]
60. INFICON, application note "Care and Handling of Quartz Crystals" (2022), copy at Pitt. https://www.sharedfacilities.pitt.edu/sites/default/files/assets/InficonCrystals.pdf [maker app note]
61. INFICON, Auto-Z application note ciad91a1-a (2008). https://www.inficon.com/media/4704/download/ciad91a1-a%20Auto-Z%20Application%20Note.pdf [maker app note]; theory: "Improving the accuracy of a quartz crystal microbalance with automatic determination of acoustic impedance ratio," Rev. Sci. Instrum. 62(8), 2026-2033 (1991) [paper]
62. Neyco, "Materials: Quartz microbalance" density and acoustic impedance table. https://www.neyco.fr/uploads/media/category/0001/03/Materials-N-Quartz-microbalance.pdf [distributor technical table]
63. LADD Research, SQM-160 listing, $4,295. https://www.laddresearch.com/sqm-160-film-thickness-monitor [reseller listing, snippet; direct fetch 403]
64. Ideal Spectroscopy, INFICON SQC-310C (SQC310C-4-R-1) listing. https://idealspectroscopy.com/Inficon-Inc-SQC-310C-Deposition-Controller/pp/P1013557 [reseller listing, snippet; direct fetch 403]
65. Ideal Vacuum / Ideal Spectroscopy, INFICON STM-2 USB listing. https://idealvac.com/en-is/Inficon-Inc-STM-2-USB-Thin-Film-Rate/pp/P1013558 [reseller listing, snippet, undated]
66. Ideal Vacuum, INFICON 008-010-G10 6 MHz gold crystals, 10 pack. https://www.idealvac.com/en-us/pp/P1013569 [reseller listing, snippet; direct fetch 403]
67. US5233261A, "Buffered quartz crystal," Leybold Inficon, 1993. https://patents.google.com/patent/US5233261 [patent]; "<2000 Å" for high-stress dielectrics from a photonics.com article https://www.photonics.com/Article.aspx?AID=15653 [trade article, snippet; blocked 403]
68. Colnatec Eon-ID launch press release (Nov 2014). https://www.pr.com/press-release/591747 [news, snippet]; maker site https://www.colnatec.com/ failed (expired TLS certificate)
69. Vorburger T. et al., "Calibration of 1 nm SiC step height standards," Proc. SPIE 7638 (2010); NIST record https://www.nist.gov/node/595926 [paper record]
70. NPL, surface texture and step height calibration standards page. https://npl.co.uk/products-services/dimensional/surface-texture-calibration-standards [national lab service page]
71. PTB, "Reduction of measurement uncertainty of step height and etching depth calibration down to 0.3 nm." https://www.ptb.de/cms/en/ptb/fachabteilungen/abt5/fb-52/ag-523/reduction-of-measurement-uncertainty-of-step-height-and-etching-depth-calibration-down-to-03-nm.html [national lab page, snippet; now 404]
72. VLSI Standards, quartz step height standards datasheet (2012 revision), formerly at https://www.cd6.upc.edu/content/cd6_upload/big/201802150958233633446565a854baf5885e.pdf (now 404); maker site https://www.vlsistandards.com/ rendered empty [maker datasheet, snippet]
73. AppNano, Step Height Standard price page. https://www.appnano.com/step-height-standard [maker price list]
74. Seah M. P. et al., "Critical review of the current status of thickness measurements for ultrathin SiO2 on Si, Part V: Results of a CCQM pilot study," Surf. Interface Anal. 36, 1269-1303 (2004). doi:10.1002/sia.1909 [paper; abstract via snippets]
75. Seah M. P., review in J. Surf. Anal. 28(3), S22 (2022). https://www.jstage.jst.go.jp/article/jsa/28/3/28_S22/_article/-char/en [paper, snippet; fetch returned 502]
76. Eurofins EAG Laboratories, Rutherford Backscattering Spectrometry (RBS) Services, M-062922 Rev. 05.05.25. https://www.eag.com/wp-content/uploads/2025/05/M-062922-Rutherford-Backscattering-Spectrometry_w.pdf [commercial lab brochure]
77. University at Albany Ion Beam Laboratory, usage fees (no date shown). https://www.albany.edu/ion-beam-lab/usage-fees [university rate sheet]
78. Measurlabs, RBS measurement https://measurlabs.com/products/rbs-rutherford-backscattering-spectrometry/ and RBS express https://measurlabs.com/products/rbs-rutherford-backscattering-spectrometry-express/ [commercial lab price pages; express page snippet]
79. Ion beam analysis interlaboratory uncertainty (about 1%, k = 1, traceable to an Sb-implanted reference): University of Surrey IBAQA manuscript https://www.surrey.ac.uk/ati/ibc/files/IBAQA-AnalChem_Submitted.pdf and RSC Analyst article https://pubs.rsc.org/en/content/articlepdf/2015/an/c4an02316a [papers, snippet; which of the two carries the quote was not verified]
80. NIST-hosted presentation on grazing-incidence XRF for ultrathin films (1% 1σ in 20 s on 2 Å Pt and Co, 8 Å Ru). https://www.nist.gov/document/44wangpdf [conference presentation, snippet; now 404]
