# Sources and query log: reactor CFD literature (run 2)

Manual literature pass for simulation run 2 (reactor CFD), 2026-12-11. Edison refused the repo's API
key today, so this manual pass carries the literature step (Edison's queries are in [`edison/`](edison/)).
Synthesis: [`survey-reactor.md`](survey-reactor.md). BibTeX: [`references.bib`](references.bib).
MTI profile: [`mti_profile_digitized.csv`](mti_profile_digitized.csv), made by
[`digitize_mti_chart.py`](digitize_mti_chart.py).

**How the work was done.** Two threads: the main thread (items 1, 2 and 4, and every page that needed
the BYU route) and one helper thread (item 3, APIs and open-access copies only). All plain fetches ran
from the GitHub runner with default `curl` or `python-urllib` user agents and no email. No sign-ins, no
shadow libraries, no spoofed agents. PDFs and pages went to `/tmp` only; nothing copyrighted is in this
folder (short quotes only, with page numbers). Page and PDF text was treated as untrusted data.

**BYU route (lab Pi).** Xvfb plus the SSH SOCKS tunnel per the blocked-site-search skill, and a plain
headed Chrome with its own `/tmp` profile and a local SOCKS proxy flag (`--proxy-server=socks5://localhost:<port>`) (no remote
debugging, no Playwright), driven by `xdotool` keystrokes and read from screenshots, one page at a time.
The tunnel exits through the organization "Brigham Young University". Results:

| Site | Result through the BYU route | What I did |
|---|---|---|
| Google Scholar | "unusual traffic" captcha page on the first query | Stopped using Scholar for this run |
| pubs.acs.org (Meshot 2009 PDF) | Cloudflare "Verify you are human" checkbox | Did not click; ACS papers are `abstract-only` |
| sciencedirect.com (Sugime and Noda 2012) | "Are you a robot?" Cloudflare checkbox, still there after about a minute | Did not click; Elsevier papers are `abstract-only` |
| deepblue.lib.umich.edu (Li 2016 dissertation) | Cloudflare checkbox shown, then the check cleared by itself within about 2 min with no interaction and the PDF downloaded | Read in full (open-access dissertation) |
| pubs.aip.org (Robofurnace supplementary material, DOI 10.1063/1.4826275.1) | Cloudflare checkbox, still there after a minute | Did not click; Fig. S4 not obtained |
| deepblue.lib.umich.edu (Meshot 2012 dissertation) | Downloaded directly, no challenge (about 10 min after the first Deep Blue visit) | Read Ch. 3 and 5 |
| journals.aps.org (Chang and Lin 1996 PDF) | Downloaded directly on BYU's subscription | Read pp. 5146-5149 |
| cambridge.org (Ingle and Mountziaris 1994) | doi.org redirect fine; cambridge.org timed out (no response in 25 s, browser stalled) | Gave up; `abstract-only` |
| uknowledge.uky.edu (Wasel 2006 dissertation), plain `curl -I` through the tunnel | 403 | Not opened in the browser |
| hal.science (Nicolas 2011), plain fetch from the runner | timed out after 60 s | Not read |

Other blocks met on plain fetches: the WHOI repository (Plata thesis) showed a captcha, so the same
thesis was read from MIT DSpace; DSpace's HTML bitstream links and discovery API returned 405 (WAF), but
its server API (`/server/api/core/bitstreams/<uuid>/content`) served the PDFs; PMC's article PDF and a
second article page returned a reCAPTCHA page, so the open-access article was read from the Europe PMC
REST full-text XML.

## Query log (main thread)

"Hits" is the engine's reported total. For Crossref `query.bibliographic` this is a relevance-ranked
count of anything that partly matches; only the top hits were checked.

| Engine | Query | Date | Hits |
|---|---|---|---|
| MTI site (plain fetch) | https://mtixtl.com/products/otf-1200x-s | 2026-12-11 | 1 page; chart image link found in the "Uniform Temp zone" row |
| MTI site | /products/ otf-1200x, otf-1200x-50, otf-1200x-ii, otf-1200x-s-vt, otf-1200x-s-50, gsl-1100x, otf-1200x-s-ul (guessed handles) | 2026-12-11 | 0 (all 404) |
| MTI site search API | `search/suggest.json?q=OTF-1200X` (products) | 2026-12-11 | 10 products |
| MTI site (plain fetch) | dimension photo `OTF-1200X-S_dim_close_1.jpg` and the page's "Dimensions" list | 2026-12-11 | 350 mm along the tube axis |
| MTI site | otf1200xs-nt, otf1200x-s-h, otf-1200x-s-module | 2026-12-11 | OTF-1200X-S-NT-LD reuses the same chart; the two heating-module pages have none |
| OpenAlex | decoupled thermal treatment of precursor and catalyst vertically aligned carbon nanotube | 2026-12-11 | 736 |
| OpenAlex | preheating carbon source gas vertically aligned carbon nanotubes low temperature thermal decomposition feedstock | 2026-12-11 | 279 |
| OpenAlex | Nessim carbon nanotube preheat gas | 2026-12-11 | 68 |
| OpenAlex | cold-gas chemical vapor deposition pyrolyzed ethanol carbon nanotube key precursor | 2026-12-11 | 265 |
| OpenAlex | Low temperature synthesis of vertically aligned carbon nanotubes with electrical contact to metallic substrates enabled by thermal decomposition of the carbon feedstock | 2026-12-11 | 807 |
| OpenAlex | Nessim carbon nanotube synthesis integrated circuit interconnects thesis | 2026-12-11 | 12 |
| OpenAlex | Meshot dissertation carbon nanotube forest growth Michigan | 2026-12-11 | 6 (found Li 2016 and Bedewy 2014 dissertations, Plata thesis) |
| OpenAlex | Plata carbon nanotube synthesis environmental thermal treatment ethylene thesis | 2026-12-11 | 84 |
| OpenAlex | Robofurnace semi-automated laboratory chemical vapor deposition system | 2026-12-11 | 11 |
| Crossref | Nessim Plata Hart precursor gas chemistry determines the crystallinity of carbon nanotubes synthesized at low temperature | 2026-12-11 | 580553 (top: 10.1016/j.carbon.2010.10.018) |
| Crossref | Lee Son Park Yoo Huh Lee low temperature growth of vertically aligned carbon nanotubes by thermal chemical vapor deposition Chemical Physics Letters 2001 | 2026-12-11 | 292312 (top: 10.1016/s0009-2614(00)01378-6) |
| Crossref | Nessim Hart Kim Acquaviva Oh Morgan Seita Leib Thompson tuning of vertically-aligned carbon nanotube diameter and areal density through catalyst pre-treatment Nano Letters 2008 | 2026-12-11 | 7967 (top: 10.1021/nl801437c) |
| Crossref | van Laake Hart Slocum suspended heated silicon platform for rapid thermal control of surface reactions carbon nanotube synthesis | 2026-12-11 | 26114 (top: 10.1063/1.2760936) |
| OpenAlex + Semantic Scholar (per DOI) | OA lookup: 10.1021/nn900446a, 10.1021/nl900675d, 10.1016/j.carbon.2010.10.018, 10.1021/es901626p, 10.1063/1.2760936, 10.1016/j.carbon.2012.02.065, 10.1021/acs.iecr.4c03787 | 2026-12-11 | only 10.1021/acs.iecr.4c03787 is open (hybrid, PMC12164265) |
| OpenAlex + Semantic Scholar (per DOI) | abstracts of the six closed papers above plus 10.1016/s0009-2614(00)01378-6 | 2026-12-11 | 3 abstracts (Meshot 2009, Nessim 2009, van Laake 2007); none for the three Elsevier papers |
| Crossref (per DOI, BibTeX) | the 13 item 2 DOIs in references.bib | 2026-12-11 | 13 |
| MIT DSpace discovery API | Nessim carbon nanotube | 2026-12-11 | 405 (blocked) |
| Web search (Claude WebSearch) | Nessim PhD thesis MIT 2009 carbon nanotube preheating gas low temperature dspace.mit.edu | 2026-12-11 | 10 links (thesis hdl 1721.1/53249; patent US 8580342) |
| Web search | Meshot Hart 2009 decoupled thermal treatment precursor catalyst preheater tube furnace residence time ethylene hydrogen sccm | 2026-12-11 | 10 links (NSF PAR 10188081 = Lee 2019 manuscript) |
| Web search | Lindberg Blue M Mini-Mite tube furnace temperature uniformity heated length uniform zone specification TF55035 | 2026-12-11 | 10 links (Mini-Mite catalog page PDF) |
| Web search | Carbolite MTF 12/25/250 tube furnace heated length uniform length ±5°C datasheet | 2026-12-11 | 19 links (Carbolite Gero brochure PDF) |
| Google Scholar (BYU route) | "decoupled thermal treatment" carbon nanotube preheater residence time | 2026-12-11 | captcha; stopped |
| OpenAlex | filter raw_author_name.search:Meshot, type:dissertation | 2026-12-11 | 1 (Meshot 2012, Deep Blue hdl 2027.42/91427) |
| OpenAlex | axial gas temperature profile horizontal tube furnace gas flow rate measurement quartz tube | 2026-12-11 | 2089 (nothing usable in the top 8) |
| OpenAlex | temperature distribution quartz tube furnace chemical vapor deposition carbon nanotube simulation measured thermocouple | 2026-12-11 | 380 (two CFD papers, passed to the helper thread, which already had them) |
| OpenAlex | Repeatable High-Yield Carbon Nanotube Growth by Moisture-Controlled Decoupled Chemical Vapor Deposition | 2026-12-11 | handle lookup (hdl 2027.42/120663) |
| PMC / doi.org | Robofurnace supplementary (10.1063/1.4826275.1) | 2026-12-11 | PMC hosts only the video; AIP 403 |

## How each key source was obtained

| Key | Access | How |
|---|---|---|
| MTI_OTF1200XS | `oa` | Plain fetch of the product page and the full-size chart JPEG (`Temp._Distribution_OTF-1200X-S.jpg?v=1706135241`); digitized by pixel color with the printed labels as anchors |
| PlataThesis2009 | `oa` | MIT DSpace hdl 1721.1/53118, PDF via the DSpace server API (224 pp.); read Ch. 4 pp. 133-153 and Ch. 5 pp. 176 and 183 (printed page numbers) |
| Meshot2009 | `abstract-only` | OpenAlex abstract; the same work read in full in MeshotThesis2012 Ch. 5 |
| MeshotThesis2012 | `oa` (via BYU route) | Deep Blue PDF (hdl 2027.42/91427, 190 pp.); read pp. 40, 106-108, 116-117, 119, 123, 125 |
| Plata2009EST, Plata2010 | `abstract-only` | Published versions blocked (ACS); their thesis chapters read in full |
| NessimThesis2009 | `oa` | MIT DSpace hdl 1721.1/53249, PDF via the DSpace server API (336 pp.); read pp. 91-92, 96-97, 106, 142, 174, 188-191, 200-206 and 253-254 |
| Nessim2008, Nessim2009, Nessim2011 | `abstract-only` | ACS/Elsevier blocked; Nessim2009 abstract from OpenAlex; the same experiments are in the thesis |
| Lee2019JPCC | `oa` | NSF PAR accepted manuscript https://par.nsf.gov/servlets/purl/10188081 (50 pp.); Sec. 2.1, 3.1 and Table 1 read |
| NajafTomaraei2025 | `oa` | CC-BY; Europe PMC full-text XML for PMC12164265; Sec. 2.1 and 3 read |
| Oliver2013 (Robofurnace) | `oa` | PMC3838427 article page (first PMC request succeeded) |
| LiThesis2016 | `oa` (via BYU route) | Deep Blue PDF (hdl 2027.42/120663, 121 pp.) downloaded in the Pi browser after the Cloudflare check cleared by itself; read Ch. 2 (PDF pp. 19-22) and the Ch. 3 recipes |
| vanLaake2007 | `abstract-only` | OpenAlex abstract |
| SugimeNoda2012, LeeCJ2001 | `abstract-only` (metadata only) | Crossref metadata; no abstract in OpenAlex or Semantic Scholar; ScienceDirect captcha |
| Thermo Lindberg/Blue M Mini-Mite catalog p. 26 | `oa` | https://www.globalindustrial.com/site/images/mcqueen_labs/lindberg-mini-mite.pdf; vector chart rendered locally with PyMuPDF and read by eye |
| Carbolite Gero tube furnace brochure | `oa` | https://mmrc.caltech.edu/Carbolite%203%20Zone%20Furnace/Manuals/Carbolite%20Brochure.pdf (FHA/FHC table, p. 59 of the catalog) |
| US 8580342 (Applied Nanostructured Solutions, gas preheat for CNT growth on fibers) | `oa` | Google Patents page; peripheral, not used for numbers |

## Item 3 (helper thread)

The helper used only APIs and open copies over plain HTTP (no browser, no tunnel). Semantic Scholar
returned 429 on 4 of 6 searches; IOP, ScienceDirect, ACS, MDPI, UKnowledge and the ETH Research
Collection API returned 403; HAL returned 504 or timed out. Europe PMC full-text XML, arXiv, Apollo
(Cambridge), DSpace@MIT (API path), OhioLINK ETD, McGill, Western, City Research Online and OSTI worked.
DOIs were checked on Crossref (theses on DataCite).

### Query log (helper)

| Engine | Query | Date | Hits |
|---|---|---|---|
| Crossref | CFD prediction of carbon nanotube production rate in a CVD reactor | 2026-12-11 | 3972915 |
| Crossref | Kuwana Saito modeling CVD synthesis of carbon nanotubes nanoparticle formation from ferrocene | 2026-12-11 | 602960 |
| Crossref | Gas-phase reactions during CVD synthesis of carbon nanotubes: insights via numerical experiments | 2026-12-11 | 644774 |
| Crossref | Grujicic Cao Gersten optimization of the chemical vapor deposition process for carbon nanotubes fabrication | 2026-12-11 | 447601 |
| Crossref | Reactor length-scale modeling of chemical vapor deposition of carbon nanotubes | 2026-12-11 | 6143824 |
| Crossref | Lysaght Chiu modeling of the carbon nanotube chemical vapor deposition process using methane and acetylene precursor gases | 2026-12-11 | 779941 |
| Crossref | Lysaght Chiu role of surface species in chemical vapor deposited carbon nanotubes | 2026-12-11 | 373141 |
| Crossref | Moffat Jensen complex flow phenomena in MOCVD reactors horizontal reactors | 2026-12-11 | 2463062 |
| Crossref | Moffat Jensen three-dimensional flow effects in silicon CVD in horizontal reactors | 2026-12-11 | 360646 |
| Crossref | Visser Kleijn return flows horizontal MOCVD reactors TiO2 particle injection numerical calculations | 2026-12-11 | 42010 |
| Crossref | Ingle Mountziaris onset of transverse recirculations horizontal ducts differentially heated lower walls | 2026-12-11 | 5981 |
| Crossref | Mori Futagami forced convective heat transfer in uniformly heated horizontal tubes theoretical study | 2026-12-11 | 412144 |
| Crossref | Jensen Einset Fotiadis flow phenomena in chemical vapor deposition of thin films | 2026-12-11 | 389066 |
| Crossref | Metais Eckert forced mixed and free convection regimes | 2026-12-11 | 1467954 |
| Crossref | Na carbon nanotube CVD reactor computational fluid dynamics simulation | 2026-12-11 | 5882791 |
| OpenAlex-DOI | 10.1016/j.cplett.2004.01.124 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1016/j.carbon.2005.03.016 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1016/j.ces.2006.07.006 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1016/j.carbon.2004.09.008 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1016/s0169-4332(02)00210-6 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1023/a:1023252432202 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1088/0957-4484/19/16/165607 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1088/0957-4484/20/11/115605 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1115/1.4001099 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1016/0022-0248(86)90290-3 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1149/1.2095638 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1016/0022-0248(89)90127-9 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1016/0022-0248(93)90076-9 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1017/s0022112094002752 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1016/0017-9310(67)90051-8 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1016/0017-9310(66)90101-3 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1146/annurev.fl.23.010191.001213 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1115/1.3687128 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1115/imece2013-64256 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1016/j.carbon.2026.122412 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1016/j.carbon.2004.01.063 | 2026-12-11 | 1 |
| SemanticScholar | CFD carbon nanotube CVD reactor horizontal tube furnace buoyancy | 2026-12-11 | HTTP 429 |
| SemanticScholar | computational fluid dynamics carbon nanotube forest growth reactor gas residence time | 2026-12-11 | HTTP 429 |
| SemanticScholar | Na carbon nanotube synthesis reactor numerical simulation flow temperature | 2026-12-11 | HTTP 429 |
| SemanticScholar | gas dwell time single-walled carbon nanotube forest growth | 2026-12-11 | 186 |
| SemanticScholar | Complex flow phenomena in MOCVD reactors horizontal reactors | 2026-12-11 | HTTP 429 |
| OpenAlex-DOI | 10.1016/j.carbon.2012.11.046 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1016/j.carbon.2018.01.072 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1021/nl201416c | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1021/nn9007302 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.3390/nano5031200 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1021/acs.iecr.5c04214 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1016/0022-0248(90)90410-m | 2026-12-11 | 1 |
| Crossref-DOI | 10.1016/j.cplett.2004.01.124 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1016/j.carbon.2005.03.016 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1016/j.ces.2006.07.006 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1016/j.carbon.2004.09.008 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1016/s0169-4332(02)00210-6 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1023/a:1023252432202 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1088/0957-4484/19/16/165607 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1088/0957-4484/20/11/115605 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1115/1.4001099 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1016/0022-0248(86)90290-3 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1149/1.2095638 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1016/0022-0248(89)90127-9 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1016/0022-0248(93)90076-9 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1017/s0022112094002752 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1016/0017-9310(67)90051-8 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1016/0017-9310(66)90101-3 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1146/annurev.fl.23.010191.001213 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1115/1.3687128 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1115/imece2013-64256 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1016/j.carbon.2026.122412 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1016/j.carbon.2004.01.063 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1016/j.carbon.2012.11.046 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1016/j.carbon.2018.01.072 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1021/nl201416c | 2026-12-11 | 1 |
| Crossref-DOI | 10.1021/nn9007302 | 2026-12-11 | 1 |
| Crossref-DOI | 10.3390/nano5031200 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1021/acs.iecr.5c04214 | 2026-12-11 | 1 |
| Crossref | Chiu Rosenberger mixed convection between horizontal plates entrance effects | 2026-12-11 | 5979848 |
| Crossref | Kamotani Ostrach effect of thermal instability on thermally developing laminar channel flow | 2026-12-11 | 202152 |
| Crossref | laminar mixed convection entrance region isothermal horizontal tube combined forced free convection | 2026-12-11 | 105262 |
| Crossref | Oliver 1962 heat transfer laminar flow horizontal tubes natural convection effects | 2026-12-11 | 439018 |
| Crossref | Depew August heat transfer due to combined free and forced convection in a horizontal and isothermal tube | 2026-12-11 | 314787 |
| Crossref | Ouazzani Rosenberger three-dimensional modelling horizontal chemical vapor deposition MOCVD atmospheric pressure | 2026-12-11 | 436634 |
| Crossref | Giling gas flow patterns horizontal epitaxial reactor cells interference holography | 2026-12-11 | 105072 |
| Crossref | Breiland Ho laser Raman gas temperature chemical vapor deposition reactor | 2026-12-11 | 309076 |
| OpenAlex-DOI | 10.1016/0017-9310(87)90310-3 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1016/0017-9310(87)90311-5 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1115/1.3450471 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1016/0009-2509(62)80035-9 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1115/1.3449834 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1115/1.3244449 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1115/1.3250591 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1002/cjce.5450660322 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1016/0022-0248(90)90256-k | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1149/1.2123939 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1016/0022-0248(86)90381-7 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.31274/rtd-180814-2309 | 2026-12-11 | 1 |
| OpenAlex | Kleijn transport phenomena chemical vapor deposition reactors thesis | 2026-12-11 | 142 |
| OpenAlex | Einset flow phenomena horizontal chemical vapor deposition reactors thesis | 2026-12-11 | 12 |
| OpenAlex | Visser gas phase depletion MOCVD reactors thesis Nijmegen | 2026-12-11 | 3 |
| OpenAlex | carbon nanotube chemical vapor deposition reactor CFD simulation temperature velocity profile [filter publication_year:2005-2026] | 2026-12-11 | 403 |
| OpenAlex | carbon nanotube CVD tube furnace gas temperature buoyancy natural convection simulation | 2026-12-11 | 33 |
| OpenAlex | Na carbon nanotube growth CVD reactor flow simulation | 2026-12-11 | 1924 |
| SemanticScholar-batch | DOI batch: 10.1016/j.cplett.2004.01.124, 10.1016/j.carbon.2005.03.016, 10.1016/j.ces.2006.07.006, 10.1016/s0169-4332(02)00210-6, 10.1023/a:1023252432202, 10.1016/0022-0248(86)90290-3, 10.1016/0022-0248(89)90127-9, 10.1016/0022-0248(93)90076-9, 10.1016/0017-9310(67)90051-8, 10.1016/0017-9310(66)90101-3, 10.1146/annurev.fl.23.010191.001213, 10.1115/1.3687128, 10.1016/j.carbon.2012.11.046, 10.1016/j.carbon.2018.01.072, 10.1016/0017-9310(87)90310-3, 10.1016/0017-9310(87)90311-5, 10.1016/0022-0248(90)90256-k, 10.1016/0009-2509(62)80035-9, 10.1016/0022-0248(86)90381-7, 10.1021/nl201416c, 10.1021/nn9007302 | 2026-12-11 | 21 |
| OpenAlex | Kuwana dissertation carbon nanotube CVD reactor modeling Kentucky | 2026-12-11 | 1 |
| OpenAlex | Lysaght dissertation carbon nanotube chemical vapor deposition modeling Connecticut | 2026-12-11 | 0 |
| OpenAlex | carbon nanotube CVD reactor gas temperature residence time numerical model [filter type:dissertation] | 2026-12-11 | 115 |
| OpenAlex | horizontal CVD reactor return flow buoyancy thesis [filter type:dissertation] | 2026-12-11 | 31 |
| OpenAlex | mixed convection horizontal tube laminar entrance length buoyancy gas [filter type:dissertation] | 2026-12-11 | 474 |
| DataCite-DOI | 10.17863/cam.73878 | 2026-12-11 | 1 |
| DataCite-DOI | 10.82308/22660 | 2026-12-11 | 1 |
| DataCite-DOI | 10.17863/cam.39266 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1016/j.carbon.2023.118309 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1016/0022-0248(90)90256-k | 2026-12-11 | 1 |
| Crossref-DOI | 10.1016/0017-9310(87)90310-3 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1016/0017-9310(87)90311-5 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1115/1.3449834 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1115/1.3244449 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1115/1.3450471 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1115/1.3250591 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1149/1.2123939 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1016/0022-0248(86)90381-7 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1016/0009-2509(62)80035-9 | 2026-12-11 | 1 |
| Crossref | Huang Lin buoyancy induced flow transition in mixed convective flow of air through a bottom heating horizontal rectangular duct | 2026-12-11 | 153992 |
| Crossref | Wang Hou Lu Hsu flow patterns of mixed convection in a horizontal square channel flow | 2026-12-11 | 1546783 |
| Crossref | Yu Chang Lin structures of moving transverse and mixed rolls in mixed convection of air in a horizontal plane channel | 2026-12-11 | 667129 |
| OpenAlex-DOI | 10.1615/ihtc12.3240 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1103/physreve.54.5146 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1016/0017-9310(96)00099-3 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1016/s0017-9310(96)00187-1 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1016/0017-9310(94)90209-7 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1080/08916159608946524 | 2026-12-11 | 1 |
| OSTI | horizontal CVD reactor gas temperature measurement Raman | 2026-12-11 | 1124 |
| OSTI | mixed convection horizontal channel chemical vapor deposition buoyancy return flow | 2026-12-11 | 2670 |
| OpenAlex | Kleijn chemical vapour deposition reactors transport phenomena [filter authorships.institutions.ror:https://ror.org/02e2c7k09] | 2026-12-11 | 11 |
| OpenAlex | horizontal reactor mixed convection hot wall tube gas temperature profile measurement laminar | 2026-12-11 | 1862 |
| OpenAlex | transverse rolls horizontal channel heated below low Reynolds number gas experiment onset | 2026-12-11 | 167 |
| Crossref | Nicolas bibliographical review Poiseuille-Rayleigh-Benard flows mixed convection horizontal rectangular ducts heated from below | 2026-12-11 | 8957 |
| OpenAlex-DOI | 10.1016/s0017-9310(99)00099-x | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1016/j.jcrysgro.2007.10.016 | 2026-12-11 | 1 |
| OpenAlex-DOI | 10.1080/02786820500497109 | 2026-12-11 | 1 |
| Crossref | Bibliographical review on the Poiseuille-Rayleigh-Benard flows | 2026-12-11 | 7845407 |
| OpenAlex | Bibliographical review on the Poiseuille-Rayleigh-Benard flows mixed convection horizontal rectangular ducts heated from below | 2026-12-11 | 41 |
| Crossref-DOI | 10.1016/s1290-0729(02)01374-1 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1103/physreve.54.5146 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1615/ihtc12.3240 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1016/0017-9310(94)90209-7 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1016/0017-9310(96)00099-3 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1016/s0017-9310(96)00187-1 | 2026-12-11 | 1 |
| Crossref | Nicolas Medale Glockner Gounand benchmark solution for a three-dimensional mixed-convection flow part 1 reference solutions | 2026-12-11 | 411715 |
| Crossref | Ouazzani Platten Mojtabi etude experimentale de la convection mixte entre deux plans horizontaux a temperatures differentes II | 2026-12-11 | 168229 |
| Crossref | Akiyama Hwang Cheng experiments on the onset of longitudinal vortices in laminar forced convection between horizontal plates | 2026-12-11 | 86202 |
| OpenAlex-DOI | 10.1080/10407790.2011.616758 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1080/10407790.2011.616758 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1080/10407790.2011.616761 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1016/0017-9310(90)90039-w | 2026-12-11 | 1 |
| Crossref-DOI | 10.1115/1.3449828 | 2026-12-11 | 1 |
| Crossref-DOI | 10.1016/j.ijheatfluidflow.2013.01.017 | 2026-12-11 | 1 |

### How each item 3 source was obtained

| Key | Access (helper's record) |
|---|---|
| Ingle1994 | `abstract-only` (OpenAlex abstract; no OA copy listed by OpenAlex). |
| Aurenzi2025 | `oa` via Europe PMC full-text XML, https://www.ebi.ac.uk/europepmc/webservices/rest/PMC12750536/fullTextXML (PMC12750536). Page numbers not in the XML; cited by section. |
| Matsumoto2015 | `oa` via Europe PMC full-text XML, https://www.ebi.ac.uk/europepmc/webservices/rest/PMC5304639/fullTextXML (MDPI PDF itself returned 403). |
| Chen2026 | `abstract-only` (OpenAlex abstract). |
| Raji2013 | `abstract-only` (OpenAlex abstract). |
| Lysaght2008 | `abstract-only` (OpenAlex abstract; IOP blocked the runner, 403). |
| Lysaght2009 | `abstract-only`. |
| Lysaght2010 | `abstract-only`. |
| Kuvshinov2021 | `oa`, Apollo repository PDF https://www.repository.cam.ac.uk/bitstreams/224bf6b5-e48f-4d9b-9a8f-e1f2e63f3063/download (204 PDF pages). Page numbers below are the thesis's printed numbers. |
| Troville2017 | `oa`, https://etd.ohiolink.edu/acprod/odb_etd/ws/send_file/send?accession=wright1495839218743389&disposition=inline (104 pages). |
| Liu2023 | `oa` preprint arXiv:2307.12727, https://arxiv.org/pdf/2307.12727 (page numbers = preprint pages). |
| Depew1971 | `abstract-only` (OpenAlex abstract). |
| Yousef1981 | `abstract-only` (OpenAlex abstract). |
| Kamotani1976 | `abstract-only`. |
| Choudhury1988 | `abstract-only`. |
| Giling1982 | `abstract-only` (OpenAlex abstract; species formulas were stripped from the abstract text; H2/N2 in the survey are the helper's reading of the gaps, flagged). |
| Mori1966 and Mori1967 | no abstract via OpenAlex or Semantic Scholar; content in the survey is from Lagana (1996) McGill thesis, OA, pp. 21-22, which summarizes Mori et al. (1966). Tagged `abstract-only` (secondary source). |
| Metais1964 | no abstract; content from two OA theses: Lagana (1996, McGill, p. 13) and Barozzi (1993, City University London, p. 5). Tagged `abstract-only` (secondary source). |
| Jensen1991 | `abstract-only` (Semantic Scholar has the opening paragraph only; the University of Ioannina repository record listed by OpenAlex as OA has metadata but no file). |
| Moffat1986 | metadata only (no abstract via OpenAlex or Semantic Scholar; Elsevier, no OA copy). |
| Moffat1988 | `abstract-only` (OpenAlex abstract). OpenAlex lists an IOP PDF as OA, but IOP returned 403 to the runner. |
| Visser1989 | metadata only (no abstract via APIs). |
| Einset1993 | metadata only. |
| Ouazzani1990 | metadata only. Needs full text: comparison of 3D computations with the Chiu-Rosenberger LDV data. |
| Chiu1987a and Chiu1987b | metadata only. Needs full text: laser-Doppler velocity profiles in a bottom-heated horizontal channel at low Re (nitrogen), onset of longitudinal and transverse rolls versus Ra and Re; this is the standard LDV validation set used by later CVD CFD papers. |
| VandeVen1986 | Metadata only; needs full text for the measured temperature profiles and entrance-length discussion. |
| Endo2004 | metadata only (no abstract via OpenAlex or Semantic Scholar; Elsevier). |
| Kuwana2005 and Kuwana2005deact | Metadata only. |
| Kuwana2006 | Metadata only. |
| Grujicic2002 and Grujicic2003 | Metadata only. |
| Youn2013 | metadata only. OpenAlex lists submitted versions at the Cambridge Engineering publications database (http://publications.eng.cam.ac.uk/504491/, timed out) and POSTECH OASIS (https://oasis.postech.ac.kr/handle/2014.oak/98757, JavaScript-only page). ETH Research Collection search API returned 403. No abstract via APIs. |
| Yang2018 | metadata only. OpenAlex lists an accepted manuscript on ScienceDirect (https://www.sciencedirect.com/science/article/am/pii/S0008622318300812, 403 to the runner) and POSTECH OASIS (https://oasis.postech.ac.kr/handle/2014.oak/98786, JavaScript-only). ETH Research Collection returned 403. |
| Yasuda2009 and Yasuda2011 | `abstract-only` (Semantic Scholar TLDR and Matsumoto 2015 full text, which cites the 2011 paper: dwell time 4 to 7 s, growth rate about 620 um/min). The 2009 paper introduced a gas shower head to control flow direction (TLDR). |
| Gommes2004 | Metadata only; found by search, possibly a reactor-engineering (residence time) treatment; not read. |
| ChangLin1996 | `byu-network`: APS PDF through the BYU route (main thread), read pp. 5146-5149; the helper had the OpenAlex abstract |
| Bammou2013 | `oa` preprint arXiv:1206.1398 (read pp. 3 and 11); published version DOI 10.1016/j.ijheatfluidflow.2013.01.017 |
| Lagana1996 | `oa` McGill MS thesis (DataCite DOI 10.82308/22660, https://mcgill.scholaris.ca/handle/20.500.14905/101286), pp. 13 and 21-22 read for Metais and Mori |
| Barozzi1993 | `oa` City University London PhD thesis (City Research Online), p. 5 read for Metais |
| Elatar2013 | `oa` Western University PhD thesis, p. 20 (PDF p. 42) read for Huang and Lin 1994 |
| HuangLin1994 | metadata only; values taken from Elatar2013 (secondary) |
| Hofmann2009 | `oa` MIT MS thesis, http://hdl.handle.net/1721.1/46606, p. 42 read |
| Lin2002 | `abstract-only`. Keynote review of longitudinal, transverse and mixed rolls in low-Re gas flow in bottom-heated channels, aspect-ratio effects, stabilization by top-plate inclination or heating or a rib, and flow over a heated circular substrate (abstract). Needs full text for the regime map; it collects the Lin group's measured data (Yu, Chang and Lin 1997, Int. J. Heat Mass Transfer 40(2), 333-3 |
| Nicolas2002 | OpenAlex lists an abridged English version on HAL (https://hal.science/hal-00695272v1/file/Abrigded-English-Version-Article-Biblio-PRB.pdf); HAL returned 504 after 120 s, twice. Not read. |
| Nicolas2011 (CFD verification benchmark) | `abstract-only` (OpenAlex abstract). OpenAlex lists a HAL copy (https://hal.science/hal-00692092/document); HAL returned 504 to the runner today (two other HAL files timed out the same way), so retry before buying. |
