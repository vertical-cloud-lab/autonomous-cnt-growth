# Query log, helper A (Run 4 structural literature), 2026-12-11

All searches on 2026-12-11 with a generic user agent, at a modest pace, through open APIs and plain HTTP.
No Google Scholar, no lab Pi, no sign-ins. PDFs were kept only in a scratch directory outside the repo.
"WebSearch (general web)" is a general web-search tool used to locate vendor and agency documents, which were then fetched directly.

## Topics 1, 2, 3 and 7 (helper A)

| Engine / site | Query or URL | Date | Hits | Kept |
|---|---|---|---|---|
| USGS Seismic Design Web Services (ASCE 7-22) | `https://earthquake.usgs.gov/ws/designmaps/asce7-22.json?latitude=40.2518&longitude=-111.6493&riskCategory=II&siteClass=Default&title=BYU` (301 to `/ws/building-codes/asce7-22/calculate?...`) | 2026-12-11 | 1 response | Saved raw as `usgs_asce722_provo.json` |
| USGS Seismic Design Web Services (ASCE 7-22) | same, `siteClass=D` | 2026-12-11 | 1 response | Saved raw as `usgs_asce722_provo_siteD.json` |
| USGS Seismic Design Web Services (ASCE 7-22) | same, `siteClass=C` and `siteClass=CD` | 2026-12-11 | 1 response each | Values recorded in findings only |
| OpenAlex | `generic vibration criteria vibration-sensitive equipment` | 2026-12-11 | 15474 | Gordon 1992 (SPIE 1619, 10.1117/12.56826); Gordon 1999 (SPIE 3786, 10.1117/12.363802); Amick 1997 (J IEST, 10.17764/jiet.2.40.5.f113t722560181j4); Amick et al. 2005 (SPIE 5933, 10.1117/12.617970); IOP EES 2019 (10.1088/1755-1315/220/1/012021, OA); SHAREOK 2016 thesis (OA) |
| Crossref | `Gordon generic vibration criteria for vibration-sensitive equipment` | 2026-12-11 | 1290412 | Page ranges for Gordon 1992 (71-85) and Gordon 1999 (22-33); Ungar and Gordon Inter-Noise 1983 (10.25144/22769); Gordon and Tran 1992 benches (10.1117/12.56828) |
| colingordon.com (consultant site, author-hosted reprints) | `/research_category/vibration-and-noise-criteria/` and the three paper pages | 2026-12-11 | 11 papers listed | Author reprint PDFs of Gordon 1991, Gordon 1999, Amick et al. 2005 (read in full) |
| colingordon.com | `/research/on-generic-vibration-criteria-...`, `/design-of-stiff-low-vibration-floor-structures/`, `/visually-observable-vibration-sensitivity-of-a-laboratory-bench-microscope/`, `/a-study-of-low-frequency-ground-vibration-.../`, `/dynamics-of-stiff-floors-.../`, `/facility-vibration-issues-for-nanotechnology-research/` | 2026-12-11 | 6 pages | Reprints: Amick 1997 (J IEST), Amick et al. 1991 (SPIE 1619 pp. 180-191), Amick and Bayat 1998, Amick, Gendreau and Gordon 2002; ground-vibration reprint is a scan without text (not used) |
| Crossref | `Ungar Sturz Amick vibration control design of high technology facilities` | 2026-12-11 | 15063059 | No DOI for Ungar, Sturz and Amick (1990, Sound and Vibration); kept Ungar, Amick and Zapfe 2011 chapter (10.1002/9780470950012.ch13), Gendreau and Amick 2005 J IEST (10.17764/jiet.48.1.k3551g852v751t82) |
| OpenAlex | `ambient floor vibration measurement laboratory building one-third octave velocity` | 2026-12-11 | 452 | Nothing tabulating typical lab-floor spectra; noted ERDC-CRREL SR-20-3 (10.21079/11681/38919, fetch returned HTML, not read) and Cheng et al. 2024 Buildings (10.3390/buildings14051215, soil-propagation model, not used for numbers) |
| OpenAlex | `floor vibration survey university research building vibration criteria VC-A measured` | 2026-12-11 | 585 | Davis and Liu 2019 AISC Engineering Journal (10.62913/engj.v56i3.1151, OA, read in full) |
| orf.od.nih.gov | `/TechnicalResources/Pages/DesignRequirementsManual.aspx` then `/TechnicalResources/Documents/DRM/DRM2.108022024.pdf` | 2026-12-11 | 1 document | NIH DRM Rev. 2.1 (2024) Table 5.2.2 and Section 5.2.2 (read) |
| OpenAlex | `NIH design requirements manual floor vibration 2000 micro-inches per second laboratory` | 2026-12-11 | 27 | Nothing kept |
| OpenAlex | `FEMA P-2082 NEHRP recommended seismic provisions 2020 nonstructural components` | 2026-12-11 | 14 | Nothing kept; fema.gov returned 403 for the P-2082 PDF and page |
| OpenAlex | `ASCE 7-22 nonstructural components seismic design` | 2026-12-11 | 2907 | NIST GCR 18-917-43 (ATC-120, 10.6028/NIST.GCR.18-917-43, read in part); CSU thesis (403, not read) |
| OpenAlex | `component resonance ductility factor CAR Rpo nonstructural ASCE 7-22` | 2026-12-11 | 4 | Seismic protection of museum objects (10.31202/ecjse.1788100, OA; confirms the factor list only) |
| OpenAlex | `ASCE 7-22 Fp equation Hf Rmu CAR Rpo floor acceleration nonstructural` | 2026-12-11 | 0 | - |
| OpenAlex | `FEMA E-74 reducing the risks of nonstructural earthquake damage laboratory equipment` | 2026-12-11 | 205 | Nothing kept (FEMA E-74 itself not reachable from the runner: fema.gov 403) |
| Semantic Scholar | `ASCE 7-22 nonstructural components seismic design equation` | 2026-12-11 | HTTP 429 | Rate limited; not retried |
| Crossref | `ASCE 7-22 nonstructural component design force component resonance ductility` | 2026-12-11 | 6581416 | Nothing relevant |
| WebSearch (general web) | `ASCE 7-22 equation 13.3-1 Fp = 0.4 SDS Ip Wp Hf/Rμ CAR/Rpo "other mechanical or electrical components" ...` | 2026-12-11 | 10 links | Simpson Strong-Tie SE blog (2026-05) worked example; HCAI webinar handout (found in the second search) |
| WebSearch (general web) | `ASCE 7-22 Table 13.6-1 "CAR" "Rpo" "Ωop" "Communication equipment, computers, instrumentation" ...` | 2026-12-11 | 10 links | HCAI ASCE 7-22 webinar handout (2025, California state agency, read); NIBS NEHRP training slides (404 and expired TLS certificate, not read); UFC 3-301-01 on WBDG (expired TLS certificate, not read) |
| WebSearch (general web) | `university EH&S laboratory equipment seismic restraint requirements anchor equipment taller than 4 feet 400 lb ...` | 2026-12-11 | 19 links | UCLA EH&S lab inspection page (fetched, verified); UC Berkeley and UW thresholds seen only in search snippets (pages fetched but thresholds not found in the HTML) |
| WebSearch (general web) | `nanoindenter site requirements floor vibration criterion VC-E OR VC-D "µm/s" Hysitron OR KLA iMicro OR "Anton Paar" installation requirements` | 2026-12-11 | 10 links | Bruker Icon AFM installation page (KTH-hosted, fetched, verified); Newport environmental vibration criteria note (fetched, verified); IOA copy of Ungar and Gordon 1983 (404) |
| WebSearch (general web) | `nanoindentation instrument "vibration isolation" "floor vibration" specification site preparation guide pdf Hysitron TI 980 OR "iNano" OR "UNHT"` | 2026-12-11 | 16 links | NPL Report DEPC-MPE 004 (fetched, read); Bruker Hysitron page (no numbers) |
| WebSearch (general web) | `"G200" nanoindenter "site preparation" guide vibration isolation table floor Agilent OR Keysight pdf` | 2026-12-11 | 18 links | KLA G200 brochure (fetched, read); G200 user's guide content only as snippet; UNL TriboIndenter manual and IOA lab-design paper (404) |
| Direct fetch | KLA iMicro page; Bruker Hysitron page; Anton Paar UNHT3 page | 2026-12-11 | 3 pages | Script-rendered or 403; nothing kept |
| OpenAlex | `nanoindentation environmental vibration noise floor displacement isolation table thermal drift instrument` | 2026-12-11 | 15 | Nothing with numbers; noted Measurement 2026 digital-twin paper (10.1016/j.measurement.2026.122991, not read) |
| OpenAlex | `in situ nanoindentation SEM vibration noise displacement resolution floor vibration` | 2026-12-11 | 103 | Materials and Design 2020 high-temperature indenter (10.1016/j.matdes.2020.108727): ScienceDirect PDF 403, not read |
| WebSearch (general web) | `Mettler Toledo microbalance weighing location vibration guide pdf "weighing table" vibration-free ground floor corner of room readability 1 µg` | 2026-12-11 | 18 links | Sartorius white paper Oct. 2024 (fetched, read); Mettler "Weighing the Right Way" (403; snippet only) |
| OpenAlex | `magnetic suspension balance vibration noise uncertainty sorption measurement` | 2026-12-11 | 644 | Nothing relevant |
| OpenAlex | `thermogravimetric analysis microbalance vibration noise floor baseline disturbance building vibration` | 2026-12-11 | 2 | Nothing relevant |
| OpenAlex | `motion blur vibration machine vision camera exposure time pixel displacement criterion` | 2026-12-11 | 496 | Nothing with a criterion |
| WebSearch (general web) | `machine vision motion blur formula "pixels" exposure time object speed field of view application note Edmund Optics OR Teledyne OR Basler less than one pixel` | 2026-12-11 | 10 links | VA Imaging note (fetched, verified 0.5 pixel rule); TI SSZT704 (fetched, rule not in HTML) |
| WebSearch (general web) | `CCIP-016 "A Design Guide for Footfall Induced Vibration of Structures" Willford Young pdf response factor laboratory VC-A` | 2026-12-11 | 10 links | Concrete Centre record (no download); nothing kept |
| Crossref | `Design of floors for vibration: a new approach SCI P354 Smith Hicks Devine` | 2026-12-11 | 565138 | No record of P354 itself |
| OpenAlex | `SCI P354 design of floors for vibration new approach` | 2026-12-11 | 167 | Muhammad and Reynolds 2019 (10.1061/(asce)cf.1943-5509.0001280, open copy at Exeter, not read) |
| OpenAlex | `measured vibration levels suspended floors laboratory buildings walking mechanical one-third octave survey VC` | 2026-12-11 | 8 | Microscopy Today 2004 suspended floor (10.1017/s155192950005625x): PDF 404, not read |
| OpenAlex | `vibration survey existing laboratory building upper floor slab-on-grade comparison measured velocity` | 2026-12-11 | 899 | Nothing tabulating lab-floor spectra |
| OpenAlex (record lookup) | `works/doi:10.1088/1755-1315/220/1/012021` | 2026-12-11 | 1 | Abstract of Chik et al. 2019 (IOP PDF 403) |
| Crossref | `Design of stiff, low-vibration floor structures Amick Hardash Gillett Reaveley` | 2026-12-11 | 167711 | DOI 10.1117/12.56837 |
| Crossref | `Vibration criteria analysis on floor at laboratory room` | 2026-12-11 | 8129105 | Authors and DOI of Chik et al. 2019 |
| Crossref | `Walking-Induced Vibration of Steel-Framed Floors Supporting Sensitive Equipment Davis Liu` | 2026-12-11 | 238224 | Pages 159-172, DOI confirmed |
| Direct fetch | `https://hcai.ca.gov/document/scu-webinar-handout-cbc-2025-changes-to-the-hcai-preapprovals` | 2026-12-11 | 1 PDF (53 pp.) | Read pp. 3-30 |
| Direct fetch | `https://seblog.strongtie.com/2026/05/asce-7-22-shakes-things-up-...` | 2026-12-11 | 1 page | Read |
| Direct fetch | `https://nvlpubs.nist.gov/nistpubs/gcr/2018/NIST.GCR.18-917-43.pdf` | 2026-12-11 | 1 PDF | Read in part (Table 4-7, Sec. 4 lower-limit derivation) |
| Direct fetch | UCLA, UC Berkeley and UW EH&S pages | 2026-12-11 | 3 pages | UCLA verified; Berkeley and UW thresholds not in the HTML |

## Topic 4 (sub-helper B)

| engine | query_or_url | date | hits | kept |
|---|---|---|---|---|
| OpenAlex | aluminum profile joint stiffness | 2026-12-11 | 29016 | Golewski and Sadowski 2019 (10.24425/amm.2019.126257), full text read |
| OpenAlex | extruded aluminium profile bolted joint rotational stiffness | 2026-12-11 | 542 | Guler and Karagulle 2016 LAJSS (10.1590/1679-78252755); SciELO PDF 403, abstract via OpenAlex |
| OpenAlex | T-slot aluminum frame connection stiffness | 2026-12-11 | 3648 | Hummel et al. 2025 Vibration (10.3390/vibration8040061), related (sensor mounts) |
| OpenAlex | aluminium profile frame natural frequency joint stiffness finite element | 2026-12-11 | 2326 | nothing new (LAJSS 2016 again) |
| OpenAlex | machine frame aluminum profile damping modal | 2026-12-11 | 2460 | Guler 2013 PhD thesis (DEU AVESIS open PDF), full text read |
| Semantic Scholar | aluminum profile connector stiffness T-slot | 2026-12-11 | n/a (HTTP 429) | nothing (rate limited) |
| Semantic Scholar | aluminium extrusion profile frame joint modal damping | 2026-12-11 | n/a (HTTP 429) | nothing (rate limited) |
| Crossref | rotational stiffness aluminium profile connector corner bracket | 2026-12-11 | 585033 | nothing relevant in top 8 |
| OpenAlex | aluminium profile system connection bending stiffness experimental | 2026-12-11 | 7212 | nothing relevant |
| OpenAlex | strut profile frame connector stiffness | 2026-12-11 | 4218 | nothing relevant |
| OpenAlex | aluminum extrusion frame structure modal testing damping ratio bolted joints | 2026-12-11 | 110 | Cross 2026 Hertzforge Journal (10.5281/zenodo.24641280), full text read |
| OpenAlex | modular aluminum profile structure dynamic stiffness | 2026-12-11 | 6593 | Anglelock 2026 white paper (10.5281/zenodo.23105858), vendor, read |
| Zenodo API | Anglelock | 2026-12-11 | 5 | Anglelock 2022 beam-element FEA white paper (10.5281/zenodo.23423934), vendor, read |
| DuckDuckGo HTML | Bosch Rexroth strut profile 30x30 N8 moment of inertia catalog pdf | 2026-12-11 | n/a (bot challenge) | nothing; not pursued (no circumvention) |
| OpenAlex | 3D printer frame aluminum extrusion modal analysis natural frequency | 2026-12-11 | 169 | Kopets et al. 2022 Appl. Sci. (10.3390/app12094514), full text read; Appl. Sci. 2019 9:4154 checked, no damping or joint data |
| OpenAlex | T-slotted aluminum extrusion frame vibration measured damping | 2026-12-11 | 271 | HardwareX 2021 breadboard (10.1016/j.ohx.2021.e00182) PDF returned 403, not read |
| OpenAlex | slot nut connection aluminium profile stiffness test | 2026-12-11 | 341 | Golewski 2019 again |
| OpenAlex | aluminium profile angle bracket connection moment rotation test | 2026-12-11 | 1433 | nothing relevant |
| OpenAlex | industrial aluminum profile frame joint stiffness | 2026-12-11 | 6901 | nothing new |
| OpenAlex | aluminium profile frame connection semi-rigid finite element modal test | 2026-12-11 | 528 | nothing new |
| OpenAlex | corner connector aluminium profile bending stiffness | 2026-12-11 | 2846 | nothing relevant |
| OpenAlex | experimental modal analysis aluminium profile frame damping ratio | 2026-12-11 | 1673 | nothing relevant |
| OpenAlex | bolted frame structure modal damping ratio measured joints percent | 2026-12-11 | 826 | nothing used (generic bolted-joint theses) |
| OpenAlex | assembled aluminium structure joint damping identification frequency response | 2026-12-11 | 1599 | nothing relevant |
| OpenAlex | 80/20 aluminum frame vibration test | 2026-12-11 | 36014 | nothing new |
| OpenAlex | T-slot aluminum structure natural frequency measurement impact hammer | 2026-12-11 | 891 | Sensors 2023 23:7585 checked, not profile frames |
| OpenAlex DOI | 10.1115/DETC2013-13257 | 2026-12-11 | 1 | Deaner et al. 2013 abstract (closed access) |
| direct fetch | https://www.boschrexroth.com/en/us/p/strut-profile-3842990720/ (redirect from store.boschrexroth.com/en/us/p/3842990720) | 2026-12-11 | 1 | Bosch 30x30 section attributes |
| direct fetch | https://www.item24.com/en-il/profile-6-30x30-natural-41901 ; .../profile-6-30x30-light-natural-41906 ; .../profile-8-80x80-natural-2627 | 2026-12-11 | 3 | item section data |
| direct fetch | https://8020.net/30-3030.html | 2026-12-11 | 1 | 80/20 section data |
| direct fetch | https://www.mcmaster.com/5537T902/ | 2026-12-11 | 1 | page shell only, spec table script-rendered, no data |
| direct fetch | https://us.misumi-ec.com/vona2/detail/110302683830/?HissuCode=HFS6-3030 | 2026-12-11 | 1 | script-rendered, no data |
| direct fetch | https://store.boschrexroth.com/en/us/search?text=strut%20profile%2030x30 | 2026-12-11 | 0 | 404 |
| direct fetch | https://www.vibrationdata.com/tutorials_alt/damping.pdf | 2026-12-11 | 1 | Irvine 2010 damping table |

## Topics 5 and 6 (sub-helper C)

| Engine / site | Query or URL | Date | Hits | Kept |
|---|---|---|---|---|
| OpenAlex | `ISO/TS 15066 biomechanical limits transient contact force body region collaborative robot` | 2026-12-11 | 91 | KTH MSc thesis 2019; Frontiers 2022; MM Science Journal 2021 (rejected: older BG/BGIA values); Hartmann 2026 |
| OpenAlex | `UR10 collision force measurement collaborative robot` | 2026-12-11 | 265 | Symmetry 2024 (Ponikelský); ICRA 2021; IEEE Access 2021 |
| arXiv API | `all:"ISO/TS 15066"` | 2026-12-11 | 16 | 2311.13814 (Table 1 used), 2203.02706, 2203.09872, 2009.01036 |
| Bing RSS (general web) | `UR10e user manual pdf safety limits` | 2026-12-11 | 10 | UR online manual, which led to the UR10e User Manual PDF and the PolyScope software handbook |
| Direct fetch | Robotiq Hand-E product page; eCFR 29 CFR 1910.29; UpCodes Utah IBC 2021 Chapter 16; sefalabs.com (SEFA 8-M-2026, 8-PH-2026, SEFA 3) | 2026-12-11 | n/a | All kept |
| Bing RSS, DuckDuckGo, Mojeek, OpenAlex (general web and catalog) | SEFA and ANSI/BIFMA X5.5 load-test queries | 2026-12-11 | 0 useful | NIST IR 7941 checked, nothing used; BIFMA X5.5 values not found |
