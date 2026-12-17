# Literature constants for the in-situ Raman model (issue 84)

**Status (2026-12-17):** literature check by an agent of the numbers in [`../params.yaml`](../params.yaml)
used by `snr.py`, `heating.py` and `heating_line.py`. Nothing here was measured by us. Every DOI below was
checked against Crossref (title, journal and year match). "How read" says what was actually read: `full
text` (an open copy, read in the part cited), `abstract`, `secondary` (a value quoted by another paper,
which is named), or `computed` (our arithmetic from the stated numbers, shown). "Not found" means no
source was found in this pass; nothing is guessed.

Conditions we care about: multiwall CNT forest, vertically aligned, millimeters tall, Fe/Al2O3, C2H4/H2 at
1 atm, about 735 °C (1008 K), 532 nm excitation, 3 mm fused-quartz flat plus a 1 mm fused silica cover.

## What to change in params.yaml

PENDING

## 1. Band positions and widths against temperature

| Quantity | Value | Range | Units | Material and conditions | Source | Where | How read |
|---|---|---|---|---|---|---|---|
| G+ position vs T, fit | ω(T) = ω0 − A/(exp(B·hcω0/kT) − 1), ω0 = 1594, A = 38.4, B = 0.438 | 4 to 1000 K | cm⁻¹ | SWCNT bundles (4 sample types), vacuum, Si heater or laser-heated Si chip (T from the Si peak), 488, 514.5 and 632.8 nm: "universal" for all samples and wavelengths | Chiashi et al. 2008, JJAP 47, 2010 | eq. (1), Fig. 1(a), p. 2011-2012 | full text |
| G+ local slope from that fit | −0.0156 at 20 °C; −0.0298 at 300 °C; −0.0350 at 700 °C; −0.0352 at 735 °C; −0.0354 at 775 °C | | cm⁻¹/K | as above | Chiashi et al. 2008 | eq. (1) | computed |
| G+ shift 20 → 735 °C from that fit | −21.2 (mean slope −0.0296) | −20.8 at 725 °C to −22.6 at 775 °C | cm⁻¹ | as above | Chiashi et al. 2008 | eq. (1) | computed |
| G slope, SWCNT (laser heating) | −0.038 | | cm⁻¹/K | SWCNT, T set by laser power | Li et al. 2000, APL 76, 2053 | abstract | abstract |
| G slope, MWCNT (laser heating, linear) | −0.025 to −0.028 | to about 550 °C | cm⁻¹/K | MWCNT powder, T set by laser power; shifts "linear in the temperature" | Huang et al. 1998, JAP 84, 4022 | abstract (linearity); value via Ek Weis 2011 thesis p. 95 (−0.025, with D −0.019) and Zdrojek et al. 2012 PRL ref. 11 (−0.028) | abstract + secondary (full text not read) |
| G slope, MWCNT (laser heating, T from the blackbody) | −0.014 ± 0.001 (CVD tubes, mean); −0.013 to −0.018 per spot | 1 to 10 mW/µm² at 785 nm | cm⁻¹/K | MWCNT, CVD on quartz and in Ar or N2, and locally heated growth | Ek Weis 2011, PhD thesis, Univ. Edinburgh | Table 3, p. 109 | full text |
| D slope, MWCNT (same) | −0.007 to −0.036 (spread over spots) | | cm⁻¹/K | as above | Ek Weis 2011 | Table 3, p. 109 | full text |
| G slope, HOPG (heated stage) | −0.0143 (−3.3 cm⁻¹ from 293 to 523 K) | 293 to 523 K | cm⁻¹/K | HOPG, oven, 514.5 nm; FWHM about 13 cm⁻¹ at RT and decreasing with T | Giura et al. 2012, PRB 86, 121404(R) | Fig. 2, p. 3 | full text (arXiv 1207.6364) |
| G slope, bulk graphite; single-layer graphene | −0.011; −0.016 | 80 to 370 K | cm⁻¹/K | heated/cooled stage, 488 nm | Calizo et al. 2007, Nano Lett. 7, 2645 | abstract | abstract (arXiv 0708.1223) |
| 2D slope, single-layer graphene | −0.034 | 80 to 370 K | cm⁻¹/K | as above | Calizo et al. 2007 | abstract | abstract |
| G position, graphite to 1000 K | nonlinear decrease with T (agrees with anharmonic theory) | 4 to 1000 K | | graphite, several hot stages and lasers | Liu, Cong, Lin, Tan 2019, Carbon 152, 451 | abstract | abstract (numbers not read) |
| G position, graphite to 2700 K | measured with UV Raman to 2700 K | | | pyrolytic graphite, HOPG | Montagnac et al. 2013, Carbon 54, 68 | | title and secondary only (Rosenburg 2018: HOPG FWHM about 15 cm⁻¹, constant up to about 700 °C) |
| G, D, D′ slopes, nanocrystalline sp² carbon (La about 10 nm) | G −0.024 ± 0.001; D −0.015; D′ −0.023; linear | 25 to 1000 °C | cm⁻¹/K | C in SiOC, Linkam TS1500 stage, 514 nm | Rosenburg et al. 2018, Materials 11, 93 | Table 1, Fig. 3 | full text |
| G and D slopes, carbon and graphite fibers | graphite fibers G −0.0239 ± 0.002, D −0.0177 ± 0.001; turbostratic fibers G −0.0358 ± 0.004; linear | range not read | cm⁻¹/K | heated stage, 405 and 532 nm | Al Aiti et al. 2025, pss RRL 19, 2500107 | abstract | abstract |
| D slope, MWCNT | −0.019 | to about 550 °C | cm⁻¹/K | Huang et al. 1998 as quoted | Ek Weis 2011 | p. 95 | secondary |
| G FWHM vs T, nanocrystalline carbon | constant (35 and 45 cm⁻¹ for two samples) | 25 to 1000 °C | cm⁻¹ | as Rosenburg above | Rosenburg et al. 2018 | Fig. 4 | full text |
| G FWHM vs T, graphite | decreases from RT, minimum near 700 K, then rises (electron-phonon vs anharmonic terms) | 4 to 1000 K | | graphite | Liu et al. 2019 (also Bonini et al. 2007, PRL 99, 176802; Giura et al. 2012) | abstract | abstract |
| G FWHM vs T, SWCNT | broadens with T (values in a figure only) | 4 to 1000 K | | SWCNT bundles | Chiashi et al. 2008 | p. 2011 | full text (no number in the text) |
| D and 2D FWHM vs T | not found for MWCNT forests (Lin et al. 2011, PRB 83, 125430 report D and 2D widths vs T for unsupported vertical graphene, numbers not read) | | | | | | not found |

Reading: the forest's G band will be a MWCNT/defective-graphite band, whose slope near room temperature is
−0.014 to −0.028 cm⁻¹/K; SWCNTs and graphite both steepen at high temperature (Chiashi's fit gives
−0.035 cm⁻¹/K near 735 °C, Liu 2019 calls graphite's shift nonlinear), while the one 25 to 1000 °C dataset on
nanocrystalline sp² carbon stays linear at −0.024 cm⁻¹/K. The thermometer's sensitivity at 735 °C is
therefore −0.024 to −0.035 cm⁻¹/K, and it must be calibrated in place (the forest in H2 or Ar at known
furnace temperatures before the C2H4 is let in), not taken from a table. A ±0.25 cm⁻¹ center is then ±7 to
±10 K.

## 2. G-band intensity against temperature, beyond the Bose factor

| Quantity | Value | Range | Units | Material and conditions | Source | Where | How read |
|---|---|---|---|---|---|---|---|
| Bose factor (n + 1), Stokes, 735 °C vs RT | D (1325): 1.178; G (1565): 1.120; 2D (2650): 1.023 | | | | Bose-Einstein | | computed |
| G intensity at 700 to 1000 K vs RT (visible, MWCNT or graphite) | not found as a number | | | | | | not found |
| G area vs laser power, MWCNT (laser heating) | sublinear, power-law exponent 0.82; G area per mW falls as the tubes heat ("hotter and therefore yield a lower Stokes Raman signal") | 785 nm | | MWCNT on Si or quartz, in air, Ar, N2 | Ek Weis 2011 thesis | p. 99, Fig. 7.4, Fig. C.1 | full text |
| Raman intensity vs laser heating, DWCNT | superlinear (exponent 1.8) at 647 nm; sublinear (0.85) at 338 nm | | | DWCNT, laser heated | Puech et al. 2009, PRB 79, 085418 (exponents as quoted by Ek Weis 2011, p. 99) | abstract + secondary | abstract + secondary |
| SWCNT G and RBM at high T | RBM integrated intensities of assigned tubes fall with T (resonance shifts); G "decreases intensity" with anharmonicity (stated qualitatively) | 4 to 1000 K | | SWCNT bundles, vacuum | Chiashi et al. 2008 | p. 2011-2012, Fig. 3 | full text |
| In-situ forest spectra above 600 °C | D and G "difficult to separate visually from the background" above 600 °C; apparent G/D falls with T, attributed to baseline separation, not to the tubes; limit set at 650 °C | RT to 820 °C (heater) | | pre-grown forest in He, cold-wall Si heater, 532 nm probe (NA 0.22, about 100 µm spot, 495 mW laser at 60-80 %), 1.5 to 10 s | Dee 2020, PhD thesis, MIT (also row R20 in precedents.md) | ch. 5.3.2, pp. 163-168, Table 5.2 | full text |

Reading: no source gives the forest's (or graphite's) G area at 700 to 800 °C relative to room temperature
in the visible. For graphite-like carbon the G band is resonant at every visible wavelength (Cançado et al.
2007), so the large resonance-window changes seen for SWCNTs should not apply; the evidence that remains
(Ek Weis's sublinear power law, Puech's wavelength-dependent exponents) is consistent with a modest drop.
Keep `raman_intensity_at_T` as an assumption with a range of 0.5 to 1.0, and measure it in the first
heated blank run (the same forest in Ar at 20, 400, 600 and 735 °C).

## 3. Anti-Stokes/Stokes thermometry on graphitic carbon at high temperature

| Quantity | Value | Range | Units | Material and conditions | Source | Where | How read |
|---|---|---|---|---|---|---|---|
| AS/S vs G-shift temperatures agree | T(ΔG) ≈ T(aS/S) | 450 to 1200 K | K | suspended multilayer graphene flakes, laser heated; G split into surface and bulk components with different slopes | Alaferdov et al. 2020, JPCM 32, 385704 | abstract | abstract |
| AS/S needs a calibration factor | 0.68 ± 0.06 (ratio of measured to Bose-predicted AS/S, set by a 598 K stage at zero laser power) | | | suspended graphene; optical phonons out of equilibrium in a sub-µm spot | Sullivan et al. 2017, Nano Lett. 17, 2049 | as quoted in search results of arXiv 1701.03011; abstract read | abstract + secondary |
| AS/S anomalies | AS/S "anomalies observed for single and double wall carbon nanotubes, not present in graphite" | | | DWCNT and SWCNT, laser heating vs thermostat | Puech et al. 2009 | abstract | abstract |
| AS/S not a phonon thermometer under pulsed or resonant excitation | stated for graphene (resonant excitation profile; correlated Stokes/anti-Stokes pairs) | | | graphene, ps pulses at 783 nm | Ferrante et al. 2018, Nat. Commun. 9, 308; Parra-Murillo et al. 2016, PRB 93, 125141 | text | full text (secondary summary) / abstract |
| AS/S for SWCNTs | resonance factor ratio R_AS/R_S changes with T for RBMs, so AS/S needs a resonance correction | 300 to 1000 K | | SWCNT bundles | Chiashi et al. 2008 | eq. (4), Fig. 3(b) | full text |
| Laser-heated graphite and fibers | AS/S proposed and used to monitor the surface temperature of laser-heated graphite | | | graphite, carbon fibers | Everall, Lumsdon, Christopher 1991, Carbon 29, 133 | | title and secondary only |
| AS/S sensitivity for G at 735 °C | I_AS/I_S ∝ exp(−hcω/kT) = 0.107 at 1565 cm⁻¹; δT = (T²/(1.4388·ω))·δR/R = 451 K × δR/R: 1 % → 4.5 K, 3 % → 13.5 K, 5 % → 23 K | | K | | Bose-Einstein | | computed |
| Where the bands fall at 532 nm | G: Stokes 580.3 nm, anti-Stokes 491.1 nm; D: 572.8 / 496.6 nm; 2D: 619.3 / 466.3 nm | | nm | | | | computed |

Reading: AS/S has been compared with G-shift thermometry on laser-heated graphitic carbon up to 1200 K
(Alaferdov 2020) and agreed, but every careful study needs a calibration factor at a known temperature
(Sullivan 2017), and nanotubes show AS/S anomalies (Puech 2009, Chiashi 2008). No source reports AS/S
precision on a CNT forest at growth temperature (not found). For our model (computed): the anti-Stokes G
band is about 5.7 times weaker than the Stokes band at 735 °C (Bose factor 0.107 times the photon-count
frequency factor (ω_AS/ω_S)³ = 1.65, before any resonance correction), but it sits at 491 nm, where the
forest's glow per cm⁻¹ is 62 times weaker than at 580 nm (Planck, 1008 K). It is a usable second
thermometer only with a notch (not a long-pass) filter, and only after calibration against the furnace
with the forest in inert gas.

## 4. Raman yield: absolute G-band efficiency and the absorption that limits the probed depth

| Quantity | Value | Range | Units | Material and conditions | Source | Where | How read |
|---|---|---|---|---|---|---|---|
| Graphene G-band Raman efficiency | about 200 × 10⁻⁵ (= 2.0 × 10⁻⁵ cm⁻¹ sr⁻¹), scales as E_L⁴ | | m⁻¹ sr⁻¹ | graphene on CaF2, 2.41 eV (514.5 nm), against CaF2's 322 cm⁻¹ peak | Klar et al. 2013, PRB 87, 205435 | abstract | abstract |
| Graphene 2D efficiency | at least 10 times the G peak's | | | as above | Klar et al. 2013 | abstract | abstract |
| G-band differential cross-section per C atom, graphite | about 700 × 10⁻³⁰ | | cm² sr⁻¹ atom⁻¹ | HOPG, 514.5 nm, diamond as reference | Wada and Solin 1981, Physica B+C 105, 353, as tabulated by Le et al. 2017 | Le et al. Table 1 | secondary |
| Same, graphene | 227 × 10⁻³⁰ | | cm² sr⁻¹ atom⁻¹ | 514.5 nm | Klar et al. 2013, as tabulated by Le et al. 2017 | Table 1 | secondary |
| Same, nanographite (La 20, 35, 65 nm) | G: 20, 28, 30 × 10⁻³⁰; D: 20, 13, 7 × 10⁻³⁰ | | cm² sr⁻¹ atom⁻¹ | 514.5 nm | Cançado, Jorio, Pimenta 2007, PRB 76, 064304, as tabulated by Le et al. 2017 | Table 1 | secondary (abstract read) |
| Same, black carbons at 532 nm | G: coal 270, carbon black 290, diesel soot 880 × 10⁻³⁰ (± 25-35 %); D: 410, 510, 1100 × 10⁻³⁰ | | cm² sr⁻¹ atom⁻¹ | particles in water, water's stretch band as the internal standard (5.74 × 10⁻³⁰ cm² sr⁻¹ molecule⁻¹), backscatter | Le, Lefumeux, Pino 2017, Sci. Rep. 7, 17124 | Table 1, pp. 4-6 | full text |
| Diamond 1332 cm⁻¹ efficiency | 3.8 ± 0.8 × 10⁻⁷ at 785 nm; 1.3 ± 0.3 × 10⁻⁷ at 1064 nm (Raman polarizability 6.8 and 8.1 × 10⁻¹⁶ cm², against 4.4 × 10⁻¹⁶ cm² measured earlier at 514.5 nm) | | cm⁻¹ sr⁻¹ | type Ia natural diamond, blackbody-calibrated | Aggarwal et al. 2012, Solid State Commun. 152, 204 | abstract | abstract |
| Diamond at 532 nm | 0.9 to 2.1 × 10⁻⁶ (ω_s⁴ scaling from 785 nm, with the 514.5 nm or the 785 nm polarizability) | | cm⁻¹ sr⁻¹ | | from Aggarwal et al. 2012 | | computed |
| sp² vs sp³ visible cross-section | "50 to 230 times" (graphite vs diamond) | | | 514.5 and 633 nm | Wada and Solin 1981; Sails et al. 1996, Diam. Relat. Mater. 5, 589 (as used in params.yaml) | | not re-read in this pass |
| G cross-section vs laser energy | β_G ∝ E_L⁴; the D, D′ and G′ (2D) cross-sections do not depend on E_L | visible | | nanographites | Cançado et al. 2007 | abstract | abstract |
| Graphite optical constants, ordinary ray | 532 nm: n = 2.69, k = 1.46, α = 3.44 × 10⁵ cm⁻¹ (1/α = 29 nm), normal reflectance 0.32; 580 nm: α = 3.31 × 10⁵; 457 nm: 3.62 × 10⁵; 633 nm: 3.17 × 10⁵; 785 nm: 2.80 × 10⁵ cm⁻¹ | | | Lorentz-Drude fit to several datasets | Djurišić and Li 1999, JAP 85, 7404 (tabulated by refractiveindex.info, Djurisic-o) | data file | computed (α = 4πk/λ, interpolated) |
| Absorption per C atom, graphite at 532 nm | 3.0 × 10⁻¹⁸ (α / 1.133 × 10²³ atoms cm⁻³) | | cm² | | from Djurišić and Li 1999 | | computed |
| β, G photons per incident photon per sr, optically thick graphite-like absorber at 532 nm: β = σ_G / (σ_abs,532 + σ_abs,580) | nanographite: 3.4 to 5.0 × 10⁻¹²; graphene (Klar, scaled to 2.33 eV): 3.3 × 10⁻¹¹; black carbons: 4.5 × 10⁻¹¹ to 1.5 × 10⁻¹⁰; graphite (Wada): 1.0 × 10⁻¹⁰; 50 to 230 × diamond: 6.5 × 10⁻¹¹ to 7.1 × 10⁻¹⁰ | 3 × 10⁻¹² to 7 × 10⁻¹⁰ | sr⁻¹ | | from the rows above | | computed |
| Forest absorption depth at 532 nm | see item 8 | | | | | | |

Reading: published absolute G-band cross-sections of sp² carbon at 514 to 532 nm span a factor of 35 per
atom (nanographite 2 × 10⁻²⁹, graphene 2.3 × 10⁻²⁸, black carbon 2.7 to 8.8 × 10⁻²⁸, HOPG 7 × 10⁻²⁸ cm² sr⁻¹
atom⁻¹). The one modern absolute measurement on an sp² sheet, Klar 2013, sits in the middle and gives
β ≈ 3 × 10⁻¹¹ sr⁻¹ for a graphite-like absorber, a third of the current mid value. β = σ_G/σ_abs holds only
if the forest absorbs per atom like graphite's ordinary ray; if the forest absorbs less per atom (light
polarized across the tubes, depolarization), β rises in proportion, and the Raman of tubes is itself
strongest for light polarized along them (Zdrojek et al. 2012 use that antenna effect to switch heating):
for the side view, polarize the laser along the tubes.

## 5. Laser-wavelength dependence: I(D)/I(G), D and 2D dispersion

| Quantity | Value | Range | Units | Material and conditions | Source | Where | How read |
|---|---|---|---|---|---|---|---|
| I(D)/I(G), integrated areas | La (nm) = 2.4 × 10⁻¹⁰ λ⁴ (I_D/I_G)⁻¹, λ in nm: I(D)/I(G) ∝ λ⁴ ∝ E_L⁻⁴ | visible lasers; nanographite with La about 20 to 500 nm | | nanographites (La from XRD and STM) | Cançado et al. 2006, APL 88, 163106 | abstract (the λ⁴ law); the equation is the paper's main result | abstract |
| Why | β_G ∝ E_L⁴ while β_D, β_D′, β_2D are independent of E_L | | | | Cançado et al. 2007 | abstract | abstract |
| D-band dispersion | 35 (graphite), 41 (graphene) | | cm⁻¹/eV | visible | Narula, Panknin, Reich 2010, PRB 82, 045418 | abstract | abstract |
| D-band dispersion, origin | large dispersion explained by double resonance near K | | | sp² carbons | Matthews et al. 1999, PRB 59, R6585 | abstract | abstract (no number in it) |
| 2D (G′) dispersion | about 100 (the 2D phonon shift per eV is twice the D's) | | cm⁻¹/eV | graphite and graphene | Ferrante et al. 2018 (text, citing Vidano et al. 1981) | text | secondary |
| MWCNT-specific D and 2D dispersion | not read (Antunes et al. 2006, Carbon 44, 2202 reports first- and second-order MWCNT spectra at visible and IR excitation; abstract not available) | | | | | | not found |

Reading: the params.yaml D dispersion of 50 cm⁻¹/eV is at the high end (35 to 50); 2D's 100 cm⁻¹/eV
matches. Because Cançado 2007 finds the 2D cross-section independent of E_L like the D's, the 2D band
should get the same `area_lambda_exp: 4.0` as D (today snr.py scales 2D with the G band's E_L⁴).
Cançado's λ⁴ law was fitted to nanographite with La ≥ 20 nm; for forests with I(D)/I(G) near 1 (La about
20 nm at 532 nm by that law) it is a fair first model, but it is not checked on forests here.

## 6. Fused silica: Raman and fluorescence

| Quantity | Value | Range | Units | Conditions | Source | Where | How read |
|---|---|---|---|---|---|---|---|
| Main band (Si-O-Si bending of bridging oxygens); D1 and D2 ring breathing | 440; 492, 605 | | cm⁻¹ | amorphous silica | Perriot et al. 2006, J. Am. Ceram. Soc. 89, 596 | sec. II.A | full text (second agent, arXiv cond-mat/0409726) |
| Bands of a silica fiber under 532 nm | 613, 809, 1056, 1186, and a weak 1612 "usually not reported for fused-silica glass" (no level relative to 440 given; filters hid below 600 cm⁻¹) | | cm⁻¹ | standard optical fibers | Johansson et al. 2026, arXiv 2602.07536 (no DOI) | sec. 4.3, Fig. 6 | full text (second agent) |
| Silica Raman at 1300 to 1700 and 2550 to 2800 cm⁻¹, relative to the 440 peak | not found | | | | | | not found |
| Relative peak Raman cross-sections SiO2 : GeO2 : B2O3 : P2O5 | 1 : 9.2 : 4.7 : 5.7 | | | vitreous oxides, 514.5 nm | Galeener et al. 1978, APL 32, 34 | abstract | abstract |
| Raman gain at the 440 cm⁻¹ peak | about 1 × 10⁻¹³ near 1 µm pump (gain ∝ 1/λ_pump: 1.9 × 10⁻¹³ at 532 nm) | 1.0 to 1.2 × 10⁻¹³ at 1 µm | m/W | fused silica fiber; Stolen and Ippen compared fused quartz with benzene | Stolen and Ippen 1973, APL 22, 276 (no number in the abstract); value from a secondary source (US patent 4523315) | abstract | abstract + secondary |
| Spontaneous Raman efficiency at the 440 peak | 1.7 × 10⁻¹⁰ cm⁻¹ sr⁻¹ per cm⁻¹ (= 1.7 × 10⁻¹¹ per mm per sr per cm⁻¹); treat as ±2x | 1.7 to 2.0 × 10⁻¹⁰ | cm⁻¹ sr⁻¹ (cm⁻¹)⁻¹ | 532 nm, 295 K, parallel polarization: S = g·n²·h·c²·(1 + n̄)/λs³ with λs = 544.8 nm, n = 1.46 (formula derived by the second agent; published treatments differ by up to 2x) | from the gain row | | computed; cross-checked by us against benzene's 992 cm⁻¹ band (peak efficiency and gain ratio give 3 × 10⁻¹⁰, within 2x) |
| Bose factor (1 + n̄), window at 938 K vs 295 K | 1.80 at 440; 1.39 at 800; 1.24 at 1060; 1.19 at 1200 cm⁻¹ | | | | | | computed |
| Absolute silica cross-sections | exist in Hellwarth et al. 1975 (PRB 11, 964) and Heiman, Hellwarth, Hamilton 1979 (J. Non-Cryst. Solids 34, 63) | | | | | | numbers not read (paywalled) |
| NBOHC emission | 1.93 ± 0.01 eV (642 nm); FWHM 0.115 ± 0.05 eV; excitation band 2.01 ± 0.03 eV, FWHM 0.44 eV; lifetime about 14 µs | | eV | gamma- and beta-irradiated synthetic silica, excited at 2.3 and 4.8 eV | Cannas, Vaccaro, Boizot 2006, J. Non-Cryst. Solids 352, 203 | sec. 3 | full text (second agent, arXiv cond-mat/0503699); abstract checked |
| NBOHC band as a Raman shift from 532 nm | peak at 3230; half maximum at 2770 and 3700 | | cm⁻¹ | | | | computed |
| NBOHC tail under the bands | D and G (2.13 to 2.16 eV): 2 × 10⁻⁴ of its peak or less (FWHM 0.115 eV), about 2 % at FWHM 0.165 eV; 2D (2.00 eV): about 0.36 | | | Gaussian band | | | computed |
| Excitation by 532 nm vs longer wavelengths | NBOHC emission 40 times stronger under 594 nm and 160 times stronger under 636 nm than under 532 nm | | | silica fibers | Johansson et al. 2026 | sec. 4.3, Fig. 6a | full text (second agent; laser powers per wavelength not given there) |
| Temperature dependence | NBOHC emission weakens as temperature rises (lifetime nearly constant); fiber emission rises on cooling to 77 K; no data at 600 to 700 °C | | | | Cannas and Gelardi 2004, PRB 69, 153201 (as summarized by Cannas et al. 2006); Johansson et al. 2026, Fig. 4c | | secondary |
| Natural fused quartz (GE 214) vs synthetic (Suprasil, Corning 7980), high- vs low-OH, at 532 nm | not found as a number; emission differs between nominally identical fibers, and a sharp peak near 645 nm appears only in a high-OH fiber | | | | Johansson et al. 2026, sec. 4.4 | | full text (second agent) |
| Bulk fused silica as a Raman substrate at 532 nm | "large background signals between 400-600 cm⁻¹" (qualitative) | | | IR-grade fused silica | Kerr, Byrne, Hennelly 2015, Anal. Methods 7, 5041 | Fig. 7 | full text (second agent) |

Reading: silica has no first-order Raman band under D, G or 2D, only the weak 1612 cm⁻¹ feature seen in
fibers, whose level is not given, so the 1300 to 1700 cm⁻¹ level cannot be sourced. For scale: the 440 cm⁻¹
peak is 1.7 × 10⁻¹¹ per mm per sr per cm⁻¹ at room temperature and about 3 × 10⁻¹¹ at 938 K; today's
`raman_density_per_mm_sr_cm1` (2 × 10⁻¹⁴ to 5 × 10⁻¹³) therefore assumes the D-G region is 10⁻³ to
3 × 10⁻² of that peak, which is plausible but unsourced. Fluorescence: the only defect band found (NBOHC)
peaks 3230 cm⁻¹ from the laser, is excited weakly at 532 nm and weakens with temperature, so it does not
support a flat baseline under D and G; it matters at 2D. No absolute fluorescence level and no
natural-vs-synthetic ratio at 532 nm were found; the "up to 30 times" in params.yaml has no source.

## 7. Forest thermal conductivity

| Quantity | Value | Range | Units | Conditions | Source | Where | How read |
|---|---|---|---|---|---|---|---|
| Axial k, as grown | 3.0, 3.0, 5.7, 6.4 | 3.0 to 6.4 | W/m/K | 2 to 6 mm VANTAs, C2H2 CVD on Al/Fe/Mo on Si, few-walled MWCNT, 8 ± 1 vol %, RT, in air, Xe flash (k from diffusivity with ρ = 0.08 × 1900 kg/m³, cp = 470 J/kg/K) | Ivanov et al. 2006, APL 89, 223110 | p. 223110-3 | full text (second agent); abstract checked |
| Transverse k, same arrays | 0.08, 0.14, 0.14 | 0.08 to 0.14 | W/m/K | as above | Ivanov et al. 2006 | p. 223110-3 | full text (second agent) |
| Anisotropy | 72 (diffusivity 0.8 vs 0.011 cm²/s); 21 to 71 in k | 21 to 72 | | as above | Ivanov et al. 2006 | Fig. 2 caption | full text; 21 to 71 computed |
| Axial k after 2800 °C anneal (the abstract's 15.3) | 10, 15 | 10 to 15 | W/m/K | as above, annealed in Ar | Ivanov et al. 2006 | p. 223110-3 | full text (second agent) |
| Diffusivity anisotropy | about 25; axial diffusivity falls slightly with T | 80 to 300 K | | thick CVD MWCNT arrays | Borca-Tasciuc et al. 2005, JAP 98, 054309 | abstract | abstract |
| Axial film k | about 15 | | W/m/K | MPCVD MWCNT films 10 to 50 µm, RT | Yang et al. 2002, PRB 66, 165440 | abstract | abstract |
| Compiled VACNT film k; anisotropy | 0.145 to 267; up to 110 | | W/m/K | literature compilation | Marconnet, Panzer, Goodson 2013, RMP 85, 1295 | pp. 1314-1315 | full text (second agent) |
| k vs T, aligned MWCNT bundles | 5.8 and 7.6 at RT; about 9 at 700 to 800 K; rises slightly to 500 K, then falls; diffusivity drops at most 12 % from 300 to 830 K (values near 800 K overestimated up to 15.5 % by radiation, per the authors) | 300 to 830 K | W/m/K | bundles cut from 3.5 mm VACNT ropes, 116 and 234 kg/m³, vacuum below 1 mTorr | Huang, Wang, Eres, Wang 2011, Carbon 49, 1680 | p. 1680, p. 1687, Fig. 8a | full text (second agent) |
| VA-SWCNT film axial k (Raman laser heating) | about 2 | 1 to 6 tested | W/m/K | ACCVD film 4 to 17 µm on Si, 20 to 30 Torr, 100:1 anisotropy assumed | Ishikawa et al. 2013, Trans. JSME B 79, 185 (Crossref lists S. Maruyama as author) | English abstract, sec. 4 | abstract + text (second agent) |
| H2 thermal conductivity | 0.460 at 1000 K (0.187 at 300 K) | | W/m/K | 1 atm | NIST WebBook fluid data (Assael et al. 2011, JPCRD 40, 033101) | isobar table | read from table |
| H2 mean free path | 0.37 to 0.52 | | µm | 1 atm, 1000 K | kinetic theory, λ = (μ/p)·√(πkT/2m) with NIST μ = 2.07 × 10⁻⁵ Pa s (0.52); hard sphere d = 2.89 Å (0.37, d not sourced) | | computed |
| H2 conduction in 50 to 100 nm gaps (Kn 3.7 to 10) | 0.012 to 0.034 (accommodation α = 1); 0.002 to 0.006 (α = 0.3) | 0.002 to 0.034 | W/m/K | k_gas/(1 + 2βKn), β = [(2 − α)/α]·[2γ/(γ + 1)]/Pr, γ = 1.38, Pr = 0.675; α not sourced, bracketed | | | computed |
| Radiative k inside the forest | 3 × 10⁻⁴ to 3 × 10⁻³ | | W/m/K | 16σT³ℓ/3, ℓ = 1 to 10 µm assumed | | | computed |
| Forest k, air vs vacuum, measured | not found | | | | | | not found |
| Forest k above 830 K | not found | | | | | | not found |

Reading: every measured forest anisotropy is 21 or more, while today's cases imply 10 to 20; the transverse
values are high. Forest k changes by about ±20 % from 300 to 830 K (bundles in vacuum), so room-temperature
values with a 0.8 to 1.1 factor are a fair stand-in at 1000 K. Hydrogen in the pores adds at most about
0.03 W/m/K because its mean free path (0.4 to 0.5 µm) is 4 to 10 times the gaps between tubes; it matters
only for the transverse value, and only at the low end. Recommended cases (axial, transverse) at about
1000 K in 1 atm H2/C2H4: low (1.0, 0.04), a 1 to 3 vol % as-grown forest (Ivanov scaled with volume
fraction; extrapolated); mid (3.0, 0.10), Ivanov's as-grown values plus H2's 0.01 to 0.03; high (10, 0.3),
annealed-quality forests (Ivanov 10 to 15, Yang 15). Keep (10, 0.5) only as a bound at the lowest measured
anisotropy.

## 8. Forest emissivity and optical absorption depth

| Quantity | Value | Range | Units | Conditions | Source | Where | How read |
|---|---|---|---|---|---|---|---|
| Normal spectral emissivity | 0.98 to 0.99 | | | SWCNT super-growth forest (C2H4 + water, 750 °C), 460 µm, 0.07 g/cm³, at 373 K, 5 to 12 µm, top surface, vacuum | Mizuno et al. 2009, PNAS 106, 6044 | Fig. 1 | full text (second agent); abstract checked |
| Emissivity vs height and density | above 0.97 at 2 µm tall; above 0.98 above 50 µm; 0.987 above 2.33 mg/cm²; no trend over 0.029 to 0.084 g/cm³ | | | as above | Mizuno et al. 2009 | text, Fig. 3, Fig. S1 | full text (second agent) |
| Hemispherical reflectance | 0.01 to 0.02 (absorptance 0.98 to 0.99) | 0.2 to 20 µm | | 300 to 500 µm forests, near-normal incidence, no measurable transmission | Mizuno et al. 2009 | Fig. 4A, B | full text (second agent); 1 − R computed |
| Total integrated reflectance | 0.045 % (absorptance 0.99955) | 457 to 633 nm | | low-density VA-MWCNT array, top surface | Yang et al. 2008, Nano Lett. 8, 446 | abstract | abstract (density not verified) |
| Absorption while hot | above 98 %, reflectivity below 2 % | | | MWCNT forest (about 5 nm tubes) on Fe/Al2O3 on fused silica, in situ at growth temperature, 532 nm | Bock et al. 2012, APL 100, 013112 | p. 013112-2 | full text (second agent) |
| Side-face reflectance | not found; carbon-infiltrated forest side walls "not as absorbent as as-grown CNTs" (qualitative) | | | | Westover et al. 2022, Opt. Express 30, 22679 | p. 5 | full text (second agent) |
| Forest emissivity at 500 to 750 °C | not found | | | | | | not found |
| Absorption coefficient, VA-SWCNT film | 0.147 µm⁻¹ (absorbance per µm; 1/e depth 2.95 µm if decadic, 6.8 µm if natural) | 3 to 7 µm | | ethanol CVD on quartz, 488 nm, normal incidence, measured during growth | Einarsson et al. 2008, Carbon 46, 923 | sec. 3.1 | full text (second agent, arXiv 0708.1682) |
| Density of those films | 0.036 g/cm³ (3.0 × 10⁻³ mol C/cm³) | | | VA-SWCNT films | Murakami et al. 2005, Carbon 43, 2664 | sec. 4.3, Fig. 10a | full text (second agent) |
| Absorption per C atom, that film vs graphite | 0.8 to 1.9 × 10⁻¹⁸ cm² (natural or decadic reading) vs graphite's 3.1 × 10⁻¹⁸ at 488 nm: 0.26 to 0.6 times graphite | | cm² | from the two rows above and item 4 | | | computed |
| Polarization | "5-times drop in the absorbance for normal compared with parallel incident light" | | | VA-SWCNT | Mizuno et al. 2009 citing Murakami et al. 2005, PRL 94, 087402 | text near Fig. 6 | full text (second agent) |
| Raman-signal-weighted depth (model) | 2.4 to 3.9 µm for films 3.9 to 17 µm thick | | µm | 488 nm, model | Ishikawa et al. 2013 | Table 1 | full text (second agent) |
| MWCNT forest absorption coefficient in the visible; measured Raman probing depth | not found | | | | | | not found |

Reading: the top face absorbs 0.98 to 0.99 (Mizuno, Yang, and Bock's 98 % at growth temperature); no
measurement exists for a forest's side face or for emissivity at 500 to 750 °C. Scaled from Einarsson's
SWCNT film by density, a forest absorbs 532 nm light within about 3 µm × (0.036 g/cm³ / ρ): 1 to 3 µm for
ρ = 0.03 to 0.1 g/cm³ (double for the natural-log reading), about 5 times shorter on the side face with
light polarized along the tubes. Forests are optically thick within 10 µm, so for heating every spot here
is a surface source, and backscatter Raman samples about half the 1/e depth. Because the film absorbs 0.26
to 0.6 times as much per atom as graphite, β could be up to 2 to 4 times the graphite-like values in item 4
if the Raman cross-section per atom does not fall in step (it does fall for light across the tubes, by the
same depolarization).

## 9. Gas Raman cross-sections (ethylene, hydrogen)

| Quantity | Value | Range | Units | Conditions | Source | Where | How read |
|---|---|---|---|---|---|---|---|
| N2 Q branch (2331 cm⁻¹) | 4.2 ± 0.2 × 10⁻³¹ at 514.5 nm (other entries 3.8 to 4.4); 5.4 ± 0.3 × 10⁻³¹ at 488 nm | 3.3 to 5.5 × 10⁻³¹ | cm²/sr | | Hyatt, Cherlow, Fenner, Porto 1973, JOSA 63, 1604 | Table II | table on the publisher's abstract page (second agent) |
| N2 Q at 532 nm | 3.6 to 3.8 × 10⁻³¹ | 2.2 to 3.8 × 10⁻³¹ from every table entry | cm²/sr | scattered-frequency⁴ scaling (× 0.859 from 514.5 nm, × 0.676 from 488 nm) | from Hyatt et al. 1973 | | computed |
| H2 Q branch (4155 to 4161 cm⁻¹, all J), relative to N2 | 2.62 (so 9.4 to 10 × 10⁻³¹ cm²/sr at 532 nm) | 2.2 to 2.62 | | | Schrötter and Klöckner 1979, as tabulated by Singh and Muller 2023, Anal. Chem. 95, 3703 | Table 3 | secondary; absolute value computed |
| C2H4 ν1 (3020 cm⁻¹), relative to N2 | 5.57 | | | | Schrötter and Klöckner 1979 via Singh and Muller 2023 | Table 3 | secondary |
| C2H4 ν3 (CH2 scissor, 1342 cm⁻¹) | about 2.8 × N2 (about 1.0 × 10⁻³⁰ cm²/sr at 532 nm); Bose factor about 1.17 at 1000 K | approximate | | Singh and Muller say ν1 exceeds it "by approximately a factor of two" | Singh and Muller 2023 | pp. 16-17 | secondary; computed (5.57/2 × N2) |
| C2H4 ν2 (C=C stretch, 1623 cm⁻¹) | not found (Fenner et al. 1973 did not measure C2H4; Magnotti et al. 2015, JQSRT 163, 80, has ethylene spectra at 300 to 900 K relative to N2 but was blocked) | | | | | | not found |
| C2H4 band centers | ν3 1343.3, ν2 1626.2 (Q branches; ν2 in Fermi resonance with 2ν10); older gas values 1342.4 and 1623.3 | | cm⁻¹ | | Mol. Phys. 102 (2004), "The ν2, ν3 and 2ν10 Raman bands of ethylene" | | search summary only (not opened, DOI not checked) |
| CH4 ν1 (2917); C2H2 ν2 (1973), relative to N2 | 7.6; 8.55 | | | | Schrötter and Klöckner 1979 via Singh and Muller 2023 | Table 3 | secondary (CH4 ν2 at 1534 cm⁻¹ not found) |
| H2 pure-rotational S lines | S(4) 1246.10; S(5) 1447.28; S(6) 1637.05; S(7) 1814.49 | | cm⁻¹ | | Roueff et al. 2019, A&A 630, A58 (S(4)); S(5) to S(7) from wavelengths in a 2026 A&A table | | search summaries (pages blocked); S(5) to S(7) computed as 10⁴/λ |
| H2 polarizability anisotropy γ | 0.362 × 10⁻²⁴ (measured at 480 and 514.5 nm); static 0.302 to 0.308 × 10⁻²⁴ for J = 0 to 2 | about ±10 % | cm³ | | Carlson and Fenner 1972, ApJ 178, 551; Oklopčić, Hirata, Heng 2016, ApJ 832, 30 (Table A1, eq. A1) | abstract; table | abstract; computed |
| H2 S(J) line cross-section, per molecule in level J, 532 nm | S(4) 0.95 to 1.37; S(5) 0.88 to 1.27; S(6) 0.83 to 1.19 (all × 10⁻³⁰) | | cm²/sr | dσ/dΩ = (7/45)·b_J·γ²·k_s⁴, b_J = 3(J+1)(J+2)/[2(2J+1)(2J+3)], k_s = 2πν̃_s (we rechecked S(5)) | | | computed |
| Fraction of H2 in level J at 1008 K (equilibrium ortho:para) | J = 4: 0.069; J = 5: 0.111; J = 6: 0.017 | | | level energies 1168.8, 1740.2, 2414.8 cm⁻¹ | | | computed (rechecked) |
| H2 S-line cross-section per H2 molecule at 1008 K | S(4) 0.65 to 0.94 × 10⁻³¹ (1246 cm⁻¹); S(5) 0.98 to 1.41 × 10⁻³¹ (1447 cm⁻¹, between D and G); S(6) 1.4 to 2.0 × 10⁻³² (1637 cm⁻¹, on the G/D′ shoulder) | | cm²/sr | | | | computed |
| Gas number density, 1 atm, 1008 K | 7.28 × 10¹⁸ | | cm⁻³ | ideal gas | | | computed |

Reading: today's `sigma_nu3_cm2_sr` (5.0 × 10⁻³¹) is about half the only number found (about 1.0 × 10⁻³⁰,
from a "factor of two" statement); `sigma_nu2_cm2_sr` (8.0 × 10⁻³¹) has no source and should stay flagged
until Magnotti et al. 2015 is read (a blocked-site-search retry). Per millimeter of 1 atm gas at 1008 K
seen like the focal plane, 58 % C2H4 gives a ν3 line of 7.28 × 10¹⁷ × 0.58 × 1.0 × 10⁻³⁰ × 1.17 =
4.9 × 10⁻¹³ sr⁻¹, about 2.5 % of the forest's G band at β = 2 × 10⁻¹¹ (computed): a narrow line on the D
band that the blank must remove. The H2 S lines are 10 or more times weaker per volume (42 % H2). The H2 Q
branch would be a handy in-situ intensity reference, but at 532 nm it falls at 683 nm, beyond the 650 nm
short-pass in `detector.shortpass_nm`.

## 10. Laser heating measured on CNT forests and bundles in Raman

| Quantity | Value | Range | Units | Conditions | Source | Where | How read |
|---|---|---|---|---|---|---|---|
| Rise at 0.7 mW (authors' estimate) | 200 to 300 K (290 to 430 K/mW) | | K | VA-SWCNT film on Si, 488 nm, 40x objective, about 4 µm spot (assumed), 20 to 30 Torr | Ishikawa et al. 2013 | sec. 3.2, Fig. 4b | text (second agent); K/mW computed |
| Laser CVD hot spot | above 700 °C at 70 mW or more; Raman at the center "saturated by black body radiation" | | | 532 nm, 1 µm spot, MWCNT forest on Fe/Al2O3 on fused silica | Bock et al. 2012 | p. 013112-2 | full text (second agent) |
| MWCNT G shift under laser heating | G shifts linearly down with power density; laser alone heated MWCNTs to several hundred °C (T from their glow) | 1 to 10 mW/µm² | | MWCNT on Si or quartz, 785 nm | Ek Weis 2011 thesis | ch. 7, Fig. 7.8, Table 3 | full text |
| Polarization switches heating | G and 2D downshift (up to 24 cm⁻¹) depends on the angle between polarization and tube axis | | | isolated MWCNTs | Zdrojek et al. 2012, PRL 108, 225501 | text p. 3 (arXiv 1207.5664) | full text |
| Oxygen | irreversible rise in Raman efficiency and film k when O2 is present | up to about 1.4 MW/cm² | | SWCNT and MWCNT films, vacuum vs gas | Mialichi et al. 2013, JAP 114, 024904 | abstract | abstract |
| "Enough to ignite nanotube forests in ambient air" | 12 mW/µm² | | | as stated in Finnie et al. 2009 (row R15 in precedents.md) | Finnie, Li-Pook-Than, Lefebvre 2009 | | secondary (precedents.md) |
| MWCNT forest K/mW from G shift or AS/S | not found | | | | | | not found |
| Model check (semi-infinite orthotropic forest, uniform disk, steady state, no radiation) | top face: ΔT/P = 1/(π a √(k_ax k_tr)); side face about 2 times that (factor 2K(1 − k_tr/k_ax)/π, K the complete elliptic integral). With the item 7 cases: a = 50 µm: 3.7 to 32 K/mW (top), 7.4 to 61 K/mW (side); a = 400 µm: 0.5 to 4 K/mW (top), 0.9 to 7.6 K/mW (side) | | K/mW | | | | computed (second agent; top-face numbers rechecked) |

Reading: no measured K/mW exists for a millimeter MWCNT forest; the only Raman laser-heating fits are on thin
SWCNT films on Si, where the substrate dominates. The closed-form numbers above are the comparison for
`heating.py`: at 50 mW into a 50 µm side spot they give a rise of hundreds to thousands of kelvin, which is
why the model must cap the power (line focus, or a spot of several hundred micrometers).

## Sources

PENDING
