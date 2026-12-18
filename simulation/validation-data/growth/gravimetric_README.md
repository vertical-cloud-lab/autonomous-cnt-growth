# In-situ gravimetric validation data (REQ-404)

Run 10 gravimetric helper, 2026-12-11. REQ-404 asks for the mass deposited on a growing forest, in situ,
with noise of 10 ug or less (1 sigma, 10 s average) at 750 C in the growth flow (C2H4/H2, about 650 sccm,
1 atm, about 1 cm2). These sets give published mass-against-time records to validate Runs 7 and 9's
mass-gain models against, and the balance noise, drift and flow offsets reported in hot flowing gas.
Sources are in `gravimetric_references.md`, the query log in `gravimetric_sources.md`, and the papers
still needed in full text in `gravimetric_needs-full-text.md`.

| File | What | Serves | Rows | Extraction | Access |
|---|---|---|---|---|---|
| `gravimetric_bedewy2011_fig6_areal_mass_kinetics.csv` | Forest mass per area against time (cold-wall, preheated C2H4/H2/He, Fe/Al2O3, 775 C, 610 sccm), X-ray mass mapping plus in situ height, with the Gompertz fit | Run 9, Run 7 | 174 | digitized-raster | oa (authors' copy) |
| `gravimetric_zas2025_fig8_methane_femo_thermobalance.csv` | Thermobalance carbon uptake (gC/gcat) against time, CH4 on four Mo-Fe-Mg catalysts, 775 C, 700 mL/min, 180 min | Run 9, Run 7 | 1658 | vector-extracted | oa (Zaguan) |
| `gravimetric_martinezhansen2021_figII13_thermobalance_run.csv` | Complete thermobalance record (oxidation, reduction, gas switches, ethane reaction) on a 316L mesh at 600 N mL/min and 800 C; weight and temperature | Run 9 | 2803 | vector-extracted | oa (Zaguan) |
| `gravimetric_martinezhansen2021_figIV26_flow_effect.csv` | Thermobalance carbon concentration and rate against time on the 316L mesh at 800 C for four reaction flows (210, 450, 450, 600 N mL/min) and two ethane fractions, including the dip at the switch to the reaction feed | Run 9 | 2370 | vector-extracted | oa (Zaguan) |
| `gravimetric_insitu_growth_rates_compiled.csv` | Rates, yields, lifetimes, induction times, deactivation constants and activation energies from in situ balances (plus the Bedewy2011 mass kinetics), one value per row | Run 9, Run 7 | 49 | per row | per row |
| `gravimetric_balance_noise_compiled.csv` | Balance resolution, repeatability, blank reproducibility, plateau scatter, drift and gas-switch offsets, with flow and temperature | Run 9, Run 7 | 25 | per row | per row |

Scripts (PDFs stay in `/tmp`): `gravimetric_digitize_bedewy2011.py`, `gravimetric_digitize_zas2025.py`,
`gravimetric_digitize_martinezhansen2021.py`, `gravimetric_digitize_martinezhansen2021_figIV26.py`. Each takes the PDF path and an output CSV path; the CSV
header blocks in this folder were written by hand around their output.

## What the sets say about REQ-404

- Signal: the cold-wall forest of Bedewy2011 (a recipe close to the instrument's) gains about 2 mg/cm2 in
  7 min, at most 13 ug cm-2 s-1, so 10 ug is about 8 % of the largest 10 s increment and 0.5 % of the
  final mass.
- Noise floor: laboratory thermobalances resolve 0.1-1 ug with repeatability below 1 ug, and one maker
  states blank-curve reproducibility of +/-10 ug over a full temperature program at purge flows up to
  200 mL/min (MettlerTGADSC3). A hanging-sample thermobalance at 700 C in 200 N mL/min stayed within
  one 9 ug plot level for 47 min (drift about 0.2 ug/min; MartinezHansen2021, Fig. II-13).
- Flow and gas offsets dominate: replacing the reduction gas (200 N mL/min) by N2 at the reaction flow
  (600 N mL/min) moved the reading by +1.8 mg, heating 700 to 800 C at constant flow by +0.56 mg, and the
  switch from N2 to the reaction feed at the same total flow gave a dip of 0.1-0.3 mg (Fig. II-13, Table IV-17)
  and, across four flows and two feeds, of 0.0005-0.0034 g/g of mesh, about 0.1-0.8 mg on a 250 mg monolith,
  largest with the most ethane and hydrogen and recovered within about 1.2 min (Fig. IV-26).
  Both Zaragoza groups tare the balance at the full reaction flow before every run, and Chen2013AFM
  subtracts a blank run without catalyst.
- Gap: no source states a 1-sigma noise for a 10 s average in a flow near 650 sccm over a flat
  substrate; MacKenzie2013 (ethylene, Fe on alumina, TGA micro-reactor, abstract-only) and the TEOM
  papers are the places most likely to have it.

## Disagreements and cautions

- ZasTerciana2025, Table 14 against Fig. 8: the 0.5M parameters reproduce the 0.5M curve within 1 %, but
  the 2M column gives 10.7 gC/gcat at 179 min against 4.84 measured, and the 4M column 1.35 against 1.16.
  Use the curves, not those columns.
- Chen2013AFM: the stated average rate (0.003 g gcat-1 s-1 over 2 min) and the stated gain (0.45 g/gcat
  in 2 min, printed as "0.45 g") disagree by about 25 %; the gain implies 0.0038.
- Normalizations differ by source (per g of powder catalyst, per g of steel mesh, per cm2 of forest),
  so rates are not comparable across rows without the sample masses and areas given in each row.
- Lifetimes differ with chemistry: SWCNT growth from CH4 at 900-950 C stops in about 2 min (Chen
  2013, 2015); Mo-Fe-Mg catalysts at 775 C are still active after 3 h (Zas 2025); the C2H4 forest mass
  saturates in 5-7 min (Bedewy 2011); carbon uptake on 316L from ethane at 800 C falls 16x in 25 min.

## Limits of each set

- Bedewy2011 is not a balance measurement: mass comes from post-growth X-ray mapping of 10 um slices,
  timed by the in situ height, and assumes no densification after a slice forms; the measured markers
  form a dense band 0.03-0.3 mg/cm2 tall around the fit, so the marker rows give the band center (within
  -0.05 to +0.04 mg/cm2 of the fit) and individual points are not resolved.
- ZasTerciana2025 is methane on a powder catalyst (about 10 mg), giving 10-50 mg of carbon, far above
  the instrument's forest mass; it tests curve shape and the two-site deactivation law, not noise.
- MartinezHansen2021 is ethane on stainless steel; the weight path is quantized at 9.2 ug, so noise
  below about 9 ug cannot be resolved, and the interpretation of the +1.8 mg step as a flow offset is
  this helper's (the thesis does not discuss it).
- Chen2013AFM and Chen2015Carbon figures are low-resolution rasters and were not digitized; their rows
  are text values.
- MettlerTGADSC3 values are the maker's specifications for a TGA at purge flows up to 200 mL/min, not
  for a CVD flow over a 1 cm2 substrate.
