# Run 7 literature survey: carbon infiltration (CVI) of CNT forests

Literature helper A for Run 7 (carbon infiltration model), 2026-12-11, about 05:28 to 07:40 UTC.
The goal is to give the reaction-diffusion model (Thiele modulus, Knudsen and transition diffusion,
pore closure) published numbers for BYU's CI-CNT recipe: substrate 800 to 900 C, about 200 sccm Ar
+ 190 sccm C2H4 (about 49 % C2H4), 1 atm, 30 to 120 min (Wood2011 sec. 3.6). Each number is backed
by a source.

- `data-extract.csv`: one row per number (313 rows). Every row has its unit, conditions, location
  (page, table or section), access tag and a quote of at most 25 words. Rows are cited below as
  X001 and so on.
- `references.bib`: one entry per source, each with a DOI or a stable URL. The `note` field gives
  the access tag and the pages read.
- `sources.md`: every query, with its time, engine, hits and how many results were kept.
- Related work by other helpers, cited here but not duplicated:
  - `pi/notes-pi.md` and `pi/extract-pi.csv`: the lab-Pi helper read Hutchison2010 and Hanna2014 in
    full through IEEE on the BYU network. Those claims are tagged [Pi].
  - `edison/`: the Edison literature queries.

**Tags.** Every claim below carries one of these:

| Tag | Meaning |
|---|---|
| [VF] | I read the cited page or section in the full text. |
| [AO] | Abstract only. |
| [MO] | Metadata only, cited for context. No number rests on it. |
| [D] | My arithmetic on cited values. The inputs are given each time. |
| [Pi] | Read in full by the Pi helper. |

## 1. BYU CI-CNT: forest structure, recipes, rates, uniformity and capping

### 1.1 Recipes

All of the following use a 1-inch (24 to 25 mm inner diameter) quartz tube furnace at about
1 atm. Forests are grown at 750 C from Fe on Al2O3, then infiltrated by raising the temperature
in C2H4.

| Source | Catalyst | Growth | Infiltration | Heights | Tag |
|---|---|---|---|---|---|
| Wood2011 | 30 nm Al2O3 + 4 or 7 nm Fe | 750 C, H2 193 + C2H4 129 sccm, 6 min | 900 C, Ar 199.5 + C2H4 189.9 sccm (C2H4 fraction 0.488), 30 or 120 min | 200 um beams | [VF] X164-X173 |
| Fazio2012 | 4, 7 or 10 nm Fe | 750 C, H2 214 + C2H4 146 sccm, 6 min | Ar 230 sccm ramp to 900 C, then C2H4 214 sccm added (about 0.48), 30 or 120 min | about 200 um | [VF] X179-X184 |
| Hanna2014 | 3 to 10 nm Fe | 750 C, 6 or 40 min | 900 C, C2H4 in Ar (flows not given), 30 or 120 min | n/a | [Pi] PI-015 to PI-018 |
| Jones2013 | n/a | 750 C, H2 218 + C2H4 275 sccm, 30 min | 900 C, C2H4 327 sccm, 30 min | 1 mm cubes | [VF] X223-X224 |
| Sypherd2019 | 40 nm Al2O3 + 4 nm Fe | 750 C, H2 311 + C2H4 338 sccm, 5.5 min | C2H4 338 sccm + H2 311, 396.5 or 492.4 sccm, no Ar; 800/850/900/950 C; 10/25/45/70 min; also 850 C for 150 min | beams 0.2 x 6 mm, 300 to 425 um tall | [VF] X001-X014 |
| Noyce2019 | 30 nm Al2O3 + 4 or 7 nm Fe | 750 C, H2 230 + C2H4 230 sccm, 1 to 10 min | 900 C, same H2 230 + C2H4 230 sccm, 1 to 18 min | 50 to 500 um | [VF] X203-X204 |
| Morco2022 | 30-40 nm Al2O3 + 4 nm Fe | 750 C, H2 235.5 + C2H4 249.3 + Ar 220.6 sccm | 900 C, 16 min | 63 um (1 min), 389 um (10 min) | [VF] X216-X222 |
| Bowden2023 | n/a | 1 min growth on Ti6Al4V | 900 C, H2 + C2H4, 2 to 15.5 min | short | [VF] X211-X214 |
| Roberts2026 | n/a | posts 40 um diameter, 294 to 710 um tall | 900 C, C2H4 337 + H2 310 sccm, 15 or 30 s | 294 to 710 um | [VF] X205-X208 |

Two recipe families appear:

- **Ar + C2H4 with no H2** (Wood, Fazio, Hanna): this is the recipe the Run 7 brief names.
- **H2 + C2H4 at C2H4 fractions of 0.41 to 0.52** (Sypherd, Noyce, Roberts, and probably Bowden
  and Morco).

The H2 in the second family lowers the PyC rate twice over, through dilution and through surface
inhibition (sec. 3). A model fitted to one family has to carry the H2 term to predict the other.

Sypherd's quoted "velocities" (0.0115 and 0.0125 m/s) are the standard-condition flows divided by
the tube cross-section [VF] X005-X006. They are not the gas speed at 900 C, which is about 4.3
times higher [D].

### 1.2 As-grown forest structure

- **Tube diameter:** 7.5 nm mean, 1.6 nm standard deviation, 322 tubes, measured 1 um above the
  base of 294 to 710 um posts [VF] Roberts2026 X205.
  - Brown2014 assumed 15 nm without measuring it [VF] X226.
- **Areal density:** 89 to 152 tubes per um² for 4 nm Fe and 70 to 139 per um² for 7 nm Fe, from
  FIB cross-sections [VF] Noyce2019 X193-X194.
  - With a hexagonal packing model, nearest-neighbor spacing is 87 to 114 nm (4 nm Fe) and 91 to
    128 nm (7 nm Fe) [VF] X195-X196.
  - Thicker Fe gives less dense forests [VF] Fazio2012 X186, [Pi] PI-022.
- **Volume fraction:** combining the two above gives an outer-envelope CNT volume fraction of
  0.31 % to 0.67 %, central value 0.44 % at 1.0e14 per m² [D].
  - For comparison, MIT ethylene forests are 8 nm tubes at about 1 vol %, spacing about 78 nm
    [VF] Stein2013sdm X280-X282.
- **Cross-check from the infiltrated densities:** Sypherd's high-density rows (above 900 kg/m3)
  imply 6e9 to 1e10 tubes per cm² if each coated tube is solid carbon at 1800 kg/m3 [D] X267.
  That is consistent with Noyce.
- **As-grown density:** 0.009 g/cm3, that is 9 kg/m3 [Pi] Hutchison2010 PI-001. Noyce's
  uninfiltrated cantilevers are below 100 kg/m3 [VF] X199.
  - A 0.44 % envelope fraction gives roughly 4 to 9 kg/m3 if the multiwall tubes are 50 to 100 %
    solid at an assumed 2000 kg/m3 [D], which agrees with Hutchison.
- **Height:** forests grow at about 1 um/s initially [Pi] PI-003 and reach 50 to 500 um in 1 to
  10 min [VF] Noyce2019 X204. Morco measured 63 ± 14 um at 1 min and 389 ± 61 um at 10 min
  [VF] X217-X218.
- **Disagreement, spacing:** Hutchison2010's composite model uses a 600 nm average spacing at 1 %
  volume fraction [Pi] PI-010 to PI-011.
  - A 1 % envelope fraction of 7.5 nm tubes gives about 71 nm hexagonal spacing [D], so the 600 nm
    figure does not describe the same structure.
  - Noyce's FIB counts are the direct measurement, so use them.

### 1.3 Coating growth and density against time

All at 900 C unless stated:

| Source | Conditions | Observation | Radial rate (nm/s) [D] |
|---|---|---|---|
| Roberts2026 | C2H4 337 + H2 310, 1 um above the base of tall posts | 7.5 nm (0 s), 10.2 nm (15 s), 22.6 nm (30 s) [VF] X205-X207 | 0.25 over 30 s [D] X263 |
| Noyce2019 | H2 230 + C2H4 230 | coated radius about 10 nm at 1 min, above 20 nm at 6 min [VF] X197-X198 | 0.1 (0 to 1 min), 0.03 (1 to 6 min) [D] X264 |
| Bowden2023 | H2 + C2H4, short forests on Ti6Al4V | final diameters 50, 150, 250, 350 nm at 2, 8, 12, 15.5 min [VF] X211-X214 | 0.14 to 0.24 [D] X262 |
| Morco2022 | 16 min | top-surface CI-CNTs 216 to 248 nm across, 8.0 to 10.35 per um² [VF] X220-X221 | about 0.11 (top surface) [D] |
| Bowden2025 | recipe of its ref. 10 | final diameter about 150 nm [VF] X229 | n/a |
| Sypherd2019 | H2 311 + C2H4 338, 25 min, 800/850/900 C | Table 2.1 mean diameters 39.7, 92.0, 110.9 nm [VF] | 0.011, 0.028, 0.034 [D] X265 |
| Sypherd2019 | 850 C, H2 311, 150 min | 104.9 nm, 1278 kg/m3, E 17.5 GPa [VF] Table 2.1 | 0.005 over 150 min [D] |

What the table shows:

- **Early rates are fast and slow down.** Near the base of tall posts the radial rate is 0.25 nm/s
  over the first 30 s (Roberts). Noyce's rate falls about threefold after the first minute.
  Sypherd's 25-min means are about ten times lower than the early rates. This is what a forest
  does when the interior starves, or when a cap or skin forms.
- **Density against time:**
  - Noyce's cantilevers go from below 100 to above 1000 kg/m3 over 0 to 18 min, reaching half
    their maximum at about 6 min [VF] X199-X200. Measured density matches the density computed
    from tube count and coated radius to within 15 % over 1 to 6 min [VF] X201. That match supports
    a uniform-coating (geometric) model of the early stage.
  - Sypherd's Table 2.1, H2 311 sccm [VF] X016-X147:
    - 850 C: 74, 473, 1158, 660 kg/m3 at 10, 25, 45, 70 min.
    - 900 C: 202, 978, 1117, 711 kg/m3 at the same times.
    - 950 C: 395 (10 min), 1198 (25 min), 1252 (45 min) kg/m3.
    - The highest density measured is 1278 kg/m3, at 850 C after 150 min.
- **Coating thickness near the base:** 68 nm at 950 C and 45 min, with a cap, against 121 nm at
  850 C and 45 min with no cap [VF] Sypherd2019 X149-X150. The colder, uncapped run coated the
  bottom of the beam more.
- **Top-surface morphology:** the top surface of an infiltrated forest has about 10 posts per um²
  of about 230 nm [VF] Morco2022. That is roughly ten times fewer and much thicker than the
  as-grown tubes, which reads as a top crust where coated tubes merge. Bowden's 350 nm diameters
  at 15.5 min are likewise larger than the as-grown spacing. Short forests (1 min growth) on
  Ti6Al4V are probably sparser than Noyce's.

### 1.4 Uniformity and capping: conditions and observations

- **900 C, Ar + C2H4 (Wood recipe), 200 um beams:**
  - SEM shows an amorphous-carbon cap sealing the beams at 30 min and at 120 min.
  - The modulus does not differ between 30 and 120 min, which the authors attribute to the cap.
  - At 800 C for 120 min there is no cap but much less infiltrated material.
  - Deposition from C2H4 "begins" at about 800 C in this furnace.
  - [VF] Wood2011 X174-X177.
- **Same recipe family, Fazio:** fracture surfaces after 30 and 120 min at 900 C show voids
  "fairly uniform", not completely filled [VF] Fazio2012 X185. Moduli are 4.1 to 15.7 GPa.
  - 4 nm Fe does not stiffen from 30 to 120 min (8.66 and 7.43 GPa).
  - 10 nm Fe stiffens from 4.1 to 15.7 GPa [VF] X187-X192.
  - Hanna2014 reads the same pattern as complete infiltration of 4 nm Fe forests within 30 min,
    and incomplete infiltration of 10 nm Fe forests at 30 min [Pi] PI-020 to PI-022. That is an
    inference from mechanics, not a measured profile.
- **H2 + C2H4 (Sypherd), 300 to 425 um beams:**
  - Caps appear at 900 and 950 C at the longer times, but not at 850 C after 45 min [VF] X151.
  - At 900 C, strength plateaus at 100 to 140 MPa and properties stop improving after about
    25 min [VF] X152-X153.
  - Below about 500 kg/m3 the modulus stays under about 1 GPa [VF] X155.
  - The 800 C, 10 min beams (all H2 levels) were too weak to release, and 950 C at 70 min
    (H2 311 and 396.5) flashed carbon onto the substrate [VF] X148.
  - The best properties come from 850 C for 150 min [VF] X154.
- **Cap geometry:** the cap covers three faces (top and two sides; the substrate seals the
  bottom), and the top cap is about twice as thick as the sidewalls [VF] Snow2020 X160-X161.
  - Porosity rises with H2 flow and falls with temperature [VF] X162-X163.
- **Large samples:** 1 mm cubes are not fully penetrated at 900 C after 30 min [VF] Jones2013
  X225.
- **Other fillers in BYU forests:**
  - Si LPCVD at 580 C and 200 mTorr fills only the top 20 um solidly unless 3 um vapor-access holes
    are patterned. With the holes, forests up to 200 um fill from top to bottom [Pi] PI-004 to
    PI-008.
  - W ALD at about 1 Torr leaves a top-to-bottom gradient in 100 to 400 um forests [VF] Brown2014
    X227.
- **Furnace non-uniformity:** the 25 cm x 2.5 cm tube "results in significant temperature and gas
  composition gradients" [VF] Roberts2026 X210. Sample position matters, and the tube itself should
  be modeled, not only the forest.

## 2. Other carbon CVI of aligned CNT arrays and sheets

Most of this literature is behind publishers that blocked the runner, and the Pi met captchas
there.

- **NC State (Bradford group):** CVD carbon on aligned MWCNT sheets with annealing [MO]
  Faraji2014, radial growth by cyclic deposition [MO] Faraji2017, and aligned CNT/carbon matrix
  composites [MO] Zhou2014. No number from these is used.
- **ALD as a transport analog:**
  - Al2O3 ALD coats 1.5 mm tall arrays conformally from base to tip, but uniform through the
    thickness only when sample orientation and mounting are controlled [AO] Stano2014 X288.
  - ALD on low-density forests gives E proportional to density^2.8, from 14 MPa to 20 GPa
    [AO] BrielandShoultz2014 X287.
  - The ALD-on-forest study with measured transport parameters (Szmyt2021) is the most useful
    quantitative analog; see sec. 4.
- **Methane CVI of aligned CNT films at 950 C:** density goes from 0.4 to 1.4 g/cm3 [AO]
  Manocha2009 X298. The starting density is far above BYU's, because the film was purified and
  densified first.
- **MIT:** aligned CNT/carbon matrix composites made by resin pyrolysis, not CVI [MO]
  SteinWardle2014.

## 3. Pyrolytic carbon kinetics from ethylene

### 3.1 The rate law that is usable now

Li2008 Table 1 [VF], reproduced independently in ZieglerDevin2015 Table 1 [VF] X245:

- **Per-area rate:**

  r = k_i f_i [species]

  with Arrhenius k_i in m/s and the hydrogen-inhibition factor

  f_i = K_i / (K_i + [H2]/[species])

- **Volume rate:**

  R_C = S_v (K6 [C2H4] + K7 [C2H2] + K8 [C6H6]), where K_i = k_i f_i

  [VF] Li2008 p. 10, X242.

The constants [VF] X230-X241:

| Species | A (m/s) | Ea (kJ/mol) | k at 1368 K (m/s) | K (H2 inhibition) |
|---|---|---|---|---|
| C2H4 | 72.4 | 155.0 | 8.74e-5 | 1.104 |
| C2H2 | 13.5 | 126.0 | 2.09e-4 | 3.269 |
| C6H6 | 4.71e5 | 217.0 | 2.44e-3 | 0.5887 |

Rate constants at the instrument's temperatures (inhibition factor not applied) [D]:

| T (C) | k_C2H4 (m/s) | k_C2H2 (m/s) | k_C6H6 (m/s) | Rows |
|---|---|---|---|---|
| 800 | 2.07e-6 | 9.94e-6 | 1.29e-5 | X250, X306-X307 |
| 850 | 4.48e-6 | 1.86e-5 | 3.81e-5 | X253, X308-X309 |
| 900 | 9.08e-6 | 3.31e-5 | 1.02e-4 | X256, X310-X311 |
| 950 | 1.74e-5 | 5.61e-5 | 2.55e-4 | X259, X312-X313 |

Caveats:

- **Fitting conditions.** The constants were fitted at 900 C and 15 kPa with residence times up to
  about 1.6 s [VF] X243, and tested on felts with 7.1 % and 14.2 % fiber volume fractions [VF] X244.
  BYU runs at 101 kPa with a hot-zone residence time of about 2.4 s (Sypherd flows) to 4.5 s
  (Wood flows), computed for a 25 cm hot zone [D].
- **Gas-phase maturation.** Maturation to C2H2 and aromatics should be larger at BYU conditions
  than in Li's fit range. With the C2H2 and C6H6 terms it raises the rate downstream. The tube
  model therefore needs at least a lumped gas-phase scheme, or an effective k fitted per furnace
  position.
- **Units ambiguity.** The text I read does not settle whether r counts moles of the precursor or
  moles of carbon. For C2H4 the two readings differ by a factor of 2. The predictions below assume
  2 C per C2H4; halve them for the per-carbon reading.
- **Mechanism of inhibition.** H abstraction by H2 deactivates radical surface sites [VF]
  ZieglerDevin2015 X246.

### 3.2 Comparison with BYU's observed rates

I converted the Li rate for the inlet gas (no depletion, no H2 from the reaction) into a radial
growth rate, assuming PyC at 1800 kg/m3 [D] X251-X261:

| T (C) | Wood Ar + C2H4 recipe (f = 1) | Sypherd H2 311 recipe (f = 0.545) |
|---|---|---|
| 800 | 0.153 nm/s | 0.089 nm/s |
| 850 | 0.316 nm/s | 0.184 nm/s |
| 900 | 0.614 nm/s | 0.358 nm/s |
| 950 | 1.128 nm/s | 0.657 nm/s |

Against the observed 900 C rates for the H2 recipes:

- Roberts' 0.25 nm/s near the base in the first 30 s is 0.7 times the prediction.
- Bowden's 0.14 to 0.24 nm/s is 0.4 to 0.7 times.
- Noyce's 0.1 nm/s in the first minute is 0.3 times.

**Li's kinetics land within a factor of about 1.4 to 3.6 of BYU's earliest observations, with no
fitting.** The per-carbon reading (half the prediction, 0.18 nm/s for the H2 recipe at 900 C)
would bracket Roberts and Bowden. That is suggestive, not proof.

Sypherd's 25-min means are about 10 times below the prediction. This is the transport-limited or
capped regime that the model must reproduce.

### 3.3 Activation energy and hydrogen

- **Activation energy:**
  - Li2008 gives 155 kJ/mol for C2H4 [VF].
  - Sypherd's 25-min diameters give an apparent 190 kJ/mol between 800 and 850 C [D] X266, but the
    rate barely rises from 850 to 900 C. That fits a shift to diffusion control, which roughly
    halves the apparent Ea.
  - Propane CVI of carbon foams in an in-situ microbalance shows 200 to 350 kJ/mol, rising with
    pressure (2 to 8 kPa) [VF] Chollon2013 X247. That is a different precursor, so use it only to
    bound sensitivity.
- **H2 effect:**
  - For Sypherd's three H2 levels (311, 396.5 and 492.4 sccm with 338 sccm C2H4), the inlet
    C2H4 fraction is 0.52, 0.46 and 0.41, f is 0.545, 0.485 and 0.431, and the product falls
    1 : 0.79 : 0.62 [D].
  - That is a testable prediction against Table 2.1, which shows slower densification at higher
    H2 (at 850 C and 25 min: 473, 184 and 220 kg/m3) [VF] X016-X147.
  - Snow2020 states that porosity rises with H2 [VF] X162.
  - In the Ar + C2H4 recipe, f starts at 1 in the inlet gas. Deposition (C2H4 to 2 C + 2 H2)
    releases H2 inside the forest, so inhibition grows with depth even without H2 in the feed [D].
- **The Hüttinger school** (Becker and Hüttinger 1998, parts II and V; Benzinger1996;
  NorinagaHuttinger2003; Huttinger1998; NorinagaDeutschmann2007) is the origin of the
  surface-to-volume ("A/V") effect, the maturation sequence and the H2-inhibition form above. I
  could not read these, so they are tagged [MO] and no number here comes from them.

## 4. CVI theory: transport in a forest

### 4.1 Frameworks

- **Reaction-diffusion with a Thiele modulus:**
  - [MO] Middleman1989 and [MO] GuptaEvans1991.
  - Ofori and Sotirchos find an optimal pressure, with low pressure lengthening processing time
    [AO] OforiSotirchos1996 X275.
  - Currier's random-overlap yarn model: uniform layers grow on randomly placed fibers until the
    cylinders overlap. It is analytic when reaction-limited and numeric when diffusion-limited
    [AO] Currier1990 X299. Run 7 already uses this structure.
- **Percolation of the void phase:**
  - Random overlapping fibers: porosity threshold 0.04 in 3-D and 0.11 for 2-D (axes perpendicular
    to one direction) [AO] TomadakisSotirchos1991a X268-X269.
  - Fully penetrable cylinders: 0.095 [AO] MelkoteJensen1989 X270.
  - None of these is the threshold for parallel cylinders, which is what a forest is. There the
    vertical channels between touching tubes stay open until they fill, so "closure" happens
    sideways first.
  - Hexagonally packed parallel cylinders that touch leave 9.3 % void in vertical triangular
    channels [D]. That is close to Noyce's lowest void fraction, 8 % [VF] X202.
- **Tortuosity and diffusivity:**
  - Ordinary-regime tortuosity is about 1/porosity for random cylinders, and the transition regime
    spans Kn 0.5 to 100 [AO] MelkoteJensen1992 X271-X272.
  - The Bosanquet (reciprocal-additivity) formula works well except parallel to the fibers of a
    unidirectional structure [AO] TomadakisSotirchos1993 X273, which is exactly the
    gas-to-substrate direction in a forest.
  - In the Knudsen regime, non-overlapping parallel fibers give a lower diffusivity parallel and a
    higher one perpendicular than overlapping fibers at the same porosity [AO]
    TomadakisSotirchos1991b X274.
  - Random-walk values for parallel fibers exist [AO] TomadakisSotirchos1993jcp X300. The fitted
    constants of the Tomadakis-Sotirchos tortuosity correlation could not be verified, so none
    are given here. The model should compute D_eff from its own geometry, or treat tortuosity
    along the tubes as about 1 and flag it.
- **Random fiber geometry, closed form** [VF] Szmyt2021 eqs. 33-35, X276-X278:
  - porosity: epsilon = exp(-sigma pi d²/4)
  - surface per volume: alpha = sigma pi d epsilon
  - pore surface per pore volume: s = alpha/epsilon = sigma pi d

  Here sigma is fiber length per volume and d the fiber diameter. The Knudsen number is
  Kn = lambda_bulk/lambda_wall [VF] eq. 5, X279.

### 4.2 A measured CNT-forest transport analog

Szmyt2021 Table 3 [VF] X302-X305 characterized a CNT forest before and after alumina ALD:

| Parameter | d = 13.79 nm | d = 27.10 nm |
|---|---|---|
| Surface to volume alpha (um²/um³) | 18.7 | 30.1 |
| Porosity | 0.933 | 0.766 |
| Mean flight path between wall collisions (um) | 0.247 | 0.126 |
| Knudsen diffusivity of TMA (cm²/s) | 0.315 | 0.160 |

Its forest is about 4.6e14 tube length per m³ [D], about 4.6 times BYU's tube density. That forest
is a ready-made check on any D_K the model computes.

### 4.3 Regime of the BYU forest

These are my estimates [D]:

- The mean flight length between wall collisions is 4 epsilon / S_v, a stereological identity for
  isotropic molecular directions.
- For aligned tubes at 1.0e14 per m², it falls from about 1.7 um (as grown, 7.5 nm) to 0.62 um
  (20 nm), 0.2 um (50 nm) and 0.05 um (90 nm).
- The C2H4 mean free path at 900 C and 1 atm is about 0.2 um, using a kinetic diameter of about
  0.4 nm (a textbook value, not from these sources).
- So Kn rises from about 0.1 to about 4 during infiltration. **The model must use transition
  (Bosanquet-type) diffusion.** Neither the molecular nor the Knudsen limit alone will do.

As a rough check:

- At the start, the Thiele modulus of a 300 um forest at 900 C is well below 1. The geometry and
  kinetics above give phi about 0.06, using a textbook binary diffusivity of order 1e-4 to 1e-3
  m²/s at 900 C.
- It approaches about 1.5 near d = 90 nm.

That matches the observations: uniform early coating that agrees with a geometric model (Noyce),
then starving and capping late (Sypherd, Wood). Run 7's solver should reproduce this; the
estimate only shows the literature is self-consistent.

**Brown2014's mean-free-path rule** prints lambda·P = 5e-5 Torr·cm [VF] X228. The PDF renders the
micro sign as "m", so its "0.5 mm" reads 0.5 um. A common textbook value for air near room
temperature is about 5e-3 Torr·cm, so do not reuse Brown's rule without checking it.

## 5. Forest structure beyond BYU

- **Packing models:**
  - Measured inter-CNT spacing departs from the hexagonal assumption by about 13 %, and the
    coordination number rises with volume fraction [AO] SteinWardle2013 X283.
  - Neglecting waviness errs by more than 10 %, and hexagonal close packing is valid only above
    about 40 % volume fraction [AO] SteinWardle2016 X284-X285.
  - For BYU's 0.3 to 0.7 % forests, the hexagonal nearest-neighbor spacing is a convenience, not
    the real structure. Waviness and bundling matter more than the lattice.
- **Higher-density forests** reach at least 1e13 per cm² [AO] Esconjauregui2010 X286, three orders
  of magnitude denser than BYU.
- **Growth regime:** MWCNT arrays usually grow free of feedstock-diffusion resistance [AO]
  Xiang2008 X289. Growth rate is proportional to C2H4 and falls with H2 [AO] In2011 X291. Growth
  reaches about 30 um/min near 750 Torr [AO] Stadermann2009 X290. These bear on the growth stage,
  not on infiltration.

## 6. In-situ mass measurement

- **Chollon2013 [VF] X248-X249:** a Setaram B92 microbalance weighed 10 mm x 10 mm foam cylinders
  during propane CVI. The weight gain was linear at 2 kPa at all temperatures, and at 5 kPa below
  1050 C. It is the closest published template for an in-situ infiltration balance.
- **TEOM:** sensitivity below 1 ug during MWCNT CCVD, with linear uptake for arrays on Si(100)
  [AO] Svrcek2006 X292-X293. A steady-state growth Ea of about 100 kJ/mol has been measured by
  TEOM [AO] LeNormand2009 X294.
- **Marker layers:** interrupt carbon CVI and deposit thin SiC layers, then section the sample to
  map infiltration against position and time [AO] Lackey1995 X301. A gas-switching version could
  give ex-situ depth profiles to validate the model.
- **Mass budget for the instrument [D]:**
  - A 1 cm² x 300 um forest weighs about 0.3 mg as grown and about 36 mg at 1200 kg/m3. One
    6 x 0.2 x 0.3 mm beam weighs about 0.43 mg at 1200 kg/m3.
  - Planar PyC on a 1 cm² chip (both faces) at 0.3 nm/s for 30 min adds about 0.19 mg.
  - So the substrate deposit is comparable to the forest's early gain, and a blank-chip run (or a
    masked reference) is needed to subtract it.

## 7. Disagreements, inconsistencies and gaps

1. **Radial rates at 900 C differ about tenfold across BYU sources:** 0.25 nm/s for Roberts in the
   first 30 s, against 0.034 nm/s for Sypherd's 25-min mean. Time, forest height, H2 fraction and
   measurement position all differ. These are not conflicting measurements; they are different
   points of one transport-limited process.
2. **Sypherd: modulus and run times.**
   - The abstract's best modulus is 20.4 GPa and strength 289.8 MPa, but the Table 2.1 row
     average for the same condition is 17.5 GPa [VF] X154.
   - The run time is 70 min in sec. 1.3 and Table 2.1, but 75 min in sec. 2.1.3 [VF] X014.
3. **Sypherd: density falls at 70 min.** Density drops from 45 to 70 min at 850 and 900 C at every
   H2 level (for example 1158 to 660 kg/m3) [VF] Table 2.1.
   - Infiltration cannot remove mass, so this is a batch or measurement effect. It could come from
     forest density, or from the volume of a capped hollow beam.
   - Do not fit kinetics to the 70-min points without that caveat.
   - Table 2.1 diameters are also non-monotonic (900 C, H2 492.4: 115.8, 82.3 and 43.9 nm at
     25, 45 and 70 min).
4. **Noyce2019:** a void fraction of 8 to 92 % against bulk density from below 100 to above
   1000 kg/m3 implies a solid density of about 1100 to 1250 kg/m3, lower than the 1800 kg/m3 Snow
   assumed [VF] X199, X202. Either the coating is less dense, or the two ranges use different
   samples.
5. **Morco2022** prints the CI-CNT diameter in um, but the values (216 to 248) are nm [VF] X221.
6. **Hutchison2010** uses 600 nm spacing at 1 % volume fraction, inconsistent with 7.5 nm tubes
   (sec. 1.2) [Pi].
7. **PyC density has never been measured for BYU CI-CNT.**
   - Snow2020 assumed 1800 kg/m3 and 15 GPa [VF] X158-X159.
   - The only hard bound is that the solid density must be at least 1278 kg/m3, the highest bulk
     density measured (Sypherd, 850 C, 150 min).
8. **"Hancock 2025" was not found.** The 2025 BYU CI-CNT paper is Bowden2025 (Nanomaterials).
9. **Li2008's rate basis** (per molecule or per carbon atom) is unresolved in the text I read
   (factor 2).

## 8. Not obtained (for the Pi helper or a later run)

- **BYU ScholarsArchive PDFs** that return 403 to the runner and have no archived copy:
  - Song 2011 dissertation (silicon infiltration model). The CORE copy was an HTML page.
  - Fagergren MS thesis (Raman and density against stiffness).
  - Lund 2019.
  - Stevens 2018 facpub.
  - D. Jensen 2012.
  - JUR 2009 (Wood and Vanfleet).
- **Fig. 3c data** of Noyce2019, density against time; digitizing it would give the best
  early-time series.
- **Bradford-group full texts:** Faraji2014, Faraji2017, Zhou2014, Stano2014.
- **Hüttinger-school PyC kinetics:** Becker and Hüttinger 1998 parts I to V, Norinaga and
  Hüttinger 2003, Benzinger 1996. These would settle the per-carbon question and the S/V effect for
  ethylene at 1 atm.
- **CVI theory full texts:**
  - Tomadakis and Sotirchos 1991 and 1993 (tortuosity correlation constants).
  - Middleman 1989.
  - Gupta and Evans 1991.
  - Melkote and Jensen 1989 and 1992.
- **Forest structure:** SteinWardle2013, 2014 and 2016 full texts, and BrielandShoultz2014.

## 9. What the model should use

| Quantity | Recommended | Range to carry | Basis |
|---|---|---|---|
| CNT outer diameter, as grown | 7.5 nm | 5.9 to 9.1 nm (±1 standard deviation); 15 nm as an outlier test | Roberts2026 [VF] X205 |
| Areal tube density | 1.0e14 per m² (1.0e10 per cm²) | 0.70 to 1.52e14 per m² (4 nm Fe); lower for thicker Fe | Noyce2019 [VF] X193-X194; Sypherd-derived 0.6 to 1.0e14 [D] X267 |
| Nearest-neighbor spacing (hexagonal) | 107 nm | 87 to 128 nm | Noyce2019 [VF] X195-X196 |
| CNT volume fraction (outer envelope) | 0.44 % | 0.31 to 0.67 %; MIT forests about 1 % | [D] from the two rows above; Stein2013sdm [VF] X281 |
| As-grown forest density | about 9 kg/m3 | 5 to 100 kg/m3 | Hutchison2010 [Pi] PI-001; Noyce2019 [VF] X199 |
| Forest height | 300 to 425 um (Sypherd beams) or 200 um (Wood, Fazio) | 50 to 710 um | X008-X009, X173, X184, X204-X205 |
| k_C2H4(T), first order in C2H4 | 72.4 exp(-155 kJ/mol / RT) m/s, times f = 1.104/(1.104 + [H2]/[C2H4]) | factor 0.3 to 1.5 for fitting; factor 2 for the per-carbon ambiguity | Li2008 [VF] X230-X233 |
| k_C2H4 at 800, 850, 900, 950 C | 2.07e-6, 4.48e-6, 9.08e-6, 1.74e-5 m/s | same | [D] X250, X253, X256, X259 |
| Matured species | k_C2H2 = 13.5 exp(-126 kJ/mol / RT) with K = 3.269; k_C6H6 = 4.71e5 exp(-217 kJ/mol / RT) with K = 0.5887 | 800 to 950 C values: X306-X313 | Li2008 [VF] X234-X241 |
| Activation energy (C2H4) | 155 kJ/mol | 130 to 220 kJ/mol; BYU apparent 190 kJ/mol at 800 to 850 C | Li2008 [VF]; Sypherd [D] X266 |
| H2 effect | f above; also count H2 released by deposition (2 H2 per C2H4) | K from 0.5 to 2 for sensitivity | Li2008 [VF] X233; ZieglerDevin2015 [VF] X246 |
| Target early radial rate at 900 C (validation) | 0.25 nm/s near the base in the first 30 s (H2 310 + C2H4 337) | 0.1 to 0.25 nm/s in the first minutes | Roberts2026, Noyce2019, Bowden2023 [VF] plus [D] |
| PyC density | 1800 kg/m3 (assumed, not measured) | 1300 to 2100 kg/m3; lower bound 1278 kg/m3 measured | Snow2020 [VF] X158; Sypherd Table 2.1 [VF] |
| Transport regime | transition; Bosanquet with a flag on the axial direction | Kn about 0.1 to 4 over the run | MelkoteJensen1992 [AO]; TomadakisSotirchos1993 [AO]; [D] sec. 4.3 |
| Wall flight length | 4 epsilon / S_v | check against Szmyt's measured 0.247 and 0.126 um | Szmyt2021 [VF] X305 |
| Closure | sideways first; vertical channels at 9.3 % void when hexagonal tubes touch | residual void 8 % (Noyce) to about 29 % (Sypherd's 1278 kg/m3 if PyC is 1800 kg/m3) | [D]; Noyce2019 [VF] X202 |

**Observed uniformity and capping, as validation cases:**

- **900 C, Ar + C2H4 (0.49), 200 um beams:** capped and effectively done by 30 min, with no further
  stiffening by 120 min [VF] Wood2011. Voids are fairly uniform [VF] Fazio2012. Thick-Fe (sparse)
  forests are still infiltrating at 30 min [VF] Fazio2012, [Pi] Hanna2014.
- **900 to 950 C, H2 + C2H4 (0.41 to 0.52), 300 to 425 um beams:** caps at the longer times, with
  properties plateauing after about 25 min at 900 C. At 950 C and 45 min the coating is 68 nm near
  the base [VF] Sypherd2019.
- **850 C, H2 311, 45 min:** no cap, 121 nm near the base. The best properties come at 150 min
  (1278 kg/m3, E 17.5 to 20.4 GPa) [VF] Sypherd2019.
- **800 C:** slow, with no cap after 120 min in Ar + C2H4 [VF] Wood2011. 10 min is too little to
  release beams [VF] Sypherd2019.
- **1 mm cubes at 900 C for 30 min:** not fully infiltrated [VF] Jones2013.
- **Time series for fitting:**
  - Roberts2026: diameter at 0, 15 and 30 s near the base.
  - Noyce2019: density against time, half the maximum at 6 min, within 15 % of the geometric
    model.
  - Bowden2023: diameter against time.
  - Sypherd2019 Table 2.1: density and diameter against T, H2 and t. Treat the 70-min points with
    caution.
