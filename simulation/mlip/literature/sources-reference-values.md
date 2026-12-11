# Sources log: reference values for the MLIP benchmark (simulation run 11)

All searches and reads were made on 2026-12-11 (UTC). The work was split into four parts: the parent agent did
quantity 1 and every read through BYU's network, and three forks did quantities 2, 3 and 8 (fork A), 4 and 5
(fork B) and 6 and 7 (fork C) with plain fetches only. The rows below are concatenated from the four logs.

- **Google Scholar** showed a reCAPTCHA at 04:56 UTC this run and was not used.
- **Edison:** the API key was refused this run, so Edison was not used for this table.
- **Rate limits:** OpenAlex's free daily quota for this network ran out at about 05:11 UTC. Semantic Scholar
  returned 429 from about the same time (the forks share one address), so the later searches used Crossref,
  arXiv and web search.
- **BYU network:** reads went through a headed browser on the BYU network (SOCKS tunnel). APS article pages
  showed "Access provided by Brigham Young University", and the PDF linked from each page was then downloaded
  over the same tunnel. pubs.acs.org (05:27 UTC, Ding et al. Nano Lett. 2008) and ScienceDirect (05:27 UTC,
  Jiang, Uberuaga and Srinivasan, Acta Mater. 2008) each showed a Cloudflare "verify you are human" captcha.
  pubs.aip.org (05:32 UTC, Harutyunyan et al. APL 2005) and pubs.rsc.org (05:34 UTC, Yang et al. PCCP 2017)
  showed Cloudflare security checks as well. All four were left unsolved, and no other ACS, Elsevier, AIP or
  RSC page was tried.

Access codes:

| Code | Meaning |
|---|---|
| `oa` | Open-access full text fetched directly |
| `byu-network` | Full text read through BYU's network |
| `abstract-only` | Only the abstract or metadata was read |

## Parent (quantity 1, and BYU-network reads for all quantities)

### Queries and page loads

| Engine | Query | Date (UTC) | Hits | Notes |
|---|---|---|---|---|
| APS (journals.aps.org, BYU browser) | abstract page 10.1103/PhysRevB.67.214103 | 2026-12-11 | 1 | Access provided by BYU; PDF link used |
| APS PDF via BYU network | PRB 67, 214103; PRB 69, 144112; PRB 71, 045402; PRB 70, 064102; PRMaterials 5, 063401 | 2026-12-11 | 5 PDFs | one request every few seconds |
| APS PDF via BYU network | Phys. Rev. 79, 601 (Wert 1950) | 2026-12-11 | 1 PDF | |
| APS PDF via BYU network | PRB 66, 081403; PRB 75, 115419 | 2026-12-11 | 2 PDFs | from the fork B and C browser queues |
| APS PDF via BYU network | PRB 60, 3839 (Herper 1999); PRB 70, 075416 (Ding 2004) | 2026-12-11 | 2 PDFs | fcc-bcc energy; Fe cluster melting |
| APS PDF via BYU network | PRB 81, 054116 (Simonovic 2010) | 2026-12-11 | 1 PDF | C migration barrier spread |
| APS PDF via BYU network | PRB 90, 014439 (Ponomareva 2014) | 2026-12-11 | 1 PDF | C in paramagnetic fcc Fe |
| ACS (pubs.acs.org, BYU browser and curl) | 10.1021/nl072431m (Ding et al. Nano Lett. 2008) | 2026-12-11 | 0 | Cloudflare captcha; stopped, not solved |
| ScienceDirect (BYU browser) | pii S1359645408002012 (Jiang, Uberuaga, Srinivasan 2008) | 2026-12-11 | 0 | captcha; stopped, not solved |
| AIP (BYU browser, via doi.org) | 10.1063/1.2005395 (Harutyunyan et al. APL 2005) | 2026-12-11 | 0 | Cloudflare security check; stopped, not solved |
| RSC (BYU browser) | 10.1039/c7cp06598a (Yang et al. PCCP 2017, C on Fe3C surfaces) | 2026-12-11 | 0 | Cloudflare security check at 05:34 UTC; stopped, not solved |
| APS PDF via BYU network | Herper 1999 text re-read for bcc NM and AFM energies | 2026-12-11 | 1 | REF-H6a |
| Crossref | carbon interstitial paramagnetic austenite first principles solution energy | 2026-12-11 | 5,861,300 (relevance-ranked; top 8 read) | only Jiang and Carter 2003 relevant |
| Crossref | acetylene adsorption dehydrogenation Fe(110) density functional | 2026-12-11 | 2,541,860 (top 6 read) | only a 1987 Auger study (experiment, no energies in metadata) |
| Crossref | ethylene decomposition Fe(110) density functional theory barrier | 2026-12-11 | 4,647,602 (top 6 read) | nothing relevant |

### Full texts read

| Source | DOI | How | What was read |
|---|---|---|---|
| Jiang and Carter, PRB 67, 214103 (2003) | 10.1103/PhysRevB.67.214103 | byu-network | abstract; methods (Eq. 1, graphite reference); Tables I-III and V; Secs. III.A-F |
| Domain, Becquart, Foct, PRB 69, 144112 (2004) | 10.1103/PhysRevB.69.144112 | byu-network | methods (Eq. 2.1); Tables I-IV; Sec. III.A-B |
| Wert, Phys. Rev. 79, 601 (1950) | 10.1103/PhysRev.79.601 | byu-network | abstract (D0, Delta H, temperature range) |
| Jiang and Carter, PRB 71, 045402 (2005) | 10.1103/PhysRevB.71.045402 | byu-network | abstract; methods; Tables I, II, IV; Secs. III.A-C |
| Jiang and Carter, PRB 70, 064102 (2004) | 10.1103/PhysRevB.70.064102 | byu-network | abstract; methods (Eq. 1); Tables I-III; Secs. III.B-D |
| Buggenhoudt, Schuler, Fu, Bechade, PRMaterials 5, 063401 (2021) | 10.1103/PhysRevMaterials.5.063401 | byu-network | methods; Tables I, II, IV, V; Secs. III.A-B |
| Lee, Han, Yu, Ihm, PRB 66, 081403(R) (2002) | 10.1103/PhysRevB.66.081403 | byu-network | methods; decomposition barriers (p. 081403-2); Fig. 2 caption |
| Larsson et al., PRB 75, 115419 (2007) | 10.1103/PhysRevB.75.115419 | byu-network | methods; Tables I-III |
| Herper, Hoffmann, Entel, PRB 60, 3839 (1999) | 10.1103/PhysRevB.60.3839 | byu-network | Table I; energetics text (p. 3842-3843) |
| Ding, Rosen, Bolton, PRB 70, 075416 (2004) | 10.1103/PhysRevB.70.075416 | byu-network | introduction (bulk and eutectic temperatures, Table I); Sec. III melting points |
| Simonovic, Ande, Duff, Syahputra, Sluiter, PRB 81, 054116 (2010) | 10.1103/PhysRevB.81.054116 | byu-network | methods; Sec. III comparison of barriers |
| Ponomareva, Gornostyrev, Abrikosov, PRB 90, 014439 (2014) | 10.1103/PhysRevB.90.014439 | byu-network | abstract; methods; Table I; Sec. III text and the FM comparison |
| Govender et al., Molecules 18, 3806 (2013) | 10.3390/molecules18043806 | oa (MDPI PDF) | Table 2a image (pre-/post-steps, forward and reverse barriers of CCH + H and CH + CH to HCCH), to check barrier direction |

## Fork A (quantities 2, 3 and 8)

### Queries (fork A: cementite, Fe surfaces, bulk Fe)

| Engine | Query | Date (UTC) | Hits | Notes |
|---|---|---|---|---|
| OpenAlex | Point defect thermodynamics and diffusion in Fe3C first-principles | 2026-12-11 | 176 | top hit Jiang, Uberuaga, Srinivasan, Acta Mater. 56 (2008), not OA |
| OpenAlex | Structural, elastic, and electronic properties of Fe3C from first principles | 2026-12-11 | 298 | top hit has arXiv:0711.1528 |
| OpenAlex | iron carbides stability crystal structures modified embedded atom method density functional theory comparison | 2026-12-11 | 4535 | Fang et al. PRB 85, 054116 (2012), OA repository copy |
| OpenAlex | cementite formation enthalpy first-principles graphite ferromagnetic | 2026-12-11 | 68 | Fang et al. PRL 105, 055503 (2010), OA repository copy |
| Semantic Scholar API | Point defect thermodynamics and diffusion in Fe3C first-principles study | 2026-12-11 | n/a | HTTP 429 four times; gave up |
| WebFetch | doi.org/10.1016/j.actamat.2008.03.012 (abstract) | 2026-12-11 | n/a | Elsevier redirect page only; abstract not readable |
| OpenAlex | Carbon atom adsorption on and diffusion into Fe(110) and Fe(100) from first principles | 2026-12-11 | 25519 | Jiang and Carter PRB 71, 045402 (2005), not OA; abstract read |
| OpenAlex | surface energies of iron Fe(110) Fe(100) Fe(111) density functional theory Blonski Kiejna | 2026-12-11 | 69 | Xu et al. Surf. Sci. 2017 (OSTI accepted manuscript); Schoenecker et al. Sci. Rep. 5, 14860 (2015) OA |
| WebSearch | Jiang Carter "Carbon atom adsorption on and diffusion into Fe(110) and Fe(100)" pdf | 2026-12-11 | 10 | no OA copy; found Riikonen et al. arXiv:1006.3187 (cites Jiang and Carter values) |
| OpenAlex | Sub-monolayers of carbon on alpha-iron facets: an ab initio study | 2026-12-11 | 140 | not matched; journal ref from arXiv API: PRB 82, 125459 |
| arXiv API | id_list=1006.3187 | 2026-12-11 | 1 | DOI 10.1103/PhysRevB.82.125459 |
| OpenAlex | Calculation of surface properties of bcc iron Blonski Kiejna | 2026-12-11 | 96 | Blonski-Kiejna paper not in top hits; found Dragoni et al. PRMaterials 2018 (arXiv:1706.10229) |
| OpenAlex | Surface energies of elemental crystals Tran Xu Radhakrishnan Ong | 2026-12-11 | 448 | Tran et al. Sci. Data 2016 not in top 2 hits |
| OSTI API | "Point defect thermodynamics and diffusion in Fe3C" | 2026-12-11 | 2 | no copy of Jiang et al. 2008 |
| WebSearch | "Point defect thermodynamics and diffusion in Fe3C" Jiang Uberuaga Srinivasan carbon vacancy migration energy eV | 2026-12-11 | 10 | catalog abstract only (Acta Mater. 56, 3236-3244); no numbers |
| WebSearch | cementite Fe3C standard enthalpy of formation kJ/mol experimental calorimetry graphite alpha-Fe 298 K | 2026-12-11 | 10 | Hallstedt et al. CALPHAD 2010; Wikipedia infobox 25.1 kJ/mol |
| WebFetch | icams.de publication page detail=734 (Hallstedt et al. 2010 abstract) | 2026-12-11 | 1 | abstract numbers read |
| OpenAlex | carbon atom adsorption cementite Fe3C surface density functional theory | 2026-12-11 | 170 | no paper with atomic C adsorption energies on cementite in top 8; CO-dissociation-on-Fe3C paper (Catal. Today 2019) HTML not retrievable from the runner |
| OQMD API | formationenergy?composition=Fe3C | 2026-12-11 | n/a | 502 server error twice (second call hung for 5 min); not used |
| WebSearch | Delta test WIEN2k.txt reference equation of state elements V0 B0 B1 Fe github delta codes DFT | 2026-12-11 | 10 | pointed to ASE's deltacodesdft data |
| GitLab raw (ASE) | ase/collections/dcdft.json | 2026-12-11 | 1 | Fe entry read (WIEN2k PBE and experimental EOS) |
| OpenAlex | fcc iron antiferromagnetic double-layer structure energy relative to bcc ferromagnetic first-principles PBE | 2026-12-11 | n/a | HTTP 429 |
| WebSearch | PBE energy difference fcc antiferromagnetic double layer AFMD bcc ferromagnetic iron meV/atom first principles arXiv | 2026-12-11 | 10 | Fu and Singh arXiv:1808.09261 (PRL 121, 207201) |
| arXiv API | id_list=1808.09261 | 2026-12-11 | 1 | journal ref PRL 121, 207201 (2018) |
| WebSearch | atomic carbon adsorption energy cementite Fe3C (001) (010) surface DFT carbon nanotube growth catalyst graphene nucleation | 2026-12-11 | 10 | Yang et al. PCCP 19, 32341 (2017) (closed; SI blocked); Liyanage et al. arXiv:1202.3068 |
| Crossref + OpenAlex | DOI 10.1039/c7cp06598a | 2026-12-11 | 1 | closed access; no abstract numbers |
| WebFetch | repository.cam.ac.uk handle 1810/266013 | 2026-12-11 | n/a | HTTP 503 |
| arXiv API | all:cementite AND all:vacancy | 2026-12-11 | 0 | none |
| WebSearch | carbon vacancy formation energy cementite Fe3C first-principles eV migration barrier carbon diffusion in cementite DFT | 2026-12-11 | 10 | no numbers in snippets; MPIE page (TLS certificate error) and Penn State Pure page (HTTP 403) not readable |
| arXiv (direct) | 2210.14718, 2501.14382, 2307.11167 (checked for PBE fcc-AFM vs bcc-FM energies) | 2026-12-11 | 3 | no usable 0 K fcc-bcc number |
| arXiv (direct) | 2602.14603 (DFT and uMLIP study of alpha-Fe/Fe3C interfaces, npj Comput. Mater. 2026) | 2026-12-11 | 1 | PAW-PBE settings read; Fe3C lattice parameters only in the SI (not fetched); GRACE-2L-OAM/OMAT best vs DFT |
| Crystalium site | crystalium.materialsvirtuallab.org (data file probe) | 2026-12-11 | 0 | no static data file |
| WebSearch | "cementite" "carbon vacancy" "formation energy" "Jiang et al." eV DFT Fe3C diffusion activation energy experiment | 2026-12-11 | 10 | no numbers; Cambridge and Penn State pages only |
| WebFetch | phase-trans.msm.cam.ac.uk/2009/cementite2.html | 2026-12-11 | 1 | only alloyed-cementite relative energies (not used) |
| OpenAlex | Ab initio full-potential study of the structural and magnetic phase stability of iron | 2026-12-11 | n/a | HTTP 429 |
| Crossref | DOI 10.1016/j.susc.2017.09.002 | 2026-12-11 | 1 | Surf. Sci. 667, 54-65 (2018) |
| arXiv API | ti:Fe3C (title search) | 2026-12-11 | 4 | only Jiang et al. 2008 relevant |
| arXiv API | ti:cementite (title search) | 2026-12-11 | 9 | Canca et al. arXiv:2506.05852 (2025) relevant |
| arXiv API | ti:"carbon diffusion in cementite" | 2026-12-11 | 0 | none |
| Crossref | Predicting carbon diffusion in cementite from first principles Buggenhoudt | 2026-12-11 | 3 | PRMaterials 5, 063401 (2021) |
| OpenAlex | DOI 10.1103/PhysRevMaterials.5.063401 | 2026-12-11 | 1 | bronze OA at APS (PDF blocked from the runner: HTML challenge); HAL cea-03350631 showed a "not a bot" check (stopped); abstract has no numbers |

### Full texts read (fork A)

| Source | DOI | How | What was read |
|---|---|---|---|
| Jiang, Srinivasan, Caro, Maloy, J. Appl. Phys. 103, 043502 (2008) | 10.1063/1.2884529 | oa (arXiv:0711.1528) | Methods; Table I (Fe3C lattice parameters); EOS bulk modulus; magnetic moments |
| Fang, van Huis, Zandbergen, PRL 105, 055503 (2010) | 10.1103/PhysRevLett.105.055503 | oa (University of Antwerp repository) | p. 1 text, Fig. 1 formation enthalpies, ref. [15] methods |
| Fang, van Huis, Sluiter, Zandbergen, PRB 85, 054116 (2012) | 10.1103/PhysRevB.85.054116 | oa (University of Antwerp repository) | Tables I and II (Fe phases, carbide lattice parameters), Sec. III B formation energies |
| Fang, van Huis, Zandbergen, PRB 80, 224108 (2009) | 10.1103/PhysRevB.80.224108 | oa (TU Delft repository) | Table I (theta-Fe3C Delta H_f = 20.6 meV/atom, same group) |
| Xu, Kirvassilis, Bai, Mavrikakis, Surf. Sci. (2018, online 2017) | 10.1016/j.susc.2017.09.002 | oa (OSTI 1398766 accepted manuscript) | Methods; Table 1 (atomic binding energies incl. C and H on Fe(110)); Table 4 diffusion barriers; Sec. 3.1.2 |
| Riikonen, Krasheninnikov, Nieminen, PRB 82, 125459 (2010) | 10.1103/PhysRevB.82.125459 | oa (arXiv:1006.3187) | Methods; Table III (C and C2 on Fe(110), (100), (111)); Sec. III B bulk Fe |
| Schoenecker, Li, Johansson, Kwon, Vitos, Sci. Rep. 5, 14860 (2015) | 10.1038/srep14860 | oa (Nature) | Results (0 K surface energies), Methods |
| Dragoni, Daff, Csanyi, Marzari, PRMaterials 2, 013808 (2018) | 10.1103/PhysRevMaterials.2.013808 | oa (arXiv:1706.10229) | Sec. II DFT settings; Table III (a0, B0, Cij); Table IV (vacancy, surface energies) |
| Fu and Singh, PRL 121, 207201 (2018) | 10.1103/PhysRevLett.121.207201 | oa (arXiv:1808.09261) | Table I (a, moments, magnetic energy, fcc-bcc energy for LDA/PBE/SCAN) |
| Liyanage et al., PRB 89, 094102 (2014) | 10.1103/PhysRevB.89.094102 | oa (arXiv:1202.3068) | Table IV (cementite DFT/expt reference data incl. Chiou-Carter surface energies, Meschel calorimetry); DFT methods |
| ASE dcdft collection (Delta project WIEN2k PBE reference data) | 10.1126/science.aad3000 | oa (ASE source file on GitLab) | Fe entry: WIEN2k V0, B0, B'; experimental V0, B0, B' |
| Hallstedt et al., CALPHAD 34, 129 (2010) | 10.1016/j.calphad.2010.01.004 | abstract-only (ICAMS publication page) | abstract numbers (CALPHAD 0 K and 298 K, calorimetry, DFT) |
| Jiang and Carter, PRB 71, 045402 (2005) | 10.1103/PhysRevB.71.045402 | abstract-only (OpenAlex) | abstract (sites; subsurface diffusion barriers 1.18 and 1.47 eV) |
| Tran et al. Sci. Data 3, 160080 (2016) | 10.1038/sdata.2016.80 | oa (Nature PDF) | Methods; Table 5 (Fe (110), (100), (211), (111)) |
| arXiv | 2602.14603 | oa (arXiv) | Methods (DFT settings), benchmarking summary |
| Canca, Fu, Ortiz et al., arXiv:2506.05852 (2025) | (preprint) | oa (arXiv) | DFT methods; Table 1 (Fe and Fe3C lattice, Fe3C formation energy DFT/expt); Table 2 (surface energies); reference list |

## Fork B (quantities 4 and 5)

### Queries

| Engine | Query | Date (UTC) | Hits | Notes |
|---|---|---|---|---|
| OpenAlex | hydrogen diffusion into and through bcc Fe first principles | 2026-12-11 | 5285 | found Jiang and Carter PRB 70, 064102 (closed access) |
| OpenAlex | adsorption and diffusion energetics of hydrogen atoms on Fe(110) from first principles | 2026-12-11 | 9907 | |
| OpenAlex | hydrogen solution energy tetrahedral site bcc iron first-principles zero-point energy | 2026-12-11 | 733 | |
| arXiv API | all:hydrogen AND all:bcc AND all:iron AND all:tetrahedral | 2026-12-11 | 15 shown | |
| arXiv API | ti:interstitial AND ti:hydrogen AND ti:iron | 2026-12-11 | 0 (empty response over http) | |
| arXiv API | au:Paxton AND ti:hydrogen (https retry; first http attempt empty) | 2026-12-11 | 7 shown | found arXiv:1008.1499 (Paxton and Elsasser), 1803.00600; APS PDF link for PRB 82, 235125 returned a browser check page and was not pursued |
| OpenAlex | Kiuchi McLellan solubility and diffusivity of hydrogen in iron activation energy | 2026-12-11 | 84 | |
| OpenAlex | ethylene adsorption dehydrogenation Fe(110) density functional theory | 2026-12-11 | 3108 | |
| OpenAlex | acetylene adsorption dissociation Fe(100) density functional theory | 2026-12-11 | 3049 | |
| OpenAlex | Role of quantum-size effects in the dehydrogenation of CH4 on 3d TMn clusters | 2026-12-11 | 8 | |
| OpenAlex | methane dissociation Fe(110) DFT activation barrier | 2026-12-11 | 5853 | |
| OpenAlex | CH4 dissociative adsorption Fe(100) first-principles barrier | 2026-12-11 | 2269 | |
| OpenAlex | acetylene Fe(110) density functional adsorption dehydrogenation | 2026-12-11 | 1507 | |
| Semantic Scholar | ethylene acetylene dehydrogenation Fe(110) DFT | 2026-12-11 | n/a | HTTP 429 Too Many Requests; not retried |
| WebSearch | DFT ethylene dehydrogenation Fe(110) barrier vinyl acetylene iron surface carbon nanotube | 2026-12-11 | 10 | no Fe(110) barrier found |
| WebSearch | methane dissociation barrier Fe(110) Fe(100) DFT CH4 -> CH3 + H activation energy iron surface | 2026-12-11 | 10 | led to RSC Adv. d2ra03585e and SI files |
| OpenAlex | methane dehydrogenation iron surface density functional theory Fe(100) Fe(110) Fe(111) | 2026-12-11 | 2238 | |
| OpenAlex | Lo Ziegler methanation iron surface density functional kinetic | 2026-12-11 | 178 | |
| OpenAlex (title.search) | acetylene Fe(110) | 2026-12-11 | 9 | |
| OpenAlex (title.search) | ethylene Fe(110) | 2026-12-11 | 8 | |
| OpenAlex (title.search) | C2H2 Fe(110) | 2026-12-11 | 0 | |
| OpenAlex (title.search) | C2H4 Fe(110) | 2026-12-11 | 0 | |
| OpenAlex (title.search) | acetylene Fe(100) | 2026-12-11 | 7 | |
| OpenAlex (title.search) | ethylene Fe(100) | 2026-12-11 | 15 | |
| OpenAlex (title.search) | ethylene iron cluster | 2026-12-11 | 10 | |
| OpenAlex (title.search) | acetylene iron cluster | 2026-12-11 | 14 | |
| OpenAlex | acetylene decomposition Fe(001) first-principles | 2026-12-11 | 959 | |
| WebSearch | Lo Ziegler Fe(100) C2 hydrocarbon species DFT acetylene ethylene dissociation barrier JPCC 2007 | 2026-12-11 | 10 | citation only; JPCC paper paywalled |
| WebSearch | Fe(110) methane C-H activation barrier eV DFT CH3 + H iron methanation Fischer-Tropsch | 2026-12-11 | 10 | nothing on metallic Fe(110) |
| OpenAlex | acetylene ethylene dissociation iron nanoparticle Fe13 Fe55 density functional carbon nanotube nucleation barrier | 2026-12-11 | 0 | |
| OpenAlex | hydrocarbon decomposition iron cluster density functional carbon nanotube growth | 2026-12-11 | 5458 | |
| OpenAlex | methane dissociation Fe13 cluster DFT barrier | 2026-12-11 | 13 | |
| WebFetch | arxiv.org/html/2505.20071v1 (CH4 barrier check) | 2026-12-11 | 1 | no CH4; H on Fe surfaces |
| WebSearch | Kiuchi McLellan hydrogen diffusivity alpha iron 7.23 5.69 kJ/mol | 2026-12-11 | 10 | led to arXiv:2112.00589 |
| WebSearch | Fe(110) acetylene OR ethylene adsorption energy DFT PBE di-sigma pi dehydrogenation barrier vinylidene ethylidyne | 2026-12-11 | 10 | no Fe(110) C2 DFT found; checked OSTI 1617889 and Hokkaido eprint |
| OpenAlex | (title searches: methane Fe(110), methane Fe(100), CH4 Fe(110), CH4 Fe(100), methane Fe(111), methane decomposition iron DFT) | 2026-12-11 | n/a | OpenAlex free daily budget for the runner's network used up at about 05:11 UTC; no key created; switched to Crossref, arXiv and web search |
| Figshare (MMU e-space) | Chohan, Jimenez-Melero, Koehler 2016 accepted manuscript | 2026-12-11 | 1 | file download returned a storage error; not read |
| arXiv API | abs:acetylene AND abs:iron AND abs:density | 2026-12-11 | 1 | |
| arXiv API | abs:ethylene AND abs:iron AND abs:dehydrogenation | 2026-12-11 | 0 | |
| arXiv API | abs:methane AND abs:Fe(110) | 2026-12-11 | 26 | |
| arXiv API | abs:hydrocarbon AND abs:iron AND abs:nanotube AND abs:barrier | 2026-12-11 | 0 | |
| arXiv API | au:Hayward AND au:Fu AND abs:hydrogen | 2026-12-11 | 1 | found arXiv:1604.02829 (Kuopanportti et al.) |
| Crossref | Interatomic Fe-H potential for irradiation and embrittlement simulations | 2026-12-11 | top 2 checked | DOI check |
| Crossref | Hirth Effects of hydrogen on the properties of iron and steel | 2026-12-11 | top 2 checked | DOI check |
| Crossref | Kurz Hudson adsorption of H2 and D2 on Fe(110) | 2026-12-11 | top 2 checked | DOI check |
| Crossref | Kiuchi McLellan solubility and diffusivity of hydrogen in well-annealed and deformed iron | 2026-12-11 | top 2 checked | DOI check |
| Crossref | Counts Wolverton Gibala First-principles energetics of hydrogen traps in alpha-Fe point defects | 2026-12-11 | top 2 checked | DOI check |
| Crossref | Zafra Harris Sun Martinez-Paneda Comparison of hydrogen diffusivities measured by electrochemical permeation and temperature-programmed desorption | 2026-12-11 | top 2 checked | DOI check |
| WebFetch | collaborate.princeton.edu page for Jiang and Carter Surf. Sci. 2003 | 2026-12-11 | 1 | HTTP 403; not read |
| Crossref | ethylene acetylene adsorption Fe(110) first-principles density functional (from 2003) | 2026-12-11 | 3052070 (relevance-ranked; top 15 checked) | no C2Hx on Fe(110) DFT paper in top 15 |
| WebSearch | Universal transition state scaling relations for (de)hydrogenation over transition metals CH4 Fe(110) | 2026-12-11 | 10 | tried RSC PDF |
| WebSearch | catalytic methane decomposition iron catalyst DFT Fe(110) CH4 dissociation energy barrier eV | 2026-12-11 | 10 | no Fe value (only Ni, Pd) |
| WebSearch (extended) | periodic DFT ethylene or acetylene adsorption and dehydrogenation on bcc Fe(110) surface activation barrier eV | 2026-12-11 | 10 | no Fe(110) C2 barrier found |
| WebSearch | C2H2 Fe(110) DFT adsorption dissociation acetylene iron surface first-principles | 2026-12-11 | 10 | no Fe(110) C2H2 DFT; checked c5cp00044k title |
| Crossref | Jiang Carter Surface Science 583 60 2005 Fe (citation check for parent) | 2026-12-11 | top 4 checked | |
| Crossref | Lo Ziegler C2 hydrocarbon species Fe(100) (DOI check) | 2026-12-11 | top 3 checked | |
| WebSearch | Andriani Felicio-Sousa Morais Da Silva dehydrogenation of CH4 on 3d TMn clusters Fe13 activation energy barrier | 2026-12-11 | 10 | found SI PDF and article HTML |

### Full texts read

| Source | DOI | How | What was read |
|---|---|---|---|
| Fe(110) atomic and molecular adsorption (Xu, Kirvassilis, Bai, Mavrikakis 2018) | 10.1016/j.susc.2017.09.002 | oa (OSTI accepted manuscript) | methods, Table 1, Secs. 3.1.1 and 3.3 |
| Hydrogen in alpha-iron: stress and diffusion (Sanchez et al. 2008) | 10.1103/PhysRevB.78.014113 | oa (arXiv:1106.0383) | barrier text; not used for targets (small cells) |
| Diffusion of H within idealized grains of bcc Fe (Du, Rogal, Drautz 2012) | 10.1103/PhysRevB.86.174110 | oa (arXiv:1206.2314) | Table I: T-T barrier 0.088 eV |
| Electronic structure and total energy of interstitial H in iron: TB models (Paxton, Elsasser 2010) | 10.1103/PhysRevB.82.235125 | oa (arXiv:1008.1499v4) | Table VII dissolution energies |
| Hydrogen trapping in bcc iron (Kholtobina et al. 2020) | 10.3390/ma13102288 | oa (MDPI) | methods, Tables 1 and 3, intro list of migration barriers |
| Hydrogen diffusion and trapping in alpha-iron: quantum and anharmonic fluctuations (Cheng, Paxton, Ceriotti 2018) | 10.1103/PhysRevLett.120.225901 | oa (arXiv:1803.00600) | skimmed for barrier numbers; none tabulated |
| Acetylene and ethylene adsorption on Fe clusters (Orban and Holtzl 2024) | 10.1021/acs.inorgchem.4c01830 | oa (PMC11270998 HTML) | methods, Sec. 3 binding energies |
| First-principles C2Hx (x=0-6) on Fe(100) (Govender et al. 2013) | 10.3390/molecules18043806 | oa (MDPI PDF; Tables 1-2 are images, read from rendered pages) | Sec. 3 methods, Tables 1, 2a, 2b |
| Crystallographic control of H ingress in bcc iron (Meier, Bhatti, Kestens, Cottenier 2025, preprint) | arXiv:2505.20071 | oa (arXiv) | method, Eq. 1, Table 2, Sec. 3 |
| Comparison of H diffusivities by permeation and TPD in cold-rolled pure iron (Zafra et al. 2021) | 10.1016/j.jngse.2021.104365 | oa (arXiv:2112.00589) | Table 3 and discussion quoting Kiuchi and McLellan |
| Interatomic Fe-H potential for irradiation and embrittlement simulations (Kuopanportti et al. 2016) | 10.1016/j.commatsci.2015.09.021 (Comput. Mater. Sci. 111, 525) | oa (arXiv:1604.02829v1) | Table 3, Sec. 3 diffusion text, Appendix A |
| Quantum and isotope effects on H diffusion, trapping and escape in iron (Katzarov, Paxton et al. 2015) | 10.1016/j.actamat.2015.09.054 | oa (KCL repository PDF) | skimmed; activation energies only in figures, not used |
| Not read (blocked or failed) | 10.1103/PhysRevB.82.235125 (APS PDF) | not read | APS browser-check page; used arXiv:1008.1499 instead |
| Not read (blocked or failed) | Deep Blue hdl 2027.42/61730 (ES&T 2009 chloroethenes on Fe) | not read | Cloudflare check page |
| Not read (blocked or failed) | TU/e repository (Govender PhD thesis 2010, 10.6100/ir690537) | not read | Cloudflare check page |
| Not read (blocked or failed) | 10.2320/matertrans1960.25.1 (J-STAGE PDF) | not read | PDF damaged (no pages extracted) |
| Not read (blocked or failed) | 10.1007/s10562-014-1417-z (Springer PDF) and 10.1021/acs.jpcc.4c06619 (ACS PDF) | not read | HTML returned instead of PDF |
| Not read (blocked or failed) | Aalto thesis 'Reactivity of iron nanostructures from DFT' (2015) | not read | download failed |
| Not read (blocked or failed) | Chohan, Jimenez-Melero, Koehler, Appl. Surf. Sci. 2016 (MMU Figshare) | not read | Figshare storage error |
| Not read (blocked or failed) | 10.1039/C1CP20547A (Wang et al. PCCP 2011, TS scaling) | not read | not open access |
| Not read (blocked or failed) | 10.1039/D1CY01785C (Andriani et al. 2022, article HTML and SI) | not read | HTTP 403 / HTML instead of PDF; listed for BYU-network reading |

## Fork C (quantities 6 and 7)

### Queries (fork C: quantities 6 and 7)

| Engine | Query | Date (UTC) | Hits | Notes |
|---|---|---|---|---|
| OpenAlex | Size dependence of the coalescence and melting of iron clusters molecular-dynamics | 2026-12-11 | 1996 | top hit Ding, Rosen, Bolton PRB 70, 075416 (2004); not OA |
| arXiv API | ti:"curvature effects" AND ti:nanotubes AND au:Gulseren | 2026-12-11 | 1 | cond-mat/0203229v1 |
| OpenAlex | C2F, BN, and C nanoshell elasticity from ab initio computations | 2026-12-11 | 97 | Kudin et al. PRB 64, 235406 (2001), not OA |
| arXiv API | all:"nanoshell elasticity" | 2026-12-11 | 0 | no preprint of Kudin et al. |
| OpenAlex | Dynamics of growing carbon nanotube interfaces probed by machine learning-enabled molecular simulations | 2026-12-11 | 3483 | Hedman et al. Nat. Commun. 2024, OA |
| OpenAlex | Analytical modelling of single-walled carbon nanotube energies: the impact of curvature, length and temperature | 2026-12-11 | 6328 | Hedman and Larsson 2020, OA but Springer cookie redirect blocked the runner |
| OpenAlex (DOI lookup) | 10.1103/PhysRevB.70.075416 (abstract) | 2026-12-11 | 1 | Ding, Rosen, Bolton PRB 2004: abstract has no melting numbers |
| OpenAlex | Iron-carbide cluster thermal dynamics for catalyzed carbon nanotube growth | 2026-12-11 | 1487 | JVST A 22, 1471 (2004), not OA |
| OpenAlex | Molecular dynamics study of the catalyst particle size dependence on carbon nanotube growth | 2026-12-11 | 11970 | JCP 121, 2775, arXiv cond-mat/0607800 |
| OpenAlex | Liquid as a required catalyst phase for carbon single-walled nanotube growth | 2026-12-11 | 30210 | Harutyunyan et al. APL 87, 051919 (2005), not OA; abstract has no numbers |
| OpenAlex | importance of strong carbon-metal adhesion for catalytic nucleation of single-walled carbon nanotubes | 2026-12-11 | 3166 | Ding et al. Nano Lett. 8, 463 (2008), not OA; abstract has no numbers |
| arXiv API | au:Bolton AND au:Ding | 2026-12-11 | 63 | cond-mat/0607797, 0607798, 0607799, 0607800 |
| OpenAlex | Structure and formation energy of carbon nanotube caps | 2026-12-11 | 48254 | Reich, Li, Robertson PRB 72, 165423 (2005), arXiv cond-mat/0509164 |
| arXiv API | au:Reich AND au:Robertson AND (ti:caps OR ti:chirality) | 2026-12-11 | 2 | cond-mat/0509164; 1305.0145 (caps on Ni, Fe, NiFe) |
| OpenAlex | Control the chirality of carbon nanotubes by epitaxial growth Reich Li Robertson | 2026-12-11 | 146 | found pssb 243, 3494 (2006) (Ni caps), not OA; CPL 2006 not in top hits |
| OpenAlex | Calculating carbon nanotube-catalyst adhesion strengths | 2026-12-11 | 3001 | Larsson et al. PRB 75, 115419 (2007), not OA |
| OpenAlex | Establishing the most favorable metal-carbon bond strength for carbon nanotube catalysts | 2026-12-11 | 14265 | Silvearv et al. JMC C 2015, OA at RSC but 403 to runner (curl and WebFetch) |
| arXiv API | ti:"interlayer binding in graphite" | 2026-12-11 | 0 | |
| arXiv API | ti:"random phase approximation" AND ti:graphite | 2026-12-11 | 0 | |
| arXiv API | ti:"van der Waals" AND ti:layered AND au:Bjorkman | 2026-12-11 | 2 | 1406.2436, 1204.3753 |
| OpenAlex (DOI lookup) | 10.1103/PhysRevB.69.155406; 10.1103/PhysRevLett.103.196401; 10.1103/PhysRevB.85.205418; 10.1063/1.4893329 (abstracts, OA locations) | 2026-12-11 | 4 | Zacharia arXiv cond-mat/0308451; Spanu arXiv:0910.4983; Liu arXiv:1104.1469; Bjorkman 2014 DOI confirmed |
| OpenAlex | standard enthalpy of formation of buckminsterfullerene | 2026-12-11 | 576 | Steele 1992 (no abstract), Diogo 1993, Beckhaus 1992 |
| OpenAlex | enthalpy of formation fullerene C60 combustion calorimetry | 2026-12-11 | 90 | Calvet micro-combustion 2005 (no abstract) |
| arXiv API | ti:"machine learning potential for carbon" | 2026-12-11 | 1 | GAP-20 arXiv:2006.13655 (fullerene/nanotube energies only in figures and SI) |
| OpenAlex | size-dependent melting temperature of iron nanoparticles experiment | 2026-12-11 | 25095 | Liu et al. Sci. Rep. 2020 (ReaxFF FNP melting) OA |
| OpenAlex (DOI lookup) | 10.1007/BF02665767 (Okamoto 1992) | 2026-12-11 | 1 | no abstract, no OA |
| OpenAlex | C-Fe carbon-iron system phase diagram Okamoto | 2026-12-11 | 4580 | Wirth et al. Chem. Mater. 2012 OA at Cambridge repository but 503 (curl and WebFetch) |
| NIST SRD (direct) | JPCRD Desai 1986 iron PDF | 2026-12-11 | 0 | 503 Service Unavailable |
| WebSearch | Fe-C phase diagram eutectic 1147 C 4.3 wt% C cementite 1153 C graphite eutectic Okamoto 1992 thermodynamic assessment pdf | 2026-12-11 | 10 | Springer PDFs blocked (cookie redirect); used Raabe web page |
| WebFetch | dierk-raabe.com thermodynamics of steels introduction | 2026-12-11 | 1 | Fe Tm 1538 C, eutectic 1147 C 4.3 wt% (secondary, no primary cited) |
| arXiv API | ti:"cohesion energetics of carbon allotropes" | 2026-12-11 | 1 | Shin et al. arXiv:1401.0105 |
| OpenAlex | Cohesion energetics of carbon allotropes: Quantum Monte Carlo study | 2026-12-11 | 116 | JCP 140, 114702 (2014) |
| OpenAlex (DOI lookup) | 10.1103/PhysRevB.75.115419 (abstract) | 2026-12-11 | 1 | Larsson et al. 2007: abstract has trend Fe ~ Co > Ni, no numbers |
| OpenAlex | graphene Fe(110) density functional theory binding energy adsorption | 2026-12-11 | 18880 | no relevant top hit |
| OpenAlex | fullerene C60 energy relative to graphene per atom density functional theory nanotubes strain energy comparison | 2026-12-11 | 767 | Frontiers Chem. 2022 ReaxFF sp2 benchmark (OA) quotes PBE and experiment for C60 |
| arXiv API | all:"graphene on Fe" | 2026-12-11 | 6 | 1212.6866 (graphene on Fe(110), ARPES/DFT bands, no adsorption energy), 1811.09773 (graphene on Fe(111), no adsorption energy) |
| OpenAlex | graphene Fe(110) interface first-principles adsorption energy per carbon atom | 2026-12-11 | 11739 | nothing relevant in top hits |
| OpenAlex | role of metal nanoparticles in the catalytic production of single-walled carbon nanotubes review | 2026-12-11 | 35194 | Moisala et al. 2003, not OA |
| OpenAlex | molecular dynamics phase transition bcc metal nanoparticles iron melting Shibuta Suzuki | 2026-12-11 | 38 | no new primary values |
| OpenAlex | melting point iron nanoparticle carbon nanotube growth in situ | 2026-12-11 | 8889 | Jourdain and Bichara review OA on HAL, HAL returned HTML (not fetched) |
| OpenAlex (DOI lookup) | 10.1103/PhysRevB.64.235406; 10.1103/PhysRevB.45.12592 (abstracts) | 2026-12-11 | 2 | Kudin 2001 and Robertson 1992 abstracts state 1/R^2 scaling, no coefficient |
| WebSearch | experimental melting temperature iron nanoparticles size dependence measured nm Fe nanoparticle melting point depression experiment | 2026-12-11 | 10 | found Jiang et al. arXiv cond-mat/0612562 (PRB 75, 205426); Shu et al. Nanoscale 2012 REMD (RSC, not read); arXiv:2409.02293 (not read) |
| arXiv API (id_list) | cond-mat/0612562, 1305.0145 | 2026-12-11 | 2 | journal ref PRB 75, 205426 (2007); 1305.0145 has no journal ref |
| arXiv (direct PDF) | 2409.02293v3 (Hoffenberg et al., Fe nanocluster melting, EAM-FS MD) | 2026-12-11 | 1 | skimmed SI-first PDF; values in figures only; no row written |
| WebSearch | Ding Larsson Bolton 2008 Nano Letters adhesion strength SWNT end Fe Co Ni Cu Pd Au eV per edge atom values cap formation energy | 2026-12-11 | 10 | no numbers found in OA sources |
| WebSearch | DFT graphene on Fe(110) binding energy per carbon atom chemisorption distance 2.0 A PBE-D | 2026-12-11 | 10 | found Restuccia and Righi arXiv:1604.02306 (Carbon 2016) |
| arXiv API | all:cementite AND all:graphene; all:graphene AND all:"Fe(110)" AND all:adsorption | 2026-12-11 | 0 | |
| OpenAlex | graphene Fe3C cementite interface density functional theory adhesion energy | 2026-12-11 | n/a | HTTP 429 (rate limited), not retried |
| WebSearch | "Analytical modelling of single-walled carbon nanotube energies" Hedman Larsson diva-portal pdf curvature energy 2.038 | 2026-12-11 | 10 | no OA copy found |
| Semantic Scholar | Control the chirality of carbon nanotubes by epitaxial growth | 2026-12-11 | n/a | HTTP 429 (rate limited) |
| Crossref | Control the chirality of carbon nanotubes by epitaxial growth Reich Li Robertson | 2026-12-11 | 10420261 | DOI 10.1016/j.cplett.2006.01.110 (CPL 421, 469-472), no abstract |
| arXiv API | ti:"machine learning force field generation" AND ti:melting | 2026-12-11 | 1 | Jinnouchi et al. arXiv:1904.12961 (no Fe; not used) |
| arXiv API | all:DeepCNT; au:Hedman AND au:Larsson | 2026-12-11 | 1; 1 | only arXiv:2302.09542 (Nat. Commun. 2024 paper) |
| WebSearch | DeepCNT-22 machine learning force field Fe-C nanoparticle melting eutectic validation Hedman 2025 | 2026-12-11 | 10 | no DeepCNT-22 melting/eutectic validation found; ReaxFF FexCy melting paper (New J. Chem. 2022, RSC) blocked (author-version PDF returned HTML) |
| WebSearch | Harutyunyan 2005 "liquid as a required catalyst phase" DSC eutectic temperature iron catalyst nanoparticles C measured | 2026-12-11 | 10 | no number found; APS March Meeting 2005 abstract page 404 (WebFetch) |
| WebSearch | "The importance of strong carbon-metal adhesion for catalytic nucleation of single-walled carbon nanotubes" pdf | 2026-12-11 | 10 | no OA copy; arXiv:1201.3330 skimmed (no adhesion values) |
| WebFetch | NIST Chemistry WebBook C60 gas-phase thermochemistry (ID C99685968, Mask=1) | 2026-12-11 | 1 | gas-phase enthalpy of formation 2560 +- 100 kJ/mol |
| WebFetch | HAL PDF of Jourdain and Bichara review (hal-01067024v1) | 2026-12-11 | 0 | Anubis bot-protection "Access Denied"; not read |

### Full texts read (fork C)

| Source | DOI | How | What was read |
|---|---|---|---|
| Gulseren, Yildirim, Ciraci, PRB 65, 153405 (2002) | 10.1103/PhysRevB.65.153405 | oa (arXiv cond-mat/0203229v1) | Eq. (1), Fig. 2c, methods, refs (PW91) |
| Hedman et al., Nat. Commun. 15, 4076 (2024), main text and SI | 10.1038/s41467-024-47999-7 | oa (nature.com PDF and SI PDF) | DFT methods (optB86b-vdW), SI Sec. 1 validation (curvature energy, adhesion, graphene on Fe(111)), SI Sec. 5 |
| Ding, Rosen, Bolton, J. Chem. Phys. 121, 2775 (2004) | 10.1063/1.1770424 | oa (arXiv cond-mat/0607800v1) | Sec. II on the Fe-C PES (eutectic, N^-1/3 scaling), growth temperatures |
| Ding, Rosen, Bolton, Carbon 43, 2215 (2005) | 10.1016/j.carbon.2005.03.021 | oa (arXiv cond-mat/0607797v1) | melting points of Fe300, Fe300C30, Fe300C60 |
| Reich, Li, Robertson, PRB 72, 165423 (2005) | 10.1103/PhysRevB.72.165423 | oa (arXiv cond-mat/0509164v1) | abstract, methods, Table I |
| Dumlich, Robertson, Reich, arXiv:1305.0145 (2013) | 10.48550/arXiv.1305.0145 | oa (arXiv) | methods, Eqs. (1)-(3), Table 1 (caps on Fe55, Ni55, NiFe) |
| Bjorkman et al., PRL 108, 235502 (2012), with appendix | 10.1103/PhysRevLett.108.235502 | oa (arXiv:1204.3753v1) | RPA table (graphite from Lebegue 2010), PBE table row C |
| Bjorkman, J. Chem. Phys. 141, 074708 (2014) | 10.1063/1.4893329 | oa (arXiv:1406.2436v2) | Table II, graphite row |
| Zacharia, Ulbricht, Hertel, PRB 69, 155406 (2004) | 10.1103/PhysRevB.69.155406 | oa (arXiv cond-mat/0308451) | abstract, Table II |
| Spanu, Sorella, Galli, PRL 103, 196401 (2009) | 10.1103/PhysRevLett.103.196401 | oa (arXiv:0910.4983) | DMC binding energy text after Fig. 2 |
| Shin et al., J. Chem. Phys. 140, 114702 (2014) | 10.1063/1.4867544 | oa (arXiv:1401.0105v2) | Table I, Sec. III |
| Liu et al., Sci. Rep. 10, 3408 (2020) | 10.1038/s41598-020-60416-5 | oa (nature.com PDF) | intro, Table 4 (bulk Fe Tm by potential), FNP results text |
| Fthenakis, Petsalakis et al., Front. Chem. 10, 951261 (2022), ReaxFF sp2 benchmark | 10.3389/fchem.2022.951261 | oa (frontiersin.org PDF) | C60 vs graphene comparison (DFT PBE and experiment quoted), CNT energy fits |
| Rowe, Deringer, et al. GAP-20, J. Chem. Phys. 153, 034702 (2020) | 10.1063/5.0005084 | oa (arXiv:2006.13655v1) | skimmed; fullerene/nanotube energies only in figures and SI, no row written |
| Raabe, thermodynamics of steels introduction (web page) | n/a | oa (WebFetch) | Fe-C diagram numbers (secondary) |
| Diogo et al. 1993; Beckhaus et al. 1992; Liu et al. 2012; Harutyunyan 2005; Ding et al. 2008 Nano Lett.; Ding et al. JVST A 2004; Larsson et al. 2007 | see CSV | abstract-only | abstracts via OpenAlex |
| Jiang et al., PRB 75, 205426 (2007) | 10.1103/PhysRevB.75.205426 | oa (arXiv cond-mat/0612562v1) | abstract, Sec. I, Sec. III (Figs. 7-8 text) |
| Restuccia and Righi, Carbon 106, 118 (2016) | 10.1016/j.carbon.2016.05.025 | oa (arXiv:1604.02306v2) | methods, Sec. 3.1 (graphene on Fe(110)), surface energy |
