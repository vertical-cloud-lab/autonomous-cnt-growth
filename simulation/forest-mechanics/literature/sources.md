# Sources: searches behind the forest-mechanics calibration data (Run 6)

Session 2026-12-11, manual searches only. Companion files: [`calibration-data.csv`](calibration-data.csv) (one
row per number), [`review.md`](review.md) (synthesis), [`references.bib`](references.bib) (DOI on every entry).

## Scope and constraints

- **Edison Scientific:** unavailable (403 at login, 05:36 and 09:10 UTC); the `edison/` folder holds the prepared queries, not results.
- **Google Scholar:** not used (blocks runners; needs the lab Pi).
- **Semantic Scholar:** batch lookup by DOI returned HTTP 429 twice (shared limit, no key); not used.
- **Already in the repo (not redone):** `design/mechanical/literature/` (review, 61 DOIs). Its keys were reused
  where the same paper appears; abstract-only items there were upgraded where an open copy was found here.
- Downloads were kept in `/tmp/litL1/` (not committed). Untrusted downloaded files were parsed with `python -I`
  and `pdftotext`; nothing in them was followed as an instruction.
- DOIs in `references.bib` were resolved against Crossref (`api.crossref.org/works/<doi>`) or DataCite
  (`api.datacite.org/dois/<doi>`, Caltech thesis DOIs) when the file was generated.

## Logged queries (all 2026-12-11)

"Total" is the engine's reported count; "shown" is how many top results were inspected.

| Engine | Query | Total (shown) | Kept |
|---|---|---|---|
| OpenAlex `filter=doi:` | 20 known DOIs from the repo bib (Cao2005 ... Roberts2026) | 20 (20) | OA locations: Yaglioglu2012 (Deep Blue), Raney2011 (IISc), Roberts2026 (PMC) |
| OpenAlex search | Analysis of uniaxial compression of vertically aligned carbon nanotubes Hutchens Needleman Greer | 22 (3) | Li2015, Liang2017, Joseph 2013 Kentucky dissertation (403) |
| OpenAlex search | Deformation of plastically compressible hardening-softening-hardening solids | 4936 (3) | Needleman2012 DOI |
| OpenAlex search | Effect of density variation and non-covalent functionalization on the compressive behavior of carbon nanotube arrays | 4565 (3) | Misra2011 (IOP and IISc 403) |
| OpenAlex search | Effects of morphology on the micro-compression response of carbon nanotube forests | 1801 (3) | Abadi2012 DOI |
| OpenAlex search | Collective mechanism for the evolution and self-termination of vertically aligned carbon nanotube growth | 681 (3) | Bedewy2009; Bedewy 2014 thesis (Deep Blue 403) |
| OpenAlex search | Analysis of uniaxial compression of vertically aligned carbon nanotubes | 2827 (3) | Hutchens2011, its 2012 erratum |
| OpenAlex search | Continuum analysis of carbon nanotube array buckling enabled by anisotropic elastic measurements and modeling | 423 (3) | Maschmann2014 (closed) |
| OpenAlex search | Impact of nanotube density and alignment on the elastic modulus near the top and base surfaces of aligned multi-walled carbon nanotube films | 2347 (3) | Gao2012 (closed) |
| OpenAlex search | Zipping, entanglement, and the elastic modulus of aligned single-walled carbon nanotube films | 52 (3) | Won2013 (PMC, read) |
| OpenAlex search | Buckling initiation and displacement dependence in compression of vertically aligned carbon nanotube arrays | 182 (3) | Cao2011 (closed); Cao 2010 Stony Brook MS thesis (read); Yao 2012 thesis (403) |
| OpenAlex search | Local and non-local behavior and coordinated buckling of CNT turfs | 25 (3) | Qiu2011 (closed); Radhakrishnan2013; Radhakrishnan 2012 WSU thesis (JS portal) |
| OpenAlex search | Mechanical behavior of a carbon nanotube turf Mesarovic | 41 (3) | nothing new |
| OpenAlex search | Viscoelastic creep of vertically aligned carbon nanotubes | 1001 (3) | Zhang2010 (closed); Lattanzi 2012 JAP (Caltech copy, not read) |
| OpenAlex search | Hutchens carbon nanotube forest compression thesis Caltech | 2 (2) | nothing (Lattanzi papers) |
| OpenAlex search | Carbon-nanotube-templated microfabrication of porous silicon-carbon materials chemical separations | 1311 (3) | Song2011; Song 2011 BYU thesis |
| OpenAlex `cites:W2062506020` | forward citations of Needleman2012 | (25) | Mohan2014thesis (read), Mohan 2013 JAM, Needleman2015, Pathak2013density |
| OpenAlex search | Sypherd carbon infiltrated carbon nanotube | (5) | Snow 2020 thesis |
| OpenAlex search | carbon-infiltrated carbon nanotube mechanical properties infiltration modulus strength | (8) | Hunter 2026 PLoS ONE (read; cites Sypherd, no CI-CNT numbers) |
| OpenAlex search | Effects of Infiltration Temperature, Time, and Gas Flow Rate on Material Properties of Carbon Infiltration Carbon Nanotubes | (3) | Sypherd 2019 = ETD 7733 (not 8733) |
| OpenAlex search | Fazio carbon infiltrated carbon nanotube compliant mechanisms thesis / Fazio ... Brigham Young | (4) / (3) | other BYU CI-CNT theses only (Skousen, Snow, Packer, Jones) |
| OpenAlex search | shear modulus vertically aligned carbon nanotube array | 4691 (8) | nothing with numbers |
| OpenAlex search | transverse modulus lateral compression vertically aligned carbon nanotube forest anisotropic | 115 (8) | nothing new |
| OpenAlex search | Bedewy Meshot Hart small angle X-ray scattering carbon nanotube forest density alignment height | 40 (8) | Meshot 2009 Lirias PDF (404); Dee 2019 Carbon; Polsen2013 (not fetched) |
| OpenAlex search | mass density profile along height carbon nanotube forest X-ray attenuation | 504 (8) | Thevamaran2015 (SI read); Davis 2018 Missouri MS thesis (read) |
| OpenAlex search | Compressive response of vertically aligned carbon nanotube films gleaned from in situ flat-punch indentations | (2) | Pathak2013jmr (read) |
| OpenAlex search | Mesarovic McCarter Bahr Radhakrishnan mechanical behavior of a carbon nanotube turf Scripta Materialia 2007 | 6 (3) | nothing |
| OpenAlex `works/doi:` abstracts | 28 DOIs (Bedewy2009 ... Hutchens2011 erratum) | 28 | 14 abstracts returned; Elsevier and Springer mostly empty |
| CaltechAUTHORS API | title:"Analysis of uniaxial compression of vertically aligned carbon nanotubes" | 0 | - |
| CaltechAUTHORS API | Hutchens periodic buckle nucleation | 2177 (5) | Hutchens2010 SI; Hutchens2012apl and erratum; JMPS and Needleman2012 records (restricted; abstracts) |
| CaltechAUTHORS API | Pathak local relative density modulates | 19984 (6) | Pathak2013density SI |
| CaltechAUTHORS API | Pathak higher recovery faster strain rates | 17926 (6) | Pathak2012 SI (two PDFs) |
| CaltechAUTHORS API | Needleman plastically compressible hardening-softening-hardening | 448 (6) | same records |
| CaltechAUTHORS API | Abadi morphology micro-compression carbon nanotube forests | 6400 (6) | Abadi2012 (paper and ESI); Abadi 2013 APL (downloaded, not read) |
| CaltechAUTHORS API | Raney hydrogen concentrations aligned multiwall carbon nanotubes | 9590 (2) | Raney2011 record (restricted; abstract) |
| CaltechAUTHORS API | Misra density variation non-covalent functionalization carbon nanotube arrays | 18462 (4) | Misra2011 record (restricted) |
| CaltechAUTHORS API | Fraternali multiscale mass-spring carbon nanotube foams | 8583 (4) | Blesgen2013 (read); Thevamaran 2014 JAM (downloaded, not used) |
| CaltechAUTHORS API | Raney Fraternali Daraio bistable carbon nanotube foams | 4281 (4) | restricted records only |
| CaltechAUTHORS API | Shock formation and rate effects in impacted carbon nanotube foams | 109993 (2) | Thevamaran2015 SI (mmc1.pdf) |
| CaltechAUTHORS API | Compressive response of vertically aligned carbon nanotube films gleaned from in situ flat-punch indentations | 111008 (2) | Pathak2013jmr PDF |
| OSTI API | Local relative density modulates failure ... / carbon nanotube forest compression Pathak / plastically compressible hardening-softening-hardening | (6 each) | nothing relevant |
| arXiv API | all:"plastically compressible" | 0 | - |
| Semantic Scholar batch | 15 DOIs (Maschmann2014, Gao2012, Lu2012 ...) | 429 twice | - |
| Crossref `works/<doi>` | Lu2012, Needleman2012, Needleman2015, Zhang2010, Maschmann2014, Cao2011 | 6 | Zhang2010 abstract only |
| Crossref bibliographic | Mesarovic Mechanical behavior of a carbon nanotube turf Scripta Materialia 2007 | (3) | Mesarovic2007 DOI |
| WebSearch | Hutchens Caltech thesis carbon nanotube bundles compression buckling thesis.library.caltech.edu | 10 links | Hutchens2011thesis PDF |
| WebSearch | 304 stainless steel product data bulletin mean coefficient of thermal expansion 32-1500 F modulus of elasticity pdf | 19 links | Cleveland-Cliffs bulletin, Upmet and Rolled Alloys datasheets |
| WebSearch | 304 stainless steel strip foil temper annealed quarter half full hard yield strength ASTM A666 table ksi MPa | 16 links | Gibbs Interwire 304 strip datasheet |
| WebSearch | "Continuum analysis of carbon nanotube array buckling enabled by anisotropic elastic measurements and modeling" pdf | 10 links | no open copy (Illinois experts page 403) |
| WebSearch | Pathak Raney Daraio "Effect of morphology on the strain recovery of vertically aligned carbon nanotube arrays" pdf | 10 links | Raney-lab PDF (read) |
| WebFetch | McMaster stainless-steel shim stock family page; product 2316K303 | - | families and tempers only (18-8, 316; 1/2 and full hard; no 304, no tolerance text); detail page empty |

## Full texts and open files read

| Key | Copy used |
|---|---|
| Hutchens2011thesis | CaltechTHESIS `thesis.caltech.edu/6454/1/PhDthesis_Hutchens-S-B_2011.pdf` (the `thesis.library.caltech.edu` host timed out over IPv6; IPv4 worked) |
| Mohan2014thesis | CaltechTHESIS `thesis.caltech.edu/8235/1/Nisha_Mohan_2014.pdf` |
| Hutchens2010 (SI), Hutchens2012apl, Hutchens2012aplErratum, Pathak2012 (SI), Pathak2013density (SI), Abadi2012, Blesgen2013, Thevamaran2015 (SI), Pathak2013jmr | CaltechAUTHORS record files (records r59vc-3fs65, c5krr-ave21, ameq3-fts69, mehad-gq046, j9vsn-2m052, x28fa-1gc23, v49y3-twt81, txx6w-8f419) |
| Pathak2013morph | Raney lab page PDF, `raney.seas.upenn.edu/wp-content/uploads/2016/12/Pathak-2013-Effect-of-morphology-on-strain-recovery-of-VACNTs.pdf` |
| Won2013 | PMC3870663 (HTML) |
| Roberts2026 | PMC13422402 (CC BY) |
| Davis2018thesis | MOspace bitstream ed949a2e-1ef1-4ecf-84c1-6c06166e52c8 |
| Cao2010thesis (no DOI) | Changhong Cao, "Measurement of Vertically Aligned Carbon Nanotube Array Compression Response", MS thesis, Stony Brook University, 2010, hdl.handle.net/1951/55379 (SUNY DSpace bitstream) |
| CLF304 (no DOI) | Cleveland-Cliffs "304/304L Stainless Steel" product data bulletin (CLF_ProductData_304-304LSS_052021.pdf, Cleveland-Cliffs investor CDN) |
| Upmet304 (no DOI) | Upmet "304 Stainless Steel Sheet, Coil, and Plate - AMS 5511, 5513" datasheet, `upmet.com/sites/default/files/datasheets/304-304l.pdf` |
| Gibbs304strip (no DOI) | Gibbs Interwire "Type 304 Stainless Steel Strip" datasheet, `gibbswire.com/wp-content/uploads/2025/08/Gibbs-Datasheet-Strip-5-Type-304-Stainless.pdf` |
| Sypherd2019, Snow2020 (no DOIs; abstracts only) | scholarsarchive.byu.edu/etd/7733 and /etd/9216 (abstract pages; PDFs 403) |

## Blocked (candidates for the lab-Pi browser)

The Pi helper's files in this folder (`sources-pi.md`, `pi-fulltext-notes.md`, same day) already read Lu2012
(Springer) and Hanna2014 (IEEE) from BYU's network and Raney2011 through Raney's 2012 Caltech thesis
(doi:10.7907/25R0-JT92), so those are covered there; Wiley, ScienceDirect and science.org showed challenges to the Pi.
Their numbers (Hanna2014, Lu2012, Raney2012thesis, and the Hutchens Fig. 5.3c buckle spacing) were transcribed from
`pi-fulltext-notes.md` into `calibration-data.csv` (23 rows, each noted "transcribed ... not re-read here").

| Item | What happened |
|---|---|
| Hutchens2011 (JMPS) and its erratum; Needleman2012; Pathak2012 and Pathak2013density main texts; Raney2011; Misra2011 | CaltechAUTHORS records restricted; publisher closed; IISc eprints 403; IOP PDF 403 |
| Maschmann2014 (anisotropic constants); Gao2012 | Elsevier closed; Illinois experts page 403 |
| Lu2012; Joseph 2013 Kentucky dissertation (UKnowledge 403); Qiu2011; Mesarovic2007; Cao2011; Zhang2010; Qi2003; Needleman2015 (Groningen 403) | closed or 403 |
| Bedewy2009 SAXS profile magnitude; Bedewy 2014 Michigan PhD thesis (Deep Blue DSpace API 403); Yaglioglu2012 and BrielandShoultz2014 Deep Blue copies | 403 |
| Thevamaran2015 main text (ScienceDirect accepted manuscript 403); Liang2017, Radhakrishnan2013 (bronze at ScienceDirect, not fetched) | 403 or not tried |
| Sypherd 2019, Snow 2020, Fazio 2012 BYU theses (ScholarsArchive PDFs 403; WebFetch 403); Hanna2014 (IEEE; since read by the Pi helper) | 403 / closed |
| Li2015 (IOP 403); Cao2005; Suhr2007 | closed |
| McMaster shim-stock tolerance and 304 availability (JS-rendered pages) | the repo BOM lists 316 rolls 9548K201 and 9548K111 at +/-0.0001 in. from an earlier WebFetch |

## Open leads

1. Mohan, Cheng, Greer, Needleman 2013 J. Appl. Mech. 80:040912 (doi:10.1115/1.4024179) has an open CaltechAUTHORS
   copy and more non-normality detail; not read this session.
2. Lattanzi et al. 2012 J. Appl. Phys. (nonlinear viscoelasticity of VACNT foams; CaltechAUTHORS copy) and Abadi
   2013 APL (buckling-driven delamination; downloaded) for rate and substrate-adhesion numbers.
3. A Google Scholar pass through the Pi for any explicit punch-radius law for continuous forests.
