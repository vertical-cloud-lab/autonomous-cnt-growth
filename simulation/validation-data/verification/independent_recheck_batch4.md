# Independent re-check of batch 4 (2026-12-11)

Two separate checkers (Run 10 helpers that had not transcribed these numbers; each split its share with
sub-checkers and re-confirmed every error they reported) re-read a blind sample of values in the 45
datasets not covered by batches 1 to 3, from the full text or the figure, without trusting the CSVs.
Points were picked by row index or x position before the CSV value was read.

| group | datasets | rows checked | match | within uncertainty | wrong value | location or description error | could not check |
|---|---|---|---|---|---|---|---|
| A (forest mechanics, gas chemistry, growth, furnace) | 22 | 153 | 135 | 14 | 1 | 3 | 0 |
| B (infiltration, md-mesoscale, thermal) | 23 | 213 | 179 | 20 | 0 | 14 | 0 |

The one wrong value in the blind sample (A) led to a full scan of `growth/meshot2008_fig2_insitu_height.csv`,
which found 9 more points off the line where one curve runs under another or a dash ends, by up to 0.04 mm.

**Fixed in the same commit, after the main thread re-read or re-derived each one:**

| Dataset | Fix |
|---|---|
| `growth/meshot2008_fig2_insitu_height.csv` | `digitize_meshot2008.py` now keeps a pixel column only if the curve's run there is at least 75 % of the local median run and no other curve comes within 3 px; the trace had followed an edge or corner of a partly hidden line. 104 of 467 points dropped (gaps now), none added; all 15 points the checker re-read are either dropped or within 0.011 mm of its line-center reading. Terminal heights unchanged (1.528, 1.188, 0.745, 0.554 mm). The largest 2-s rate in any curve fell from 31 to 12.8 um/s. Header uncertainty and verified lines updated; CSV line endings kept LF |
| `synthesis/requirement_checks.py` | the plateau test uses at least the last three points when a gap leaves fewer in the last 10 % of the trace. Effect on table A: the fastest rate in any digitized curve is 13.2 um/s (Plata 2009, preheat 1200 C), not 19.9 um/s (the Meshot 2008 Tp 1120 C value was the overlap artifact); 14 curves end in a plateau (was 13); the preheat sensitivity is 0.52-1.23 % of height per C (was 0.54-1.22). `HANDOFF.md` H8 updated |
| `growth/plata2009_preheat_summary.csv` | the 1.93 A = 970 C caption is on thesis p. 143 (PDF index 142), not p. 145 |
| `gas-chemistry/Norinaga2008_reactor_temperature_profiles.csv` | z is from a common list of 21 hand-set pixel columns, now stated, with z +/-2 mm; row 1323 K at 0.3088 m corrected from 1212 to 1217 K (top of the marker hidden; checker read 1216-1220 K), +/-10 K; row 1323 K at 0.2436 m labeled partly hidden, +/-10 K |
| `forest-mechanics/forest_mechanics_compiled.csv`, Yaglioglu2007 rows | notes reworded: within the thesis's own Ashby chart the ratios (3.5x, 55x) agree with the text (4x, 75x); the earlier "3x disagreement" came from mixing Table 4.1's 2.2 MPa with chart values. Rows marked superseded by Yaglioglu 2012 Tables 1 and 2 (`yaglioglu2012_fixed_vs_floating_catalyst.csv`, added in this batch) |
| `forest-mechanics/forest_mechanics_temperature.csv`, 25 C row | note now gives the checker's Fig. 3b readings (room temperature 676 and 597 MPa, mean 636, consistent with the text's 640) |
| `growth/li2016_fig3a.csv`, `li2016_fig3b.csv`, `li2016_fig8.csv` (and their scripts) | journal page numbers removed: the author manuscript prints none, and Crossref gives pp. 11277-11287, which does not match the 11280 and 11284-11285 that were inferred; Fig. 8 caption-versus-text wording for panel d noted |
| `infiltration/byu_short_infiltration_diameter.csv` | Bowden 2023 Methods (CICNT and control sample preparation) is on p. 8, not p. 9 (4 rows and the verified line); the as-grown Roberts row now says it was never infiltrated |
| `md-mesoscale/wittmaack2018phd_vacnt_mesoscopic_compression_summary.csv` and `..._compression_stress_strain.csv` | Table 5.1 is on printed p. 98 (PDF p. 119), not p. 97 (9 rows and one header) |
| `md-mesoscale/mesocnt_10_10_model_parameters.csv` | `angle_mesocnt.cpp` line references: K_H line 265, buckling radius lines 268-269, K_B line 268, theta_B line 269 (main thread re-read the LAMMPS develop source) |
| `thermal/materials_inconel600.csv` | Table 2 is on p. 1 (Tables 3-5 on p. 2); no data column comes from Table 2 |
| `thermal/materials_al6061t6.csv` | header note: the NIST fit gives 70.4 GPa (70.353), as the data row already prints |

The two checkers' full reports follow, as they wrote them (scratch paths replaced).

---

# Group A recheck: independent re-reading of 22 validation datasets

Checker: independent recheck (main thread plus two forks of the same checker), 2026-12-11, 06:45-07:05 UTC. Nothing under the worktree was edited. Scripts and rendered images: (scratch folder, not committed) (fork scripts in `g1/` and `g2/`). Sources were the PDFs already in the run's download folder (scratch, not committed); nothing new had to be fetched. Each value was read from the source itself: tables and text from the PDF text layer (own `pdftotext` or PyMuPDF extraction) or the page image, raster figures from the embedded image with an axis calibration of our own (gridlines, tick marks or frame) and color masks, vector figures from `page.get_drawings()` with our own tick calibration. The datasets' "verified" lines were not relied on.

## Summary

Blind sample (points picked by x position, row index or table row before reading the CSV value):

| result class | count |
|---|---|
| match | 135 |
| within uncertainty | 14 |
| wrong value | 1 |
| location/description error | 3 |
| could not check | 0 |
| **total checked rows** (a row can cover several values of one table row or several readings of one point) | **153** |
| datasets checked | 22 of 22 |

Supplementary, targeted reads after the blind sample (fork g1 scanned every row of meshot2008 Fig. 2 for off-curve points; not part of the counts above): 9 time points wrong value and 5 within uncertainty, in 8 table rows (listed in the supplementary table below).

Per dataset (blind sample):

| dataset | rows checked | match | within unc. | wrong | loc./descr. | could not check |
|---|---|---|---|---|---|---|
| forest-mechanics/cebeci2014_modulus_vs_volume_fraction.csv | 7 | 7 | 0 | 0 | 0 | 0 |
| forest-mechanics/forest_mechanics_compiled.csv | 14 | 12 | 1 | 0 | 1 | 0 |
| forest-mechanics/forest_mechanics_density_gradient.csv | 6 | 6 | 0 | 0 | 0 | 0 |
| forest-mechanics/forest_mechanics_temperature.csv | 5 | 5 | 0 | 0 | 0 | 0 |
| forest-mechanics/pathak2013si_figS9_micropillar_cycles.csv | 7 | 4 | 3 | 0 | 0 | 0 |
| forest-mechanics/poelma2014_fig2b_pillar_force_displacement.csv | 6 | 6 | 0 | 0 | 0 | 0 |
| furnace/furnace_setpoint_offsets.csv | 3 | 3 | 0 | 0 | 0 | 0 |
| gas-chemistry/Nessim2009thesis_height_vs_time.csv | 5 | 5 | 0 | 0 | 0 | 0 |
| gas-chemistry/Norinaga2006_c2h4_pyrolysis_1173K_carbon_yields.csv | 5 | 5 | 0 | 0 | 0 | 0 |
| gas-chemistry/Norinaga2007_c2h4_pyrolysis_1173K_vs_time_pressure.csv | 10 | 8 | 2 | 0 | 0 | 0 |
| gas-chemistry/Norinaga2008_reactor_temperature_profiles.csv | 9 | 6 | 2 | 0 | 1 | 0 |
| growth/hart2006_insitu_kinetics.csv | 15 | 13 | 2 | 0 | 0 | 0 |
| growth/li2016_fig3a.csv | 6 | 6 | 0 | 0 | 0 | 0 |
| growth/li2016_fig3b.csv | 5 | 4 | 1 | 0 | 0 | 0 |
| growth/li2016_fig8.csv | 5 | 4 | 1 | 0 | 0 | 0 |
| growth/li2016_fig8c.csv | 4 | 4 | 0 | 0 | 0 | 0 |
| growth/meshot2008_fig2_insitu_height.csv | 8 | 7 | 0 | 1 | 0 | 0 |
| growth/meshot2008_fig5_hermans_vs_height.csv | 5 | 5 | 0 | 0 | 0 | 0 |
| growth/meshot2020_fig6b.csv | 6 | 6 | 0 | 0 | 0 | 0 |
| growth/meshot2020_fig6b_inset.csv | 5 | 4 | 1 | 0 | 0 | 0 |
| growth/plata2009_preheat_kinetics.csv | 7 | 6 | 1 | 0 | 0 | 0 |
| growth/plata2009_preheat_summary.csv | 10 | 9 | 0 | 0 | 1 | 0 |

### Key findings

- **Wrong values (blind sample, 1):** `growth/meshot2008_fig2_insitu_height.csv`, row `1070,825,160.0,0.7590`. The 1070 C curve is dashed and the 160 s column falls in a dash gap. The next dash starts at about 161 s at 0.744 mm, and the neighbors are 0.7451 (146 s) and 0.7437 (162 s). The 0.7590 value is 0.014 mm (5 px) above the plateau, outside the stated +/-0.01 mm. The main thread confirmed this independently.
- **More wrong values in the same file (supplementary scan):** where a dashed curve's gap or another curve hides the line, the CSV follows an edge or corner of the line, not its center. Affected stretches:
  - 1010 C at 144 s and 238-244 s, off by 0.014-0.021 mm, with an artificial 0.051 mm jump between 240 and 242 s.
  - 1040 C at 84-86 s, off by 0.019-0.031 mm.
  - 1070 C at 50-52 s, off by 0.026-0.041 mm.

  Several other windows show impossible rates (12-31 um/s against a maximum curve rate of about 8-9 um/s). The header discloses overlap only for the first 20-40 s.
- **Location errors (3):**
  - `growth/plata2009_preheat_summary.csv`: the header puts the 1.93 A = 970 C caption (Fig. 6) on thesis p. 145. It is on p. 143 (PDF index 142), and the main thread confirmed this.
  - `gas-chemistry/Norinaga2008_reactor_temperature_profiles.csv`: z is not each marker's own center, as the header implies. It comes from a hand-set list of 21 pixel columns (`pos` in `digitize_Norinaga2008.py`, line 128) shared by all series, and sits 0.8-2.2 mm (1-2 px) off the marker centers.
  - `forest-mechanics/forest_mechanics_compiled.csv`: the Yaglioglu2007 notes blame a 3x chart-versus-text disagreement on the source. The disagreement comes from pairing Table 4.1's 2.2 MPa with the Ashby chart, which itself puts the Ar-flush oval at about 1.0 MPa.
- **Borderline:** `Norinaga2008...csv` row `1323,0.3088,1212` (filled marker, stated +/-5 K). The top of the marker is hidden, and readings give 1216-1220 K. Row `1323,0.2436,1319` has the same clipping but stays within +/-5 K.
- **Everything else** in the 22 datasets agrees with the sources at the stated locations and units. This covers the table and text transcriptions (Cebeci 2014, Norinaga 2006, Hart 2006 furnace offsets, Nessim 2009, Abadi 2012/2013, Pathak 2013 SI, Poelma 2014, Yaglioglu 2007, Bhowmick 2019) and all raster and vector curves outside the overlap problems above.

## Per-value table (blind sample)

Compiled tables (`forest_mechanics_compiled`, `forest_mechanics_temperature`) are identified by 1-based data row and source key. For the compiled and density-gradient tables the CSV had been listed before the source was read; every row of the compiled table was checked (no selection) and the vector and color-mask readings are automatic, so there is no by-eye anchoring.

| dataset | row or point | CSV value | value read | where read | result | note |
|---|---|---|---|---|---|---|
| cebeci2014_modulus_vs_volume_fraction | Vf 1 %, Berkovich: modulus, sd | 1.7, 0.2 MPa | 1.7 +/- 0.2 MPa | Table I, author manuscript PDF p. 4 (ms p. 3) | match | also in text PDF p. 4 |
| cebeci2014_modulus_vs_volume_fraction | Vf 20 %, Berkovich: modulus, sd | 982, 108 MPa | 982 +/- 108 MPa | Table I, PDF p. 4 | match |  |
| cebeci2014_modulus_vs_volume_fraction | Vf 20 %, spherical: modulus, sd | 816, 64 MPa | 816 +/- 64 MPa | Table I, PDF p. 4 | match |  |
| cebeci2014_modulus_vs_volume_fraction | Vf 10 %, spherical: modulus, sd | 71.5, 5.4 MPa | 71.5 +/- 5.4 MPa | Table I, PDF p. 4 | match |  |
| cebeci2014_modulus_vs_volume_fraction | spacing_nm, all three Vf | 78.0, 18.5, 10.3 | 78.0, 18.5, 10.3 nm | Table I, PDF p. 4 | match |  |
| cebeci2014_modulus_vs_volume_fraction | specific modulus ranges, all three Vf | 0.10-0.52, 0.42-0.88, 2.4-2.9 | same | Table I, PDF p. 4 | match | units MPa m3/kg as in the table |
| cebeci2014_modulus_vs_volume_fraction | density_g_cm3 (computed Vf x 1.7) | 0.017, 0.17, 0.34 | 0.017, 0.17, 0.34 (recomputed) | Table I footnote, CNT density 1.7 g/cm3 on PDF p. 4 | match | header "tip radius (80 nm)" agrees with PDF p. 3; the source itself says "tip diameter (80 nm)" on p. 4 |
| furnace_setpoint_offsets | row 1 (22 x 26 mm tube) inside_minus_control_C | 35 | "approximately 35 C for the 22 x 26 mm tube" | Hart 2006 thesis Sec. 6.1.2, thesis p. 234 (PDF index 233) | match |  |
| furnace_setpoint_offsets | row 2 (42 x 45 mm tube) | 70 | "70 C for the 42 x 45 mm tube" | thesis p. 234 | match |  |
| furnace_setpoint_offsets | row 3 (setpoint 750 C) | 750 -> +35 | "750 C on the furnace controller is more exactly 785 C at the sample" (22 mm ID tube) | thesis p. 236 (PDF index 235) | match | conditions line (Lindberg, 0.75 m GE fused quartz tubes, about 50 mm coils) also matches the text on the preceding page |
| Nessim2009thesis_height_vs_time | 8 min: height, T_thc | 258 nm, 514 C | "h ~ 258 nm", "T_thc = 514 C" | thesis Fig. 8.4, p. 193 (PDF index 192), label under SEM image | match | plot point at 8 min sits near 260 nm, consistent |
| Nessim2009thesis_height_vs_time | 15 min: height, T_thc | 597 nm, 509 C | "h_avg ~ 597 nm", "T_thc = 509 C" | Fig. 8.4, p. 193 | match | only this label is "h_avg", as the header says |
| Nessim2009thesis_height_vs_time | 45 min: height, T_thc | 2100 nm, 517 C | "h ~ 2,100 nm", "T_thc = 517 C" | Fig. 8.4, p. 193 | match |  |
| Nessim2009thesis_height_vs_time | 158 min: height, T_thc | 1100 nm, blank | "h ~ 1,100 nm", "T_thc not recorded" | Fig. 8.4, p. 193 | match | text p. 192: linear for first 45 min, maximum above 2 um, catalyst life above 45 min (matches header) |
| Norinaga2006_c2h4_pyrolysis_1173K_carbon_yields | 2 kPa, tau 0.25 s (first row): epsilon, tau_eff, all yields, total | 1.00, 0.25; 0.44/88.9/0.3/3.9/0.4/0.1/1.6; 95.7 | same | Table 1 (journal p. 1794, PDF p. 5) and Table 2 (p. 1795, PDF p. 6), own pdftotext of the PDF | match |  |
| Norinaga2006_c2h4_pyrolysis_1173K_carbon_yields | 4 kPa, tau 0.50 s | 1.03, 0.48; 0.88/80.2/0.8/6.4/1.5/1.1/1.3; 92.1 | same | Tables 1 and 2 | match |  |
| Norinaga2006_c2h4_pyrolysis_1173K_carbon_yields | 8 kPa, tau 0.75 s | 1.05, 0.71; 2.47/72.1/0.9/6.2/3.9/3.1/1.3; 90.1 | same | Tables 1 and 2 | match |  |
| Norinaga2006_c2h4_pyrolysis_1173K_carbon_yields | 15 kPa, tau 1.00 s (last row) | 1.08, 0.93; 4.67/63.1/1.0/5.4/14.2/6.3/1.4; 95.9 | same | Tables 1 and 2 | match | uncertainty line (+/-5 % gaseous, +/-20 % condensing; PyC from deposit weights of ref. 82) matches p. 1792 |
| forest_mechanics_compiled | row 1 Abadi2012 LPCVD-shortest: height, modulus, recovery | 70 um, 91 MPa, 0.13 | 70 um, 91 MPa, 13 % | Abadi 2012 Nanoscale Table 2, p. 3378 (Table 1 p. 3374 gives 70 um) | match |  |
| forest_mechanics_compiled | row 1 Abadi2012: stress_MPa, strain_rate | 1.3 MPa, 0.00071 /s | "maximum stress was 1.3 MPa for a bulk point" (70 um forest); 50 nm/s / 70 um = 7.1e-4 /s (recomputed) | p. 3375 text; displacement rate p. 3373-3374 methods | match |  |
| forest_mechanics_compiled | row 4 Abadi2012 P-LPCVD: height, modulus, recovery, OD | 30 um, 120 MPa, 0.45, 9.3 nm | 30 um, 120 MPa, 45 %, 9.3 +/- 5.5 nm | Table 2, p. 3378; TEM diameters in methods | match | strain rate 50 nm/s / 30 um = 1.67e-3 (CSV 0.0017) |
| forest_mechanics_compiled | row 5 Abadi2013: modulus, stress, recovery, height | 75 MPa, 0.885 MPa, 0.3, 140 um | "linear loading slope of 75 MPa", "dropped from 885 to 870 kPa", "Approximately, 30 % ... recovered", 140 um forest | Abadi 2013 APL p. 223103-2 | match |  |
| forest_mechanics_compiled | row 6 Abadi2013 adhesion: stress, sd | 0.3, 0.1 MPa | "between 0.2 and 0.4 MPa" (midpoint, half range) | p. 223103-3 | match |  |
| forest_mechanics_compiled | row 7 Pathak2013 interior: modulus, sd, recovery | 9.11, 2.7 MPa, 0.579 | "E = 9.11 +/- 2.7 MPa"; "R ~ 57.9 +/- 0.9 %" | Pathak 2013 SI p. 12 (PDF index 11) text and Fig. S8b table | match | stress 0.225 +/- 0.075 = midpoint and half of "0.15 - 0.3 MPa" (same page), as flagged in stress_definition |
| forest_mechanics_compiled | row 8 Pathak2013 edge: modulus, recovery | 20 MPa, 0.398 | "E ~ 20 MPa to E ~ 31 MPa"; "R ~ 39.8 +/- 3.9 %" | SI p. 12 | match |  |
| forest_mechanics_compiled | row 9 Poelma2014 D60: modulus, stress, max_strain, recovery | 200 MPa, 0.85 MPa, 0.17, 0.02 | "200 MPa for uncoated pillars at 1 um compression depth" (line 250); "about 0.85 MPa at a critical compressive strain of about 4.8 %" (lines 122-123); 60 um pillar "compressed ... 17 %" (line 110); "r <= 2 %" (line 129) | Poelma 2014 accepted manuscript | match | areal density 1e10 /cm2 (line 80), OD 9 nm (line 88), strain rate 0.01 /s (line 282) also match |
| forest_mechanics_compiled | row 10 Yaglioglu2007 Ar flush: density, Vf, areal density, OD | 0.008 g/cm3, 0.0036, 8.54e8, 25.8 nm | 8 kg/m3, 0.36 %, 8.54x10^8 /cm2, 25.8 nm (21.7 walls) | thesis Table 2.4, PDF p. 37 | match |  |
| forest_mechanics_compiled | row 10 Yaglioglu2007: modulus | 2.2 MPa | "Structural Stiffness 0.0022 GPa" (as-grown columns) | thesis Table 4.1, PDF p. 90 | match (caveat) | Table 4.1's as-grown column has CNT density 1.5x10^10 /cm2 and 8.1 kg/m3; the areal density is nearer the H2-flush recipe (1.84x10^10) than the Ar-flush one (8.54x10^8) of Table 2.4, so assigning 2.2 MPa to the Ar-flush row is an inference the row should flag |
| forest_mechanics_compiled | rows 11-12 Yaglioglu2007 H2 flush and floating: density, Vf, areal density, OD | 0.015, 0.0068, 1.84e10, 8.1; 0.2, 0.0909, 1.47e9, 89.9 | same | Table 2.4, PDF p. 37 | match |  |
| forest_mechanics_compiled | row 11 Yaglioglu2007 H2 flush: modulus (digitized) | 3.7 MPa | 3.65 MPa (oval centroid by color mask, y interpolated between the 10^0 and 10^1 gridlines) | thesis Fig. 3-28 Ashby chart, PDF p. 76 | match |  |
| forest_mechanics_compiled | row 12 Yaglioglu2007 floating catalyst: modulus (digitized) | 56 MPa | 57 MPa (oval centroid, between 10^1 and 10^2 gridlines) | Fig. 3-28, PDF p. 76 | within uncertainty |  |
| forest_mechanics_compiled | Fig. 3-28 Ar-flush ("Fixed catalyst") oval, for context of row 10 | (row 10 uses 2.2 MPa from Table 4.1) | 1.04 MPa (oval centroid, on the 10^0 gridline) | Fig. 3-28, PDF p. 76 | location/description error (note) | the row 11 and 12 notes attribute the 3x chart-vs-text disagreement to the source, but it comes from mixing Table 4.1 (2.2 MPa) with the chart: on the chart itself H2/Ar = 3.65/1.04 = 3.5x (text: 4x) and floating/Ar = 55x (text: 75x) |
| forest_mechanics_density_gradient | 2012-04-13 session, z = 0.03 um (first) | 82.87 counts | 82.89 counts at z 0.03 um | Pathak 2013 SI Fig. S4, SI p. 8 (PDF index 7); own vector extraction, axes fitted on the tick marks | match | session identified from legend marker positions (blue = 4/13/2012) |
| forest_mechanics_density_gradient | 2012-04-13 session, z = 9.32 um | 89.88 | 89.90 at z 9.32 | Fig. S4, SI p. 8 | match |  |
| forest_mechanics_density_gradient | 2012-04-13 session, z = 18.73 um (minimum) | 75.16 | 75.17 at z 18.73 | Fig. S4, SI p. 8 | match |  |
| forest_mechanics_density_gradient | 2012-04-13 session, z = 41.97 um (top) | 85.77 | 85.79 at z 41.96 | Fig. S4, SI p. 8 | match |  |
| forest_mechanics_density_gradient | 2012-04-08 session, z = 23.42 um | 83.24 | 83.26 at z 23.42 | Fig. S4, SI p. 8 | match |  |
| forest_mechanics_density_gradient | Fig. S5 width 0.01, 11.91, 23.76 um | 84.36, 80.31, 82.34 | 84.37, 80.32, 82.34 | SI Fig. S5, SI p. 8 | match | relative_count recomputed for 11.91 um: 80.31 / 82.87 = 0.969 (CSV 0.969) |
| pathak2013si_figS9_micropillar_cycles | S9b load1, marker 297 (strain 0.2008) | 0.2167 MPa | 0.2214 MPa (mean of the upper marker cluster within +/-0.004 strain; own vector extraction, axes fitted on the tick marks) | Pathak 2013 SI Fig. S9b, SI p. 15 (PDF index 14) | within uncertainty | stated +/-0.01 MPa (half a marker) |
| pathak2013si_figS9_micropillar_cycles | S9b load1, marker 674 (strain 0.4986) | 0.2922 | 0.2943 | Fig. S9b, SI p. 15 | within uncertainty |  |
| pathak2013si_figS9_micropillar_cycles | S9b unload1, marker 1676 (strain 0.6989) | -0.0689 | -0.0695 (lowest marker in the window) | Fig. S9b, SI p. 15 | match | negative (tensile) stress at the end of unloading is plotted in the source (axis to -0.1 MPa) |
| pathak2013si_figS9_micropillar_cycles | S9c load5, marker 5243 (strain 0.6998) | 0.3731 | 0.3758 | Fig. S9c, SI p. 15 | within uncertainty |  |
| pathak2013si_figS9_micropillar_cycles | S9c unload5, marker 5889 (strain 0.5989) | -0.0114 | -0.0113 | Fig. S9c, SI p. 15 | match |  |
| pathak2013si_figS9_micropillar_cycles | S9d load1, markers 415 and 747 (strain 0.3007, 0.6005) | 0.1701, 0.1749 | 0.1688, 0.1738 | Fig. S9d, SI p. 15 | match |  |
| pathak2013si_figS9_micropillar_cycles | S9d unload1, marker 1714 (strain 0.4981) | -0.0445 | -0.0456 | Fig. S9d, SI p. 15 | match |  |
| poelma2014_fig2b_pillar_force_displacement | D60um load1, marker 38 (2.012 um) | 1.328 mN | 1.317 mN (own vector extraction, axes fitted on the tick labels) | Poelma 2014 accepted manuscript Fig. 2b, PDF index 6 | match | constant +0.011 mN offset between calibrations; stated +/-0.2 mN |
| poelma2014_fig2b_pillar_force_displacement | D60um load1, marker 54 (4.512 um) | 2.337 | 2.326 | Fig. 2b | match |  |
| poelma2014_fig2b_pillar_force_displacement | D60um unload1, marker 83 (15.975 um) | 0.079 | 0.068 | Fig. 2b | match |  |
| poelma2014_fig2b_pillar_force_displacement | D80um load1, marker 44 (4.024 um) | 4.354 | 4.344 | Fig. 2b | match | curve colors identified from the legend (60 um black, 80 um red, 150 um magenta) |
| poelma2014_fig2b_pillar_force_displacement | D150um load1, markers 55 and 58 (3.720, 16.037 um) | 13.674, 15.019 | 13.664, 15.009 | Fig. 2b | match |  |
| poelma2014_fig2b_pillar_force_displacement | D150um unload1, markers 73, 100, 140, 166 (drawing order) | (18.110, 13.866), (17.988, 9.831), (17.561, 3.922), (17.134, 0.079) | (18.114, 13.856), (17.992, 9.820), (17.565, 3.911), (17.137, 0.068) | Fig. 2b | match | unloading is near vertical, so checked by drawing order rather than at fixed displacement; marker_index equals drawing order |
| forest_mechanics_temperature | rows 1-5 (25, 300, 600, 700, 750 C): modulus | 640, 530, 300, 300, 150 MPa | "640 MPa at RT, ... 530 MPa at 300 C (7% change), to 300 MPa at 600-700 C (46% change) and 150 MPa at 750 C (70%)" | Bhowmick et al., Carbon 142 (2019) 291-299, PDF p. 5 (journal p. 295) | match | the percent changes do not follow from 640 MPa (the CSV notes already flag this) |
| forest_mechanics_temperature | row 6 (25 C): sigma_A | 27.2 MPa | "sA at RT was found to be 27.2 MPa" | PDF p. 5 (p. 295) | match |  |
| forest_mechanics_temperature | row 7 (750 C, computed): sigma_A | 6.26 MPa | 27.2 x (1 - 0.77) = 6.26 (recomputed from "reduces by 77% at 750 C") | PDF p. 5 | match |  |
| forest_mechanics_temperature | rows 8-11: sigma_f at cycles 2 and 100, 25 and 750 C | 23.9, 22.3, 10.4, 4.1 MPa | "23.9 MPa, at the 2nd cycle gradually drops to 22.3 MPa at 100th cycle"; "At 750 C, sf in the 2nd cycle is 10.4 MPa which decreases to 4.1 MPa at 100th cycle (60.57% reduction)" | PDF p. 6 (journal p. 296) | match | strain rate 10^-3 /s from methods PDF p. 2 (journal p. 292); DOI 10.1016/j.carbon.2018.09.075 confirmed in the PDF |
| forest_mechanics_temperature | Fig. 3b read for context (rows 1-5 are text values) | 640 (RT), 530 (300 C), 300 (600 and 700 C), 150 (750 C) MPa | RT points 676 and 597 (mean 636); 300 C: 558; 600 C: 330; 700 C: 336; 750 C points 188 and 146 (mean 167) MPa (marker bounding-box centers on the 0-800 MPa frame) | Fig. 3b, PDF p. 5 (journal p. 295), embedded raster | match (to the text); note | the figure settles the RT baseline question in the row 1 note: the plotted RT mean (about 636 MPa) agrees with the text's 640 MPa, while the plotted 300-750 C points sit 17-36 MPa above the text values; the text's percent changes match neither |
| Nessim2009thesis_height_vs_time | 30 and 60 min: height, T_thc | 1200 nm, 519 C; 1600 nm, 513 C | "h ~ 1,200 nm", "T_thc = 519 C"; "h ~ 1,600 nm", "T_thc = 513 C" | Fig. 8.4, p. 193 | match |  |
| Norinaga2006_c2h4_pyrolysis_1173K_carbon_yields | 2 kPa, tau 1.00 s: epsilon, tau_eff | 1.09, 0.92 | 1.09, 0.92 | Table 1, journal p. 1794 | match | reactor conditions in the header (440 mm, 8 mm i.d. tubes, 22 mm x 40 mm deposition space, 400 channels per square inch, S/V 3.2 /mm) match pp. 1791-1792 |
| li2016_fig3a | main, 1 min | 0.968 min, 35.4 um | 0.98 min, 34.6 um | Fig. 3a main, PDF p. 5 (y ticks 0-2000 um at 79.4 px/500 um) | match | within +/-6 um |
| li2016_fig3a | main, 10 min | 9.987 min, 1029.9 um | 9.99 min, 1030 um | Fig. 3a main, PDF p. 5 | match |  |
| li2016_fig3a | main, 20 min | 19.987 min, 1773.0 um | 19.97 min, 1773 um | Fig. 3a main, PDF p. 5 | match |  |
| li2016_fig3a | main, 30 min | 30.02 min, 1933.5 um | 29.96 min, 1934 um | Fig. 3a main, PDF p. 5; text PDF p. 6 "1.93 mm after 30 min" | match |  |
| li2016_fig3a | inset, 30 s | 0.498 min, 6.03 um | 30.05 s (0.501 min), 6.04 um | Fig. 3a inset (gray axes, ticks 0-30 um at 4.8 px/um) | match | inset x axis is in seconds; CSV converts to min, correctly |
| li2016_fig3a | inset, 60 s | 0.9997 min, 29.07 um | 60.0 s, 29.06 um | Fig. 3a inset | match |  |
| li2016_fig3b | t = -10 s | 260 C | 263 C (curve spans 252-275 C in that pixel column) | Fig. 3b, PDF p. 5 (0-800 C ticks, 0.48 px/C; x -20 at the axis line, 3.84 px/s) | within uncertainty | steep part (about 35 C/s), so +/-0.3 s is +/-10 C here |
| li2016_fig3b | t = 0 s | 550 C | 550 C | Fig. 3b; text PDF p. 6 "from 50 to 550 C" during insertion | match |  |
| li2016_fig3b | t = 20 s | 717 C | 718 C | Fig. 3b | match |  |
| li2016_fig3b | t = 60 s | 764 C | 765 C | Fig. 3b | match |  |
| li2016_fig3b | t = 100 s | 771 C | 772 C | Fig. 3b | match |  |
| li2016_fig8 | <15 ppm, 10 min | 479 um; 23.6 ug/mm3 | 479 um; 23.6 ug/mm3 | Fig. 8b and 8d, PDF p. 9 | match |  |
| li2016_fig8 | <15 ppm, 25 min | 870 um; 14.1 ug/mm3 | 870 um; 14.2 ug/mm3 | Fig. 8b and 8d | match |  |
| li2016_fig8 | 40 ppm, 20 min | 1313 um; 15.0 ug/mm3 | 1313 um; 15.1 ug/mm3 | Fig. 8b and 8d | match |  |
| li2016_fig8 | 450 ppm, 20 min | 1469 um; 22.4 ug/mm3 | 1464-1470 um; 22.3-22.6 ug/mm3 | Fig. 8b and 8d (triangle: bbox center vs area centroid) | match |  |
| li2016_fig8 | 120 ppm, 40 min | 1327 um; 23.4 ug/mm3 | 1325-1331 um; 23.5-23.7 ug/mm3 | Fig. 8b and 8d | within uncertainty | density differs by 0.1-0.3 (stated +/-0.2) |
| li2016_fig8c | <15 ppm point | 14.1 ppm, 52.33 um/min | 14.5 ppm, 52.34 um/min | Fig. 8c, PDF p. 9 (y 50-80 ticks, 13.7 px per um/min) | match |  |
| li2016_fig8c | 120 ppm point | 119.1 ppm, 73.65 um/min | 119.0 ppm, 73.69 um/min | Fig. 8c | match |  |
| li2016_fig8c | 450 ppm point | 449.8 ppm, 77.77 um/min | 449.0 ppm, 77.77 um/min | Fig. 8c | match |  |
| li2016_fig8c | derived gains | 30 %, 8.6 %, 5.6 % (header) | 30 %, 8.6 %, 5.6 % in the text | text PDF p. 9 | match | location and units (um, ug/mm3, um/min, ppm) right |
| Norinaga2007_c2h4_pyrolysis_1173K_vs_time_pressure | CH4, 2 kPa, 2nd marker | 0.487 s, 0.0154 | 0.488 s, 0.0155-0.0156 | Fig. 8 (CH4 panel), PDF p. 8 = journal p. 3554; log axis calibrated on the panel frame (1E-3 to 1E-1), checked on the minor log ticks (within 1 px) | match | +1 %, inside the stated +/-1.9 % |
| Norinaga2007_c2h4_pyrolysis_1173K_vs_time_pressure | CH4, 2 kPa, last marker | 0.918 s, 0.0257 | 0.918 s, 0.0257 | Fig. 8 (CH4 panel), p. 3554 | match |  |
| Norinaga2007_c2h4_pyrolysis_1173K_vs_time_pressure | C6H6, 15 kPa, first marker | 0.237 s, 0.00762 | 0.236 s, 0.00769 (hole bbox center) | Fig. 8 (C6H6 panel, 3 decades), p. 3554 | match | the open triangle sits on the same-color model line; the outline bbox is contaminated, so I used the hole as the CSV did |
| Norinaga2007_c2h4_pyrolysis_1173K_vs_time_pressure | C6H6, 15 kPa, last marker | 0.929 s, 0.0401 | 0.929 s, 0.0406 (hole); 0.0417 if the outline bbox center is taken | Fig. 8 (C6H6 panel), p. 3554 | match | triangle-center convention moves the value by up to 1.3 px (about 4 %), far inside the source's +/-28 % for benzene |
| Norinaga2007_c2h4_pyrolysis_1173K_vs_time_pressure | C2H4, 8 kPa, 3rd marker | 0.711 s, 0.633 | 0.710 s, 0.633 | Fig. 8 (C2H4 panel, 1 decade), p. 3554 | match |  |
| Norinaga2007_c2h4_pyrolysis_1173K_vs_time_pressure | H2, 4 kPa, first marker | 0.242 s, 0.0786 | 0.245 s, 0.0786-0.0792 | Fig. 8 (H2 panel), p. 3554 | match |  |
| Norinaga2007_c2h4_pyrolysis_1173K_vs_time_pressure | header: uncertainty, location | +/-9 %, +/-28 %, +/-32 % (p. 3548); Fig. 1 p. 3549; Fig. 8 p. 3554 | same (PDF pp. 2, 3, 8 print 3548, 3549, 3554) | Sec. 2.1, Fig. 1 caption, Fig. 8 | match |  |
| Norinaga2007_c2h4_pyrolysis_1173K_vs_time_pressure | 1,3-C4H6, 15 kPa, 3rd marker | 0.686 s, 0.0198 | 0.688 s, 0.0197 (hole) | Fig. 8 (1,3-C4H6 panel, 3 decades), p. 3554 | match | extra point |
| Norinaga2007_c2h4_pyrolysis_1173K_vs_time_pressure | 1,3-C4H6, 8 kPa, 3rd marker (partly hidden) | 0.706 s, 0.0215 | 0.715 s, 0.0209 (visible part) | Fig. 8, p. 3554 | within uncertainty | -3 %, inside the +/-2 px (+/-5.6 %) stated for this read-by-eye row |
| Norinaga2007_c2h4_pyrolysis_1173K_vs_time_pressure | 1,3-C4H6, 8 kPa, last marker | 0.954 s, 0.018 | 0.952 s, 0.0177 | Fig. 8, p. 3554 | within uncertainty | -1.8 %, inside +/-2.8 % (1 px) |
| Norinaga2008_reactor_temperature_profiles | 1073 K, z = 0.1173 | 901 K | 899 K at z = 0.1160 | Fig. 2, PDF p. 4 = journal p. 202 (embedded 509 x 343 image; y fitted on the 200-1400 K ticks, residual <= 1.8 K; x on the frame and the 0.10-0.40 m ticks, 998.3 px/m) | match |  |
| Norinaga2008_reactor_temperature_profiles | 1073 K, z = 0.2206 | 1067 K | 1069 K at z = 0.2197 | Fig. 2, p. 202 | match |  |
| Norinaga2008_reactor_temperature_profiles | 1073 K, z = 0.3248 | 916 K | 918 K at z = 0.3234 | Fig. 2, p. 202 | match |  |
| Norinaga2008_reactor_temperature_profiles | 1323 K, z = 0.0842 | 901 K | 899-900 K at z = 0.0820 | Fig. 2, p. 202 | match |  |
| Norinaga2008_reactor_temperature_profiles | 1323 K, z = 0.2436 | 1319 K | 1320-1323 K at z = 0.2428 | Fig. 2, p. 202 | within uncertainty | the marker's top is cut off by the overlying 1373 K triangle; bbox center gives 1320, the widest row (circle center) about 1322-1323 |
| Norinaga2008_reactor_temperature_profiles | 1323 K, z = 0.3088 | 1212 K | 1216 K (raw bbox center), 1218-1220 K (opened-mask bbox, widest-row circle center) at z = 0.3074 | Fig. 2, p. 202 | within uncertainty (borderline) | top two rows of this circle are hidden or broken; the CSV value looks like the bbox of an opened mask that lost them, biased low by about 4-8 K against the stated +/-5 K |
| Norinaga2008_reactor_temperature_profiles | 1323 K, z = 0.3579 and 0.399 (extra, read blind) | 862 K; 525 K | 861.5 K at 0.3574; 523 K at 0.3985 | Fig. 2, p. 202 | match |  |
| Norinaga2008_reactor_temperature_profiles | z column (all rows) | z from a fixed list of 21 positions shared by every series | marker centers 0.8-2.2 mm (1-2 px) lower in z than the listed z (e.g. 0.2197 vs 0.2206, 0.0825 vs 0.0842, 0.3234 vs 0.3248) | Fig. 2; digitize_Norinaga2008.py `pos` list | location/description error (minor) | the header says marker centers come from color masks with x residual <= 0.5 mm; in fact z is a hand-set list of pixel columns (`pos`), the same for all series, sitting about 1 px right of the markers; numbers usable, description incomplete |
| Norinaga2008_reactor_temperature_profiles | header: location, text quote | Fig. 2 p. 202; Fig. 1 p. 200; text p. 203 "1120 K at 0.12 m"; type K thermocouple p. 201 | Fig. 2 on PDF p. 4 (printed 202); Fig. 1 on PDF p. 2 (200); quote on PDF p. 5 (203); thermocouple PDF p. 3 (201) | norinaga2008.pdf | match | units K and m right |
| meshot2008_fig2_insitu_height | Tp 1010 C, t = 100 s | 0.5259 mm | 0.5264 mm | Fig. 2 top, p. 113107-2 (embedded 932x1395 px image; x grid 50 s = 88.8 px, y grid 0.2 mm = 72 px) | match |  |
| meshot2008_fig2_insitu_height | Tp 1010 C, t = 300 s | 1.4279 mm | 1.4278 mm | same | match |  |
| meshot2008_fig2_insitu_height | Tp 1040 C, t = 200 s | 1.1483 mm | 1.1472 mm | same | match |  |
| meshot2008_fig2_insitu_height | Tp 1070 C, t = 100 s | 0.7181 mm | 0.7167 mm | same | match | 0.5 px |
| meshot2008_fig2_insitu_height | Tp 1070 C, t = 140 s | 0.7465 mm | 0.7458 mm | same | match |  |
| meshot2008_fig2_insitu_height | Tp 1070 C, t = 160 s | 0.7590 mm | no green pixels at 160 s (dash gap; the next dash starts at 161.0 s at 0.744 mm, flat plateau 0.744-0.746 mm) | same | wrong value | outlier at a dash end, 0.014 mm (5 px) above the plateau, outside the stated +/-0.01 mm; neighbors 146 s and 162 s read 0.7451 and 0.7437 |
| meshot2008_fig2_insitu_height | Tp 1120 C, t = 60 s | 0.5404 mm | 0.5403 mm | same | match |  |
| meshot2008_fig2_insitu_height | location/units | Fig. 2 top panel, p. 113107-2; s, mm; text rates 4.7/6.0/7.2/8.5 um/s | confirmed (Fig. 2 on PDF page 2 = p. 113107-2; rates in text p. 113107-2) | text and figure | match |  |
| meshot2008_fig5_hermans_vs_height | row 0 (0.000 mm) | 0.1117 | 0.1121 | Fig. 5, p. 113107-3 (embedded 931x462 px image; y calibrated on 0.1-0.5 grid rows, x on 0.4-1.2 mm grid columns) | match |  |
| meshot2008_fig5_hermans_vs_height | row 6 (0.600 mm, maximum) | 0.4949 | 0.4943 (x 0.600 mm) | same | match |  |
| meshot2008_fig5_hermans_vs_height | row 13 (1.299 mm) | 0.4099 | 0.4089 (x 1.300 mm) | same | match | 1 px |
| meshot2008_fig5_hermans_vs_height | row 16 (1.601 mm, last) | 0.2402 | 0.2400 (x 1.601 mm) | same | match |  |
| meshot2008_fig5_hermans_vs_height | count/location/units | 17 markers, Fig. 5 p. 113107-3, mm | 17 markers 0-1.6 mm in 0.1 mm steps; Fig. 5 on PDF page 3 = p. 113107-3 | figure | match |  |
| meshot2020_fig6b | Fe, t = 60 min | 553 um | 552 um | Fig. 6b main panel, manuscript PDF p. 22 (printed page 20); page rendered at 400 dpi, x ticks 0-250 min, y ticks 0-2000 um | match |  |
| meshot2020_fig6b | Fe, t = 150 min | 1157 um | 1154 um | same | match |  |
| meshot2020_fig6b | Fe, t = 240 min (plateau) | 1674 um | 1672 um | same | match | text p. 21 (printed 19): terminal 1.7 mm at 210 min |
| meshot2020_fig6b | Fe/Mo, t = 100 min | 279 um | 278 um | same | match |  |
| meshot2020_fig6b | Fe/Mo, t = 200 min | 729 um | 729 um | same | match |  |
| meshot2020_fig6b | location/units | Fig. 6b, PDF p. 22 (numbered 20), text PDF p. 21 (numbered 19); um, min | confirmed | page labels and text | match |  |
| meshot2020_fig6b_inset | Fe, t = 50 min | 7.85 um/min | 7.82 um/min | Fig. 6b inset, PDF p. 22; rendered at 600 dpi, x ticks 0/100/200 min, y ticks 0-10 um/min (2.5 steps) | match |  |
| meshot2020_fig6b_inset | Fe, t = 150 min | 7.59 um/min | 7.57 um/min | same | match |  |
| meshot2020_fig6b_inset | Fe/Mo, t = 100 min | 2.77 um/min | 2.77 um/min | same | match |  |
| meshot2020_fig6b_inset | Fe/Mo, t = 200 min (peak) | 7.81 um/min | 7.97 um/min (steep peak, line spans 7.5-8.4 in that column) | same | within uncertainty | stated +/-0.3 um/min |
| meshot2020_fig6b_inset | top frame (header claim about 11 um/min) | about 11 | 10.96 | same | match |  |
| plata2009_preheat_kinetics | 1.75 A, t = 5.0 min | 0.5463 mm | 0.548 mm | Ch. 4 Fig. 4a, thesis p. 137 (PDF page index 136, 400 dpi scan 3398x4400 px; x ticks 2-10 min, y ticks 0-2.0 mm on the right axis) | match |  |
| plata2009_preheat_kinetics | 1.75 A, t = 9.0 min | 0.8686 mm | 0.867 mm | same | match |  |
| plata2009_preheat_kinetics | 1.93 A, t = 4.0 min | 1.2280 mm | 1.216 mm (1.226 at 4.05 min) | same | within uncertainty | marginal: 4 px vs the stated +/-3 px on a steep segment (0.28 mm/min); neighbors 3.9 and 4.1 min agree within 1 px, so local jitter, not a systematic error |
| plata2009_preheat_kinetics | 1.86 A, t = 6.0 min | 0.9878 mm | 0.9874 mm | same | match |  |
| plata2009_preheat_kinetics | 1.86 A, t = 11.0 min | 1.8745 mm | 1.8739 mm | same | match |  |
| plata2009_preheat_kinetics | 2.25 A, t = 1.0 min | 0.5027 mm | 0.5024 mm | same (green curve) | match |  |
| plata2009_preheat_kinetics | header claims: y axis bottom about -0.1 mm; units mm/min; location | -0.1 mm; Fig. 4a p. 137 | bottom frame = -0.104 mm; Fig. 4 and caption on printed p. 137 | same | match |  |
| plata2009_preheat_summary | 1.75 A thickness | 0.809 mm | 0.812 mm (current 1.749 A) | Fig. 4b, p. 137 (y ticks 0.5-3.5 mm, x ticks 1.6-2.2 A) | match | 1 px = 0.006 mm |
| plata2009_preheat_summary | 1.86 A thickness | 3.604 mm | 3.599 mm (1.858 A) | same | match | text p. 138: 3.6 mm |
| plata2009_preheat_summary | 1.93 A thickness | 1.501 mm | 1.503 mm (1.929 A) | same | match |  |
| plata2009_preheat_summary | 2.00 A / 2.25 A thickness | 0.521 / 0.522 mm | 0.524 / 0.524 mm | same | match | text p. 138: 0.52 mm at 2.00 A |
| plata2009_preheat_summary | 1.75 A rate | 0.1011 mm/min | 0.1014 mm/min | Fig. 4c, p. 137 (y ticks 0-0.5 mm/min, top frame 0.60) | match |  |
| plata2009_preheat_summary | 1.86 A rate | 0.1713 | 0.1713 | same | match |  |
| plata2009_preheat_summary | 1.93 A rate | 0.3004 | 0.2998 | same | match |  |
| plata2009_preheat_summary | 2.00 A / 2.25 A rate | 0.5479 / 0.5207 | 0.5468 / 0.5198 | same | match | 1 px = 0.0009 |
| plata2009_preheat_summary | implied_growth_time_min (recomputed) | 8.0 (1.75 A), 21.0 (1.86 A), 1.0 (2.00 A) | 0.809/0.1011 = 8.00; 3.604/0.1713 = 21.04; 0.521/0.5479 = 0.95 | formula in header notes | match |  |
| plata2009_preheat_summary | current-to-temperature map | 1.75/1.86/2.00/2.25 A = 860/920/1040/1200 C; 1.93 A = 970 C | Fig. 4 caption p. 137: 1.75, 1.86, 2.0, 2.25 A = 860, 920, 1040, 1200 C (match); Fig. 6 caption with 1.93 A = 970 C is on printed p. 143 (PDF page index 142), not p. 145 | captions | location/description error | header location says "Fig. 6 caption (1.93 A = 970 C, p. 145)"; p. 145 has no 970 C; the map also appears in the text p. 146 and the Table 3 caption p. 147 |
| hart2006_insitu_kinetics | Fig. 7-10, bx101, t = 5.0 min | 0.1483 mm | 0.155 mm (5 columns: 0.148-0.162) | Fig. 7-10, thesis p. 275 (PDF page index 274, 1699x2200 px scan); calibrated locally on the 0.5-2.0 mm gridlines within +/-70 px of the column (the scan is tilted about 0.3 deg, so the gridlines shift 4-5 px across the plot; a global calibration reads 0.142) | within uncertainty | about 2.5 px; trace noise in that stretch is +/-2 px; the CSV value equals my reading 2 columns (0.06 min) earlier |
| hart2006_insitu_kinetics | Fig. 7-10, bx101, t = 20.0 min | 0.4830 mm | 0.481 mm | same | match | text p. 273: about 0.5 mm after 22 min |
| hart2006_insitu_kinetics | Fig. 7-10, bx122, t = 15.0 min | 1.3304 mm | 1.334 mm | same | match | 1.5 px |
| hart2006_insitu_kinetics | Fig. 7-10, bx111, t = 10.0 min (pre-chosen; CSV has no point between 8.5 and 10.75 min where bx111 is under bx126, so compared at 10.75) | 0.9386 mm (10.75 min) | 0.937 mm at 10.75 min | same | match | gap is disclosed in the header (overlapping curves) |
| hart2006_insitu_kinetics | Fig. 7-11, bx107, t = 10.0 min | 0.6203 mm | 0.618 mm | Fig. 7-11, thesis p. 277 (PDF page index 276); x grid 2 min, y grid 0.5 mm | match |  |
| hart2006_insitu_kinetics | Fig. 7-11, bx107, t = 16.0 min | 0.8334 mm | 0.830 mm | same | match | 1.7 px |
| hart2006_insitu_kinetics | Fig. 7-11, bx109, t = 14.0 min | 0.3545 mm | 0.351 mm | same | match |  |
| hart2006_insitu_kinetics | Fig. 7-13, bx112, t = 15.0 min | 1.0375 mm | 1.033-1.035 mm | Fig. 7-13, thesis p. 279 (PDF page index 278); x grid 5 min, y grid 0.2 mm | within uncertainty | 3-5 um, stated +/-5 um |
| hart2006_insitu_kinetics | Fig. 7-13, bx112, t = 20.0 min | 1.2318 mm | 1.228-1.229 mm | same | match |  |
| hart2006_insitu_kinetics | Fig. 7-13, bx115, t = 10.0 min | 0.6750 mm | 0.676 mm | same | match |  |
| hart2006_insitu_kinetics | run tables: Fig. 7-11 platform_T_C and heated_pipe_V (bx116 775 C / 27.4 V; bx108 16.0 V; bx109 23.0 V; bx107 27.4 V); Fig. 7-10 Tp 810 C, Tf 760 C; Fig. 7-13 legend Tf 800/780/760/740/720 C for bx102/110/111/112/115; curve_end arrows of all six Fig. 7-10 runs | as listed | same values in the run tables, captions and legends; arrows agree (bx111, bx122 down; bx101, bx124, bx125, bx126 right) | Figs. 7-10, 7-11, 7-13 tables and legends | match |  |
| hart2006_insitu_kinetics | locations | Figs. 7-10, 7-11, 7-12, 7-13 on pp. 275, 277, 278, 279 | confirmed by printed page numbers (PDF page index 274, 276, 277, 278) | thesis | match |  |
| hart2006_insitu_kinetics | header pixel scale "0.020-0.029 min x 1.8-2.7 um" | as stated | Fig. 7-10: 0.029 min, 2.65 um per px; Fig. 7-11: 0.0195 min, 1.8 um per px | same | match |  |
| hart2006_insitu_kinetics | Fig. 7-12, bx100 (695 C), t = 10 min | 0.2956 mm | 0.296 mm | Fig. 7-12, thesis p. 278 (PDF page index 277) | match | legend Tp 810/765/695 C and arrows (bx111, bx097 down; bx100 right) agree with the CSV |
| hart2006_insitu_kinetics | Fig. 7-12, bx097 (765 C), t = 10 min | 0.6488 mm | 0.650-0.652 mm | same | match |  |

## Supplementary reads (not blind): meshot2008 Fig. 2 overlaps and dash ends

Fork g1 scanned every row of `meshot2008_fig2_insitu_height.csv` after the blind sample and read the suspicious stretches. The main thread re-read the 160 s gap (no green pixels in the 160 s column; the next dash starts at 160.8 s at 0.744 mm) and the 1010 C line under the dashed 1040 C plateau at 238-246 s (only the line's lower edge, rows 191-196, shows at 238-240 s and only its upper edge at 242-246 s; line center interpolated between 230 s, 1.133 mm, and 250 s, 1.226 mm), and agrees with the fork.

| dataset | row or point | CSV value | value read | where read | result | note |
|---|---|---|---|---|---|---|
| meshot2008_fig2_insitu_height | Tp 1010 C, t = 142 s | 0.7153 mm | 0.725 mm (linear between clean readings 0.6917 at 135 s and 0.7861 at 155 s) | Fig. 2 top | within uncertainty | -0.009 mm |
| meshot2008_fig2_insitu_height | Tp 1010 C, t = 144 s | 0.7201 mm | 0.734 mm (same interpolation) | Fig. 2 top | wrong value | -0.014 mm, outside +/-0.01 mm; the 1070 C dash covers the upper half of the 1010 C line here |
| meshot2008_fig2_insitu_height | Tp 1010 C, t = 146 s | 0.7368 mm | 0.744 mm (same interpolation) | Fig. 2 top | within uncertainty | -0.007 mm |
| meshot2008_fig2_insitu_height | Tp 1010 C, t = 236 / 238 / 240 s | 1.1503 / 1.1559 / 1.1587 mm | 1.161 / 1.171 / 1.180 mm (linear between clean readings 1.1333 at 230 s and 1.2264 at 250 s) | Fig. 2 top | wrong value (238, 240 s); within uncertainty (236 s) | -0.011, -0.015, -0.021 mm: the dashed 1040 C plateau (1.183 mm) covers the 1010 C line here and the CSV follows the visible lower edge |
| meshot2008_fig2_insitu_height | Tp 1010 C, t = 242 / 244 s | 1.2100 / 1.2128 mm | 1.189 / 1.199 mm (same interpolation) | Fig. 2 top | wrong value | +0.021, +0.014 mm: CSV follows the visible upper edge; the CSV jumps 0.051 mm between 240 and 242 s (25 um/s against the paper's 4.7 um/s average), an artifact that would show up in any derivative |
| meshot2008_fig2_insitu_height | Tp 1070 C, t = 48 / 50 / 52 s | 0.3732 / 0.3753 / 0.3774 mm | 0.383 / 0.401 / 0.418 mm (line center: 0.3653 at 46 s and 0.4361 at 54 s from full-width runs; at 50 s the column cuts the end of one dash at 0.375 and the start of the next at 0.428, midpoint 0.401) | Fig. 2 top | wrong value (50, 52 s); within uncertainty (48 s) | the CSV follows the corner of the lower dash through the dash gap (flat 0.373-0.377 for 6 s, then a 0.060 mm jump at 54 s) |
| meshot2008_fig2_insitu_height | Tp 1040 C, t = 82 s | 0.5300 mm | about 0.534 mm (red line hidden under the solid black 1120 C plateau, band 0.533-0.577 mm; only the dash's lower corner shows at 0.528-0.529 mm; center extrapolated from the full-width run at 92 s, 0.6056 mm, at about 7.2 um/s from the bottom panel) | Fig. 2 top | within uncertainty | but not actually readable: the value is the dash corner |
| meshot2008_fig2_insitu_height | Tp 1040 C, t = 84 / 86 s | 0.5286 / 0.5314 mm | about 0.548 / 0.562 mm (same extrapolation, +/-0.005) | Fig. 2 top | wrong value | -0.019 / -0.031 mm; hidden stretch, rows should be dropped (this overlap is not disclosed: the header mentions only the first 20-40 s) |

## Suggested fixes

1. `growth/meshot2008_fig2_insitu_height.csv`, row `1070,825,160.0,0.7590`: delete it, or set it to 0.745. Evidence: Fig. 2 top panel (APL 92, 113107, p. 113107-2) has no green pixel in the 160 s column (x = 108.3 + 1.7764 px/s from the dotted gridlines at 50 s steps). The next dash starts at 160.8 s at 0.744 mm, and the plateau reads 0.744-0.746 mm.
2. Same file, 1010 C rows at 142-146 s and 236-244 s: drop them, or replace them by linear interpolation between clean readings (0.6917 mm at 135 s to 0.7861 mm at 155 s; 1.1333 mm at 230 s to 1.2264 mm at 250 s). Evidence: the solid 1010 C line runs under the dashed 1070 C plateau (0.745 mm) and the dashed 1040 C plateau (1.183 mm), so the CSV follows the visible edge. The errors are -0.014 mm at 144 s; -0.011, -0.015 and -0.021 mm at 236-240 s; +0.021 and +0.014 mm at 242-244 s; and there is a 0.051 mm jump between 240 and 242 s.
3. Same file, dashed curves:
   - 1040 C at 82-86 s is hidden under the black 1120 C plateau. The CSV's 0.53 mm is the dash corner; the line center is about 0.548 and 0.562 mm at 84 and 86 s.
   - 1070 C at 48-52 s follows a dash corner through the gap. The CSV is flat at 0.373-0.377 mm; the line center is 0.383-0.418 mm.

   Re-trace or drop these rows. Then check the other rate-jump windows (1040 C: 58-62, 76-82, 98-104, 116-120, 138-144 and 158-164 s; 1070 C: 72-74 and 80-84 s). Extend the header's uncertainty line to say that overlaps and dash ends affect points well beyond the first 20-40 s, by up to about 0.04 mm.
4. `growth/plata2009_preheat_summary.csv`, header `location`: change "Fig. 6 caption (1.93 A = 970 C, p. 145)" to p. 143 (PDF index 142), where that caption sits (it ends "1.86, 1.93, 2.0 A = 860, 920, 970, 1040 C"). The same map is also in the text on p. 146 and the Table 3 caption on p. 147; p. 145 has no 970 C.
5. `gas-chemistry/Norinaga2008_reactor_temperature_profiles.csv`:
   - Header `extraction`/`uncertainty`: say that z comes from a common list of 21 hand-set pixel columns (`pos`, `digitize_Norinaga2008.py` line 128), not from each marker's own center, and give z as +/-2 mm. Marker centers sit 0.8-2.2 mm lower in z (for example 0.2197 vs 0.2206 m, and 0.0825 vs 0.0842 m).
   - Row `1323,0.3088,1212`: change it to about 1217 K, or label it "partly hidden, +/-10 K".
   - Row `1323,0.2436,1319`: label it the same way.
6. `forest-mechanics/forest_mechanics_compiled.csv`, Yaglioglu2007 rows (data rows 10-12; "fixed catalyst, Ar during heating", "... H2 during heating", "floating catalyst"), notes columns:
   - **Evidence:** thesis Fig. 3-28 (PDF p. 76) puts the Ar-flush "Fixed catalyst" oval at about 1.04 MPa, centered on the 10^0 gridline. Within the chart, H2/Ar = 3.65/1.04 = 3.5x (the text says 4x) and floating/Ar = 57/1.04 = 55x (the text says 75x). The "about 3x" disagreement in the row 12 note, and the "3.7-9 MPa" range in the row 11 note, come from mixing Table 4.1's 2.2 MPa with chart values.
   - **Change:** add the chart's Ar-flush value to row 10 and reword the notes of rows 11 and 12. Also flag that Table 4.1's as-grown column (8.1 kg/m3, 1.5x10^10 CNT/cm2) may not be the Ar-flush recipe: Table 2.4 gives 8.54x10^8 /cm2 for Ar flush and 1.84x10^10 /cm2 for H2 flush.
7. `forest-mechanics/forest_mechanics_temperature.csv`, data row 1 (25 C modulus), notes: replace "Fig. 3b (raster) would settle it" with what Fig. 3b (PDF p. 5, journal p. 295) shows:
   - RT: two points at about 676 and 597 MPa, mean about 636, consistent with the text's 640.
   - Higher temperatures: 558 MPa at 300 C, 330 at 600 C, 336 at 700 C, and 188 and 146 at 750 C (mean 167). These are 17-36 MPa above the text values.
   - The text's percent changes match neither set.

   Optionally add the figure readings as `digitized-raster` rows.
8. Optional:
   - `growth/li2016_fig8.csv`: note that the Fig. 8 caption calls panel d "average density of forests" while the text calls it "differential volumetric density".
   - All four `growth/li2016_*.csv`: the journal page numbers in `location` (11280, 11284-11285) cannot be confirmed from the author manuscript, which prints "XXXX". Keep them only if they come from the journal record.

## Not reached

None: all 22 datasets were checked.

---

# Group B recheck: 23 validation datasets (infiltration, md-mesoscale, thermal)

Independent re-reading of published numbers in `simulation/validation-data/` (run 10 worktree, read-only), 2026-12-11,
06:45-07:05 UTC. The CSVs' own "verified" lines were not relied on. The infiltration datasets were checked by the
parent checker; md-mesoscale and thermal were checked in parallel by two sub-checkers working to the same rules
(their findings that something is wrong were re-confirmed by the parent: Table 5.1 page in Wittmaack 2018,
`angle_mesocnt.cpp` line numbers, Inconel Table 2 page, NIST 6061 E fit = 70.353 GPa). Rows were chosen from their
identifying columns (x value, condition, source, temperature) before their values were compared; digitized and
vector-extracted points were re-read from the figure with our own calibration.

Sources: all from the run's downloads in the run's download folder (scratch, not committed) except fresh plain-`curl` copies of the LAMMPS mesocnt
files and `ffield.reax.Fe_O_C_H` (byte-identical to the run's copies) and the Heraeus clear fused quartz web page
(in (scratch folder, not committed)). No lab browser, proxy, tunnel or sign-in was used. Scripts are in
(scratch folder, not committed), renders and crops in (scratch folder, not committed).

## Summary

**Datasets checked: 23 of 23** (none "not reached", none "could not check").
**No wrong values were found.** All 14 non-matching rows are location or description errors in the citation text
(page, source-code line number, header note); every number in them is right.

| result class | rows in the per-value table | individual values compared |
|---|---|---|
| match | 179 | 314 |
| within uncertainty | 20 | 22 |
| wrong value | 0 | 0 |
| location/description error | 14 | 14 |
| could not check | 0 | 0 |
| **total** | **213** | **350** |

A row of the per-value table may cover several cells read from the same place (for example all six numbers of a
Fazio row, or a QM/ReaxFF pair); the right-hand column counts each compared value once (infiltration: 144,
md-mesoscale: 111, thermal: 95). The Zou 2012 bar values that were computed but not listed (64 in all on Figs. 3, 4a, 4b and 5a) agree as well
and are not counted; the infiltration count includes all 11 Song markers and all 36 Fazio numbers, although the
table lists representative rows.

### Location and description errors (values right)

| file | rows | what is wrong | evidence |
|---|---|---|---|
| infiltration/byu_short_infiltration_diameter.csv | the 4 Bowden2023 rows (120, 480, 720, 930 s), `location` column; also the header `verified` line | "Methods, CICNT and control sample preparation, p. 9": the section is on p. 8 | bowden2023.pdf (Sci. Rep. 13:19398) page printed 8 = PDF p. 8 holds the section and the 2, 8, 12, 15.5 min times; p. 9 holds Fig. 7 (schematic) |
| md-mesoscale/wittmaack2018phd_vacnt_mesoscopic_compression_summary.csv | the 9 rows citing "Table 5.1 p. 97" (4 of them checked: FA mean tilt 17.6 deg, FA maximum bundle 163, FB mean bundle 28, FD maximum inclination 27 deg) | Table 5.1 is on printed p. 98 (PDF p. 119); p. 97 (PDF p. 118) has no table | wittmaack_phd2018.pdf page labels |
| md-mesoscale/wittmaack2018phd_vacnt_compression_stress_strain.csv | header `location` | same "Table 5.1 p. 97", should be p. 98 | same |
| md-mesoscale/mesocnt_10_10_model_parameters.csv | K_H (says line 266), critical buckling radius (lines 268-270), K_B (line 269), theta_B (line 270) | `angle_mesocnt.cpp` line numbers off by one: k is on 264, kh_one 265, kb_one 268, thetab_one 269 | the run's copy and a fresh copy of develop's `angle_mesocnt.cpp` (byte-identical) |
| thermal/materials_inconel600.csv | header `source` and `location` | "Tables 2-5, p. 2": Table 2 (Physical Constants) is on p. 1; Tables 3-5 are on p. 2 | in600.pdf (SMC-027) p. 1 right column; no data column comes from Table 2 |
| thermal/materials_al6061t6.csv | header `notes` | says "70.3 GPa from the NIST fit at 293 K"; the fit gives 70.353 GPa and row 20 prints 70.4 | NIST 6061-T6 page coefficients a-e evaluated at 293.15 K |

### Within-uncertainty differences worth knowing

All are inside the stated reading uncertainty: Fagergren text anchors (CSV 249 / 48.0 against the thesis text 248 kg/m3 /
48 nm, 1008 / 124.6 against 1009 / 125); Wittmaack stress points 0.005-0.02 MPa off on steep parts of the curves;
Parker FKM Fig. 2-28 at 1 h (300.8 C read against 301.3 C, calibration choice on a steep segment); MIL-HDBK-5J
curve readings 0.1-0.15 % off; Al 6061 Fty after 1/2 h at 752 F read 5.46 % against 5.4 %; Ledbetter Fig. 9 copper
modulus 0.0-0.2 GPa off (stated +/-0.5).

## Coverage by dataset (rows of the per-value table)

| dataset | rows checked | match | within uncertainty | wrong value | location/description error | could not check |
|---|---|---|---|---|---|---|
| infiltration/byu_short_infiltration_diameter.csv | 8 | 4 | 0 | 0 | 4 | 0 |
| infiltration/fagergren2018_diameter_vs_density.csv | 6 | 4 | 2 | 0 | 0 | 0 |
| infiltration/faraji2015_acetylene_cvi_cnt_sheets.csv | 3 | 3 | 0 | 0 | 0 | 0 |
| infiltration/fazio2012_infiltration_time_mechanics.csv | 4 | 4 | 0 | 0 | 0 | 0 |
| infiltration/snow2020_density_vs_beam_width.csv | 9 | 9 | 0 | 0 | 0 | 0 |
| infiltration/song2011_si_infiltration_depth_profile.csv | 5 | 5 | 0 | 0 | 0 | 0 |
| infiltration/wood2011_ar_c2h4_infiltration_mechanics.csv | 4 | 4 | 0 | 0 | 0 | 0 |
| md-mesoscale/mesocnt_10_10_model_parameters.csv | 29 | 25 | 0 | 0 | 4 | 0 |
| md-mesoscale/wittmaack2018phd_vacnt_mesoscopic_compression_summary.csv | 22 | 18 | 0 | 0 | 4 | 0 |
| md-mesoscale/wittmaack2018phd_vacnt_compression_stress_strain.csv | 11 | 8 | 3 | 0 | 0 | 0 |
| md-mesoscale/zou2012_params_vs_lammps_fe_o_c_h.csv | 8 | 8 | 0 | 0 | 0 | 0 |
| md-mesoscale/zou2012_reaxff_fech_fig5_h_paths.csv | 5 | 5 | 0 | 0 | 0 | 0 |
| md-mesoscale/zou2012_reaxff_fech_figs_bars.csv | 10 | 10 | 0 | 0 | 0 | 0 |
| thermal/materials_water.csv | 3 | 3 | 0 | 0 | 0 | 0 |
| thermal/materials_inconel600.csv | 12 | 11 | 0 | 0 | 1 | 0 |
| thermal/parker_fkm_seal_life_fig2_28.csv | 4 | 1 | 3 | 0 | 0 | 0 |
| thermal/materials_al6061t6.csv | 18 | 10 | 7 | 0 | 1 | 0 |
| thermal/materials_copper_ofhc.csv | 11 | 8 | 3 | 0 | 0 | 0 |
| thermal/materials_ss304_316.csv | 12 | 10 | 2 | 0 | 0 | 0 |
| thermal/materials_alumina.csv | 7 | 7 | 0 | 0 | 0 | 0 |
| thermal/materials_fused_quartz.csv | 8 | 8 | 0 | 0 | 0 | 0 |
| thermal/materials_kodial_glass.csv | 6 | 6 | 0 | 0 | 0 | 0 |
| thermal/materials_polymers.csv | 8 | 8 | 0 | 0 | 0 | 0 |

## Per-value table

Entries are grouped by folder: infiltration (parent checker), md-mesoscale and thermal (sub-checkers). Page numbers are printed pages unless "PDF p." is given.

| dataset | row or point (identify it) | CSV value | value I read | where I read it | result | note |
|---|---|---|---|---|---|---|
| infiltration/byu_short_infiltration_diameter.csv | Roberts2026, time 0 s (diameter, SD, n_tubes) | 7.5 nm, 1.6 nm, 322 | 7.5 nm, 1.6 nm, 322 ("Number of CNTs measured") | roberts2026.pdf, Table 1, printed p. 07 = PDF p. 7 | match |  |
| infiltration/byu_short_infiltration_diameter.csv | Roberts2026, time 15 s | 10.2 nm, 2.0 nm, 784 | 10.2 nm, 2.0 nm, 784 | same | match |  |
| infiltration/byu_short_infiltration_diameter.csv | Roberts2026, time 30 s | 22.6 nm, 3.3 nm, 338 | 22.6 nm, 3.3 nm, 338 | same | match |  |
| infiltration/byu_short_infiltration_diameter.csv | Roberts2026 recipe (900 C, C2H4 337, H2 310 sccm; SEM 1 um above base, about 27 tubes per ME) | as in CSV | "900 C ... ethylene and hydrogen flow rates of 337 and 310 sccm"; "one micron from the base"; "An average of 27 nanotube measurements" | Methods, PDF p. 3 (printed 03) | match | The 0 s row carries the infiltration flows and 900 C although that sample was never infiltrated (as grown); harmless but could be blanked |
| infiltration/byu_short_infiltration_diameter.csv | Bowden2023, 120 s | 50 nm | "For 50 nm samples, this step lasted for 2 min" | bowden2023.pdf, Methods "CICNT and control sample preparation", page printed 8 = PDF p. 8 | location/description error | value right; the section is on p. 8, not p. 9 (p. 9 holds Fig. 7, the schematic) |
| infiltration/byu_short_infiltration_diameter.csv | Bowden2023, 480 s | 150 nm | "for 150 nm it was 8 min" | same, p. 8 | location/description error | same page fix |
| infiltration/byu_short_infiltration_diameter.csv | Bowden2023, 720 s | 250 nm | "for 250 nm it was 12 min" | same, p. 8 | location/description error | same page fix |
| infiltration/byu_short_infiltration_diameter.csv | Bowden2023, 930 s | 350 nm | "for 350 nm it was 15.5 min" | same, p. 8 | location/description error | same page fix; header conditions (H2 331, C2H4 338 sccm, 1 min at 750 C, 6 nm Fe, 200 nm Al2O3) also match p. 8 |
| infiltration/fagergren2018_diameter_vs_density.csv | row 85, density 1357 (largest x) | 133.0 nm | 133.0 nm (marker at 1357.2) | etd_8817.pdf, Fig. 3.10, printed p. 30 = PDF p. 39; own blue-mask centroids on the embedded 800x600 raster, frame = -200..1600 kg/m3 and 20..200 nm | match | Table 4.1 (p. 41, PDF p. 50) maximum sample average 1357.3 kg/m3 also confirmed |
| infiltration/fagergren2018_diameter_vs_density.csv | row 68, density 1087 | 81.3 nm | 81.3 nm (marker at 1086.5) | same | match |  |
| infiltration/fagergren2018_diameter_vs_density.csv | row 46, density 796 | 111.5 nm | 111.5 nm (marker at 796.3) | same | match |  |
| infiltration/fagergren2018_diameter_vs_density.csv | row 77, density 1226 | 106.9 nm | 106.9 nm (marker at 1226.0) | same | match |  |
| infiltration/fagergren2018_diameter_vs_density.csv | row 23 vs text value (248 kg/m3, 48 nm) | 249, 48.0 | text p. 30: 248 kg/m3, 48 nm; my marker 249.3, 48.0 | PDF p. 39 text and figure | within uncertainty | 85 markers found, as the header says; my calibration uses the same frame-edge principle, so the text values are the independent anchor |
| infiltration/fagergren2018_diameter_vs_density.csv | row 60 vs text value (1009 kg/m3, 125 nm) | 1008, 124.6 | text: 1009 kg/m3, 125 nm; my marker 1008.4, 124.6 | same | within uncertainty | agent LS line 0.0626 nm per kg/m3 + 43.5 nm recomputes (0.06262, 43.49) |
| infiltration/faraji2015_acetylene_cvi_cnt_sheets.csv | mean diameter at 0, 60, 120 min | 31, 78, 148 nm | "increased, on average from 31 nm to 78 nm and 148 nm after 60 and 120 minutes" | faraji2015_nanoscale_am.pdf, sec. 3.1, "Page 3 of 11" = PDF p. 4 | match |  |
| infiltration/faraji2015_acetylene_cvi_cnt_sheets.csv | bulk density at 0, 60, 120 min | 1.6, 3.8, 9.2 mg/cm3 | "1.6 mg/cm3, but increased to 3.8 and 9.2 mg/cm3 after 60 and 120 minutes" | same page | match |  |
| infiltration/faraji2015_acetylene_cvi_cnt_sheets.csv | volume fraction at 0, 60, 120 min | 0.0008, 0.0019, 0.0046 | "volume fraction rise from 0.0008 to 0.0019 and 0.0046" | same page | match | CVI recipe (800 C, C2H2 600 sccm, 30 Torr, 60 or 120 min) and 100 TEM measurements per sample confirmed on PDF p. 3 (sec. 2.2-2.3); agent rates 0.39 and 0.58 nm/min recompute |
| infiltration/fazio2012_infiltration_time_mechanics.csv | 4 nm / 30 min (strength, modulus, strain, each with SD) | 140.37 +/- 21.01 MPa; 8.66 +/- 1.12 GPa; 1.62 +/- 0.30 % | identical | etd_3224.pdf, Tables 2.1-2.2 printed p. 15 (PDF p. 28), Table 2.3 printed p. 16 (PDF p. 29) | match | all 36 numbers of the six rows compared: all identical |
| infiltration/fazio2012_infiltration_time_mechanics.csv | 10 nm / 120 min (largest strength and modulus) | 231.80 +/- 29.03; 15.7 +/- 2.26; 1.48 +/- 0.28 | identical | same | match | n = 26 except 4 nm/30 min and 7 nm/120 min (n = 25) confirmed, p. 15 |
| infiltration/fazio2012_infiltration_time_mechanics.csv | 10 nm / 30 min (largest strain, smallest modulus) | 101.77 +/- 51.60; 4.10 +/- 1.56; 2.48 +/- 0.51 | identical | same | match |  |
| infiltration/fazio2012_infiltration_time_mechanics.csv | 7 nm / 30 min | 108.31 +/- 23.28; 5.37 +/- 1.28; 2.02 +/- 0.99 | identical | same | match |  |
| infiltration/snow2020_density_vs_beam_width.csv | 200 um, 850 C, 10 min, 311 sccm (density, stiffness measured, porosity rect, T1 solid C) | 303.50, 159, 0.83, 11.33 | 303.50, 159, 0.83, 11.33 | etd_9216.pdf, Table 3.1 (image), PDF p. 23, rendered 170 dpi | match |  |
| infiltration/snow2020_density_vs_beam_width.csv | 200 um, 850 C, 25 min, 492.4 (flagged source inconsistency) | 220.28, 50, 0.86, 9.27 | 220.28, 50, 0.86, 9.27 | same | match | source prints 0.86 although 1 - 220.28/1800 = 0.878, as the header says |
| infiltration/snow2020_density_vs_beam_width.csv | 200 um, 850 C, 70 min, 311 | 1198.41, 2595, 0.33, 53.07 | 1198.41, 2595, 0.33, 53.07 | same | match |  |
| infiltration/snow2020_density_vs_beam_width.csv | 200 um, 950 C, 45 min, 396.5; 950 C, 70 min, 492.4; 950 C, 25 min, 492.4 | 988.49, 2430, 0.45, 38.15; 1064.47, 3613, 0.41, 43.77; 891.27, 1926, 0.50, 38.58 | identical | same | match | blank 950 C/70 min/311 and 396.5 rows correctly omitted |
| infiltration/snow2020_density_vs_beam_width.csv | 250 um, 850 C, 10 min, 311 | 328.56, 675, 0.82, 14.52 | 328.56, 675, 0.82, 14.52 | Table 3.2, printed p. 17 = PDF p. 24 | match |  |
| infiltration/snow2020_density_vs_beam_width.csv | 250 um, 900 C, 45 min, 396.5; 950 C, 45 min, 492.4 | 1127.94, 7886, 0.37, 55.21; 957.69, 6756, 0.47, 49.08 | identical | same | match |  |
| infiltration/snow2020_density_vs_beam_width.csv | 250 um, 950 C, 70 min, 492.4 (flagged) | 1203.93, 8710, 0.41, 56.23 | 1203.93, 8710, 0.41, 56.23 | same | match | source inconsistency (0.41 vs 0.33) is the source's |
| infiltration/snow2020_density_vs_beam_width.csv | 300 um, 950 C, 10 min, all three flows | 734.00, 4689, 0.59, 32.91; 666.18, 5720, 0.63, 32.53; 767.59, 4508, 0.57, 39.24 | identical | Table 3.3, PDF p. 25 | match |  |
| infiltration/snow2020_density_vs_beam_width.csv | 300 um, 900 C, 45 min, 396.5; 950 C, 70 min, 492.4 | 1072.08, 11624, 0.40, 56.46; 1101.60, 12058, 0.39, 54.57 | identical | same | match | the five blank combinations in Tables 3.2 and 3.3 are the five omitted rows |
| infiltration/song2011_si_infiltration_depth_profile.csv | depth 0 um | 48 nm | 48.01 nm | etd_3086.pdf, Fig. 2.10, printed p. 29 = PDF p. 40; own tick calibration (y ticks 49..39 nm, 98.6 px per 2 nm) on the embedded 938x640 raster | match |  |
| infiltration/song2011_si_infiltration_depth_profile.csv | depth 105 um | 46 nm | 46.00 nm (marker at 104.6 um) | same | match |  |
| infiltration/song2011_si_infiltration_depth_profile.csv | depth 175 um | 44 nm | 44.01 nm | same | match |  |
| infiltration/song2011_si_infiltration_depth_profile.csv | depth 280 um | 41 nm | 41.00 nm (marker at 279.9 um) | same | match |  |
| infiltration/song2011_si_infiltration_depth_profile.csv | depth 350 um (deepest) | 40 nm | 40.00 nm (marker at 349.7 um) | same | match | all 11 markers re-read, all within 0.02 nm; conditions (SiH4 20 sccm, 150 mTorr p. 18; 530 C, 40 min, 400 um forest, Fig. 2.8 caption p. 26; 8-10 nm tubes and 100-150 nm spacing p. 30) confirmed |
| infiltration/wood2011_ar_c2h4_infiltration_mechanics.csv | 4 nm / 30 min (modulus, yield) | 1.67 GPa, 53.7 MPa | 1.67, 53.7 | physics.byu.edu thesis 282 (t282.bin), Table 4.1, printed p. 25 = PDF p. 32 | match |  |
| infiltration/wood2011_ar_c2h4_infiltration_mechanics.csv | 4 nm / 120 min | 2.02, 60.3 | 2.02, 60.3 | same | match |  |
| infiltration/wood2011_ar_c2h4_infiltration_mechanics.csv | 7 nm / 30 min (largest) | 7.87, 147 | 7.87, 147 | same | match |  |
| infiltration/wood2011_ar_c2h4_infiltration_mechanics.csv | 7 nm / 120 min | 4.98, 87.1 | 4.98, 87.1 | same | match | recipe (750 C, 6 min, H2 193 + C2H4 129; 900 C, Ar 199.5 + C2H4 189.9 sccm) confirmed, secs. 3.5-3.6, printed p. 19 = PDF p. 26 |
| md-mesoscale/mesocnt_10_10_model_parameters.csv | CNT radius R | 6.78478 Å | 6.78478 | C_10_10.mesocnt line 3 (fresh fetch) | match | also = sqrt(900)·1.421/2π = 6.784775 |
| md-mesoscale/mesocnt_10_10_model_parameters.csv | LJ sigma | 3.4 Å | 3.4 | line 3 | match |  |
| md-mesoscale/mesocnt_10_10_model_parameters.csv | points per table | 1001 | 1001 ×4 | line 2 | match |  |
| md-mesoscale/mesocnt_10_10_model_parameters.csv | table 1 start | 13.8695504480141 Å | 13.8695504480141 | table 1, first row | match | = 2R + 0.3 with unrounded R |
| md-mesoscale/mesocnt_10_10_model_parameters.csv | table 1 cutoff | 23.7695504480141 Å | 23.7695504480141 (energy 0.0) | table 1, row 1001 | match | = 2R + 3σ |
| md-mesoscale/mesocnt_10_10_model_parameters.csv | equilibrium axis distance (computed) | 16.7139 Å | 16.71395 | quadratic through the 3 lowest table-1 points (my script) | match |  |
| md-mesoscale/mesocnt_10_10_model_parameters.csv | wall-to-wall gap (computed) | 3.1444 Å | 3.14439 | h_min − 2R | match |  |
| md-mesoscale/mesocnt_10_10_model_parameters.csv | cohesive energy per length (computed) | −0.098714 eV/Å | −0.0987139 | same fit | match |  |
| md-mesoscale/mesocnt_10_10_model_parameters.csv | zero crossing (computed) | 16.2515 Å | 16.25149 | linear interpolation of sign change | match |  |
| md-mesoscale/mesocnt_10_10_model_parameters.csv | curvature at minimum (computed) | 0.37958 eV/Å³ | 0.379578 | 2a of the quadratic | match |  |
| md-mesoscale/mesocnt_10_10_model_parameters.csv | A_CC | 1.421 Å | 1.421 | bond_mesocnt.cpp line 35, angle_mesocnt.cpp line 42 | match | line numbers right |
| md-mesoscale/mesocnt_10_10_model_parameters.csv | k_str (computed) | 768.917 eV/Å | 768.917 | 86.64 + 100.56 R, bond_mesocnt.cpp lines 98-99; same formula Wittmaack p. 13 (PDF 34) | match |  |
| md-mesoscale/mesocnt_10_10_model_parameters.csv | k_str in SI | 1.23194 µN | 1.23194 | ×1.602177e-9 | match |  |
| md-mesoscale/mesocnt_10_10_model_parameters.csv | bond K for r0 = 10 Å | 38.4458 eV/Å² | 38.4458 | 0.5 k_str / r0 (line 99) | match |  |
| md-mesoscale/mesocnt_10_10_model_parameters.csv | k_bnd (computed) | 17426.9 eV Å | 17426.88 | 63.80 R^2.93, angle_mesocnt.cpp line 264; exponent 2.93 read on the rendered Wittmaack p. 14 (PDF 35) | match |  |
| md-mesoscale/mesocnt_10_10_model_parameters.csv | k_bnd in SI | 0.279209 pN µm² | 0.279209 | ×1.602177e-29 | match |  |
| md-mesoscale/mesocnt_10_10_model_parameters.csv | K_H for l = 10 Å | 871.344 eV/rad² | 871.344 | 0.5 k / l is at angle_mesocnt.cpp **line 265** | location/description error | value right; CSV says line 266 |
| md-mesoscale/mesocnt_10_10_model_parameters.csv | buckling radius 275 Å | 275 | 275 | angle_mesocnt.cpp **lines 268-269** | location/description error | value right; CSV says lines 268-270 (line 270 is the closing brace) |
| md-mesoscale/mesocnt_10_10_model_parameters.csv | K_B | 44.3593 eV/rad | 44.3593 | 0.7 k / 275 is at **line 268** | location/description error | value right; CSV says line 269 |
| md-mesoscale/mesocnt_10_10_model_parameters.csv | theta_B for l = 10 Å | 2.08257° | 2.08257 | atan(l/275) is at **line 269** | location/description error | value right; CSV says line 270 |
| md-mesoscale/mesocnt_10_10_model_parameters.csv | inner-node mass | 1952.04 amu | 1952.04 (ends 976.018) | data.film_mesocnt Masses (fresh fetch of head) | match | also ≈ 10 Å × 40 atoms / 2.4613 Å × 12.011 = 1952.02 |
| md-mesoscale/mesocnt_10_10_model_parameters.csv | node count | 79596 | 79596 atoms, 79200 bonds, 78804 angles | data file header and log.31Aug2022 | match |  |
| md-mesoscale/mesocnt_10_10_model_parameters.csv | time step | 0.01 ps | timestep 0.01 | in.film_mesocnt line 43 | match |  |
| md-mesoscale/mesocnt_10_10_model_parameters.csv | neighbor cutoff factor | 3 | "at least 3 times the maximum segment length" | pair_mesocnt.rst line 110 | match |  |
| md-mesoscale/mesocnt_10_10_model_parameters.csv | k_tor (computed) | 12237.9 eV Å | 12237.85 | 38.44 R^3.01, exponent read on the rendered Wittmaack p. 16 (PDF 37) | match |  |
| md-mesoscale/mesocnt_10_10_model_parameters.csv | axial fracture strain | 0.279 | 0.279 | Wittmaack p. 94 (PDF 115) | match |  |
| md-mesoscale/mesocnt_10_10_model_parameters.csv | bending fracture angle | 120° | 120° | Wittmaack p. 94 | match |  |
| md-mesoscale/mesocnt_10_10_model_parameters.csv | force constant per atom | 46.8 eV/atom | "approximately 46.8 eV/atom" | Wittmaack p. 13 | match |  |
| md-mesoscale/mesocnt_10_10_model_parameters.csv | forest MD time step | 10 fs | 10 fs | Wittmaack p. 58 (PDF 79) | match |  |
| md-mesoscale/wittmaack2018phd_vacnt_mesoscopic_compression_summary.csv | FA areal density | 6.09e11 /cm² | 6.09 × 10¹¹ | p. 57 (PDF 78) | match |  |
| md-mesoscale/wittmaack2018phd_vacnt_mesoscopic_compression_summary.csv | FA number of CNTs | 248 | 248 | p. 58 | match |  |
| md-mesoscale/wittmaack2018phd_vacnt_mesoscopic_compression_summary.csv | FB Herman orientation factor | 0.73 | 0.73 | Table 4.2, p. 59 (PDF 80) | match |  |
| md-mesoscale/wittmaack2018phd_vacnt_mesoscopic_compression_summary.csv | FC mean bundle size | 108 | 108 | Table 4.2, p. 59 | match |  |
| md-mesoscale/wittmaack2018phd_vacnt_mesoscopic_compression_summary.csv | FC maximum bundle size | 315 | 315 | Table 4.2, p. 59 | match | extreme |
| md-mesoscale/wittmaack2018phd_vacnt_mesoscopic_compression_summary.csv | FA yield strength, 10 m/s | 1.66 MPa | 1.66 | p. 64 (PDF 85) | match |  |
| md-mesoscale/wittmaack2018phd_vacnt_mesoscopic_compression_summary.csv | FA elastic modulus, 10 m/s | 284 MPa | 284 | p. 64 | match |  |
| md-mesoscale/wittmaack2018phd_vacnt_mesoscopic_compression_summary.csv | FB yield strength / modulus | 0.44 / 8.67 MPa | 0.44 / 8.67 | p. 64 | match (2 values) |  |
| md-mesoscale/wittmaack2018phd_vacnt_mesoscopic_compression_summary.csv | FA yield strength, 50 m/s | 7.21 MPa | 7.21 | p. 68 | match |  |
| md-mesoscale/wittmaack2018phd_vacnt_mesoscopic_compression_summary.csv | densification onset | 0.85 | "above ~0.85" | p. 65 | match |  |
| md-mesoscale/wittmaack2018phd_vacnt_mesoscopic_compression_summary.csv | 10 m/s compression time / relaxation | 16 ns / 7.6 ns | 16 ns (p. 58), 7.6 ns (p. 82) | text | match (2 values) |  |
| md-mesoscale/wittmaack2018phd_vacnt_mesoscopic_compression_summary.csv | Ch. 5 node count | 2,500,498 | 2,500,498 | p. 95 (PDF 116) | match |  |
| md-mesoscale/wittmaack2018phd_vacnt_mesoscopic_compression_summary.csv | anneal temperature | 5000 K | 5,000 K | p. 95 | match |  |
| md-mesoscale/wittmaack2018phd_vacnt_mesoscopic_compression_summary.csv | CPU hours | 1,200,000 | "1.2M CPU hours" | p. 96 | match |  |
| md-mesoscale/wittmaack2018phd_vacnt_mesoscopic_compression_summary.csv | strain rates (note) | 2.5e7 and 8.3e7 1/s | 2.5 × 10⁷ and 8.3 × 10⁷ s⁻¹ | p. 96 | match |  |
| md-mesoscale/wittmaack2018phd_vacnt_mesoscopic_compression_summary.csv | FA mean tilt (Ch. 5) | 17.6° | 17.6° | Table 5.1, **printed p. 98 (PDF 119)** | location/description error | value right; CSV says p. 97 |
| md-mesoscale/wittmaack2018phd_vacnt_mesoscopic_compression_summary.csv | FA maximum bundle size (Ch. 5) | 163 | 163 | Table 5.1, p. 98 | location/description error | value right; CSV says p. 97 |
| md-mesoscale/wittmaack2018phd_vacnt_mesoscopic_compression_summary.csv | FB mean bundle size (Ch. 5) | 28 | 28 (HOF 0.95) | Table 5.1, p. 98 | location/description error | value right; CSV says p. 97 |
| md-mesoscale/wittmaack2018phd_vacnt_mesoscopic_compression_summary.csv | FD maximum initial inclination | 27° | 27° (bundle 10, HOF 0.72) | Table 5.1, p. 98 | location/description error | value right; CSV says p. 97 |
| md-mesoscale/wittmaack2018phd_vacnt_mesoscopic_compression_summary.csv | CNTs fractured at 0.8 strain | 8 % | "approximately 8%" (p. 100); 3 % for FA on p. 110 | text | match | the CSV note flags the conflict correctly |
| md-mesoscale/wittmaack2018phd_vacnt_mesoscopic_compression_summary.csv | peak local density | 0.25 g/cm³ | "~0.25 g/cm3" | p. 103 | match |  |
| md-mesoscale/wittmaack2018phd_vacnt_mesoscopic_compression_summary.csv | CNT spacing at 0.02 / 0.1 g/cm³ | 13.77 / 6.16 nm | 13.77 / 6.16 (0.9 %, 4.52 %, 12,676 CNTs) | Table 3.1, p. 34 (PDF 55) | match (2 values) |  |
| md-mesoscale/wittmaack2018phd_vacnt_compression_stress_strain.csv | FA 200 nm (Fig. 4.2a), strain 0.105 | 0.471 MPa | 0.470 (p10-p90 0.415-0.525) | embedded 1940×637 image, my calibration on 5 ticks per axis (100.0 px/MPa) | match |  |
| md-mesoscale/wittmaack2018phd_vacnt_compression_stress_strain.csv | FA 200 nm, strain 0.505 | 0.675 | 0.675 | same | match |  |
| md-mesoscale/wittmaack2018phd_vacnt_compression_stress_strain.csv | FA 200 nm, strain 0.805 | 1.050 | 1.045 | same | within uncertainty | 0.5 px |
| md-mesoscale/wittmaack2018phd_vacnt_compression_stress_strain.csv | FB 200 nm (Fig. 4.2b), strain 0.205 | 0.265 | 0.265 | same image, panel b ticks | match |  |
| md-mesoscale/wittmaack2018phd_vacnt_compression_stress_strain.csv | FB 200 nm, strain 0.605 | 0.290 | 0.290 | same | match |  |
| md-mesoscale/wittmaack2018phd_vacnt_compression_stress_strain.csv | FB 200 nm, strain 0.905 | 0.875 | 0.895 (band 0.735-1.035) | same | within uncertainty | steep densification rise; 2 px |
| md-mesoscale/wittmaack2018phd_vacnt_compression_stress_strain.csv | FA 2 µm (Fig. 5.9), strain 0.025 | 0.194 | 0.195 | embedded 1200×1200 image, my calibration on 5 ticks per axis | match |  |
| md-mesoscale/wittmaack2018phd_vacnt_compression_stress_strain.csv | FA 2 µm, strain 0.105 | 0.135 | 0.135 | same | match |  |
| md-mesoscale/wittmaack2018phd_vacnt_compression_stress_strain.csv | FA 2 µm, strain 0.405 | 0.268 | 0.269 | same | match |  |
| md-mesoscale/wittmaack2018phd_vacnt_compression_stress_strain.csv | FA 2 µm, strain 0.705 | 0.501 | 0.506 (band 0.43-0.56) | same | within uncertainty | the pixel set differs by about one column at the 0.71 jump |
| md-mesoscale/wittmaack2018phd_vacnt_compression_stress_strain.csv | locations | Fig. 4.2 p. 62 (PDF 83); Fig. 5.9 p. 110 (PDF 131) | captions found on those pages | PDF | match | header also cites "Table 5.1 p. 97" (should be p. 98) |
| md-mesoscale/zou2012_params_vs_lammps_fe_o_c_h.csv | Zou Fe r_sigma / gamma_w | 1.9029 / 2.6084 | 1.9029 / 2.6084 | Table 1, p. 393 (PDF 3) | match (2) |  |
| md-mesoscale/zou2012_params_vs_lammps_fe_o_c_h.csv | Zou Fe-Fe De_sigma / p_bo2 | 41.4611 / 6.8013 | 41.4611 / 6.8013 | Table 1, p. 393 | match (2) |  |
| md-mesoscale/zou2012_params_vs_lammps_fe_o_c_h.csv | Zou C-Fe p_ovun1 / p_bo4 | 0.01 / 15 | 0.01 / 15 | Table 2, p. 393 | match (2) |  |
| md-mesoscale/zou2012_params_vs_lammps_fe_o_c_h.csv | Zou H-Fe p_bo1; H-Fe off-diagonal r_sigma | −0.1658; 1.3942 | −0.1658; 1.3942 | Tables 2 and 3, p. 393 | match (2) |  |
| md-mesoscale/zou2012_params_vs_lammps_fe_o_c_h.csv | LAMMPS Fe r_sigma; Fe-Fe p_be2 | 1.9506; 1.0000 | 1.9506; 1.0000 | ffield lines 58 and 81 (fresh fetch) | match (2) |  |
| md-mesoscale/zou2012_params_vs_lammps_fe_o_c_h.csv | LAMMPS C-Fe De_sigma; H-Fe p_be1 | 133.0514; −0.0717 | 133.0514; −0.0717 | ffield lines 76 and 78 | match (2) |  |
| md-mesoscale/zou2012_params_vs_lammps_fe_o_c_h.csv | LAMMPS C-Fe off-diag D_ij; H-Fe off-diag R_vdW | 0.1358; 1.6974 | 0.1358; 1.6974 | ffield lines 88-89 | match (2) | column order Dij, RvdW, alpha, r_sigma confirmed |
| md-mesoscale/zou2012_params_vs_lammps_fe_o_c_h.csv | note: only C-Fe p_bo3, p_bo4 and the C-H row are equal | – | true for the 37 rows | pandas check | match |  |
| md-mesoscale/zou2012_reaxff_fech_fig5_h_paths.csv | 5b QM at 1.203 / 1.403 Å | 0.248 / 0.349 eV | 0.248 / 0.349 | PDF p. 396 vector markers; x on panel ticks, y on panel gridlines | match (2) |  |
| md-mesoscale/zou2012_reaxff_fech_fig5_h_paths.csv | 5b ReaxFF at 1.203 / 1.403 / 1.602 Å | 0.202 / 0.253 / 0.305 | 0.202 / 0.253 / 0.305 | same | match (3) |  |
| md-mesoscale/zou2012_reaxff_fech_fig5_h_paths.csv | 5c QM at 1.703 / 2.654 Å | 0.799 / 0.929 | 0.799 / 0.929 | panel c own gridlines (0-1.2 eV, no labels; same values as b) | match (2) |  |
| md-mesoscale/zou2012_reaxff_fech_fig5_h_paths.csv | 5c ReaxFF at 1.703 / 2.654 Å | 0.645 / 0.959 | 0.646 / 0.959 | same | match (2) |  |
| md-mesoscale/zou2012_reaxff_fech_fig5_h_paths.csv | 5d QM / ReaxFF at 0.525 Å | 0.076 / 0.057 | 0.076 / 0.057 | panel d own gridlines | match (2) | the marker counts (5 QM, 4 ReaxFF) also agree |
| md-mesoscale/zou2012_reaxff_fech_figs_bars.csv | Fig. 3 (010) QM / ReaxFF | 44.698 / 52.240 kcal/mol | 44.699 / 52.241 | p. 395 vector bars, LSQ through 7 ticks | match (2) |  |
| md-mesoscale/zou2012_reaxff_fech_figs_bars.csv | Fig. 3 (111) QM / ReaxFF | 48.269 / 39.877 | 48.268 / 39.874 | same | match (2) |  |
| md-mesoscale/zou2012_reaxff_fech_figs_bars.csv | Fig. 3 (001) QM / ReaxFF | 48.050 / 56.016 | 48.052 / 56.014 | same | match (2) | all 6 pairs agree within 0.003; bar lengths measured from the drawn base give 0.07 lower, within ±0.1 |
| md-mesoscale/zou2012_reaxff_fech_figs_bars.csv | Fig. 4a Top 11 % QM / ReaxFF | 0.198 / 0.601 eV | 0.198 / 0.601 | p. 395 | match (2) |  |
| md-mesoscale/zou2012_reaxff_fech_figs_bars.csv | Fig. 4a Hollow 100 % QM / ReaxFF | −0.399 / −0.452 | −0.399 / −0.452 | p. 395 | match (2) | all 8 pairs agree within 0.001 (from the drawn base: +0.003, within ±0.005) |
| md-mesoscale/zou2012_reaxff_fech_figs_bars.csv | Fig. 4b Top 25 % QM / ReaxFF | 0.010 / 0.769 | 0.010 / 0.769 | p. 395 | match (2) |  |
| md-mesoscale/zou2012_reaxff_fech_figs_bars.csv | Fig. 4b 3-fold 25 % QM / ReaxFF | −0.709 / −0.466 | −0.709 / −0.466 | p. 395 | match (2) | all 4 pairs agree |
| md-mesoscale/zou2012_reaxff_fech_figs_bars.csv | Fig. 5a Fe2H oct fixed | 0.960 / 1.021 | 0.960 / 1.021 | p. 396, LSQ through 8 gridlines | match (2) |  |
| md-mesoscale/zou2012_reaxff_fech_figs_bars.csv | Fig. 5a bcc[100]tetr_sub | −0.036 / −0.084 | −0.036 / −0.084 | p. 396 | match (2) |  |
| md-mesoscale/zou2012_reaxff_fech_figs_bars.csv | Fig. 5a 14th (unlabeled) | 0.291 / 0.441 | 0.291 / 0.441 | p. 396 | match (2) | all 14 pairs agree exactly; the labels fall on every other group, as the CSV says |
| thermal/materials_water.csv | 101.325 kPa, 40 C | rho 992.216, cp 4179.4, k 0.6285, mu 6.5273e-4, nu 6.5785e-7, Pr 4.341 | identical, all 6 | CoolProp 8.1.0 PropsSI (fluid Water), my script | match |  |
| thermal/materials_water.csv | 300 kPa, 60 C | 983.283, 4184.5, 0.6511, 4.6608e-4, 4.7401e-7, 2.995 | identical, all 6 | CoolProp 8.1.0 | match |  |
| thermal/materials_water.csv | 300 kPa, 15 C | 999.195, 4187.8, 0.5889, 1.1375e-3, 1.1384e-6, 8.088 | identical, all 6 | CoolProp 8.1.0 | match |  |
| thermal/materials_inconel600.csv | T 20 C, k | 14.9 W/(m K) | 14.9 | SMC-027 Table 3 (SI rows), p. 2 | match |  |
| thermal/materials_inconel600.csv | T 20 C, cp | 444 J/(kg K) | 444 | Table 3, p. 2 (also Table 2, p. 1) | match |  |
| thermal/materials_inconel600.csv | T 20 C, resistivity | 1.03 uohm m | 1.03 | Table 3, p. 2 | match | 20 C CTE (10.4, from -196 C) correctly left out |
| thermal/materials_inconel600.csv | T 22 C, E / G / nu | 214 / 80.8 / 0.324 | 214 / 80.8 / 0.324 | Table 4 SI rows, p. 2 | match |  |
| thermal/materials_inconel600.csv | T 600 C, k / cp / CTE / resistivity | 23.9 / 578 / 15.3 / 1.13 | 23.9 / 578 / 15.3 / 1.13 | Table 3, p. 2 | match |  |
| thermal/materials_inconel600.csv | T 600 C, E / G / nu | 180 / 69.2 / 0.301 | 180 / 69.2 / 0.301 | Table 4, p. 2 | match |  |
| thermal/materials_inconel600.csv | T 900 C, cp / CTE / resistivity (k blank) | 628 / 16.4 / 1.15 | 628 / 16.4 / 1.15; k "-" | Table 3, p. 2 | match |  |
| thermal/materials_inconel600.csv | T 1000 C, E / G / nu | 143 / 53.4 / 0.339 | 143 / 53.4 / 0.339 | Table 4, p. 2 | match | high-temperature row |
| thermal/materials_inconel600.csv | T 315 C, hemispherical emissivity | 0.69 | 0.69 | Table 5, p. 2 | match |  |
| thermal/materials_inconel600.csv | T 815 C, hemispherical / normal as-rolled / normal sand-blasted | 0.79 / 0.90 / 0.93 | 0.79 / 0.90 / 0.93 | Table 5, p. 2 | match |  |
| thermal/materials_inconel600.csv | T 1090 C, normal as-rolled / sand-blasted | 0.98 / 0.97 | 0.98 / 0.97 | Table 5, p. 2 | match |  |
| thermal/materials_inconel600.csv | header `source` and `location` lines | "Tables 2-5, p. 2" | Table 2 (Physical Constants) is on p. 1; Tables 3, 4, 5 are on p. 2 | in600.pdf p. 1 right column, p. 2 | location/description error | minor; no data column comes from Table 2 (only the density and melting range quoted in `conditions`) |
| thermal/parker_fkm_seal_life_fig2_28.csv | 1 h | 301.3 C (574.3 F) | 300.8 C (573.4 F) | ORD 5700 Fig. 2-28, p. 2-27 (PDF p. 39), Bezier path of the 2nd curve from the top, x calibrated on the 1, 10, 100 h gridlines, y on the 100 and 1100 F gridlines | within uncertainty | 0.5 C; the curve is steep here, and the source's 0.5, 5, 50 h gridlines sit about 0.7 pt off their exact log positions, so the calibration choice moves this point by about 0.5 C (stated +/-0.5 C, +/-1 % in time) |
| thermal/parker_fkm_seal_life_fig2_28.csv | 10 h | 235.1 C | 235.0 C | same | within uncertainty |  |
| thermal/parker_fkm_seal_life_fig2_28.csv | 100 h | 212.8 C | 212.7 C | same | within uncertainty |  |
| thermal/parker_fkm_seal_life_fig2_28.csv | 1000 h | 204.1 C (399.3 F) | 204.1 C (399.3 F) | same, curve end at x = 549.46 pt | match | curve identity checked: top curve ends at 450.8 F (232.7 C, silicone), 2nd at 399.3 F (204.1 C, FKM); label box of "Fluoroelastomer" sits on the 2nd curve; text 2.13.2 on PDF p. 37 confirmed |
| thermal/materials_al6061t6.csv | row 0 (T651 plate 0.250-2.000 in., L), Fty A / B | 248 / 262 MPa | 36 / 38 ksi = 248.2 / 262.0 MPa | MIL-HDBK-5J Table 3.6.2.0(b2), p. 3-265 (PDF p. 567) | match |  |
| thermal/materials_al6061t6.csv | row 0, Ftu A / B | 290 / 296 MPa | 42 / 43 ksi = 289.6 / 296.5 MPa | same | match |  |
| thermal/materials_al6061t6.csv | row 1 (LT), Fty A / B | 241 / 255 MPa | 35 / 37 ksi = 241.3 / 255.1 MPa | same | match |  |
| thermal/materials_al6061t6.csv | row 0, E / Ec / G / mu / density | 68.3 / 69.6 / 26.2 GPa / 0.33 / 2713 kg/m3 | 9.9 / 10.1 / 3.8 x 10^3 ksi, 0.33, 0.098 lb/in3 (= 68.3 / 69.6 / 26.2 GPa, 2713 kg/m3) | same | match |  |
| thermal/materials_al6061t6.csv | row 8 (302 F), K | 97.1 Btu/(h ft F) | 97.04 | Fig. 3.6.2.0, p. 3-273 (PDF p. 575), vector path of the K (T6) curve | within uncertainty |  |
| thermal/materials_al6061t6.csv | row 8 (302 F), C | 0.2313 Btu/(lb F) | 0.2311 | same, C curve | within uncertainty |  |
| thermal/materials_al6061t6.csv | row 8 (302 F), mean alpha 70 F to T | 13.31e-6/F | 13.307e-6/F | same, alpha curve | match |  |
| thermal/materials_al6061t6.csv | row 16 (752 F), K / C | 103.1 / 0.2540 | 102.95 / 0.2537 | same | within uncertainty | 0.15 % and 0.1 %; counted as 2 entries |
| thermal/materials_al6061t6.csv | row 19 (1000 F), K | 97.1 | 96.96 | same; the K curve's last piece (968-1000 F) is a separate path | within uncertainty | high-temperature row |
| thermal/materials_al6061t6.csv | row 19 (1000 F), C | 0.2702 | 0.2699 | same | within uncertainty | curve identity checked: C rises to 0.27 at 1000 F, K (T6) falls to 97 |
| thermal/materials_al6061t6.csv | row 8 (302 F), Fty 1/2 h | 83.0 % | 83.05 % | Fig. 3.6.2.2.1(b), p. 3-275 (PDF p. 577), uppermost of the 5 high-temperature branches | match |  |
| thermal/materials_al6061t6.csv | row 8 (302 F), Fty 10,000 h | 75.8 % | 75.90 % | same, lowest branch | within uncertainty | curve slope about 2.8 pt/pt here, so 0.1 pt of x calibration is 0.1 % |
| thermal/materials_al6061t6.csv | row 16 (752 F), Fty 1/2 h / 10,000 h | 5.4 % / 3.9 % | 5.46 % / 3.85 % | same | within uncertainty | 5.46 would print as 5.5; difference is well inside the 1.5 pt (0.5 %) line width; counted as 2 entries |
| thermal/materials_al6061t6.csv | rows 3, 8, 14 (75, 302, 572 F), E % of RT | 100.4 / 96.1 / 73.6 | 100.43 / 96.06 / 73.58 | Fig. 3.6.2.2.4, p. 3-277 (PDF p. 579) | match | counted as 3 entries |
| thermal/materials_al6061t6.csv | row 20 (NIST fit, 293.15 K), k | 154.4 W/(m K) | 154.37 | NIST cryogenic 6061-T6 fit coefficients (nist_6061.txt), evaluated by me | match |  |
| thermal/materials_al6061t6.csv | row 20, cp | 943 J/(kg K) | 943.1 | same | match |  |
| thermal/materials_al6061t6.csv | row 20, E | 70.4 GPa | 70.353 | same (polynomial a-e) | match |  |
| thermal/materials_al6061t6.csv | header `notes` | "70.3 GPa from the NIST fit at 293 K" | fit gives 70.35 GPa; row 20 prints 70.4 | same | location/description error | minor inconsistency between the note and the row |
| thermal/materials_copper_ofhc.csv | Ho1972, 573.2 K, k | 381 W/(m K) | 3.81 W/(cm K) | Ho, Powell, Liley 1972, recommended values (solid), printed p. 332 (PDF p. 55), 260 dpi render | match |  |
| thermal/materials_copper_ofhc.csv | Ho1972, 1000 K, k | 352 | 3.52 W/(cm K) | same | match | high-temperature row |
| thermal/materials_copper_ofhc.csv | JANAF_Cu, 1000 K, cp | 28.662 J/(mol K), 451.0 J/(kg K) | 28.662; 28.662 x 1000/63.546 = 451.04 | JANAF Cu(cr,l) table text | match |  |
| thermal/materials_copper_ofhc.csv | NIST_SRM736, 500 K | strain 3620 ppm, alpha 18.25e-6/K, mean 17.49 | 3620 x 10^-6, 18.25; 3620/207 = 17.49 | SRM 736 certificate p. 1 table, 250 dpi render | match |  |
| thermal/materials_copper_ofhc.csv | NIST_SRM736, 800 K | 9420 ppm, 20.51, mean 18.58 | 9420, 20.51; 9420/507 = 18.58 | same | match | high-temperature row |
| thermal/materials_copper_ofhc.csv | CDA_C10100, mean CTE 68-392 F | 17.28e-6/K | 9.6e-6/F x 1.8 = 17.28 | CDA C10100 page text | match |  |
| thermal/materials_copper_ofhc.csv | Ledbetter1974 Table 10, E / G / nu (Ledbetter-Naimon) | 122.2 +/- 0.3 / 45.2 +/- 0.1 GPa / 0.352 +/- 0.004 | 1.222 +/- 0.003 / 0.452 +/- 0.001 (10^11 N/m2) / 0.352 +/- 0.004 | Table 10, printed p. 923 (PDF p. 28), 250 dpi render | match |  |
| thermal/materials_copper_ofhc.csv | Ledbetter1974 Table 12, dlnE/dT / dlnG/dT | -3.6e-4 / -3.9e-4 per K | -3.6 / -3.9 (10^-4 K^-1), averaged single-crystal row | Table 12, p. 925 | match |  |
| thermal/materials_copper_ofhc.csv | Ledbetter1974 Fig. 9 polycrystal fit line, 400 K | 121.5 GPa | 121.7 | Fig. 9, p. 928 (PDF p. 33), 300 dpi render, my tick detection with skew correction, straight line through the clean line pixels | within uncertainty | stated +/-0.5 |
| thermal/materials_copper_ofhc.csv | Fig. 9, 1000 K | 83.0 | 83.0-83.1 | same | within uncertainty | a data marker sits on the line at 1000 K; read from the line fit |
| thermal/materials_copper_ofhc.csv | Fig. 9, 1300 K | 63.6 | 63.7 | same | within uncertainty | high-temperature row |
| thermal/materials_ss304_316.csv | Kim1975, 304L, 1000 K, k | 24.29 W/(m K) | 0.2429 W/(cm K) | ANL Kim 1975 Table 10, p. 20 | match |  |
| thermal/materials_ss304_316.csv | Kim1975, 304L, 1000 K, cp | 0.1444 cal/(g K), 604.2 J/(kg K) | 0.1444 (x 4184 = 604.2) | Table 2, p. 5 | match |  |
| thermal/materials_ss304_316.csv | Kim1975, 304L, 1000 K, density / mean CTE | 7603 kg/m3 / 18.21e-6/K | 7.603 g/cm3 / 1.821e-5 | Table 7, p. 14 | match | CTE defined from 298.15 K (eq. 20), so CTE_ref_C 25 is right |
| thermal/materials_ss304_316.csv | Kim1975, 316L, 1300 K, k / cp / density / CTE | 29.67 / 0.1510 (631.8) / 7471 / 21.56 | 0.2967 / 0.1510 / 7.471 / 2.156 | Tables 10, 2, 7 | match | high-temperature row |
| thermal/materials_ss304_316.csv | Outokumpu2013, 4301, RT: density / E / k / cp / resistivity | 7900 / 200 / 15 / 500 / 0.73 | 7.9 kg/dm3 / 200 / 15 / 500 / 0.73 | Outokumpu handbook Table 13, p. 13 | match |  |
| thermal/materials_ss304_316.csv | Outokumpu2013, 4401, 400 C: E / CTE 20-400 / k | 172 / 17.5 / 20 | 172 / 17.5 / 20 | same | match |  |
| thermal/materials_ss304_316.csv | Brinkman1984, 304 reannealed: yield / E / nu (min, mean, max) | 170, 200, 225 / 200.1, 201.1, 201.8 / 0.282, 0.286, 0.291 | same | ORNL-6005 Table 1, printed p. 3 (PDF p. 7) | match |  |
| thermal/materials_ss304_316.csv | Brinkman1984, 304 mill annealed | 202, 245, 290 / 200.0, 200.8, 201.1 / 0.284, 0.288, 0.290 | same | same | match |  |
| thermal/materials_ss304_316.csv | MILHDBK5J_AISI301, 1472 F (800 C), K | 14.74 Btu/(h ft F) | 14.76 | MIL-HDBK-5J Fig. 2.7.1.0, p. 2-224 (PDF p. 278), vector path | within uncertainty | high-temperature row |
| thermal/materials_ss304_316.csv | same row, C | 0.1503 Btu/(lb F) | 0.1504 | same | within uncertainty |  |
| thermal/materials_ss304_316.csv | same row, mean alpha 70 F to T | 10.91e-6/F | 10.91e-6/F | same (right-axis ticks coincide with the gridlines) | match |  |
| thermal/materials_ss304_316.csv | Fig. 2.7.1.1.1(a), Fty % RT at 392 / 932 / 1190 F | 67.9 / 60.8 / 54.4 | 67.94 / 60.78 / 54.44 | p. 2-225 (PDF p. 279), vector path | match | counted as 3 entries |
| thermal/materials_alumina.csv | CoorsTekAdvAlumina, AD-995, k at 20 C | 30.0 W/(m K) | 30.0 | Advanced Alumina sheet p. 2, 4th of 6 columns | match |  |
| thermal/materials_alumina.csv | CoorsTekAdvAlumina, AD-998, mean CTE 25-1000 C | 8.2e-6/K | 8.2 | same | match |  |
| thermal/materials_alumina.csv | CoorsTek02084, AD-995-I2, mean CTE RT-800 C | 8.0 | 8.0 | chart 02084 p. 1 | match |  |
| thermal/materials_alumina.csv | KyoceraMaterial, AO476O (A476), k at 20 C | 24 W/(m K) | 24 | Kyocera p. 3, 7th alumina column | match |  |
| thermal/materials_alumina.csv | KyoceraMaterial, AO479S, mean CTE 40-400 C | 7.2e-6/K | 7.2 | same, 9th column | match |  |
| thermal/materials_alumina.csv | NISTPDS_Alumina, E at 1000 C | 364 GPa | 364 | NIST PDS SCD alumina Property Table, 1000 C column | match | high-temperature row |
| thermal/materials_alumina.csv | NISTPDS_Alumina, k at 1000 C | 7.22 W/(m K) | 7.22 | same | match |  |
| thermal/materials_fused_quartz.csv | HeraeusHBQ100, HSQ 300 column, cp at 900 C | 1050 J/(kg K) | 1.05 J/(g K) | HBQ 100 sheet p. 2, right column (electrically fused, e.g. HSQ 300) | match | high-temperature row |
| thermal/materials_fused_quartz.csv | HeraeusCFQWeb, mean expansion coefficient | 0.47e-6/K | 0.47e-6 (all three fusion types) | Heraeus clear fused quartz page, Thermal properties table (fetched with curl today) | match | the page also prints "Mean specific heat (J g-1 K-1) 772", which the CSV handles as J/(kg K) |
| thermal/materials_fused_quartz.csv | MomentiveQuartzProps, cp at 20 C | 670 J/(kg K) | "670 J/kg C" | Momentive Quartz Properties page text | match |  |
| thermal/materials_fused_quartz.csv | Corning7980PI2015, E | 73 GPa | 73 GPa | Corning HPFS sheet (Edmund copy) p. 3 | match |  |
| thermal/materials_fused_quartz.csv | Corning7980PI2015, k | 1.38 W/(m K) | 1.38 | same | match |  |
| thermal/materials_fused_quartz.csv | CoorsTek02084, fused quartz, mean CTE RT-400 C | 0.70 | 0.7 (RT-400), 0.5 (RT-800), 0.4 (RT-1000) | chart 02084 p. 1 | match |  |
| thermal/materials_fused_quartz.csv | NISTSRM739, 298 K | 2.50e-6 | 2.5 (printed 2 with subscript 5) | SRM 739 certificate p. 1, 220 dpi render | match |  |
| thermal/materials_fused_quartz.csv | NISTSRM739, 960 K | 356e-6 | 356 | same | match | high-temperature row |
| thermal/materials_kodial_glass.csv | Corning7056PI, E | 62.8 GPa | 6.4 x 10^3 kg/mm2 = 62.8 GPa | 7056 sheet p. 1 | match |  |
| thermal/materials_kodial_glass.csv | Corning7056PI, mean CTE 25 C to 477 C | 5.45e-6/K | 54.5 x 10^-7 /C | same | match |  |
| thermal/materials_kodial_glass.csv | SCHOTT8250, alpha(20;300) | 5.0e-6/K | 5.0 | SCHOTT 8250 sheet p. 1, Physical Data | match |  |
| thermal/materials_kodial_glass.csv | SCHOTT8250, working point | 1055 C | 1055 | same | match | high-temperature row |
| thermal/materials_kodial_glass.csv | SCHOTT8250, k at 90 C | 1.2 W/(m K) | 1.2 | same | match |  |
| thermal/materials_kodial_glass.csv | LeskerVPZL450, window thickness | 3.5 mm | 0.140 in. / 3.5 mm | Lesker VPZL-450 page text, Specifications | match |  |
| thermal/materials_polymers.csv | ParkerORD5700, fluorocarbon, mean CTE 24-191 C | 162e-6/K | 9.0 x 10^-5 in./in./F | ORD 5700 Table 2-5, p. 2-19 (PDF p. 31) | match |  |
| thermal/materials_polymers.csv | ParkerORD5700, type 302, mean CTE | 17.3e-6/K | 9.6 x 10^-6 /F (= 17.28) | same | match |  |
| thermal/materials_polymers.csv | Victrex450G, flexural stress at 175 C | 19.0 MPa | 19.0 | Victrex 450G sheet p. 1 | match | high-temperature row |
| thermal/materials_polymers.csv | Victrex450G, CLTE flow above 143 C | 120e-6/K | 120 ppm/K | p. 2, Thermal | match |  |
| thermal/materials_polymers.csv | Victrex450G, k at 23 C | 0.29 W/(m K) | 0.29 (footnote 4 = "Average") | p. 2 | match |  |
| thermal/materials_polymers.csv | Delrin500P_ULP, tensile modulus | 3.10 GPa | 3100 MPa | Protolabs/UL print p. 2 | match |  |
| thermal/materials_polymers.csv | Delrin500P_ULP, melting temperature | 178 C | 178 C | p. 2 | match |  |
| thermal/materials_polymers.csv | Delrin500P_ULP, CLTE flow -40 to 23 C | 90e-6/K | 9.0E-5 cm/cm/C | p. 2 | match |  |

## Suggested fixes

No data value needs to change in any of the 23 datasets. Citation-text fixes:

1. `infiltration/byu_short_infiltration_diameter.csv`, the four Bowden2023 rows (time 120, 480, 720, 930 s), `location`
   column: "Methods, CICNT and control sample preparation, p. 9" -> "... p. 8"; and in the header `verified` line
   "Bowden2023 Methods p. 9" -> "p. 8". Evidence: the section heading and the sentence "For 50 nm samples, this step
   lasted for 2 min, for 150 nm it was 8 min, for 250 nm it was 12 min, and for 350 nm it was 15.5 min" are on the page
   printed 8 (PDF p. 8) of Bowden et al., Sci. Rep. 13:19398 (2023); p. 9 carries Fig. 7.
2. `md-mesoscale/wittmaack2018phd_vacnt_mesoscopic_compression_summary.csv`, the 9 rows with location "Table 5.1 p. 97"
   -> "Table 5.1 p. 98". Evidence: Table 5.1 is on PDF p. 119, printed p. 98; PDF p. 118 (printed 97) has no table.
3. `md-mesoscale/wittmaack2018phd_vacnt_compression_stress_strain.csv`, header `location`: "Table 5.1 p. 97" -> "p. 98"
   (same evidence).
4. `md-mesoscale/mesocnt_10_10_model_parameters.csv`, `location` column of four rows, `angle_mesocnt.cpp` line numbers:
   K_H "line 266" -> "line 265"; critical buckling radius "lines 268-270" -> "lines 268-269"; K_B "line 269" ->
   "line 268"; theta_B "line 270" -> "line 269". Evidence: in the run's copy (and a fresh, byte-identical copy of
   develop) `k = 63.80 * pow(r_ang, 2.93)` is line 264, `kh_one` 265, `kb_one` 268, `thetab_one` 269. Consider pinning
   the line references to a commit hash, since develop moves.
5. `thermal/materials_inconel600.csv`, header `source` and `location`: "Tables 2-5, p. 2" -> "Table 2, p. 1; Tables 3-5,
   p. 2". Evidence: SMC-027 p. 1 carries "Table 2 - Physical Constants"; p. 2 carries Tables 3, 4 and 5.
6. `thermal/materials_al6061t6.csv`, header `notes`: "70.3 GPa from the NIST fit at 293 K" -> "70.4 GPa" (70.35).
   Evidence: E = a + bT + cT^2 + dT^3 + eT^4 with the NIST page's coefficients gives 70.353 GPa at 293.15 K, and row 20
   (NIST_Cryo6061) already prints 70.4.
7. Optional: `infiltration/byu_short_infiltration_diameter.csv`, Roberts2026 row at time 0 s (as grown): it carries
   temperature 900 C and the infiltration flows (C2H4 337, H2 310 sccm) although that sample was never infiltrated;
   blanking the flows (or noting "not infiltrated") would avoid misuse. No source conflict.

## Notes on method and limits

- Fagergren Fig. 3.10: my calibration also takes the plot frame as the axis limits (-200..1600 kg/m3, 20..200 nm), the
  same principle as the original script, so the independent anchor is the thesis text (248 kg/m3 / 48 nm and
  1009 kg/m3 / 125 nm, p. 30) and Table 4.1's maximum density 1357.3 kg/m3; all three agree. I also found 85 markers.
- Song Fig. 2.10: calibrated on my own tick detection (y ticks 49..39 nm at 98.6 px per 2 nm); every marker sits within
  0.02 nm of a whole nanometer, so the CSV's rounding to whole nm and multiples of 35 um is supported.
- Snow 2020 tables are embedded images; they were read by eye from 170 dpi renders. The five blank combinations in
  Tables 3.2 and 3.3 and the two in Table 3.1 are exactly the rows the CSV omits, and the two porosity
  inconsistencies the header flags are in the source.
- Thermal: MIL-HDBK-5J and Parker curves were read from PDF vector paths with our own axis calibration; Ledbetter 1974
  Fig. 9 (scanned) from a 300 dpi render with skew correction; water rows recomputed with CoolProp 8.1.0 (identical).
- md-mesoscale: Zou 2012 figures read from the PDF drawing paths; Wittmaack 2018 curves from the embedded rasters with
  our own tick calibration; mesocnt computed values recomputed from the potential table and the stated formulas.
