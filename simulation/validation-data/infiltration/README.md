# Infiltration validation data (Run 7: carbon CVI of CNT forests)

Literature data for Run 7's chemical vapor infiltration (CVI) model: pyrolytic carbon (PyC)
deposition kinetics from ethylene, carbon CVI of CNT assemblies (coating, density and mechanics
against time and temperature), gas diffusion in forests, and one classical CVI benchmark. Format:
`../SCHEMA.md`. Sources: `references.md`; query log: `sources.md`; papers still needed:
`needs-full-text.md`.

## Datasets

| File | What | Serves | Rows | Extraction | Access |
|---|---|---|---|---|---|
| `pyc_deposition_rate_ethylene_compiled.csv` | PyC surface kinetics: Arrhenius rate constants (C2H4: A 72.4 m/s, EA 155 kJ/mol; C2H2; C6H6) and H2 inhibition constants (Li2008, Li2007); an independent lumped set for C2H2, C6H6 and PAHs from a propane model (Vignoles2004); pseudo-homogeneous C2H4 and C2H2 constants with EA 280 kJ/mol and Tesner's EA ranges by precursor class (Lacroix2009); mean deposition rates, apparent first-order constants and apparent order (0.60-0.71) at 900 C, 2-15 kPa pure C2H4, tau 0.25-1 s, A/V 3.2 /mm computed from Norinaga2006 PyC yields | Run 7, Run 3 | 34 | table/text-transcribed; computed (agent-derived) | oa (KIT author copies; HAL manuscript and thesis) |
| `faraji2015_acetylene_cvi_cnt_sheets.csv` | mean CNT diameter (TEM) and bulk density of stacked aligned CNT sheets after 0, 60, 120 min of PyC CVI (acetylene, 800 C, 30 Torr) | Run 7 | 3 | text-transcribed | oa (RSC accepted manuscript) |
| `li2008_methane_cvi_felt_density_vs_time.csv` | classical CVI benchmark: bulk density of carbon-fiber felts (Vf 0.071, 0.142) against methane CVI time, 1368 K, 22.5 kPa | Run 7 | 13 | vector-extracted | oa (KIT author copy) |
| `li2008_methane_cvi_felt_density_profiles.csv` | classical CVI benchmark with a spatial profile: measured bulk density of the Vf 0.071 felt in four layers and four positions after 30 h (layer 2 absent in the source) and 90 h of methane CVI, 1368 K | Run 7 | 28 | vector-extracted | oa (KIT author copy) |
| `li2007_methane_h2_cvi_felt_density_profiles.csv` | hydrogen-inhibition CVI benchmark: measured and simulated bulk density at 5 and 15 mm from the felt center after 120 h of methane CVI (20 kPa CH4 with 0, 4, 10 kPa added H2, 1368 K) | Run 7 | 12 | vector-extracted | oa (KIT author copy) |
| `zheng2013_propane_pyc_on_cnt_vs_temperature.csv` | mean MWCNT diameter after 10 min of PyC CVD from propane (20 kPa) at 800-1000 C, with 20 ml/min H2 and without H2 | Run 7 | 12 | digitized-raster | oa (authors' accepted manuscript, NAOSITE) |
| `lik2013_methane_cvd_on_mwcnt_sheets.csv` | MWCNT diameter (15-20 nm to 200-250 nm) against non-catalytic methane CVD time (10-120 min) in thin aligned sheets cleaved from a 6 mm forest, 1150 C, 150 Torr | Run 7 | 5 | text-transcribed | oa (Sci. Rep., CC BY-NC-ND) |
| `byu_short_infiltration_diameter.csv` | BYU CNT diameter after 0-30 s (Roberts2026) and 2-15.5 min (Bowden2023) of infiltration at 900 C | Run 7 | 7 | table/text-transcribed | oa (CC BY) |
| `sypherd2019_infiltration_matrix.csv` | BYU infiltration matrix: temperature, time and H2 flow against diameter, density, strength | Run 7, Run 6 | 44 | table-transcribed | oa |
| `fagergren2018_diameter_vs_density.csv` | BYU coated-CNT diameter against CI-CNT density | Run 7 | 85 | digitized-raster | oa |
| `snow2020_density_vs_beam_width.csv` | BYU density, stiffness and porosity against beam width (non-uniform infiltration) | Run 7 | 96 | table-transcribed | oa |
| `fazio2012_infiltration_time_mechanics.csv` | BYU Ar + C2H4 infiltration, 30 vs 120 min, mechanics | Run 7, Run 6 | 6 | table-transcribed | oa |
| `wood2011_ar_c2h4_infiltration_mechanics.csv` | BYU REQ-312 recipe (900 C, Ar + C2H4), moduli and yield stress | Run 7, Run 6 | 4 | table-transcribed | oa |
| `song2011_si_infiltration_depth_profile.csv` | Si LPCVD into a BYU forest: diameter against depth (reaction-diffusion test) | Run 7 | 11 | digitized-raster | oa |
| `kane2018_knudsen_diffusion_in_forest.csv` | Knudsen diffusivity in a BYU forest (ALD) and the Szmyt geometric model | Run 7 | 6 | text-transcribed; computed | oa |
| `faraji2015phd_cnt_diameter_density_vs_cvi_time.csv` | NC State dissertation, acetylene CVI (800 C, 30 Torr, 600 sccm): mean CNT diameter with SD (TEM, 100 tubes) of single 20 um sheets after 0-80 min (Table 4.1), bulk density of 3 mm sheets after 0, 30, 80 min before and after 2150 C (Fig. 4.3), and the chapter 6 and 7 foams (0-120 min) | Run 7 | 17 | table-transcribed; vector-extracted; text-transcribed (per row) | oa (NC State ETD) |
| `faraji2015phd_cyclic_cvi_density_diameter.csv` | same recipe in 20 min cycles: bulk density and mean CNT diameter after 0-4 cycles, graphitized at 2150 C after every cycle or once at the end (Figs. 5.3, 5.5) | Run 7 | 15 | vector-extracted | oa (NC State ETD) |
| `faraji2015phd_foam_properties.csv` | 60 and 120 min foams (3.8, 9.2 mg/cm3): axial and transverse thermal diffusivity before and after 2150 C (Fig. 6.5), conductivity, absorbed energy over 100 compression cycles (Fig. 6.4A), stress, residual strain, resistance; electrical conductivity of 0-80 min sheets (Table 4.3) | Run 7, Run 6 (loose) | 42 | vector-extracted; text- and table-transcribed (per row) | oa (NC State ETD) |
| `faraji2015phd_compression_cycles.csv` | the same foams, compression cycles 1, 10, 50, 100 along and across the CNTs: stress at 80 % strain, peak stress at 90 %, loop energies and loss coefficient from the Fig. 6.3 curves, beside the printed Fig. 6.4A energies (100x too high) | Run 7, Run 6 (loose) | 16 | vector-extracted; energies computed | oa (NC State ETD) |

The first seven rows (`pyc_deposition_rate_ethylene_compiled`, `faraji2015_...`, the two
`li2008_...` sets, `li2007_...`, `zheng2013_...` and `lik2013_...`) were added by the second
infiltration helper; the BYU and
diffusion sets by the first (details in `references.md`). Scripts: `compute_norinaga2006_pyc_rates.py`
(rates from the Norinaga2006 yields, no PDF needed), `digitize_li2008_fig4.py <pdf>` (Fig. 4
points), `digitize_li2008_fig7.py <pdf>` (Fig. 7 points), `digitize_li2007_fig7.py <pdf>`,
`digitize_zheng2013.py <pdf>` (raster figures), `digitize_fagergren2018.py <pdf>`. Re-plots of the
digitized points (not the published figures): `out/li2008_fig4_digitized.png`,
`out/li2008_fig7_digitized.png`, `out/li2007_fig7_digitized.png`, `out/zheng2013_figs3_7_digitized.png`.
The four `faraji2015phd_...` sets were added by the third infiltration helper:
`faraji2015phd_figures_and_tables.py <etd.pdf> [--plot out/faraji2015phd_digitized.png]` re-extracts
the vector figures (Figs. 4.3, 5.3, 5.5, 6.3, 6.4A, 6.5), checks 32 table and text numbers against the
text layer, compares every vector-extracted value in the CSVs with a fresh extraction (largest
difference 0.05, the CSV rounding) and draws `out/faraji2015phd_digitized.png` (diameter and
density against time, and density gain against the TEM diameter ratio).

## Cross-checks (agent-derived, Run 10)

- Li2008's ethylene rate constant extrapolated to 900 C (9.1e-06 m/s) lies inside the range of the
  apparent constants computed from Norinaga2006 at 900 C (4.4e-06 to 2.0e-05 m/s), although the Li
  fit is quoted at 1368 K and its temperature range is not stated.
- BYU coating rate: at 900 C, 1 atm, C2H4/H2 338/331 sccm (about 51 kPa C2H4), Li2008 kinetics with
  the H2 inhibition factor (0.53) give about 18-20 nm/min radial growth (PyC density 1.8-2.0
  g/cm3); scaling the Norinaga2006 15 kPa rate with the apparent order 0.6 and the same factor gives
  11-12 nm/min. Bowden2023 implies about 11 nm/min radial (`byu_short_infiltration_diameter.csv`).
  So the literature kinetics are within a factor of 2 of the BYU rate without any fitting.
- Li2008's C2H4 surface constant as a reaction probability, gamma = 4 k_s / v_mean with
  v_mean = (8RT/(pi M))^0.5: 9.2e-09 at 800 C, 3.9e-08 at 900 C, 7.2e-08 at 950 C (times 0.53 with
  the BYU H2 inhibition factor). Boettcher2007 (methane on SWCNT films, 1100 C, 20 kPa; read, not
  extracted) estimated 1e-9 rising to 1e-6 from SEM, but its stated mean rate (6e-14 g/s per cm2)
  would deposit about 0.002 nm in 120 min, not the 800 nm spheres it shows, so those numbers are
  not used.
- Li2008 Fig. 4: the time-zero densities equal the stated fiber volume fractions times a fiber
  density of 1.75-1.8 g/cm3.
- Li2008 Fig. 7 against Fig. 4: the mean of the digitized pieces is 0.887 g/cm3 at 30 h and 1.770
  g/cm3 at 90 h, 2.3 % and 0.8 % below the whole-felt values in Fig. 4 (0.907 and 1.784), so the two
  extractions agree (piece volumes are not given, so the means are unweighted). At 30 h the
  middle pieces are 0.09-0.12 g/cm3 denser than the edge pieces in every layer, which is the
  center-to-boundary densification the paper attributes to gas-phase maturation and hydrogen
  inhibition (p. 1101: small hydrocarbons diffuse in, hydrogen diffuses out, aromatics form in the
  pores). An isothermal CVI model with one first-order precursor deposits fastest at the outer
  surface and cannot reproduce it (agent reasoning).
- Li2007 Fig. 7 (120 h, 20 kPa CH4): with no added H2 the felt ends slightly denser at 15 mm than at
  5 mm (1.879 against 1.840 g/cm3); 4 and 10 kPa of added H2 lower the density at 15 mm to 1.750 and
  1.352 g/cm3 and make the middle denser (by 0.10 and 0.20 g/cm3). The authors' model matches the 0
  and 4 kPa cases within 0.07 g/cm3 and overpredicts the 10 kPa case by 0.19-0.25 g/cm3, as the paper
  says. The BYU recipe carries about as much H2 as C2H4, so Run 7's inhibition term matters.

## Disagreements between sources

- Faraji2015 is internally inconsistent: the TEM diameters (31 to 78 to 148 nm) imply at least 6.3x
  and 22.8x the carbon per tube length after 60 and 120 min, but the bulk density rises only 2.4x and
  5.8x. Use the two measures as bounds. The dissertation (Faraji2015PhD) does not resolve this
  with data: it shows the same mismatch in every series (chapter 4 sheets, chapter 5 cycles,
  chapter 6 foams) and the author attributes it, twice, to less ordered and less dense outer PyC
  (p. 76 and p. 109). Agent arithmetic: for the density gain and the TEM diameters to agree, the
  coating would have to average 0.22-0.26 of the tube's mean density from 60 min on (0.12-0.23 in
  the chapter 5 cycles), i.e. 0.44-0.55 g/cm3, against 1.5-2.1 g/cm3 for PyC, so a less dense
  outer layer alone is unlikely to explain it. At 30 min the factor is 0.68, so the two measures
  agree better early. In chapter 4 the diameters (single 20 um sheets) and densities (3 mm sheets)
  come from different samples. The density gain is linear in time (chapters 4 and 5) while the TEM
  diameter accelerates (0.26 nm/min radial over the first 40 min, 0.59 nm/min from 40 to 80 min).
  For Run 7: treat density (mass gain) as the measure of deposited carbon and the TEM diameter as
  the coating envelope.
- Li2008's acetylene rate constant extrapolated to 800 C and 4 kPa predicts about 3.2-3.6 nm/min of
  radial growth; Faraji2015's TEM diameters give 0.39-0.58 nm/min (6-9x lower; the extrapolation
  over about 300 K and the cold-wall start in vacuum may explain part of it). The dissertation's
  single 20 um sheets (no diffusion limit) give 0.26 nm/min over the first 40 min, and the mass
  gain of every series is equivalent to 0.14-0.18 nm/min of solid coating, i.e. 17-26x below the
  Li2008 extrapolation (agent arithmetic; faraji2015phd_cnt_diameter_density_vs_cvi_time.csv).
- Faraji2015PhD text p. 131 gives the transverse thermal diffusivities of the 60 and 120 min foams
  as approximately 4 and 9 mm2/s, but Fig. 6.5 shows 9.53 and 4.13 mm2/s, and the author's own
  conductivities (0.026, 0.027 W/(m K)) follow from the figure: the text has them swapped.
  Smaller slips: chapter 4's conclusion gives 39 to 45 walls where Table 4.2 and p. 83 give 35 to 41;
  chapter 7 gives the primary growth as 15 min (p. 143) and 20 min (p. 146).
- Faraji2015PhD Fig. 6.4A and the text (about 1150 kJ/m3 absorbed and 626 kJ/m3 dissipated in the
  first longitudinal cycle of the 120 min foam, p. 127) are 97-101 times the area under the
  stress-strain curves of Fig. 6.3 (11.5 and 6.3 kJ/m3): strain was evidently integrated in
  percent. The curves' own peak (72.9 kPa at 90 % strain) caps the area at 66 kJ/m3, and the text's
  2.4 kPa at 80 % strain matches Fig. 6.3, so the energies, not the stresses, are off
  (`faraji2015phd_compression_cycles.csv` recomputes them; agent-derived).
- The apparent deposition rate from ethylene computed from Norinaga2006 falls with residence time
  (by 2.0-2.6x from 0.25 to 1 s at fixed pressure), whereas the Li2008 rate constants (at 900 C,
  C6H6 about 11x and C2H2 about 3.6x the C2H4 value) imply that the rate should hold or rise as
  acetylene and aromatics form, and Lacroix2009's account of Becker and Huettinger 1998 (1000 C)
  says the measured rate rose with residence time; possible causes are H2 inhibition from
  ethylene pyrolysis and the averaging over a 40 mm honeycomb. Run 7 should not use a single
  residence-time-independent rate without checking this.
- Acetylene surface rate constant at 900 C: Vignoles2004 (propane model, 31.4 m/s, 120 kJ/mol)
  gives 1.4e-04 m/s, 4.3x Li2008's 3.3e-05 m/s; both are fits that the authors say are not unique,
  so the C2H2 route carries at least a factor of 4 uncertainty.
- Activation energy for deposition from C2H4: 155 kJ/mol (Li2008, surface constant fitted to
  Huettinger-group data, which Lacroix2009 places at 1000 C; inside Tesner's 135-155 kJ/mol for
  unsaturated hydrocarbons, secondary) against 280 kJ/mol (Lacroix2009,
  pseudo-homogeneous fit of propane CVI rates at 900-1050 C, one EA shared with C2H2). From 800 to
  950 C the rate rises 8.4x with 155 kJ/mol and 47x with 280 kJ/mol (agent arithmetic); the BYU
  temperature series (sypherd2019, 800-950 C) is the place to decide.
- Temperature dependence on CNT walls: Zheng2013 (propane, 20 kPa, CNT powder, 10 min) sees no
  deposit at 800 C with H2, then 0.32 nm/min of radial growth at 900 C and 1.09 nm/min at 940 C, an
  apparent 340-400 kJ/mol (agent arithmetic), above both ethylene fits in the compiled file (155 and
  280 kJ/mol) and far below the BYU ethylene rate at 900 C (about 11 nm/min, 1 atm). The authors
  attribute the onset to nucleation on the basal-plane CNT surface, and they got no deposit from
  methane on these CNTs up to 1000 C. If nucleation is the cause (agent reasoning, not shown by the
  data), a surface rate constant alone will not capture it, so Run 7 should check the BYU short-time
  data (0-30 s, `byu_short_infiltration_diameter.csv`) for a delay before steady coating growth.
  Those data already show one: +2.7 nm of diameter in the first 15 s and +12.4 nm in the next 15 s
  (Roberts2026), which a heat-up transient could also explain.
- Li2007 gives 20 kPa CH4 and a residence time of 0.1 s for its 120 h felt runs; Li2008 gives 22.5 kPa
  CH4 and an inlet velocity of 0.45 m/s for its 30-120 h runs on the same 7.1 % felt at 1368 K. Both
  cite Zhang and Huettinger 2002 (needs-full-text, low), so check which applies before simulating.
- Lacroix2009 Tableau 2-2 reprints the Li2008 hydrogen inhibition constants with C2H2 and C2H4
  swapped; Li2008 Table 1 and Li2007 Eqs. 12-13 agree (C2H4 1.104, C2H2 3.269).
- Earlier helper: Sypherd2019 Table 2.1 has its temperature and time columns transposed relative to
  the thesis's own figure and text (see that CSV's notes).

## Limits

- `pyc_deposition_rate_ethylene_compiled.csv`: Li, Vignoles and Lacroix rows are fitted parameters,
  not measurements (the Lacroix pre-exponentials are per reactor volume, so only their EA
  transfers); the Li rows rest on Becker and Huettinger 1998 (not read; needs-full-text item 1).
  Norinaga rows are pure ethylene at 2-15 kPa, not 1 atm with Ar or H2, and depend on the A/V basis (about +/-15 %).
- `faraji2015_acetylene_cvi_cnt_sheets.csv`: acetylene at 4 kPa on drawn sheets (volume fraction
  0.0008), not ethylene at 1 atm in a forest (about 0.01); three time points, no spread.
- `li2008_methane_cvi_felt_density_vs_time.csv` and `li2008_methane_cvi_felt_density_profiles.csv`:
  methane at 1368 K, mm-scale felt pores and 100 h time scale; solver benchmarks only. The profile
  set has no piece sizes or error bars, and no layer 2 points at 30 h. `li2007_methane_h2_cvi_felt_density_profiles.csv`: two
  positions per case; the 0 kPa measured point at 15 mm is hidden under the simulated one and is
  inferred from the drawing paths.
- `zheng2013_propane_pyc_on_cnt_vs_temperature.csv`: propane, not ethylene; loose CNT powder at
  20 kPa, not a forest at 1 atm; one 10 min run per temperature; the 940 C no-H2 point may be biased
  by TEM sampling (the authors' note).
- `lik2013_methane_cvd_on_mwcnt_sheets.csv`: methane at 1150 C and 1.25 kPa; diameters are
  approximate ranges; the source's "~2 nm/min radial" rate is the diameter rate (the radius grows
  about 0.9 nm/min).
- No open dataset was found for ethylene CVI of a CNT forest at 800-950 C and 1 atm outside BYU's
  own theses. The NC State dissertation (Faraji2015PhD, read 2026-12-11) has the systematic
  coating-against-time series, but for acetylene at 4 kPa and one temperature (800 C) only, on
  drawn sheets and sheet stacks rather than forests, with no ethylene runs, no temperature series
  and no depth profiles (it reports uniform coating through the stack thickness from SEM only).
- `faraji2015phd_...` sets: one sample per point and no density error bars; the chapter 4
  diameters and densities come from different samples; the chapter 5 cyclic diameters are after
  graphitization; Fig. 6.4B (DMA) and Fig. 6.7 (oil absorption) were not extracted.
