# Independent re-check of batch 5 (2026-12-11)

One checker (a Run 10 helper that had not transcribed any of these numbers, working with three forks of
itself that shared the same protocol and had not transcribed them either) re-read a blind sample of values
in the 19 newest datasets, which only the thread that wrote them had checked: the six gravimetric sets and
three growth and forest-mechanics sets (group A), and the ten infiltration sets (group B). Work ran from
10:42 to 11:15 UTC. The rows were drawn with a fixed seed (`numpy.random.default_rng(20261211)`) by
`python simulation/validation-data/verification/sample_batch5.py`, which prints only the identifying
columns (source key, location, curve or series, the independent variable, sample labels) with every value
column masked; for the two compiled gravimetric sets the draw was limited to rows not already checked
(rows other than MettlerTGADSC3, and other than Bedewy2011). Each checker found the open full text,
wrote its own reading (text layer, table, or its own digitization with its own axis calibration on tick
marks or gridlines; vector figures from the PDF drawing paths) into a working table, and only then ran the
script with `--reveal` to see the CSV values and classify them.

| group | datasets | rows checked | match | within reading uncertainty | wrong value | wrong page or description | could not check |
|---|---|---|---|---|---|---|---|
| A (gravimetric, growth, forest mechanics) | 9 | 42 | 37 | 2 | 3 | 0 | 0 |
| B (infiltration) | 10 | 41 | 40 | 1 | 0 | 0 | 0 |

A row counts once even when several of its values were read. Supplementary reads (header claims and rows
next to an error) are listed in the tables but not counted.

**Fixed in this batch, after a second reading of each value:**

| Dataset | Fix |
|---|---|
| `growth/gravimetric_bedewy2011_fig6_areal_mass_kinetics.csv` and `growth/gravimetric_digitize_bedewy2011.py` | The marker rows are meant to be the center of the dense band of navy 'x' markers through the Gompertz line, but the band run counted only navy and orange pixels and stopped at the anti-aliased pixels between them, so 80 of 87 marker rows were the orange line itself (n_px 5-18 instead of the 20-30 the header stated). The script now counts every pixel that is not white, black or red as band, and the CSV was regenerated from it (script output identical to the CSV data rows after the usual pandas formatting). Sampled rows: 43.1 s 0.1215 to 0.0953 mg/cm2 (n_px 10 to 48), 383.4 s 1.972 to 1.9869 (n_px 6 to 24). 73 marker rows moved by more than 0.001 mg/cm2 (at most 0.045); the fit rows are unchanged. Header extraction, uncertainty (n_px median 35 px; band center +/-0.01 mg/cm2 in most columns and +/-0.02 where single markers sit just off the band edge, -0.05 to +0.04 mg/cm2 from the fit; 10 of 87 columns, uncertain by up to 0.045, where the threshold line, a red marker, a grid dot or the axis hides part of the band) and verified lines updated. A full-column comparison with this checker's own band reading agrees within 0.01 mg/cm2 in 75 of 87 columns |
| `growth/gravimetric_balance_noise_compiled.csv`, row "transient when N2 is replaced by the reaction feed at the same total flow" | -0.17 mg to -0.28 mg. The Fig. II-13 trace falls from 102.72 mg (230.7-230.9 min) to 102.45 mg at 231.24 min over three logged points and is back above 102.72 mg by 231.70 min; -0.17 mg was only the largest single vertex-to-vertex step (231.01 to 231.12 min), which the digitizer lists as a "jump". The note "one-sample dip" now describes the dip as read |
| `growth/gravimetric_martinezhansen2021_figII13_thermobalance_run.csv`, header notes | the same transient, -0.17 mg to -0.28 mg (with the three-point description); "102.73 mg at 231.3 min" to "102.73 mg at 229-230.9 min, before the switch dip" (the trace reads 102.46 mg at 231.3 min, inside the dip) |
| `growth/gravimetric_insitu_growth_rates_compiled.csv`, row "carbon uptake in 28.5 min of reaction" (supplementary, not sampled) | note "102.73 mg at 231.3 min" to "102.73 mg at 229-230.9 min, before the switch dip"; the value 9.3 mg is right |
| `infiltration/pyc_deposition_rate_ethylene_compiled.csv`, row 13 (Lacroix2009, aromatic hydrocarbons) note | "Li2008's C6H6 value (217) sits at the bottom of this range" to "sits just below this range" (the range is 218-230 kJ/mol); values unchanged, row counted as a match |

Follow-ups outside the checked files, for the main thread: `growth/out/gravimetric_digitized_replots.png`
plots the Bedewy markers and should be regenerated with `python gravimetric_replot.py`; `growth/gravimetric_README.md`
says the N2-to-feed switch "gave a dip of 0.1-0.2 mg (Fig. II-13, Table IV-17)", which is now 0.1-0.3 mg
(0.28 mg in Fig. II-13; 0.08-0.22 mg from Table IV-17 on a 250 mg monolith), and its "band one marker
high" for Bedewy2011 is better read as "a band 0.03-0.3 mg/cm2 tall"; references.md could note that the
Internet Archive holds no capture of the Faraji 2015 dissertation PDF (only the handle page), so the
repository copy behind the library's bot check is the only open route found. The Zheng2013 entry could add the
Internet Archive copy at the old NAOSITE address (`naosite.lb.nagasaki-u.ac.jp/dspace/bitstream/10069/33455/1/Carbon57_267.pdf`,
capture 20180720104833) as a fallback, since the new repository record returned HTTP 406. Lacroix 2009
contradicts itself on Tesner's 264-272 kJ/mol (saturated hydrocarbons on p. 20, a linear unsaturated one
on p. 112); the CSV follows p. 20, which is right for its row.

Datasets in scope not reached: none.

## Group A: gravimetric, growth and forest mechanics

Sources: Bedewy 2011 authors' copy with SI (Hart group website PDF, Internet Archive capture); Martinez
Hansen 2021 PhD thesis and Zas Terciana 2025 master's thesis (Zaguan, Universidad de Zaragoza, open PDFs);
Chen 2015 Carbon (copy of the published article on the authors' group website); Brieland-Shoultz 2014 and
Yaglioglu 2012 (publisher-layout PDFs linked from the MIT Mechanosynthesis Group publication pages, SHA-256
prefixes as in the CSV headers); Meshot 2020 accepted manuscript (OSTI). The original Bedewy digitizer run
on this checker's copy of the PDF reproduced the committed rows exactly before the fix, so the copy is the
one the dataset was made from.

| dataset | rows checked | match | within reading uncertainty | wrong value | wrong page or description | could not check |
|---|---|---|---|---|---|---|
| growth/gravimetric_bedewy2011_fig6_areal_mass_kinetics | 5 | 3 | 0 | 2 | 0 | 0 |
| growth/gravimetric_martinezhansen2021_figII13_thermobalance_run | 5 | 5 | 0 | 0 | 0 | 0 |
| growth/gravimetric_martinezhansen2021_figIV26_flow_effect | 5 | 5 | 0 | 0 | 0 | 0 |
| growth/gravimetric_zas2025_fig8_methane_femo_thermobalance | 5 | 5 | 0 | 0 | 0 | 0 |
| growth/gravimetric_balance_noise_compiled (rows other than MettlerTGADSC3) | 6 | 5 | 0 | 1 | 0 | 0 |
| growth/gravimetric_insitu_growth_rates_compiled (rows other than Bedewy2011) | 6 | 6 | 0 | 0 | 0 | 0 |
| forest-mechanics/brieland2014_ald_modulus_strength_vs_density | 4 | 2 | 2 | 0 | 0 | 0 |
| forest-mechanics/yaglioglu2012_fixed_vs_floating_catalyst | 3 | 3 | 0 | 0 | 0 | 0 |
| growth/meshot2020_fig2_serial_wafer_runs | 3 | 3 | 0 | 0 | 0 | 0 |

| dataset | row or point | CSV value | value read | where read | result | note |
|---|---|---|---|---|---|---|
| gravimetric_bedewy2011_fig6_areal_mass_kinetics | markers, t = 43.1 s (data row 19) | 0.1215 mg/cm2 (n_px 10) | 0.096 mg/cm2 (band from 605 to 651 px, 42-44 px tall, between the dashed threshold line and the axis; the orange line alone reads 0.122) | Fig. 6, PDF p. 9 = journal p. 8982; embedded 1042 x 759 px image; own calibration on the frame and dotted gridline centers (128.75 px per 100 s, 107.00 px per 0.4 mg/cm2; residuals 0.2 s, 0.001 mg/cm2) | wrong value | 0.025 mg/cm2 off against the stated +/-0.01 for the band center; the CSV band stopped at the mixed-color pixels next to the line, so the row repeats the line (fixed: 0.0953) |
| gravimetric_bedewy2011_fig6_areal_mass_kinetics | fit, t = 113.1 s (row 48) | 0.7794 | 0.778 (0.771-0.786 over the three nearest columns) | same | match | steep part, 1 px = 0.004 mg/cm2 |
| gravimetric_bedewy2011_fig6_areal_mass_kinetics | fit, t = 122.4 s (row 52) | 0.886 | 0.887 | same | match |  |
| gravimetric_bedewy2011_fig6_areal_mass_kinetics | fit, t = 378.8 s (row 162) | 1.972 | 1.971 | same | match |  |
| gravimetric_bedewy2011_fig6_areal_mass_kinetics | markers, t = 383.4 s (row 165) | 1.972 (n_px 6) | 1.984 (band 112-134 px; 1.984-1.988 over three columns) | same | wrong value | 0.012-0.016 above the CSV against +/-0.01; n_px 6 is the orange line's own height (fixed: 1.9869, n_px 24) |
| gravimetric_bedewy2011_fig6_areal_mass_kinetics | header: location, calibration, units (supplementary) | Fig. 6, p. 8982 (PDF p. 9); 107.0 px per 0.4 mg/cm2, 128.7 px per 100 s | page label 8982 on PDF p. 9; 107.00 and 128.75 | same | match | the header's "band typically 20-30 px" did not hold for the rows as written (median 10 px); after the fix the median is 35 px |
| gravimetric_martinezhansen2021_figII13_thermobalance_run | weight, t = 16.718 min (row 148) | 99.5727 mg | 99.5727 (vertex at 16.714 min) | Fig. II-13, thesis PDF p. 82 (printed p. 52); own vector extraction of the blue path (2313 vertices in four drawings), axes fitted on 7 bottom and 9 left major ticks (residuals 0.001 min, 0.004 mg) | match |  |
| gravimetric_martinezhansen2021_figII13_thermobalance_run | weight, t = 29.628 min (row 259) | 99.6743 | 99.6743 | same | match |  |
| gravimetric_martinezhansen2021_figII13_thermobalance_run | weight, t = 39.541 min (row 346) | 99.7852 | 99.7852 | same | match |  |
| gravimetric_martinezhansen2021_figII13_thermobalance_run | weight, t = 84.381 min (row 744) | 100.5337 | 100.5337 | same | match |  |
| gravimetric_martinezhansen2021_figII13_thermobalance_run | weight, t = 161.036 min (row 1418) | 100.3859 | 100.3859 | same | match |  |
| gravimetric_martinezhansen2021_figII13_thermobalance_run | header claims (supplementary) | start 99.43, reduction plateau 100.40, end 112.05 mg; stage lines 142.8, 154.8, 216.7, 231.5 min; holds at 798, 699-700, 800 C; +2.10 then -0.28 mg at 216.7 min; +0.56 mg on heating | 99.434; two levels 100.3951 and 100.4044; 112.05-112.07; dashed lines at 142.82, 154.81, 216.71, 231.47 min; red path 797.9-799.5, 698.0-700.2, 799.0-800.1 C; +2.10 then -0.28 mg; 102.18 to 102.73 mg | same | match | the -0.17 mg reaction-switch transient in the notes was wrong (see the compiled row below; fixed) |
| gravimetric_martinezhansen2021_figIV26_flow_effect | Q1 CC, t = 3.823 min (row 35); flow columns | 0.02602 g/g; 210, 47.62, 4.76 | 0.026022; 210 N mL/min (100 C2H6 + 10 H2 + 100 N2), 47.62 %, 4.76 % | Fig. IV-26, thesis PDF p. 174 (printed p. 144); own vector extraction (one path per color and panel, 291-308 vertices), axes fitted on 8 bottom and 6 + 6 left major ticks (residual 0.004 min); Table IV-8, PDF p. 173 (printed p. 143) | match | legend keys by position: black Q1, red Q3, green Q4, blue Q2 |
| gravimetric_martinezhansen2021_figIV26_flow_effect | Q1 rC, t = 8.721 min (row 378) | 0.003088 | 0.003088 | same | match |  |
| gravimetric_martinezhansen2021_figIV26_flow_effect | Q3 rC, t = 3.055 min (row 1510); flow columns | 0.005661; 450, 47.62, 4.76 | 0.005660 (vertex at 3.054 min); 450 (214.3 + 21.4 + 214.3), 47.62, 4.76 | same | match |  |
| gravimetric_martinezhansen2021_figIV26_flow_effect | Q3 rC, t = 12.602 min (row 1602) | 0.002696 | 0.002696 | same | match |  |
| gravimetric_martinezhansen2021_figIV26_flow_effect | Q4 rC, t = 11.365 min (row 2189); flow columns | 0.001754; 450, 16.67, 1.67 | 0.001754 (vertex at 11.364 min); 450 (75.0 + 7.5 + 367.5), 16.67, 1.67 | same | match | Table IV-8 prints N2 as 81.64 % for Q2 and Q4 (not a CSV column) |
| gravimetric_martinezhansen2021_figIV26_flow_effect | header notes (supplementary) | CC minima -0.00090, -0.00120, -0.00336, -0.00051 at 0.70, 0.70, 0.15, 0.94 min; maximum rC 0.0117, 0.0062, 0.0105, 0.0067; end CC 0.0885, 0.0602, 0.0977, 0.0610 | -0.00090, -0.00120, -0.00335, -0.00051 at the same times; 0.0117, 0.0062, 0.0105, 0.0067; 0.0885, 0.0602, 0.0977, 0.0610 | same | match |  |
| gravimetric_zas2025_fig8_methane_femo_thermobalance | 1M, t = 55.887 min (row 543) | 2.1983 | 2.1983 (node 387) | Fig. 8, PDF p. 20; own vector extraction (one Bezier path per curve, 1240-1242 nodes), axes fitted on the 7 major ticks of each axis (residuals 0.026 min, 0.0012); tick and curve labels read from a 200 dpi render (they are not in the text layer) | match |  |
| gravimetric_zas2025_fig8_methane_femo_thermobalance | 1M, t = 116.988 min (row 684) | 3.4248 | 3.4248 | same | match |  |
| gravimetric_zas2025_fig8_methane_femo_thermobalance | 4M, t = 42.897 min (row 1342) | 0.4086 | 0.4086 | same | match |  |
| gravimetric_zas2025_fig8_methane_femo_thermobalance | 4M, t = 133.050 min (row 1550) | 0.9498 | 0.9498 | same | match |  |
| gravimetric_zas2025_fig8_methane_femo_thermobalance | 4M, t = 145.184 min (row 1578) | 1.0096 | 1.0096 | same | match |  |
| gravimetric_zas2025_fig8_methane_femo_thermobalance | header claims (supplementary) | means over all nodes 2.346, 2.753, 3.139, 0.680; 775 C, 700 mL/min, CH4/H2/N2 200/100/400 | same means; heating at 10 C/min to 775 C in N2 at 700 mL/min, then 200 mL/min CH4, 100 H2, 400 N2 for 180 min | Fig. 8; procedure PDF p. 14 | match |  |
| gravimetric_balance_noise_compiled | row 1: reference mass for calibration at the total reaction flow; gas | 100.0 mg; N2 at the reaction flow | "la pesa, normalmente de 100 mg"; calibration with N2 at the total flow used in reaction | thesis PDF pp. 81-82 (printed pp. 51-52) | match |  |
| gravimetric_balance_noise_compiled | row 4: drift in the reduction hold (165-212 min); conditions | 0.22 ug/min; 700 C, 200, 50 % H2/N2 | 0.222 ug/min by a linear fit to 407 vertices (10.4 ug over the window; two quantization levels); reduction at 700 C, 200 N mL/min, 50 % H2 / 50 % N2 | Fig. II-13, PDF p. 82 (own path, as above); Table II-2, PDF p. 83 (printed p. 53) | match |  |
| gravimetric_balance_noise_compiled | row 5: peak-to-peak about a linear trend, oxidation hold (100-138 min); conditions | 15.3 ug; 800 C, 200, air 100 + N2 100 | 15.3 ug (trend 1.21 ug/min); 200 N mL/min, 50 % air | same | match |  |
| gravimetric_balance_noise_compiled | row 8: transient when N2 is replaced by the reaction feed at the same total flow | -0.17 mg ("one-sample dip") | -0.28 mg over three logged points (102.72 mg at 230.7-230.9 min to 102.45 mg at 231.24 min, back above 102.72 mg by 231.70 min) | Fig. II-13, PDF p. 82 (own path) | wrong value | -0.17 mg is the largest single step (231.01 to 231.12 min); the dip itself is 0.28 mg deep (fixed) |
| gravimetric_balance_noise_compiled | row 17: CC min at 750 C | -0.000857 g/g | CC min x 10^4 = -8.57 | Table IV-17, PDF p. 215 (printed p. 185) | match |  |
| gravimetric_balance_noise_compiled | row 20: CC min at 900 C | -0.000333 g/g | CC min x 10^4 = -3.33 | same | match |  |
| gravimetric_balance_noise_compiled | rows "apparent weight step" (1.77 mg) and "heating 700 to 800 C" (0.56 mg) (supplementary) | 1.77; 0.56 mg | median 100.40 mg before, 102.18 mg in the next minute (+1.78); 102.18 to 102.73 mg (+0.55) | Fig. II-13 (own path) | match |  |
| gravimetric_insitu_growth_rates_compiled | row 6, Chen2015Carbon: maximum growth rate; conditions | 0.013 gC/(gcat s) at about 40 s; 950 C, 100 sccm (CH4/Ar 80/20), 2.0 mg, Fe:Mg:Al 0.4:3:1 | "The largest growth rate of 0.013 gC gcat-1 s-1 at around 40 s was achieved"; 950 C, CH4/Ar 80/20 mL/min, 2.0 mg, n(Fe):n(Mg):n(Al) = 0.4:3:1 | p. 294, Sect. 3.1; Sects. 2.1-2.2, p. 293; Fig. 3 caption p. 295 | match | not blind: the references.md entry, which quotes this number, was read before the source |
| gravimetric_insitu_growth_rates_compiled | row 11, ZasTerciana2025: carbon at 179 min, 1 M | 4.4 gC/gcat | 4.401 (node at 178.995 min) | Fig. 8, PDF p. 20 (as above) | match |  |
| gravimetric_insitu_growth_rates_compiled | row 26: jC0 at 700 C | 0.000229 gC/(g min) | jC0 x 10^3 = 0.229 +/- 0.023 | Table IV-29, PDF p. 243 (printed p. 213) | match | the multiplier reading is confirmed by the table's own jC0/Psid column (0.229e-3 / 0.0460 = 0.0050, printed 0.0049) |
| gravimetric_insitu_growth_rates_compiled | row 35: Psi_d at 900 C | 0.622 1/min | Psid x 10 = 6.220 +/- 0.710 | same | match |  |
| gravimetric_insitu_growth_rates_compiled | row 40: induction period at 900 C | 36 s | 0.60 min, 36 s | Table IV-17, PDF p. 215 (printed p. 185) | match |  |
| gravimetric_insitu_growth_rates_compiled | row 42: apparent activation energy of Psi_S | 67.9 kJ/mol | 67.9 (fit y = -67.9x + 7.6) | Table IV-30 and Fig. IV-94, PDF p. 245 (printed p. 215) | match | the sentence above the table calls it "Tabla IV-29" |
| gravimetric_insitu_growth_rates_compiled | row "carbon uptake in 28.5 min of reaction" (supplementary) | 9.3 mg; note "102.73 mg at 231.3 min" | 112.05 - 102.73 = 9.3 mg; the trace is at 102.73 mg over 229-230.9 min and at 102.46 mg at 231.3 min | Fig. II-13 (own path) | wrong page or description (note only) | note fixed; not counted |
| brieland2014_ald_modulus_strength_vs_density | point 3 (coated): density, modulus; strength columns | 90.7 kg/m3, 0.0319 GPa (eye); strength blank | 89.6-89.8 kg/m3, 0.0321 GPa; not in Fig. 6b | Fig. 6a, PDF p. 7 (printed p. 5734); own 400 dpi render, log axes fitted on every detected gridline (533.66 px per density decade, 159.39 px per modulus decade, max residual 0.36 px); center from a diamond-ring template, checked on the outline vertices | within reading uncertainty | density -1.0 to -1.2 % (about 2.5 px), inside the stated 1.3 %; the diamond's left half is hidden by an Al foam (Alcan) filled circle, so my center rests on the right and bottom vertices; modulus +0.6 % |
| brieland2014_ald_modulus_strength_vs_density | point 4: density, modulus; strength-panel density, strength | 163.5 kg/m3, 0.1457 GPa; 163.1 kg/m3, 1.213 MPa | 163.4 kg/m3, 0.1465-0.1469 GPa; 163.1-163.3 kg/m3, 1.202-1.204 MPa | Fig. 6a and 6b, p. 5734 (panel b: 537.03 px per density decade, 194.07 px per strength decade, max residual 0.34 px) | match | all within 1 px (modulus +0.5-0.8 %, strength -0.8 %) |
| brieland2014_ald_modulus_strength_vs_density | point 5: density, modulus; strength-panel density, strength | 429.2 kg/m3, 2.78 GPa (eye); 429.3 kg/m3, 23.7 MPa | 428.8-428.9 kg/m3, 2.76 GPa; 428.4-428.6 kg/m3, 23.63-23.67 MPa | Fig. 6a and 6b, p. 5734 | match | panel a diamond touches an Alcan filled circle at lower left; its four vertices are symmetric about my center |
| brieland2014_ald_modulus_strength_vs_density | point 6: density, modulus; strength-panel density, strength | 770.9 kg/m3, 18.64 GPa; 774.6 kg/m3, 152.5 MPa | 768.5-770.2 kg/m3, 18.63-18.86 GPa; 768.3-769.8 kg/m3, 154.8-155.1 MPa | Fig. 6a and 6b, p. 5734 | within reading uncertainty | panel a matches (under 1 px). Panel b: density +0.6 to +0.8 % and strength -1.5 to -1.7 % (about 1.5 px each), against the stated 0.7 % and 1.8 %. The fit line and point 7's diamond touch this diamond at its right and bottom, which would pull an "auto" (connected-component) center right and down, the direction of the CSV's offset; read from the clean left and top vertices it is 768.3 kg/m3 and 154.8 MPa |
| brieland2014_ald_modulus_strength_vs_density | header claims (supplementary) | Fig. 6 p. 5734; endpoints 14.5 MPa and 24.5 GPa p. 5730; E ~ rho^2.8, sigma_y ~ rho^2.9 p. 5733; Experimental Section p. 5734; panel b 0.01-1000 MPa; densities 20-2000 kg/m3; Fig. 6b = five densest points (4-8); exponents of the digitized points 2.82 (points 3-8), 2.62 (all), 2.88; abstract strength 0.8 MPa to 0.16 GPa | all confirmed: printed page numbers on PDF pages 3, 6, 7; my panel b densities 163.1, 428.4, 769.8, 944.2, 1037.8 pair with panel a points 4-8; my exponents 2.82, 2.62, 2.89; my end points 14.1 MPa and 24.2-24.5 GPa; abstract wording found on PDF p. 1 | text layer and Fig. 6 | match | units kg/m3, GPa, MPa right |
| yaglioglu2012_fixed_vs_floating_catalyst | row 0, fixed catalyst Ar anneal: all 14 values | 8; 0.36; 99.64; 25.8; 11.1; 21.7; 342; 8.54e8; 1.86 (1.3-3.26); 0.021; 0.23; 0.029 | same | Table 1, PDF p. 3 (printed p. 5030); Table 2, PDF p. 7 (printed p. 5034); text layer, confirmed on a 130 dpi render | match | |
| yaglioglu2012_fixed_vs_floating_catalyst | row 1, fixed catalyst H2 anneal: all 14 values | 15; 0.68; 99.32; 8.1; 4.3; 5.6; 74; 1.84e10; 7.44 (5.2-13.04); 0.117; 1.84; 0.123 | same | Tables 1 and 2, pp. 5030 and 5034 | match | |
| yaglioglu2012_fixed_vs_floating_catalyst | row 2, floating catalyst: all values | 200; 9.09; 90.91; 89.9; 15.1; 110; 260; 1.47e9; 138.5 (no range); 9.997; 721.65; 3.608 | same (Table 2 gives no range for the floating catalyst) | Tables 1 and 2, pp. 5030 and 5034 | match | |
| yaglioglu2012_fixed_vs_floating_catalyst | header claims (supplementary) | Vf = density / 2200; resilience = sigma_y^2 / E, twice Eq. 1 (p. 5033); Experimental Section p. 5036 (H2 during the ramp and He carrier for the H2-anneal variant; 10 um/s; 500 mN sensor, 0.5 mN resolution) | recomputed 0.364, 0.682, 9.09 %; sigma^2/E = 0.237, 1.840, 721.6 kJ/m3 (Eq. 1, sigma^2/2E, on printed p. 5033); Experimental Section wording on PDF p. 9 (printed p. 5036) | text layer | match | |
| meshot2020_fig2_serial_wafer_runs | run 1: all 11 values | 2.324, 0.906, 95.21, 2.456, 0.286, 0.02342, 1.763, 12.54, 1.87, 11.6, 14.9 | 2.324, 0.906, 95.21, 2.456, 0.286, 0.02342, 1.763, 12.54, 1.87, 11.6, 14.9 | Fig. 2c-e, accepted manuscript PDF p. 9 (numbered 7); own read of the vector paths: values at the polyline vertices, axes fitted on the major tick lines (max residual 0.014 nm, 0.04 %, 0.016 um/min, 0.1 G/D), SD = half the cap-to-cap bar; series assigned by the arrows (left-pointing red = left axis) and by which line carries the bars | match | |
| meshot2020_fig2_serial_wafer_runs | run 2: all 11 values | 2.185, 0.784, 96.41, 2.94, 0.374, 0.02184, 1.434, 18.25, 2.53, 12.7, 13.8 | 2.185, 0.784, 96.41, 2.940, 0.374, 0.02184, 1.434, 18.25, 2.53, 12.7, 13.8 | same | match | |
| meshot2020_fig2_serial_wafer_runs | run 3: all 11 values | 2.429, 0.801, 97.79, 3.247, 0.264, 0.02632, 1.447, 19.34, 2.74, 8.1, 14.2 | 2.429, 0.801, 97.79, 3.247, 0.264, 0.02632, 1.447, 19.34, 2.74, 8.1, 14.2 | same | match | |
| meshot2020_fig2_serial_wafer_runs | header claims (supplementary) | Fig. 2 PDF p. 9 (numbered 7); Sec. 2.1 PDF p. 10 (numbered 8): 2.19-2.43 nm, >= 95.2 %, 2.4 to 3.8 um/min, CV 7-12 %, 1.76e12 to 1.29e12 cm-2, G/D ~12 to 20, CV <= 0.18 | same wording on PDF p. 10; caption on p. 9 (diameter bars = SD of the distribution at the wafer center; height and G/D bars = SD across the wafer) | text layer | match | units nm, %, um/min, mg/(cm2 min), 1e12 cm-2 right |

## Group B: infiltration

Faraji 2015 (four sets): the NC State repository copy of the dissertation (handle 1840.16/10928, etd.pdf,
208 PDF pages), fetched through the lab's Pi browser route without signing in, because a plain fetch gets
the library's bot-detection page ("NC State University Libraries Bot Detection", HTTP 200) and the
Internet Archive holds no capture of the PDF (Wayback 404). Printed page = PDF page - 15 throughout. Tables
and text from the text layer; charts from the PDF's vector paths (Figs. 4.3, 6.3, 6.4A) and from the
masked marker images (Figs. 5.3, 5.5), with the checker's own least-squares tick calibration. Caveat: for
the charts the checker used the same vector source the dataset script used, so the independent anchors are
the text values (2.4 kPa, loss coefficients 0.47 and 0.54, about 1150 and 626 kJ/m3, about 40, 18 and 33
nm, 0.002, 0.004 and 0.007 g/cm3), which all agree.

The other six sets. Li 2008, Li 2007 and Norinaga 2006: the authors' copies from the KIT Deutschmann group
website, read from Internet Archive captures of 2016-08-09; Lik 2013: the Scientific Reports PDF and the
PMC XML (NCBI efetch, PMC3733056); Zheng 2013: the accepted manuscript from the old NAOSITE repository
address, read from an Internet Archive capture (the new repository record, nagasaki-u.repo.nii.ac.jp,
returned HTTP 406 "Not Acceptable" to the runner; this copy has a cover page, so manuscript page n is
PDF page n + 1); Lacroix 2009: the HAL thesis PDF, read from an Internet Archive capture of 2024-07-12.
Vector figures were read from the drawing paths with the checker's own tick calibration; the Zheng raster
figures were calibrated on their tick marks (not the frame), with circle centers from the enclosed white
interiors; the Norinaga 2006 rates were recomputed from Tables 1 and 2 and A/V before the row's formula was
read.

| dataset | rows checked | match | within reading uncertainty | wrong value | wrong page or description | could not check |
|---|---|---|---|---|---|---|
| infiltration/faraji2015phd_cnt_diameter_density_vs_cvi_time | 4 | 4 | 0 | 0 | 0 | 0 |
| infiltration/faraji2015phd_cyclic_cvi_density_diameter | 4 | 4 | 0 | 0 | 0 | 0 |
| infiltration/faraji2015phd_foam_properties | 5 | 5 | 0 | 0 | 0 | 0 |
| infiltration/faraji2015phd_compression_cycles | 4 | 4 | 0 | 0 | 0 | 0 |
| infiltration/li2008_methane_cvi_felt_density_profiles (90 h rows only) | 4 | 4 | 0 | 0 | 0 | 0 |
| infiltration/lik2013_methane_cvd_on_mwcnt_sheets | 3 | 3 | 0 | 0 | 0 | 0 |
| infiltration/zheng2013_propane_pyc_on_cnt_vs_temperature | 4 | 3 | 1 | 0 | 0 | 0 |
| infiltration/li2007_methane_h2_cvi_felt_density_profiles | 4 | 4 | 0 | 0 | 0 | 0 |
| infiltration/li2008_methane_cvi_felt_density_vs_time | 4 | 4 | 0 | 0 | 0 | 0 |
| infiltration/pyc_deposition_rate_ethylene_compiled | 5 | 5 | 0 | 0 | 0 | 0 |

| dataset | row or point | CSV value | value read | where read | result | note |
|---|---|---|---|---|---|---|
| faraji2015phd_cnt_diameter_density_vs_cvi_time | row 0, ch4 single sheet, 0 min: diameter, SD, density | 29.0, 8.0 nm; 2.0 mg/cm3 | 29 +/- 8 nm; "0.002 g/cm3" = 2.0 mg/cm3 | Table 4.1, printed p. 75 (PDF p. 90); text printed p. 70 (PDF p. 85) | match | unit conversion right |
| faraji2015phd_cnt_diameter_density_vs_cvi_time | row 1, ch4 single sheet, 10 min | 35.0, 7.0 nm; density blank | 35 +/- 7 nm; no density in the table | Table 4.1, printed p. 75 (PDF p. 90) | match |  |
| faraji2015phd_cnt_diameter_density_vs_cvi_time | row 4, ch4 single sheet, 40 min | 50.0, 12.0 nm; density blank | 50 +/- 12 nm | Table 4.1, printed p. 75 (PDF p. 90) | match |  |
| faraji2015phd_cnt_diameter_density_vs_cvi_time | row 15, ch7 stacked foam, 0 min | 40.0 nm; SD and density blank | "average diameter of 40 nm" (primary arrays), no SD, no density for the uninfiltrated foam | text, printed p. 146 (PDF p. 161) | match | the 5 mg/cm3 on p. 147 (PDF p. 162) is the 60 min foam, correctly not used here |
| faraji2015phd_cyclic_cvi_density_diameter | row 2, cyclic, density, 3 cycles | 4.459 mg/cm3 | 4.45-4.48 (opaque-part center 4.451-4.459; image placement center 4.471-4.479) | Fig. 5.3, printed p. 103 (PDF p. 118); Cyclic G = blue triangle marker images by the legend; y on the plot frame and by least squares on the 8 major ticks (residual 0.0075 mg/cm3) | match | stated +/-0.02 mg/cm3 |
| faraji2015phd_cyclic_cvi_density_diameter | row 3, cyclic, density, 4 cycles | 5.3 mg/cm3 | 5.29-5.32 (opaque 5.292-5.300; image center 5.312-5.320) | same | match |  |
| faraji2015phd_cyclic_cvi_density_diameter | row 10, cyclic, diameter, 3 cycles | 91.8 nm | 91.7-92.2 (opaque 91.69-91.76; image center 92.09-92.16) | Fig. 5.5, printed p. 108 (PDF p. 123); blue triangles (16 x 16 black shadow images skipped); y on the frame and by least squares on 9 ticks (residual 0.34 nm) | match | stated +/-0.4 nm |
| faraji2015phd_cyclic_cvi_density_diameter | row 11, cyclic, diameter, 4 cycles | 105.9 nm | 105.9-106.3 (opaque 105.86-105.93; image center 106.25-106.33) | same | match | text p. 108: coating about 33 nm after 4 cycles with pristine about 40 nm; (105.9 - 40)/2 = 33.0 |
| faraji2015phd_foam_properties | row 8, 60-C axial, thermal conductivity; density | 0.107 W/(m K); 3.8 mg/cm3 | "0.107 ... Wm-1K-1" (longitudinal 60-C); 3.8 mg/cm3 | text printed p. 131 (PDF p. 146); density printed p. 121 (PDF p. 136) | match | 710 J/(kg K) also on p. 131 |
| faraji2015phd_foam_properties | row 16, 60-C transverse, cycle 1, absorbed energy | 81.7 kJ/m3 | 81.7 | Fig. 6.4A, printed p. 130 (PDF p. 145); 60-C Transverse = red squares by the legend; y by least squares on 8 ticks 0-1400 (residual 0.005 kJ/m3); marker bbox centers | match | 100x the area under the Fig. 6.3D first-cycle loading curve (0.816 kJ/m3), as the header says |
| faraji2015phd_foam_properties | row 17, 60-C transverse, cycle 10 | 70.1 kJ/m3 | 70.1 | same | match |  |
| faraji2015phd_foam_properties | row 19, 60-C transverse, cycle 100 | 64.0 kJ/m3 | 64.0 | same | match |  |
| faraji2015phd_foam_properties | row 40, ch4 thick sheet 80-C: electrical conductivity; density | 2.98 S/cm; 7.621 mg/cm3 | 2.98 S/cm; 7.621 (series line vertex) or 7.626 (diamond marker center) mg/cm3 | Table 4.3, printed p. 87 (PDF p. 102); Fig. 4.3, printed p. 77 (PDF p. 92), "Before Heat treatment" blue diamonds, y in g/cm3 by least squares on 10 ticks | match | text p. 75: 0.007 g/cm3 after 80 min |
| faraji2015phd_compression_cycles | row 6, 60-C transverse, cycle 50: s80, peak stress, peak strain, absorbed, dissipated, loss coefficient, Fig. 6.4A, density | 2.034, 6.48 kPa, 90.0 %, 0.656, 0.168, 0.256, 65.4, 3.8 | 2.034, 6.484 (max 6.486) kPa at 90.01 %, 0.656, 0.168, 0.256, 65.4, 3.8 | Fig. 6.3D, printed p. 129 (PDF p. 144): right column under "Transverse Compression", 50th cycle by legend color; axes by least squares on the ticks (residuals <= 0.02 kPa, 0.02 %); trapezoid energies (kPa x strain fraction); Fig. 6.4A p. 130; density p. 121 | match |  |
| faraji2015phd_compression_cycles | row 8, 120-C longitudinal, cycle 1 | 23.33, 72.85, 90.0, 11.491, 6.259, 0.545, 1148.6, 9.2 | 23.33, 72.85 (max 72.94) kPa at 90.02 %, 11.491, 6.259, 0.545, 1148.6, 9.2 | Fig. 6.3E (left column, "Longitudinal Compression"), same method | match | text p. 127: loss coefficient 0.54, "about 1150 kJ/m3", 626 kJ/m3 dissipated (100x the curve's 6.26) |
| faraji2015phd_compression_cycles | row 12, 120-C transverse, cycle 1 | 10.201, 38.75, 90.0, 3.56, 1.028, 0.289, 356.8, 9.2 | 10.201, 38.75 (max 38.79) kPa at 89.98 %, 3.560, 1.028, 0.289, 356.8, 9.2 | Fig. 6.3F, same method | match | s80 is 4.3x the 60-C transverse first-cycle 2.36 kPa (text: 2.4 kPa and "more than a 3-fold increase", p. 126) |
| faraji2015phd_compression_cycles | row 15, 120-C transverse, cycle 100 | 8.261, 35.4, 90.0, 2.895, 0.696, 0.24, 291.3, 9.2 | 8.261, 35.40 (max 35.52) kPa at 89.98 %, 2.895, 0.696, 0.240, 291.3, 9.2 | Fig. 6.3F, same method | match |  |
| faraji2015phd (all four sets) | header locations and units (supplementary) | as stated (printed page = PDF page - 15) | confirmed: Table 4.1 p. 75/PDF 90; Fig. 4.3 p. 77/92; p. 73/88 (100 TEM measurements, scale bar, 0.1 mg balance); p. 76/91 quote; Fig. 5.3 p. 103/118; Fig. 5.5 p. 108/123; p. 100/115; Fig. 6.3 p. 129/144; Fig. 6.4A p. 130/145; text pp. 126-127/141-142; p. 131/146; Fig. 6.5 p. 133/148; methods p. 119/134; Table 7.1 p. 150/165; sec. 3.1.3 p. 59/74; units kPa, %, kJ/m3, mg/cm3, nm, S/cm, W/(m K) | text layer of the dissertation | match | Fig. 6.5 bars and the p. 133 values were not re-read (no sampled row) |
| li2008_methane_cvi_felt_density_profiles | row 14: 90 h, layer 1, depth 4.9 mm | 1.776 g/cm3 | 1.776 at 4.88 mm (square) | Li 2008 Fig. 7, lower left (90 h experimental) panel, p. 1102; own PyMuPDF vector extraction, x on ticks -20..20 mm (171.47-292.78 pt), y on the frame bottom (1.72) and ticks 1.76, 1.80, 1.84 | match | legend: square = 1st, circle = 2nd, triangle = 3rd, diamond = 4th layer |
| li2008_methane_cvi_felt_density_profiles | row 17: 90 h, layer 2, depth -5.1 mm | 1.778 | 1.778 at -5.07 mm (circle) | same | match |  |
| li2008_methane_cvi_felt_density_profiles | row 22: 90 h, layer 3, depth 5.0 mm | 1.77 | 1.770 at 4.96 mm (triangle, bbox center; centroid also 1.770) | same | match |  |
| li2008_methane_cvi_felt_density_profiles | row 26: 90 h, layer 4, depth 5.0 mm | 1.736 | 1.736 at 4.96 mm (diamond) | same | match | the header claims also hold: the 90 h pieces span 1.736-1.804; the 30 h panel's paths have 4 squares, 4 triangles and 4 diamonds and no circles (12 points); CVI conditions (1368 K, 22.5 kPa, 0.45 m/s) are in Sec. 2.1.3 on p. 1099 |
| lik2013_methane_cvd_on_mwcnt_sheets | row 0: 0 min | 15, 20, 17.5 nm | "MWCNTs with diameters of 15–20 nm (inset of Fig. 2a)"; midpoint 17.5 | Sci. Rep. PDF p. 1 (PMC3733056 XML text identical) | match |  |
| lik2013_methane_cvd_on_mwcnt_sheets | row 1: 10 min | 20, 30, 25.0 | "~20–30 nm ... after 10" | PDF p. 2, right column | match |  |
| lik2013_methane_cvd_on_mwcnt_sheets | row 2: 30 min | 60, 80, 70.0 | "~60–80 nm" after 30 min | PDF p. 2, right column | match | "exceeding 1100°C" is on p. 2 (left column); Methods on p. 4 (1150 C, CH4 10 sccm for MWCNTs, Ar 150 sccm, 150 Torr, 1-120 min) |
| zheng2013_propane_pyc_on_cnt_vs_temperature | row 3: 20 ml/min H2, 941.9 C | 36.8 nm | 940.9 C, 36.93 nm | Zheng 2013 accepted manuscript Fig. 3, manuscript p. 9 (PDF p. 10 of the copy that carries a cover page), embedded 591 x 527 image; own calibration on the inward tick marks (x 800-1000 C, residual <= 0.25 C; y 20-40 nm, <= 0.06 nm); circle center = centroid of the enclosed white interior | within reading uncertainty | diameter -0.13 nm (stated +/-0.25 nm plus centering); x +1.0 C (stated +/-1.5 C). The CSV's frame-based calibration sits about 0.5-1 C to the right of the tick marks |
| zheng2013_propane_pyc_on_cnt_vs_temperature | row 7: no H2, 841.0 C | 16.72 | 840.4 C, 16.78 nm | Fig. 7, manuscript p. 13 (PDF p. 14), 675 x 598 image; ticks x 800-920 C (residual <= 0.07 C), y 16-26 nm (<= 0.006 nm) | match |  |
| zheng2013_propane_pyc_on_cnt_vs_temperature | row 8: no H2, 870.6 C | 17.77 | 870.0 C, 17.83 nm | same | match |  |
| zheng2013_propane_pyc_on_cnt_vs_temperature | row 10: no H2, 920.2 C | 23.1 | 919.7 C, 23.14 nm | same | match | Sec. 2.2 conditions (20 kPa; C3H8 20, Ar 50, H2 20/10/0 ml/min; 10 min; 12 mm i.d.; 10 mg) are on manuscript p. 6; "no pyrolytic carbon" at 800 C on p. 8; about 3 nm at 900 C on p. 8 and about 10 nm at 940 C on p. 9 |
| li2007_methane_h2_cvi_felt_density_profiles | row 1: exp, 0 kPa H2, 15 mm | 1.879 g/cm3 | no separate visible marker; the open-diamond stroke path holds a second, identical outline exactly on the filled (Sim) diamond at 15 mm, which reads 1.879 | Li 2007 Fig. 7, p. 4980; own vector extraction, x ticks 0/10/20 mm (66.71/171.98/277.25 pt), y ticks 1.3/1.6/1.9 (706.19/618.42/530.66 pt) | match | the value is an inference from the drawing paths, as the header says; I reached the same reading independently |
| li2007_methane_h2_cvi_felt_density_profiles | row 2: exp, 4 kPa, 5 mm | 1.849 | 1.849 (open triangle, bbox center; centroid 1.846) | same | match |  |
| li2007_methane_h2_cvi_felt_density_profiles | row 6: sim, 0 kPa, 5 mm | 1.861 | 1.861 (filled diamond) | same | match |  |
| li2007_methane_h2_cvi_felt_density_profiles | row 10: sim, 10 kPa, 4.97 mm | 1.742 | 1.742 at 4.973 mm (filled circle) | same | match | conditions are on p. 4979 (Sec. 3): 1368 K, 120 h, Vf 7.1 %, residence time 0.1 s, Zhang and Huettinger 2002 (Carbon 40, 2529-2545); the overprediction at 10 kPa is on p. 4980 |
| li2008_methane_cvi_felt_density_vs_time | row 0: Vf 0.071, -0.1 h | 0.129 | 0.129 at -0.12 h (red open circle) | Li 2008 Fig. 4, p. 1100; own vector extraction, x ticks 0-120 h (residual <= 0.006 h), y ticks 0-2.0 (linear residual <= 0.0024) | match |  |
| li2008_methane_cvi_felt_density_vs_time | row 6: Vf 0.071, 119.9 h | 1.809 | 1.809 | same | match |  |
| li2008_methane_cvi_felt_density_vs_time | row 10: Vf 0.142, 59.9 h | 1.629 | 1.629 (blue open square; 1.628 piecewise) | same | match |  |
| li2008_methane_cvi_felt_density_vs_time | row 12: Vf 0.142, 119.9 h | 1.815 | 1.815 | same | match | 7 red and 6 blue data markers plus 2 legend markers; the 30 h and 90 h red points (0.907 and 1.784) agree with the profiles header |
| pyc_deposition_rate_ethylene_compiled | row 13: Lacroix2009, aromatic hydrocarbons (Tesner 1984) | Ea 218-230 kJ/mol, order 1 | "218-230 kJ.mol-1 pour les hydrocarbures aromatiques"; reactions "d'ordre 1 (avec inhibition par l'hydrogène)"; benzene, naphthalene, anthracene | Lacroix 2009 thesis, printed p. 20 (PDF index 21) | match | the note says Li2008's C6H6 EA (217) "sits at the bottom of this range", but it is 1 kJ/mol below the bottom (218); "just below" is exact (note fixed) |
| pyc_deposition_rate_ethylene_compiled | row 16: Norinaga2006, 2 kPa, tau 0.75 s | tau_eff 0.71; Y 2.2 %C; R_C 3.759e-06; 0.163 g m-2 h-1; k 9.167e-06 m/s | tau_eff 0.71 (Table 1); Y 2.2 (Table 2); recomputed R_C = Y x 2p/(R T tau A/V) = 3.759e-06, 0.1625 g m-2 h-1, k = R_C/(2p/RT) = 9.167e-06 | Norinaga 2006 Table 1 p. 1794, Table 2 p. 1795, A/V 3.2 /mm and tau = V_R/v_u on p. 1791 | match | my method matches the row's extraction formula |
| pyc_deposition_rate_ethylene_compiled | row 24: 8 kPa, tau 0.75 s | tau_eff 0.71; Y 1.3; 8.885e-06; 0.384; 5.417e-06 | 0.71; 1.3; 8.885e-06; 0.3842; 5.417e-06 | same | match |  |
| pyc_deposition_rate_ethylene_compiled | row 29: 15 kPa, tau 1.00 s | tau_eff 0.93; Y 1.4; 1.346e-05; 0.582; 4.375e-06 | 0.93; 1.4; 1.3456e-05; 0.5818; 4.375e-06 | same | match |  |
| pyc_deposition_rate_ethylene_compiled | row 30: apparent order at tau 0.25 s | 0.6 | 0.602 (least squares of ln R_C against ln p, 2/4/8/15 kPa; Y 1.6/1.1/0.9/0.7) | same | match | at 0.5, 0.75 and 1.0 s I get 0.642, 0.660 and 0.705, consistent with the header's "0.60-0.71" |
