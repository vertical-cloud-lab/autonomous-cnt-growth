# What BYU already has for thin-film thickness and CNT forest imaging

Research note for the autonomous CNT growth instrument (Fe 0.5 to 3 nm on about 10 nm Al2O3 on Si).
All sources were read 2026-12-12. Source ids [S1] to [S37] are in the numbered list at the end.

**How to read the evidence.** BYU's own facility sites (`cleanroom.byu.edu`, `microscopy.byu.edu`,
`scholarsarchive.byu.edu`) refused plain fetches from the runner (HTTP 403 or timeouts). For those pages
this note relies on (a) the cleanroom's legacy mirror at `cleanroom.groups.et.byu.net`, which still
serves pages with a "Copyright 1994-2009" footer, and (b) search-engine snippets of the current pages.
Snippet evidence is marked "(snippet)". Numbers from snippets, especially the EMF rate table, need one
check through the lab Pi before they go into the proposal or budget. Thesis evidence comes from PDFs on
`physics.byu.edu/docs/thesis/`, which were readable. The web search budget for this run ran out before
the Physics and Chemistry X-ray and XPS questions (item 3) could be searched, so those remain open (see Gaps).

## 1. Instrument table

Rates: "CMPS rate" means the college-subsidized rate the EMF pricing page gives for the Colleges of
Computational, Mathematical and Physical Sciences, Engineering, and Life Sciences [S16]. Physics and Astronomy
sits in the first of these (general knowledge, not checked in this session).

| Facility | Instrument (make, model) | What it measures that matters here | Access and rate | Source | How current |
|---|---|---|---|---|---|
| IML (cleanroom) | Ellipsometer, Gaertner Scientific 1169-AK (manufactured July 1988); manual null ellipsometer, 70 deg angle of incidence | Thickness and index of transparent single- or double-layer dielectric films on Si. The site's calculator only covers 50 to 250 nm and n = 1.3 to 2.11, so as supplied it does not serve 10 nm Al2O3 or 0.5 to 3 nm Fe | IML training (see IML access row); no rate published | [S3], [S4] (snippet) | Legacy page (c. 2009); current page (2026 snippet) still names the 1169-AK |
| IML | Filmetrics F20 film measurement system (model no. 205-0135), 400 to 1000 nm reflectometer | Thickness only: 150 A to 50 um; n and k need at least 1000 A; "any smooth, transparent or thin film with minimal light absorption". 10 nm Al2O3 is below the stated minimum; Fe (absorbing) is not covered. The Davis group used it for barrier-layer thickness in 2008 [S21] | IML training; no rate published | [S7], [S21] | Legacy page (c. 2009); current page (2026 snippet) |
| IML | Nanospec AFT Model 210 (Nanometrics), grating spectrometer reflectometer, 370 to 800 nm, spots 50/25/5 um | 100 to 500,000 A (0.01 to 50 um) with known index. 10 nm Al2O3 sits at the bottom of the range; Fe not covered | IML training; no rate published | [S8] (snippet), [S2] | 2026 snippet; also on the c. 2009 list |
| IML | Stylus profilometer, Tencor Instruments Alpha-Step 200 | Etch depth, film thickness, roughness. Ranges 1000 to 1000k (A); vertical resolution listed as "50" (unit garbled, likely A), scan 2.5 to 3 mm. Too coarse for 0.5 to 3 nm Fe; a stylus would crush a CNT forest | IML training; no rate published | [S5], [S1] (snippet) | Legacy page (c. 2009); still on current list (2026 snippet) |
| IML | 3D optical profiler, "Zeta-20" running Zeta 3D software (maker Zeta Instruments, now KLA; inferred from model name) | Non-contact true-color 3D surface and step height. Candidate for forest height and coupon flatness; not shown to work on black CNT forests | IML training; no rate published | [S6] (snippet) | 2026 snippet of current page |
| IML | Metricon prism coupler; Leica optical microscope (5x to 100x, digital camera); four-point probe | Prism coupler is for thick films, not nm layers. The microscope is the routine lift-off check the group already uses [S25] | IML training | [S2] | c. 2009 list |
| IML | E-beam evaporator, Denton Vacuum, with Inficon deposition monitor (quartz crystal, thickness and rate, tooling factor) | The group's usual Al2O3 barrier tool [S21], [S25], [S26]. Page lists allowed materials as Ni, SiO2, Al, Au, Cr, Ti, SnO2, Ge and says "Do NOT deposit anything containing iron." Al2O3 is not on that list, yet theses report it; all depositions need faculty approval | IML training plus faculty approval per deposition; no rate published | [S9], [S9b] (snippet) | Legacy page (c. 2009); iron ban still on the current page (2026 snippet) |
| IML | E-beam evaporator, "TEMlab", Inficon controller (crystal life under Sensor Info) | Same allowed list and same iron ban as the Denton; start at 5e-6 Torr or lower | IML training | [S10] (snippet) | 2026 snippet |
| IML | Thermal evaporator, CHA Industries CHA-600, three sources, "XTM/2" deposition monitor (quartz crystal), 18 wafers, substrate heat 0 to 540 C | Ag, Au, Al, Ni, Cr (Cu in the quick table); maximum 1500 nm. No iron listed (and no explicit ban). The table gives Cr Z-ratio 0.305 | IML training | [S11] | Legacy page (c. 2009); the current list describes the thermal evaporator as "multi-boat" Au and Al (2026 snippet [S1]) |
| IML | Quartz-crystal practice notes (metal deposition page) | Tooling factor is set by a test deposition of about 1000 to 5000 A measured beside the sensor; rate oscillation means a crystal needs replacing | n/a | [S12] (snippet) | 2026 snippet |
| IML | Denton sputtering machine | W, silicon nitride, SiO2, Cr. No Al2O3 target listed | IML training | [S2], [S1] (snippet) | c. 2009 list and 2026 snippet |
| IML | PECVD 1 to 3, Bruce tube furnace, RTA; Karl Suss MA150 aligner; Heidelberg DWL 66FS laser mask writer | Lithography for catalyst patterning (the group uses the MA150 [S25]) | Mask writing: "$55.00 per mask", plus "$1.5 per hour" with the 2mm/2mmHQ head | [S2], [S14] (snippet) | c. 2009 list; mask price 2026 snippet |
| IML | No ALD, AFM or SEM appears on either equipment list seen | | | [S1] (snippet), [S2] | 2026 snippet; c. 2009 |
| IML access (all rows) | "Integrated Microfabrication Lab", a class 10 cleanroom in Electrical and Computer Engineering; serves "on-site BYU users" and outside researchers | | Online safety tutorials (general, solvent, acid with HF; on Workday, about 3 hours), then a 3-hour in-lab training (2nd and 4th Thursdays, 1 to 4 p.m.), then ID card activation and the scheduler. **No hourly rates found** on any readable page | [S13], [S13b] (snippet), [S15], [S15b] (snippet) | Legacy access page (c. 2009); 2026 snippets |
| EMF | SEM, FEI Verios G4 UC | High-resolution SEM. The group's current CNT forest SEM: cleaved forest cross sections at 500 V [S26]; collimators [S30], [S31] | CMPS rate $30/h; standard unassisted $80/h; off-campus users pay $105/h plus $300/h staff assistance (verified through the lab Pi) | [S16], [S18] (snippet), [S26], [S30], [S31] | Rates: 2026 snippet. Use: 2018 to 2025 theses |
| EMF | SEM, Apreo (FEI/Thermo Fisher; variant not stated) | General SEM; no CNT use found | CMPS $30/h; standard $80/h (verified) | [S16], [S18] (snippet) | 2026 snippet |
| EMF | FIB-SEM, FEI Helios NanoLab 600 | Cross sections of forests, catalyst and interface; TEM lamellae | CMPS $30/h; standard $100/h (verified) | [S16], [S18] (snippet) | 2026 snippet |
| EMF | TEM, FEI Tecnai TF20 (STEM mode used) | CNT walls and diameters, Fe particle sizes, Al2O3 nuclei on CNTs [S26] | CMPS $30/h; standard $150/h (verified) | [S16], [S26] | Rate 2026 snippet; use 2018 |
| EMF | EDS: on the SEM used in 2018 [S26]; EDAX EDS on the XL30 [S27]. EBSD: not found | Elemental maps (Al, Fe, C) | as above | [S26], [S27] | 2018 |
| EMF | Sample preparation: a JEOL cross-section polisher (spec sheet for IB-19520CCP / IB-19530CP / IB-10500HMS) and a Quorum Q150T S/E/ES coater manual are hosted on the EMF site | Ion-polished cross sections; conductive coating | Not stated | [S19] (search titles only) | 2026 search result titles; ownership implied, not confirmed |
| EMF access (all rows) | Operating cost "approximately $300/hour", partly subsidized by BYU; on-campus users are not charged extra for staff help | | Basic SEM operator training is charged at about 6 microscope hours if urgent and individual; group training is free for BYU students, faculty and staff; outside users about 7 hours at the staff-assisted rate. **Sample size limits not found** | [S16], [S17] (snippets) | 2026 snippets |
| BYU (location not stated) | FEI XL30 S-FEG ESEM with EDAX EDS and a Nabity NPGS e-beam lithography add-on | SEM and EDS of CNT samples (2018) | Not stated | [S27], [S29] | 2018; not on the 2026 EMF list seen, may be retired |
| Physics (Allred group) | Spectroscopic ellipsometer, J.A. Woollam "M2000 variable-angle, spectroscopic ellipsometer with photon energies of 1.2 - 7 eV", VASE software | Measured 20 nm Al plus 9 nm AlF3 stacks. The best BYU tool found for 10 nm Al2O3 and, with a model, 0.5 to 3 nm Fe | Group instrument; access by arrangement (not published) | [S28] | Dec 2018 |
| Physics (Allred group) | Thermal evaporator, Denton DV-502A, two sources, rotating stage, Inficon quartz crystal monitor | Thickness set by QCM | Group instrument | [S28] | Dec 2018 |
| Physics (Davis and Vanfleet group) | Thermal evaporator: cryopumped bell jar with an Inficon crystal monitor (SOP); "custom built" (2025) | The group's Fe tool. Iron program: density 7.200, Z-ratio 0.305, tooling 63.0; 1 to 5 A/s; base about 2e-6 Torr after about 120 min | Group instrument | [S30] App. pp. 70-74, [S31] | 2022 SOP; 2025 use |
| Physics (Davis group; tool not named) | Alumina sputtering: "UHV sputtering" (2025), "reactively sputter coated" (2022) | 50 to 70 nm Al2O3 barrier | Group or department | [S30], [S31] | 2022, 2025 |
| Physics (Vanfleet-chaired thesis; location not stated) | ALD, Kurt J. Lesker ALD-150LX (6 in. substrate heater to 500 C; TMA/water Al2O3) | ALD Al2O3. The same thesis cites Amama et al. that ALD Al2O3 gave a much lower CNT growth rate than e-beam or sputtered Al2O3 [S26, sec. 2.1] | Not stated | [S26] | 2018 |
| BYU (location not stated) | AFM, "Dimension 3100" (Digital Instruments/Veeco line; maker inferred), tapping mode | Step height of a 10 nm film; earlier group AFM (model not named) measured Fe catalyst thickness [S21] and imaged 0.6 nm Fe on 10 and 30 nm Al2O3 [S22] | Not stated | [S29], [S21], [S22] | 2018 (Dimension 3100); 2008, 2011 |
| Physics, Chemistry | X-ray reflectivity (X'Pert MRD, SmartLab or similar), XRF, XPS | **Not verified** in this session | | | Gap |

## 2. The Davis group's catalyst practice (CNT-M)

**Summary.** Since 2008 the group has used the same CNT-M sequence: an Al2O3 barrier on Si (20 to 50 nm by
e-beam evaporation in a Denton, moving to 50 to 70 nm sputtered by 2022), photolithography (AZ3330,
AZ3312 or AZ nLOF 2020; Karl Suss MA150), 2 to 7 nm Fe by resistive thermal evaporation with a quartz
crystal monitor, then lift-off in Microposit 1165 or NMP with sonication. Iron is not deposited in the
IML e-beam evaporators, which ban it. Fe thickness is set by the QCM. It was cross-checked by AFM step
height (2008, 2012) and by stylus profilometer (2008). Barrier thickness was checked with the
Filmetrics F20 and TEM (2008). None of the theses read here used ellipsometry or X-ray reflectivity on
the catalyst stack. Growth is at atmospheric pressure in a 1-inch quartz tube at 750 C with H2 and
C2H4 [S25], [S26], [S30].

| Year, work | Al2O3 (method) | Fe (method) | How thickness was set or checked | Patterning |
|---|---|---|---|---|
| 2008, Hutchison senior thesis [S20] | 30 nm, e-beam; series 0.8 to 71 nm | 4 nm thermal (7 nm in Fig. 2.1); series in one run by stepping the shutter | Profilometer on patterned Fe (with a caveat) | Photolithography, lift-off |
| 2008, Turner senior thesis [S21] | 20 nm, Denton e-beam | 2 nm (barrier study); 1 to 15 nm series; thermal | Filmetrics F20 plus TEM (barrier); tapping-mode AFM (Fe) | Photolithography, lift-off |
| 2010, Hutchison et al., JMEMS [S32] | Not read (IEEE page blank, ResearchGate 403) | Not read | Not read | Patterned forests (abstract) |
| 2011, Song PhD dissertation [S22] | E-beam; 10 vs 30 nm compared by AFM | Thermal; 2 to 4 nm; 0.6 nm on AFM test films | AFM images | Photolithography, lift-off |
| 2012, Hansen honors thesis [S23] | 30 nm, e-beam | 6 nm, thermal | QCM, verified by AFM | Photolithography, lift-off |
| 2013, Kanyal et al., JVST B [S33] | Not in abstract | 4 to 18 nm in 2 nm steps | Not in abstract | Microfabricated TLC plates |
| 2014, Brown senior thesis [S24] | 30 nm, e-beam | 6 nm, thermal | Not stated | Photolithography, lift-off |
| 2016, A. Davis senior thesis [S25] | 30 nm, Denton e-beam | 4 to 7 nm, thermal | Not stated | AZ nLOF 2020, MA150 CC, lift-off |
| 2018, Kane MS thesis [S26] | 50 nm, Denton e-beam | 4 nm, resistive thermal (cryopumped) | Not stated | AZ3330, lift-off in NMP |
| 2018, Baird senior thesis [S27] | E-beam | 4 nm, thermal | Not stated | AZ3330 in a class 10 cleanroom, NMP lift-off |
| 2022, Westover PhD dissertation [S30] | 50 to 70 nm, (reactive) sputtering | 4 nm, thermal | Inficon QCM (SOP, Table 1) | AZ3330, NMP lift-off |
| 2025, Kemper senior thesis [S31] | 50 nm, "UHV sputtering" | 4 nm, "custom built thermal evaporator" | Not stated | AZ3330, NMP lift-off |

**Methods sentences (each 25 words or fewer, quoted as written).**

- [S20] sec. 2.2.1, p. 7: "30 nm of alumina (Al2O3) is deposited by electron-beam evaporation onto the substrate at a pressure of 30 µTorr or lower."
- [S20] sec. 2.2.1, p. 7: "Next, 4 nm of iron is deposited by thermal evaporation at a pressure of 4 µTorr or lower."
- [S20] sec. 2.2.1, p. 7: "the developing process (35 seconds in AZ 300 MIF developer) results in a reduction in the alumina thickness of about 3 nm"
- [S20] sec. 2.2.1, p. 7: "This is important to know when trying to measure the thickness of the patterned Fe film by profilometer"
- [S20] sec. 2.2.1, p. 8: "Several Fe thicknesses were deposited on different samples in the same run, by incrementally opening the shutter."
- [S20] sec. 2.2.2, p. 8: "Below an alumina thickness of about 4 nm, there is no vertically-aligned growth observed"
- [S21] sec. 2.1, p. 5: "Alumina (20 nm) and titanium (34 nm) were deposited with a Denton Vacuum E-beam Evaporator."
- [S21] sec. 2.1, p. 5: "Barrier layer thickness' were determined by a combination of a Filmetrics F20 Film Measurement System and post-growth TEM imaging."
- [S21] sec. 2.2, p. 6: "For the Fe catalyst thickness experiment, 1 nm to 15 nm of Fe was deposited on the samples also using a thermal evaporator."
- [S21] sec. 2.4, p. 7: "AFM was used in tapping mode to characterize the Fe catalyst surface ... and to measure the thickness of Fe catalyst layers."
- [S21] sec. 1.5, p. 4: "A Fe thickness of 2 nm was determined to be optimal for stable, repeatable VACNT structures."
- [S22] sec. 2.2, p. 16: "A thin film of alumina is deposited ... using an e-beam evaporator, and then a thin film of iron is deposited ... using a thermal evaporator."
- [S22] sec. 2.2, p. 16: "the VACNT growth is good in either speed or orientation when the alumina film thickness was over 10 nm"
- [S23] sec. 2.2, p. 9: "we verified the thickness indicated by the thermal evaporator's crystal monitor using atomic force microscopy"
- [S25] sec. 2.1.1, p. 6: "A 30 nm barrier layer of alumina is deposited onto a silicon wafer using a Denton Vacuum E-beam Evaporator."
- [S25] sec. 2.1.3, p. 7: "For the CNT-M process, a 4-7 nm thick iron film is deposited on top of the photoresist using thermal evaporation."
- [S25] sec. 2.1.3, p. 7: "The remaining photoresist is lifted off by placing in a bath of Microposit 1165 or NMP."
- [S26] sec. 2.1, p. 5: "50 nm of Al2O3 were deposited on a (100) silicon wafer by e-beam evaporation (Denton Vacuum)."
- [S26] sec. 2.1, p. 6: "4 nm of iron were then deposited by resistive thermal evaporation (cryopumped system)."
- [S27] sec. 2.2, p. 10: "A thin film of iron (4nm) is deposited by thermal evaporation."
- [S30] sec. 2.2, p. 11: "CNT growth substrates were prepared by sputtering 50-70 nm of alumina on single-crystal silicon wafers"
- [S30] sec. 2.2, p. 11: "Using a thermal evaporator, 4 nm of iron was deposited onto the patterned photoresist."
- [S30] App. SOP, p. 74: "Wait until the INFICON monitor reads the desired thickness, usually around 0.020 kÅ (this is going to be 2 nm), then CLOSE the SHUTTER."
- [S31] sec. 2.1, p. 3: "Silicon and fused silica wafers were sputtered with 50nm of Al203 at UHV sputtering."
- [S31] sec. 2.1, p. 3: "Four nm of iron was then deposited by a custom built thermal evaporator."
- [S33] abstract: "The iron catalyst was deposited at thicknesses ranging from 4 to 18 nm in increments of 2 nm."

**One thing to check.** The 2022 SOP's crystal-monitor entry for iron is density 7.200 and Z-ratio 0.305 [S30, Table 1, p. 74].
Iron's density is 7.874 g/cm3 [S36], and 0.305 is the chromium Z-ratio in the IML thermal evaporator table [S11].
If the 63% tooling factor was not calibrated against iron itself, the displayed Fe thickness reads about 9% high
(7.874 / 7.200 = 1.09), so a "4 nm" film would be closer to 3.7 nm. It is a small error next to the 2 to 7 nm
spread between theses, but it matters for a 0.5 to 3 nm study. Ask how the tooling factor was set.

**Useful precedent for an autonomous instrument.** In 2008 the group already made one-run Fe thickness
series by stepping the shutter, and an Al2O3 series of 0.8 to 71 nm on one wafer by shadow masking [S20, p. 8].
A 2025 senior thesis automated a CNT growth furnace (a plate of four MFCs, a Eurotherm controller, LabVIEW) [S37].

## 3. SEM access for a 20 mm coupon with a CNT forest

- The group's current forest SEM is the EMF's FEI Verios G4 UC. It was used for cleaved forest cross
  sections at 500 V [S26, sec. 2.4, p. 10] and for CNT collimators in 2022 and 2025 [S30, p. 12; S31, p. 5].
  The EMF's Apreo SEM and Helios NanoLab 600 FIB-SEM are the other options [S18].
- Internal cost (read through the lab Pi, 2026-12-12): $30/h on the Verios, Apreo, Helios and TF20 for CMPS, Engineering and
  Life Sciences users; the standard unassisted rates are $80/h (Verios, Apreo), $100/h (Helios) and $150/h (TF20); the Krios is $40/h and $175/h [S16].
- Coupon size: no stage or sample-size limit was readable on any EMF page. A 20 mm coupon is small for a
  full-size SEM chamber, but the limit (and stub size, forest height in the working distance, and whether
  uncoated forests can be imaged) should be confirmed with the EMF. A draft question for Sterling to send could go
  under `outreach/`.

## 4. What this means for the instrument's metrology

- **Al2O3 (about 10 nm):** the IML's optical tools are at or below their stated floors (F20 150 A thickness-only,
  Nanospec 100 A, Gaertner calculator 50 nm). The Physics Woollam M-2000 [S28] is the BYU tool that fits.
- **Fe (0.5 to 3 nm):** the group sets it with a QCM and has checked it by AFM step height on lift-off edges
  [S21], [S23]. No BYU X-ray reflectivity instrument was found in this session; that remains the main gap
  for an independent sub-nm thickness check.
- **CNT forests:** EMF SEMs (Verios, Apreo), FIB cross sections (Helios), TEM (TF20). The IML stylus profiler is
  unsuitable for forests; the IML Zeta-20 optical profiler might measure forest height but is untested on black forests.

## 5. Blocked pages (blocked: needs the lab Pi)

- https://www.cleanroom.byu.edu/equipment_list (timeout) and https://cleanroom.byu.edu/equipment_list (HTTP 403); https://www.cleanroom.byu.edu/ebeam_denton (timeout)
- https://microscopy.byu.edu/services, https://microscopy.byu.edu/electron-microscope-overview, https://microscopy.byu.edu/apreo-sem (HTTP 403)
- https://scholarsarchive.byu.edu/etd/2413/ (HTTP 403; Moulton 2010 thesis)
- https://www.researchgate.net/publication/224088797_Carbon_Nanotubes_as_a_Framework_for_High-Aspect-Ratio_MEMS_Fabrication (HTTP 403)
- https://ieeexplore.ieee.org/document/5350708/ (page rendered empty)
- https://www.nature.com/articles/s41598-018-31810-x (redirects to a cookie/authorization endpoint; not followed)
- http://cleanroom.groups.et.byu.net/sputter.phtml (HTTP 503)

## 6. Gaps

1. **IML hourly rates** (internal and external): not published on any readable page.
2. **EMF rate table:** read only through search snippets; confirm the exact table, and whether Physics users get the $30/h rate.
3. **EMF sample-size limits and detectors** (EDS model per SEM, EBSD): not found.
4. **X-ray reflectivity / XRD, XRF and XPS** in Physics or Chemistry: not verified, because the web search budget
   ran out. Lead to follow: the Linford group (Chemistry) co-authored the CNT-templated TLC work with the Davis
   group [S33]; its full-text methods are the likeliest place to find the XPS and ellipsometer used. The
   Allred group (Physics) thin-film optics work [S28] is the likeliest place to find an X-ray reflectometer.
5. **Hutchison et al. 2010 JMEMS methods text** not read; the first author's 2008 thesis [S20] gives the same process.
6. **Moulton 2010 thesis** (Fe 7 to 8 nm for straight growth, per a search snippet) not read; journal version [S34].
7. Current status and location of the Dimension 3100 AFM, the Lesker ALD-150LX, the XL30 ESEM and the
   Woollam M-2000 (all from 2018 evidence).
8. Whether the current e-beam pages still omit Al2O3 from the allowed list. (The IML ellipsometer page, read
   through the lab Pi on 2026-12-12, still names the Gaertner 1169-AK, "used to measure the thickness and
   index of refraction for thin dielectric films" [S3, S4].)

## Sources (all read 2026-12-12)

- [S1] BYU Cleanroom (IML), "Cleanroom Equipment List," https://www.cleanroom.byu.edu/equipment_list. Official BYU page; direct fetch timed out or returned 403, content seen as search snippets.
- [S2] BYU Cleanroom legacy site, equipment list, http://cleanroom.groups.et.byu.net/equipment_list.phtml. Official BYU page (legacy mirror, footer "Copyright 1994-2009"); read directly.
- [S3] BYU Cleanroom legacy site, Ellipsometer, http://cleanroom.groups.et.byu.net/ellipsometer.phtml. Official BYU page (legacy); read directly.
- [S4] BYU Cleanroom, Ellipsometer and Ellipsometry Calculator, https://www.cleanroom.byu.edu/ellipsometer and https://www.cleanroom.byu.edu/ellipscalc. Official BYU pages; search snippets.
- [S5] BYU Cleanroom legacy site, Profilometer, http://cleanroom.groups.et.byu.net/profilometer.phtml. Official BYU page (legacy); read directly.
- [S6] BYU Cleanroom, 3D Profilometer, https://www.cleanroom.byu.edu/3Dprofilometer. Official BYU page; search snippet.
- [S7] BYU Cleanroom, Filmetrics F20, http://cleanroom.groups.et.byu.net/filmetrics.phtml (legacy; read directly) and https://cleanroom.byu.edu/filmetrics (search snippet).
- [S8] BYU Cleanroom, Nanospec, https://www.cleanroom.byu.edu/nanospec. Official BYU page; search snippet.
- [S9] BYU Cleanroom legacy site, Denton Vacuum E-beam Evaporator, http://cleanroom.groups.et.byu.net/ebeam_denton.phtml. Official BYU page (legacy); read directly.
- [S9b] BYU Cleanroom, E-Beam Evaporator, https://www.cleanroom.byu.edu/ebeam_denton. Official BYU page; search snippet (iron ban).
- [S10] BYU Cleanroom, TEMlab Electron Beam Evaporator, https://cleanroom.byu.edu/temlab-electron-beam-evaporator. Official BYU page; search snippet.
- [S11] BYU Cleanroom legacy site, Thermal Evaporator, http://cleanroom.groups.et.byu.net/thermal.phtml. Official BYU page (legacy); read directly.
- [S12] BYU Cleanroom, PVD Metal Deposition, https://cleanroom.byu.edu/metal. Official BYU page; search snippet.
- [S13] BYU Cleanroom legacy site, Access, http://cleanroom.groups.et.byu.net/access.phtml. Official BYU page (legacy); read directly.
- [S13b] BYU Cleanroom, Access the Cleanroom and Safety Tutorials and Tests, https://cleanroom.byu.edu/access and https://cleanroom.byu.edu/safety-tutorials-tests. Official BYU pages; search snippets.
- [S14] BYU Cleanroom, Laser Mask Writer, https://cleanroom.byu.edu/mask-fab. Official BYU page; search snippet.
- [S15] BYU Cleanroom legacy home page, http://cleanroom.groups.et.byu.net/. Official BYU page (legacy); read directly.
- [S15b] BYU Cleanroom, "Students using the cleanroom," https://www.cleanroom.byu.edu/node/127. Official BYU page; search snippet (class 10).
- [S16] BYU Electron Microscopy Facility, Pricing, https://microscopy.byu.edu/services. Official BYU page; HTTP 403 to direct fetch; first seen as search snippets, then read in full through the lab Pi by the lead run on 2026-12-12 (both rate tables).
- [S17] BYU Electron Microscopy Facility, Workshops (training), https://microscopy.byu.edu/training. Official BYU page; search snippet.
- [S18] BYU Electron Microscopy Facility instrument pages: https://microscopy.byu.edu/electron-microscope-overview, https://microscopy.byu.edu/apreo-sem, https://microscopy.byu.edu/helios-nanolab-600-fei. Official BYU pages; HTTP 403; titles and snippets from search.
- [S19] Documents hosted on the EMF site: JEOL cross section polisher specifications PDF, https://microscopy.byu.edu/0000018b-b040-dfe4-afcb-ba5c91970001/jeol-cross-section-polisher-specifications-pdf, and Quorum Q150T S/E/ES manual, https://microscopy.byu.edu/0000018b-b030-dead-a38b-fe7571c40001/q150t-es-user-manual. Search result titles only.
- [S20] D. N. Hutchison, "Vertically Aligned Carbon Nanotubes as a Framework for Microfabrication of High Aspect Ratio MEMS," BYU senior thesis (advisor R. C. Davis), Aug. 2008, https://physics.byu.edu/docs/thesis/95. Thesis PDF; read directly.
- [S21] B. W. Turner, "Effect of Catalyst Thickness and Barrier Layers on Patterned Vertically-Aligned Carbon Nanotube Growth," BYU senior thesis (advisor R. C. Davis), Apr. 2008, https://physics.byu.edu/docs/thesis/100. Thesis PDF; read directly.
- [S22] J. Song, "Fabrication and Application of Vertically Aligned Carbon Nanotube Templated Silicon Nanomaterials," BYU PhD dissertation (Davis group), 2011, https://physics.byu.edu/docs/thesis/847. Dissertation PDF; read directly.
- [S23] R. S. Hansen, "Mechanical and Electrical Properties of Carbon-Nanotube-Templated Metallic Microstructures," BYU honors thesis (advisor D. A. Allred), June 2012, https://physics.byu.edu/docs/thesis/317. Thesis PDF; read directly.
- [S24] C. Brown, "Infiltration of CNT Forests by Atomic Layer Deposition for MEMS Applications," BYU senior thesis (advisor D. D. Allred), Apr. 2014, https://physics.byu.edu/docs/thesis/464. Thesis PDF; read directly.
- [S25] A. Davis, "Carbon Nanotube Templated Manufacturing of Hierarchically Structured Fluid Filters," BYU senior thesis (advisors R. Davis, R. Vanfleet), Apr. 2016, https://physics.byu.edu/docs/thesis/736. Thesis PDF; read directly.
- [S26] D. A. Kane, "Penetration Depth Variation in Atomic Layer Deposition on Multiwalled Carbon Nanotube Forests," BYU MS thesis (chair R. R. Vanfleet), Dec. 2018, https://physics.byu.edu/docs/thesis/1364. Thesis PDF; read directly.
- [S27] S. G. Baird, "LiNO3-Free CNT Li-S Batteries towards Safe, High Specific Energy Storage," BYU senior thesis (advisor R. Davis), Sep. 2018, https://physics.byu.edu/docs/thesis/1356. Thesis PDF; read directly.
- [S28] A. A. Davis, "Oxidation of Aluminum Under Various Thicknesses of Aluminum Fluoride," BYU capstone report (advisor D. D. Allred), Dec. 2018, https://physics.byu.edu/docs/thesis/1359. Report PDF; read directly.
- [S29] K. R. Laughlin, "Thin Film Carbon Nanofuses for Permanent Data Storage," BYU thesis (chair R. Davis; ScholarsArchive date 2018-04-01), https://physics.byu.edu/docs/thesis/1579. Thesis PDF; read directly.
- [S30] T. R. Westover, "Design and Characterization of a Miniaturized Spectrometer for Wearable Applications," BYU PhD dissertation (chair R. C. Davis), Aug. 2022, https://physics.byu.edu/docs/thesis/1590. Dissertation PDF; read directly (sec. 2.2, sec. 3.2.1, appendix SOP pp. 70-74).
- [S31] B. Kemper, "Characterizing Miniaturized CNT Collimators for a Wearable Spectrometer," BYU senior thesis (advisors R. Davis, R. Vanfleet), 2025, https://physics.byu.edu/docs/thesis/1845. Thesis PDF; read directly.
- [S32] D. N. Hutchison, N. B. Morrill, Q. Aten, B. W. Turner, B. D. Jensen, L. L. Howell, R. R. Vanfleet, R. C. Davis, "Carbon Nanotubes as a Framework for High-Aspect-Ratio MEMS Fabrication," J. Microelectromech. Syst. 19(1), 75-82 (2010), https://doi.org/10.1109/JMEMS.2009.2035639. Bibliographic record and abstract (via search); full text not read.
- [S33] S. S. Kanyal et al. (incl. R. R. Vanfleet, R. C. Davis, M. R. Linford), "Effects of catalyst thickness on the fabrication and performance of carbon nanotube-templated thin layer chromatography plates," J. Vac. Sci. Technol. B 31, 031203 (2013), https://doi.org/10.1116/1.4795859. Publisher abstract page; read directly.
- [S34] K. S. Moulton, "Straightness of Growth for Carbon Nanotube Microelectromechanical Systems," BYU MS thesis, 2010, https://scholarsarchive.byu.edu/etd/2413/ (HTTP 403; search snippet only); journal version "Effect of iron catalyst thickness on vertically aligned carbon nanotube forest straightness for CNT-MEMS," J. Micromech. Microeng. 22, 055004 (2012), https://doi.org/10.1088/0960-1317/22/5/055004 (title from [S35]; not read).
- [S35] BYU Nanomaterials Research Group (Physics and Astronomy), Publications, https://nano.byu.edu/publications. Group web page; read directly.
- [S36] "Iron," Wikipedia, https://en.wikipedia.org/wiki/Iron (infobox density "7.874 g/cm3" at 20 C). Encyclopedia; read directly.
- [S37] C. Davis, "Computer Controlled Carbon Nanotube Growth Furnace," BYU senior thesis (advisor R. Vanfleet), 2025, https://physics.byu.edu/docs/thesis/1769. Thesis PDF; read directly. Advisor attributions for [S22], [S29], [S30] also checked on the Physics thesis archive: https://physics.byu.edu/department/theses/davisr/2011 and https://physics.byu.edu/department/theses/davisr/2022.
