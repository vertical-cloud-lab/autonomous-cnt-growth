# Literature survey: viewport purge, cold-wall heat loss and carbon fouling in the growth cell

Run 2 (reactor CFD), helper survey. Date 2026-12-11. Queries, engines and how each text was
obtained: [`sources-cell-purge.md`](sources-cell-purge.md). BibTeX (DOI on every entry):
[`references-cell-purge.bib`](references-cell-purge.bib). Patents and vendor pages have no DOI and
are listed in the sources file only.

**Tags.** `verified-full-text` means the claim was checked against the full text (open access) at the
page or section given. `abstract-only` means only the abstract (OpenAlex) was read. `patent-text`
means the granted patent's text was read on Google Patents and the quoted phrase was found in it.
`vendor-page` means a vendor product page (via a web search summary, not checked line by line).
`derived` means our own calculation from textbook transport relations, not a literature value.

**The cell, for reference.** Water-cooled 4.5 in. ConFlat six-way cross (bore about 60 mm, arms
105 mm center to flange). A 20.5 mm ID quartz tube from the preheat furnace ends 10 mm upstream of a
44 x 32 mm quartz carrier holding a 20 x 20 mm Si coupon on a 1 in. radiative button heater at 550 to
950 °C, 1 atm H2/Ar/C2H4 (about 1200 sccm total, or 338 sccm C2H4 + 311 sccm H2). Zero-length
Kodial viewport on +Y (65 mm clear aperture, glass about 92 mm from the heater) for the side camera,
probe on top, exhaust out the opposite arm.

## 1. Viewport and window purge

### 1.1 What the CNT in-situ literature did (mostly: no separate window to purge)

- The classic in-situ forest-height measurements looked **through the hot quartz tube or a hole in
  the furnace**, not through a cool viewport, so window fouling by condensing hydrocarbons was not
  their problem:
  - ORNL time-resolved reflectivity: a reflected HeNe beam measured the first 3 to 8 µm of growth,
    565 to 750 °C, acetylene, growth up to 0.3 µm/s; length was controlled by rapid evacuation
    (Geohegan et al. 2003, `abstract-only`). The same group's time-lapse photography of growing
    arrays (Puretzky et al. 2008, `abstract-only`) and the kinetics model (Puretzky et al. 2005,
    metadata only, abstract not available through the APIs) are the standard references.
  - Tokyo (Maruyama group): a 488 nm laser entered "through a small opening (dia. ≈ 4 mm) in the
    bottom of the CVD furnace" and the transmitted intensity was read above it, at low pressure in
    ethanol (Einarsson et al. 2008, `verified-full-text`, arXiv:0708.1682 p. 3).
  - MIT/Yale cold-wall reactor (the one in Giannetto et al. 2023): a resistively heated Si platform
    clamped between steel blocks inside a quartz tube; a laser displacement sensor looks down and an
    IR temperature sensor looks up, both through the quartz tube wall; no purge is shown
    (`verified-full-text`, SI Schematic S1, p. S4; growth curves from the laser displacement sensor,
    SI p. S5). The reactor descends from Hart, van Laake and Slocum's desktop reactor (cited as ref.
    91; Hart et al. 2007 and van Laake et al. 2007, both `abstract-only`).
  - ARES (AFRL): cold-wall CVD chamber above an inverted Raman microscope; a laser heats 10 µm Si
    pillars (0 to 2 W) at reduced pressure set by a throttle valve (Nikolaev et al. 2016,
    `verified-full-text`, Methods). With a hot spot of tens of µm, the gas and window stay cold (our
    inference; not stated in the paper).
  - Bedewy group, IR-lamp rapid-thermal CVD at 1 atm: forest height by "contrast-adjusted
    videography" calibrated against 3D optical microscopy, because the IR lamps "pose challenges for in
    situ measurements" (Abdulhafez et al. 2020, `abstract-only`); air baking between runs and
    low-pressure bakes for run-to-run consistency (Lee et al. 2019, `abstract-only`).
  - A commercial heated cell (Linkam CCR 1000, about 80 cm³, lid with window) used for in-situ Raman
    of CNT growth from ethanol at 675 to 875 °C sends all gas over the sample and down through the
    hollow heater body; no window purge is described (Li-Pook-Than 2010, MSc thesis,
    `verified-full-text`, pp. 14 to 16).
- **Gap.** We found no CNT-growth paper that reports a purged side viewport, a purge flow, or a
  measured loss of window transmission at 1 atm with C2H4/H2. Futaba's telecentric imaging (Futaba et
  al. 2005) and the Robofurnace laser height sensor (Oliver et al. 2013) were not checked in full text
  in this pass.

### 1.2 The closest analog: a CFD-sized window purge at 1 bar (liquid-copper graphene reactor)

Saedi et al. 2020 (`verified-full-text`, Rev. Sci. Instrum. 91, 013907, pp. 013907-4 to -8) designed
an in-situ reactor for graphene growth on liquid copper with the same problem as the cell: a hot
sample (1370 K) within about 13 mm of an optical window (the objective can sit 12.7 mm from the
sample), about 1 bar Ar with CH4/H2, water-cooled top and bottom plates, 150 mm ID by 46 mm high.
Their numbers:

- **Design criteria**: deposition on the windows below about 1 pm/h (estimated to cause under 10 %
  absorption of the laser light over 2 weeks of continuous use for the optical window) and window
  temperature below about 400 K (p. 013907-4 and -5).
- **Purge geometry**: the process gas inlet is aimed at the optical window, leaves through a
  ring-shaped nozzle and funnels down to the sample inside a 45° optical cone, so "the window is only
  in contact with fresh gas" (p. 013907-7). The purge is the process gas, not an extra inert stream.
- **Purge flow**: modeled copper deposition on the window drops sharply between about 80 and 90
  sccm, where the flow pattern below the window changes; about 85 sccm meets 1 pm/h and they chose
  100 sccm (20 % margin), giving a predicted 1.15e-4 pm/h. Higher flows were avoided because they
  disturb the liquid surface and waste Ar (p. 013907-7).
- **Window temperature**: predicted maximum 351 K, "only 58° warmer than the inlet gas temperature,
  mainly caused by the radiation" from the sample (p. 013907-7).
- **Recirculation**: without flow deflectors a donut-shaped convective vortex carries copper-rich gas
  to the side (x-ray) window; deflectors tied to the water-cooled plates break it into smaller
  vortices and cut average deposition there by 37 %, and the outlet sits close to the sample
  (p. 013907-7).
- **Model**: COMSOL, conduction in solids, gas convection with the L-VEL turbulence model "to capture
  turbulent convection (due to the high temperature of the heater)", heater radiation, then copper
  vapor transport with sticking coefficient 1 on walls and windows (p. 013907-5 and -6).
- **Measured check**: with copper molten for 215 min at about 1 bar and 10 sccm H2 + 90 sccm Ar
  entering at the optical-window inlet, Si witness samples with photoresist strips placed at the
  windows showed no copper above the profilometer's detection limit of about 20 nm (liftoff, then
  profilometry); after more than six months of use the windows showed no significant copper
  (p. 013907-8). This witness-sample method transfers directly to the cell.

For the cell this suggests (`derived`): treat the +Y window like their optical window, with a CFD
species field and a deposition criterion; expect a threshold flow tied to a flow-pattern change
rather than a smooth exp(−Pe) decay; and expect buoyant recirculation, not diffusion, to be the main
carrier toward a side window. The same group's growth paper ran at 200 mbar, 200 sccm Ar, 5 to 20 sccm
H2 and 0.1 to 20 sccm CH4 with a quartz window above the sample (Jankowski et al. 2021,
`verified-full-text`, Methods).

### 1.3 Purged viewports in deposition and etch tools (patents; no DOI)

- **Prechamber with a small outlet hole (Lam Research, US 6,071,375, 2000; `patent-text`).** Purge
  gas fills a prechamber between window and chamber and leaves through an outlet hole into the
  process chamber. Worked example: "an inert gas flow rate through the prechamber 20 of between about
  5 and 15 sccms would be appropriate for a process chamber with a flow rate of about 100 to 200 sccms
  and a prechamber outlet hole 24 with a diameter of about 1 mm." Sizing rule: "pinched" (choked)
  flow, with prechamber pressure at least 2 times, preferably 3 to 20 times, the chamber pressure,
  and a purge "small enough so that the inert gas does not effect the process" (sic). That is a purge
  of about 5 to 10 % of the main flow, in a low-pressure plasma tool.
- **Long purged view pipe (Applied Materials, US 11,189,508, 2021; `patent-text`).** GaN/AlGaN
  epitaxy, chamber 0.001 to 1000 Torr. The window sits at the top of an 8 to 15 mm sapphire or quartz
  view pipe so it stays near room temperature, below the precursor decomposition temperature, but the
  window "may still invite gas phase reaction product to adsorb onto the surface"; a purge (N2, He,
  Ar) set "just sufficient for viewport window protection but not high enough to interfere with the
  cross flow of the precursor gases", at 0.5 to 10 % above chamber pressure. A wider lower pipe
  section slows the purge where it meets the process gas. Without it, the quartz dome "can become
  cloudy due to a heavy parasitic deposition".
- **Window clouding and how to live with it (Verity Instruments, US 7,630,859, 2009;
  `patent-text`).** In plasma etch, fluorocarbon films "absorb most of the visible light" but are
  "nearly transparent in the NIR": relative NIR (900 to 1700 nm) transmission stayed above 0.85 even
  for a window almost opaque in the visible. The viewport may need cleaning "ten or twenty times"
  per chamber clean. Listed remedies: a gas-purged viewport, a restrictor plate, a protective grid,
  and heating the window ("as much as 200° C") so deposits do not stick.
- **Combustion instruments.** Sight-tube purge patents (gas turbine pyrometers, boiler flame
  scanners) use a converging nozzle to raise purge velocity and an asymmetric sweep to avoid a
  stagnation point at the window center (search summary only; not read in full).
- **Open-air pyrometer purge collars** run 2 to 10 L/min of clean air (Optris) or 30 to 60 L/min
  (Fluke TV40) (`vendor-page`). Those are 2 to 50 times the cell's whole process flow, so they show
  what not to copy into a sealed 1 atm cell.

### 1.4 Sizing criterion: Péclet number against back-diffusion

- **Principle** (`verified-full-text`): flow-based protection works only if advection beats
  diffusion, "the particle Peclet number Pe = UH/D must be large for good protection" (Klebanoff et
  al. 2015, accepted manuscript p. 7, EUV mask protection; U is the mean gas velocity in a channel of
  height H). Because ρD does not depend on pressure, "the particle protection depends essentially on
  the mass flow rate (i.e., in kg/s), rather than on the base pressure itself" (p. 11). The same
  argument holds for gas-phase species, so a purge should be specified in sccm per unit area, not
  as a velocity at one pressure.
- **Czochralski analog** (`abstract-only`): in an argon-purged Cz silicon puller, carbon in the
  crystal (carried back by CO in the gas) falls as the argon mass flux rises at constant pressure and
  rises with pressure (Bornside et al. 1995).
- **One-dimensional result** (`derived`): for plug flow at velocity U toward the chamber through a
  duct of length L, the steady concentration of a species that is c∞ at the duct mouth is
  c(window)/c∞ = exp(−Pe), Pe = UL/D. Binary diffusivities at 300 K, 1 atm (Fuller et al. 1966
  correlation): C2H4 in H2 0.55, C2H4 in Ar 0.15, benzene in Ar 0.085, pyrene in Ar 0.053 cm²/s.
  Table 1 gives Pe for the cell.
- **Why the open arm will not behave like the formula** (`derived`, a question for the CFD): in a 60
  mm bore arm at 1 atm, 100 to 500 sccm of purge gives only 0.6 to 3 mm/s of mean velocity, while
  buoyancy near a 950 °C heater drives flows of order 0.1 m/s. Natural convection will mix the arm,
  so the 1D Pe is an upper bound on protection. The industrial designs above all restrict the
  cross-section (1 mm hole, 8 to 15 mm pipe, restrictor plate) to make U large where the purge meets
  the process gas. In the cell, a short sleeve or aperture plate of about 20 mm bore in front of the
  window raises U tenfold for the same flow.
- **Effect of the purge on the main flow.** Both patents set the purge as small as protection allows
  (5 to 10 % of main flow; "just sufficient"). In the cell, an Ar purge of 100 to 300 sccm is 8 to 25
  % of 1200 sccm and dilutes C2H4 where it mixes. Where it enters relative to the substrate (the +Y
  arm sits beside the heater, not upstream) matters more than the amount; CFD should check that the
  purge stream does not reach the coupon.

**Table 1** (`derived`): purge Péclet number and window concentration, c(window)/c∞ = exp(−UL/D), Ar
purge at 300 K and 1 atm, plug flow assumed (see caveat above).

| Purge (sccm Ar) | Duct | U (mm/s) | Pe, C2H4 | c/c∞, C2H4 | Pe, pyrene | c/c∞, pyrene |
|---|---|---|---|---|---|---|
| 100 | open arm, 60 mm bore, L = 60 mm | 0.65 | 2.6 | 0.07 | 7.3 | 7e-4 |
| 200 | open arm | 1.3 | 5.2 | 6e-3 | 15 | 4e-7 |
| 500 | open arm | 3.2 | 13 | 2e-6 | 37 | ≈ 0 |
| 50 | 20 mm sleeve, L = 40 mm | 2.9 | 7.8 | 4e-4 | 22 | 3e-10 |
| 100 | 20 mm sleeve | 5.8 | 16 | 2e-7 | 44 | ≈ 0 |
| 200 | 20 mm sleeve | 12 | 31 | ≈ 0 | 88 | ≈ 0 |

## 2. Cold-wall substrate heating: temperature, uniformity, heat loss

- **Gas stays cold in a cold-wall reactor** (`verified-full-text`): in the MIT/Yale cold-wall reactor
  with a resistively heated substrate, "bulk gas temperatures are below 60 °C" (Giannetto et al.
  2023, SI p. S18). The recipe there: 650 °C, 1 atm, 310 sccm H2 (51 %), 120 sccm C2H4 (20 %), 6 sccm
  alkyne, 168 sccm Ar, 604 sccm total, 0.5 x 0.5 cm Si chips (SI p. S3; main text Methods). The
  desktop predecessor found a 20-fold increase in growth rate when the reactant mixture was thermally
  pretreated before reaching the cold-wall heated platform (Hart et al. 2007, `abstract-only`). The
  decoupled preheater literature (Meshot et al. 2009, `abstract-only`; Tomaraei et al. 2025,
  preheater at 825 °C, `verified-full-text`, Methods 2.1) depends on the preheated species surviving
  to the substrate. Sugime and Noda (2012) ran the opposite case, cold gas onto a heated substrate,
  to identify the key precursor from pyrolyzed ethanol (metadata only; not read). Whether a cold
  wall quenches the preheated gas before the catalyst was not measured in any paper found; for the
  cell it is a CFD output (gas temperature and residence time along the 10 mm gap from tube exit to
  carrier).
- **Chamber wall temperature with a hot stage** (`verified-full-text`, low pressure): in a Moorfield
  nanoCVD-8G, the chamber stayed "around 100 °C" with the stage at 900 to 1100 °C in vacuum (0.05
  Torr), and gas at 5 Torr did not change the foil temperature measured by the stage thermocouple
  (Bointon et al. 2015, arXiv version SI pp. 14 to 15, Fig. S3). Their energy comparison assumes 0.3
  kW for the cold-wall stage against 6 kW for a tube furnace (SI pp. 30 to 31; assumed, not measured).
  These are low-pressure numbers; at 1 atm in H2 the convective loss is larger (below).
- **Holder design sets the uniformity** (`verified-full-text`): in an IR-heated rapid-thermal CNT
  reactor at 1700 sccm (490 sccm H2, 370 sccm C2H4, water from a He bubbler), changing only the
  substrate holder (two pieces of 3 in. wafer versus a 2 in. wafer with a 10 x 10 mm recess) turned
  uniform forests into dome-shaped ones with poor growth at the edges; alumina annealed at 700 °C on
  the recessed holder crystallized like alumina annealed at 900 °C on the other, so the holder shifted
  the real chip temperature by a large amount (Tomaraei et al. 2025, Results, "Suggested mechanism
  based on a temperature profile across the catalyst chip" and the XRD comparison). For the cell, the
  quartz carrier and the gap between button and coupon play this role and should be in the thermal
  model.
- **Radiation versus convection** (`abstract-only`): in an argon Cz puller, "convective cooling by
  the flowing gas is shown to be unimportant relative to radiation" (Bornside et al. 1995). For a
  coupon in H2 at 1 atm this does not carry over: our estimate (`derived`) for the 20 x 20 mm top face
  at 950 °C is about 15 to 33 W radiated (emissivity 0.3 to 0.65, cold walls) against about 5 W of
  natural convection in Ar and about 25 W in H2 (Ra about 200 in Ar, about 4 in H2, so conduction
  dominates in H2; k(H2) is about 9 times k(Ar)). At 550 °C the radiated part drops to 3 to 7 W while
  the H2 loss is still about 12 W (Ar about 3 W), so **in H2-rich gas the gas loss is comparable to
  or larger than radiation from the coupon**, and it changes with composition (H2 fraction) during a
  recipe. (Top face only; sides, carrier and button add to all terms. Crude flat-plate correlation
  with a conduction floor, characteristic length 5 mm.)
- **Gas in the heater-to-substrate gap** (`verified-full-text`): in an MOVPE reactor near 1300 °C,
  most heat reaches the wafer from its pocket by gas conduction across the gap. At constant RF power,
  the pocket-to-wafer offset was 10 to 30 °C above 100 Torr but 253 °C (H2) and 294 °C (N2) at 10
  Torr; per collision H2 exchanges energy less well (accommodation 0.23 versus 0.50 for N2), but its
  higher collision rate makes its net gap heat transfer about 1.5 times that of N2 (Creighton et al.
  2017, OSTI accepted version, abstract p. 1, Introduction p. 2, pp. 4 to 5). At 1 atm the cell's gaps
  (button to quartz carrier to coupon) are closer to continuum, where gap conductance scales with gas
  conductivity; we therefore expect (`derived`) the coupon to run measurably colder in Ar than in
  H2-rich gas at the same button temperature. The thermal model should carry the gap gas, not a
  contact resistance fixed at one composition.
- **Side jet** (`derived`): 1200 sccm leaving the 20.5 mm tube at about 1000 K has a mean velocity
  of about 0.22 m/s (0.12 m/s for 649 sccm), Re of order 10 to 50; laminar. A jet hotter than the
  coupon edge heats it, a cooler one cools it; either way the upstream edge of a 20 mm coupon sees a
  different heat-transfer coefficient than the downstream edge. No measurement of this was found.
- **Measured stage power in H2 versus Ar at 1 atm: not found** in this pass. Van Laake et al. (2007,
  `abstract-only`) model and verify a suspended Si platform (slew rates above 100 °C/s) and probably
  contain power-versus-temperature data; the full text is paywalled and was not read.

## 3. Carbon and hydrocarbon deposits downstream of the hot zone

- **What the preheated gas carries** (`abstract-only`): thermal pretreatment of C2H4/H2 for CNT
  growth produced "over 45 side-products", including methane, VOCs and PAHs, with benzene and
  1,3-butadiene up to 36 000 ppmv (Plata et al. 2009). The decoupled-preheat work found that
  pretreatment "generates a broad population of hydrocarbon species" and that CNT structural quality
  falls as the preheat temperature rises (Meshot et al. 2009). Amorphous carbon accumulating on the
  catalyst explains abrupt growth termination in C2H4/H2/H2O/Ar at about 750 Torr (Stadermann et al.
  2009). So the gas arriving at the +Y window can carry benzene-level aromatics and heavier PAHs.
- **Wall deposits change growth** (`abstract-only`): in a statistical study of 280 forest growths,
  "carbon deposits on the reactor wall" are listed with water vapor and pressure as known influences
  on CNT growth (Oliver et al. 2013). In the cell the water-cooled walls stay cold (little pyrolytic
  carbon), but the quartz carrier and the preheat tube outlet are hot and will collect carbon, so
  bake-out and run history belong in the run log.
- **Where it can deposit** (`patent-text` and `derived`): a window near room temperature avoids
  pyrolytic deposition but not adsorption or condensation of gas-phase products (US 11,189,508);
  heating a window "to as much as 200° C" is a listed remedy (US 7,630,859). Heavy PAHs (four or more
  rings) have low vapor pressures at room temperature (general property, not from a source read in
  this pass), so the water-cooled cross and a Kodial window near ambient are the coldest surfaces the
  gas sees and the likeliest places for them to collect. The cell's +Y arm is not on the main
  flow path, so deposits arrive by diffusion and recirculation, which is what the purge in section 1
  is meant to stop.
- **Pyrolytic carbon and soot kinetics from ethylene** (Becker and Hüttinger 1998; Ruiz et al. 2007;
  hydrogen inhibition of pyrocarbon deposition): located, but only metadata could be read through the
  APIs in this pass; no rate or onset temperature from them is used here.
- **Gap.** No measured fouling rate or transmission loss for a window in C2H4/H2 CNT CVD at 1 atm
  was found. A coupon test (a cool witness window on the +Y flange during repeat growths, with
  transmission measured before and after) would give the number directly.

## 4. Numbers for the CFD (inputs and validation targets)

| Quantity | Value | Use | Source, tag |
|---|---|---|---|
| Window purge at 1 bar Ar, hot sample 1370 K, CFD-sized | about 85 sccm needed, 100 sccm chosen (20 % margin); sharp threshold between 80 and 90 sccm | closest analog: expect a threshold, size by CFD species field | Saedi et al. 2020 p. 013907-7, `verified-full-text` |
| Window deposition criterion | ≤ 1 pm/h (Cu), about 10 % absorption over 2 weeks | acceptance criterion for the +Y window | Saedi et al. 2020 p. 013907-4, `verified-full-text` |
| Window temperature target and prediction | below 400 K target; 351 K predicted (58 K above inlet gas, mostly radiation) | window thermal boundary condition; check Kodial window | Saedi et al. 2020 pp. 013907-4, -5, -7, `verified-full-text` |
| Witness test of the window purge | 215 min at about 1 bar, 10 sccm H2 + 90 sccm Ar at the window inlet: no deposit above about 20 nm; none significant after 6 months | validation method for the +Y window | Saedi et al. 2020 p. 013907-8, `verified-full-text` |
| Flow deflectors against buoyant vortex | 37 % lower deposition on the side window | geometry option if CFD shows a vortex into +Y | Saedi et al. 2020 p. 013907-7, `verified-full-text` |
| Purge flow, prechamber-with-hole design | 5 to 15 sccm inert for 100 to 200 sccm main flow, about 1 mm outlet hole | purge/main ratio about 5 to 10 % | US 6,071,375, `patent-text` |
| Purge pressure margin | prechamber 3 to 20 x chamber pressure (choked hole) | low-pressure only | US 6,071,375, `patent-text` |
| Purge pressure margin, epitaxy view pipe | 0.5 to 10 % above chamber pressure; pipe 8 to 15 mm | restrict cross-section, purge "just sufficient" | US 11,189,508, `patent-text` |
| Protection criterion | Pe = UH/D ≫ 1; protection set by mass flux, not pressure | purge sizing | Klebanoff et al. 2015, `verified-full-text` pp. 7, 11 |
| Window concentration (1D) | c/c∞ = exp(−UL/D) | quick check against CFD species field | `derived`, Table 1 |
| Diffusivity, 300 K, 1 atm | C2H4–H2 0.55; C2H4–Ar 0.15; benzene–Ar 0.085; pyrene–Ar 0.053 cm²/s | species transport near window | Fuller et al. 1966 correlation, `derived` |
| Window clouding tolerance | NIR (900 to 1700 nm) transmission above 0.85 under heavy visible clouding | choose red/NIR camera illumination | US 7,630,859, `patent-text` |
| Window heating to stop sticking | up to 200 °C | design option for the Kodial viewport | US 7,630,859, `patent-text` |
| Open-air pyrometer purge | 2 to 10 L/min (Optris), 30 to 60 L/min (Fluke) | upper bound, not for a sealed cell | `vendor-page` |
| Bulk gas temperature, cold-wall CNT reactor | below 60 °C | validation of far-field gas temperature | Giannetto et al. 2023 SI p. S18, `verified-full-text` |
| Cold-wall CNT recipe at 1 atm | 650 °C; 310 H2 + 120 C2H4 + 6 alkyne + 168 Ar = 604 sccm; 5 x 5 mm chip | comparable operating point | Giannetto et al. 2023 SI p. S3, `verified-full-text` |
| Chamber wall with stage at 900 to 1100 °C | about 100 °C (vacuum, 0.05 Torr) | wall boundary condition (low pressure) | Bointon et al. 2015 SI Fig. S3, `verified-full-text` |
| IR-heated CNT reactor flows | 1700 sccm total; 490 H2; 370 C2H4; preheater 825 °C | operating point; holder effect on uniformity | Tomaraei et al. 2025 Methods, `verified-full-text` |
| Growth-rate benchmark, in-situ height | up to 0.3 µm/s at 730 °C (acetylene) | camera frame rate and resolution | Geohegan et al. 2003, `abstract-only` |
| Stage loss, 20 x 20 mm top face, 950 °C | radiation 15 to 33 W; convection about 5 W (Ar), 25 W (H2) | heater power check; H2 vs Ar boundary conditions | `derived` |
| Stage loss, top face, 550 °C | radiation 3 to 7 W; convection about 3 W (Ar), 12 W (H2) | same | `derived` |
| Heater-to-wafer gap offset | 10 to 30 °C above 100 Torr; 253 °C (H2), 294 °C (N2) at 10 Torr; H2 gap transfer about 1.5 x N2 (free-molecular) | gap conduction must be modeled with the gas | Creighton et al. 2017 pp. 1, 2, 4 to 5, `verified-full-text` |
| Side jet at tube exit | about 0.22 m/s (1200 sccm, 1000 K, 20.5 mm ID), laminar | inlet boundary condition | `derived` |
| Aromatics in preheated C2H4/H2 | benzene and 1,3-butadiene up to 36 000 ppmv; PAHs present | species reaching cold surfaces | Plata et al. 2009, `abstract-only` |

## 5. Gaps and what would close them

1. No CNT paper found with a purged side viewport at 1 atm, its flow, or a measured transmission
   loss; the one 1 bar analog (Saedi et al. 2020) protects a window from copper vapor, not from
   hydrocarbons, and its witness test bounds deposition at about 20 nm rather than measuring a rate.
   Closing it: Futaba et al. 2005 and Oliver et al. 2013 full text (BYU network, Pi browser);
   Edison's `viewport-purge` answer when it lands; a witness-window test in the cell.
2. No measured stage power in H2 versus Ar at 1 atm (the closest measured analog is the MOVPE
   gap-conduction study, at 10 to 300 Torr and with N2, not Ar). Closing it: van Laake et al. 2007
   full text; Alnuaimi et al. 2017 (open-access cold-wall graphene reactor; the RSC PDF returned 403
   to the runner, abstract only); HeatWave Labs data for the 102746 button; or a first power-up in
   Ar, then H2, logging heater power and a coupon thermocouple at fixed button temperature.
3. No verified onset temperature or rate for soot or PAH deposition from C2H4/H2 at 700 to 1000 °C
   at CNT residence times. Closing it: Becker and Hüttinger 1998, Ruiz et al. 2007 and Plata et al.
   2009 full text (BYU network).
4. The 1D Péclet table ignores buoyancy in the 60 mm arm; the CFD should compute the species field
   at the window with the purge on and off, and with and without a restricting sleeve.
