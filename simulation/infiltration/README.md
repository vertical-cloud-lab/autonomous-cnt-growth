# Carbon infiltration (CVI) of CNT forests: model I (Run 7 of the simulation wave)

**Everything here is simulation.** It is calibrated on BYU's published infiltration data, but nothing has been measured on
this instrument. Run 7 of the simulation and analysis wave on PR 42 (2026-12-11); the folder plan is in
[`../WAVE.md`](../WAVE.md). Changes this run would make outside this folder are in [`HANDOFF.md`](HANDOFF.md).

**Question.** Does pyrolytic carbon from ethylene fill a forest uniformly or skin first, under which conditions, and what
does the in-situ balance see while it happens? This is Q-S3 and model I in [`../plan.md`](../plan.md). It serves SQ-07,
SQ-34 and SQ-54 (`requirements/questions.yaml`) and REQ-312, REQ-404 and REQ-508 (`requirements/requirements.yaml`). It
also bears on question 5 for Rob in `docs/overview.md` section 8: does infiltration belong in this instrument?

## Results

All values are for a 300 µm BYU forest (8 nm tubes on a 150 nm hex-equivalent spacing, about 4 kg/m3 as grown) unless
stated otherwise. Ranges are 5 to 95 % of a 1000-sample Monte Carlo over every uncertain input
([`out/uncertainty.md`](out/uncertainty.md)).

1. **The capping precursor.** BYU's carbon-infiltrated beams fill less at higher temperature: their density plateaus near
   1250 kg/m3 at 850 C, 1180 at 900 C and 730 at 950 C (Sypherd 2019, Snow 2020). Deposition from C2H4 alone can't produce
   this. A lumped capping precursor, made from C2H4 in the furnace's hot zone, deposits fast at the outer surface and seals
   it ([`out/calibrate_byu.md`](out/calibrate_byu.md)).
   - Fit on 15 points: k_s(900 C) = 1.2e-6 m/s (log SD 0.13) and Ea = 244 +/- 21 kJ/mol for C2H4 in BYU's H2 recipe.
   - The precursor's mole fraction at the sample is 7.3e-5 at 900 C (log SD 0.19), with an apparent formation energy of
     389 +/- 33 kJ/mol. RMS 92 kg/m3.
   - The data the fit did not use: the 250 and 300 µm beams give RMS 129 and 139 kg/m3. Their density ratio to the 200 µm
     beams is 0.98 in the model and 0.99 measured.
   - **Diffusion can't stand in for the precursor.** With C2H4 as the only depositing species, the 950 C plateau needs the
     forest's diffusivity cut 300 to 3000 times ([`out/diffusivity_check.md`](out/diffusivity_check.md), check 3). The
     Thiele modulus of C2H4 across a 100 µm half-beam is about 0.01.
   - **No gas-phase species matches it at the fitted reaction probability** ([`out/precursor_chem.md`](out/precursor_chem.md),
     [`out/fig_precursor_chem.png`](out/fig_precursor_chem.png)). The check runs three mechanisms in Cantera 3.2.0, with
     BYU's furnace as an isothermal plug flow sampled at 1.0 to 3.0 s:
     - Run 3's CRECK C1-C3 HT;
     - CRECK's soot mechanism;
     - the Norinaga-Deutschmann mechanism, the one built for carbon CVD from ethylene.

     What they give:
     - The abundant products are 100 to 1000 times the fitted level at 900 C. They also rise much more slowly with
       temperature: in CRECK, acetylene 0.021 at 115 kJ/mol and aromatics 0.046 at 193 kJ/mol.
     - The radical pool sits near the fitted level (6.6e-5 in CRECK, 2.4e-4 in Norinaga-Deutschmann). But it falls with
       temperature in CRECK (-70 kJ/mol) and rises too slowly in Norinaga-Deutschmann (227 kJ/mol).
     - Phenyl alone has a similar temperature dependence (371 to 398 kJ/mol), but at 1/1800 to 1/3700 of the level.
     - The mechanisms are off by at most a factor of 3.4 against Norinaga's measured products, far less than these gaps.
   - **An abundant, slowly reacting species can make the cap too** ([`out/alt_precursor.md`](out/alt_precursor.md)).
     - Refit with the reaction probability fixed at 2.5e-5 instead of 1e-3, the beams fit almost as well (RMS 97 against
       92 kg/m3). The precursor then sits at 6.9e-4 with 403 +/- 44 kJ/mol.
     - At 5e-6 the fit fails (RMS 158). A species that slow infiltrates the beam instead of capping it.
     - The nearest real candidate is the PAH with two or more rings in the Norinaga-Deutschmann mechanism. At 1.0 to
       1.5 s they are 2.4 to 4.3 times that level, at 321 to 291 kJ/mol (1.8 to 2.4 SD below the refit).
     - An activation energy of about 100 kJ/mol in their uptake would make up the difference. Both mechanisms overstate
       the temperature dependence of Norinaga 2008's measured benzene, though (380 and 517 against 116 kJ/mol at 8 kPa),
       so the match is not settled.

     So the cap comes either from a rare, reactive species that no mechanism predicts, or from PAH that react about once
     per 40,000 collisions. Both form in the hot gas. A closure porosity that changes with temperature remains the
     alternative without a gas species.
2. **When the fill is uniform** ([`out/fig_fill_map.png`](out/fig_fill_map.png), central inputs). The figure gives the
   fill fraction at the moment the top seals, where 1 means a uniform fill.
   - Cold-wall cell, preheater off: 0.9 or more up to about 880 C for forests up to 2 mm tall, and up to 1000 C for forests
     under about 200 µm.
   - With the preheater on (1.5 s hot), the capping precursor arrives with the gas. The fill drops below 0.9 above about
     850 C, at any height.
   - A BYU-like hot-wall furnace stays at 0.9 or more only below about 760 C (2 mm forests) to 830 C (50 µm).
   - **Why height matters: the C2H4 Thiele modulus grows as the pores close** ([`out/thiele_history.md`](out/thiele_history.md),
     900 C, central inputs). In an as-grown 300 µm forest it is 0.03 to 0.04; at half the time to seal 0.25 to 0.35, and at
     90 % of it 0.6 (preheater on, hot-wall) to 1.1 (preheater off). A 2 mm forest starts at 0.13 to 0.26, is at 0.95 to
     1.6 half-way and 2.2 to 4.5 at 90 %. At 850 C the as-grown values are about 40 % lower, but the 2 mm forest still
     reaches 0.9 to 1.4 by half-way. So C2H4 alone keeps forests of a few hundred µm reaction-limited for most of the fill;
     what spoils the fill there is the capping precursor and the pores closing at the very end. (The modulus is not
     quoted at the seal itself: the closing top layer's diffusivity goes to zero, so it diverges by construction.)
   - **These limits move with the forest's tortuosity** ([`out/map_tortuosity.md`](out/map_tortuosity.md),
     [`out/fig_map_tortuosity.png`](out/fig_map_tortuosity.png)). Highest temperature (C) for a fill of 0.9 or more, at
     tortuosity 4.4 and at 0.54 (item 4):

     | scenario | 50 µm forest | 316 µm | 2 mm |
     |---|---|---|---|
     | hot-wall furnace (BYU-like) | 789 to 855 | 781 to 843 | below 750 to 777 |
     | cold-wall, preheater on | 795 to 862 | 807 to 877 | 801 to 880 |
     | cold-wall, preheater off | 998 to above 1000 | 886 to 994 | 811 to 915 |

     So until the forest's diffusivity is measured, the uniform-fill window is known to about +/-35 C with the precursor
     present (+/-40 C for 2 mm forests) and +/-50 C without it. A preheater-off mass record would pin it down (item 6).
   - **Pressure** (900 C, [`out/maps.json`](out/maps.json)):
     - Preheater off: 10 to 101 kPa changes the fill by 0.035 or less. It does stretch the time to seal, from 17 min at
       86 kPa to 131 min at 10 kPa (50 µm forest).
     - Hot-wall furnace: the model's fill falls at low pressure, from 0.80 at 86 kPa to 0.41 at 10 kPa (50 µm). That is
       only because the precursor's mole fraction is held fixed while the C2H4 rate drops with pressure.
     - A real gas-phase product forms more slowly at low pressure: Norinaga and Deutschmann 2007 measured benzene about
       5 times lower at 2 kPa than at 15 kPa. So the hot-wall pressure trend is not a prediction.
   - **Spacing** (900 C, preheater off): the fill of a 2 mm forest rises from 0.72 at 100 nm spacing to 0.92 at 200 nm.
     Forests up to 316 µm stay at 0.93 or more.
3. **The preheater experiment.** At 900 C the fill when the top seals is:
   - **0.92 (0.78 to 0.99)** with the preheater off;
   - **0.75 (0.35 to 0.93)** with it on;
   - 0.68 (0.31 to 0.86) in a BYU-like hot-wall furnace.

   The off-minus-on difference exceeds 0.05 in 85 % of samples. At 850 C the difference is smaller (median 0.06; exceeds
   0.05 in 60 % of samples).

   That difference assumes the capping precursor forms in the hot gas, at a level proportional to its time there
   (`params.x_matured`). Item 1 finds no species that behaves exactly that way, so running the preheater both ways on
   sister chips tests the hypotheses against each other rather than confirming one:
   - **A species formed in the hot gas** (the fitted lump, or slowly reacting PAH). The fill is lower with the preheater
     on. With the PAH-like calibration the central difference at 900 C is 0.26 rather than 0.16
     ([`out/alt_precursor.md`](out/alt_precursor.md)).
   - **A surface or deposit effect, or radicals made at the hot substrate itself.** No difference.
   - **The preheater's residence** ([`out/preheat_residence.md`](out/preheat_residence.md); docs/overview.md section 7a,
     item 1). If the cap forms in the hot gas, a shorter residence fills better. At 900 C (300 µm, central inputs) the
     fill is 0.97 with the preheater off, 0.86 to 0.89 at the MTI furnace's 0.71 to 0.99 s, 0.81 at 1.5 s and 0.67 at
     3 s; at 850 C, 0.93 to 0.95 at 0.71 to 0.99 s. So infiltration doesn't need REQ-302's 1 s: falling short of it
     costs growth (SQ-31), not infiltration, and the infiltration case adds no reason to lengthen the furnace.
4. **Gas transport in the forest is the largest open input.** As published, BYU's two measurements disagree by a factor
   of 5 to 50 ([`out/diffusivity_check.md`](out/diffusivity_check.md)).
   - Kane 2018 fitted the TMA diffusivity in a 1.3 mm BYU forest at 0.3 cm2/s (+/-75 %). The model gives 1.32 cm2/s for
     that forest, which implies a tortuosity of **4.4 (2.5 to 18)**.
   - Song 2011's Si depth profile in a 400 µm forest needs **0.08 to 0.9** across the stated 100 to 150 nm spacing.
   - Kane's fit, though, assumed 600 active sites per µm2 of tube, 17 times fewer than the nucleation density Kane counted
     on STEM images (Run 10 found this; the thesis does not explain it). The fitted diffusivity scales with that
     assumption. With the counted density the same data give 5.0 cm2/s and a tortuosity of **0.26 (0.15 to 1.1)**, in
     line with Song. That is below the straight parallel-tube limit (0.54), so the active-site density probably lies
     between the two. Either way, BYU's data lean toward a tortuosity at or below 1. The Monte Carlo keeps 0.54 to 4.4
     until the instrument measures the forest's diffusivity (item 6).
   - Stano 2014's alumina ALD into 1.5 mm arrays of 43 nm tubes ([`out/stano_check.md`](out/stano_check.md)) agrees with
     the model's Knudsen transport in kind and in order of magnitude but cannot pin the tortuosity. From one face the
     nominal 0.2 s TMA dose reaches 8 to 124 µm of the 1.5 mm, so the deposit is top-heavy, and two-sided with both
     faces open, as Stano found. Coating the freed array uniformly by diffusion alone would need at least 36 times the
     largest nominal dose, so the uniform coat Stano got with the array turned parallel to the flow points to gas
     flowing through it. The TMA partial pressure and a depth profile in numbers are not reported.
   - The Monte Carlo now samples 0.54 (Ofori and Sotirchos's straight parallel fibers) to 4.4, log-uniform. Tortuosity is
     the input that matters most to the fill (rank correlation -0.69 with the preheater off).
   - At the central inputs, 900 C, the fill when the top seals is:

     | tortuosity | preheater off | preheater on |
     |---|---|---|
     | 0.54 | 0.98 | 0.86 |
     | 1 | 0.97 | 0.81 |
     | 4.4 | 0.88 | 0.62 |

5. **The C2H4 rate is lower than the classical kinetics, but the predictions don't depend on that**
   ([`out/kinetics_check.md`](out/kinetics_check.md), [`out/fig_kinetics_check.png`](out/fig_kinetics_check.png)).
   - The beam fit at 900 C is below every other source:

     | source | how many times the fit |
     |---|---|
     | Li 2008, with Li's hydrogen inhibition | 4.1 |
     | Norinaga 2006, carried to 44.8 kPa C2H4 | 1.3 to 2.9 |
     | BYU's radial coating rates (Bowden 2023, 11 nm/min; Roberts 2026, 15 to 25 nm/min) | 2.5 to 5.6 |

   - The furnace offset doesn't explain the gap. Hart 2006 measured a sample 35 C hotter than the controller, which would
     widen it.
   - Three explanations remain open: bundling (less exposed area than the model's isolated tubes), an over-estimated tube
     count, or gas conversion before the sample.
   - The beams fix only the product k_s S_v, and the predicted fill and mass depend only on that product. The Monte Carlo
     samples k_s up to four times the fit.
6. **What the balance sees** ([`out/signals.json`](out/signals.json), [`out/fig_mass_rate.png`](out/fig_mass_rate.png),
   [`out/balance_inference.md`](out/balance_inference.md)).
   - On a 1 cm2 chip, infiltration adds about 50 mg to a 300 µm forest and 155 mg to a 1 mm one. At 900 C the rate
     starts at about 450 to 900 µg/min.
   - The rate rises about eightfold as the coatings add surface, to about 3.7 mg/min.
   - When the top seals it falls about 100 times, because the precursor keeps a film growing on the sealed top. With the
     preheater off, where almost no precursor arrives, it falls about 1400 times.
   - A two-segment fit finds the seal about 3 min before the model's seal criterion, with no scatter from REQ-404's
     noise.
   - **How fast the balance resolves the fill** (1 cm2 chip, 900 C, preheater off, REQ-404's 10 µg per 10 s):
     - the starting rate (about 440 µg/min at the central inputs) is resolved to 10 % in a 30 s window, 3 % in 1 min
       and 1 % in 2 min;
     - the top seals 14 min (7 to 26) into the run at 900 C and 36 min (16 to 68) at 850 C (300 µm forest), so a median
       900 C run gives 14 one-minute rate points (28 at 30 s) before the seal;
     - noise adds 0.0002 to the fill fraction read from the mass at the seal.
   - A Cramer-Rao analysis of the mass record is local and assumes the model's form is right. Under that assumption:
     - With the preheater off, REQ-404's 10 µg (per 10 s average) pins the tortuosity to 1 % from one 300 µm forest. A
       balance ten times noisier still gives 11 %.
     - With the preheater on, the precursor level and the pore-closure inputs trade off on one forest (factor of 4 on
       the precursor). Two forest heights (300 and 1000 µm) separate them to 0.4 %. That holds even with the deposit
       density, the forest's conductivity and the boundary layer also left free.
   - **For infiltration, balance noise is not the limit.** The limits are:
     - range and capacity: the growth carrier is about 5 g on a 5 g head;
     - buoyancy and drag at 800 to 900 C;
     - drift over 30 to 120 min;
     - the model's form.

     REQ-404 is set at 750 C for growth; no requirement covers infiltration (HANDOFF H1).
7. **The reed** ([`out/fig_reed.png`](out/fig_reed.png)). A 25 µm x 15 mm stainless reed carrying the forest rises from
   about 80 Hz to 900 Hz through infiltration. A skin and a uniform fill of the same mass differ by a few percent in
   frequency. REQ-508's 1e-4 resolves that, but the stiffness model behind it is an estimate (signals.py), so the reed
   tracks stiffness and mass more reliably than it reads the profile.

![fill map](out/fig_fill_map.png)
![fill map against tortuosity](out/fig_map_tortuosity.png)
![validation](out/fig_validation.png)
![kinetics](out/fig_kinetics_check.png)
![capping precursor against gas-phase chemistry](out/fig_precursor_chem.png)

Video (unlisted, for the playlist "Autonomous CNT growth instrument: design progression"):
[6Y7mZ1Fr5BY](https://www.youtube.com/watch?v=6Y7mZ1Fr5BY). It shows three things:
- the cold-wall cell against a hot-wall furnace, with the balance record;
- BYU's beams at 850, 900 and 950 C against the measured densities;
- the fill at tortuosity 0.54, 1 and 4.4.

## Model

[`cvi_model.py`](cvi_model.py) (1-D, along the tubes) and [`cvi_2d.py`](cvi_2d.py) (2-D: beams, posts, vapor-access
holes). Inputs and their sources are in [`params.py`](params.py).

- **Structure.** Parallel cylinders (the CNTs), each thickened by the same pyrocarbon layer.
  - Two arrangements bound the geometry: random overlapping cylinders (the Currier and Tomadakis-Sotirchos fiber-overlap
    model) and an ordered hexagonal array.
  - They agree to 0.5 % in porosity before the coatings touch (`validate.py`, check 6).
- **Transport.** Quasi-steady diffusion, because the gas relaxes in 0.01 to 1 s while densification takes minutes.
  - The diffusivity is the Bosanquet transition-regime form, D = eps g(eps) / (tau / D_m + tau_k / D_K).
  - D_K = (d_p / 3) v_mean, with the mean pore chord d_p = 4 eps / S_v.
  - Pore closure follows the Tomadakis-Sotirchos percolation form g = ((eps - eps_p)/(1 - eps_p))^alpha. eps_p = 0.05
    (Hutchison 2010: 7 vol% voids; Devlin 1990: 7 to 17 % final porosity); alpha = 0.66 (3-D random fibers).
  - D_m comes from Chapman-Enskog with Lennard-Jones parameters, checked against Cantera 3.2.0 within 5 %
    ([`gas_props.py`](gas_props.py), [`out/gas_props_check.json`](out/gas_props_check.json)).
- **Kinetics.** First-order surface deposition per species, k_s(T) Arrhenius.
  - C2H4: the BYU fit, divided by Li 2008's hydrogen-inhibition factor 0.545 for REQ-312's H2-free Ar recipe.
  - The capping precursor: benzene's transport properties, reaction probability 1e-3 (the Monte Carlo brackets 1e-4 to
    1e-2; the beams also fit at 2.5e-5 but not at 5e-6, `out/alt_precursor.md`).
  - Its level scales with the time the gas spends hot and with its temperature (`params.x_matured`):
    - preheater off: about 0.05 s in the thermal boundary layer (agent-proposed);
    - preheater on: 1.5 s (0.5 to 3 s);
    - BYU's furnace: 1.5 s.
- **Boundaries.** No flux into the substrate.
  - The top sees the gas through a boundary layer, 3 mm (1 to 10 mm, agent-proposed; Run 2's cell CFD should replace it).
  - After the top seals, a film keeps growing on it.
- **Cold-wall cell.** The forest is heated from below. Its top loses heat by radiation (emissivity 0.95) to the
  water-cooled walls (300 K) and by convection to the gas, so it runs about 17 C cooler than the substrate at 900 C.
  The axial conductivity of the forest is 2 W/(m K) (0.5 to 10).
- **Pressure.** 86 kPa, Provo's standard atmosphere. REQ-312's "about 1 atm" is the local atmosphere.

### What the calibration means for the cold-wall cell

BYU's beams were infiltrated in a hot-wall tube furnace. The gas spent about 1.5 s hot before it reached them, so k_s lumps
C2H4 with whatever the hot zone made of it. In the cold-wall cell the gas meets heat only at the substrate, unless the
preheater is on.

The model therefore keeps two species:
- C2H4, with the beam fit carried over (and the H2 correction for the Ar recipe);
- the capping precursor, whose level scales with the residence time at temperature.

That scaling is the least certain step. It is linear in time and in the C2H4 fraction, i.e. early maturation at low
conversion. No candidate in the CRECK check scales that way between 1 and 3 s:
- aromatics grow as t^0.72 and x_C2H4^1.77;
- acetylene as t^-0.19;
- the radical pool as t^-0.74.

For REQ-312's H2-free Ar recipe the aromatics would be 0.78 times their level in BYU's recipe, against 0.94 from the
C2H4 fraction alone ([`out/precursor_chem.md`](out/precursor_chem.md)). The preheater-on and preheater-off runs are the
experiment that tests the scaling (Results, item 3).

## Validation and checks

| check | result | file |
|---|---|---|
| Steady Thiele profile against the analytic solution, phi 0.1 to 10 | second-order convergence, error 1e-7 to 8e-7 at N = 400 | `out/validate.md` |
| Uniform (reaction-limited) limit; carbon conservation | 6e-5; 9e-7 | `out/validate.md` |
| Mesh (N = 25 to 400) and time step (rtol 1e-3 to 1e-8), skin-forming case | N = 100 within 0.1 % of N = 400; rtol 1e-6 within 0.1 % of 1e-8 | `out/validate.md`, `out/cases.json` |
| 2-D solver against the 1-D model (closed sides), conservation | pass | `cvi_2d.validate_2d` |
| Beam mesh (24 x 36 against 36 x 54) at the optimum | 0.0 to 0.65 % | `out/calibrate_byu.md` |
| Hutchison 2010, Si LPCVD into BYU forests: "only the top 20 µm or so" without holes; filled top to bottom with 3 µm holes | reproduced with a hexagonal 500 nm array: solid (porosity 0.1) to 5 to 11 µm and to 13 to 27 µm at porosity 0.2, and holes at 5 to 5.8 µm pitch fill to 0.7 to 2 % porosity. At 600 nm, or with random tubes, the top never seals in 156 min and the holes leave 20 % porosity, so this case constrains the arrangement as much as the transport | `out/validate_published.md` V1 |
| Devlin 1990, CH4 CVI of fiber bundles weighed in situ | Currier closed form within 0.5 %; refit Ea 363 kJ/mol (paper 364) | V2 |
| Song 2011, Si depth profile in a 400 µm BYU forest | 1.0 to 1.2 nm RMS at 150 nm spacing, no transport fitting | V3; `out/fig_validation.png` |
| Sharp front of a saturating precursor (ALD) in one 256 nm, 1.5 mm pore against Gordon et al. 2003 (DOI 10.1002/cvde.200390005) | equal to Gordon's leading term to 1e-6; his full expression is 1.0005 times it | `out/stano_check.md` |
| Stano 2014, alumina ALD into 1.5 mm arrays of 43 nm tubes: top-heavy on the substrate, two-sided when freed, uniform only with the array turned to the flow; 24 wt% after 100 cycles | nominal dose reaches 8 to 124 µm from one face (top-heavy and two-sided, as found); diffusion alone needs 36 times the largest nominal dose to coat uniformly, so the uniform case points to flow through the array; the uptake implies 141 to 549 µm, deeper than the nominal dose gives; no tortuosity fit | `out/stano_check.md` |
| BYU beams, data the fit did not use (250, 300 µm; three H2 flows) | RMS 100 to 270 kg/m3, bias -32 to +57 | `out/calibrate_byu.md` |
| Wood 2011, REQ-312's Ar + C2H4 recipe in BYU's furnace, 200 µm beams (not used in the fit): capped by 30 min at 900 C; no cap after 120 min at 800 C | model (hot-wall, same recipe, 72 to 457 µm, central inputs) seals at 12 to 13 min at 900 C and 139 to 141 min at 800 C: consistent, with a small margin at 800 C | `out/maps.json`; Run 10's `wood2011_ar_c2h4_infiltration_mechanics.csv` |
| Fazio 2012, same recipe family, 900 C: "not completely filled", voids fairly uniform | model fill when the top seals 0.77 to 0.79 (100 to 220 µm): consistent with incomplete filling | `out/maps.json` |
| C2H4 kinetics against Li 2008, Norinaga 2006, BYU radial rates | fit 1.3 to 5.6 times lower (item 5) | `out/kinetics_check.md` |
| Forest diffusivity against Kane 2018 and Song 2011 | implied tortuosity 4.4 (2.5 to 18), or 0.26 (0.15 to 1.1) with the site density Kane counted, and 0.08 to 0.9 | `out/diffusivity_check.md` |
| C2H2 coating of aligned CNT sheets (Faraji 2015 and Faraji's dissertation, 800 C, 4.0 kPa) against Li 2008's C2H2 rate | measured 0.11 and 0.16 of Li 2008 (paper), 0.12 over 0 to 80 min on single 20 µm sheets (dissertation): slower than the classical kinetics, as the beam fit is | `out/kinetics_check.md` |
| Gas-phase chemistry setup (precursor check) against Run 3's V1 and Norinaga and Deutschmann 2007 | V1 reproduced to 4e-10 (CRECK) and 7e-11 (Norinaga-Deutschmann); per-species median error against the 2 to 15 kPa data at most 0.53 in log10 (CRECK, benzene) and 0.40 (Norinaga-Deutschmann, C4H6) | `out/precursor_chem.md` |
| Capping species: beam refits at reaction probability 1e-3, 2.5e-5 and 5e-6 | RMS 92, 97 and 158 kg/m3 | `out/alt_precursor.md`, `out/calibrate_byu_gamma*.md` |

The held-out H2 rows miss by more (RMS 160 to 270 kg/m3) because only the C2H4 dilution is modeled. Any extra hydrogen
inhibition shows up as scatter.

## Rerun

Python 3.12 virtual environment with the packages in [`requirements.txt`](requirements.txt) (the versions used:
Python 3.12.16, numpy 2.5.5, scipy 1.18.1, matplotlib 3.11.2, Cantera 3.2.0, pandas 3.1.2, imageio-ffmpeg 0.8.2).

```bash
export PIP_TIMEOUT=600 PIP_RETRIES=2
python3.12 -m venv /tmp/venv-infil && /tmp/venv-infil/bin/pip install -r simulation/infiltration/requirements.txt
cd simulation/infiltration
bash run_all.sh            # every step below in order, about 55 min on the 4-vCPU runner
```

| step | command | run time | writes |
|---|---|---|---|
| gas properties against Cantera | `python gas_props.py --check --json out/gas_props_check.json` | seconds | `out/gas_props_check.json` |
| analytic and convergence checks | `python validate.py` | 1 s | `out/validate.*` |
| published cases (Hutchison, Devlin, Song) | `python validate_published.py` | 25 s | `out/validate_published.*` |
| calibration on BYU beams | `python calibrate_byu.py --gamma 0.001` | 12 min | `out/calibrate_byu.*` |
| the same at reaction probability 2.5e-5 and 5e-6 | `python calibrate_byu.py --gamma 2.5e-5 --tag _gamma2.5e-5` (and `5e-6`, `_gamma5e-6`) | 12 and 16 min | `out/calibrate_byu_gamma*.*` |
| reference cases, maps, signals, figures | `python run_cases.py` | a few min | `out/cases.json`, `maps.json`, `signals.json`, `fig_*.png` |
| Monte Carlo | `python uncertainty.py --n 1000 --seed 7` | 3 min | `out/uncertainty.*` |
| forest diffusivity checks | `python diffusivity_check.py` | 2 min | `out/diffusivity_check.*` |
| kinetics check | `python kinetics_check.py` | seconds | `out/kinetics_check.*`, `out/fig_kinetics_check.png` |
| balance record (Cramer-Rao) | `python balance_inference.py` | 12 s | `out/balance_inference.*` |
| capping precursor against gas chemistry | `python precursor_chem.py` | 1 min (mechanisms fetched into `/tmp/cnt-mech-cache`, never committed) | `out/precursor_chem.*`, `out/fig_precursor_chem.png` |
| fill map at tortuosity 0.54, 1 and 4.4 | `python map_tortuosity.py` | 2 min | `out/map_tortuosity.*`, `out/fig_map_tortuosity.png` |
| reference cases under each precursor calibration | `python alt_precursor.py` | seconds | `out/alt_precursor.*` |
| C2H4 Thiele modulus through the fill | `python thiele_history.py` | seconds | `out/thiele_history.*` |
| Stano 2014 ALD check | `python stano_check.py` | under a second | `out/stano_check.*` |
| fill against the preheater's residence | `python preheat_residence.py` | seconds | `out/preheat_residence.*` |
| validation figure | `python fig_validation.py` | seconds | `out/fig_validation.png` |
| animation | `python animate.py` | 2 min | `out/infiltration_animation.mp4` |

The validation data come from Run 10's [`../validation-data/infiltration/`](../validation-data/infiltration/) (each file's
header gives the source, page, extraction and checks) and [`../validation-data/gas-chemistry/`](../validation-data/gas-chemistry/).
`out/MANIFEST.json` records the commit, command, versions and file hashes (provenance skill).

## Literature

- [`literature/survey.md`](literature/survey.md): open-access survey (BYU CI-CNT recipes, structure, rates, capping; other CNT
  CVI; pyrocarbon kinetics; CVI theory; in-situ mass), every claim tagged by how it was read. 331 extracted numbers in
  [`literature/data-extract.csv`](literature/data-extract.csv), 55 references in
  [`literature/references.bib`](literature/references.bib), queries in [`literature/sources.md`](literature/sources.md).
- [`literature/pi/`](literature/pi/): full text read through the lab Pi's browser (plain Chrome driven with `xdotool`, no
  sign-in, stopped at every captcha). Sources include Hutchison 2010, Hanna 2014, Ofori and Sotirchos 1996, Gupte and
  Tsamopoulos 1989, Moene 1994, Lai 2012, Devlin 1990 and the BYU and NC State theses. The page log is in `sources-pi.md`.
  ScienceDirect, Wiley, Springer, ACS, ASME and Google Scholar showed captchas and were not used.
- [`literature/edison/`](literature/edison/): four Edison literature queries. Edison refused the key at login (403) at 05:26,
  07:10 and 07:30 UTC, so nothing here is Edison output. The key needs regenerating; a later run can then submit the
  queries with `edison_tasks.py` (steps in that folder's README).

## Limits

- Not modeled:
  - gas-phase reaction inside the forest. The time for C2H4 to diffuse through a 300 µm forest at 900 C is 0.6 ms as
    grown to 0.15 s at 8 % porosity (tortuosity 1 to 4.4), well under the seconds the gas needs to mature. A 2 mm forest
    reaches 0.3 to 6 s once its porosity falls below 30 %. There, gas maturing inside the forest would add deposition
    deep in it, as in Li 2008's methane-infiltrated felts (Run 10's `li2008_methane_cvi_felt_density_profiles.csv`, not
    run here);
  - tube waviness and bundling, except as the tortuosity factor;
  - catalyst particles and the substrate;
  - deposition on the cell walls, which depletes the gas;
  - buoyancy and drag on the balance;
  - stress and curl of the infiltrated forest.
- The capping precursor is one lumped species, and no gas-phase species in the CRECK mechanisms matches it
  ([`out/precursor_chem.md`](out/precursor_chem.md)). The cold-wall predictions that rest on it are hypotheses:
  - the preheater-on fill;
  - the film on the sealed top;
  - the hot-wall pressure trend.
- Cells that had not sealed after 12 h (750 C, the tallest cold-wall forests) are left blank in the maps.
- The cold-wall thermal model is 1-D. The boundary-layer thickness and the gas temperature over the chip should come from
  Run 2's cell CFD.
- The Cramer-Rao numbers are local and assume the model's form. A real fit would carry the model-form error, which is
  larger.
