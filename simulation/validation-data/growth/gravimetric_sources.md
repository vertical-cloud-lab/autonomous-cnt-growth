# In-situ gravimetric validation data: query log

Run 10 gravimetric helper, 2026-12-11, 06:28-07:10 UTC. Goal: published in situ mass measurements of CNT
growth (thermogravimetric reactors, thermobalances, oscillating or crystal microbalances), the noise,
drift and buoyancy behavior of balances in hot flowing gas, and other in situ mass-per-area records
(REQ-404). Downloads went to `/tmp/run10/dl/gravimetric/` and were read with `pdftotext -layout` and
PyMuPDF (`python -I`).

| When (UTC) | Engine or site | Query or request | Hits | Kept |
|---|---|---|---|---|
| 06:29 | OpenAlex API | `in situ thermogravimetric carbon nanotube growth kinetics ethylene` | 429 | none: the shared daily budget of the runner's IP was used up (a key needs an email address, so skipped) |
| 06:29 | Semantic Scholar API | `in situ thermogravimetric carbon nanotube growth kinetics` | 429 | none (rate limit) |
| 06:30 | Crossref API | `thermogravimetric in situ carbon nanotube growth kinetics vertically aligned` | 20 | none on gravimetry (height-kinetics papers only) |
| 06:30 | WebSearch | in situ TGA, CNT growth kinetics, ethylene, Fe, thermobalance, deactivation | 10 | Pirard 2010 (ORBi copy), Latorre 2010 (record only) |
| 06:30 | WebSearch | TEOM carbon nanotube growth rate catalyst deactivation | 10 | none directly |
| 06:31 | ORBi (Liege) | Pirard, Heyen, Pirard, Appl. Catal. A 382, 1-9 (2010), PDF | 1 | read; excluded from the gravimetric sets because rates come from mass spectrometry (H2 production) and end-point weighing, not a balance in situ |
| 06:32 | WebSearch | `"oscillating microbalance" carbon nanotubes Holmen Chen TEOM` | 10 | Kvande 2008 J. Catal. (record only; to needs-full-text) |
| 06:32 | WebSearch | thermobalance CNT Fe/Al2O3, Fe-Co/Al2O3, Fe/SiO2, mass vs time | 10 | none new |
| 06:33 | WebSearch | `"TGA-CVD" OR "TG-CVD"` carbon nanotube in situ mass gain | 10 | none (optical and video methods) |
| 06:34 | WebSearch | in situ microbalance CNT forest gravimetric real-time | 10 | none (no in situ balance on a forest found) |
| 06:34 | WebSearch | TEOM 1500 pulse mass analyzer specifications | 10 | none (only ambient-air TEOM monitors) |
| 06:35 | WebSearch | TGA as CVD reactor, CNT, mass gain, lifetime, activation energy | 10 | TA Instruments note TA372 (Lancaster, Q500, CH4 on Ni/SiO2): eprints.lancs.ac.uk timed out, core.ac.uk and tainstruments.com returned 403; to needs-full-text |
| 06:36 | qianggroup.com | Chen et al., Carbon 95 (2015), PDF | 1 | kept (Chen2015Carbon); its refs. [46-48] led to Chen2013AFM and MacKenzie2013 |
| 06:37 | qianggroup.com | Chen et al., Adv. Funct. Mater. 23 (2013), PDF | 1 | kept (Chen2013AFM) |
| 06:38 | WebSearch, Crossref | MacKenzie, Dunens, Harris, Carbon 59 (2013) | 3 | DOI confirmed; publisher page 403; Europe PMC search 503; abstract read on manuscript.isc.ac (Peeref needs a login); abstract-only row |
| 06:39 | WebSearch | Zaguan (Universidad de Zaragoza): thermobalance, CNT growth kinetics, theses by the Monzon group | 10 | Martinez Hansen PhD thesis 2021 and Zas Terciana master's thesis 2025 kept (both full PDFs); PFC 2012 and TFM 2013 not opened (N-doped nanofibers, older) |
| 06:42 | Zaguan | TESIS-2021-177.pdf, TAZ-TFM-2025-043.pdf | 2 | kept (MartinezHansen2021, ZasTerciana2025) |
| 06:44 | WebSearch | CI Precision MK2 microbalance specification | 13 | none (no maker sheet found) |
| 06:44 | WebSearch | Mettler Toledo TGA/DSC 1 specifications, blank curve reproducibility | 15 | TGA/DSC 3+ brochure (University of Birmingham copy) kept as MettlerTGADSC3; the TGA/DSC 1 brochure links returned 404 |
| 06:45 | WebSearch | langasite or GaPO4 crystal microbalance at 700 C, mass resolution | 10 | none read: the core.ac.uk dissertation link returns 403 to the runner; abstracts only (to needs-full-text, low) |
| 06:45 | WebSearch | TA Instruments Q500 baseline dynamic drift, sensitivity | 10 | tainstruments.com PDFs return 403, the Strathclyde copy timed out; nothing recorded |
| 06:46 | WebSearch | thermobalance or thermogravimetric reactor, ethylene, Fe/Al2O3, in situ mass gain | 10 | none (oxidation TGA and fluidized beds only) |
| 06:46 | Internet Archive CDX | `mechanosynthesis.mit.edu/journals/*` (Hart group copies) | 9 relevant | 062_bedewy_11_popdyn.pdf kept (Bedewy2011); 070_meshot_12_insitusaxs.pdf read, not used (nucleation SAXS, no mass per area against time) |
| 06:50 | WebSearch, NTNU Open | TEOM theses at NTNU (Holmen, Chen) | 10 | NTNU Open now serves a script-only page; nothing read |
| 06:52 | Crossref | DOIs of Chen 1996, Hershkowitz 1993, Kvande 2008, Becker 1998, Zhu 1998, Perez-Cabero 2004, Latorre 2010 | 7 | DOIs for gravimetric_needs-full-text.md |
| 07:02 | Zaguan search | 'phenomenological kinetic model carbon nanotube', 'Growing mechanism of CNTs kinetic approach', 'Latorre carbon nanotubes thermobalance' (open copies of the Monzon group's thermobalance articles) | 0 | no record links in the result pages; Latorre 2010 stays in gravimetric_needs-full-text.md |
| 07:05 | Zaguan TESIS-2021-177 (already downloaded) | section IV.2.2.3 (selection of the reaction flow): Table IV-8, Fig. IV-26 | 1 | Fig. IV-26 vector-extracted (gravimetric_martinezhansen2021_figIV26_flow_effect.csv, 2370 rows); 4 rows added to each compiled table |
| 07:09 | Europe PMC REST | (thermogravimetric OR thermobalance OR microbalance) AND "carbon nanotube" AND (ethylene OR acetylene) AND "in situ" AND (growth OR kinetics), open access only | - | 503 (service unavailable), as at 06:38 |
| 07:09 | arXiv API | nanotube + thermogravimetric + growth (abstracts); nanotube + forest + mass + in situ + growth | 0 | no entries |
| 07:10 | OSTI API | "carbon nanotube" AND (thermogravimetric OR microbalance OR thermobalance) AND growth AND "in situ" | 30 | none on in situ mass during CNT growth (batteries, composites, methane pyrolysis); nothing read |

Not used, with reason: Pirard 2010 (read; mass spectrometry, not a balance). Not opened, judged from
the search results only: Einarsson et al. (arXiv 0708.1682, in situ optical absorbance of SWCNT films
grown from ethanol, reported as absorbance and thickness rather than mass per area); the time-resolved
reflectivity papers of Geohegan and Puretzky (height only; the growth folder already covers them);
fluidized-bed kinetics (Philippe 2009, See 2007; end-point weighing, not in situ). Edison query `insitu-mass-data`
(edison/queries.md, added 06:43 by the main thread) asks the same question; its answer was not yet
available to this helper.
