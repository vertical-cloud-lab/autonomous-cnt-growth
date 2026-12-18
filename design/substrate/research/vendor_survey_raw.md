# Catalyst substrate vendor survey (raw)

Survey date: 2026-12-12. Web search and web fetch only; no vendor was contacted, no form was submitted, no
account was used. Stack of interest: Fe (0.5 to 2 nm; BYU uses 4 to 7 nm) on Al2O3 (about 10 nm; BYU uses
30 to 40 nm) on Si, coupons 15 x 15 or 20 x 20 mm cut from 100 mm wafers.

**Price basis codes used in the tables**

- **page**: read on the vendor's own page today (2026-12-12) through web fetch.
- **snippet**: taken from search-engine result text because the page itself was blocked or not opened. Not
  verified on the page; treat as unverified until a person reloads it.
- **estimate**: my own calculation, with the assumptions stated.
- **quote only**: the vendor publishes no price.

## Summary

**(a) Can Fe/Al2O3 catalyst-coated Si with a chosen Fe thickness of 0.5 to 2 nm be bought off the shelf?**
No. None of the vendors checked lists a stock Fe/Al2O3/Si (or Fe/Al2O3/SiO2/Si) catalyst substrate, with or
without a choice of Fe thickness. Vendors checked: MTI, University Wafer, MSE Supplies, Sigma-Aldrich,
Nanochemazone, NanoAndMore, Ted Pella, SPI Supplies, Platypus, Biolin, Alfa Chemistry, ACS Material,
Nanografi, Graphene Supermarket, Sil'tronix, Inseto and MicroChemicals. Three routes come close, all quote only:

- University Wafer has quoted 4-inch coated Si for CNT growth by CVD (stack Fe/Al2O3/SiO2/Si, reference no.
  215005), and its sputter list includes both Fe and Al2O3.
- SVM's line card lists both Fe and Al2O3 among its PVD and evaporated films.
- Rogue Valley Microdevices lists e-beam Al2O3 but not Fe.

Where a lower limit is published, it sits at or above the target range: Silson and MSE give "1-500 nm", and
the University of Iowa's e-beam lists a 5 nm minimum. A 0.5 to 1 nm Fe film therefore has to be agreed
explicitly with whoever deposits it, with witness pieces for thickness checks. What is sold off the shelf
is finished forests, not catalyst substrates:

- Sigma-Aldrich 901046 and 901051 (price not visible).
- Nanografi MWCNT arrays on Si, $706.42 per 1 cm², read on the page today.
- Alfa Chemistry and NanoLab arrays.

**(b) Does anyone sell thickness-gradient catalyst libraries?** No commercial product was found.
Gradient and combinatorial thin-film libraries exist only as capabilities:

- Research facilities: NREL high-throughput thin-film synthesis, and NIST combinatorial methods (mostly
  polymer gradients).
- A commercial program: Intermolecular, now part of EMD Electronics (Merck), whose high-throughput PVD
  platform is quote only and aimed at semiconductor materials.

In practice a gradient has to be made in-house or at a shared e-beam tool with a moving shutter or wedge
mask.

**(c) Cheapest credible route per coupon (estimate).** Bare 100 mm prime wafers cost $7.20 to $23.00 each
(University Wafer 25-pack from a snippet; RVM on the page). Deposition is e-beam Al2O3 then Fe in one
pump-down at a shared cleanroom. The nearest published rates are Utah Nanofab's, July 2026: e-beam
$120.12/h off-campus academic, dicing saw $104.72/h, staff $115.50/h. BYU IML's rates were not found.

Assumptions (all estimates): 3 h of tool time per deposition run, 6 wafers per run, 20 to 30 min of saw time
per wafer, and 10 to 12 coupons of 20 x 20 mm or 21 to 24 coupons of 15 x 15 mm per 100 mm wafer. The
coupon counts come from my geometry check with a 0.1 mm kerf, the SEMI flat and 0 to 5 mm edge exclusion;
Ted Pella states about 10 per wafer for 20 x 20 mm.

| Route (estimate) | Per wafer | Per 20 x 20 mm coupon | Per 15 x 15 mm coupon |
|---|---|---|---|
| A. Self-run e-beam at Utah (off-campus academic), scribe and cleave in own lab | $67 to $83 | $5.6 to $8.3 | $2.8 to $4.0 |
| B. Self-run e-beam and self-run dicing saw at Utah | $102 to $135 | $8.5 to $13.5 | $4.3 to $6.4 |
| C. Staff-run (mail-in) e-beam and dicing at Utah | $214 to $251 | $18 to $25 | $9 to $12 |
| K. Self-run at KU Nanofab ($28/h e-beam, $48 per dicer use; travel excluded) | $69 to $85 | $5.8 to $8.5 | $2.9 to $4.0 |
| Commercial dicing only (Spectrogon, $647 per 100 mm Si wafer) | dicing alone $647 | $54 to $65 | $27 to $31 |

One-time costs add about $600 (estimate): Utah's $231 off-campus academic setup fee, plus source material and
a liner if the facility does not stock Fe and Al2O3 (Fe 25 g $88, Al2O3 100 g $117.61, alumina liner $164).
Spread over 25 wafers that is about $24 per wafer, or about $2 per 20 mm coupon. Route A is the cheapest
credible route, at roughly $6 to $9 per 20 x 20 mm coupon and $3 to $4 per 15 x 15 mm coupon including the
catalyst. BYU's own IML at internal rates may be cheaper still, but its rates are not public.

For comparison, bare pre-cut Ted Pella 20 x 20 mm chips (16004) work out to $12.94 per chip before any
catalyst.

## 1. Ready-made catalyst substrates (and the nearest things that are sold)

| Vendor | Product | Exact spec | Price | Basis | Price date | Lead time | Min. order | URL | Note |
|---|---|---|---|---|---|---|---|---|---|
| University Wafer | Custom Al2O3 / Fe coated Si for CNT research | 4-inch coated Si for CNT growth by CVD, described as a prior classroom request; stack named Fe/Al2O3/SiO2/Si; reference no. 215005 | quote only | page | 2026-12-12 | not stated | not stated | https://universitywafer.com/al2o3.html | Only vendor found that has quoted this stack. Its sputter list includes Fe and Al2O3 (see section 2) |
| University Wafer | Substrates for carbon nanotube research | Bare Si, SiO2/Si, thermal oxide, quartz, sapphire; past RFQs include 4-inch wafers diced into 16 x 16 mm (ref. 93970) | quote only | page | 2026-12-12 | not stated | not stated | https://universitywafer.com/nanotubes.html | No catalyst-coated stock item |
| MTI Corporation | Closest stock item: Ni(111) film 100 nm on Si(100) P/B, 10 x 10 x 0.5 mm, SSP | 100 nm Ni; 1 to 20 ohm-cm | $98.00 (Ni on SiO2/Si 10 x 10 mm: $39.95) | snippet | 2026-12-12 | not stated | not stated | https://mtixtl.com/products/nickel-111-film-100nm-coated-si-wafer-100-p-boron-10x10x0-5mmssp-r-1-20-ohm-cm | MTI sells metal-film chips (Ni, Cu/Ta) but no Fe or Al2O3 catalyst chip was found. Site returned 429 to the fetcher |
| MSE Supplies | No catalyst substrate found | n/a | n/a | snippet | 2026-12-12 | n/a | n/a | n/a | Offers custom e-beam coating (section 2). Site returned 429 |
| Sigma-Aldrich | 901046 Carbon nanotube forest, vertically aligned on Si substrate | MWCNT 10 to 40 nm diameter x 1.0 +/- 0.5 mm tall on 10 x 20 mm Si; CVD; drawable; 98 % carbon as CNT. 901051: same, 0.5 +/- 0.1 mm | not visible | snippet | 2026-12-12 | not visible | not visible | https://www.sigmaaldrich.com/US/en/product/aldrich/901046 | Finished forest (a reference or control sample), not a growth substrate. Site timed out |
| Nanografi | Multi Walled Carbon Nanotubes Array on Monocrystal Silicon, Height 95 um (NG01SC0201) | 1 cm²; also 180 um (NG01SC0202) and 960 um (NG01SC0203); SWCNT arrays on Si $1,180.96 to $1,299.59 | $706.42 (EUR 655) | page | 2026-12-12 | not stated | 1 cm² | https://shop.nanografi.com/carbon-nanotubes/multi-walled-carbon-nanotubes-array-on-monocrystal-silicon-height-95-m/ | Finished forest; catalyst stack not stated |
| Alfa Chemistry | Carbon Nanotube Array, Multi-walled (vertically aligned on Si substrate) | PECVD with a Ni catalyst particle at the tube tip; a 1.0 mm tall variant is listed | quote only | snippet | 2026-12-12 | n/a | n/a | https://nanowerk.com/nanocatalog/nanomaterials/MWCNT/details/7888 | Third-party catalog entry; Alfa Chemistry's own page not found. Finished forest |
| NanoLab Inc. | Aligned CNT arrays on Si | PECVD from sputtered Ni on a Cr buffer; stock item 976A, 10 x 10 mm | $425 (stock list last updated May 2013) | snippet | 2013 | n/a | n/a | https://nano-lab.com/cntarrays.html | Dated; finished arrays, not catalyst substrates |
| ACS Material | Carbon Series (68 products) | Powders, sponges and paper; no VACNT on Si, no catalyst substrate | n/a | page | 2026-12-12 | n/a | n/a | https://www.acsmaterial.com/materials/carbon-series.html | Category page checked; nothing matching |
| Nanochemazone | Coated silicon wafers | Au, Ag, Pt, Cr, Ti, SiN, Al coatings, 20 to 300 nm; no Fe or Al2O3 catalyst stack | not read | snippet | 2026-12-12 | n/a | n/a | https://www.nanochemazone.com/product/coated-silicon-wafer/ | Site returned 403 |
| Platypus Technologies | AU.1000.SL0 gold-coated Si wafer | 100 nm Au with Ti adhesion on 100 mm prime Si, 525 um | about $363.95 via MSE Supplies (price text garbled in snippet) | snippet | 2026-12-12 | n/a | 1 | https://www.msesupplies.com/en-gb/products/platypus-silicon-wafer-coated-with-gold-100-nm-au-pack-of-1 | Gold only; shows the price level of a stock metal-coated 100 mm wafer |
| Biolin Scientific (QSense) | QSX 309 aluminum oxide QCM-D sensor | Al2O3 top coat on a quartz crystal; max 150 C | quote only | snippet | 2026-12-12 | n/a | box of 5 | https://store.nanoscience.com/products/aluminum-oxide-qsensors-qsx-309-box-of-5/ | Unusable at CVD temperatures |
| Ted Pella, SPI Supplies, NanoAndMore | Bare Si chips and wafers only | see section 4 | n/a | page | 2026-12-12 | n/a | n/a | see section 4 | No catalyst-coated product |
| Sil'tronix ST (France) | LPCVD low-stress SiN layers | up to 1.3 um, both sides | quote only | snippet | 2026-12-12 | n/a | batch of 25 | https://www.directindustry.com/prod/sil-tronix-silicon-technologies/product-160434-2177269.html | No metal or catalyst films found |
| Inseto (UK) | Online wafer store incl. "coated" wafers | not specified | n/a | snippet | 2026-12-12 | n/a | n/a | https://www.eenewseurope.com/en/online-store-specializes-on-wafers-from-glass-to-soi/ | News item, not a product page; no Fe/Al2O3 stack found |
| Graphene Supermarket, XFNANO, MKnano, Six Carbon, Alliance Biosystems | n/a | n/a | n/a | snippet | 2026-12-12 | n/a | n/a | n/a | No Fe/Al2O3 catalyst substrate found in searches |
| Intermolecular (EMD Electronics, Merck) | High-throughput (combinatorial) PVD program | Combinatorial thin-film experimentation on semiconductor-compatible tools | quote only | snippet | 2026-12-12 | n/a | n/a | https://www.emdgroup.com/business-specifics/electronics/semiconductors/us/05_media/05b_technical-resources/IM_PVD__brochure.pdf | Closest commercial source of gradient or combinatorial libraries. A service, not a catalog product |
| NREL (DOE) | Thin-film combinatorial synthesis capability | Continuous gradients in composition and thickness on glass, metal and ceramic substrates | n/a | snippet | 2026-12-12 | n/a | n/a | https://www.energy.gov/node/4836142 | Research collaboration, not a product |

## 2. Thin-film deposition services (Al2O3 and Fe at about 1 nm)

### Commercial

| Vendor | Product | Exact spec | Price | Basis | Price date | Lead time | Min. order | URL | Note |
|---|---|---|---|---|---|---|---|---|---|
| University Wafer | Thin-film coated wafers (sputter, e-beam, PVD) | Sputter list includes Fe (magnetic metals) and Al2O3 (oxides); the e-beam list (Al, Cr, Cu, Au, ITO, Ni, Pt, Ag, Ti, TiW) has no Fe | quote only | page | 2026-12-12 | not stated | not stated | https://universitywafer.com/thin-film-coating-wafers.html | Best commercial lead for the full stack. Ask for the minimum Fe thickness and witness pieces |
| Silicon Valley Microelectronics (SVM) | Custom film coatings | PVD, CVD and evaporated metals list includes Al2O3 and Fe (also FeCo, NiFe); wafers 50 to 450 mm; also dicing | quote only | page | 2023 line card | not stated | not stated | https://svmi.com/wp-content/uploads/2023/01/SVM-line-card.pdf | Santa Clara, CA |
| Rogue Valley Microdevices (RVM) | PVD metal and dielectric films | E-beam: Al, Al2O3, Cr, Cu, Au, In, Mo, Ni, Pt, Ag, Sn, Ti, SiO on 50.8 to 200 mm; sputter on 50.8 to 300 mm; customer-supplied wafers accepted | quote only | page | 2026-12-12 | not stated | not stated | https://roguevalleymicrodevices.com/wafer-services/pvd-metal-and-dielectric-films/ | Fe not listed |
| MSE Supplies | Custom Metal Thin Film Coating Services | E-beam, 1 to 500 nm, substrates include Si wafers | quote only ("contact us") | snippet | 2026-12-12 | not stated | not stated | https://msesupplies.com/products/custom-metal-thin-film-coating-services | Page returned 429 |
| Silson (UK) | E-beam deposition | Al, Ti, Au, Pt, Ag, Cr, Cu, Ni, Zr; "1-500nm being typical"; 4 and 6 in wafers; customer wafers accepted | quote only; priced "per run", varies by material | page | 2026-12-12 | not stated | not stated | https://silson.com/service/e-beam-deposition/ | Fe and Al2O3 not listed |
| WaferPro | Thermal oxide add-on to 4 in Si wafers | Wet oxide +$17.25 to +$67.25 per wafer; dry oxide +$23.00 to +$28.50 per wafer | per-wafer add-on prices | page | 2026-12-12 | 3 to 5 weeks for films | 25 wafers | https://waferpro.com/product/4-inch-100mm-polished-silicon-wafer/ | No metal, Al2O3 or ALD service found |
| Angstrom Engineering (Kitchener, ON) | Contract thin-film coating | Metals and dielectrics on customer substrates; batch work or proof of concept | quote only | snippet | 2026-12-12 | not stated | not stated | https://angstromengineering.com/ | The coating-services page returned 404 to the fetcher |
| Evaporated Coatings, Inc. (Willow Grove, PA) | Metal and dielectric depositions | Ion beam sputtering, Leybold APS, ion-assisted e-beam; metals Au, Al, Ag, Ti, W, Ta, Ni, Pt, Pd, Cr, Cu, In | quote only (RFQ answered within 24 h) | page | 2026-12-12 | not stated | not stated | https://evaporatedcoatings.com/optical-coatings/metal-and-dielectric-depositions/ | Optical-coating house; Fe not named |
| Deposition Research Lab, Inc. (DRLI) | n/a | Website returned an empty page; the St. Charles, MO address is now listed for ILC Coatings | quote only | snippet | 2026-12-12 | n/a | n/a | https://www.drli.com/ | Optical coatings; unlikely fit |
| Laser Components (UK) | Wafer coatings on customer-supplied wafers | Custom films; substrates up to 390 mm | quote only | snippet | 2026-12-12 | about 4 weeks | not stated | https://www.lasercomponents.com/us/news/wafer-coatings-1/ | Optical coatings |
| Utah Nanofab staff coating service | Mail-in deposition by cleanroom staff | Sputter, e-beam and ALD; staff give "an estimate for coating time and cost"; off-campus account | quote, billed at the rates below | page | 2026-12-12 | not stated | not stated | https://www.nanofab.utah.edu/precious-metals-thin-film-deposition-and-patterning/ | Nearest staff-run option to BYU. Ask whether Fe and Al2O3 sources are stocked |

### University shared cleanrooms (published rates)

| Vendor | Product | Exact spec | Price | Basis | Price date | Lead time | Min. order | URL | Note |
|---|---|---|---|---|---|---|---|---|---|
| Utah Nanofab | E-Beam CHA; E-Beam Denton SJ20C; ALD Cambridge Fiji F200 | Hourly tool rates | $78 on-campus / $120.12 off-campus academic / $156 industry per h | page | rates July 2026 | n/a | one-time setup fee $231 (off-campus academic) | https://www.nanofab.utah.edu/documents/2026/06/cleanroom-rates-7-1-2026.pdf/ | Also: sputter Denton 635 $85 / $130.90 / $170; professional tech support $75 / $115.50 / $150 per h; shipping $12. No gowning or daily entry fees. Precious metals are extra. Industry members paying with a federal grant get the off-campus academic rate |
| Univ. of Washington WNF | E-beam evaporator, sputter, ALD | Academic $89 / $89 / $38 per h; non-UW academic pays academic rate + 15.6 % overhead; industrial $267 / $267 / $114 | as listed | page | effective 2026-03-01 | n/a | access $127/month + $31/day (academic) | https://www.wnf.washington.edu/docs/WNF-Rates.pdf | Remote (staff-run) work = equipment + engineering rate ($89/h academic) + overhead; shipping $50 domestic |
| Univ. of Kansas Nanofab | E-beam evaporator; Lesker sputter | E-beam $18 internal / $28 external academic / $54 external market per h; sputter $19 / $29 / $57 | as listed | page | effective 2026-07-01 | n/a | n/a | https://nanofab.ku.edu/rates-fees | Staff $47 / $73 / $141 per h. Cheapest published e-beam rate found; travel cost not included |
| CU Boulder COSINC | Angstrom EvoVac e-beam/sputter | $54 CU / $59.40 external non-profit / $54 external federal / $135 external industry per h | as listed | page | undated | n/a | n/a | https://www.colorado.edu/facility/cosinc/resource-scheduler | Assistance $52 / $57.20 / $52 / $130 per h, on top of the tool rate |
| UC Berkeley Marvell NanoLab | Academic recharge rates | Lab access $101/month; staff $145.80/h; general laboratory $63.60/h (max $1,900/month); Tier 2 $67.20/h | as listed | page | effective 2026-10-25 | n/a | n/a | https://nanolab.berkeley.edu/public/membership/academic/academic_rates.shtml | The e-beam tools' tier is in separate PDFs, not read |
| Stanford nano@stanford | External academic membership, FY27 (Sep 1, 2026 to Aug 31, 2027) | Enrollment $0 and monthly access $0 for academic institutions; F&A of 55.6 % on all fees for most external members | tool rates not visible | page | FY27 | n/a | n/a | https://nanolabs.stanford.edu/external-labmembers-fy27 | Tool-level rate sheets not found on the pages read |
| ASU NanoFab | CHA and Lesker e-beam, Savannah ALD, Lesker sputter | $52.50/h internal | external: "Contact Nanofab for external rates" | page | undated | n/a | n/a | https://cores.research.asu.edu/semiconductor-device-processing/nanofab/equipment-and-rates/ | |
| Univ. of Iowa MATFab | NexDep e-beam | 5 nm to several microns; up to six materials per pump-down; substrates up to 6 in; hourly plus a per-nm charge for some metals | rates on a separate page (not read) | page | 2026 | n/a | n/a | https://matfab.research.uiowa.edu/e-beam-deposition | The stated 5 nm minimum rules out 0.5 to 2 nm Fe without a special arrangement |
| BYU Integrated Microfabrication Lab (IML) | n/a | n/a | not found | n/a | n/a | n/a | n/a | https://www.cleanroom.byu.edu/ | Site timed out twice and returned 403 without "www"; rates may not be public |
| MIT.nano (external pricing, July 2025) | ALD | $105 per run + $60/h | as listed | snippet | July 2025 | n/a | n/a | https://nanousers.mit.edu/sites/default/files/documents/Fab.nano_ToolsetPricingExternal_July2025.pdf | One of the few per-run published prices |
| ODTU GUNAM (Ankara, Turkey) | Spatial ALD Al2O3 passivation | Films thicker than 30 nm | TRY 6,000 per wafer | snippet | not stated | n/a | n/a | https://odtugunam.org/?p=3467 | Reference only: a published per-wafer ALD Al2O3 price |

## 3. Wafer dicing services (100 mm Si into 10, 15 or 20 mm squares)

| Vendor | Product | Exact spec | Price | Basis | Price date | Lead time | Min. order | URL | Note |
|---|---|---|---|---|---|---|---|---|---|
| Spectrogon (Sweden) | Dicing, 100 mm Si | Tolerance +/- 0.05 mm, chipping < 100 um, chips larger than 3 x 3 mm | EUR 562 / $647 "Price/pc" ($747 for chips of 3 x 3 mm or smaller) | page | 2026-12-12 | not stated | not stated | https://www.spectrogon.com/products/dicing/ | The only published commercial dicing price found. "pc" is not defined (probably per wafer). Step dicing on request |
| University Wafer | Custom silicon wafer dicing | Squares, rectangles, coupons; examples: ref. 270386 (10 x 10 mm undoped Si, 20 pcs) and ref. 23278 (21 x 21 mm squares from FZ wafers) | quote only | page | 2026-12-12 | not stated | not stated | https://universitywafer.com/silicon-wafer-dicing.html | Small quantities offered |
| SVM | Dicing service | Blade, stealth (laser), scribing and laser ablation; 50 to 300 mm; tape and ring, gel or waffle packs | quote only | page | 2026-12-12 | delivery 4 h (Bay Area), 1 day (US) | higher for stealth dicing | https://svmi.com/service/dicing/ | |
| Syagrus Systems (MN) | Wafer dicing and laser dicing | Bumped and non-bumped wafers; ISO 9001:2015; ITAR registered; lists universities as clients | quote only | snippet | 2026-12-12 | not stated | "no job too big or too small" | https://www.syagrussystems.com/wafer-dicing | |
| Valley Design | Silicon wafer dicing | Si up to 6 in; partial cut and break, or saw-through on tape | quote only | page | 2026-12-12 | not stated | not stated | https://valleydesign.com/silicon-wafers/dicing/ | |
| MEMS and Nanotechnology Exchange (MNX) | Wafer dicing | 50 to 300 mm, 1 to 1000 cuts | "Exact pricing depends on the dicing requirements"; assumes 1 to 5 wafers | page | 2026-12-12 | not stated | not stated | https://mems-exchange.org/catalog/P2325/ | |
| Dynatex | Scribe-and-break tools (DTX-200, sold through Corning Laser Technologies) | Equipment | no service price found | snippet | 2026-12-12 | n/a | n/a | https://www.corning.com/asean/en/products/advanced-optics/product-materials/laser-technologies/DynatexToolsbyCLT.html | Sells tools; no dicing service found |
| Utah Nanofab | Dicing saw, Disco DAD3220 and DAD641 | Hourly tool rate | $68 on-campus / $104.72 off-campus academic / $136 industry per h; automated overnight $34 / $52.36 / $68 per h | page | rates July 2026 | n/a | setup fee $231 (off-campus academic) | https://www.nanofab.utah.edu/documents/2026/06/cleanroom-rates-7-1-2026.pdf/ | Nearest saw to BYU with published rates |
| Univ. of Kansas Nanofab | Wafer dicer | Charged "once per process or substrate" | $31 internal / $48 external academic / $93 external market per use | page | effective 2026-07-01 | n/a | n/a | https://nanofab.ku.edu/rates-fees | |
| Univ. of Washington WNF | Dicing saw | Hourly tool rate | $63/h academic (+15.6 % for non-UW academic); $189/h industrial | page | effective 2026-03-01 | n/a | n/a | https://www.wnf.washington.edu/docs/WNF-Rates.pdf | |
| UC Irvine MicroSystems Lab | Dicing service, Disco DAD3220 | Si, glass, quartz, fused silica; wafers under 6 in; thickness to about 1.2 mm | $31/h UC system; $80/h others (tentative) | page | undated | "available soon" | n/a | https://mems.eng.uci.edu/services | |
| Ted Pella (own-lab scribe and cleave) | 54351 LatticeScriber; 54359 Cleaving Kit; 54361 CleanBreak pliers, 6 in | Manual scribing and cleaving tools | $197.65; $322.35; $95.94 | page | 2026-12-12 | not stated | 1 | https://tedpella.com/Material-Sciences_html/cleaving-kits.aspx | One-time tool cost for route A. Ted Pella lists items on one page by product number, with no per-item URL |

## 4. Bare pre-diced Si coupons and chips (and whole wafers to dice)

| Vendor | Product | Exact spec | Price | Basis | Price date | Lead time | Min. order | URL | Note |
|---|---|---|---|---|---|---|---|---|---|
| Ted Pella | 16004 20 x 20 mm diced Silicon Wafer | 4 in (100 mm) P/B (100), 1 to 30 ohm-cm, 460 to 530 um, SSP, no oxide; pre-cut, about 10 chips per wafer, separated in the lab | $129.41 per wafer ($12.94 per chip) | page | 2026-12-12 | not stated | 1 wafer | https://tedpella.com/vacuum_html/Substrates_Supports_Wafers_Slides.aspx | Category page (no per-item URL). No 15 x 15 mm. Older snippet price was $110 |
| Ted Pella | 16006 10 x 10 mm diced Silicon Wafer | Same wafer, about 55 chips | $129.41 per wafer ($2.35 per chip) | page | 2026-12-12 | not stated | 1 wafer | https://tedpella.com/vacuum_html/Substrates_Supports_Wafers_Slides.aspx | Also 16005, 20 x 30 mm (about 6 chips), $129.41 |
| Ted Pella | 21620-510, 200 nm thermal oxide on 10 x 10 mm diced ultra-flat Si | (100) P/B, 675 +/- 25 um, 10 to 20 ohm-cm, Gel-Pak box | $196.12 per box of 6 | page | 2026-12-12 | not stated | box of 6 | https://tedpella.com/vacuum_html/Substrates_Supports_Wafers_Slides.aspx | Stealth-diced bare version 21610-510: $176.53 per box of 6 |
| SPI Supplies | 4136SC-AB and 4137SC-AB Silicon Chip Substrates | 4 in P/B (100), 460 to 530 um, SSP; 5 x 5 mm (270 per wafer) and 5 x 7 mm (187 per wafer) | $130.00 each | page | 2026-12-12 | in stock | 1 | https://2spi.com/item/z4136sc | No 10, 15 or 20 mm sizes on this page |
| MicroChemicals (Germany) | W9SD0100100525NNNNB1 Square CZ-Si 10 x 10 mm | 525 +/- 25 um, (100), SSP, p/B, 1 to 20 ohm-cm, on adhesive foil | EUR 2.70 each (under 100), 2.40 (100 to 199), down to 1.40 (3000+); excl. VAT and shipping | page | 2026-12-12 | stock 2050 | units of 100 | https://www.microchemicals.com/Square-CZ-Si-wafer-10-x-10-mm-525-um-100-SSP/W9SD0100100525NNNNB1 | Cheapest pre-cut pieces found |
| MicroChemicals | W9SD0150150525NNNNB1 Square CZ-Si 15 x 15 mm | 525 um, (100), SSP, p/B, 1 to 20 ohm-cm | price not read | page (stock list) | list rev. 2026-12-11 | stock 270 | units of 45 | https://www.microchemicals.com/products/wafers/wafer_cz_si_pieces_en_details.html | Product page URL not found (guessed URL returned 404). No 20 x 20 mm in the list (25 x 25 mm only) |
| MicroChemicals | W9TD01001005250200B1 Square Si + dry SiO2, 10 x 10 mm | 200 nm dry SiO2; 525 um; (100); SSP; p/B 1 to 10 ohm-cm | EUR 4.40 each (to 59), down to 2.00 (960+) | page | 2026-12-12 | stock 621 | units of 30 | https://www.microchemicals.com/Square-Si-dry-SiO2-wafer-10-x-10-mm-525-um-100-SSP/W9TD01001005250200B1 | 25 x 25 mm version W9TD02502505250200B1: EUR 6.40 (1 to 49), down to 4.00 (500+), units of 25 (snippet) |
| MSE Supplies | SU3801 Si/SiO2 300 nm wet thermal oxide, prime | Sizes include 10 x 10 and 15 x 15 mm; tolerance < +/- 0.1 mm | from $16.95 (variants seen at $32.95 to $43.95) | snippet | 2026-12-12 | not visible | not visible | https://www.msesupplies.com/products/silicon-silicon-dioxide-si-sio2-thermal-oxide-silicon-wafer-and-substrates-prime-grade | Page returned 429. Per-piece versus per-pack basis unclear |
| MTI Corporation | SIPa101005S1R1 Si (100) 10 x 10 x 0.5 mm | 1SP, N type (P doped), 1 to 10 ohm-cm | $15.00 | snippet | 2026-12-12 | 233 in stock (snippet) | MTI minimum order $100 for crystals (snippet) | https://mtixtl.com/products/si-100-10x10x0-5mm-1sp-n-type-p-doped-r-1-10-ohm-cm-sipa101005s1r1 | N-type; no bare P-type 10 x 10 found. Page returned 429 |
| Electron Microscopy Sciences | 4 in wafer pre-cut to 10 x 10 or 20 x 20 mm | Pre-cut sizes 3 x 3 to 20 x 30 mm | not read | n/a | n/a | n/a | n/a | https://www.emsdiasum.com/silicon-chip-specimen-supports | Site returned 403 |
| Labtech (UK) | Micro to Nano diced P(100) 4 in Si wafer, 10 x 10 mm chips | 525 um; 55 chips | GBP 105.00 | snippet | 2026-12-12 | not stated | 1 wafer | https://www.labtech.com/product/micro-tec-diced-p100-diameter-4inch-100mm-silicon-wafer | |
| ProSciTech (Australian Ted Pella distributor) | GA540-10 AFM substrates, silicon chip specimen supports, square 10 x 10 mm | Pack of 55 | AUD 225.00 | snippet | page updated 2025-02-12 | in stock | pack | https://tedpella.proscitech.com.au/products/afm-substrates-silicon-chip-specimen-supports-square | |
| Ossila | S147 / S148 Si/SiO2 substrates | Pre-oxidized and pre-diced to 15 x 20 mm, from 200 mm wafers | not read | n/a | n/a | n/a | n/a | https://www.ossila.com/products/silicon-oxide-substrates | Page returned 429 |
| Rogue Valley Microdevices | W100S-1 100 mm prime Si wafer | P/B (100), 1 to 20 ohm-cm, 525 um, SSP, SEMI flat, with CoC | $23.00 per wafer; $575.00 per lot of 25 | page | 2026-12-12 | "Shipping in 1-2 days" | lot of 25 | https://shop.roguevalleymicrodevices.com/shop/100mm-bare-silicon-wafer-ssp-1-20-ohm-cm-5588 | Whole wafer for in-house deposition and dicing. The page also shows "Not Available For Sale" (inconsistent) |
| Rogue Valley Microdevices | PRD1025 100 A dry thermal oxide | 100 mm P/B (100), > 1 ohm-cm, 525 um, SSP; 100 A +/- 30 % oxide on both sides | $76.95 per wafer; $1,923.75 per lot of 25 | page | 2026-12-12 | "Shipping in 1-2 days" | lot of 25 | https://shop.roguevalleymicrodevices.com/shop/prd1025-100a-dry-thermal-oxide-5491 | Only if a thin SiO2 under the Al2O3 is wanted |
| University Wafer | ID 4151, 100 mm P (100) Si | 1 to 20 ohm-cm, 300 um, SSP, prime | $179.99 per 25 ($7.20 per wafer); another page shows $189.99 | snippet | 2026-12-12 | not visible | 25 | https://buy.universitywafer.com/collections/100mm-silicon-wafers | Collection page; product URL not visible (429). Thin (300 um) wafers |
| WaferPro | 4" (100 mm) Polished Silicon Wafer | Prime or test; P or N; 200 to 525 um; SSP or DSP; options priced together | $15.80 to $38.00 per wafer; 5 % to 15 % off at 100+ | page | 2026-12-12 | ships in stock; films 3 to 5 weeks | 25 | https://waferpro.com/product/4-inch-100mm-polished-silicon-wafer/ | Free continental US shipping |
| NanoAndMore | 100 mm Si wafer (AFM accessory) | not stated | EUR 43.00 | snippet | 2026-12-12 | "on stock" | 1 | https://www.nanoandmore.com/eu/AFM-Accessories-T-SIW-4 | |
| Alliance Biosystems | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | Nothing found in searches |

## 5. E-beam and thermal evaporation source materials and crucible liners

| Vendor | Product | Exact spec | Price | Basis | Price date | Lead time | Min. order | URL | Note |
|---|---|---|---|---|---|---|---|---|---|
| Kurt J. Lesker | Fe pellets, Al2O3 pieces, e-beam liners | n/a | not read | n/a | n/a | n/a | n/a | https://www.lesker.com/newweb/deposition_materials/depositionmaterials_evaporationmaterials_1.cfm?pgid=fe1 | TLS error ("unable to verify the first certificate"); part numbers not verified |
| R.D. Mathis | FE49X88-25G Iron pellets | 99.99 %, 1/8 in D x 1/8 in L, 25 g | $88 (5 g $20; 10 g $40; 50 g $160; 100 g $300; 250 g $625) | page | 2026-12-12 | stock not stated | 5 g | https://rdmathis.com/product/iron/ | Best-value Fe found with a visible price |
| Ted Pella | 29-26 Iron pellets | 99.9 %, 1/4 in x 1/4 in, 25 g | $61.18 | page | 2026-12-12 | not stated | 25 g | https://tedpella.com/Vacuum_html/Materials_and_Wires_for_Vacuum_Evaporation_Deposition.aspx | Purity below 99.95 %. No Al2O3 on this page |
| Thermo Scientific (Alfa Aesar) | 042384.18 Iron slug | 3.175 mm (0.125 in) dia x 6.35 mm, 99.95 % (metals basis), 50 g (10 g also offered) | CAD 185.65 online special (list CAD 218.00) | page (shown in CAD) | 2026-12-12 | not stated | 50 g | https://www.thermofisher.com/order/catalog/product/042384.18 | US price not visible to the fetcher; offer ends 2026-12-28 |
| Goodfellow | Iron pellets | 99.95 % or 99.99 %, 1 to 1000 g; pellet size not stated | "Starting at $264.00 each" | page | 2026-12-12 | not stated | not stated | https://www.goodfellow.com/usa/iron-pellets-group | Group page |
| Atomfair | AF-FEPEL-999513MM Iron evaporation pellets | 99.95 %, 1 to 3 mm | indicative: $360 / 100 g, $900 / 500 g, $1,200 / kg | page (indicative) | 2026-12-12 | not stated | 100 g | https://atomfair.com/product/iron-evaporation-pellets-99-95pct-1-3mm/ | |
| MSE Supplies | TA1941 MSE PRO 3N5 (99.95 %) Iron (Fe) Pellets | 99.95 % | $270.95 to $507.95 depending on variant | snippet | 2026-12-12 | not visible | not visible | https://www.msesupplies.com/products/mse-pro-3n5-99-95-iron-fe-pellets-evaporation-materials | Page returned 429; quantity per price not visible |
| Stanford Advanced Materials | VD0556 Iron (Fe) Pellets Evaporation Materials | 99.9 % to 99.95 %; pellets, granules, custom | quote only | page | 2026-12-12 | n/a | n/a | https://samaterials.com/iron/556-iron-evaporation-materials.html | |
| ACI Alloys | Evaporation materials, foils, wires, rods, crucible liners | Element list not shown | quote only | page | 2026-12-12 | n/a | n/a | https://www.acialloys.com/evaporation-materials/ | |
| Plasmaterials | Evaporation materials | Element list not shown | quote only | page | 2026-12-12 | n/a | n/a | https://plasmaterials.com/products/evaporation-materials/ | |
| Materion | Evaporation materials (slugs, pellets, grain, starter sources) | Al2O3 is in its optical coating materials list | quote only | snippet | 2026-12-12 | n/a | n/a | https://materion.com/products/thin-film-deposition-materials/evaporation-materials | |
| Ideal Vacuum | P1013599 Aluminum oxide pieces | 99.95 %, 1 to 3 mm, 100 g | $117.61 | snippet | 2026-12-12 | not visible | 100 g | https://www.idealvac.com/en-us/Ideal-Vacuum-ALUMINUM-OXIDE-Pieces-Alsub2subOsub3sub-100-Grams-9995-Percent-Purity-Alsub2subOsub3sub-Melting-Point-2072-C-1-3-mm-Pieces-PVD-Evaporation-Materials-Aluminum-Oxide-Dielectric-Thin-Films/pp/P1013599 | Page returned 403 |
| Thermo Scientific (Alfa Aesar) | 036341.22 Aluminum oxide, alpha-phase | 99.99 % (metals basis), 100 g | CAD 451.65 online (list CAD 502.00) | page (shown in CAD) | 2026-12-12 | not stated | 100 g | https://www.thermofisher.com/order/catalog/product/036341.22 | Form not stated on the page (a search listing calls it pieces) |
| Umicore | 0481229 Al2O3 evaporation tablets | 99.98 %, 12.5 x 7 mm tablets, 500 g, for e-gun | quote only | snippet | 2026-12-12 | n/a | 500 g | https://umicore.com/en/products/al2o3-99-98-12-5x7mm-500g-0481229 | |
| Nanochemazone | Aluminum oxide pellets | not read | not read | n/a | n/a | n/a | n/a | https://www.nanochemazone.com/product/aluminum-oxide-pellets/ | Site returned 403 |
| R.D. Mathis | RDM-EB4-AO e-beam liner, 7 cc, aluminum oxide | 7 cc pocket; dimensions and gun fit not listed | $164.00 (graphite -C $57; vitreous carbon -VC $288; Mo $302; W $501) | page | 2026-12-12 | "Needs quote"; category page shows out of stock | 1 | https://rdmathis.com/product/e-beam-liners-eb4/ | Check the fit against the e-beam gun's pocket before ordering |
| Goodfellow | Alumina e-beam crucibles | 99.8 %; OD 22.5 to 51.56 mm; height 14.3 to 25.9 mm | starting at $196.00 each | page | 2026-12-12 | about 2 weeks | no minimum | https://www.goodfellow.com/usa/alumina-e-beam-crucible-group | |

Liner notes:

- **Fe:** e-beam "excellent", crucible BeO or Al2O3; tungsten is attacked (Georgia Tech materials table,
  from search results).
- **Al2O3 (sapphire):** e-beam "excellent"; a third-party material table in the search results lists
  Fabmate or tungsten liners. Lesker's own chart could not be reached, so confirm with the facility.

Consumption is small: a few grams of each material fill a pocket for many runs of 4 to 7 nm Fe and 30 to
40 nm Al2O3 (estimate). One 25 g Fe lot and one 100 g Al2O3 lot should last a campaign.

## Blocked pages

For a person to retry in another browser:

- https://www.mtixtl.com/collections/thin-film-a-z (HTTP 429)
- https://www.mtixtl.com/search?q=CNT+catalyst (HTTP 429)
- https://mtixtl.com/products/sox010105s2 (HTTP 429; all MTI pages rate-limited the fetcher)
- https://www.msesupplies.com/search?q=catalyst+silicon+wafer (HTTP 429)
- https://msesupplies.com/products/custom-metal-thin-film-coating-services (HTTP 429)
- https://www.msesupplies.com/products/mse-pro-3n5-99-95-iron-fe-pellets-evaporation-materials (HTTP 429)
- https://buy.universitywafer.com/collections/silicon-wafers (HTTP 429)
- https://buy.universitywafer.com/collections/100mm-silicon-wafers (HTTP 429)
- https://www.ossila.com/products/silicon-oxide-substrates (HTTP 429)
- https://www.nanochemazone.com/?s=catalyst+substrate (HTTP 403)
- https://www.emsdiasum.com/silicon-chip-specimen-supports (HTTP 403)
- https://www.emsdiasum.com/410cm-wafer-precut-to-5x5mm-270-chipswafer (HTTP 403)
- https://www.idealvac.com/en-us/Ideal-Vacuum-ALUMINUM-OXIDE-Pieces-Alsub2subOsub3sub-100-Grams-9995-Percent-Purity-Alsub2subOsub3sub-Melting-Point-2072-C-1-3-mm-Pieces-PVD-Evaporation-Materials-Aluminum-Oxide-Dielectric-Thin-Films/pp/P1013599 (HTTP 403)
- https://heegermaterials.com/evaporation-materials/726-aluminum-oxide-evaporation-material.html (HTTP 403)
- https://www.lesker.com/newweb/deposition_materials/depositionmaterials_evaporationmaterials_1.cfm?pgid=fe1 (TLS: "unable to verify the first certificate"; same without "www")
- https://www.sigmaaldrich.com/product/ALDRICH/FIPMS175 (timed out)
- https://www.sigmaaldrich.com/US/en/product/aldrich/687812 (timed out)
- https://www.fishersci.com/shop/products/iron-slug-3-175mm-0-125in-dia-x-6-35mm-0-25in-length-99-95-metals-basis-thermo-scientific/AA4238418 (timed out)
- https://www.cleanroom.byu.edu/ (timed out twice); https://cleanroom.byu.edu/ (HTTP 403)
- https://nfab.eng.wayne.edu/services/index.html (certificate rejected)
- https://www.drli.com/ (empty page)
- https://angstromengineering.com/?p=3394 (HTTP 404 for the coating-services page)
- https://www.thermofisher.com/order/catalog/product/042384.18 and https://www.thermofisher.com/order/catalog/product/036341.22
  (loaded, but showed CAD prices; retry from a US session for USD)

## Searches run

Web searches, in order:

1. buy silicon wafer pre-coated Fe Al2O3 catalyst for carbon nanotube forest growth
2. MTI Corporation catalyst coated substrate carbon nanotube growth Fe film silicon
3. "catalyst" "silicon wafer" "carbon nanotube" growth substrate for sale iron alumina coated product
4. mtixtl.com Fe catalyst film silicon wafer CNT growth substrate
5. Nanochemazone iron catalyst coated silicon wafer carbon nanotube
6. "vertically aligned carbon nanotube" catalyst substrate "Fe/Al2O3" wafer supplier sell "per wafer"
7. "CNT growth" substrate "Fe" "Al2O3" coated silicon chips shop price nm catalyst layer
8. "Fe coated silicon wafer" OR "iron coated silicon wafer" buy
9. nanochemazone "silicon wafer" coated catalyst product
10. ACS Material catalyst substrate for vertically aligned carbon nanotube growth silicon wafer
11. "carbon nanotube" "catalyst" "silicon substrate" product page "Fe" nm "Al2O3" nm sale XFNANO OR MKnano OR "Six Carbon" OR Nanografi
12. thickness gradient catalyst library wafer combinatorial thin film service purchase "gradient" Fe film wedge deposition service
13. University of Utah Nanofab rates external academic e-beam evaporator hourly rate
14. BYU Integrated Microfabrication Lab IML rates external users cleanroom
15. Stanford Nano Shared Facilities SNSF rates external academic users e-beam evaporation per hour 2025
16. Marvell Nanofabrication Laboratory Berkeley rates external academic e-beam evaporator dicing hourly 2026
17. universitywafer.com ALD Al2O3 coated silicon wafer price item
18. thin film deposition service e-beam evaporation iron Fe 1 nm on customer wafers price per run company
19. Platypus Technologies custom thin film deposition service silicon wafer metal oxide coating price
20. University Wafer dicing service price 100mm wafer 10mm x 10mm squares per wafer cost
21. wafer dicing service published price list per wafer per cut 100 mm silicon "dicing" "$" per wafer
22. Ted Pella silicon chip substrates 10 x 10 mm price product number PELCO
23. Kurt J. Lesker iron Fe evaporation pellets 99.95% part number EVMFE price
24. lesker.com "EVMFE" iron pellets
25. Kurt J. Lesker aluminum oxide Al2O3 evaporation material sapphire pieces EVMALO part number crucible liner
26. tedpella.com 16004 "20 x 20 mm" diced silicon wafer
27. tedpella "Silicon Chip Specimen Supports" 16006 10 x 10 mm diced product page
28. MTI KJ Si (100) substrate 10x10x0.5 mm 1 side polished price mtixtl
29. mtixtl "thin film" coated Si wafer Al2O3 film OR "Fe film" product
30. Ossila silicon substrates thermal oxide 20 x 15 mm price
31. Silicon Valley Microelectronics SVM thin film deposition services metal e-beam evaporation sputtering ALD wafers
32. WaferPro thin film deposition service ALD Al2O3 e-beam evaporation iron wafers
33. Deposition Research Lab Inc DRLI thin film coating services e-beam evaporation sputtering materials list
34. LGA Thin Films e-beam evaporation coating service silicon wafers materials iron alumina
35. Angstrom Engineering contract coating services thin film deposition samples customers
36. "Deposition Research Laboratory" St. Charles Missouri thin film coating service
37. Lesker "Iron Pellets" "99.95%" "1/8\" Dia" evaporation materials EVMFE35
38. Lesker material deposition chart iron Fe e-beam crucible liner alumina "Al2O3" liner recommendation
39. Syagrus Systems wafer dicing services pricing small quantity research
40. Dynatex scribe and break dicing services silicon wafers price quote
41. wafer dicing service "per wafer" price list silicon research "setup" dicing saw service company online quote 2025
42. americanelements.com "Iron-Coated Silicon Wafer" OR "Iron Coated Silicon Wafer"
43. "aluminum oxide coated silicon wafer" OR "Al2O3 coated silicon wafer" product price ALD
44. Graphene Supermarket SiO2/Si substrates diced chips 1 cm x 1 cm price
45. Nanografi silicon wafer diced 10x10 mm or catalyst coated substrate CNT growth
46. Sil'tronix silicon technologies thin film deposition metal oxide on wafers dicing service
47. Sigma-Aldrich FIPMS175 OR FIPMS148 OR FIPMS223 silicon wafer product
48. "Fe/Al2O3" OR "Fe-Al2O3" catalyst "Si wafer" for CNT array growth sale alibaba OR made-in-china OR xfnano OR mknano
49. NanoLab Inc aligned carbon nanotube arrays on silicon price catalyst substrate nano-lab.com
50. Sigma-Aldrich 901046 carbon nanotube
51. MTI mtixtl Si wafer (100) 20x20x0.5 mm 1SP price "Si" substrate 20x20
52. mtixtl sox010105s2 SiO2 thermal oxide Si substrate 10x10x0.5 mm price
53. silicon wafer pieces 10 mm x 10 mm price thermal oxide (restricted to msesupplies.com)
54. Si (100) 10x10x0.5 mm 1SP P type substrate price (restricted to mtixtl.com)
55. 100mm silicon wafer P type prime price pack of 25 diced pieces (restricted to buy.universitywafer.com)
56. "Film" "Coated Si Wafer" 10x10x0.5mm nm iron OR alumina OR Al2O3 OR cobalt (restricted to mtixtl.com)
57. 4151 100mm P-type silicon wafer 1-20 ohm-cm 300um SSP prime 25 (restricted to buy.universitywafer.com)
58. custom thin film coating service sputtering evaporation on substrate (restricted to mtixtl.com)
59. iron Fe pellets evaporation 99.95% price; aluminum oxide Al2O3 evaporation pellets price; silicon chips 20x20 mm (restricted to msesupplies.com)
60. e-beam crucible liner alumina Al2O3 7cc price buy Temescal liner "Fabmate" price
61. CU Boulder COSINC fabrication rates external academic e-beam evaporator dicing saw hourly
62. cleanroom.byu.edu rates fees "per hour" Integrated Microfabrication Laboratory BYU e-beam evaporator
63. "e-beam evaporation" service "price list" per run OR per wafer "$" thin film coating service research wafers US
64. Intermolecular combinatorial materials services thin film libraries customers 2025 EMD Electronics high throughput experimentation service
65. Biolin Scientific QSense sensor Al2O3 coated OR iron oxide coated QCM-D sensor price
66. Platypus Technologies gold coated silicon wafer product catalog AU.1000.SL1 price
67. Inseto thin film coated wafers OR silicon wafers supply UK catalyst substrate
68. Alfa Chemistry "Carbon Nanotube Array" "vertically aligned on Si substrate" product
69. nanoandmore silicon wafer substrates sample supports 10x10 mm price
70. microchemicals "Square" Si wafer "15 x 15 mm" OR "25 x 25 mm" 525 um SSP price (restricted to microchemicals.com)
71. carbon nanotube growth catalyst coated wafer Fe Al2O3 (restricted to msesupplies.com)
72. coated silicon wafer iron OR alumina OR catalyst (restricted to nanochemazone.com)
73. "thin film coatings" OR "nano lab services" contract e-beam evaporation sputtering service silicon wafers iron film research quote
74. Ted Pella diamond scriber silicon wafer scribing tool product number price
75. Alliance Biosystems silicon wafer chips diced 10 mm x 10 mm price
76. aluminum oxide Al2O3 evaporation material pieces 99.99% sapphire price per 100 g e-beam buy online
77. ACI Alloys iron evaporation pellets 99.95% OR Plasmaterials iron pellets evaporation OR Materion iron evaporation material quote
78. Materion evaporation materials iron Fe aluminum oxide Al2O3 tablets pieces catalog request quote

Coupon counts per 100 mm wafer came from a short geometry script, kept outside the repo. It used a 0.1 mm
kerf, the SEMI primary flat (32.5 mm), 0 to 5 mm edge exclusion and the best grid offset:

| Coupon size | 0 mm exclusion | 3 mm exclusion | 5 mm exclusion |
|---|---|---|---|
| 20 x 20 mm | 12 | 12 | 12 |
| 15 x 15 mm | 24 | 21 | 21 |
| 10 x 10 mm | 62 | 53 | 48 |
