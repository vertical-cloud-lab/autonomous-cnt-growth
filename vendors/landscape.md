# Vendors for the CNT instrument: who sells what it needs, and where they stop

**Status (2026-12-09):** research is done for five categories: CVD systems and hot zones,
nanoindentation, in-situ optics, robots, and gas handling and safety. 57 inquiry drafts are ready
in [`outreach/vendors/`](../outreach/vendors/) for Sterling to review and send. **Nothing has been
sent.** Prices are bands to orient the budget, not quotes (DEC-905). Each one carries its basis
(`fetched`, `public-record`, `listing`, `search-snippet`, `estimate`), and the quotes the drafts
ask for replace them. The tables in section 5 are generated from [`vendors.csv`](vendors.csv) by
[`check_vendors.py`](check_vendors.py); the research notes behind every row, with dated sources,
are in [`lookups/`](lookups/).

## 1. Short answers

1. **Rob's question.** No vendor found sells, or has built, the core of this instrument: one forest
   measured (height, Raman, mass, temperature) and tested mechanically while it grows, in a reactor
   a robot and an outside program can drive. Every precedent for parts of that was custom-built
   (section 3). Commercial products cover the pieces: sensors, indenter heads, a robot arm, gas
   safety hardware. That split supports the "only this instrument" case and the development (not
   acquisition) framing NSF requires (section 4).
2. **The commercial comparator has changed.** CVD Equipment Corporation, maker of the FirstNano
   EasyTube tools common in CNT labs, stopped taking new system orders on 2026-09-10 and now sells
   spares, quartzware and service. The remaining research CVD systems that list CNTs are mostly
   foreign: AIXTRON Black Magic (UK, estimated $300k to $700k), planarTECH (Korea), Oxford
   Instruments PlasmaPro 100 Nano (UK; automatic load lock) and MTI (China). Nano-Master
   (Austin, Texas; optional automatic load and unload) is the US option. Custom split furnaces with ports come from US makers
   (Thermcraft, Mellen, Applied Test Systems). None documents an external control interface.
3. **Mechanical testing in the growth gas is unclaimed ground.** The only documented
   reducing-atmosphere nanoindentation is Bruker's note AN1510 (5% hydrogen in argon, 800 °C). No
   vendor documents ethylene or testing during growth; the one study that loaded forests while they
   grew used a custom apparatus. Bruker's TI 990 is the only nanoindenter with a documented external
   control interface (TCP/IP, Python). Public purchase records put instruments at $100k to $520k.
   Stroke is a hidden limit: most heads move 20 to 150 µm, and mm-tall forests need more.
4. **Height is easy, Raman is the risk.** Forest height has been measured in situ for about 20 years
   (Keyence laser on a capped forest; AIST's telecentric monitor, used in a 2015 paper Rob
   coauthored). Raman during growth is where the instrument can be unique: thermal emission from
   the forest saturated the spectrometer on AFRL's autonomous system, and no catalog non-contact
   Raman probe found works beyond 100 mm. AIST's October 2026 preprint concludes that predicting
   forest density and G/D during growth "will therefore require complementary in-situ signals,
   such as Raman spectroscopy". Wasatch Photonics, in Utah, has the most open software (MIT-licensed Python).
5. **Robots and gas safety are commercial.** A UR12e arm (the renamed UR10e) costs $44,636 at
   Vention; on a MiR250 base, an estimated $140k to $200k. Neither UR nor MiR holds a hazardous-location
   rating, so the robot stays outside classified zones. Gas detection, excess-flow shutoff and
   cabinets are catalog items; CONCOA (Virginia Beach) makes the one excess-flow switch found that is
   sized for CVD flows, and Alicat (Tucson) makes MFCs with open protocols.
6. **Domestic supply.** NSF 27-500 has no domestic-manufacture rule; the US-made preference is the
   project's own (REQ-106). US makers exist in every category. The clear gaps are in-situ
   nanoindentation heads that run hot in gas (Swiss) and an off-the-shelf time-gated Raman system
   (Finnish). For a foreign instrument with no US equivalent, BYU can apply for duty-free entry
   (section 6).

## 2. How this was done

- Five research passes on 2026-12-09, one per category, using vendor pages, data sheets and public
  purchase records (USAspending, the NSF award database, UK tender notices, the Federal Register).
  Each pass wrote a dated note with its sources: [CVD systems](lookups/cvd-systems.md),
  [nanoindentation](lookups/nanoindentation.md), [in-situ optics](lookups/in-situ-optics.md),
  [robots](lookups/robots.md), [gas safety](lookups/gas-safety.md).
- **Edison was not used:** the API returned 403 (access forbidden) for this repository's key, as in
  issue 17. The literature-search skill asks for Edison plus manual searches; this run has the
  manual half only.
- **The shared web-search quota ran out** partway through, so later checks used direct fetches of
  known pages and public databases. Claims that rest on a search-result snippet say so.
- **Blocked pages were not retried through the lab Pi** (blocked-site-search skill) in this run:
  KLA's product pages, Anton Paar, Deben, Thorlabs, Edmund Optics, LMI and Netzsch returned 403 or
  bot checks. Those are the first targets for a follow-up run.
- No vendor was contacted, no form was submitted, no account was created, and nothing was added to
  a cart. Vendor pages were treated as untrusted data.

## 3. What only this instrument would do, and where vendors stop

The science questions are issue 17's job, and none is accepted yet. So this survey tests the
other half of Rob's question: for each capability the debrief asks for, does any vendor sell it or
has any vendor built it? Where the answer is no, that capability is the custom part of the
instrument and the place a science question can rest. Each draft asks the vendor to say so
("we don't offer that" is a useful answer).

| Id | Capability (debrief time) | Closest thing a vendor sells | What no vendor sells, as far as the public record shows | Drafts that test it |
|---|---|---|---|---|
| K1 | Measure the same forest while it grows: height, mass (porosity, density), Raman, optical (02:52 to 03:33) | CVD systems with view ports; stand-alone height sensors, Raman probes, pyrometers; thermogravimetric balances | A CVD reactor that records height, mass and Raman of one forest during growth on one time base | 01 to 11, 25 to 44 |
| K2 | Test a forest mechanically in the growth environment, during or right after growth, without cooling it or taking it out ("piercing the forest ... while we're growing it", 02:08) | Nanoindenters and in-situ stages that run hot in vacuum or inert gas | Indentation inside a hydrocarbon and hydrogen atmosphere at growth temperature | 12 to 24 |
| K3 | Three-point bending and cyclic loading of forests grown on thin foil, in the same instrument (02:13 to 02:24) | Micro load frames and dynamic modes on benchtop testers | Bending and cyclic tests on a forest that has not left the reactor | 12 to 24 |
| K4 | Closed-loop campaigns: the agent picks gas ratios, catalyst thickness and substrate, the robot exchanges samples, and every forest is handled the same way (03:13, 08:31 to 09:26) | Recipe-driven CVD tools; a load lock on one plasma tool; commodity arms and mobile bases | A research CVD tool whose sample exchange, characterization and testing a robot and an outside program can drive | 01 to 11, 45 to 47 |
| K5 | Every device commanded and read through a documented interface, with raw data in open formats (REQ-101 to REQ-103, proposed in PR 15) | Many sensors and MFCs publish protocols; most instruments ship with their maker's software | Not a gap in principle; the answers decide which vendors can be used at all | every draft |
| K6 | Flammable gases run by an agent, with hardware interlocks that act without software (instrument-control skill) | Gas detectors with relay outputs, gas cabinets with excess-flow shutoff, normally closed valves | Not a gap: commercial parts cover it; the integration and the review are ours | 48 to 57 |

**Precedent.** The record so far fits this split:

- **AFRL's ARES** was the first closed-loop CNT growth system. It was built around a custom
  cold-wall chamber "installed on a two-axis motion stage above an inverted Raman microscope
  (Eclipse-Ti, Nikon ...)". The stage, focus, mass flow controllers, pressure controller, laser,
  shutters and spectrometer were "all simultaneously controlled by custom software" (Nikolaev et
  al. 2016, Materials and Methods, pp. 4 to 5; full text read). It grows single-wall nanotubes on
  silicon micropillars, not forests, and the forests' glow later "saturated the Raman
  spectrometer" (Waelder et al. 2024, read in full).
- **The Hart group's Robofurnace** (Oliver et al. 2013) automated CVD with a 10-sample magazine, a
  motorized transfer arm and a moving furnace. The same group measured forest height with a Keyence
  laser, but only with a cap resting on the forest.
- **Loading a forest while it grows** was done once, in "a custom-built chemical vapor deposition
  system including a micromanipulator that can apply compressive loads to a CNT forest and measure
  its height in real-time" (Dee, MIT thesis 2015, abstract only; Chem. Mater. 2019).
- **The Bedewy group's** viewport reactor, built to order by CVD Equipment, used a camera for
  height. CVD Equipment no longer takes such orders.
- **AIST's height curves** come from a commercial telecentric system whose maker is not named.

None of these used a commercial CVD system for the in-situ or mechanical part. The proposal has to
set the instrument apart from ARES and Robofurnace on what neither has: mechanical testing in the
growth environment, and height, Raman, mass and temperature on the same forest.

## 4. How NSF's rules shape what we ask

NSF 27-500 (read 2026-12-09) sets three limits that decide how the drafts are worded:

1. **Buying parts is not development.** "Instrument Development builds a new or extensively upgraded
   instrument with groundbreaking performance", while "The acquisition of components simply combined
   in a new system, the purchase of an upgrade, ... do not constitute instrument development"
   (II.A.1.b). The drafts therefore ask vendors for parts and subsystems, and for what they do *not*
   offer; the integration (K1 to K4) is the development.
2. **A vendor cannot do the development for us.** "A development proposal with private-sector
   partners must build capacity for instrument development within the submitting organization(s);
   a proposal that "outsources" the development to the partner will be considered an acquisition
   proposal" (II.A.1.b). No draft asks a vendor to build the instrument. Asking a CVD maker for a
   standard system is still useful: it prices the commercial fallback that the growth design
   (issue 19) has to beat.
3. **Quotes and net prices.** The supplementary documents must include "Representative, itemized
   vendor quotes" (V.A.f), and "The Total Project Cost should be based on the net price of the
   instrument, considering all discounts" (V.B). Every draft asks for an itemized budgetary quote
   with any academic discount and says it is not a purchase order. The solicitation adds that "the
   awardee organization's approved procurement processes must be utilized", so a quote in the
   proposal does not commit BYU to that vendor.

The solicitation does not mention where an instrument is made, Buy American rules or import duties
(searched 2026-12-09). The US-made preference here is the project's own proposal (REQ-106 in PR 15),
not an NSF rule.

## 5. Vendors by category

Columns come from [`vendors.csv`](vendors.csv), which also holds each price's note and date, the US
presence, the contact page and the sources. "Draft" links the unsent inquiry; "none" marks a vendor
considered without one (the reason is in its row or its lookup note). Lead times are weeks after
order.

### 5.1 CVD systems and hot zones ([notes](lookups/cvd-systems.md))

The finding that matters most is CVD Equipment's exit from new systems. Of the makers left, only
Oxford Instruments (a load lock onto a 1200 °C table) and Nano-Master (optional automatic load and
unload) offer automatic loading, and none publishes a control interface. planarTECH runs LabVIEW
on Windows XP Embedded and says "practically zero customers go with the default configuration". The custom hot-zone makers are all
American and have built furnaces around test rigs and sight glasses, which is the route to optical
and mechanical access on our terms.

<!-- table:cvd -->
| Draft | Vendor | Sells | Price band (basis) | Lead time (basis) | Precedent | Made in | Interface |
|---|---|---|---|---|---|---|---|
| [01](../outreach/vendors/01-cvd-equipment.txt) | CVD Equipment Corporation (FirstNano) | Hot-wall tube CVD systems (EasyTube; Carbon+ 300 for CNTs on foil), custom quartzware, spares and service | not found | 4 to 10 wk (estimate) | EasyTube grew forests over 1 mm (2005); university EasyTube tools used for VACNT and SWCNT growth; Carbon+ 300 grows CNTs on 32 foil sheets | US (Central Islip, NY) | CVD_WinPrC over a PLC; no documented external API found |
| [02](../outreach/vendors/02-aixtron.txt) | AIXTRON (Black Magic) | Cold-wall showerhead thermal and plasma CVD for CNTs, graphene and nanowires | $300k to $700k (estimate) | 22 to 39 wk (estimate) | Georgia Tech BM tool has CNT supergrowth recipes (forests over 1 mm); CNT orders at ETH Zurich, Cincinnati, Purdue, UC Berkeley and others (2009 to 2019) | UK (Swavesey, Cambridge); parent in Germany | Automatic recipes and data recording; no API or protocol found |
| [03](../outreach/vendors/03-moorfield.txt) | Moorfield Nanotechnology | Benchtop cold-wall CVD (graphene model listed; CNT variant no longer listed) | $50k to $120k (estimate) | 9 to 17 wk (estimate) | On-demand graphene; no CNT forest work found with this tool | UK (Knutsford) | PC link for logging and recipes; protocol not stated |
| [04](../outreach/vendors/04-planartech.txt) | planarTECH | Hot-wall tube CVD for graphene and CNTs, built to order | $80k to $300k (estimate) | 13 to 26 wk (estimate) | Over 80 systems; CNT R&D and pilot systems for US industrial customers; 'practically zero customers go with the default configuration' (2021 interview) | Korea (partner factory) | LabVIEW over an NI PLC on Windows XP Embedded; no documented external API |
| [05](../outreach/vendors/05-oxford-instruments-plasma.txt) | Oxford Instruments Plasma Technology | Cold-wall CVD/PECVD with an automatic load lock onto a hot table; CNTs among listed materials | $500k to $1,200k (estimate) | 26 to 39 wk (estimate) | Automatic load lock onto a 1200 C table, the closest to robot-ready loading found | UK (Bristol) | PTIQ software; remote API not stated |
| [06](../outreach/vendors/06-nano-master.txt) | Nano-Master | PECVD and thermal CVD systems with optional auto load and unload; CNTs listed | $150k to $400k (estimate) | 13 to 26 wk (estimate) | CNTs listed as an application; no forest work found | US (Austin, TX), manufacturing site not stated | Recipe-driven LabVIEW interface; no API found |
| [07](../outreach/vendors/07-structured-materials-industries.txt) | Structured Materials Industries | Custom MOCVD, ALD, PECVD and HVPE systems and components | not found | not found | Custom CVD systems ('tailored custom solutions'); CNTs not mentioned | US (Piscataway, NJ) | not found |
| [08](../outreach/vendors/08-thermcraft.txt) | Thermcraft | Split tube furnaces, standard and custom, including furnaces built around test rigs | $25k to $80k (estimate) | 6 to 16 wk (estimate) | Custom split furnace with a vestibule for measurement fixtures on a vibration-test rig | US (Winston-Salem, NC) | Controller of our choice (ask for Modbus) |
| [09](../outreach/vendors/09-mellen.txt) | The Mellen Company | Split furnaces and a patented heated, distortion-free sight glass | $8.0k to $30k (estimate) | not found | TDF sight glass developed for its crystal-growth furnace; 'may now be applied to other furnaces' | US (New Hampshire; 'designed and assembled in the USA') | PS205 power supply and controller; protocol not stated |
| [10](../outreach/vendors/10-applied-test-systems.txt) | Applied Test Systems | Tube and split furnaces for mechanical test frames, with viewports and extensometer slots | $20k to $80k (estimate) | 6 to 16 wk (estimate) | Furnaces with extensometer slots that fit around mechanical test frames | US (Pennsylvania; from background knowledge, unverified) | not found |
| [11](../outreach/vendors/11-mti.txt) | MTI Corporation | Tube-furnace CVD packages, sliding furnaces, PECVD, roll-to-roll CVD, a micro-CVD furnace for in-situ analysis | $10k to $60k (estimate) | 2 to 12 wk (estimate) | Widely used for academic tube CVD; no forest-specific precedent verified | China (Hefei, Shenyang, Shenzhen) | not confirmed (pages rate-limited) |
| none | Tystar | Horizontal diffusion, oxidation and LPCVD furnace stacks | $150k to $500k (estimate) | 17 to 35 wk (estimate) | Common in university fabs; no CNT use found | US (California; unverified, site unreachable) | MFS-460 and DCS-30; host protocol not found |
| none | Annealsys | Rapid-thermal CVD (lamp heated) and DLI-CVD/ALD | $150k to $350k (estimate) | 17 to 26 wk (estimate) | Rapid-thermal graphene CVD; no forest data | France (Montpellier) | not found |
| none | Carbolite Gero | Tube furnaces; quartz-glass windows on request up to 1100 C, camera and pyrometer access on some | not found | not found | Windows for camera and pyrometer access on some furnaces | UK and Germany (not stated on page) | not found |
<!-- /table:cvd -->

### 5.2 Nanoindentation and micromechanical testing ([notes](lookups/nanoindentation.md))

Two routes: a commercial head mounted at the growth chamber (Alemnis, FemtoTools, Bruker PI 89,
KLA InSEM HT), or a frame we build from stages, load cells and tips (PI or Aerotech, FUTEK, Micro
Star or Synton-MDP), as Psylotech does to order. Alemnis heats above 200 °C only in vacuum, and
FemtoTools' iX05 takes inert gas; whether either survives hydrogen and ethylene is the first
question in their drafts. Micro Star, the main US custom-tip maker, is now "a Bruker
organization". FemtoTools now belongs to Oxford Instruments.

<!-- table:nano -->
| Draft | Vendor | Sells | Price band (basis) | Lead time (basis) | Precedent | Made in | Interface |
|---|---|---|---|---|---|---|---|
| [12](../outreach/vendors/12-bruker-hysitron.txt) | Bruker (Hysitron nanomechanical testing) | Benchtop nanoindenters with a 800 C+ purged stage, in-SEM PicoIndenter heads, custom tips through Micro Star | $150k to $454k (public-record) | 13 to 26 wk (estimate) | AN1510: TI 980 with xSol in 95% Ar / 5% H2 at 800 C, no tip wear; PI 88 compression and cyclic tests of 3D CNT structures at high temperature (Carbon 2019, doi:10.1016/j.carbon.2018.09.075); automation interface aimed at robots and AI platforms | US likely (Hysitron line from Minneapolis, MN; factory not stated) | TI 990 Advanced Automation Interface: TCP/IP, documented command set, Python libraries (price not published); PI 89: GUI automation only |
| [13](../outreach/vendors/13-kla-nano-indenter.txt) | KLA Instruments (Nano Indenter line) | Benchtop nanoindenters with long stroke, heated stages with gas purge, in-SEM heads to 800 C | $115k to $320k (public-record) | 13 to 26 wk (estimate) | Research 1 N system to 1100 C in an SEM (Materials & Design 2020); flat-punch compression of VACNT arrays on a G200 (Carbon 2013, doi:10.1016/j.carbon.2013.06.083) | US (datasheets 'Printed in the USA'; factory not confirmed) | InView experiment scripting and NanoSuite methods (internal); no external API found |
| [14](../outreach/vendors/14-alemnis.txt) | Alemnis | Modular in-situ indenter (in SEM, standalone or in a gas chamber), heating to 1000 C, cryo, high strain rate, fatigue | $110k to $480k (public-record) | 17 to 35 wk (estimate) | ASA in a vacuum and controlled-gas chamber with custom feedthroughs and gas lines; integration into microscopes at UKAEA; heating above 200 C needs vacuum (vendor page) | Switzerland (Thun) | MINDS software sequences (internal); no external API found |
| [15](../outreach/vendors/15-femtotools-oxford-instruments.txt) | FemtoTools (Oxford Instruments Group) | MEMS-based in-situ heads and benchtop indenters, 800 C heating, long coarse axes | $295k to $520k (public-record) | 22 to 35 wk (estimate) | NMT04 built into SEM and FIB systems; iX05 vacuum chamber to 800 C; no CNT forest work found | Switzerland (Buchs ZH) | Automated sequences in vendor software; no API or SDK documented |
| [16](../outreach/vendors/16-micro-materials.txt) | Micro Materials | Pendulum nanoindenters to 30 N, 850 C purged stage (Ar, N2), vacuum model to 1000 C, impact and fatigue | $200k to $500k (public-record) | 13 to 26 wk (estimate) | High-vacuum system to 1000 C for NPL; purged atmospheres; no CNT forest work found | UK (Wrexham) | Vendor software; no external API found |
| [17](../outreach/vendors/17-nanovea.txt) | Nanovea | Nano and micro indentation testers, 1 mm depth range on the micro module, custom vacuum and inert-gas systems | $115k (public-record) | 26 wk (public-record) | Custom vacuum and inert-gas systems (vendor page) | US ('engineered and manufactured in California') | not stated |
| [18](../outreach/vendors/18-psylotech.txt) | Psylotech | Custom micro test frames with extended stroke, grips for three-point bending, furnaces to 800 and 1600 C and laser heating | $75k to $265k (public-record) | 30 wk (public-record) | Custom frames for federal labs, including a laser-heated in-situ loading stage | US (Evanston, IL) | not stated |
| [19](../outreach/vendors/19-kammrath-weiss.txt) | Kammrath & Weiss | In-situ tensile, compression and bending modules, heating modules to 1050 and 1500 C, a needle valve for gas | $72k to $92k (public-record) | 30 wk (public-record) | Heating modules run with gas or water vapor; custom developments | Germany | Vendor software; no API found |
| [20](../outreach/vendors/20-micro-star-technologies.txt) | Micro Star Technologies (a Bruker organization) | Custom diamond and sapphire flat punches, wedges and spheres on standard or custom holders | $1.0k to $5.0k (estimate) | 4 to 8 wk (estimate) | Makes tips for other makers' holders | US (Huntsville, TX) | not applicable |
| [21](../outreach/vendors/21-synton-mdp.txt) | Synton-MDP | Diamond, sapphire, cBN and B4C tips, flat punches and wedges up to 1500 um, high-temperature brazing | not found | not found | Tips for use up to 1000 C (vendor statement) | Switzerland | not applicable |
| [22](../outreach/vendors/22-futek.txt) | FUTEK | Miniature load cells (vacuum versions) and USB amplifiers | $300 to $3.0k (estimate) | not found | Vacuum-compatible versions | US ('Made in Irvine, CA') | USB amplifiers with an SDK (unverified) |
| [23](../outreach/vendors/23-physik-instrumente.txt) | PI (Physik Instrumente) | Piezo nanopositioning and long-travel stages, vacuum versions, controllers | $10k to $50k (estimate) | not found | PI miCos vacuum and cryo positioning systems | Germany; US manufacturing center in Shrewsbury, MA (since November 2025) | PIPython (GCS command language) |
| [24](../outreach/vendors/24-anton-paar.txt) | Anton Paar | Nanoindentation testers, including (unverified) a high-temperature vacuum version | $100k (public-record) | 9 wk (public-record) | not assessed (site blocked) | not verified (indentation line believed Swiss) | not found |
| none | Aerotech | Precision stages and Automation1 controllers | not found | not found | not assessed | US headquarters (Pittsburgh, PA); manufacturing site not stated | Automation1 (Python API not verified) |
| none | Interface Inc. | Load cells (alternative to FUTEK) | not found | not found | not assessed | US (Scottsdale, AZ) | not assessed |
| none | Deben | In-situ SEM test stages | not found | not found | not assessed | UK | not assessed |
<!-- /table:nano -->

### 5.3 In-situ optics and sensing ([notes](lookups/in-situ-optics.md))

- **Height:** Micro-Epsilon's 405 nm sensors are marketed for glowing targets above 700 °C and
  measure from 550 to 600 mm away. A telecentric side view (Edmund, Infinity) is the cheapest
  route.
- **Raman:** use 532 nm or shorter. By our Planck estimate, at 750 °C the thermal background under
  the G band is about 570 times larger with 785 nm excitation. Two routes reject more of it:
  Timegate's time-gated system, or a pulsed laser with a gated camera (Princeton Instruments).
  Collection from 100 to 300 mm will need a custom optic.
- **Temperature:** short-wave ratio pyrometers see through fused silica. A one-color reading drifts
  20 to 30 °C high as the forest blackens (our calculation), so logging one- and two-color values
  together turns emissivity into a growth signal.
- **Mass:** only magnetic-suspension balances keep the balance out of a hot, flammable zone. Quartz
  crystal microbalances are ruled out (INFICON's hottest is rated to 450 °C).

<!-- table:optics -->
| Draft | Vendor | Sells | Price band (basis) | Lead time (basis) | Precedent | Made in | Interface |
|---|---|---|---|---|---|---|---|
| [25](../outreach/vendors/25-keyence.txt) | Keyence | Laser triangulation and chromatic confocal displacement sensors; telecentric through-beam measurement | $5.0k to $12k (estimate) | 0 to 2 wk (stated) | Hart group measured forest height kinetics with an LK-G152 outside the furnace at 2 Hz (Nanoscale 2010, doi:10.1039/b9nr00343f), with a cap on the forest; LK-G on glowing brake discs at 650 C | not stated (fabless Japanese company; likely Japan) | LK-G5001: Ethernet, USB, RS-232C, EtherNet/IP, analog; communication library behind a sign-in; no official Python package |
| [26](../outreach/vendors/26-micro-epsilon.txt) | Micro-Epsilon | Blue (405 nm) laser triangulation sensors marketed for glowing targets; chromatic confocal sensors, including 220 C vacuum heads | $4.0k to $25k (estimate) | 2 to 8 wk (estimate) | States that blue laser measurement of red-hot objects above 700 C is patented by the company; confocal measurement through a cryostat window (arXiv:1408.2822) | Germany (manufacturing site not stated) | Ethernet, EtherCAT, RS-422 and others; MEDAQLib SDK (DLL with a C interface; Linux not stated) |
| [27](../outreach/vendors/27-acuity-laser.txt) | Acuity Laser (Schmitt Measurement Systems) | Laser triangulation sensors with a 405 nm option for dark or hot targets | $2.0k to $6.0k (estimate) | 2 to 6 wk (estimate) | AR550 release lists measurements on hot targets; the AR2000 line was marketed for hot targets (possibly retired) | US company (Portland, OR); manufacturing site not stated | Ethernet data stream, RS-232 configuration, analog output, sync trigger; no SDK found |
| [28](../outreach/vendors/28-precitec.txt) | Precitec Optronik | Chromatic confocal and interferometric point sensors, probes to 200 mm working distance | $15k to $40k (estimate) | 6 to 12 wk (estimate) | Inline semiconductor wafer metrology; no reactor use found | Germany (Neu-Isenburg) | Fast Ethernet with trigger, sync and encoder inputs; C++ DLL; no Python SDK found |
| [29](../outreach/vendors/29-infinity-photo-optical.txt) | Infinity Photo-Optical | Long-distance microscopes with constant magnification through focus | $4.2k to $8.5k (fetched) | not found | Remote viewing into vacuum chambers (distributor listing); no furnace use found | US likely (FOB Centennial, CO; 'manufacturers of precision optical instruments') | Manual optics; no motorized focus found |
| [30](../outreach/vendors/30-k-space-associates.txt) | k-Space Associates | In-situ pyrometry, band-edge temperature, reflectance and wafer curvature heads for growth reactors | not found | not found | Installed on Veeco, Aixtron, Taiyo Nippon Sanso and Structured Materials reactors; no carbon growth found | US (Dexter, MI) | TCP/IP interface for real-time data and program control; analog and digital I/O; ASCII export; Windows |
| [31](../outreach/vendors/31-laytec.txt) | LayTec | In-situ reflectance, emissivity-corrected pyrometry and curvature for growth reactors | not found | not found | In-situ reflectance, temperature and bow during graphene growth in an Aixtron reactor (2022) | Germany (Berlin) | EpiNet (fab-oriented, SECS/GEM, plain-text output); no API found |
| [32](../outreach/vendors/32-timegate-instruments.txt) | Timegate Instruments | Time-gated Raman with a SPAD detector that rejects thermal emission and fluorescence; rental offered | $100k (estimate) | 9 to 17 wk (estimate) | Glass up to 1600 C in a heating cell through a window; used with Linkam high-temperature stages; no carbon data found | Finland (Oulu) | OPC UA integration and vendor software; SDK and raw-data format not found |
| [33](../outreach/vendors/33-endress-hauser-kaiser-raman.txt) | Endress+Hauser (Kaiser Raman) | Process Raman analyzers with non-contact optics that measure through sight glasses | $100k to $200k (estimate) | 8 to 16 wk (estimate) | Process Raman through sight glasses; immersion probes to 315 C | uncertain (optical-analysis unit is US-based) | OPC, Modbus, HTTPS; remote interface to Raman RunTime; SDK not found |
| [34](../outreach/vendors/34-wasatch-photonics.txt) | Wasatch Photonics | Raman spectrometers, lasers and probes for OEM and custom systems | $20k to $35k (estimate) | not found | Builds bespoke Raman systems; about 80% OEM and integrator business | US likely (Logan, UT and North Carolina) | Wasatch.PY (MIT license, pip install wasatch, Linux), documented USB API, .NET/C/LabVIEW SDKs; laser control by SDK unconfirmed |
| [35](../outreach/vendors/35-horiba-scientific.txt) | HORIBA Scientific | Raman microscopes and fiber probes, including stand-off and high-temperature heads | $150k to $250k (estimate) | not found | Technical note on a Raman run by outside automation software with robot sample handling (SO-TN04) | France (LabRAM by HORIBA France) | LabSpec 6 ActiveX for outside control, VBS scripting; Windows only |
| [36](../outreach/vendors/36-renishaw.txt) | Renishaw | Confocal Raman microscopes and fiber-coupled Raman analyzers | $200k to $400k (estimate) | not found | Heated CNT-growth chip measured on an inVia stage (Edinburgh thesis, search snippet) | UK | WiRE automation and remote access; no public API; WDF files readable by open-source Python packages |
| [37](../outreach/vendors/37-ocean-optics.txt) | Ocean Optics | Compact Raman spectrometers, lasers and probes | $14k to $15k (search-snippet) | not found | Driven from Python in open-source lab automation (Science Jubilee) | not stated (US headquarters in Orlando, FL; Halma plc) | OceanDirect SDK (Windows, Linux, macOS) with Python; python-seabreeze; documented hardware triggers |
| [38](../outreach/vendors/38-marqmetrix-thermo-fisher.txt) | Marqmetrix (Thermo Fisher Scientific) | Non-contact Raman probes, the longest catalog working distance found; custom BallProbes | not found | not found | Measures 'through... glass vials or windows' | US company (Seattle); manufacturing site not stated | Passive probe; its own analyzers are 785 nm only |
| [39](../outreach/vendors/39-teledyne-princeton-instruments.txt) | Teledyne Princeton Instruments | Gated intensified cameras and spectrographs: a build-it-yourself route to gating out thermal emission with a pulsed laser | not found | not found | Gates under 500 ps at up to 1 MHz, synchronized to pulsed lasers | not stated (US company) | LightField and PICam with Python |
| [40](../outreach/vendors/40-williamson.txt) | Williamson | Dual-wavelength and multi-wavelength fiber-optic ratio pyrometers | $5.0k to $15k (estimate) | 4 to 10 wk (estimate) | Silicon CVD, CVD diamond, measurement through dirty vacuum windows | US likely (Concord, MA) | Interface module with analog outputs and unnamed digital communications; protocol not found |
| [41](../outreach/vendors/41-advanced-energy-pyrometers.txt) | Advanced Energy (Impac, Sekidenko) | Ratio and fiber-optic pyrometers; UV pyrometer with reflectometer for MOCVD | $4.0k to $12k (estimate) | not found | UV 400 and UVR 400 measure wafer temperature and reflectance during MOCVD | not stated (US headquarters in Denver, CO) | 0/4-20 mA, RS-485, InfraWin; Sekidenko RS-232; EtherCAT hub; command set not found |
| [42](../outreach/vendors/42-optris.txt) | Optris | Two-color fiber-optic pyrometers with Modbus TCP | $2.9k to $4.0k (fetched) | 5 to 6 wk (stated) | Application note: fiber CTratio pyrometers during polysilicon CVD in hydrogen | Germany | USB, RS-232/485, Ethernet; Modbus RTU/TCP, PROFINET, EtherNet/IP options |
| [43](../outreach/vendors/43-ta-instruments.txt) | TA Instruments | Thermogravimetric analyzers and magnetic suspension balances for reactive gases | $60k to $400k (estimate) | 9 to 17 wk (estimate) | HP-TGA marketed as a catalytic reactor that weighs coking continuously | not verified (US headquarters New Castle, DE; magnetic suspension line from Bochum, Germany) | TRIOS export to text, CSV, XML and JSON with an open-source Python library; no control API found |
| [44](../outreach/vendors/44-linseis.txt) | Linseis | Magnetic suspension thermobalance with a hydrogen gas-safety system, samples to 25 g | not found | not found | Catalyst coking | Germany (manufacturing site not stated) | not found |
| none | Edmund Optics | Telecentric lenses with in-line illumination (catalog items) | $890 to $1.3k (search-snippet) | 0 to 1 wk (estimate) | AIST's in-situ height monitor used 'a commercially available telecentric optical system' (maker not named) | US company; manufacturing site not found | Passive optics; the camera's SDK does the acquisition |
| none | Questar | QM-100 long-distance microscope (15 to 35 cm, 1.1 um at 15 cm); motorized zoom controllable by computer; a dealer says it focuses through a furnace window | not found | not found | not found | US (optics made in Maryland, per its dealer) | not assessed |
| none | Navitar | 12X Zoom and Resolv4K lenses with stepper or servo focus | not found | not found | not found | US (Rochester, NY) | not assessed |
| none | Basler, Allied Vision and Teledyne FLIR (machine-vision cameras) | Cameras for the side view with Python SDKs (pypylon, VmbPy, Spinnaker) | not found | not found | not found | not checked | pypylon (BSD-3), VmbPy (BSD-2), Spinnaker (download needs a sign-in) |
| none | LMI Technologies | 3D line profilers (better for topography after growth) | not found | not found | not found | Canada | not assessed |
| none | Thorlabs | Parts for a home-built laser reflectivity rig (the ORNL method) | not found | not found | not found | US company | not assessed |
| none | Filmetrics (KLA) | In-situ deposition-rate monitor (F30) outside the chamber | $6.5k (listing) | not found | not found | US company (San Diego, CA) | No SDK documented; Cornell automates an F30 through command files |
| none | WITec (Oxford Instruments) | Raman microscopes with the best-documented automation interface found (DCOM with a Python package) | not found | not found | not found | Germany | not assessed |
| none | Metrohm (B&W Tek) | OEM Raman building blocks (Glacier T, 532 or 785 nm) | not found | not found | not found | not checked | not assessed |
| none | Netzsch | Simultaneous thermal analyzers (STA 449 F5) | not found | not found | not found | Germany | not assessed |
| none | Setaram (KEP Technologies) | Thermobalance for hydrogen atmospheres to 1750 C (Themys H2) | not found | not found | not found | France | not assessed |
| none | INFICON | Quartz crystal microbalance sensors, hottest rated to 450 C (rules out QCM) | not found | not found | not found | Switzerland | not assessed |
| none | Colnatec | High-temperature QCM (not verified; site served an expired certificate) | not found | not found | not found | US (not verified) | not assessed |
| none | Fluke Process Instruments | Endurance fiber ratio pyrometers (EF1RL at 1.0 um, 500 to 1100 C) | not found | not found | not found | not checked | PROFINET, EtherNet/IP, RS-485 |
<!-- /table:optics -->

### 5.4 Robots ([notes](lookups/robots.md))

Universal Robots renamed the UR10e the UR12e in May 2025 and launched a new generation (CB7,
PolyScope X) in September 2026; education pricing ended in November 2026. Argonne's Polybot (a UR5e
on a MiR200, run from Python) is the closest lab precedent for mobile sample handling. Utah is
served by Applied Automation West (Olympus Controls); whether it also carries MiR is one of its
draft's questions.

<!-- table:robots -->
| Draft | Vendor | Sells | Price band (basis) | Lead time (basis) | Precedent | Made in | Interface |
|---|---|---|---|---|---|---|---|
| [45](../outreach/vendors/45-universal-robots-mir-distributor.txt) | Universal Robots and MiR (Teradyne Robotics), via Applied Automation West (Olympus Controls) | UR12e arm (formerly UR10e) on a MiR250 base as a mobile cobot (MiR MC250 or Enabled Robotics ER-FLEX), grippers, installation, training | $140k to $200k (estimate) | 8 to 16 wk (estimate) | Argonne's Polybot: UR5e on a MiR200 moving samples between stations under Python control | Denmark | UR: RTDE with an official Python client, ROS 2 driver, URScript; MiR: REST API (documents behind a sign-in) |
| [46](../outreach/vendors/46-standard-bots.txt) | Standard Bots | US-made six-axis arms with a Python API | $40k (fetched) | 4 wk (search-snippet) | Works with more than two dozen colleges; no lab mobile manipulation found | US ('designed and assembled in Glen Cove, New York') | Python package 'standardbots' on PyPI; ROS 2 driver 'coming soon' |
| [47](../outreach/vendors/47-ati-industrial-automation.txt) | ATI Industrial Automation | Automatic tool changers, UR+ certified | not found | not found | UR+ certified tool changer (2019) | US (Apex, NC headquarters; manufacturing site not stated) | Pneumatic lock; electrical modules pass tool signals |
| none | FANUC (CRX cobots; IMR250) | CRX cobots; IMR250 (CRX-10iA/L on a MiR250); CRX arms also listed by McMaster-Carr | $57k (fetched) | not found | IMR250 shows FANUC-on-MiR integration | Japan (unverified) | Open-source ROS 2 driver (FANUC-CORPORATION/fanuc_driver) |
| none | Productive Robotics | US-made seven-axis cobots | $25k to $27k (search-snippet) | not found | none found in lab automation | US (Carpinteria, CA) | no API, SDK or ROS driver found |
| none | Robotiq | Grippers for UR arms (through the UR distributor) | $4.7k to $5.7k (fetched) | not found | Common on UR arms | Canada (unverified) | URCap; Modbus RTU over the tool connector's RS-485 |
<!-- /table:robots -->

### 5.5 Gas handling and safety ([notes](lookups/gas-safety.md))

Everything K6 needs is a catalog item, and several are US-made. Two gaps remain. No fixed detector
was found that reads ethylene at ppm levels (catalytic LEL sensors read percent of the lower
explosive limit), and no exhaust abatement product sized for a small lab was found. BYU may already
have a campus gas contract and gas cabinets; ask before sending drafts 51 to 53.

<!-- table:gas -->
| Draft | Vendor | Sells | Price band (basis) | Lead time (basis) | Precedent | Made in | Interface |
|---|---|---|---|---|---|---|---|
| [48](../outreach/vendors/48-rki-instruments.txt) | RKI Instruments | Fixed LEL and hydrogen detectors and controllers with relays and Modbus | $1.3k to $3.0k (fetched) | 2 to 3 wk (stated) | Turnkey fixed-system design service; no university CVD install verified | not stated (US company; North American supplier of Riken Keiki, Japan) | 4-20 mA, Modbus RTU and form-C relays |
| [49](../outreach/vendors/49-msa-safety.txt) | MSA Safety | Fixed gas detector with catalytic LEL and electrochemical H2 sensors, relays, SIL 2 suitable | $2.7k (fetched) | not found | Listed as a hydrogen gas monitor; no CVD install verified | not stated (US company) | 4-20 mA with HART, relays; Modbus not confirmed |
| [50](../outreach/vendors/50-concoa.txt) | CONCOA | Emergency shut-off controller and valves, excess-flow switch sized to CVD flows, H2 flashback arrestors, gas cabinets | not found | not found | Cabinets to NFPA 55 and customer specifications; 585 marketed for labs | US (designed, assembled and tested in Virginia Beach, VA) | Dry contacts on the 585; Ethernet on the 575 alarm (protocol not stated) |
| [51](../outreach/vendors/51-nippon-sanso-matheson.txt) | Nippon Sanso Matheson | Single-cylinder hydrogen gas cabinet with shut-off and excess-flow protection; specialty gases | $11k (fetched) | 6 wk (stated) | Quoted gas cabinets to a university lab (2023 forum thread) | US ('MATHESON made in the USA' on the page) | GSM-12 controller outputs not stated |
| [52](../outreach/vendors/52-applied-energy-systems.txt) | Applied Energy Systems | SEMI-GAS and VERSA-GAS gas cabinets, panels and controllers | not found | not found | Princeton's Andlinger Center (Centurion and Nanoturion); sole-source purchase by the Naval Research Laboratory | US company (Malvern, PA); manufacturing site not stated | PLC-based (GigaGuard, vRun); protocols not found |
| [53](../outreach/vendors/53-airgas.txt) | Airgas | Cylinder gases (UHP H2, Ar, He, hydrocarbons), regulators | $101 to $115 (public-record) | not found | Campus-wide contracts at other universities; BYU's supplier unknown | US supplier (Air Liquide group) | not applicable (ask for certificates of analysis as data) |
| [54](../outreach/vendors/54-swagelok-salt-lake.txt) | Swagelok Salt Lake | Valves, fittings, regulators, custom assemblies, leak-detection service and training | not found | not found | Local custom assemblies and gas-distribution advisory | US company (Solon, OH); per-part origin not checked | not applicable |
| [55](../outreach/vendors/55-alicat-scientific.txt) | Alicat Scientific | Mass flow controllers with H2 and C2H4 calibrations and open digital protocols | $1.7k to $2.2k (fetched) | 1 to 2 wk (stated) | Python driver linked from the product page | US (Tucson, AZ; 'Made in the USA since 1991') | Serial ASCII, Modbus RTU and TCP, EtherNet/IP, EtherCAT and others; public manuals; Python package 'alicat' |
| [56](../outreach/vendors/56-bronkhorst.txt) | Bronkhorst | Thermal mass flow controllers with fieldbus options and a vendor-maintained Python library | not found | not found | Official open-source Python library (bronkhorst-propar) | Netherlands (manufacturing site not stated) | FLOW-BUS, Modbus RTU/ASCII/TCP, EtherNet/IP, EtherCAT and others; bronkhorst-propar on PyPI |
| [57](../outreach/vendors/57-nel-hydrogen.txt) | Nel Hydrogen | PEM hydrogen generators holding under 300 mL of gas | $23k to $28k (search-snippet) | not found | Marketed for laboratory use; no CVD use verified | uncertain (Norwegian parent; US PEM operation believed to be in Connecticut) | not found |
| none | SDC (Stainless Design Concepts), a Ceres Technologies brand | UHP gas cabinets, valve manifold boxes and panels | not found | not found | Quoted gas cabinets to a university lab (2023) | uncertain after the 2026 sale (was Saugerties, NY) | PLC/FlexPowr; protocols not found |
| none | MKS Instruments | Thermal mass flow controllers | $2.1k (fetched) | 0 to 1 wk (stated) | not verified | uncertain (US company) | EtherCAT, DeviceNet, RS-485, Profibus, PROFINET or analog |
| none | Brooks Instrument | Thermal mass flow controllers with a university discount program | $3.7k (search-snippet) | not found | University promotions | uncertain (US headquarters, Hatfield, PA) | DeviceNet, RS-485, EtherCAT and others by model |
| none | Honeywell Analytics | Fixed flammable and H2 detectors with relays and Modbus | not found | not found | not verified | not stated | Modbus RTU, 4-20 mA, relays |
| none | Witt Gas Controls | Flashback arrestors listed for hydrogen and ethylene | not found | not found | Gas list includes hydrogen and ethylene | Germany (Witten) | not applicable |
<!-- /table:gas -->

## 6. Domestic supply

By the vendors' own pages, these are US-made:

| Category | US-made or US-assembled | Uncertain |
|---|---|---|
| CVD systems and hot zones | Thermcraft (NC), Mellen (NH), CVD Equipment (NY; spares only) | Nano-Master (TX) and Applied Test Systems (PA): factory not stated |
| Nanoindentation | Nanovea (CA), Psylotech (IL), Micro Star (TX), FUTEK (CA); PI manufactures in Shrewsbury, MA since November 2025 | Bruker's Hysitron line (Minneapolis, MN) and KLA: factory not stated |
| In-situ optics | k-Space (MI) | Wasatch (UT and NC), Williamson (MA), Infinity (CO), Acuity (OR) |
| Robots | Standard Bots (NY), Productive Robotics (CA) | |
| Gas handling and safety | CONCOA (VA), the Matheson hydrogen cabinet, Alicat (AZ) | RKI (CA), Applied Energy Systems (PA) |

No US maker was found for in-situ nanoindentation heads that run hot in gas (Alemnis and FemtoTools
are Swiss) or for an off-the-shelf time-gated Raman system (Timegate is Finnish; the US route is to
build one around a gated camera from Teledyne Princeton Instruments). The arm and base the precedent uses
(UR, MiR) are Danish; NIST obtained a Made in America nonavailability waiver for two UR10e arms in
June 2025, which shows how federal buyers treat that gap.

**Duty-free entry for foreign instruments.** As a nonprofit research institution, BYU can apply for
duty-free entry of a scientific instrument when no instrument "of equivalent scientific value" is
being manufactured in the United States (15 CFR part 301; subheading 9810.00.60 of the Harmonized
Tariff Schedule). The application uses form ITA-338P, and the order must be placed within 60 days
of a favorable decision (15 CFR 301.3, eCFR current to 2026-12-07). Nanoindenters have gone this
way recently:

- UC Santa Barbara applied for a FemtoTools FT-NMT04: docket 25-071, accepted by Customs on June 20,
  2025, notice published December 2, 2025 (90 FR 55301).
- Dartmouth applied for a nanoindenter (docket 26-097): notice August 25, 2026 (91 FR 54847);
  approved October 6, 2026 (91 FR 63521). The decision reads: "We know of no instrument of
  equivalent scientific value to the foreign instrument described below, for such purposes as this
  is intended to be used, that was being manufactured in the United States at the time of order."

The UC Santa Barbara case took more than five months from acceptance to the public notice, so this
belongs in the procurement plan, not the proposal budget. A claim of excessive delivery time for a
domestic instrument only counts if the domestic maker was given a chance to quote, which is another
reason to send the US drafts too. How duty-free entry interacts with the 2025 and 2026 tariffs was
not checked.

## 7. Interfaces and open data (REQ-101 to REQ-103)

Every draft asks whether our own software can run the device through a documented interface and
export raw data in an open format. What the public record already shows:

- **Open and documented:**
  - Alicat (public Modbus manuals, a Python package) and Bronkhorst (a vendor-maintained Python
    library).
  - Wasatch (MIT-licensed Python driver with hardware triggering) and Ocean Optics (OceanDirect on
    Linux).
  - Universal Robots (official RTDE Python client, ROS 2 driver) and Standard Bots (Python package
    on PyPI).
  - PI (PIPython), Optris (Modbus TCP) and k-Space (TCP/IP command interface).
- **Documented but gated or priced:** Bruker's TI 990 Advanced Automation Interface (a paid
  upgrade), Keyence's communication library (behind a sign-in), the MiR REST API documents (behind
  a sign-in), Micro-Epsilon's MEDAQLib (a Windows DLL; Linux not stated), and HORIBA's LabSpec
  ActiveX (Windows only).
- **Internal scripting only, or nothing found:**
  - every CVD system;
  - most nanoindenters (KLA, Alemnis, FemtoTools, Micro Materials);
  - LayTec (SECS/GEM for fabs);
  - the thermobalances (TA exports open JSON with a Python data kit but has no control API).

This is the strongest practical argument for building the integration ourselves: the parts that
matter most for K1 to K4 come with closed control software.

## 8. National priorities memo (M-26-16): what fits here

One sentence of the memo bears directly on vendors:

> "Agencies should leverage their purchasing power to build domestic supply chains for AI-ready
> scientific instrumentation and drive the redesign of these instruments with open interfaces,
> standardized data formats, and cross-vendor interoperability, making it easier for researchers to
> connect instruments and use the software tools best suited to their work" (M-26-16, p. 6).

It is addressed to agencies. The proposal can say the instrument is designed the way the memo asks
agencies to push instruments, and show the evidence: which devices have documented interfaces and
open data (section 7, and the answers to every draft's interface question) and where each is made
(section 6). It cannot claim to build a domestic supply chain (PR 15's `national-priorities.md`,
section 4, item 5). The memo's "robotics, automated laboratories" (p. 6) fits the instrument as a
whole and belongs in the proposal's framing, not in vendor letters.

## 9. The drafts

Each draft follows issue 9's format (`To:`, `Subject:`, blank line, body signed by Sterling). The
`To:` line names a role and the vendor's public contact or quote page, never a person. Every draft
asks:

- what they sell that fits, with the full model code and key specifications;
- what they could supply beyond the standard product, and whether they have done anything similar;
- an itemized budgetary quote with any academic discount, and the lead time (stating that it is
  not a purchase order);
- whether our software can run it (interface, raw data);
- where it is made (foreign makers: with duties included to Provo);
- whether STEP models exist.

Replies by December 22 let us use them in the proposal; January 8 still helps (DEC-906). The
checker enforces all of this: `python vendors/check_vendors.py`.

**Before sending,** Sterling should know that:

- Keyence (25) quotes only after a sign-in.
- The contact routes for KLA (13), Anton Paar (24) and TA Instruments (43) could not be loaded
  from the runner.
- Alemnis (14) may prefer to answer through its US distributor.
- The gas drafts (51 to 53) may duplicate a BYU campus contract.

**Send first** (the answers decide the design or the "only this instrument" claim):

| Draft | Vendor | What the answer settles |
|---|---|---|
| [12](../outreach/vendors/12-bruker-hysitron.txt) | Bruker | Price of the only documented indenter API; whether xSol or a PI 89 head survives hydrogen and ethylene |
| [14](../outreach/vendors/14-alemnis.txt) | Alemnis | Whether a head can run in flowing gas at 650 to 800 °C at our chamber, and what sets the vacuum limit |
| [15](../outreach/vendors/15-femtotools-oxford-instruments.txt) | FemtoTools (Oxford Instruments) | Whether the iX05 or an NMT04 head takes hydrogen; long-stroke compression under force feedback |
| [18](../outreach/vendors/18-psylotech.txt) | Psylotech | Price of the custom-frame route (US-made) |
| [32](../outreach/vendors/32-timegate-instruments.txt) | Timegate | Measured thermal background rejection on a hot, black sample |
| [34](../outreach/vendors/34-wasatch-photonics.txt) | Wasatch Photonics | Price of an open 532 nm Raman system from a Utah vendor; long-focal-length collection |
| [26](../outreach/vendors/26-micro-epsilon.txt) | Micro-Epsilon | Whether a blue laser tracks an uncapped forest at growth temperature |
| [43](../outreach/vendors/43-ta-instruments.txt) | TA Instruments | Whether any balance is rated for hydrogen with ethylene and can hold a flat sample |
| [02](../outreach/vendors/02-aixtron.txt), [04](../outreach/vendors/04-planartech.txt) | AIXTRON, planarTECH | Price of the commercial CVD fallback |
| [01](../outreach/vendors/01-cvd-equipment.txt) | CVD Equipment | Whether it will still build custom quartzware or a reactor core, and spares support |
| [45](../outreach/vendors/45-universal-robots-mir-distributor.txt) | Applied Automation West (UR and MiR) | The largest robot line, and whether MiR is available locally |

**Next,** once the first answers show which route is live: the other nanoindentation, Raman and
height drafts (13, 16, 17, 19 to 24, 25, 27, 28, 33, 35 to 39), the
pyrometers (40 to 42), k-Space and LayTec (30, 31), Linseis (44), the side view (29), the hot-zone
makers (08 to 10) and the remaining CVD makers (03, 05 to 07, 11). **Last,** for budget lines whose
design is settled: robots (46, 47) and gas handling and safety (48 to 57).

## 10. Open questions for Rob

1. Which of K1 to K4 carries the science? If in-situ Raman during growth matters most, the Raman
   drafts go first and a proof-of-concept test on thermal background should come before any
   purchase. If mechanical testing in the growth gas matters most, the indenter drafts do.
2. Buy a commercial indenter head ($110k to $520k in public records) or build a frame from stages,
   load cells and tips? The custom frame is cheaper in parts and counts more clearly as
   development, but it carries more risk.
3. Is a mobile base worth an estimated $95k to $155k more than a fixed arm, or can one arm on a
   rail serve the growth, characterization and testing stations?
4. With CVD Equipment out of new systems, would you accept a used or demonstration commercial CVD
   core, or should the hot zone be custom from the start?
5. Do you know which telecentric system AIST used for the height curves in your 2015 *Nanoscale*
   paper (Chen, Davis et al.)? Don Futaba would know; any message to him would be drafted for you
   or Sterling to send.
6. Does BYU have a campus gas supplier contract, existing gas cabinets or detection, and an EHS
   contact for hydrogen and ethylene?
7. Should BYU purchasing plan on duty-free entry for a foreign indenter head or Raman system?
8. Do the reply dates (December 22, January 8) fit BYU's internal routing deadline?

## 11. Sources

- Research notes with every URL and the date read: [`lookups/`](lookups/).
- NSF 27-500, MRI solicitation, read 2026-12-09:
  <https://www.nsf.gov/funding/opportunities/mri-major-research-instrumentation-program/nsf27-500/solicitation>.
- OSTP/OMB M-26-16, FY2028 R&D priorities, p. 6: [`reference/policy/`](../reference/policy/README.md).
- 15 CFR part 301 (eCFR, current to 2026-12-07): <https://www.ecfr.gov/current/title-15/subtitle-B/chapter-III/part-301>.
- Federal Register: 90 FR 55301 (2025-12-02, doc. 2025-21741); 91 FR 54847 (2026-08-25, doc.
  2026-17304); 91 FR 63521 (2026-10-06, doc. 2026-20490).
- Nikolaev et al., npj Comput. Mater. 2, 16031 (2016), doi:10.1038/npjcompumats.2016.31 (full text).
- Waelder et al., Carbon 228, 119356 (2024), <https://par.nsf.gov/servlets/purl/10519627> (full text).
- Oliver et al., Rev. Sci. Instrum. 84, 115105 (2013), doi:10.1063/1.4826275 (record only).
- Dee, "Force-modulated growth of carbon nanotube forests", MIT thesis (2015),
  <https://hdl.handle.net/1721.1/101328> (abstract only); Chem. Mater. 31 (2019),
  doi:10.1021/acs.chemmater.8b03627.
- Chen, Davis, Kimura, Sakurai, Yumura, Futaba and Hata, Nanoscale 7, 8873 (2015),
  doi:10.1039/C5NR01125F (record and snippet only).
- Muroga, Tsuji, Sakurai and Futaba, arXiv:2611.00739 (2026) (full text read by the optics pass).
- Decisions DEC-901 to DEC-906: [`decisions.csv`](../decisions/decisions.csv).
