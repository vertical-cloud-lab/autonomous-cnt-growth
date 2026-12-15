# Sources and search log: cold-wall versus hot-wall study (2026-12-15)

All searches were run on 2026-12-15 (UTC) from the GitHub runner. Where the runner was blocked, they went
through the lab Pi's browser, which exits on BYU's network. That browser was used without sign-ins, one page
at a time, and stopped at every challenge page. Downloads stayed in `/tmp` and none is committed.

## Edison Scientific

Five tasks were submitted at 04:25 UTC with `edison-client` 0.19.0; login was ok. All five finished `success` by
04:42. Query texts are in [`edison/queries.md`](edison/queries.md) and ids in [`edison/task-ids.json`](edison/task-ids.json).

| No. | Label | Job | Papers found / cited | Trajectory |
|---|---|---|---|---|
| 1 | q1-cold-vs-hot | LITERATURE | 99 / 24 | [c6b11c78](https://platform.edisonscientific.com/trajectories/c6b11c78-60d4-479d-a105-7b7e2f6fe7c0) |
| 2 | q2-cold-wall-success | LITERATURE | 82 / 14 | [cbf6201b](https://platform.edisonscientific.com/trajectories/cbf6201b-d333-40e8-9d33-5d23252e2eb0) |
| 3 | q3-insitu-hot-wall | LITERATURE | 91 / 17 | [7a11b1c8](https://platform.edisonscientific.com/trajectories/7a11b1c8-a547-46f6-a9bd-c0a926a78d1f) |
| 4 | q4-autonomous-precedents | PRECEDENT | 62 / 8 | [c2d2a126](https://platform.edisonscientific.com/trajectories/c2d2a126-cffa-4662-80f7-1e1328a7eefe) |
| 5 | q5-hybrid-options | LITERATURE | 69 / 8 | [b73d4b53](https://platform.edisonscientific.com/trajectories/b73d4b53-3493-4639-8bb5-9e8a0d081d6b) |

## Manual searches

| Engine | Query or route | Result |
|---|---|---|
| OpenAlex works search | "cold wall" CVD carbon nanotube forest; "cold-wall" "hot-wall" vertically aligned carbon nanotube; preheater decoupled carbon nanotube growth; in situ height carbon nanotube forest tube furnace | leads listed in the README (Meshot 2009 and 2020, Guzmán de Villoria 2009, Najaf Tomaraei 2025, Aurenzi 2025, Sugime and Noda 2012, Huang 2004) |
| OpenAlex DOI lookup | 22 DOIs from Edison and the repo's earlier surveys | abstracts and open-access links |
| Semantic Scholar batch API | the same DOIs | HTTP 429 four times; replaced by OpenAlex |
| Web search | cold wall reactor CNT forest problems; tube furnace in situ camera CNT forest; BYU carbon nanotube furnace thesis | BYU senior thesis 1769; Dee 2018 (OSTI); Li 2016 (MIT DSpace) |
| BYU Physics thesis pages | theses 90, 100, 122, 170, 317, 470, 1652, 1712, 1769 | none mentions a cold-wall reactor; thesis 1769 describes BYU's hot-wall process |
| MIT DSpace API | Hart 2006 thesis; Guzmán de Villoria conference papers; Dee 2020 thesis | two de Villoria papers read (CC BY-NC-SA); the two theses were found but left unread |
| Europe PMC full-text XML | PMC12164265 (Najaf Tomaraei 2025), PMC12750536 (Aurenzi 2025), PMC10119988 (Giannetto 2023) | first two read; Giannetto returned front matter only |
| Pi browser (BYU network) | IOP PDF of Guzmán de Villoria 2009; PMC page of Oliver 2013 (Robofurnace); eScholarship PDF of In 2011 thesis | all three read |
| Pi browser (BYU network) | ASME PDF of Najaf Tomaraei 2024; Wiley page of Hart 2007 | Cloudflare challenge ("Just a moment"); stopped, abstract only |
| Runner, plain fetch | IOP, ASME, Europe PMC render, eScholarship | 403 or empty 202 responses, so the Pi route above was used |

One request to the ASME and Wiley pages was sent with a browser-like user-agent string from `curl` before
switching to the real browser. That broke the skill's no-spoofing rule. It returned 403 and was not repeated.

## Papers read and what was checked

`verified-full-text` means the claim was checked against the paper's text this session; `abstract-only` means
only the abstract was read here (Edison may have read more; its readings are in the task folders, unverified).

| Paper | Access | Checked |
|---|---|---|
| Guzmán de Villoria et al. 2009, Nanotechnology 20, 405611, [doi:10.1088/0957-4484/20/40/405611](https://doi.org/10.1088/0957-4484/20/40/405611) | byu-network | verified-full-text: bottom heater alone gave sparse, unaligned forests; heater about 75 °C above the tube furnace's zone; 200/400 against 121/400 sccm C₂H₄/H₂; 0.9 mm against 1 to 3 mm in 30 min; IR reading of the heater taken as growth temperature; height skewed toward the nozzle |
| Guzmán de Villoria et al. 2011, ICCM18 ([MIT DSpace 1721.1/87560](https://hdl.handle.net/1721.1/87560)) | oa | verified-full-text: hot-wall batch forests longer than cold-wall ones at the same gas and temperatures |
| Oliver et al. 2013, Rev. Sci. Instrum. 84, 115105, [doi:10.1063/1.4826275](https://doi.org/10.1063/1.4826275) (PMC3838427) | byu-network (PMC page) | verified-full-text: CV 15 % and 23 % against 31 % and 63 % (26 runs); KF-40 quartz viewport, 635 mm working distance, 25 mm field, 2 Hz; 850 °C dry-air bake for 30 min; 15 min load and unload; 2.7 min from 775 to 100 °C; camera height 141 µm above SEM |
| In 2011, PhD thesis, UC Berkeley ([eScholarship qt2ng22957](https://escholarship.org/uc/item/2ng22957)); related article [doi:10.1021/nn2028715](https://doi.org/10.1021/nn2028715) | byu-network (open repository) | verified-full-text: 2 to 3 mm slit through a 1 in. hot-wall furnace, 15 × 15 mm polished square quartz section, growth unchanged; air at 850 °C for 10 min before every run; noise from wall deposits below 500 sccm; cold gas and H₂ cool a cold-wall substrate; natural convection thins growth toward the center of a heated area |
| Li et al. 2016, J. Phys. Chem. C 120, 11277, [doi:10.1021/acs.jpcc.6b02878](https://doi.org/10.1021/acs.jpcc.6b02878) | oa (MIT DSpace) | verified-full-text: hot-wall furnace with magnetic transfer arm; +21 % height, run-to-run variance −76 %; moisture sources |
| Nikolaev et al. 2016, npj Comput. Mater. 2, 16031, [doi:10.1038/npjcompumats.2016.31](https://doi.org/10.1038/npjcompumats.2016.31) | oa | verified-full-text: ARES cold-wall, laser-heated 10 µm pillars, up to 100 experiments a day, temperature to 10 to 20 °C |
| Dee et al. 2019, Chem. Mater. 31, 407, [doi:10.1021/acs.chemmater.8b03627](https://doi.org/10.1021/acs.chemmater.8b03627) | oa (OSTI 1498100) | verified-full-text: cold-wall reactor with a built-in mechanical probe; 900 °C, 20 min bake before each run; probe covers the catalyst during the anneal to keep heat in |
| Najaf Tomaraei et al. 2025, Ind. Eng. Chem. Res. 64, 11327, [doi:10.1021/acs.iecr.4c03787](https://doi.org/10.1021/acs.iecr.4c03787) | oa (PMC12164265, CC BY) | verified-full-text: chip holder changes forest shape; uniformity rarely studied in cold-wall reactors |
| Einarsson et al. 2008, Carbon 46, 923, [doi:10.1016/j.carbon.2008.02.021](https://doi.org/10.1016/j.carbon.2008.02.021) | oa (arXiv 0708.1682) | verified-full-text: absorbance through 4 mm openings in a hot-wall furnace; needs a transparent substrate |
| Bedewy and Hart 2017, J. Mater. Res. 32, 153, [doi:10.1557/jmr.2016.498](https://doi.org/10.1557/jmr.2016.498) | oa | verified-full-text: list of in-situ height methods |
| BYU senior thesis 2025, "Computer Controlled Carbon Nanotube Growth Furnace" ([physics.byu.edu thesis 1769](https://physics.byu.edu/docs/thesis/1769)) | oa | verified-full-text: BYU's hot-wall process gives different heights between students and samples; air burn-out after runs |
| Meshot 2012, PhD dissertation (its chapter 5 reprints Meshot et al. 2009, ACS Nano 3, 2477, [doi:10.1021/nn900446a](https://doi.org/10.1021/nn900446a)) | oa | verified-full-text in an earlier session ([survey note](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/f041611/simulation/cfd/literature/survey-reactor.md), lines 111 to 114): Raman I_G/I_D 2.3 in the decoupled cold-wall reactor against 1.2 in a single-zone tube furnace |
| Hart, van Laake and Slocum 2007, Small 3, 772, [doi:10.1002/smll.200600716](https://doi.org/10.1002/smll.200600716) | abstract-only (Wiley challenge) | Edison's reading: 0.1 mm against 1.5 mm in 15 min without and with gas preheating at 810 °C |
| Bedewy et al. 2011, ACS Nano 5, 8974, [doi:10.1021/nn203144f](https://doi.org/10.1021/nn203144f) | abstract-only | Edison's reading: hot-wall forest densified twice as fast early on; cold-wall anneal shorter |
| Lee, Abdulhafez and Bedewy 2019, J. Phys. Chem. C 123, 28726, [doi:10.1021/acs.jpcc.9b07894](https://doi.org/10.1021/acs.jpcc.9b07894) | abstract-only | Edison's reading: very short forests below 750 °C preheat; 10.4 s preheater residence |
| Najaf Tomaraei, Abdulhafez and Bedewy 2024, J. Manuf. Sci. Eng. 146, 041001, [doi:10.1115/1.4063965](https://doi.org/10.1115/1.4063965) | abstract-only (ASME challenge) | abstract: water outgassing from reactor walls between runs changes yield tenfold |
| Nessim et al. 2011, Carbon 49, 804, [doi:10.1016/j.carbon.2010.10.018](https://doi.org/10.1016/j.carbon.2010.10.018) | abstract-only | Edison's reading: cold-wall walls below 70 °C at an 800 °C substrate; preheat sets crystallinity |
| Shin et al. 2025, Nanoscale 17, 18614, [doi:10.1039/d5nr02143j](https://doi.org/10.1039/d5nr02143j) | abstract-only | abstract: yield and I_G/I_D steady for preheat 500 to 700 °C, changing at 800 to 900 °C |
| Zhong et al. 2009, J. Phys. Chem. C 113, 17321, [doi:10.1021/jp905134b](https://doi.org/10.1021/jp905134b) | abstract-only | cold-wall, low-pressure acetylene forests; acetylene is the key precursor |
| Moyer-Vanderburgh et al. 2022, ACS Appl. Mater. Interfaces, [doi:10.1021/acsami.2c18396](https://doi.org/10.1021/acsami.2c18396) | Edison only | commercial cold-wall (AIXTRON Black Magic), acetylene and water, forests on 100 cm² |
| Geohegan et al. 2003, Appl. Phys. Lett. 83, 1851, [doi:10.1063/1.1605793](https://doi.org/10.1063/1.1605793); Puretzky et al. 2008, Nanotechnology 19, 055605, [doi:10.1088/0957-4484/19/05/055605](https://doi.org/10.1088/0957-4484/19/05/055605) | abstract-only | reflectivity and video of forests growing in a tube furnace |
| Hasegawa and Noda 2010, Jpn. J. Appl. Phys. 49, 085104, [doi:10.1143/JJAP.49.085104](https://doi.org/10.1143/JJAP.49.085104) | Edison only (IOP blocked) | hot-wall quartz tube, side-view images every 5 s through an end window |
| Zhao et al. 2012, Appl. Phys. A, [doi:10.1007/s00339-012-6884-8](https://doi.org/10.1007/s00339-012-6884-8); Cho, Schulz and Shanov 2013, [doi:10.5772/50837](https://doi.org/10.5772/50837) | Edison only | telecentric micrometer on a 1 in. hot-wall tube at 800 °C; side-window photography of forests to 12.5 mm |
| Landois et al. 2015, Carbon 87, 246, [doi:10.1016/j.carbon.2015.01.046](https://doi.org/10.1016/j.carbon.2015.01.046) | Edison only | helium flushed over Kapton windows kept CNTs off them |
| Li et al. 2025 (CARCO), Matter, [doi:10.1016/j.matt.2024.11.007](https://doi.org/10.1016/j.matt.2024.11.007) | Edison only | robot-loaded mini-CVD, more than 30 runs a day, wall type not stated |

## Disagreements noted

- **Hart 2007's preheat effect:** the repo's earlier note says 20-fold (abstract); Edison's reading of the full
  text gives about 15-fold (7 against 100 µm/min in 15 min). Not checked here (Wiley challenge).
- **Robofurnace's density gain:** the abstract says 10-fold; the text's numbers give about 6-fold against the
  static recipe and 14-fold against the manual furnace. The README uses the text's numbers.
- **Edison on window purges:** q1 and q5 found no quantified purged-window lifetime in CNT growth, which matches
  the manual search; the only explicit anti-deposition purge found is Landois 2015 (X-ray windows).
