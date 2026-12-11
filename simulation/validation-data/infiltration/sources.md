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
