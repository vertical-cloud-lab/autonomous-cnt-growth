# Calibration of the twin's truth against Run 10's literature datasets

Written by `python -m twin.calibration_report` from `twin/out/truth/*.csv` and the calibrated parameter files. Run 10's index lists 92 datasets (`simulation/validation-data/INDEX.csv` on `claude/simulation-wave` at f041611; copied to `twin/data/literature/run10_INDEX.csv`, and the 34 files the truth reads are copied next to it with their sha256 in `MANIFEST.json`). The Einarsson 2008 curves come from `simulation/growth-kinetics/data/`.

| Status | Datasets |
|---|---|
| fitted | 27 |
| used (prior or noise) | 4 |
| read, not fitted | 16 |
| not applicable | 45 |

## Fit quality

**Growth truth** (stage B, a joint least-squares fit of 32 constants, 3 reactor-family offsets on rate and lifetime, and a hot-wall residence nuisance): reduced chi-square 2.04 over 560 residuals. Errors are in log units (0.10 is about 10 %) except the Hermans parameter (absolute). `within 2 sigma` is the share of points within twice their assigned uncertainty.

| Dataset | Observable | n | RMSE | bias | within 2 sigma |
|---|---|---|---|---|---|
| Meshot2009_growth_vs_preheat | v0 | 25 | 0.351 | +0.054 | 80% |
| Meshot2009_growth_vs_preheat | H_term | 26 | 0.769 | +0.080 | 62% |
| Meshot2009_growth_vs_preheat | tau_eff | 22 | 0.770 | -0.220 | 95% |
| meshot2008_fig2_insitu_height [Tp 1010] | H | 10 | 0.159 | -0.098 | 100% |
| meshot2008_fig2_insitu_height [Tp 1040] | H | 10 | 0.283 | +0.130 | 90% |
| meshot2008_fig2_insitu_height [Tp 1070] | H | 10 | 0.201 | -0.020 | 100% |
| meshot2008_fig2_insitu_height [Tp 1120] | H | 10 | 0.222 | -0.134 | 100% |
| bedewy2009_fig2b_insitu_height | H | 11 | 0.066 | +0.043 | 100% |
| gravimetric_bedewy2011_fig6_areal_mass_kinetics | mass | 4 | 0.193 | -0.057 | 100% |
| li2016_fig8 | H | 24 | 0.235 | +0.021 | 88% |
| li2016_fig8 | rho | 24 | 0.356 | -0.144 | 88% |
| li2016_fig8c | v0 | 4 | 0.046 | -0.001 | 100% |
| bedewy2009_fig3_mass_density_kinetics | H | 6 | 0.175 | -0.069 | 100% |
| bedewy2009_fig3_mass_density_kinetics | mass | 6 | 0.278 | +0.106 | 83% |
| run_to_run_variation (Oliver 2013, Robofurnace) | rho | 1 | 0.666 | +0.666 | 0% |
| run_to_run_variation (Oliver 2013, Robofurnace) | H | 1 | 0.175 | +0.175 | 100% |
| plata2009_preheat_summary | H_term | 5 | 0.746 | -0.022 | 40% |
| plata2009_preheat_summary | rate_avg | 5 | 0.218 | -0.078 | 100% |
| plata2009_preheat_summary | t_c | 5 | 0.729 | +0.047 | 60% |
| byu_baseline_growth | H | 31 | 0.515 | -0.097 | 87% |
| byu_forest_density + growth_kinetics_vs_T_compiled (diameters) | d_o | 4 | 0.375 | +0.210 | 50% |
| bedewy2009_fig3 + byu_forest_density (tube number density) | N_a | 2 | 0.804 | +0.786 | 50% |
| byu_forest_density (Jensen 2012) | rho | 1 | 2.273 | +2.273 | 0% |
| bedewy2009_fig2c_hermans_vs_depth | S_depth_term | 18 | 0.084 | -0.062 | 78% |
| meshot2008_fig5_hermans_vs_height | S_height_term | 17 | 0.066 | -0.019 | 94% |
| bedewy2009_fig4_hermans_vs_depth_time | S_depth_t | 180 | 0.081 | +0.011 | 89% |
| Norinaga2008_c2h4_pyrolysis_8kPa_major | x_C2H4 | 6 | 0.190 | +0.081 | 33% |
| Norinaga2007_c2h4_pyrolysis_1173K_vs_time_pressure | x_C2H4 | 16 | 0.054 | -0.017 | 100% |
| stage A shape k (in-situ curves) | k | 32 | 0.456 | +0.037 | 72% |

**Stage A** (each in-situ curve fitted on its own with the stretched-exponential law and a collective stop):

| Dataset | Curves | R² median | R² min | shape k median |
|---|---|---|---|---|
| Nessim2009thesis_height_vs_time | 1 | 0.9852 | 0.985 | 2.50 |
| bedewy2009_fig2b_insitu_height | 1 | 0.9990 | 0.999 | 1.18 |
| einarsson2008_fig3 (growth-kinetics/data) | 25 | 0.9997 | 0.994 | 0.67 |
| hart2006_insitu_kinetics | 20 | 0.9991 | 0.697 | 0.87 |
| li2016_fig3a | 1 | 0.9928 | 0.993 | 2.50 |
| li2016_fig8 | 4 | 0.9865 | 0.966 | 2.40 |
| meshot2008_fig2_insitu_height | 4 | 0.9973 | 0.992 | 2.47 |
| meshot2020_fig6b | 2 | 0.9856 | 0.975 | 1.40 |
| plata2009_preheat_kinetics | 5 | 0.9851 | 0.878 | 2.49 |

**Property truth** (12 constants; points at their own density, alignment, diameter and strain):

| Dataset | Observable | measured | truth |
|---|---|---|---|
| brieland2014_ald_modulus_strength_vs_density | E_z | 13.9 | 19.4 |
| cebeci2014_modulus_vs_volume_fraction | E_z | 3.89 | 4.13 |
| cebeci2014_modulus_vs_volume_fraction | E_z | 103.6 | 147 |
| cebeci2014_modulus_vs_volume_fraction | E_z | 895.2 | 466 |
| forest_waviness_vs_volume_fraction | E_z | 4 | 4.13 |
| yaglioglu2012_fixed_vs_floating_catalyst | E_z | 1.86 | 1.59 |
| yaglioglu2012_fixed_vs_floating_catalyst | E_z | 7.44 | 3.58 |
| yaglioglu2012_fixed_vs_floating_catalyst | E_z | 138.5 | 140 |
| run 6 class S (forest_mechanics_compiled; pathak/poelma) | recovery | 0.048 | 0.0572 |
| run 6 class S (forest_mechanics_compiled; pathak/poelma) | loss | 0.876 | 0.812 |
| run 6 class S (forest_mechanics_compiled; pathak/poelma) | sigma_b | 0.177 | 0.2 |
| run 6 class L (forest_mechanics_compiled; pathak/poelma) | recovery | 0.401 | 0.43 |
| run 6 class L (forest_mechanics_compiled; pathak/poelma) | loss | 0.744 | 0.821 |
| run 6 class M (forest_mechanics_compiled; pathak/poelma) | recovery | 0.85 | 0.846 |
| run 6 class M (forest_mechanics_compiled; pathak/poelma) | loss | 0.601 | 0.585 |
| run 6 class M (forest_mechanics_compiled; pathak/poelma) | sigma_b | 1.39 | 0.99 |
| run 6 class D (forest_mechanics_compiled; pathak/poelma) | recovery | 0.806 | 0.81 |
| run 6 class D (forest_mechanics_compiled; pathak/poelma) | loss | 0.568 | 0.585 |
| run 6 class D (forest_mechanics_compiled; pathak/poelma) | sigma_b | 2.02 | 2.73 |
| forest_mechanics_compiled (Abadi 2012) | recovery | 0.13 | 0.298 |
| forest_mechanics_compiled (Abadi 2012) | recovery | 0.55 | 0.298 |
| forest_mechanics_compiled (Abadi 2012) | recovery | 0.46 | 0.398 |
| forest_mechanics_compiled (Abadi 2012) | recovery | 0.45 | 0.427 |

**Noise**: the run-to-run log scatter (rate 0.102, lifetime 0.128, tube density 0.210) reproduces Oliver 2013's CVs at its standard recipe: height 15.0% (target 15%), density 23.0% (target 23%).

## Known misfits

- Terminal heights in Meshot 2009 and Plata 2009 scatter about 2x around the truth (log RMSE 0.77 and 0.75); the tallest SabreTube forests (3.3 to 3.7 mm) are under-predicted up to 2x.
- Mean density falls 1.7x from 3 to 20 min in the truth, against 2.9x to 5.1x in Li 2016; the early forest (60 to 70 mg/cm³ at 3 min) is under-predicted.
- Oliver 2013's density is over-predicted 1.9x and the tube number density 2.2x (Bedewy 2009, Kane 2018); Jensen 2012's cited typical density (0.009 g/cm³, weighted low) is 9.7x below the truth at its recipe.
- Plata 2009 needs a rate offset of +2.7 in log units (its platform temperature is not given; 775 °C assumed).
- Long BYU growths are under-predicted (Kane 2018: 1300 µm at 50 min against 540 µm).
- Two constants sit at their bounds: the Langmuir saturation pressure p_sat (300) and the carbon-cliff pressure p_c (600), so the over-supply cliff is effectively off in the box.
- The fitted Fe optimum for rate is 1.24 nm, against Moulton 2010's 3 nm at BYU (the BYU rows carry little weight against the SabreTube and hot-wall series).
- Cyclic forms are assumed (run 6 calls cyclic recovery and damping unvalidated).
- The cell itself has no data yet: its absolute rate, cooling and preheat residence carry over from BYU's hot-wall furnace and the literature reactors.

## All datasets

| Folder | Dataset | Rows | Status | How it is used, or why not |
|---|---|---|---|---|
| forest-mechanics | brieland2014_ald_modulus_strength_vs_density | 8 | fitted | property fit: the as-grown modulus point |
| forest-mechanics | cebeci2014_modulus_vs_volume_fraction | 6 | fitted | property fit: modulus at 1, 10 and 20 vol. % |
| forest-mechanics | forest_mechanics_compiled | 12 | fitted | property fit: run 6's classes S, L, M and D (recovery, loss, buckling stress) and Abadi 2012's recovery |
| forest-mechanics | forest_waviness_vs_volume_fraction | 14 | fitted | property fit: modulus at 1 vol. % with its measured waviness |
| forest-mechanics | yaglioglu2012_fixed_vs_floating_catalyst | 3 | fitted | property fit: three moduli with diameters 8 to 90 nm |
| gas-chemistry | Meshot2009_growth_vs_preheat | 26 | fitted | initial rate, terminal height (lower bounds where flagged) and lifetime against substrate and preheat temperature; SabreTube offsets |
| gas-chemistry | Nessim2009thesis_height_vs_time | 6 | fitted | stage A: one curve to 45 min |
| gas-chemistry | Norinaga2007_c2h4_pyrolysis_1173K_vs_time_pressure | 95 | fitted | C2H4 left against time and pressure: the pressure order |
| gas-chemistry | Norinaga2008_c2h4_pyrolysis_8kPa_major | 43 | fitted | C2H4 left after 0.5 s against temperature: the preheat rate constant and its activation energy |
| growth | bedewy2009_fig2b_insitu_height | 217 | fitted | the self-terminated curve; also stage A |
| growth | bedewy2009_fig2c_hermans_vs_depth | 33 | fitted | Hermans profile of the self-terminated forest |
| growth | bedewy2009_fig3_mass_density_kinetics | 12 | fitted | height and areal mass against time (panel A) |
| growth | bedewy2009_fig4_hermans_vs_depth_time | 182 | fitted | Hermans maps of forests grown 2.5 to 30 min |
| growth | byu_baseline_growth | 39 | fitted | 31 BYU heights (Moulton 2010, Song 2011, Robison 2015, Kane 2018 and others), no offset: the absolute anchor |
| growth | byu_forest_density | 8 | fitted | tube diameters (Roberts 2023, Kane 2018), number density (Kane 2018) and Jensen 2012's typical density (weighted low) |
| growth | gravimetric_bedewy2011_fig6_areal_mass_kinetics | 174 | fitted | areal mass at 100 to 400 s (X-ray mapped) |
| growth | growth_kinetics_vs_T_compiled | 32 | fitted | Hart 2006's 8 nm and Bedewy 2009's 11 nm diameters; its growth activation energies (1.4, 1.5 and 2.0 eV) bracket the fitted E_v of 1.44 eV |
| growth | hart2006_insitu_kinetics | 1338 | fitted | stage A: 20 in-situ curves; their shapes set k against temperature |
| growth | li2016_fig3a | 12 | fitted | stage A: the main curve |
| growth | li2016_fig8 | 24 | fitted | height and mean density at four water levels; also stage A (4 curves) |
| growth | li2016_fig8c | 4 | fitted | initial rate against water |
| growth | meshot2008_fig2_insitu_height | 363 | fitted | four in-situ curves (10 points each) at four preheats; also stage A |
| growth | meshot2008_fig5_hermans_vs_height | 17 | fitted | Hermans profile of the 1010 °C preheat forest |
| growth | meshot2020_fig6b | 98 | fitted | stage A: 2 curves; also the seasoning effect's form (mass rate held while the height rate rose) |
| growth | plata2009_preheat_kinetics | 313 | fitted | stage A: 5 curves |
| growth | plata2009_preheat_summary | 5 | fitted | terminal thickness, average rate and growth time against preheat; Plata offsets |
| growth | run_to_run_variation | 23 | fitted | Oliver 2013's mean height and density; its 15 % height and 23 % density CVs size the run-to-run scatter (calibrate_noise) |
| forest-mechanics | forest_mechanics_anisotropy | 13 | used (prior or noise) | prior: the transverse and shear modulus fractions r_t and r_g |
| forest-mechanics | pathak2013si_figS9_micropillar_cycles | 3290 | used (prior or noise) | prior: the order of the cyclic peak decay and the later cycles' loss (assumed forms) |
| growth | gravimetric_balance_noise_compiled | 25 | used (prior or noise) | noise: balance 1 sigma 0.02 mg for the density from weighing |
| growth | meshot2020_fig2_serial_wafer_runs | 5 | used (prior or noise) | noise: the 7 to 12 % across-wafer spread sized the 5 to 6 % stripe-to-stripe scatter; the run-to-run rise informed the seasoning hidden effect |
| forest-mechanics | forest_mechanics_density_gradient | 31 | read, not fitted | a number-density proxy along a pillar; the truth's density profile comes from the live fraction instead |
| forest-mechanics | forest_mechanics_temperature | 11 | read, not fitted | properties against test temperature; the twin tests at room temperature |
| forest-mechanics | pathak2012si_figS1_viscoelastic | 42 | read, not fitted | viscoelastic response; the twin reports the quasi-static modulus |
| forest-mechanics | poelma2014_fig2b_pillar_force_displacement | 684 | read, not fitted | one pillar's force-displacement curve; class values come from forest_mechanics_compiled |
| gas-chemistry | Nessim2009thesis_height_vs_preheat | 8 | read, not fitted | a 475 °C growth zone on Ta/Cu, below the box and on another stack; the preheat response is fitted on Meshot 2009 and Plata 2009 |
| gas-chemistry | Nessim2011_effluent_vs_preheat | 65 | read, not fitted | effluent composition against preheat; same reason |
| gas-chemistry | Nessim2011_pah_vs_preheat | 33 | read, not fitted | PAHs against preheat; the tar term (a_pah, n_pah) is fitted on growth data, and these partial pressures would need a species model |
| gas-chemistry | Norinaga2006_c2h4_pyrolysis_1173K_carbon_yields | 16 | read, not fitted | carbon yields beyond C2H4 conversion; the preheat model tracks conversion only |
| gas-chemistry | Viteri2025_c2h4_pyrolysis_1atm_light_gases | 3 | read, not fitted | 3 rows at 1275 to 1475 K, above the preheater's 1273 K limit |
| growth | gravimetric_insitu_growth_rates_compiled | 49 | read, not fitted | mass rates in other reactors and gases; mass kinetics are fitted on Bedewy 2009 and 2011 |
| growth | gravimetric_martinezhansen2021_figII13_thermobalance_run | 2803 | read, not fitted | a thermobalance run in another system |
| growth | gravimetric_martinezhansen2021_figIV26_flow_effect | 2370 | read, not fitted | flow effect in a thermobalance; the truth's flow effect enters through residence and preheat |
| growth | gravimetric_zas2025_fig8_methane_femo_thermobalance | 1658 | read, not fitted | methane on FeMo, outside the C2H4 box |
| growth | meshot2020_fig6b_inset | 43 | read, not fitted | rate against time for the curves fitted from Fig. 6b |
| infiltration | fagergren2018_diameter_vs_density | 85 | read, not fitted | infiltrated column diameters; the twin does not infiltrate |
| md-mesoscale | wittmaack2018phd_vacnt_mesoscopic_compression_summary | 51 | read, not fitted | mesoscale simulations, not measurements; left out of the property fit |
| furnace | furnace_setpoint_offsets | 3 | not applicable | hot-wall furnace profiles and setpoint offsets; the cell's coupon map comes from ping J's heat-flow model |
| furnace | mti_otf1200xs_temperature_profile | 79 | not applicable | hot-wall furnace profiles and setpoint offsets; the cell's coupon map comes from ping J's heat-flow model |
| gas-chemistry | Norinaga2008_reactor_temperature_profiles | 132 | not applicable | the pyrolysis reactor's own temperature profile |
| growth | li2016_fig3b | 68 | not applicable | heat-up of a boat in a hot-wall furnace; the cell's heat-up is in the facility's cycle model |
| infiltration | byu_short_infiltration_diameter | 7 | not applicable | carbon infiltration after growth; the twin's truth does not infiltrate (twin/PORTING.md) |
| infiltration | faraji2015_acetylene_cvi_cnt_sheets | 3 | not applicable | carbon infiltration after growth; the twin's truth does not infiltrate (twin/PORTING.md) |
| infiltration | faraji2015phd_cnt_diameter_density_vs_cvi_time | 17 | not applicable | carbon infiltration after growth; the twin's truth does not infiltrate (twin/PORTING.md) |
| infiltration | faraji2015phd_compression_cycles | 16 | not applicable | carbon infiltration after growth; the twin's truth does not infiltrate (twin/PORTING.md) |
| infiltration | faraji2015phd_cyclic_cvi_density_diameter | 15 | not applicable | carbon infiltration after growth; the twin's truth does not infiltrate (twin/PORTING.md) |
| infiltration | faraji2015phd_foam_properties | 42 | not applicable | carbon infiltration after growth; the twin's truth does not infiltrate (twin/PORTING.md) |
| infiltration | fazio2012_infiltration_time_mechanics | 6 | not applicable | carbon infiltration after growth; the twin's truth does not infiltrate (twin/PORTING.md) |
| infiltration | kane2018_knudsen_diffusion_in_forest | 13 | not applicable | carbon infiltration after growth; the twin's truth does not infiltrate (twin/PORTING.md) |
| infiltration | li2007_methane_h2_cvi_felt_density_profiles | 12 | not applicable | carbon infiltration after growth; the twin's truth does not infiltrate (twin/PORTING.md) |
| infiltration | li2008_methane_cvi_felt_density_profiles | 28 | not applicable | carbon infiltration after growth; the twin's truth does not infiltrate (twin/PORTING.md) |
| infiltration | li2008_methane_cvi_felt_density_vs_time | 13 | not applicable | carbon infiltration after growth; the twin's truth does not infiltrate (twin/PORTING.md) |
| infiltration | lik2013_methane_cvd_on_mwcnt_sheets | 5 | not applicable | carbon infiltration after growth; the twin's truth does not infiltrate (twin/PORTING.md) |
| infiltration | pyc_deposition_rate_ethylene_compiled | 34 | not applicable | carbon infiltration after growth; the twin's truth does not infiltrate (twin/PORTING.md) |
| infiltration | snow2020_density_vs_beam_width | 96 | not applicable | carbon infiltration after growth; the twin's truth does not infiltrate (twin/PORTING.md) |
| infiltration | song2011_si_infiltration_depth_profile | 11 | not applicable | carbon infiltration after growth; the twin's truth does not infiltrate (twin/PORTING.md) |
| infiltration | sypherd2019_infiltration_matrix | 44 | not applicable | carbon infiltration after growth; the twin's truth does not infiltrate (twin/PORTING.md) |
| infiltration | wood2011_ar_c2h4_infiltration_mechanics | 4 | not applicable | carbon infiltration after growth; the twin's truth does not infiltrate (twin/PORTING.md) |
| infiltration | zheng2013_propane_pyc_on_cnt_vs_temperature | 12 | not applicable | carbon infiltration after growth; the twin's truth does not infiltrate (twin/PORTING.md) |
| md-mesoscale | carbon_in_iron_diffusion_reference | 13 | not applicable | ReaxFF and mesoscale-model parameters, below the truth's level of description |
| md-mesoscale | mesocnt_10_10_model_parameters | 32 | not applicable | ReaxFF and mesoscale-model parameters, below the truth's level of description |
| md-mesoscale | wittmaack2018phd_vacnt_compression_stress_strain | 271 | not applicable | ReaxFF and mesoscale-model parameters, below the truth's level of description |
| md-mesoscale | zou2012_params_vs_lammps_fe_o_c_h | 37 | not applicable | ReaxFF and mesoscale-model parameters, below the truth's level of description |
| md-mesoscale | zou2012_reaxff_fech_fig5_h_paths | 47 | not applicable | ReaxFF and mesoscale-model parameters, below the truth's level of description |
| md-mesoscale | zou2012_reaxff_fech_figs_bars | 32 | not applicable | ReaxFF and mesoscale-model parameters, below the truth's level of description |
| md-mesoscale | zou2012_reaxff_fech_scalars | 13 | not applicable | ReaxFF and mesoscale-model parameters, below the truth's level of description |
| thermal | forest_emissivity_compiled | 97 | not applicable | material and part properties for the heat-flow and design models, not a growth or property response |
| thermal | forest_thermal_conductivity_compiled | 38 | not applicable | material and part properties for the heat-flow and design models, not a growth or property response |
| thermal | graphite_cp_janaf | 16 | not applicable | material and part properties for the heat-flow and design models, not a growth or property response |
| thermal | materials_al6061t6 | 21 | not applicable | material and part properties for the heat-flow and design models, not a growth or property response |
| thermal | materials_alumina | 87 | not applicable | material and part properties for the heat-flow and design models, not a growth or property response |
| thermal | materials_copper_ofhc | 91 | not applicable | material and part properties for the heat-flow and design models, not a growth or property response |
| thermal | materials_emissivity | 62 | not applicable | material and part properties for the heat-flow and design models, not a growth or property response |
| thermal | materials_fused_quartz | 121 | not applicable | material and part properties for the heat-flow and design models, not a growth or property response |
| thermal | materials_inconel600 | 18 | not applicable | material and part properties for the heat-flow and design models, not a growth or property response |
| thermal | materials_kodial_glass | 25 | not applicable | material and part properties for the heat-flow and design models, not a growth or property response |
| thermal | materials_polymers | 34 | not applicable | material and part properties for the heat-flow and design models, not a growth or property response |
| thermal | materials_ss304_316 | 94 | not applicable | material and part properties for the heat-flow and design models, not a growth or property response |
| thermal | materials_water | 20 | not applicable | material and part properties for the heat-flow and design models, not a growth or property response |
| thermal | parker_fkm_seal_life_fig2_28 | 13 | not applicable | material and part properties for the heat-flow and design models, not a growth or property response |
| thermal | part_ratings_compiled | 88 | not applicable | material and part properties for the heat-flow and design models, not a growth or property response |
| vibration | amick2005_vibration_criteria | 12 | not applicable | floor vibration criteria for the instrument |

## Assumptions stated in the fit

- **Meshot2009_growth_vs_preheat**: water 20 ppm and residence 0.08 s assumed (the paper: under 0.1 s); rate = fig. 8d, else 8a
- **meshot2008_fig2_insitu_height [four preheats]**: same reactor and gas as Meshot 2009; water 20 ppm assumed
- **bedewy2009_fig2b_insitu_height**: water 20 ppm assumed
- **gravimetric_bedewy2011_fig6_areal_mass_kinetics**: mass from X-ray mapping (not a balance)
- **li2016_fig8**: 15 ppm is an upper bound (dry case); the density is the forest average (caption)
- **li2016_fig8c**: initial growth rate against water
- **bedewy2009_fig3_mass_density_kinetics**: water 15 ppm assumed (Li 2016's dry level in the same group's furnace)
- **run_to_run_variation (Oliver 2013, Robofurnace)**: 1 nm Fe on 10 nm Al2O3 assumed (stack not given); 10 to 15 ppm water
- **plata2009_preheat_summary**: platform temperature not stated: 775 C assumed; residence 0.10 s (130 ms transit, 30 ms to heat)
- **byu_baseline_growth**: water 10 ppm assumed; 'typical' and 'approximate' heights weighted at 0.45, measured ones at 0.25; design targets left out
- **byu_forest_density + growth_kinetics_vs_T_compiled (diameters)**: Hart 2006 (8 nm on 1 nm Fe), Roberts 2023 (7.5 nm on 2 nm), Kane 2018 (8 to 15 nm by depth on 4 nm, mean 10.5), Bedewy 2009's Eq. 4 value (11 nm on 1 nm, an assumption of theirs)
- **bedewy2009_fig3 + byu_forest_density (tube number density)**: Bedewy 2009 early number density (Eq. 4); Kane 2018's 120 per um^2
- **byu_forest_density (Jensen 2012)**: a cited typical value, not measured on this recipe (weighted at 0.7)
- **bedewy2009_fig2c_hermans_vs_depth**: self-terminated forest; depth from the top
- **meshot2008_fig5_hermans_vs_height**: the Tp = 1010 C forest (terminal 1.53 mm); distance from the substrate
- **bedewy2009_fig4_hermans_vs_depth_time**: forests grown 2.5 to 30 min, mapped after growth
