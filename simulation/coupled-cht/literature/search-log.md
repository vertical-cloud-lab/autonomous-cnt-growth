# Search log: substrate temperature uniformity in cold-wall CVD

Compiled 2026-12-12 (UTC) for the coupled conjugate-heat-transfer study of the growth cell (20 mm Si coupon on a
quartz carrier over a 1 in. HeatWave 102746 button heater, water-cooled DN63CF six-way cross, about 1 atm).
Synthesis: [`cold-wall-uniformity.md`](cold-wall-uniformity.md); one line per source: [`sources.csv`](sources.csv).

## Read first (not repeated)

The repo's earlier surveys were read before searching (worktree of branch `claude/simulation-wave`):
`simulation/cfd/literature/survey-reactor.md` and `survey-cell-purge.md` (gas preheat in the Meshot/Plata
and Nessim reactors, tube-furnace setpoint offsets, Bedewy-group preheater, CFD precedents),
`simulation/thermal-fea/literature/` (notes.md, sources.md: nanoCVD wall temperatures from Bointon 2015 and
Arjmandi-Tash 2017, HeatWave power estimates in vacuum only) and `simulation/validation-data/` (Meshot 2020
wafer-run statistics, HeatWave 102746 drawing notes). None of them held a measured across-substrate spread or a
heater-to-substrate offset for a cold-wall stage, which is what this search looked for.

## Edison Scientific (not run)

| Time (UTC) | Attempt | Result |
|---|---|---|
| 20:53 | `EdisonClient(api_key=EDISON_PLATFORM_API_KEY)`, `create_task` with `JobNames.LITERATURE` for the two queries in [`edison/queries.md`](edison/queries.md) ("uniformity" and "fixes") | `POST /auth/login` returned 403 Forbidden; no task created |
| 20:55 | one retry with `auth_type=JWT` and the same secret | client built; `create_task` returned "Permission denied for task job-futurehouse-paperqa3"; no task created |

No task id exists, so there are no trajectories to fetch. This matches the failures recorded on 2026-12-09 in
`design/growth/edison/README.md` and `simulation/literature/edison/README.md`: the repository's key is refused
for literature jobs. The script [`edison/edison_tasks.py`](edison/edison_tasks.py) (adapted from
`simulation/literature/edison/edison_tasks.py`) and the query texts are kept so a follow-up run can submit them
once the key works (`submit`, then `wait --max-wait-min 35`).

## Manual searches

Scholarly APIs, run from a script (2026-12-12, 20:57 to 21:10 UTC). Counts are the engines' total hits; the
useful hits were then chased by DOI.

| Engine | Query | Hits |
|---|---|---|
| openalex | `suspended heated silicon platform rapid thermal control surface reactions carbon nanotube synthesis` | 2959 |
| openalex | `statistical analysis of variation in laboratory growth of carbon nanotube forests` | 3791 |
| openalex | `plasma enhanced chemical vapor deposition carbon nanotubes nanofibers how uniform do they grow` | 4191 |
| openalex | `substrate temperature uniformity cold-wall chemical vapor deposition carbon nanotube` | 7101 |
| openalex | `carbon nanotube forest height gradient substrate temperature gradient` | 2059 |
| openalex | `cold wall reactor carbon nanotube forest pyrometer substrate temperature calibration thermocouple` | 8 |
| openalex | `resistively heated silicon substrate carbon nanotube growth infrared camera temperature distribution` | 1566 |
| openalex | `Joule heating substrate vertically aligned carbon nanotubes temperature non-uniformity` | 2963 |
| crossref | `Saedi 2020 Review of Scientific Instruments 91 013907` | 18696428 |
| crossref | `van Laake Hart Slocum suspended heated silicon platform Review of Scientific Instruments 2007` | 515271 |
| crossref | `Meshot Plata Tawfick Zhang Verploegen Hart engineering vertically aligned carbon nanotube growth by decoupled thermal treatment` | 68617 |
| s2 | `substrate temperature uniformity cold wall CVD carbon nanotube forest` | ERROR HTTPError: HTTP Error 429:  |
| s2 | `temperature gradient across substrate carbon nanotube forest height map` | ERROR HTTPError: HTTP Error 429:  |
| openalex | `van Laake suspended heated silicon platform thesis Massachusetts Institute of Technology` | 2 |
| openalex | `Desktop growth of carbon nanotube monoliths with in situ optical imaging` | 70 |
| openalex | `Teo plasma enhanced chemical vapour deposition carbon nanotubes nanofibres how uniform do they grow` | 121 |
| openalex | `wafer scale carbon nanotube forest growth uniformity cold wall reactor temperature uniformity heater` | 86 |
| openalex | `carbon nanotube forest growth rate map across wafer temperature non-uniformity` | 467 |
| openalex | `cold wall CVD heater temperature substrate surface temperature difference thermocouple` | 812 |
| openalex | `rapid thermal processing carbon nanotube growth infrared heating substrate temperature measurement pyrometer` | 314 |
| openalex | `carbon nanotube forest height uniformity substrate edge effect temperature` | 1881 |
| openalex | `significance of plasma heating in carbon nanotube and nanofiber growth` | 3930 |
| openalex | `substrate heater surface temperature lower than heater thermocouple pyrometer calibration deposition` | 490 |
| openalex | `temperature calibration substrate surface heater thermocouple difference eutectic melting point calibration CVD` | 71 |
| openalex | `carbon nanotube forest growth substrate temperature measured thermocouple attached to substrate surface cold wall` | 155 |
| openalex | `graphite heater cold wall reactor carbon nanotube forest temperature calibrated pyrometer` | 8 |
| openalex | `in situ substrate temperature measurement emissivity change carbon nanotube growth pyrometer` | 385 |
| openalex | `resistive heating silicon substrate carbon nanotube forest growth rapid heating cold wall chamber temperature uniformity` | 263 |
| openalex | `hot stage CVD carbon nanotube forest temperature distribution infrared thermography substrate` | 23 |
| openalex | `Wirth Zhang Zhong Hofmann Robertson diffusion and reaction limited growth of carbon nanotube forests` | 73 |
| openalex | `Esconjauregui growth of ultrahigh density vertically aligned carbon nanotube forests for interconnects` | 58 |
| openalex | `Sugime low temperature growth of ultra-high mass density carbon nanotube forests on conductive supports` | 84 |
| openalex | `Robertson Hofmann cold wall carbon nanotube growth temperature calibrated pyrometer heater surface` | 8 |

Lookups by identifier:

- **OpenAlex works by DOI** (abstracts and open-access links): 10.1063/1.2760936, 10.1002/smll.200600716,
  10.1021/nn400507y, 10.1088/0957-4484/14/2/321, 10.1021/nn900446a, 10.1016/j.measurement.2017.02.012,
  10.1021/nl049629g, 10.1088/0957-4484/20/40/405611.
- **Europe PMC by DOI**: 10.1021/acs.iecr.4c03787 (PMC12164265, open), 10.1021/acs.iecr.5c04214 (PMC12750536,
  open), 10.1088/0957-4484/14/2/321, 10.1021/nn400507y and 10.1088/0957-4484/20/40/405611 (none in PMC).
- **MIT DSpace API** (`dspace.mit.edu/server/api/discover/search/objects`): "Desktop systems for manufacturing
  carbon nanotube films by chemical vapor deposition" (Kuhn 2007), "Process variables controlling consistency of
  carbon nanotube forest growth" (Vincent 2014: hot-wall furnace, not used), "van Laake suspended heated silicon
  platform" (found Hart 2006), "Plata ... thesis 2009", "Force-modulated growth of carbon nanotube forests" (Dee
  2015, and Dee 2020), "Carbon nanotube growth on challenging substrates" (Steiner 2012). Full texts downloaded
  to `/tmp` and searched for thermocouple, pyrometer, IR sensor, calibration, uniformity and gradient passages.
- **OSTI**: 1642502 (Meshot 2020 accepted manuscript) and 1498100 (Dee 2018 accepted manuscript).
- **Vendor PDFs re-read here**: HeatWave TB-212; CVD Equipment PECVD200 datasheet; DCA substrate manipulator page.
- Checked with no usable temperature detail: Zhong, Xie, Yang, Robertson 2014 Carbon (cold wall, 15 mbar;
  Cambridge repository copy); Kuhn 2007 points to an earlier reference for its IR-sensor calibration.

## Blocked or not reached

| Site | What | Result |
|---|---|---|
| Semantic Scholar API | 2 keyword queries | HTTP 429 (rate limit); not retried |
| iopscience.iop.org | Teo 2003, Guzman de Villoria 2009 PDFs | 403; abstracts only |
| pubs.acs.org | Najaf Tomaraei 2025 PDF | 403; read the PMC copy instead |
| deepblue.lib.umich.edu | Bedewy 2014 and Meshot 2012 dissertations (API and handle page) | 403; not read (Meshot's Ch. 5 details come from the repo's earlier survey) |
| repository.cam.ac.uk | Sugime 2015 APL (TiSiN) and Sugime 2015 ACS AMI copies | 503 |
| hdl.handle.net/11858 (Max Planck repository) | 2011 APL on CoSi2 supports | 403 |
| ScienceDirect via doi.org | Shimada 2017 Measurement (thermocouple controller) | HTML stub only; not read |
| AIP (van Laake 2007) | not attempted: earlier runs in this repo recorded AIP's Cloudflare check | abstract only |
| Google Scholar | not used: it blocks runners, and the lab Pi route was not used for this task | n/a |

## Vendor specifications (helper agent, WebSearch and page fetches, 2026-12-12)

WebSearch queries:

1. Aixtron Black Magic "temperature uniformity" CVD graphene carbon nanotube
2. Moorfield nanoCVD-8G "uniformity" temperature heater
3. HeatWave Labs substrate heater temperature uniformity button heater cathode.com
4. Planartech CVD graphene system temperature uniformity cold wall
5. "Black Magic" Aixtron specifications "uniformity" "°C" substrate heater datasheet facility
6. nanoCVD-8G Moorfield specifications "temperature" "uniformity" resistive heater 1100 °C
7. Aixtron "BM Pro" OR "BM Novo" graphene CNT "temperature uniformity" OR "uniformity of" heater "±"
8. CVD Equipment Corporation FirstNano EasyTube cold wall "temperature uniformity" specification
9. tectra Boralectric heater "uniformity" substrate heater ± °C
10. Kurt J. Lesker substrate heater "temperature uniformity" "±" mm wafer vacuum
11. substrate heater vacuum "uniformity" "±1%" OR "±2%" OR "± 2 °C" over 2 inch OR 50 mm OR 100 mm datasheet Neocera OR "Blue Wave" OR AJA OR Thermionics
12. Boralectric heater PBN pyrolytic graphite "temperature uniformity" Momentive datasheet
13. tectra GmbH sample heater Boralectric "uniformity" UHV heater 1200 °C
14. "Black Magic" Aixtron CVD university facility specifications "uniformity" heater "6 inch" OR "4 inch" OR "150 mm" graphite heater thermocouple
15. Blue Wave Semiconductors boron nitride substrate heater uniformity "°C" 1200
16. aixtron.com BM Novo carbon nanotube graphene product page heater temperature
17. planarTECH planarGROW CVD system specifications temperature uniformity graphene
18. Thermic Edge button heater OR substrate heater "uniformity" "±" °C vacuum
19. lesker.com substrate heating "uniformity" sputtering substrate heater ±

Pages read: cathode.com (h_uhv.htm; TB-212, TB-123, TB-175, TB-169, 3.1.1, 3.1.2, 3.2.2; drawings 102746a1 and
101089C, both without a text layer, 102746a1 viewed as an image); Chalmers MC2 equipment pages (tools 191 and 231);
PolyU UMF BM Pro 4 page; Stanford SNF guide node 364; Moorfield nanoCVD-8G and nanoCVD-WG brochures (Quantum Design
USA); Oxford Instruments PlasmaPro 100 Nano archive page; planartech.com home page; CVD Equipment PECVD200 page and
datasheet; DCA substrate manipulator page; Neocera conductive heaters page; Blue Wave Semiconductors heater pages;
Riber substrate heaters page.

What was found: no cold-wall CVD vendor (Aixtron, Moorfield, Oxford Instruments, Planartech) publishes a substrate
temperature uniformity number; only heater makers and one heated-stage system do. Not found in time: Momentive /
Boralectric, tectra, Kurt J. Lesker, Thermocoax, Bach, Watlow, Thermionics, AJA, MTI. Seen only in search snippets
(not used in the table): Thermic Edge button heaters "<2%" uniformity; an AZoNano item on an Aixtron 300 mm system
with "ARGUS in-situ thermal mapping"; Planartech planarGROW units described as hot-wall tube systems.

Blocked or missing: environmental-expert.com and thermicedge.com (403); aixtron.com nanotechnology and BM Novo
pages, a UCSB facility page, a guessed ajaint.com page and planartech.com/planargrow (404); tectra.de (no
connection).

## Laser heating, cold-wall graphene and simulations (helper agent, 2026-12-12)

- **OpenAlex DOI lookups:** 10.1038/npjcompumats.2016.31, 10.1002/adma.201501600, 10.1016/j.carbon.2017.03.014,
  10.1021/acs.iecr.5c04214, 10.1063/1.5110656, 10.1016/j.cplett.2008.04.008, 10.1063/1.1809592,
  10.1016/j.mssp.2018.07.006, 10.1021/acs.jpcc.6b03880, 10.1021/acsnano.0c05685, 10.1088/0957-4484/18/16/165707,
  10.1021/nn503347a, 10.1038/nmat3231.
- **OpenAlex searches:** Saedi (filtered to Rev. Sci. Instrum. 2020); Bointon resistive heating cold wall graphene;
  laser heated silicon pillars carbon nanotube growth in situ Raman temperature; autonomous research system ARES
  carbon nanotube growth Raman; cold wall CVD graphene substrate temperature pyrometer calibration; Joule heating
  copper foil graphene growth temperature distribution infrared camera; cold-wall CVD reactor graphene
  computational fluid dynamics substrate temperature simulation; cold wall chemical vapor deposition reactor heat
  transfer simulation substrate temperature nonuniformity atmospheric pressure; rapid CVD growth millimetre-sized
  single crystal graphene cold-wall reactor; graphene CVD Cu foil temperature measured thermocouple heater difference
  calibration melting point copper; in situ Raman temperature silicon substrate carbon nanotube growth cold wall
  Chiashi; the titles of Nikolaev 2014, Rao 2012 and Rao 2013; thermal model laser heated micropillar temperature
  carbon nanotube growth Raman; Habuka silicon wafer temperature distribution simulation epitaxial reactor halogen
  lamp; susceptor substrate temperature uniformity numerical simulation cold wall CVD reactor conjugate heat transfer;
  temperature non-uniformity substrate cold-wall CVD reactor measured thermocouple wafer graphene; laser heated
  chemical vapor deposition carbon nanotube forest pyrometer temperature measurement spatial distribution;
  radiation-mode optical microscopy growth of graphene temperature; Chiashi cold wall CVD generation of single-walled
  carbon nanotubes in situ Raman scattering growth stage; real-time optical diagnostics of graphene growth induced by
  pulsed chemical vapor deposition; laser-induced growth single-walled carbon nanotubes in situ Raman temperature
  Grigoropoulos; Raman thermometry silicon substrate temperature during laser chemical vapor deposition carbon
  nanotubes temperature gradient; OpenFOAM copper foil temperature graphene chemical vapor deposition reactor
  simulation non-uniform; conjugate heat transfer simulation graphene CVD copper foil temperature gas flow cooling;
  Linkam TS1500 heating stage temperature calibration in situ Raman carbon nanotube growth; heating stage actual
  sample temperature lower than set point calibration Raman silicon peak in situ growth.
- **Crossref:** Saedi 2020 Review of Scientific Instruments 91 013907; "Development of a reactor for the in situ
  monitoring of 2D materials growth on liquid metal catalysts"; the Aurenzi DOI record; posted content: copper foil
  temperature non-uniform graphene CVD OpenFOAM.
- **Semantic Scholar:** the Saedi reactor title (429, rate limit).
- **arXiv API:** `ti:"resistive heating cold wall"`; `au:Bointon AND ti:graphene`; `all:"cold wall" AND au:Craciun`.
- **WebSearch:** Joule-heated copper foil graphene CVD temperature uniformity pyrometer infrared camera measured
  temperature distribution foil; cold-wall CVD graphene sample temperature lower than heater thermocouple calibration
  pyrometer offset; Aixtron Black Magic graphene growth temperature calibration pyrometer thermocouple copper foil
  actual temperature lower; COMSOL simulation cold-wall CVD reactor heater stage substrate surface temperature
  difference graphene growth; substrate heater temperature calibration Au-Si eutectic melting thermocouple reading
  offset cold-wall CVD sample surface.
- **Europe PMC:** full-text XML of PMC12750536 (Aurenzi 2025) worked; its supplementary files returned HTTP 500.
- **Open copies read:** Nature (Nikolaev 2016, Chang 2020), OSTI (Share 2016), arXiv (Bointon 2015 with SI,
  Arjmandi-Tash 2017, Miseikis 2015, Robinson 2012, Piazzi 2012), Leiden repository (Saedi 2020), Strathprints
  (Burton 2020), TU/e repository (van de Burgt 2014).
- **Checked and dropped:** Minakov 2019 (hot-wall tube); Stewart 1995 thesis (susceptor held at a fixed
  temperature); Terasawa 2015 (no calibration details); Pimonov 2021 and Zamudio Medina 2024 theses (Linkam TS1500
  stage at 1 atm, no calibration reported); an SNF BM Pro report (no numbers); Irikura 2018 (PDF would not parse);
  Nikolaev 2014 (ACS Nano) and Rao 2012 (Nat. Mater.), abstracts only, no temperature details.
- **Blocked:** PMC PDF of Aurenzi 2025 (HTML page instead); ACS supporting information `ie5c04214_si_001.pdf` and
  the ACS PDF of Burton 2020 (403); pubs.rsc.org, Alnuaimi 2017 RSC Adv. (403); iopscience.iop.org: Xenidou 2004
  J. Electrochem. Soc. (a cold-wall atmospheric-pressure CFD study), Angermeier 1997 and Kaminska 2007 (403);
  chemrxiv.org, an OpenFOAM Cu-foil temperature study (Cloudflare 403); tandfonline.com, Eres 2018 (403);
  asmedigitalcollection.asme.org, Alrefae and Fisher 2021 (403).

## Worth reading next (through BYU's network, or once Edison works)

- van Laake 2007 (doi:10.1063/1.2760936): the measured temperature profile along the suspended Si platform (five
  cemented thermocouples, per Hart 2006 p. 249) is the closest published across-stage measurement for a CNT
  cold-wall heater; only the abstract was read.
- Aurenzi 2025 supporting information, Sections S6 to S8: the simulated Delta T across the 10 mm chip, in kelvin.
- Xenidou 2004 (cold-wall, atmospheric-pressure CFD) and Alnuaimi 2017 (cold-wall graphene): blocked here.
- Bedewy 2014 and Meshot 2012 dissertations (Michigan Deep Blue, 403 here): the SabreTube-type platform
  calibration.
- Submit the two Edison queries in [`edison/queries.md`](edison/queries.md) once the key is fixed.
