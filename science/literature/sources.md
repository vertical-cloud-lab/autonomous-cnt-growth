# Search log: science case and precedent (issue 17)

Every search and lookup behind [`../questions.md`](../questions.md) and [`../bibliography.md`](../bibliography.md),
all on 2026-12-09: 344 rows. Engines: the Crossref, OpenAlex and Semantic Scholar APIs (Semantic Scholar
returned HTTP 429 for most of the run), arXiv, OSTI, NSF's public access repository, Europe PMC and
PubMed Central, general web search, and the lab Pi browser on BYU's network (blocked-site-search skill)
for four paywalled papers, one at a time. Google Scholar was not used. Edison was not run: its login
returned 403 Forbidden ([`edison/README.md`](edison/README.md)); the queries are committed for a later
run to compare against.

The work ran in four threads: the coordinator (commercial check, the Pi reads, the in-silico check and
the synthesis) and three literature threads in parallel (precedent; growth kinetics and termination;
mechanics, porosity and BYU's prior work). Each thread checked every DOI it reported at Crossref or
OpenAlex; [`build_bib.py`](build_bib.py) checks them all again, and a script compared each entry's first
author and year with its key. Publisher pages that refused the runner (403 or a captcha) are noted in the
rows; none was retried through the Pi except the four listed in section 2. No PDFs are kept in the
repository.

## 1. Coordinator: commercial check, Crossref and OpenAlex lookups (30 rows)

| Engine | Query or URL | Date | Results | Notes |
|---|---|---|---|---|
| Web search | CVD Equipment Corporation EasyTube carbon nanotube growth system product page | 2026-12-09 | 10 | led to the ET3000EXT page |
| Web search | Aixtron BM Pro carbon nanotube CVD system product | 2026-12-09 | 20 | press releases and facility pages only; no current product page |
| Web search | aixtron.com BM Pro "carbon nanotubes" graphene PECVD product page specifications | 2026-12-09 | 20 | same |
| Web search | aixtron "BM Pro" site:aixtron.com products | 2026-12-09 | 20 | same |
| Web search | Moorfield nanoCVD carbon nanotube growth system | 2026-12-09 | 10 | no Moorfield page |
| Web search | moorfield.co.uk nanoCVD-8G graphene carbon nanotubes rapid thermal CVD | 2026-12-09 | 10 | brochure via Quantum Design |
| Web search | Planartech CVD system carbon nanotubes vertically aligned growth | 2026-12-09 | 10 | no Planartech product page found |
| Web search | MTI Corporation CVD tube furnace system carbon nanotube growth mass flow controllers OTF-1200X | 2026-12-09 | 19 | product page returned HTTP 429; not used |
| Web search | Bruker Hysitron PI 89 SEM PicoIndenter high temperature 800 C heating product page | 2026-12-09 | 10 | Bruker heating page |
| Web search | Alemnis high temperature in situ nanoindentation 1000 °C SEM product | 2026-12-09 | 10 | no Alemnis product page; not used |
| Web search | Linkam CCR1000 catalyst cell reactor 1000 °C gas flow Raman in situ product page | 2026-12-09 | 10 | Linkam page |
| Web search | TA Instruments TGA 5500 1200 °C sensitivity 0.1 µg reactive gas thermogravimetric analyzer | 2026-12-09 | 20 | product page timed out; not used |
| Web search | k-Space Associates kSA MOS multi-beam optical stress sensor in situ curvature thin film deposition | 2026-12-09 | 10 | k-Space product page |
| Page read | https://cvdequipment.com/?p=11930 (ET3000EXT) | 2026-12-09 | 1 | offers and lacks in questions.md section 5 |
| Page read | https://www.polyu.edu.hk/umf/facility/cleanroom/aixtron-bm-pro-4-pecvd/ | 2026-12-09 | 1 | facility listing of the BM Pro |
| Page read | https://qdusa.com/siteDocs/productBrochures/Moorfield_Nanotechnology_nanoCVD-8G_Graphene_Brochure.pdf | 2026-12-09 | 1 | brochure text extracted in /tmp only |
| Page read | https://www.linkam.co.uk/ccr1000 | 2026-12-09 | 1 | Linkam CCR1000 features page |
| Page read | https://www.bruker.com/en/products-and-solutions/test-and-measurement/nanomechanical-instruments-for-sem-tem/sem-and-tem-heating.html | 2026-12-09 | 1 | heating options to 800 and 1000 C in SEM vacuum |
| Page read | https://k-space.com/product/mos/ | 2026-12-09 | 1 | curvature resolution and viewport mounting |
| Page read | https://tmi.utexas.edu/facilities/instrumentation/easytube-3000-ext-chemical-vapor-deposition-cvd-system | 2026-12-09 | 0 | page body did not load; claim dropped |
| Crossref query.bibliographic | Intelligent agents for the optimization of atomic layer deposition | 2026-12-09 | 3 read | 10.1021/acsami.1c00649 |
| Crossref query.bibliographic | autonomous atomic layer deposition in situ quartz crystal microbalance machine learning | 2026-12-09 | 5 read | neighbor precedent only |
| Crossref query.bibliographic | Abrupt self-termination of vertically aligned carbon nanotube growth Meshot Hart | 2026-12-09 | 3 read | corrected DOI 10.1063/1.2889497 (a guessed DOI resolved to an unrelated paper) |
| OpenAlex works by DOI | 10.1021/acsami.1c00649; 10.1063/1.2889497; 10.1038/nmat1782; 10.1126/science.1104962; 10.1103/PhysRevLett.95.056104 | 2026-12-09 | 5 | abstracts and open-access status |
| Semantic Scholar paper API | DOI:10.1063/1.2889497 | 2026-12-09 | 1 | abstract elided by publisher |
| Lab Pi browser (BYU network) | pubs.acs.org: 10.1021/nn402710j; 10.1021/jp904152v; 10.1021/nl0524041; 10.1021/nn400507y | 2026-12-09 | 4 | full text read; claims in bibliography |
| Lab Pi browser (BYU network) | pubs.aip.org: 10.1063/1.2889497 | 2026-12-09 | 0 | security check did not clear; abstract used |
| Lab Pi browser (BYU network) | sciencedirect.com: 10.1016/j.carbon.2011.04.066 | 2026-12-09 | 0 | captcha; ScienceDirect not used further this run |
| Lab Pi browser (BYU network) | nature.com: 10.1038/nmat1782 | 2026-12-09 | 0 | HTTP 406; not retried |
| Edison (LITERATURE_HIGH, PRECEDENT) | science/literature/edison/queries.json | 2026-12-09 | 0 | login 403 Forbidden on every try; not submitted |

## 2. Full text read through the lab Pi browser on BYU's network (7 rows)

ScienceDirect showed a captcha and AIP a security check, so neither was used further; nature.com
returned HTTP 406. No sign-ins; nothing was installed on the Pi.

| Key | DOI | Route | Date | What was checked |
|---|---|---|---|---|
| pathak2013 | 10.1021/nn402710j | byu-network (lab Pi browser) | 2026-12-09 | Abstract: failure and compressive stress "uniquely linked to relative density gradients"; bottom-to-top buckling where density is lower at the bottom; density from SEM edge-detection figure of merit (post-growth); intro: moduli and buckling strengths "from sub-MPa ... to tens of MPa ... to GPa"; "nominally identical VACNT samples" both recover and deform permanently; density in the literature 0.018 to 0.95 g/cm3; growth in a hot-walled Mini-Mite tube furnace, 1 nm Fe on 10 nm alumina; intro: "No quantitative theory exists which can predict the mechanical response of carbon nanotube networks as a function of their local microstructural attributes like density, porosity, and tortuosity" |
| bedewy2009 | 10.1021/jp904152v | byu-network (lab Pi browser) | 2026-12-09 | Abstract: collective mechanism "verified by temporal measurements of forest mass and height, as well as quantitative spatial mapping of CNT alignment by synchrotron X-ray scattering"; four stages, (III) "decay with a decreasing number density", (IV) "abrupt self-termination, which is coincident with a loss of alignment at the base of the forest". Methods: in-situ height by laser displacement sensor (heated-platform reactor, LabVIEW feedback on temperature and flow); mass weighed after growth (balance accuracy 0.01 mg); number density from "the differential change in the mass density between forests grown for slightly different durations" (eq. 3); X-ray scattering at CHESS G1, ~100 um beam; threshold ~1.7e9 CNTs/cm2 at the stage III to IV transition; CNT outer diameter 11 nm, inner 6 nm |
| hart2006 | 10.1021/nl0524041 | byu-network (lab Pi browser) | 2026-12-09 | Abstract: a growing VACNT film "can exert mechanical energy as it grows"; "average force output is approximately 0.16 nN per CNT" (9 nm outer diameter, five walls); film thickness after a fixed growth time and alignment "decrease concomitantly with increasing pressure which is applied by placing a weight on the catalyst substrate prior to growth"; structural faults under pressure. Text: "the first indication of mechanochemical effects on CNT growth reactions". Load was static (tungsten weight or clamped template), set before growth; outcome measured as thickness after a fixed time |
| meshot2008 | 10.1063/1.2889497 | abstract (OpenAlex); publisher page behind a security check that did not clear through the lab Pi | 2026-12-09 | Abstract: "Real-time height measurements demonstrate that growth of millimeter-high carbon nanotube (CNT) forests terminates abruptly after first exhibiting a steady decay in growth rate"; loss of alignment quantified by SAXS; diffusion-limited and decay-limited models "fail to capture the termination behavior" |
| oliver2013 | 10.1021/nn400507y | byu-network (lab Pi browser) | 2026-12-09 | Abstract: "Statistical analysis of 280 samples showed that ambient humidity, barometric pressure, and sample position in the CVD furnace contribute significantly to experiment-to-experiment variation"; reduced run-to-run variation in height and density "by more than 50%". Results: "The coefficient of variation for height and density are 31% and 63%, respectively"; forests "grew taller in the winter months than the summer months"; PTFE gas lines absorb moisture; 50 % lower coefficient of variation after isolating the system from ambient conditions and automating sample placement |
| raney2011 | 10.1016/j.carbon.2011.04.066 | ScienceDirect showed a captcha through the lab Pi; stopped using ScienceDirect for this run | 2026-12-09 | not read through the Pi |
| futaba2006 | 10.1038/nmat1782 | nature.com returned 406 to the Pi browser; not retried | 2026-12-09 | not read through the Pi |

## 3. Precedent thread: automated and closed-loop CNT synthesis (113 rows)

| Engine | Query | Date | Results | Notes |
|---|---|---|---|---|
| Crossref API + OpenAlex API | works/10.1021/nn503347a | 2026-12-09 | 1 | confirmed Nikolaev et al. ACS Nano 8(10):10214-10222; OA closed |
| Crossref API + OpenAlex API | works/10.1038/npjcompumats.2016.31 | 2026-12-09 | 1 | confirmed Nikolaev et al. npj Comput Mater 2:16031; gold OA |
| Crossref API + OpenAlex API | works/10.1038/s41598-020-64397-3 | 2026-12-09 | 1 | confirmed Chang et al. Sci Rep 10:9040; gold OA; PMC7271124 |
| Crossref API + OpenAlex API | works/10.1038/s41524-021-00629-y | 2026-12-09 | 1 | confirmed Rao et al. npj Comput Mater 7:157; gold OA |
| Crossref API + OpenAlex API | works/10.1126/science.1104962 | 2026-12-09 | 1 | confirmed Hata et al. Science 306:1362-1364; OA closed |
| Crossref API + OpenAlex API | works/10.1103/PhysRevLett.95.056104 | 2026-12-09 | 1 | confirmed Futaba et al. PRL 95:056104; OA closed |
| Crossref API + OpenAlex API | works/10.1002/adma.200901257 | 2026-12-09 | 1 | confirmed Futaba et al. Adv Mater 21(47):4811-4815; OA closed |
| Crossref API + OpenAlex API | works/10.1063/1.4826275 | 2026-12-09 | 1 | confirmed Oliver et al. Rev Sci Instrum 84:115105 Robofurnace; green OA PMC3838427 |
| Crossref API + OpenAlex API | works/10.1021/nn400507y | 2026-12-09 | 1 | confirmed Oliver et al. ACS Nano 7(4):3565-3580; OA closed |
| Crossref API + OpenAlex API | works/10.1021/acs.jpcc.6b02878 | 2026-12-09 | 1 | confirmed Li et al. JPCC 120(20):11277-11287; green OA MIT DSpace hdl 1721.1/119379 |
| Crossref API (query.bibliographic) | Abolhasani Kumacheva rise of self-driving labs chemical materials sciences | 2026-12-09 | 11689326 (ranked; top 5 read) | top hit 10.1038/s44160-022-00231-0; also saw Canty 2026 Nat Rev Chem and Moran 2026 npj Robotics |
| Crossref API (query.bibliographic) | Tom self-driving laboratories for chemistry and materials science Chem Rev | 2026-12-09 | 20354588 (ranked; top 5 read) | hit 10.1021/acs.chemrev.4c00055 |
| Crossref API + OpenAlex API | works/10.1016/j.matt.2021.06.036 | 2026-12-09 | 1 | confirmed Stach et al. Matter 4(9):2702-2726; hybrid OA |
| Crossref API + OpenAlex API | works/10.1038/s44160-022-00231-0 | 2026-12-09 | 1 | confirmed Abolhasani & Kumacheva Nat Synth 2(6):483-492; hybrid OA |
| Crossref API + OpenAlex API | works/10.1021/acs.chemrev.4c00055 | 2026-12-09 | 1 | confirmed Tom et al. Chem Rev 124(16):9633-9732; hybrid OA; PMC11363023 (S. G. Baird is a co-author) |
| Crossref API + OpenAlex API | works/10.1038/s41570-026-00847-2 | 2026-12-09 | 1 | confirmed Canty & Abolhasani Nat Rev Chem 10(8):523-537 (2026); closed |
| Nature OA PDF (full text) | npjcompumats201631.pdf | 2026-12-09 | 1 | read in full (8 pp.) |
| Nature OA PDF (full text) | s41598-020-64397-3.pdf | 2026-12-09 | 1 | read in full (9 pp.) |
| Nature OA PDF (full text) | s41524-021-00629-y.pdf | 2026-12-09 | 1 | read in full (9 pp.) |
| OpenAlex works search | autonomous research system carbon nanotube (from 2021-01-01) | 2026-12-09 | 16296 (relevance-ranked; top 40 read) | hits: Waelder 2024 Carbon jump regression; Li 2024 Matter review; Chen & Tang 2024 Nanomaterials review |
| OpenAlex forward citations | filter cites:W2558921396 (Nikolaev 2016) + search 'nanotube' | 2026-12-09 | 273 (top 100 read) | new: Waelder 2024 Carbon; Waelder 2025 APL ML; Sloan 2026 JOSS ARES OS 2.0; Everhart 2022 Chem Mater; Rao 2023 ChemRxiv non-isothermal; Pandey 2021 IEEE AIPR RL CNT growth; Hajilounezhad 2021 npj forest mechanics ML; Ji 2021 Nano Res HT+ML; Krasnikov 2022 Carbon ML aerosol; reviews Li 2024 Matter, Chen&Tang 2024, Hu 2025 Prec Chem |
| OpenAlex forward citations | filter cites:W3029597861 (Chang 2020), all 200 read, grep CNT/autonomy | 2026-12-09 | 200 retrieved (~51 relevant) | new: Muroga, Tsuji, Sakurai, Futaba arXiv 2611.00739 (2026) in-situ growth dynamics -> forest properties ML; Harris 2024 Small Methods PLD; Bulmer 2022 Carbon FCCVD diameter forecasting; Muroga 2025 Mater Horiz; Pimonov 2021 thesis |
| OpenAlex forward citations | filter cites:W3203894941 (Rao 2021), all read | 2026-12-09 | 44 | new: Lin, Muroga, ... ACS Nano 2023 SWCNT forest crystallinity-yield ML (AIST); Gao, Ji, Zhang, Tang New Carbon Mater 2023 VACNT literature mining + HT; Tsuji 2025 Mater Today Chem multi-step CVD |
| OpenAlex authors search | Don Futaba | 2026-12-09 | 4 author records | A5041449807 (main, 183 works), A5079384756 (Japanese-name record) |
| OpenAlex works (author filter) | author.id:A5041449807 since 2015, grep ML/HT/autonomous/in situ terms | 2026-12-09 | 80 works (37 matched terms) | Lin 2023 ACS Nano ML; Futaba ECS 2024 invited data-driven; Kitao 2026 Small HT catalyst screening; Chen, Davis et al. Nanoscale 2015/2016 (R. C. Davis co-author); Muroga 2025 Mater Horiz |
| OpenAlex works (author filter) | author.id:A5079384756 / A5014135895 / A5103455487 | 2026-12-09 | 2 / 2 / 0 | Muroga, Tsuji, Sakurai, Futaba arXiv 2611.00739 |
| Semantic Scholar API | autonomous carbon nanotube growth machine learning | 2026-12-09 | n/a | HTTP 429 rate limit x4 (retry later) |
| Europe PMC REST fullTextXML | PMC3838427 | 2026-12-09 | 0 | HTTP 500 (publisher disallows XML) |
| NCBI efetch (pmc) | id=3838427 | 2026-12-09 | 1 (front matter only) | publisher does not allow full-text XML |
| curl PMC HTML | pmc.ncbi.nlm.nih.gov/articles/PMC3838427/ | 2026-12-09 | 0 | reCAPTCHA page (blocked); stopped |
| WebFetch (PMC HTML) | pmc.ncbi.nlm.nih.gov/articles/PMC3838427/ (3 fetches, targeted quotes) | 2026-12-09 | 1 | full text read through fetch tool; quotes cross-checked across fetches |
| MIT DSpace (green OA, author's final manuscript) | hdl 1721.1/119379 -> 2016_dynamicRECIPE_JPCC.pdf | 2026-12-09 | 1 | Li et al. 2016 read in full (12 pp. incl. cover) |
| OpenAlex + Crossref abstracts | 10.1021/nn400507y; 10.1021/nn503347a | 2026-12-09 | 2 | abstracts reconstructed (both closed access) |
| OpenAlex + Crossref abstracts | 10.1126/science.1104962; 10.1103/PhysRevLett.95.056104; 10.1002/adma.200901257 | 2026-12-09 | 3 | abstracts reconstructed (all closed access) |
| arXiv API | all:"water-assisted" AND all:nanotube | 2026-12-09 | 2 | no preprint of Futaba PRL 2005 |
| WebSearch | Futaba 2005 "time-evolution analysis" supergrowth forest height measured telecentric in situ | 2026-12-09 | 10 | none relevant |
| WebSearch | carbon nanotube forest growth "telecentric" camera in situ height Futaba Hata water-assisted kinetics | 2026-12-09 | 10 | arXiv 2402.19336; PMC5521222 (Sakurai/Futaba/Hata telecentric); par.nsf.gov 10188082/10188084/10334069 (Pitt in situ videography); arXiv 2611.00739 |
| arXiv PDF (full text) | arxiv.org/pdf/2611.00739 (Muroga, Tsuji, Sakurai, Futaba 2026) | 2026-12-09 | 1 | read in full (21 pp.); arXiv API metadata confirms v1 2026-10-31 |
| Crossref API (query.bibliographic) | Yasuda Futaba Yumura Iijima Hata Applied Physics Letters 2008 93 143115 | 2026-12-09 | 3 read | 10.1063/1.2987480 telecentric in situ height monitoring (closed; abstract via OpenAlex) |
| WebFetch | journals.aps.org/prl/abstract/10.1103/PhysRevLett.95.056104 | 2026-12-09 | 0 | HTTP 403 |
| WebSearch | "Futaba" 2005 "Physical Review Letters" supergrowth forest height versus growth time "catalyst lifetime" "radioactive decay"... | 2026-12-09 | 10 | APS March Meeting 2005 abstracts U27.8/U27.9; Chen, Davis et al. Nanoscale 2015 (c5nr01125f) author version |
| WebFetch | meetings-archive.aps.org/mar/2005/u27/8 | 2026-12-09 | 0 | HTTP 403 |
| curl + WebFetch | pubs.rsc.org getauthorversionpdf c5nr01125f | 2026-12-09 | 0 | HTTP 403 both; abstract-only |
| OpenAlex + Crossref abstracts | 10.1039/c5nr01125f; 10.1039/c5nr05537g (Chen, Davis et al.) | 2026-12-09 | 2 | ~330 and ~340 forests; closed |
| Europe PMC REST search | PMCID:PMC5521222 | 2026-12-09 | 1 | Sakurai et al. Materials 2013 10.3390/ma6072633 (OA) |
| WebFetch | onlinelibrary.wiley.com/doi/10.1002/adma.200901257 | 2026-12-09 | 0 | HTTP 403 |
| Semantic Scholar API | autonomous carbon nanotube synthesis closed-loop | 2026-12-09 | n/a | HTTP 429 x4 again |
| JOSS PDF (diamond OA) | joss.theoj.org/papers/10.21105/joss.10461.pdf | 2026-12-09 | 1 | ARES OS 2.0 read in full (5 pp.) |
| HAL (submitted version) | hal.science/hal-04698778v1/document (Waelder et al. Carbon 2024) | 2026-12-09 | 1 | read in full (16 pp.); states ARES explicitly avoids forests |
| ChemRxiv PDF | non-isothermal CVD (Rao, Carpena-Nunez, Maruyama 2023) | 2026-12-09 | 0 | HTTP 403; abstract only |
| curl (doi.org redirect to pubs.aip.org) | 10.1063/5.0267704 | 2026-12-09 | 0 | HTTP 403 |
| WebFetch | aipp.silverchair-cdn.com/article-minimal/3349724 (Waelder 2025 APL ML) | 2026-12-09 | 1 | full text visible via fetch tool; quotes extracted |
| WebSearch | MRS Fall Meeting 2026 symposium AI-driven workflows autonomous platforms Futaba organizer | 2026-12-09 | 20 | no page naming Futaba; MRS 2026 symposium list not in results |
| WebFetch | mrs.org 2026-mrs-fall-meeting/call-for-papers | 2026-12-09 | 0 | HTTP 403 |
| WebSearch | "2026 MRS Fall Meeting" symposium "autonomous" "Futaba" | 2026-12-09 | 19 | no match; claim NOT verified |
| arXiv PDF (green OA) | arxiv.org/pdf/2308.08700 (Harris et al. Auto-PLD) | 2026-12-09 | 1 | read relevant sections (49 pp. preprint) |
| ScienceDirect accepted manuscript | S0008622322006145 (Bulmer et al. Carbon 2023) | 2026-12-09 | 0 | HTTP 403 |
| nature.com PDF/HTML | s44160-022-00231-0 (Abolhasani & Kumacheva) | 2026-12-09 | abstract + figure titles + reference list only | paywalled despite OpenAlex 'hybrid'; cites Nikolaev 2014 and 2016 |
| cell.com PDF + WebFetch fulltext | Stach et al. Matter 2021 | 2026-12-09 | 0 | HTTP 403 both |
| Caltech AUTHORS API | records/hw471-n3745/files | 2026-12-09 | 0 | no public files |
| OSTI (accepted manuscript) | osti.gov/servlets/purl/1823639 (Stach et al. 2021) | 2026-12-09 | 1 | read ARES passages (42 pp. manuscript) |
| ETH Research Collection | 10.3929/ethz-b-000690803 (Tom et al. 2024) | 2026-12-09 | 0 | HTTP 500 |
| PMC (WebFetch) / ACS (WebFetch) / ChemRxiv (curl) | Tom et al. Chem Rev 2024 | 2026-12-09 | 0 | reCAPTCHA / 403 / 403 |
| Europe PMC REST fullTextXML | PMC11363023 (Tom et al. 2024) | 2026-12-09 | 1 | full text XML (82k words); grep ARES/nanotube/mechanical |
| OpenAlex works search | carbon nanotube forest in situ mechanical testing during growth | 2026-12-09 | 5623 (top 15 read) | Dee et al. Chem Mater 2018 in situ mechanochemical modulation; Dee 2015 MIT thesis; Ajiboye 2016 Missouri thesis; Hajilounezhad 2021 |
| OpenAlex works search | carbon nanotube forest growth in situ compression nanoindentation chamber | 2026-12-09 | 87 (top 15 read) | no system combining growth + in situ indentation found |
| OpenAlex works search | autonomous chemical vapor deposition graphene Bayesian optimization in situ | 2026-12-09 | 551 (top 15 read) | Mannan et al. 2026 npj Adv Manuf review (AI-enabled CVD of 2D materials); Haque 2026 PLD |
| OpenAlex works search | autonomous atomic layer deposition in situ Bayesian optimization | 2026-12-09 | 1183 (top 15 read) | Paulson et al. 2021 ACS AMI ALD agents; Liang 2026 Sci Adv; Alghalayini 2026 preprint |
| Crossref + OpenAlex | 10.1021/acs.chemmater.8b03627 (Dee et al.) | 2026-12-09 | 1 | confirmed Chem Mater 31(2):407-418 (2019); green OA OSTI 1498100 |
| OSTI (submitted version) | osti.gov/servlets/purl/1498100 | 2026-12-09 | 1 | read in full (22 pp. manuscript): integrated load-cell probe in cold-wall CVD |
| OpenAlex works search | in situ videography carbon nanotube forest growth kinetics computer vision / Bedewy carbon nanotube forest in situ | 2026-12-09 | 0 / 140 (top 15 read) | Najaf Tomaraei, Abdulhafez, Bedewy IECR 2025 dynamic CVD |
| OpenAlex abstracts | 10.1109/aipr52630.2021.9762145; 10.1038/s41524-021-00603-8; 10.1021/acsnano.3c07587; 10.1007/s12274-021-3387-y | 2026-12-09 | 4 | abstracts read |
| OpenAlex abstracts | Gao 2023 NCM (none); Everhart 2022; Kitao 2026; Krasnikov 2022; Bulmer 2023 (none); Rao 2023 ChemRxiv; Futaba ECS 2024; Kluender 2019 | 2026-12-09 | 8 | abstracts read where available |
| Crossref API (query.bibliographic) | non-isothermal chemical vapor deposition carbon nanotube yield Rao Carpena-Nunez Maruyama | 2026-12-09 | 5 read | preprint only (no journal version found) |
| WebFetch | chemrxiv.org article-details 645fe295a32ceeff2d957c6e | 2026-12-09 | 0 | HTTP 403 |
| OpenAlex works search (from 2018) | floating catalyst carbon nanotube machine learning | 2026-12-09 | 1105 (top 15 read) | Khabushev 2019 JPCL; Krasnikov 2022; Karakassides 2026 Small Methods FCCVD catalyst mapping |
| OpenAlex works search (from 2018) | carbon nanotube fiber synthesis machine learning optimization | 2026-12-09 | 12376 (top 15 read) | Li et al. Matter 2024 review; Kimura et al. Carbon 2025 CNT fiber multimodal ML (AIST); Kaushal 2020 ANN |
| OpenAlex works search (from 2018) | carbon nanotube synthesis Bayesian optimization | 2026-12-09 | 3574 (top 15 read) | Shin et al. 2023 Nanomaterials BO catalyst yield; Waelder 2025; Chang 2020 |
| OpenAlex works search (from 2018) | carbon nanotube forest machine learning growth | 2026-12-09 | 4510 (top 15 read) | Muroga 2026; Hajilounezhad 2019/2021; Lin 2023; Gao 2023 |
| MDPI HTML (gold OA) | mdpi.com/2079-4991/14/21/1688 (Chen & Tang 2024 review) | 2026-12-09 | 1 | read sections 2.1-2.2; cites CARCO (arXiv 2404.01006) |
| arXiv PDF | arxiv.org/pdf/2404.01006 (Li et al. CARCO) | 2026-12-09 | 1 | read relevant sections (51 pp. preprint) |
| Crossref + OpenAlex | 10.1016/j.matt.2024.11.007 (CARCO, Matter 8(1):101913, 2025) | 2026-12-09 | 1 | confirmed; bronze |
| Crossref API (query.bibliographic) | Hart Slocum Force output control of film structure microscale shape transfer carbon nanotube growth mechanical pressure | 2026-12-09 | 3 read | 10.1021/nl0524041 Nano Lett 6:1254-1260 (2006) |
| Crossref + OpenAlex abstract | 10.1088/0957-4484/19/05/055605 (Puretzky et al. 2008) | 2026-12-09 | 1 | in situ time-lapse photography; closed |
| WebSearch | "Futaba et al" 2005 water-assisted forest height time evolution measured ex situ/interrupted/different growth times | 2026-12-09 | 10 | could not determine PRL 2005 height-measurement method; APS 2005 abstract pages 403 |
| WebFetch | pubs.rsc.org articlehtml 2016/nr/c5nr05537g | 2026-12-09 | 0 | HTTP 403 |
| MDPI HTML (OA) | mdpi.com/1996-1944/6/7/2633 (Sakurai et al. Materials 2013) | 2026-12-09 | 1 | verified Keyence LS7030M telecentric in situ height monitor; yield = height x density |
| Semantic Scholar API | DOI:10.1016/j.carbon.2022.08.001 and title search (Bulmer) | 2026-12-09 | 0 | not found / HTTP 429 |
| WebFetch | papers.ssrn.com abstract_id=4120960 (Bulmer preprint) | 2026-12-09 | 0 | HTTP 403; Bulmer abstract not retrieved |
| OpenAlex abstracts | 10.1126/sciadv.aaz1708 (BEAR); 10.1021/acsami.1c00649 (ALD agents, simulated); 10.1126/sciadv.aeh2935 (autonomous epitaxy RHEED) | 2026-12-09 | 3 | abstracts read |
| OpenAlex works search (from 2018) | self-driving laboratory carbon nanotube | 2026-12-09 | 18839 (top 15 read) | no new CNT growth SDL beyond CARCO/ARES |
| OpenAlex works search (from 2018) | robotic chemical vapor deposition carbon nanotube automated | 2026-12-09 | 1716 (top 15 read) | CARCO only |
| OpenAlex works search (from 2018) | closed-loop carbon nanotube forest growth in situ | 2026-12-09 | 979 (top 15 read) | Safavigerdini et al. ICCVW 2025 automated feature tracking of CNT growth; Pimonov 2021 thesis |
| WebSearch | autonomous robot AI grows carbon nanotube forests in situ characterization 2025 OR 2026 | 2026-12-09 | 10 | NSF CMMI-2026847 (in situ SEM synthesis + CV + DL + control); par.nsf.gov 10562947; MIT DSpace thesis 'In situ monitoring and control of CNT synthesis' |
| NSF Awards API | awards/2026847 (title, abstract, outcomes report, publications) | 2026-12-09 | 1 | Maschmann (Missouri) 'Intelligent Autonomous Research Robot' for CNT forests, 2020-2024; outcomes report read in full |
| OpenAlex + Crossref | 10.1016/j.carbon.2024.119439 (Surya et al. Carbon 229:119439, 2024) | 2026-12-09 | 1 | metadata confirmed; no abstract in OpenAlex; full text not retrieved |
| OpenAlex works search | In situ monitoring and control of carbon nanotube synthesis | 2026-12-09 | 69085 (top 5 read) | Dee 2020 MIT thesis (closed); Liu et al. JACS 2021 'Toward an Intelligent Synthesis: Monitoring and Intervening' |
| OpenAlex + Crossref | 10.1021/jacs.1c07598 (Liu et al. JACS 143(42):17607-17614, 2021) | 2026-12-09 | 1 | abstract read; closed |
| Semantic Scholar API | carbon nanotube growth autonomous experimentation in situ Raman | 2026-12-09 | n/a | HTTP 429 x4 (third attempt); Semantic Scholar unavailable this session |
| Crossref API (query.bibliographic, from 2018) | autonomous carbon nanotube synthesis | 2026-12-09 | 1234432 (ranked; top 15 read) | nothing new (noisy) |
| Crossref API (query.bibliographic, from 2018) | carbon nanotube forest in situ mechanical growth autonomous | 2026-12-09 | 2057035 (ranked; top 15 read) | Hajilounezhad 2019 Materialia growth forces (simulation); nothing new experimental |
| OpenAlex abstract | 10.1109/iccvw69036.2025.00377 (Safavigerdini et al. VFTrack) | 2026-12-09 | 1 | in situ SEM particle tracking of CNT micropillar growth |
| OSTI API (records?title=) | Forecasting carbon nanotube diameter floating catalyst | 2026-12-09 | 0 | no OSTI record for Bulmer 2023 |
| WebSearch | Bulmer "Forecasting carbon nanotube diameter in floating catalyst chemical vapor deposition" abstract | 2026-12-09 | 10 | no abstract found; only related Cambridge 2019 FC-CVD forecasting paper |
| OpenAlex API | works/doi:10.1016/j.carbon.2022.08.001 locations | 2026-12-09 | 1 | AM only on ScienceDirect (blocks runner) and SSRN (blocks runner); Bulmer stays title-only |
| Crossref API + OpenAlex API | works/ batch: 10.3390/ma6072633, 10.1021/acsnano.3c07587, 10.1002/smll.76705, 10.1038/s41524-021-00603-8, 10.1109/aipr52630.2021.9762145, 10.1007/s12274-021-3387-y, 10.1016/j.carbon.2022.10.044 | 2026-12-09 | 7 | all confirmed (title + first author) |
| Crossref API + OpenAlex API | works/ batch: 10.1149/ma2024-017781mtgabs, 10.1063/1.2987480, 10.1088/0957-4484/19/05/055605, 10.1021/jacs.1c07598, 10.1016/j.carbon.2022.08.001, 10.1016/s1872-5805(23)60775-9, 10.1016/j.carbon.2023.118073, 10.1016/j.mtla.2019.100371 | 2026-12-09 | 8 | all confirmed |
| OpenAlex API (works search) | Everhart ruthenium promoted cobalt single-walled carbon nanotubes autonomous | 2026-12-09 | 1 | only Everhart 2025 ACS Omega 10.1021/acsomega.4c10714 (Ru on Fe); 2022 Chem Mater DOI not found in this pass |
| OpenAlex API (works search) | Waelder jump regression carbon nanotube catalyst activity | 2026-12-09 | 5 | 10.1016/j.carbon.2024.119356 (OpenAlex shows preprint title) |
| OpenAlex API (works search) | Chen Tang machine learning carbon nanotube synthesis review Nanomaterials | 2026-12-09 | 10992 (ranked; top 3 read) | 10.3390/nano14211688 |
| Crossref API (query.bibliographic) | Everhart ruthenium cobalt carbon nanotube Chemistry of Materials 2022 | 2026-12-09 | ranked; top 3 read | no match; Everhart 2022 DOI unconfirmed |
| Crossref API + OpenAlex API | works/ batch: 10.1063/1.4826275, 10.1021/acs.jpcc.6b02878, 10.1021/acs.chemmater.8b03627, 10.1073/pnas.1815358116, 10.1002/smtd.202301763, 10.1126/sciadv.aaz1708, 10.1021/acsami.1c00649, 10.1038/npjcompumats.2016.31, 10.1038/s41598-020-64397-3, 10.1038/s41524-021-00629-y, 10.1063/5.0267704, 10.1016/j.carbon.2024.119356 | 2026-12-09 | 12 | author lists and titles confirmed; report corrected (Robofurnace, Dee 2019, Rao 2021 author lists) |
| local text check (qcheck.py) | 43 quotes against downloaded full texts | 2026-12-09 | 43 | 41 exact; 2 Dee 2019 quotes split by manuscript line numbers, confirmed by reading lines 99-100 and 290-291 |

## 4. Growth thread: kinetics, termination, density, variability, in-situ methods (71 rows)

| Engine | Query | Date | Results | Notes |
|---|---|---|---|---|
| Crossref works/{DOI} | 14 starting-list DOIs (batch 1) | 2026-12-09 | 12 of 14 resolved | 10.1063/1.2894869 resolves to an unrelated J Chem Phys paper (SF5CF3); 10.1021/nn900446h and 10.1039/c3nr34067a 404 |
| OpenAlex works/doi:{DOI} | same 14 DOIs | 2026-12-09 | 12 of 14 resolved | all 12 closed access per OpenAlex |
| Crossref query.bibliographic | Meshot Hart abrupt self-termination of vertically aligned carbon nanotube growth Applied Physics Letters 2008 | 2026-12-09 | 1,334,264 (top 4 read) | correct DOI 10.1063/1.2889497 |
| Crossref query.bibliographic | Meshot engineering vertically aligned carbon nanotube growth by decoupled thermal treatment of precursor and catalyst ACS Nano 2009 | 2026-12-09 | 56,150 (top 4 read) | correct DOI 10.1021/nn900446a |
| Crossref query.bibliographic | Bedewy Hart mechanical coupling limits the density and quality of self-organized carbon nanotube growth Nanoscale 2013 | 2026-12-09 | 475,964 (top 4 read) | correct DOI 10.1039/c3nr34067h; also found Cho 2014 Carbon, Bedewy 2014 ACS Nano, Bedewy 2012 Carbon, Hart 2014 OSTI report |
| OpenAlex works?search= | Hasegawa Noda moderating carbon supply suppressing Ostwald ripening 4.5-mm-tall single-walled carbon nanotube forests | 2026-12-09 | 21 | target not in top 4; found Sato 2018 CO2-assisted, Sakurai 2024 double-layer support |
| OpenAlex works?search= | Hasegawa Noda millimeter-tall single-walled carbon nanotubes rapidly grown with and without water | 2026-12-09 | 68 | target not in top 4; found Matsumoto 2018 RSC Adv |
| OpenAlex works?search= | growth mark method carbon nanotube arrays growth mechanism Liu Jiang Fan | 2026-12-09 | 4,924 | target not in top 4; found Cho 2013 InTech chapter |
| OpenAlex works?search= | Landois in situ time resolved wide angle X-ray diffraction nanotube carpet growth | 2026-12-09 | 12 | Landois 2015 10.1016/j.carbon.2015.01.046 (HAL OA); Bedewy 2016 JMR review; Bedewy 2016 Chem Mater ETEM (OSTI OA); Combrisson 2025 Carbon Trends |
| OpenAlex works?search= | Plata multiple alkynes react with ethylene to enhance carbon nanotube synthesis polymerization-like | 2026-12-09 | 50 | target not in top 4; found Dee 2019 Carbon, Johnson 2021 MRS Bull |
| Crossref query.bibliographic | Hasegawa Noda Moderating carbon supply ... 4.5-mm-tall ... Carbon 2011 | 2026-12-09 | 149,926 (top 3 read) | 10.1016/j.carbon.2011.06.061; also Hasegawa 2010 JJAP real-time monitoring 10.1143/jjap.49.085104; Sugime 2010 Carbon |
| Crossref query.bibliographic | Hasegawa Noda Millimeter-tall SWCNT rapidly grown with and without water ACS Nano 2011 | 2026-12-09 | 56,643 (top 3 read) | 10.1021/nn102380j |
| Crossref query.bibliographic | Liu Jiang Feng Chen Fan A growth mark method ... Carbon 2005 | 2026-12-09 | 640,384 (top 3 read) | 10.1016/j.carbon.2005.06.002; also Liu 2007 Carbon reactor-wall carbon deposits 10.1016/j.carbon.2007.07.008 |
| Crossref query.bibliographic | Plata Meshot Reddy Hart Gschwend Multiple alkynes ... ACS Nano 2010 | 2026-12-09 | 22,426 (top 3 read) | 10.1021/nn101842g |
| Crossref query.bibliographic | Chen Davis Kimura Sakurai Yumura Futaba Hata relationship between growth rate and lifetime ... Nanoscale 2015 | 2026-12-09 | 85,862 (top 3 read) | 10.1039/c5nr01125f; Chen 2016 sweet spot 10.1039/c5nr05537g; Kimura 2013 Sci Rep 10.1038/srep03334 |
| Crossref query.bibliographic | Chen Davis Futaba sweet spot ... Nanoscale 2016 | 2026-12-09 | 81,675 (top 3 read) | 10.1039/c5nr05537g |
| Crossref query.bibliographic | Sakurai Nishino Futaba role of subsurface diffusion and Ostwald ripening ... JACS 2012 | 2026-12-09 | 42,582 (top 3 read) | 10.1021/ja208706c; Sakurai 2013 Small 10.1002/smll.201300223 |
| Crossref query.bibliographic | Geohegan Puretzky Jackson flux-dependent growth kinetics ... ACS Nano 2011 | 2026-12-09 | 42,059 (top 3 read) | 10.1021/nn2030397; Puretzky 2014 SPIE 10.1117/12.2045949 |
| Crossref query.bibliographic | Jackson Puretzky More Rouleau Eres Geohegan pulsed growth ... variable density ACS Nano 2010 | 2026-12-09 | 10,367 (top 3 read) | 10.1021/nn102029y |
| Crossref query.bibliographic | Hart van Laake Slocum desktop growth of carbon-nanotube monoliths with in situ optical imaging Small 2007 | 2026-12-09 | 456,316 (top 3 read) | 10.1002/smll.200600716; van Laake 2007 RSI heated Si platform 10.1063/1.2760936 |
| Crossref query.bibliographic | Mattevi Wirth Hofmann in-situ XPS study of catalyst-support interactions and growth of CNT forests | 2026-12-09 | 35,523 (top 3 read) | 10.1021/jp802474g; Bayer 2011 JAP 10.1063/1.3592234 |
| Crossref query.bibliographic | Finnie Li-Pook-Than Lefebvre dynamics of nucleation growth termination SWCNT in situ Raman | 2026-12-09 | 104,452 (top 3 read) | 10.1007/s12274-009-9076-x |
| Crossref query.bibliographic | Vinten Bond Marshall Lefebvre Finnie origin of periodic rippling ... CNT forests | 2026-12-09 | 44,339 (top 3 read) | 10.1016/j.carbon.2011.02.017 |
| Crossref query.bibliographic | Pinault Mayne-L'Hermite evidence of sequential lift ... Nano Letters 2005 | 2026-12-09 | 21,836 (top 3 read) | 10.1021/nl051472k |
| Crossref query.bibliographic | Iwasaki Zhong Aikawa Yoshida Kawarada direct evidence for root growth ... isotope | 2026-12-09 | 44,276 (top 3 read) | 10.1021/jp054465t; Zhong 2007 JPCB 10.1021/jp067776s |
| Crossref query.bibliographic | Oliver Westrick Koehler Brieland-Shoultz Hart Robofurnace ... | 2026-12-09 | 44,481 (top 3 read) | 10.1063/1.4826275 |
| Crossref query.bibliographic | Park Schmidt Bedewy Hart measurement of CNT microstructure relative density by optical attenuation | 2026-12-09 | 205,500 (top 3 read) | 10.1039/c3cp51415c |
| Crossref query.bibliographic | Nikolaev Hooper Webber Rao Decker Krein Maruyama autonomy in materials research CNT growth | 2026-12-09 | 197,522 (top 3 read) | 10.1038/npjcompumats.2016.31 |
| Crossref query.bibliographic | Zhong Iwasaki Robertson Kawarada growth kinetics of 0.5 cm VA-SWCNTs | 2026-12-09 | 201,559 (top 3 read) | 10.1021/jp067776s |
| OpenAlex authors?search= | Mostafa Bedewy | 2026-12-09 | 3 authors | A5067322873 (University of Pittsburgh) |
| OpenAlex works?filter=author.id:A5067322873,from_publication_date:2016-01-01 | (all works) | 2026-12-09 | 67 | about 20 CNT-forest CVD items (RTP reactor, variability, in-situ kinetics, ML dewetting, ETEM, mechanochemical) |
| NSF PAR purl/10188084 (direct PDF) | Lee, Abdulhafez, Bedewy MSEC2019-2847 | 2026-12-09 | 1 (10 pp) | verified full text; = 10.1115/msec2019-2847 |
| arXiv API id_list=2512.00447 | (id lookup) + PDF | 2026-12-09 | 1 | graphene RTCVD (TIFR), not CNT forests; read design section |
| WebSearch | par.nsf.gov Bedewy carbon nanotube forest "rapid thermal" in situ growth kinetics | 2026-12-09 | 10 links | PAR copies 10188082 (JMNM 2020), 10188081 (JPCC 2019), 10310959 (Chem Mater 2021) |
| WebSearch | par.nsf.gov Tomaraei Bedewy carbon nanotube variability gas purification OR "reactor wall" OR "vacuum baking" | 2026-12-09 | 10 links | PAR 10104376 (IECR 2019 vacuum baking), 10310958/10310961 (gas purification), 10389937 (reactor wall history MSEC 2022) |
| WebSearch | par.nsf.gov ... (see above); PAR direct PDFs 10188082, 10188081, 10310959, 10104376, 10310958, 10389937 | 2026-12-09 | 6 PDFs | all read (verified full text) |
| OpenAlex works/doi (abstract_inverted_index) | 10.1115/1.4063965; 10.1021/acs.iecr.4c03787; 10.1021/acs.iecr.5c04214; 10.1115/1.4071907; 10.1115/1.4044104; 10.1021/acs.jpcc.0c07765 | 2026-12-09 | 6 abstracts | abstract-only for these |
| OSTI.gov API records?title= | 6 ORNL/LLNL titles (Geohegan 2003; Puretzky 2005; Puretzky 2008; Geohegan 2011; Jackson 2010; Stadermann 2009) | 2026-12-09 | 4 records, 2 none | all 4 are citation-only (no full text on OSTI) |
| Semantic Scholar graph/v1/paper/DOI:{doi} | 16 key starting-list DOIs | 2026-12-09 | 16 resolved | openAccessPdf CLOSED for all 16 |
| OSTI.gov API records?title= (phrase) | 6 titles (Stadermann 2009; In 2011; Meshot 2012; Oliver 2013; Amama 2009; Kim 2010) | 2026-12-09 | 0 each | title field behaves as phrase match |
| OSTI.gov API records?q= | 5 author+keyword queries (Stadermann/In/Meshot/Amama/Kim) | 2026-12-09 | 4 shown each | targets not found; found LLNL Carbon 2020 (10.1016/j.carbon.2019.12.023), Carbon 2022 (10.1016/j.carbon.2022.09.068), Carbon 2023 metal-foil review (10.1016/j.carbon.2023.02.054), Carbon 2020 solid-carbon dewetting (10.1016/j.carbon.2020.04.064) |
| WebSearch | "Kinetics of water-assisted single-walled carbon nanotube synthesis revealed by a time-evolution analysis" pdf | 2026-12-09 | 10 links | no OA copy of Futaba PRL; found APS March Meeting 2005 abstract; arXiv 2611.00739 (in-situ growth dynamics + multimodal ML, Nov 2026); arXiv 2504.19169 |
| arXiv API id_list=2611.00739,2504.19169 + PDF of 2611.00739 | (id lookup) | 2026-12-09 | 2 | 2611.00739 read in full (AIST, Oct 2026 preprint) |
| Crossref query.bibliographic | Yasuda Futaba Yumura Iijima Hata APL 2008 93 143115 | 2026-12-09 | 1,012,741 (top 2 read) | 10.1063/1.2987480 telecentric in-situ height monitoring; also Yamada 2008 Nano Lett 10.1021/nl801981m |
| Crossref query.bibliographic | Dee Schneider Zakharov Kidambi Hart Carbon 2022 192 249 | 2026-12-09 | 11,156,528 (top 2 read) | 10.1016/j.carbon.2022.02.019 (ETEM image automation) |
| Crossref query.bibliographic | Lin Muroga ... Futaba ACS Nano 2023 17 22821 | 2026-12-09 | 1,032,218 (top 2 read) | 10.1021/acsnano.3c07587 |
| Crossref query.bibliographic | Kimura Futaba Yumura Hata JACS 2012 134 9219 | 2026-12-09 | 5,180,703 (top 2 read) | 10.1021/ja300769j |
| HAL hal.science (direct PDF) | hal-01067024 (Jourdain 2013); hal-01157524 (Landois 2015) | 2026-12-09 | blocked | Anubis "not a bot" page; WebFetch also denied; Pi not used per coordinator |
| Springer link.springer.com (OA PDF) | 10.1557/jmr.2016.498 (Bedewy JMR) | 2026-12-09 | blocked | JS client challenge (curl and WebFetch) |
| WebSearch | "Current understanding of the growth of carbon nanotubes in catalytic chemical vapour deposition" Jourdain Bichara pdf | 2026-12-09 | 10 links | only HAL/esploro records |
| OpenAlex works/doi (locations) | 14 DOIs (Bedewy JMR, Jourdain, Landois, Rao, Kimura, Hasegawa JJAP, Combrisson, Matsumoto, Sato, Sakurai 2024, Dee 2019, LLNL 2020/2022/2023) | 2026-12-09 | 14 | alternate OA copies found (Aalto, PMC, OSTI) |
| MIT DSpace (handle 1721.1/119379, bitstream) | Li et al. 2016 JPCC | 2026-12-09 | 429 twice | rate-limited (Retry-After 900 s); retry later |
| IOP iopscience (bronze OA PDF) | 10.1143/JJAP.49.085104 (Hasegawa 2010 JJAP) | 2026-12-09 | 403 | blocked for runner |
| Aalto research portal PDF | 10.1021/acsnano.8b06511 (Rao 2018) | 2026-12-09 | 403 | blocked; try NRC/ACS |
| OSTI purl (direct PDFs) | 1336127, 1357358, 1498100, 1642502, 2005057 | 2026-12-09 | 5 PDFs | read (verified full text) |
| nature.com PDF | 10.1038/srep03334; 10.1038/npjcompumats.2016.31 | 2026-12-09 | 2 PDFs | read |
| OpenAlex works/doi (abstract_inverted_index) | 28 closed key DOIs in 3 batches | 2026-12-09 | 23 abstracts | none for Cho 2014, Liu 2005, Liu 2007, Puretzky 2005, Hasegawa & Noda Carbon 2011 |
| Semantic Scholar graph/v1 (abstract,tldr) | same 5 DOIs | 2026-12-09 | 0 abstracts |  |
| ScienceDirect via WebFetch | Liu 2007 (guessed PII) | 2026-12-09 | 403 | blocked |
| WebSearch | "A growth mark method for studying growth mechanism of carbon nanotube arrays" abstract | 2026-12-09 | 10 links | abstract text via library catalog (searchworks.jioinstitute.edu.in); Tsinghua growth-mark patents |
| OpenAlex works?search= | in situ mass carbon nanotube forest growth microbalance | 2026-12-09 | 464 | Kaminska 2007 in-situ Raman imaging; Robertson 2012 pssb forests review; Bedewy 2014 PhD thesis (Deep Blue 2027.42/107179) |
| OpenAlex works?search= | tapered element oscillating microbalance carbon nanotube growth kinetics | 2026-12-09 | 70 | Svrcek 2006 JCP TEOM (10.1063/1.2192515); Le Normand 2009 JPCC TEOM (10.1021/jp8111952) |
| OpenAlex works?search= | thermogravimetric in situ growth kinetics vertically aligned carbon nanotubes | 2026-12-09 | 1,468 | nothing new on forest mass kinetics beyond Einarsson 2008 |
| OpenAlex works?search= | quartz crystal microbalance carbon nanotube growth in situ | 2026-12-09 | 4,427 | no CVD-growth QCM hits in top 6 |
| OpenAlex works?search= filter=type:dissertation | Meshot carbon nanotube forest growth dissertation | 2026-12-09 | 16 | Bedewy 2014 PhD; J. Li 2016 PhD (Deep Blue); S.J. Park 2014 PhD |
| OpenAlex works?search= filter=type:dissertation | carbon nanotube forest growth kinetics termination | 2026-12-09 | 171 | Vinten 2013 PhD (uOttawa); Dee 2015 SM (MIT); H. Vincent 2014 (MIT, consistency); Pimonov 2021; Ajiboye 2016 |
| Deep Blue (UMich) handle 2027.42/107179 and J. Li thesis bitstream | Bedewy 2014 PhD; J. Li 2016 PhD | 2026-12-09 | 403 | Cloudflare challenge; not read |
| MIT DSpace 1721.1/89984 | H. Vincent 2014 thesis | 2026-12-09 | 429 | rate-limited; not read |
| NRC Publications Archive (direct PDF) | Rao et al. 2018 ACS Nano | 2026-12-09 | 1 PDF | read forest section (verified full text) |
| OSTI purl 1581239 | Dee et al. 2019 Carbon | 2026-12-09 | 1 PDF | downloaded, not read (time) |
| Europe PMC REST fullTextXML | PMC9078519 (Matsumoto 2018) | 2026-12-09 | HTTP 500 | not read |

## 5. Mechanics thread: mechanics, porosity, infiltration, metals, BYU prior work (123 rows)

| Engine | Query or target (filter) | Date | Result count or status | Notes |
|---|---|---|---|---|
| crossref | Abadi Nanoscale 2012 carbon nanotube forest morphology micro-compression | 2026-12-09 | 6874965 |  |
| crossref | Qiu Bahr Zbib coordinated buckling carbon nanotube turfs Carbon 2011 | 2026-12-09 | 1144502 |  |
| crossref | Maschmann in situ SEM observation column-like foam-like CNT array nanoindentation ACS Applied Materials Interfaces | 2026-12-09 | 163756 |  |
| crossref | Bedewy Hart mechanical coupling limits density quality self-organized carbon nanotube growth Nanoscale 2013 | 2026-12-09 | 475964 |  |
| crossref | Esconjauregui growth of ultrahigh density vertically aligned carbon nanotube forests interconnects ACS Nano 2010 | 2026-12-09 | 283012 |  |
| crossref | Sugime ultra-high density carbon nanotube forests Applied Physics Letters 2013 | 2026-12-09 | 1821396 |  |
| crossref | Zhong growth of ultrahigh density single-walled carbon nanotube forests by improved catalyst design ACS Nano 2012 | 2026-12-09 | 63309 |  |
| crossref | Abadi conformal coating carbon nanotube forest mechanical Nanotechnology 2013 | 2026-12-09 | 7766133 |  |
| crossref | Hashempour direct growth of MWCNTs on 304 stainless steel Carbon 2013 | 2026-12-09 | 8570773 |  |
| openalex-authors | Brian D. Jensen | 2026-12-09 | n/a |  |
| openalex-authors | Robert C. Davis | 2026-12-09 | n/a |  |
| openalex-authors | Richard R. Vanfleet | 2026-12-09 | n/a |  |
| openalex-works | author.id:A5082204236 (Jensen) + title_and_abstract.search:carbon nanotube | 2026-12-09 | 40 |  |
| openalex-works | author.id:A5082204236 (Jensen) + title_and_abstract.search:nanotube | 2026-12-09 | 41 |  |
| openalex-works | author.id:A5072063394 (Davis) + title_and_abstract.search:carbon nanotube | 2026-12-09 | 73 |  |
| openalex-works | author.id:A5072063394 (Davis) + title_and_abstract.search:nanotube | 2026-12-09 | 74 |  |
| openalex-works | author.id:A5049878089 (Vanfleet) + title_and_abstract.search:carbon nanotube | 2026-12-09 | 70 |  |
| openalex-works | author.id:A5049878089 (Vanfleet) + title_and_abstract.search:nanotube | 2026-12-09 | 70 |  |
| openalex | carbon nanotube forest growth substrate curvature stress in situ | 2026-12-09 | 654 |  |
| openalex | wafer curvature carbon nanotube growth | 2026-12-09 | 5225 |  |
| openalex | Stoney equation carbon nanotube forest growth stress | 2026-12-09 | 15 |  |
| openalex | multi-beam optical stress sensor carbon nanotube | 2026-12-09 | 16344 |  |
| openalex | cantilever deflection during carbon nanotube growth | 2026-12-09 | 4587 |  |
| s2 | in situ stress measurement carbon nanotube array growth cantilever | 2026-12-09 | 4 |  |
| crossref | in situ substrate curvature measurement during carbon nanotube growth | 2026-12-09 | 5923218 |  |
| crossref | In Situ Mechanochemical Modulation of Carbon Nanotube Forest Growth | 2026-12-09 | 3548462 |  |
| openalex | carbon nanotube forest growth under compressive load force | 2026-12-09 | 2222 |  |
| openalex | growth force carbon nanotube forest measurement | 2026-12-09 | 6726 |  |
| openalex | mechanochemical carbon nanotube growth applied stress kinetics | 2026-12-09 | 2100 |  |
| openalex | in situ nanoindentation carbon nanotube forest growth reactor | 2026-12-09 | 94 |  |
| openalex | in situ compression during carbon nanotube growth chemical vapor deposition | 2026-12-09 | 7236 |  |
| s2 | carbon nanotube forest growth under mechanical load | 2026-12-09 | 3174 |  |
| openalex | residual stress substrate bending carbon nanotube array growth | 2026-12-09 | 5391 |  |
| openalex | curling thin foil carbon nanotube growth stress | 2026-12-09 | 236 |  |
| openalex | in situ Raman stress carbon nanotube forest during growth | 2026-12-09 | 1844 |  |
| crossref | wafer curvature stress during chemical vapor deposition of carbon nanotubes | 2026-12-09 | 6962123 |  |
| openalex | microcantilever force sensor growing carbon nanotube forest | 2026-12-09 | 79 |  |
| openalex | Ajiboye Maschmann growing carbon nanotube forest mechanics | 2026-12-09 | 6 |  |
| openalex | humidity effect compression vertically aligned carbon nanotube forest | 2026-12-09 | 567 |  |
| openalex | capillary densification carbon nanotube forest water vapor condensation | 2026-12-09 | 87 |  |
| openalex | elastocapillary densification carbon nanotube forest mechanical properties | 2026-12-09 | 38 |  |
| openalex | water vapor exposure carbon nanotube array mechanical behavior | 2026-12-09 | 13695 |  |
| crossref | effect of relative humidity on mechanical response of carbon nanotube arrays | 2026-12-09 | 7031122 |  |
| openalex | post-growth densification carbon nanotube forest liquid compressive modulus | 2026-12-09 | 186 |  |
| fetch | raney2011 (http://eprints.iisc.ac.in/39587/1/Tailoring_the_microstructure.pdf) | 2026-12-09 | see access notes |  |
| fetch | misra2011 (http://eprints.iisc.ac.in/41629/1/Effect_of_density.pdf) | 2026-12-09 | see access notes |  |
| fetch | pathak2009 (https://publications.aston.ac.uk/id/eprint/38561/1/Pathak_2009-Viscoelasticity_and_high_buckling_stress_of_dense_CNT_brushes.pdf) | 2026-12-09 | see access notes |  |
| fetch | hajilounezhad2021 (https://www.nature.com/articles/s41524-021-00603-8.pdf) | 2026-12-09 | see access notes |  |
| fetch | dee2019 (https://www.osti.gov/servlets/purl/1498100) | 2026-12-09 | see access notes |  |
| fetch | balakrishnan2016 (https://www.osti.gov/servlets/purl/1357358) | 2026-12-09 | see access notes |  |
| fetch | hart2014report (https://www.osti.gov/servlets/purl/1160219) | 2026-12-09 | see access notes |  |
| fetch | moyer2023 (https://www.osti.gov/servlets/purl/2005057) | 2026-12-09 | see access notes |  |
| fetch | misra2011 (https://iopscience.iop.org/article/10.1088/0957-4484/22/42/425705/pdf) | 2026-12-09 | see access notes |  |
| fetch | poelma2014 (https://repository.tudelft.nl/file/File_21bd6de5-3aa9-43f2-9175-470b63cb6bc2) | 2026-12-09 | see access notes |  |
| fetch | brieland2014 (https://onlinelibrary.wiley.com/doi/pdfdirect/10.1002/adfm.201400851) | 2026-12-09 | see access notes |  |
| core-web | Raney 2011 title | 2026-12-09 | n/a |  |
| scholar.archive.org | doi:10.1016/j.carbon.2011.04.066 | 2026-12-09 | n/a |  |
| caltechauthors-api | doi:10.1002/adfm.201000305 | 2026-12-09 | 1 |  |
| caltechauthors-api | doi:10.1021/nn300376j | 2026-12-09 | 1 |  |
| caltechauthors-api | doi:10.1016/j.carbon.2011.04.066 | 2026-12-09 | 1 |  |
| caltechauthors-api | doi:10.1088/0957-4484/22/42/425705 | 2026-12-09 | 1 |  |
| caltechauthors-api | doi:10.1088/0957-4484/24/25/255707 | 2026-12-09 | 1 |  |
| caltechauthors-api | doi:10.1021/nn402710j | 2026-12-09 | 1 |  |
| fetch | pathak2013si (https://authors.library.caltech.edu/records/mehad-gq046/files/nn402710j_si_001.pdf?download=1) | 2026-12-09 | see access notes |  |
| fetch | pathak2012si1 (https://authors.library.caltech.edu/records/ameq3-fts69/files/nn300376j_si_001.pdf?download=1) | 2026-12-09 | see access notes |  |
| fetch | pathak2012si2 (https://authors.library.caltech.edu/records/ameq3-fts69/files/nn300376j_si_002.pdf?download=1) | 2026-12-09 | see access notes |  |
| openalex | three-point bending vertically aligned carbon nanotube array | 2026-12-09 | 9597 |  |
| openalex | bending test carbon nanotube forest grown on metal foil | 2026-12-09 | 579 |  |
| openalex | flexural modulus carbon nanotube forest beam bending | 2026-12-09 | 628 |  |
| crossref | three-point bending carbon nanotube forest | 2026-12-09 | 2924468 |  |
| openalex | bending carbon nanotube array coated stainless steel foil flexible electrode mechanical | 2026-12-09 | 1504 |  |
| openalex-works (ScholarsArchive source) | carbon infiltrated carbon nanotube | 2026-12-09 | 25 |  |
| openalex-works (ScholarsArchive source) | carbon nanotube mechanical | 2026-12-09 | 14 |  |
| openalex-works (ScholarsArchive source) | carbon nanotube stainless steel | 2026-12-09 | 3 |  |
| europepmc-fulltext | PMC13422402 | 2026-12-09 | n/a |  |
| fetch | stevens2018 (https://scholarsarchive.byu.edu/cgi/viewcontent.cgi?article=3135&context=facpub) | 2026-12-09 | see access notes |  |
| fetch | fagergren2019 (https://scholarsarchive.byu.edu/context/etd/article/9826/viewcontent/etd10474.pdf) | 2026-12-09 | see access notes |  |
| crossref | Bedewy Meshot Hart collective mechanism evolution self-termination vertically aligned carbon nanotube growth J Phys Chem C 2009 | 2026-12-09 | 71290 |  |
| crossref | Wardle fabrication characterization ultrahigh-volume-fraction aligned carbon nanotube polymer composites Advanced Materials 2008 | 2026-12-09 | 1269354 |  |
| crossref | Hata water-assisted highly efficient synthesis of impurity-free single-walled carbon nanotubes Science 2004 | 2026-12-09 | 1351696 |  |
| crossref | Yaglioglu Cao Hart Martens Slocum wide range control microstructure mechanical properties carbon nanotube forests fixed floating catalyst | 2026-12-09 | 68411 |  |
| crossref | De Volder elastocapillary densification robust carbon nanotube micropillars | 2026-12-09 | 11920519 |  |
| pubmed-esearch | 10.1038/nmat1782[doi] | 2026-12-09 | 1 |  |
| pubmed-esearch | 10.1038/nnano.2007.186[doi] | 2026-12-09 | 1 |  |
| pubmed-esearch | 10.1038/nnano.2006.56[doi] | 2026-12-09 | 1 |  |
| openalex | as-grown forest density 0.029 g/cm3 single-walled | 2026-12-09 | 60 |  |
| openalex | mass density of carbon nanotube forest measured X-ray attenuation | 2026-12-09 | 1269 |  |
| openalex | carbon nanotube forest mass density g/cm3 weighing height area | 2026-12-09 | 61 |  |
| openalex fulltext.search | "0.029 g/cm3" + nanotube | 2026-12-09 | n/a |  |
| fetch | meshot2020 (https://www.osti.gov/servlets/purl/1642502) | 2026-12-09 | see access notes |  |
| s2-snippet | as-grown SWCNT forest density 0.029 g/cm3 | 2026-12-09 | n/a |  |
| openalex | carbon nanotube forest exposure ambient air humidity mechanical properties change aging | 2026-12-09 | 819 |  |
| openalex | vapor condensation densification vertically aligned carbon nanotube forest | 2026-12-09 | 91 |  |
| openalex | carbon nanotube array compression wet liquid immersion mechanical response | 2026-12-09 | 1352 |  |
| openalex | carbon nanotube forest wettability change air exposure hydrophilic aging | 2026-12-09 | 793 |  |
| crossref | humidity dependence carbon nanotube forest compressive mechanical response | 2026-12-09 | 4371402 |  |
| crossref | Li Bedewy Hart highly consistent atmospheric pressure synthesis carbon nanotube forests mitigation of moisture transients | 2026-12-09 | 527777 |  |
| crossref | Chakrapani capillarity-driven assembly two-dimensional cellular carbon nanotube foams PNAS | 2026-12-09 | 314602 |  |
| openalex | relative humidity carbon nanotube foam sponge compression moisture | 2026-12-09 | 513 |  |
| crossref | Aria Gharib reversible tuning wettability carbon nanotube arrays ultraviolet ozone vacuum pyrolysis | 2026-12-09 | 91465 |  |
| pubmed-esearch | 10.1073/pnas.0400734101[doi] | 2026-12-09 | 1 |  |
| openalex | quartz crystal microbalance in situ carbon nanotube growth | 2026-12-09 | 4427 |  |
| openalex | tapered element oscillating microbalance carbon nanotube growth kinetics | 2026-12-09 | 70 |  |
| openalex | in situ thermogravimetric analysis carbon nanotube growth kinetics substrate catalyst | 2026-12-09 | 3937 |  |
| openalex | real-time mass measurement vertically aligned carbon nanotube forest growth | 2026-12-09 | 2019 |  |
| crossref | microbalance measurement of carbon nanotube growth rate in situ | 2026-12-09 | 4322694 |  |
| fetch | roumeli2019 (https://www.mdpi.com/2079-4991/9/3/444/pdf?version=1552657070) | 2026-12-09 | see access notes |  |
| openalex | review mechanics vertically aligned carbon nanotube forests compression buckling (&filter=type:review) | 2026-12-09 | 46 |  |
| openalex | mechanical behavior carbon nanotube forests review process structure property (&filter=type:review) | 2026-12-09 | 2534 |  |
| crossref | review mechanical behavior of vertically aligned carbon nanotube arrays foams | 2026-12-09 | 11164527 |  |
| openalex | carbon nanotube forest mechanics open questions morphology density gradient review | 2026-12-09 | 450 |  |
| openalex | high temperature compression vertically aligned carbon nanotube array elevated temperature mechanical | 2026-12-09 | 2172 |  |
| openalex | high temperature nanoindentation carbon nanotube forest vacuum | 2026-12-09 | 311 |  |
| crossref | temperature dependent compressive behavior aligned carbon nanotube arrays | 2026-12-09 | 4192975 |  |
| WebSearch | "Tailoring the microstructure and mechanical properties of arrays of aligned multiwall carbon nanotubes by utilizing different hydrogen concentrations" pdf | 2026-12-09 | 10 links (CaltechAUTHORS record found) |  |
| WebFetch | onlinelibrary.wiley.com pdfdirect 10.1002/adfm.201400851 | 2026-12-09 | HTTP 403 |  |
| WebFetch | sciencedirect.com article page (Elsevier abstract test) | 2026-12-09 | HTTP 403 |  |
| WebFetch | eprints.iisc.ac.in Raney 2011 PDF | 2026-12-09 | HTTP 403 |  |
| WebFetch | nature.com/articles/nmat1782 | 2026-12-09 | 303 to login/cookie service, not followed |  |
| WebFetch | scholarsarchive.byu.edu Stevens 2018 PDF | 2026-12-09 | HTTP 403 (Cloudflare) |  |
| curl | deepblue.lib.umich.edu handle 2027.42/108652 | 2026-12-09 | HTTP 403 |  |
| curl | iopscience PDFs (Misra 2011) | 2026-12-09 | HTTP 403 (Cloudflare) |  |
| curl | zenodo record 3425259 (Zhong 2012) | 2026-12-09 | HTTP 410 record deleted |  |
