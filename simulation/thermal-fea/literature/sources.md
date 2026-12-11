# Sources and query log: run 1 literature (thermal FEA of the reaction cell)

Every query, engine, date and result count behind `ratings.csv`, `properties.yaml` and `references.bib`,
gathered on 2026-12-11. Edison was unavailable this run (403 at login), so everything is manual.
The work was split four ways: the lead agent (vendor ratings, convection correlations, contact
conductance, validation data, the lab Pi) and three helper agents with plain fetches only (gas
properties, solid properties, radiative properties). Their logs follow the lead agent's, lightly
edited (headings shifted). Paths under `/tmp/` and helper `scripts`/`_scripts` folders mentioned below
were scratch space on the runner and are not committed; no PDFs are committed.

How each source was read is tagged in `references.bib` notes and in `properties.yaml`
(`how_read`): `oa` (open full text), `byu-network` (full text through the lab Pi browser),
`page-read` (vendor or web page), `abstract-only`, `not-read` (metadata only). Google Scholar showed
a reCAPTCHA on the first query through the lab Pi, so it was not used further this run.

## Vendor ratings, correlations, contact conductance, validation data (lead agent)

### Vendor and maker pages (plain fetch unless noted; all read 2026-12-11)

Lesker's server omits its intermediate certificate, so `curl` fails verification; the pages were fetched
with Python `urllib` against the system CA bundle plus Sectigo's public intermediate (from the
certificate's own AIA URL), with Python's default user agent (curl's default got an empty body).

| Page | Result | Used for |
|---|---|---|
| lesker.com VPZL-450 product page | 200 | ramp 2-3 C/min, no direct thermal radiation; spec table (no max temperature) |
| lesker.com CF flanged Kodial viewports family page | 200 | bakeout to 350 C |
| lesker.com viewport technical notes (pgid 0-3, same text) | 200 | 350 C repeated bakeout, 2-3 C/min, 7056/Kodial annealed discs |
| lesker.com Kodial and vacuum viewport section pages | 200 | Kodial = alkali borosilicate 7056 |
| lesker.com AGV0250PVIF product page; AGV Series manual PDF | 200; 200 | 60 C bakeable; manual: gate seat 120 C, actuator 60 C |
| lesker.com QF40-150-SRV, QF63-SAVR, QF40XVC100 pages; O-V326, O-V336, O-V120 pages | 200 | FKM, -26 to 210 C |
| lesker.com GA-0450, C6-0450 pages; CF, KF, ISO technical notes | 200 | 450 C gasket bakeout; CF -196 to 450 C; KF/ISO 0 to 120-180 C |
| lesker.com flanges FAQ | 200 | nothing on temperature |
| accuglassproducts.com 100800 and 100970 pages (gzip bodies) | 200 | 250 C bake and operating |
| cathode.com h_uhv.htm; 102746a1.pdf | 200; 200 (vector drawing, no text layer) | 1200 C in O2; power values taken from part.yaml |
| mtixtl.com OTF-1200X-S, FL-25 pages; TQ25D1000 page | 200; 404 | furnace limits; silicone O-rings 300 C and the refractory-block warning |
| mse.ucr.edu MTI OTF-1200X manual (media/466) | 200 | nothing on flange temperature |
| victrex.com PEEK 450G data sheet page | 200 | Tg 143/150 C, Tm 343 C, RTI, CLTE, flexural stress vs T |
| viton.com product page; selection guide PDF; HVC white paper | 403 (runner); guide 200 through the lab Pi tunnel | Chemours 204 C indefinite, 232-316 C hours |
| content.thermon.com TSP0013 and TSP0010 PDFs | 403 (runner and Pi curl); TSP0013 200 in the Pi browser | 3-5 bare tracers per cemented tracer |
| insulation.org Insulation Outlook "Thermal Conducting Cements" | 200 | HTM k and U |
| cdn.toxicdocs.org DuPont document (search hit) | 200 | not used (OCR of an unrelated duct-joint bulletin) |
| trelleborg.com Viton sheeting page | 200 | not used (sheeting, not O-rings) |
| eprints.iisc.ac.in 84100 (cites wired/soldered bond conductances) | 403 | not read; values not used |

### Literature API queries (lead agent; date 2026-12-11)

| Engine | Exact query | Results | Used |
|---|---|---|---|
| Crossref | Radziemska Lewandowski heat transfer by natural convection from an isothermal downward-facing round plate in unlimited space | 1002676 | Radziemska2001 DOI |
| Crossref | Kuehn Goldstein correlating equations for natural convection heat transfer between horizontal circular cylinders | 508886 | Kuehn1976 DOI |
| Crossref | Scanlan Bishop Powe natural convection heat transfer between concentric spheres | 451731 | none (Raithby and Hollands used) |
| Crossref | Goldstein Sparrow Jones 1973 ...; Churchill comprehensive correlating equations ... | 429 (rate limit) | retried on OpenAlex |
| OpenAlex | natural convection mass transfer adjacent to horizontal plates Goldstein Sparrow Jones | 83 | none |
| OpenAlex | natural convection mass transfer adjacent to horizontal plates | 21255 | Goldstein1973 DOI |
| OpenAlex | Churchill Churchill 1975 correlating equation laminar free convection sphere | 239 | none (Churchill 1983 cited through Incropera) |
| OpenAlex | thermal contact conductance tube wound on cylinder heat tracing | 790 | none |
| OpenAlex | steam tracing heat transfer cement tracer pipe | 149 | none |
| OpenAlex | heat transfer from steam tracer to process pipe | 2897 | none |
| OpenAlex | thermal conductance line contact cylinder on flat gas gap | 34050 | none (own estimate instead) |
| OpenAlex | Whillier Saluja effect of materials and of construction details on the thermal performance of solar water heaters | 9 | none (paper not indexed) |
| OpenAlex | bond conductance tube sheet solar collector clamped soldered measurement | 137 | none |
| OpenAlex | measurement of bond conductance pipe and fin flat plate solar collector Garg | 54 | none |
| OpenAlex | bond conductance fin and tube locally made solar collector press fit | 78 | Badran2008 |
| OpenAlex | Calorimetric determinations of bond conductances in pipe and fin type flat-plate solar collectors | 21 | Garg1981 DOI |
| OpenAlex | Desktop growth of carbon-nanotube monoliths with in situ optical imaging | 68 | Hart2007 DOI |
| OpenAlex | cold wall CVD reactor graphene thermal model heater temperature simulation | 261 | Aurenzi2025 |
| OpenAlex | substrate heater power hydrogen atmospheric pressure versus vacuum heat loss | 5097 | none (Roiaz 2018 RSI looked relevant; blocked) |
| OpenAlex | cold-wall chemical vapor deposition carbon nanotube resistively heated substrate power | 2250 | none |
| OpenAlex | nanoCVD cold wall graphene resistive heating Bointon | 11 | ArjmandiTash2017 |
| OpenAlex | High quality monolayer graphene synthesized by resistive heating cold wall chemical vapor deposition | 996 | Bointon2015 (arXiv copy) |
| OpenAlex | Hart Slocum rapid growth flow-mediated nucleation millimeter-scale aligned carbon nanotube structures | 60 | none |
| OpenAlex | total hemispherical emissivity molybdenum temperature | 5113 | Otsuka2005 (not read) |
| OpenAlex | hemispherical total emittance alumina ceramic temperature dependence | 176 | NASA calorimetric report (OSTI 10180587) opened; values only in figures, not used |
| Semantic Scholar | paper lookups for 10.1016/j.enconman.2008.01.041 and 10.1016/0306-2619(81)90043-X | 2 | no abstracts |
| Crossref | DOI checks for every paper in this section | 20 | all resolved (one wrong guess for Goldstein 1973 and one for Radziemska 2001 corrected) |

### General web search (WebSearch tool; date 2026-12-11)

| Query | Used |
|---|---|
| Chemours Viton fluoroelastomer continuous service 204 °C heat resistance hours 232 260 288 316 technical bulletin pdf | viton.com media path (then the selection guide through the Pi) |
| Victrex PEEK 450G datasheet continuous use temperature 260 glass transition 143 °C UL RTI | Victrex data sheet URL |
| Thermon heat transfer cement tracer conductance Btu/hr ft °F bare tracer versus cemented tracer pipe | Thermon TSP0013; Insulation Outlook article |
| cooling coil copper tube wrapped around vacuum chamber stainless thermal contact soldered versus clamped thermal epoxy conductance W/m K per meter | nothing usable |
| "Whillier and Saluja" bond conductance "wiring or clamping" tubes sheet poor thermal contact Duffie Beckman | Garg and Rani 1981 (RePEc), Badran 2008 |

### Lab Pi (blocked-site-search; tunnel exits on Brigham Young University's network)

Plain `curl` through the SOCKS tunnel for files; for pages, the rig's Chrome (which opens a DevTools
port) was closed and a plain headed Chrome without remote debugging was started on the same display
and tunnel, driven only with `xdotool` (address bar, Enter) and checked with screenshots, one page at a
time. Screenshots were deleted after reading. `rig.sh stop` ran at the end.

| Target | Result |
|---|---|
| Google Scholar: `cold-wall CVD substrate heater power hydrogen atmospheric pressure heat loss carbon nanotube` | reCAPTCHA on the first query: Scholar not used further this run |
| viton.com selection guide PDF (curl) | 200, read |
| viton.com product page (curl) | 403 |
| Thermon TSP0013 PDF (curl 403; browser) | downloaded in the browser, read |
| Wiley PDF of Hart et al. 2007 (browser) | downloaded (BYU access), Experimental Section read |
| AIP PDF of Roiaz et al. 2018 RSI (browser) | Cloudflare human check: stopped |

## Gas property sources and query log (Run 1 thermal model)

Date of all queries and fetches: 2026-12-11 (UTC 05:31 to 05:42). Plain HTTP/API fetches and local
Python only; no browser automation, no lab Pi, no Google Scholar. Downloads were kept under
`/tmp/run1-lit/dl/gas/` and read with `python3 -I` scripts kept in `/tmp/run1-lit/gas-work/scripts/`.
Result counts are the engines' reported totals (relevance-ranked full-text matches, so large numbers
mean "everything mentioning these words"; only the top 20 to 25 hits of each were screened).

### 1. Literature query log (measured H2-Ar thermal conductivity)

| No. | Engine | Exact query string | Results | What was used |
|---|---|---|---|---|
| 1 | OpenAlex `works?search=` | thermal conductivity hydrogen argon mixtures | 52080 | Found Assael and Wakeham 1980 (H2 + Ne/Ar/Kr, 308 K), Ibbs and Hirst 1929, Mastovsky 1978 (dissociating, high T), Nasser and Sofrata 1980, Papari et al. 2005, Udoetok 2013, Clifford et al. 1981 (viscosity), a 2014 Chinese H2-Ar paper (imech dspace) |
| 2 | Semantic Scholar `paper/search` | thermal conductivity hydrogen argon mixtures | HTTP 429 (rate limit) | nothing; retried once at 05:34, again 429 |
| 3 | Crossref `works?query=` (rows=20) | thermal conductivity hydrogen argon mixtures | 1735808 | Same Mastovsky 1978 and Nasser-Sofrata 1980 hits; rest were noble-gas-only mixtures |
| 4 | OpenAlex | thermal conductivity binary gas mixtures H2 Ar | 5513 | Dickinson 1976 (noble gas + H2 analysis, CPL); nothing else on H2-Ar |
| 5 | Semantic Scholar | thermal conductivity binary gas mixtures H2 Ar | HTTP 429 | nothing; retried once, again 429 |
| 6 | Crossref | thermal conductivity binary gas mixtures H2 Ar | 2314186 | "THERMAL CONDUCTIVITY AND VISCOSITY OF GAS MIXTURES (thesis)", doi:10.2172/4303238 (Cheung 1958, OSTI) - became the data source |
| 7 | OpenAlex | heat conductivity argon hydrogen mixture measurement | 33400 | Repeat of Ibbs-Hirst 1929; 2011 Colorado parabolic-trough H2/Ar transition-regime work (low pressure, not continuum; 403 on fetch) |
| 8 | Semantic Scholar | heat conductivity argon hydrogen mixture measurement | 4640 | nothing relevant in top 25 |
| 9 | Crossref | heat conductivity argon hydrogen mixture measurement | 2436158 | nothing new |
| 10 | OpenAlex | thermal conductivity of gas mixtures hydrogen noble gases measurement | 28871 | nothing new |
| 11 | Semantic Scholar | thermal conductivity of gas mixtures hydrogen noble gases measurement | HTTP 429 | nothing |
| 12 | Crossref | thermal conductivity of gas mixtures hydrogen noble gases measurement | 3528564 | nothing new |
| 13 | OpenAlex | thermal conductivity binary mixtures diatomic monatomic gases hydrogen argon | 209 | nothing new |
| 14 | OpenAlex | thermal conductivity argon hydrogen gas mixture hot wire | 9116 | Assael-Wakeham 1980 again; Assael-Wakeham 1982 (H2-N2, not H2-Ar) |
| 15 | OpenAlex | Srivastava Barua thermal conductivity binary gas mixtures | 55 | IOP 1967 H2-N2/H2-CO2 and N2-Ar/O2-Ar papers (not H2-Ar) |
| 16 | OpenAlex | thermal conductivity hydrogen argon mixtures composition dependence measured | 18946 | nothing new |
| 17 | Crossref `query.bibliographic` | Srivastava Barua thermal conductivity binary mixtures diatomic monatomic gases | 1564609 | Srivastava and Barua 1960, J. Chem. Phys., doi:10.1063/1.1730711 (systems not confirmed; not read) |
| 18 | OpenAlex | thermal conductivity and viscosity of gas mixtures Cheung | 2250 | confirmed nothing else; Cheung thesis came from query 6 |
| 19 | NASA NTRS API | thermal conductivity hydrogen argon mixtures | 4 | irrelevant conference volumes |
| 20 | OSTI API v1 `records?q=` | thermal conductivity hydrogen argon mixtures | 25 shown (date-sorted) | irrelevant 2026 records |
| 21 | archive.org advancedsearch | Proc. R. Soc. A vol. 123 (3 phrasings) | 0 / 8 / 0 | no scan of the Ibbs-Hirst volume |

### 2. How each source was read

| Source (bib key) | Access | How read |
|---|---|---|
| Cheung1958 (OSTI 4303238) | open full text (OSTI scanned PDF, 149 pp.) | text layer searched with pypdf; Table VI pages 80-81 (PDF pages 83-84) rendered with PyMuPDF and read from the page image: H2-A at 0 C (ref. 30 = Ibbs and Hirst 1929) and H2-C2H4 at 25 C (ref. 38 = Kornfeld and Hilferding 1931). Thesis text (p. 89) reports its own Eq. 49 fits H2-A with 1.5 % mean deviation |
| IbbsHirst1929 | publisher PDF 403 (Cloudflare); Wayback 404 | abstract-only (Crossref); numbers taken from Cheung's tabulation |
| AssaelWakeham1980 | paywalled | abstract-only (Crossref): H2-Ar, transient hot wire, 35 C, 2-9 MPa, 0.2 %. Best modern H2-Ar data set; numbers not obtained |
| CliffordKestinWakeham1981 | paywalled | abstract-only: H2-Ar viscosity at 25 and 35 C, 0.1 MPa |
| Udoetok 2013 (doi:10.5098/hmt.v4.2.3008) | open per OpenAlex | fetch failed (connection error twice); not used |
| 2014 Chinese H2-Ar paper (imech dspace 311007/52046) | open per OpenAlex | slider captcha; not used (browser routes excluded by the task) |
| Mason-Saxena, Wilke, Lindsay-Bromley, Neufeld | paywalled | abstract and Crossref metadata; formulas implemented from Poling et al. (2001) and standard forms |
| Leachman2009, Assael2011H2, Muzny2013, Tegeler1999, Smukala2000, Assael2016C2H4 | Crossref/OpenAlex abstracts (Assael 2016 also OA at PMC5094801) | validity ranges taken from abstracts and titles |
| LemmonJacobsen2004, Sotiriadou2024 | abstract elided by publisher | Sotiriadou range from title; Lemmon-Jacobsen range NOT verified |
| CoolProp fluid pages (Hydrogen, Argon, Ethylene) | page-read | reference list and limits (Tmax: H2 1000 K, Ar 2000 K, C2H4 450 K); CoolProp 8.1.0 `get_fluid_param_string(fluid, "BibTeX-...")` gave the same keys (H2: Leachman-JPCRD-2009, Assael-JPCRD-2011-Hydrogen, Muzny-JCED-2013; Ar: Tegeler-JPCRD-1999, Lemmon-IJT-2004 for both k and mu; C2H4: Smukala-JPCRD-2000, Assael-JPCRD-2016-Ethylene-Propylene, Sotiriadou-IJT-2024-ethene) |
| NIST WebBook thermochemistry (C2H4, H2) | page-read | Shomate coefficients (Chase 1998, last reviewed 1965 for C2H4, 1977 for H2) |
| NIST WebBook fluid.cgi (H2, Ar) | page-read (tab-separated data) | spot check: all 5 printed digits match CoolProp at every 100 K point (H2 300-1000 K, Ar 300-1300 K) |
| GRI-Mech 3.0 transport.dat | page-read | LJ parameters for Chapman-Enskog |

### 3. Methods (short)

- Pure gases: CoolProp 8.1.0 `PropsSI(..., "T", T, "P", 101325, fluid)`. Values outside a correlation's
  stated range are flagged in `gas_properties.yaml` and replaced: H2 cp above 1000 K by NIST Shomate;
  C2H4 cp above 450 K by NIST Shomate; C2H4 mu above 450 K by Chapman-Enskog (GRI-Mech 3.0 LJ,
  Neufeld 1972 collision integral) scaled to the correlation at 400 K (factor 1.0164); C2H4 k above
  680 K by Chapman-Enskog mu times modified Eucken (1.32 + 1.77 R/Cv) scaled to Assael 2016 at 600 K
  (factor 1.148). H2 k and mu at 1100-1300 K are the correlations' own extrapolations (Muzny 2013
  states mu extrapolates reasonably to 2000 K; Assael 2011 makes no such statement).
- Mixtures (60/40 and 50/50 mol H2/Ar): Wilke 1950 for mu; Wassiljewa form for k with three A_ij
  choices (Mason-Saxena with epsilon 1.0 and 1.065, Lindsay-Bromley); cp mass-fraction weighted;
  ideal-gas density.
- Mixing-rule check: at the Ibbs-Hirst 273 K points, using the data set's own pure-gas values and
  CoolProp viscosities. Mason-Saxena is 9-11 % high (eps 1.0) or 5-8 % high (eps 1.065);
  Lindsay-Bromley is within -0.1 to +3.0 %. For H2-C2H4 at 298 K Mason-Saxena (eps 1.0) is within
  -5.4 to +0.3 %.

### 4. Gaps

- No H2-Ar thermal conductivity data above room temperature in hand; Assael-Wakeham 1980 (308 K,
  0.2 %) numbers not obtained (paywalled). The recommended mixture k at 400-1300 K rests on a
  mixing rule tested only at 273 K (and on 1929 katharometer data).
- Lemmon-Jacobsen 2004 stated temperature range for argon transport not read.
- C2H4 k above 680 K is an estimate (low confidence); C2H4 decomposes at the hot end anyway.
- No ternary (H2-Ar-C2H4) check; at a few percent C2H4 the binary H2-Ar values dominate.
- Lindsay-Bromley uses S_H2 = 79 K (convention for H2 and He as quoted in Poling et al.; not
  re-verified this session). With S_H2 = 1.5 Tb = 30.5 K it is +3.0 to +5.0 % above the 273 K data
  and the 60 % mix k is 2.9 % higher at 300 K (0.9 % at 1300 K).
- Scripts that produced every number: `/tmp/run1-lit/gas-work/scripts/` (`cp_props.py`,
  `compute.py`, `lb.py`, `make_yaml.py`; search scripts `search.py`, `search2.py`, `xref.py`).

## Solid material properties: query log and how each source was read

Compiled 2026-12-11 for the cold-wall CVD reaction cell thermal and thermal-stress model (300 to 1300 K).
Companion files: `solids_properties.yaml` (values, units, source ids, confidence) and `solids_refs.bib` (BibTeX).

### Method

- Searches and fetches used plain HTTP only: Crossref, OpenAlex, Semantic Scholar and OSTI APIs, a general web search tool to find maker data sheet URLs, direct `curl` downloads, and the Internet Archive (Wayback) for pages that block the runner (corning.com, parts of schott.com). No browser automation, no lab Pi, no Google Scholar.
- Every DOI was resolved on `api.crossref.org/works/<doi>` (NIST-JANAF on DataCite). Books or data sheets without a registered DOI say so in the BibTeX entry.
- PDFs were read as text with pypdf; the NIST scan of Ho, Powell and Liley (1972) has no text layer, so its tables were read from the page images.
- "How read" categories: **oa full text** (open full text read), **page-read** (the specific table or page read on a web page or PDF), **abstract-only**, **data sheet read** (maker or reseller sheet).
- Compiler spot checks against the downloaded files: SCHOTT 8250 data sheet values (CTE 5.0e-6/K at 20-300 C, Tg 490 C, annealing point 500 C, softening point 720 C, density 2.28 g/cm3, E 64 GPa, Poisson 0.21, k 1.2 W/(m K) at 90 C); SCHOTT TIE-33 p. 6 "values of 4 - 6 MPa for glass"; Kim 1975 (ANL-75-55) correlations for cp (p. 12), density (p. 19), linear expansion coefficient (p. 22) and k (p. 27). All matched.
- Known gaps are listed at the end.

### Kodial/7056/8250 glass and Kovar

| engine | exact query | date | result count | what was used |
|---|---|---|---|---|
| WebSearch (agent web search tool) | `SCHOTT 8250 glass data sheet Kovar sealing coefficient of thermal expansion transformation temperature pdf` | 2026-12-11 | 10 | media.schott.com ids of the 8250 EN and DE data sheets (also 8252, 8253, 8270, 8242, 8447 sheets, not used); brochure URL |
| WebSearch | `Corning 7056 glass properties strain point annealing point softening point Young's modulus Poisson` | 2026-12-11 | 10 | URL of the Corning 7056 PI sheet (then read via Wayback) |
| WebSearch | `Carpenter Kovar alloy technical datasheet thermal expansion 30 to 400 C thermal conductivity modulus of elasticity` | 2026-12-11 | 10 | Carpenter alloy page, High Temp Metals page, Ulbrich PDF |
| WebSearch | `SCHOTT "Technical Glasses" physical and technical properties brochure 8250 thermal stress resistance strain point` | 2026-12-11 | 17 | TIE-31 copies and optical-glass catalogs (not used), BOROFLOAT brochure id |
| WebSearch | `Kodial glass 7056 viewport Kovar sleeve maximum bakeout temperature thermal shock Lesker MDC` | 2026-12-11 | 10 | Nor-Cal Kodial page, Accu-Glass precautions PDF and product page; Vacgen sheet (Cloudflare challenge, not read) |
| WebSearch | `"7056" borosilicate glass "thermal conductivity" "specific heat" Kovar sealing properties table` | 2026-12-11 | 10 | Elan Technology glass property table |
| WebSearch | `SCHOTT technical glasses brochure pdf "thermal stress" "8250" "8330" table strain point` | 2026-12-11 | 10 | BORO-8330 sheet id (read, no thermal-shock data), TIE-32 mirror |
| WebSearch | `SCHOTT "Technical Glasses" brochure "thermal stress resistance" "R" "maximum temperature difference" "tensile stress" glass 8250 8330 "N/mm2" practical strength` | 2026-12-11 | 10 | nothing new |
| WebSearch | `SCHOTT TIE-33 "Design strength of optical glass and ZERODUR" pdf` | 2026-12-11 | 10 | two media.schott.com ids of TIE-33 (Version December 2015) |
| WebSearch | `NILO alloy K Special Metals technical bulletin specific heat thermal conductivity temperature Fe-29Ni-17Co pdf` | 2026-12-11 | 10 | Special Metals NILO bulletin SMC-031 |
| WebSearch | `SCHOTT BOROFLOAT 33 thermal properties pdf thermal conductivity specific heat capacity temperature dependence` | 2026-12-11 | 10 | Valley Design copy of the SCHOTT BOROFLOAT 33 brochure (proxy cp, k, RTG/RTS) |
| WebSearch | `Kovar "specific heat" J/kg K ASTM F15 alloy data sheet 0.105 Btu/lb` | 2026-12-11 | 10 | Wikipedia Kovar page (then page-read); Matmatch and Metal Suppliers Online values seen only in snippets |
| OpenAlex | `https://api.openalex.org/works?search=Kovar%20thermal%20conductivity%20specific%20heat` | 2026-12-11 | 1255 | none (top 10 off-topic) |
| OpenAlex | `https://api.openalex.org/works?search=thermal%20conductivity%20borosilicate%20glass%20temperature%20dependence` | 2026-12-11 | 7100 | none used (top 10 not about Kovar-sealing glass) |
| Semantic Scholar | `https://api.semanticscholar.org/graph/v1/paper/search?query=Kovar+thermophysical+properties+thermal+conductivity` | 2026-12-11 | no data returned (likely rate-limited) | none |
| Crossref | `query.bibliographic=Sharp Ginther Effect of composition and temperature on the specific heat of glass` | 2026-12-11 | 6185698 (relevance-ranked; top hit exact) | DOI 10.1111/j.1151-2916.1951.tb09128.x, then verified at /works/<doi> |
| Internet Archive availability API | `corning.com/media/worldwide/csm/documents/7056 PI sheet_Letter_032017_b.pdf` | 2026-12-11 | 1 snapshot (20250815023601) | Corning 7056 PI sheet, read from the capture |
| Internet Archive availability API | `corning.com/content/dam/corning/media/worldwide/csm/documents/fiches Verre pour poudre 7056.pdf` | 2026-12-11 | 0 | none |
| curl | corning.com 7056 PI sheet, 7056 French sheet, 7052 sheet | 2026-12-11 | HTTP 403 (Akamai "Access Denied"); WebFetch also 403; csmedia.corning.com does not resolve | blocked, used Wayback copy |
| curl / WebFetch | secure.schott.com "390768 row schott technical glasses view 2020 04 14" brochure | 2026-12-11 | DNS failure (curl exit 6, WebFetch ENOTFOUND); same path on www.schott.com returns a site-outage page | not read (this brochure has the thermal stress factor table) |
| curl | lesker.com viewport technical notes | 2026-12-11 | curl exit 60 (TLS certificate error) | not read |
| curl | vacgen.com Kodial spec sheet | 2026-12-11 | Cloudflare challenge page | not read |
| Internet Archive availability + CDX API | `www.schott.com/-/media/project/onex/shared/downloads/melting-and-hot-forming/390768-row-schott-technical-glasses-view-2020-04-14.pdf` | 2026-12-11 | 1 capture (20240718140520, stored 1048576 of 6416606 bytes) | SCHOTT Technical Glasses brochure, first ~17 pages read from raw PDF text streams (strength, strain point, use-temperature text); tables truncated |
| WebSearch | `Kovar thermal conductivity versus temperature 100 200 300 400 500 C W/m K data table Fe-Ni-Co sealing alloy` | 2026-12-11 | 10 | none (only room-temperature values; Engineering Toolbox not read) |
| OpenAlex | `https://api.openalex.org/works?search=Pyrex%207740%20thermal%20conductivity%20temperature` | 2026-12-11 | 492 | Antoniadis et al. 2020 reference correlations (DOI verified on Crossref; paywalled, Springer page not readable, S2 abstract elided) |
| WebSearch | `"Technical Glasses" "Physical and Technical Properties" SCHOTT pdf 8250 "Kovar"` | 2026-12-11 | 10 | confirmed the brochure lives only on schott.com; led to the Wayback capture |

**How each source was read**

- schott8250_ds: data sheet read (pypdf text), https://media.schott.com/api/public/content/139026c4382442498247cbac465be142 (EN, 02/2026) and the DE twin; text extraction puts the value after the unit (e.g. "10-6K-15.0" = 5.0 x 10^-6/K), checked against the DE sheet.
- corning7056_pi: data sheet read from the Internet Archive capture (corning.com blocks the runner), 2 pages, rev b 030617.
- elan_glass_table: page-read HTML table (column headers: CTE 0-300 C x10^-7, strain, annealing, softening, working points, density, dielectric constant).
- schott_tie33_2015: page-read PDF (SCHOTT's own media server), 20 pages; quote from p. 6, context from p. 2.
- schott_tie32_2018: page-read PDF from a third-party mirror (thepulsar.be); formulas p. 2, temperature rule p. 5.
- schott_borofloat33: page-read PDF (Valley Design copy), pp. 7-8; plotted k(T) and cp(T) curves not digitized.
- accuglass_precautions, accuglass_7056_vp: page-read (PDF and product page).
- nc_kodial: page-read (title and description only; no property values).
- carpenter_kovar_ds: data sheet read (4-page PDF linked as "DataSheet" from the Carpenter alloy page).
- htm_kovar: page-read HTML (same tables as Carpenter with metric columns).
- specialmetals_nilo: data sheet read (pypdf text of SMC-031, tables 2, 4, 10, 16).
- ulbrich_kovar: data sheet read (4-page PDF).
- wikipedia_kovar: page-read (tertiary; cp only, low confidence).
- sharp1951specific: Crossref metadata only; not read; no values used.
- schott_techglasses: page-read of the Internet Archive capture (truncated: 1 MiB of 6.4 MB); text recovered with a raw Flate-stream script (pypdf cannot open the truncated file); printed pp. about 14-17; no tables.
- antoniadis2020reference: Crossref metadata only; not read; no values used.

### 304/304L stainless, OFHC copper, 6061-T6 aluminum

| engine | exact query | date | result count | what was used |
|---|---|---|---|---|
| Crossref (works/DOI) | `10.2172/4152287` | 2026-12-11 | 1 | Verified: Kim, C., "Thermophysical properties of stainless steels", OSTI report, 1975-09-01 (ANL-75-55) |
| OSTI API | `"Thermophysical properties of stainless steels"` (rows=10) | 2026-12-11 | response not JSON (parse failed) | nothing; used the OSTI biblio page instead |
| OSTI biblio page | `https://www.osti.gov/biblio/4152287` | 2026-12-11 | 1 record | report number ANL-75-55, full-text link `/servlets/purl/4152287` |
| OSTI full text | `https://www.osti.gov/servlets/purl/4152287` | 2026-12-11 | 1 PDF (33 pp, scanned with text layer) | Eqs. 5, 16, 22, 28; Tables 7 and 10 (304L k, cp, density, mean CTE) |
| OSTI API | `thermophysical properties stainless steels Kim` (rows=10) | 2026-12-11 | 10 | nothing new |
| copper.org | `https://alloys.copper.org/alloy/C10100` | 2026-12-11 | 1 page | C10100 physical properties (k, cp, CTE to 572 F, E, G, density) and OS025/OS050 annealed yield |
| NIST TRC cryogenic | OFHC copper page (`OFHC_Copper_rev1.htm`) | 2026-12-11 | 1 page | fit coefficients for k (RRR 100), cp, CTE evaluated at 300 K |
| ASM/MatWeb | `asm.matweb.com/search/SpecificMaterial.asp?bassnum=MA6061T6` | 2026-12-11 | 0 (timed out twice, 30 s and 60 s) | nothing |
| AK Steel (legacy) | `aksteel.com/sites/default/files/2018-01/304304L201706_2.pdf` | 2026-12-11 | 0 (host does not resolve) | nothing |
| Cleveland-Cliffs | `clevelandcliffs.com/products/stainless-steel/austenitic/304-304l` | 2026-12-11 | 404 | nothing |
| WebSearch | `Cleveland-Cliffs 304/304L stainless steel product data bulletin pdf thermal conductivity mean coefficient of thermal expansion` | 2026-12-11 | 20 links | URL of CLF_ProductData_304-304LSS_052021.pdf |
| Cleveland-Cliffs PDF | `CLF_ProductData_304-304LSS_052021.pdf` | 2026-12-11 | 1 PDF (5 pp) | Tables 1-2 (RT and elevated 0.2 % YS), physical properties (density, k at 100/500 C, mean CTE 0-100/315/538/649 C, E, cp) |
| WebSearch | `Nickel Institute "High-temperature characteristics of stainless steels" 9004 pdf yield strength 304` | 2026-12-11 | 10 links | Euro Inox high-temperature brochure URL; Nickel Institute 2980 URL |
| Nickel Institute | `nickelinstitute.org/media/8da00e0d350e3e1/2980_nickelpubincoausteniticchromiumnickel.pdf` | 2026-12-11 | HTML page instead of PDF | nothing |
| Euro Inox PDF | `edelstahl-rostfrei.de/.../StainlessSteels_at_HighTemperatures_EN.pdf` | 2026-12-11 | 1 PDF (40 pp) | only the 17.2e-6/K (20-200 C) example for 1.4301; not used in YAML |
| WebSearch | `"Design Manual for Structural Stainless Steel" 4th edition pdf reduction factors elevated temperature 1.4301 k_E,θ thermal conductivity 14.6 + 1.27` | 2026-12-11 | 16 links | cedinox.es copy of SCI P413 |
| SCI P413 PDF | `cedinox.es/.../Design-manual-for-structural-stainless-steel-4ed-English.pdf` | 2026-12-11 | 1 PDF (284 pp) | Table 8.1 (kp0.2, kE for Austenitic I), Table 8.4 (mean CTE 20-1100 C), Eqs. 8.37 and 8.39 (cp, k), Table 2.2 fy |
| WebSearch | `6061-T6 aluminum data sheet pdf thermal conductivity 167 W/m-K coefficient of thermal expansion 23.6 modulus 68.9 GPa specific heat 0.896` | 2026-12-11 | 10 links | Proto Labs 6061 sheet; NIST 6061 page |
| Proto Labs PDF | `protolabs.com/media/h54d0gnp/2026-026-cnc-material-data-sheet_aluminum-6061-t651_t6.pdf` | 2026-12-11 | 1 PDF (2 pp) | k, cp (100 C), CTE (20-100 C), E, density, yield, melting range |
| Proto Labs PDF | `Protolabs.com/media/1021492/6061-t651-cnc.pdf` | 2026-12-11 | 1 PDF | downloaded, not needed |
| NIST TRC cryogenic | 6061-T6 and 304 pages | 2026-12-11 | 2 pages | fit coefficients for k, cp, E evaluated at 300 K / 293 K |
| OSTI API | `"6061" aluminum thermal conductivity temperature` (rows=20) | 2026-12-11 | 20 | nothing relevant (recent unrelated records) |
| OpenAlex | `search=6061 aluminum alloy thermal conductivity temperature dependence` (per-page 15) | 2026-12-11 | 2510 | found Tuli et al. 2026 (Mater. Res. Express) and Summers et al. 2015 (Fire Sci. Rev.) |
| Crossref (works/DOI) | `10.1088/2053-1591/ae5d08`, `10.1186/s40038-015-0007-5` | 2026-12-11 | 1 each | both verified |
| IOP PDF | `iopscience.iop.org/article/10.1088/2053-1591/ae5d08/pdf` | 2026-12-11 | 403 | blocked; abstract only (Semantic Scholar) |
| Semantic Scholar | `paper/DOI:10.1088/2053-1591/ae5d08?fields=title,year,externalIds,openAccessPdf,abstract` | 2026-12-11 | 1 | abstract, OA status (gold, CC BY) |
| OpenAlex | `works/doi:10.1088/2053-1591/ae5d08` | 2026-12-11 | 1 | OA location (same IOP URL) |
| Springer | `firesciencereviews.springeropen.com/counter/pdf/10.1186/s40038-015-0007-5`, `link.springer.com/content/pdf/10.1186/s40038-015-0007-5.pdf` | 2026-12-11 | bot challenge page | not read |
| OSTI API | `"thermal conductivity of AISI 304L stainless steel"` (rows=10) | 2026-12-11 | 8 | OSTI 7253632 (Graves et al. 1991) abstract |
| Crossref (bibliographic) | `Graves Kollie McElroy Gilchrist thermal conductivity AISI 304L stainless steel` (rows=3) | 2026-12-11 | 136884 (top 3 read) | verified 10.1007/BF00500761 (IJT 12(2) 409-415) |
| Crossref (works/DOI) | `10.6028/NBS.SP.260-90` | 2026-12-11 | 1 | verified Hust and Lankford 1984 |
| NIST nvlpubs | `nvlpubs.nist.gov/nistpubs/Legacy/SP/nbsspecialpublication260-90.pdf` | 2026-12-11 | 1 PDF (76 pp) | Table 4.3 stainless SRM k(T) 2-1200 K |
| OSTI API | `"Al-6061" OR "6061-T6" thermophysical properties thermal conductivity elevated temperature` (has_fulltext, rows=20) | 2026-12-11 | 20 | nothing relevant |
| Crossref (bibliographic) | `Ledbetter Naimon Elastic properties of metals and alloys II Copper` (rows=3) | 2026-12-11 | top 3 read | verified 10.1063/1.3253150 (JPCRD 3, 897-935, 1974); full text not fetched (lead for Cu E(T)) |
| OSTI API | `"Young's modulus" "type 304" stainless steel elevated temperature dynamic` (has_fulltext, rows=20) | 2026-12-11 | 20 | nothing relevant |
| Nickel Institute | 2980 publication page | 2026-12-11 | 1 page | download is behind an e-mail form; not used (never submit forms) |

#### How each source was read

- kim1975thermophysical: oa full text, https://www.osti.gov/servlets/purl/4152287 (OCR text layer of the scanned report; equations cross-checked against Tables 7 and 10). Covers 304L/316L, 300-3000 K, recommended for 304 too.
- clf2021ss304: data sheet read (PDF text), https://d1io3yog0oux5.cloudfront.net/_7ce3a04c09e74bf31ff5f89fc888db25/clevelandcliffs/db/1190/10510/file/CLF_ProductData_304-304LSS_052021.pdf . Two internal unit-conversion slips noted in the YAML (17.3 vs 9.9e-6/F; 134/114/88 MPa vs 20/17/13 ksi).
- sci2017designmanual: oa full text, page-read (pp. 114-116, 124-125 of the manual), https://www.cedinox.es/export/sites/cedinox/.galleries/publicaciones-tecnicas/Design-manual-for-structural-stainless-steel-4ed-English.pdf . Fire-design (EN 1993-1-2 based) values.
- hust1984srm: oa full text (NIST), Table 4.3, https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nbsspecialpublication260-90.pdf
- graves1991thermal: abstract-only (OSTI 7253632), doi:10.1007/BF00500761.
- nist_cryo_ss304, nist_cryo_cu, nist_cryo_al6061: page-read, fit coefficients evaluated at 293-300 K only.
- cda_c10100: data sheet read (HTML), https://alloys.copper.org/alloy/C10100
- protolabs2026al6061: data sheet read (PDF text), reseller sheet; medium confidence.
- tuli2026specific: abstract-only (IOP PDF 403). summers2015aluminum: not read (bot challenge); listed as leads for 6061 k(T), cp(T), E(T) and yield(T).
- ledbetter1974elastic: not read (DOI verified only); lead for E(T) of copper.

### Alumina (96 % and 99.5 %) and fused quartz

| engine | exact query | date | result count | what was used |
|---|---|---|---|---|
| Crossref API | `works/10.1111/j.1151-2916.1997.tb03074.x` | 2026-12-11 | 1 | Verified Munro 1997: J. Am. Ceram. Soc. 80(8) 1919-1928, Wiley |
| Semantic Scholar API | `paper/search?query=Evaluated+material+properties+for+a+sintered+alpha-alumina` | 2026-12-11 | 0 (HTTP 429, rate limited) | nothing |
| OpenAlex API | `works?search=Evaluated material properties for a sintered alpha-alumina` | 2026-12-11 | 7743 | Top hit = Munro 1997; no open-access copy listed |
| OSTI API | `records?q="sintered alpha-alumina" Munro&rows=5` | 2026-12-11 | 5 shown (rows=5) | nothing relevant |
| curl | `https://www.ceramics.nist.gov/srd/summary/ftgal2o3.htm` | 2026-12-11 | failed (no response) | nothing |
| curl (Wayback) | `web.archive.org/web/2016/https://www.ceramics.nist.gov/srd/summary/ftgal2o3.htm` | 2026-12-11 | 1 page | Fracture-toughness summary only; not used |
| curl | `https://srdata.nist.gov/CeramicDataPortal/Pds/Scdaos` | 2026-12-11 | 1 page | NIST SRD 150 "Sintered Alumina" table (Munro data): k, cp, CTE, E, nu, density, strength |
| DataCite API | `dois/10.18434/T42G62` | 2026-12-11 | 1 | Verified SRD 150 DOI (Crossref API: 404, as expected for a DataCite DOI) |
| Semantic Scholar API | `paper/search?query=Munro+evaluated+material+properties+sintered+alumina` | 2026-12-11 | 0 (HTTP 429) | nothing |
| WebSearch | `Heraeus fused silica quartz glass properties PDF thermal conductivity specific heat softening point annealing point strain point` | 2026-12-11 | 10 links | Heraeus OM 100 sheet, Momentive quartz page |
| WebSearch | `CoorsTek AD-96 alumina data sheet thermal conductivity coefficient of thermal expansion specific heat elastic modulus PDF` | 2026-12-11 | 10 links | Mirror of CoorsTek chart 8510-1042 |
| WebSearch | `Corning HPFS 7980 fused silica data sheet PDF strain point annealing point softening point thermal conductivity specific heat` | 2026-12-11 | 10 links | Distributor copies of Corning sheets (Edmund, Alkor, UQG) |
| WebSearch | `Heraeus Conamic HSQ fused quartz data sheet thermal conductivity 20 °C 100 °C 1100 °C specific heat J/(g×K) table pdf` | 2026-12-11 | 10 links | Heraeus HBQ 100 sheet (HSQ 300 column), Heraeus clear fused quartz page |
| WebSearch | `96% alumina thermal conductivity versus temperature 400 °C 800 °C W/mK data sheet Kyocera A476 OR CeramTec Rubalit 708` | 2026-12-11 | 10 links | Morgan AL600 sheet; no k(T) for 96 % found |
| curl | corning.com HPFS brochures (2015-07-21 and 2025-11 PDFs) | 2026-12-11 | HTTP 403 | nothing (used distributor copies) |
| curl | `https://technicalglass.com/technical-properties/` | 2026-12-11 | HTTP 403 | nothing |
| curl | `https://www.heraeus-conamic.com/knowledge-base/properties`, `https://www.qsil.com/en/material.html` | 2026-12-11 | HTTP 404 | nothing |
| curl | coorstek.com PDFs (media/1715, 4235, 4244) | 2026-12-11 | timeout | nothing (used mirror) |
| curl | globalspec CoorsTek AD-96 data sheet | 2026-12-11 | HTTP 403 | nothing |
| curl | `https://global.kyocera.com/prdct/fc/list/material/alumina/alumina.html` | 2026-12-11 | 1 page | No numeric table in the HTML; not used |
| curl | `https://www.accuratus.com/alumox.html` | 2026-12-11 | 1 page | 96 % alumina column |
| curl | `https://morgantechnicalceramics.com/media/2296/al600.pdf` | 2026-12-11 | 1 PDF | AL600 CTE by interval, k, density |
| curl | `https://www.heraeus-conamic.com/media/.../OM100_EN.pdf` | 2026-12-11 | 1 PDF | k, CTE (strain), cp from 20 to 1100 C; viscosity points |
| curl | `https://www.heraeus-conamic.com/media/.../HBQ100_EN.pdf` | 2026-12-11 | 1 PDF | Electrically fused quartz (HSQ 300) k and cp at 20/500-700/900-1000 C, CTE |
| curl | `https://www.heraeus-conamic.com/brands/clear-fused-quartz` | 2026-12-11 | 1 page | E, nu, density, strength, max working T, mean CTE |
| curl | `https://www.momentivetech.com/quartz-properties-2024` | 2026-12-11 | 1 page | Typical properties, viscosity points, design stress, IR edge and OH band |
| curl | Edmund copy of Corning "HPFS 7979, 7980 and 8655" (Feb 2014) | 2026-12-11 | 1 PDF | Viscosity points by grade, OH content, cp, k, CTE |
| curl | Alkor and UQG copies of Corning HPFS 7980 sheet (Sept 2003) | 2026-12-11 | 2 PDFs | E, nu, density, k = 1.30, CTE, OH |
| OpenAlex API | `works?search=thermal conductivity 96% alumina temperature dependence laser flash` | 2026-12-11 | 1846 | nothing usable in the top 8 (reviews, refractories) |
| WebSearch | `alumina thermal conductivity "15360" "5.85" Munro equation exp(-0.002 T)` | 2026-12-11 | 10 links | Equation form not confirmed anywhere open |
| curl | `https://www.osti.gov/pages/servlets/purl/1871898` (Wang and Hemrick 2022, doi:10.1002/ces2.10137) | 2026-12-11 | 1 PDF | Fused cast alumina refractory; not relevant, not used |
| curl | `https://www.electronics-cooling.com/1999/05/the-thermal-conductivity-of-aluminum-oxide/` | 2026-12-11 | HTTP 403 | nothing |
| curl | NIST SRD 30 records Z00625, Z00630, Z00317, Z00063 | 2026-12-11 | 4 pages | Z00317 is 96 % alumina but cryogenic only; data behind dynamic menus; not used |
| WebSearch | `alumina specific heat "1117" "411" exp(-0.006 T) Munro sintered alumina correlation` | 2026-12-11 | 10 links | Equation not confirmed; found NIST-JANAF Al-096 |
| curl | `https://janaf.nist.gov/tables/Al-096.txt` | 2026-12-11 | 1 table | alpha-Al2O3 cp(T), independent check of Munro cp |
| DataCite API | `dois/10.18434/T42S31` | 2026-12-11 | 1 | Verified NIST-JANAF SRD 13 DOI |

How each source was read:

- munro1997alumina: not read (paywalled, no OA copy found). Its evaluated values were taken from the NIST SRD 150 page that cites it. The k and cp correlations in the YAML are forms recalled from the paper and only checked against the NIST table (match within 1.2 % and 0.2 %); confidence medium for the equations, high for the tabulated points.
- nist_srd150_alumina: page-read (HTML text), https://srdata.nist.gov/CeramicDataPortal/Pds/Scdaos.
- coorstek_8510_1042: data sheet read (PDF text) from the University of Chicago mirror; columns mapped by position (19 materials) and cross-checked against the density row.
- accuratus_alumina: page-read (HTML text), 96 % column.
- morgan_al600: data sheet read (PDF text).
- heraeus_om100, heraeus_hbq100: data sheet read (PDF text) from heraeus-conamic.com.
- heraeus_clear_web: page-read (HTML text).
- momentive_quartz: page-read (HTML text).
- corning_hpfs_2014: data sheet read (PDF text), distributor copy (Edmund Optics). Transmittance curves are images and were not digitized.
- corning_7980_2003: data sheet read (PDF text), distributor copies (Alkor, UQG Optics).
- janaf_al2o3: data table read (plain-text NIST-JANAF table), converted to J/(kg K).

### Molybdenum, silicon, pure copper and aluminum

| engine | exact query | date | result count | what was used |
|---|---|---|---|---|
| Crossref API | works/10.1063/1.3253100 | 2026-12-11 | 1 | verified Ho, Powell, Liley 1972, JPCRD 1(2) 279-421 |
| Crossref API | works/10.1103/PhysRev.134.A1058 | 2026-12-11 | 1 | verified Glassbrenner & Slack 1964 (not read) |
| Crossref API | works/10.1063/1.555761 | 2026-12-11 | 1 | verified Desai 1986, Thermodynamic Properties of Iron and Silicon (not read) |
| Crossref API | works/10.1063/1.333965 | 2026-12-11 | 1 | verified Okada & Tokumaru 1984 |
| Crossref API | works/10.1007/BF02575261 | 2026-12-11 | 1 | verified White & Minges 1997 (not read, paywalled) |
| Crossref API | works/10.6028/nbsscipaper.171 | 2026-12-11 | 1 | verified Hidnert & Gero 1924 |
| DataCite API | dois/10.18434/T42S31 | 2026-12-11 | 1 | verified NIST-JANAF SRD 13 DOI |
| direct fetch | https://srd.nist.gov/JPCRD/ (index) | 2026-12-11 | redirect to nist.gov/srd | none |
| direct fetch (HEAD) | https://srd.nist.gov/JPCRD/jpcrd5.pdf ... jpcrd8.pdf | 2026-12-11 | 4 PDFs exist | jpcrd7.pdf = Ho et al. 1972 (143 pages, matches pp. 279-421) |
| direct fetch | https://srd.nist.gov/JPCRD/jpcrd7.pdf | 2026-12-11 | 1 (10.4 MB, image-only scan) | Al, Cu, Mo, Si recommended-value tables page-read (PDF pp. 27, 54, 87, 116) |
| direct fetch | https://janaf.nist.gov/tables/{Mo,Cu,Al,Si}-001.txt | 2026-12-11 | 4 tables | Cp(T) 298-1500 K |
| direct fetch | https://www.plansee.com/en/materials/molybdenum.html (two header sets) | 2026-12-11 | 403 both times | none (blocked) |
| OSTI API | "thermal expansion" molybdenum recommended values | 2026-12-11 | 10 shown (none relevant) | none |
| Semantic Scholar API | thermal expansion of molybdenum recommended values | 2026-12-11 | HTTP 429 (rate limited) | none |
| OpenAlex API | works?search=thermal expansion of molybdenum | 2026-12-11 | 48,758 | Hidnert & Gero 1924 (open, NIST); noted Miiller & Cezairliyan 1985 (1500-2800 K, out of range) |
| OpenAlex API | works/doi:10.1063/1.333965 | 2026-12-11 | 1 | Okada & Tokumaru abstract with the alpha(T) correlation |
| direct fetch | https://www.espimetals.com/index.php/technical-data/150-molybdenum | 2026-12-11 | 1 page | none (page content was not a Mo data sheet) |
| direct fetch | https://doi.org/10.6028/nbsscipaper.171 (NIST nvlpubs PDF) | 2026-12-11 | 1 (19 pages, text layer) | Table 8 average CTE 25-750 degC |
| OSTI API | title=thermal expansion metallic elements and alloys | 2026-12-11 | 1 (TPRC vol. 12, OSTI 5439716, no full text link) | none |
| OpenAlex API | works?search=thermophysical properties molybdenum recommended thermal expansion specific heat&filter=is_oa:true | 2026-12-11 | 795 | Lowden et al. 2015 ORNL/TM-2014/629 (OSTI 17076144) |
| direct fetch | https://www.osti.gov/servlets/purl/17076144 | 2026-12-11 | 1 (26 pages, text layer) | CINDAS Mo expansion equation (p. 5), dense-Mo k Table 2 (p. 11) |
| Crossref API | works/10.2172/17076144 | 2026-12-11 | 1 | verified ORNL report DOI |
| Crossref API | works?query.bibliographic=Desai Thermodynamic Properties of Manganese and Molybdenum 1987 | 2026-12-11 | 3,453,569 (top 3 read) | Desai 1987 Mn/Mo 10.1063/1.555794; Desai 1987 Al 10.1007/BF00503647 |
| WebSearch (standard) | molybdenum data sheet pdf thermal conductivity coefficient of thermal expansion specific heat 20 °C Plansee OR "H.C. Starck" | 2026-12-11 | 10 | Plansee CDN base-plate PDF; NETZSCH AN 034 |
| direct fetch | https://cdn.plansee-group.com/.../Base%20Plates%20for%20power%20electronics.pdf | 2026-12-11 | 1 (2 pages) | Mo CTE and k at 20 degC (quotes) |
| direct fetch | https://analyzing-testing.netzsch.com/.../AN%20034_Measurement%20of%20the%20Thermophysical%20Properties%20of%20Pure%20Molybdenum.pdf | 2026-12-11 | 1 (4 pages) | identified as ORNL Table 2 'Standard' source; figures only |

How each source was read:

- ho1972thermal: page-read. NIST-hosted scan https://srd.nist.gov/JPCRD/jpcrd7.pdf has no text layer; the CCITT page images were stitched, rotated and viewed. Tables "Recommended values [Temperature, T, K; Thermal Conductivity, k, W cm^-1 K^-1]" for Al (p. 305), Cu (p. 332), Mo (p. 365), Si (p. 394), transcribed and multiplied by 100. Remarks give the stated uncertainties (Al +/-2 to 3 % above room temperature; Mo +/-4 % at moderate T; Si +/-5 % 300-1000 K, +/-10 % at the highest T).
- nistjanaf: oa full text (tab-separated tables). Cp in J mol^-1 K^-1 divided by molar mass.
- okada1984precise: abstract-only (OpenAlex abstract, publisher full text closed).
- hidnert1924thermal: oa full text (text layer of NIST PDF; table images are JBIG2 and could not be rendered, so the first/second-heating column assignment was reconstructed from the text order; medium confidence).
- glassbrenner1964thermal, desai1986thermodynamic, white1997thermophysical: DOI verified only; not read.
- lowden2015thermophysical: oa full text (OSTI PDF text layer). The CINDAS equation is printed with 'T in degC' although it uses (T - 293); read here as dL/L0 in percent with T in K (flagged in the YAML notes). Table 2 'Standard' column (pure dense Mo) used as a cross-check of Ho et al.
- desai1987mnmo, desai1987al: DOI verified only; not read.
- plansee_baseplates: data sheet read (2-page PDF from Plansee's CDN; the plansee.com materials page returned 403).
- netzsch2013an034: oa full text read; it gives figures, not tables (k values taken from the ORNL reproduction).

### Gaps (not found or not read)

- Munro 1997 (J. Am. Ceram. Soc. 80, 1919; DOI verified) is paywalled and was not read; its evaluated values were taken from NIST SRD 150, which cites it. The k and cp correlations in the YAML are recalled forms marked unverified.
- Kodial/8250/7056: no maker k(T), cp(T), thermal stress factor or maximum temperature difference; the SCHOTT "Technical Glasses" brochure tables were in the truncated part of the only reachable copy. Allowable stress is SCHOTT generic guidance (TIE-33), and the thermal-shock limits are computed.
- Kovar: no maker k(T) or cp(T); cp from Wikipedia (low confidence).
- 304: no public ASME-type E(T); E(T) only from EN 1993-1-2 fire-design factors via SCI P413. The Nickel Institute high-temperature handbook needs an email form and was not used.
- OFHC copper: no E(T), elevated-temperature yield, or CTE above 300 C from a copper-alloy source (Ledbetter and Naimon 1974 is the verified lead for elastic constants).
- 6061-T6: no k, E or yield above room temperature (one paper returned 403, another hit a bot check).
- 96 % alumina: no k(T) or E(T); the YAML has a low-confidence scaled estimate. Fused silica: no E(T).
- Not read (DOIs verified): TPRC vol. 12, White and Minges 1997, Glassbrenner and Slack 1964, Desai 1986/1987 (silicon CTE is from the Okada and Tokumaru 1984 abstract).

## Emissivity sources: query log and how each source was read

Compiled 2026-12-11 for the Run 1 thermal model of the cold-wall CVD cell. Plain API and web fetches
only (OpenAlex, Semantic Scholar, Crossref, NASA NTRS, OSTI, publisher/repository PDFs); no lab Pi,
browser automation or Google Scholar. Downloads kept in `/tmp/run1-lit/dl/emis/` and read with
`python3 -I` scripts kept in `_scripts/` (pypdf text extraction; scanned NACA figure pages extracted as
images and read visually). Raw query results: `_scripts/log1.json` to `log5.json`; DOI checks:
`_scripts/dois1.json` to `dois4.json`.

### Summary at about 300, 800 and 1200 K (values in `emissivity.yaml`)

| Surface | ~300 K | ~800 K | ~1200 K | Type | Source id | Confidence |
|---|---|---|---|---|---|---|
| 304 polished (model) | 0.10 | 0.18 | 0.22 | model estimate, hemispherical | roger1979ss304 + davisson1924 | low |
| 304 polished parts (measured) | 0.14-0.17 | - | - | total hemispherical | shurtz2018sandia | high |
| 304 smooth as-received | 0.17-0.22 | - | - | total hemispherical | shurtz2018sandia | medium |
| 304 coarse | 0.33-0.39 | - | - | total hemispherical | shurtz2018sandia | high |
| 304 bead-blasted | 0.25 | 0.43 (813 K) | - | total hemispherical | shurtz2018sandia (Figueroa) | medium |
| 304 oxidized (950 C, 2 h) / well-oxidized | 0.63 / 0.67-0.72 | - | - | total hemispherical, ambient | shurtz2018sandia | high |
| Stainless stably oxidized (303 analog) | - | 0.80 | 0.86 | total hemispherical | wade1958nacatn4206 | medium |
| Stainless stably oxidized (347 analog) | - | 0.87 (589 K) | 0.91 (1366 K) | total hemispherical | wade1959nasamemo | medium |
| OFHC Cu polished | gap | gap | gap | - | ramanathan1977cu (not read) | - |
| Cu oxidized (1033 K, 40 min) | - | 0.59 (811 K) | 0.855 (1033 K) | total hemispherical | wade1958nacatn4206 | medium |
| 6061 polished | 0.04-0.05 | - | - | total hemispherical | shurtz2018sandia (T&D) | medium |
| 6061 machined, Rq 0.3-1.2 um | - | 0.08-0.10 (833 K, 5.14 um) | - | spectral normal | al6061ictea2019 | medium |
| 6061 anodized | 0.84 | - | - | total hemispherical | shurtz2018sandia | high |
| Alumina (flame-sprayed proxy) | gap | 0.69 (700 K) | about 0.5 (interpolated; 0.44 at 1366 K) | total normal | wade1959nasamemo | low |
| Mo clean (model) | 0.03 | 0.08 | 0.12 | model estimate | davisson1924 | low |
| Fused quartz | 0.73 | gap | gap | total hemispherical | schleiger1967 | medium |
| Si lightly doped, 390 um | gap (IR-transparent) | 0.12 (553 K) to 0.7 (923 K) | 0.7 | total hemispherical | timans1993 | medium |
| Si heavily doped | about 0.7 (extrapolated from 473 K) | 0.7 | 0.7 (1073 K) | total hemispherical | timans1993 | medium |
| VA-SWCNT forest | about 0.98 (0.2-200 um) | gap | gap | spectral absorptance | mizuno2009 | low |
| Low-density VA-MWCNT, visible | 0.9995 | - | - | absorptance | yang2008 | medium |

### Query log

"Result count" is the engine's reported total (OpenAlex `meta.count`, Crossref `total-results`, NTRS
`stats.total`, OSTI `X-Total-Count`, Semantic Scholar `total`). Crossref and OSTI totals are large
because they rank rather than filter. Semantic Scholar rate-limited the runner (HTTP 429) after one query.

| Engine | Exact query | Date | Result count | What was used |
|---|---|---|---|---|
| crossref | `Roger Yen Ramanathan temperature variation of total hemispherical emissivity of stainless steel AISI 304 1979` | 2026-12-11 | 138438 | Found and verified 10.1364/josa.69.001384 (roger1979ss304); also surfaced Sharma 1982 (AISI 321) |
| crossref | `Ramanathan Yen high-temperature emissivities of copper aluminum and silver 1977` | 2026-12-11 | 5527895 | Verified JOSA 67, 32 and AO 16, 2810 (abstracts only) |
| crossref | `Cezairliyan molybdenum hemispherical total emittance pulse heating` | 2026-12-11 | 882923 | NBS pulse-heating papers found are Ta/other metals above 1500 K; nothing for Mo 300-1300 K |
| crossref | `Mizuno black body absorber vertically aligned single-walled carbon nanotubes` | 2026-12-11 | 158973 | Verified 10.1073/pnas.0900155106 (mizuno2009) |
| crossref | `Yang Ci Bur Lin Ajayan experimental observation of an extremely dark material made by a low-density nanotube array` | 2026-12-11 | 17706 | Verified 10.1021/nl072369t (yang2008) |
| crossref | `Timans emissivity of silicon at elevated temperatures` | 2026-12-11 | 596112 | Verified 10.1063/1.355159 (timans1993); abstract numbers used |
| crossref | `Sato spectral emissivity of silicon 1967` | 2026-12-11 | 1365114 | Verified 10.1143/jjap.6.339 (sato1967) |
| openalex | `total hemispherical emissivity molybdenum temperature` | 2026-12-11 | 5113 | Leads: Matsumoto 1999, Otsuka 2005 (not readable); NACA TN 4206 (oxidized Mo) |
| openalex | `total hemispherical emissivity 304 stainless steel oxidized` | 2026-12-11 | 900 | Lead: Maynard 2010 (abstract); MU theses not retrieved |
| openalex | `emissivity oxidized 304 stainless steel temperature` | 2026-12-11 | 10840 | Hu 2020 JNWPU (abstract only); OSTI 5523323 (sodium-wetted 304, read, not used) |
| openalex | `total hemispherical emissivity copper oxidized` | 2026-12-11 | 8806 | NACA TN 4206 (used); Setien-Fernandez 2014 arXiv (read, spectral only) |
| openalex | `emissivity alumina temperature dependence total` | 2026-12-11 | 43315 | Mironov 2015 (no abstract); nothing used |
| openalex | `emissivity 6061 aluminum alloy` | 2026-12-11 | 8835 | ICTEA 2019 Al 6061 paper (used) |
| openalex | `emissivity fused silica temperature thickness` | 2026-12-11 | 31043 | Sova 1998 (abstract only) |
| openalex | `carbon nanotube forest emissivity high temperature` | 2026-12-11 | 12107 | Scanned top results; nothing used |
| openalex_oa | `vertically aligned carbon nanotube emissivity elevated temperature` | 2026-12-11 | 8464 | Scanned top results; nothing used |
| openalex_oa | `total hemispherical emissivity stainless steel` | 2026-12-11 | 15648 | NACA TN 4206 and NASA Memo 1-20-59L (both used) |
| openalex_oa | `emissivity of alumina ceramic high temperature` | 2026-12-11 | 49258 | Scanned top results; nothing used |
| openalex | `total hemispherical emissivity silicon wafer temperature` | 2026-12-11 | 5832 | Scanned top results; nothing used |
| ntrs | `total hemispherical emissivity stainless steel` | 2026-12-11 | 1 | NACA TN 4206 and NASA Memo 1-20-59L (both used) |
| ntrs | `emissivity oxidized metals total hemispherical` | 2026-12-11 | 3 | Same NASA reports (used) |
| ntrs | `fused silica emittance temperature` | 2026-12-11 | 1 | Scanned top results; nothing used |
| ntrs | `emittance alumina` | 2026-12-11 | 10 | Scanned top results; nothing used |
| ntrs | `molybdenum total hemispherical emittance` | 2026-12-11 | 0 | Scanned top results; nothing used |
| osti | `total hemispherical emissivity stainless steel 304` | 2026-12-11 | 4529 | OSTI full-text search too broad; nothing used |
| osti | `emissivity molybdenum temperature` | 2026-12-11 | 19717 | Scanned top results; nothing used |
| osti | `thermal radiative properties metallic elements and alloys Touloukian` | 2026-12-11 | 370 | Scanned top results; nothing used |
| osti | `emissivity oxidized copper` | 2026-12-11 | 39333 | Scanned top results; nothing used |
| s2 | `total hemispherical emissivity 304 stainless steel` | 2026-12-11 | n/a | ERROR <HTTPError 429: ''> |
| s2 | `carbon nanotube forest emissivity temperature` | 2026-12-11 | n/a | ERROR <HTTPError 429: ''> |
| s2 | `total hemispherical emissivity molybdenum` | 2026-12-11 | n/a | ERROR <HTTPError 429: ''> |
| s2 | `emissivity 6061 aluminum` | 2026-12-11 | 29157 | Confirmed ICTEA 2019 paper |
| openalex | `molybdenum total hemispherical emissivity transient calorimetric` | 2026-12-11 | 71 | Nothing in range |
| crossref | `total hemispherical emissivity molybdenum 300 K 1400 K` | 2026-12-11 | 903068 | Scanned top results; nothing used |
| openalex | `fused quartz total hemispherical emittance temperature` | 2026-12-11 | 172 | Schleiger 1967 (used, abstract); Baria and Bautista 1974 compilation |
| openalex | `aluminum oxide ceramic total hemispherical emittance temperature` | 2026-12-11 | 392 | NASA TM 102322 (read; data in figures, not used) |
| crossref | `emissivity of vertically aligned carbon nanotube forest at high temperature` | 2026-12-11 | 5566954 | Scanned top results; nothing used |
| openalex | `carbon nanotube array spectral emissivity heated temperature blackbody` | 2026-12-11 | 445 | Scanned top results; nothing used |
| crossref | `normal spectral emissivity AISI 304 stainless steel oxidation` | 2026-12-11 | 1796150 | Scanned top results; nothing used |
| openalex_oa | `molybdenum emissivity temperature measurement` | 2026-12-11 | 76723 | Price 1947 (spectral 1-4.5 um, abstract); nothing used |
| ntrs | `quartz emittance` | 2026-12-11 | 4 | Scanned top results; nothing used |
| ntrs | `molybdenum emissivity` | 2026-12-11 | 6 | NASA MSFC HiTEMS 2022 slides (read, figures only) |
| openalex_oa | `sintered alumina emissivity temperature` | 2026-12-11 | 36347 | Scanned top results; nothing used |
| openalex_oa | `fused silica emissivity temperature` | 2026-12-11 | 58721 | Sully 1952 (abstract only; PDF blocked) |
| openalex_titlefilter | `title.search:emissivity nanotube` | 2026-12-11 | 3700 | Scanned top results; nothing used |
| openalex_titlefilter | `title.search:emittance nanotube` | 2026-12-11 | 4 | Scanned top results; nothing used |
| openalex_titlefilter | `title.search:emissivity molybdenum` | 2026-12-11 | 491 | Scanned top results; nothing used |
| openalex_titlefilter | `title.search:emissivity,title.search:nanotube` | 2026-12-11 | 3700 | Scanned top results; nothing used |
| openalex_titlefilter | `title.search:emittance,title.search:nanotube` | 2026-12-11 | 4 | SPIE 2011 CNT coating emittance (not OA); nothing used |
| openalex_titlefilter | `title.search:emissivity,title.search:molybdenum,title.search:total` | 2026-12-11 | 7 | Only >1500 K or roughened-Mo papers; nothing in range |
| openalex_titlefilter | `title.search:emissivity,title.search:alumina` | 2026-12-11 | 395 | Scanned top results; nothing used |
| openalex_titlefilter | `title.search:emittance,title.search:alumina` | 2026-12-11 | 11 | Gannon and Linder 1964, Teodorescu and Jones 2008, Kollie 1991 (abstracts; leads) |
| openalex_titlefilter | `title.search:emissivity,title.search:fused silica` | 2026-12-11 | 44 | Scanned top results; nothing used |
| osti | `title=emittance boehmite alumina films 6061` | 2026-12-11 | 1 | OSTI 5420252, no full text |

Direct lookups (not searches), 2026-12-11:

| Engine | Lookup | Result |
|---|---|---|
| Crossref `works/<doi>` + OpenAlex `works/doi:<doi>` | 30 DOIs (all in `emissivity_refs.bib`, plus Paradis 2002, Price 1947, Granados 2020, Mironov 2015) | All resolved; titles, volumes, pages taken from Crossref |
| Semantic Scholar `paper/DOI:10.1016/j.energy.2004.04.019` | Otsuka 2005 abstract | Publisher elided the abstract |
| NCBI E-utilities `efetch db=pmc id=2669394` | Mizuno 2009 full text | Front matter only (no body) |
| Europe PMC `PMC2669394/fullTextXML` | Mizuno 2009 full text | HTTP 500 |
| pmc.ncbi.nlm.nih.gov article page | Mizuno 2009 full text | Short page without article body |
| NTRS `citations/20220006973` (+ `.pptx.txt`) | HiTEMS Mo slides | Text read; values only in plots |
| ScienceDirect PDF links (316L 2022, Sova 1998, Granados 2020), AIP (Lehman 2018), IOP (Sully 1952), JNWPU (Hu 2020), UND thesis (quartz 1985), MU thesis (VHTR 2011) | Full text | Returned HTML or blocked; not read |

### How each source was read

| Source id | Access | What was read | Values taken |
|---|---|---|---|
| shurtz2018sandia | OA full text, OSTI 1483461 (pypdf) | Sections 2.3 and 2.7; Tables 2-3, 2-4, 2-7, 3-1, B-1, C-1 | 304 polished/smooth/coarse/bead-blasted/oxidized (ambient T); 6061 anodized; polished and sandblasted 6061 (citing Touloukian and DeWitt) |
| wade1958nacatn4206 | OA scanned PDF, NTRS 19930085083 | OCR text pp. 5-12; Figure 32 page image (report p. 43) digitized by eye, +/- 0.01-0.015 | Oxidized SS303, Cu, AA 3003, Mo |
| wade1959nasamemo | OA scanned PDF, NTRS 19980228304 | Summary and Results text | Oxidized 347 range; flame-sprayed alumina total normal 0.69-0.44 |
| al6061ictea2019 | OA PDF (3 pp.) | Table of normal spectral emissivity at 5.14 um | 6061 at 533 and 833 K, four roughness levels, and after 6 h at 833 K |
| setien2014cuni | OA arXiv:2401.13074 | Text searched; data only in figures | None (context: spectral normal only, N2+5 % H2) |
| baria1974ames | OA OSTI 4274929 | Index pages for alumina, SiO2 | None (pointers to alumina sources) |
| carrico2022hitems | OA NTRS text rendition | Slide text | None (plots only) |
| roger1979ss304 | Abstract (Crossref) | Abstract | Qualitative: Davisson-Weeks agreement, used to justify the polished-304 model curve |
| ramanathan1977cu, ramanathan1977ao | Abstract | Abstract | None (Cu gap) |
| timans1993 | Abstract | Abstract | Si lightly and heavily doped total hemispherical |
| sato1967 | Abstract | Abstract | Context only |
| schleiger1967 | Abstract | Abstract | Fused quartz 0.73 at 75-312 K |
| sova1998, sully1952, lehman2018review, maynard2010, hu2020ss304, kollie1991 | Abstract | Abstract | None (leads) |
| mizuno2009, yang2008 | Abstract | Abstract | CNT absorptance (room temperature) |
| otsuka2005, matsumoto1999, balatpichelin2022, sharma1982, gannon1964 | Metadata only | Title, venue | None (leads to fetch) |
| touloukian1970vol7 | Not read | Cited through Sandia | Polished and sandblasted 6061 via Sandia |
| davisson1924, modest2013radiative | Not read this run | Formula as recalled | Model estimates for polished 304 and Mo (flagged low confidence) |

### Model estimates (flagged)

Polished 304 and clean Mo curves in `emissivity.yaml` are computed, not measured:
eps_h = 0.766 (rT)^0.5 - (0.309 - 0.0889 ln rT) rT - 0.0175 (rT)^1.5, r in ohm cm, T in K
(Parker-Abbott extension of Davisson-Weeks, as given in Modest). Resistivities used (micro-ohm cm,
recalled handbook values, not re-verified): 304: 72, 79, 86, 92, 98, 103, 108, 112, 116, 120, 123 at
300-1300 K in 100 K steps; Mo: 5.52, 8.02, 10.6, 13.1, 15.8, 18.4, 21.2, then 24.0, 26.8, 29.7, 32.6
(extrapolated) at the same temperatures. Roger et al. 1979 report that measured polished 304 agrees
closely with Davisson-Weeks over 340-1100 K; Ramanathan and Yen 1977 report that copper does not, so
no copper estimate is given.

### Next fetches that would close the gaps (need a library or the blocked-site route)

1. Ramanathan and Yen 1977, JOSA 67, 32: table of polished Cu eps_h, 400-1000 K.
2. Roger et al. 1979, JOSA 69, 1384: measured polished 304 eps_h, 340-1100 K (replaces the model curve).
3. Otsuka et al. 2005, Energy 30, 535: Mo eps_h survey; or Touloukian and DeWitt vol. 7 (Mo, Cu, 304).
4. Sully et al. 1952 or Gannon and Linder 1964 / Touloukian vol. 8: dense alumina and fused silica totals.
5. Sova et al. 1998: fused silica spectral data 600-2000 K, to build a band model for the 1.6 mm carrier.
6. Mizuno et al. 2009 full text (PMC2669394): band-resolved absorptance of the SWCNT forest.
7. Balat-Pichelin et al. 2022 and Maynard et al. 2010: hot (not ambient) 304/316L total hemispherical data.

### Kodial transmission (glass band correction, 2026-12-11, about 08:45 UTC)

| Engine | Query | Date | Results | Used |
|---|---|---|---|---|
| WebSearch | `Kodial 7056 glass viewport transmission range wavelength µm infrared cutoff` | 2026-12-11 | 10 | none on 7056 (SCHOTT optical-glass notes only) |
| WebSearch | `SCHOTT 8250 glass spectral transmittance infrared 2.7 µm water band borosilicate Kovar sealing` | 2026-12-11 | 10 | 8250 data sheet again (no curve) |
| WebSearch | `viewport glass transmission curves 7056 borosilicate fused silica sapphire "transmission" vacuum viewport technical notes` | 2026-12-11 | 10 | Accu-Glass glass viewport catalog (curve for 1 mm 7056), JLab vacuum window notes |
| local | Accu-Glass catalog PDF already downloaded for the ratings, page 1 rendered with pypdfium2 and the curve read by eye | 2026-12-11 | 1 | `accuglass_glass_vp_catalog` |
| local | Corning 7056 PI sheet (Wayback copy, read earlier) | 2026-12-11 | 1 | n_d 1.4864, light absorption at most 1.5 %/cm |

The SCHOTT "Technical Glasses" brochure copies on hand are truncated (32 KB and 1 MB), so its transmittance section
(5.3) was not read.

### Sapphire window variant (2026-12-11, about 09:00 UTC)

| Engine | Query or page | Date | Results | Used |
|---|---|---|---|---|
| WebFetch | crystran.com sapphire data page | 2026-12-11 | 200 | `crystran_sapphire` |
| WebSearch | `sapphire viewport 4.5" CF zero length bakeout temperature maximum heating rate sapphire window vacuum` | 2026-12-11 | 10 | Accu-Glass sapphire CF page; Vacgen and Agilent pages (both 403 to a plain fetch, not read: the 3 C/min and 450 C figures are search snippets only) |
| WebSearch | `sapphire single crystal thermal conductivity versus temperature 300 K 400 K W/mK flexural strength MPa data sheet Kyocera` | 2026-12-11 | 10 | Kyocera catalog PDF |
| WebFetch, then pypdfium2 text | Kyocera single-crystal sapphire catalog PDF (kept in /tmp, not committed) | 2026-12-11 | 8 pages | `kyocera_sapphire` (p. 4 table) |
| WebFetch | accuglassproducts.com sapphire CF viewports | 2026-12-11 | 200 | `accuglass_sapphire_vp` |

### Sapphire viewport parts on 4.50 in. CF (2026-12-11, about 10:00 UTC)

| Engine | Query or URL | Date | Results | Used for |
|---|---|---|---|---|
| WebSearch | `4.5" CF sapphire viewport zero length part number 2.5" diameter view` | 2026-12-11 | 18 | No 2.5 in. view sapphire viewport on 4.50 in. CF found; MPF A8007-4-CF (1.94 in. view) in a GlobalSpec listing |
| WebSearch | `Accu-Glass sapphire viewport CF 4.50 part number brazed` | 2026-12-11 | 16 | Accu-Glass CF sapphire page (1.44 and 1.94 in. view on 4.50 in. CF); MDC 9712003 (1.50 in. lens) and 9712004 (2.00 in. lens) |
| WebFetch | mdcprecision.com 9712004 and 9712003 product pages | 2026-12-11 | 404, 404 | nothing; candidates stay unverified (HANDOFF item 9) |

### Fused-quartz heat-shield disc (2026-12-11, about 09:30 UTC)

No new searches: the disc's clear band (to about 3.5 to 4 um, low OH), alpha E and design tensile strength come
from `properties.yaml` (`fused_quartz`: Momentive and Heraeus entries).
