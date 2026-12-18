# Sources: query log for the infiltration datasets

Run 10 helper (infiltration 2), 2026-12-11. The first infiltration helper's BYU-thesis searches are
summarized in `references.md` (BYU ScholarsArchive via Internet Archive snapshots); this log covers the
pyrolytic carbon kinetics and the CVI-of-CNT-assembly searches.

| Engine / API | Query or URL | Hits | Kept |
|---|---|---|---|
| (files from the first helper) | KIT ITCP Deutschmann-group author copies in Internet Archive snapshots of `www.itcp.kit.edu/deutschmann/img/content/*` (Li 2007 CES, Li 2008 CST, Li 2007 SCT reactor paper, Boettcher 2007 Carbon) | 4 PDFs | Li2007, Li2008 (kinetics, Fig. 4); the reactor paper (methane, 1150 C) and Boettcher 2007 (methane CVI of SWNT films at 1173-1373 K, deposition probabilities estimated from SEM) read but not extracted |
| (file from the gas-chemistry helper) | Norinaga 2006 Carbon author copy (KIT ITCP, Internet Archive 2016-08-09) | 1 PDF | PyC yields and residence times re-read; deposition rates computed |
| OpenAlex `/works?search=` | kinetics of surface reactions in carbon deposition from light hydrocarbons; Becker Huettinger pyrocarbon ethylene | 0 (daily budget for the runner's IP used up) | none |
| Crossref `/works?query.bibliographic=` | Norinaga Huettinger kinetics of surface reactions ... Carbon 2003 | 3 | DOI 10.1016/S0008-6223(03)00097-6 (closed) -> needs-full-text |
| Crossref | Becker Huettinger pyrocarbon deposition from ethylene, acetylene and 1,3-butadiene in the low temperature regime | 2 | DOI 10.1016/S0008-6223(97)00175-9 (closed) -> needs-full-text |
| Crossref | Becker Hu Huettinger hydrogen inhibition model of carbon deposition from light hydrocarbons | 2 | DOI 10.1016/S0016-2361(00)00030-2 (closed) -> needs-full-text |
| Crossref | Zhang Huettinger chemical vapor infiltration of carbon fiber felt optimization ... | 2 | DOI 10.1016/S0008-6223(02)00206-3 -> needs-full-text (low) |
| Crossref (`query.author=Stano Bradford`) | carbon nanotube pyrolytic carbon | 8 | Faraji 2014 Carbon, Faraji 2015 Nanoscale, Faraji 2017 Carbon, Bradford 2011 Carbon, He 2017 J. Power Sources, Stano 2013 ACS AMI; only Faraji 2015 has an open copy |
| Crossref `/works/10.1039/c5nr03899e` | DOI lookup | 1 | volume 7, issue 40, pp. 17038-17047 |
| WebSearch | Faraji Stano Bradford pyrolytic carbon infiltration aligned carbon nanotube sheets chemical vapor infiltration NC State dissertation | 10 | RSC accepted-manuscript URL (getauthorversionpdf/C5NR03899E); NC State item of the Faraji 2015 dissertation |
| WebSearch | KITopen Dissertation Pyrokohlenstoff Ethen Abscheidung Kinetik Huettinger Karlsruhe | 10 | no ethylene-kinetics dissertation; Graf 2007 (acetylene, vacuum carburizing) not used |
| WebSearch | Karlsruhe Dissertation Deutschmann "pyrolytic carbon" ethylene chemical vapor deposition kinetics deposition rate surface area volume ratio KIT | 10 | none (ethanol and methane studies only) |
| WebSearch | Stano Bradford 2014 pyrolytic carbon chemical vapor infiltration vertically aligned carbon nanotube arrays coating thickness time | 10 | Faraji 2014 Carbon identified as the likely "Stano et al. 2014"; no open copy |
| arXiv API | abs:"pyrolytic carbon" AND abs:nanotube | 1 | none relevant |
| Internet Archive CDX | `pubs.rsc.org/en/content/getauthorversionpdf/C5NR03899E*` | 3 captures | 2024-12-02 capture downloaded (12-page accepted manuscript) -> Faraji2015 |
| Internet Archive CDX | `repository.lib.ncsu.edu/handle/1840.16/10928*`, `.../bitstream/1840.16/10928/1/etd.pdf`, `.../bitstream/handle/1840.16/10928/etd.pdf*` | 3 / 0 / 0 | 2019 item page only (title, committee, 107 MB etd.pdf); no PDF capture -> needs-full-text |
| Direct fetch | repository.lib.ncsu.edu (item, bundles API) | bot check (Anubis) | none |
| Direct fetch | pubs.rsc.org author version; scholars.cityu.edu.hk (Faraji 2017) | Cloudflare check | none (RSC copy taken from the archive) |
| Direct fetch | bradfordresearch.textiles.ncsu.edu/?p=503 | empty response | none |
| Direct fetch | www.itcp.kit.edu/deutschmann/img/content/80_07_... | 404 (pages removed) | archive copies used |
| WebFetch (links only) | dspace.mit.edu Vanderhout 2020 SM thesis (Wardle group) | 1 | not used: carbon matrix from resin pyrolysis, not CVI; the MIT arXiv papers 1712.06185 and 1712.06195 in the first helper's folder are also resin-derived PyC |
| HAL API (`api.archives-ouvertes.fr/search`) | (pyrocarbon OR "pyrolytic carbon") AND (ethylene OR ethene OR C2H4) | 58 | Vignoles 2004 (lumped C2H2/C6H6/PAH surface kinetics, propane) kept; Bourrat 2006 "Low temperature pyrocarbon: a review" downloaded, no ethylene content; the other hits are propane or methane CVI, theses in French, or off topic |
| Direct fetch | hal.science `/document` links (4 papers) | bot check (Anubis) | none; Internet Archive copies used instead |
| Internet Archive CDX | `hal.science/hal-00351995*`, `hal.archives-ouvertes.fr/hal-00351995*`, `insu.hal.science/hal-00092046*` | 16 captures | Vignoles 2004 AM (2024-03-06) and Bourrat 2006 (2024-11-16) downloaded |
| WebSearch | "chemical vapor infiltration" pyrolytic carbon "carbon nanotube" array OR forest coating thickness "deposition time" open access ... | 10 | no open CNT-forest carbon CVI series; ORNL/OSTI CNT-SiC CVI papers have no full text on OSTI |
| WebSearch | scholarsarchive.byu.edu thesis carbon-infiltrated carbon nanotube infiltration time temperature deposition rate ... | 10 | BYU theses already in this folder; Jones 2013 and Skousen 2013 (stent theses, checked by WebFetch) give no process numbers in their abstracts |
| OSTI API `/records/1010988` | aligned CNT/SiC CVI (Carbon 2011) | 1 | citation only, no full text |
| Direct fetch | researchmap.jp attachment found by WebSearch; pure.psu.edu (Faraji 2014) | 404; Cloudflare | none |
| WebSearch | "Radial growth of multi-walled carbon nanotubes in aligned sheets through cyclic carbon deposition and graphitization" pdf | 10 | no open copy of Faraji 2017; surfaced Li K et al. 2013 Sci. Rep. (methane CVD on aligned MWCNT sheets) -> kept |
| Europe PMC REST (`PMCID:PMC3733056`, fullTextXML) and nature.com PDF | Li K et al. 2013 | 1 | `lik2013_methane_cvd_on_mwcnt_sheets.csv` |
| HAL API abstracts (`halId_s:` query) | tel-03618682 (Mouchon 2004), hal-00416708 (Vignoles 2003), hal-04133556 (El Mansouri 2023), tel-00003765 (Reuge 2002) | 4 | all propane-based; not read further |
| Internet Archive CDX + download | `hal.univ-lorraine.fr/tel-01748732/document` (Lacroix 2009 thesis, 230 pp.) | 6 captures | 2024-07-12 capture read: Tableau 4-1 (pseudo-homogeneous C2H2, C2H4 constants) kept; secondary summary of Becker and Huettinger 1998 used as context |
| physics.byu.edu senior theses | docs/thesis/95 (Hutchison 2008), 464 (Brown, ALD), 1308 (Boyer 2016, CNT/polymer sheets) | 3 PDFs | Hutchison 2008 fills forests with a-C at 950 C in C2H4 for 20 min (p. 26) but gives no rates; not extracted |
| J-STAGE search API | text: pyrolytic carbon ethylene deposition | 40 | none relevant (chlorinated precursors, coking reviews) |
| (same KIT file) | Li 2008 CST p. 1102, Fig. 7 left column (experimental density profiles), vector paths and the page rendered at 300 dpi | 28 markers | `li2008_methane_cvi_felt_density_profiles.csv`; right column (computed) not extracted |
| (same KIT file) | Li 2007 CES p. 4980, Fig. 7 (measured and simulated density at 5 and 15 mm, 0/4/10 kPa added H2), vector paths and the page rendered at 300 dpi | 12 markers | `li2007_methane_h2_cvi_felt_density_profiles.csv` |
| Semantic Scholar `/graph/v1/paper/search` | pyrolytic carbon deposition ethylene kinetics activation energy (and two variants) | 0 (HTTP 429, no key) | none |
| Europe PMC REST search | pyrocarbon ethylene deposition (open access) | 0 (HTTP 503, service unavailable) | none |
| Crossref `query.bibliographic` | pyrolytic carbon deposition from ethylene kinetics temperature | 40 | Becker and Huettinger 1998 Parts II-IV (closed, already listed); Allouche, Monthioux, Jacobsen 2003 and Monthioux et al. 2006 Carbon (PyC CVD on CNTs, closed, not listed: methane, not ethylene); Lin et al. 2017 RSC Adv. (ethylene deposits on stainless steel, Raman only) not fetched |
| HAL API (`Monthioux AND Allouche`) + Internet Archive | hal-03091168 (Paredes et al. 2020, CNT-supported PyC nanocones) | 1 PDF | CH4 + H2 at 1300-1500 C, no rates; not used |
| Crossref `query.bibliographic` (3 queries: CNT array CVI pyrolytic carbon densification; aligned CNT pyrolytic carbon coating thickness; CNT forest amorphous carbon infiltration ethylene) | filtered to titles with nanotube and infiltration/pyrolytic/coating terms | 120 | Li X et al. 2007 Carbon (CVI of aligned CNT films, RPI; closed -> needs-full-text 10); Kilpatrick et al. 2005 ISDRS (same group, IEEE abstract, closed); Zheng et al. 2013 Carbon (open manuscript found, below); Allouche/Monthioux 2003-2006 (methane, closed, not listed) |
| NAOSITE (Nagasaki University repository) WEKO API `/api/records/?q=` | pyrolytic carbon nanotubes Zheng | 1 | record 6496: Zheng 2013 accepted manuscript (AM, open 2020-12-21) -> `zheng2013_propane_pyc_on_cnt_vs_temperature.csv` |
| Japanese repository index (irdb.nii.ac.jp) and fatcat release lookup | Norinaga carbon deposition; DOIs of Li X 2007, Zheng 2013 | 0 | server error / no response |
| WebSearch | "Densified aligned carbon nanotube films via vapor phase infiltration of carbon" pdf | 10 | no open copy; abstract read on the HIT research portal record (scholar.hit.edu.cn); two BYU patents found (next row) |
| Google Patents pages (curl) | US 11885011 B2 (BYU, "Infiltrating carbon nanotubes with carbon to prevent delamination from a substrate"), US 12486569 B2 ("Infiltrated carbon nanotubes") | 2 | recipe text only, no data against time: growth at 750 C in C2H4 116 + H2 400 sccm (3 min gives about 50 um); infiltration at 900 C in 100 sccm C2H4 with 200 sccm Ar or H2, 1 min to 24 h stated as the range; as-grown forests "about 1% carbon"; not extracted (recipes are the first infiltration helper's BYU sets) |
