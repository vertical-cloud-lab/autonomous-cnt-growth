# Sources and search log: the Rob Davis call follow-ups (2026-12-29)

All searches were run on 2026-12-29 (UTC) from the GitHub runner, by the main session (Q3, Q4 and the Edison
tasks) and two helper sessions working from the same brief (Q1 and Q2). Where the runner was blocked, seven pages
(and one PDF request) went through the lab Pi's browser and tunnel, which exits on BYU's network: one page at a time, no sign-ins, and a stop at
every challenge page. Downloads stayed in `/tmp` on the runner; none is committed. Hit counts are the engine's own
total (OpenAlex `meta.count`, Crossref `total-results`) or the number of links a web search returned.

## Edison Scientific

Four tasks were submitted at 01:20:46 to 01:20:48 UTC with `edison-client` 0.19.0 (job `job-futurehouse-paperqa3`,
the LITERATURE job); login was ok. All four were `success` by 01:33 UTC and were fetched at 01:36. Query texts are
in [`edison/queries.md`](edison/queries.md), ids in [`edison/task-ids.json`](edison/task-ids.json) and the script
in [`edison/edison_tasks.py`](edison/edison_tasks.py).

| No. | Label | Job | Papers found / cited | Trajectory |
|---|---|---|---|---|
| 1 | q1-uptime-hot-vs-cold | LITERATURE | 169 / 18 | [dea3704e](https://platform.edisonscientific.com/trajectories/dea3704e-a590-400d-9b04-e53cbbb03791) |
| 2 | q2-heater-failure-modes | LITERATURE | 199 / 12 | [ca267120](https://platform.edisonscientific.com/trajectories/ca267120-16c7-4d81-af00-665afcdd7552) |
| 3 | q3-catalyst-air-exposure | LITERATURE | 152 / 13 | [fde138e2](https://platform.edisonscientific.com/trajectories/fde138e2-63b8-4e49-9641-275cf8a4d507) |
| 4 | q4-ebeam-in-situ | LITERATURE | 256 / 22 | [6b71fc7b](https://platform.edisonscientific.com/trajectories/6b71fc7b-027b-43c0-93c7-0e9e772c3274) |

Each task folder holds `answer.md`, `references.json`, `task.json`, `response.json` (PaperQA context summaries and
short snippets), `trajectory-steps.json`, the small table Edison produced (in `files/`, listed in `files.json`),
`redactions.json` and `withheld.json`. The full agent history and the pickled file bundle of each task (90 to 415 MB per file) hold verbatim
full-text chunks and page images of copyrighted papers, so they are not committed; `withheld.json` gives their
sizes and sha256, and they can be fetched again from Edison by task id. A secret scan of the folder was clean.

## Manual searches

### Q1, uptime and idle time (helper session)

| No. | Engine or route | Query or target | Date | Hits | Useful |
|---|---|---|---|---|---|
| 0 | OpenAlex | batch furnace single wafer cost of ownership | 2026-12-29 | 188 | Liddle 2020 NIST nanofab paper (OA); Kurner 2001 furnace/RTP maturity (no abstract) |
| 1 | OpenAlex | single-wafer versus batch LPCVD availability | 2026-12-29 | 1285 | nothing on availability |
| 2 | OpenAlex | LPCVD furnace preventive maintenance tube cleaning interval | 2026-12-29 | 5 | RIT R&D-fab thesis (Ramamurthi 2005; 403, not read) |
| 3 | Crossref | Significant improvement of LPCVD nitride furnace availability by dedicating thick and thin processes | 2026-12-29 | 23796 | Fugardi 2005, doi:10.1109/ISSM.2005.1513310 |
| 4 | Crossref | comparison single wafer batch furnace cost of ownership availability LPCVD | 2026-12-29 | 2957257 | Hossain-Pas 1997 MRS 470-201; Claasen 1998 MRS 525-3 |
| 5 | OpenAlex | cold wall chemical vapor deposition graphene resistive heating | 2026-12-29 | 3487 | Bointon 2015 (OA, CC BY) |
| 6 | OpenAlex | remote plasma source cleaning chemical vapor deposition chambers NF3 | 2026-12-29 | 43 | Raoux 1999 JVST B (background only) |
| 7 | OpenAlex | chamber cleaning frequency single wafer CVD throughput downtime | 2026-12-29 | 71 | Boudaden 2018 (also in Edison) |
| 8 | WebSearch | batch furnace versus single wafer CVD equipment availability MTBF comparison | 2026-12-29 | 10 links | Helms 1999 SST (SVG) uptime/MTBF; Claasen 1998 MRS; Hasper 2001 ECS abstract |
| 9 | WebSearch | LPCVD nitride furnace tube clean interval microns buildup quartz tube replacement | 2026-12-29 | 10 links | US4795880 (verified), US4657616 (blocked), US5868852, US6368410 |
| 10 | WebSearch | nanofabrication facility tool uptime statistics annual report LPCVD furnace downtime | 2026-12-29 | 10 links | NIST JRES 2020; Fugardi 2005 ISSM (IBM); Dataquest 1989 (CHM archive) |
| 11 | WebFetch | sst.semiconductor-digest.com/issue/?id=18747 (Helms et al. 1999) | 2026-12-29 | 1 page | uptime 94% LPCVD, MTBF >1000 h, tube change quarterly/semiannual |
| 12 | WebFetch | cambridge.org MRS 525-3 (Claasen et al. 1998) abstract | 2026-12-29 | 1 page | CoO and cycle time; no availability numbers |
| 13 | WebFetch/pdftotext | electrochem.org/dl/ma/201/pdfs/0701.pdf (Hasper et al., ASMI) | 2026-12-29 | 1 pdf | batch furnaces "outperform single wafer tools in reliability" (vendor claim) |
| 14 | Google Patents + patentimages PDF | US4795880 (Hayes and Davies 1989) | 2026-12-29 | 1 pdf | clean after 5 um, 10-20 h deposition, 10-20% time lost |
| 15 | Google Patents / USPTO / Justia / FPO | US4657616 | 2026-12-29 | 0 (Google captcha page, 403s) | stopped at the captcha; not read |
| 16 | WebFetch | doi.org/10.1557/PROC-470-201 -> link.springer.com | 2026-12-29 | 503 | not read (abstract-only via search snippet) |
| 17 | CHM archive PDF | Dataquest 1989 Multi-Client Productivity Study (102723214-05-01-acc.pdf) | 2026-12-29 | 1 pdf | available time/MTBF by equipment type (epi 67%/64 h; diffusion 87%/566 h; CVD 78%/136 h) |
| 18 | WebSearch | "uptime" nanofab annual report tools percent LPCVD/furnace/CVD university cleanroom | 2026-12-29 | 10 links | Louisville MNTC usage only; no per-type uptime |
| 19 | WebSearch | single-wafer CVD chamber in-situ NF3 clean after every wafer or every 25 wafers ... | 2026-12-29 | 10 links | patents: clean every wafer or every n wafers (qualitative) |
| 20 | WebSearch | cold-wall epitaxy reactor HCl etch susceptor after each wafer quartz dome deposits PM interval | 2026-12-29 | 10 links | patents (qualitative); no interval numbers |
| 21 | WebSearch | Moorfield nanoCVD cold wall maintenance cleaning chamber heater stage lifetime graphene | 2026-12-29 | 10 links | Moorfield brochures (no maintenance numbers) |
| 22 | WebSearch | AIXTRON Black Magic CNT graphene CVD showerhead cleaning maintenance uptime | 2026-12-29 | 10 links | Stanford SNF cleaning SOP; MIT SOP (moved); Stanford EE412 graphene report |
| 23 | curl | snfguide.stanford.edu/files/sections/diplayfiles/e241_rh_mc_sop.pdf | 2026-12-29 | 1 pdf | Aixtron BM clean annual/biannual; >=3 days of quartz bakes |
| 24 | WebSearch | MIT.nano "Black Magic" SOP graphene cumulative deposition reactor chamber disassembly cleaning | 2026-12-29 | 10 links | Stanford EE412 graphene report (Wang and Neumann 2015) |
| 25 | curl | snfguide ... ncwang_cmneumann_ee412_final_paper_graphenedev_final.pdf | 2026-12-29 | 1 pdf | >100 runs without major clean; hot-wall Cu-graphene tubes replaced after about 10 growths; heater-to-IR-tube short and arc |
| 26 | WebSearch | EasyTube carbon nanotube furnace SOP quartz tube bake out after each run replace tube nanofab | 2026-12-29 | 10 links | Stanford FirstNano EasyTube EE412 report (Pitner and Swoboda 2015) |
| 27 | curl | snfguide ... firstnano_startup_ee412_-_final_report_-_g.pitner_-_r._swoboda.pdf | 2026-12-29 | 1 pdf | 24 sequential growths: 19 good, 4 OK, 1 bad (human error); O2 tube clean 1050 C 1 h |
| 28 | WebSearch | "cold wall" CVD reactor advantages "less frequent cleaning" OR "reduced wall deposition" ... | 2026-12-29 | 10 links | Bointon 2015 (arXiv); cold-wall claims of clean walls (qualitative) |
| 29 | WebSearch | single wafer epitaxy reactor uptime percent vendor Centura/Epsilon/PE1O8 maintenance interval | 2026-12-29 | 10 links | no vendor uptime numbers; HVPE patents (utilization 60% vs 75%) |
| 30 | WebSearch | vertical LPCVD furnace uptime >95% vendor brochure Kokusai/Tempress/ASM A412 | 2026-12-29 | 17 links | no vendor numbers beyond Helms 1999 |
| 31 | WebSearch | "average tool uptime" OR "equipment uptime" OR "tool availability" nanofabrication facility percent NNCI annual report | 2026-12-29 | 10 links | UW WNF FY16 (97.4% average) and FY18 (>95% many tools; DRIE 66%) |
| 32 | curl | UW WNF annual reports FY2015-16 and FY2017-18 | 2026-12-29 | 2 pdfs | uptime pie chart by bins only; no per-tool-type breakdown |
| 33 | OpenAlex | techno-economic analysis graphene chemical vapor deposition cold-wall hot-wall cost | 2026-12-29 | 309 | nothing relevant |
| 34 | OpenAlex | hot-wall versus cold-wall reactor comparison chemical vapor deposition maintenance | 2026-12-29 | 3513 | no comparison; SiC and UHV-CVD theses not relevant |
| 35 | Semantic Scholar | hot-wall cold-wall CVD reactor comparison uptime maintenance | 2026-12-29 | HTTP 429 x3 | rate-limited |
| 36 | Semantic Scholar | LPCVD furnace availability improvement | 2026-12-29 | 662 | Fugardi 2005 again; 2020-2025 ASMC nitride papers (particles, not read) |
| 37 | OpenAlex | cluster tool availability reliability robot failure semiconductor equipment | 2026-12-29 | 4666 | first run of No. 52 (result not logged) |
| 38 | OpenAlex | equipment availability epitaxy reactor maintenance downtime susceptor | 2026-12-29 | 5 | first run of No. 53 (result not logged) |
| 39 | WebSearch | cold-wall epitaxy ... (follow-up) Applied Materials 7600 barrel epitaxial reactor radiant heated cold wall quartz bell jar cooled susceptor | 2026-12-29 | 10 links | US5053247 (Moore 1991), verified: bell jar air-cooled to about 600 C |
| 40 | WebFetch / curl | patents.google.com US6939579B2 (ASM ALD patent) | 2026-12-29 | 1 page | cold-wall CVD "reduces the required cleaning frequency" (verified from HTML) |
| 41 | WebSearch | hot-wall reactor disadvantage deposition on reactor walls frequent cleaning particles cold-wall reactor reduces wall deposition textbook CVD | 2026-12-29 | 10 links | US6939579 (above); no textbook passage reachable |
| 42 | WebSearch | SEMATECH equipment availability benchmarking by tool type furnace CVD epitaxy E10 availability percent study | 2026-12-29 | 10 links | Leachman 2002 CSM-52 (Berkeley): availability >80 % for all types; OEE CVD 52 % vs diffusion 62 % (author calls OEE data unreliable); not used |
| 43 | WebSearch | thesis cold-wall reactor carbon nanotube growth heater failure / downtime | 2026-12-29 | 10 links | Anderson 2023 Swansea MSc thesis (site did not answer; not read) |
| 44 | WebSearch | carbon nanotube CVD quartz tube furnace tube was replaced / new quartz tube ... reproducibility | 2026-12-29 | 10 links | Bedewy group par.nsf.gov 10389937 and 10310958 (Q3 lead, not read) |
| 45 | WebSearch | "Cost of Ownership Impacts on LPCVD Nitride Deposition" Wright Williams Kelly Applied Cost Modeling | 2026-12-29 | 16 links | WWK press release only; newsletter not found (Edison item stays unverified) |
| 46 | WebSearch | site:web.mit.edu mitnano-sops graphene Aixtron Black Magic SOP | 2026-12-29 | 16 links | MIT SOP moved (redirect to MIT.nano users site, not read); Stanford ENGR 241 2021 report |
| 47 | WebFetch | nanoguide.stanford.edu/node/7652, node/364; snfguide SOP page | 2026-12-29 | 3 pages | links to the SNF cleaning SOP PDF |
| 48 | curl | snfguide ... e241_rh_mc_finalreport.pdf (Chen and Hocking 2021) | 2026-12-29 | 1 pdf | chamber not cleaned after Cu growths; Cu on top heater ring |
| 49 | curl / WebFetch | Edison q1 OA copies: aml.iaamonline.org (Kim 2022), sciencedirect (Li 2013), mdpi (Boudaden 2018), research.ed.ac.uk (Wang 2009) | 2026-12-29 | 4 targets | 520 / 403 / 403 (curl) but MDPI HTML via WebFetch read; others abstract-only |
| 50 | WebFetch | cambridge.org page of Hossain-Pas and Pas 1997 (MRS 470-201) | 2026-12-29 | 1 page | introduction only, paywalled; not used |
| 51 | curl | Moorfield nanoCVD-8G and nanoCVD-WG brochures (qdusa.com) | 2026-12-29 | 2 pdfs | faster cycles, "easy servicing"; no maintenance numbers |
| 52 | OpenAlex | cluster tool availability reliability robot failure semiconductor equipment | 2026-12-29 | 4666 | nothing usable |
| 53 | OpenAlex | equipment availability epitaxy reactor maintenance downtime susceptor | 2026-12-29 | 5 | nothing usable |

Blocked or stopped in this session: Google Patents served a captcha page for US 4,657,616 on one fetch, and USPTO,
Justia and FreePatentsOnline returned 403, so that patent was left; Semantic Scholar returned HTTP 429 three times;
RIT, Swansea, Springer (503), ScienceDirect, an IOP-hosted repository and Advanced Materials Letters PDFs did not load.

### Q2, cold-wall failure modes (helper session)

No Pi browser was used in this session.

| No. | Engine or route | Query or document | Date | Hits | What was useful |
|---|---|---|---|---|---|
| 1 | OpenAlex | carburization tantalum filament hot filament diamond CVD | 2026-12-29 | 78 | Okoli 1991 (HAL OA); Oliphant 2008 thesis (CNT HWCVD filament carburization) |
| 2 | OpenAlex | Paschen curve hydrogen breakdown voltage minimum | 2026-12-29 | 988 | Korolov & Donko 2015 H2 (arXiv, read); Massarczyk 2017 (arXiv, read); Fu 2020 review (IOP PDF 403 from runner); Shager 2019 (server timed out after 134 s) |
| 3 | OpenAlex | breakdown voltage methane Paschen | 2026-12-29 | 458 | nothing specific to CH4 in top 8 |
| 4 | OpenAlex | Paschen curve ethylene breakdown | 2026-12-29 | 317 | Van Brunt 1984 NBS TN 1185 bibliography; no C2H4 Paschen data in top 8 |
| 5 | OpenAlex | Lisovskiy Paschen law validation | 2026-12-29 | 36 | Fu, Zhang, Verboncoeur 2020 tutorial review (IOP PDF 403 from runner, not read) |
| 6 | WebSearch | Paschen minimum breakdown voltage table hydrogen argon helium nitrogen methane Torr cm minimum sparking potential | 2026-12-29 | 10 | Lisovskiy 2000 J Phys D (Karazin repository OA copy); no CH4 table |
| 7 | OpenAlex | dc breakdown methane low pressure breakdown curve | 2026-12-29 | 8228 | none on CH4 breakdown curves in top 8 |
| 8 | OpenAlex | gas breakdown hydrocarbon ethylene acetylene low pressure dc discharge ignition | 2026-12-29 | 205 | none |
| 9 | OpenAlex | argon dc breakdown curve minimum stainless steel cathode Paschen | 2026-12-29 | 289 | Lisovskiy 2000 again; Mathew 2019 (AIP 403 from runner) |
| 10 | OpenAlex | helium Paschen minimum breakdown voltage measured | 2026-12-29 | 804 | none usable |
| 11 | arXiv API | ti:breakdown AND ti:macro AND ti:micro (Fu 2020 review) | 2026-12-29 | 0 | not on arXiv; IOP PDF 403 from runner |
| 12 | web (Auburn ETD) | Chen 2016 MS thesis, Electrical breakdown of gases in subatmospheric pressure | 2026-12-29 | 1 | Table 2.1 minimum breakdown voltages (secondary compilation) |
| 13 | WebFetch | Wikipedia Paschen's law | 2026-12-29 | 1 | Ar 137 V (no source for minima) |
| 14 | OpenAlex | Lisovskiy breakdown methane | 2026-12-29 | 22 | no CH4 Paschen data |
| 15 | OpenAlex | breakdown voltage CH4 Townsend ionization coefficient Paschen curve methane hydrogen mixture | 2026-12-29 | 38 | Radmilovic-Radjenovic 2021 (MDPI 403 from runner) |
| 16 | WebSearch | HeatWave Labs button heater operating environment hydrogen oxygen vacuum maximum temperature terminals | 2026-12-29 | 19 | no datasheet; site is cathode.com (from repo BOM) |
| 17 | web (cathode.com) | HeatWave h_uhv.htm; TB-212; TB-123; TB-169; 102746a1.pdf (image only) | 2026-12-29 | 5 | TB-212 atmosphere and sealed-heater guidance; TB-169 controller voltages 0-9 to 0-30 V (and a 0-120 V unit) |
| 18 | WebSearch | Boralectric pyrolytic boron nitride heater hydrogen atmosphere operating limits datasheet Momentive | 2026-12-29 | 10 | patent snippets: H2 corrodes PG terminal; Ferrovac PBN page |
| 19 | Google Patents (WebFetch) | US7683295B2 | 2026-12-29 | 0 | Google 'sorry' captcha page; stopped using Google Patents |
| 20 | USPTO ppubs / FreePatentsOnline (curl, WebFetch) | US7683295, US6140624, US5343022 | 2026-12-29 | 0 | 403 from runner |
| 21 | WebSearch | carbon of the power-supply terminal was corroded heating element hydrogen patent | 2026-12-29 | 10 | EPO publication server copies of EP1753014B1 and EP1845754A1 (Shin-Etsu) |
| 22 | EPO publication server | EP1753014 B1 (XML), EP1845754 A1 (PDF) | 2026-12-29 | 2 | verified: 75 h failure of PG terminal at 480 C in 1e-2 Pa H2; hydrogen turns PG into methane |
| 23 | OpenAlex | pyrolytic carbon deposition insulator short circuit heater CVD reactor | 2026-12-29 | 93 | nothing on heater shorts |
| 24 | OpenAlex | parasitic deposition heater failure chemical vapor deposition chamber electrical leakage | 2026-12-29 | 1379 | nothing relevant in top 8 |
| 25 | OpenAlex | carbon deposition boron nitride insulator electrical conductivity | 2026-12-29 | 7957 | nothing relevant (h-BN materials papers) |
| 26 | OpenAlex | soot deposition insulator surface leakage current flashover carbon | 2026-12-29 | 28 | outdoor-insulator pollution literature only |
| 27 | OpenAlex DOI lookup | Edison q2 DOIs (Smovzh 2010, Okoli 1991 SCT, Bottin 1997, Finnie 2006, Glerum 2024, Lee 2019 IECR) | 2026-12-29 | 6 | OA copies only for Smovzh (Edinburgh, 403 from runner) and Glerum (Cambridge, read) |
| 28 | Edinburgh Research Explorer, Wiley (curl, WebFetch) | Smovzh 2010 accepted manuscript and full text | 2026-12-29 | 0 | 403 from runner; abstract only |
| 29 | WebSearch | Smovzh 2010 title + pdf | 2026-12-29 | 10 | no other OA copy |
| 30 | Cambridge Apollo | Glerum 2024 thesis PDF (doi:10.17863/CAM.109965) | 2026-12-29 | 1 | read pp. 76-77 (heater element reactivity, Al2O3 sleeve) and p. 95 (carbon on Al2O3 media) |
| 31 | HAL | Okoli, Haubner, Lux 1991 J. Phys. IV (doi:10.1051/jp4:19912111) | 2026-12-29 | 1 | read abstract, sec. 4-5: Ta and W filaments carburize, deform and break |
| 32 | UWC repository | Oliphant 2008 MSc thesis, filament carburization in HWCVD of CNTs | 2026-12-29 | 1 | read abstract, ch. 1 pp. 18 and 28 |
| 33 | Ferrovac (curl, WebFetch) | PBN heating page | 2026-12-29 | 0 | HTTP 429; stopped |
| 34 | WebSearch | Momentive Boralectric heater datasheet PBN PG heater ammonia hydrogen MOCVD operating atmosphere temperature | 2026-12-29 | 16 | Momentive product page (UHV, 1700 C); Neyco distributor; no H2 or hydrocarbon rating found |
| 35 | OpenAlex | minimum arc voltage minimum arc current electrical contacts carbon electrodes | 2026-12-29 | 17030 | Germer 1951 (closed); nothing citable on minimum arc voltage read |
| 36 | OpenAlex | thermionic low voltage arc discharge hot filament hydrogen below ionization potential | 2026-12-29 | 478 | Compton 1922; Duffendack 1922 low-voltage arcs in H2 (archive.org zip, not read) |
| 37 | OpenAlex | arcing DC plasma enhanced chemical vapor deposition carbon nanotubes arc suppression | 2026-12-29 | 697 | reviews only; nothing on arcing |
| 38 | WebSearch | arcing dc PECVD vertically aligned carbon nanotubes acetylene ammonia cathode heater arc problem | 2026-12-29 | 10 | ORNL patents: heater plate is the plasma cathode in DC-PECVD (not read); nothing on arcing |
| 39 | WebSearch | type K thermocouple reducing atmosphere hydrogen carburizing green rot drift guidance ASTM manual | 2026-12-29 | 10 | vendor pages (WIKA, control.com, Omega: 403/410 from runner); instrumentationtools page read by WebFetch |
| 40 | OpenAlex | carbon nanotube growth microheater electrical short carbon deposition electrodes failure | 2026-12-29 | 147 | Roy 2020 thesis (NVA JS page, not read); Ubnoske 2016 (403) |
| 41 | OpenAlex | in situ TEM MEMS heater carbon deposition short circuit chip failure | 2026-12-29 | 216 | nothing direct |
| 42 | OpenAlex | substrate heater lifetime hydrogen hydrocarbon atmosphere CVD graphite heater degradation | 2026-12-29 | 227 | nothing direct |
| 43 | web (cathode.com) | HeatWave 101275K.pdf drawing table | 2026-12-29 | 1 | O2/UHV ceramic-body heaters; 'strain relief' note |
| 44 | WebSearch | tectra Boralectric heater oxygen hydrogen compatible operating atmosphere PBN substrate heater vacuum 1200 C | 2026-12-29 | 10 | I Squared R SiC element atmosphere table (read); Riber oxygen heater |
| 45 | OSTI | Carpena-Nunez 2019 accepted manuscript (doi:10.1021/acsnano.9b01382) | 2026-12-29 | 1 | read Results and Methods: by-products from heater and holder redeposit; in situ vs ex situ Fe (for Q3) |
| 46 | archive.org | Duffendack 1922 Phys Rev 20:665 (low-voltage arcs in H2) | 2026-12-29 | 1 | read Synopsis: hot-cathode arcs in H2 at 16.3 V (molecule), 13.7 and 10.0 V (dissociated) |
| 47 | db-thueringen | Martel 2018 dissertation, series arc faults (minimum arc voltage and current) | 2026-12-29 | 1 | read sec. 4.2.2: minimum arc 13 V/0.45 A (Cu), 20 V/0.01 A (carbon) at 100 kPa air |
| 48 | OpenAlex | platinum silicon contamination reducing atmosphere hydrogen embrittlement thermocouple silica | 2026-12-29 | 98 | NIST SP 250-35 (read in part; no Pt reducing-atmosphere guidance found in it) |
| 49 | OpenAlex | platinum rhodium thermocouple hydrogen atmosphere silicon pickup failure | 2026-12-29 | 41 | nothing usable |
| 50 | OpenAlex | ion source carbon deposition insulator short lifetime carbon implantation | 2026-12-29 | 4241 | nothing usable in top 7 |
| 51 | OpenAlex | carbon deposit insulator conductive path leakage current vacuum feedthrough hydrocarbon | 2026-12-29 | 73 | Zhu 2006 W&M dissertation (RF PECVD of carbon nanosheets; read by grep: no heater shorts reported) |
| 52 | web (WebFetch) | instrumentationtools.com thermocouples green rot page | 2026-12-29 | 1 | Type K green rot in low-O2 atmospheres; reads low; Type N or purged thermowell |
| 53 | web (isquaredrelement.com) | I Squared R, SiC heating element use by atmosphere, rev. 3 2023 | 2026-12-29 | 1 | H2: 1300 C, 5 W/cm2; hydrocarbons/methane: 1315 C, 3 W/cm2, 'hot spotting from C pick-up' |
| 54 | repo (read only) | cad/library/heatwave-labs/102746/part.yaml | 2026-12-29 | 1 | 102746 is all-alumina with an exposed Pt/Rh wire element, 14 runs at 0.060 in. pitch; about 1 ohm hot; 10 V/10 A supply |
| 55 | repo (read only) | research/edison/2026-12-15-cold-vs-hot-wall/README.md | 2026-12-29 | 1 | Dee 2019 bake-out quote (verified in that study) |
| 56 | Edison (task 2) | q2-heater-failure-modes, task ca267120-16c7-4d81-af00-665afcdd7552 | 2026-12-29 | 23 refs listed | checked against full text where open (README, Q2 and Disagreements) |
| 57 | WebSearch | methane Paschen curve minimum breakdown voltage measured dc methane Torr cm Townsend breakdown CH4 electrodes | 2026-12-29 | 10 | no CH4 minimum found; Ar-CH4 detector paper (arXiv 2107.07521, not read) |
| 58 | WebSearch | "cold wall" CVD carbon nanotube thesis heater "shorted" OR "short circuit" carbon deposits on heater leads | 2026-12-29 | 10 | Swansea e-thesis cronfa64904 (cold-wall CVD with a ceramic heater in a 50 mm quartz tube): download timed out after 120 s and WebFetch got no answer; not read |

### Q3 and Q4, catalyst air exposure and in-place deposition (main session)

| No. | Engine or route | Query or target | Date | Hits | Useful |
|---|---|---|---|---|---|
| 1 | OpenAlex search | air exposure catalyst carbon nanotube forest growth Fe Al2O3 | 2026-12-29 | 472 | Wirth 2012 (OA, read), Oida 2011 (OA, read), Bayer 2011 |
| 2 | OpenAlex search | in situ X-ray photoelectron spectroscopy catalyst support interactions carbon nanotube forests | 2026-12-29 | 1445 | Mattevi 2008 (no reachable copy), Dee 2019 |
| 3 | OpenAlex search | Fe catalyst oxidation state XPS carbon nanotube growth reduction hydrogen alumina | 2026-12-29 | 4996 | Morgan 2007 MIT thesis (OA, read) |
| 4 | OpenAlex search | catalyst aging storage time carbon nanotube growth thin film | 2026-12-29 | 10445 | nothing on aging |
| 5 | OpenAlex search | without air exposure catalyst deposition carbon nanotube growth ultrahigh vacuum | 2026-12-29 | 3467 | nothing new |
| 6 | OpenAlex search | statistical analysis variation laboratory growth carbon nanotube forests | 2026-12-29 | 3928 | Oliver 2013 (abstract), Polsen 2013 and Vincent 2014 theses (Vincent read; Polsen behind a challenge) |
| 7 | OpenAlex search | moisture transients carbon nanotube forest atmospheric pressure consistency | 2026-12-29 | 145 | Shi 2017 (OSTI, read), Najaf Tomaraei 2024 (abstract) |
| 8 | OpenAlex search | Highly consistent atmospheric pressure synthesis of carbon nanotube forests by mitigation of moisture transients | 2026-12-29 | 199 | Li 2016 (MIT DSpace, read) |
| 9 | OpenAlex search | catalyst film exposed to air before growth carbon nanotube forest height reproducibility | 2026-12-29 | 765 | nothing new |
| 10 | OpenAlex search | in situ catalyst deposition chemical vapor deposition carbon nanotubes no air exposure sputtering transfer vacuum | 2026-12-29 | 3201 | nothing new |
| 11 | OpenAlex search | vacuum transfer catalyst Fe Al2O3 carbon nanotubes cluster tool interconnect | 2026-12-29 | 117 | nothing new |
| 12 | OpenAlex search | freshly deposited catalyst carbon nanotube growth aged catalyst | 2026-12-29 | 1702 | nothing |
| 13 | OpenAlex search | catalyst shelf life carbon nanotube growth ambient storage | 2026-12-29 | 2193 | nothing |
| 14 | OpenAlex search | iron catalyst film oxidation ambient storage carbon nanotube yield days | 2026-12-29 | 4057 | nothing |
| 15 | OpenAlex search | in situ deposited iron catalyst carbon nanotube growth without breaking vacuum | 2026-12-29 | 5243 | Morgan 2007 again |
| 16 | OpenAlex search | autonomous materials synthesis machine learning robotics thin film vacuum robot | 2026-12-29 | 2467 | Shimizu 2020 (CC BY, read) |
| 17 | OpenAlex search | cluster tool carbon nanotube growth catalyst deposition without air exposure | 2026-12-29 | 6805 | nothing |
| 18 | OpenAlex search | electron beam evaporator operating pressure filament hydrogen hydrocarbon contamination | 2026-12-29 | 2263 | nothing (manuals came from web search, No. 33) |
| 19 | OpenAlex search | vacuum suitcase sample transfer ultrahigh vacuum air-sensitive samples | 2026-12-29 | 145 | background only |
| 20 | arXiv API | ti:"Autonomous materials synthesis" (and an all-fields variant) | 2026-12-29 | 2 | no preprint of Shimizu 2020 |
| 21 | OpenAlex search | Esconjauregui ultrahigh density vertically aligned carbon nanotube forests interconnects cyclic catalyst | 2026-12-29 | 19 | none |
| 22 | Crossref query.bibliographic | Growth of ultrahigh density vertically aligned carbon nanotube forests for interconnects | 2026-12-29 | top 3 shown | Esconjauregui 2010 (abstract only; no copy reachable) |
| 23 | OpenAlex search | graphene growth ethylene ultrahigh vacuum electron beam evaporator in situ chemical vapor deposition chamber high pressure cell | 2026-12-29 | 572 | nothing |
| 24 | OpenAlex search | integrated sputtering chemical vapor deposition system carbon nanotube catalyst in situ transfer load lock | 2026-12-29 | 438 | nothing |
| 25 | OpenAlex search | Cantoro catalytic chemical vapor deposition single-wall carbon nanotubes low temperatures | 2026-12-29 | 307 | nothing |
| 26 | OpenAlex search | ultrahigh vacuum chemical vapor deposition carbon nanotubes catalyst evaporated in situ | 2026-12-29 | 2941 | nothing |
| 27 | OpenAlex search | magnetic transfer arm load lock carbon nanotube chemical vapor deposition sample exchange | 2026-12-29 | 234 | nothing |
| 28 | Semantic Scholar search | effect of air exposure of iron catalyst on carbon nanotube growth | 2026-12-29 | HTTP 429 (four tries) | none |
| 29 | Semantic Scholar search | in situ catalyst deposition carbon nanotube growth without air exposure | 2026-12-29 | HTTP 429 (four tries) | none |
| 30 | OpenAlex DOI lookups | 24 DOIs (Edison q3 and q4 leads, Oliver 2013, Mattevi 2008, Hofmann 2009, Shi 2017, Dee 2019, Rao 2020, Ahmad 2019, Esconjauregui 2010, Lee 2019, Najaf Tomaraei 2024, Lee 2021, de los Arcos 2009, Shi 2017 Green Chem.) | 2026-12-29 | 24 | abstracts and open copies (OSTI, Zenodo, TU/e, Europe PMC) |
| 31 | OpenAlex cites (forward) | works citing Oliver 2013 ACS Nano (W2097845215), sorted by citations | 2026-12-29 | 79 | Li 2016, Shi 2017, Dee 2019, Meshot 2019; no catalyst-aging study |
| 32 | OpenAlex search | Isolating the roles of hydrogen exposure and trace carbon contamination | 2026-12-29 | 22007 (title match first) | Carpena-Núñez 2019 (OSTI, read) |
| 33 | WebSearch | electron beam gun evaporation source maximum operating pressure 1x10-4 Torr filament arcing manual | 2026-12-29 | 10 links | Thermionics RCRF, Telemark 241 and Oxford EGN4 manuals (all read) |
| 34 | WebSearch | carbon nanotube growth catalyst deposited in situ without breaking vacuum cluster tool PVD module CVD chamber transfer interconnect | 2026-12-29 | 10 links | Tokyo Electron US 8,728,917 (read through the fetch tool) |
| 35 | WebSearch | UHV vacuum suitcase sample transfer price Ferrovac VSN40S cost | 2026-12-29 | 15 links | Ferrovac price page (read through the Pi browser) |
| 36 | WebSearch | inert atmosphere sample transfer vessel XPS glovebox price "transfer vessel" argon air-sensitive sample holder cost | 2026-12-29 | 17 links | no transfer-vessel price; glovebox list prices only |
| 37 | WebSearch | imec 300 mm carbon nanotube growth cluster tool catalyst deposition PVD transferred under vacuum to CVD chamber "without breaking vacuum" | 2026-12-29 | 10 links | TECHNOTUBES (EU project) and US 8,545,936 (snippet only; Google Patents captcha, FreePatentsOnline 403) |
| 38 | WebSearch | par.nsf.gov Bedewy "vacuum baking" carbon nanotubes data analytics robustness chemical vapor deposition | 2026-12-29 | 10 links | NSF PAR accepted manuscripts of Lee 2019 and Tomaraei 2021 (both read) |
| 39 | Pi browser | pubs.acs.org full text of Oliver 2013 | 2026-12-29 | 1 page | Cloudflare challenge; stopped |
| 40 | Pi browser | Deep Blue record of Polsen 2013 thesis | 2026-12-29 | 1 page | challenge page; stopped |
| 41 | Pi browser | pubs.aip.org Shimizu 2020 | 2026-12-29 | 1 page | challenge page; the fetch tool reached the CC BY text instead |
| 42 | Pi browser | ferrovac.com UHV suitcase package | 2026-12-29 | 1 page | read (prices) |
| 43 | Pi browser | Google Scholar: "air exposure" iron catalyst "carbon nanotube forest" "in situ" deposited | 2026-12-29 | 1 page | "unusual traffic" captcha; Scholar not used again this run |
| 44 | Pi browser | MPG PuRe record of Mattevi 2008 | 2026-12-29 | 1 page | "not a bot" page; stopped |
| 45 | Runner, plain fetch | MIT DSpace REST (Li 2016, Vincent 2014, Morgan 2007), OSTI (Carpena-Núñez 2019, Dee 2019, Shi 2017, Maan 2020), Zenodo (Bertoni 2004), TU/e (Oida 2011), Cambridge Apollo (Wirth 2012), Europe PMC (Park 2025), Copernicus (Tanner 2013), NSF PAR (Lee 2019, Tomaraei 2021) | 2026-12-29 | 16 files | all read for the passages cited |
| 46 | Runner, plain fetch | Deep Blue, MPG PuRe, AIP PDF, Google Patents, FreePatentsOnline, ferrovac.com | 2026-12-29 | — | 403, 429 or captcha; routed as above or left |
| 47 | Runner, plain fetch | cronfa.swan.ac.uk record 64904 (the Swansea cold-wall thesis lead from the Q2 log, No. 58) | 2026-12-29 | — | connection timed out after 133 s; not read |
| 48 | OpenAlex DOI lookup, then plain fetch | Hofmann 2009 (doi:10.1021/jp808560p) repository copies: MPG edoc, Cambridge engineering publications, CiteSeerX | 2026-12-29 | 5 locations | none reachable (host not found; 429 and 404); stays abstract-only |
| 49 | curl through the Pi tunnel | Smovzh 2010 accepted manuscript PDF at research.ed.ac.uk | 2026-12-29 | — | Cloudflare challenge page (403); stopped |
| 50 | Pi browser | research.ed.ac.uk landing page of Smovzh 2010 | 2026-12-29 | 1 page | Cloudflare challenge; stopped, not retried; Smovzh stays abstract-only |

## Papers read and what was checked

Tags as in the README: `verified-full-text` (checked against the document itself this session), `web-page` (a
vendor, facility or patent page read in full), `abstract-only`, and `Edison` (Edison's reading, not checked).

### Q1, uptime and idle time

| Source | Route | Tag and what was checked |
|---|---|---|
| Dataquest 1989, *Multi-Client Productivity Study*, no DOI | [Computer History Museum archive PDF](https://archive.computerhistory.org/resources/access/text/2013/04/102723214-05-01-acc.pdf) (scan) | `verified-full-text`: executive-summary quote; "Summary equipment performance" table on scan p. 13, read from the page image because the OCR garbled one cell |
| Helms et al. 1999, *Solid State Technology* (Nov.), no DOI | [SST archive](https://sst.semiconductor-digest.com/issue/?id=18747) | `verified-full-text`: 98 % and 94 % uptimes; LPCVD MTBF over 1000 h; tube changes quarterly or semiannually |
| Claasen et al. 1998, MRS Proc. 525, [doi:10.1557/PROC-525-3](https://doi.org/10.1557/PROC-525-3) | publisher's free excerpt | `verified-full-text`: Table III MTBF and MTTR inputs for batch and single-wafer polysilicon |
| Hasper, Claasen-Vujcic and Noben 2002, ECS meeting abstract, no DOI | [ECS PDF](https://www.electrochem.org/dl/ma/201/pdfs/0701.pdf) | `verified-full-text` (one page): batch furnaces "outperform single wafer tools in reliability"; a vendor's view without numbers |
| Hayes and Davies 1989, US 4,795,880 | [Google Patents](https://patents.google.com/patent/US4795880A/en) | `verified-full-text`: background, tube clean after 5 µm (10 to 20 deposition hours), 10 to 20 % of time |
| Moore 1991, US 5,053,247 | [patent PDF](https://patentimages.storage.googleapis.com/c2/7e/1c/c4620d443e28fc/US5053247.pdf) | `verified-full-text`: barrel epi bell jar wall "is cold" |
| Bondestam and Lindfors 2005, US 6,939,579 B2 | [Google Patents](https://patents.google.com/patent/US6939579B2/en) | `verified-full-text`: "a cold-wall design is an advantage" |
| Fugardi et al. 2005, ISSM, [doi:10.1109/ISSM.2005.1513310](https://doi.org/10.1109/ISSM.2005.1513310) | abstract | `abstract-only`: availability "20% below plan"; particles from wall deposits |
| Liddle et al. 2020, *J. Res. NIST*, [doi:10.6028/jres.125.009](https://doi.org/10.6028/jres.125.009) | open access | `verified-full-text`: sections 9 to 11; "Tool Hours: 33407"; about 50 % use; work "offloaded" from an unreliable tool |
| University of Washington WNF annual reports FY2016 and FY2018, no DOI | [FY2016](https://www.wnf.uw.edu/wp-content/uploads/2016/10/UW_AnnualReport_2015-2016.pdf), [FY2018](https://www.wnf.uw.edu/wp-content/uploads/2018/11/WNF-Annual-Report.pdf) | `web-page`: 97.4 % average uptime; over 95 % on a 24/7 basis |
| Wang and Neumann 2015, Stanford EE412 report, no DOI | [SNF PDF](https://snfguide.stanford.edu/files/sections/diplayfiles/ncwang_cmneumann_ee412_final_paper_graphenedev_final.pdf) | `verified-full-text`: pp. 2 and 21 to 23; more than 100 growths; heater short to ground and arc discharge; "bi-annual" clean |
| Stanford SNF SOP "Cleaning the Aixtron BM", no DOI | [SNF PDF](https://snfguide.stanford.edu/files/sections/diplayfiles/e241_rh_mc_sop.pdf) | `web-page`: "annual or biannual"; heater stack teardown; at least 3 days of quartz bakes |
| Chen and Hocking 2021, Stanford ENGR 241 report, no DOI | [SNF PDF](https://snfguide.stanford.edu/files/sections/diplayfiles/e241_rh_mc_finalreport.pdf) | `web-page`: the Black Magic had "not been cleaned from previous copper growths" |
| Pitner and Swoboda 2015, Stanford EE412 report, no DOI | [SNF PDF](https://snfguide.stanford.edu/files/sections/diplayfiles/firstnano_startup_ee412_-_final_report_-_g.pitner_-_r._swoboda.pdf) | `web-page`: 19 good, 4 OK and 1 bad of 24 growths; 1 h O₂ clean at 1050 °C |
| Bointon et al. 2015, *Adv. Mater.*, [doi:10.1002/adma.201501600](https://doi.org/10.1002/adma.201501600) | arXiv:1506.08569 (CC BY) | `verified-full-text`: about 20 min per cold-wall run against "typically > 70 minutes" hot-wall |
| Boudaden et al. 2018, *Appl. Sci.*, [doi:10.3390/app8060846](https://doi.org/10.3390/app8060846) | MDPI HTML | `verified-full-text`: sections 3.2 and 3.3; cleaning interval during the 500-wafer run not stated |
| Kim et al. 2022, *Adv. Mater. Lett.*, [doi:10.5185/amlett.2022.011685](https://doi.org/10.5185/amlett.2022.011685) | abstract (PDF returned HTTP 520) | `abstract-only`: daily cleaning of the ceramic reactor tube |
| Li, Habuka et al. 2013, *Phys. Procedia*, [doi:10.1016/j.phpro.2013.07.059](https://doi.org/10.1016/j.phpro.2013.07.059) | abstract (ScienceDirect 403) | `abstract-only`: ClF₃ reactor cleaning "could be rapid"; Edison's numbers not checked |
| US 4,657,616 ("In-situ CVD chamber cleaner") | search snippet | not read (Google Patents captcha; USPTO, Justia and FreePatentsOnline 403) |
| Ritter et al. 2000, [doi:10.1016/S0921-5107(99)00464-X](https://doi.org/10.1016/S0921-5107(99)00464-X); Wright Williams & Kelly 2006 cost-of-ownership note; Wang et al. 2009, [doi:10.1088/0957-4484/20/48/485203](https://doi.org/10.1088/0957-4484/20/48/485203) | not reachable (Wang: abstract) | `Edison` |

### Q2, cold-wall failure modes

| Source | Route | Tag and what was checked |
|---|---|---|
| Carpena-Núñez et al. 2019, *ACS Nano*, [doi:10.1021/acsnano.9b01382](https://doi.org/10.1021/acsnano.9b01382) | OSTI accepted manuscript | `verified-full-text`: contamination from "the processing history of the chamber and heating element"; by-products re-deposited after the O₂ anneal |
| Dee et al. 2019, *Chem. Mater.*, [doi:10.1021/acs.chemmater.8b03627](https://doi.org/10.1021/acs.chemmater.8b03627) | read in the 2026-12-15 study | `verified-full-text` then: 900 °C, 20 min bake-out before each run |
| Smovzh et al. 2010, *Chem. Vap. Deposition*, [doi:10.1002/cvde.201006842](https://doi.org/10.1002/cvde.201006842) | abstract (Edinburgh copy and Wiley 403) | `abstract-only`; the bridging and breakdown numbers are `Edison` |
| Glerum 2024, PhD thesis, Cambridge, [doi:10.17863/CAM.109965](https://doi.org/10.17863/CAM.109965) | Apollo, open access | `verified-full-text`: printed pp. 76 to 77 (elements in process gas) and 95 (carbon on alumina) |
| Shin-Etsu, EP 1 753 014 B1 (2009), no DOI | [EPO XML](https://data.epo.org/publication-server/rest/v1.2/patents/EP1753014NWB1/document.xml) | `verified-full-text`: Background, Example 1, Comparative Example (terminal corroded, open after 75 h) |
| Shin-Etsu, EP 1 845 754 A1 (2007), no DOI | [EPO PDF](https://data.epo.org/publication-server/rest/v1.2/patents/EP1845754NWA1/document.pdf) | `verified-full-text`: para. 0006, H₂ turns PG into methane |
| Okoli, Haubner and Lux 1991, *J. Phys. IV*, [doi:10.1051/jp4:19912111](https://doi.org/10.1051/jp4:19912111) | HAL | `verified-full-text`: abstract, sections 4 and 5 |
| Okoli, Haubner and Lux 1991, *Surf. Coat. Technol.*, [doi:10.1016/0257-8972(91)90329-U](https://doi.org/10.1016/0257-8972(91)90329-U) | closed, no abstract | `Edison`: carbide expansion figures |
| Oliphant 2008, MSc thesis, University of the Western Cape, no DOI | [repository PDF](https://uwcscholar.uwc.ac.za/bitstreams/65fcafbe-8e0b-49bc-8f16-2a89bff868e2/download) | `verified-full-text`: abstract; chapter 1, pp. 18 and 28 |
| I Squared R 2023, SiC element use by atmosphere, rev. 3, no DOI | [vendor PDF](https://isquaredrelement.com/wp-content/uploads/2023/09/Atmospheres-rev-3-2023.pdf) | `web-page`: H₂ and hydrocarbon limits and loadings |
| Korolov and Donkó 2015, *Phys. Plasmas*, [doi:10.1063/1.4929858](https://doi.org/10.1063/1.4929858) | arXiv:1512.08726 | `verified-full-text`: sec. IV.A, H₂ minimum 290 V at 1.2 Torr cm |
| Lisovskiy, Yakovin and Yegorenkov 2000, *J. Phys. D*, [doi:10.1088/0022-3727/33/21/310](https://doi.org/10.1088/0022-3727/33/21/310) | Kharkiv repository | `verified-full-text`: sec. 4, Fig. 2 (N₂); sec. 5 (soot-covered cathode) |
| Massarczyk et al. 2017, *JINST*, [doi:10.1088/1748-0221/12/06/P06019](https://doi.org/10.1088/1748-0221/12/06/P06019) | arXiv:1612.07170 | `verified-full-text`: sec. III.A, gaps under 25 µm |
| Chen 2016, MS thesis, Auburn University, no DOI | [Auburn ETD](https://etd.auburn.edu/bitstream/handle/10415/5207/Chen_Thesis%205.13.2016.pdf?sequence=2) | `verified-full-text`: Table 2.1, p. 9 (a compilation without per-row sources) |
| Duffendack 1922, *Phys. Rev.*, [doi:10.1103/PhysRev.20.665](https://doi.org/10.1103/PhysRev.20.665) | archive.org scan | `verified-full-text`: Synopsis, hot-cathode arcs in H₂ at 10 to 16 V |
| Martel 2018, Dr.-Ing. dissertation, TU Ilmenau, no DOI (urn:nbn:de:gbv:ilm1-2017000635) | [db-thueringen PDF](https://www.db-thueringen.de/servlets/MCRFileNodeServlet/dbt_derivate_00040316/ilm1-2017000635.pdf) | `verified-full-text`: sec. 4.2.2, minimum arc voltage and current at 100 kPa |
| HeatWave Labs TB-212, TB-169 and the UHV heater page, no DOI | [TB-212](https://www.cathode.com/pdf/tb-212%20specifying%20heaters.pdf), [TB-169](https://www.cathode.com/pdf/tb-169.pdf), [product page](https://www.cathode.com/h_uhv.htm) | `web-page`: atmosphere to be stated; materials; "shielded from but not sealed"; the 102746's O₂ rating; controller voltages |
| instrumentationtools.com, thermocouple green rot, no DOI | [page](https://instrumentationtools.com/thermocouples-green-rot-effect) | `web-page` (weak secondary source) |
| Bottin, McCurdy and Fisher 1997, *Rev. Sci. Instrum.*, [doi:10.1063/1.1148078](https://doi.org/10.1063/1.1148078) | abstract | `abstract-only`; construction details are `Edison` |
| Finnie et al. 2006, *Carbon*, [doi:10.1016/j.carbon.2006.06.039](https://doi.org/10.1016/j.carbon.2006.06.039) | closed, no abstract | `Edison` |
| NIST SP 250-35 (thermocouple calibration) | NIST PDF, read in part | no guidance on Pt thermocouples in reducing atmospheres found in the sections read |
| Momentive PBN and PG heater pages | search summaries | `abstract-only`: UHV and "chemically inert to most corrosive gases"; pages not read |

### Q3 and Q4, catalyst air exposure and in-place deposition

| Source | Route | Tag and what was checked |
|---|---|---|
| Li et al. 2016, J. Phys. Chem. C 120, 11277, [doi:10.1021/acs.jpcc.6b02878](https://doi.org/10.1021/acs.jpcc.6b02878) | oa (MIT DSpace author manuscript) | `verified-full-text`: Table 2 CVs; "only 4.0% with the decoupled recipe, compared to 20%" (PDF p. 7); catalyst sputtered, diced and solvent-sonicated (Methods, PDF p. 3); moisture sources (introduction); magnetic transfer arm |
| Carpena-Núñez et al. 2019, ACS Nano 13, 8736, [doi:10.1021/acsnano.9b01382](https://doi.org/10.1021/acsnano.9b01382) | oa (OSTI 1571415, BNL accepted manuscript) | `verified-full-text`: Table 1; Figs. 3 and 5; about 27 µm (in-situ) against up to about 100 µm (PDF p. 12); summary quote (PDF p. 17); SPECS EBE-4 in the load lock at about 2×10⁻⁸ Torr, gate valve; carbon by-products from the holder and heating element (Methods, PDF p. 27). C₂H₂ given as 10 mTorr in the text and 0.1 Torr in the Methods |
| Wirth et al. 2012, Chem. Mater. 24, 4633, [doi:10.1021/cm301402g](https://doi.org/10.1021/cm301402g) | oa (Cambridge Apollo, submitted version) | `verified-full-text`: oxide layer "due to the air exposure during sample storage/transfer" (PDF p. 5); residual carbon "from catalyst preparation, air transfer, and/or the CVD reactor" (PDF p. 8) |
| Oida, McFeely and Bol 2011, J. Appl. Phys. 109, 064304, [doi:10.1063/1.3552306](https://doi.org/10.1063/1.3552306) | oa (TU/e repository) | `verified-full-text`: four vacuum-linked chambers, "without breaking vacuum"; O₂ dose fully oxidizes 0.3 nm Fe; 2 Torr ethanol CVD at 700 °C (sections II and III.A, Fig. 1) |
| Bertoni et al. 2004, Carbon 42, 440, [doi:10.1016/j.carbon.2003.11.005](https://doi.org/10.1016/j.carbon.2003.11.005) | oa (Zenodo accepted manuscript) | `verified-full-text`: in-situ sublimed Fe at 10⁻⁸ mbar base; C₂H₂ at 10⁻² mbar; oxidized films grow only amorphous carbon (pp. 440 to 441) |
| Dee et al. 2019, Carbon 153, 196, [doi:10.1016/j.carbon.2019.06.083](https://doi.org/10.1016/j.carbon.2019.06.083) | oa (OSTI accepted manuscript) | `verified-full-text`: Fe "readily oxidizes upon exposure to air" (introduction); "aged" tube observation; tube oxidized at 875 °C before each run; heights about 1 against about 2.3 mm; density about 4-fold at 3 min (section 3) |
| Shi et al. 2017, Nanoscale 9, 5222, [doi:10.1039/c6nr09802a](https://doi.org/10.1039/c6nr09802a) | oa (OSTI) | `verified-full-text`: 0 to 800 ppm O₂: particle density 2056 to 456 µm⁻², 12 to 17 nm, CNT diameter 4.8 to 6.4 nm (Fig. 1 text) |
| Lee, Abdulhafez and Bedewy 2019, Ind. Eng. Chem. Res. 58, 11999, [doi:10.1021/acs.iecr.9b01725](https://doi.org/10.1021/acs.iecr.9b01725) | oa (NSF PAR 10104376, accepted manuscript) | `verified-full-text`: CV about 0.6 to about 0.1 with 200 °C vacuum bake (Fig. 4, section 3.3); air bake at 1000 °C before every growth |
| Tomaraei et al. 2021, J. Micro Nano-Manuf. 9, 011002, [doi:10.1115/1.4050010](https://doi.org/10.1115/1.4050010) | oa (NSF PAR 10310961, accepted manuscript) | `verified-full-text` (abstract and introduction): He purifier plus support-wafer redesign cut height variability 17-fold |
| Park et al. 2025, ACS Omega, [doi:10.1021/acsomega.5c03084](https://doi.org/10.1021/acsomega.5c03084) | oa (Europe PMC, PMC12444553) | `verified-full-text`: oxide catalyst films "could be stored for many months without degradation in performance" (Methods) |
| Tanner and Jensen 2013, Mech. Sci. 4, 397, [doi:10.5194/ms-4-397-2013](https://doi.org/10.5194/ms-4-397-2013) | oa (Copernicus) | `verified-full-text`: H₂ "to reduce the iron oxide that forms between photolithography and growth steps" (p. 399) |
| Shimizu et al. 2020, APL Mater. 8, 111110, [doi:10.1063/5.0020370](https://doi.org/10.1063/5.0020370) | oa (CC BY; full-text HTML through the fetch tool's CDN route) | `verified-full-text`: hexagonal chamber with six satellite chambers and a load lock; "The robotic arm performs all sample transfers"; "∼2 h per sample", about 12 a day; sputtering at 0.50 Pa; transfer pressure not stated |
| Maan et al. 2020, Rev. Sci. Instrum. 91, 026104, [doi:10.1063/1.5119166](https://doi.org/10.1063/1.5119166) | oa (OSTI) | `verified-full-text`: battery-powered 67 L/s turbo and getter; 1.6×10⁻⁹ Torr suitcase base pressure |
| Morgan 2007, B.S. thesis, MIT, [hdl:1721.1/44816](https://hdl.handle.net/1721.1/44816) | oa (MIT DSpace) | `verified-full-text`: Al₂O₃ and Fe e-beam "without breaking vacuum" (3.1); catalyst "exposed to air for over one year" (5.3); 0.9 mm carpets (conclusions) |
| Vincent 2014, S.M. thesis, MIT, [hdl:1721.1/89984](https://hdl.handle.net/1721.1/89984) | oa (MIT DSpace) | `verified-full-text`: humidity "the major known variable"; first-of-day growths taller (1.2.1); nominal 1 nm Fe "actually is between 1.0nm and 1.4nm" (1.2.2) |
| Oxford Applied Research EGN4 mini e-beam evaporator manual, no DOI | [Purdue copy](https://engineering.purdue.edu/CMUXE/Manuals/Oxford%20Evaporator/Oxford%20-%20EGN4%20(evaporator).pdf) | `verified-full-text`: "Operating pressure: Typically <1x10-7mbar"; 2 kV on the rod; gas discharge if the rod is not outgassed |
| Thermionics Laboratory RCRF 3 kW rod-fed e-gun manual, no DOI | [KTH copy](https://www.nanophys.kth.se/nanolab/sputnik/RCRF_3kWRodFedeGunManual.pdf) | `verified-full-text`: below 5×10⁻⁴ Torr; filament life 200 to 800 h, shortened by the gas present; coating flakes, shorting; crucible build-up contaminates the melt |
| Telemark 241 multi-pocket e-beam source manual, no DOI | [Utah copy](https://www.nanofab.utah.edu/wp-content/uploads/2022/11/E-beam-source-model241.pdf.pdf) | `verified-full-text`: arcing and blue fluorescence: "Pressure is too high" (troubleshooting); the scan's exponent for the operating pressure is unreadable |
| Ferrovac VSN40S(VRV) UHV suitcase page, no DOI | [vendor page](https://ferrovac.com/solutions/uhv-suitcase-package) through the Pi browser | `web-page`: CHF 54,500 and CHF 59,000 (long rod), NEG and ion pump, read 2026-12-29 |
| Tokyo Electron, US 8,728,917 B2 (priority 2011) | [Google Patents](https://patents.google.com/patent/US8728917B2/en) through the fetch tool | `web-page`: vacuum transfer chamber with gate valves to process modules; growth at 66.7 to 667 Pa and 300 to 550 °C; catalyst deposited outside the system |
| Mattevi et al. 2008, J. Phys. Chem. C 112, 12207, [doi:10.1021/jp802474g](https://doi.org/10.1021/jp802474g) | `abstract-only` (ACS and MPG PuRe behind challenge pages) | abstract: Fe²⁺/Fe³⁺ interface states for metallic Fe on Al₂O₃; Edison's reading of in-situ versus air-transferred panels not checked |
| Hofmann et al. 2009, J. Phys. Chem. C 113, 1648, [doi:10.1021/jp808560p](https://doi.org/10.1021/jp808560p) | `abstract-only` | "Graphitic networks do not form on oxidized Fe" |
| Oliver et al. 2013, ACS Nano 7, 3565, [doi:10.1021/nn400507y](https://doi.org/10.1021/nn400507y) | `abstract-only` (ACS challenge) | 280 samples; humidity, barometric pressure, position; more than 50 % less variation |
| Najaf Tomaraei, Abdulhafez and Bedewy 2024, J. Manuf. Sci. Eng. 146, 041001, [doi:10.1115/1.4063965](https://doi.org/10.1115/1.4063965) | `abstract-only` (ASME blocked in the earlier study) | order-of-magnitude yield change with the interim between runs; Edison's 1 to 90 days not checked |
| Lee et al. 2021, Chem. Mater. 33, 6277, [doi:10.1021/acs.chemmater.0c04692](https://doi.org/10.1021/acs.chemmater.0c04692) | `abstract-only` | threefold boost from a 900 °C pretreatment through catalyst lifetime; Edison's Fig. S11 reading (separately annealed Al₂O₃ grew shorter forests) not checked |
| de los Arcos et al. 2009, Carbon 47, 1977, [doi:10.1016/j.carbon.2009.03.049](https://doi.org/10.1016/j.carbon.2009.03.049); Bayer et al. 2011, J. Phys. Chem. C 115, 4359, [doi:10.1021/jp102986f](https://doi.org/10.1021/jp102986f); Hart, Slocum and Royer 2006, Carbon 44, 348, [doi:10.1016/j.carbon.2005.07.008](https://doi.org/10.1016/j.carbon.2005.07.008); Noda et al. 2006, Carbon 44, 1414, [doi:10.1016/j.carbon.2005.11.026](https://doi.org/10.1016/j.carbon.2005.11.026); Schneider et al. 2020, [doi:10.1021/acs.chemmater.0c01895](https://doi.org/10.1021/acs.chemmater.0c01895) | Edison only | used only as labeled "Edison" in the README |

## Access routes and what was blocked

- **Plain fetch from the runner worked for** the OpenAlex, Crossref and arXiv APIs; MIT DSpace (through its REST
  `server/api/core/bitstreams/<id>/content` route, since the download links returned 405); OSTI, NSF PAR, Europe
  PMC, Zenodo, HAL, Cambridge Apollo, TU/e, Copernicus, MDPI, the EPO publication server, archive.org, university
  repositories and theses, vendor PDFs, Stanford SNF and UW WNF documents.
- **Semantic Scholar** returned HTTP 429 on every try (four per query in the main session, three in the Q1
  session) and was replaced by OpenAlex.
- **Blocked from the runner:** Deep Blue, MPG PuRe, the AIP PDF route, FreePatentsOnline, USPTO, Justia, Wiley,
  the Edinburgh repository, IOP PDFs and ScienceDirect (403); Google Patents on some fetches (429 with a captcha page; those
  patents were read from the patent-image PDFs or the fetch tool instead, or left); ferrovac.com (429); Springer (503); Advanced Materials Letters (520); RIT and Swansea
  repositories (did not load).
- **Through the lab Pi's browser (seven pages and one PDF request, no sign-ins):** pubs.acs.org (Oliver 2013) showed a Cloudflare
  challenge; Deep Blue (Polsen 2013 thesis) and pubs.aip.org (Shimizu 2020) showed challenge pages; MPG PuRe
  (Mattevi 2008) showed a "not a bot" page; Google Scholar showed an "unusual traffic" captcha; research.ed.ac.uk (Smovzh 2010) showed a Cloudflare challenge to both curl through the tunnel and the browser. Each was stopped
  at once and not retried, and Scholar was not used again. ferrovac.com loaded and was read. The browser was
  started and stopped three times.
- **Fetch tool:** the CC BY full text of Shimizu 2020 came through the publisher's content-delivery HTML, the
  Tokyo Electron patent through Google Patents' page text, and the thermocouple page directly.
- No PDF, full text or long passage from these sources is committed; quotes in the README are a sentence at most.
