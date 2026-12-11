# Validation data from the literature (Run 10)

Published measurements that the simulation wave's models (Runs 1 to 9, and Run 11's machine-learned
potentials) can be checked against, each as a CSV with units, its source (DOI, figure or table, page)
and how the numbers were extracted. Part of the simulation and analysis wave on PR 42
([`../WAVE.md`](../WAVE.md)). **Status: in progress (2026-12-11).** Batches land in this order:
forest mechanics and growth curves, then pyrolysis species, then thermal properties and part ratings,
then infiltration, ReaxFF and mesocnt benchmarks.

Every number here is a literature value or a maker's rating. None was measured on this instrument,
which does not exist yet.

## How to use it

```python
import pandas as pd
df = pd.read_csv("simulation/validation-data/forest-mechanics/<dataset>.csv", comment="#")
```

The `#` header block of each file gives the source, figure and page, conditions (temperature,
pressure, gas, catalyst, density, height), the extraction method and its reading uncertainty, and
what was checked against the full text. The format is in [`SCHEMA.md`](SCHEMA.md);
`python simulation/validation-data/check_datasets.py` checks every file against it (exit 1 on any
error) and `--index` rewrites the table below and [`INDEX.csv`](INDEX.csv).

Extraction words: `table-transcribed` and `text-transcribed` (typed from the paper),
`vector-extracted` (read from the PDF's vector paths, exact to the drawing), `digitized-raster`
(picked from a raster image, with the stated reading uncertainty), `computed` (from a correlation the
source gives). Access words: `oa` (an open copy was read), `byu-network` (publisher full text read
through the lab Pi's browser), `vendor-page`, `abstract-only` (not validation-grade; say so if used).

## Which run uses what

| Run | Folder here | What to validate against |
|---|---|---|
| 1 Thermal FEA | [`thermal/`](thermal/) | temperature-dependent properties of the cell materials; makers' temperature and ramp limits for the viewport, copper gaskets, FKM O-rings, feedthroughs and heater |
| 2 Reactor CFD | [`thermal/`](thermal/), [`gas-chemistry/`](gas-chemistry/), [`growth/`](growth/) | furnace heated length and limits; residence-time conditions of the thermal-treatment studies; preheat effect on growth |
| 3 Gas chemistry | [`gas-chemistry/`](gas-chemistry/) | ethylene pyrolysis species against residence time and temperature (mechanism validation); species after thermal treatment in CNT studies |
| 4 Structural FEA | [`thermal/`](thermal/) | aluminum and steel elastic properties (the frame's section properties come from the extrusion maker, outside this folder) |
| 5 Power and utilities | [`thermal/`](thermal/) | heater and furnace ratings; water properties for the cooling loop |
| 6 Forest mechanics | [`forest-mechanics/`](forest-mechanics/) | compression and indentation curves, moduli, plateau stresses and recovery against density and height; density gradients; anisotropy; temperature dependence |
| 7 Infiltration | [`infiltration/`](infiltration/), [`growth/`](growth/) | pyrolytic carbon deposition rates; mass gain and fill of infiltrated forests; forest porosity and spacing |
| 8 ReaxFF | [`md-mesoscale/`](md-mesoscale/) | published Fe/C/H force-field test cases; carbon diffusion and solubility in iron |
| 9 Mesoscale | [`growth/`](growth/), [`forest-mechanics/`](forest-mechanics/), [`md-mesoscale/`](md-mesoscale/) | height curves with termination, density and alignment evolution; forest compression; the mesoscopic model's published reference runs |

Already in the repo and not repeated here: 25 in-situ height curves of Einarsson et al. (2008), read
exactly from the vector figure of arXiv:0708.1682v2, in
[`../growth-kinetics/data/einarsson2008_fig3.csv`](../growth-kinetics/data/einarsson2008_fig3.csv).

## Datasets

<!-- index:start -->
| Dataset | What | Serves | Rows | Extraction | Access |
|---|---|---|---|---|---|
| [`forest-mechanics/forest_mechanics_compiled.csv`](forest-mechanics/forest_mechanics_compiled.csv) | Compression, indentation and cyclic-loading properties of vertically aligned CNT forests and micropillars, one row per forest/test condition, with growth, geometry and test conditions | Run 6 (forest mechanics FEA: homogenized anisotropic density-graded foam model, flat-punch and shaped-tip indentation, cyclic loading, load-cell and stage sizing); Run 9 (mesoscale mesocnt compression: modulus against density and waviness) | 9 | table-transcribed+text-transcribed | oa |
| [`forest-mechanics/pathak2013si_figS9_micropillar_cycles.csv`](forest-mechanics/pathak2013si_figS9_micropillar_cycles.csv) | Engineering stress against engineering strain, in situ flat-punch compression of three VACNT micropillars with unloading (S9b square pillar at the substrate edge; S9c square pillar in the substrate interior, five load-unload cycles to increasing strain; S9d circular pillar in the substrate interior) | Run 6 (forest mechanics FEA: micropillar/flat-punch compression, cyclic loading, hysteresis, unloading modulus); Run 9 (mesoscale: buckling plateau, densification, recovery) | 3290 | vector-extracted | oa |
| [`gas-chemistry/Norinaga2008_c2h4_pyrolysis_8kPa_major.csv`](gas-chemistry/Norinaga2008_c2h4_pyrolysis_8kPa_major.csv) | Outlet mole fractions of the major products of pure-ethylene pyrolysis in a flow reactor at 8 kPa and 0.5 s space time vs quasi-isothermal-zone temperature (1073-1373 K), experimental points | Run 3 (Cantera plug-flow / reactor-network models of ethylene pyrolysis; mechanism choice and validation); Run 7 (pyrolytic carbon precursors: C2H2, C4H4, 1,3-C4H6, C6H6); Run 2 (residence-time sensitivity, indirectly) | 43 | digitized-raster | oa |
| [`gas-chemistry/Norinaga2008_reactor_temperature_profiles.csv`](gas-chemistry/Norinaga2008_reactor_temperature_profiles.csv) | Measured axial temperature profiles of the Norinaga flow reactor (8 kPa ethylene, acetylene and propylene pyrolysis) for the seven quasi-isothermal-zone set points 1073-1373 K; the input needed to reproduce Norinaga2008_c2h4_pyrolysis_8kPa_major with a plug-flow model | Run 3 (plug-flow reproduction of the Norinaga 2008 data); Run 2 (example of a measured hot-zone profile and its ramps) | 132 | digitized-raster | oa |
| [`growth/hart2006_insitu_kinetics.csv`](growth/hart2006_insitu_kinetics.csv) | In-situ VA-MWCNT forest (film) thickness vs growth time on a resistively heated platform with decoupled gas pre-treatment (tube furnace or heated pipe), C2H4/H2 on Fe/Al2O3, 1 atm, 20 runs (laser displacement) | Run 9 (population/collective growth-termination model fits); Run 3 and Run 2 (gas preheating effect on rate and lifetime); Run 1 (cold-wall cell with separate preheater) | 1338 | digitized-raster | oa |
| [`growth/meshot2020_fig6b.csv`](growth/meshot2020_fig6b.csv) | SWCNT forest height vs growth time to abrupt self-termination (C2H2/H2/H2O, 800 C, 80 mbar, Fe and Fe/Mo on Al2O3, 4 in. wafer center) | Run 9 (population and collective termination models: height curve with late acceleration and abrupt stop); Run 2 and Run 3 (gas-phase-limited supply regime, for contrast with C2H4 at 1 atm) | 98 | digitized-raster | oa |
| [`growth/meshot2020_fig6b_inset.csv`](growth/meshot2020_fig6b_inset.csv) | SWCNT forest growth rate vs growth time to abrupt self-termination (inset of Fig. 6b; C2H2/H2/H2O, 800 C, 80 mbar, Fe and Fe/Mo on Al2O3) | Run 9 (population and collective termination models: rate decay, late acceleration, abrupt stop) | 43 | digitized-raster | oa |
| [`growth/plata2009_preheat_kinetics.csv`](growth/plata2009_preheat_kinetics.csv) | In-situ VA-MWCNT forest height vs time at five gas pre-heater currents (860-1200 C), decoupled C2H4/H2 CVD on Fe/Al2O3 (laser displacement) | Run 9 (growth-termination model fits); Run 3 and Run 2 (gas preheating effect on rate and lifetime) | 313 | digitized-raster | oa |
| [`growth/plata2009_preheat_summary.csv`](growth/plata2009_preheat_summary.csv) | Terminal VA-MWCNT forest thickness and average growth rate vs gas pre-heater current (temperature), decoupled C2H4/H2 CVD on Fe/Al2O3 | Run 3 and Run 2 (gas preheating effect on growth); Run 9 (rate and lifetime vs precursor activation) | 5 | digitized-raster | oa |
| [`growth/run_to_run_variation.csv`](growth/run_to_run_variation.csv) | Run-to-run and within-run variation of CNT forest height, growth rate and density (automated vs manual CVD), with measurement repeatability | Run 9 (population/collective growth models: noise floor for fits); Run 2 and Run 3 (gas preheat: how big an effect must be to be detectable); Run 7 (forest density) | 18 | table-transcribed+text-transcribed | abstract-only+oa |
| [`infiltration/byu_short_infiltration_diameter.csv`](infiltration/byu_short_infiltration_diameter.csv) | Coated CNT diameter against carbon-infiltration time at 900 C (H2 + C2H4, 1 in. tube, BYU recipe): as-grown and short-time points | Run 7 (carbon infiltration, CVI: early-time radial deposition rate at 900 C and the as-grown tube diameter) | 7 | table-transcribed+text-transcribed | oa |
| [`infiltration/fagergren2018_diameter_vs_density.csv`](infiltration/fagergren2018_diameter_vs_density.csv) | Infiltrated CNT (column) diameter at the top of the beam cross-section against beam density, carbon-infiltrated CNT-forest beams (BYU, one point per sample) | Run 7 (carbon infiltration, CVI: links mass gain per volume to coating thickness, and so to the tube areal density and pore size); Run 6 (forest mechanics) | 85 | digitized-raster | oa |
| [`infiltration/fazio2012_infiltration_time_mechanics.csv`](infiltration/fazio2012_infiltration_time_mechanics.csv) | Bending strength, modulus and failure strain of carbon-infiltrated CNT cantilevers against catalyst Fe thickness and infiltration time (900 C, Ar + C2H4), BYU | Run 7 (carbon infiltration with an Ar + C2H4 recipe close to REQ-312: 30 vs 120 min); Run 6 (forest mechanics) | 6 | table-transcribed | oa |
| [`infiltration/snow2020_density_vs_beam_width.csv`](infiltration/snow2020_density_vs_beam_width.csv) | Beam density and bending stiffness after carbon infiltration of CNT-forest beams 200, 250 and 300 um wide, against infiltration temperature, time and H2 flow (non-uniform infiltration, BYU) | Run 7 (carbon infiltration, CVI: width dependence of mean density as a test of diffusion-limited, skin-forming infiltration); Run 6 (forest mechanics, infiltrated beams) | 96 | table-transcribed | oa |
| [`infiltration/song2011_si_infiltration_depth_profile.csv`](infiltration/song2011_si_infiltration_depth_profile.csv) | Coated-tube diameter against depth in a 400 um CNT forest after LPCVD silicon infiltration (SiH4, 530 C, 150 mTorr, 40 min): a measured reaction-diffusion profile in a BYU forest | Run 7 (carbon infiltration, CVI: tests the Knudsen-diffusion and Thiele-modulus geometry of a BYU forest with a different precursor; analog, not carbon) | 11 | digitized-raster | oa |
| [`infiltration/sypherd2019_infiltration_matrix.csv`](infiltration/sypherd2019_infiltration_matrix.csv) | Carbon infiltration of patterned CNT-forest beams (200 um wide): tube diameter, beam density, bending modulus and strength against infiltration temperature, H2 flow and time (full factorial, BYU) | Run 7 (carbon infiltration, CVI); Run 6 (forest mechanics, infiltrated beams) | 44 | table-transcribed | oa |
| [`md-mesoscale/zou2012_params_vs_lammps_fe_o_c_h.csv`](md-mesoscale/zou2012_params_vs_lammps_fe_o_c_h.csv) | Selected Fe, Fe-Fe, C-Fe and H-Fe ReaxFF parameters printed in Zou et al. 2012 (Tables 1-3) against the same parameters in the LAMMPS file ffield.reax.Fe_O_C_H (Aryanpour et al. 2010 Fe/O/H set): they differ, so the LAMMPS file is not the Zou 2012 Fe/C/H force field | Run 8 (ReaxFF force-field choice: which parameter file is which) | 37 | table-transcribed | oa |
| [`md-mesoscale/zou2012_reaxff_fech_fig5_h_paths.csv`](md-mesoscale/zou2012_reaxff_fech_fig5_h_paths.csv) | QM against ReaxFF (Fe/C/H, Zou 2012) energy along three H diffusion paths: Fe(100) hollow to subsurface tetrahedral (5b), Fe(110) three-fold to subsurface tetrahedral (5c), tetrahedral to tetrahedral in bulk FeH (5d) | Run 8 (ReaxFF force-field choice and validation) | 47 | vector-extracted | oa |
| [`md-mesoscale/zou2012_reaxff_fech_figs_bars.csv`](md-mesoscale/zou2012_reaxff_fech_figs_bars.csv) | QM against ReaxFF (Fe/C/H, Zou 2012) bar charts: Fe5C2 surface energies (Fig. 3), H atom binding energies on Fe(100) and Fe(110) by site and coverage (Fig. 4), H binding at bulk Fe sites (Fig. 5a) | Run 8 (ReaxFF force-field choice and validation) | 32 | vector-extracted | oa |
| [`md-mesoscale/zou2012_reaxff_fech_scalars.csv`](md-mesoscale/zou2012_reaxff_fech_scalars.csv) | Fe/C/H ReaxFF (Zou, van Duin and Sorescu 2012) against DFT and experiment: bcc Fe lattice constant, bcc-fcc energy, Fe surface energies, Fe3C and FeH heats of formation, H2 dissociation on Fe(100) | Run 8 (ReaxFF force-field choice and validation: reproduce these numbers with the parameter file before production MD) | 13 | text-transcribed | oa |
| [`thermal/materials_alumina.csv`](thermal/materials_alumina.csv) | Alumina ceramics, 96 % to 99.8 % Al2O3 (heater insulators G11a, fish-spine beads G11c, feedthrough insulators): density, elastic constants, k, cp, CTE, strength and thermal-shock difference, maker datasheets (CoorsTek, Kyocera) and NIST's evaluated data for sintered alumina at 20, 500 and 1000 C | Run 1 (thermal FEA of the reaction cell: heater stem insulators, beads, feedthroughs); Run 5 (power and heat budget) | 87 | table-transcribed | oa+vendor-page |
| [`thermal/materials_copper_ofhc.csv`](thermal/materials_copper_ofhc.csv) | Oxygen-free copper (C10100/C10200, OFHC): thermal conductivity and heat capacity 273-1300 K, thermal expansion 293-800 K, room-temperature density and elastic constants | Run 1 (thermal FEA: CF copper gaskets, cooling coil, heater power conductors); Run 5 (heat budget, coil) | 70 | table-transcribed | oa+vendor-page |
| [`thermal/materials_fused_quartz.csv`](thermal/materials_fused_quartz.csv) | Fused quartz and fused silica (preheat tube G2, quartz viewports): density, elastic constants, k, cp, CTE, viscosity points, maximum working temperatures, strength and handling limits, from the makers' datasheets and the NIST SRM 739 certificate | Run 1 (thermal FEA of the reaction cell); Run 2 (reactor CFD, preheat tube); Run 5 (power and heat budget) | 121 | table-transcribed+text-transcribed | oa+vendor-page |
| [`thermal/materials_inconel600.csv`](thermal/materials_inconel600.csv) | INCONEL alloy 600 (UNS N06600) thermal conductivity, specific heat, mean CTE, resistivity, Young's and shear modulus, Poisson's ratio and emissivity against temperature | Run 1 (thermal FEA: heater and thermocouple sheaths, any Inconel hardware in the cell); Run 5 (power and heat budget) | 18 | table-transcribed | vendor-page |
| [`thermal/materials_kodial_glass.csv`](thermal/materials_kodial_glass.csv) | Kovar-sealing borosilicate glass of the Kodial viewport (G17, Lesker VPZL-450): density, elastic constants, CTE, viscosity points and conductivity from Corning 7056 and SCHOTT 8250 data sheets, and what the viewport makers say Kodial is | Run 1 (thermal FEA of the reaction cell: viewport window thermal stress) | 25 | table-transcribed+text-transcribed | vendor-page |
| [`thermal/materials_ss304_316.csv`](thermal/materials_ss304_316.csv) | Types 304/304L and 316/316L stainless steel: thermal conductivity, specific heat, density, mean thermal expansion (300-1300 K), and room-temperature and 400 C elastic data | Run 1 (thermal FEA of the CF six-way cross, flanges and stage hardware); Run 2 (reactor CFD wall properties); Run 4 (structural FEA of steel parts); Run 5 (heat budget) | 38 | table-transcribed | oa+vendor-page |
| [`thermal/materials_water.csv`](thermal/materials_water.csv) | Liquid water properties at 101.325 kPa and 300 kPa, 15 to 60 C (cooling-coil water side) | Run 1 (thermal FEA, copper cooling coil convection); Run 5 (power, heat and utilities budget) | 20 | computed | oa |
| [`thermal/part_ratings_compiled.csv`](thermal/part_ratings_compiled.csv) | Makers' limits for the reaction-cell and preheater parts (temperature, ramp rate, pressure, current, flow), one row per stated value | Run 1 (thermal FEA of the reaction cell); Run 2 (reactor CFD); Run 5 (power, heat and utilities budget); Run 4 (structural FEA, pressure and material rows) | 73 | computed+text-transcribed+vector-extracted | vendor-page |
| [`vibration/amick2005_vibration_criteria.csv`](vibration/amick2005_vibration_criteria.csv) | Generic floor-vibration criteria (VC curves, ISO guidelines for people, NIST-A) as one-third octave band rms velocity limits, with the detail size each suits | Run 4 (structural FEA and modal analysis: floor excitation and whether imaging and the mechanical module see vibration that matters) | 12 | table-transcribed | oa |
<!-- index:end -->

## Sources and method

- Edison could not run: the API refused the key (403), see [`edison/README.md`](edison/README.md),
  which keeps the queries for a follow-up run.
- Manual searches: OpenAlex, Semantic Scholar, Crossref, arXiv, Europe PMC, OSTI, institutional
  repositories (theses), general web search, and publisher and vendor pages through the lab Pi's
  browser (headed Chrome on a virtual display, driven by plain `xdotool` input; no automation
  framework attached). Each topic folder's `sources.md` logs the queries; its `references.md` gives
  every source with its DOI, how it was read and which numbers came from where.
- No PDF and no image of a published figure is committed. Re-plots of our own digitized points are
  in each folder's `out/`.
