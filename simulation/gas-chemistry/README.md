# Gas-phase chemistry of the preheater (simulation wave, run 3)

**Status (2026-12-11):** modeled; validated against four published data sets (none on this instrument,
which does not exist yet). Every number below is a simulation unless it says "measured".

**Revision:** not released.

## Question and decision

**Question (Q-S5 in [`../plan.md`](../plan.md), model C; SQ-31):** what does the C2H4/H2 feed become
between the MTI preheater (OTF-1200X-S, 200 mm heated zone, TQ25D1000 tube of 20.5 mm ID) and the
catalyst in the growth cell? The question is asked as a function of preheat setting, flow (residence
time), H2 fraction and water or O2 dosing. Can this instrument reproduce, and go beyond, the thermal
treatment that changed forest growth in Meshot et al. (2009) and Plata et al. (2009, 2010)?

**Decides:**

- REQ-302 and [`docs/overview.md`](../../docs/overview.md) section 7a, item 1: does the missing 1 s of
  residence at 1200 sccm matter?
- REQ-305 and IF-14: water made from dosed O2.
- Which species the in-situ gas analysis must watch.
- What POC-301 should measure besides gas temperature.

## Answer in brief

1. **Mechanism.** CRECK C1-C3 HT (Ranzi, Frassoldati, Faravelli and co-workers) is the base mechanism.
   - Of five candidates, it is the only one close on all four published data sets:
     - Norinaga 2008: median error 0.21 decades.
     - Nakashio 1972, ethylene in H2 at 1 atm, the case nearest this instrument: 0.02 to 0.09 decades.
     - Nessim 2009, 710 to 770 C: 0.08 to 0.13 decades on the per-species medians.
   - Norinaga and Deutschmann's mechanism, built for carbon CVD, does better on its own data (Norinaga
     2008: 0.11 to 0.12 decades). It has no ethyl + ethylene step, though, and at 710 to 770 C it makes
     3 to 17 times too little methane and 23 to 65 times too little propene (Nessim).
   - Every mechanism matches the major species at 900 C and above.
   - Below 800 C they diverge, by 10 to 100 times on methane, acetylene and the aromatics. Nessim's
     data falls between CRECK (high) and AramcoMech 3.0 (low).
   - Every mechanism underpredicts benzene there: CRECK by 2.5 to 17 times, AramcoMech by over 100,
     Norinaga-Deutschmann by 200 to 1,900.
2. **Where the window lies.** The useful range is a window of only 50 to 80 C of preheat setting.
   - At the BYU flow (700/500 sccm C2H4/H2, 1200 sccm), the gas reaching the cell matches what Plata's
     preheater produced at 860 C (forest growth rate 1.7 um/s) to 1040 C (9.1 um/s), measured.
   - That needs a setting of 744 to 821 C with CRECK, 784 to 850 C with Norinaga-Deutschmann, or 785 to
     870 C with AramcoMech.
   - At 200 sccm the same span sits at 674 to 849 C, depending on mechanism and species.
   - **So the 1000 C limit is ample. Set-point resolution, flow and gas analysis matter more than the top
     temperature.**
3. **Hot-wall equivalence.** To give the gas the same treatment as BYU's own hot-wall furnace (750 C,
   gas 1.7 to 3.4 s old at the substrate), set the preheater to:
   - **768 to 809 C at 1200 sccm**;
   - **702 to 757 C at 200 sccm**.
   - The three mechanisms tried here agree within about 10 C, because each is compared with itself.
   - So the missing 1 s of REQ-302 is made up by about 20 to 60 C more preheat. It does not need a
     longer furnace (a proposed revision is in [`HANDOFF.md`](HANDOFF.md)).
4. **What drives the spread.** At 750 C two steps in series make most of the methane:
   - ethyl radical adding to ethylene and losing H: C2H5 + C2H4 to 1-butene + H;
   - 1-butene splitting into allyl + methyl; the methyl becomes methane.
   - Ethyl recombination to n-butane competes with the first step.
   - CRECK's rate constants for the two steps are 2.1 and 3.8 times AramcoMech's (1023 K). Swapping
     just those two between the mechanisms closes 69 to 92 % of their methane gap on a log scale, and
     45 to 57 % of the benzene gap.
   - Norinaga-Deutschmann has no ethyl + ethylene step at all, and at 750 C makes about as little
     methane as ABF (85 and 78 ppm against CRECK's 2,971).
   - So 1-butene, n-butane, propene and methane measured at 700 to 800 C would pin these steps down. The
     instrument's gas analysis can do that, and a commercial CVD system with no independent preheat
     cannot (central question).
   - (An earlier version said the first step's rate constants differ 31 times. That compared one of
     two duplicate reactions; `sensitivity.py` now sums duplicates.)
5. **Dosed O2 does not become water.** In the preheater, with ethylene present, oxygen dosed as 1 % O2
   in Ar mostly reaches the substrate as CO, not water, above about 750 C.
   - At 800 C, 28 to 35 % of the oxygen atoms reach the substrate as water and 39 to 77 % as CO (CRECK
     and AramcoMech, 25 to 1000 ppm O2).
   - At 600 C and below, most of the O2 survives unreacted.
   - Water dosed as water passes through unchanged: within 4 %, which is the change in total moles, and
     under 33 ppm CO even at 2000 ppm and 900 C.
   - **Water at the substrate is therefore not set by the O2 flow** (REQ-305, IF-14).
6. **Uncertainty at the nominal case** (1200 sccm, preheat 750 C), largest first:
   - mechanism: 20 to 40 times on methane, 130 to 3,300 times on benzene;
   - wall profile: 1.5 to 2.5 times (run 2's own bracket of the furnace wall beyond MTI's chart, carried
     through the chemistry, gives 1.6 to 2.4 times);
   - the cell: run 2's 3-D field puts the gas at the catalyst at 0.6 to 0.7 times this model's nominal
     methane and 0.5 to 0.6 times its benzene (the nominal assumes 0.2 s at 750 C); see item 7;
   - MFC reference temperature: 1.1 to 1.4 times;
   - radial spread in the laminar tube: at most 1.06 times on methane and 1.23 times on benzene at the
     substrate (1.15 and 1.23 with AramcoMech), from run 2's 20,000-molecule random walk with
     diffusion (`scripts/tube_rtd.py`). The centerline reading without diffusion (3 times less
     methane), which an earlier version of this list put second, overstates it;
   - heat-transfer coefficient: 10 % or less;
   - run 2's mesh: 0.3 % or less; gravity in the horizontal tube (run 2's 3-D runs): +2 to +3 % on
     methane and +3 to +4 % on benzene, under 10 % if run 2's 1.5 % longer hot time is added.

   At 900 C and above, the mechanism spread falls to 1.0 to 1.4 times on methane and about 4 times on
   benzene.
7. **The cell barely treats the gas** (run 2's 3-D cell field, `scripts/cell_exposure.py`). An average
   parcel spends 0.11 s above 600 C near the 750 C stage. At a 750 C preheat, the gas at the catalyst
   carries 3 to 18 % more methane and 8 to 31 % more benzene than the tube exit; the flat 0.2 s zone
   assumed in the tables below adds 77 and 115 %. With the preheater off, the cell alone makes 0.1 to
   4 ppm methane. **The preheater sets the gas treatment, independent of the substrate temperature**:
   the decoupling SQ-31 needs, and what a hot-wall CVD system cannot do (central question). The
   treatment-window and hot-wall results use the tube-exit gas and are unaffected.

## Mechanisms and why CRECK

| Mechanism | Species / reactions | Built and validated for | Here |
|---|---|---|---|
| **CRECK C1-C3 HT** (CRECKMODELING/Kinetic-Mechanisms, commit e70c7b72cb27) | 114 / 1,999 | high-temperature pyrolysis and oxidation of C1-C3 fuels, including ethylene and acetylene pyrolysis and soot precursors | base; best on V1, V1b, V3, V4 |
| AramcoMech 3.0 (University of Galway) | 581 / 3,037 | C1-C4 combustion: ignition, flames, speciation | second opinion; brackets V3 from below |
| ABF (Appel, Bockhorn, Frenklach 2000) | 101 / 544 | PAH growth in C2 flames | poor on minor species (V1b 0.58 decades); no He or C3H6 |
| GRI-Mech 3.0 | 53 / 325 | natural-gas combustion | reference only: no C4 species, no aromatics, methane about 10^4 times low at 8 kPa (V1b) |
| Norinaga-Deutschmann (DETCHEM file, version 1.0, March 2005, detchem.com) | 229 / 758 (231 / 753 as converted) | carbon CVD from C2H2, C2H4 and C3H6 at 8 to 15 kPa and 900 to 1100 C; no O chemistry | best on its own V1 and V1b (0.11 to 0.12); low on methane and propene below 800 C (V3 0.34 to 0.75) |

- **Norinaga-Deutschmann conversion** (`scripts/detchem2ck.py`, from the DETCHEM-format file, because the
  CHEMKIN file on the same page has falloff A-factors off by 10^6 according to the Pi extraction's
  comparison with the 2007 supporting information). Changes, each listed in the script:
  - Ar and N2 added as inert species (thermo from Cantera's bundled GRI-Mech 3.0) for the diluted feeds;
    the file has C and H only.
  - One thermo typo fixed. Xylene's high-temperature a1 has the wrong sign (+2.9605 against −2.9605 in
    its low-temperature set; the low set gives 17.6 kJ/mol at 298 K, as xylene should). As published,
    xylene would be 10^15 times too stable above 1000 K.
  - The two reactions written with ">" are kept irreversible.
  - Five reactions are dropped. As written, each runs uphill by more than its activation energy, so its
    reverse rate constant comes out 10^4 to 10^23 times the collision limit at 800 C, and Cantera
    cannot integrate the mechanism with them (fails at rtol 1e-9 to 1e-6). In DETCHEM they sit in
    partial equilibrium far on the reactant side.
  - Check (`scripts/norinaga_drop_check.py`, `out/validation/norinaga_drop_check.json`): kept as
    irreversible forward steps (the worst case), four of the five change no V1, V1b or V3 value by more
    than 0.004 decades. The fifth, C2H2 + H to CH + CH2(S) (uphill by 566 kJ/mol with a 48 kJ/mol
    barrier), cuts acetylene to 1 to 35 % of the measured value at 850 to 1100 C if run forward. With it
    dropped, butadiene and vinylacetylene come out 2 to 3 times high at 850 to 950 C, close to the 3 to
    4 times the authors report for their own model (Norinaga 2008, pp. 204-206).
  - No transport data: the wall heat-transfer coefficient uses CRECK's conductivity for the species the
    two mechanisms share.
  - Its ethylene initiation step differs between the paper and the file (Ea 299.3 against 270.7 kJ/mol);
    the file is used as published. The thermo file is `td__C2H4_C2H2_C3H6_2005.txt`, SHA-256
    `8a043785ba1554b8dfe01a65830a96a220acbfb83d46efd14b439498272ffbb3`.
- **NUIGMech1.1 HT** (923 species) is listed in [`literature/mechanisms.md`](literature/mechanisms.md) as
  a larger alternative. No mechanism has been validated against ethylene pyrolysis lasting seconds at
  1 atm and 700 to 800 C, the regime this instrument runs in. That gap is part of the science case.
- Mechanism files are downloaded from their authors and checked against SHA-256
  (`scripts/mechanisms.py`), then converted with `ck2yaml`. They are not redistributed, because none
  carries a license.

## Validation

Metric: log10(model/measured) per species and condition; the tables give the median over species of
the per-species median |log10| (0.30 = a factor of 2).

| Case | What was measured | CRECK | AramcoMech 3.0 | ABF | GRI-Mech 3.0 | Norinaga-Deutschmann |
|---|---|---|---|---|---|---|
| V1 Norinaga 2008 Fig. 5, isothermal 0.5 s | pure C2H4, 8 kPa, 1073-1373 K, 7 species | 0.21 | 0.45 | 0.79 | 1.30 | **0.12** |
| V1b same, measured Fig. 2 profile imposed (the authors' own setup) | same | 0.21 | 0.44 | 0.58 | 1.19 | **0.11** |
| V2 Plata 2009 thesis Ch. 4 Fig. 3 | C2H4/H2 70/330 sccm, 4 mm preheater, 30-40 ms hot | see note | | | | |
| V3 Nessim 2009 thesis Fig. 9.4 (zones 15 / 30 cm) | C2H4/H2/Ar, 710-770 C, 2.6-5.2 s | **0.13 / 0.08** | 0.70 / 0.24 | 0.16 / 0.29 | 0.09 / 0.25 | 0.75 / 0.34 |
| V4 Nakashio 1972 Figs. 3-5 (L = 60 cm) | 10-15 % C2H4 in H2, 1 atm, 900-1100 C, 0.008-0.9 s | **0.02-0.08** | 0.03-0.12 | 0.06-0.12 | 0.04-0.12 | 0.05-0.08 |

- Norinaga-Deutschmann is best on its own data (V1, V1b) and matches Nakashio, but at Nessim's 710 to
  770 C it underpredicts methane (3 to 17 times) and propene (23 to 65 times), as AramcoMech does. Its
  only C4H8 forms from H + i-C4H7: it has no ethyl + ethylene addition, no butyl radicals and no
  n-butane, the low-temperature route to methane (see "Why the mechanisms disagree").

- GRI-Mech looks good on V3 and V4 only because it is scored on the four small species it has. It lacks
  butadiene, vinylacetylene and benzene.
- **V2** is not a usable gas-phase check below 920 C. Plata's measured ethane is flat (8,660 to 11,500
  ppm) from 690 to 1040 C, while any mechanism makes almost nothing in 30 to 40 ms at 690 C. At 1040 C,
  CRECK matches methane (−0.01), butadiene (−0.06) and benzene (+0.11 decades).
- **V4** brackets the unstated reactor length (50, 60, 70 cm) and the unshown 1000 C profile (either
  measured profile scaled). CRECK stays within 0.02 to 0.09 decades across all of them.
- Data files with their sources, reading method and uncertainty: [`literature/validation_data/`](literature/validation_data/).
  Full output: `out/validation/V*.json`.
- Figure: [`out/figures/validation_parity.png`](out/figures/validation_parity.png).

**Not validated on this instrument.** POC-301 is where it can be: see "What to measure" below.

## Model

- **Geometry** (`scripts/geometry.py`): taken from the committed CAD parameters. The tube inlet is
  782 mm upstream of the cell center, the 200 mm heated zone starts 208.4 mm in, the end caps sit at
  ±165 mm, the O-ring seal is at 573.4 mm and the tube outlet at 750 mm. The heated volume is 66.0 cm3,
  matching REQ-302's note.
- **Wall temperature** (`scripts/profiles.py`): MTI's temperature-distribution chart for the
  OTF-1200X-S, digitized (600 C setting: 596.3 C at the center, 593.5 C at ±45 mm, about 574 C at
  ±95 mm). Beyond that come smoothstep fall-offs through the liner and end caps, a fin to the seal, and
  the cell arm and tip.
  - Three brackets (cold, nominal, hot) cover the unknowns; the parameters are agent-proposed.
  - The **thermal blocks inside the tube** (19.5 mm diameter at ±140 mm,
    `cad/library/mti/OTF-1200X-S/part.yaml`) are not modeled; they would narrow the hot gas path.
- **Chemistry and heat** (`scripts/pfr.py`): Lagrangian plug flow in 1 mm steps with Cantera 3.2.
  - Reactor: constant-pressure ideal-gas mole reactor, with wall heat transfer h = Nu k/D at the film
    temperature. Nu 3.66 is fully developed laminar flow at constant wall temperature; Nu 8 is the
    buoyancy sensitivity.
  - Endothermic and exothermic chemistry is coupled to the gas temperature.
  - Then a substrate zone: 0.2 s at the substrate temperature (agent-proposed, about the 20 mm coupon at
    the gas speed leaving the tube); 0.05 to 2 s in sweep S5. Run 2's 3-D cell field later showed this
    overstates the cell's chemistry at settings of 750 C and below ("The cell, from run 2's 3-D
    field"); the sweeps keep it as the conservative nominal.
  - Flows are sccm at 0 C and 1 atm (repo convention). An Alicat at 25 C reference adds 9 % residence
    (S6).
- **Not modeled:**
  - deposition on the tube and on the catalyst (a sink of a few percent of the carbon; Norinaga 2008
    measured "a few percent", Plata at most 4 mg per g of carbon fed);
  - surface reactions;
  - radial gradients except through run 2's fields (below);
  - buoyant recirculation (Gr/Re² is large in the cell; [`../reactor/`](../reactor/));
  - the thermal blocks;
  - soot.

**Hand calculations inside the scripts:**

- The plug-flow time base on run 2's bulk temperature reproduces run 2's own residence times within 1 to
  11 % on its version 1.1 (2 to 6 % on version 0; `out/cfd_rerun/cfd_rerun.csv`, columns
  `t_within_50K_s` and `run2_t_bulk_within_50K_s`); the larger gaps are at low flow, where the moles
  change.
- Carbon and oxygen balances are checked in every sweep case (`carbon_check`, `oxygen_check`).
- Equilibrium: C2H4 + H2 = C2H6 (K 4.4 atm⁻¹ at 700 C) favors ethane below about 800 C, which is why
  ethane is the largest product at 750 C (also measured by Nessim and by Nakashio at 900 C).

**Convergence** (`scripts/convergence.py`, `out/convergence.json`, BYU feed at 750 and 1000 C):

| Step | 4 → 2 mm | 2 → 1 mm | 1 → 0.5 mm | 0.5 → 0.25 mm |
|---|---|---|---|---|
| largest species change | 0.35 % | 0.15 % | 0.08 % | 0.04 % |

- Production runs use 1 mm steps; 5 mm in V4, where 5, 2 and 1 mm agree to 0.01 %.
- Solver tolerances: rtol 1e-9 / atol 1e-20 differs from 1e-10 / 1e-21 by 1e-6. A loose
  1e-6 / 1e-15 got benzene wrong by a factor of 3.7 at 750 C and failed at 1000 C, so tolerances
  matter here.
- AramcoMech with the adaptive preconditioner broke the oxygen balance on the O2 cases (2,875 ppm CO
  from 250 ppm O2), so those cases run on the direct solver. 11 of its 21 O2 cases still fail; the CSVs
  record them as errors.

## Results

### Species at the substrate against preheat setting (BYU feed, 1200 sccm, substrate 750 C, 0.2 s)

ppm, CRECK (sweep S1, `out/sweeps/S1_mech.csv`):

| preheat (C) | time within 50 K (s) | CH4 | C2H2 | C2H6 | C3H6 | C4H4 | C4H6 | C6H6 | C10H8 |
|---|---|---|---|---|---|---|---|---|---|
| off | 0 | 78 | 157 | 3,362 | 104 | 0.53 | 441 | 0.19 | <0.01 |
| 600 | 1.02 | 97 | 159 | 3,869 | 132 | 0.69 | 505 | 0.25 | <0.01 |
| 700 | 0.90 | 391 | 225 | 9,878 | 493 | 3.5 | 1,169 | 1.6 | <0.01 |
| 750 | 0.83 | 2,971 | 524 | 35,366 | 2,791 | 45 | 4,221 | 40 | 0.29 |
| 800 | 0.81 | 26,500 | 2,387 | 76,790 | 8,914 | 936 | 14,184 | 1,233 | 87 |
| 850 | 0.80 | 79,142 | 7,245 | 65,926 | 8,963 | 3,711 | 21,267 | 8,832 | 1,349 |
| 900 | 0.77 | 141,300 | 15,507 | 37,669 | 5,414 | 5,801 | 19,508 | 29,504 | 5,162 |
| 1000 | 0.63 | 226,001 | 30,155 | 9,851 | 834 | 3,318 | 5,099 | 95,607 | 5,152 |

AramcoMech 3.0 (no naphthalene in this mechanism):

| preheat (C) | CH4 | C2H2 | C2H6 | C3H6 | C4H4 | C4H6 | C6H6 |
|---|---|---|---|---|---|---|---|
| off | 2.3 | 1.7 | 589 | 2.3 | <0.01 | 33 | <0.01 |
| 700 | 13 | 3.0 | 1,974 | 13 | <0.01 | 92 | 0.01 |
| 750 | 141 | 11 | 8,385 | 131 | 0.10 | 421 | 0.30 |
| 800 | 4,203 | 174 | 42,391 | 2,100 | 23 | 4,733 | 44 |
| 850 | 40,386 | 3,111 | 63,293 | 3,445 | 1,123 | 13,578 | 1,708 |
| 900 | 100,658 | 13,624 | 39,256 | 2,178 | 4,178 | 12,531 | 7,483 |
| 1000 | 216,334 | 55,830 | 9,058 | 744 | 10,136 | 4,376 | 26,650 |

- "Off" is not zero, because the substrate zone (0.2 s at 750 C, taken as instantly hot) still makes
  ethane and butadiene. That is an upper bound for a cold-wall cell: with run 2's cell field, the gas
  at the catalyst has 0.1 to 4 ppm methane and 5 to 37 ppm acetylene with the preheater off.
- The preheater does almost nothing below about 650 C.
- Above 850 C, ethylene is consumed fast: it falls from 58 % of the gas to 28 % at 900 C and 8 % at
  1000 C. Benzene reaches percent levels and naphthalene 0.1 to 0.5 %. Nessim's thesis links this
  regime (near 800 C in his longer-residence furnace) to soot inhibiting growth.
- Figures: [`out/figures/axial_profiles.png`](out/figures/axial_profiles.png) shows where along the gas
  path the chemistry happens. The gas cools before the O-ring seal, so the composition freezes there.
  The video below sweeps the setting.

### The published thermal-treatment range ([`out/dose/`](out/dose/), `scripts/dose.py`)

Plata's measured preheater output at 860, 920 and 1040 C (thesis Ch. 4 Fig. 3; the same runs as Plata
et al. 2010 Fig. 2 and Meshot et al. 2009 Fig. 2b) is the target. The table gives the preheat setting
of this instrument at which each species first reaches that level:

| Species | Plata, 860 → 1040 C (measured) | 1200 sccm, CRECK | 1200 sccm, AramcoMech | 1200 sccm, Norinaga | 200 sccm, CRECK | 200 sccm, AramcoMech | 200 sccm, Norinaga |
|---|---|---|---|---|---|---|---|
| methane | 1,140 → 16,900 ppm | 744 → 792 C | 785 → 826 C | 791 → 837 C | 674 → 718 C | 719 → 758 C | 733 → 772 C |
| vinylacetylene | 82 → 140 ppm | 764 → 770 C | 814 → 819 C | 792 → 798 C | 715 → 722 C | 765 → 771 C | 738 → 745 C |
| benzene | 74 → 1,510 ppm | 765 → 808 C | 807 → 848 C | 805 → 850 C | 691 → 728 C | 753 → 792 C | 748 → 794 C |
| propyne | 58 → 473 ppm | 765 → 821 C | 804 → 870 C | 784 → 838 C | 708 → never | 753 → 849 C | 727 → never |

- Plata's preheater made relatively more propyne than this one does at the same methane: 30 to 40 ms
  at 1040 C against about 0.8 s at 790 C.
- So the same "dose" of methane comes with a different alkyne-to-aromatic ratio. With flow and setting
  varied together, this instrument can separate the alkyne hypothesis (Plata et al. 2010) from the
  methane and aromatics correlation; neither Plata's rig nor a hot-wall furnace could.
- Figure: [`out/figures/dose_vs_preheat.png`](out/figures/dose_vs_preheat.png).

**Hot-wall equivalence** (`out/dose/hotwall_equivalence.csv`): BYU's published recipe (Sypherd 2019,
338/311 sccm at 750 C, 3.4 s through a 30 cm zone per [`../reactor/`](../reactor/)) gives the gas 1.7 s
at the zone center. This preheater matches that gas at 768 to 786 C (1200 sccm) or 702 to 741 C
(200 sccm), and the full 3.4 s at 779 to 809 C or 725 to 757 C (three mechanisms, four species;
Norinaga-Deutschmann falls inside every range).

### Flow, H2, water, O2, substrate zone and other recipes (CRECK)

- **Flow** (S2): at 750 C, going from 1200 down to 200 sccm (0.83 to 6.2 s within 50 K) raises methane
  25 times (2,971 to 75,500 ppm) and benzene 130 times. At 950 C the flow matters less (methane 1.9
  times).
- **H2 fraction** (S3, 30 % C2H4, Ar balance): at 750 C, more H2 means more hydrogenation and a larger
  radical pool. Going from 0 to 70 % H2 raises ethane from 200 to 34,500 ppm and methane from 35 to
  1,200 ppm. At 900 C, H2 cuts the C4H4/C6H6 ratio and raises methane 20 times. Plata measured taller
  forests with more H2 (terminal height 230, 1,300 and 1,950 um at 0, 0.5 and 0.8 atm).
- **Water** (S4_water): 5 to 2000 ppm passes through unchanged, and the other species do not respond to
  it (within 2 %).
- **O2** (S4_o2, as 1 % O2 in Ar): see "Answer in brief", item 5, and
  [`out/figures/oxygen_fate.png`](out/figures/oxygen_fate.png).
- **Bonaparte's O2 series** (MIT thesis 2009, the direct precedent; `scripts/bonaparte.py`,
  `out/bonaparte_o2.csv`): C2H4/H2/Ar 250/800/400 sccm with 1 % O2/Ar, preheat zones at 770 C in
  Nessim's furnace, both zone lengths. The tallest forests (5 sccm, 34 ppm O2) got about 22 to 26 ppm
  water and 33 to 44 ppm CO at the sample, not the "about 70 ppm" water the thesis estimated from
  complete burning. Water was not measured there, so the published optimum is in O2 flow, not water.
- **Substrate zone** (S5): its time and temperature would matter as much as the preheater for the
  minor species if it were long: benzene changes 0.6 to 23 times for 0.05 to 2 s at 750 C. Run 2's
  cell CFD shows it is short and graded (next section but two).
- **Other recipes** (S7):
  - MIT's cold-wall, "no alkyne" recipe (Giannetto 2023, 650 C substrate) leaves under 2 ppm acetylene
    with the preheater off. This instrument can run the untreated baseline.
  - BYU's infiltration recipe (Ar/C2H4 at 900 C) is dominated by its substrate zone: preheat below 700 C
    changes nothing.

### On run 2's temperature fields (`scripts/cfd_rerun.py`, `out/cfd_rerun/`)

Run 2's `profiles.csv` is now version 1.1: a conjugate OpenFOAM model of gas, quartz and surroundings
with MTI's published wall-profile shape (SHA-256 `f74e70c2…` and the header line are in the output).
On it, 13 cases ran with CRECK (four readings each) and 7 with AramcoMech:

- The time base agrees within 1 to 11 %: run 2's own time within 50 K of the peak, against this
  folder's plug flow on run 2's bulk temperature. The larger differences are at low flow, where the
  reaction changes the number of moles and frozen-composition CFD cannot see it.
- At 750 C, run 2's bulk gas spends 5 to 10 % less time hot than this folder's nominal model and
  carries 0.78 to 0.86 times the methane and 0.68 to 0.81 times the benzene. At 1000 C the two agree
  within 13 %. (Version 0, with an assumed wall, gave 0.4 to 0.6 times at 750 C.)
- Run 2's wall in this folder's heat-transfer model gives 8 to 14 % more methane than the MTI-chart
  nominal: run 2's wall is slightly hotter, but its gas lags the wall more than a Nu 3.66 plug does.
- At 750 C, the centerline gas (twice the mean speed, no diffusion) carries 0.30 to 0.33 times the
  bulk's methane and 0.15 to 0.19 times its benzene. That is the bound without diffusion; run 2's
  parcel tracking (next item) shows that diffusion keeps the spread much narrower.
- **The spread of treatments, from run 2's parcels** (`scripts/tube_rtd.py`,
  [`out/cfd_rerun/tube_rtd.csv`](out/cfd_rerun/tube_rtd.csv)). Run 2 tracked 20,000 molecules through
  its tube field with molecular diffusion and gives percentiles of each one's time with the gas within
  10, 25 and 50 K of the set point (`simulation/cfd/tube/out/exposure_*-medium.json`). A lognormal
  fits the five percentiles within 0.03 in log (σ 0.17 to 0.30) and reproduces run 2's means within
  1 %. Each molecule is given run 2's bulk profile stretched by its time factor, and the results are
  mixed in proportion:

  | Case (CRECK unless noted; ranges over the three windows) | One molecule, 5th / 95th percentile: CH4 | Mixed, tube exit: CH4, C6H6 | Mixed, substrate after 0.2 s: CH4, C6H6 |
  |---|---|---|---|
  | BYU 1200 sccm, 750 C | 0.27 to 0.40 / 2.1 to 2.8 times | 1.06 to 1.13, 1.21 to 1.44 | 1.03 to 1.06, 1.12 to 1.23 |
  | same, AramcoMech 3.0 | 0.20 to 0.32 / 2.7 to 3.9 | 1.15 to 1.32, 1.26 to 1.56 | 1.08 to 1.15, 1.12 to 1.23 |
  | same, Norinaga-Deutschmann | 0.33 to 0.46 / 2.1 to 2.7 | 1.07 to 1.14, 1.29 to 1.64 | 1.04 to 1.08, 1.12 to 1.25 |
  | BYU 600 and 200 sccm, BYU-B 322 sccm (750 C); MIT 598 sccm (650 C) | 0.43 to 0.60 / 1.6 to 2.0 | 1.01 to 1.04, 1.03 to 1.15 | 1.01 to 1.04, 1.03 to 1.13 |
  | BYU 1200 sccm and infiltration 389 sccm, 900 C | 0.60 to 0.74 / 1.25 to 1.44 | 0.98 to 0.99, 0.98 to 0.99 | 0.98 to 0.99, 0.98 to 0.99 |

  Factors are against the plug flow on run 2's bulk temperature (reading A). Treating each molecule
  as its own batch reactor is the segregated limit. Diffusion also mixes radicals and products between
  molecules of different age, which pulls the result toward the plug flow, so the mixed factors are
  upper bounds and 1.00 the lower one. Below 800 C, methane and benzene grow faster than linearly
  with time, so the mix carries a little more than the mean molecule; at 900 C conversion saturates
  and it carries slightly less. **The radial spread moves the gas at the substrate by at most 6 % on
  methane and 23 % on benzene at the nominal case (CRECK), not the factor 3 to 6 of the centerline
  reading.** It does not move the POC-301 threshold (methane 18 times apart between the mechanisms).
- **Run 2's tube sensitivity runs** (`scripts/cfd_variants.py`,
  [`out/cfd_rerun/tube_variants.csv`](out/cfd_rerun/tube_variants.csv); 1200 sccm, 750 C, three
  mechanisms, reading A and the 0.2 s substrate zone). Each run 2 variant's mixing-cup temperature is
  imposed, and each factor is taken against its own reference:

  | Variant (run 2's file) | Against | Time within 50 K | CH4 | C2H2 | C4H6 | C6H6 |
  |---|---|---|---|---|---|---|
  | coarse / fine mesh | medium mesh | 1.000 / 1.000 | 1.001 to 1.002 / 1.000 | 1.001 / 1.000 | 1.001 / 1.000 | 1.002 to 1.003 / 0.999 to 1.000 |
  | wall 0.3 of the rise at the end cap | 0.5 (medium) | 0.97 | 0.89 to 0.92 | 0.94 to 0.98 | 0.93 to 0.95 | 0.85 to 0.86 |
  | wall 0.7 of the rise at the end cap | 0.5 (medium) | 1.09 | 1.13 to 1.19 | 1.03 to 1.08 | 1.07 to 1.10 | 1.22 to 1.25 |
  | MTI's 60 mm uniform zone, Gaussian fall | 0.5 (medium) | 0.82 | 0.60 to 0.70 | 0.77 to 0.87 | 0.73 to 0.82 | 0.52 to 0.57 |
  | 3-D tube, gravity on | 3-D, gravity off | 1.000 | 1.019 to 1.027 | 1.007 to 1.014 | 1.011 to 1.016 | 1.030 to 1.035 |

  Ranges span CRECK, AramcoMech 3.0 and Norinaga. The medium-mesh run reproduces the `profiles.csv`
  reading within 0.05 %. Run 2's wall bracket, from an independent conjugate model, matches this
  folder's own (CRECK, methane: −0.16 / +0.06 decades against −0.15 / +0.10). Buoyancy barely changes
  the mixing-cup temperature, so this plug flow does not see the 1.5 % longer hot time in run 2's age
  field (its section 1.2); adding it at the scaling seen across the wall variants (methane about
  t^1.5 to t^1.9, benzene about t^2.5) puts gravity's whole effect under 6 % on methane and under 10 %
  on benzene. No variant changes a conclusion here.
- Figure: [`out/figures/cfd_readings.png`](out/figures/cfd_readings.png).

### The cell, from run 2's 3-D field (`scripts/cell_exposure.py`, [`out/cell/`](out/cell/))

Run 2's cell model (`simulation/cfd/cell3d/out/summary_base-m4.json`, 1200 sccm, coupon at 750 C)
gives the mean time a parcel spends in each temperature band of the 1.9 L cell: 0.030 s at 700 to
750 C, 0.076 s at 600 to 700 C, 0.097 s at 500 to 600 C, 0.16 s at 400 to 500 C, 0.38 s at 300 to
400 C and about 10 s below 300 C (hold-up 77 s). The gas 1 mm above the coupon is at 670 C (600 to
727 C), 53 s old, and 95 % of it has touched the stage, so the gas at the catalyst carries about the
cell's mean exposure. Here the tube's exit gas is held for each band's time, coolest first, at the
band's midpoint (nominal) or its lower or upper edge (the bracket):

| Preheat (C) | Methane (ppm): tube exit / cell, low to high / flat 0.2 s at 750 C | Benzene (ppm): tube exit / cell / flat 0.2 s |
|---|---|---|
| off | 0 / 0.13 to 3.7 / 78 | 0 / 0.00001 to 0.002 / 0.19 |
| 700 | 73 / 81 to 123 / 391 | 0.18 / 0.21 to 0.34 / 1.6 |
| 750 | 1,677 / 1,724 to 1,973 / 2,971 | 19 / 20 to 25 / 40 |
| 800 | 23,890 / 24,040 to 24,640 / 26,500 | 1,003 / 1,024 to 1,082 / 1,233 |
| 850 | 75,980 / 76,220 to 77,040 / 79,140 | 8,270 / 8,322 to 8,471 / 8,832 |
| 900 | 138,200 / 138,400 to 139,300 / 141,300 | 28,790 / 28,850 to 29,050 / 29,500 |

- CRECK, BYU feed at 1200 sccm. AramcoMech at 750 C: methane 55 / 56 to 69 / 141 ppm.
- The tables above, which use the flat 0.2 s zone, overstate the catalyst's gas at settings of 750 C
  and below: 1.5 to 1.7 times on methane and 1.6 to 2.0 on benzene at 750 C, 3 to 5 and 5 to 8 at
  700 C. At 800 C and above the difference is 20 % or less, because the preheater dominates.
- Run 2's case with a 200 sccm window purge changes these by under 0.01 decades (its exposure times;
  the purge gas's dilution is not modeled).
- Not modeled: surface reactions on the stage and catalyst, and the mixing of old and new gas in the
  stirred cell (small at these conversions, where products grow in proportion to the time hot).
- So the substrate-zone term in the uncertainty budget (0.05 to 2 s: −0.18 to +0.90 decades on
  methane) gives way to a known offset: −0.24 to −0.18 decades on methane at 750 C.
- Figure: [`out/figures/cell_exposure.png`](out/figures/cell_exposure.png).

### Uncertainty budget at 750 C ([`out/uncertainty_750C_1200sccm.csv`](out/uncertainty_750C_1200sccm.csv))

log10 factor on the species at the substrate against CRECK nominal (CH4 2,971, C2H2 524, C2H6 35,366,
C4H4 45, C4H6 4,221, C6H6 40 ppm):

| Source | CH4 | C2H2 | C2H6 | C4H4 | C4H6 | C6H6 |
|---|---|---|---|---|---|---|
| AramcoMech 3.0 | −1.33 | −1.67 | −0.63 | −2.64 | −1.00 | −2.13 |
| ABF | −1.58 | −1.22 | −0.25 | −1.08 | −0.32 | −3.52 |
| Norinaga-Deutschmann | −1.55 | −0.89 | −0.22 | −1.11 | +0.30 | −2.25 |
| wall bracket cold / hot | −0.15 / +0.10 | −0.06 / +0.04 | −0.09 / +0.06 | −0.18 / +0.11 | −0.09 / +0.05 | −0.23 / +0.16 |
| Nu 8 | +0.02 | 0.00 | +0.02 | +0.01 | +0.01 | +0.04 |
| MFC at 25 C | +0.09 | +0.03 | +0.05 | +0.09 | +0.05 | +0.14 |
| substrate zone 0.05 / 2 s (assumed) | −0.18 / +0.90 | −0.07 / +0.34 | −0.10 / +0.45 | −0.20 / +0.83 | −0.10 / +0.38 | −0.24 / +1.37 |
| cell, run 2's 3-D field, bands low / high | −0.24 / −0.18 | −0.11 / −0.09 | −0.13 / −0.09 | −0.28 / −0.22 | −0.13 / −0.10 | −0.30 / −0.22 |
| run 2 field v1.1, bulk | −0.11 | −0.05 | −0.06 | −0.13 | −0.06 | −0.16 |
| radial spread with diffusion (run 2's parcels; segregated limit, 10 K window) | +0.03 | 0.00 | 0.00 | +0.02 | 0.00 | +0.09 |
| run 2 wall beyond the chart: 60 mm Gaussian zone / 0.7 at the cap | −0.16 / +0.06 | −0.06 / +0.01 | −0.09 / +0.04 | −0.18 / +0.05 | −0.09 / +0.03 | −0.24 / +0.10 |
| run 2 mesh (coarse, fine) / 3-D gravity on against off | 0.00 / +0.01 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / +0.01 | 0.00 / 0.00 | 0.00 / +0.01 |

Figure: [`out/figures/uncertainty_750C.png`](out/figures/uncertainty_750C.png). The mechanism dominates
at 750 C and shrinks above 850 C (sweep S1); measuring the gas removes it. The centerline reading of
run 2's field (−0.59 on methane, −0.91 on benzene), listed here before, ignores diffusion and is
replaced by the parcel row.

### Why the mechanisms disagree at 750 C (`scripts/sensitivity.py`, `out/sensitivity/`)

The analysis is a brute-force doubling of each of the 40 most active rates plus the initiation steps,
in an isothermal batch at 750 C for 0.83 s with the BYU feed, for CRECK and AramcoMech (the two with
full C4 chemistry; Norinaga-Deutschmann lacks the first step below). Both put the largest
sensitivities on the same few reactions. Rate constants are compared at 1023 K in the direction of
CRECK's net flux, duplicate reactions summed:

| Reaction (direction of net flux) | d ln(CH4)/d ln k: CRECK / AramcoMech | k_CRECK / k_Aramco |
|---|---|---|
| C2H5 + C2H4 to 1-C4H8 + H (the ethyl + ethylene step) | +1.10 / +1.47 | 2.1 |
| 2 C2H5 to n-C4H10 (ethyl recombination) | −0.79 / −0.87 | not matched (species named differently) |
| 1-C4H8 to C3H5-A + CH3 (1-butene splitting) | +0.67 / +1.08 | 3.8 |
| C2H5 + H2 to C2H6 + H | +0.10 / +0.41 | 1.4 |

Swap test (`out/sensitivity/swap_test_750C.csv`): AramcoMech run with CRECK's rate constants for the
first and third rows moves its methane from 161 to 2,000 ppm (92 % of the log gap to CRECK's 2,510)
and its benzene from 0.40 to 4.8 ppm (57 %). CRECK run with AramcoMech's two moves the other way by
69 % (methane) and 45 % (benzene). The rest of the gap lies in other reactions and in the
thermochemistry, which sets the reverse rates.

- The channel's products are hundreds of ppm at 750 C, easy for GC:
  - 1-butene: 963 (CRECK) against 377 ppm (AramcoMech);
  - n-butane: 441 against 69 ppm;
  - propene: 2,380 against 148 ppm.
- Methane differs 16 times (2,510 against 161 ppm).

### Predictions for POC-301 ([`out/poc301/predictions.csv`](out/poc301/predictions.csv), `scripts/poc301_predictions.py`)

Written before any measurement, for the exit-gas samples proposed in [`HANDOFF.md`](HANDOFF.md)
(section 4): what a gas bag after the tube outlet should hold, by mechanism, with CRECK's cold and hot
wall brackets as the model-input spread. Two of the eight tube samples and the hot-wall sample (ppm):

| Sample | Species | CRECK (wall bracket) | AramcoMech 3.0 | Norinaga-Deutschmann |
|---|---|---|---|---|
| preheat 750 C, 1200 sccm | methane | 1,677 (1,017 to 2,281) | 55 | 44 |
| | propene | 1,809 (1,199 to 2,330) | 53 | 8.7 |
| | acetylene | 414 (337 to 463) | 6.5 | 44 |
| | 1-butene / n-butane | 950 / 348 | 242 / 41 | 3.6 (its one C4H8) / none |
| | 1,3-butadiene | 3,081 (2,264 to 3,677) | 230 | 6,098 |
| preheat 800 C, 1200 sccm | methane | 23,890 (18,130 to 28,260) | 3,701 | 2,463 |
| | benzene | 1,003 (652 to 1,318) | 39 | 50 |
| hot-wall furnace, 750 C, 3.4 s | methane | 31,010 | 6,153 | 2,295 |
| | benzene | 1,281 | 34 | 25 |

- At 750 C and 1200 sccm the mechanisms differ 18 times or more on methane and propene even at
  CRECK's cold bracket. **Methane above about 250 ppm there (the geometric middle of 1,017 and 55)
  favors CRECK's low-temperature chemistry; below it, AramcoMech's or Norinaga-Deutschmann's.**
- 1,3-butadiene separates Norinaga-Deutschmann (about twice CRECK, as on its own data) from AramcoMech
  (under a tenth of CRECK).
- All values are 1 ppm or more where they decide, within reach of a GC-FID. The full table covers 700
  to 850 C at 1200 and 600 sccm.
- These are plug-flow values. The radial spread in the tube (run 2's parcels, segregated limit) raises
  the mixed exit methane at 750 C and 1200 sccm by at most 13 % with CRECK, 32 % with AramcoMech and
  14 % with Norinaga-Deutschmann, so the threshold stands. Sample the whole flow, not one radius.

## What the in-situ gas analysis should watch

| Species | Expected at the substrate (1200 sccm, preheat off → 750 → 850 C, CRECK; AramcoMech lower at 750) | Why | Measurement notes |
|---|---|---|---|
| H2, C2H4 | 42 %, 58 % → 40 %, 55 % → 40 %, 39 % | feed check, conversion | TCD GC; MS m/z 2, 28 (28 overlaps CO and N2) |
| methane | 78 → 2,971 → 79,000 ppm | correlates with growth rate (Plata 2010); largest marker of treatment | GC (FID); MS m/z 16 overlaps O and CH4 fragments |
| ethane | 3,400 → 35,000 → 66,000 ppm | largest product below 800 C (hydrogenation); terminal height correlated with it (Plata 2009) | GC |
| acetylene | 157 → 524 → 7,245 ppm | alkyne hypothesis (Plata 2010) | co-elutes with ethylene on many GC columns (Plata could not measure it) and MS m/z 26 is an ethylene fragment, so FTIR, laser absorption or a resolving GC column |
| propyne, vinylacetylene | 0.3 → 34 → 549 ppm; 0.5 → 45 → 3,711 ppm | alkynes; growth rate linear in vinylacetylene (Plata 2010) | GC-FID |
| 1,3-butadiene, propene | 441 → 4,221 → 21,000 ppm; 104 → 2,791 → 8,963 ppm | chain products; propene discriminates the mechanisms | GC-FID |
| **1-butene, n-butane** | hundreds of ppm at 750 C | pin down the two steps (ethyl + ethylene, 1-butene splitting) behind the mechanism spread | GC-FID |
| benzene (and naphthalene above 800 C) | 0.2 → 40 → 8,800 ppm | aromatics and soot; growth rate linear in benzene (Plata 2010) | GC-FID or MS m/z 78 |
| H2O | as dosed | REQ-305 | hygrometers foul with hydrocarbons (literature/survey.md); MS m/z 18 or a laser hygrometer, after the preheater |
| CO, CO2, O2 | tens to thousands of ppm when O2 is dosed | O2 goes to CO, not water | FTIR or GC with a methanizer; MS cannot separate CO from C2H4 at m/z 28 |

The expected values use the flat 0.2 s substrate zone. With run 2's cell field (above), the "off"
column is essentially the feed (under 4 ppm methane) and the 750 C column is 0.5 to 0.7 times these
for methane and benzene; at 850 C they hold within 10 %.

## Requirement and design implications (proposals; the owners decide)

- **REQ-302 (Rob and Sterling, overview 7a item 1):** the chemistry favors the "revised REQ-302" option.
  - Instead of 1 s of residence, require that the preheater deliver at least BYU's 750 C hot-wall
    treatment at 1200 sccm with a setting of 850 C or less, judged by the measured composition at the
    substrate (POC-301 sampling of both).
  - Hold the setting to within ±2 C: a 10 C error moves methane by 1.6 to 2 times at 750 to 800 C.
  - The MTI furnace and tube as specified meet this on paper (768 to 809 C).
  - The "<200 SCCM" thermal-shock limit is a separate, mechanical question.
- **REQ-305 and IF-14:** making water by burning 1 % O2/Ar in the preheater with ethylene present does
  not set the water at the substrate.
  - Either dose water directly, or burn the O2 in H2 (and inert) before the ethylene joins.
  - Measure water after the preheater either way.
  - Add CO to what the analyzer reads when O2 is dosed.
  - The hazard review should note the CO.
- **A gas-analysis requirement** (new, proposed): sample the gas between the tube outlet and the
  substrate, or at the cell exhaust.
  - Resolve methane, ethane, acetylene, propene, propyne, 1-butene, 1,3-butadiene, vinylacetylene and
    benzene from 10 ppm, plus H2O, CO and CO2.
  - Report at least one composition per run step.
  - This verifies the preheater model and addresses SQ-31's open question of which species matter.
- **POC-301:** add exit-gas sampling (bag or syringe to an off-site GC) at preheat 700, 750, 800 and
  850 C and two flows (1200 and 600 sccm). Five settings bracket the window where the mechanisms
  disagree; the measurement chooses between them and fixes the dose scale.

## Figures and video

All are labeled "simulation". Each figure's numbers are in the CSV/JSON beside it.

| File | What |
|---|---|
| [`out/figures/validation_parity.png`](out/figures/validation_parity.png) | five mechanisms against four data sets, with the validation table's scores |
| [`out/figures/dose_vs_preheat.png`](out/figures/dose_vs_preheat.png) | species leaving the tube against preheat setting, with Plata's measured range |
| [`out/figures/axial_profiles.png`](out/figures/axial_profiles.png) | temperature and species along the gas path at 750 and 900 C |
| [`out/figures/cfd_readings.png`](out/figures/cfd_readings.png) | four readings of run 2's field against flow |
| [`out/figures/cell_exposure.png`](out/figures/cell_exposure.png) | methane and benzene at the catalyst: tube exit, the cell with run 2's graded exposure, the flat 0.2 s zone |
| [`out/figures/uncertainty_750C.png`](out/figures/uncertainty_750C.png) | uncertainty budget at 750 C |
| [`out/figures/oxygen_fate.png`](out/figures/oxygen_fate.png) | where dosed oxygen ends up |
| [`out/animation/preheat_sweep_creck_1200_poster.png`](out/animation/preheat_sweep_creck_1200_poster.png) | poster frame of the video |

**Video** (unlisted, BYU Vertical Cloud Lab channel, for the playlist "Autonomous CNT growth
instrument: design progression"): preheat sweep 500 to 1000 C, YouTube ID `OWF0ltQAbA4`. The MP4 is
not committed; `scripts/animate.py` regenerates it.

## Files

| Path | What it is |
|---|---|
| `scripts/mechanisms.py` | downloads, checks (SHA-256) and converts the mechanisms into `mechanisms/cache/` (gitignored) |
| `scripts/detchem2ck.py` | converts the Norinaga-Deutschmann DETCHEM file to CHEMKIN and Cantera YAML (changes listed in its docstring) |
| `scripts/norinaga_drop_check.py` | effect of the five dropped Norinaga reactions → `out/validation/norinaga_drop_check.json` |
| `scripts/geometry.py`, `scripts/profiles.py` | gas path from the CAD parameters; wall profiles (MTI chart, three brackets); run 2 loader |
| `scripts/pfr.py`, `scripts/species.py` | plug-flow model with wall heat transfer and substrate zone; species names across mechanisms |
| `scripts/validate.py` | V1, V1b, V2, V3, V4 → `out/validation/` |
| `scripts/convergence.py` | step and tolerance study → `out/convergence.json` |
| `scripts/sweeps.py` | S1 to S7 → `out/sweeps/` |
| `scripts/cfd_rerun.py` | run 2's fields → `out/cfd_rerun/` |
| `scripts/cfd_variants.py` | run 2's tube sensitivity runs (mesh, wall shape, gravity) → `out/cfd_rerun/tube_variants.*` |
| `scripts/tube_rtd.py` | the spread of treatments from run 2's parcel times, mixed at the tube exit and at the substrate → `out/cfd_rerun/tube_rtd.*` |
| `scripts/cell_exposure.py` | the cell's graded hot exposure from run 2's 3-D field → `out/cell/` |
| `scripts/poc301_predictions.py` | predicted exit-gas samples for POC-301, three mechanisms → `out/poc301/` |
| `scripts/dose.py` | published treatment range and hot-wall equivalence → `out/dose/` |
| `scripts/sensitivity.py` | sensitivity, shared rate constants and swap test at 750 C → `out/sensitivity/` |
| `scripts/bonaparte.py` | water and CO in Bonaparte's O2 series → `out/bonaparte_o2.csv` |
| `scripts/animate.py`, `scripts/figures.py`, `scripts/style.py` | tracks, video, figures |
| `literature/` | survey, mechanism review, sources and search logs, Pi full-text notes, BibTeX, digitized data |
| `edison/` | the Edison queries (the API key was refused with 403; not run) |
| `HANDOFF.md` | changes for files outside this folder |

## How to regenerate

From a clean runner, at the repository root (about 1 h of wall time on 4 vCPUs; the AramcoMech O2
cases take 17 min):

```bash
export PIP_TIMEOUT=600 PIP_RETRIES=2
python3.12 -m venv /tmp/venv-chem && . /tmp/venv-chem/bin/activate
pip install cantera==3.2.0 numpy==2.5.5 scipy==1.18.1 matplotlib==3.11.2 pandas==3.1.2 imageio-ffmpeg==0.8.2
cd simulation/gas-chemistry/scripts
python mechanisms.py                     # download, check and convert (CRECK, ABF, AramcoMech 3.0, Norinaga)
python validate.py --workers 4           # V1, V1b, V2, V3, V4, five mechanisms
python norinaga_drop_check.py
python convergence.py
python sweeps.py --workers 3             # S1 to S7
python cfd_rerun.py --workers 4          # needs simulation/cfd/out/profiles.csv
python cfd_variants.py --workers 4       # needs simulation/cfd/tube/out/profile_byuA-1200sccm-750C-*.csv
python tube_rtd.py --workers 4           # needs simulation/cfd/tube/out/exposure_*-medium.json
python cell_exposure.py --workers 4      # needs simulation/cfd/cell3d/out/summary_*.json
python poc301_predictions.py --workers 4
python dose.py --rerun
python sensitivity.py
python bonaparte.py
python animate.py --recompute            # tracks and video
python figures.py
cd ../../.. && python .claude/skills/provenance/scripts/manifest.py check simulation/gas-chemistry/out \
    --sources simulation/gas-chemistry/scripts simulation/gas-chemistry/literature/validation_data \
    simulation/cfd/out/profiles.csv simulation/cfd/cell3d/out/summary_base-m4.json \
    simulation/cfd/cell3d/out/summary_purge200-m4.json simulation/cfd/tube/out/profile_byuA-1200sccm-750C-*.csv \
    simulation/cfd/tube/out/exposure_*-medium.json
```

- Ran here with Python 3.12.16, Cantera 3.2.0, numpy 2.5.5, scipy 1.18.1, matplotlib 3.11.2, pandas
  3.1.2 and imageio-ffmpeg 0.8.2 on the 4-vCPU runner, 2026-12-11.
- Rerun `cfd_rerun.py`, then `figures.py`, when run 2 publishes a new version of `profiles.csv`, and
  `cfd_variants.py` and `tube_rtd.py` when it changes its tube sensitivity profiles or parcel statistics.

## Open items

- Not validated on this instrument: POC-301 sampling as above.
- Norinaga-Deutschmann: the published file cannot be integrated as it stands (five reactions dropped,
  see "Mechanisms"); how DETCHEM integrates them is not documented. Its O-free chemistry rules it out
  for the water and O2 cases.
- Rerun on run 2's next `profiles.csv` version and cell cases (done for version 1.1, the base and
  purge cells, its tube mesh, wall-shape and gravity variants, and its parcel statistics). The
  radial-spread estimate stretches run 2's bulk profile per molecule; run 2's per-molecule
  time-temperature histories would replace that assumption. The cell result rests on mean exposure times; run 2's parcel-by-parcel histories
  would test the stirred-cell reading.
- The thermal blocks inside the tube are not modeled.
- The benzene underprediction at 710 to 770 C (all mechanisms) is unexplained. Deposition and wall
  chemistry in Nessim's tube are candidates. The radial spread is unlikely to explain it: in this
  instrument's tube at 1.5 to 5 s near the set point (run 2's parcels, 200 to 600 sccm), it adds at most 15 % to the
  mixed benzene, against the factor of 2.5 to 17 missing in Nessim's similar tube.
- Edison: the queries are in `edison/`; rerun when the API key works.
- Literature: Google Scholar showed a captcha through the Pi, so it was not used. ScienceDirect blocked
  Norinaga 2009 and Ruiz 2007. Searches and access are in [`literature/sources.md`](literature/sources.md)
  and [`literature/sources-pi.md`](literature/sources-pi.md).
