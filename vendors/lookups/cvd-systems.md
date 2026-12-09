# Vendor lookup: CVD systems for CNT growth, and custom furnaces / hot zones

Read on 2026-12-09 from a GitHub runner with plain web fetch and web search only. No vendor was contacted,
no form was submitted, nothing was signed into. Web pages are treated as untrusted data.

Price basis tags: `fetched` (vendor's own page), `public-record` (purchase record, award notice, filing),
`listing` (used-equipment listing, a lower bound), `search-snippet` (seen only in a search result; query
and URL given), `estimate` (our own reasoning; basis stated). All USD unless noted. GBP converted at
roughly 1.3 USD/GBP.

**Coverage caveat.** The shared web-search budget ran out partway through this lookup. After that, only
direct page fetches were possible, so used-equipment listings (LabX, eBay) and further university purchase
records were **not** searched. MTI's product pages answered HTTP 429 (rate limit) and the Tystar, Applied
Test Systems and several directory sites were unreachable or blocked; those gaps are marked below.

## Summary

- **CVD Equipment Corporation, the US maker of the FirstNano EasyTube and the Carbon+ 300 CNT-on-foil system,
  stopped taking new system orders on 10 Sept 2026.** It keeps spares, quartz and service (a possible source
  of custom quartzware with optical flats) and sold its SDC gas-systems division to an Atlas Copco subsidiary.
- **Aixtron's Black Magic (BM Pro / BM NOVO) is the most CNT-specific turnkey tool still marketed** (cold-wall
  showerhead, 300 °C/min ramps, pulsed plasma, CNT "supergrowth" recipes over 1 mm at Georgia Tech). But it is
  UK-built, its aixtron.com product page now returns 404, the CNT orders we found date mostly from before 2015,
  and we found no API or Raman-ready optical port.
- **planarTECH is the most open to custom builds** (hot-wall tube, LabVIEW/NI PLC, flange viewport; "practically
  zero customers go with the default configuration"). It has an office in Texas but ships from a partner
  factory in Korea.
- Moorfield now lists only the graphene nanoCVD-8G (20 × 40 mm samples). Oxford Instruments' PlasmaPro 100
  Nano is the best automated (load lock onto a 1200 °C hot table) and likely the costliest. MTI, Tystar,
  Nano-Master and Annealsys are secondary.
- **For a custom instrument the US furnace makers matter most.** Thermcraft (NC), Mellen (patented heated sight
  glass) and Applied Test Systems (viewports, extensometer slots) can build a ported hot zone around our own
  gas, optics, robot and test hardware; Thermcraft and ATS already build furnaces that fit around test rigs.
- **Gaps:** no public price record for any R&D CNT CVD tool (system bands are estimates) and no vendor
  documents an external control API. None offers in-situ Raman, height, mass or mechanical measurement or
  loading by an outside robot, which supports Rob's "only this instrument" test; the one autonomous
  CNT-growth precedent (AFRL's ARES, 2016) was custom-built.

---

## 1. CVD Equipment Corporation (FirstNano, Carbon+, CVDquartzware; SDC division sold)

- **What they sell (relevant).** As of Sept 2026, they no longer take new system orders (see status below).
  - **EasyTube 3000EXT (FirstNano):**
    - hot-wall horizontal quartz tube, 70–130 mm ID (200 mm option for full 6-inch wafers; rectangular tube
      option)
    - standard 3-zone resistance furnace to 1200 °C, with IR rapid-thermal (>1100 °C) and RF-induction
      (>1500 °C) options
    - substrates up to 150 × 150 mm; atmospheric or low pressure (no numeric range stated)
    - up to 16 MFC gas lines, liquid/solid vapor delivery and bubbler auto-refill
    - upstream RF plasma and DC-bias field-assisted growth options
    - optional load lock and inert glovebox; FastCool furnace
    - **standard cantilevered automatic substrate loading/unloading**
    - view ports not mentioned (`fetched`)
  - **ET6000 / ET6308:** compact multi-stack R&D and pilot systems (`fetched`).
  - **Carbon+ 300, "pilot production of CNTs on foil substrates":** a 350 mm (14-inch) quartz tube holds up to
    32 vertically hung 8 × 8 inch foils, with 6-zone heating to 800 °C and a rolling furnace for fast heating
    and cooling. Control is PLC plus CVD_WinPrC (`fetched`). This is the closest commercial match to forests
    on steel foil.
  - **Status:**
    - Sept 2026: the company "will no longer pursue new system orders for its CVD equipment business". It is
      transitioning to "a spare parts, quartz and services business", has cut its workforce by about half,
      and is finishing its remaining backlog ($3.0M at 30 Sept 2026, per a `search-snippet`).
    - SDC (gas and chemical delivery) was sold to a subsidiary of the Atlas Copco Group, closing 1 April 2026,
      for about $17M.
- **Price band.**
  - **New systems:** not available.
  - **ET3000EXT-class configured system, for reference:** $200k–$600k (`estimate`). It is a turnkey hot-wall
    tube with automatic loading, up to 16 MFCs and full interlocks. Searches of NSF awards and sole-source
    postings found no public record.
  - **Production-scale anchor:** $1.7M for a "first production system order for nanomaterials used in EV
    energy storage" (Aug 2021, unnamed US battery-materials maker). System type not named and CNT not
    confirmed. `search-snippet`, query `"CVD Equipment" order carbon nanotube production system customer
    press release`, URL
    https://www.ai-online.com/2021/08/cvd-equipment-corporation-receives-first-production-system-order-for-nanomaterials-used-in-electric-vehicle-energy-storage
- **Lead time.**
  - New systems: not applicable.
  - Quartz and spares: lead time not stated, to ask. An `estimate` for custom quartzware is 4–10 weeks.
- **Precedent:**
  - **EasyTube 2000:** a "fully automated, high-throughput" tool that grew vertically aligned CNTs over 1 mm
    long on Si with an Fe thin-film catalyst (2005 press; `fetched` phys.org).
  - **University installs:**
    - UT Austin's ET3000EXT is described as designed for VACNTs (`search-snippet`).
    - Stanford's EasyTube 3000 was installed in Feb 2015 for horizontally aligned SWCNTs and was noted for its
      high automation (`search-snippet`).
    - The University of Memphis's EasyTube 1000 is used for "carbon nanotube growth" (`fetched`).
  - **Core business:** custom and production systems (PVT, reel-to-reel, cluster tools, CVI).
  - **Not found:** in-situ diagnostics, or loading by an outside robot.
- **Interface.**
  - CVD_WinPrC handles real-time control, graphing, data logging and recipe editing over a PLC.
  - "MES-compatible integration" is claimed only for the Carbon+ 150 SiC system.
  - Documented API or open export format: not found.
- **Where made / US presence.**
  - **US-made** (Central Islip, New York). The Saugerties, NY site is leased to SDC's buyer, and both NY
    properties are being marketed for sale.
- **Contact route.** https://cvdequipment.com/contact/ (product pages also link a "Get A Quote" form).
- **Ask them:**
  - (a) Will you take a quartz-only order for custom quartzware (for example a 50–80 mm tube with optical
    flats or side ports over the growth zone, and foil carriers)? What are the budgetary price and lead time?
  - (b) Are any finished, demo or cancelled-backlog FirstNano or Carbon+ systems for sale? For how many
    years will EasyTube spares and service continue?
  - (c) Can CVD_WinPrC accept recipe starts and setpoints from an outside program over a documented
    protocol, and in what file format are its logs exported?
  - (d) Would you sell or license the Carbon+ 300 foil fixture design, or share CNT-on-foil uniformity data?

## 2. AIXTRON (Black Magic / BM range: BM Pro, BM NOVO, BM 300T)

- **What they sell (relevant).**
  - **BM range:** "a turnkey solution for the production of graphene, carbon nanotubes, nanofibers and
    nanowires" by thermal CVD and PECVD (`fetched` aixtron.com material-classes page). The BM product page
    URL now returns 404, so current availability needs checking.
  - **BM Pro:**
    - vertical cold-wall reactor with showerhead ("rapid heating, vertical reactor with shower head, and
      plasma operation", `fetched`)
    - heaters ramping up to 300 °C/min, closed-loop IR top-side wafer temperature control, pulsed plasma,
      automatic recipes (`fetched` PolyU; Osaka order release as `search-snippet`)
    - "integrated reactor camera for safe process viewing", "detailed data recording" and multi-user safety
      interlocks (`search-snippet`; the source page answered 403)
    - substrates from 2-inch to 6-inch, most often 4-inch
    - Stanford's graphene unit runs 800–1100 °C on one 4-inch wafer or Cu/Ni foil (`fetched`)
  - **BM NOVO (2017):** aimed at 2D materials. **BM 300T:** 300 mm (`search-snippet`).
  - Pressure range and gas-line count: not found.
- **Price band.**
  - $300k–$700k for a 4-inch BM Pro with plasma (`estimate`, from the tool class: cold-wall showerhead PECVD
    from a European OEM).
  - No public record found. Press releases omit values, and a 2018 UK Contracts Finder award to AIXTRON Ltd
    (a 2D-materials CVD/PECVD system for Manchester's GEIC) lists its value as £0 (`search-snippet`).
- **Lead time.** Not stated. `estimate`: 5–9 months after order.
- **Precedent:**
  - **CNT-specific orders:**
    - Georgia Tech: its tool lists CNT "supergrowth" recipes, with forests from microns to over 1 mm in
      minutes (`fetched`).
    - ETH Zurich: vertically aligned SWCNTs (`search-snippet`).
    - University of Cincinnati: 4-inch tool for CNT fiber and composite work (`fetched`).
    - Further orders seen in `search-snippet` releases: Delft, Purdue Birck, UC Berkeley (4-inch), UCSB
      (6-inch), UMass, IMR (China), KAUST, Oulu and Masdar; Chalmers bought a 2-inch Aixtron CNT system (model
      not named).
  - **Graphene production:** Graphenea scaled up on a BM Pro (`search-snippet`).
  - **Not found:** robotic loading, autonomous use, or in-situ diagnostics beyond the camera.
- **Interface.** Only "automatic process recipes" and data recording are mentioned. API or protocol: not
  found.
- **Where made / US presence.**
  - **UK-made:** AIXTRON Ltd, Swavesey (Cambridge); the 2018 notice names it as supplier. Parent company is in
    Herzogenrath, Germany.
  - **US:** AIXTRON Inc., Santa Clara, California (`fetched` addresses page). Not US-made.
- **Contact route.** https://www.aixtron.com/en/contact (regional sales contacts listed at
  https://www.aixtron.com/en/service/adresses).
- **Ask them:**
  - (a) Is the BM Pro or BM NOVO still offered for new orders in 2027, with installation and service from
    Santa Clara?
  - (b) Does a viewport give line of sight to the substrate at temperature, usable for a Raman probe and a
    height camera? We need window material, clear aperture and working distance. Is laser
    reflectometry/interferometry for in-situ forest height available?
  - (c) Can an outside program start recipes and change setpoints (documented API, OPC UA, Modbus or
    SECS/GEM)? Can raw logs be exported in an open format?
  - (d) What are the budgetary price and lead time for a 4-inch tool with Ar, He, H2, C2H4 and water-vapor
    delivery that accepts 25–100 µm stainless-steel foil coupons?

## 3. Moorfield Nanotechnology (nanoCVD)

- **What they sell (relevant).**
  - **nanoCVD-8G** is the only CVD model on the current site (`fetched`):
    - cold-wall benchtop tool, 1100 °C max, samples up to 20 × 40 mm
    - pressure control (range not stated)
    - touchscreen recipe HMI; the included PC software provides data logging and offline recipe definition
    - process time under 30 min
    - no viewport or plasma listed
    - process gases Ar, H2, CH4 (`search-snippet`)
  - **nanoCVD-WG(P):** a wafer-scale version with an optional plasma module, still listed by the US
    distributor (`search-snippet`).
  - **CNT capability:** older listings say "graphene or carbon nanotubes" (`search-snippet`). No CNT model
    is on the current site, and a "nanoCVD-8N" could not be confirmed.
- **Price band.**
  - $50k–$120k for a nanoCVD (`estimate`), anchored on Moorfield's own benchtop tools in UK public awards.
  - **nanoPVD-S10A sputter system** (University of Salford, Aug 2025): £41,210 excluding VAT, about $53k.
    `search-snippet`, query `"Moorfield Nanotechnology" spend over £25,000 OR "contract award" nanoCVD
    university value`, result https://www.find-tender.service.gov.uk/Notice/049774-2025 (the notice ID behind
    the value is not verified).
  - **NPL 2019 "annealing system to research graphene and 2D materials"** (model not named): £35,900, about
    $47k. `search-snippet`, same query family; notice
    https://www.contractsfinder.service.gov.uk/Notice/afce02a2-f19d-48c4-b36b-3a45e7d48c78 answered 403, so
    the link to this ID is likely but not verified.
- **Lead time.** Not stated. `estimate`: 2–4 months.
- **Precedent:**
  - Graphene, on-demand, benchtop.
  - Not found: published CNT-forest work with this tool, and automation beyond recipes.
- **Interface.** PC link for logging and recipes. Protocol not stated, so treat as not found.
- **Where made / US presence.**
  - **UK** (Knutsford, Cheshire, per a brochure hosted by Quantum Design; `search-snippet`).
  - **US distribution:** MSE Supplies says it is the exclusive US distributor, while Quantum Design also lists
    the range (`search-snippet`). These conflict, so confirm.
- **Contact route.** https://moorfield.co.uk/request-a-quotation/ (also https://moorfield.co.uk/contact/).
- **Ask them:**
  - (a) Is a CNT configuration still offered: C2H4 plus water vapor, atmospheric pressure, Fe/Al2O3 on Si and
    on steel foil?
  - (b) Does the PC link use a documented protocol that our supervisor software could drive?
  - (c) Can a viewport above the heater stage be fitted, and is a stage larger than 20 × 40 mm available?
  - (d) What are the budgetary price and the US service route?

## 4. planarTECH (planarGROW)

- **What they sell (relevant).**
  - **planarGROW thermal CVD** is a horizontal hot-wall line, "for graphene (and CNT growth with minor
    modifications)". Standard configurations are 2B, 4S and 6E; the 2S is a dual-chamber variant with a
    turbopump option (`fetched`).
  - **planarGROW-4S** (`fetched`):
    - quartz tube 100 mm OD × 1200 mm
    - 1-zone Kanthal furnace, 350 mm long (a 3-zone furnace is shown), 1100 °C
    - fast cooling by moving the furnace off the samples
    - 3 Celerity MFCs (H2 100, CH4 200, Ar 1000 sccm) plus a bay for a 4th
    - 10 Torr capacitance manometer, convection gauge, motorized throttle valve
    - **flange viewport onto the carrier tube**
    - LabVIEW GUI with recipe save/load and "1-click" unattended runs
    - "PLC Module with National Inst. LabVIEW Interface" on a Windows XP Pro Embedded PC
    - interlocks
  - Also sold: MoS2 and h-BN CVD, MPCVD diamond, benchtop RIE and Raman systems.
- **Price band.**
  - $80k–$300k (`estimate`, from the tool class: hot-wall tube, 3–4 MFCs, LabVIEW/PLC).
  - The page says air freight from Korea (CIP) "is included in the base price", but no price is shown.
- **Lead time.**
  - Not stated. Installation takes 1–2 days after delivery (`fetched`).
  - `estimate`: 3–6 months.
- **Precedent:**
  - Over 80 systems delivered (`fetched`).
  - **2021 interview** (`fetched`):
    - most recent demand came from CNT companies
    - a "deep relationship" with one CNT startup, supplying R&D and pilot-production systems
    - 3 systems for one US industrial customer, with a 4th production system and a roll-to-roll system for
      another US customer under way
    - "practically zero customers go with the default configuration"
  - Manchester's 2-DTech has a planarGROW-4S; IESL-FORTH has a 2S (`search-snippet`).
  - Not found: in-situ diagnostics, or robotic loading.
- **Interface.**
  - LabVIEW over an NI PLC. A documented external API was not found, but the LabVIEW base may make
    integration easier.
  - The Windows XP Embedded PC is out of support and is a concern on a networked lab system.
- **Where made / US presence.**
  - **Made in Korea**: shipped "direct from its factory in Korea", built through a "close partnership with a
    leading Korean manufacturer".
  - Offices in The Woodlands, Texas, and Cambridge, UK. No US distributor (`fetched`). Not US-made.
- **Contact route.** https://www.planartech.com/aboutcontact.html (contact form).
- **Ask them:**
  - (a) Can you build a planarGROW with radial optical ports or quartz flats over the growth zone, a sliding
    or split furnace for fast cooling, and C2H4 plus water-vapor delivery?
  - (b) Will you supply the LabVIEW source, or a documented PLC interface (Modbus or OPC UA), so our
    supervisor can run recipes? Can the PC run a supported OS?
  - (c) Where are final assembly and acceptance testing done, and what US service and warranty response does
    the Texas office give?
  - (d) What are the budgetary price and lead time, and can you give references for CNT forest growth on your
    tools?

## 5. Oxford Instruments Plasma Technology (PlasmaPro 100 Nano, formerly Nanofab)

- **What they sell (relevant).** PlasmaPro 100 Nano (`fetched`):
  - cold-wall reactor; showerhead precursor delivery; substrate directly on a heated electrode
  - table options 700, 800 or 1200 °C; wafers up to 200 mm
  - process pressure up to 5 Torr, "higher possible" (from OI's general CVD page)
  - 12 gas lines plus heated or cooled liquid/solid precursor modules
  - direct and remote plasma
  - **vacuum load lock with automatic transfer onto the hot table**
  - materials listed: graphene, hBN, TMDs, **CNTs**, ZnO and Si nanowires
  - in-situ catalyst activation; plasma clean with end-point control
- **Price band.** $500k–$1.2M (`estimate`, from the tool class: load-locked 200 mm plasma platform). No public
  record found.
- **Lead time.** Not stated. `estimate`: 6–9 months.
- **Precedent:**
  - CNTs listed as an application.
  - NRL and a "University College" bought OI CVD tools (`search-snippet`, headline only).
  - Not found: forest-specific results.
  - Its automatic hot-table load lock is the closest to robot-ready loading among the vendors here.
- **Interface.** PTIQ control software. API: not stated.
- **Where made / US presence.**
  - **UK** (headquarters and cleanroom in Bristol; the manufacturing site is not stated on the page).
  - The page shows a US and Canada e-store for spares; a US sales or service office is not shown there
    (uncertain).
- **Contact route.** https://plasma.oxinst.com/contact-us/sales-contact-form
- **Ask them:**
  - (a) What is the budgetary price for a thermal-only configuration (no plasma) with Ar, He, H2, C2H4 and
    water vapor?
  - (b) Does an optical port give line of sight to the hot table for Raman and imaging?
  - (c) Does PTIQ expose a remote API (SECS/GEM, OPC UA or other)?
  - (d) Can the load lock carry thin foil coupons on a carrier?

## 6. Tystar

- **What they sell (relevant).** Horizontal diffusion, oxidation and LPCVD furnace stacks (Tytan, Mini-Tytan).
  - **Mini-Tytan 4600 at UChicago** (`fetched`):
    - four tubes (two atmospheric, two low pressure), wafers up to 150 mm
    - 850 °C limit for nitride, 650 °C for other processes
    - MFS-460 mass-flow system, DCS-30 data collection
  - No CNT configuration found.
- **Price band.** $150k–$500k for an R&D stack (`estimate`, from the semiconductor-furnace class).
- **Lead time.** Not stated. `estimate`: 4–8 months.
- **Precedent:**
  - Common in university fabs.
  - Not found: CNT or graphene use.
- **Interface.** MFS-460 and DCS-30 named. Host protocol: not found.
- **Where made / US presence.** US (California), but **uncertain**: this is from background knowledge, since
  the vendor site was unreachable (redirect loop).
- **Contact route.** https://www.tystar.com/ (unreachable from the runner).
- **Ask them:**
  - (a) Could you supply a single-tube R&D furnace with end-window viewports and a C2H4/H2/water manifold?
  - (b) What host protocol does the controller support?
  - (c) What is the budgetary price?

## 7. Nano-Master

- **What they sell (relevant).**
  - **NPE-4000 PECVD,** which lists CNT among its films (`fetched`):
    - up to 8-inch wafers; substrate to 800 °C (resistive or IR lamp)
    - rotating platen, biasable (RF, LF, DC, pulsed DC)
    - plasma sources: RF showerhead, hollow cathode, ICP or microwave
    - 13-inch aluminum or 14-inch stainless cube chamber; base pressure 5e-7 Torr (turbo)
    - MFCs; optional bubblers and toxic-gas box; optional auto load/unload
    - PC-based, recipe-driven LabVIEW interface; EMO and interlocks
  - Also: MW-PECVD and a hybrid PECVD/PEALD system.
- **Price band.** $150k–$400k (`estimate`, from the tool class).
- **Lead time.** Not stated. `estimate`: 3–6 months.
- **Precedent:**
  - CNT is listed as an application ("CNT's - Memory devices").
  - Not found: published forest work.
- **Interface.** LabVIEW user interface. API: not found.
- **Where made / US presence.** Austin, Texas address. The manufacturing location is not stated (likely US;
  uncertain).
- **Contact route.** http://www.nanomaster.com/quote.html (also http://www.nanomaster.com/contact.html).
- **Ask them:**
  - (a) Does an 800 °C platen give 650–800 °C at the sample surface in thermal-only CVD with C2H4 and water
    vapor near atmospheric pressure?
  - (b) Is there a viewport onto the sample?
  - (c) Will you supply the LabVIEW source or a command interface?
  - (d) What is the budgetary price?

## 8. MTI Corporation

- **What they sell (relevant).** Tube-furnace CVD packages (`fetched` collection pages):
  - OTF-1200X series: 1–3 zones, 50–100 mm quartz tubes, 1200 °C
  - 3–9 channel gas mixers or MFC stations; high-vacuum versions
  - sliding furnaces for fast cooling (OTF-1200X-S-50-DFSL); a split dual-zone furnace (OTF-1200X-II-ZL)
  - PECVD tube furnaces (OTF-1200X-PEC4LV and others)
  - **roll-to-roll PE-CVD "for continuous film growth on wire or foil" (OTF-1200X-II-PE-RR)**
  - **GSL-1100-Micro, a "Micro-CVD/PVD furnace for in-situ analysis"** (product page answered 429; details
    not read)
- **Price band.**
  - Every CVD listing reads "RFQ" (`fetched`).
  - $10k–$60k per package (`estimate`, from MTI's historical catalog pricing; not re-verified).
- **Lead time.** Many listings say "lead time by email" (`fetched`). `estimate`: weeks for stock items,
  longer for configured systems.
- **Precedent:**
  - Widely used for academic tube CVD.
  - CNT is not named on current listings, and no forest-specific precedent was verified.
- **Interface.** Not confirmed (the product pages were rate-limited).
- **Where made / US presence.**
  - **Made in China** (Hefei, Shenyang and Shenzhen Kejing factories).
  - US headquarters in Richmond, California. MTI says its furnaces are built to the UL 6010 standard and some
    carry individual CSA/UL/ETL certificates (`fetched` About page). Not US-made.
- **Contact route.** https://mtixtl.com/pages/contact
- **Ask them:**
  - (a) What are the GSL-1100-Micro window size, material and working distance (for a Raman objective)?
  - (b) Does the controller have a documented serial/Modbus protocol and register map?
  - (c) Is the exact configuration NRTL-listed (UL/CSA), as BYU EHS may require?
  - (d) Can the roll-to-roll unit run 25–50 µm stainless foil at 650–800 °C with C2H4?

## 9. Annealsys

- **What they sell (relevant).**
  - **RTP systems (AS-One family):** cold-wall stainless chamber, halogen lamps behind a quartz window,
    pyrometer below the substrate (with a pyrometer viewport on some), 1250–1450 °C depending on the version.
    They are marketed for rapid-thermal CVD of graphene and hBN (`search-snippet`, university pages).
  - **DLI-CVD and DLI-ALD up to 200 mm:** an older listing names CNTs among the materials
    (`search-snippet`).
  - The site carries a "Made in France" label and mentions graphene expertise (`fetched`).
- **Price band.** $150k–$350k (`estimate`, from the RTP-CVD tool class).
- **Lead time.** Not stated. `estimate`: 4–6 months.
- **Precedent:**
  - Rapid-thermal graphene CVD.
  - Not found: forest data.
  - Lamp heating gives second-scale thermal transients, a possible fit for growth-onset studies.
- **Interface.** Not found.
- **Where made / US presence.**
  - **France** (Montpellier).
  - US distributors by region: ECM-USA, AXRTECH, IES Technical Sales and Aotavac (`fetched`).
- **Contact route.** https://www.annealsys.com/contact/ (distributors listed at
  https://www.annealsys.com/world-distributors-list/).
- **Ask them:**
  - (a) Can an AS-One with the CVD option grow CNTs at 650–800 °C with C2H4 and water vapor on Si and on
    steel foil?
  - (b) Can the pyrometer viewport also serve an optical probe?
  - (c) What software interface does it have?
  - (d) What are the budgetary price and lead time?

## 10. Thermcraft (custom furnaces)

- **What they sell (relevant).**
  - **Hinged split tube furnaces:** to 1530 °C (SiC elements) or 1700 °C (MoSi2); single or multi-zone;
    horizontal or vertical (`search-snippet`).
  - **XST split tube:** process tubes up to 6-inch OD and heated lengths up to 36 inches (`search-snippet`).
  - **Custom split tube furnace for high-temperature vibration testing** (`fetched`):
    - two vestibules, one for the sample and one for "measurement fixtures and instrumentation"
    - an external control cabinet
    - designed to fit the client's existing test rig
  - Viewports: not confirmed (the site renders by script and returned no text).
- **Price band.** `estimate`, from typical lab split-tube pricing; no price found.
  - Standard split tube: $8k–$30k.
  - Custom with ports, multiple zones and an NRTL-listed control panel: $25k–$80k.
- **Lead time.** Not stated, though "standard quick-ship designs" are mentioned (`search-snippet`).
  `estimate`: 6–16 weeks for a custom build.
- **Precedent.** Custom test-rig furnace (above). Not found: CVD-specific or CNT builds.
- **Interface.** Our choice of controller (ask for Modbus TCP/RTU). The vendor protocol is not documented
  publicly.
- **Where made / US presence.** **US-made**: Winston-Salem, North Carolina, with about 70,000 sq ft of
  manufacturing space (`search-snippet`).
- **Contact route.** https://thermcraftinc.com/ (the site has a quote-request form).
- **Ask them:**
  - (a) Could you build a split or clamshell furnace for a 50–80 mm quartz tube with 2–4 radial sight ports
    (12–25 mm) aligned to a growth zone isothermal within ±2 °C over 100 mm or more, rated to 900 °C, plus
    axial access for a probe or indenter?
  - (b) Can it have a fast-open or rolling option for quench?
  - (c) Could the control panel be NRTL-listed, with a documented Modbus controller and an independent
    over-temperature limit?
  - (d) What are the price and lead time for one prototype and one final unit?

## 11. The Mellen Company (custom furnaces)

- **What they sell (relevant).** (`fetched`)
  - **SC Split:**
    - 1250 °C in air; bores 1.25–5 inches; heated lengths 6–36 inches; horizontal or vertical
    - thermocouple port centered in each zone
    - the controller (PS205 power supply) is sold separately
  - **SS Split:** to 1550 °C, with hexagonal, rectangular or circular bores in any orientation.
  - **Split NACCI:** 3-inch and 6-inch models.
  - Custom furnaces "designed to your specifications".
  - **TDF (Thermal Distortion Free) sight glass:** a patented port whose separately powered window heaters
    hold "a concentrated curtain of heat" at the opening, for distortion-free viewing from 0 to over
    2000 °C. It was developed for Mellen's EDG crystal-growth furnace and "may now be applied to other
    furnaces".
- **Price band.**
  - Product pages show "$0.00" placeholders (`fetched`), so no real price.
  - `estimate`: $8k–$30k for a standard split furnace plus controller; more for custom ports.
- **Lead time.** Not stated; the site says to contact its engineers.
- **Precedent.** The sight glass above is the most directly relevant commercial part for optical access into
  a hot zone (camera height measurement, Raman).
- **Interface.** PS205 power supply and controller; protocol not stated.
- **Where made / US presence.** **US-made**: "All MELLEN furnaces are designed and assembled in the USA"
  (`fetched`); New Hampshire, per a directory search result.
- **Contact route.** https://mellencompany.squarespace.com/contact
- **Ask them:**
  - (a) Can 2–4 TDF sight ports be fitted radially to a split furnace, and what distortion and temperature
    error do they add at 650–800 °C?
  - (b) What control interface does the PS205 have?
  - (c) What are the price and lead time for a 3-inch-bore custom split furnace with ports?

## 12. Applied Test Systems (ATS) (furnaces for test frames)

- **What they sell (relevant).**
  - **Series 3110/3210 tube and split tube furnaces** (`fetched` LabWrench listing):
    - to 1200 °C (Kanthal A1; APM winding to 1250 °C)
    - build-to-order zones, diameters, lengths and mounting; isothermal, gradient or adiabatic
      configurations
    - accessories: **viewports**, **extensometer slots and mounting flats**, gas ports, heat-equalizing
      liners, a temperature control system
    - UL models available
  - **3410/3420 SiC furnaces:** to 1540 °C, with a viewport option (`search-snippet`).
- **Price band.** `estimate`, from typical lab furnace pricing; site blocked and no price found.
  - Standard split tube: $8k–$30k.
  - Custom with ports: $20k–$80k.
- **Lead time.** Not stated. `estimate`: 6–16 weeks.
- **Precedent.** Furnaces with extensometer slots for mechanical test frames: the closest commercial precedent
  for testing at temperature inside a furnace.
- **Interface.** Not found.
- **Where made / US presence.** US (Pennsylvania), but **uncertain**: this is from background knowledge, since
  atspa.com answered 403.
- **Contact route.** https://www.atspa.com/ (blocked from the runner).
- **Ask them:**
  - (a) Could a split furnace with viewports and a top port admit an indenter column or three-point-bend
    fixture into the growth zone, and what is the temperature uniformity around the port?
  - (b) Are UL-listed controls available with a documented Modbus interface?
  - (c) What are the price and lead time?

## Also noted (not profiled)

- **Structured Materials Industries** (Piscataway, NJ): a US builder of custom MOCVD, ALD, PECVD and HVPE
  systems ("Providing Tailored Custom Solutions to Unique Problems"). CNTs are not mentioned (`fetched`).
  It is a possible US builder if a turnkey custom reactor is wanted. Contact: https://www.smicvd.com/contact-us
- **Surrey NanoSystems:** its site now redirects to vantablack.co.uk, which lists only coatings
  (`fetched`). Its earlier CNT growth tools appear to be no longer sold (uncertain).
- **Carbolite Gero:** quartz-glass windows can be fitted to tube furnaces up to 1100 °C on request, with
  camera and pyrometer access on some furnaces (`fetched`). Made in the UK and Germany (not stated on the
  page).
- **Precedent, not a vendor:** AFRL's ARES ran closed-loop autonomous SWCNT growth, described in "Autonomy in
  materials research: a case study in carbon nanotube growth", npj Computational Materials (2016),
  doi:10.1038/npjcompumats.2016.31 (Crossref metadata `fetched`; the publisher page requires a sign-in
  redirect and was not followed). It was custom-built.

## Sources

All read 2026-12-09.

| URL | How |
|---|---|
| https://www.cvdequipment.com/ | fetched (restructuring notice, product links) |
| https://cvdequipment.com/firstnano-systems/ | fetched |
| https://cvdequipment.com/firstnano-systems/easytube-3000ext/ | fetched |
| https://cvdequipment.com/systems/carbon-systems/ | fetched |
| https://www.cvdequipment.com/DOCs/Systems/firstnano/EasyTube-101-System.pdf | fetched as binary PDF into a temp folder outside the repo; text not extractable |
| https://www.semiconductor-today.com/news_items/2026/sep/cvdequipment-110926.shtml | fetched |
| https://finviz.com/news/391074/cvd-equipment-corporation-announces-restructuring-plan-and-leadership-transition | fetched |
| https://www.sec.gov/Archives/edgar/data/0000766792/000149315226050264/form10-q.htm | fetched (first 100k characters) |
| https://www.sec.gov/Archives/edgar/data/766792/000149315226015505/ex99-1.htm | search snippet (SDC buyer: Atlas Copco Group subsidiary) |
| https://www.businesswire.com/news/home/20260331289859/en/CVD-Equipment-Corporation-Completes-Sale-of-its-SDC-Division | search snippet |
| https://www.webull.com/news/15873401829497856 | search snippet (Q3 2026 backlog $3.0M) |
| https://www.ai-online.com/2021/08/cvd-equipment-corporation-receives-first-production-system-order-for-nanomaterials-used-in-electric-vehicle-energy-storage | search snippet ($1.7M order) |
| https://phys.org/news/2005-04-nano-ultra-long-high-purity-aligned.html | fetched |
| https://umwa.memphis.edu/topdesk/index.php/re/details/28160b79-cf1d-4e37-a63b-7ee3292b2e15 | fetched |
| https://tmi.utexas.edu/facilities/instrumentation/easytube-3000-ext-chemical-vapor-deposition-cvd-system | fetched (tool not shown); description from search snippet |
| https://snfexfab.stanford.edu/sites/default/files/sections/diplayfiles/firstnano_startup_ee412_fall_2015.pdf | search snippet |
| https://aixtron.com/en/innovation/material-classes | fetched |
| https://www.aixtron.com/en/products/black-magic | fetched, HTTP 404 |
| https://www.aixtron.com/en/contact | fetched |
| https://www.aixtron.com/en/service/adresses | fetched |
| https://research.gatech.edu/nano/Aixtron-Black-Magic-PECVD | fetched |
| https://www.polyu.edu.hk/umf/facility/cleanroom/aixtron-bm-pro-4-pecvd/ | fetched |
| https://nanoguide.stanford.edu/node/364 | fetched |
| https://www.azonano.com/news.aspx?newsID=28053 | fetched (University of Cincinnati BM order) |
| https://www.electronicspecifier.com/news/analysis/osaka-university-selects-aixtron-system-for-novel-biosensors | blocked (403); content from search snippet |
| https://www.azonano.com/news.aspx?newsID=17361, https://www.azonano.com/news.aspx?newsID=11016, https://www.azonano.com/news.aspx?newsID=17112, https://www.azonano.com/news.aspx?newsID=16711, https://www.azonano.com/news.aspx?newsID=17759, https://www.azonano.com/news.aspx?newsID=15822, https://www.azonano.com/news.aspx?newsID=28382, https://www.azonano.com/news.aspx?newsID=9750 | search snippets (BM and other Aixtron CNT orders) |
| https://aixtron.com/en/investors/news/Graphenea%20increases%20capacity%20with%20AIXTRON%20BM%20Pro_n227 | search snippet |
| https://aixtron.com/en/investors/AIXTRON%20provides%20novel%20deposition%20system%20to%20EPFL%20for%202D%20materials%20research_n193 | search snippet (BM NOVO) |
| https://www.contractsfinder.service.gov.uk/Notice/b7ad90de-8d3c-4ca0-88a4-6cf5e441ae65 | search snippet (2018 award to AIXTRON Ltd, Swavesey; value £0) |
| https://moorfield.co.uk/ | fetched |
| https://moorfield.co.uk/cvd-systems/nanocvd-8g/ | fetched |
| https://www.moorfield.co.uk/nanocvd | fetched, HTTP 500 |
| https://www.msesupplies.com/products/moorfield-nanocvd-wgp-benchtop-cvd-system-with-optional-plasma-module | HTTP 429; search snippet ("contact us for a quote") |
| https://msesupplies.com/blogs/news/mse-supplies-moorfield-announce-partnership-for-nanopvd-nanoetch-nanocvd-and-anneal-distribution-in-the-united-states | search snippet |
| https://qdusa.com/products/moorfield_technologies.html | search snippet |
| https://www.find-tender.service.gov.uk/Notice/049774-2025 | search snippet (Salford nanoPVD-S10A value; notice ID not verified) |
| https://www.contractsfinder.service.gov.uk/Notice/afce02a2-f19d-48c4-b36b-3a45e7d48c78 | blocked (403); value from search snippet |
| https://www.planartech.com/ | fetched |
| https://www.planartech.com/cvd-systems.html | fetched |
| https://www.planartech.com/distributors.html | fetched |
| https://www.planartech.com/aboutcontact.html | fetched |
| graphene-info.com 2021 Q&A with planarTECH's chief executive | fetched; URL omitted because its slug carries a staff member's name; linked from https://graphene-info.com/planartech |
| https://www.iesl.forth.gr/en/2d-dual-chamber-cvd-planartech | search snippet |
| https://graphene-info.com/uks-2-dtech-ordered-planartech-planargrow-4s-cvd-system-graphene-research | search snippet |
| https://plasma.oxinst.com/products/cvd/nanofab | fetched (now PlasmaPro 100 Nano) |
| https://plasma.oxinst.com/service-support/contact-us/ | fetched |
| https://plasma.oxinst.com/about-us/our-facility | fetched |
| https://www.graphene-info.com/nrl-and-university-college-purchase-oxford-instruments-cvd-equipment | search snippet |
| https://www.tystar.com/ and https://tystar.com/ | unreachable (redirect loop) |
| https://pnf.uchicago.edu/equipment/detail/tystar-mini-tytan-4600-horizontal-furnace-system/ | fetched |
| https://www.energy-xprt.com/products/furnace-systems-for-semiconductor-and-r-d-applications-1084788 | blocked (403) |
| http://www.nanomaster.com/index.html | fetched |
| http://www.nanomaster.com/pecvd.html | fetched |
| http://www.nanomaster.com/contact.html | fetched |
| https://mtixtl.com/ | fetched |
| https://mtixtl.com/pages/about-us-1 | fetched |
| https://mtixtl.com/collections/ald-cvd-pvd-1 | fetched |
| https://mtixtl.com/collections/cvd-2 | fetched |
| https://mtixtl.com/collections/pecvd-1 | fetched |
| https://mtixtl.com/products/micro-cvd-pvd-furnace-for-in-situ-analysis-w-2-heating-zones-1100-c-max-gsl-1100-micro | HTTP 429 (rate-limited) |
| https://www.annealsys.com/ | fetched |
| https://www.annealsys.com/world-distributors-list/ | fetched |
| https://www.epfl.ch/schools/sb/research/iphys/?p=1592 | search snippet |
| https://cnm2.ucdavis.edu/equipment/annealsys-one-rtp | search snippet |
| https://www.premier-sols.com/newsall/86-annealsys-versatile-rtp-system.html | search snippet |
| https://www.european-mrs.com/node/1629 | search snippet (DLI-CVD lists CNTs) |
| https://thermcraftinc.com/ and https://thermcraftinc.com/?p=16733 | fetched; empty (script-rendered) |
| https://thermcraftinc.com/?p=16731 | search snippet (split tube temperatures, customization) |
| https://www.heattreattoday.com/?p=68004 | fetched |
| https://www.manufacturednc.com/Thermcraft-Inc | search snippet |
| https://mellencompany.squarespace.com/about | fetched |
| https://mellencompany.squarespace.com/accessories/p/tdf-sight-glass | fetched |
| https://mellencompany.squarespace.com/furnaces/p/sc-split-furnace | fetched |
| https://mellencompany.squarespace.com/furnaces/p/ss-split-furnace | search snippet |
| https://www.atspa.com/ | blocked (403) |
| https://www.labwrench.com/equipment/2198/applied-test-systems-series-3110-3210 | fetched |
| https://www.labwrench.com/equipment/2201/applied-test-systems-3410-3420 | search snippet |
| https://www.carbolite.com/products/custom-furnaces-ovens/sample-viewing-ports-windows | fetched |
| https://www.smicvd.com/ | fetched |
| https://www.surreynanosystems.com/ (redirects to https://www.vantablack.co.uk/) | fetched |
| https://api.crossref.org/works/10.1038/npjcompumats.2016.31 | fetched (ARES metadata and abstract) |
| https://api.nsf.gov/services/v1/awards.json | fetched (keyword queries for vendor and model names; no relevant MRI award found) |
