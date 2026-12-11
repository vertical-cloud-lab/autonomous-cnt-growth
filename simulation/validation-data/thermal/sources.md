# Query and fetch log: thermal

Engine or site, query or URL, date (UTC), result (HTTP status or hits), what was kept.

| When (UTC) | Engine / site | Query or URL | Result | Kept |
|---|---|---|---|---|
| 2026-12-11 05:33 | OSTI API | records?title=thermophysical properties of stainless steels (to 1976) | 3 hits | OSTI 4152287 = Kim, ANL-75-55 (PDF via servlets/purl/4152287, 33 pp., OCR layer) |
| 2026-12-11 05:34 | PyPI | pip install CoolProp (private venv) | 8.1.0 | water properties 15-60 C |
| 2026-12-11 05:34 | NIST WebBook | fluid.cgi water isobar 0.101325 MPa, 15-60 C | 200, 10 rows | cross-check of materials_water.csv |
| 2026-12-11 05:35 | Crossref API | works/10.1063/1.1461829, 10.1021/ie4033999, 10.1063/1.3088050; query IAPWS conductivity | 200 | bibliographic data for the water references |
| 2026-12-11 05:36 | WebSearch | Special Metals INCONEL alloy 600 datasheet pdf thermal conductivity specific heat modulus | 10 links (distributor copies) | used only to locate; maker's PDF fetched directly from specialmetals.com (200, 16 pp.) |
| 2026-12-11 05:36 | specialmetals.com | documents/technical-bulletins/inconel/inconel-alloy-600.pdf | 200, SMC-027 Sept 2008 | Tables 2-5 -> materials_inconel600.csv |
| 2026-12-11 05:36 | WebSearch | Design Manual for Structural Stainless Steel 4th edition pdf elevated temperature reduction factor modulus | 10 links | ORNL Pub204593 PDF fetched to check for stainless E(T) |
| 2026-12-11 05:34 | curl (lesker.com) | VPZL-450, C6-0450, GA-0450, GA-0275, QF40-150-SRV, QF25-100-SRV, QF16-075-SRV, QF40XVC100, QF25XVC100 part pages; O-V120, O-V326 O-ring pages; Kodial viewport category page; CF and KF technical notes | 200 after adding the Sectigo OV R36 intermediate to the CA bundle (server omits it; plain curl fails TLS verification) | ratings in part_ratings_compiled.csv |
| 2026-12-11 05:35 | curl (cathode.com) | h_uhv.htm, pdf/102746a1.pdf (drawing, no text layer: rendered and read), a_access.htm | 200 | 102746 rating and estimated operation; 101470, 101471 ratings |
| 2026-12-11 05:36 | curl (dwyeromega.com, omega.com, omega.co.uk) | SMPW-K-F product and family pages | 403 | nothing; listed in needs-full-text.md |
| 2026-12-11 05:37 | curl (parker.com) | ORD 5700 PDF and FKM e-handbook page | 403 | nothing from parker.com |
| 2026-12-11 05:37 | curl (marcorubber.com, a Parker distributor) | https://www.marcorubber.com/downloads/Parker_O-Ring_Handbook_ORD_5700.pdf | 200, 293 pages, cover dated 11/30/2018 | Parker's own handbook text: section 2.2.7, Fig. 2-3, Table 3-18, Section 7 legend |
| 2026-12-11 05:39 | WebSearch | SMPW-K-F dwyeromega temperature rating; Parker ORD 5700 pdf; Chemours Viton heat resistance hours | 18, 20, 15 results | URLs only (no numbers taken from search summaries) |
| 2026-12-11 05:40 | curl (viton.com) | https://www.viton.com/en/products | 403 | listed in needs-full-text.md |
| 2026-12-11 05:37 | WebSearch | Outokumpu Handbook of Stainless Steel pdf modulus of elasticity elevated temperature 4301 4404 table | 10 links | maker's brochure "Steel grades, properties and global standards" fetched from outokumpu.com (200, 20 pp.); otke-cdn.outokumpu.com datasheets did not resolve from the runner |
| 2026-12-11 05:38 | OSTI API | records?q="ORNL-6005" | 3 hits | ORNL-6005 (Brinkman, Sikka, Booker 1984), DOI 10.2172/707698; PDF from info.ornl.gov Pub204593 (85 pp., scan): Table 1 room-temperature E, Poisson, yield |
| 2026-12-11 05:39 | OpenAlex | search: Elevated temperature material properties of stainless steel alloys Gardner | 5 hits | none kept (structural fire papers, no open table of E(T) for 304/316 found in time) |
| 2026-12-11 05:34 | WebSearch (fork B) | Corning HPFS 7980 brochure; Momentive GE 214 properties; Heraeus fused quartz properties; SCHOTT 8250 data sheet | 10 links each | URLs of maker PDFs and pages; no numbers taken from the summaries |
| 2026-12-11 05:34 | corning.com (curl) | https://www.corning.com/media/worldwide/csm/documents/HPFS_Product_Brochure_All_Grades_2025_11.pdf | 403 | none (used the 2015 sheet hosted by Edmund Optics) |
| 2026-12-11 05:34 | heraeus-conamic.com (curl) | HBQ100_EN.pdf; /brands/clear-fused-quartz; CFQ_a_century_of_material_experience_EN.pdf | 200 | HSQ 300 and clear fused quartz property tables |
| 2026-12-11 05:34 | momentivetech.com (curl) | /quartz-properties-2024; momentive-technologies-quartz-tubes.pdf | 200 | property page kept; tubes sheet has no thermal data |
| 2026-12-11 05:35 | edmundoptics.eu (curl) | https://edmundoptics.eu/document/download/526911 (Corning HPFS sheet, July 2015) | 200 | Corning 7980 properties |
| 2026-12-11 05:35 | tsapps.nist.gov (curl) | https://tsapps.nist.gov/srmext/certificates/archives/739.pdf | 200 (scanned) | SRM 739 CTE table, read from page render |
| 2026-12-11 05:36 | coorstek.com (curl, DigiCert intermediate added) | advanced-alumina.pdf; ceramic-material-properties.pdf; semiconductor-oxides-material-properties-chart-02084.pdf | 200 | alumina and fused quartz columns |
| 2026-12-11 05:37 | media.schott.com (curl) | five SCHOTT data sheets from the WebSearch hits (8250 EN and DE, 8270, 8242, 8447) | 200 | 8250 EN and DE kept (others are related Kovar glasses, not used) |
| 2026-12-11 05:38 | corning.com (curl) | 7056 PI sheet and 7056 powder sheet | 403 | none; the Internet Archive capture (2025-08-15) of the PI sheet was read instead |
| 2026-12-11 05:39 | n-c.com; accuglassproducts.com (curl) | Kodial (7056 Glass) viewports page; zero-length viewports page; glass_viewports.pdf | 200 | Kodial = 7056 statements; Accu-Glass ratings noted for the parent |
| 2026-12-11 05:40 | lesker.com (curl, Sectigo intermediate added) | /viewports/viewports-cf-flanged-kodial-glass/part/vpzl-450 | 200 | window geometry and ramp note; category page returned 404 |
| 2026-12-11 05:41 | vacom.net (curl) | /en/products/viewports.html | 403 | none |
| 2026-12-11 05:43 | global.kyocera.com (curl) | https://global.kyocera.com/prdct/fc/pdf/catalog/material.pdf | 200 | alumina columns AO476O, AO479S (k(T) chart on p. 2 has no alumina labels; not digitized) |
| 2026-12-11 05:47 | OpenAlex and Semantic Scholar APIs | /works/doi:10.1111/j.1151-2916.1997.tb03074.x (Munro 1997, sintered alumina) | closed access | NIST data portal summary of the same evaluation used instead |
| 2026-12-11 05:48 | WebSearch (fork B) | Munro evaluated material properties sintered alpha-alumina pdf nist.gov | 10 hits | NIST Property Data Summaries page |
| 2026-12-11 05:48 | srdata.nist.gov (curl) | https://srdata.nist.gov/CeramicDataPortal/Pds/Scdaos | 200 | alumina property table 20-1000 C |
| 2026-12-11 05:40 | janaf.nist.gov | tables/Cu-001.txt | 200 | Cu(cr) Cp 298-1300 K |
| 2026-12-11 05:40 | alloys.copper.org | alloy/C10100, alloy/C10200 | 200, 200 | room-temperature physical properties (US units) |
| 2026-12-11 05:40 | tsapps.nist.gov | srmext/certificates/archives/736.pdf | 200, 4 pp. scan | copper thermal expansion 293-800 K |
| 2026-12-11 05:41 | WebSearch | Ho Powell Liley "Thermal Conductivity of the Elements" 1972 pdf srd.nist.gov | 10 links | srd.nist.gov/jpcrdreprint/1.3253100.pdf (200, 144 pp.): copper table p. 332 |
| 2026-12-11 05:41 | Crossref API | query: Elastic Properties of Metals and Alloys II Copper Ledbetter Naimon; works/10.1063/1.3253100 | 3 hits; 200 | DOI 10.1063/1.3253150; srd.nist.gov reprint (200, 40 pp.): Tables 10 and 12 |
| 2026-12-11 05:41 | curl (accuglassproducts.com) | agp_viewport_installation_precautions.pdf; glass_viewports.pdf; 15d-4tc2p-450; 0050-od-conductor | 200 | 7056 viewport bakeout, rate and pressure limits (cross-check for G17); feedthrough and conductor ratings |
| 2026-12-11 05:41 | curl (mdcprecision.com) | /products/viewports; /products/zero-profile-7056-glass; 450000, 450042, 450044 part URLs | 200 with no numeric rating in the page text; old part URLs 404 | nothing |
| 2026-12-11 05:41 | curl (inficon.com; vacgen.com) | CF viewport datasheet PDF; Kodial viewport datasheet | JavaScript challenge; 403 | listed in needs-full-text.md (low) |
| 2026-12-11 05:42 | WebSearch | Kodial 7056 viewport maximum bakeout temperature heating rate (VACOM, Pfeiffer, Torr Scientific, MPF) | 19 results | URLs only; Accu-Glass PDFs then fetched and read |
| 2026-12-11 05:43 | curl (mtixtl.com) | OTF-1200X-S and TQ25D1000 product pages | 200 | furnace and tube limits |
| 2026-12-11 05:44 | curl (cathode.com) | pdf/7.1.1.pdf, 7.1.3.pdf, 3.1.1.pdf, tb-212, tb-123 | 200 | 101470 and 101471 ratings (7.1.1); no ramp-rate guidance in the bulletins |
| 2026-12-11 05:44 | curl (assets.rs-online.com; farnell.com) | Omega SMPW/HMPW datasheet copy; Omega xMQSS catalog page copy | 200 | SMPW -29 to 180 C; molded plug body 220 C |
| 2026-12-11 05:45 | lab-browser-values.md (Run 10 main thread) | dwyeromega.com SMPW-K-F product page and spec sheet | read through the lab browser | product page limits, cited as Omega_SMPWKF_page |
| 2026-12-11 05:50 | parker.com; promo.parker.com (curl) | ORD-5700.pdf; O-ring e-handbook Coefficient-of-Thermal-Expansion page | 403 | none; Table 2-5 read in the 2007 edition (mfc.arizona.edu copy) and the 2018 edition (marcorubber.com copy, the parent's ParkerORD5700): same numbers |
| 2026-12-11 05:50 | victrex.com (curl) | https://www.victrex.com/-/media/downloads/datasheets/victrex_tds_450g.pdf | 200 | PEEK 450G properties |
| 2026-12-11 05:51 | WebSearch (fork B) | Delrin 100P NC010 data sheet; Celanese Delrin data sheet | 10-14 hits | Protolabs-hosted UL Prospector sheet for 500P NC010 (maker's own 100P sheet not reached: materialdatacenter.com timed out, Scribd copies not used) |
| 2026-12-11 05:52 | viton.com (curl) | viton-selection-guide.pdf; viton-hvc-whitepaper-2021.pdf | 200 | no thermal conductivity, specific heat or density; temperature-limit text left to the parent |
| 2026-12-11 05:53 | OSTI API; NASA NTRS API; OpenAlex; Semantic Scholar | Viton thermal conductivity specific heat; fluoroelastomer thermal conductivity specific heat | OSTI 10 unrelated hits; NTRS 1 unrelated; OpenAlex daily budget exhausted (shared IP); S2 no hits | none |
| 2026-12-11 05:56 | media.schott.com; schott.com (curl) | SCHOTT Technical Glasses brochure (2020-04-14) and four media IDs from WebSearch | 429 or other documents | none (8250 upper working temperatures and thermal stress resistance still needed) |
| 2026-12-11 05:50 | PDF (Parker ORD 5700, distributor copy) | Fig. 2-28 Seal Life at Temperature, p. 2-27; section 2.13.2 p. 2-25 | 5 curves in one vector path | FKM curve vector-extracted to parker_fkm_seal_life_fig2_28.csv (digitize_parker_fig2_28.py); 1000 h basis row added to part_ratings_compiled.csv |
| 2026-12-11 05:47 | curl (lesker.com; accuglassproducts.com) | QF50-200-SRV and O-V330 pages; 9D-K40 (100201) and 100330 cable pages (KF50 tee parts, mechanical BOM) | 200 | tee O-ring, feedthrough and cable ratings |
| 2026-12-11 05:45 | asm.matweb.com | search/SpecificMaterial.asp?bassnum=MA6061t6 | connection timed out (40 s) | nothing; listed in needs-full-text.md |
| 2026-12-11 05:45 | trc.nist.gov | cryogenics/materials/6061 Aluminum/6061_T6Aluminum_rev.htm | 200 | NIST fits for k, cp, E, expansion (4-300 K) |
| 2026-12-11 05:46 | OpenAlex API | search: Overview of aluminum alloy mechanical properties during and after fires | rate limit exceeded (shared IP budget) | switched to Crossref |
| 2026-12-11 05:46 | Crossref API | query: Overview of aluminum alloy mechanical properties during and after fires Summers | 3 hits | DOI 10.1186/s40038-015-0007-5 (CC BY); Springer PDF blocked by a JavaScript client challenge; not used |
| 2026-12-11 05:46 | WebSearch | 6061-T6 aluminum alloy datasheet pdf typical properties (producers) | 10 links, no producer datasheet | none kept |
| 2026-12-11 05:47 | WebSearch + everyspec.com | MIL-HDBK-5J pdf; download.php?spec=MIL_HDBK_5J.139.pdf | 200, 70.9 MB, 1733 pp. | Sec. 3.6.2 (6061): Table 3.6.2.0(b2), Figs. 3.6.2.0, 3.6.2.2.1(b), 3.6.2.2.4 |
| 2026-12-11 05:52 | curl (cathode.com) | temp.htm (HeatWave temperature controllers) | 200 | no numeric ramp limit for HeatWave heaters; controllers have programmable ramps and soft start (noted in README) |
| 2026-12-11 05:53 | curl (viton.com) | https://www.viton.com/en/-/media/files/viton/viton-selection-guide.pdf | 200, same MD5 as the materials helper's copy | Viton heat limits (204 C indefinite in air aging; 3,000 h at 232 C to 48 h at 316 C) |
| 2026-12-11 05:52 | WebSearch (fork B) | total hemispherical emissivity oxidized copper ...; emissivity table pdf infrared thermometer manufacturer ... | 10 and 19 hits | leads: Sandia SAND2018-13271, SAND84-0237, NASA NTRS 19980228304, Optris table |
| 2026-12-11 05:52 | publications.vtt.fi (curl) | https://publications.vtt.fi/pdf/tiedotteet/2005/T2299.pdf | 200 | 304 stainless emissivity (Tables 3-4; Figs. 33-34 vector-extracted) |
| 2026-12-11 05:52 | omega.com (curl) | https://www.omega.com/en-us/resources/emissivity-of-common-materials | 403 | none |
| 2026-12-11 05:53 | sandia.gov; osti.gov (curl) | publication page; https://www.osti.gov/servlets/purl/1483461 (first try truncated over HTTP/2, re-fetched with --http1.1) | 200 | SAND2018-13271 Tables 2-3, 2-4, 3-1 |
| 2026-12-11 05:53 | pubdocserve.sandia.gov (curl) | SAND84-0237 (total normal emittance of copper, solar furnace) | 200 (scanned) | not used: copper oxidized during the runs and the OCR of its table is unreliable |
| 2026-12-11 05:53 | core.ac.uk (curl) | /download/225175575.pdf (Ramanathan and Yen, copper emissivity) | 403 | none |
| 2026-12-11 05:54 | ntrs.nasa.gov (curl) | citation 19980228304 and its PDF (Wade 1959) | 200 (scanned) | 347 stainless and alumina text values, read from page images |
| 2026-12-11 05:54 | optris.com (curl) | https://optris.com/us/technology/emissivity-table/ | 200 | stainless and copper rows (cross-check) |
| 2026-12-11 05:56 | WebSearch (fork B) | total emittance fused silica / fused quartz NASA | 10 hits | none relevant (fused quartz emissivity left open) |
| 2026-12-11 05:52 | MIL-HDBK-5J (local copy) | Sec. 2.7 austenitic stainless steels: Table 2.7.1.0(b), Figs. 2.7.1.0, 2.7.1.1.1(a), 2.7.1.3.4 | found by caption search (pp. 274-290 of the PDF) | room-temperature allowables, K/C/alpha(T), Fty(T), E(T) ratio -> materials_ss304_316.csv |
| 2026-12-11 05:55 | srd.nist.gov reprint (local copy) | Ledbetter and Naimon 1974, Fig. 9 (p. 928) | raster figure | polycrystal E(T) line digitized at 600 dpi -> materials_copper_ofhc.csv |
| 2026-12-11 05:56 | WebSearch | Ho Powell Liley; MIL-HDBK-5J; Outokumpu handbook; Special Metals 600; 6061 producer datasheets | see rows above | WebSearch used only to locate files; every number was read from the fetched file |
