# Sources and query log: growth-termination models and data (run 9)

Date of all queries: 2026-12-11 (UTC, about 05:25-06:15). Helper scripts and downloads were kept in
`/tmp` (not committed). Requests used a generic user agent and no personal names or emails.
Access routes: `runner` = plain request from the GitHub runner; `tunnel` = the lab's SOCKS tunnel
(exits on the university network); `browser` = headed Chrome through the tunnel, driven by plain
OS-level keystrokes, no sign-in. Exit addresses are not recorded (public repo).

## Searches

| Engine | Query | Hits | Used |
|---|---|---|---|
| OpenAlex works by DOI | 13 key DOIs (Puretzky 2005/2008, Futaba 2005, Meshot & Hart 2008, Bedewy 2009, Stadermann 2009, Amama 2009, Meshot 2020, Hart & Slocum 2006, Dee 2019, ...) | 11 resolved, 2 wrong DOIs in the brief (Nanoscale is c3nr34067h; JPCL is jz9004762) | OA status: only Meshot 2020 and Dee 2019 open (OSTI) |
| OpenAlex search | `Population growth dynamics of carbon nanotubes` | 30150 | Bedewy 2011 (nn203144f), Bedewy 2012 Carbon |
| OpenAlex search | `Mechanical coupling limits the density and quality of self-organized carbon nanotube growth` | 5995 | Bedewy & Hart 2013; Bedewy thesis (Deep Blue 2027.42/107179); Dee thesis (MIT 1721.1/101328); MOspace thesis 10355/65983 |
| OpenAlex search | `diameter-dependent kinetics of activation and deactivation in carbon nanotube population growth` | 1529 | Bedewy 2012; Bedewy 2016 Chem. Mater. (OSTI 1336127) |
| OpenAlex search | `Evolution in catalyst morphology leads to carbon nanotube growth termination` | 3056 | Kim 2010 (jz9004762) |
| OpenAlex search | `Highly consistent atmospheric pressure synthesis of carbon nanotube forests by mitigation of moisture transients` | 186 | Li 2016 (MIT DSpace 1721.1/119379) |
| OpenAlex search | `relative density by optical attenuation carbon nanotube microstructure` | 7927 | Park et al. 2013 PCCP (c3cp51415c) |
| OpenAlex search | `integrated simulation of active carbon nanotube forest growth and mechanical compression` | 1140 | Maschmann 2015 (j.carbon.2015.01.013); Hajilounezhad 2019 (engrXiv) |
| OpenAlex search | `Growth deceleration of vertically aligned carbon nanotube arrays catalyst deactivation or feedstock diffusion controlled` | 40 | Xiang 2008 and its preprint arXiv:0708.0661 |
| OpenAlex search | `Diffusion-controlled kinetics of carbon nanotube forest growth by chemical vapor deposition` | 2119 | Louchev 2003; Vinten 2011 (rippling); Vinten PhD thesis (Ottawa, ruor-3006) |
| OpenAlex search | `diffusion-controlled kinetics carbon nanotube stacks monitoring growth` | 13724 | Zhu, Hess, Wong 2006 |
| OpenAlex search | `Millimeter-tall single-walled carbon nanotubes rapidly grown with and without water` | 329 | Hasegawa & Noda 2011 (listed, not read) |
| OpenAlex search | `Distinct termination morphologies for vertically aligned carbon nanotube forests` | 279 | Vinten 2010 (IOP) |
| OpenAlex search | `Hajilounezhad carbon nanotube forest growth simulation finite element` | 16 | Hajilounezhad 2019, 2021 |
| OpenAlex search | `carbon nanotube forest growth termination model number density decay mechanical` | 215 | confirms the set above |
| OpenAlex search (abstracts) | `A mechanochemical model of growth termination in vertical carbon nanotube forests` | 1 used | Han et al. 2008 (nn700200c) |
| OpenAlex forward citations | `cites:W1984454650` (Bedewy 2009) | 252 | newest: Ind. Eng. Chem. Res. 2025 (dynamic CVD uniformity, OA); J. Mater. Sci. 2026 (position-dependent kinetics) |
| OpenAlex forward citations | `cites:W2324482043` (Bedewy 2011) | 186 | RSC Adv. 2026 "lose verticality" (OA) |
| OpenAlex forward citations | `cites:W2009554209` (Meshot & Hart 2008) | 133 | Carbon 2024 in-situ ESEM synthesis (OA); Nanoscale 2025 review of growth modeling (OA) |
| Semantic Scholar batch API | 14 DOIs | HTTP 429 (rate limited) x3 | not used |
| Semantic Scholar single DOI | Bedewy 2012; Maschmann 2015 | abstracts elided by the publisher | not used |
| arXiv | `id_list=0708.0661` | 1 | Xiang preprint |
| Google Scholar (browser, tunnel) | `carbon nanotube forest growth termination kinetic model` | reCAPTCHA on the first query | **stopped using Scholar for this run** |

## Full texts read (how obtained, what was verified)

| Paper | DOI | Route | Verified |
|---|---|---|---|
| Puretzky et al., Appl. Phys. A 81, 223 (2005) | 10.1007/s00339-005-3256-7 | browser (Springer JS check passed automatically) | eqs. 4-12, parameters, Fig. 12 data |
| Futaba et al., PRL 95, 056104 (2005) | 10.1103/PhysRevLett.95.056104 | tunnel (APS PDF) | model, beta, tau0, trends, Fig. 1 data |
| Puretzky et al., Nanotechnology 19, 055605 (2008) | 10.1088/0957-4484/19/05/055605 | tunnel (IOP PDF) | eq. 1, fit values, imaging specs, Fig. 3a data (raster) |
| Vinten et al., Nanotechnology 21, 035603 (2010) | 10.1088/0957-4484/21/3/035603 | tunnel (IOP PDF) | model, energies, Fig. 3 and Fig. 4 data (vector) |
| Xiang et al. preprint arXiv:0708.0661 (= JPCC 112, 4892, 2008) | 10.1021/jp710730x | runner (arXiv) | eqs. 1-8, Table 1, Fig. S1 data (vector) |
| Einarsson et al. preprint arXiv:0708.1682v2 (= Carbon 46, 923, 2008) | 10.1016/j.carbon.2008.02.021 | runner (arXiv) | eqs. 1-6, tau = 4.5 +/- 2.5 min |
| Meshot et al., Carbon 159, 236 (2020), OSTI 1642502 accepted manuscript | 10.1016/j.carbon.2019.12.023 | runner (OSTI) | eq. 1, conversion efficiency, Fig. 6b data |
| Dee et al., Chem. Mater. 31, 407 (2019), OSTI 1498100 accepted manuscript | 10.1021/acs.chemmater.8b03627 | runner (OSTI) | eqs. 1-8, load regimes, force per CNT |
| Bedewy et al., Chem. Mater. 28, 3804 (2016), OSTI 1336127 accepted manuscript | 10.1021/acs.chemmater.6b00798 | runner (OSTI) | logistic fit, EELS tau_c, threshold restated |
| Li et al., J. Phys. Chem. C 120, 11277 (2016), MIT DSpace | 10.1021/acs.jpcc.6b02878 | runner (DSpace REST `content` endpoint) | Fig. 8 data, rates |
| Dee, S.M. thesis, MIT (2015), "Force-modulated growth of carbon nanotube forests" | hdl:1721.1/101328 | runner (DSpace) | restated Bedewy stages (p. 16); eq. 2.3 |
| Hajilounezhad et al., AIPR 2019, engrXiv preprint | 10.1109/aipr47015.2019.9316542 | runner (engrXiv) | FE growth model inputs |

## Blocked or abstract-only

| Paper | DOI | What happened |
|---|---|---|
| Bedewy et al. 2009 J. Phys. Chem. C | 10.1021/jp904152v | ACS: runner and tunnel curl 403; browser showed a Cloudflare "verify you are human" checkbox (not clicked) |
| Bedewy et al. 2011 ACS Nano | 10.1021/nn203144f | ACS, same; abstract only |
| Stadermann et al. 2009 Nano Lett. | 10.1021/nl803277g | ACS, same; abstract only |
| Han et al. 2008 ACS Nano; Hart & Slocum 2006 Nano Lett.; Amama 2009 Nano Lett.; Kim 2010 JPCL | 10.1021/nn700200c; 10.1021/nl0524041; 10.1021/nl801876h; 10.1021/jz9004762 | ACS, not attempted after the block; abstract only |
| Bedewy & Hart 2013 Nanoscale | 10.1039/c3nr34067h | RSC: curl 403; browser Cloudflare checkbox; abstract only |
| Meshot & Hart 2008 APL | 10.1063/1.2889497 | AIP: browser Cloudflare checkbox; abstract only |
| Bedewy et al. 2012 Carbon; Maschmann 2015 Carbon | 10.1016/j.carbon.2012.06.051; 10.1016/j.carbon.2015.01.013 | Elsevier: browser "Are you a robot?" captcha; no abstract via APIs (publisher elides it); title only |
| Bedewy PhD thesis, Michigan 2014, "Collective mechanochemical growth of carbon nanotubes" (open access, contains the 2009-2013 work) | hdl:2027.42/107179 | Deep Blue: Cloudflare challenge for runner, tunnel and browser (checkbox not clicked) |
| Park, Schmidt, Bedewy, Hart 2013 PCCP | 10.1039/c3cp51415c | abstract only (RSC) |
| Missouri thesis "Mechanical analysis of a growing carbon nanotube forest" (2016) | hdl:10355/65983 | MOspace returned HTTP 500 |
| Louchev 2003; Zhu 2006; Hasegawa & Noda 2011 | 10.1063/1.1562195; 10.1021/jp060027q; 10.1021/nn102380j | listed only (time) |

**For a person on campus:** the Deep Blue thesis (hdl:2027.42/107179) and the ACS/RSC/AIP/Elsevier
papers above open after a one-click human check that this run was not allowed to pass. The thesis
alone would supply the Bedewy 2009-2013 equations, the critical density and tabulated N(z), d(z) data.

## Run 10 overlap

`git ls-tree origin/claude/simulation-wave -- simulation/validation-data/` returned nothing at
about 05:35 UTC: Run 10 had not landed literature data yet. Einarsson 2008 Fig. 3 is already in the
repo (`simulation/growth-kinetics/data/`) and was not redone.

## In-situ methods search (feeds `../data/insitu_methods.csv`)

Run by a helper agent in the same session, same rules (generic user agent, no challenge clicked,
no sign-in). Result: 44 rows, 20 `verified-full-text`,
24 `abstract-only` (two of those rest on a title or a citing paper; see the rows). Its log follows
as written (engine | query | date | hit count; then fetch attempts).

One line per query: engine | exact query | date | hit count. Downloads and extracted text stay in /tmp/lit9b/insitu/ (not committed).

- openalex | `abrupt self-termination of vertically aligned carbon nanotube growth` | 2026-12-11 | 467 hits
- openalex | `Dynamics and Limiting Mechanisms of Self-Aligned Carbon Nanotube Growth Meshot dissertation` | 2026-12-11 | 11 hits
- openalex | `Measuring the lengthening kinetics of aligned nanostructures by spatiotemporal correlation of height and orientation` | 2026-12-11 | 37 hits
- openalex | `High-speed in situ X-ray scattering of carbon nanotube film nucleation and self-organization` | 2026-12-11 | 1692 hits
- openalex | `real-time imaging of vertically aligned carbon nanotube array growth kinetics` | 2026-12-11 | 6454 hits
- openalex | `in situ measurements and modeling of carbon nanotube array growth kinetics during chemical vapor deposition` | 2026-12-11 | 8628 hits
- openalex | `in situ growth rate measurements and length control vertically aligned multiwall carbon nanotubes time-resolved reflectivity` | 2026-12-11 | 179 hits
- openalex | `Data-driven understanding of collective carbon nanotube growth by in situ characterization and nanoscale metrology` | 2026-12-11 | 363 hits
- openalex | `Collective Mechanochemical Growth of Carbon Nanotubes` | 2026-12-11 | 1577 hits
- openalex | `Measurement of carbon nanotube microstructure relative density by optical attenuation` | 2026-12-11 | 7154 hits
- openalex | `highly consistent atmospheric pressure synthesis of carbon nanotube forests by mitigation of moisture transients` | 2026-12-11 | 186 hits
- openalex | `self-deactivation of single-walled carbon nanotube growth studied by in situ Raman measurements` | 2026-12-11 | 1223 hits
- openalex | `in situ evidence for chirality-dependent growth rates of individual carbon nanotubes` | 2026-12-11 | 4066 hits
- openalex | `autonomy in materials research carbon nanotube growth in situ Raman` | 2026-12-11 | 567 hits
- openalex | `carbon nanotube growth kinetics thermobalance microbalance catalyst deactivation phenomenological kinetic model` | 2026-12-11 | 1 hits
- openalex | `tapered element oscillating microbalance carbon nanotube growth` | 2026-12-11 | 130 hits
- openalex | `in situ observations of catalyst dynamics during surface-bound carbon nanotube nucleation` | 2026-12-11 | 1918 hits
- openalex | `evolution in catalyst morphology leads to carbon nanotube growth termination` | 2026-12-11 | 3056 hits
- openalex | `atomic-scale in-situ observation of carbon nanotube growth from solid state iron carbide nanoparticles` | 2026-12-11 | 2900 hits
- openalex (DOI lookup) | `doi:10.1088/0957-4484/19/05/055605` | 2026-12-11 | 1 hits
- openalex (DOI lookup) | `doi:10.1007/s00339-005-3256-7` | 2026-12-11 | 1 hits
- openalex (DOI lookup) | `doi:10.1063/1.1605793` | 2026-12-11 | 1 hits
- openalex (DOI lookup) | `doi:10.1016/j.carbon.2008.02.021` | 2026-12-11 | 1 hits
- openalex (DOI lookup) | `doi:10.1021/nn300758f` | 2026-12-11 | 1 hits
- openalex (DOI lookup) | `doi:10.1039/b9nr00343f` | 2026-12-11 | 1 hits
- openalex (DOI lookup) | `doi:10.1021/nl802661z` | 2026-12-11 | 1 hits
- openalex (DOI lookup) | `doi:10.1007/s12274-009-9076-x` | 2026-12-11 | 1 hits
- openalex (DOI lookup) | `doi:10.1038/nmat3231` | 2026-12-11 | 1 hits
- openalex (DOI lookup) | `doi:10.1038/npjcompumats.2016.31` | 2026-12-11 | 1 hits
- openalex (DOI lookup) | `doi:10.1063/1.2192515` | 2026-12-11 | 1 hits
- openalex (DOI lookup) | `doi:10.1021/jp8111952` | 2026-12-11 | 1 hits
- openalex (DOI lookup) | `doi:10.1021/nl0624824` | 2026-12-11 | 1 hits
- openalex (DOI lookup) | `doi:10.1021/jz9004762` | 2026-12-11 | 1 hits
- openalex (DOI lookup) | `doi:10.1021/nl080452q` | 2026-12-11 | 1 hits
- openalex (DOI lookup) | `doi:10.1021/acs.chemmater.6b00798` | 2026-12-11 | 1 hits
- openalex (DOI lookup) | `doi:10.1021/acs.nanolett.9b01888` | 2026-12-11 | 1 hits
- openalex | `carbon nanotube growth kinetic model thermobalance Latorre deactivation` | 2026-12-11 | 7 hits
- openalex | `mechanism and kinetics of growth termination in controlled chemical vapor deposition growth of multiwall carbon nanotube arrays` | 2026-12-11 | 443 hits
- openalex | `desktop growth of carbon-nanotube monoliths with in situ optical imaging` | 2026-12-11 | 68 hits
- openalex | `kinetics of water-assisted single-walled carbon nanotube synthesis revealed by a time-evolution analysis` | 2026-12-11 | 15100 hits
- openalex | `Meshot dissertation carbon nanotube self-aligned growth dynamics limiting mechanisms University of Michigan` | 2026-12-11 | 3 hits
- osti.gov API | `title:"real-time imaging of vertically aligned carbon nanotube array growth kinetics"` | 2026-12-11 | 1 hits
- osti.gov API | `title:"in situ growth rate measurements and length control"` | 2026-12-11 | 1 hits
- osti.gov API | `title:"in situ measurements and modeling of carbon nanotube array growth kinetics"` | 2026-12-11 | 0 hits
- osti.gov API | `title:"mechanism and kinetics of growth termination"` | 2026-12-11 | 0 hits
- osti.gov API | `title:"growth kinetics of vertically aligned carbon nanotube arrays in clean oxygen-free conditions"` | 2026-12-11 | 0 hits
- osti.gov API | `title:"In situ control of the catalyst efficiency"` | 2026-12-11 | 0 hits
- openalex | `laser displacement sensor carbon nanotube forest height in situ growth` | 2026-12-11 | 382 hits
- openalex | `telecentric in situ height monitoring single-walled carbon nanotube forest growth` | 2026-12-11 | 10 hits
- openalex | `in situ mass spectrometry carbon nanotube forest growth gas phase termination` | 2026-12-11 | 152 hits
- openalex | `in situ electrical resistance measurement during carbon nanotube growth chemical vapor deposition` | 2026-12-11 | 19668 hits
- openalex | `in situ ellipsometry carbon nanotube growth` | 2026-12-11 | 2773 hits
- openalex (DOI lookup) | `doi:10.1063/1.2987480` | 2026-12-11 | 1 hits
- openalex (DOI lookup) | `doi:10.1016/j.carbon.2019.12.023` | 2026-12-11 | 1 hits
- openalex (DOI lookup) | `doi:10.1016/j.carbon.2016.11.047` | 2026-12-11 | 1 hits
- openalex (DOI lookup) | `doi:10.1103/physrevlett.95.056104` | 2026-12-11 | 1 hits
- openalex | `quadrupole mass spectrometer in situ gas analysis carbon nanotube growth chemical vapor deposition` | 2026-12-11 | 771 hits
- crossref | `Carbon nanotube growth by catalytic chemical vapor deposition: a phenomenological kinetic model` | 2026-12-11 | 433661 hits
- openalex | `thermogravimetric in situ carbon nanotube growth kinetics catalyst deactivation` | 2026-12-11 | 1273 hits
- openalex (DOI lookup) | `doi:10.1021/jp906893m` | 2026-12-11 | 1 hits
- openalex (DOI lookup) | `doi:10.1021/nl803277g` | 2026-12-11 | 1 hits
- openalex (DOI lookup) | `doi:10.1002/smll.200600716` | 2026-12-11 | 1 hits
- openalex (DOI lookup) | `doi:10.1021/acs.jpcc.6b02878` | 2026-12-11 | 1 hits
- semanticscholar batch | `openAccessPdf for 26 DOIs (rows in CSV)` | 2026-12-11 | 0 hits
- europepmc REST | `PMC6748788/fullTextXML` | 2026-12-11 | 1 hits
- openalex | `Dynamic growth rate behavior of a carbon nanotube forest characterized by in situ optical growth monitoring` | 2026-12-11 | 1764 hits
- openalex | `Kinetics for the synthesis reaction of aligned carbon nanotubes: a study based on in situ diffractography` | 2026-12-11 | 7 hits
- openalex | `In situ study of carbon nanotube formation by C2H2 decomposition on an iron-based catalyst` | 2026-12-11 | 414 hits
- openalex | `Pulsed growth of vertically aligned nanotube arrays with variable density` | 2026-12-11 | 5152 hits
- openalex | `Engineering vertically aligned carbon nanotube growth by decoupled thermal treatment of precursor and catalyst` | 2026-12-11 | 612 hits
- HAL API | `title_t:("in situ Raman" AND self-deactivation)` | 2026-12-11 | see output
- osti.gov API | `"pulsed growth of vertically aligned nanotube arrays"` | 2026-12-11 | 1 hits
- osti.gov API | `"growth termination" "multiwall carbon nanotube arrays"` | 2026-12-11 | see log
- openalex (DOI lookup) | `doi:10.1021/nn2028715` | 2026-12-11 | 1 hits
- openalex (DOI lookup) | `doi:10.1016/s0008-6223(00)00049-x` | 2026-12-11 | 1 hits
- openalex | `Real-Time Monitoring of Millimeter-Tall Vertically Aligned Single-Walled Carbon Nanotube Growth on Combinatorial Catalyst Library` | 2026-12-11 | 10 hits
- crossref (DOI lookup) | `10.1007/s00339-005-3256-7` | 2026-12-11 | 1 hits
- openalex (DOI lookup, full abstract) | `doi:10.1063/1.2192515; doi:10.1021/jp906893m` | 2026-12-11 | 2 hits
- openalex | `kinetic study of multi-walled carbon nanotube synthesis by catalytic chemical vapor deposition Fe-Co/Al2O3 catalyst` | 2026-12-11 | 1071 hits
- openalex | `carbon nanotube growth kinetics in situ gravimetric microbalance vertically aligned forest wafer` | 2026-12-11 | 8 hits
- openalex | `multiple alkynes react with ethylene to enhance carbon nanotube synthesis suggesting a polymerization-like formation mechanism` | 2026-12-11 | 1526 hits
- openalex | `residual gas analyzer real-time effluent analysis vertically aligned carbon nanotube growth` | 2026-12-11 | 428 hits
- openalex (DOI filter, OA locations) | `filter=doi:<16 DOIs>` | 2026-12-11 | 14 hits
- openalex (DOI lookup, full abstract) | `doi:10.1016/j.carbon.2015.01.046; doi:10.1039/c3cp51415c; doi:10.1021/acs.chemmater.6b00798` | 2026-12-11 | 3 hits
- crossref (DOI lookup) | `10.1016/j.carbon.2015.01.046; 10.1016/S0008-6223(00)00049-X` | 2026-12-11 | 2 hits
- openalex | `in situ FTIR gas phase analysis carbon nanotube chemical vapor deposition reactor growth` | 2026-12-11 | 3610 hits
- crossref (DOI lookup) | `10.1021/nn203144f; 10.1021/nn101842g` | 2026-12-11 | 2 hits
- openalex | `Population growth dynamics of carbon nanotubes` | 2026-12-11 | 0 hits (HTTP 429, rate limited)
- semanticscholar (paper lookup) | `DOI:10.1016/j.carbon.2015.01.046; DOI:10.1021/nn203144f` | 2026-12-11 | see notes
- osti.gov API | `"carbon nanotube" "growth kinetics" "in situ" arrays` | 2026-12-11 | 12 hits (first page)
- osti.gov API | `"vertically aligned" nanotube "time-resolved reflectivity"` | 2026-12-11 | 6 hits (first page)
- osti.gov API | `"carbon nanotube" forest "growth termination"` | 2026-12-11 | 12 hits (first page)
- openalex | `real-time global Raman imaging carbon nanotube growth` | 2026-12-11 | 0 hits
- crossref | `real-time in situ Raman imaging of carbon nanotube growth Nanotechnology` | 2026-12-11 | 6650162 hits
- crossref | `real-time in situ Raman imaging of carbon nanotube growth Nanotechnology` | 2026-12-11 | 6650162 hits (relevance-ranked)
- osti.gov API | `"Real-Time Imaging of Self-Organization and Mechanical Competition"` | 2026-12-11 | 3 hits
- osti.gov API | `"High-Speed in Situ X-ray Scattering of Carbon Nanotube Film Nucleation"` | 2026-12-11 | 3 hits
- osti.gov API | `"Evolution in Catalyst Morphology Leads to Carbon Nanotube Growth Termination"` | 2026-12-11 | 3 hits
- osti.gov API | `"Collective Mechanism for the Evolution and Self-Termination"` | 2026-12-11 | 3 hits
- osti.gov API | `"Abrupt self-termination of vertically aligned carbon nanotube growth"` | 2026-12-11 | 3 hits
- osti.gov API | `"Measuring the lengthening kinetics of aligned nanostructures"` | 2026-12-11 | 3 hits
- osti.gov API | `"Population Growth Dynamics of Carbon Nanotubes"` | 2026-12-11 | 3 hits

### Full-text fetch attempts (one line each: route | target | date | outcome)

- plain fetch | arXiv 0708.1682 (Einarsson 2008) | 2026-12-11 | PDF, read
- plain fetch | OSTI 1336127 (Bedewy 2016 Chem Mater, ETEM) | 2026-12-11 | PDF, read
- plain fetch | OSTI 1498100 (Dee 2018 Chem Mater, in situ compression) | 2026-12-11 | PDF, read
- plain fetch | OSTI 1504014 (Eres 2018 Phys Rev Applied, videography) | 2026-12-11 | PDF, read
- plain fetch | OSTI 1357358 (Balakrishnan 2017 ACS Nano, ETEM 400 fps) | 2026-12-11 | PDF, read
- plain fetch | OSTI 1571415 (Dee 2019 ACS Nano, AP-XPS) | 2026-12-11 | PDF, read
- plain fetch | OSTI 1649992 (Rao 2020 Carbon, ARES Raman) | 2026-12-11 | PDF, read
- plain fetch | OSTI 1642502, 1332934, 1581239, 1376047 | 2026-12-11 | PDFs, skimmed (ex situ; no rows)
- plain fetch | OSTI 964311, 1003043, 1018583 (ORNL 2003/2008/2010) | 2026-12-11 | no full text (404)
- plain fetch | nature.com npjcompumats201631 (ARES 2016) | 2026-12-11 | PDF, read
- plain fetch, non-browser UA | link.springer.com 10.1557/jmr.2016.498 (Bedewy 2016 JMR review) | 2026-12-11 | PDF, read (browser UA got a client challenge)
- plain fetch, non-browser UA | link.springer.com 10.1007/s12274-009-9076-x (Finnie 2009) | 2026-12-11 | PDF, read
- Europe PMC REST | PMC6748788 full-text XML (Huang 2019 Nano Lett) | 2026-12-11 | read (PMC site itself gave a reCAPTCHA page)
- tunnel | iopscience 10.1088/0957-4484/19/05/055605 (Puretzky 2008) | 2026-12-11 | PDF, read
- tunnel | iopscience 10.1143/JJAP.49.085104 (Hasegawa and Noda 2010) | 2026-12-11 | PDF, read
- tunnel | iopscience 10.1088/0957-4484/18/16/165707 (Kaminska 2007) | 2026-12-11 | PDF, read
- tunnel | journals.aps.org PhysRevLett.95.056104 (Futaba 2005) | 2026-12-11 | PDF, read
- tunnel, non-browser UA | link.springer.com 10.1007/s00339-005-3256-7 (Puretzky 2005) | 2026-12-11 | PDF, read
- tunnel | dspace.mit.edu 1721.1/119379 (Li 2016, accepted manuscript via bitstream API) | 2026-12-11 | PDF, read (plain fetch got HTTP 429)
- tunnel | pubs.acs.org (jp904152v, nn300758f, nl802661z, jz9004762, acs.nanolett.9b01888) | 2026-12-11 | blocked, HTTP 403
- tunnel | pubs.aip.org via doi.org (1.2889497, 1.1605793) | 2026-12-11 | blocked, HTTP 403
- tunnel | pubs.rsc.org (c3cp51415c, b9nr00343f) | 2026-12-11 | blocked, HTTP 403
- tunnel | onlinelibrary.wiley.com (smll.200600716) | 2026-12-11 | blocked, HTTP 403
- tunnel | sciencedirect.com (S0008622315000718, S000862230000049X) | 2026-12-11 | blocked, HTTP 403
- tunnel | nature.com nmat3231 | 2026-12-11 | preview only (no subscription)
- plain and tunnel | hal.science hal-01157524 (Landois 2015) | 2026-12-11 | blocked (bot check or connection refused)
- plain and tunnel | deepblue.lib.umich.edu 2027.42/107179 (dissertation) | 2026-12-11 | blocked (Cloudflare)
- plain fetch | darchive.mblwhoilibrary.org 1912/2970 (dissertation) | 2026-12-11 | blocked (captcha; not attempted further)
- plain fetch | nrc-publications.canada.ca accepted manuscript (Finnie 2009) | 2026-12-11 | HTTP 503 (maintenance); Springer copy used instead
- plain fetch | era.ed.ac.uk 1842/5786 (Edinburgh thesis, in situ Raman) | 2026-12-11 | PDF, skimmed (no row)
- arxiv | `all:"homodyne polarization microscopy" AND all:nanotube` | 2026-12-11 | 2 hits
- arxiv | `ti:"carbon nanotube" AND ti:growth AND (abs:"in situ" OR abs:"real-time") AND abs:kinetics` | 2026-12-11 | 2 hits
- crossref | `Dynamic instability of individual carbon nanotube growth revealed by in situ homodyne polarization microscopy` | 2026-12-11 | 160096 hits
- crossref | `Digital isotope coding to trace the growth process of individual single-walled carbon nanotubes` | 2026-12-11 | 267837 hits
- openalex | `Digital isotope coding to trace the growth process of individual single-walled carbon nanotubes` | 2026-12-11 | 0 hits
- plain fetch | arxiv.org/pdf/2110.01226v1 (Pimonov 2021 preprint) | 2026-12-11 | PDF, read
- crossref | `in situ electrical resistance monitoring during carbon nanotube growth real time` | 2026-12-11 | 733149 hits
- crossref | `in situ spectroscopic ellipsometry carbon nanotube growth` | 2026-12-11 | 3061592 hits
- crossref | `in situ mass spectrometry gas phase carbon nanotube growth chemical vapor deposition catalyst deactivation` | 2026-12-11 | 0 hits
- arxiv | `abs:"carbon nanotube" AND (abs:forest OR abs:"vertically aligned") AND abs:"in situ" AND abs:growth` | 2026-12-11 | 3 hits
- arxiv | `id:2611.00739 OR id:2402.19336` | 2026-12-11 | 2 hits
- arxiv | `ti:"Linking In-situ Growth Dynamics to Carbon Nanotube Forest Properties"` | 2026-12-11 | 1 hits
- plain fetch | arxiv.org/pdf/2402.19336v1 (in situ ESEM forest synthesis preprint) | 2026-12-11 | PDF, read
- plain fetch | arxiv.org/pdf/2611.00739v1 (in situ growth curves + ML preprint) | 2026-12-11 | PDF, read
- openalex | `laser displacement meter in situ height carbon nanotube forest growth rate` | 2026-12-11 | 0 hits (HTTP 429, rate limited)
- semanticscholar | `laser displacement sensor in situ height carbon nanotube forest growth` | 2026-12-11 | 0 hits (HTTP 429, rate limited)
- arxiv | `abs:"carbon nanotube" AND abs:growth AND (abs:"mass spectrometry" OR abs:"residual gas" OR abs:"gas chromatography")` | 2026-12-11 | 0 hits
