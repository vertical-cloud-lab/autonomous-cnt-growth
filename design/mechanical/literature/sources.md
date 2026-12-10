# Sources: searches behind the mechanical-testing literature review

Session 2026-12-09, 07:53 to about 08:30 UTC, manual searches only. Companion files:
[`review.md`](review.md) (synthesis) and [`references.bib`](references.bib) (DOI on every entry).

## Scope and constraints

- **Edison Scientific:** not run; the API key returned 403 this session.
- **Google Scholar:** not used (blocks runners; needs the lab Pi via the blocked-site-search skill).
- **Semantic Scholar keyword search:** all six attempts (07:54 and 08:20 UTC) returned HTTP 429 (shared rate limit, no API
  key), so keyword coverage rests on OpenAlex, Crossref and web search. Semantic Scholar per-DOI
  lookups (`/graph/v1/paper/DOI:...`) worked and were used for abstracts and TLDRs of 15 papers; most
  Elsevier and Nature abstracts are withheld there.
- **Publisher pages:** ScienceDirect, RSC, Wiley `pdfdirect`, DTIC and one IISc eprint returned 403,
  and MDPI returned 502; nothing was fetched through the lab Pi. Where an open copy existed elsewhere
  (OSTI, arXiv, Europe PMC, university repositories, author pages) it was used instead.
- **DOI resolution:** every DOI in `references.bib` was resolved against the Crossref REST API
  (`api.crossref.org/works/<doi>`) when the bib was built; the one arXiv DOI was resolved through
  doi.org and the DataCite API. Bibliographic Crossref queries were used to find DOIs; DOIs recalled
  from memory differed from Crossref for 15 of the 18 forest-mechanics papers checked in the first
  batch, so none was used unresolved.
- Downloads were kept in `/tmp` and not committed.

## Logged API queries

Total hits are the engine's reported result count for the query (Crossref counts are loose
relevance matches and mostly meaningless beyond the top rows); "shown" is how many top results were
inspected. Crossref bibliographic queries were DOI lookups for known papers.

| UTC | Engine | Query | Total hits | Shown |
|---|---|---|---|---|
| 07:54 | SemanticScholar | carbon nanotube forest growth under mechanical load | error | 0 |
| 07:54 | OpenAlex | carbon nanotube forest growth against applied load | 5668 | 10 |
| 07:54 | SemanticScholar | in situ force measurement during carbon nanotube forest growth | error | 0 |
| 07:54 | OpenAlex | forces generated during carbon nanotube forest growth | 5334 | 10 |
| 07:54 | SemanticScholar | Hart Slocum force output catalytic growth carbon nanotube | error | 0 |
| 07:54 | SemanticScholar | Bedewy Hart mechanical coupling limits lifetime carbon nanotube forest | error | 0 |
| 07:58 | Crossref | Hart Slocum force output control of film structure microscale shape transfer carbon nanotube growth mechanical pressure | 27716 | 3 |
| 07:58 | OpenAlex | (no text) [&filter=cites:W2905415388&sort=publication_year:desc] | 11 | 11 |
| 07:59 | Crossref(bibliographic) | Qi Teo Lau Boyce Milne Robertson Gleason 2003 Determination of mechanical properties of carbon nanotubes and vertically aligned carbon nanotube forests using nanoindentation J Mech Phys Solids | 66425 | 2 |
| 07:59 | Crossref(bibliographic) | Cao Dickrell Sawyer Ghasemi-Nejhad Ajayan 2005 Super-compressible foamlike carbon nanotube films Science | 502141 | 2 |
| 08:00 | Crossref(bibliographic) | Suhr Victor Ci Sreekala Zhang Nalamasu Ajayan 2007 Fatigue resistance of aligned carbon nanotube arrays under cyclic compression Nature Nanotechnology | 41267 | 2 |
| 08:00 | Crossref(bibliographic) | Hutchens Hall Greer 2010 In situ mechanical testing reveals periodic buckle nucleation and propagation in carbon nanotube bundles Advanced Functional Materials | 136552 | 2 |
| 08:00 | Crossref(bibliographic) | Hutchens Needleman Greer 2011 Analysis of uniaxial compression of vertically aligned carbon nanotubes J Mech Phys Solids | 583464 | 2 |
| 08:00 | Crossref(bibliographic) | Pathak Cambaz Kalidindi Swadener Gogotsi 2009 Viscoelasticity and high buckling stress of dense carbon nanotube brushes Carbon | 142607 | 2 |
| 08:00 | Crossref(bibliographic) | Pathak Lim Raney Daraio Greer 2012 Higher recovery and better energy dissipation at faster strain rates in carbon nanotube bundles: an in-situ study ACS Nano | 3960 | 2 |
| 08:00 | Crossref(bibliographic) | Maschmann Zhang Wheeler Du Dai Baur 2011 In situ SEM observation of column-like and foam-like CNT array nanoindentation ACS Applied Materials Interfaces | 101485 | 2 |
| 08:00 | Crossref(bibliographic) | Maschmann Ehlert Park Mollenhauer Maruyama Hart Baur 2012 Visualizing strain evolution and coordinated buckling within CNT arrays by in situ digital image correlation Advanced Functional Materials | 11363 | 2 |
| 08:01 | Crossref(bibliographic) | Lu Joseph Zhang Maschmann Dai Baur 2012 Large-displacement indentation testing of vertically aligned carbon nanotube arrays Experimental Mechanics | 82183 | 2 |
| 08:01 | Crossref(bibliographic) | Xu Futaba Yamada Yumura Hata 2010 Carbon nanotubes with temperature-invariant viscoelasticity from -196 to 1000 C Science | 100473 | 2 |
| 08:01 | Crossref(bibliographic) | Zbib Mesarovic Lilleodden McClain Jiao Bahr 2008 The coordinated buckling of carbon nanotube turfs under uniform compression Nanotechnology | 9080 | 2 |
| 08:01 | Crossref(bibliographic) | Tong Zhao Delzeit Kashani Meyyappan Majumdar 2008 Height independent compressive modulus of vertically aligned carbon nanotube arrays Nano Letters | 29936 | 2 |
| 08:01 | Crossref(bibliographic) | Cao Reiner Chung Chang Kao Kukta Korach 2011 Buckling initiation and displacement dependence in compression of vertically aligned carbon nanotube arrays Carbon | 118841 | 2 |
| 08:01 | Crossref(bibliographic) | Maschmann Zhang Du Dai Baur 2011 Length dependent foam-like mechanical response of axially indented vertically oriented carbon nanotube arrays Carbon | 34221 | 2 |
| 08:01 | Crossref(bibliographic) | Pathak Raney Daraio 2013 Effect of morphology on the strain recovery of vertically aligned carbon nanotube arrays: an in situ study Carbon | 211119 | 2 |
| 08:01 | Crossref(bibliographic) | Mesarovic McCarter Bahr Radhakrishnan Richards Richards McClain Jiao 2007 Mechanical behavior of a carbon nanotube turf Scripta Materialia | 15806 | 2 |
| 08:02 | Crossref(bibliographic) | Pathak Mohan Decolvenaere Needleman Bedewy Hart Greer 2013 Local relative density modulates failure and strength in vertically aligned carbon nanotubes ACS Nano | 2866 | 2 |
| 08:02 | Crossref(bibliographic) | Raney Misra Daraio 2011 Tailoring the microstructure and mechanical properties of arrays of aligned multiwall carbon nanotubes by utilizing different hydrogen concentrations during synthesis Carbon | 54682 | 2 |
| 08:02 | Crossref(bibliographic) | Yaglioglu Cao Hart Martens Slocum 2012 Wide range control of microstructure and mechanical properties of carbon nanotube forests: a comparison between fixed and floating catalyst CVD techniques Advanced Functional Materials | 7185 | 2 |
| 08:02 | Crossref(bibliographic) | Bradford Wang Zhao Zhu 2011 Tuning the compressive mechanical properties of carbon nanotube foam Carbon | 2778524 | 2 |
| 08:02 | Crossref(bibliographic) | Raney Wang Daraio 2013 Control of microstructural heterogeneities in carbon nanotube foams Carbon | 1564602 | 2 |
| 08:02 | Crossref(bibliographic) | Bedewy Hart 2013 Mechanical coupling limits the density and quality of self-organized carbon nanotube growth Nanoscale | 475965 | 2 |
| 08:02 | Crossref(bibliographic) | Bedewy Meshot Guo Verploegen Lu Hart 2009 Collective mechanism for the evolution and self-termination of vertically aligned carbon nanotube growth J Phys Chem C | 107887 | 2 |
| 08:02 | Crossref(bibliographic) | Han Graff Welch Marsh Franks Strano 2008 A mechanochemical model of growth termination in vertical carbon nanotube forests ACS Nano | 23514 | 2 |
| 08:03 | Crossref(bibliographic) | De Volder Park Tawfick Hart 2014 Strain-engineered manufacturing of freeform carbon nanotube microstructures Nature Communications | 29485 | 2 |
| 08:03 | Crossref(bibliographic) | Brieland-Shoultz Tawfick Park Bedewy Maschmann Baur Hart 2014 Scaling the stiffness strength and toughness of ceramic-coated nanotube foams into the structural regime Advanced Functional Materials | 8776 | 2 |
| 08:03 | Crossref(bibliographic) | Poelma Morana Vollebregt Schlangen van Zeijl Fan Zhang 2014 Tailoring the mechanical properties of high-aspect-ratio carbon nanotube arrays using amorphous silicon carbide coatings Advanced Functional Materials | 24377 | 2 |
| 08:03 | Crossref(bibliographic) | Hutchison Morrill Aten Turner Jensen Howell Vanfleet Davis 2010 Carbon nanotubes as a framework for high-aspect-ratio MEMS fabrication Journal of Microelectromechanical Systems | 38825 | 2 |
| 08:03 | Crossref(bibliographic) | Fazio Lund Wood Jensen Davis Vanfleet material properties of carbon-infiltrated carbon nanotube-templated structures for microfabrication of compliant mechanisms | 146284 | 2 |
| 08:03 | Crossref(bibliographic) | Talapatra Kar Pal Vajtai Ci Victor Shaijumon Kaur Nalamasu Ajayan 2006 Direct growth of aligned carbon nanotubes on bulk metals Nature Nanotechnology | 1807 | 2 |
| 08:03 | Crossref(bibliographic) | Hashempour Vicenzo Zhao Bestetti 2013 Direct growth of MWCNTs on 316 stainless steel by chemical vapor deposition: effect of surface nano-features on CNT growth and structure Carbon | 49241 | 2 |
| 08:03 | Crossref(bibliographic) | Koratkar Wei Ajayan 2002 Carbon nanotube films for damping applications Advanced Materials | 1063482 | 2 |
| 08:04 | Crossref(bibliographic) | Futaba Hata Yamada Hiraoka Hayamizu Kakudate Tanaike Hatori Yumura Iijima 2006 Shape-engineerable and highly densely packed single-walled carbon nanotubes and their application as super-capacitor electrodes Nature Materials | 2998 | 2 |
| 08:04 | Crossref(bibliographic) | Tawfick Zhao Maschmann Brieland-Shoultz De Volder Baur Lu Hart 2013 Mechanics of capillary forming of aligned carbon nanotube assemblies Langmuir | 29178 | 2 |
| 08:04 | Crossref(bibliographic) | Hata Futaba Mizuno Namai Yumura Iijima 2004 Water-assisted highly efficient synthesis of impurity-free single-walled carbon nanotubes Science | 136169 | 2 |
| 08:06 | OpenAlex | (no text) [&filter=cites:W2104368892,publication_year:2016-2026&sort=publication_year:desc] | 26 | 26 |
| 08:06 | OpenAlex | in situ monitoring and control of carbon nanotube synthesis | 69085 | 5 |
| 08:06 | OpenAlex | high temperature nanoindentation vertically aligned carbon nanotube | 1570 | 8 |
| 08:06 | OpenAlex | quartz crystal microbalance carbon nanotube growth in situ mass | 3769 | 6 |
| 08:06 | OpenAlex | microcantilever resonance carbon nanotube growth chemical vapor deposition in situ | 342 | 6 |
| 08:06 | OpenAlex | substrate curvature stress carbon nanotube growth | 10000 | 6 |
| 08:06 | Crossref | elevated temperature compression vertically aligned carbon nanotube arrays | 2628849 | 6 |
| 08:07 | OpenAlex | carbon infiltrated carbon nanotube mechanical properties | 12733 | 15 |
| 08:07 | OpenAlex | carbon nanotube templated microfabrication infiltration modulus strength | 279 | 10 |
| 08:07 | Crossref | carbon-infiltrated carbon nanotube Jensen Davis Vanfleet | 1631551 | 10 |
| 08:07 | OpenAlex | carbon nanotube stainless steel 316L growth carbon infiltrated | 239 | 10 |
| 08:08 | Crossref(bibliographic) | Hancock Michas Jensen Rivera Vanfleet 2025 Mechanisms for carbon nanotube growth on oxidized 316L stainless steel substrates Applied Surface Science | 237324 | 2 |
| 08:08 | Crossref(bibliographic) | Masarapu Wei 2007 Direct growth of aligned multiwalled carbon nanotubes on treated stainless steel substrates Langmuir | 383356 | 2 |
| 08:08 | OpenAlex | vertically aligned carbon nanotube stainless steel foil alumina barrier layer growth | 520 | 10 |
| 08:08 | OpenAlex | carbon nanotube forest coated cantilever beam vibration damping natural frequency | 127 | 10 |
| 08:08 | OpenAlex | vibrating reed carbon nanotube film modulus | 172 | 6 |
| 08:08 | OpenAlex | dynamic mechanical analysis vertically aligned carbon nanotube coated beam loss factor | 5731 | 8 |
| 08:08 | Crossref(bibliographic) | Bhowmick Pugno interconnected carbon nanotube structures in situ high temperature compression 750 C Carbon 2019 | 1625703 | 2 |
| 08:09 | Crossref(bibliographic) | Abadi Maschmann Mortuza Banerjee Baur Graham Cola reversible tailoring of mechanical properties of carbon nanotube forests by immersing in solvents Carbon | 128011 | 2 |
| 08:09 | Crossref(bibliographic) | Stein Kaiser Constable Acauan Wardle exohedral physisorption of ambient moisture scales non-monotonically with fiber proximity in aligned carbon nanotube arrays | 6408 | 2 |
| 08:09 | Crossref(bibliographic) | resonant frequency cantilever multi-walled carbon nanotube film grown thickness Young's modulus Carbon 2012 | 1291024 | 2 |
| 08:09 | Crossref(bibliographic) | Turq Ohmae Martin humidity adhesion vertically aligned carbon nanotube film microtribology | 82552 | 2 |
| 08:09 | Crossref(bibliographic) | Lattanzi Raney De Nardo Misra Daraio nonlinear viscoelasticity of freestanding and polymer-anchored vertically aligned carbon nanotube foams Journal of Applied Physics | 55060 | 2 |
| 08:09 | Crossref(bibliographic) | Ozkan Nalamasu Ajayan Kim? growth of carbon nanotube forests on flexible metal substrates advances challenges applications Carbon 2023 | 278252 | 2 |
| 08:13 | OpenAlex | carbon nanotube forest in situ indentation during growth | 443 | 8 |
| 08:13 | OpenAlex | mechanical probe chemical vapor deposition reactor growing nanotube forest stiffness real time | 191 | 8 |
| 08:13 | Crossref | in situ nanoindentation during chemical vapor deposition growth carbon nanotube | 7712166 | 8 |
| 08:19 | OpenAlex | (no text) [&filter=cites:W4401025806&sort=publication_year:desc] | 14 | 14 |
| 08:19 | OpenAlex | (no text) [&filter=cites:W2951295438,publication_year:2021-2026&sort=publication_year:desc] | 15 | 15 |
| 08:20 | SemanticScholar | carbon nanotube forest mechanical force during growth in situ | error | 0 |
| 08:20 | SemanticScholar | vertically aligned carbon nanotube nanoindentation in situ high temperature | error | 0 |

## Web searches (WebSearch tool, 2026-12-09)

The tool returns 10 links per query and no total count.

| Query | What it added |
|---|---|
| "in-situ ESEM synthesis" CNT forest self-assembly Maschmann Carbon 2024 | arXiv 2402.19336 (open preprint of Surya2024), NSF PAR copies |
| nanoindentation of carbon nanotube forest during growth inside CVD reactor in situ probe | Dee2019 again; Dee's 2020 MIT PhD thesis record; no in-reactor indentation |
| wafer curvature stress measurement during carbon nanotube forest growth in situ | nothing on wafer curvature; pointed to DeVolder2014 |
| vertically aligned carbon nanotube forest grown on cantilever beam damping natural frequency vibration test Koratkar | Zhao2018 review (arXiv 1711.00623); an unidentified 2012 Carbon cantilever-resonance paper (open lead) |
| humidity effect compressive behavior vertically aligned carbon nanotube forest mechanical properties water adsorption | Stein2014, Turq2005, Abadi2014 (the tool's summary of Turq2005 contradicted the arXiv abstract; the abstract was used) |
| "carbon nanotube" forest compression in situ at growth temperature or inert atmosphere before cooling modulus measured inside furnace | Bhowmick2019 (open UniTN copy); arXiv 2611.00739 (Muroga2026) |
| micromanipulator probe growing carbon nanotube forest environmental SEM in situ growth mechanical contact | no probe-in-ESEM growth study; Dee2019 again |
| patent indenter force sensor inside chemical vapor deposition chamber measure mechanical properties of carbon nanotube array during growth | US 8,372,470 (Hart, Slocum, van Laake; MIT); US 8,048,688 (array modulus by axial compression, not checked) |
| Brieland-Shoultz "Scaling the stiffness, strength, and toughness of ceramic-coated nanotube foams into the structural regime" abstract | abstract numbers via listings (zendy, scite, DTIC) |
| Raney Misra Daraio 2011 hydrogen concentrations ... Carbon 49 3631 | abstract findings via Caltech and IISc records |
| Yaglioglu Cao Hart Martens Slocum 2012 "fixed and floating catalyst" ... | abstract via listings; University of Michigan Deep Blue copy (not opened) |

WebFetch: `patents.google.com/patent/US8372470` (first 100,000 of 257,569 characters read; claims not
reached).

## Citation chasing

| Seed | Direction | Route | Result |
|---|---|---|---|
| Dee2019 (W2905415388) | forward | OpenAlex `cites:` | 11 works, all screened by title; Surya2024, Kaiser2021, Hajilounezhad2019 kept |
| HartSlocum2006 (W2104368892) | forward, 2016 to 2026 | OpenAlex `cites:` | 26 works screened; Su2017, Simsek2026, Kaiser2021, Dee2019 kept |
| Surya2024 (W4401025806) | forward | OpenAlex `cites:` | 14 works; Safavigerdini2025, Roy2025 kept |
| Hajilounezhad2019 (W2951295438) | forward, 2021 to 2026 | OpenAlex `cites:` | 15 works; Hajilounezhad2021, Reinhard2026, Pandey2021 kept |
| Dee2019 | backward | reference list in the OSTI manuscript | HartSlocum2006, Han2008, BedewyHart2013, Maschmann2015 confirmed as the prior work |
| Surya2024 | backward | introduction and Fig. 1 of arXiv 2402.19336 | in-situ methods map (TEM, SEM, laser, video, SAXS); no mechanical probe |

## Abstract sources

OpenAlex `abstract_inverted_index` (most abstracts), PubMed E-utilities by DOI (Suhr2007, Tong2008,
Zbib2008, Pathak2013density, BedewyHart2013, Han2008, Masarapu2007, Talapatra2006, Stein2014,
DeVolder2014, Futaba2006, Tawfick2013), the arXiv API (Muroga2026, Zhao2018, Turq2005,
Safavigerdini2025), Semantic Scholar by DOI (Hajilounezhad2019) and abstract listings found by web
search (BrielandShoultz2014, Raney2011, Yaglioglu2012).

## Full texts read (open access)

| Key | Copy used |
|---|---|
| Dee2019 | OSTI accepted manuscript, `osti.gov/servlets/purl/1498100` (main text; supporting information not included) |
| Surya2024 | arXiv 2402.19336 (CC BY 4.0) |
| Pathak2009 | Aston University repository accepted manuscript |
| Pathak2013morph | author lab page PDF (Raney lab, University of Pennsylvania) |
| Poelma2014 | TU Delft repository accepted manuscript |
| Bhowmick2019 | University of Trento (IRIS) repository |
| Moyer2023 | OSTI accepted manuscript (LLNL-JRNL-845540), `osti.gov/servlets/purl/2005057` |
| Roumeli2019 | Europe PMC full text, PMC6474093 |
| Roberts2026 | Frontiers open-access PDF |

Theses cited by link only (no DOI, not in the bib; abstracts read): Dee, MIT SM 2015
(hdl.handle.net/1721.1/101328); Dee, MIT PhD 2020 (record found, abstract fragment only); Bedewy,
Michigan PhD 2014 (hdl.handle.net/2027.42/107179); Ajiboye, Missouri MS 2016
(hdl.handle.net/10355/65983); Fazio, BYU MS 2012; Sypherd, BYU 2019 (ETD 8733); Snow, BYU 2020
(ETD 10225).

## Open leads (not followed this session)

1. Dee2019 supporting information (Fig. S7 high-temperature compression; apparatus details) and
   Dee's 2020 MIT PhD thesis full text.
2. Claims of US 8,372,470 and US 8,048,688; a Google Patents search for in-reactor indentation.
3. The 2012 Carbon paper on cantilever resonance with a grown MWCNT film (named by a web-search
   summary, not identified).
4. Full texts for numbers not reached: Qi2003, Lu2012, Cao2005, Suhr2007, Raney2011, Yaglioglu2012
   (Deep Blue copy), BrielandShoultz2014, Abadi2014, Hashempour2013, Hancock2025, Reinhard2026,
   Koratkar2002.
5. Hart and Bedewy DOE final report "Understanding and Controlling Nanoscale Crystal Growth Using
   Mechanical Forces" (doi:10.2172/1160219, OSTI 1160219); its OpenAlex abstract appears mismatched.
6. Google Scholar pass through the lab Pi and an Edison literature run, to test the "no precedent
   found" statement before it goes into the proposal.
