# Reactor CFD literature survey (run 2): furnace profile, decoupled preheat, CVD flow benchmarks

Manual literature pass of 2026-12-11 for the reactor CFD (preheat tube to substrate). Queries, engines,
hit counts and how each text was obtained are in [`sources.md`](sources.md); citations with DOIs in
[`references.bib`](references.bib) (keys in brackets below). Edison refused the API key today, so nothing
here comes from Edison.

**Tags.** `verified-full-text`: the passage was read in full text, by the main thread or the helper
thread (page, section or figure given). `abstract-only`: only the abstract or metadata was available,
so the claim rests on that. `computed here`: arithmetic from the cited numbers, not a claim of the
source.

**The instrument, for reference.** MTI OTF-1200X-S split tube furnace (200 mm heated zone) around a
25 mm OD x 20.5 mm ID fused-quartz tube; 1200 sccm H2/Ar/C2H4 at 1 atm, wall 750 to 1000 °C; the tube
ends 10 mm upstream of a substrate on a 1 in. button heater inside a water-cooled 4.5 in. CF six-way
cross.

## 1. MTI OTF-1200X-S axial wall-temperature profile (item 1)

**Source.** MTI's product page [MTI_OTF1200XS] links, in its "Uniform Temp zone" row, the chart
"OTF-1200X-S Temp. Distribution":
`https://cdn.shopify.com/s/files/1/0638/4664/6008/files/Temp._Distribution_OTF-1200X-S.jpg?v=1706135241`
(1403 x 768 px; version stamp 2024-01-24). The OTF-1200X-S-NT-LD page uses the same image; no other
MTI 1 in. furnace page checked has a chart (sources.md). The page states "Heating Zone 8" (200mm),
single zone" and "Uniform Temp zone 2.3" (60mm) (±2°C) @ 600 °C" `verified-full-text`.

**What the chart shows** (`verified-full-text`, read from the image): two curves over "Heating Zone
(cm)" 1 to 20, with printed values at 6, 7, 9, 13 and 15 cm: 593.5, 595.3, 596.3, 596.1, 593.5 °C
(upper, magenta) and 443, 444.8, 446.1, 445.9, 443 °C (lower, blue). The setpoints are not printed;
600 and 450 °C are inferred (the page's ±2 °C spec is "@ 600 °C").

**Digitized** into [`mti_profile_digitized.csv`](mti_profile_digitized.csv) (40 rows, 1 cm steps;
script [`digitize_mti_chart.py`](digitize_mti_chart.py)). Printed labels are used where they exist
(reading uncertainty 0.1 °C); elsewhere the line is traced by color, ±1.5 °C in the middle and ±2 °C
at the ends (the plotted markers sit up to 1.7 °C away from their own labels, which sets this
uncertainty; 1 px = 0.9 °C). The curves are mirror-symmetric about chart position 10.5 cm (end values
574.1 and 574.4 °C; 6 and 15 cm both 593.5 °C), so `x_mm_from_center = (chart_cm - 10.5) x 10`;
if MTI meant the center at 10 cm, shift by 5 mm.

| Quantity (computed here from the CSV) | 600 °C curve | 450 °C curve |
|---|---|---|
| Plateau (max) | 596.3 °C (3.7 °C below the inferred setpoint) | 446.1 °C (3.9 °C below) |
| Drop at x = ±95 mm (chart 1 and 20 cm) | 22.0 °C | 24.1 °C |
| Length with T ≥ max - 2 °C | 78 mm | 72 mm |
| Length inside a 4 °C band (±2 °C, MTI's style) | 99 mm | 96 mm |
| Length with T ≥ max - 5 °C | 106 mm | 104 mm |
| Length inside a 10 °C band (±5 °C, Carbolite's style) | 133 mm | 142 mm |

**Caveats for the CFD.**
- The chart says nothing about how it was measured: tube size (the furnace takes 25, 50 or 60 mm
  tubes), end plugs (the page says ceramic fiber blocks are included "to limit heat dissipation"),
  gas flow (presumably none), or thermocouple position (on axis or on the wall). Treat it as a
  no-flow, plugged-end axial profile.
- It covers only 1 to 20 cm, the heated zone. Nothing outside it: in our instrument the tube runs
  on from the furnace end to the cross, and that unheated length is where the gas starts to cool.
  That length needs a conduction-radiation model or a thermocouple traverse (a cheap POC). The
  furnace is 350 mm long along the tube ("Furnace with lid closed: 350mm×390mm×400mm (L x W x H)";
  the dimension photo shows L along the tube axis), so about 75 mm per side of end insulation and
  cap sits between the heated zone and the outside (computed here, assuming the zone is centered).
- It is at 450 and 600 °C only; we run at 750 to 1000 °C. The relative end drop at ±95 mm is
  22/571 = 3.9 % of (T - 25 °C) at 600 °C and 24/421 = 5.7 % at 450 °C (computed here). Thermo's
  Mini-Mite chart at about 1100 °C (Section 2) shows a similar fraction at the end of its heated
  chamber (about 3.5 %: 38/1075, computed here). Scaling the 600 °C shape by (T - 25) is a
  reasonable first wall boundary condition; it is an assumption, not data.
- MTI's own "60 mm (±2 °C)" is conservative against its chart (about 99 mm inside a 4 °C band). The
  plateau sits 4 °C below the inferred setpoint; MTI does not say why (a control thermocouple near
  the elements would do it, but that is a guess).

## 2. Small tube furnaces in general: uniform length versus heated length, end losses (item 4)

| Furnace | Heated length | Uniform length | Conditions | Source | Tag |
|---|---|---|---|---|---|
| MTI OTF-1200X-S | 200 mm | 60 mm (±2 °C) stated; chart: 99 mm in a 4 °C band, 22 °C drop at ±95 mm | 600 °C | [MTI_OTF1200XS] | `verified-full-text` |
| Thermo Lindberg/Blue M Mini-Mite TF55035A | 12 in. (305 mm) | "±1C over 2.2"" and "±3C over 3.3""; about 1100 °C at center, about 1062 °C at ±6 in. (read by eye, ±3 °C) | 1 in. mullite tube, ends plugged, no load | [ThermoMiniMite] p. 26 | `verified-full-text` |
| Carbolite Gero FHA 13/32/200 | 200 mm | 100 mm at ±5 °C | horizontal, insulation plugs fitted, 100 °C below max (1350 °C) | [CarboliteFHA] p. 59 | `verified-full-text` |
| Carbolite Gero FHA 13/32/500 (FHC 3-zone) | 500 mm | 250 mm (350 mm) at ±5 °C | same | same | `verified-full-text` |
| Thermo Mini-Mite in Robofurnace | 300 mm | "parabolic profile within the length of the heating coil, and a rapid drop outside of this" | 1 in. quartz tube | [Oliver2013] section "System design and construction: Motion systems"; profile in their Fig. S4, not fetched | `verified-full-text` |

Reading (computed here from the rows above): for small single-zone furnaces with plugged ends, the
uniform length is 0.2 to 0.5 of the heated length depending on the tolerance (±1 to ±5 °C), and the end
of the heated zone sits 20 to 40 °C below center. With open ends and 1.2 slm through the tube the
upstream end will run colder than these no-flow charts.

Two measured offsets that matter for the boundary conditions:
- Nessim's three-zone Lindberg furnace (22 mm ID tube): a thermocouple inside the tube just behind
  the sample read 36 °C above the furnace's own reading at steady state (zones 750/750/500 °C, Ar
  600 sccm), and the sample took 4 min to reach 500 °C [NessimThesis2009, p. 174, Fig. 7.31]
  `verified-full-text`.
- Robofurnace used the furnace position relative to the sample to set gas "activity via residence time
  in the tube before reaching the sample" [Oliver2013, section "Use of Robofurnace in nanomaterials
  research"] `verified-full-text`.

## 3. Decoupled preheat of the precursor gas (item 2)

### 3.1 Meshot 2009 and Plata 2009: the MIT/Michigan "Sabre" reactor

- Meshot 2009 abstract: substrate temperature sets CNT diameter, while "independent and rapid thermal
  treatment (T(p)) of the C(2)H(4)/H(2) reactant mixture significantly changes the growth rate and
  terminal forest height but does not change the CNT diameter"; quality rises with substrate
  temperature and falls with preheat temperature [Meshot2009] `abstract-only` as published (ACS
  captcha). The same work is Ch. 5 of Meshot's dissertation, reprinted with permission
  [MeshotThesis2012] `verified-full-text`:
  - Reactor: "SabreTube, Absolute Nano", atmospheric pressure; the substrate rests on a resistively
    heated silicon platform that heats at about 200 °C/s at full power; Tp by a K-type thermocouple
    with PID control; height by a laser displacement sensor (p. 106).
  - "The gas mixture enters the chamber through a heated quartz pipe (4 mm ID) that is maintained at
    temperature Tp. The residence time of the reactant mixture in the heated pipe is less than 0.1
    sec, and the gas cools to ambient (room) temperature before entering the reaction chamber and
    reaching the growth substrate" (pp. 106-107); the chamber's quartz wall stays at or below 70 °C.
  - Growth flow C2H4/H2/He = 120/310/180 sccm (610 sccm), 1 atm, 1 cm² Fe/Al2O3 substrates (p. 107).
  - Range explored: Ts 675 to 875 °C, Tp about 900 to 1120 °C (pp. 116-123). Fastest growth
    18.5 µm/s at Ts/Tp = 875/1120 °C but only 0.5 mm terminal height, against nearly 4 mm at
    825/1020 °C (p. 123). Raman IG/ID 2.3 at Ts/Tp = 825/900 °C against 1.2 for the same catalyst in
    a single-zone tube furnace at 775 °C (p. 116).
  - Gas sampled just after the preheater at Tp = 860, 920, 970, 1040 °C (C2H4/H2 70/330 sccm, Ts
    840 °C): methane, benzene and vinyl acetylene abundances are linear in growth rate (R² = 0.99,
    n = 4) (Fig. 5.12, p. 125; data from Plata and Hart). The in-situ X-ray work used a preheater at
    about 1040 to 1070 °C (Ch. 3, p. 40).
- The same custom reactor is described in Plata's thesis, Ch. 4 (the Plata 2009 EST work) [PlataThesis2009]
  `verified-full-text`:
  - Preheater: quartz tube "4 x 300 mm (inner diameter x length), 75 mm heated zone", wrapped with a
    resistive coil and insulated, feeding a quartz reactor tube 4.8 x 22.9 cm in which the substrate
    sits on a resistively heated silicon platform (p. 152; Fig. 2 caption p. 134).
  - Preheater temperature is a thermocouple outside the tube at the center of the coils; current to
    temperature: 1.5, 1.75, 1.86, 1.93, 2.0, 2.25 A = 690, 860, 920, 970, 1040, 1200 °C
    (pp. 136, 137, 143).
  - Timing: "The transit time of the gas across the heated zone was roughly 130 ms, and heat transfer
    estimates suggest that roughly 30 ms were needed to bring the gas to the target temperature" (p. 152).
  - Flow C2H4/H2 = 70/330 sccm (p. 153); the gas is "heated and cooled" before it reaches the catalyst
    (p. 133), and the reactor wall stayed below 70 °C over the 4 to 5 cm platform and at room
    temperature elsewhere, with the platform at 725 °C (Ch. 5, p. 176).
  - Results: terminal forest height peaked at 920 °C preheat and growth rate plateaued at higher
    preheat (Fig. 4, p. 137); VOCs from 4.7 ± 0.3 ppmv (1,3-cyclopentadiene) to 8,700 ± 500 ppmv
    (ethane) at 690 °C and from 17.6 ± 0.1 ppmv to 17,000 ± 700 ppmv (methane) at 1040 °C (p. 135);
    1,3-butadiene rose from 1,300 ± 100 to 3,600 ± 200 ppmv and benzene exceeded 40 ppmv at every
    setting (p. 140); carbon conversion never exceeded 0.2 % (p. 152); solid carbon deposited in the
    preheater's heated zone but "not deposited significantly outside of the heated zone" (p. 134).
  - **Check (computed here):** 400 sccm through a 4 mm bore over 75 mm takes 0.130 s at 25 °C, so the
    130 ms is a cold-gas transit; at 920 °C the hot gas crosses the heated zone in about 32 ms, about
    the same as the 30 ms Plata estimates for heating it. The gas in this preheater probably spent
    very little time at the set temperature. A CFD of our preheat tube should report the
    time-at-temperature, not the cold-gas residence time.
- Najaf Tomaraei 2025 attributes to Meshot 2009 activation energies of 98 to 181 kJ/mol "with higher
  values corresponding to higher preheater temperatures (set at 980–1120 °C)" [NajafTomaraei2025,
  Sec. 3] `verified-full-text` (secondary; consistent with the 900 to 1120 °C range in Meshot's
  dissertation).
- The silicon platform: slew rates "exceeding 100 degrees C/s" [vanLaake2007] `abstract-only`.

### 3.2 Nessim 2008 to 2011: three-zone furnace, preheat zones upstream of a cooler growth zone

[NessimThesis2009] `verified-full-text` (the thesis chapters cover the work published as [Nessim2009]
and [Nessim2011], both `abstract-only` as published; published conditions may differ slightly, e.g. the
Nano Letters abstract gives a 500 °C substrate where the thesis runs set the growth zone to 475 °C):
- Fused-silica tube, 22 mm ID, in a three-zone atmospheric-pressure Lindberg Blue furnace; the sample
  sits in a quartz fixture inclined 20° to face the flow (pp. 92, 142). Zone lengths are not given.
- Preheat runs: zones 1 and 2 set to the preheat temperature, zone 3 (growth) at 475 °C; Ar 200 sccm,
  then H2 400 and C2H4 150 sccm (750 sccm total); an Omega TJ36 thermocouple (accuracy 0.2 °C) sits in
  the tube on axis just behind the sample fixture (pp. 188-189).
- **Measured sample-zone gas temperature versus preheat** (Fig. 8.1, p. 190; height is the mean of
  more than 10 SEM images):

  | Preheat zones 1-2 (°C) | off | 650 | 710 | 730 | 750 | 770 |
  |---|---|---|---|---|---|---|
  | Thermocouple behind sample (°C), zone 3 set to 475 °C | 414 | 483 | 494 | 504 | 509 | 511 |
  | Forest height (nm) | 70 | 170 | 273 | 401 | 597 | 526 |

  This is the closest published validation case for our geometry: a 22 mm tube, 750 sccm, and a
  downstream zone whose gas temperature rises 97 °C as the upstream zones go from off to 770 °C.
- Nessim's own verdict (p. 253): "due to heat conduction and convection, it was not possible to totally
  dissociate the gas preheat from the substrate heating."
- Crystalline CNTs only at 770 °C preheat with the substrate at 500 °C [Nessim2009] `abstract-only`,
  also HRTEM in the thesis (pp. 200, 204) `verified-full-text`; GC/MS partial pressures versus preheat
  temperature, with methane and benzene peaking at 770 °C (Fig. 9.4, p. 205) `verified-full-text`.

### 3.3 Bedewy group (Pittsburgh): coiled-injector preheater ahead of an IR cold-wall zone

[Lee2019JPCC] `verified-full-text` (accepted manuscript, Sec. 2.1 and 3.1):
- Multizone rapid thermal CVD reactor (CVD Equipment): "a resistive preheater for gas-phase
  decomposition and an infrared (IR) heater for CNT growth"; the gas passes through a coiled injector
  at Tp.
- Growth flows He 640, He through a water bubbler 200, H2 490 and C2H4 370 sccm (1700 sccm total).
- Residence times (their calculation): 10.4 s in the hot-wall preheater, 12.36 s from the preheater to
  the sample through the IR zone, and about 1 s within the heated few millimeters around the substrate.
  They argue the gas does not heat up in the IR zone because it absorbs IR poorly, and that the short
  preheater-to-heater distance limits recombination, unlike designs where the gas cools after the
  preheater (Meshot 2009).
- Table 1 lists the preheater precedents: C. J. Lee 2001 [LeeCJ2001], Hart 2009 [Meshot2009],
  Thompson 2009 [Nessim2009], Nessim 2011 [Nessim2011], and Park 2013 (temperature-gradient CVD,
  Youn et al.; see Section 4).

[NajafTomaraei2025] `verified-full-text`: same reactor, Tp = 825 °C, 1700 sccm; forest geometric
uniformity followed the same trend with the preheater off (their Fig. S2), which "suggests that
geometric uniformity is predominantly determined by the catalyst surface reactions rather than the gas
phase reactions" (Sec. 3).

### 3.4 Other precedents

- Li 2016 dissertation [LiThesis2016] (Hart group, Robofurnace-type system): Thermo Lindberg/Blue M
  Mini-Mite with a 25 mm OD x 22 mm ID quartz tube (our tube size), 500 to 600 sccm; total flow 500 to
  1000 sccm against
  about 0.5 L of line and chamber volume, so composition switches take time to settle (Ch. 2, PDF
  pp. 19-22) `verified-full-text`. "Decoupled" there means moving the sample between anneal and growth,
  not a separate preheater.
- Robofurnace dynamic recipe: anneal He/H2 100/400 sccm, growth He/H2/C2H4 400/100/100 sccm; the moving
  furnace gave about 6-fold higher volumetric density (7.44 x 10^-2 vs 1.25 x 10^-2 mg/mm^3) than the
  static recipe [Oliver2013, section "Use of Robofurnace in nanomaterials research"] `verified-full-text`.
- Sugime and Noda 2012, "cold-gas CVD" (ethanol pyrolyzed upstream, then fed cold) [SugimeNoda2012]
  `abstract-only` (metadata only; ScienceDirect captcha). C. J. Lee 2001 (preheater, low-temperature
  VACNT) [LeeCJ2001] `abstract-only` (metadata only).

### 3.5 Where our instrument sits (computed here)

| System | Bore | Heated length | Flow | Hot residence in heated zone | Gas path to catalyst |
|---|---|---|---|---|---|
| Meshot/Plata preheater | 4 mm | 75 mm | 400 sccm (Plata); 610 sccm (Meshot) | about 0.03-0.04 s at 400 sccm, 690-1040 °C; "less than 0.1 sec" (Meshot) | cools to room temperature in a 48 mm cold-wall tube |
| Nessim three-zone | 22 mm | not stated | 750 sccm (12.6 cm/s at 770 °C) | not computable | flows straight into the next zone |
| Bedewy coiled injector | not stated | not stated | 1700 sccm | 10.4 s (theirs) | 12.36 s through an IR cold-wall zone (theirs) |
| This instrument | 20.5 mm | 200 mm (60-100 mm uniform) | 1200 sccm (22.7-28.2 cm/s at 750-1000 °C) | 0.71-0.88 s over 200 mm; 0.21-0.26 s over 60 mm (plug flow) | 10 mm jet into a water-cooled cross |

Plug-flow numbers assume sccm at 0 °C and the mean velocity; buoyancy and the thermal entrance length
change them, which is what the CFD is for.

## 4. Published CFD of CNT CVD reactors and horizontal mixed-convection benchmarks (item 3)

Searched by the helper thread (APIs and open copies only) plus one BYU-route download (Chang and Lin
1996). Most of the classic CVD-flow papers are paywalled and were not read; Section 7 lists them with
what to pull from each.

### 4.1 Measured gas temperature in hot-wall horizontal tubes (validation targets)

- **Kuvshinov 2021** (Cambridge PhD thesis, open) [Kuvshinov2021] `verified-full-text`: horizontal
  quartz tube 46.4 mm ID x 700 mm with two 15.2 mm purge arms, 0.5 SLPM H2 (Re = 2 at room
  temperature, p. 90). A K-type thermocouple traverse on the centerline at 10 mm steps, furnace at
  1100 °C, found the gas within 5 °C of set point at the center and at 205 °C at the outlet, where
  100 mm of tube sits outside the furnace (pp. 104-105, Fig. 6.10). To match it in Fluent (laminar,
  buoyancy on) the unheated tube ends needed wall temperatures of 25, 25, 80, 152 and 205 °C for set
  points of 25, 300, 700, 900 and 1100 °C (Table 6.3, p. 106), and the computed drop at the end of the
  heated zone was still sharper than measured (p. 106). The model shows cold gas running along the
  bottom and heated gas recirculating upstream along the top at the cold-to-hot transition, with "a
  recirculation zone" at the boundary between the adiabatic and hot wall zones (pp. 108-110).
  This is the closest open, measured analog of our tube, and it says the furnace-end wall boundary
  condition decides the answer.
- **Nessim's three-zone furnace** (Section 3.2): a 22 mm tube at 750 sccm, sample-zone gas
  temperature versus upstream preheat. `verified-full-text`
- Hofmann 2009 (MIT MS thesis): a thermocouple probe through the tube exit found the gradient over
  the sample constant over a wide range of furnace temperatures (p. 42) [Hofmann2009]
  `verified-full-text`, qualitative only.

### 4.2 When buoyancy makes rolls and return flow (horizontal ducts and tubes)

| Criterion or observation | Conditions | Source | Tag |
|---|---|---|---|
| No transverse recirculation if Gr/Re < 100 (1e-3 < Re ≤ 4) or Gr/Re² < 25 (4 ≤ Re < 100) | 2D duct, H2 and N2, lower wall cool/hot/cool with abrupt steps, Gr and Re at inlet properties | [Ingle1994] abstract | `abstract-only` |
| Mixed longitudinal and transverse rolls at 70 ≤ Ra/Re² ≤ 200 and 6 ≤ Re ≤ 20; moving transverse rolls at 200 ≤ Ra/Re² ≤ 1900 and 1 ≤ Re ≤ 7.5; transverse rolls appear when the time-averaged mid-height temperature approaches zero | air, bottom-heated flat duct 240 mm wide with a 20 mm gap (aspect ratio 12), 300 mm heated length, fully developed inlet (entry section about 83 gap heights), 1 ≤ Re ≤ 50, 1800 ≤ Ra ≤ 30000, Pr 0.737; Re and Ra uncertain to ±6 % | [ChangLin1996] pp. 5146, 5148-5149 | `verified-full-text` (byu-network) |
| Steady vortex flow below Gr/Re² = 4; chaotic flow at the duct exit above Gr/Re² = 25 | air, bottom-heated rectangular duct | Huang and Lin 1994 [HuangLin1994], as summarized in [Elatar2013] p. 20 | `abstract-only` (secondary) |
| Rolls start at Ra_c = 1708 (fully developed Poiseuille flow between plates); irregular rolls at Re = 38, Ra > 8000 | air between horizontal plates | [Bammou2013] p. 3, citing Akiyama 1971 and Ostrach and Kamotani 1975 | `verified-full-text` (secondary for the values) |
| Ar and N2 are "always" convectively unstable, entrance effects dominate above 4 cm/s, and they need about 8 times the entrance length of H2 and He; H2 and He stay laminar up to 80 cm/s in water-cooled cells | horizontal epitaxial cells, holographic interferometry (gas names partly inferred from gaps in the abstract text) | [Giling1982] abstract | `abstract-only` |
| Thermal entrance length shows no appreciable change with Ra | air, channel heated below and cooled above, Ra 1e3-3.1e4, Re 30-1100 | [Kamotani1976] abstract | `abstract-only` |
| Buoyancy raises the average Nu up to 2x near the inlet of an isothermal horizontal tube, and lowers it below forced-only further on | air, Re 120-1200, Gr 0.8e4-8.7e4, L/D 6-46, interferometry | [Yousef1981] abstract | `abstract-only` |
| Nu_a (mu_w/mu_b)^0.14 = 1.75 [Gz + 0.12 (Gz Gr^(1/3) Pr^0.36)^0.88]^(1/3), ±40 % | isothermal horizontal tube, L/D 28.4 plus earlier data | [Depew1971] abstract | `abstract-only` |
| Two symmetric secondary cells; velocity and temperature maxima shift below the axis | air, uniformly heated horizontal tube | [Mori1966], [Mori1967] via [Lagana1996] pp. 21-22 | `abstract-only` (secondary) |
| Forced/mixed/free regime map, Re versus Gr Pr (D/L), boundary at 10 % deviation of the heat transfer coefficient | horizontal and vertical tubes | [Metais1964] via [Lagana1996] p. 13 and [Barozzi1993] p. 5 | `abstract-only` (secondary) |

What this means for our tube (inferred here): the repo's hand calculation
([`simulation/reactor`](../../reactor/README.md)) gives Re 6 to 26 and Gr/Re² 27 to 5,500 at the inlet
over six cases, with BYU's published recipe at Re = 14 and Gr/Re² = 130. That is above Ingle and
Mountziaris's Gr/Re² < 25 in every case, so return flow at the cold-to-hot step where gas enters the
furnace and at the hot-to-cold step where it leaves is expected, as Kuvshinov's model shows. With
Ra/Re² = Pr Gr/Re² of roughly 19 to 3900, the low-flow end falls in Chang and Lin's
moving-transverse-roll band, so steady solutions may not exist there: plan transient runs and report time-averaged and fluctuating outlet
temperature. Ar-rich mixtures are the unstable case (Giling). All of these are ducts heated from
below; our tube is heated all round, so they bound the behavior rather than predict it.

### 4.3 CFD of CNT reactors

- **Aurenzi 2025** (Bedewy group, CC-BY) [Aurenzi2025] `verified-full-text`: Ansys CFX of their IR
  rapid-thermal CNT reactor with the resistive preheater; Monte Carlo radiation, SST model, fluid
  domains non-buoyant because convection was judged small next to radiation; 1700 sccm He entering at
  0.0062 m/s and 328 K; about 1.4 million elements; validated only against a thermocouple under the
  sample at 5, 10 and 15 % lamp power, with missing cooling of the chamber walls named as the main
  mismatch (Secs. 2.1-2.2, Fig. 9, Conclusions). Our Gr/Re² is far higher; buoyancy must stay on.
- **Troville 2017** (Wright State MS thesis) [Troville2017] `verified-full-text`: COMSOL flow and
  reaction model of a 46 mm x 1 m tube at 800 °C with Ar/H2/C2H4 = 470/100/30 sccm (our gas set),
  essentially isothermal, no buoyancy study; more ethylene cracking at longer residence time.
- **Dwell-time practice**: Matsumoto 2015 (Futaba group) defines dwell time as the "gas heating time
  prior to impingement to the catalysts" and uses plug flow, t = 273 A d / (F T); optimum about 5 s for
  C2H2, and 4 to 7 s with C2H4 gave about 620 µm/min (citing Yasuda 2011) [Matsumoto2015]
  `verified-full-text`. Chen 2026 reports 0.7 to 3.1 s along a tube at 1000 sccm and argues C2H2 is the
  intermediate other hydrocarbons must first form [Chen2026] `abstract-only`. Our plug-flow dwell is
  about 0.7 s over 200 mm (Section 3.5), an order of magnitude below the Futaba optimum.
- Liu 2023 uses buoyancy (a Richardson number) as the working mechanism for kite growth in a 44 mm
  semicircular tube, 300 to 600 sccm at 930 °C, qualitatively [Liu2023] `verified-full-text` (arXiv).
- Not read beyond metadata or abstract: Endo 2004 and Kuwana 2005/2006 (Kentucky xylene-ferrocene tube
  reactor CFD) [Endo2004] [Kuwana2005] [Kuwana2005deact] [Kuwana2006]; Grujicic 2002/2003
  [Grujicic2002] [Grujicic2003]; Lysaght and Chiu 2008-2010 (fully coupled reactor-scale model with
  gas and surface chemistry; abstracts only) [Lysaght2008] [Lysaght2009] [Lysaght2010]; Youn 2013 and
  Yang 2018 (temperature-gradient CVD with Frouzakis) [Youn2013] [Yang2018]; Raji 2013 (2D COMSOL,
  "a considerable variation" between gas temperature near the catalyst and the furnace wall)
  [Raji2013] `abstract-only`. No paper matching "Na et al." was found.

### 4.4 A verification case for OpenFOAM

Nicolas et al. 2011 give reference solutions, to 4 or 5 significant digits from four codes with
Richardson extrapolation, for steady 3D Poiseuille-Rayleigh-Bénard flow in a channel heated below and
cooled above at **Re = 50, Ra = 5000, Pr = 0.7** [Nicolas2011] [Nicolas2011b] `abstract-only` (the HAL
copy, hal-00692092, timed out from the runner twice today). Bammou et al. reproduced it on a
128 x 176 x 50 non-uniform grid and "agree well" (arXiv preprint p. 11, Sec. 4) [Bammou2013]
`verified-full-text`, which gives a grid size to start from. Running that case first would verify the
buoyant solver set-up at our Re before the reactor geometry.

## 5. Numbers the CFD can use

| Quantity | Value | Conditions | Source | Tag | Use |
|---|---|---|---|---|---|
| Axial wall profile, heated zone | CSV, 1 cm steps, plateau 596.3 °C, -22 °C at ±95 mm | 600 °C (inferred) setpoint, no flow, plugged ends (assumed) | [MTI_OTF1200XS] | `verified-full-text` (digitized) | wall boundary condition, scaled by (T - 25 °C) |
| Uniform length, MTI | 60 mm (±2 °C) stated; 99 mm in a 4 °C band from the chart | 600 °C | [MTI_OTF1200XS] | `verified-full-text` | check on the wall model |
| End drop at heated-zone edge, small furnaces | 3.5-5.7 % of (T - 25 °C) | MTI 450/600 °C; Mini-Mite 1100 °C | Sec. 2 | computed here | wall model sanity check |
| Uniform length/heated length | about 0.2-0.5 (±1 to ±5 °C) | plugged ends, no flow | Sec. 2 | `verified-full-text` | wall model sanity check |
| In-tube thermocouple minus furnace reading | +36 °C | 22 mm tube, zones 750/750/500 °C, Ar 600 sccm | [NessimThesis2009] p. 174 | `verified-full-text` | validation (zone coupling) |
| Downstream gas temperature vs upstream preheat | 414 to 511 °C (table in 3.2) | 22 mm tube, 750 sccm Ar/H2/C2H4, growth zone 475 °C | [NessimThesis2009] p. 190 | `verified-full-text` | validation case |
| Preheater transit and heat-up | 130 ms (cold-gas), 30 ms to heat | 4 mm bore, 75 mm, 400 sccm | [PlataThesis2009] p. 152 | `verified-full-text` | comparison of time-at-temperature |
| Preheater residence (coiled injector) | 10.4 s; 12.36 s to sample; about 1 s near substrate | 1700 sccm | [Lee2019JPCC] Sec. 3.1 | `verified-full-text` | comparison |
| Cold-wall tube temperature over a 725 °C platform | below 70 °C over 4-5 cm, room temperature elsewhere | 48 mm quartz tube, about 600 sccm | [PlataThesis2009] p. 176 | `verified-full-text` | validation for the cell walls |
| Effluent composition after preheat | e.g. methane to 17,000 ppmv at 1040 °C; 1,3-butadiene 1,300-3,600 ppmv | C2H4/H2 70/330 sccm, 690-1040 °C | [PlataThesis2009] pp. 135, 140 | `verified-full-text` | input to run 3 (chemistry) |
| Composition-switch settling | about 0.5 L dead volume at 500-1000 sccm | 22 mm Mini-Mite system | [LiThesis2016] Ch. 2 | `verified-full-text` | transient CFD of gas switching |
| Centerline gas temperature, hot-wall tube with flow | within 5 °C of set point at center; 205 °C at the outlet with 100 mm of tube outside the furnace | 46.4 mm ID, 0.5 SLPM H2 (Re 2), 1100 °C | [Kuvshinov2021] pp. 104-105 | `verified-full-text` | validation of the furnace-exit cooling |
| Unheated tube-end wall temperature that matched the measured gas profile | 25 / 25 / 80 / 152 / 205 °C at set points 25 / 300 / 700 / 900 / 1100 °C | same reactor | [Kuvshinov2021] Table 6.3, p. 106 | `verified-full-text` | first guess for our furnace-end wall boundary condition |
| No transverse recirculation | Gr/Re² < 25 (4 ≤ Re < 100); Gr/Re < 100 (Re ≤ 4) | 2D duct, H2/N2, wall-temperature steps | [Ingle1994] | `abstract-only` | expect return flow (we are at 27-5,500) |
| Moving transverse rolls / mixed rolls | 200-1900 Ra/Re² at Re 1-7.5 / 70-200 Ra/Re² at Re 6-20 | air, 20 mm gap flat duct heated below | [ChangLin1996] p. 5146 | `verified-full-text` | decide transient versus steady runs |
| Roll onset between plates | Ra_c = 1708 | fully developed Poiseuille flow | [Bammou2013] p. 3 (secondary) | `verified-full-text` | sanity check |
| OpenFOAM verification case | Re 50, Ra 5000, Pr 0.7, reference values to 4-5 digits | 3D channel heated below, Boussinesq | [Nicolas2011] | `abstract-only` | solver verification before the reactor |
| Dwell time used in CNT forest growth | optimum about 5 s (C2H2); 4-7 s (C2H4) | Futaba group, IR furnace with shower head | [Matsumoto2015] | `verified-full-text` | context: ours is about 0.7 s plug flow |
| CNT reactor CFD settings (Bedewy group) | CFX, SST, Monte Carlo radiation, buoyancy off, 1.4 M elements, 1700 sccm He | IR rapid-thermal reactor | [Aurenzi2025] Sec. 2.2 | `verified-full-text` | contrast: keep buoyancy on |

## 6. Disagreements and cautions

- MTI's spec (60 mm at ±2 °C) and its own chart (about 99 mm inside 4 °C) disagree; the chart is the
  data, the spec is a guarantee.
- Plata's 130 ms is a cold-gas number; the hot transit is about a quarter of it (computed here).
- Lee 2019 says the gas does not heat in their IR zone; that holds for radiative absorption, but their
  own 1 s near-substrate residence shows convective heating next to the hot substrate matters, as it
  will in our cell.
- Nessim's "no preheat" case still had the sample at 414 °C against a 475 °C setpoint: cold gas and an
  unheated upstream tube cool the sample zone. The direction of coupling matters for our substrate
  heater sizing too.
- Preheat ranges in the same reactor differ by study: about 900 to 1120 °C for the growth map
  (Meshot's dissertation, Ch. 5; Najaf Tomaraei 2025 quotes 980 to 1120 °C), 690 to 1200 °C for
  Plata's effluent study. Both "130 ms" (Plata, cold gas) and "less than 0.1 sec" (Meshot) describe
  the same 4 mm, 75 mm preheater; the hot-gas value is about 30 to 40 ms (computed here).

## 7. Not obtained

- Published versions behind ACS (Meshot 2009, Nessim 2008/2009, Plata 2009/2010) and Elsevier
  (Nessim 2011, Sugime and Noda 2012, Lee 2001): Cloudflare checkboxes on the BYU route, not clicked.
  Their thesis or manuscript versions cover what the CFD needs, except Sugime and Noda's cold-gas
  geometry and C. J. Lee's preheater.
- Robofurnace's Fig. S4 (Mini-Mite profile with distance) is in AIP supplementary material, not
  fetched.
- Item 3 classics, all paywalled and not read (priority order, with what to pull):
  Ingle and Mountziaris 1994 (definition of Gr, critical-Re table for H2 and N2; Cambridge timed out on
  the BYU route); Visser et al. 1989 (return-flow onset with TiO2 visualization, DOI
  10.1016/0022-0248(89)90127-9); Endo et al. 2004 and Kuwana et al. 2006 (gas temperature history in a
  CNT tube reactor); Lysaght and Chiu 2008 (reactor-scale CNT model); Jensen, Einset and Fotiadis 1991
  (the review's horizontal-reactor regime map); Einset, Jensen and Kleijn 1993 (origin of return flows);
  Moffat and Jensen 1986 (DOI 10.1016/0022-0248(86)90290-3; the brief's "-6" ending is wrong) and 1988
  (10.1149/1.2095638); Youn 2013 and Yang 2018; Yousef and Tarasuk 1981; Nicolas 2011 (HAL timed out);
  Chiu and Rosenberger 1987 (LDV data); Wasel 2006 (Kentucky dissertation on the Endo/Kuwana reactor,
  open but 403 to the runner and to a plain request through the BYU route). Elsevier, ACS, AIP and
  IOP all showed captchas or 403s; APS worked through the BYU route.
- Google Scholar was not usable (captcha on the first query).
- MTI's measurement conditions for the chart are not published; only MTI could say.
