# Sources and queries: published spreads and cross-sectional SEM (issue 122)

Companion to [`spreads-and-sem.md`](spreads-and-sem.md) and [`spreads-and-sem.bib`](spreads-and-sem.bib).
All searches on 2026-12-31. Hit counts are the engine's total for the query (OpenAlex and Crossref count
loosely related works, so large numbers mean little). Downloads were kept in `/tmp` on the runner and
are not committed. Edison tasks for this study were submitted separately by the lead
([`research/edison/2026-12-31-pore-structure/edison/`](../../../research/edison/2026-12-31-pore-structure/edison/queries.md));
this file covers the manual searches only.

## Part A queries

| Engine | Date | Query | Hits |
|---|---|---|---|
| OpenAlex | 2026-12-31 | carbon nanotube templated thin layer chromatography | 10334 |
| OpenAlex | 2026-12-31 | microfabricated thin layer chromatography plates carbon nanotube forests silica | 70 |
| OpenAlex | 2026-12-31 | carbon-infiltrated carbon nanotube variation sample position gas flow height diameter | 1044 |
| OpenAlex | 2026-12-31 | Ogilvie carbon infiltrated carbon nanotube | 30 |
| OpenAlex | 2026-12-31 | carbon nanotube collimator x-ray microfabricated | 36 |
| OpenAlex | 2026-12-31 | Westover miniaturized short-wavelength infrared spectrometer diffuse light carbon nanotube | 4 |
| OpenAlex | 2026-12-31 | reproducibility vertically aligned carbon nanotube forest growth run-to-run variation | 629 |
| OpenAlex | 2026-12-31 | carbon nanotube forest growth consistency moisture transients atmospheric pressure | 131 |
| OpenAlex | 2026-12-31 | vertically aligned carbon nanotube ultra-black reflectance uncertainty repeatability samples | 710 |
| OpenAlex | 2026-12-31 | carbon nanotube black coating hemispherical reflectance measurement uncertainty NIST detector | 50 |
| OpenAlex | 2026-12-31 | filter: institution BYU (I100005738), type dissertation, title and abstract "carbon nanotube" | 25 |
| OpenAlex | 2026-12-31 | Laughlin Vanfleet Davis vertically aligned carbon nanotube reflectance | 4 |
| OpenAlex | 2026-12-31 | forward citations of Jensen et al. 2012 (cites:W2050062041) | 51 |
| OpenAlex | 2026-12-31 | forward citations of Westover et al. 2022 (cites:W4281749622) | 8 |
| OpenAlex | 2026-12-31 | ultrathin-layer chromatography glancing angle deposition plate-to-plate reproducibility retention factor | 15 |
| OpenAlex | 2026-12-31 | Carpena-Nunez carbon nanotube growth reactor history reproducibility | 13 |
| OpenAlex | 2026-12-31 | carbon nanotube forest areal density spacing inter-tube distance SEM image analysis | 518 |
| Crossref | 2026-12-31 | Mechanically Robust Vertically Aligned Carbon Nanotube Composites for Applications in Ultralow Reflectance Optical Elements | 268769 |
| Crossref | 2026-12-31 | Laughlin patterned vertically aligned carbon nanotube ultra-black reflectance void gap | 98563 |
| Crossref | 2026-12-31 | Ozone priming of patterned carbon nanotube forests atomic layer deposition-like deposition of SiO2 thin layer chromatography | 119057 |
| Crossref | 2026-12-31 | Kanyal silicon nitride carbon nanotube thin layer chromatography microfabricated | 2698009 |
| Crossref | 2026-12-31 | Jensen Linford Davis microfabricated thin layer chromatography carbon nanotube 2014 | 205164 |
| Semantic Scholar | 2026-12-31 | thin layer chromatography plate-to-plate reproducibility Rf relative standard deviation | HTTP 429 (rate limited), no result |
| Web search | 2026-12-31 | HPTLC system suitability Rf reproducibility ±0.02 USP 203 Ph. Eur. 2.8.25 identification | 10 results |
| Web search | 2026-12-31 | Reich Schibli DeBatt 2008 validation of HPTLC methods identification botanicals repeatability Rf deviation 0.02 0.05 | 10 results |
| arXiv API | 2026-12-31 | id_list=2611.00739 (found by the Carpena-Nunez query) | 1 |

Metadata lookups (OpenAlex `works/doi`, abstracts from `abstract_inverted_index`) were run for every
DOI in the bibliography; they are not searches and are not listed.

## How each Part A source was read

| Source | How read | What was checked |
|---|---|---|
| Westover et al. 2022, Optics Express | Optica full-text HTML through the lab Pi browser (the runner got a Radware captcha); exit network BYU | secs. 2 to 4: geometry, height error, within-sample height variance, cut-off model, side lobes |
| Westover et al. 2023, Adv. Photonics Nexus | SPIE full-text HTML through the lab Pi browser (runner blocked by Incapsula) | secs. 2 and 3: 400 um height, 100 um pores, 5 um modeled walls, 14.3 deg, resolution against height |
| Kemper 2025, BYU senior thesis | PDF fetched directly from physics.byu.edu | secs. 2.1, 3.2, 3.3, ch. 5: mask, densities with standard errors, razor-cleaved cross-sections, qualitative reproducibility |
| Olsen 2024, BYU dissertation | ScholarsArchive PDF through the Pi browser (Cloudflare challenge on the runner) | ch. 3, Table 3.1: collimator dimensions, VUV transmission, reflection coefficient per run |
| Olsen et al. 2024, JVST B | abstract (OpenAlex) | R = 0.21 ± 0.08 |
| Laughlin 2022, BYU dissertation | ScholarsArchive PDF through the Pi browser | chs. 2 and 3: cleaving, imaging settings, diameters, top-surface counts, reflectance repeatability and sample-to-sample spread |
| Laughlin et al. 2022, ACS Appl. Nano Mater. | abstract (OpenAlex) | consistent with the dissertation's ch. 2 |
| Jensen 2012, BYU dissertation | ScholarsArchive PDF through the Pi browser | ch. 5 (= Jensen et al. 2012, J. Chromatogr. A) and ch. 6 (= Jensen et al. 2013, JVST B): geometries, Table 6.2 plate-to-plate values, fabrication repeats |
| Jensen et al. 2013, JVST B | abstract (OpenAlex) | narrower channels run slower, narrower features more efficient |
| Kanyal 2014, BYU dissertation | ScholarsArchive PDF through the Pi browser | ch. 2 (= Kanyal et al. 2013), ch. 3 (= Kanyal et al. 2014), ch. 5 (= Kanyal et al. 2015): Fe thickness, computed wire density, ALD coating scatter, within-plate Rf |
| Kanyal et al. 2013 and 2014 | abstracts (OpenAlex) | Dp ≈ 6 tFe; radius increase 8 to 40 nm; 40,000 to 140,000 plates/m |
| Song 2011, BYU dissertation | ScholarsArchive PDF through the Pi browser | spacing 100 to 150 nm, herringbone geometry, Si shell thicknesses |
| Song et al. 2011, Adv. Funct. Mater. | abstract (OpenAlex) | CNT-M TLC media outperform HPTLC |
| Noyce et al. 2019, Nanoscale Adv. | Europe PMC full-text XML (the PMC page gave a reCAPTCHA) | three cross-section methods, areal densities, FIB carbon redeposition, density within 15 % |
| Hutchison et al. 2010; Moulton et al. 2012 | abstracts (OpenAlex) | no spreads in the abstracts |
| Reich, Schibli and DeBatt 2008, J AOAC Int | PMC author manuscript page, fetched directly and searched for the acceptance criteria (exact sentences confirmed in the page text) | Precision and Robustness sections |
| ECA Academy news page on Ph. Eur. 2.8.25 | web page | applicability date; system suitability wording; no Rf tolerance |
| Lehman et al. 2018, Appl. Phys. Rev. | arXiv PDF (1709.07951) searched for reproducibility or tolerance statements | none found; not cited for a number |
| Muroga et al. 2026 | arXiv abstract | what in-situ growth curves predict |
| Oliver 2013 (both), Li 2016, Stadermann 2009, Meshot 2020, Fagergren 2018, Morco 2022, Roberts 2026, Sypherd 2019, Fazio 2012 | not reread; numbers taken from this repo's earlier transcriptions (files named in the tables) with their tags | |

**Not reached or not found.** No published between-run spread of collimator geometry, ultra-black
reflectance beyond Laughlin's three samples, TLC plate surface area, or infiltrated carbon mass between
growth runs. Ogilvie et al. 2023 (doi:10.1115/DETC2023-116763, the BYU study of ±20 % gas flow and
sample position on CI-CNT height and diameter, 18 batches of 3 samples) stays abstract-only: no thesis
or open copy turned up in OpenAlex.

## Part B queries (run by a helper agent for this survey)

The Part B searches were run on 2026-12-31 by a helper agent working for this survey, through a small
API helper script on the runner (not committed); its log is reproduced as written. WebSearch hit counts
are the number of links returned.

| Engine | Date | Query | Hits |
|---|---|---|---|
| OpenAlex | 2026-12-31 | focused ion beam carbon nanotube forest cross-section | 2971 |
| OpenAlex | 2026-12-31 | FIB-SEM tomography aligned carbon nanotube polymer nanocomposite | 332 |
| OpenAlex | 2026-12-31 | three-dimensional reconstruction vertically aligned carbon nanotube FIB serial sectioning | 139 |
| OpenAlex | 2026-12-31 | inter-CNT spacing coordination number aligned carbon nanotube | 1199 |
| OpenAlex | 2026-12-31 | aligned carbon nanotube carbon matrix nanocomposite pyrolytic carbon morphology Wardle | 56 |
| OpenAlex | 2026-12-31 | argon ion cross section polisher carbon nanotube | 139 |
| OpenAlex | 2026-12-31 | broad ion beam milling carbon/carbon composite pyrolytic carbon microstructure | 771 |
| OpenAlex | 2026-12-31 | ion milling cross-section carbon nanotube array composite SEM | 5580 |
| OpenAlex | 2026-12-31 | small angle X-ray scattering carbon nanotube forest density alignment SEM comparison | 789 |
| OpenAlex | 2026-12-31 | Bedewy collective mechanism carbon nanotube forest growth termination density | 59 |
| OpenAlex | 2026-12-31 | shine-through artifact FIB-SEM highly porous segmentation | 46 |
| OpenAlex | 2026-12-31 | BIB-SEM pore space representative elementary area shale broad ion beam | 66 |
| OpenAlex | 2026-12-31 | capillarity-driven wetting aligned carbon nanotubes polymer composite microstructures | 323 |
| OpenAlex | 2026-12-31 | precision milling carbon nanotube forests low pressure scanning electron microscopy | 733 |
| OpenAlex | 2026-12-31 | electron tomography aligned carbon nanotube epoxy inter-tube spacing | 193 |
| OpenAlex | 2026-12-31 | cryo-fracture aligned carbon nanotube forest cross-section liquid nitrogen SEM | 58 |
| OpenAlex | 2026-12-31 | razor blade cut carbon nanotube forest cross-section artifact densification | 5 |
| OpenAlex | 2026-12-31 | carbon nanotube templated microfabrication carbon infiltration Jensen Davis Vanfleet | 18 |
| OpenAlex | 2026-12-31 | Hermans orientation factor SEM image analysis carbon nanotube forest Fourier transform | 62 |
| OpenAlex filter | 2026-12-31 | fulltext.search:"cross section polisher" + title_and_abstract.search:aligned carbon nanotube | 0 |
| OpenAlex filter | 2026-12-31 | fulltext.search:"cross-section polisher" + title_and_abstract.search:carbon nanotube array | 0 |
| OpenAlex filter | 2026-12-31 | fulltext.search:"ion milling" + title_and_abstract.search:carbon nanotube forest | 7 |
| OpenAlex filter | 2026-12-31 | fulltext.search:"IM4000" + title_and_abstract.search:carbon nanotube | 6 |
| OpenAlex filter | 2026-12-31 | fulltext.search:"Ilion" + title_and_abstract.search:carbon nanotube | 2 |
| OpenAlex filter | 2026-12-31 | fulltext.search:"FIB-SEM tomography" + title_and_abstract.search:carbon nanotube | 14 |
| OpenAlex filter | 2026-12-31 | fulltext.search:"plasma FIB" + title_and_abstract.search:carbon nanotube | 6 |
| OpenAlex filter | 2026-12-31 | fulltext.search:"cross section polisher" + title_and_abstract.search:carbon/carbon composite | 31 |
| OpenAlex filter | 2026-12-31 | fulltext.search:"freeze fracture" + title_and_abstract.search:aligned carbon nanotube | 7 |
| OpenAlex filter | 2026-12-31 | fulltext.search:"cryo-fractured" + title_and_abstract.search:vertically aligned carbon nanotube | 0 |
| OpenAlex filter | 2026-12-31 | fulltext.search:"razor blade" + title_and_abstract.search:carbon nanotube forest cross section | 1 |
| OpenAlex filter | 2026-12-31 | fulltext.search:"cleaved" + title_and_abstract.search:carbon nanotube forest density SEM cross-section | 0 |
| Europe PMC | 2026-12-31 | TITLE:"carbon nanotube network structure in unidirectional nanocomposites" | 1 |
| Europe PMC | 2026-12-31 | TITLE:"multiscale metrologies" AND nanotube | 0 |
| Europe PMC | 2026-12-31 | "carbon nanotube" AND ("cross section polisher" OR "cross-section polisher" OR "argon ion milling" OR "broad ion beam") | 31 |
| Europe PMC | 2026-12-31 | "carbon nanotube forest" AND ("focused ion beam" OR FIB) AND (cross-section OR "cross section") | 6 |
| Europe PMC | 2026-12-31 | "vertically aligned carbon nanotube" AND ("FIB-SEM" OR "FIB tomography" OR "serial sectioning") | 3 |
| Europe PMC | 2026-12-31 | DOI:10.1002/adfm.201400851 | 0 |
| arXiv API | 2026-12-31 | au:Stein_I AND au:Wardle (plain http; returned no feed) | 0 |
| arXiv API | 2026-12-31 | au:Wardle AND abs:nanotube | 2 |
| Crossref | 2026-12-31 | Quantifying the hierarchical order in self-aligned carbon nanotubes from atomic to micrometer scale | 517631 |
| Crossref | 2026-12-31 | Quantitative characterization of the morphology of multiwall carbon nanotube films by small-angle x-ray scattering | 255841 |
| Crossref | 2026-12-31 | Collective mechanism for the evolution and self-termination of vertically aligned carbon nanotube growth | 186936 |
| Crossref | 2026-12-31 | Scaling the stiffness, strength, and toughness of ceramic-coated nanotube foams into the structural regime | 46571 |
| Crossref | 2026-12-31 | (four title queries first returned HTTP 429, retried with pacing; results below) | error |
| Crossref | 2026-12-31 | Alignment control of carbon nanotube forest from random to nearly perfectly aligned by utilizing the crowding effect | 653737 |
| Crossref | 2026-12-31 | Nanomachining carbon nanotubes with ion beams | 1899885 |
| Crossref | 2026-12-31 | Bending of a carbon nanotube in vacuum using a focused ion beam | 7851110 |
| Crossref | 2026-12-31 | Local relative density modulates failure and strength in vertically aligned carbon nanotubes | 148880 |
| Crossref | 2026-12-31 | Large volume serial section tomography by Xe Plasma FIB dual beam microscopy | 164200 |
| Crossref | 2026-12-31 | Morphology of the pore space in claystones evidence from BIB/FIB ion beam sectioning and cryo-SEM observations | 768665 |
| Crossref | 2026-12-31 | Isolating the roles of hydrogen exposure and trace carbon contamination on the formation of active catalyst populations for carbon nanotube growth | 1253961 |
| WebSearch | 2026-12-31 | BYU electron microscopy facility ion mill cross section polisher site:byu.edu | 14 links |
| WebSearch | 2026-12-31 | BYU Integrated Microfabrication Lab cleanroom dicing saw equipment list | 18 links |
| WebSearch | 2026-12-31 | microscopy.byu.edu ancillary equipment JEOL ion beam cross section polisher sputter coater critical point dryer | 10 links |
| WebSearch | 2026-12-31 | BYU microprobe lab geological sciences sample preparation ion mill polishing | 18 links |
| WebSearch | 2026-12-31 | scholarsarchive.byu.edu "cross section polisher" OR "ion milled" OR "ion milling" carbon nanotube | 10 links |
| WebSearch | 2026-12-31 | cleanroom.byu.edu equipment list "Polishing, Grinding, and Cleaving" scriber | 18 links |
| WebSearch | 2026-12-31 | Natarajan Lachman Wardle Liddle "energy-filtered electron tomography" aligned CNT epoxy ultramicrotome inter-CNT spacing coordination | 10 links |
| WebSearch | 2026-12-31 | "cross section polisher" OR "ion milling" "carbon nanotube forest" OR "vertically aligned carbon nanotube" cross-section SEM argon | 10 links |
| WebSearch | 2026-12-31 | argon broad ion beam cross-section polishing carbon/carbon composite pyrolytic carbon matrix SEM microstructure | 10 links |
| WebSearch | 2026-12-31 | JEOL IB-19530CP cross section polisher specifications milling speed width; Hitachi ArBlade 5000 wide area milling; Leica EM TIC 3X triple ion beam milling area | 10 links |
| WebSearch | 2026-12-31 | Klaver Desbois Urai BIB-SEM representative elementary area pore size distribution power law mosaic Posidonia shale | 10 links |
| WebSearch | 2026-12-31 | Garcia Hart Wardle Slocum "capillarity-driven wetting" aligned carbon nanotubes polymers forest morphology spacing preserved dspace.mit.edu | 10 links |

Of the DOI lookups, about 60 OpenAlex records (`works/doi:` and `works/W...`) were used to check every
Part B DOI in the bibliography and to read abstracts.

## BYU facility pages (Part B)

The helper's plain fetches of the BYU EM facility and cleanroom sites returned 403 (CloudFront) or no
response, so its first notes rested on search-engine excerpts. These pages were then read through the
lab Pi's browser (exit network: BYU; no sign-in), one page at a time:

| URL | Date | Result | Used for |
|---|---|---|---|
| https://microscopy.byu.edu/ancillary-equipment | 2026-12-31 | read (403 to the runner) | JEOL Broad Beam Ion Mill/Polisher description; coater, critical point dryer, freeze substitution, ultramicrotome |
| https://microscopy.byu.edu/services | 2026-12-31 | read | broad beam, coater and critical-point-drying prices; SEM, FIB and TEM hourly rates |
| https://cleanroom.byu.edu/ | 2026-12-31 | read (403 to the runner) | navigation only |
| https://cleanroom.byu.edu/polishing_grinding | 2026-12-31 | read | dicing saw, polishers, grinder |
| https://cleanroom.byu.edu/meterology | 2026-12-31 | read | metrology tools; no SEM listed |
| https://www.cleanroom.byu.edu/equipment_list | 2026-12-31 | not reached (no response to the runner; connection failure through the Pi) | |
| https://www.cleanroom.byu.edu/dicing_saw | 2026-12-31 | not opened; search-engine excerpt only (Disco DAD 320) | saw model, unconfirmed |
| https://physics.byu.edu/department/news/2025-11-new-electron-microscopy-facility-opens | 2026-12-31 | read by the helper (HTTP 200) | two TEMs being installed (article dated 2025-09-09) |

Contact details shown on these pages were not copied.

## How each Part B source was read

| Source | How read | What was checked |
|---|---|---|
| Noyce et al. 2019, Nanoscale Adv. | Europe PMC full-text XML (PMC9418787) | cross-section routes (fracture, FIB, polished plan view), epoxy and Ni fill, FIB carbon deposition, density within 15 % |
| Stein and Wardle 2013, PCCP | accepted manuscript from MIT DSpace | secs. 3.1, 3.2, 4.1, Fig. 3, ESI: side-view counting rule, projection correction, 79.5 ± 7.8 nm |
| Natarajan et al. 2015, ACS Nano | accepted manuscript from MIT DSpace | pp. 6051 to 6056: FIB lamellae, tomography, threshold rule, expansion during impregnation, ultramicrotomy rejected |
| Stein et al. 2013, AIAA SDM | arXiv 1712.06195 | sec. II and III: fracture surfaces of CNT/phenolic and pyrolytic-carbon composites |
| Kim et al. 2014, J. Membr. Sci. | accepted manuscript from OSTI (1177266) | sec. 3, Fig. 3c: liquid N2 cross-sections, plasma clean, plan-view TEM densities |
| Brown et al. 2017, JoVE | PMC HTML through WebFetch (the Europe PMC XML for PMC5409327 returned 500) | introduction and protocol: Ga redeposition, water-vapor milling |
| Boncel et al. 2011, Beilstein J. Nanotechnol. | Europe PMC full-text XML (PMC3148039) | results and experimental: Lucas-Washburn wicking times, water does not enter |
| Hajilounezhad et al. 2021, npj Comput. Mater. | publisher PDF (open access) | p. 5: depth-of-field quote |
| Grathoff et al. 2016, Solid Earth | publisher PDF (open access) | p. 1147: porosity error of one small FIB volume |
| Kemper 2025 (BYU senior thesis) | PDF from physics.byu.edu (also Part A) | sec. 3.3, PDF p. 10: razor-cleaved walls |
| PoreSpy | source on GitHub (dev branch) and its API listing | function names in B.3 |
| All other Part B sources | OpenAlex abstracts or bibliographic records | tagged abstract-only in the tables |

The helper also read one VACNT membrane paper (Europe PMC PMC4958082) that is not cited. The
bibliography keeps the helper's other Part B entries (context reads, abstract-only) even where the
survey does not cite them, for example Hinds 2004, Campo 2017, Suarez 2016, Krasheninnikov and Nordlund
2010, Giannuzzi and Stevie 1999, Xu 2012, Carpena-Nunez 2019 and Cosenza 2019. Blocked (403)
during Part B: RSC (Natarajan 2019, Stein and Wardle 2016), ACS PDFs, IOP (Mutha 2017, Arai 2016),
Wiley (Brieland-Shoultz 2014), PMC PDF links (JavaScript challenge) and BYU ScholarsArchive (Sypherd
2019, Snow 2020; the Part A dissertations were reached through the Pi instead). Failed: the eEarth
copy of Desbois 2009 (no response) and a J-STAGE PDF (redirect not followed). The archive.org snapshots
of the BYU pages returned HTTP 429.
