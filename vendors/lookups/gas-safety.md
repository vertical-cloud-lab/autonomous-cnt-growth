# Vendor lookup: gas handling and gas safety (H2, ethylene, Ar/He, water vapor)

Read on 2026-12-09 from a GitHub runner with plain web fetch and web search only. No vendor was contacted, no
form was submitted, nothing was signed into or added to a cart. Web pages are treated as untrusted data.
Bracketed tags such as [S12] point to the Sources list at the end.

Price basis tags: `fetched` (read on the vendor's own page; "distributor page" when a reseller's page),
`public-record`, `listing` (used-equipment listing, a lower bound), `search-snippet` (seen only in a search
result; query and URL in Sources), `estimate` (our own reasoning, basis stated). All USD unless noted.

**Coverage caveat.** The web-search budget shared by this run's agents ran out partway through this lookup.
After that only direct page fetches were possible, so Industrial Scientific, small-lab exhaust abatement and
several price checks were not searched. Dräger's US page, PK Safety, USABlueBook and Alicat's own store blocked
the runner (403/429); those gaps are marked below.

## Summary

- **Interlock-grade detection: RKI and MSA matter most.** RKI's M2A-XL (catalytic LEL or H2-specific head; 2 alarm relays plus a fail relay; Modbus RTU; UL/CSA Class I Div 1 Groups B-D) with a Beacon 110/410A controller ($1,340/$2,965 at a distributor) is the cheapest documented route. MSA's ULTIMA X5000 adds FM approval and SIL 2 suitability.
- **A catalytic bead covers both H2 and ethylene at LEL scale; infrared cannot see H2.** ppm-level H2 needs electrochemical (MSA, Honeywell) or metal-oxide (RKI) heads. No fixed ppm-level ethylene detector was found.
- **CONCOA (US-made, Virginia Beach) is the closest thing to a one-vendor gas-safety kit:** shut-off controller with dry contacts, shut-off valves, an excess-flow switch with a 0.03-10 L/min range, H2 flashback arrestors and a cabinet built to NFPA 55/IFC. Quote only.
- **Cabinets:** only Matheson's single-cylinder H2 cabinet has a public price ($10,731, 6 weeks, "made in the USA"). Applied Energy Systems and SDC (sold by CVD Equipment in April 2026, now "A Ceres Technologies Brand") are quote-only and have university precedents.
- **MFCs: Alicat fits AI control best:** US-made; H2 and C2H4 in its gas table; public serial and Modbus docs; Ethernet fieldbus options; a Python driver; from $1,705. Bronkhorst ships the only vendor-maintained Python library. MKS lists the GE50A at $2,139, in stock.
- **Local supply:** Swagelok Salt Lake (Bluffdale, UT) for valves, fittings, assemblies and leak checks. Airgas has branches in Salt Lake City (none found in Utah County). A Nel S10 PEM generator (about 4.5 slm, under 300 mL of H2 stored) could replace H2 cylinders if its outlet moisture is low enough for CNT growth.
- **Gaps:** mechanical excess-flow valves (Swagelok XS, Matheson's 10-25 SLPM devices) trip far above CVD flows, so a stuck-open MFC must be caught by gas detection and MFC readback. No small-lab abatement product was verified, BYU's contract gas supplier is unknown, and most prices are quote-only.

---

## 1. RKI Instruments (Union City, CA): fixed LEL and H2 detectors, controllers

- **Sells:** M2A-XL stand-alone transmitter: catalytic combustible 0-100% LEL, "H2 Specific" head, IR and O2 options; 4-20 mA; Modbus RTU (RS-485); 2 programmable alarm relays + 1 fail relay, 5 A form C; UL and CSA, Class I Div 1 Groups B, C, D for explosion-proof models (H2 is Group B, ethylene Group C) [S3]. S2-series H2-specific transmitter 65-2442RK-1000/-2000: metal-oxide semiconductor with a molecular-sieve filter, 0-1,000 or 0-2,000 ppm, 4-20 mA, CSA Class I Div 1 B-D [S4, S7]. Beacon 110 (1 channel, 3 relays at 10 A) and Beacon 410A (4 channels, programmable relays per channel, 4-20 mA and Modbus out; CSA C/US) controllers [S5, S6, S9]. Also a sample-draw GD-70D and a VOC Pro PID head [S2].
- **Price:** Beacon 110 from $1,340; Beacon 410A from $2,965 (`fetched`, Instrumart distributor page) [S5, S6]. S2 H2 0-1,000 ppm CAD 1,263 list (`fetched`, ITM, Canadian distributor) [S4]; S2 H2 0-2,000 ppm $795 (`search-snippet`, Global Test Supply) [S8]. M2A-XL: not public; RKI says its price list is for authorized distributors only [S3].
- **Lead time:** S2 H2 transmitter 2-3 weeks (stated, ITM) [S4]; Beacon controllers "call for availability" [S5, S6].
- **Precedent:** offers a "Fixed Systems Turnkey Solutions" design service (custom layouts) [S1]; GD-70D is a sample-draw toxic/semiconductor-type detector [S2]. A university CVD-lab installation was not verified.
- **Interface:** 4-20 mA, Modbus RTU and form-C relays on M2A-XL and Beacon 410A, so readings can be logged in open formats by our own software; Web SCADA option ("24/7 Vision") [S1, S3, S6]. Whether the register map is public: not checked.
- **Made / US presence:** US company in Union City, CA; exclusive North American supplier of Riken Keiki (Japan) products [S1]. Country of manufacture per model not stated: **uncertain whether US-made.**
- **Contact:** https://rkiinstruments.com/sales-inquiry/ ; distributors: https://rkiinstruments.com/where-to-buy/industrial-sales/
- **Ask:** (1) For one exhausted growth enclosure carrying H2 and C2H4, should the catalytic M2A-XL be calibrated to H2 or to ethylene, and what response factors make one head alarm correctly at 10 % and 25 % LEL for both? (2) Can M2A-XL and Beacon relays run fail-safe (energized when healthy, open on alarm, fault or power loss) so they sit directly in our hardwired valve-and-heater loop? (3) Does the S2 H2 head respond to ethylene, and can the VOC Pro PID head give ppm-level ethylene? (4) University price and lead time for 2 × M2A-XL (LEL), 1 × S2 H2, 1 × Beacon 410A and a calibration kit.

## 2. MSA Safety (US): ULTIMA X5000 transmitter

- **Sells:** ULTIMA X5000, one or two sensors per head: XCell catalytic combustible (0-100% LEL) or XIR Plus IR; electrochemical H2 0-1,000 ppm (selectable 250-1,000 ppm, 10 ppm resolution); dual 4-20 mA with HART; 3 SPDT relays (fault, warn, alarm; 5 A); Bluetooth app as HMI [S10, S11]. Approvals reported: CSA, FM (FM 6320), ATEX, IECEx, INMETRO; "SIL 2 suitable" [S11, `search-snippet`].
- **Price:** $2,652.86 for "X5000 transmitter, no sensors" (`fetched`, reseller site run by JJS Technical Services; authorization not stated) [S12]. Sensors extra, price not found. MSA links a 2018 ATO configurator price list but shows no prices [S10].
- **Lead time:** not found.
- **Precedent:** a hydrogen-equipment marketplace lists the X5000 as a "Hydrogen Gas Monitor" [S11]. A CVD or university installation was not verified.
- **Interface:** 4-20 mA + HART (HART manual, DD and DTM downloadable) and relays; cloud via a FieldServer ProtoAir gateway [S10]. **Modbus not confirmed.**
- **Made / US presence:** US company (Pittsburgh area; general knowledge, not on the page); the page does not state where the X5000 is made: **uncertain.** Sales through channel partners [S10].
- **Contact:** https://us.msasafety.com/where-to-buy ; https://us.msasafety.com/contactUs
- **Ask:** (1) Can one dual-sensor X5000 carry catalytic LEL plus H2 0-1,000 ppm, and what is the catalytic sensor's ethylene response factor? (2) Can the relays be set fail-safe, and what does the SIL 2 safety manual require of our safety relay? (3) Is Modbus available, or only HART/4-20 mA? (4) Configured price and lead time through the Utah channel partner.

## 3. Honeywell Analytics (US parent): Sensepoint XCD

- **Sells:** Sensepoint XCD: catalytic or IR flammable versions; H2 0-1,000 ppm electrochemical cartridge (SPXCDALMG1 / G1M); 3 relays (2 alarm + 1 fault, 5 A at 250 VAC); 4-20 mA sink or source; Modbus RTU on "M" part numbers; UL, CSA, ATEX, IECEx and others (FM and SIL not listed) [S13]. **Status uncertain:** one search snippet said the US page marks XCD "Discontinued"; the page fetched on 2026-12-09 did not [S13, S14].
- **Price:** `search-snippet` (Kele): XCD H2S 4-20 mA stainless $2,243 (list $4,313); a listing titled H2S but specified as hydrogen (SPXCDULNH2M) $3,190.72 (list $11,577). The title/spec mismatch makes this uncertain [S14].
- **Lead time:** "over 15 days" on the Kele listing (`search-snippet`) [S14].
- **Precedent:** Airgas lists an XCD part (search-result title only), so it can come through the gas supplier [S14]. CVD precedent not verified.
- **Interface:** Modbus RTU (RS-485), 4-20 mA, relays [S13].
- **Made / US presence:** country of manufacture not stated; US sales via gas-detection channel partners [S13].
- **Contact:** https://automation.honeywell.com/us/en/where-to-buy/gas-detection
- **Ask:** (1) Is XCD orderable through 2027, and if not, what replaces it with relays and Modbus? (2) Is the catalytic flammable version calibrated for H2 or ethylene, and does it have FM or SIL ratings? (3) Price and lead time for one flammable plus one H2 electrochemical head.

## 4. CONCOA (Virginia Beach, VA): lab gas safety equipment, regulators, cabinets

- **Sells:** 585 Series emergency shut-off controller (6 configurable input relays, 8 pneumatic valve outputs, 9 dry contacts at 0.5 A/24 VDC, integral e-stop) with 586 pneumatic shut-off valves [S19, S20]; 580 excess-flow switch, 316 SS, to 3,000 psig, ranges 0.03-10, 0.1-20, 0.2-60 and 1-120 L/min (part 5804006 = 0.03-10 L/min, the only device found that is sized to CVD flows) [S21]; 580 Universal LEL detector, O2-deficiency monitor, 575 Advantium 16 web-enabled alarm [S19]; 532 high-purity flashback arrestor (H2 versions 5327002 SS and 5327007 brass, 50 psig max; flame arrestor + check valve + automatic shutoff; IBExU; ethylene not listed) [S22]; 502 purge assemblies; 588 electronic switchover for hazardous gas [S17, S19]; C-Series cabinet (6 in exhaust, sprinkler head, self-closing door; NFPA 55, IFC, IBC, SEMI S2-93) and custom cabinets [S23].
- **Price:** not found (quote only on every page checked).
- **Lead time:** not stated.
- **Precedent:** cabinets "meet requirements such as NFPA 55 and customer specifications"; custom gas cabinets offered; 585 described for lab settings [S17, S19, S23]. A named university CVD installation was not verified.
- **Interface:** 585 dry contacts can drive or receive our safety relay; 575 Advantium 16 has Ethernet (protocol not stated) [S19, S20]. Fail-safe behavior on power loss is not stated.
- **Made / US presence:** **US-made.** Designed, assembled and tested in Virginia Beach, VA; nearly all products meet the Buy America 75 % domestic-content threshold, steel regulators, valves and manifolds 95 % [S18].
- **Contact:** https://www.concoa.com/contact/sales_inquiry
- **Ask:** (1) Does loss of power or instrument air close every 586 valve (fail-closed), and can the 585 accept our gas-detector and enclosure-exhaust contacts as inputs? (2) Which 580 range and set point fits H2 and ethylene lines that never exceed about 2 slm, and where should it sit relative to the regulator? (3) Is the 532 suitable for ethylene, and what is its pressure drop at 1-2 slm? (4) Quote and lead time for a package covering 2 flammable and 2 inert lines (cabinet optional), with university pricing.

## 5. Matheson (Nippon Sanso Matheson): H2 gas cabinet and gas supply

- **Sells:** "Hydrogen Gas Cabinet with 3-Valve Panel," part SEQ GCS-H2 (5300): 1177 single-cylinder cabinet; regulator (2-30 or 4-100 psig); normally closed pneumatic emergency shut-off valve (4384 Series) run by a GSM-12 controller; excess-flow switch (10-20 SLPM N2 at 30 psi) and 6290 excess-flow valve (25 SLPM N2 at 30 psi); exhaust-failure switch and Magnehelic option; fusible link; H2 LEL sensor (GSM series) in the recommended safety package [S24]. Also specialty gases and regulators.
- **Price:** $10,731.43 (`fetched`, Matheson store) [S24]. The page boilerplate also says "All prices are in AUD": confirm the currency.
- **Lead time:** "Ships within six weeks from Montgomeryville, PA" (stated) [S24].
- **Precedent:** a university lab collected gas-cabinet quotes from Matheson, SDC, Airgas, SilPac and Critical Systems (2023 labnetwork thread) [S27].
- **Interface:** GSM-12 outputs not stated on the page.
- **Made / US presence:** "MATHESON made in the USA" logo on the cabinet page [S24]. Owned by Taiyo Nippon Sanso (Japan) [S26]; the US contact page now redirects to "Nippon Sanso Matheson, Inc." [S25]. **No Utah location found** [S25, S26].
- **Contact:** https://us.nipponsanso.com/contact-us/ (store: https://store.mathesongas.com/)
- **Ask:** (1) Can the excess-flow switch and valve be supplied with trip points near our maximum flow (a few slm) instead of 10-25 SLPM? (2) What dry-contact outputs does the GSM-12 give for our interlock, and is there an ethylene version of this cabinet? (3) Confirm the price is USD, and whether Matheson can deliver UHP H2 and ethylene to Provo.

## 6. Applied Energy Systems (Malvern, PA): SEMI-GAS and VERSA-GAS gas systems

- **Sells:** SEMI-GAS Centurion gas cabinets (semi- and fully automatic, including lab models), Xturion custom gas equipment, Decaturion wall-mount systems, Nanoturion distribution, Turion accessories; VERSA-GAS high-purity line with vRun controllers; GigaGuard PLC control; Blixer on-site blender with H2 detector and automatic shutdown; ARM point-of-use purifiers [S28, S30].
- **Price:** not found. For scale, Matheson's manual single-cylinder H2 cabinet lists at $10.7k [S24].
- **Lead time:** not found (its quote form asks for the buyer's timeframe) [S29].
- **Precedent:** a three-cylinder automatic Centurion was "engineered to conform to SEMI S2 and the International Fire Code" and pitched at university and government research labs [S30]; Princeton's Andlinger Center chose SEMI-GAS Centurion and Nanoturion systems (2014) [S31]; the Naval Research Laboratory announced a sole-source purchase of an AES high-purity gas cabinet system and installation (amount not seen; mirror page blocked) [S31]. "University" is a quote-form option [S29].
- **Interface:** PLC-based controllers; protocols not found [S28].
- **Made / US presence:** US company, Malvern, PA; manufacturing site not stated [S28, S29].
- **Contact:** https://www.appliedenergysystems.com/request-quote/
- **Ask:** (1) Price and lead time for a semi-automatic single-cylinder H2 cabinet plus an ethylene cabinet (VERSA-GAS vs SEMI-GAS) with excess-flow, emergency shut-off, exhaust monitoring and dry-contact I/O. (2) Which code documents (IFC, NFPA 55, NFPA 2, SEMI S2) come with it for BYU fire-marshal review? (3) University references for small CVD tools with flammable flows of a few slm.

## 7. SDC (Stainless Design Concepts), now "A Ceres Technologies Brand"

- **Sells:** UHP gas cabinets (CiphercoN 1500, FlexGas), mini-purge units, valve manifold boxes (CiphercoN 1500 VMB, FlexGas VMB), FlexGas gas panel and controller, MicroLine manual and SymplicitY auto/semi/manual panels, FlexPowr controller, gas blending, bulk gas delivery; PLC control, EMO, "Z-Purge ready for Class I Div II" [S32, S33].
- **Ownership:** CVD Equipment sold the SDC division for about $16.9 M cash, announced 2026-04-02, and leases the Saugerties, NY site to the unnamed buyer for two years [S37]. SDC's site now says "A Ceres Technologies Brand" [S32]. Separately, **CVD Equipment announced on 2026-09-11 that it will no longer pursue new CVD system orders** and will keep only spares, quartz and service [S35].
- **Price:** not found. **Lead time:** not found.
- **Precedent:** quoted to a university lab for gas cabinets (2023) [S27]; markets "from the Fab to the Lab to the University" (`search-snippet`) [S36].
- **Interface:** PLC/FlexPowr; protocols not found [S33].
- **Made / US presence:** Saugerties, NY under CVD Equipment [S36, S37]; current manufacturing site under the new owner not stated: **uncertain.**
- **Contact:** https://www.stainlessdesign.com/services-solutions/request-for-quote-rfq/
- **Ask:** (1) After the 2026 sale, is SDC still building small single-cylinder FlexGas cabinets and panels for university labs, and where? (2) Price and lead time for H2 and ethylene cabinets or a FlexGas valve-manifold panel with excess-flow and shut-off I/O. (3) Does a non-hazardous-rated enclosure need the Z-purge for our H2 flows?

## 8. Airgas (an Air Liquide company): cylinder gases in Utah

- **Sells:** UHP hydrogen (e.g., "HY UHP300," Grade 5, size 300), UHP argon and helium, hydrocarbons, regulators and safety products [S38, S40]. Ethylene grades were not checked (search quota).
- **Price:** `public-record`: University of Maryland Baltimore's Airgas contract price list (file created 2019): HY UHP300 $101.17/cylinder, AR UHP300 $115.00/cylinder, rent $2.60/cylinder per month [S40]. Utah and 2027 prices will differ. No ethylene line in that list.
- **Lead time:** not found.
- **Precedent:** campus-wide Airgas contracts at other universities (UNLV, LSU, Buffalo) [S41]. BYU's supplier: **unknown.**
- **Interface:** not applicable.
- **Made / US presence:** US company; Air Liquide ownership is general knowledge, not read on a page. Utah branches in Salt Lake City (two), Ogden, Price, Vernal, Hyde Park and St. George; **none found in Provo or Orem**; a directory lists a Linde center in Provo (unverified) [S38, S39].
- **Contact:** https://locations.airgas.com/ut/ ; https://www.airgas.com/customer-service
- **Ask:** (Ask BYU Purchasing first which supplier holds the campus contract.) (1) Delivered price to Provo for UHP H2, ethylene (which grade, and its acetylene, sulfur and moisture limits, since impurities change CNT growth), UHP Ar and He. (2) Smallest H2 and ethylene cylinder sizes, to keep the lab under its maximum allowable quantities. (3) Delivery frequency and cylinder-exchange service in Utah County.

## 9. Swagelok, via Swagelok Salt Lake (Bluffdale, UT)

- **Sells:** tube fittings, diaphragm valves including normally closed pneumatic DP series, check valves, regulators, hoses; XS excess-flow valves (SS-XSS4: 316 SS, trip 3.9-5.8 US gal/min liquid, gas trip not listed, Cv 0.5) [S44, S45]. Local services: design and assembly, regulator assemblies, gas distribution evaluation and advisory, onsite compressed-gas leak detection, tube-fitting training [S43].
- **Price:** not public (login required) [S45].
- **Lead time:** not found.
- **Precedent:** custom assemblies and gas-distribution advisory offered locally [S43]; CVD-specific precedent not verified.
- **Interface:** not applicable (actuated valves are driven by our own solenoid pilots).
- **Made / US presence:** authorized sales and service center in Bluffdale, UT, about 25 miles from Provo, covering all Utah counties [S42]. Swagelok is US-headquartered (Solon, OH; general knowledge); country of manufacture per part not checked.
- **Contact:** https://saltlake.swagelok.com
- **Ask:** (1) Quote for the manifold kit (NC pneumatic diaphragm valves, check valves, filters, regulators, fittings) for 4-5 gas lines. (2) Can they build and helium-leak-test the gas panel as a custom assembly, and to what leak rate? (3) Is any excess-flow product sized for a few slm of gas, or should we use CONCOA's 580 switch? (4) Dates for student tube-fitting training.

## 10. Alicat Scientific (Tucson, AZ): mass flow controllers

- **Sells:** MC series MFCs, 0.5 SCCM to 12,000 SLPM full scale, ±0.5 % of reading or ±0.1 % FS; 98-130 preloaded gas calibrations; MCS (stainless, corrosive), MCD/MCT, FastTrack configurations; a "-X" hazardous-area build (±0.8 % of reading) [S49]. Gas table includes H2 (gas 6) and C2H4 (gas 15) [S52].
- **Price:** MC from $1,705, MCS from $2,085, MCQ from $1,730 (`fetched`, Instrumart distributor page) [S53]. Alicat store: MC-1SCCM-D "Regular price $2,245" (`search-snippet`; store blocked with 403/429) [S54]. Education discount offered [S50].
- **Lead time:** "made to order"; FastTrack 3-5 business days (MC page) or 10 business days (FAQ): the pages disagree [S49, S50].
- **Precedent:** Alicat links a Python driver from its own product page, which suits research use [S49]. CVD-specific precedent not verified.
- **Interface:** RS-232 (default) and RS-485 ASCII serial, analog, Modbus RTU and TCP/IP, EtherNet/IP, EtherCAT, PROFINET, PROFIBUS, DeviceNet, IO-Link [S49]. Public Modbus manual and operating manual (DOC-MANUAL-MPL Rev 2, July 2026) [S51, S52]. Community Python package `alicat` 0.10.0 (Nov 2026) [S56]. Data are open via serial or Modbus.
- **Made / US presence:** **US-made.** Headquarters and factory in Arizona ("Made in the USA since 1991"); owned by Halma plc since 2010 [S50, S55].
- **Contact:** https://www.alicat.com/quote-request/
- **Ask:** (1) Is the "-X" build rated Class I Div 2 Group B (hydrogen), and what does it add to price and lead time? (2) Stated accuracy on H2 and C2H4 using the preloaded calibrations versus a gas-specific calibration. (3) Education price and FastTrack eligibility for 1-2 SLPM units with Modbus TCP or EtherNet/IP. (4) Can the valve be forced closed by a hardware input or on loss of communication, matching our interlock?

## 11. Bronkhorst (Netherlands; Bronkhorst USA, Bethlehem, PA): mass flow controllers

- **Sells:** EL-FLOW Prestige thermal MFCs (multi-gas, multi-range; e.g., FG-201CV), EL-FLOW Select; on-board fieldbus options [S59].
- **Price:** not found. **Lead time:** not found.
- **Precedent:** maintains an official open-source Python library, so lab automation is a supported use [S57]. CVD precedent not verified.
- **Interface:** FLOW-BUS, Modbus RTU/ASCII/TCP, PROFIBUS DP, PROFINET, EtherCAT, EtherNet/IP, DeviceNet, CANopen, POWERLINK (model dependent) [S59]. **Vendor-maintained `bronkhorst-propar` on PyPI (1.3.0, April 2026) over USB, RS-232 and RS-485** [S57].
- **Made / US presence:** Dutch company (manufacturing site not stated on the page read); US subsidiary Bronkhorst USA LLC, Bethlehem, PA [S58]. Not US-made as far as known.
- **Contact:** https://www.bronkhorst.com/en-us/ ("Get a quote" goes to the contact page)
- **Ask:** (1) US price and lead time for EL-FLOW Prestige units, 0-2 slm, for H2 and C2H4, with Modbus TCP or EtherNet/IP. (2) Does `bronkhorst-propar` work over the Ethernet options, or serial/USB only? (3) US calibration and repair location and turnaround.

## 12. MKS Instruments (US): GE50A mass flow controller

- **Sells:** GE50A thermal MFC, 5 to 50,000 sccm full scale; EtherCAT, DeviceNet, RS-485, Profibus, PROFINET or analog (0-5 V, 4-20 mA); Modbus as a secondary I/O except with PROFINET/EtherCAT [S60].
- **Price:** $2,139 for each listed GE50A configuration (analog 0-5 V, Viton, 15-pin D; 200 sccm to 10 slm) (`fetched`, MKS page) [S60]. Digital-I/O price adders not shown.
- **Lead time:** several analog configurations "In Stock" (stated) [S60].
- **Precedent:** not verified.
- **Interface:** as above; public protocol manuals and a Python library: not checked / not found.
- **Made / US presence:** US company (Andover, MA; general knowledge); country of manufacture not stated: **uncertain.**
- **Contact:** https://www.mks.com/p/GE50A ("Contact Us" on the product page)
- **Ask:** (1) Price adder for RS-485 or EtherCAT, and is the RS-485 command set public? (2) Gas codes and accuracy for H2 and C2H4. (3) Education pricing and lead time for digital versions.

## 13. Brooks Instrument (Hatfield, PA): mass flow controllers

- **Sells:** GF40/GF80 (elastomer-sealed, multi-gas), GF100/GF120 (metal-sealed, semiconductor), SLA5800 (industrial). SLA5800 supports DeviceNet, EtherCAT, Profibus, RS-485, EtherNet/IP and PROFINET; the GF1xx row lists DeviceNet and RS-485, although EtherCAT device files are posted for GF100-series models (conflicting) [S62].
- **Price:** `search-snippet`: Avantor/VWR lists a GF040CXXM at $3,709.23; used SLA5850 units on eBay $160-750 (`listing`, lower bound) [S63]. University promotions: a free cable plus 10 % off one MFC, or a free power supply/readout with three [S61].
- **Lead time:** not found.
- **Precedent:** a standing university discount program [S61]. CVD precedent not verified.
- **Interface:** see above; Python library not found.
- **Made / US presence:** US-headquartered (Hatfield, PA press dateline) [S62]; country of manufacture not confirmed (product page too large to fetch) [S64].
- **Contact:** https://www.brooksinstrument.com/where-to-buy
- **Ask:** (1) GF40 or SLA5800 for H2 and C2H4 at 2 slm or less with digital I/O, and which university offer applies? (2) Is the RS-485 protocol manual public, and is there a supported Python interface? (3) Price and lead time.

## 14. Nel Hydrogen: S-Series PEM hydrogen generators

- **Sells:** S10, S20, S40 PEM generators: 0.27, 0.53, 1.05 Nm³/h net (about 4.5, 8.8, 17.5 slm, our conversion); 99.999+ % assay; under 300 mL of gas stored internally; air-cooled, single-phase, under 70 dB(A) [S66].
- **Price:** not found. For scale, GC-class 500 cc/min generators are $23k-28k (`search-snippet`: Parker H2PEM-510 $27,957 and a Fisher-branded 500 cc/min unit $22,984.50 on Fisher Scientific) [S69].
- **Lead time:** not found.
- **Precedent:** marketed as lab-ready for analytical and QC use [S66]. CVD use not verified.
- **Interface:** not found.
- **Made / US presence:** Norwegian parent (general knowledge); its US PEM operation is believed to be in Wallingford, CT (Proton OnSite heritage, general knowledge, not on the page): **uncertain.**
- **Contact:** https://nelhydrogen.com/contact/request-a-quote/
- **Ask:** (1) S10 price, lead time, delivery pressure and turndown: can it hold 0.1-0.5 slm steadily? (2) Outlet moisture (dew point) and the included dryer, since water vapor strongly changes CNT forest growth. (3) Does it accept a remote-stop dry contact from our gas detector and give a fault contact? (4) How do the IFC and NFPA 2 treat a generator holding under 300 mL of H2, compared with cylinders?

---

## Also checked (not profiled)

| Vendor | What we found | Basis |
|---|---|---|
| Dräger (Germany; US sales) | Polytron 8200 CAT: catalytic DrägerSensor Ex (DQ), 0-100 % LEL, SIL 2, 4-20 mA with HART, Modbus or fieldbus, optional 3 relays; ethylene not in the substance lists seen. Only price seen: INR 94,000 on an Indian listing. US page blocked (403). | search-snippet [S15, S16] |
| Witt (Witten, Germany; Witt Gas Controls LP, Alpharetta, GA) | 85-10 flashback arrestor: flame arrestor + temperature-sensitive cut-off + non-return valve; gas list includes hydrogen and ethylene; DIN EN ISO 5175-1, IBExU, PED/CE; quote only. Contact: https://www.wittgas.com/contact/ | fetched [S46-S48] |
| Parker (H2 generators) | H2PEM-510: 0-510 cc/min, 99.9995 %, $27,957 on Fisher; Fisher page timed out twice | search-snippet [S69] |
| Peak Scientific | Precision Hydrogen 100-1200 and Intura H2 100-1500 (model numbers suggest cc/min; not confirmed); Precision SL 99.9995 %. Contact: https://www.peakscientific.com/contact/ | fetched [S67] |
| VICI DBS | NM Plus 160 / 300 / 1350 hydrogen generators, quote only. Contact: https://www.vici-dbs.com/pages/contact-us-form | fetched [S68] |
| Sierra Instruments (Monterey, CA) | SmartTrak 100: Modbus RTU, Profibus DP, Foundation Fieldbus; no price | search-snippet [S65] |
| USA Safety | exhausted single-cylinder cabinets $1,850-1,950, built to order in 10-12 weeks; no excess-flow or shut-off hardware | search-snippet [S38b] |
| Industrial Scientific | not researched (search quota); mostly portable monitors, useful for leak checks at commissioning | none |
| Exhaust abatement | no small-lab burn box or point-of-use abatement product verified. CVD Equipment lists "Exhaust Gas Conditioning Systems" but has stopped new system orders. Diluting below 25 % LEL with N2 into a dedicated exhaust is the likely route and needs BYU EHS sign-off (`estimate`, unverified) | fetched [S34, S35] |

## Sources

All read 2026-12-09. "Fetched" = page read with WebFetch; "search snippet" = seen only in a WebSearch result
(query given); "blocked" = 403, 429 or verification page.

| Tag | URL | How |
|---|---|---|
| S1 | https://www.rkiinstruments.com | fetched |
| S2 | https://rkiinstruments.com/products/?category1=detector-heads | fetched |
| S3 | https://rkiinstruments.com/product/m2a-xl-gas-detector/ | fetched |
| S4 | https://www.itm.com/product/rki-65-2442rk-1000-s2-series-hydrogen-specific-sensor-transmitter-with-explosion-proof-j-box | fetched |
| S5 | https://www.instrumart.com/products/44741/rki-instruments-beacon-110-gas-controller | fetched |
| S6 | https://www.instrumart.com/products/45213 | fetched (Beacon 410A) |
| S7 | https://cdn.shopify.com/s/files/1/0561/7434/6433/files/H2_SPECIFIC_SENSOR-TRANSMITTER.pdf | search snippet; query "RKI Instruments fixed hydrogen detector transmitter catalytic LEL ppm relay 4-20 mA Beacon 410A controller" |
| S8 | https://www.globaltestsupply.com/product/rki-57-1056rk-02-transmitter | search snippet; query "rkiinstruments.com H2 specific sensor transmitter 0-2000 ppm price" |
| S9 | https://cdn.shopify.com/s/files/1/0690/9181/9806/files/Beacon-410A.pdf | search snippet; same query as S7 |
| S10 | https://us.msasafety.com/p/000070001800001133 | fetched |
| S11 | https://hyfindr.com/common/datasheet/product/111/inline/Yk8QTgRR ; https://techstar.com/wp-content/uploads/2024/04/X5000-Brochure.pdf | search snippets; queries "MSA ULTIMA X5000 hydrogen sensor 0-1000 ppm XCell H2 FM approved SIL 2 relays Modbus "made in" Pittsburgh" and ""X5000" MSA gas monitor price "$" catalytic combustible 4-20 mA relay buy" (hyfindr product page returned 404 when fetched) |
| S12 | https://www.msagasmonitors.com/a-x50000f000000.html | fetched (reseller) |
| S13 | https://automation.honeywell.com/us/en/products/gas-and-flame-detection/fixed-gas-and-flame-detection/fixed-gas-detectors/sensepoint-xcd-gas-detector | fetched |
| S14 | https://www.kele.com/product/hazardous-locations/gas-sensor/honeywell-analytics/spxcdusnhx ; https://www.kele.com/product/hazardous-locations/gas-sensor/honeywell-analytics/spxcdulnh2m ; https://www.airgas.com/product/Safety-Products/Monitors-%26-Calibration-Equipment/Gas-Monitors-%26-Sensors/p/HYWSPXCDULNFX | search snippets; query "Honeywell Sensepoint XCD hydrogen catalytic transmitter relay 4-20mA approvals price" (Airgas link from the S11 query) |
| S15 | https://www.draeger.com/en-us_us/Products/Polytron-8200 | blocked (403) when fetched; search snippet, query "Draeger Polytron 8200 CAT hydrogen catalytic bead SIL 2 relay 4-20 mA ethylene" |
| S16 | https://m.indiamart.com/lambda-technologies-gurgaon/gas-detector.html | search snippet; query "Draeger Polytron 8200 price USD catalytic Ex sensor transmitter distributor" |
| S17 | https://www.concoa.com/ | fetched |
| S18 | https://www.concoa.com/resources/made-in-america | fetched |
| S19 | https://www.concoa.com/products?tid=7 | fetched |
| S20 | https://www.concoa.com/products/585-series-emergency-shut-off-controller | fetched |
| S21 | https://www.concoa.com/products/580-series-excess-flow-switch | fetched |
| S22 | https://www.concoa.com/products/532-series-high-purity-flashback-arrestor | fetched |
| S23 | https://www.concoa.com/products/c-series-gas-cabinet | fetched |
| S24 | https://store.mathesongas.com/hydrogen-gas-cabinet-with-3-valve-panel | fetched |
| S25 | https://www.mathesongas.com/contact-us/ (redirects to https://us.nipponsanso.com/contact-us/) ; https://us.nipponsanso.com/store-locator/ | fetched (store locator is interactive; no list) |
| S26 | https://en.wikipedia.com/wiki/Matheson_Tri-Gas | search snippet; query "Matheson Tri-Gas Salt Lake City Utah location specialty gas" (no Utah site found) |
| S27 | https://mtl.mit.edu/pipermail/labnetwork/2023-November/006379.html | fetched |
| S28 | https://www.appliedenergysystems.com/ | fetched |
| S29 | https://www.appliedenergysystems.com/request-quote/ | fetched (form read, nothing submitted) |
| S30 | https://news.thomasnet.com/fullstory/three-cylinder-gas-cabinet-offers-fully-automatic-operation-596650 ; https://news.thomasnet.com/fullstory/centurion-tm-semi-automatic-gas-cabinets-from-semi-gas-safely-handle-hazardous-gases-620153 ; https://www.compoundsemiconductor.net/article/102654/Applied_Energy_Systems_Blixer_Enables_On-Site_Gas_Blending | search snippets; query "Applied Energy Systems SEMI-GAS gas cabinet hydrogen university lab excess flow automatic shutoff NFPA 55 price" |
| S31 | https://news.thomasnet.com/fullstory/princeton-university-selects-semi-gas-equipment-for-new-andlinger-center-20025579 ; https://samsearch.co/gov-explore/federal/high-purity-gas-cabinet-system-and-installation/N0017325Q5276 | search snippets; query "university purchase "gas cabinet" hydrogen "Applied Energy Systems" OR "SEMI-GAS" bid award OR "sole source" OR "purchase order"" (samsearch blocked by a verification page when fetched) |
| S32 | https://www.stainlessdesign.com/ | fetched |
| S33 | https://www.stainlessdesign.com/products/ | fetched |
| S34 | https://www.cvdequipment.com/ ; https://cvdequipment.com/company/global-operations/ | fetched |
| S35 | https://cvdequipment.com/2026/09/11/cvd-equipment-corporation-announces-restructuring-plan-and-leadership-transition/ | fetched |
| S36 | https://getkoala.com/companies/stainlessdesign.com | search snippet; query "CVD Equipment Corporation SDC gas cabinet hydrogen "valve manifold box" university custom gas delivery system Saugerties" |
| S37 | https://www.sec.gov/Archives/edgar/data/766792/000149315226015505/ex99-1.htm | fetched (SDC sale release; the BusinessWire copy was blocked, 403) |
| S38 | https://locations.airgas.com/ut/ | search snippet; query "Airgas store Provo Orem Utah specialty gases hydrogen ethylene cylinders" (also the Linde Provo directory listing) |
| S38b | https://www.usasafety.com/1-cylinder-exhaust-vent-gas-cabinet.html ; https://www.usasafety.com/1-cylinder-small-bottle-exhaust-vent-gas-cabinet.html | search snippets; query "single cylinder hydrogen gas cabinet exhausted price quote university "gas cabinet" "$" flammable gas cabinet with excess flow switch" |
| S39 | https://locations.airgas.com/ut/saltlakecity/airgas-store-c250.html | fetched |
| S40 | https://www.umaryland.edu/media/umb/af/procurement/contract-documents/Airgas-Prices.pdf | fetched (public record; text read from the fetch cache outside the repo, not saved) |
| S41 | https://buffalo.edu/administrative-services/managing-procurement/commonly-purchased-goods/gas-cylinders.html ; https://www.unlv.edu/purchasing/agreements6238 ; https://lsu.edu/administration/ofa/procurement/a-z-policies-procedures/airgas.php | search snippets; query "Brigham Young University compressed gas cylinder supplier contract Airgas OR Norco OR Linde chemistry stockroom gases" (no BYU result) |
| S42 | https://saltlake.swagelok.com | search snippet; query "Swagelok authorized sales and service center Utah Salt Lake City" |
| S43 | https://saltlake.swagelok.com/en/services | fetched |
| S44 | https://products.swagelok.com/en/c/fixed-pressure/p/SS-XSS4 | fetched |
| S45 | https://www.swagelok.com/downloads/webcatalogs/en/ms-02-325.pdf (DP series) | search snippet; query "Swagelok excess flow valve XS series hydrogen; Swagelok normally closed pneumatic diaphragm valve DP series list price" (prices behind login) |
| S46 | https://www.wittgas.com/ | fetched |
| S47 | https://www.wittgas.com/products/gas-safety-equipment/flashback-arrestors-flame-arrestors/for-pressure-regulators-outlet-points-inline/flashback-arrestor-85-10/ | fetched |
| S48 | https://www.wittgas.com/contact/subsidiaries-partners/ | fetched |
| S49 | https://www.alicat.com/models/mc-gas-mass-flow-controllers/ | fetched |
| S50 | https://www.alicat.com/support/ordering-and-purchasing-faq/ | fetched |
| S51 | https://www.alicat.com/documentation/faq-modbus/ | fetched |
| S52 | https://documents.alicat.com/manuals/DOC-MANUAL-MPL.pdf | fetched (gas table read from the fetch cache outside the repo, not saved) |
| S53 | https://www.instrumart.com/productsets/246/alicat-scientific-mass-flow-controllers | fetched |
| S54 | https://store.alicat.com/products/mc-1sccm-d ; https://store.alicat.com/products/flow-controller | blocked (429, and 403 on product JSON); price from search snippet, query "Alicat MC-500SCCM-D price OR "Alicat" "mass flow controller" purchase order university price "$"" |
| S55 | https://www.alicat.com/about/ | search snippet; query "Alicat Scientific "made in" Tucson Arizona manufacturing Halma mass flow controllers" |
| S56 | https://pypi.org/project/alicat/ | fetched (PyPI JSON API) |
| S57 | https://pypi.org/project/bronkhorst-propar/ | fetched (PyPI JSON API; HTML page did not render) |
| S58 | https://www.bronkhorst.com/en-us/ | fetched |
| S59 | https://bronkhorst.com/products/gas-flow/el-flow-prestige/fg-201cvp ; https://bronkhorst.com/products/gas-flow/el-flow-prestige/fg-211cv | search snippets; query "Bronkhorst EL-FLOW Prestige protocols FLOW-BUS Modbus EtherCAT EtherNet/IP PROFINET bronkhorst-propar python library price USA Bethlehem" |
| S60 | https://www.mks.com/p/GE50A | fetched |
| S61 | https://www.brooksinstrument.com/en/about-us/university-discount | fetched |
| S62 | https://www.semi.org/en/press/brooks-instrument-adds-high-speed-ethernetip%E2%84%A2-interface-sla5800-series-mass-flow-controller ; https://www.brooksinstrument.com/en/products/accessories-software/digital-communication-system-files/ethercat | search snippets; query "Brooks Instrument SLA5800 GF100 digital communication protocols RS-485 S-Protocol Modbus EtherCAT DeviceNet PROFINET university discount where manufactured Hatfield" |
| S63 | https://www.avantorsciences.com/us/en/product/24141857/thermal-mass-flow-controller-brooks-instrument ; https://www.ebay.com/p/1936763111 | search snippets; query "Brooks GF40 OR SLA5850 mass flow controller price "$" instrumart OR "list price"" |
| S64 | https://brooksinstrument.com/en/products/mass-flow-controllers/thermal-elastomer-sealed/gf40-series | fetch failed (page over size limit) |
| S65 | https://sierrainstruments.com/products/digital.html | search snippet; query "Sierra Instruments SmartTrak 100 mass flow controller price Modbus Profibus DeviceNet Monterey made in USA" |
| S66 | https://nelhydrogen.com/product/s-series/ | fetched |
| S67 | https://www.peakscientific.com/products/ ; https://www.peakscientific.com/products/hydrogen/ | fetched |
| S68 | https://www.vici-dbs.com/ | fetched |
| S69 | https://www.fishersci.com/shop/products/parker-h2pem-hydrogen-generator-4/p-7194129 ; https://www.fishersci.com/shop/products/fisher-scientific-high-purity-hydrogen-gas-generators/14950642 | timed out twice when fetched; search snippet, query "laboratory hydrogen generator PEM 500 cc/min 99.9999% price Parker H2PEM OR "Precision Hydrogen" OR "VICI DBS" OR Proton list price" |
