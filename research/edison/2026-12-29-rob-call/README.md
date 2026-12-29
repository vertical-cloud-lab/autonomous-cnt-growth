# Rob Davis's call of 2026-12-28: what the literature says about his four points

On a call on 2026-12-28, Rob Davis made four points, relayed by Sterling (a paraphrase, not a quote): his group
had a lot of trouble with cold-wall systems across several low-pressure CVD setups, with material depositing where
it shouldn't, even on wires, causing shorts, and with plasma arcing; in facilities he has seen, cold-wall furnaces
sat idle much more than hot-wall ones; and he liked depositing the catalyst (Al₂O₃, then Fe, by e-beam) in place so
the closed loop can change it. This study asks what the literature says about each:

- **Q1.** Uptime, availability or idle time of hot-wall against cold-wall CVD tools.
- **Q2.** The cold-wall failure modes behind his experience (carbon on heater leads and insulators, shorts,
  arcing), and what changes near atmospheric pressure with a heater at tens of volts.
- **Q3.** What exposing the Al₂O₃/Fe catalyst to air between deposition and growth does to forest growth and its
  run-to-run repeatability.
- **Q4.** Whether an e-beam evaporator can sit in, or be joined to, the growth chamber, and the precedents for
  deposition and growth without an air break.

The growth context: option C, a hot-wall tube, is the proposed baseline (DEC-340, DEC-390) and DEC-301's cold-wall
cell (option A, a 1 in. button heater under a quartz carrier in a water-cooled CF cross with a tube-furnace gas
preheater; option B adds a heater above) stays open. Growth is near 1 atm (about 1 kPa above), Fe on Al₂O₃,
ethylene and hydrogen, 700 to 800 °C, no plasma. It builds on the cold-wall versus hot-wall study of 2026-12-15
([`../2026-12-15-cold-vs-hot-wall/`](../2026-12-15-cold-vs-hot-wall/README.md)) and the substrate study's Q3e on
an air break between Al₂O₃ and Fe ([`design/substrate/research/literature_raw.md`](../../../design/substrate/research/literature_raw.md)),
and does not repeat them.

**Method (2026-12-29).** Four Edison Scientific literature tasks (all `success`; answers and artifacts in
[`edison/`](edison/)) and manual searches: OpenAlex, Crossref, Semantic Scholar (rate-limited), arXiv, general web
search, theses, vendor manuals, facility reports and patents, with citations chased both ways for the key papers.
Pages that blocked the runner went through the lab Pi's browser one at a time; Google Scholar showed a
captcha and was not used again, and publisher challenge pages were left. Every query is in
[`sources.md`](sources.md), with how each source was read. No CAD, BOM, requirement, risk or decision record was
changed.

**Tags.** `verified-full-text`: the claim was checked this session against the paper, thesis, manual or report
itself. `web-page`: a vendor, facility or patent page read in full this session. `abstract-only`: only the abstract
(or a search snippet) was read. `Edison`: Edison's reading of a paper nobody here could open; treat as a lead.
Quotes are kept to a sentence.

## Short answers

- **Q1, idle time.** No study compares hot-wall and cold-wall CVD tools on uptime or idle time. The proxies lean
  Rob's way but are confounded: cold-wall epi reactors had the lowest availability of any tool class in a 1989
  survey of 20 fabs (67 %, against 87 % for hot-wall diffusion furnaces), and the one cold-wall carbon tool with
  records needs a multi-day heater-stack teardown to clean.
- **Q2, shorts and arcing.** Near 1 atm a heater at 20 V or less cannot ignite the gas (Paschen minima are 137 to
  330 V), so plasma arcing does not carry over; carbon paths on leads and insulators, series arcs at an opened lead
  and H₂ or carbon attack on an exposed element do, and only a heater outside the gas (option C) removes them.
- **Q3, air break.** A 1 nm Fe film oxidizes in minutes in air, but with an H₂ reduction step oxidized catalyst
  grows forests, and no study isolates an air-break penalty; measured run-to-run scatter comes from water, O₂ and
  reactor history, cut 5-fold to 17-fold by controlling them.
- **Q4, evaporator.** An e-beam gun cannot share a near-atmospheric growth volume (specified below about 10⁻⁷ mbar;
  e-guns arc when the pressure is too high); no-air-break precedents keep the evaporator behind a gate valve or grow
  at about 1 Pa, and none grows near atmospheric pressure.

## Q1. Uptime, availability or idle time of hot-wall and cold-wall CVD tools

**No published study compares them.** Neither the manual search nor Edison (q1) found a comparison of hot-wall
and cold-wall CVD tools by uptime, SEMI E10 availability, MTBF, MTTR or idle time, for semiconductor tools,
shared facilities or CNT and graphene growth. What can be cited are proxies, each with a confound.

### Semiconductor practice

| Source | Finding | Tag |
|---|---|---|
| Dataquest 1989, *Multi-Client Productivity Study* (20 fabs, 10 companies; [Computer History Museum archive PDF](https://archive.computerhistory.org/resources/access/text/2013/04/102723214-05-01-acc.pdf)), no DOI | "Available time ranged from a low of 67 percent for all epi reactors to a high of 91 percent for track equipment." Epi reactors (18 tools; barrel epi reactors of the time were lamp-heated quartz bell jars whose wall "is cold", Moore, US 5,053,247, 1991, [PDF](https://patentimages.storage.googleapis.com/c2/7e/1c/c4620d443e28fc/US5053247.pdf), `verified-full-text`): 67 % available, MTBF 64 h, MTTR 7 h. Diffusion furnaces (209, hot-wall tubes): 87 %, 566 h, 26 h. CVD of all kinds (87): 78 %, 136 h, 24 h. PVD (46): 69 %, 83 h. All equipment: 80 %. | `verified-full-text` (scanned report; summary table on scan p. 13) |
| Helms et al. 1999, "Thermal processing: status and future of batch, hot-wall furnaces", *Solid State Technology*, Nov. 1999 ([archive page](https://sst.semiconductor-digest.com/issue/?id=18747)), no DOI | "Typical uptimes are around 98% for atmospheric furnaces and 94% for LPCVD furnaces"; MTBF over 1000 h for LPCVD; tubes changed quarterly or semiannually. Single-wafer tools fall short on MTBF, which the authors blame on cluster automation, not on cold walls. Authors worked for a batch-furnace maker. | `verified-full-text` (trade article) |
| Claasen et al. 1998, MRS Proc. 525, 3, [doi:10.1557/PROC-525-3](https://doi.org/10.1557/PROC-525-3) | Fab-model inputs for polysilicon: batch vertical furnace MTBF 600 h, MTTR 8 h; lamp-heated cold-wall single-wafer reactor 300 h, 4 h, with a chamber etch every run. Those inputs give about the same availability (95 to 98 %, our arithmetic). The cold-wall tool had the shorter cycle time but the higher cost per wafer. | `verified-full-text` (Table III; publisher's free excerpt) |
| Hayes and Davies, US 4,795,880 (1989), [Google Patents](https://patents.google.com/patent/US4795880A/en), no DOI | Hot-wall LPCVD tubes were cleaned "after a 5 micron film buildup, which occurs after 10 to 20 deposition hours", costing an estimated 10 to 20 % of processing time; wall film left in place "will flake". | `verified-full-text` (patent background) |
| Fugardi et al. 2005, ISSM, [doi:10.1109/ISSM.2005.1513310](https://doi.org/10.1109/ISSM.2005.1513310) | IBM's 300 mm hot-wall LPCVD nitride furnaces ran "20% below plan" on availability, with particles from wall deposits the top downtime cause. | `abstract-only` |
| Bondestam and Lindfors, US 6,939,579 B2 (2005, ASM), [Google Patents](https://patents.google.com/patent/US6939579B2/en), no DOI | The received view runs the other way: "In conventional chemical vapor deposition (CVD), a cold-wall design is an advantage", because cold walls collect less film and need cleaning less often. | `verified-full-text` (patent background) |

### Shared facilities

Facility booking systems log the hours Rob is describing, but nobody publishes them by reactor type. NIST's
NanoFab logs user, staff, maintenance, shutdown and outage hours per tool ("Tool Hours: 33407" in the year
shown); its most-used tools reach "approximately 50 %" use in business hours, and its lessons include an
unreliable tool whose jobs users "offloaded" onto others, the pattern Rob described (Liddle et al. 2020,
sections 9 to 11, [doi:10.6028/jres.125.009](https://doi.org/10.6028/jres.125.009), `verified-full-text`). The
University of Washington's facility reports "average machine uptime of 97.4-percent" (FY2016) and over 95 % on a
24/7 basis for many tools (FY2018), without naming the CVD tools
([FY2016](https://www.wnf.uw.edu/wp-content/uploads/2016/10/UW_AnnualReport_2015-2016.pdf),
[FY2018](https://www.wnf.uw.edu/wp-content/uploads/2018/11/WNF-Annual-Report.pdf), `web-page`). SEMI E10 counts an
idle but working tool as standby, not down, so "sat idle" could mean either; neither is published per reactor
type.

### CNT and graphene tools

- **Cold-wall Aixtron Black Magic Pro at Stanford (graphene on Cu).** More than 100 growths without a major
  clean, which the authors credit to the cold wall; a hot-wall tube, they say, needs replacing after about 10
  Cu growths (their comparison, not a measurement). The unplanned shutdowns included the top heater warping
  into the IR tube, "resulting in a path to ground that shorts the top-heater", after which the tube heated
  "due to arc-discharge" (a mechanical fault, not carbon); "bi-annual cleaning is recommended" (Wang and
  Neumann 2015, Stanford EE412 report, pp. 2 and 21 to 23,
  [PDF](https://snfguide.stanford.edu/files/sections/diplayfiles/ncwang_cmneumann_ee412_final_paper_graphenedev_final.pdf),
  no DOI, `verified-full-text`).
- **What a clean of that tool involves.** "The Aixtron BM should be cleaned on an annual or biannual basis
  depending on tool usage"; it means removing both graphite heaters, the cathode, the heater dome, the
  showerhead and the quartz sleeves over the molybdenum heater rods and thermocouple, acid dips, and "at least 3
  days" of quartz bakes (Stanford SNF SOP "Cleaning the Aixtron BM",
  [PDF](https://snfguide.stanford.edu/files/sections/diplayfiles/e241_rh_mc_sop.pdf), `web-page`). In the cold-wall
  tool the deposits that need cleaning sit on and around the heater stack.
- **Hot-wall CNT furnace at Stanford.** In its first months, "Of 24 sequential growths 19 were good, 4 were OK
  and 1 was bad" (the bad one a recipe error), with a 1 h O₂ clean at 1050 °C as routine; no uptime figures
  (Pitner and Swoboda 2015, Stanford EE412 report,
  [PDF](https://snfguide.stanford.edu/files/sections/diplayfiles/firstnano_startup_ee412_-_final_report_-_g.pitner_-_r._swoboda.pdf),
  `web-page`).
- **The cold-wall case as its advocates make it** is speed and cost, not uptime: about 20 min per graphene run
  against "typically > 70 minutes" hot-wall (Bointon et al. 2015, Moorfield nanoCVD,
  [doi:10.1002/adma.201501600](https://doi.org/10.1002/adma.201501600), `verified-full-text`, arXiv version). No
  maintenance data for Moorfield systems were found.
- **Hot-wall carbon reactors have their own cleaning burden:** "the need for daily cleaning of the ceramic reactor
  tube due to carbon deposits on the inside" of a carbon-synthesis reactor (Kim et al. 2022,
  [doi:10.5185/amlett.2022.011685](https://doi.org/10.5185/amlett.2022.011685), `abstract-only`; Edison describes it
  as a floating-catalyst reactor at 1420 °C, a poor analog for forests at 750 °C), and the air bakes before every
  run in the CNT papers under Q3.

**Bottom line (Q1).** No study compares hot-wall and cold-wall CVD tools on uptime, availability or idle time; the
one industry table that sets the two classes side by side (Dataquest 1989: cold-wall epi reactors 67 % available,
MTBF 64 h; hot-wall diffusion furnaces 87 %, 566 h) is 37 years old and confounded by process.
Cite Rob's point as experience backed by proxies, not as a finding: cold walls cut wall cleaning, but in carbon
CVD the deposits move onto the heater stack, whose clean is a multi-day teardown, and the one cold-wall carbon
tool with records (Stanford's Black Magic) logged a heater short to ground, with arcing, after its top heater warped.

## Q2. Cold-wall failure modes: carbon on the heater stack, shorts and arcing

**No first-hand report was found** of carbon shorting a heater, or of arcing, in a cold-wall CNT or graphene
reactor; the nearest is Stanford's Black Magic log in Q1, a top heater that warped into the IR tube and shorted to
ground, a mechanical fault. Rob's account matches mechanisms that are each documented somewhere else.

### Carbon collects on the heater stack

- In a cold-wall growth cell (an ambient-pressure XPS chamber with the sample on a heating element), one sample
  had "a highly contaminated surface due to the processing history of the chamber and heating element since
  cleaning", and after an O₂ anneal, by-products from "previous growths on the substrate holder and heating
  element" came back onto the sample (Carpena-Núñez et al. 2019, Results near Table 1 and Methods,
  [doi:10.1021/acsnano.9b01382](https://doi.org/10.1021/acsnano.9b01382), `verified-full-text`).
- Cold-wall forest rigs still burn carbon off before every run: Dee's chamber is "baked out by heating the closed
  system to 900 °C for 20 minutes to burn away carbon deposits" (Dee et al. 2019, *Chem. Mater.*,
  [doi:10.1021/acs.chemmater.8b03627](https://doi.org/10.1021/acs.chemmater.8b03627), `verified-full-text` in the
  2026-12-15 study).
- Alumina takes up carbon as well: Al₂O₃ particles held in CH₄/H₂ or CH₄/Ar at high temperature picked up carbon
  (less in H₂ than in Ar), and 1 h in air at 1200 °C regenerated them (Glerum 2024, Cambridge PhD thesis, p. 95,
  [doi:10.17863/CAM.109965](https://doi.org/10.17863/CAM.109965), `verified-full-text`). No electrical
  measurement.
- The closest evidence that grown carbon shorts conductors is Smovzh et al. 2010
  ([doi:10.1002/cvde.201006842](https://doi.org/10.1002/cvde.201006842), `abstract-only`): the abstract confirms a
  CVD reactor with biased electrodes, Fe catalyst and acetylene. Edison reads it as a filamentous carbon web that
  bridged the electrodes at 15 Torr and 800 °C and carried up to 0.2 A at 30 V or less, with a glow needing about
  500 V to ignite (`Edison`; the full text returned 403 to the runner).

### Exposed elements and terminals degrade in H₂ and hydrocarbons

- "Graphite heating elements are directly etched by H2 to produce CH4 whilst molybdenum can nucleate CNT caps",
  and tungsten "will react with CH4 carburizing the surface, resulting in the element becoming brittle"; the design
  answer was an alumina sleeve over the SiC element (Glerum 2024, pp. 76 to 77, `verified-full-text`).
- A pyrolytic-graphite-on-PBN heater at 800 °C with its terminals at 480 °C in 10⁻² Pa H₂: "After a lapse of 75
  hours, carbon of the power-supply terminal 3c was corroded and the heating element 20 was disconnected". With
  the terminals kept at 150 to 200 °C on a longer rod, it ran 200 h unchanged. The same patent states "pyrolytic
  boron nitride is resistant to hydrogen" (Shin-Etsu, EP 1 753 014 B1, 2009, Comparative Example, no DOI,
  [EPO full text](https://data.epo.org/publication-server/rest/v1.2/patents/EP1753014NWB1/document.xml),
  `verified-full-text`). PG/PBN is the Boralectric type of heater; this is a vendor patent, at a hydrogen pressure
  about a million times below ours.
- Ta and W filaments carburize and "break during sample handling" (Okoli et al. 1991, *J. Phys. IV*,
  [doi:10.1051/jp4:19912111](https://doi.org/10.1051/jp4:19912111), `verified-full-text`), and carburization
  makes a W filament's temperature and lifetime drift in hot-wire CNT growth (Oliphant 2008, MSc thesis, University
  of the Western Cape, no DOI, `verified-full-text`). Both are at 1400 to 2400 °C, far above our 700 to 800 °C.
- SiC elements are derated in hydrocarbons, to 3 W/cm², because of "Hot spotting from C pick-up" (I Squared R
  2023, element use by atmosphere, rev. 3,
  [PDF](https://isquaredrelement.com/wp-content/uploads/2023/09/Atmospheres-rev-3-2023.pdf), no DOI, `web-page`).
- Type K thermocouples in low-oxygen atmospheres suffer "green rot" and read low; the remedies given are a purged
  sheath or Type N ([instrumentationtools.com](https://instrumentationtools.com/thermocouples-green-rot-effect),
  `web-page`, a weak secondary source; the Omega and WIKA pages were blocked).

### Heater makers' guidance

- HeatWave Labs asks buyers to state, for a reactive atmosphere, the "pressure and components of working gas as
  well as flow patterns and rates", builds reactive-atmosphere heaters from Ni, stainless steel, Inconel and
  alumina rather than W, Mo, Ta and Re, and notes most of its heaters are "shielded from but not sealed from the
  chamber atmosphere", with sealed, purged versions available
  ([TB-212](https://www.cathode.com/pdf/tb-212%20specifying%20heaters.pdf), no DOI, `web-page`).
- The 1 in. button 102746 (option A's heater) is listed with a "1200 °C rating on oxidizing atmosphere (O2)" and
  an "Exposed element for maximum sample temperature"; no hydrogen or hydrocarbon rating is published
  ([product page](https://www.cathode.com/h_uhv.htm), `web-page`; RISK-961 records the same gap). The repo's
  model of the part has a bare Pt/Rh wire in 14 grooved runs about 1.5 mm apart on an alumina face
  (`cad/library/heatwave-labs/102746/part.yaml`), so in ethylene the live wire and the alumina between its runs face
  the gas.
- Momentive's PBN and PG heaters appear as UHV-rated and "chemically inert to most corrosive gases" in search
  summaries only (`abstract-only`); no hydrogen or hydrocarbon rating was found.

### Gas breakdown against carbon paths

| Gas | Paschen minimum | at pd | Source | Tag |
|---|---|---|---|---|
| H₂ | 290 V | 1.2 Torr cm | Korolov and Donkó 2015, stainless steel electrodes, [doi:10.1063/1.4929858](https://doi.org/10.1063/1.4929858) | `verified-full-text` (arXiv version, sec. IV.A) |
| H₂ | 273 V | 1.15 Torr cm | Chen 2016, Auburn MS thesis, Table 2.1 (a compilation), no DOI | `verified-full-text` |
| N₂ | about 280 V | about 0.6 Torr cm | Lisovskiy et al. 2000, [doi:10.1088/0022-3727/33/21/310](https://doi.org/10.1088/0022-3727/33/21/310) | `verified-full-text` (sec. 4, Fig. 2) |
| Ar | 137 V | 0.9 Torr cm | Chen 2016 | `verified-full-text` |
| He | 156 V | 4.0 Torr cm | Chen 2016 | `verified-full-text` |
| Air | 327 V | 0.567 Torr cm | Chen 2016 | `verified-full-text` |
| CH₄, C₂H₄ | not found | | none | gap |

- **No gas in the table breaks down below 137 V at any pressure.** Near 1 atm a 1 mm gap is 76 Torr cm (about 23
  Torr cm in gas-density terms at 1000 K), far up the right-hand branch, so millimeter gaps need kilovolts (our
  arithmetic from the cited minima; Edison q2 makes the same estimate). Gaps under about 25 µm at 1 atm break down
  below the Paschen curve (Massarczyk et al. 2017, sec. III.A,
  [doi:10.1088/1748-0221/12/06/P06019](https://doi.org/10.1088/1748-0221/12/06/P06019), `verified-full-text`),
  which matters for cracks and near-touching carbon.
- **Soot does not make breakdown easier:** an iron cathode "covered with soot" moved the argon curve to higher
  voltage (Lisovskiy et al. 2000, sec. 5, `verified-full-text`).
- **Once current flows, low voltages hold an arc.** The minimum arc in air at 100 kPa is 13 V and 0.45 A for
  copper and 20 V and 0.01 A for carbon (Martel 2018, TU Ilmenau dissertation, sec. 4.2.2, citing the Ignition
  Handbook; no DOI, urn:nbn:de:gbv:ilm1-2017000635, `verified-full-text`). A hot tungsten cathode held an arc in
  H₂ at 16.3 V, and at 10.0 V in dissociated hydrogen (Duffendack 1922,
  [doi:10.1103/PhysRev.20.665](https://doi.org/10.1103/PhysRev.20.665), `verified-full-text`).
- **Where Rob's arcing most likely came from** (our reading; his systems' details are not known here): a
  low-pressure tool sits near the Paschen minimum, where a mains-voltage heater (120 V AC peaks at 170 V, above the
  Ar and He minima; 240 V AC peaks at 340 V, above all of them), a plasma or bias supply, or a hot filament can
  strike a discharge.

### What changes near 1 atm with a heater at tens of volts

At 1 atm and 8 to 20 V (the stage supply, G84, is a 20 V unit), no glow or plasma can start, so the arcing part of
Rob's experience does not carry over. The risks that do not depend on pressure remain for any heater in the gas:
carbon paths across the alumina, between the leads and from a lead to the grounded clamp; a series arc where a lead
or crimp opens under current (20 V is the carbon minimum above); H₂ and carbon attack on the element and terminals;
and thermocouple drift. Adjacent runs of the 102746 sit under a volt apart (our estimate: about 10 V over 14 runs),
so carbon there would shunt current and shift the temperature profile rather than arc. A hot-wall tube keeps its
elements, terminals and control thermocouple outside the quartz, so none of these apply there; its deposits are on
the tube wall and are burned off in air. One correction to the
[cold-wall note](../../../design/growth/options/cold-wall-experience/README.md): Paschen minima are "a few hundred
volts" for H₂, N₂ and air (250 to 330 V) but lower for Ar (137 V) and He (156 V); its conclusion holds either way.

**Bottom line (Q2).** Near 1 atm a heater at 20 V or less cannot start a gas discharge (Paschen minima 137 to
330 V), so plasma arcing belongs to low pressure and higher voltages; carbon paths on the heater, leads and
insulators, series arcs at an opened lead (carbon arcs need about 20 V) and H₂ or carbon attack on exposed
elements remain, and no study measures how fast they develop.
A cold-wall cell keeps those risks because its heater sits in the gas; the hot-wall tube removes them by keeping
the heater, its terminals and its thermocouple outside the quartz.

## Q3. Air exposure of the Al₂O₃/Fe catalyst between deposition and growth

BYU's recipe already moves the catalyst through air (and resist and developer) and reduces it in H₂ during the
ramp: "hydrogen gas (H2) flows at a rate of 232 sccm in order to reduce the iron oxide that forms between
photolithography and growth steps" (Tanner and Jensen 2013, p. 399,
[doi:10.5194/ms-4-397-2013](https://doi.org/10.5194/ms-4-397-2013), `verified-full-text`). That is the reference.

### What air does to a 1 nm Fe film

- **It oxidizes it, quickly and through.** "The deposited Fe film readily oxidizes upon exposure to air, and
  reduction of the resulting oxide film is necessary for dewetting and subsequent CNT nucleation" (Dee et al.
  2019, *Carbon*, introduction, [doi:10.1016/j.carbon.2019.06.083](https://doi.org/10.1016/j.carbon.2019.06.083),
  `verified-full-text`). In a vacuum-linked system, 2×10⁻⁵ Torr of O₂ for 250 s at room temperature turned 0.3 nm
  Fe fully to Fe³⁺, and 20 s at 700 °C in vacuum only partly reduced it (Oida et al. 2011, sections II and III.A,
  Fig. 1, [doi:10.1063/1.3552306](https://doi.org/10.1063/1.3552306), `verified-full-text`). Edison reads de los
  Arcos et al. 2009 as showing 15 min in air almost completely oxidizes 1 nm Fe
  ([doi:10.1016/j.carbon.2009.03.049](https://doi.org/10.1016/j.carbon.2009.03.049), `Edison`).
- **It also leaves adventitious carbon.** Wirth et al. found an oxide layer on 8 nm Fe "due to the air exposure
  during sample storage/transfer" that H₂ reduced on heating, and traced run-to-run differences in the Fe phase
  (fcc versus bcc) and growth mode to residual carbon "from catalyst preparation, air transfer, and/or the CVD
  reactor" (Wirth et al. 2012, PDF pp. 5 and 8,
  [doi:10.1021/cm301402g](https://doi.org/10.1021/cm301402g), `verified-full-text`).

### Whether the oxide costs growth depends on the reduction step

- **Without H₂ at low pressure, oxidized Fe fails.** With Fe sublimed in situ at 10⁻⁸ mbar and acetylene alone at
  10⁻² mbar, "When the catalyst is oxidized, only an amorphous carbon film grows", while metallic Fe grew tubes down
  to 1 nm films (Bertoni et al. 2004, pp. 440 to 441,
  [doi:10.1016/j.carbon.2003.11.005](https://doi.org/10.1016/j.carbon.2003.11.005), `verified-full-text`). "Graphitic
  networks do not form on oxidized Fe" (Hofmann et al. 2009,
  [doi:10.1021/jp808560p](https://doi.org/10.1021/jp808560p), `abstract-only`). Edison reads Mattevi et al. 2008 as
  finding no growth from deliberately oxidized Fe/Al₂O₃ at about 2.5×10⁻³ mbar C₂H₂
  ([doi:10.1021/jp802474g](https://doi.org/10.1021/jp802474g), `abstract-only`; the detail is Edison's).
- **With a reducing step, air-exposed catalyst grows forests.** The closest in-situ versus ex-situ comparison is
  Carpena-Núñez et al. 2019 ([doi:10.1021/acsnano.9b01382](https://doi.org/10.1021/acsnano.9b01382),
  `verified-full-text`, OSTI accepted manuscript): 1 nm Fe on 10 nm ALD Al₂O₃ in an ambient-pressure XPS cell at
  750 °C with 40 mTorr H₂ and C₂H₂. The Fe deposited in situ (no air) was the most reduced and cleanest and grew a
  dense, aligned forest about 27 µm tall in 10 min; air-transferred, carbon-preloaded samples grew up to about
  100 µm; an air-transferred, clean sample grew sparse, poorly aligned tubes (Table 1, Figs. 3 and 5, PDF p. 12).
  Their summary: "high density forests can be obtained by either in situ deposition of a highly reduced catalyst,
  or by reduction of an ex situ deposited, oxidized catalyst using a strong reducing agent" (PDF p. 17). One sample
  per condition, the in-situ sample skipped the H₂ anneal, and water and carbon histories differ, so this is not
  an air-break-only test. (The text gives 10 mTorr C₂H₂ and the Methods 0.1 Torr.)
- **Air-exposed catalyst keeps.** Fe/Al₂O₃ (1.2/10 nm) e-beam deposited "without breaking vacuum" between the
  layers, then "exposed to air for over one year", still grew carpets up to 0.9 mm (Morgan 2007, MIT B.S. thesis,
  sections 3.1 and 5.3 and the conclusions, [hdl:1721.1/44816](https://hdl.handle.net/1721.1/44816),
  `verified-full-text`). A different,
  O₂-plasma-made oxide catalyst "could be stored for many months without degradation in performance" (Park et al.
  2025, Methods, [doi:10.1021/acsomega.5c03084](https://doi.org/10.1021/acsomega.5c03084), `verified-full-text`).
- **No controlled shelf-life or air-break-only study** of e-beam Fe on Al₂O₃ was found, by Edison or by hand.
  This matches the substrate study's Q3e finding for the Al₂O₃-to-Fe break.

### What does drive run-to-run scatter

| Source | Finding | Tag |
|---|---|---|
| Li et al. 2016, [doi:10.1021/acs.jpcc.6b02878](https://doi.org/10.1021/acs.jpcc.6b02878) | Catalyst sputtered, diced and sonicated in solvents (air-exposed throughout). With the decoupled recipe, which keeps the sample out of moisture transients, forest-height CV was 0.04 to 0.06 in all three moisture cases, and 0.05 for the reference recipe once moisture was steady (Table 2, PDF p. 8); against the reference recipe under a transient, "only 4.0% with the decoupled recipe, compared to 20%" (Fig. 5, PDF p. 7). Moisture enters through polymer tubing, gas supplies and adsorption during sample exchange. | `verified-full-text` (MIT DSpace) |
| Oliver et al. 2013, [doi:10.1021/nn400507y](https://doi.org/10.1021/nn400507y) | 280 samples: ambient humidity, barometric pressure and sample position contribute significantly; recommended practices cut height and density variation by more than 50 %. | `abstract-only` (ACS and Deep Blue copies behind a challenge page) |
| Lee, Abdulhafez and Bedewy 2019, [doi:10.1021/acs.iecr.9b01725](https://doi.org/10.1021/acs.iecr.9b01725) | 95 forests, 11 recipes, IR-heated quartz-tube reactor air-baked at 1000 °C before every run: pumping with a 200 °C bake before catalyst formation cut the height CV from about 0.6 to about 0.1 (Fig. 4, section 3.3); pumping without heat and the He to H₂ ratio made no significant difference; particle size did not explain the scatter, so the authors conjecture "variations in the chemical state of catalyst nanoparticles". | `verified-full-text` (NSF PAR accepted manuscript) |
| Tomaraei et al. 2021, [doi:10.1115/1.4050010](https://doi.org/10.1115/1.4050010) | Same reactor: a purifier on the He line plus a redesigned support wafer for loading coupons reduced height variability 17-fold. | `verified-full-text` (NSF PAR accepted manuscript; abstract and introduction) |
| Najaf Tomaraei et al. 2024, [doi:10.1115/1.4063965](https://doi.org/10.1115/1.4063965) | A longer interim between runs gave an order of magnitude more yield, through water outgassing from the reactor walls (Edison: 1 to 90 days; lifetime about 6 to over 60 min). | `abstract-only` |
| Shi et al. 2017, [doi:10.1039/c6nr09802a](https://doi.org/10.1039/c6nr09802a) | 0 to 800 ppm O₂ during the anneal of 1 nm Fe/10 nm Al₂O₃: particle density 2056 to 456 µm⁻², particle diameter 12 to 17 nm, CNT diameter 4.8 to 6.4 nm (Fig. 1). | `verified-full-text` (OSTI) |
| Dee et al. 2019, *Carbon*, [doi:10.1016/j.carbon.2019.06.083](https://doi.org/10.1016/j.carbon.2019.06.083) | Growers' observation that yield and consistency "increase with age of the tube"; a carbon preload of the tube extended growth from a stall near 1 mm to about 2.3 mm at 25 min and raised density about 4-fold at 3 min. The tube was air-oxidized at 875 °C before each run. | `verified-full-text` (OSTI) |
| Vincent 2014, MIT S.M. thesis, [hdl:1721.1/89984](https://hdl.handle.net/1721.1/89984) | Humidity "is the major known variable"; first-of-day growths are taller; the nominal 1 nm e-beam Fe "actually is between 1.0nm and 1.4nm" (sections 1.2.1 and 1.2.2). | `verified-full-text` |

### What this means for the instrument

1. Nothing found shows the air break is a main source of scatter. The measured large levers are water, O₂, the
   reactor's carbon and water history, gas transients and purity, and how and where the sample sits, with
   height scatter cut 5-fold to 17-fold by fixing them (Li 2016, Lee 2019, Tomaraei 2021); they act in either
   reactor type.
   In-place deposition removes the oxide and adventitious carbon on the loaded catalyst; it removes none of these.
2. In-place deposition adds a variable. Today one e-beam run coats a wafer that becomes many coupons; per-coupon
   deposition makes each coupon its own 1 nm run, so the evaporator's run-to-run thickness error (1.0 to 1.4 nm
   for a nominal 1 nm, Vincent 2014; the substrate study's crystal-monitor checks) becomes growth scatter unless it
   is measured.
3. Its real case is scientific, not repeatability: catalyst thickness and composition become closed-loop
   variables, and a clean metallic start (Carpena-Núñez 2019) is a condition a tube fed through air cannot offer.
   That fits Rob's central question better than a reproducibility argument would.
4. A cheap test answers it for BYU's recipe: split one deposition batch into arms held in vacuum or N₂, exposed to
   air for minutes, days and months, and run them in random order in one stabilized tube with the H₂ ramp
   (Edison q3 proposes the same; the substrate study proposed the Al₂O₃-to-Fe version).

**Bottom line (Q3).** Air oxidizes a 1 nm Fe film within minutes, but with a reducing step (BYU's H₂ ramp) oxidized
catalyst grows forests, and no study isolates an air-break penalty on forest height, density or scatter; the
measured levers are water, O₂ and reactor history (height CV 4 to 6 % with air-exposed catalyst once moisture
transients were kept from the sample, Li 2016).
In-place deposition is worth having as a new closed-loop variable (thickness, composition, a clean metallic
start), not as a repeatability fix, and it adds a per-coupon thickness error that has to be measured.

## Q4. An e-beam evaporator in, or joined to, the growth chamber

### Why the gun cannot share the near-atmospheric growth volume

| Source | What it says | Tag |
|---|---|---|
| Oxford Applied Research EGN4 mini e-beam evaporator manual ([PDF, Purdue copy](https://engineering.purdue.edu/CMUXE/Manuals/Oxford%20Evaporator/Oxford%20-%20EGN4%20(evaporator).pdf)) | "Operating pressure: Typically <1x10-7mbar"; the rod sits at 2 kV; an un-outgassed rod "may result in a gas discharge between rod and filament". | `verified-full-text` (manual) |
| Thermionics RCRF 3 kW rod-fed e-gun manual ([PDF, KTH copy](https://www.nanophys.kth.se/nanolab/sputnik/RCRF_3kWRodFedeGunManual.pdf)) | Run only below 5×10⁻⁴ Torr; "Filament life is greatly affected by the vacuum level and the types of gas present", normally 200 to 800 h; coating build-up flakes and needs periodic cleaning "to prevent shorting and/or contamination of the e-gun source". | `verified-full-text` (manual) |
| Telemark 241 multi-pocket e-beam source manual ([PDF, Utah copy](https://www.nanofab.utah.edu/wp-content/uploads/2022/11/E-beam-source-model241.pdf.pdf)) | Troubleshooting: arcing and blue fluorescence where the beam should be: "Pressure is too high". | `verified-full-text` (manual) |

Growth runs at about 10³ mbar, ten orders of magnitude above a mini e-beam's operating pressure, so the gun would
have to sit idle in the growth gas and the chamber be pumped from wet, hydrocarbon-laden atmosphere to below
10⁻⁷ mbar before every deposition. While idle, it would collect what the growth leaves on cold surfaces: carbon
on its high-voltage insulators (the shorting the Thermionics manual warns about), oxide and carbon on the Fe
source, and gas in a rod that then has to be outgassed again. Carpena-Núñez et al. 2019 saw this in a low-pressure
cell: after an O₂ clean, carbon by-products from "previous growths on the substrate holder and heating element"
re-deposited on the sample (Methods, PDF p. 27, `verified-full-text`). Hot tungsten in hydrocarbons carburizes
(Q2). No source describes an e-beam gun working inside a chamber that also runs near-atmospheric hydrocarbon CVD.

### Precedents for deposition and growth without an air break

| System | Layout | Growth pressure | Tag |
|---|---|---|---|
| IBM (Oida et al. 2011, [doi:10.1063/1.3552306](https://doi.org/10.1063/1.3552306)) | Four chambers (evaporation 5×10⁻⁹ Torr, XPS, CVD, load lock); "Samples can be translated from one chamber into the other without breaking vacuum." | 2 Torr ethanol, 700 °C | `verified-full-text` |
| BNL NSLS-II AP-XPS (Carpena-Núñez et al. 2019, [doi:10.1021/acsnano.9b01382](https://doi.org/10.1021/acsnano.9b01382)) | SPECS EBE-4 e-beam evaporator in the load lock, about 2×10⁻⁸ Torr during deposition, gate valve to the analysis and growth chamber | 40 mTorr H₂, then C₂H₂, 750 °C | `verified-full-text` |
| TASC Trieste (Bertoni et al. 2004, [doi:10.1016/j.carbon.2003.11.005](https://doi.org/10.1016/j.carbon.2003.11.005)) | Fe sublimed from heated filaments at 10⁻⁸ mbar base just before CVD, in-situ XPS | 10⁻² mbar C₂H₂ | `verified-full-text` |
| de los Arcos et al. 2009, [doi:10.1016/j.carbon.2009.03.049](https://doi.org/10.1016/j.carbon.2009.03.049) | Electron-bombardment Fe rod in the growth chamber; vacuum transfer to XPS | 0.7 Pa C₂H₂, 770 °C | `Edison` |
| Cambridge (Bayer et al. 2011, [doi:10.1021/jp102986f](https://doi.org/10.1021/jp102986f)) | Low-pressure CVD attached to XPS; the 1000 mbar hot-wall tube is a separate reactor | various | `Edison` |
| Hitosugi group (Shimizu et al. 2020, [doi:10.1063/5.0020370](https://doi.org/10.1063/5.0020370)) | Robot arm in a central hexagonal chamber serving six satellite chambers, load lock as the only manual step; sputtering at 0.50 Pa; "∼2 h per sample", about 12 a day. The paper doesn't state the transfer pressure. | no CVD | `verified-full-text` (CC BY) |
| Tokyo Electron patent US 8,728,917 B2 ([Google Patents](https://patents.google.com/patent/US8728917B2/en)) | Vacuum transfer chamber with gate valves to modules for O₂ plasma, H₂ plasma and CNT growth; the catalyst layer is deposited elsewhere | 0.5 to 5 Torr, 300 to 550 °C | `web-page` (patent text read through the fetch tool) |
| Li et al. 2016, [doi:10.1021/acs.jpcc.6b02878](https://doi.org/10.1021/acs.jpcc.6b02878) | Magnetically actuated transfer arm moves the coupon into and out of an atmospheric tube furnace (no deposition on the line) | 1 atm | `verified-full-text` |

Every vacuum-linked precedent that grows CNTs does so at 5 Torr or below (2 Torr or below where the catalyst is
deposited on the same line). Two deposit the Fe in situ with no separate evaporation chamber described, and both grow
at about 1 Pa or below (Bertoni 2004 at 10⁻² mbar; de los Arcos 2009 at 0.7 Pa, `Edison`); the others keep the
evaporator behind a gate valve.

**Moving coupons between tools without air.** A home-built suitcase with a battery-powered 67 L/s turbo pump and a
getter held 1.6×10⁻⁹ Torr (Maan et al. 2020, [doi:10.1063/1.5119166](https://doi.org/10.1063/1.5119166),
`verified-full-text`). Ferrovac lists its VSN40S(VRV) UHV suitcase at CHF 54,500, or CHF 59,000 with the longer rod
([vendor page](https://ferrovac.com/solutions/uhv-suitcase-package), read 2026-12-29 through the lab Pi
browser, `web-page`); a search snippet gives its smaller CF16 package "from 29,750 CHF" (`abstract-only`; the page
showed a bot check to the runner). Inert-gas transfer holders for XPS exist (Schneider et al. 2020,
[doi:10.1021/acs.chemmater.0c01895](https://doi.org/10.1021/acs.chemmater.0c01895), `Edison`), but no public price
for an inert carrier was found; the nearest are glovebox list prices of about 36,000 to 72,000 USD (Labconco, search
snippet, `abstract-only`).

**Bottom line (Q4).** The evidence rules out an e-beam gun inside the near-atmospheric growth volume: mini e-beam
evaporators are specified below about 10⁻⁷ mbar, e-guns arc when the pressure is too high, and growth carbon and
water would foul the source and its high-voltage insulation.
No-air-break precedents either keep the evaporator behind a gate valve with vacuum transfer (IBM 2011 and BNL 2019,
growing at 2 Torr or below; Shimizu 2020 without CVD) or deposit in situ and grow at about 1 Pa; an evaporator
joined through a load lock to the hot-wall tube is the buildable form of Rob's idea.

## Disagreements

- **Edison against the full text.**
  - Edison q1 reads Stanford's Black Magic clean as "twice yearly". The student report says "bi-annual", and the
    facility's own SOP says "annual or biannual" depending on use, so the interval lies between six months and two
    years.
  - Edison q1's table implies Boudaden et al. 2018 cleaned after every 25-wafer lot
    ([doi:10.3390/app8060846](https://doi.org/10.3390/app8060846), `verified-full-text`); the paper does not say
    how often.
  - Edison q2 found no maker guidance beyond the Kanthal advice that Bottin et al. 1997 pass on. HeatWave TB-212,
    the Shin-Etsu patents and the I Squared R table give general guidance (state the atmosphere, keep terminals
    cool, derate in hydrocarbons); Edison is right that none rates the 1 in. button for C₂H₄ and H₂.
  - Edison q3 says it could not retrieve Li et al. 2016; MIT DSpace holds an open author manuscript, read here.
  - Edison q4 calls Shimizu et al.'s hexagonal chamber a vacuum transfer chamber; the paper does not state its
    pressure.
- **Inside the sources.** Carpena-Núñez et al. 2019 give 10 mTorr C₂H₂ in the text and 0.1 Torr in the Methods. The
  Stanford report credits the Black Magic's 100-plus growths to the cold wall and says a hot-wall tube needs
  replacing after about 10 Cu growths; that is the authors' comparison, not a measurement.
- **Helms et al. 1999 against Dataquest 1989.** The batch-furnace makers blame single-wafer tools' lower MTBF on
  cluster automation, not on cold walls, and Claasen et al. 1998 modeled about equal availability for the two.
  Dataquest's epi-against-diffusion gap may be process (chlorine chemistry, higher temperatures) as much as wall
  temperature, and its PVD tools, which have no hot walls either, were almost as low (69 %).
- **For this repo's notes.** Mini e-beam evaporators run at about 2 kV on the rod (EGN4); the 4 to 10 kV in the
  [cold-wall note](../../../design/growth/options/cold-wall-experience/README.md) is the range of full-size e-guns.
  Paschen minima for Ar and He are under 160 V, not "a few hundred volts" (Q2).

## Gaps

- No uptime, availability or idle-time comparison of hot-wall and cold-wall CVD, and no per-tool idle data from
  NNCI sites or Moorfield or Aixtron users; SEMI E10 itself (a paid standard) was not read.
- No measured rate of carbon build-up on heater leads, insulators or thermocouples near 1 atm, no leakage or creepage
  data for carbon-coated alumina or BN at 700 to 800 °C, no Paschen data for CH₄, C₂H₄ or our mixtures, and no
  maker's rating for any heater in H₂ and hydrocarbons.
- No controlled study of an air break alone, or of shelf life, for e-beam Fe on Al₂O₃ (the substrate study found
  none for the Al₂O₃-to-Fe break either).
- No precedent of an evaporator sharing, or joined to, a near-atmospheric CVD chamber; no public price for
  inert-gas sample carriers.
- Read as abstracts only (closed access, or behind challenge pages): Oliver et al. 2013, Mattevi et al. 2008,
  Hofmann et al. 2009, Najaf Tomaraei et al. 2024, Smovzh et al. 2010 and Fugardi et al. 2005; Polsen's Michigan
  thesis could not be opened at all. Google Scholar showed a captcha and was not used.

## Files

- [`sources.md`](sources.md): every query (engine, date, count), how each source was read, and what was blocked.
- [`references.bib`](references.bib): every cited source that has a DOI, with its tag in the `note` field.
  Sources without a DOI (reports, theses, patents, manuals, SOPs, vendor pages) are listed in `sources.md`.
- [`edison/`](edison/): the four queries ([`queries.md`](edison/queries.md)), task ids, the script
  ([`edison_tasks.py`](edison/edison_tasks.py)) and each trajectory's answer, references, steps and response.
