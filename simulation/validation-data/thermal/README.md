# Thermal validation data: part ratings and material properties

Makers' limits for every part of the reaction cell and preheater, and temperature-dependent material
properties (20 to 1000 C where the source covers it), for Run 1 (thermal FEA of the cell), Run 2
(reactor CFD), Run 4 (structural FEA of the frame) and Run 5 (power, heat and utilities budget).
Gathered by Run 10's thermal helper on 2026-12-11. Every number was read in the maker's page or
datasheet text, an open report, or (where a PDF had no text layer) on the rendered page; nothing was
taken from a search or WebFetch summary. Sources are in [`references.md`](references.md), the fetch log
in [`sources.md`](sources.md), pages the runner could not read in [`needs-full-text.md`](needs-full-text.md),
and values Run 10's main thread read through the lab browser in [`lab-browser-values.md`](lab-browser-values.md).

## Datasets

| File | What | Serves | Rows | Extraction | Access |
|---|---|---|---|---|---|
| [`forest_emissivity_compiled.csv`](forest_emissivity_compiled.csv) | Emissivity, absorptance and reflectance of vertically aligned CNT forests (SWCNT super-growth and MWCNT, 2-600 um tall, 0.025-0.33 g/cm3 where stated), 0.2-200 um, measured at room temperature and 100 C, ... | Run 1 (thermal FEA of the reaction cell: forest surface emissivity on the heated coupon); Run 5 (heat budget) | 97 | computed, digitized-raster, table-transcribed, text-transcribed, vector-extracted | oa |
| [`forest_thermal_conductivity_compiled.csv`](forest_thermal_conductivity_compiled.csv) | Thermal diffusivity and thermal conductivity of vertically aligned CNT forests (MWCNT, 0.9-5 vol. %, 15-1500 um tall; one dense forest and one CNT mat for comparison), ... | Run 1 (thermal FEA of the reaction cell: the CNT forest layer on the Si coupon); Run 5 (heat budget); Run 9 (mesoscale forest model, transport check) | 38 | table-transcribed, text-transcribed | oa |
| [`graphite_cp_janaf.csv`](graphite_cp_janaf.csv) | Heat capacity of graphite (carbon reference state, NIST-JANAF table C-002) at 298.15-1500 K in J/(mol K) and J/(kg K), as the specific heat of a CNT forest, ... | Run 1 (thermal FEA of the reaction cell: CNT forest on the Si coupon); Run 5 (heat budget) | 16 | table-transcribed | oa |
| [`materials_al6061t6.csv`](materials_al6061t6.csv) | Aluminum 6061-T6/T651: room-temperature design allowables, and conductivity, specific heat, mean CTE, modulus and yield strength against ... | Run 4 (structural FEA of the aluminum frame and plates); Run 1 (thermal FEA where aluminum parts touch the cell); Run 5 (heat budget) | 21 | computed, table-transcribed, vector-extracted | oa |
| [`materials_alumina.csv`](materials_alumina.csv) | Alumina ceramics, 96 % to 99.8 % Al2O3 (heater insulators G11a, fish-spine beads G11c, feedthrough insulators): density, elastic constants, k, cp, ... | Run 1 (thermal FEA of the reaction cell: heater stem insulators, beads, feedthroughs); Run 5 (power and heat budget) | 87 | table-transcribed | oa, vendor-page |
| [`materials_copper_ofhc.csv`](materials_copper_ofhc.csv) | Oxygen-free copper (C10100/C10200, OFHC): thermal conductivity and heat capacity 273-1300 K, thermal expansion 293-800 K, room-temperature density ... | Run 1 (thermal FEA: CF copper gaskets, cooling coil, heater power conductors); Run 5 (heat budget, coil) | 70 | table-transcribed | oa, vendor-page |
| [`materials_fused_quartz.csv`](materials_fused_quartz.csv) | Fused quartz and fused silica (preheat tube G2, quartz viewports): density, elastic constants, k, cp, CTE, viscosity points, maximum working ... | Run 1 (thermal FEA of the reaction cell); Run 2 (reactor CFD, preheat tube); Run 5 (power and heat budget) | 121 | table-transcribed, text-transcribed | oa, vendor-page |
| [`materials_inconel600.csv`](materials_inconel600.csv) | INCONEL alloy 600 (UNS N06600) thermal conductivity, specific heat, mean CTE, resistivity, Young's and shear modulus, Poisson's ratio and ... | Run 1 (thermal FEA: heater and thermocouple sheaths, any Inconel hardware in the cell); Run 5 (power and heat budget) | 18 | table-transcribed | vendor-page |
| [`materials_kodial_glass.csv`](materials_kodial_glass.csv) | Kovar-sealing borosilicate glass of the Kodial viewport (G17, Lesker VPZL-450): density, elastic constants, CTE, viscosity points and conductivity ... | Run 1 (thermal FEA of the reaction cell: viewport window thermal stress) | 25 | table-transcribed, text-transcribed | vendor-page |
| [`materials_polymers.csv`](materials_polymers.csv) | Polymers in or near the hot cell: FKM (Viton) O-ring elastomer thermal expansion, PEEK (Victrex 450G) and acetal (Delrin 500P NC010) density, ... | Run 1 (thermal FEA of the reaction cell: O-ring grooves and couplings, insulating standoffs); Run 4 (structural FEA of frame and fixtures, polymer parts) | 34 | table-transcribed | vendor-page |
| [`materials_ss304_316.csv`](materials_ss304_316.csv) | Types 304/304L and 316/316L stainless steel: thermal conductivity, specific heat, density, mean thermal expansion (300-1300 K), and ... | Run 1 (thermal FEA of the CF six-way cross, flanges and stage hardware); Run 2 (reactor CFD wall properties); Run 4 (structural FEA of steel parts); Run 5 (heat budget) | 38 | table-transcribed | oa, vendor-page |
| [`materials_water.csv`](materials_water.csv) | Liquid water properties at 101.325 kPa and 300 kPa, 15 to 60 C (cooling-coil water side) | Run 1 (thermal FEA, copper cooling coil convection); Run 5 (power, heat and utilities budget) | 20 | computed | oa |
| [`parker_fkm_seal_life_fig2_28.csv`](parker_fkm_seal_life_fig2_28.csv) | Temperature a fluoroelastomer (FKM) seal withstands against exposure time, Parker "Seal Life at Temperature" curve | Run 1 (thermal FEA: FKM O-ring temperatures against time, REQ-913); integration pass (short excursions above 200 C) | 13 | vector-extracted | vendor-page |
| [`part_ratings_compiled.csv`](part_ratings_compiled.csv) | Makers' limits for the reaction-cell and preheater parts (temperature, ramp rate, pressure, current, flow), one row per stated value | Run 1 (thermal FEA of the reaction cell); Run 2 (reactor CFD); Run 5 (power, heat and utilities budget); Run 4 (structural FEA, pressure and material rows) | 83 | computed, text-transcribed, vector-extracted | vendor-page |

## Which limit Run 1 should use, part by part

All rows are in [`part_ratings_compiled.csv`](part_ratings_compiled.csv) (filter on `bom_id`). The makers
rate their parts for vacuum, air or O2, never for 1 atm H2/C2H4/Ar, so every limit below is a ceiling for
the part's own temperature, not a statement that the part works in the process gas.

| Part (BOM line) | Limit to check against | Source key | Other values found |
|---|---|---|---|
| Kodial viewport, Lesker VPZL-450 (G17) | 350 C anywhere on the viewport; heating and cooling at most 2 C/min (Lesker says 2-3); no direct thermal radiation on the window | KJLC_KodialCF, KJLC_VPZL450 | Accu-Glass rates its own 7056 viewports 250 C (precautions sheet) but 350 C for the seal (datasheet), and 10 or 20 C/min. Treat 250 C as a warning line. Glass data: `materials_kodial_glass.csv` |
| CF joints: cross C6-0450 (G10), copper gaskets GA-0450 and GA-0275 (G63, G65) | 450 C | KJLC_GA0450, KJLC_GA0275, KJLC_CFtech | Lesker reports, as anecdote, that long bakes at 550 C anneal the gaskets so joints leak on cooling; silver-plated bolts above 200 C (galling, not sealing) |
| Stage flange, Accu-Glass 15D-4TC2P-450 (G12) | 250 C, operating and bake | AccuGlass_15D4TC2P450 | power pins 20 A; the stage posts screw into its vacuum face, so the heater heats it by conduction and radiation |
| OFE copper power conductor, Accu-Glass 111321 (G12n) | 400 C | AccuGlass_111321 | |
| Fish-spine beads, HeatWave 101471-01 (G11c) | 450 C | HeatWave_711 | 95 % alumina; material data in `materials_alumina.csv` |
| Inline power connectors, HeatWave 101470-03 (G11b) | 400 C in vacuum, 150 C in air; 20 A | HeatWave_711 | 1 atm H2/Ar is neither case: use 150 C wherever air can reach them (venting, purge, a leak) and 400 C otherwise |
| Button heater, HeatWave 102746-01 (G11) | 1200 C (rated in O2) | HeatWave_UHV | HeatWave's estimate (drawing note, environment not stated, vacuum assumed): 49.8 W at 800 C, 64.1 W at 1000 C, 88.4 W at 1200 C (V x A); 0.98 ohm hot. 1 atm H2 needs more power: Run 1 and Run 5 should compute it, not reuse these |
| FKM O-rings: KF centering rings (G114, G115, G117; M28d on the KF50 tee) and the tube O-ring couplings (G14, G15) | 200 C (REQ-913) | ParkerORD5700 (Table 3-18, air), KJLC_OV* | Lesker's compound 9505-75: -26 to 210 C. Parker generic FKM: 204 C continuous (sec. 2.2.7), 205 C (sec. 7 legend), short term up to about 248-250 C (Fig. 2-3, hours not given). Lesker's KF notes: KF joints 120-180 C. Chemours (the FKM polymer maker): elastic indefinitely in air oven aging to 204 C, service limits 3,000 h at 232 C to 48 h at 316 C. Time at temperature: `parker_fkm_seal_life_fig2_28.csv`. G14, where the hot preheat tube passes through the O-ring, is the joint to check first |
| SMPW-K-F jack in the KF50 tee (REQ-515) | 180 C; discoloration possible from 150 C, electrically harmless | Omega_SMPW, Omega_SMPWKF_page | The probe's molded plug body is rated 220 C (Omega xMQSS page). HMPW (liquid crystal polymer) is rated 260 C |
| 9-pin D-sub feedthrough on the tee, Accu-Glass 9D-K40 (M23) | 150 C operating ("limited by O-ring type used"), 200 C bake | AccuGlass_9DK40 | tighter than REQ-515's 180 C: the tee's limit is 150 C unless the O-ring is upgraded |
| PEEK 9-way connector and Kapton ribbon, Accu-Glass 100330 (M23b) | 250 C | AccuGlass_100330 | |
| Tube furnace, MTI OTF-1200X-S (G1) | 1100 C continuous (1200 C for under 1 h; 1000 C under vacuum); heating at most 20 C/min; tube pressure below 3 psig | MTI_OTF1200XS | heated length 200 mm (single zone); uniform zone 60 mm at +/-2 C, stated only at 600 C; 1.2 kW; shell below 70 C |
| Fused quartz tube, MTI TQ25D1000 (G2) | 1200 C (1000 C under vacuum); gas flow below 200 sccm; below 0.02 MPa (0.2 bar, 3 psi) gauge | MTI_TQ25D1000 | OD 25 +/-0.5 mm, ID 20.5 +/-0.75 mm. Material data in `materials_fused_quartz.csv` |
| Copper cooling coil (G50), flow switch (G51) | no part number yet, so no maker rating | | water properties for the coil's convection in `materials_water.csv` |

## Tightest limits for the integration pass

In the order they are likely to bind (agent judgment from the BOM layout, to be confirmed by Run 1):

1. **Viewport ramp and radiation (G17).** Lesker allows 2-3 C/min and no direct thermal radiation, and the
   window looks at a 550-950 C heater 92 mm away. Run 1 should report the window's center and rim
   temperatures and their rates of change during heat-up and cool-down, not only the steady peak; the
   350 C bake limit is unlikely to bind before the rate and gradient do.
2. **Stage flange at 250 C (G12).** The flange carries the heater stage, so its vacuum face is the hottest
   rated part near the heater after the beads and connectors.
3. **The KF50 tee: 150 C for the 9D-K40 feedthrough, 180 C for the SMPW-K-F jack (REQ-515).**
4. **FKM O-rings at 200 C (REQ-913)**, first at G14 where the preheat tube leaves the furnace and enters the
   cell. Parker's 204 C is a 1,000 h figure; its seal-life curve (vector-extracted) allows about 213 C for
   100 h and 235 C for 10 h, so a seal that runs near 200 C for the instrument's life needs a replacement
   interval, and brief excursions are tolerable.
5. **Gas flow through the quartz tube (G2).** MTI says to keep flow below 200 sccm to limit thermal shock;
   the BYU recipe family runs about 311 sccm H2 + 338 sccm C2H4 (about 650 sccm), so Run 2 should look at
   the cold-gas inlet end of the hot tube, and the integration pass should decide whether to preheat the
   gas, stage the flows, or accept the risk with a spare tube.
6. **BeCu inline connectors at 150 C in air (G11b)**, if air can reach them.
7. **Furnace shell below 70 C (G1)** against REQ-913's 60 C touch limit: guard or label it.

## Where the part sources disagree

- **Kodial (7056) viewport bake limit:** Lesker 350 C (its own part); Accu-Glass 250 C in its installation
  sheet but 350 C for the glass-to-metal seal in its datasheet. The BOM part is Lesker's, so 350 C governs,
  with 250 C as a warning line.
- **Viewport heating and cooling rate:** Lesker 2-3 C/min; Accu-Glass 10 C/min (installation sheet) and
  20 C/min (datasheet). Use Lesker's.
- **FKM upper limit:** Lesker's 9505-75 compound 210 C; Parker 204 C (text), 205 C (section 7), 200 C in air
  (Table 3-18), about 203 C read from Fig. 2-3; Lesker's KF notes 120-180 C for KF joints. REQ-913's 200 C
  matches Parker's air figure.
- **FKM time at temperature:** Parker's seal-life curve gives about 1,000 h at 204 C, 100 h at 213 C and 10 h
  at 235 C; Chemours, which makes the polymer, gives 3,000 h at 232 C and 1,000 h at 260 C. Parker's figures
  are conservative estimates for a sealing O-ring, Chemours' are for the compound's elasticity; use Parker.
- **FKM low limit (not binding here):** Parker's text says -26 C for static seals, while Fig. 2-3's bar starts
  near -17 C (close to the text's dynamic limit of -15 to -18 C).
- **Omega connector:** 180 C on the SMPW datasheet and product page; 220 C on the xMQSS page, which is the
  probe's molded plug body, not the SMPW-K-F jack.

## Material properties

The `materials_*.csv` files were compiled by two helper threads of this run (metals and water; glasses,
ceramics, polymers and emissivities). Their disagreements and limits are summarized below once both have
reported (in progress at the time of this snapshot).

## CNT forest properties for Run 1

Run 1's cell model (`simulation/thermal-fea/cell/run.py`, `MAT["forest"]` and `EPS_CLEAN`) gives the 1 mm, 0.01-0.03 g/cm3
forest on the Si coupon k = 0.5 W/(m K), cp = 700/1300/1600 J/(kg K) at 300/800/1200 K and emissivity 0.98, all without a
read source. Gathered by Run 10's forest-properties helper and its emissivity fork on 2026-12-11 from open full texts only
(conductivity: three Georgia Tech theses, four PMC articles and a Nature Communications Source Data workbook; emissivity:
Mizuno 2009 on PMC, a Georgia Tech thesis, an MIT author manuscript and two NASA reports; cp: the NIST-JANAF table); the papers
that did not open are in [`needs-full-text.md`](needs-full-text.md).

| Property | Run 1 now | What the open data say | Take |
|---|---|---|---|
| k along the tubes, room temperature | 0.5 W/(m K) | laser flash on coated forests gives diffusivity 29-62 mm2/s, so alpha x density x cp = 0.2-1.3 W/(m K) at 0.01-0.03 g/cm3 (0.35-1.3 from Gu's 49-62 mm2/s, 0.2-0.7 from Lin's 29-34 mm2/s; 0.41 and 1.15 W/(m K) for Gu 2011's 0.012 and 0.026 g/cm3 forests, agent-derived from his measured diffusivities and fill factors); photoacoustic layer values 0.44-3.8 W/(m K) at 0.08 g/cm3 (Bougher 2015) | 0.5 W/(m K), range 0.2-1.5 |
| k across the tubes | 0.5 (isotropic) | no open forest measurement; a MWCNT mat through its thickness: 0.11-0.14 W/(m K) | 0.05 W/(m K), range 0.02-0.15, if the model is anisotropic |
| k against temperature | constant | no clean open data above room temperature: the only 25-400 C series (Han 2026) tracks its silicon substrate | constant; run 0.2 and 1.5 W/(m K) as sensitivities |
| cp | 700, 1300, 1600 J/(kg K) | graphite (NIST-JANAF): 714, 1651, 1895 J/(kg K) at 300, 800, 1200 K | JANAF graphite (Run 1 is 21 % low at 800 K) |
| emissivity | 0.98 | measured at 100 C: 0.980-0.987 normal total (six SWCNT forests, 170-590 um, 0.029-0.084 g/cm3, Mizuno 2009); 1 - hemispherical reflectance at room temperature 0.98-0.995 (SWCNT) and above 0.99 (MWCNT, 80-100 um); no open measurement above 100 C; computed from the room-temperature spectrum for 500-900 C: 0.992-0.994 (agent-derived) | 0.98, sensitivity 0.95-0.995; 0.6-0.9 for a forest top crushed by the flat punch; ramp up from bare Si during the first micrometers of growth |

Cautions. (1) Several sources state a "VACNT conductivity" of 27-76 W/(m K) computed as diffusivity x the CNT's own density
(1.3 g/cm3) x cp: that is the conductivity of the tube material, not of the forest layer, and overstates a 1 vol. % forest's
conductivity by about 100 times; the CSV gives both, with the basis in `k_stated_basis` and `k_film_basis`. (2) Uncoated forests
read high in laser flash because the pulse is absorbed inside the forest (Lin 2011, Fig. 4.7), so the 32-40 W/(m K) of a dense
(0.39 g/cm3), uncoated forest (Park 2026) is an upper value for dense forests and does not transfer to Run 1's. (3) The single
thermoreflectance fit of 18 W/(m K) at 0.038 g/cm3 (Pei 2018) implies a diffusivity of 680 mm2/s, ten times every laser-flash
value, and is treated as an outlier. (4) A forest compressed past its buckling strain conducts much less (Lin 2011: diffusivity
falls from about 30 to 9 mm2/s at 50 % compression), which matters if the in-situ mechanical test crushes the forest before a
thermal measurement.
