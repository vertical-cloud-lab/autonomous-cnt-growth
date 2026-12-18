# Cross-check: Run 1's material properties against Run 10's thermal tables

Made by [`cross_check_run1_properties.py`](cross_check_run1_properties.py) from Run 1's `simulation/thermal-fea/literature/properties.yaml` (`solids.summary_interpolated`, values at 300, 800 and 1200 K) and `cell/run.py` (`MAT`, `EPS_CLEAN`), and this folder's `thermal/materials_*.csv`. Ours are linear in T between our points, with no extrapolation; a lone room-temperature row stands for 300 K.

- **Same source:** 64 value pairs; 64 agree within the tolerance (1 %, or 2 % where the two sides are evaluated 7 K apart); 0 differ.
- **Different sources:** 14 pairs, listed as the spread between sources.
- **Values `run.py` uses:** 24 compared; 2 differ by more than 2 % from the source the code's comment names.

## Same source (a transcription check of both sides)

| Material | Run 1 key [source] | Ours | T (K) | Run 1 | Ours | Diff (%) | Verdict |
|---|---|---|---|---|---|---|---|
| ss304 | k_kim1975 [kim1975thermophysical] | Kim1975 304 | 300 | 12.97 | 12.97 | +0.00 | agree |
| ss304 | k_kim1975 [kim1975thermophysical] | Kim1975 304 | 800 | 21.06 | 21.06 | +0.00 | agree |
| ss304 | k_kim1975 [kim1975thermophysical] | Kim1975 304 | 1200 | 27.53 | 27.53 | +0.00 | agree |
| ss304 | cp_kim1975 [kim1975thermophysical] | Kim1975 304 | 300 | 509.9 | 510 | +0.02 | agree |
| ss304 | cp_kim1975 [kim1975thermophysical] | Kim1975 304 | 800 | 577.3 | 577.4 | +0.02 | agree |
| ss304 | cp_kim1975 [kim1975thermophysical] | Kim1975 304 | 1200 | 631.2 | 631.4 | +0.03 | agree |
| ss304 | density_kim1975 [kim1975thermophysical] | Kim1975 304 | 300 | 7894 | 7894 | +0.00 | agree |
| ss304 | density_kim1975 [kim1975thermophysical] | Kim1975 304 | 800 | 7698 | 7698 | +0.00 | agree |
| ss304 | density_kim1975 [kim1975thermophysical] | Kim1975 304 | 1200 | 7499 | 7499 | +0.00 | agree |
| ss304 | cte_mean_kim1975 [kim1975thermophysical] | Kim1975 304 (from 25 C) | 800 | 16.99 | 16.99 | +0.00 | agree |
| ss304 | cte_mean_kim1975 [kim1975thermophysical] | Kim1975 304 (from 25 C) | 1200 | 19.49 | 19.49 | +0.00 | agree |
| kodial_glass | cte_mean_schott8250 [schott8250_ds] | SCHOTT 8250 (20-300 C) | 300 | 5 | 5 | +0.00 | agree |
| kodial_glass | cte_mean_corning7056 [corning7056_pi] | Corning 7056 (0-300 C) | 300 | 5.15 | 5.15 | +0.00 | agree |
| kodial_glass | cte_mean_to_setpoint_corning7056 [corning7056_pi] | Corning 7056 (25-477 C) | 300 | 5.45 | 5.45 | +0.00 | agree |
| kodial_glass | density [schott8250_ds] | SCHOTT 8250 | 300 | 2280 | 2280 | +0.00 | agree |
| kodial_glass | youngs_modulus [schott8250_ds] | SCHOTT 8250 | 300 | 64 | 64 | +0.00 | agree |
| kodial_glass | shear_modulus [corning7056_pi] | Corning 7056 | 300 | 26.5 | 26.5 | +0.00 | agree |
| kodial_glass | poisson_ratio [schott8250_ds] | SCHOTT 8250 | 300 | 0.21 | 0.21 | +0.00 | agree |
| alumina_96 | thermal_conductivity_RT [coorstek_8510_1042] | CoorsTek AD-96 | 300 | 24.7 | 24.7 | +0.00 | agree |
| alumina_96 | youngs_modulus [coorstek_8510_1042] | CoorsTek AD-96 | 300 | 303 | 303 | +0.00 | agree |
| alumina_96 | poissons_ratio [coorstek_8510_1042] | CoorsTek AD-96 | 300 | 0.21 | 0.21 | +0.00 | agree |
| alumina_96 | density [coorstek_8510_1042] | CoorsTek AD-96 | 300 | 3.72 | 3.72 | +0.00 | agree |
| alumina_995 | thermal_conductivity [nist_srd150_alumina] | NIST (Munro 1997) | 300 | 32.69 | 32.69 | +0.01 | agree |
| alumina_995 | thermal_conductivity [nist_srd150_alumina] | NIST (Munro 1997) | 800 | 11.18 | 11.18 | -0.04 | agree |
| alumina_995 | thermal_conductivity [nist_srd150_alumina] | NIST (Munro 1997) | 1200 | 7.832 | 7.832 | -0.01 | agree |
| alumina_995 | specific_heat [nist_srd150_alumina] | NIST (Munro 1997) | 300 | 760.9 | 760.9 | -0.01 | agree |
| alumina_995 | specific_heat [nist_srd150_alumina] | NIST (Munro 1997) | 800 | 1170 | 1170 | -0.01 | agree |
| alumina_995 | specific_heat [nist_srd150_alumina] | NIST (Munro 1997) | 1200 | 1242 | 1242 | -0.01 | agree |
| alumina_995 | youngs_modulus [nist_srd150_alumina] | NIST (Munro 1997) | 300 | 415.6 | 415.6 | +0.01 | agree |
| alumina_995 | youngs_modulus [nist_srd150_alumina] | NIST (Munro 1997) | 800 | 388.6 | 388.6 | +0.00 | agree |
| alumina_995 | youngs_modulus [nist_srd150_alumina] | NIST (Munro 1997) | 1200 | 367.8 | 367.8 | +0.00 | agree |
| alumina_995 | poissons_ratio [nist_srd150_alumina] | NIST (Munro 1997) | 300 | 0.2311 | 0.2311 | -0.01 | agree |
| alumina_995 | poissons_ratio [nist_srd150_alumina] | NIST (Munro 1997) | 800 | 0.2374 | 0.2374 | -0.01 | agree |
| alumina_995 | poissons_ratio [nist_srd150_alumina] | NIST (Munro 1997) | 1200 | 0.243 | 0.243 | -0.01 | agree |
| alumina_995 | density [nist_srd150_alumina] | NIST (Munro 1997) | 300 | 3.983 | 3.983 | +0.01 | agree |
| alumina_995 | density [nist_srd150_alumina] | NIST (Munro 1997) | 800 | 3.94 | 3.94 | +0.01 | agree |
| alumina_995 | density [nist_srd150_alumina] | NIST (Munro 1997) | 1200 | 3.899 | 3.899 | -0.01 | agree |
| alumina_995 | tensile_strength [nist_srd150_alumina] | NIST (Munro 1997) | 300 | 267 | 267 | +0.00 | agree |
| alumina_995 | tensile_strength [nist_srd150_alumina] | NIST (Munro 1997) | 800 | 265.7 | 265.7 | +0.00 | agree |
| alumina_995 | tensile_strength [nist_srd150_alumina] | NIST (Munro 1997) | 1200 | 246.5 | 246.5 | +0.00 | agree |
| alumina_995 | thermal_diffusivity [nist_srd150_alumina] | NIST (Munro 1997) | 300 | 0.1098 | 0.1098 | -0.02 | agree |
| alumina_995 | thermal_diffusivity [nist_srd150_alumina] | NIST (Munro 1997) | 800 | 0.02456 | 0.02456 | -0.01 | agree |
| alumina_995 | thermal_diffusivity [nist_srd150_alumina] | NIST (Munro 1997) | 1200 | 0.01648 | 0.01648 | -0.01 | agree |
| fused_quartz | thermal_conductivity_clear [heraeus_hbq100] | Heraeus HSQ 300 | 300 | 1.391 | 1.391 | +0.02 | agree |
| fused_quartz | thermal_conductivity_clear [heraeus_hbq100] | Heraeus HSQ 300 | 800 | 2.215 | 2.215 | -0.01 | agree |
| fused_quartz | thermal_conductivity_clear [heraeus_hbq100] | Heraeus HSQ 300 | 1200 | 2.651 | 2.651 | +0.01 | agree |
| fused_quartz | specific_heat_clear [heraeus_hbq100] | Heraeus HSQ 300 | 300 | 772.7 | 772.7 | +0.00 | agree |
| fused_quartz | specific_heat_clear [heraeus_hbq100] | Heraeus HSQ 300 | 800 | 966 | 966 | +0.00 | agree |
| fused_quartz | youngs_modulus [heraeus_clear_web] | Heraeus web | 300 | 72.5 | 72.5 | +0.00 | agree |
| fused_quartz | poissons_ratio [heraeus_clear_web] | Heraeus web | 300 | 0.17 | 0.17 | +0.00 | agree |
| fused_quartz | density [heraeus_clear_web] | Heraeus web | 300 | 2.203 | 2.203 | +0.00 | agree |
| copper_pure | thermal_conductivity [ho1972thermal] | Ho1972 | 300 | 401 | 401 | +0.00 | agree |
| copper_pure | thermal_conductivity [ho1972thermal] | Ho1972 | 800 | 366 | 366 | +0.00 | agree |
| copper_pure | thermal_conductivity [ho1972thermal] | Ho1972 | 1200 | 339 | 339 | +0.00 | agree |
| copper_pure | specific_heat [nistjanaf] | JANAF Cu | 300 | 384.9 | 384.9 | +0.00 | agree |
| copper_pure | specific_heat [nistjanaf] | JANAF Cu | 800 | 432.7 | 432.7 | +0.00 | agree |
| copper_pure | specific_heat [nistjanaf] | JANAF Cu | 1200 | 480.3 | 480.3 | +0.00 | agree |
| ofhc_copper | k_cda [cda_c10100] | CDA C10100 | 300 | 391 | 391.1 | +0.03 | agree |
| ofhc_copper | cp_cda [cda_c10100] | CDA C10100 | 300 | 385 | 385.2 | +0.05 | agree |
| ofhc_copper | E_cda [cda_c10100] | CDA C10100 | 300 | 117 | 117.2 | +0.17 | agree |
| ofhc_copper | density_cda [cda_c10100] | CDA C10100 | 300 | 8940 | 8940 | +0.00 | agree |
| al6061_t6 | k_nist_cryo_300K [nist_cryo_al6061] | NIST cryogenic fit (293 K) | 300 | 155 | 154.4 | -0.39 | agree |
| al6061_t6 | cp_nist_cryo_300K [nist_cryo_al6061] | NIST cryogenic fit (293 K) | 300 | 954 | 943 | -1.15 | agree |
| al6061_t6 | E_nist_cryo_293K [nist_cryo_al6061] | NIST cryogenic fit (293 K) | 300 | 70.36 | 70.4 | +0.06 | agree |

## Different sources (the spread between sources)

| Material | Run 1 key [source] | Ours | T (K) | Run 1 | Ours | Diff (%) | Note |
|---|---|---|---|---|---|---|---|
| ss304 | k_hust1984_srm [hust1984srm] | Kim1975 304 | 300 | 14.32 | 12.97 | -9.4 | run.py uses Hust 1984 |
| ss304 | k_hust1984_srm [hust1984srm] | Kim1975 304 | 800 | 21.75 | 21.06 | -3.2 | run.py uses Hust 1984 |
| ss304 | k_hust1984_srm [hust1984srm] | Kim1975 304 | 1200 | 25.77 | 27.53 | +6.8 | run.py uses Hust 1984 |
| ss304 | k_en1993_sci2017 [sci2017designmanual] | Outokumpu 2013, 4301 | 300 | 14.94 | 15.09 | +1.0 |  |
| ss304 | E_clf2021 [clf2021ss304] | Outokumpu 2013, 4301 | 300 | 193 | 199.5 | +3.4 |  |
| alumina_995 | thermal_conductivity [nist_srd150_alumina] | CoorsTek AD-995 | 300 | 32.69 | 30 | -8.2 | maker grade against NIST's evaluated 99.5 % |
| alumina_995 | youngs_modulus [nist_srd150_alumina] | CoorsTek AD-995 | 300 | 415.6 | 370 | -11.0 |  |
| alumina_995 | density [nist_srd150_alumina] | CoorsTek AD-995 | 300 | 3.983 | 3.9 | -2.1 |  |
| fused_quartz | thermal_conductivity_clear [heraeus_hbq100] | Corning HPFS 7980 | 300 | 1.391 | 1.38 | -0.8 |  |
| ofhc_copper | E_cda [cda_c10100] | Ledbetter 1974 (polycrystal) | 300 | 117 | 127.9 | +9.3 |  |
| ofhc_copper | cte_inst_nist_cryo_300K [nist_cryo_cu] | NIST SRM 736 | 300 | 16.6 | 16.71 | +0.7 |  |
| al6061_t6 | k_protolabs [protolabs2026al6061] | MIL-HDBK-5J Fig. 3.6.2.0 | 300 | 167 | 152.6 | -8.6 | run.py uses 167 at all temperatures |
| al6061_t6 | E_protolabs [protolabs2026al6061] | MIL-HDBK-5J (design value) | 300 | 68.9 | 68.3 | -0.9 |  |
| al6061_t6 | density_protolabs [protolabs2026al6061] | MIL-HDBK-5J | 300 | 2700 | 2713 | +0.5 |  |

## Values the cell model uses (`cell/run.py`, `MAT`)

| Material | Property | Ours | T (K) | run.py | Ours | Diff (%) | Verdict |
|---|---|---|---|---|---|---|---|
| ss304 | k | Kim1975 304 | 300 | 14.32 | 12.97 | -9.4 | different source |
| ss304 | k | Kim1975 304 | 800 | 21.75 | 21.06 | -3.2 | different source |
| ss304 | k | Kim1975 304 | 1200 | 25.77 | 27.53 | +6.8 | different source |
| ss304 | cp | Kim1975 304 (run.py comment names kim1975) | 300 | 477 | 510 | +6.9 | DIFFER |
| ss304 | cp | Kim1975 304 (run.py comment names kim1975) | 800 | 575 | 577.4 | +0.4 | agree |
| ss304 | cp | Kim1975 304 (run.py comment names kim1975) | 1200 | 640 | 631.4 | -1.3 | agree |
| kodial | k | SCHOTT 8250 (90 C) | 300 | 1.2 | 1.2 | +0.0 | agree |
| al6061 | k | MIL-HDBK-5J | 300 | 167 | 152.6 | -8.6 | different source |
| al6061 | k | MIL-HDBK-5J | 800 | 167 | 169.5 | +1.5 | different source |
| al6061 | cp | MIL-HDBK-5J | 300 | 896 | 880.8 | -1.7 | different source |
| al6061 | cp | MIL-HDBK-5J | 800 | 1000 | 1126 | +12.6 | different source |
| alumina | k | NIST (Munro 1997) | 300 | 32.69 | 32.69 | +0.0 | agree |
| alumina | k | NIST (Munro 1997) | 800 | 11.18 | 11.18 | -0.0 | agree |
| alumina | k | NIST (Munro 1997) | 1200 | 7.83 | 7.832 | +0.0 | agree |
| alumina | cp | NIST (Munro 1997) | 300 | 761 | 760.9 | -0.0 | agree |
| alumina | cp | NIST (Munro 1997) | 800 | 1170 | 1170 | -0.0 | agree |
| alumina | cp | NIST (Munro 1997) | 1200 | 1242 | 1242 | -0.0 | agree |
| alumina | k | CoorsTek AD-96 (if the heater ceramic is 96 %) | 300 | 32.69 | 24.7 | -24.4 | different source |
| quartz | k | Heraeus HSQ 300 | 300 | 1.39 | 1.391 | +0.1 | agree |
| quartz | k | Heraeus HSQ 300 | 800 | 2.22 | 2.215 | -0.2 | agree |
| quartz | k | Heraeus HSQ 300 | 1200 | 2.65 | 2.651 | +0.0 | agree |
| quartz | cp | Heraeus HSQ 300 | 300 | 773 | 772.7 | -0.0 | agree |
| quartz | cp | Heraeus HSQ 300 | 800 | 966 | 966 | +0.0 | agree |
| peek | k | Victrex 450G, average (run.py comment names Victrex 450G) | 300 | 0.25 | 0.29 | +16.0 | DIFFER |

## Emissivities the cell model uses (`EPS_CLEAN`)

| Surface | run.py | Ours | Source |
|---|---|---|---|
| ss304 | 0.25 | 0.233-0.316 | Paloposki 2005, 304 (2B and lightly brushed), hemispherical total, 200-650 C |
| ss304 (after use) | 0.25 | 0.140-0.711 | Shurtz 2018, 304 measured at 25 C, from polished to well oxidized (treatments in the file) |
| alumina | 0.45 | 0.57 at 750 C (0.69 at 427 C, 0.44 at 1093 C) | Wade 1959, flame-sprayed alumina, normal total (a coating, not dense ceramic) |

## What the differences mean for Run 1

- **Stainless 304, cp at 300 K:** `run.py` uses 477 J/(kg K), and its comment names Kim 1975, which gives 510. 477 lies within the spread of the sources Run 1 lists (457 from EN 1993 and 469 from the NIST cryogenic fit, up to 510 from Kim), and only the warm-up transient depends on it. Fix the comment, or use 510.
- **PEEK, k:** `run.py` uses 0.25 W/(m K), and its comment names Victrex 450G. The current 450G datasheet in `thermal/materials_polymers.csv` gives 0.29 (average) and 0.32 (along flow), by ISO 22007-4. The 0.25 may come from another edition or test method. The connector's heat leak scales with k, so it rises 16 % with 0.29.
- **Alumina grade:** `run.py` treats the heater stem, button and element as 99.5 % alumina (NIST values, which agree exactly with ours). HeatWave's drawing says only "all-alumina construction", and the fish-spine beads are 95 %. If the heater ceramic is 94-96 % alumina, k is about 25 % lower at every temperature: 24.7 W/(m K) at 20 C for CoorsTek AD-96, and 8.33 at 800 K in Run 1's own `alumina_96` estimate. A sensitivity run with `alumina_96` would bound it.
- **Stainless 304, k:** Hust 1984 (`run.py`) and Kim 1975 differ by -9 % at 300 K and +7 % at 1200 K. This is the usual spread of 304 data and is worth one sensitivity run, because the steel carries heat from the cell to the viewport and the water coil.
- **Aluminum 6061, k:** the constant 167 W/(m K) matches MIL-HDBK-5J at about 125 C (165) and is within 9 % of it from 20 C to 540 C. The 800 K cp gap (1000 against 1126) does not matter, because the aluminum parts stay far below that.
- **Emissivity:** the clean 304 value 0.25 sits inside Paloposki 2005's 0.23-0.32 at 200-650 C (heated in air). Shurtz 2018 measured 304 at room temperature after heat treatments: 0.21-0.32 after 17 min ramps to 900-1000 C, 0.53-0.63 after 30 min to 675 C or 2 h at 950 C, 0.52 after cycles above 800 C with moderate soot, and 0.68-0.71 well oxidized. The cell's reducing gas deposits carbon rather than oxide, which `run.py`'s sooted case covers with 0.85. For alumina, `run.py` uses 0.45. The only alumina data here are for a flame-sprayed coating (Wade 1959): 0.57 at 750 C, by interpolation between 0.69 at 427 C and 0.44 at 1093 C. Dense sintered alumina can differ, so 0.45-0.6 is a reasonable sensitivity range.
