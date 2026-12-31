# Sources and search log: droplet and wicking physics (issue 122)

All searches on 2026-12-31 (22:46 to 23:15 UTC), by an agent working for the issue 122 lead. No sign-ins, no
captchas solved, no bulk crawling. Downloads were kept in `/tmp` on the runner and are not committed; this file and
[`droplet-physics.md`](droplet-physics.md) hold only citations, one-sentence quotes and summaries. Edison was not used
for this part (another agent ran the study's Edison tasks).

## Engines and access routes

- **OpenAlex** (`api.openalex.org/works?search=` and `/works/https://doi.org/<doi>`): main search, abstracts
  (reconstructed from the inverted index) and open-access locations.
- **Crossref** (`api.crossref.org/works`, and DOI content negotiation for BibTeX): metadata, DOI checks, BibTeX.
- **PubMed E-utilities** (esearch by DOI, efetch abstract): abstracts that OpenAlex lacked.
- **Semantic Scholar** snippet search: one attempt, HTTP 429 (rate limited), not used further.
- **Web search** (the agent's search tool): five queries, listed below.
- **Full text**: PubMed Central pages, a Loughborough repository copy (figshare), MIT DSpace REST, an author-hosted
  copy, MDPI, a lab page at the University of Tokyo, White Rose Research Online, BYU physics thesis pages, PubChem
  PUG-View JSON, the Gelest technical site.
- **Blocked**: Elsevier ScienceDirect, Wiley Online Library and BYU ScholarsArchive returned bot-check pages ("Just a
  moment...") or HTTP 403 both from the runner and through the lab's CubXL Pi tunnel (an existing tunnel started by
  another agent in the same run; used only with `curl --socks5-hostname` and a fresh browser context; the rig was not
  started or stopped by this agent). CORE's PDF of Guiochon 1980 and the Studia UBB Chemia PDF also failed (challenge
  page, 404). Stopped at each challenge as the blocked-site-search rules require.

## Query log

Hit counts are those reported by the engine for the query; "top hit" is the record used.

| # | Engine | Query | Hits | Top hit used |
|---|---|---|---|---|
| 1 | OpenAlex DOI lookup | 10.1006/jcis.1993.1235, 10.1016/0021-9797(88)90304-X, 10.1006/jcis.2002.8527, 10.1006/jcis.2002.8450, 10.1021/la0117810, 10.1016/j.ces.2004.02.004, 10.1006/jcis.1994.1291 | n/a | Denesuk, Hapgood, Starov, Clarke found; the Marmur 1988 DOI returned 404; the Alleborn and Danino DOIs I guessed were wrong (other papers) |
| 2 | OpenAlex | Spreading and sorption of a droplet on a porous substrate | 3,891 | Alleborn and Raszillier 2004 (10.1016/j.ces.2004.02.006) |
| 3 | OpenAlex | Radial capillary penetration into paper limited and unlimited liquid reservoirs | 198 | Danino and Marmur 1994 (10.1006/jcis.1994.1290) |
| 4 | OpenAlex | Penetration of a small drop into a capillary Marmur | 566 | not found (Yue and Renardy 2013 and a Toronto thesis instead) |
| 5 | OpenAlex | spreading of viscous liquid drops over porous substrates Starov | 223 | Chebbi 2021; Johnson, Trybala, Starov 2019; Chao et al. 2015 |
| 6 | OpenAlex | liquids on porous layers wetting imbibition and transport processes | 6,979 | Gambaryan-Roisman 2014 |
| 7 | OpenAlex | Capillarity-driven assembly of two-dimensional cellular carbon nanotube foams | 201 | Chakrapani et al. 2004 |
| 8 | OpenAlex | Shape-engineerable and highly densely packed single-walled carbon nanotubes super-capacitor electrodes | 802 | Futaba et al. 2006 |
| 9 | OpenAlex | Diverse 3D microarchitectures made by capillary forming of carbon nanotubes | 429 | De Volder et al. 2010 |
| 10 | OpenAlex | Mechanics of capillary forming of aligned carbon nanotube assemblies | 3,582 | Tawfick et al. 2013 |
| 11 | OpenAlex | Fabrication of composite microstructures by capillarity-driven wetting of aligned carbon nanotubes with polymers | 297 | Garcia et al. 2007 |
| 12 | OpenAlex | Integrated three-dimensional microelectromechanical devices from processable carbon nanotube wafers | 2,328 | Hayamizu et al. 2008 |
| 13 | OpenAlex | Elastocapillary coalescence in wet hair | 187 | Bico et al. 2004 |
| 14 | OpenAlex | Engineering hierarchical nanostructures by elastocapillary self-assembly | 129 | De Volder and Hart 2013 |
| 15 | OpenAlex | Superhydrophobic carbon nanotube forests | 2,048 | Lau et al. 2003 |
| 16 | OpenAlex | Carbon nanotubes as a framework for high-aspect-ratio MEMS fabrication | 5,189 | Hutchison et al. 2010 |
| 17 | OpenAlex | Carbon-nanotube-templated microfabrication of porous silicon-carbon materials with application to chemical separations | 1,384 | Song et al. 2011 |
| 18 | Web search | Hapgood drop penetration time "1.35" V0^2/3 effective porosity R_eff Denesuk constant drawing area | 10 links | equation not found; Hapgood abstract, Deakin record (embargoed) |
| 19 | Web search | carbon nanotube forest wetting liquid densification only upon drying "not" during immersion capillary meniscus evaporation vertically aligned | 10 links | Sojoudi et al. 2017 (MIT DSpace), Yoshimoto et al. 2019 (Tokyo lab page) |
| 20 | OpenAlex DOI lookup | 10.1021/acsami.7b13713 | n/a | Sojoudi et al. 2017; OA copy at DSpace@MIT |
| 21 | OpenAlex | In situ observation of dewetting-induced deformation of vertically aligned single-walled carbon nanotubes | 200 | Yoshimoto et al. 2019 (10.1016/j.diamond.2019.04.011) |
| 22 | OpenAlex | Absorption and spreading of a liquid droplet over a thick porous substrate Chebbi | 32 | Chebbi 2021 (PMC copy) |
| 23 | OpenAlex | Wicking within forests of micropillars | 183 | Ishino et al. 2007 (HAL record had no file) |
| 24 | OpenAlex | Prediction and optimization of liquid propagation in micropillar arrays | 811 | Xiao, Enright and Wang 2010 |
| 25 | OpenAlex | simple analytic model for predicting the wicking velocity in micropillar arrays | 164 | Krishnan, Bal and Putnam 2019 |
| 26 | OpenAlex | Liquid spreading on superhydrophilic micropillar arrays | 595 | Kim et al. 2011 |
| 27 | OpenAlex | Reversible tuning of the wettability of carbon nanotube arrays ultraviolet ozone vacuum pyrolysis | 148 | Aria and Gharib 2011 (CaltechAUTHORS holds only the supporting information) |
| 28 | OpenAlex | Capillary rise of water in hydrophilic nanopores | 3,159 | Gruener et al. 2009 (PRE), not read |
| 29 | OpenAlex | Engineered anisotropic microstructures for ultrathin-layer chromatography | 484 | Jim et al. 2010 |
| 30 | OpenAlex | Stable microfabricated thin layer chromatography plates without volume distortion on patterned carbon and Al2O3-primed carbon nanotube forests | 7 | Jensen et al. 2012 |
| 31 | OpenAlex | Effects of catalyst thickness on the fabrication and performance of carbon nanotube-templated thin layer chromatography plates | 1,609 | Kanyal et al. 2013 |
| 32 | OpenAlex | Study of the performance of thin-layer chromatography flow velocity of the mobile phase | 11,244 | Guiochon and Siouffi 1978 |
| 33 | OpenAlex | Superhydrophobic Carbon Nanotube Forests Lau Bico | 258 | top hit Joseph et al. 2006 (slip on CNT forests, not used) |
| 34 | OpenAlex | Super-amphiphobic aligned carbon nanotube films | 170 | Li et al. 2001 |
| 35 | OpenAlex | carbon-infiltrated carbon nanotube superhydrophobic surfaces Iverson Crockett Maynes | 2 | Humayun et al. 2025 (condensation; not used) |
| 36 | OpenAlex | Combined micro/nanoscale surface roughness for enhanced hydrophobic stability in carbon nanotube arrays | 6,115 | Wang et al. 2007 |
| 37 | OpenAlex DOI lookup | 10.1063/1.5034471 | n/a | Stevens et al. 2018 (BYU); OA copy on ScholarsArchive blocked |
| 38 | Web search | BYU carbon nanotube templated microfabrication forest "collapse" liquid infiltration capillary Davis Vanfleet Jensen unfilled forest fragile | 10 links | three BYU physics senior theses (95, 317, 464) read; no wetting-collapse statement |
| 39 | Web search | thin-layer chromatography solvent front "velocity constant" "zf^2" "kappa = 2 K0 dp" surface tension viscosity cos theta Guiochon | 10 links | Guiochon 1980 PDF on CORE (blocked), Studia UBB (404) |
| 40 | Web search | vertically aligned carbon nanotube array capillary wicking rate measured permeability porosity liquid imbibition Washburn forest height | 10 links | Zhao, Jacob, Stone and Hart 2016 (author-hosted copy); Boncel et al. 2011; Beard et al. 2015 and a Caltech thesis (not read) |
| 41 | OpenAlex | Boncel capillary rise aligned multi-walled carbon nanotube film Lucas-Washburn Beilstein | 2 | Boncel et al. 2011 (PMC) |
| 42 | OpenAlex | Flow conveying and diagnosis with carbon nanotube arrays Zhou Noca Gharib | 8 | Zhou et al. 2006 |
| 43 | OpenAlex | Radial Capillary Penetration into Paper: Limited and Unlimited Liquid Reservoirs | 198 | Danino and Marmur 1994 (no abstract in OpenAlex or Crossref) |
| 44 | OpenAlex | Spreading of Liquid Drops over Dry Porous Layers: Complete Wetting Case | 7,931 | Starov et al. 2002 |
| 45 | Web search | Gelest silicone fluids DMS-T05 DMS-T11 DMS-T12 DMS-T15 viscosity cSt specific gravity surface tension dynes/cm table | 10 links | Gelest "conventional silicone fluids" page, then fetched directly |
| 46 | Web search | "velocity constant" thin layer chromatography "mm2/s" OR "cm2/s" "particle size" capillary flow "zf2 = kt" HPTLC review open access | 10 links | a 2003 HPTLC symposium slide deck (equations are images, no usable text) |
| 47 | OpenAlex | Microfabrication separations and detection by mass spectrometry on ultrathin-layer chromatography plates prepared via low-pressure chemical vapor deposition of silicon nitride onto carbon nanotube templates | 25 | Kanyal et al. 2015 |
| 48 | OpenAlex | Ultrathin layer chromatography on nanostructured thin films Bezuidenhout Brett | 20 | not found (Frolova et al. 2009 instead; not used) |
| 49 | OpenAlex | Design and test of carbon nanotube biwick structure for high-heat-flux phase change heat transfer | 21 | Cai and Chen 2010 |
| 50 | OpenAlex | Spontaneous imbibition dynamics of an n-alkane in nanopores evidence of meniscus freezing and monolayer sticking | 19 | Gruener and Huber 2009 (PRL) |
| 51 | OpenAlex | Bending of nanoscale filament assemblies by elastocapillary densification | 18 | Zhao et al. 2010 |
| 52 | Web search | "drop penetration time" "1.35" "ε_eff" OR "epsilon_eff" OR "εeff" "R_eff" OR "Reff" Hapgood equation granulation | 10 links | Pitt et al. 2018 accepted manuscript (White Rose) read; equation still not found |
| 53 | Crossref bibliographic search | Sangani and Acrivos 1982; Drummond and Tahir 1984; Bico, Thiele and Quere 2002; Py et al. 2007; Washburn 1921; Cassie and Baxter 1944; Wenzel 1936; Pitt et al. 2018 | 1 each | DOIs confirmed |
| 54 | PubChem PUG-View | headings Vapor Pressure, Viscosity, Surface Tension, Density, Flash Point for CIDs 11006, 8182, 12389, 8089, 3776, 962, 753, 702 | n/a | values in the liquid table; squalane (8089) had none of these headings |
| 55 | OpenAlex locations | DOIs of Song 2011, Jensen 2012, Kanyal 2013, Kanyal 2015, Hutchison 2010 | n/a | no open copies; the figshare record of Jensen 2012 (26794441) has no file |
| 56 | OSTI.GOV API | "thin layer chromatography plates without volume distortion" | 1 | OSTI record 1050794 (Jensen 2012), citation only, no full text |
| 57 | OpenAlex | hexadecane contact angle graphite HOPG wetting alkanes | 20 | nothing usable (no measured alkane angle on graphite or CNTs) |

## How each cited source was read

| Key | Source | Route | What was read | Tag |
|---|---|---|---|---|
| zhao2016 | Zhao, Jacob, Stone, Hart 2016, Langmuir | author-hosted copy (USC lab site) of the published PDF | whole paper: methods, Eqs. 1 to 7, results, conclusions, references | verified-full-text |
| boncel2011 | Boncel, Walczak, Koziol 2011, Beilstein J. Nanotechnol. | PubMed Central | whole paper incl. Table 1, Fig. 3 discussion, experimental | verified-full-text |
| chakrapani2004 | Chakrapani et al. 2004, PNAS | PubMed Central | whole paper | verified-full-text |
| sojoudi2017 | Sojoudi et al. 2017, ACS Appl. Mater. Interfaces | DSpace@MIT accepted version | abstract, introduction, results on infiltration, evaporation and coating | verified-full-text |
| yoshimoto2019 | Yoshimoto et al. 2019, Diamond Relat. Mater. | author manuscript on the Maruyama lab page | abstract, results on wetting versus dewetting | verified-full-text |
| chao2015 | Chao et al. 2015, J. Colloid Interface Sci. | Loughborough repository (figshare, CC BY 4.0) | model section, Eqs. 2 to 7 and 22 to 25, parameter section | verified-full-text |
| johnson2019 | Johnson, Trybala, Starov 2019, Colloids Interfaces | MDPI open access | Sections 1 and 2.1 | verified-full-text |
| pitt2018 | Pitt et al. 2018, Powder Technol. | White Rose accepted manuscript | introduction, model comparison with Hapgood, discussion | verified-full-text |
| chebbi2021 | Chebbi 2021, ACS Omega | PubMed Central | only the passages naming Denesuk's CDA and DDA cases | verified-full-text (partial) |
| krishnan2019 | Krishnan, Bal, Putnam 2019, Sci. Rep. | PubMed Central | abstract and model statement | verified-full-text (partial) |
| BYU theses | physics.byu.edu senior theses 95 (Hutchison), 317 (Hansen), 464 (Brown) | direct PDF | searched for collapse, capillary, wetting, liquid, densify | verified-full-text (search only) |
| hapgood2002, starov2002, futaba2006, bico2004, hayamizu2008, aria2011, jensen2012, kanyal2015 | | PubMed abstracts | abstract | abstract-only |
| clarke2002, ishino2007, xiao2010, kim2011, tawfick2013, devolder2010, garcia2007, zhao2010, lau2003, li2001, wang2007, stevens2018, song2011, kanyal2013, hutchison2010, jim2010, guiochon1978, zhou2006, cai2010, gruener2009prl | | OpenAlex abstracts | abstract | abstract-only |
| denesuk1993, danino1994, alleborn2004, gambaryanroisman2014, devolder2013 | | Crossref and OpenAlex metadata (no abstract available; publisher pages blocked) | title and bibliographic data only | abstract-only (metadata) |
| washburn1921, sangani1982, drummond1984, bico2002, py2007, cassie1944, wenzel1936 | | DOI confirmed on Crossref; content from Zhao et al. 2016 (Sangani-Acrivos) or recalled | not read this session | unverified, except Sangani-Acrivos as quoted in zhao2016 |
| Gelest | technical.gelest.com, "Conventional silicone fluids" | direct HTML | property table DMS-T00 to T22 and the descriptive paragraph | web-page |
| PubChem | pubchem.ncbi.nlm.nih.gov PUG-View, CIDs 11006, 8182, 12389, 3776, 962, 753, 702 | JSON | listed property values with their PubChem-cited sources | web-page |

## Not reached, worth a later pass

Full texts of Denesuk et al. 1993, Hapgood et al. 2002, Starov et al. 2002, Clarke et al. 2002, Ishino et al. 2007,
Xiao et al. 2010, Tawfick et al. 2013, Lau et al. 2003, Garcia et al. 2007 and the BYU papers (Hutchison 2010, Song 2011,
Jensen 2012, Kanyal 2013 and 2015, Stevens 2018), which may open from a BYU campus connection or a library request;
Beard et al. 2015 (RSC Adv., resin infiltration of forests, author version linked from search 40); Zhou's 2005 Caltech
thesis on CNT nanowicks; Gruener et al. 2009 (PRE); Google Scholar was not tried (no browser session of this agent's
own on the shared tunnel).
