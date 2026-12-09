# Query log for `references.md`

All queries were run on 2026-12-09 from the GitHub runner, with a generic User-Agent and no email. There
were no sign-ins and no shadow libraries. Downloads went to `/tmp` only; nothing was mirrored into this
repo. Edison was not used for this file; it is run separately under [`edison/`](edison/).

The checks ran in three threads:

- Groups B, C, D and the summary verdicts: the main literature thread.
- Groups A and F: a helper thread.
- Groups E and G: a second helper thread.

Several BYU ScholarsArchive theses return a Cloudflare 403 to the runner. The second helper fetched them
through the lab's blocked-site-search route: a real browser over the lab Pi tunnel, one PDF at a time,
with no identifiers printed. RSC and AIP pages stayed blocked on that route as well.

"Hits" is the engine's reported total. For Crossref `query.bibliographic` this is a relevance-ranked
count of everything that partly matches. Only the top hits were checked, and each target was confirmed
by title, authors, journal, volume and pages.

## B, C, D (main thread)

| engine | query | date | hits |
|---|---|---|---|
| Crossref works/DOI | 10.1021/jp9035056; 10.1021/jp9089003; 10.1021/ja204023c; 10.1021/nn102095y; 10.1038/ncomms10306; 10.1103/PhysRevLett.100.056105; 10.1021/ar100064g; 10.1021/jp046645t; 10.1038/s41467-024-47999-7; 10.1007/s11244-012-9796-0 | 2026-12-09 | 1 each |
| Crossref works/DOI | 10.1016/j.cplett.2003.10.075 (guessed for Shibuta 2003) | 2026-12-09 | 1, wrong paper (azulene spectroscopy) |
| Crossref works/DOI | 10.1039/C5CP06108A (guessed for Islam 2016) | 2026-12-09 | 0 (404) |
| Crossref query.bibliographic | Shibuta Maruyama molecular dynamics simulation formation process single-walled carbon nanotubes CCVD Chemical Physics Letters 2003 | 2026-12-09 | 297217 (top: 10.1016/j.cplett.2003.10.080) |
| Crossref query.bibliographic | Islam Zou van Duin Raman interactions of hydrogen with iron and iron carbide interfaces ReaxFF PCCP 2016 | 2026-12-09 | 604423 (top: 10.1039/c5cp06108c) |
| Crossref query.bibliographic | Maschmann integrated simulation of active carbon nanotube forest growth and mechanical compression Carbon 2015 | 2026-12-09 | 1413416 (top: 10.1016/j.carbon.2015.01.013) |
| Crossref query.bibliographic | Hajilounezhad Ajiboye Maschmann evaluating the forces generated during carbon nanotube forest growth self-assembly Materialia | 2026-12-09 | 300518 (top: 10.1016/j.mtla.2019.100371; also found Surya et al. 2024) |
| Crossref query.bibliographic | Hajilounezhad predicting carbon nanotube forest attributes mechanical properties simulated images deep learning npj | 2026-12-09 | 868803 |
| Crossref query.bibliographic | Volkov Zhigilei mesoscopic interaction potential carbon nanotubes arbitrary length orientation | 2026-12-09 | 127207 |
| Crossref query.bibliographic | Wittmaack Banna Volkov Zhigilei mesoscopic modeling structural self-organization vertically aligned carbon nanotube | 2026-12-09 | 170512 (also found Wittmaack 2019, Carbon 143) |
| Crossref query.bibliographic | Wittmaack Volkov Zhigilei mesoscopic modeling uniaxial compression recovery vertically aligned carbon nanotube forests | 2026-12-09 | 103417 |
| Crossref query.bibliographic | Bedewy Hart mechanical coupling limits the density and quality of self-organized carbon nanotube growth | 2026-12-09 | 257852 (also found Bedewy 2012, Carbon 50) |
| Crossref query.bibliographic | Torabi Radhakrishnan Mesarovic collective buckling CNT turfs | 2026-12-09 | 204428 |
| Crossref query.bibliographic | Fraternali Blesgen Amendola Daraio multiscale mass-spring models of carbon nanotube foams | 2026-12-09 | 83588 |
| Crossref works/DOI | 10.1016/j.jmps.2010.09.012 (guessed for Fraternali 2011) | 2026-12-09 | 1, wrong paper (bone mechanics) |
| Crossref works/DOI + OpenAlex | the B, C, D DOIs in `references.md` (Shibuta, Islam, Maschmann, Hajilounezhad x2, Volkov, Wittmaack x2, Bedewy-Hart, Torabi, Hutchens, Qi, Cao, Pathak x2) | 2026-12-09 | 1 each |
| OpenAlex works/doi (abstract_inverted_index) | 19 closed papers in groups B, C, D | 2026-12-09 | 8 abstracts; Elsevier ones mostly missing |
| Semantic Scholar paper/batch (abstract, tldr) | 11 Elsevier and ACS DOIs | 2026-12-09 | first call 429; retry gave 2 abstracts (Materialia 2019, CST 2018) |
| OpenAlex works?search | mechanical properties of carbon nanotubes and vertically aligned carbon nanotube forests using nanoindentation | 2026-12-09 | 294 (no open copy of Qi 2003) |
| OpenAlex works?search | Analysis of uniaxial compression of vertically aligned carbon nanotubes Hutchens Needleman Greer | 2026-12-09 | 22 (no open copy) |
| Crossref query.bibliographic | Bedewy Meshot Reinker Hart population growth dynamics of carbon nanotubes ACS Nano 2011 | 2026-12-09 | 395598 (top: 10.1021/nn203144f) |
| Crossref query.bibliographic | Zhong growth of ultrahigh density single-walled carbon nanotube forests by improved catalyst design ACS Nano 2012 | 2026-12-09 | 63308 (top: 10.1021/nn203035x) |
| Crossref works/DOI | 10.1021/nn204756h (guessed for Zhong 2012) | 2026-12-09 | 0 (404) |
| Full text (publisher OA) | nature.com PDFs: Hedman 2024, Khalilov 2015, Hajilounezhad 2021 | 2026-12-09 | 3 read |
| Full text (arXiv) | arXiv:0712.0748 (Amara 2008) | 2026-12-09 | 1 read |
| Full text (repository) | Aston eprint 38561 (Pathak 2009); OSTI purl 1081572 (Zou 2012) | 2026-12-09 | 2 read |
| ScienceDirect accepted manuscript | S0266353817330683 (Wittmaack 2018 CST) | 2026-12-09 | 0 (403) |
| Cambridge publications page | 335377 (Qi 2003) | 2026-12-09 | 0 (unreachable) |
| MIT DSpace handle | 1721.1/32820 (related nanoindentation model) | 2026-12-09 | 0 (429) |
| GitHub API contents | lammps/lammps `potentials/` (develop) | 2026-12-09 | 275 files; 11 `ffield.reax.*` |
| GitHub API contents | lammps/lammps `examples/reaxff/` and `examples/reaxff/FeOH3/` | 2026-12-09 | 30 and 8 entries |
| GitHub raw | `potentials/ffield.reax.Fe_O_C_H` header; `potentials/README.reax` | 2026-12-09 | 2 read |
| LAMMPS docs | `pair_mesocnt.html`; `Packages_details.html` (MESONT); `pair_mesont_tpm.html` | 2026-12-09 | 2 read; mesont_tpm page 404 |

## A and F (helper thread)

| engine | query | date | hits |
|---|---|---|---|
| Crossref works/DOI | 10.1103/PhysRevLett.95.056104; 10.1021/jp904152v; 10.1007/s00339-005-3256-7; 10.1021/nl803277g; 10.1021/jz9004762; 10.1021/ie061207p; 10.1021/nn101842g | 2026-12-09 | 1 each |
| Crossref works/DOI | 10.1021/nn900446h; 10.1021/es900815w (guessed) | 2026-12-09 | 0 (404) |
| Crossref query.bibliographic | Meshot Plata Tawfick Zhang Verploegen Hart engineering ... decoupled thermal treatment ... ACS Nano 2009 | 2026-12-09 | 12564 |
| Crossref query.bibliographic | Einarsson Murakami Kadowaki Maruyama growth dynamics ... in situ measurements Carbon 2008 | 2026-12-09 | 287824 |
| Crossref query.bibliographic | Meshot Hart abrupt self-termination ... Applied Physics Letters 2008 | 2026-12-09 | 1334264 |
| Crossref query.bibliographic | Plata Gschwend Reddy Hart early evaluation ... chemical vapor deposition 2009 | 2026-12-09 | 90308 |
| Crossref works/DOI | 10.1021/nn900446a; 10.1021/es901626p; 10.1016/j.carbon.2008.02.021; 10.1063/1.2889497; 10.1021/acs.iecr.5c04214; 10.1016/j.carbon.2019.12.023; 10.1021/acs.jpcc.9b07894; 10.1021/ie061207p.s001 | 2026-12-09 | 1 each |
| Crossref query.bibliographic | Lee Abdulhafez Bedewy decoupling catalyst dewetting gas decomposition ... | 2026-12-09 | 37809 |
| Crossref query.bibliographic | Abdulhafez Lee Bedewy in situ measurement ... rapid thermal CVD multizone infrared heating | 2026-12-09 | 72911 |
| OpenAlex works?search | Meshot carbon nanotube forest dissertation Michigan / Bedewy ... dissertation Michigan collective growth | 2026-12-09 | 7 / 4 |
| OpenAlex works?search | Plata carbon nanotube synthesis and detection limiting the environmental impact of novel technologies | 2026-12-09 | 155 |
| OpenAlex works?search | Bedewy rapid thermal processing carbon nanotube forest growth kinetics | 2026-12-09 | 86 |
| OpenAlex works?search | Bedewy environmental transmission electron microscopy carbon nanotube growth kinetics catalyst | 2026-12-09 | 58 |
| OpenAlex works?search | closed-loop Bayesian optimization carbon nanotube growth rate autonomous research system | 2026-12-09 | 585 |
| Semantic Scholar paper/DOI | 9 group A and F DOIs | 2026-12-09 | 1 each, all closed |
| OSTI API | titles and keywords of Puretzky 2005, Stadermann 2009, Kim 2010 | 2026-12-09 | 0, 0, 0 by title; 71, 14, 141 by keyword (targets not found) |
| arXiv PDF | 0708.1682 (Einarsson 2008) | 2026-12-09 | 1 read |
| DSpace@MIT | 1721.1/53118 (Plata 2009 thesis, 224 pp.) | 2026-12-09 | 1 read (after 429s) |
| WHOAS | hdl 1912/2970 (Plata thesis copy) | 2026-12-09 | 0 (captcha; stopped) |
| Deep Blue | 2027.42/107179 (Bedewy 2014 dissertation) | 2026-12-09 | 0 (Cloudflare) |
| Europe PMC / PMC | PMC12750536 (Aurenzi 2025) | 2026-12-09 | 1 read |
| OSTI purl | 1642502 (Meshot 2020 accepted manuscript) | 2026-12-09 | 1 read |
| koreascience | Kim 2013 Carbon Lett. PDF | 2026-12-09 | 1 read |
| Web | combustion.berkeley.edu ABF page and `abf_mech1bar.dat`; GRI-Mech 3.0 page; UCSD San Diego mechanism page | 2026-12-09 | 1 each |
| Web | ignis.usc.edu (USC Mech II) | 2026-12-09 | 0 (refused / TLS mismatch, not bypassed) |
| Web / GitHub API | creckmodeling.polimi.it; CRECKMODELING/Kinetic-Mechanisms (license, folder listings, README) | 2026-12-09 | site 1; license 404; listings 1 |
| Web | detchem.com/mechanisms | 2026-12-09 | 0 (needs JavaScript) |

## E and G (second helper thread)

| engine | query | date | hits |
|---|---|---|---|
| Crossref works/DOI | 10.1109/JMEMS.2009.2035639; 10.1088/0960-1317/22/5/055004; 10.1038/npjcompumats.2016.31; 10.1038/s41598-020-64397-3; 10.1063/1.4826275; 10.1038/s41524-021-00629-y; 10.1021/nn503347a | 2026-12-09 | 1 each |
| Crossref works/DOI | 10.1002/adfm.201001864; 10.1021/nn401092a (guessed) | 2026-12-09 | 0 (404) |
| Crossref query.bibliographic | Song carbon nanotube templated microfabrication porous silicon carbon chemical separations Advanced Functional Materials 2011 | 2026-12-09 | 2027130 (top hit correct) |
| Crossref query.bibliographic | Fazio material properties carbon infiltrated carbon nanotube templated microfabrication | 2026-12-09 | 3809880 (top hit correct) |
| Crossref query.bibliographic | Hanna carbon infiltrated carbon nanotube mechanical properties compliant mechanisms | 2026-12-09 | 4705394 (top hit correct) |
| Crossref query.bibliographic | Oliver statistical analysis of variation in laboratory growth of carbon nanotube forests ACS Nano | 2026-12-09 | 489126 (top: nn400507y) |
| Crossref works/DOI | 10.1002/adfm.201001851; 10.1115/imece2011-64168; 10.1109/jmems.2014.2312847; 10.1016/j.jmbbm.2026.107571; 10.3389/fnins.2026.1864874; 10.1038/s41598-023-46748-y; 10.5194/ms-4-397-2013; 10.1016/j.carbon.2024.119356; 10.1063/5.0267704; 10.1016/j.matt.2024.11.007; 10.21105/joss.10461; 10.1021/acsbiomaterials.8b00038; 10.1063/1.5034471; 10.1088/1361-6439/ab3fd2; 10.1039/c8na00101d | 2026-12-09 | 1 each |
| OpenAlex | institutions "Brigham Young University" | 2026-12-09 | 3 |
| OpenAlex works?search | carbon infiltrated carbon nanotube, filter BYU institution | 2026-12-09 | 46 |
| OpenAlex works?search | carbon nanotube, filter BYU + type dissertation | 2026-12-09 | 0 |
| OpenAlex works?search | carbon nanotube, filter source = BYU ScholarsArchive | 2026-12-09 | 153 |
| OpenAlex works?search | ScholarsArchive titles: Fazio thesis / Moulton thesis / Hanna CI-CNT / Lund dissertation / Hutchison CNT framework | 2026-12-09 | 10 / 9 / 5 / 13 / 11 |
| OpenAlex works?search | autonomous carbon nanotube growth, from 2021-01-01 | 2026-12-09 | 10891 |
| OpenAlex works?search | carbon nanotube autonomous experimentation ARES, from 2021-01-01 | 2026-12-09 | 67 |
| OpenAlex works?search | carbon nanotube forest Bayesian optimization machine learning synthesis, from 2019-01-01 | 2026-12-09 | 1053 |
| OpenAlex works?search | physics-informed carbon nanotube growth Bayesian optimization | 2026-12-09 | 1071 |
| OpenAlex works?search | Waelder carbon nanotube | 2026-12-09 | 46 |
| Semantic Scholar search | physics-informed machine learning carbon nanotube synthesis autonomous | 2026-12-09 | 0 (429) |
| Direct fetch | ScholarsArchive PDFs (Sypherd, Fagergren, Song, Wood, Stevens) | 2026-12-09 | 0 (Cloudflare 403) |
| Lab Pi browser route (blocked-site-search) | ScholarsArchive PDFs: Sypherd etd/7733, Fagergren etd/8817, Snow etd/9216, Stevens, Song etd/3086, Wood, Fazio etd/3224, Moulton etd/2413 | 2026-12-09 | 8 read |
| Lab Pi browser route | RSC (Noyce 2019, Morco 2022); AIP 10.1063/5.0267704 | 2026-12-09 | 0 (blocked) |
| Full text (publisher OA) | nature.com (Nikolaev 2016, Chang 2020, Rao 2021, Bowden 2023); Copernicus (Tanner 2013); Frontiers (Roberts 2026) | 2026-12-09 | 6 read |
| PMC | PMC3838427 (Oliver 2013 Robofurnace) | 2026-12-09 | 1 read (Europe PMC XML timed out) |
| HAL | hal-04698778 (Waelder 2024 accepted manuscript) | 2026-12-09 | 1 read |
