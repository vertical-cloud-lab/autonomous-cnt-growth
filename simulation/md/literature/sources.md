# Sources and queries: run 8 literature survey (Fe/C/H ReaxFF for CNT growth on Fe)

All searches ran on 2026-12-11 (UTC) from the GitHub runner with plain HTTP requests and the User-Agent `run8-lit-survey/0.1 (scholarly literature survey script; python-requests)`, at most about three requests per second. I did not use Google Scholar, Sci-Hub, LibGen, sign-ins or spoofed browsers. A site that returned 403, a captcha or a JavaScript bot check was recorded and not retried.

Engines: OpenAlex (`/works` search, `cites:` filter, `referenced_works`, abstract inverted index), Semantic Scholar (Graph API, batch), Crossref, arXiv API, Europe PMC REST, PubMed efetch, OSTI API, HAL API, NASA NTRS, the OpenKIM query API, the Zenodo API, the figshare API and the GitHub API. Section C and D queries ran in two parallel sub-searches, which logged to the same file. For OpenAlex relevance searches the hit count is the total number of matches, so a large number means a broad query, not a relevant one. Only the top 8 to 25 hits were screened.

Contents: (1) the full query log with what was kept; (2) section C's annotated query table; (3) section D's annotated query table; (4) every download and fetch attempt.

## 1. Full query log (every logged query, in order)

299 queries. Column "Sec" says which section the query served; for section C and D lines, the annotated tables in parts 2 and 3 give the detail.

| # | Engine | Query | Date (UTC) | Hits | Sec | Kept / note |
|---|---|---|---|---|---|---|
| 1 | OpenAlex | work 10.1021/jp101332k | 2026-12-11 05:30 | 1 | A/B | cited in references.md |
| 2 | OpenAlex | work 10.1007/s11244-012-9795-y | 2026-12-11 05:30 | 0 | A/B | wrong DOI guess for Zou 2012 (404); correct DOI found by line 4 (status 404) |
| 3 | OpenAlex | work 10.1039/C5CP06108A | 2026-12-11 05:30 | 0 | A/B | wrong DOI guess for Islam 2016 (404); correct DOI found by line 5 (status 404) |
| 4 | OpenAlex | reactive force field hydrogen adsorption dissociation iron carbide surfaces ReaxFF | 2026-12-11 05:30 | 145 | A/B | Zou, van Duin, Sorescu, Top. Catal. 55, 391 (2012), 10.1007/s11244-012-9796-0; OSTI 1081572 full text downloaded |
| 5 | OpenAlex | interactions of hydrogen with the iron and iron carbide interfaces ReaxFF | 2026-12-11 05:30 | 299 | A/B | Islam et al., PCCP 18, 761 (2016), 10.1039/C5CP06108C (abstract only) |
| 6 | OpenAlex | reactive force field Fe-C interaction carburization of iron | 2026-12-11 05:30 | 891 | A/B | Lu et al., PCCP 20, 775 (2018), 10.1039/C7CP05958B, RPOIC-2017 (abstract only) |
| 7 | OpenAlex | work 10.1103/PhysRevB.67.214103 | 2026-12-11 05:30 | 1 | C | cited in references.md |
| 8 | OpenAlex | work 10.1103/PhysRevB.70.064102 | 2026-12-11 05:30 | 1 | C | cited in references.md |
| 9 | OpenAlex | work 10.1103/PhysRevB.69.144112 | 2026-12-11 05:30 | 1 | C | cited in references.md |
| 10 | OpenAlex | work 10.1103/PhysRevB.78.165115 | 2026-12-11 05:30 | 1 | C | cited in references.md |
| 11 | OpenAlex | work 10.1103/PhysRevB.79.144107 | 2026-12-11 05:30 | 1 | C | cited in references.md |
| 12 | OpenAlex | work 10.1103/PhysRevB.89.094102 | 2026-12-11 05:30 | 1 | C | cited in references.md |
| 13 | OpenAlex | work 10.1103/PhysRevB.73.155420 | 2026-12-11 05:30 | 1 | C | cited in references.md |
| 14 | OpenAlex | abrupt self-termination of vertically aligned carbon nanotube growth | 2026-12-11 05:31 | 467 | D | see the annotated section D table |
| 15 | OpenAlex | engineering vertically aligned carbon nanotube growth by decoupled thermal treatment of precursor and catalyst | 2026-12-11 05:31 | 612 | D | see the annotated section D table |
| 16 | OpenAlex | in situ measurements and modeling of carbon nanotube array growth kinetics during chemical vapor deposition | 2026-12-11 05:31 | 8628 | D | see the annotated section D table |
| 17 | OpenAlex | ReaxFF iron hydrocarbon | 2026-12-11 05:31 | 956 | A/B | Zou 2011 PhD thesis (title only), Zou JOM 2012, Islam 2016, Loi 2024, Sun 2020, Senftle 2016 review |
| 18 | OpenAlex | growth dynamics of vertically aligned single-walled carbon nanotubes from in situ measurements | 2026-12-11 05:31 | 6482 | D | see the annotated section D table |
| 19 | OpenAlex | ReaxFF Fe/C/H/O force field | 2026-12-11 05:31 | 1811 | A/B | Shin 2015 ACS Catal., Zou JOM 2012, Yamada 2013 JCC; Gomzi 2021 (Mn oxides) and Bertels 2020 (H2 combustion) not kept |
| 20 | OpenAlex | ReaxFF iron carbon nanotube growth | 2026-12-11 05:31 | 446 | A/B | Ostadhossein 2018 EML (the only Fe-ReaxFF CNT paper found), Elliott 2013 review, Yamanaka 2024, Jensen 2013 MTU thesis (PDF 403) |
| 21 | OpenAlex | ReaxFF iron catalyst graphene growth | 2026-12-11 05:31 | 329 | A/B | nothing new beyond line 20 |
| 22 | OpenAlex | ReaxFF iron Fischer-Tropsch | 2026-12-11 05:31 | 88 | A/B | no new Fe-C-H set; Thijs 2023 (Fe-O only, PDF 403) and Rommens 2023 Chem. Rev. noted, not read |
| 23 | OpenAlex | ReaxFF chemical looping iron oxide methane | 2026-12-11 05:31 | 118 | A/B | Lu Y et al., Phys. Scr. 2026 (universal ML force fields vs ReaxFF benchmark; PDF 403) |
| 24 | arXiv | au:Ackland AND ti:carbon AND ti:iron | 2026-12-11 05:31 | 1 | C | see the annotated section C table |
| 25 | OpenAlex | CVD growth of carbon nanotube bundle arrays Bronikowski | 2026-12-11 05:31 | 394 | D | see the annotated section D table |
| 26 | OpenAlex | ReaxFF iron carbide | 2026-12-11 05:31 | 447 | A/B | Lu 2018 JPCC (grain boundaries), Guo 2024 J. Catal.; Farzi 2020 (Fe3C corrosion) noted, not read |
| 27 | OpenAlex | growth kinetics of vertically aligned carbon nanotube arrays in clean oxygen-free conditions | 2026-12-11 05:31 | 5211 | D | see the annotated section D table |
| 28 | OpenAlex | ReaxFF iron catalytic graphitization | 2026-12-11 05:31 | 367 | A/B | nothing kept (coke and anthracite graphitization) |
| 29 | OpenAlex | mechanism and kinetics of growth termination in controlled chemical vapor deposition growth of multiwall carbon nanotube arrays | 2026-12-11 05:31 | 443 | D | see the annotated section D table |
| 30 | OpenAlex | diffusion- and reaction-limited growth of carbon nanotube forests | 2026-12-11 05:31 | 5854 | D | see the annotated section D table |
| 31 | arXiv | ti:cementite OR (ti:carbon AND ti:"alpha-Fe") | 2026-12-11 05:31 | 9 | C | see the annotated section C table |
| 32 | OpenAlex | surface diffusion: the low activation energy path for nanotube growth | 2026-12-11 05:31 | 30381 | D | see the annotated section D table |
| 33 | OpenAlex | current understanding of the growth of carbon nanotubes in catalytic chemical vapour deposition | 2026-12-11 05:31 | 6155 | D | see the annotated section D table |
| 34 | OpenAlex | cites:W2770727022 | 2026-12-11 05:31 | 22 | A/B | screened the 22 works citing Lu 2018 PCCP; the users kept are listed in survey A (Wen group follow-ups) |
| 35 | OpenAlex | cites:W2180560309 | 2026-12-11 05:31 | 90 | A/B | screened the 90 works citing Islam 2016; the users kept are listed in survey A and B |
| 36 | OpenAlex | cites:W2083067047 | 2026-12-11 05:31 | 83 | A/B | screened the 83 works citing Zou 2012 Top. Catal.; the users kept are listed in survey A and B |
| 37 | OpenAlex | cites:W2038676451 | 2026-12-11 05:31 | 86 | A/B | screened the 86 works citing Zou 2012 JOM; the users kept are listed in survey A and B |
| 38 | OpenAlex | work 10.1021/acs.jpcc.8b01481 | 2026-12-11 05:31 | 1 | A/B | cited in references.md |
| 39 | OpenAlex | work 10.1039/d2cp01991d | 2026-12-11 05:31 | 1 | A/B | cited in references.md |
| 40 | OpenAlex | work 10.1021/acs.jpcc.0c09001 | 2026-12-11 05:31 | 1 | A/B | cited in references.md |
| 41 | OpenAlex | work 10.1007/s10853-023-08622-0 | 2026-12-11 05:31 | 1 | A/B | cited in references.md |
| 42 | OpenAlex | work 10.21203/rs.3.rs-8928967/v1 | 2026-12-11 05:31 | 1 | A/B | cited in references.md |
| 43 | OpenAlex | work 10.1016/j.jmst.2020.02.067 | 2026-12-11 05:31 | 1 | A/B | lookup only, not cited |
| 44 | OpenAlex | work 10.1039/c7cp05958b | 2026-12-11 05:31 | 1 | A/B | cited in references.md |
| 45 | OpenAlex | Carbon atom adsorption on and diffusion into Fe(110) and Fe(100) from first principles | 2026-12-11 05:32 | 25519 | C | see the annotated section C table |
| 46 | OpenAlex | Adsorption and diffusion energetics of hydrogen atoms on Fe(110) from first principles | 2026-12-11 05:32 | 9907 | C | see the annotated section C table |
| 47 | HAL | title_t:"foreign interstitial atom" AND authFullName_t:Domain | 2026-12-11 05:32 | 1 | C | see the annotated section C table |
| 48 | HAL | authFullName_t:Becquart AND title_t:carbon AND title_t:Fe | 2026-12-11 05:32 | 5 | C | see the annotated section C table |
| 49 | OSTI | "Atomic and molecular adsorption on Fe(110)" | 2026-12-11 05:32 | 10 | C | see the annotated section C table |
| 50 | OSTI | Sorescu CHx Fe(100) adsorption hydrogenation | 2026-12-11 05:32 | 7 | C | see the annotated section C table |
| 51 | OSTI | Sorescu Fe(100) first-principles | 2026-12-11 05:32 | 10 | C | see the annotated section C table |
| 52 | Crossref | Surface Science 2005 Jiang Carter [filter issn 0039-6028, 2005] | 2026-12-11 05:32 | 6 | C | see the annotated section C table |
| 53 | Crossref | Bronikowski CVD growth of carbon nanotube bundle arrays Carbon 2006 | 2026-12-11 05:32 | 5572845 | D | see the annotated section D table |
| 54 | OSTI | carbon nanotube array growth kinetics in situ Puretzky | 2026-12-11 05:33 | 71 | D | see the annotated section D table (status 200) |
| 55 | GitHub API | lammps/lammps contents potentials (develop) | 2026-12-11 | 275 | A/B | kept ffield.reax.Fe_O_C_H, README.reax and FeCH_BOP_I/II.poly, downloaded to /tmp/run8-ff/ (listed reax and Fe files) |
| 56 | OpenKIM query API | type in (sm,mo), species all [Fe,C] | 2026-12-11 | 14 | A/B | 14 Fe-C models (EAM, MEAM, Tersoff, BOP); no ReaxFF (listed models) |
| 57 | OpenKIM query API | type sm, kimcode regex ReaxFF | 2026-12-11 | 14 | A/B | the only Fe ReaxFF in OpenKIM is Aryanpour 2010 (Fe/H/O) (checked for Fe) |
| 58 | OSTI | vertically aligned carbon nanotube growth kinetics activation energy | 2026-12-11 05:33 | 1744 | D | see the annotated section D table (status 200) |
| 59 | OpenAlex | work 10.1063/1.2889497 | 2026-12-11 05:33 | 1 | A/B | cited in references.md |
| 60 | OpenAlex | work 10.1021/nn900446a | 2026-12-11 05:33 | 1 | A/B | cited in references.md |
| 61 | OpenAlex | work 10.1007/s00339-005-3256-7 | 2026-12-11 05:33 | 1 | D | cited in references.md |
| 62 | OpenAlex | work 10.1016/j.carbon.2006.03.022 | 2026-12-11 05:33 | 1 | D | cited in references.md |
| 63 | SemanticScholar | paper DOI:10.1007/s00339-005-3256-7 | 2026-12-11 05:34 | 1 | D | cited in references.md (status 200) |
| 64 | SemanticScholar | paper DOI:10.1016/j.carbon.2006.03.022 | 2026-12-11 05:34 | 1 | D | cited in references.md (status 200) |
| 65 | OpenAlex | work 10.1103/PhysRevB.67.214103 | 2026-12-11 05:34 | 1 | C | cited in references.md |
| 66 | OpenAlex | work 10.1103/PhysRevB.71.045402 | 2026-12-11 05:34 | 1 | C | cited in references.md |
| 67 | SemanticScholar | paper DOI:10.1021/nn2028715 | 2026-12-11 05:34 | 1 | D | cited in references.md (status 200) |
| 68 | OpenAlex | work 10.1103/PhysRevB.70.064102 | 2026-12-11 05:34 | 1 | C | cited in references.md |
| 69 | OpenAlex | work 10.1016/j.susc.2003.10.007 | 2026-12-11 05:34 | 1 | A/B | cited in references.md |
| 70 | OpenAlex | work 10.1103/PhysRevB.69.144112 | 2026-12-11 05:34 | 1 | C | cited in references.md |
| 71 | SemanticScholar | paper DOI:10.1021/nl803277g | 2026-12-11 05:34 | 1 | D | cited in references.md (status 200) |
| 72 | PubMed efetch | id=22070618,19146455,19691287 | 2026-12-11 05:34 | 3 | D | see the annotated section D table (status 200) |
| 73 | OSTI (title) | growth kinetics vertically aligned carbon nanotube arrays oxygen-free | 2026-12-11 05:34 | 0 | D | see the annotated section D table (status 200) |
| 74 | OSTI (title) | growth termination controlled chemical vapor deposition multiwall carbon nanotube arrays | 2026-12-11 05:34 | 0 | D | see the annotated section D table (status 200) |
| 75 | OSTI (title) | in situ measurements modeling carbon nanotube array growth kinetics | 2026-12-11 05:34 | 0 | D | see the annotated section D table (status 200) |
| 76 | OSTI (title) | real-time imaging vertically aligned carbon nanotube array growth kinetics | 2026-12-11 05:34 | 1 | D | see the annotated section D table (status 200) |
| 77 | GitHub repo search API | reaxff iron | 2026-12-11 | 0 | A/B | nothing |
| 78 | GitHub repo search API | reaxff Fe | 2026-12-11 | 1 | A/B | one repository, not a parameter file |
| 79 | GitHub repo search API | reaxff force field collection | 2026-12-11 |  | A/B | rate limited (403), not retried |
| 80 | GitHub repo search API | reaxff ffield database | 2026-12-11 |  | A/B | rate limited (403), not retried |
| 81 | GitHub repo search API | reaxff carbon nanotube growth | 2026-12-11 |  | A/B | rate limited (403), not retried |
| 82 | Zenodo API | ReaxFF Fe C H | 2026-12-11 | 1536849 | A/B | no Fe/C/H ReaxFF parameter file |
| 83 | Zenodo API | ReaxFF iron | 2026-12-11 | 23362 | A/B | no Fe/C/H ReaxFF parameter file |
| 84 | Zenodo API | ReaxFF force field iron carbon | 2026-12-11 | 464876 | A/B | no Fe/C/H ReaxFF parameter file |
| 85 | OpenAlex | ethylene adsorption Fe(110) density functional theory | 2026-12-11 05:34 | 19108 | C | see the annotated section C table |
| 86 | OpenAlex | acetylene ethylene adsorption dehydrogenation Fe(100) DFT | 2026-12-11 05:34 | 845 | C | see the annotated section C table |
| 87 | OpenAlex | C2H4 dehydrogenation C-C bond scission iron surface first principles | 2026-12-11 05:34 | 80 | C | see the annotated section C table |
| 88 | OpenAlex | ethylene decomposition iron surface carbon nanotube growth DFT | 2026-12-11 05:34 | 3383 | D | see the annotated section D table |
| 89 | OpenAlex | work 10.1021/acs.inorgchem.4c01830 | 2026-12-11 05:34 | 1 | A/B | cited in references.md |
| 90 | OpenAlex | work 10.1007/s11837-012-0463-5 | 2026-12-11 05:34 | 1 | A/B | cited in references.md |
| 91 | OpenAlex | work 10.1016/j.eml.2017.12.007 | 2026-12-11 05:35 | 1 | A/B | cited in references.md |
| 92 | OpenAlex | work 10.1021/acs.jpcc.8b07650 | 2026-12-11 05:35 | 1 | A/B | cited in references.md |
| 93 | OpenAlex | work 10.1016/j.jcat.2024.115719 | 2026-12-11 05:35 | 1 | A/B | cited in references.md |
| 94 | OpenAlex | work 10.1088/1402-4896/aeaca2 | 2026-12-11 05:35 | 1 | A/B | cited in references.md |
| 95 | SemanticScholar batch | OA PDF lookup for 10.1039/c5cp06108c,10.1039/c7cp05958b,10.1021/acs.jpcc.8b01481,10.1039/d2cp01991d,10.1007/s11837-012-0463-5,10.1021/acs.jpcc.0c09001,10.1021/a | 2026-12-11 | 8 | A/B | no open PDFs for Islam 2016, Lu 2018, Wang 2018, Liu 2023 or Cheng 2023 |
| 96 | OpenAlex | molecular dynamics carbon nanotube nucleation iron cluster | 2026-12-11 05:35 | 5323 | A/B | Ding 2004 JPCB, Ohta 2009, Ding 2004 JCP, Khalilov 2015; Li 2025 (nanoreactor), Nishi 2013, Ribas 2009, Ding 2006 noted as unread leads |
| 97 | OpenAlex | reactive molecular dynamics acetylene iron nanoparticle carbon nanotube | 2026-12-11 05:35 | 1665 | A/B | nothing kept (reviews); Jourdain and Bichara 2013 passed to section D |
| 98 | SemanticScholar | ethylene adsorption Fe(110) DFT | 2026-12-11 05:35 |  | C | see the annotated section C table (status 429) |
| 99 | OpenAlex | ReaxFF Fe nanoparticle hydrocarbon decomposition carbon dissolution | 2026-12-11 05:35 | 101 | A/B | Khalilov 2015, Fukuhara 2020/2021, Elliott 2013, Gu 2026 Small Methods (read; experiment plus DFT, excluded) |
| 100 | OpenAlex | single-walled carbon nanotube growth iron catalyst molecular dynamics simulation | 2026-12-11 05:35 | 5990 | A/B | Raty 2005, Ohta 2009, Ding 2004 JCP, Hedman 2023/2024, Irle 2009; Wang 2017 (QM/MD with oxygen) noted |
| 101 | OpenAlex | machine learning potential carbon nanotube growth iron | 2026-12-11 05:35 | 11380 | A/B | Hedman 2024 Nat. Commun. and its Zenodo DeepCNT-22 model |
| 102 | OpenAlex | tight-binding molecular dynamics carbon nanotube cap nucleation Fe38 | 2026-12-11 05:35 | 4 | A/B | Ohta 2009, Wang 2014 Carbon; Saha 2016 noted |
| 103 | SemanticScholar | acetylene adsorption decomposition Fe(100) density functional | 2026-12-11 05:35 | 1033 | C | see the annotated section C table |
| 104 | Crossref | ethylene acetylene Fe(110) adsorption density functional | 2026-12-11 05:35 | 2617575 | C | see the annotated section C table |
| 105 | Crossref | C2H2 C2H4 adsorption Fe(100) first-principles | 2026-12-11 05:35 | 2877086 | C | see the annotated section C table |
| 106 | Crossref | ethylene Fe(111) Fe(110) chemisorption decomposition | 2026-12-11 05:35 | 1985452 | C | see the annotated section C table |
| 107 | OpenAlex | surface chemistry of the C2Hx adsorbate series on Fe(100) first-principles | 2026-12-11 05:36 | 14 | C | see the annotated section C table |
| 108 | OpenAlex | formation and reactivity of C2 hydrocarbon species on the Fe(100) surface | 2026-12-11 05:36 | 10047 | C | see the annotated section C table |
| 109 | OpenAlex | C2Hx species Fe(110) density functional coupling dehydrogenation | 2026-12-11 05:36 | 16 | C | see the annotated section C table |
| 110 | OpenAlex | work 10.1103/physrevlett.95.036101 | 2026-12-11 05:36 | 1 | A/B | cited in references.md |
| 111 | OpenAlex | activation energy vertically aligned carbon nanotube forest growth ethylene iron | 2026-12-11 05:36 | 669 | D | see the annotated section D table |
| 112 | OpenAlex | apparent activation energy carbon nanotube growth rate Arrhenius ethylene Fe/Al2O3 | 2026-12-11 05:36 | 187 | D | see the annotated section D table |
| 113 | Europe PMC REST | DOI:"10.1038/ncomms10306" | 2026-12-11 | 0 | A/B | cited in references.md |
| 114 | Europe PMC REST | DOI:"10.1038/s41467-024-47999-7" | 2026-12-11 | 0 | A/B | cited in references.md |
| 115 | OpenAlex | Longer nanotubes at lower temperatures influence of effective activation energies carbon nanotube growth thermal chemical vapor deposition | 2026-12-11 05:37 | 21761 | D | see the annotated section D table |
| 116 | OpenAlex | Low temperature synthesis of vertically aligned carbon nanotubes electrical contact metallic substrates thermal decomposition of the carbon feedstock | 2026-12-11 05:37 | 971 | D | see the annotated section D table |
| 117 | OpenAlex | kinetic study of multi-walled carbon nanotube synthesis catalytic chemical vapor deposition Fe-Co/Al2O3 catalyst | 2026-12-11 05:37 | 1071 | D | see the annotated section D table |
| 118 | arXiv | ti:"machine-learning interatomic potential" AND ti:iron AND au:Dragoni | 2026-12-11 05:37 | 1 | C | see the annotated section C table |
| 119 | arXiv | ti:"cohesion energetics of carbon allotropes" | 2026-12-11 05:37 | 1 | C | see the annotated section C table |
| 120 | OpenAlex | work 10.1021/nn900613e | 2026-12-11 05:37 | 1 | A/B | cited in references.md |
| 121 | OpenAlex | work 10.1021/jp071079y | 2026-12-11 05:37 | 1 | A/B | cited in references.md |
| 122 | arXiv | abs:hydrogen AND abs:"bcc iron" AND abs:"solution energy" | 2026-12-11 05:37 | 1 | C | see the annotated section C table |
| 123 | arXiv | abs:carbon AND abs:"alpha-iron" AND abs:"first-principles" AND abs:interstitial | 2026-12-11 05:37 | 0 | C | see the annotated section C table |
| 124 | NASA NTRS | Bronikowski carbon nanotube bundle arrays | 2026-12-11 05:37 | 2 | D | see the annotated section D table (status 200) |
| 125 | NASA NTRS | Bronikowski carbon nanotube growth activation energies | 2026-12-11 05:37 | 0 | D | see the annotated section D table (status 200) |
| 126 | SemanticScholar batch | OA PDF + tldr lookup for 10.1039/c5cp06108c,10.1039/c7cp05958b,10.1021/acs.jpcc.8b01481,10.1039/d2cp01991d,10.1007/s11837-012-0463-5,10.1021/acs.jpcc.0c09001,10 | 2026-12-11 | 9 | A/B | same OA PDF lookup with TLDRs; no open PDFs (status 200) |
| 127 | OpenAlex | dynamics of growing carbon nanotube interfaces probed by machine learning-enabled molecular simulations | 2026-12-11 05:37 | 3483 | A/B | confirmation of Hedman 2024 |
| 128 | OpenAlex | atomic scale simulation of carbon nanotube nucleation from hydrocarbon precursors | 2026-12-11 05:37 | 3042 | A/B | confirmation of Khalilov 2015 |
| 129 | OpenAlex | application of the ReaxFF reactive force field to reactive dynamics of hydrocarbon chemisorption and decomposition | 2026-12-11 05:37 | 267 | A/B | confirmation of Mueller 2010b |
| 130 | OpenAlex | ReaxFF molecular dynamics ethylene acetylene decomposition iron nanoparticle carbon nanotube nucleation | 2026-12-11 05:37 | 14 | A/B | nothing new |
| 131 | SemanticScholar references | references of DOI:10.1021/acs.jpcc.8b01481 (filter force-field titles) | 2026-12-11 | 0 | A/B | Semantic Scholar reference lists elided by publisher; used OpenAlex referenced_works instead |
| 132 | SemanticScholar references | references of DOI:10.1039/d2cp01991d (filter force-field titles) | 2026-12-11 | 0 | A/B | same as line 131 |
| 133 | SemanticScholar references | references of DOI:10.1007/s10853-023-08622-0 (filter force-field titles) | 2026-12-11 | 0 | A/B | same as line 131 |
| 134 | OpenAlex | refs of W2802328843 | 2026-12-11 05:38 | 57 | A/B | reference list screened for the force field the study used (see survey A, users and lineage) |
| 135 | OpenAlex | refs of W4313888923 | 2026-12-11 05:38 | 51 | A/B | reference list screened for the force field the study used (see survey A, users and lineage) |
| 136 | Europe PMC | DOI:"10.1038/ncomms10306" | 2026-12-11 05:38 | 0 | A/B | cited in references.md (status 503) |
| 137 | OpenAlex | refs of W4379203281 | 2026-12-11 05:38 | 48 | A/B | reference list screened for the force field the study used (see survey A, users and lineage) |
| 138 | OpenAlex | work 10.1038/ncomms10306 | 2026-12-11 05:38 | 1 | A/B | cited in references.md |
| 139 | arXiv | ti:"interaction of H interstitials with grain boundaries" | 2026-12-11 05:38 | 0 | C | see the annotated section C table |
| 140 | OpenAlex | refs of W3118050909 | 2026-12-11 05:38 | 39 | A/B | reference list screened for the force field the study used (see survey A, users and lineage) |
| 141 | OpenAlex | First-principles study on the interaction of H interstitials with grain boundaries in alpha- and gamma-Fe | 2026-12-11 05:38 | 620 | C | see the annotated section C table |
| 142 | OpenAlex | refs of W4401659629 | 2026-12-11 05:38 | 55 | A/B | reference list screened for the force field the study used (see survey A, users and lineage) |
| 143 | OpenAlex | hydrogen solubility diffusivity bcc iron first principles zero-point energy tetrahedral site solution enthalpy | 2026-12-11 05:38 | 164 | C | see the annotated section C table |
| 144 | OpenAlex | ReaxFF methane cracking iron catalyst hydrogen production | 2026-12-11 05:38 | 142 | A/B | nothing kept |
| 145 | OpenAlex | ReaxFF Fe5C2 Hagg carbide | 2026-12-11 05:38 | 5 | A/B | Lin 2026 (Fe5C2(111) carburization, GRL framework) noted, not read |
| 146 | OpenAlex | reactive force field iron carbide interface Fe FexCy | 2026-12-11 05:38 | 5 | A/B | nothing relevant (Lu 2023 found by DOI lookup) |
| 147 | OpenAlex | ReaxFF iron nanoparticle acetylene | 2026-12-11 05:38 | 94 | A/B | Aral 2021 (acetylene on an Fe nanowire, ReaxFF) noted, not read |
| 148 | OpenAlex | ReaxFF parameterization Fe C H 2024 | 2026-12-11 05:38 | 185 | A/B | nothing new for Fe |
| 149 | OpenAlex | ReaxFF CO2 hydrogenation iron catalyst | 2026-12-11 05:38 | 279 | A/B | Loi and Searles 2024 Langmuir; Thijs 2023 noted |
| 150 | OpenAlex | work 10.1016/j.carbon.2025.121150 | 2026-12-11 05:38 | 1 | A/B | cited in references.md |
| 151 | OpenAlex | ReaxFF iron catalyst carbon nanotube growth molecular dynamics | 2026-12-11 05:38 | 271 | A/B | nothing beyond lines 20 and 99 |
| 152 | OpenAlex | quantum chemical simulations reveal acetylene-based growth mechanisms chemical vapor deposition carbon nanotubes | 2026-12-11 05:38 | 1072 | A/B | Wang et al. 2014 Carbon (acetylene-based growth, DFTB) |
| 153 | OpenAlex | work 10.1103/PhysRevB.87.174103 | 2026-12-11 05:38 | 1 | C | cited in references.md |
| 154 | OpenAlex | cites:W2000195080 search=carbon | 2026-12-11 05:38 | 119 | A/B | screened the works citing Aryanpour 2010 that mention carbon; none validates the Fe-C terms |
| 155 | OpenAlex | cites:W2501825699 search=iron | 2026-12-11 05:38 | 101 | A/B | screened the works citing Shin 2015 that mention iron; nothing beyond survey A |
| 156 | arXiv | ti:"Interplay between hydrogen and vacancies" | 2026-12-11 05:38 | 0 | C | see the annotated section C table |
| 157 | OpenAlex | carbon interstitial bcc iron octahedral solution energy migration barrier first principles [filter=is_oa:true] | 2026-12-11 05:38 | 389 | C | see the annotated section C table |
| 158 | OpenAlex | Many-body potential for point defect clusters in Fe-C alloys | 2026-12-11 05:38 | 16866 | C | see the annotated section C table |
| 159 | Crossref works | 10.1039/c5cp06108c | 2026-12-11 | 1 | A/B | Islam 2016 abstract (Crossref) |
| 160 | Crossref works | 10.1007/s11837-012-0463-5 | 2026-12-11 | 1 | A/B | Zou JOM 2012: no abstract anywhere |
| 161 | Crossref works | 10.1021/acs.jpcc.8b10427 | 2026-12-11 | 1 | A/B | Lu 2018 CO: no abstract in Crossref (abstract taken from OpenAlex) |
| 162 | Crossref works | 10.1021/acs.jpcc.3c03762 | 2026-12-11 | 1 | A/B | cited in references.md (no abstract) |
| 163 | Crossref works | 10.1016/j.jcat.2024.115719 | 2026-12-11 | 1 | A/B | cited in references.md (no abstract) |
| 164 | Crossref works | 10.1021/acs.langmuir.4c01212 | 2026-12-11 | 1 | A/B | cited in references.md (no abstract) |
| 165 | Crossref works | 10.1007/s10853-023-08622-0 | 2026-12-11 | 1 | A/B | cited in references.md (no abstract) |
| 166 | Crossref works | 10.1016/j.jmst.2020.02.067 | 2026-12-11 | 1 | A/B | lookup only, not cited (no abstract) |
| 167 | OpenAlex | work W2180560309 | 2026-12-11 05:39 | 1 | A/B | bibliographic lookup by OpenAlex id (source in references.md) |
| 168 | OpenAlex | work W2899957609 | 2026-12-11 05:39 | 1 | A/B | bibliographic lookup by OpenAlex id (source in references.md) |
| 169 | OpenAlex | revealing the impact of catalyst phase transition on carbon nanotube growth by in situ Raman spectroscopy | 2026-12-11 05:39 | 4129 | D | see the annotated section D table |
| 170 | OpenAlex | work W4400686575 | 2026-12-11 05:39 | 1 | A/B | bibliographic lookup by OpenAlex id (source in references.md) |
| 171 | OpenAlex | work W2944104546 | 2026-12-11 05:39 | 1 | A/B | bibliographic lookup by OpenAlex id (source in references.md) |
| 172 | OpenAlex | Bedewy carbon nanotube forest growth kinetics activation energy ethylene decomposition | 2026-12-11 05:39 | 32 | D | see the annotated section D table |
| 173 | OpenAlex | work 10.1021/acs.jpcc.3c03762 | 2026-12-11 05:39 | 1 | A/B | cited in references.md |
| 174 | arXiv | all:"carbon nanotube" AND all:"activation energy" AND all:growth | 2026-12-11 05:39 | 4 | D | see the annotated section D table |
| 175 | OpenAlex | Meshot carbon nanotube forest growth kinetics dissertation | 2026-12-11 05:39 | 21 | D | see the annotated section D table |
| 176 | OpenAlex | work 10.1016/j.carbon.2016.11.047 | 2026-12-11 05:39 | 1 | A/B | lookup only, not cited |
| 177 | OpenAlex | work 10.1021/nn304064u | 2026-12-11 05:39 | 1 | A/B | cited in references.md |
| 178 | OpenAlex | work 10.1088/1361-6528/abf50f | 2026-12-11 05:39 | 1 | A/B | cited in references.md |
| 179 | OpenAlex | work 10.1088/2053-1591/1/4/045604 | 2026-12-11 05:39 | 1 | A/B | lookup only, not cited |
| 180 | Zenodo API | DeepCNT-22 | 2026-12-11 | 194910 | A/B | kept Zenodo record 10215578 (DeepCNT-22 model, LAMMPS inputs, VASP settings), downloaded to /tmp/run8-ff/ |
| 181 | Zenodo API | carbon nanotube growth iron machine learning force field | 2026-12-11 | 933361 | A/B | nothing beyond record 10215578 |
| 182 | Zenodo API | Fe-C neural network potential nanotube | 2026-12-11 | 1158205 | A/B | nothing beyond record 10215578 |
| 183 | SemanticScholar | activation energy vertically aligned carbon nanotube growth ethylene Arrhenius | 2026-12-11 05:40 |  | D | see the annotated section D table (status 429) |
| 184 | Crossref | activation energy growth rate vertically aligned carbon nanotubes ethylene iron catalyst kinetics | 2026-12-11 05:40 | 400286 | D | see the annotated section D table |
| 185 | OpenAlex | carbon nanotube growth kinetics ethylene partial pressure hydrogen water Fe catalyst lifetime activation energy in situ | 2026-12-11 05:40 | 1628 | D | see the annotated section D table |
| 186 | GitHub repo search API | ffield reax Fe | 2026-12-11 | 0 | A/B | nothing (status 200) |
| 187 | GitHub repo search API | reaxff force fields | 2026-12-11 | 22 | A/B | listed ReaxFF repositories; none with an Fe/C/H file (status 200) |
| 188 | GitHub repo search API | reaxff carbide | 2026-12-11 | 0 | A/B | nothing (status 200) |
| 189 | GitHub repo search API | jax-reaxff | 2026-12-11 |  | A/B | rate limited (403), not retried (status 403) |
| 190 | OpenAlex | work 10.1039/C5NR01125F | 2026-12-11 05:41 | 1 | A/B | cited in references.md |
| 191 | GitHub API tree | annashchygol/ReaxFF_parameters_DataBase tree | 2026-12-11 | 125 | A/B | SCM-derived parameter database tool; no CHFe parameters published in it |
| 192 | OpenAlex | work 10.1021/jp9089003 | 2026-12-11 05:41 | 1 | A/B | cited in references.md |
| 193 | OpenAlex | work 10.1016/j.carbon.2014.01.020 | 2026-12-11 05:41 | 1 | A/B | cited in references.md |
| 194 | OpenAlex | work 10.1016/j.carbon.2025.120913 | 2026-12-11 05:41 | 1 | A/B | cited in references.md |
| 195 | OpenAlex | work 10.1016/j.carbon.2006.09.014 | 2026-12-11 05:41 | 1 | A/B | cited in references.md |
| 196 | OpenAlex | work 10.1021/nl900675d | 2026-12-11 05:41 | 1 | A/B | cited in references.md |
| 197 | OpenAlex | dependence of SWNT growth mechanism on temperature and catalyst particle size bulk versus surface diffusion | 2026-12-11 05:41 | 1376 | A/B | Ding, Rosen, Bolton Carbon 2005 (abstract; arXiv cond-mat/0607797) |
| 198 | OpenAlex | Atomic scale simulation of carbon nanotube nucleation from hydrocarbon precursors Khalilov | 2026-12-11 | 56 | A/B | top-hit check of a source listed in references.md (or noted as a lead) (top hit + abstract) |
| 199 | OpenAlex | Growth of Carbon Nanotubes on Metal Nanoparticles: A Microscopic Mechanism from Ab Initio Molecular Dynamics Simulations | 2026-12-11 | 1960 | A/B | top-hit check of a source listed in references.md (or noted as a lead) (top hit + abstract) |
| 200 | OpenAlex | Quantum Chemical Molecular Dynamics Simulation of Single-Walled Carbon Nanotube Cap Nucleation on an Iron Particle | 2026-12-11 | 869 | A/B | top-hit check of a source listed in references.md (or noted as a lead) (top hit + abstract) |
| 201 | OpenAlex | Quantum chemical simulations reveal acetylene-based growth mechanisms in the chemical vapor deposition synthesis of carbon nanotubes | 2026-12-11 | 1042 | A/B | top-hit check of a source listed in references.md (or noted as a lead) (top hit + abstract) |
| 202 | OpenAlex | Edge dynamics in iron-cluster catalyzed growth of single-walled carbon nanotubes neural network potential | 2026-12-11 | 460 | A/B | top-hit check of a source listed in references.md (or noted as a lead) (top hit + abstract) |
| 203 | OpenAlex | Molecular dynamics simulation of carbon nanotube growth under a tensile strain | 2026-12-11 | 8503 | A/B | top-hit check of a source listed in references.md (or noted as a lead) (top hit + abstract) |
| 204 | OpenAlex | How oxygen influences the catalytic activity of iron during carbon nanotube nucleation | 2026-12-11 | 6180 | A/B | top-hit check of a source listed in references.md (or noted as a lead) (top hit + abstract) |
| 205 | OpenAlex | Nucleation and Growth of Single-Walled Carbon Nanotubes: A Molecular Dynamics Study Ding Bolton Rosen | 2026-12-11 | 151 | A/B | top-hit check of a source listed in references.md (or noted as a lead) (top hit + abstract) |
| 206 | OpenAlex | Molecular dynamics simulation of formation process of single-walled carbon nanotubes by CCVD method Shibuta Maruyama | 2026-12-11 | 67 | A/B | top-hit check of a source listed in references.md (or noted as a lead) (top hit + abstract) |
| 207 | OpenAlex | Bond-order potential for transition metal carbide cluster for the growth simulation of a single-walled carbon nanotube | 2026-12-11 | 2803 | A/B | top-hit check of a source listed in references.md (or noted as a lead) (top hit + abstract) |
| 208 | OpenAlex | A molecular dynamics study of the graphitization ability of transition metals for catalysis of carbon nanotube growth | 2026-12-11 | 7422 | A/B | top-hit check of a source listed in references.md (or noted as a lead) (top hit + abstract) |
| 209 | OpenAlex | Catalyzed growth of carbon nanotube with definable chirality by hybrid molecular dynamics-force biased Monte Carlo simulations | 2026-12-11 | 150 | A/B | top-hit check of a source listed in references.md (or noted as a lead) (top hit + abstract) |
| 210 | OpenAlex | quantum chemical molecular dynamics simulation of single-walled carbon nanotube cap nucleation on an iron particle | 2026-12-11 05:41 | 869 | A/B | Ohta 2009 confirmation |
| 211 | SemanticScholar | paper DOI:10.1016/j.carbon.2014.01.020 | 2026-12-11 05:41 | 1 | A/B | cited in references.md (status 200) |
| 212 | OpenAlex | cites:W2802328843 | 2026-12-11 05:41 | 21 | A/B | 21 works cite Wang 2018 JPCC; nothing new for Fe-C-H kept |
| 213 | OpenAlex | cites:W4313888923 | 2026-12-11 05:41 | 6 | A/B | 6 works cite Liu 2023 PCCP; nothing new kept |
| 214 | OpenAlex | cites:W2253933347 search=iron | 2026-12-11 05:41 | 29 | A/B | 29 works cite Khalilov 2015 and mention iron; McLean 2026 (oxygen on Fe) kept |
| 215 | OpenAlex | work 10.1039/c8nh00323h | 2026-12-11 05:42 | 1 | A/B | cited in references.md |
| 216 | OpenAlex | Kurz Hudson adsorption of H2 and D2 on Fe(110) | 2026-12-11 05:43 | 6 | C | see the annotated section C table |
| 217 | OpenAlex | work 10.1016/0039-6028(95)00597-8 | 2026-12-11 05:43 | 1 | A/B | cited in references.md |
| 218 | OpenAlex | work 10.1016/j.jmgm.2016.03.009 | 2026-12-11 05:43 | 1 | A/B | cited in references.md |
| 219 | OpenAlex | work 10.1016/0039-6028(82)90151-0 | 2026-12-11 05:43 | 1 | A/B | cited in references.md |
| 220 | OpenAlex | work 10.1016/0021-9517(77)90169-5 | 2026-12-11 05:43 | 1 | A/B | cited in references.md |
| 221 | OpenAlex | work 10.1016/0039-6028(84)90167-5 | 2026-12-11 05:43 | 1 | A/B | cited in references.md |
| 222 | OpenAlex | ethylene dehydrogenation barrier iron Fe(110) vinyl DFT | 2026-12-11 05:43 | 329 | C | see the annotated section C table |
| 223 | OpenAlex | ethylene C2H4 dissociation iron cluster nanoparticle DFT barrier carbon nanotube | 2026-12-11 05:43 | 134 | A/B | no Fe barrier values kept (left as a section C gap) |
| 224 | Crossref | Lo Ziegler theoretical studies formation reactivity C2 hydrocarbon species Fe(100) surface | 2026-12-11 05:43 | 260096 | C | see the annotated section C table |
| 225 | Crossref | Shin Cohesion energetics of carbon allotropes quantum Monte Carlo study J Chem Phys 2014 | 2026-12-11 05:43 | 1288327 | C | see the annotated section C table |
| 226 | Crossref | Kurz Hudson The adsorption of H2 and D2 on Fe(110) Surface Science 195 1988 | 2026-12-11 05:43 | 470482 | C | see the annotated section C table |
| 227 | Crossref | Wood Vocadlo Knight Dobson thermal expansion and crystal structure of cementite Fe3C | 2026-12-11 05:43 | 335810 | C | see the annotated section C table |
| 228 | Crossref | Meschel Kleppa thermochemistry of alloys of transition metals and lanthanide metals with some IIIB and IVB elements | 2026-12-11 05:43 | 369788 | C | see the annotated section C table |
| 229 | OpenAlex | Review and construction of interatomic potentials for molecular dynamics studies of hydrogen embrittlement in Fe-C based steels | 2026-12-11 | 353 | A/B | Zhou et al. J. Comput. Chem. 2020 (Fe-C-H BOP), kept (top hit + abstract) |
| 230 | OpenAlex | Effects of strain and defects on hydrogen diffusion and trapping in alpha-iron using a developed Fe-H reactive force field | 2026-12-11 | 1399 | A/B | Fe-H-only reactive force field paper, noted, not read (top hit + abstract) |
| 231 | OpenAlex | Domino Effect of Catalysis Coherence between Reaction Network and Catalyst Restructuring Accelerating Surface Carburization | 2026-12-11 | 7 | A/B | title noted, not read (top hit + abstract) |
| 232 | OpenAlex | Interfacial evolution in single-walled carbon nanotube catalysis: A review of thermo-kinetic mechanisms | 2026-12-11 | 1940 | A/B | review noted, not read (top hit + abstract) |
| 233 | OpenAlex | Exposure-Consistent Hydrogen Boundary Conditions Derived from Reactive Molecular Dynamics of Methane Decomposition | 2026-12-11 | 3706 | A/B | title noted, not read (reactive MD of CH4 decomposition, a possible user of a Fe/C/H set) (top hit + abstract) |
| 234 | OSTI API | "hydrogen embrittlement" "Fe-C" interatomic potentials review construction | 2026-12-11 | 10 | A/B | Zhou 2020 OSTI record 1608747 (no full text, 404) |
| 235 | OSTI API | ReaxFF iron carbon hydrogen | 2026-12-11 | 10 | A/B | OSTI full texts used are listed in references.md |
| 236 | OpenAlex | work 10.1103/PhysRevB.73.155420 | 2026-12-11 05:43 | 1 | C | cited in references.md |
| 237 | OpenAlex | work 10.1021/jp073757m | 2026-12-11 05:43 | 1 | A/B | cited in references.md |
| 238 | OpenAlex | work 10.1021/acs.jpcc.9b02394 | 2026-12-11 05:45 | 1 | A/B | cited in references.md |
| 239 | OpenAlex | work 10.1016/j.apsusc.2021.152138 | 2026-12-11 05:45 | 1 | A/B | cited in references.md |
| 240 | OpenAlex | work 10.1016/j.actamat.2017.06.049 | 2026-12-11 05:45 | 1 | A/B | cited in references.md |
| 241 | OpenAlex | work 10.1021/acs.jpcc.0c09001 | 2026-12-11 05:45 | 1 | A/B | cited in references.md |
| 242 | figshare API | article 24314233 (Bentria 2021 files) | 2026-12-11 | 2 | A/B | Bentria 2022 files on figshare: figures and text only, no ffield |
| 243 | Crossref | Dragoni Daff Csanyi Marzari Achieving DFT accuracy with a machine-learning interatomic potential bcc ferromagnetic iron | 2026-12-11 05:46 | 630309 | C | see the annotated section C table |
| 244 | Crossref | Du Rogal Drautz Diffusion of hydrogen within idealized grains of bcc Fe kinetic Monte Carlo | 2026-12-11 05:46 | 136286 | C | see the annotated section C table |
| 245 | OpenAlex | carbon diffusion alpha iron ReaxFF comparison interatomic potentials | 2026-12-11 05:46 | 58 | A/B | Meng 2025 JOM (NN Fe-C-H) kept; Jensen 2013 thesis (PDF 403); Kholtobina 2020 passed to section C |
| 246 | OpenAlex | benchmark interatomic potentials Fe-C carbon solution migration energy bcc iron | 2026-12-11 05:46 | 188 | A/B | Meng 2025 kept; Allera 2022 (HAL) noted for section C |
| 247 | OpenAlex | Sulfur-Induced Shape Compliance Modulates Fe Catalyst Agglomeration in Carbon Nanotube Growth | 2026-12-11 | 182 | A/B | title noted, not read (top hit + abstract) |
| 248 | OpenAlex | Active species in carbon nanotube nucleation from acetylene: Insights from nanoreactor molecular dynamics | 2026-12-11 | 59 | A/B | Li 2025 nanoreactor MD noted, not read (top hit + abstract) |
| 249 | OpenAlex | A Neural Network Interatomic Potential for the Ternary alpha-Fe-C-H System | 2026-12-11 | 156 | A/B | top-hit check of a source listed in references.md (or noted as a lead) (top hit + abstract) |
| 250 | OpenAlex | Chirality-Dependent Kinetics of Single-Walled Carbon Nanotubes from Machine-Learning Force Fields | 2026-12-11 | 783 | A/B | top-hit check of a source listed in references.md (or noted as a lead) (top hit + abstract) |
| 251 | OpenAlex | Shibuta Maruyama Molecular dynamics simulation of formation process of single-walled carbon nanotubes by CCVD method Chemical Physics Letters 2003 | 2026-12-11 | 24 | A/B | top-hit check of a source listed in references.md (or noted as a lead) (top hit + abstract) |
| 252 | OpenAlex | Changing chirality during single-walled carbon nanotube growth: a reactive molecular dynamics/Monte Carlo study Neyts | 2026-12-11 | 63 | A/B | top-hit check of a source listed in references.md (or noted as a lead) (top hit + abstract) |
| 253 | OpenAlex | Mechanisms of single-walled carbon nanotube nucleation, growth, and healing determined using QM/MD methods Page Irle Morokuma Accounts | 2026-12-11 | 28 | A/B | top-hit check of a source listed in references.md (or noted as a lead) (top hit + abstract) |
| 254 | OpenAlex | Understanding the nucleation mechanisms of carbon nanotubes in catalytic chemical vapor deposition Amara Bichara Ducastelle | 2026-12-11 | 116 | A/B | top-hit check of a source listed in references.md (or noted as a lead) (top hit + abstract) |
| 255 | OpenAlex | Dependence of SWNT growth mechanism on temperature and catalyst particle size: Bulk versus surface diffusion Ding Rosen Bolton | 2026-12-11 | 51 | A/B | top-hit check of a source listed in references.md (or noted as a lead) (top hit + abstract) |
| 256 | OpenAlex | The importance of strong carbon-metal adhesion for catalytic nucleation of single-walled carbon nanotubes | 2026-12-11 | 3166 | A/B | top-hit check of a source listed in references.md (or noted as a lead) (top hit + abstract) |
| 257 | OpenAlex | Development of the ReaxFF reactive force field for describing transition metal catalyzed reactions carbon nanotubes Nielson | 2026-12-11 |  | A/B | top-hit check of a source listed in references.md (or noted as a lead) (top hit + abstract) |
| 258 | OpenAlex | Development and Validation of ReaxFF Reactive Force Field for Hydrocarbon Chemistry Catalyzed by Nickel | 2026-12-11 |  | A/B | top-hit check of a source listed in references.md (or noted as a lead) (top hit + abstract) |
| 259 | OpenAlex | Application of the ReaxFF Reactive Force Field to Reactive Dynamics of Hydrocarbon Chemisorption and Decomposition | 2026-12-11 |  | A/B | top-hit check of a source listed in references.md (or noted as a lead) (top hit + abstract) |
| 260 | Crossref | Shibuta Maruyama formation process single-walled carbon nanotubes CCVD method molecular dynamics 2003 | 2026-12-11 05:46 | 650203 | A/B | bibliographic check of a source in references.md |
| 261 | OpenAlex | work 10.1016/j.apsusc.2016.06.027 | 2026-12-11 05:46 | 1 | A/B | cited in references.md |
| 262 | Crossref | Neyts van Duin Bogaerts changing chirality during single-walled carbon nanotube growth reactive molecular dynamics Monte Carlo | 2026-12-11 05:46 | 59896 | A/B | bibliographic check of a source in references.md |
| 263 | Crossref | Page Ohta Irle Morokuma mechanisms single-walled carbon nanotube nucleation growth healing QM/MD Accounts of Chemical Research | 2026-12-11 05:46 | 56931 | A/B | bibliographic check of a source in references.md |
| 264 | Crossref | Nielson van Duin Oxgaard Deng Goddard ReaxFF transition metal catalyzed reactions carbon nanotubes | 2026-12-11 05:47 | 320611 | A/B | bibliographic check of a source in references.md |
| 265 | OpenAlex | work W4396888077 | 2026-12-11 05:47 | 1 | A/B | bibliographic lookup by OpenAlex id (source in references.md) |
| 266 | OpenAlex | work 10.1038/s41598-020-60416-5 | 2026-12-11 05:47 | 1 | A/B | cited in references.md |
| 267 | OpenAlex | work 10.1021/acs.jpcc.5b03338 | 2026-12-11 05:47 | 0 | A/B | lookup only, not cited (status 404) |
| 268 | OpenAlex | work 10.1021/jp510274e | 2026-12-11 05:47 | 1 | A/B | cited in references.md |
| 269 | Europe PMC REST | DOI:"10.1038/s41598-020-60416-5" | 2026-12-11 | 0 | A/B | cited in references.md |
| 270 | Europe PMC REST | DOI:"10.1038/s41598-024-56244-6" | 2026-12-11 | 0 | A/B | cited in references.md |
| 271 | OpenAlex | biblio batch for section C sources (16 DOIs) | 2026-12-11 05:47 | 16 | C | see the annotated section C table |
| 272 | OpenAlex | work 10.1063/1.5026691 | 2026-12-11 05:49 | 1 | A/B | cited in references.md |
| 273 | OpenAlex | ethylene adsorption iron surface di-sigma pi bonded DFT Fe(110) Fe(100) [filter=is_oa:true] | 2026-12-11 05:49 |  | C | see the annotated section C table |
| 274 | OSTI | Sorescu hydrogen Fe(100) adsorption diffusion bulk first principles | 2026-12-11 05:49 | 8 | C | see the annotated section C table |
| 275 | OpenAlex | work 10.1021/acs.jpcc.9b02394 | 2026-12-11 05:51 | 1 | A/B | cited in references.md |
| 276 | OpenAlex | work 10.1021/acs.langmuir.8b03170 | 2026-12-11 05:51 | 1 | A/B | cited in references.md |
| 277 | OpenAlex | work 10.1021/acs.jpcc.9b05068 | 2026-12-11 05:51 | 1 | A/B | cited in references.md |
| 278 | OpenAlex | work 10.1021/acs.jpcc.5b02324 | 2026-12-11 05:51 | 0 | A/B | lookup only, not cited (status 404) |
| 279 | OpenAlex | hydrogen diffusivity alpha iron activation energy lattice diffusion Kiuchi McLellan | 2026-12-11 05:52 |  | D | see the annotated section D table |
| 280 | SemanticScholar | ethylene dehydrogenation Fe(100) DFT vinyl barrier | 2026-12-11 05:53 |  | C | see the annotated section C table (status 429) |
| 281 | OpenAlex | work 10.1039/C9CP00354A | 2026-12-11 05:55 | 1 | A/B | cited in references.md |
| 282 | OpenAlex | work 10.1039/c8nh00323h | 2026-12-11 05:55 | 1 | A/B | cited in references.md |
| 283 | OpenAlex | work 10.1007/s12274-009-9078-8 | 2026-12-11 05:55 | 1 | A/B | cited in references.md |
| 284 | OpenAlex | work 10.1038/npjcompumats.2015.11 | 2026-12-11 05:55 | 1 | A/B | cited in references.md |
| 285 | OpenAlex | work 10.1016/j.carbon.2020.09.059 | 2026-12-11 05:55 | 1 | A/B | cited in references.md |
| 286 | OpenAlex | work 10.1021/ja204023c | 2026-12-11 05:55 | 1 | A/B | cited in references.md |
| 287 | Crossref | Ding Rosen Bolton Dependence of SWNT growth mechanism on temperature and catalyst particle size bulk versus surface diffusion Carbon 2005 | 2026-12-11 05:55 | 35254 | A/B | bibliographic check of a source in references.md |
| 288 | Crossref | Chiang Sankaran 2007 Applied Physics Letters microplasma nanoparticles carbon nanotube growth | 2026-12-11 05:58 | 1289943 | D | see the annotated section D table |
| 289 | OpenAlex | Domino Effect of Catalysis Coherence between Reaction Network and Catalyst Restructuring Accelerating Surface Carburization | 2026-12-11 |  | A/B | top-hit check of a source listed in references.md (or noted as a lead) (top hit + abstract) |
| 290 | OpenAlex | Exposure-Consistent Hydrogen Boundary Conditions Derived from Reactive Molecular Dynamics of Methane Decomposition | 2026-12-11 |  | A/B | top-hit check of a source listed in references.md (or noted as a lead) (top hit + abstract) |
| 291 | OpenAlex | Interfacial evolution in single-walled carbon nanotube catalysis: A review of thermo-kinetic mechanisms | 2026-12-11 |  | A/B | top-hit check of a source listed in references.md (or noted as a lead) (top hit + abstract) |
| 292 | OpenAlex | Sulfur-Induced Shape Compliance Modulates Fe Catalyst Agglomeration in Carbon Nanotube Growth | 2026-12-11 |  | A/B | top-hit check of a source listed in references.md (or noted as a lead) (top hit + abstract) |
| 293 | OpenAlex | Active species in carbon nanotube nucleation from acetylene: Insights from nanoreactor molecular dynamics | 2026-12-11 |  | A/B | top-hit check of a source listed in references.md (or noted as a lead) (top hit + abstract) |
| 294 | OpenAlex | Effects of strain and defects on hydrogen diffusion and trapping in alpha-iron using a developed Fe-H reactive force field | 2026-12-11 |  | A/B | top-hit check of a source listed in references.md (or noted as a lead) (top hit + abstract) |
| 295 | OpenAlex | Domino Effect of Catalysis Coherence Reaction Network Catalyst Restructuring Surface Carburization | 2026-12-11 05:59 |  | A/B | top-hit check of a source listed in references.md (or noted as a lead) (top hit + abstract (re-check for sources.md)) |
| 296 | OpenAlex | Exposure-Consistent Hydrogen Boundary Conditions Reactive Molecular Dynamics Methane Decomposition | 2026-12-11 05:59 |  | A/B | top-hit check of a source listed in references.md (or noted as a lead) (top hit + abstract (re-check for sources.md)) |
| 297 | OpenAlex | Active species in carbon nanotube nucleation from acetylene nanoreactor molecular dynamics | 2026-12-11 05:59 |  | A/B | top-hit check of a source listed in references.md (or noted as a lead) (top hit + abstract (re-check for sources.md)) |
| 298 | OpenAlex | Effects of strain and defects on hydrogen diffusion and trapping in alpha-iron Fe-H reactive force field | 2026-12-11 05:59 |  | A/B | top-hit check of a source listed in references.md (or noted as a lead) (top hit + abstract (re-check for sources.md)) |
| 299 | OpenAlex | Sulfur-Induced Shape Compliance Modulates Fe Catalyst Agglomeration Carbon Nanotube Growth | 2026-12-11 05:59 |  | A/B | top-hit check of a source listed in references.md (or noted as a lead) (top hit + abstract (re-check for sources.md)) |

## 2. Section C annotated queries (reference values)

All queries ran on 2026-12-11 (UTC) from the runner with the User-Agent "run8-lit-survey/0.1 (scholarly literature survey script; python-requests)". Hit counts come from `/tmp/run8-lit/parts/querylog.jsonl` (written automatically by `scripts/lit.py`; OSTI, HAL and the OpenAlex biblio batch were logged by inline scripts). OpenAlex relevance search counts are total matches, so large numbers mean "broad", not "relevant".

| # | Engine | Query | Time | Hits | Kept |
|---|---|---|---|---|---|
| 1 | OpenAlex work | 10.1103/PhysRevB.67.214103 (Jiang & Carter 2003) | 05:30 | 1 | abstract: 0.74 eV solution, 0.86 eV barrier, expt 0.87 eV; not OA |
| 2 | OpenAlex work | 10.1103/PhysRevB.70.064102 (Jiang & Carter 2004) | 05:30 | 1 | abstract only (qualitative) |
| 3 | OpenAlex work | 10.1103/PhysRevB.69.144112 (Domain et al. 2004) | 05:30 | 1 | HAL record without file; abstract has no numbers |
| 4 | OpenAlex work | 10.1103/PhysRevB.78.165115 (Hepburn & Ackland 2008) | 05:30 | 1 | not OA |
| 5 | OpenAlex work | 10.1103/PhysRevB.79.144107 (Henriksson & Nordlund 2009) | 05:30 | 1 | KTH DiVA record only |
| 6 | OpenAlex work | 10.1103/PhysRevB.89.094102 (Liyanage et al. 2014) | 05:30 | 1 | arXiv 1202.3068 -> downloaded, Tables II and IV used |
| 7 | OpenAlex work | 10.1103/PhysRevB.73.155420 (Sorescu 2006) | 05:30 | 1 | not OA |
| 8 | arXiv | au:Ackland AND ti:carbon AND ti:iron | 05:31 | 1 | Hepburn et al. 2013 (1301.5317) -> downloaded later |
| 9 | arXiv | ti:cementite OR (ti:carbon AND ti:"alpha-Fe") | 05:31 | 9 | confirmed Liyanage arXiv; nothing else used |
| 10 | OpenAlex | Carbon atom adsorption on and diffusion into Fe(110) and Fe(100) from first principles | 05:32 | 25519 | correct citation PRB 71, 045402 (2005); Xu et al. 2017 (Fe(110) adsorption) |
| 11 | OpenAlex | Adsorption and diffusion energetics of hydrogen atoms on Fe(110) from first principles | 05:32 | 9907 | Jiang & Carter Surf. Sci. 547, 85 (metadata); Chohan 2016 |
| 12 | HAL API | title_t:"foreign interstitial atom" AND authFullName_t:Domain | 05:32 | 1 | hal-01828685, no file |
| 13 | HAL API | authFullName_t:Becquart AND title_t:carbon AND title_t:Fe | 05:32 | 5 | nothing with a file on topic |
| 14 | OSTI API | "Atomic and molecular adsorption on Fe(110)" | 05:32 | 10 | OSTI 1398766 (Xu 2017 AM) and 1992570 (C on Fe(100), 2023) -> downloaded |
| 15 | OSTI API | Sorescu CHx Fe(100) adsorption hydrogenation | 05:32 | 7 | Sorescu 2006 record 938587 has no full text |
| 16 | OSTI API | Sorescu Fe(100) first-principles | 05:32 | 10 | nothing new |
| 17 | Crossref | Jiang Carter, filter Surface Science ISSN, 2005 | 05:32 | 6 | Surf. Sci. 583, 60 = H2S on Fe(110) (citation correction) |
| 18 | OpenAlex work | 10.1103/PhysRevB.71.045402 and repeats of 1-3 (abstracts) | 05:34 | 1 each | abstract numbers 1.18/1.47 eV |
| 19 | OpenAlex | ethylene adsorption Fe(110) density functional theory | 05:34 | 19108 | Orban & Holtzl 2024 |
| 20 | OpenAlex | acetylene ethylene adsorption dehydrogenation Fe(100) DFT | 05:34 | 845 | Orban 2024 again |
| 21 | OpenAlex | C2H4 dehydrogenation C-C bond scission iron surface first principles | 05:34 | 80 | nothing on Fe |
| 22 | OpenAlex | ethylene decomposition iron surface carbon nanotube growth DFT | 05:34 | 3383 | Jourdain & Bichara 2013 review (left to section D); Orban 2024 |
| 23 | OpenAlex work | 10.1021/acs.inorgchem.4c01830 (Orban 2024) | 05:34 | 1 | PMC copy PMC11270998 |
| 24 | Semantic Scholar | ethylene adsorption Fe(110) DFT | 05:35 | - | HTTP 429 (rate limited); not retried |
| 25 | Semantic Scholar | acetylene adsorption decomposition Fe(100) density functional | 05:35 | 1033 | nothing relevant |
| 26 | Crossref | ethylene acetylene Fe(110) adsorption density functional | 05:35 | 2617575 | Erley 1982; Bhattacharya 1987 (metadata) |
| 27 | Crossref | C2H2 C2H4 adsorption Fe(100) first-principles | 05:35 | 2877086 | Hung & Bernasek 1995; Yoshida & Somorjai 1978 (metadata) |
| 28 | Crossref | ethylene Fe(111) Fe(110) chemisorption decomposition | 05:35 | 1985452 | Brucker & Rhodin 1977 (metadata) |
| 29 | OpenAlex | surface chemistry of the C2Hx adsorbate series on Fe(100) first-principles | 05:36 | 14 | Govender et al. 2013 (MDPI) -> downloaded PDF and HTML |
| 30 | OpenAlex | formation and reactivity of C2 hydrocarbon species on the Fe(100) surface | 05:36 | 10047 | not found directly (found by Crossref, row 47) |
| 31 | OpenAlex | C2Hx species Fe(110) density functional coupling dehydrogenation | 05:36 | 16 | Govender again; nothing on Fe(110) |
| 32 | arXiv | ti:"machine-learning interatomic potential" AND ti:iron AND au:Dragoni | 05:37 | 1 | 1706.10229 -> downloaded, Tables III-IV |
| 33 | arXiv | ti:"cohesion energetics of carbon allotropes" | 05:37 | 1 | 1401.0105 -> downloaded, Table I |
| 34 | arXiv | abs:hydrogen AND abs:"bcc iron" AND abs:"solution energy" | 05:37 | 1 | Du, Rogal, Drautz 1206.2314 -> downloaded |
| 35 | arXiv | abs:carbon AND abs:"alpha-iron" AND abs:"first-principles" AND abs:interstitial | 05:37 | 0 | - |
| 36 | arXiv | ti:"interaction of H interstitials with grain boundaries" | 05:38 | 0 | - |
| 37 | OpenAlex | First-principles study on the interaction of H interstitials with grain boundaries in alpha- and gamma-Fe | 05:38 | 620 | Du et al. 2011 (not OA) |
| 38 | OpenAlex | hydrogen solubility diffusivity bcc iron first principles zero-point energy tetrahedral site solution enthalpy | 05:38 | 164 | Samin et al. 2019 (OSTI 1503200) -> downloaded |
| 39 | OpenAlex work | 10.1103/PhysRevB.87.174103 (Hayward & Fu) | 05:38 | 1 | not OA |
| 40 | arXiv | ti:"Interplay between hydrogen and vacancies" | 05:38 | 0 | - |
| 41 | OpenAlex | carbon interstitial bcc iron octahedral solution energy migration barrier first principles [is_oa:true] | 05:38 | 389 | Hepburn 2013 (OA), Barouh 2015 (HAL), Kholtobina 2020 (MDPI), You 2019 (IOP) |
| 42 | OpenAlex | Many-body potential for point defect clusters in Fe-C alloys | 05:38 | 16866 | Forst 2006 (arXiv) -> downloaded; Lau 2007 (Curtin: HTML only); Kabir 2010 (MIT handle, not fetched) |
| 43 | OpenAlex | Kurz Hudson adsorption of H2 and D2 on Fe(110) | 05:43 | 6 | nothing new |
| 44 | OpenAlex work | Hung 1995, Pahlavan 2016, Erley 1982, Brucker 1977, Seip 1984 | 05:43 | 1 each | no abstracts available (metadata only) |
| 45 | OpenAlex | ethylene dehydrogenation barrier iron Fe(110) vinyl DFT | 05:43 | 329 | nothing on Fe |
| 46 | OpenAlex | ethylene C2H4 dissociation iron cluster nanoparticle DFT barrier carbon nanotube | 05:43 | 134 | nothing usable |
| 47 | Crossref | Lo Ziegler ... C2 hydrocarbon species Fe(100) | 05:43 | 260096 | doi:10.1021/jp073757m (JPCC 111, 13149) |
| 48 | Crossref | Shin ... carbon allotropes QMC | 05:43 | 1288327 | doi:10.1063/1.4867544 |
| 49 | Crossref | Kurz Hudson ... Surface Science 195 1988 | 05:43 | 470482 | doi:10.1016/0039-6028(88)90778-9 (part II, pp. 31-42) |
| 50 | Crossref | Wood ... cementite neutron | 05:43 | 335810 | doi:10.1107/S0021889803024695 |
| 51 | Crossref | Meschel Kleppa thermochemistry | 05:43 | 369788 | found a 2001 paper, not the 1997 one cited by Liyanage; DOI of the 1997 paper not confirmed |
| 52 | OpenAlex work | Sorescu 2006, Lo & Ziegler 2007 | 05:43 | 1 each | abstracts without numbers |
| 53 | Crossref | Dragoni ... bcc ferromagnetic iron | 05:46 | 630309 | doi:10.1103/PhysRevMaterials.2.013808 |
| 54 | Crossref | Du Rogal Drautz ... kinetic Monte Carlo | 05:46 | 136286 | doi:10.1103/PhysRevB.86.174110 |
| 55 | OpenAlex work | 10.1016/j.apsusc.2016.06.027 (Chohan 2016) | 05:46 | 1 | MMU e-space AM -> Figshare (download failed) |
| 56 | Figshare API | articles/32449992 | 05:47 | 1 file | download URL returned HTTP 400 |
| 57 | OpenAlex | biblio batch for 16 section C DOIs | 05:48 | 16 | volumes and pages for refs_C.md |
| 58 | OpenAlex | ethylene adsorption iron surface di-sigma pi bonded DFT Fe(110) Fe(100) [is_oa:true] | 05:49 | error | no result returned; not retried |
| 59 | OSTI API | Sorescu hydrogen Fe(100) adsorption diffusion bulk first principles | 05:49 | 8 | nothing relevant |

### Full-text downloads (all under /tmp/run8-lit/dl/C/)

| File | URL | Result |
|---|---|---|
| liyanage2014_arxiv1202.3068.pdf | https://arxiv.org/pdf/1202.3068 | 200, 12 pp. |
| zou2012_osti1081572.pdf | https://www.osti.gov/servlets/purl/1081572 | 200, 11 pp. |
| xu2017_fe110_osti1398766.pdf | https://www.osti.gov/servlets/purl/1398766 | 200, 34 pp. |
| c_fe100_lattice_gas_2023_osti1992570.pdf | https://www.osti.gov/servlets/purl/1992570 | 200 |
| orban2024_epmc.xml (+ .txt) | https://www.ebi.ac.uk/europepmc/webservices/rest/PMC11270998/fullTextXML | 200 (Europe PMC REST API) |
| (deleted) | https://pmc.ncbi.nlm.nih.gov/articles/PMC11270998/pdf/ic4c01830.pdf | 200 but a JavaScript "Preparing to download" interstitial: treated as blocked from runner |
| govender2013_molecules.pdf / .html | https://www.mdpi.com/1420-3049/18/4/3806/pdf?version=1403114638 ; https://www.mdpi.com/1420-3049/18/4/3806/htm | 200; tables are images |
| dragoni2018_arxiv1706.10229.pdf | https://arxiv.org/pdf/1706.10229v1 | 200 |
| shin2014_arxiv1401.0105.pdf | https://arxiv.org/pdf/1401.0105v2 | 200 |
| du2012_arxiv1206.2314.pdf | https://arxiv.org/pdf/1206.2314v1 | 200 |
| samin2019_osti1503200.pdf | https://www.osti.gov/servlets/purl/1503200 | 200 |
| forst2006_arxiv0512598.pdf | https://arxiv.org/pdf/cond-mat/0512598 | 200 |
| hepburn2013_arxiv1301.5317.pdf | https://arxiv.org/pdf/1301.5317v1 | 200 |
| kholtobina2020_materials.pdf | https://www.mdpi.com/1996-1944/13/10/2288/pdf?version=1590056139 | 200 |
| zhang2024_metals_h_fe110.pdf | https://www.mdpi.com/2075-4701/14/5/487/pdf?version=1713859346 | 200; read, not used (unreliable numbers) |
| (deleted) | https://espace.curtin.edu.au/bitstream/20.500.11937/4289/2/20292_downloaded_stream_280.pdf | 200 HTML landing page, not a PDF (Lau 2007) |
| - | https://cea.hal.science/cea-02383242v1/file/v20_vresub2.pdf | read timeout, twice (Barouh 2015) |
| - | https://iopscience.iop.org/article/10.1088/1674-1056/ab3a8f/pdf | 403: blocked from runner (You 2019) |
| (deleted) | https://e-space.mmu.ac.uk/618762/1/...ChohanMeleroKoehler_ApplSurfSci.pdf | redirected to a repository HTML page |
| - | https://ndownloader.figshare.com/files/65013486 | HTTP 400 (Chohan 2016) |

### Blocked or not obtainable from the runner (open in a browser later)

- https://iopscience.iop.org/article/10.1088/1674-1056/ab3a8f/pdf (403)
- https://pmc.ncbi.nlm.nih.gov/articles/PMC11270998/pdf/ic4c01830.pdf (JavaScript interstitial; the same text was read through Europe PMC)
- https://cea.hal.science/cea-02383242v1/file/v20_vresub2.pdf (timed out)
- https://ndownloader.figshare.com/files/65013486 (HTTP 400)
- Not OA, needed for C5 barriers: Lo & Ziegler 2007 (doi:10.1021/jp073757m); Govender 2013 Table 2 is open but an image.

### Late queries (05:52-05:53 UTC)

| # | Engine | Query | Hits | Kept |
|---|---|---|---|---|
| 60 | MDPI download | https://www.mdpi.com/1996-1944/17/4/965/pdf?version=1708424909 (Li et al. 2024 hydrogen review, Materials 17, 965) | 200 | saved li2024_materials_h_review.pdf; no alpha-Fe diffusion activation energies in text; not used |
| 61 | OpenAlex | hydrogen diffusivity alpha iron activation energy lattice diffusion Kiuchi McLellan | no response (meta missing) | not retried |
| 62 | Semantic Scholar | ethylene dehydrogenation Fe(100) DFT vinyl barrier | HTTP 429 | not retried |

## 3. Section D annotated queries (rate comparisons)

Engine | query | hits | kept
---|---|---|---
OpenAlex | abrupt self-termination of vertically aligned carbon nanotube growth | 467 | Meshot & Hart APL 2008 (10.1063/1.2889497); Bedewy JPCC 2009
OpenAlex | engineering vertically aligned carbon nanotube growth by decoupled thermal treatment of precursor and catalyst | 612 | Meshot 2009 ACS Nano (10.1021/nn900446a)
OpenAlex | in situ measurements and modeling of carbon nanotube array growth kinetics during chemical vapor deposition | 8628 | Puretzky 2005 (10.1007/s00339-005-3256-7)
OpenAlex | growth dynamics of vertically aligned single-walled carbon nanotubes from in situ measurements | 6482 | Einarsson 2008 (arXiv 0708.1682, downloaded)
OpenAlex | CVD growth of carbon nanotube bundle arrays Bronikowski | 394 | nothing (wrong hits)
Crossref | Bronikowski CVD growth of carbon nanotube bundle arrays Carbon 2006 | 5572845 | Bronikowski Carbon 2006 DOI 10.1016/j.carbon.2006.03.022
OpenAlex | growth kinetics of vertically aligned carbon nanotube arrays in clean oxygen-free conditions | 5211 | In 2011 (10.1021/nn2028715)
OpenAlex | mechanism and kinetics of growth termination in controlled CVD growth of multiwall carbon nanotube arrays | 443 | Stadermann 2009 (10.1021/nl803277g); Jourdain & Bichara 2013 HAL link
OpenAlex | diffusion- and reaction-limited growth of carbon nanotube forests | 5854 | Wirth 2009 (10.1021/nn900613e)
OpenAlex | surface diffusion: the low activation energy path for nanotube growth | 30381 | Hofmann 2005 PRL
OpenAlex | current understanding of the growth of carbon nanotubes in catalytic chemical vapour deposition | 6155 | Jourdain & Bichara 2013 (HAL PDF timed out twice)
OSTI (q=) | carbon nanotube array growth kinetics in situ Puretzky | 71 | nothing relevant
OSTI (q=) | vertically aligned carbon nanotube growth kinetics activation energy | 1744 | nothing relevant
OSTI (title=) | four exact-title searches (In 2011, Stadermann 2009, Puretzky 2005, Puretzky 2008) | 0,0,0,1 | Puretzky 2008 Nanotechnology record 964311 (no full-text link)
OpenAlex work | 10.1063/1.2889497, 10.1021/nn900446a, 10.1007/s00339-005-3256-7, 10.1016/j.carbon.2006.03.022 | 1 each | abstracts (Meshot x2); no OA copies
Semantic Scholar paper | DOI lookups for Puretzky 2005, Bronikowski 2006, In 2011, Stadermann 2009 | 1 each | no abstracts, no OA PDFs
PubMed efetch | 22070618, 19146455, 19691287 | 3 | abstracts of In 2011, Stadermann 2009, Meshot 2009
OpenAlex work | 10.1103/physrevlett.95.036101 | 1 | Hofmann 2005 abstract (0.23-0.4 eV PECVD)
OpenAlex | activation energy vertically aligned carbon nanotube forest growth ethylene iron | 669 | van de Burgt 2014 (arXiv 1401.2341, downloaded)
OpenAlex | apparent activation energy carbon nanotube growth rate Arrhenius ethylene Fe/Al2O3 | 187 | Pirard 2010 (ORBi), Philippe 2008 (HAL) noted, not used; Glerum 2025 (Apollo 503)
OpenAlex | Longer nanotubes at lower temperatures ... (Bronikowski 2007) | 21761 | 10.1021/jp071079y (abstract: 2.0 and 3.4 eV)
OpenAlex | Low temperature synthesis of vertically aligned carbon nanotubes ... (Nessim 2009) | 971 | 10.1021/nl900675d
OpenAlex | kinetic study of multi-walled carbon nanotube synthesis ... Fe-Co/Al2O3 | 1071 | Pirard 2007 (10.1016/j.carbon.2007.02.021)
OpenAlex work | 10.1021/nn900613e, 10.1021/jp071079y | 1 each | Wirth and Bronikowski 2007 abstracts
NASA NTRS API | Bronikowski carbon nanotube bundle arrays; Bronikowski ... activation energies | 2; 0 | no copy of the Carbon/JPCC papers
OpenAlex | dynamics of growing carbon nanotube interfaces probed by machine learning-enabled molecular simulations | 3483 | Hedman 2024 + arXiv 2302.09542 (downloaded)
OpenAlex | atomic scale simulation of carbon nanotube nucleation from hydrocarbon precursors | 3042 | Khalilov 2015
OpenAlex | application of the ReaxFF reactive force field to reactive dynamics of hydrocarbon chemisorption and decomposition | 267 | Mueller 2010 (10.1021/jp9089003)
OpenAlex | ReaxFF molecular dynamics ethylene acetylene decomposition iron nanoparticle carbon nanotube nucleation | 14 | Khalilov 2019 Nanoscale Horiz. (Ni); no Fe ReaxFF rate study
Europe PMC | DOI:"10.1038/ncomms10306" | 0 (status 503) | none; used UAntwerp repository copy instead
OpenAlex work | 10.1038/ncomms10306 | 1 | UAntwerp OA copy (downloaded)
OpenAlex | ReaxFF iron catalyst carbon nanotube growth molecular dynamics | 271 | Kohata 2025 NNP Fe (abstract), Khosravifard 2026 preprint (downloaded; non-reactive, not useful), Yamanaka 2024 Sci Rep (not read), Ostadhossein 2018 (not relevant to rates)
OpenAlex | quantum chemical simulations reveal acetylene-based growth mechanisms ... | 1072 | Wang/Irle 2014 (ScienceDirect manuscript 403)
OpenAlex | revealing the impact of catalyst phase transition on carbon nanotube growth by in situ Raman spectroscopy | 4129 | Rao 2013 (abstract)
OpenAlex | Bedewy carbon nanotube forest growth kinetics activation energy ethylene decomposition | 32 | Bedewy thesis (Deep Blue 403), Ubnoske 2016 (no abstract), Dee 2019
arXiv API | all:"carbon nanotube" AND all:"activation energy" AND all:growth | 4 | van de Burgt 2014 only
OpenAlex | Meshot carbon nanotube forest growth kinetics dissertation | 21 | nothing new
OpenAlex work | Ubnoske 2016, Rao 2013, Qin 2021, Ramirez 2014 | 1 each | Rao and Qin abstracts (Qin: 0.67 eV, C2H2)
Semantic Scholar search | activation energy vertically aligned carbon nanotube growth ethylene Arrhenius | 429 | rate-limited, not retried
Crossref | activation energy growth rate vertically aligned carbon nanotubes ethylene iron catalyst kinetics | 400286 | nothing new
OpenAlex | carbon nanotube growth kinetics ethylene partial pressure hydrogen water Fe catalyst lifetime activation energy in situ | 1628 | Kharlamova 2017 Beilstein review (downloaded; Table 3 is the main Ea source)
OpenAlex work | 10.1039/C5NR01125F, 10.1021/jp9089003, 10.1016/j.carbon.2014.01.020, 10.1016/j.carbon.2025.120913, 10.1016/j.carbon.2006.09.014, 10.1021/nl900675d | 1 each | abstracts (Chen/Davis 2015, Mueller 2010, Kohata 2025, Nessim 2009)
OpenAlex | dependence of SWNT growth mechanism on temperature and catalyst particle size bulk versus surface diffusion | 1376 | Ding 2005 + arXiv cond-mat/0607797 (downloaded)
OpenAlex | quantum chemical MD simulation of SWCNT cap nucleation on an iron particle | 869 | Ohta 2009; Irle 2009 Nano Res review (Springer, not fetched)
Semantic Scholar paper | DOI:10.1016/j.carbon.2014.01.020 | 1 | no abstract
Crossref | Chiang Sankaran 2007 Applied Physics Letters microplasma nanoparticles carbon nanotube growth | 1289943 | DOI 10.1063/1.2786835

### Downloads (fork D), all under /tmp/run8-lit/dl/D/

- einarsson2008.pdf (+ .txt), https://arxiv.org/pdf/0708.1682, 200
- vandeburgt2014.pdf (+ .txt), https://arxiv.org/pdf/1401.2341, 200
- hedman2023_arxiv.pdf (+ .txt), https://arxiv.org/pdf/2302.09542, 200
- khalilov2015_ua.pdf (+ .txt), https://repository.uantwerpen.be/docman/irua/968f90/129975.pdf, 200
- kharlamova2017.pdf (+ .txt), https://www.beilstein-journals.org/bjnano/content/pdf/2190-4286-8-85.pdf, 200
- ding2005_arxiv.pdf (+ .txt), https://arxiv.org/pdf/cond-mat/0607797, 200
- khosravifard2026.pdf (+ .txt), https://www.researchsquare.com/article/rs-8928967/latest.pdf, 200

### Blocked or failed (not retried; open in a browser)

- https://hal.science/hal-01067024v1/file/Review_CCVD_CNTs_for_Carbon_final.pdf (Jourdain & Bichara 2013): read timeout twice (90 s)
- https://www.nature.com/articles/s41467-024-47999-7.pdf (Hedman 2024): bot page (used arXiv instead)
- https://www.nature.com/articles/ncomms10306.pdf (Khalilov 2015): bot page (used UAntwerp copy instead)
- https://www.sciencedirect.com/science/article/am/pii/S0008622314000566 (Wang/Irle 2014 manuscript): 403
- https://pubs.rsc.org/en/content/articlepdf/2015/nr/c5nr01125f (Chen, Davis et al. 2015): 403
- https://link.springer.com/article/10.1007/s00339-005-3256-7 (Puretzky 2005 landing page): bot page
- https://deepblue.lib.umich.edu/handle/2027.42/107179 (Bedewy 2014 thesis): 403
- https://www.repository.cam.ac.uk/bitstreams/9325ca0f-7eb1-42a7-89eb-0f061a646b6f/download (Glerum 2025): 503

## 4. Downloads and fetch attempts (all files under /tmp/run8-lit/dl/ or /tmp/run8-ff/)

| # | Date (UTC) | URL | HTTP | Result | Saved as |
|---|---|---|---|---|---|
| 1 | 2026-12-11 05:30 | https://arxiv.org/pdf/1202.3068 | 200 | ok, 12 pages | /tmp/run8-lit/dl/C/liyanage2014_arxiv1202.3068.pdf |
| 2 | 2026-12-11 05:31 | https://www.osti.gov/servlets/purl/1081572 | 200 | ok, 11 pages | /tmp/run8-lit/dl/C/zou2012_osti1081572.pdf |
| 3 | 2026-12-11 05:32 | https://www.osti.gov/servlets/purl/1081572 | 200 | ok, 11 pages | /tmp/run8-lit/dl/zou2012_osti1081572.pdf |
| 4 | 2026-12-11 05:32 | https://raw.githubusercontent.com/lammps/lammps/develop/potentials/ffield.reax.Fe_O_C_H | 200 | ok | ffields/files/ffield.reax.Fe_O_C_H |
| 5 | 2026-12-11 05:32 | https://www.rsc.org/suppdata/c5/cp/c5cp06108c/c5cp06108c1.pdf | 404 | failed |  |
| 6 | 2026-12-11 05:32 | https://www.rsc.org/suppdata/c7/cp/c7cp05958b/c7cp05958b1.pdf | 404 | failed |  |
| 7 | 2026-12-11 05:32 | https://pubs.rsc.org/en/content/articlelanding/2016/cp/c5cp06108c | 403 | blocked from runner (not retried) |  |
| 8 | 2026-12-11 05:32 | https://pubs.rsc.org/en/content/articlelanding/2018/cp/c7cp05958b | 403 | blocked from runner (not retried) |  |
| 9 | 2026-12-11 05:31 | https://hal.science/hal-01067024v1/file/Review_CCVD_CNTs_for_Carbon_final.pdf |  | error: HTTPSConnectionPool(host='hal.science', port=443): Read time |  |
| 10 | 2026-12-11 05:32 | https://arxiv.org/pdf/0708.1682 | 200 | ok, 14 pages | /tmp/run8-lit/dl/D/einarsson2008.pdf |
| 11 | 2026-12-11 05:32 | https://www.scm.com/doc/ReaxFF/Included_Forcefields.html | 200 | ok | /tmp/run8-lit/dl/scm_included_forcefields.html |
| 12 | 2026-12-11 05:32 | https://www.osti.gov/servlets/purl/1398766 | 200 | ok, 34 pages | /tmp/run8-lit/dl/C/xu2017_fe110_osti1398766.pdf |
| 13 | 2026-12-11 05:33 | https://raw.githubusercontent.com/lammps/lammps/develop/potentials/FeCH_BOP_I.poly | 200 | ok | /tmp/run8-ff/lammps_FeCH_BOP/FeCH_BOP_I.poly |
| 14 | 2026-12-11 05:33 | https://raw.githubusercontent.com/lammps/lammps/develop/potentials/FeCH_BOP_II.poly | 200 | ok | /tmp/run8-ff/lammps_FeCH_BOP/FeCH_BOP_II.poly |
| 15 | 2026-12-11 05:33 | https://raw.githubusercontent.com/lammps/lammps/develop/potentials/README.reax | 200 | ok | /tmp/run8-ff/lammps_Fe_O_C_H/README.reax |
| 16 | 2026-12-11 05:33 | https://www.osti.gov/servlets/purl/1992570 | 200 | ok, 43 pages | /tmp/run8-lit/dl/C/c_fe100_lattice_gas_2023_osti1992570.pdf |
| 17 | 2026-12-11 05:35 | https://lirias.kuleuven.be/retrieve/f0caa590-95d7-4c02-b3f9-adcb8ca1ad5c | 200 | ok, 25 pages | /tmp/run8-lit/dl/ostadhossein2018_eml.pdf |
| 18 | 2026-12-11 05:35 | https://iopscience.iop.org/article/10.1088/1402-4896/aeaca2/pdf | 403 | blocked from runner (not retried) |  |
| 19 | 2026-12-11 05:35 | https://www.nature.com/articles/npjcompumats201511.pdf | 200 | ok | /tmp/run8-lit/dl/senftle2016_npj.pdf |
| 20 | 2026-12-11 05:35 | https://pubs.acs.org/doi/pdf/10.1021/acs.jpca.3c06646 | 403 | blocked from runner (not retried) |  |
| 21 | 2026-12-11 05:35 | https://pmc.ncbi.nlm.nih.gov/articles/PMC11270998/pdf/ic4c01830.pdf | 200 | ok | /tmp/run8-lit/dl/C/orban2024_pmc11270998.pdf |
| 22 | 2026-12-11 05:35 | https://www.ebi.ac.uk/europepmc/webservices/rest/PMC11270998/fullTextXML | 200 | ok | /tmp/run8-lit/dl/C/orban2024_epmc.xml |
| 23 | 2026-12-11 05:36 | https://arxiv.org/pdf/2302.09542 | 200 | ok, 16 pages | /tmp/run8-lit/dl/hedman2023_arxiv.pdf |
| 24 | 2026-12-11 05:36 | https://arxiv.org/pdf/cond-mat/0607800 | 200 | ok, 15 pages | /tmp/run8-lit/dl/ding2004_jcp_arxiv.pdf |
| 25 | 2026-12-11 05:36 | https://www.sciencedirect.com/science/article/am/pii/S0008622314000566 | 403 | blocked from runner (not retried) |  |
| 26 | 2026-12-11 05:36 | https://link.springer.com/content/pdf/10.1007/s12274-009-9078-8.pdf | 200 | ok | /tmp/run8-lit/dl/irle2009_nanores.pdf |
| 27 | 2026-12-11 05:36 | https://doi.org/10.4186/ej.2013.17.5.19 | 200 | ok | /tmp/run8-lit/dl/nishi2013_ej.html |
| 28 | 2026-12-11 05:34 | https://hal.science/hal-01067024v1/file/Review_CCVD_CNTs_for_Carbon_final.pdf |  | error: HTTPSConnectionPool(host='hal.science', port=443): Read time |  |
| 29 | 2026-12-11 05:36 | https://www.mdpi.com/1420-3049/18/4/3806/pdf?version=1403114638 | 200 | ok, 19 pages | /tmp/run8-lit/dl/C/govender2013_molecules.pdf |
| 30 | 2026-12-11 05:36 | https://repository.uantwerpen.be/docstore/d:irua:2577 | 200 | ok, 30 pages | /tmp/run8-lit/dl/fukuhara2020_carbon.pdf |
| 31 | 2026-12-11 05:36 | https://www.mdpi.com/1420-3049/18/4/3806/htm | 200 | ok | /tmp/run8-lit/dl/C/govender2013_molecules.html |
| 32 | 2026-12-11 05:36 | https://arxiv.org/pdf/1401.2341 | 200 | ok, 12 pages | /tmp/run8-lit/dl/D/vandeburgt2014.pdf |
| 33 |  | https://www.nature.com/articles/npjcompumats201511.pdf |  | blocked from runner (not retried); JS client-challenge page (bot check) = blocked from runner |  |
| 34 |  | https://link.springer.com/content/pdf/10.1007/s12274-009-9078-8.pdf |  | blocked from runner (not retried); JS client-challenge page (bot check) = blocked from runner |  |
| 35 | 2026-12-11 05:37 | https://arxiv.org/pdf/1706.10229v1 | 200 | ok, 19 pages | /tmp/run8-lit/dl/C/dragoni2018_arxiv1706.10229.pdf |
| 36 | 2026-12-11 05:37 | https://arxiv.org/pdf/1401.0105v2 | 200 | ok, 18 pages | /tmp/run8-lit/dl/C/shin2014_arxiv1401.0105.pdf |
| 37 | 2026-12-11 05:37 | https://arxiv.org/pdf/1206.2314v1 | 200 | ok, 13 pages | /tmp/run8-lit/dl/C/du2012_arxiv1206.2314.pdf |
| 38 | 2026-12-11 05:37 | https://www.nature.com/articles/s41467-024-47999-7.pdf | 200 | blocked from runner (not retried) |  |
| 39 | 2026-12-11 05:37 | https://doi.org/10.1021/acs.jpcc.0c09001.s001 | 403 | blocked from runner (not retried) |  |
| 40 | 2026-12-11 05:37 | https://www.nature.com/articles/ncomms10306.pdf | 200 | blocked from runner (not retried) |  |
| 41 | 2026-12-11 05:37 | https://arxiv.org/pdf/2302.09542 | 200 | ok, 16 pages | /tmp/run8-lit/dl/D/hedman2023_arxiv.pdf |
| 42 | 2026-12-11 05:38 | https://repository.uantwerpen.be/docman/irua/968f90/129975.pdf | 200 | ok, 7 pages | /tmp/run8-lit/dl/D/khalilov2015_ua.pdf |
| 43 | 2026-12-11 05:38 | https://www.osti.gov/servlets/purl/1503200 | 200 | ok, 40 pages | /tmp/run8-lit/dl/C/samin2019_osti1503200.pdf |
| 44 | 2026-12-11 05:38 | https://www.repository.cam.ac.uk/bitstreams/9325ca0f-7eb1-42a7-89eb-0f061a646b6f/download | 503 | failed |  |
| 45 | 2026-12-11 05:38 | https://www.sciencedirect.com/science/article/am/pii/S0008622314000566 | 403 | blocked from runner (not retried) |  |
| 46 | 2026-12-11 05:38 | https://www.researchsquare.com/article/rs-8928967/latest.pdf | 200 | ok, 17 pages | /tmp/run8-lit/dl/D/khosravifard2026.pdf |
| 47 | 2026-12-11 05:39 | https://arxiv.org/pdf/cond-mat/0512598 | 200 | ok, 5 pages | /tmp/run8-lit/dl/C/forst2006_arxiv0512598.pdf |
| 48 | 2026-12-11 05:39 | https://espace.curtin.edu.au/bitstream/20.500.11937/4289/2/20292_downloaded_stream_280.pdf | 200 | ok | /tmp/run8-lit/dl/C/lau2007_curtin.pdf |
| 49 | 2026-12-11 05:40 | https://link.springer.com/article/10.1007/s11244-012-9796-0 | 200 | blocked from runner (not retried) |  |
| 50 | 2026-12-11 05:40 | https://link.springer.com/article/10.1007/s11837-012-0463-5 | 200 | blocked from runner (not retried) |  |
| 51 | 2026-12-11 05:40 | https://zenodo.org/api/records/10215578/files/README.md/content | 200 | ok | /tmp/run8-ff/deepcnt22_zenodo10215578/README.md |
| 52 | 2026-12-11 05:40 | https://zenodo.org/api/records/10215578/files/lammps.zip/content | 200 | ok | /tmp/run8-ff/deepcnt22_zenodo10215578/lammps.zip |
| 53 | 2026-12-11 05:40 | https://zenodo.org/api/records/10215578/files/deepcnt-22.pb/content | 200 | ok | /tmp/run8-ff/deepcnt22_zenodo10215578/deepcnt-22.pb |
| 54 | 2026-12-11 05:40 | https://zenodo.org/api/records/10215578/files/vasp.zip/content | 200 | ok | /tmp/run8-ff/deepcnt22_zenodo10215578/vasp.zip |
| 55 | 2026-12-11 05:40 | https://zenodo.org/api/records/10215578/files/deepmd.zip/content | 200 | ok | /tmp/run8-ff/deepcnt22_zenodo10215578/deepmd.zip |
| 56 | 2026-12-11 05:39 | https://cea.hal.science/cea-02383242v1/file/v20_vresub2.pdf |  | error: HTTPSConnectionPool(host='cea.hal.science', port=443): Read  |  |
| 57 | 2026-12-11 05:40 | https://www.beilstein-journals.org/bjnano/content/pdf/2190-4286-8-85.pdf | 200 | ok, 31 pages | /tmp/run8-lit/dl/D/kharlamova2017.pdf |
| 58 | 2026-12-11 05:41 | https://pubs.rsc.org/en/content/articlepdf/2015/nr/c5nr01125f | 403 | blocked from runner (not retried) |  |
| 59 | 2026-12-11 05:41 | https://link.springer.com/article/10.1007/s00339-005-3256-7 | 200 | blocked from runner (not retried) |  |
| 60 | 2026-12-11 05:41 | https://arxiv.org/pdf/cond-mat/0607797 | 200 | ok, 8 pages | /tmp/run8-lit/dl/D/ding2005_arxiv.pdf |
| 61 | 2026-12-11 05:40 | https://cea.hal.science/cea-02383242v1/file/v20_vresub2.pdf |  | error: HTTPSConnectionPool(host='cea.hal.science', port=443): Read  |  |
| 62 | 2026-12-11 05:42 | https://www.jstage.jst.go.jp/article/tanso1949/2004/213/2004_213_158/_pdf | 200 | ok, 8 pages | /tmp/run8-lit/dl/maruyama_shibuta2004_tanso.pdf |
| 63 | 2026-12-11 05:42 | https://repository.uantwerpen.be/docman/irua/197df8/159658_2020_01_03.pdf | 200 | ok, 22 pages | /tmp/run8-lit/dl/khalilov2019_nh.pdf |
| 64 | 2026-12-11 05:42 | https://www.mdpi.com/2075-4701/14/5/487/pdf?version=1713859346 | 200 | ok, 12 pages | /tmp/run8-lit/dl/C/zhang2024_metals_h_fe110.pdf |
| 65 | 2026-12-11 05:42 | https://iopscience.iop.org/article/10.1088/1674-1056/ab3a8f/pdf | 403 | blocked from runner (not retried) |  |
| 66 | 2026-12-11 05:42 | https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4868544 | 403 | blocked from runner (not retried) |  |
| 67 | 2026-12-11 05:43 | https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4429490 | 403 | blocked from runner (not retried) |  |
| 68 | 2026-12-11 05:43 | https://arxiv.org/pdf/1301.5317v1 | 200 | ok, 29 pages | /tmp/run8-lit/dl/C/hepburn2013_arxiv1301.5317.pdf |
| 69 | 2026-12-11 05:43 | https://www.osti.gov/servlets/purl/1608747 | 404 | failed |  |
| 70 | 2026-12-11 05:43 | https://www.osti.gov/servlets/purl/3028477 | 200 | ok, 19 pages | /tmp/run8-lit/dl/smtd2026_fe_cnt_osti3028477.pdf |
| 71 | 2026-12-11 05:45 | https://static-content.springer.com/esm/art%3A10.1007%2Fs11837-012-0463-5/MediaObjects/11837_2012_463_MOESM1_ESM.pdf | 403 | blocked from runner (not retried) |  |
| 72 | 2026-12-11 05:45 | https://static-content.springer.com/esm/art%3A10.1007%2Fs11244-012-9796-0/MediaObjects/11244_2012_9796_MOESM1_ESM.pdf | 403 | blocked from runner (not retried) |  |
| 73 | 2026-12-11 05:45 | https://escholarship.org/content/qt217385fr/qt217385fr.pdf | 202 | ok | /tmp/run8-lit/dl/khajeh2019_escholarship.pdf |
| 74 | 2026-12-11 05:45 | https://umontreal.scholaris.ca/bitstreams/66df3442-4c3f-4116-8b2f-812b3f2ec99c/download | 200 | ok, 8 pages | /tmp/run8-lit/dl/bentria2021_apsusc_udem.pdf |
| 75 | 2026-12-11 05:45 | https://ndownloader.figshare.com/files/42706828 | 200 | ok | /tmp/run8-ff/bentria2021_extended_reaxff/bentria2021_mmc1.docx |
| 76 | 2026-12-11 05:46 | https://digitalcommons.mtu.edu/cgi/viewcontent.cgi?article=1644&context=etds | 403 | blocked from runner (not retried) |  |
| 77 | 2026-12-11 05:46 | https://www.mdpi.com/1996-1944/13/10/2288/pdf?version=1590056139 | 200 | ok, 23 pages | /tmp/run8-lit/dl/C/kholtobina2020_materials.pdf |
| 78 | 2026-12-11 05:47 | https://e-space.mmu.ac.uk/618762/1/C%3A%5CUsers%5C55127940%5CSven%5CChemie%5CPublications%5C6%20ApplSurfSci%20Fe-H%5CApplSurfSci%5CRevision%5CChohanMeleroKoehler_ApplSurfSci.pdf | 200 | ok | /tmp/run8-lit/dl/C/chohan2016_mmu.pdf |
| 79 | 2026-12-11 05:47 | https://ndownloader.figshare.com/files/65013486 | 400 | failed |  |
| 80 | 2026-12-11 05:48 | https://pubs.acs.org/doi/suppl/10.1021/jp101332k/suppl_file/jp101332k_si_001.pdf | 403 | blocked from runner (not retried) |  |
| 81 | 2026-12-11 05:49 | http://kiff.vfab.org/ |  | error: HTTPConnectionPool(host='kiff.vfab.org', port=80): Max retri |  |
| 82 | 2026-12-11 05:49 | https://pure.tue.nl/ws/portalfiles/portal/295803135/MCE_afstudeerverslag_Koen_Jongejan_0905695_.pdf | 200 | ok, 82 pages | /tmp/run8-lit/dl/jongejan2021_tue_msc.pdf |
| 83 | 2026-12-11 05:50 | https://www.osti.gov/servlets/purl/1265324 | 200 | ok, 10 pages | /tmp/run8-lit/dl/srinivasan2015_c2013_osti1265324.pdf |
| 84 | 2026-12-11 05:52 | https://www.mdpi.com/1996-1944/17/4/965/pdf?version=1708424909 | 200 | ok, 42 pages | /tmp/run8-lit/dl/C/li2024_materials_h_review.pdf |
