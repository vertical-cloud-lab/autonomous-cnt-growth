# Sources and query log: growth-termination models and data (run 9)

Date of all queries: 2026-12-11 (UTC, about 05:30-06:00). Helper scripts and downloads were kept in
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
| Puretzky et al., Nanotechnology 19, 055605 (2008) | 10.1088/0957-4484/19/05/055605 | tunnel (IOP PDF) | eq. 1, fit values, imaging specs |
| Vinten et al., Nanotechnology 21, 035603 (2010) | 10.1088/0957-4484/21/3/035603 | tunnel (IOP PDF) | model, energies, Fig. 3 data (vector) |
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
