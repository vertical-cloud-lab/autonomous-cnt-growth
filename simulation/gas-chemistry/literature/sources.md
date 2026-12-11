# Sources and queries (Run 3, gas-phase chemistry, API and open-access pass)

Every query of the API and open-access literature pass for the gas-phase chemistry run, 2026-12-11.
This pass used only public APIs and open full text: OpenAlex, Semantic Scholar, Crossref, PubMed
Central and Europe PMC, institutional repositories (MIT DSpace, U. Michigan Deep Blue, WHOAS, Zaguan,
OSTI), group and author pages, GitHub, and general web search. No Google Scholar, no lab Pi, no
browser, no sign-ins. Edison was unavailable (API key refused with 403; not retried). Publisher pages
reached through the lab Pi are logged separately in [`sources-pi.md`](sources-pi.md).
Downloads were kept in `/tmp` on the runner and never committed.

Columns: engine | exact query, filter or URL | hits | kept. "Hits" is the engine's reported total
(OpenAlex `meta.count`, Semantic Scholar `total`), or the HTTP result for a direct file request.

## A. Validation data: theses and open full text (lead session)

| Engine | Query, filter or URL | Hits | Kept |
|---|---|---|---|
| MIT DSpace (web) | `https://dspace.mit.edu/handle/1721.1/53118` | item page, 200 | Plata 2009 PhD thesis metadata; rights statement (view for any purpose, no reproduction) |
| MIT DSpace (web) | `.../bitstreams/36caa547-.../download` | captcha (AWS WAF) | nothing; not solved |
| MIT DSpace REST | `https://dspace.mit.edu/server/api/core/bitstreams/36caa547-9a41-44c2-8da2-52585507ac6c/content` | 200, 58.7 MB PDF | Plata thesis full text (224 pp., scanned with OCR). Ch. 4 Figs. 3-5, Ch. 5 Tables S1-S2 digitized or transcribed into `validation_data/plata2009_thesis_*.csv` |
| U. Michigan Deep Blue REST | `https://deepblue.lib.umich.edu/server/api/discover/search/objects?query=Meshot carbon nanotube` | 403 (Cloudflare "Just a moment") | nothing; Deep Blue blocks the runner. Needs the Pi route |
| OpenAlex | `search=Meshot carbon nanotube dissertation` | 39 | Plata thesis also on WHOAS (doi:10.1575/1912/2970); J. Li 2016 Deep Blue thesis "Repeatable high-yield CNT growth by moisture-controlled decoupled CVD" (hdl 2027.42/120663, lead for Pi route); Bedewy 2014 thesis (hdl 2027.42/107179) |
| OpenAlex | `filter=type:dissertation,title.search:carbon nanotube` + `search=Meshot` | 41 | no Meshot thesis indexed; Vincent 2014 MIT thesis (hdl 1721.1/89984, process variables, lead); Polsen 2013 Deep Blue thesis (lead) |
| OpenAlex | `search=decoupled thermal treatment vertically aligned carbon nanotube growth dissertation Michigan`, `filter=type:dissertation` | 17 | J. Li 2016 (Deep Blue), Bedewy 2014; no Meshot thesis |
| WebSearch | `Meshot dissertation University of Michigan carbon nanotube growth kinetics deepblue 2027.42` | 10 links | no thesis found; APS March Meeting 2009 abstract A24.4 (Meshot, Hart; decoupled CVD) found but returned 403 |
| WebFetch | `https://meetings-archive.aps.org/mar/2009/a24/4` | 403 | nothing |
| OpenAlex | `search=Nessim carbon nanotube`, `filter=type:dissertation` | 98 | Bonaparte 2009 (hdl 1721.1/57675, oxygen effects, Thompson group), Morgan 2007 (hdl 1721.1/44816), Kim 2006 (hdl 1721.1/35064, role of H2) as leads; Nessim thesis not in the first page |
| MIT DSpace REST discover | `https://dspace.mit.edu/server/api/discover/search/objects?query=Nessim carbon nanotube&dsoType=ITEM` | 24 | Nessim 2009 PhD thesis (hdl 1721.1/53249); Johnson et al. 2021 "Oxygen-functionalized alkyne precursors in carbon nanotube growth" (hdl 1721.1/136855, lead); Shi et al. 2018 review (hdl 1721.1/120113, lead) |
| MIT DSpace REST | `.../server/api/core/items/f5793fe0-.../bundles`, then bitstream `75a20373-d07f-43a6-a228-837634e10c89/content` | 200, 166 MB PDF | Nessim thesis full text (336 pp.). Ch. 8 Fig. 8.1 labels and Ch. 9 Fig. 9.4 digitized into `validation_data/nessim2009_thesis_*.csv` |
| OpenAlex | `search=Carbon nanotube synthesis for integrated circuit interconnects` | 3 shown | confirms no DOI for the Nessim thesis (handle only) |
| OpenAlex | `search=ethylene pyrolysis flow reactor`, `filter=is_oa:true` | 19,082 | Zaragoza open manuscripts (Viteri et al. 2016 Energy Fuels; Adánez-Rubio et al. 2020 Fuel); Kagaku Kogaku 1969 and 1972 nonisothermal flow-reactor papers (J-STAGE, Japanese; the 1972 paper was read next, see below); Energy Procedia 2015 laminar flow reactor C2 pyrolysis (lead) |
| Zaguan (unizar) | `https://zaguan.unizar.es/record/62004/files/texto_completo.pdf` | 200 | Viteri et al. 2016 accepted manuscript: reactor description (45 mm ID, 800 mm, 160 mm isothermal, tr = 4168/T s); temperature series only with 1% H2S, so not used as neat-ethylene validation |
| Zaguan (unizar) | `https://zaguan.unizar.es/record/101614/files/texto_completo.pdf` | 200 | Adánez-Rubio et al. 2020 (S-PAH with H2S); not used |
| OpenAlex | `search=Soot formation from C2H2 and C2H4 pyrolysis at different temperatures` | 632 | Ruiz et al. 2007 J. Anal. Appl. Pyrolysis 79, 244: doi 10.1016/j.jaap.2006.10.012, closed access (no repository copy). Needs the Pi route |
| OpenAlex | `search=Pyrolysis of ethylene ammonia mixture formation of soot gases and PAH` | 418 | Viteri et al. 2025 Proc. Combust. Inst. 41, 105900 (Zaragoza group), CC BY-NC, Zaguan record 164094 |
| Zaguan (unizar) | `https://zaguan.unizar.es/record/164094/files/texto_completo.pdf` | 200 | Viteri et al. 2025: 3% C2H4 in Ar, 1275-1475 K, 1 atm, tr = 4168/T s, "C2H4 conversion is nearly 100%" (p. 2) |
| OpenAlex | `search=Gas and Particulate Matter Products Formed in a Laminar Flow Reactor Pyrolysis of Single-Component C2 Fuels` | 287 | Energy Procedia 2015 (doi 10.1016/j.egypro.2015.02.022), CC BY-NC-ND |
| ScienceDirect | `https://www.sciencedirect.com/science/article/pii/S1876610215001228/pdf` | 403 | nothing (ScienceDirect blocks the runner even for open articles) |
| OpenAlex | `search=Effect of recirculation gases on soot formed from ethylene pyrolysis` | 1 shown | Abián et al. 2012 Combust. Sci. Technol. 184, 980 (CO2/H2O addition to ethylene pyrolysis): closed; lead for the water question |
| Crossref | `works/10.1016/j.proci.2025.105900`, `works/10.1016/j.jaap.2006.10.012`, `works/10.1575/1912/2970` | 3 records | bibliographic details for Viteri 2025, Ruiz 2007 and the WHOAS copy of the Plata thesis |
| MIT DSpace REST | `https://dspace.mit.edu/server/api/core/items/a90cc900-2be8-4215-a5b5-85128de707d2/bundles`, then the ORIGINAL bitstream `.../bitstreams/75af1eab-.../content` | 200, PDF | Bonaparte 2009 SB thesis full text; O2 series (Fig. 14, p. 25) digitized into `validation_data/bonaparte2009_thesis_O2_series.csv` |
| Crossref | `works?query.author=Meshot&rows=40` | 74 | journal papers only; no thesis record (theses rarely get Crossref DOIs) |
| pubs.acs.org | `https://pubs.acs.org/doi/suppl/10.1021/nn900446a/suppl_file/nn900446a_si_001.pdf` (Meshot 2009 SI) | 403 | nothing; the ACS SI blocks the runner. Main text read through the Pi (see `sources-pi.md`) |
| Crossref | `works/10.1252/kakoronbunshu1953.36.1223`, `works/10.1252/kakoronbunshu1953.33.786` | 2 records | Nakashio, Sakai, Haraguchi 1972 (Kagaku Kogaku 36, 1223-1230) and Haraguchi, Nakashio, Sakai 1969 (Kagaku Kogaku 33, 786-793); first-author order confirmed |
| J-STAGE | `https://www.jstage.jst.go.jp/article/kakoronbunshu1953/36/11/36_11_1223/_pdf` | 200, 8-page scanned PDF | Nakashio et al. 1972 full text (Japanese, English captions): H2-diluted ethylene, 850-1,150 C, 1 atm; Figs. 2-5 digitized into `validation_data/nakashio1972_*.csv` |
| OpenAlex | `works/doi:10.1021/ef300749q` (Sánchez et al. 2012, neat C2H4 and C2H2 pyrolysis, Zaragoza) | 1 | closed, no repository copy |
| Zaguan search (MARCXML export) | `search?p=PAH soot pyrolysis acetylene ethylene reaction temperature&of=xm` | 0 | nothing |
| Zaguan search (MARCXML export) | `search?ln=en&p=ethylene pyrolysis soot&of=xm` | 3 | Viteri 2025, Viteri 2016 (both already read) and Soler Vallés 2024 master's thesis (record 152319, CC BY-NC-SA 3.0) |
| Zaguan | `https://zaguan.unizar.es/record/152319/files/TAZ-TFM-2024-1500.pdf` | 200, 27-page PDF | Soler Vallés 2024: 3% C2H4 in Ar, 1,000-1,200 C, 2.8-3.3 s; Fig. 4.4 read from the vector drawing into `validation_data/soler2024_tfm_ethylene_pyrolysis.csv` |
| Zaguan | `https://zaguan.unizar.es/record/152319/export/xm` | 403 | nothing (license read from the search export instead) |
| OpenAlex | `works/doi:10.1016/j.carbon.2016.08.086` (Teblum 2016), `works/doi:10.1016/j.carbon.2018.01.072` (Yang 2018) | 2 | Teblum 2016 closed; Yang 2018 bronze on ScienceDirect only (blocks the runner) |
| detchem.com | HEAD of `/mechanisms/pyrolysis-of-ethylene-acetylene-and-propylene-in-cvd-of-carbon-10-march-2005/download/gm_C2H4_C2H2_C3H6_2005_chemkin.txt` | 200 | exact URL for mechanisms.md (file downloaded earlier by the Pi helper) |
| OpenAlex | `works/doi:10.1002/aic.690070432` (locations of Towell and Martin 1961) | 1 | only the Deep Blue copy is open |
| Crossref | `works/{10.1016/j.carbon.2016.08.086, 10.1021/jp5015719, 10.1016/j.carbon.2018.01.072, 10.1016/j.carbon.2012.02.065, 10.1016/S0008-6223(97)00175-9, 10.1002/aic.690070432}` | 6 records | titles and authors for the title-only entries in references.bib |

## B. Mechanism candidates (helper pass)

A helper agent ran this pass on 2026-12-11; it downloaded and counted the mechanism files (kept in
`/tmp`, never committed). Two sub-helpers searched validation data and CVD/CNT mechanism use.

| Engine | Query or target | Hits | Kept |
|---|---|---|---|
| GitHub API | `repos/CRECKMODELING/Kinetic-Mechanisms` | 1 | license: none |
| GitHub API | `git/trees/main?recursive=1` | 337 entries | three CRECK folders (C1_C3_HT, TOT_HT_SOOT, CVI-CVD) |
| GitHub API | `commits?path=` (3 folders) | 3 | last commit e70c7b7 |
| WebFetch | `creckmodeling.chem.polimi.it/kinetic-mechanisms/` | 404 | nothing |
| WebFetch | `www.creckmodeling.polimi.it/kinetics-mechanisms/` | 1 | terms text |
| Wayback CDX | `creckmodeling.chem.polimi.it/menu-kinetics*` | 80 | 2021 C1-C3 page |
| OpenAlex | `works/doi:10.1016/j.cartre.2023.100263`; full-text probes on Serse 2023 | 1; ethylene 1, Becker 1, acetylene 1, Norinaga 0, propylene 0 | OA status; content hints only |
| Semantic Scholar | Serse 2023 by DOI | 1 | abstract |
| Polimi repository, ScienceDirect, SSRN | Serse 2023 full text | timeout, 403, 403 | nothing |
| curl | ABF page and files (`combustion.berkeley.edu/soot/mechanisms/abf_files/`) | 3 files | ABF 1 bar mechanism, thermo, transport |
| WebSearch | `"USC Mech II" download chem.inp 111 species 784 reactions` | 10 | Stanford and ignis.usc.edu pages |
| curl | USC Mech II file and two validation pages | 3 | file |
| curl | CaltechMech page, three reports; CVS server | reports; server timed out | validation reports (C2H4) |
| curl | CaltechAUTHORS `dt322-tmx69` `mmc1.pdf` | 1 | species glossary only |
| curl | University of Galway downloads page, AramcoMech 3.0 and NUIGMech1.1 HT files, `C2.pdf`, `Experimental_Conditions.pdf` | all 200 | files and validation documents |
| curl | UCSD San Diego mechanism page and file | 200 | file |
| Crossref | `query.bibliographic` "A PAH growth mechanism and synergistic effect on PAH formation in counterflow diffusion flames" | 285,145 (relevance-ranked) | top hit (KM2 paper) |
| Semantic Scholar, OpenAlex | KM2 by DOI | 1 | KAUST repository abstract |
| WebSearch | `KAUST CCRC KM2 mechanism download Wang Raj Chung 2013 PAH growth mechanism chemkin` | 10 | none |
| WebSearch | `"KM2" kinetic mechanism PAH coronene download chemkin files supplementary Wang Raj Chung` | 10 | none |
| WebSearch | `"KAUST PAH Mechanism 2" OR "KAUST-PAH-Mechanism" KM2 ccrc.kaust.edu.sa` | 10 | none |
| OpenAlex | `search=ethylene pyrolysis detailed kinetic mechanism tubular reactor` | 1,991 | nothing new |
| OpenAlex | `title.search:ethylene pyrolysis`, sorted by citations | 469 | Hidaka 1999, Westbrook 1982, Dagaut 1990, Sánchez 2012, Norinaga 2008 |
| Semantic Scholar | `ethylene pyrolysis kinetic mechanism validation flow reactor shock tube` | 170 (after one 429) | same papers |
| OpenAlex, Galway repository | Nagaraja 2020 | 1 | PDF (CC BY), read; OSTI copies 404 |
| OpenAlex | Suzuki 2022, Kunugi 1969, Towell and Martin 1961 by DOI | 3 | abstracts |
| Crossref | 62 DOI lookups | 62 | metadata for the reference list |
| Nagoya University | `www.material.nagoya-u.ac.jp/nori_lab/rxn_mech.html` | page 200, file links 404 | nothing (the DETCHEM copy was used instead) |
| pubs.acs.org | `doi/suppl/10.1021/ie061207p/suppl_file/ie061207p_si_001.pdf` | 403 | nothing |
| OpenAlex `cites:` | Ruiz 2007 + "mechanism"; Sánchez 2012 + "kinetic"; Norinaga 2008 + "ethylene"; Pilla 2011; Hidaka 1999 + "ethylene pyrolysis"; Saggese 2014 + "ethylene pyrolysis" | 50; 39; 45; 45; 38; 38 | candidate validation sets (sub-helper) |
| OpenAlex | Polimi ROR filter on Sánchez, Ruiz, Norinaga | 1, 0, 2 | none (sub-helper) |
| OpenAlex | `ethylene pyrolysis flow reactor kinetic mechanism comparison`; `ethylene pyrolysis hydrogen dilution flow reactor kinetic modeling` | 9,839; 2,504 | sub-helper screening |
| WebSearch | about 10 queries on Norinaga, DETCHEM, Pilla, Hidaka, Kunugi and CRECK validation; 3 Wayback lookups | 10 each; 0 | sub-helper |
| OpenAlex | 4 CVD/CNT searches ("Kuwana Saito modeling CVD synthesis of carbon nanotubes nanoparticle formation from ferrocene"; "Endo Kuwana Saito gas-phase pyrolysis ethylene carbon nanotube"; "Meshot Plata Hart engineering vertically aligned carbon nanotube growth by decoupled thermal treatment of precursor and catalyst"; "Plata Hart Gschwend thermal decomposition hydrocarbon emissions carbon nanotube manufacturing") | 70, 20, 33, 16 | sub-helper |
| Crossref | 18 title queries (CVD/CNT) | 4,184 to 1,662,741 (relevance-ranked) | top hit each |
| HAL | "propane pyrolysis pyrocarbon kinetic"; "Trinsoutrot ethylene graphene"; "Vignoles pyrocarbon propane gas-phase"; "Ziegler-Devin pyrocarbon"; "carbon nanotube CVD gas phase kinetic mechanism ethylene" | 11, 3, 3, 11, 0 | pyrocarbon mechanisms (propane only) |
| WebSearch | 4 queries (Teblum; CNT preheater with CHEMKIN or Cantera; Chen 2026; Meshot) | 10 each | Teblum 2016 snippet |

## C. CNT studies with thermal treatment, in-situ gas analysis, water and H2 (helper pass)

A helper agent ran this pass on 2026-12-11 (about 22 minutes, 14 full texts read). Author PDFs on the
Hart lab publications site (mechanosynthesis.mit.edu) turned Meshot 2009, Plata 2009 and 2010 and the
Nessim papers into full text; they are publisher-copyright and stayed in `/tmp`. RSC, ScienceDirect, ACS,
ASME and the PMC web pages returned 403 or a captcha.

**Forward citations (OpenAlex `cites:`):** Meshot 2009 (W2017777143) 198 citing works; Plata 2010
(W2327695904) 100; 258 unique. Screened by title and abstract keywords; 22 kept: Giannetto 2023, Shin
2025, Chen 2026a/b, Meysami 2014, Teblum 2014 and 2016, Lee 2019 (JPCC and JMSE), Lee 2020 JMSE, Shibuya
2020, Yang 2018, Everhart 2020, Li 2016, Yasuda 2011, In 2011, Nessim 2009 and 2011, Sugime and Noda 2012,
Xue 2014 (Duke thesis), and the 2025 I&EC Res. rapid-thermal-processing papers (thermal modeling only).
The rest were applications, reviews or unrelated syntheses.

**OpenAlex title or DOI lookups** (hit count; top hit kept in every case): DOI lookups for Meshot 2009,
Plata 2009, Plata 2010 (1 each); nessim2008 4,127; nessim_water 31; nessim_lowT 807; nessim2011 30,356;
vanlaake 2,890; hart2006 463; zhong 573; eres 3,053; xiang 355; li2016 186; oliver_stat 494; robofurnace
10; yasuda 93; "Giannetto carbon nanotube forest gas-phase ACS Nanoscience Au" 1; HasegawaNoda11 329;
"4.5 mm forests" 26; SugimeNoda10 123; "growth window" 265; In APL 171; Amama 505; "Futaba rules" 5,187;
Norinaga08 22; Norinaga07 12,346; "Bedewy coupling" 2,219; six further DOI lookups (1 each).

| Engine | Query | Hits | Kept |
|---|---|---|---|
| OpenAlex | `ethylene pyrolysis hydrogen dilution acetylene formation` | 1,708 | Rokstad et al. 2014 (abstract) |
| OpenAlex | `acetylene pyrolysis hydrogen dilution tubular reactor` | 473 | none |
| OpenAlex | `soot formation pyrolysis water vapor addition acetylene ethylene` | 914 | none |
| OpenAlex | `steam cracking carbon monoxide formation coke gasification metal surface sulfur` | 2,062 | Symoens 2018 (blocked) |
| OpenAlex | `homogeneous reverse water-gas shift reaction kinetics high temperature` | 41,468 | Bustamante et al. 2004 (abstract) |
| OpenAlex | `carbon nanotube ethylene gas-phase reaction kinetic simulation hydrogen` | 8,921 | Bogdanova et al. 2023 (full text, PMC) |
| OpenAlex | `hydrogen inhibition carbon deposition light hydrocarbons ethylene` | 5,831 | Becker and Hüttinger 2000 (title only) |
| OpenAlex | `in situ mass spectrometry carbon nanotube growth ethylene chemical vapor deposition` | 2,991 | none |
| OpenAlex | `in situ FTIR gas phase carbon nanotube chemical vapor deposition` | 8,997 | none |
| OpenAlex | `laser absorption spectroscopy acetylene carbon nanotube growth gas phase` | 2,658 | none |
| OpenAlex | `carbon nanotube forest gas decomposition preheating multizone rapid thermal Bedewy` | 3 | Tomaraei et al. 2024 |
| OpenAlex | `single-walled carbon nanotube forest ethylene decomposition gas analysis acetylene butadiene` | 43 | none |
| OpenAlex | `Meshot carbon nanotube forest growth kinetics dissertation Michigan` | 6 | none |
| OpenAlex | `preheating hydrocarbon carbon nanotube growth mass spectrometry residual gas analyzer` | 120 | none |
| OpenAlex | `ethylene thermal decomposition vertically aligned carbon nanotube growth rate acetylene kinetic mechanism residence time` | 115 | Chen, Sugime, Noda 2026a |
| OpenAlex | `water vapor ethylene gas phase reaction carbon nanotube growth thermodynamic` | 6,850 | none |
| OpenAlex | `ethylene thermal decomposition two-zone reactor carbon nanotube micro-GC Bayesian optimization` | 28 | Shin et al. 2025 |
| OpenAlex | `thermal reaction of ethylene kinetics mechanism hydrogen Kunugi` | 138 | none |
| OpenAlex | `steam dilution ethane steam cracking kinetic model water inert radical` | 363 | none |
| OpenAlex | `gas-phase reactions vertically aligned carbon nanotube temperature gradient chemical vapor deposition Frouzakis` | 12 | none |
| OpenAlex | `Hasegawa Noda C2H2 formed from C2H4 gas phase single-walled carbon nanotube forest growth` | 12 | none |
| OpenAlex | `effect of steam dilution on ethylene pyrolysis product distribution radical mechanism` | 1,095 | none |
| OpenAlex | `acetylene ethylene pyrolysis water vapor addition soot PAH formation flow reactor` | 287 | none |
| OpenAlex | Becker and Hüttinger 1998 title search | 19 | title only |
| Semantic Scholar | batch request for 22 DOIs | 22 records | Shibuya 2020 abstract; Zhong 2009 author-page link (404) |
| Europe PMC | search | 503 five times | nothing; full-text XML endpoint gave Giannetto 2023 |
| NCBI E-utilities | three DOI searches; full-text fetches | 0; 2 | Bogdanova 2023 and Kimura 2013 full text |
| WebSearch | `steam cracking steam acts as inert diluent gas-phase reactions water does not react hydrocarbons kinetic model` | 10 | none |
| WebSearch | `ethylene pyrolysis water vapor addition soot PAH flow reactor Alzueta Millera Bilbao` | 10 | none |
| WebSearch | `ethylene pyrolysis effect of hydrogen addition acetylene methane ethane formation flow reactor kinetics` | 10 | pointer to Rokstad 2014 |
| WebSearch | `Nessim "in situ generation of water vapor through preheating of added oxygen" carbon nanotubes abstract` | 10 | NSF PAR copies of Everhart 2020, Lee 2019 (conference) and Tomaraei 2022 (conference) |
| WebSearch | `"Multiple alkynes react with ethylene to enhance carbon nanotube synthesis" pdf whoas OR dspace OR manuscript` | 10 | Hart lab publications page with author PDFs |
| WebSearch | `Meshot Plata Hart 2009 "decoupled thermal treatment" preheater ethylene gas chromatography growth rate catalyst lifetime Tp Ts` | 10 | none |
| WebSearch | `steam cracking "steam" "does not participate" OR "chemically inert" gas-phase radical reactions coke gasification CO formation` | 10 | none |
| Page fetches | RSC, ScienceDirect, PMC web page, Bar-Ilan research pages, ACS, ASME | 403 or captcha | nothing |

**Lead session, same topic:**

| Engine | Query | Hits | Kept |
|---|---|---|---|
| OpenAlex | `search=Kinetics of thermal reactions of ethylene Kunugi` | 172 | none (Kunugi 1969 not in the top 5) |
| Crossref | `query.bibliographic=Kunugi Sakai Soma Sasaki 1969 Industrial Engineering Chemistry Fundamentals ethylene` | 408,200 (relevance-ranked) | Kunugi et al. 1969, doi:10.1021/i160031a002 |
| OpenAlex | `works/doi:10.1021/i160031a002` | 1 | closed, no repository copy |
| OpenAlex | `search=Kinetic data from nonisothermal experiments thermal decomposition of ethane ethylene acetylene` | 40 | Towell and Martin 1961, doi:10.1002/aic.690070432, green OA copy on Deep Blue (hdl 2027.42/37321) |
| Deep Blue (via hdl.handle.net) | `https://hdl.handle.net/2027.42/37321` | 403 (Cloudflare) | nothing; needs the Pi route |
| Crossref | `works/{10.1021/ie061207p, 10.1021/es901626p, 10.1021/nn101842g, 10.1021/nn900446a, 10.1016/j.jaap.2009.05.001, 10.1002/kin.20302}` | 6 records | bibliographic details for references.bib |
