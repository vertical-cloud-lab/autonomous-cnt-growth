# Run 7 literature helper: search log

Every query or fetch made for the carbon infiltration (CVI) literature pass, 2026-12-11, by the literature
helper agent of simulation run 7. Times are UTC. "Hits" is what the engine reported (a total count for search
engines, 1 for a DOI lookup or a fetch); "kept" is how many results were used in `references.bib` or
`data-extract.csv`. Edison was not available this run (key refused), Google Scholar and the lab Pi browser were
not used (another helper reads paywalled pages through the Pi), and no paywalled publisher page was opened.

Access routes that worked: OpenAlex, Crossref and Semantic Scholar APIs (metadata and abstracts); NCBI
E-utilities `efetch` for PubMed Central full text (XML); the Internet Archive Wayback Machine for open-access
PDFs whose live host blocks the runner (BYU ScholarsArchive PDFs sit behind a Cloudflare check that returns
403; HAL timed out); BYU Physics thesis PDFs (`physics.byu.edu/docs/thesis/<n>`); arXiv; OSTI; Empa DORA.
Blocked or down: Europe PMC (503 all session), CORE downloads (403) and search (429 after two calls), RSC,
IOP and ScienceDirect PDFs (403), MIT DSpace (405), NCSU and Deep Blue (bot checks), PMC article HTML (captcha).
Each blocked site was tried once and then left alone. Downloads stayed in `/tmp/lit-a/` and were read with
short scripts; nothing downloaded is committed.

| Time (UTC) | Engine | Exact query or fetch | Hits | Kept |
|---|---|---|---|---|
| 05:28 | direct fetch | scholarsarchive.byu.edu/cgi/viewcontent.cgi?article=8733&context=etd (Sypherd PDF) and etd/7733 landing page | 2 | 1 (landing 200; PDF 403 Cloudflare, so Wayback copy used) |
| 05:29 | Wayback Machine | availability + raw copy of ScholarsArchive PDFs article=8733 (Sypherd) and 10225 (Snow) | 2 | 2 |
| 05:30 | OpenAlex | Taylor Wood carbon nanotube honors thesis Brigham Young University | 2 | 0 |
| 05:30 | OpenAlex | carbon infiltrated carbon nanotube | 18944 | 5 |
| 05:30 | OpenAlex | carbon infiltrated carbon nanotube [filter primary_location.source.id:S4306400439] | 0 | 0 |
| 05:31 | OpenAlex | carbon nanotube infiltration [filter primary_location.source.id:S4377196308] | 23 | 3 |
| 05:31 | OpenAlex | carbon nanotube forest [filter primary_location.source.id:S4377196308,publication_year:2009-2013] | 14 | 2 |
| 05:31 | OpenAlex | carbon nanotube [filter primary_location.source.id:S4377196308,publication_year:2011] | 6 | 1 |
| 05:31 | OpenAlex | Hanna carbon infiltrated carbon nanotube compliant mechanisms [filter primary_location.source.id:S4377196308] | 5 | 0 |
| 05:31 | web | physics.byu.edu/docs/thesis/{282,317,464} direct fetch | 3 | 2 |
| 05:31 | WebSearch | Taylor Wood honors thesis Brigham Young University carbon nanotube infiltration 2011 scholarsarchive | 10 | 2 |
| 05:32 | Wayback Machine | https://scholarsarchive.byu.edu/cgi/viewcontent.cgi?article=4223&context=etd | 1 | 1 |
| 05:32 | Wayback Machine | https://scholarsarchive.byu.edu/context/etd/article/4085/viewcontent/ETD_CISOPTR_3134.pdf | 0 | 0 |
| 05:32 | OpenAlex | non-destructive testing bending modulus carbon infiltrated carbon nanotubes [filter primary_location.source.id:S4377196308] | 3 | 0 |
| 05:32 | OpenAlex | Raman carbon infiltrated carbon nanotube density [filter primary_location.source.id:S4377196308] | 1 | 0 |
| 05:32 | Wayback Machine | https://scholarsarchive.byu.edu/cgi/viewcontent.cgi?article=9826&context=etd | 0 | 0 |
| 05:32 | Wayback Machine | https://scholarsarchive.byu.edu/cgi/viewcontent.cgi?article=4085&context=etd | 0 | 0 |
| 05:32 | CORE API v3 | "carbon infiltrated carbon nanotubes" AND Fagergren | ? | 0 |
| 05:33 | CORE API v3 | "carbon infiltrated carbon nanotubes" | 16 | 3 |
| 05:33 | CORE API v3 | title:"Using Non-Destructive Testing to Predict Bending Modulus" | error 429 | 0 (429) |
| 05:33 | CORE API v3 | title:"Vertically Aligned Carbon Nanotube Templated Silicon Nanomaterials" | 1588531 | 1 |
| 05:33 | CORE API v3 | title:"carbon infiltrated" AND "carbon nanotube" | error 429 | 0 (429) |
| 05:33 | CORE download | core.ac.uk/download/666694959.pdf (Song 2011 dissertation) | 1 | 1 (403 from the runner) |
| 05:33 | EuropePMC | (DOI:"10.3389/fnins.2026.1864874" OR DOI:"10.1038/s41598-023-46748-y" OR DOI:"10.3390/nano15070510" OR DOI:"10.1039/d1ra07243a" OR DOI:"10.1039/c8na00101d") | error | 0 (Europe PMC 503 (service down)) |
| 05:33 | EuropePMC | DOI:10.3389/fnins.2026.1864874 | error | 0 |
| 05:33 | EuropePMC | DOI:10.1038/s41598-023-46748-y | error | 0 |
| 05:33 | EuropePMC | DOI:10.3390/nano15070510 | error | 0 |
| 05:33 | EuropePMC | DOI:10.1039/d1ra07243a | error | 0 |
| 05:33 | EuropePMC | DOI:10.1039/c8na00101d | error | 0 |
| 05:33 | NCBI idconv | DOIs of Roberts2026, Bowden2023, Hancock2025, Morco2022, Noyce2019, Stevens2018 | 6 | 4 (old NCBI endpoint, no JSON) |
| 05:33 | PMC idconv API | DOIs: Roberts2026, Bowden2023, Hancock2025, Morco2022, Noyce2019, Stevens2018 | 6 | 5 |
| 05:33 | NCBI efetch (PMC full text) | PMC13422402 | 1 | 1 |
| 05:33 | NCBI efetch (PMC full text) | PMC10632507 | 1 | 1 |
| 05:33 | NCBI efetch (PMC full text) | PMC11990413 | 1 | 1 |
| 05:33 | NCBI efetch (PMC full text) | PMC8979125 | 1 | 1 |
| 05:33 | NCBI efetch (PMC full text) | PMC9418787 | 1 | 1 |
| 05:34 | PMC article page | pmc.ncbi.nlm.nih.gov/articles/PMC9418787 (to view Noyce Fig. 3c) | 1 | 0 (bot check; stopped) |
| 05:34 | PMC OA service | oa.fcgi?id=PMC9418787 | 0 | 0 (404) |
| 05:35 | OpenAlex | Hanna carbon infiltrated carbon nanotube [filter primary_location.source.id:S4377196308] | 5 | 0 |
| 05:35 | Wayback Machine | https://scholarsarchive.byu.edu/cgi/viewcontent.cgi?article=8769&context=etd | 0 | 0 |
| 05:35 | Wayback Machine | https://scholarsarchive.byu.edu/cgi/viewcontent.cgi?article=3135&context=facpub | 0 | 0 |
| 05:35 | Wayback Machine | https://scholarsarchive.byu.edu/cgi/viewcontent.cgi?article=4784&context=etd | 1 | 1 |
| 05:35 | publisher OA PDF | pubs.rsc.org articlepdf c8na00101d (Noyce 2019) | 1 | 0 (403; PMC XML used instead) |
| 05:38 | OpenAlex | chemical vapor infiltration pyrolytic carbon aligned carbon nanotube array | 220 | 2 |
| 05:38 | OpenAlex | carbon nanotube array carbon matrix composite chemical vapor infiltration | 2985 | 0 |
| 05:38 | OpenAlex | structural annealing carbon coated aligned multi-walled carbon nanotube sheets | 6370 | 1 |
| 05:38 | OpenAlex | radial growth multi-walled carbon nanotubes aligned sheets cyclic carbon deposition graphitization | 919 | 1 |
| 05:39 | OpenAlex (DOI lookup) | 10.1016/j.carbon.2014.07.049 | 1 | 1 |
| 05:39 | OpenAlex (DOI lookup) | 10.1016/j.carbon.2016.10.012 | 1 | 1 |
| 05:39 | OpenAlex (DOI lookup) | 10.2514/6.2013-1583 | 1 | 1 |
| 05:39 | direct fetch (publisher accepted manuscript) | sciencedirect.com/science/article/am/pii/S0008622316308715 | 1 | 0 (403) |
| 05:39 | OpenAlex | Faraji carbon nanotube sheets carbon deposition dissertation North Carolina State University | 2 | 0 (repository bot check, not retried) |
| 05:39 | OpenAlex | Stano aligned carbon nanotube arrays atomic layer deposition conformal coating millimeter | 22 | 0 |
| 05:39 | Crossref | Stano Bradford atomic layer deposition conformal millimeter tall vertically aligned carbon nanotube arrays ACS Applied Materials Interfaces 2014 | 223723 | 1 |
| 05:39 | Crossref | Faraji Bradford carbon coated aligned carbon nanotube sheets chemical vapor deposition | 1199401 | 3 |
| 05:39 | Semantic Scholar (DOI lookup) | DOI:10.1016/j.carbon.2014.07.049; DOI:10.1016/j.carbon.2016.10.012 | 2 | 0 (abstracts elided by publisher) |
| 05:40 | Crossref | Becker Huttinger chemistry and kinetics of chemical vapor deposition of pyrocarbon ethylene acetylene butadiene low temperature regime | 662099 | 4 |
| 05:40 | Crossref | Benzinger Becker Huttinger chemistry and kinetics of chemical vapor deposition of pyrocarbon fundamentals of kinetics and chemical reaction engineering | 3169959 | 1 |
| 05:40 | Crossref | Norinaga Huttinger kinetics of surface reactions in carbon deposition from light hydrocarbons | 444566 | 2 |
| 05:40 | Crossref | Huttinger CVD in hot wall reactors interaction between homogeneous gas-phase and heterogeneous surface reactions | 348785 | 1 |
| 05:40 | OpenAlex (DOI lookup) | 10.1016/s0008-6223(97)00175-9 | 1 | 1 |
| 05:40 | OpenAlex (DOI lookup) | 10.1016/0008-6223(96)00010-3 | 1 | 1 |
| 05:40 | OpenAlex (DOI lookup) | 10.1016/s0008-6223(97)00178-4 | 1 | 1 |
| 05:40 | OpenAlex (DOI lookup) | 10.1016/s0008-6223(03)00097-6 | 1 | 1 |
| 05:40 | OpenAlex (DOI lookup) | 10.1002/(sici)1521-3862(199807)04:04<151::aid-cvde151>3.0.co;2-2 | 1 | 1 |
| 05:40 | OpenAlex (DOI lookup) | 10.1016/j.carbon.2005.12.050 | 1 | 1 |
| 05:40 | OpenAlex (DOI lookup) | 10.1021/ie061207p | 1 | 1 |
| 05:40 | OpenAlex | pyrolytic carbon deposition ethylene kinetics activation energy [filter is_oa:true] | 2645 | 0 |
| 05:40 | OpenAlex | pyrocarbon chemical vapor infiltration ethylene model surface reaction [filter is_oa:true] | 56 | 2 |
| 05:40 | OpenAlex | carbon deposition rate ethylene 900 C surface area volume ratio hydrogen inhibition [filter is_oa:true] | 3654 | 0 |
| 05:44 | HAL / IOP OA PDF fetch | Li2008 (hal-00498992), H2 inhibition 2015 (hal-01266246), Lai 2012 JES (IOP OA) | 3 | 0 (HAL timed out from the runner; IOP 403) |
| 05:47 | Wayback Machine | https://hal.science/hal-00498992v1/file/PEER_stage2_10.1016%252Fj.compscitech.2007.07.007.pdf | 1 | 1 |
| 05:47 | Wayback Machine | https://hal.archives-ouvertes.fr/hal-00498992/document | 1 | 1 (duplicate copy, discarded) |
| 05:47 | Wayback Machine | https://hal.univ-lorraine.fr/hal-01266246v1/file/JAAP%20mai%202015%20HAL.pdf | 1 | 1 |
| 05:48 | Crossref | Middleman 1989 modeling of chemical vapor infiltration Journal of Materials Research | 17793301 | 2 |
| 05:48 | Crossref | Currier 1990 densification by chemical vapor infiltration Journal of the American Ceramic Society | 12711531 | 1 |
| 05:48 | Crossref | Tomadakis Sotirchos effective Knudsen diffusivities in structures of randomly overlapping fibers AIChE Journal 1991 | 22402 | 3 |
| 05:48 | Crossref | Tomadakis Sotirchos ordinary and transition regime diffusion in random fiber structures AIChE Journal 1993 | 71457 | 1 |
| 05:48 | Crossref | Ofori Sotirchos optimal pressures and temperatures for isobaric isothermal chemical vapor infiltration | 66899 | 1 |
| 05:48 | Crossref | Melkote Jensen gas diffusion in random-fiber substrates AIChE Journal | 2148179 | 2 |
| 05:48 | Crossref | Gupta Evans a mathematical model for chemical vapor infiltration with microwave heating and external cooling | 278423 | 1 |
| 05:48 | Crossref | Becker Hu Huttinger a hydrogen inhibition model of carbon deposition from light hydrocarbons Fuel 2000 | 918991 | 1 |
| 05:49 | OpenAlex (DOI lookup) | 10.1557/jmr.1989.1515 | 1 | 1 |
| 05:49 | OpenAlex (DOI lookup) | 10.1111/j.1151-2916.1990.tb07588.x | 1 | 1 |
| 05:49 | OpenAlex (DOI lookup) | 10.1002/aic.690370107 | 1 | 1 |
| 05:49 | OpenAlex (DOI lookup) | 10.1002/aic.690370807 | 1 | 1 |
| 05:49 | OpenAlex (DOI lookup) | 10.1002/aic.690390304 | 1 | 1 |
| 05:49 | OpenAlex (DOI lookup) | 10.1063/1.465464 | 1 | 1 |
| 05:49 | OpenAlex (DOI lookup) | 10.1002/aic.690421013 | 1 | 1 |
| 05:49 | OpenAlex (DOI lookup) | 10.1002/aic.690351205 | 1 | 1 |
| 05:49 | OpenAlex (DOI lookup) | 10.1002/aic.690380106 | 1 | 1 |
| 05:49 | OpenAlex (DOI lookup) | 10.1557/jmr.1991.0810 | 1 | 1 |
| 05:49 | OpenAlex | Stein Wardle coordination number model packing morphology aligned nanowire arrays | 17 | 2 |
| 05:49 | OpenAlex | Stein Wardle morphology aligned carbon nanotube inter-CNT spacing volume fraction | 33 | 1 |
| 05:49 | OpenAlex | Bedewy Hart mass density carbon nanotube forest X-ray attenuation | 16 | 0 |
| 05:49 | MIT DSpace + arXiv PDF fetch | Stein2014 Carbon (dspace 1721.1/110454), Stein2013 SDM (arXiv 1712.06195) | 2 | 1 (arXiv read; MIT DSpace 405) |
| 05:49 | Wayback Machine | https://dspace.mit.edu/bitstream/1721.1/110454/1/Carbon-2014-Stein.pdf | 0 | 0 (no snapshot) |
| 05:49 | Crossref | Stadermann mechanism and kinetics of growth termination controlled chemical vapor deposition multiwall carbon nanotube arrays Nano Letters 2009 | 88191 | 1 |
| 05:49 | Crossref | In Fornasiero Bakajin origins of the terminal height carbon nanotube forest amorphous carbon ACS Nano 2011 | 1219866 | 0 |
| 05:49 | Crossref | Xiang diffusion-limited growth carbon nanotube arrays Journal of Physical Chemistry C 2008 | 767357 | 1 |
| 05:50 | Crossref | Zhu Xu Wong effect of gas diffusion on carbon nanotube array growth 2007 | 835378 | 1 |
| 05:50 | Crossref | Louchev mechanisms of growth and termination of vertically aligned carbon nanotube arrays diffusion | 118146 | 0 |
| 05:50 | Crossref | Brieland-Shoultz scaling the stiffness strength toughness of ceramic-coated nanotube foams | 21373 | 1 |
| 05:50 | Crossref | Zhou Wang Faraji Bradford mechanical and electrical properties of aligned carbon nanotube carbon matrix composites | 2320388 | 1 |
| 05:50 | OpenAlex (DOI lookup) | 10.1021/nl803277g | 1 | 1 |
| 05:50 | OpenAlex (DOI lookup) | 10.1021/jp710730x | 1 | 1 |
| 05:50 | OpenAlex (DOI lookup) | 10.1021/am505107s | 1 | 1 |
| 05:50 | OpenAlex (DOI lookup) | 10.1002/adfm.201400851 | 1 | 1 |
| 05:50 | OpenAlex (DOI lookup) | 10.1016/j.carbon.2006.09.014 | 1 | 1 |
| 05:50 | OpenAlex (DOI lookup) | 10.1021/nn2031066 | 1 | 0 |
| 05:50 | Crossref | In Grigoropoulos Chernov Noy growth kinetics of vertically aligned carbon nanotube arrays in clean oxygen-free conditions | 235814 | 1 |
| 05:50 | Crossref | Park Schmidt Bedewy Hart measurement of carbon nanotube microstructure relative density by optical attenuation | 205590 | 1 |
| 05:50 | Crossref | Bedewy Meshot Reinker Hart population growth dynamics of carbon nanotubes | 4664983 | 1 |
| 05:50 | Crossref | Esconjauregui Fouquet Robertson growth of ultrahigh density vertically aligned carbon nanotube forests for interconnects | 116659 | 2 |
| 05:50 | OpenAlex (DOI lookup) | 10.1021/nn2028715 | 1 | 1 |
| 05:50 | OpenAlex (DOI lookup) | 10.1039/c3cp51415c | 1 | 0 |
| 05:50 | OpenAlex (DOI lookup) | 10.1021/nn203144f | 1 | 0 |
| 05:50 | OpenAlex (DOI lookup) | 10.1063/1.4799417 | 1 | 0 |
| 05:50 | OpenAlex (DOI lookup) | 10.1021/nn1025675 | 1 | 1 |
| 05:50 | OpenAlex | in situ thermogravimetric analysis carbon nanotube growth kinetics microbalance ethylene | 235 | 0 |
| 05:50 | OpenAlex | tapered element oscillating microbalance carbon deposition kinetics | 274 | 2 |
| 05:50 | OpenAlex | Svrcek carbon nanotube growth thermogravimetric in situ 2006 | 8 | 0 |
| 05:50 | OpenAlex | in situ mass gain chemical vapor infiltration pyrolytic carbon microbalance densification monitoring | 2 | 1 |
| 05:50 | OpenAlex (DOI lookup) | 10.1063/1.2192515 | 1 | 1 |
| 05:50 | OpenAlex (DOI lookup) | 10.1021/jp8111952 | 1 | 1 |
| 05:50 | OpenAlex (DOI lookup) | 10.1111/j.1151-2916.1995.tb08457.x | 1 | 1 |
| 05:50 | OpenAlex (DOI lookup) | 10.1016/j.carbon.2013.08.021 | 1 | 1 |
| 05:50 | OSTI full text | osti.gov/servlets/purl/6408754 (Starr 1989 Modeling of CVI) | 1 | 0 (fetched; not needed) |
| 05:50 | OSTI | chemical vapor infiltration model Thiele modulus Knudsen diffusion fiber preform | 55 | 0 |
| 05:51 | Empa DORA OA PDF | dora.lib4ri.ch empa:28175 (ALD on porous substrates, fibrous scaling laws) | 1 | 1 |
| 05:51 | OpenAlex (DOI lookup) | 10.1109/JMEMS.2009.2035639 | 1 | 1 |
| 05:51 | OpenAlex (DOI lookup) | 10.1002/adfm.201001851 | 1 | 0 |
| 05:51 | OpenAlex (DOI lookup) | 10.1115/IMECE2011-64168 | 1 | 1 |
| 05:51 | OpenAlex (DOI lookup) | 10.1109/JMEMS.2014.2312847 | 1 | 1 |
| 05:51 | OpenAlex (DOI lookup) | 10.1063/1.5034471 | 1 | 1 |
| 05:51 | OpenAlex (DOI lookup) | 10.1088/1361-6439/ab3fd2 | 1 | 1 |
| 05:51 | Wayback Machine | https://scholarsarchive.byu.edu/context/etd/article/9826/viewcontent/etd10474.pdf | 0 | 0 |
| 05:51 | Crossref | Hancock carbon-infiltrated carbon nanotube 2025 Jensen | 11774723 | 0 |
| 05:51 | Crossref | Bowden carbon infiltrated carbon nanotube Jensen Morco 2022 infiltration | 10336858 | 1 |
| 05:51 | OpenAlex | carbon infiltrated carbon nanotube [filter publication_year:2024-2026] | 6730 | 0 |
| 05:52 | PMC idconv API | DOIs: AEM 2025 Cu-CICNT, JMBBM 2026, JOR 2021 Morco, Chen 2018 | 4 | 1 |
| 05:52 | NCBI efetch (PMC full text) | PMC12366356 | 1 | 1 |
| 05:52 | OpenAlex | gas diffusion through vertically aligned carbon nanotube forest Knudsen growth termination height | 8 | 0 |
| 05:52 | OpenAlex | amorphous carbon deposition outer wall thickening vertically aligned carbon nanotube forest during growth | 62 | 0 |
| 05:52 | OpenAlex | pyrolytic carbon coating carbon nanotube sponge chemical vapor deposition compressive strength | 162 | 0 |
| 05:52 | OpenAlex | chemical vapor infiltration buckypaper pyrolytic carbon | 30 | 0 |
| 05:52 | NCBI efetch (PMC full text) | PMC4464184 (Sci Rep 2015 in-situ welding CNT sponge) | 1 | 1 |
| 05:52 | institutional repositories | NCSU handle 1840.16/10435 (ALD on CNT assemblies dissertation); Deep Blue 2027.42/108652 (Brieland-Shoultz 2014) | 2 | 0 (bot checks; stopped) |
| 05:53 | WebSearch | Tomadakis Sotirchos tortuosity model percolation threshold 0.33 0.11 0.037 alpha 0.707 0.521 0.785 0.661 parallel fibers | 10 | 0 |
| 05:53 | Crossref | Stein Wardle coordination number model to quantify packing morphology of aligned nanowire arrays Physical Chemistry Chemical Physics 2013 | 156335 | 1 |
| 05:53 | OpenAlex (DOI lookup) | 10.1039/c2cp43762g | 0 | 0 |
| 05:53 | OpenAlex (DOI lookup) | 10.1039/c5cp06381g | 1 | 1 |
| 05:53 | OpenAlex (DOI lookup) | 10.1016/j.carbon.2013.12.001 | 1 | 1 |
| 05:53 | OpenAlex (DOI lookup) | 10.1039/c3cp43762k | 1 | 1 |
| 05:53 | Wayback Machine | https://hal.science/hal-01629903v1/file/ChollonDelettrez2014.pdf | 1 | 1 |
| 05:53 | MIT DSpace | bitstreams for Stein & Wardle 2016 PCCP | 1 | 0 (405) |
| 05:55 | Wayback Machine | https://www.sciencedirect.com/science/article/am/pii/S0008622316308715 | 1 | 0 (snapshot found; see next row) |
| 05:56 | Wayback Machine | sciencedirect.com/science/article/am/pii/S0008622316308715 (Faraji 2017 accepted manuscript) | 1 | 0 (archived page is only a redirect to an expired signed link) |
| 05:57 | Wayback Machine | https://scholarsarchive.byu.edu/cgi/viewcontent.cgi?article=5000&context=etd | 1 | 0 (Skousen 2013 thesis; no infiltration content) |
| 05:57 | Wayback Machine | https://scholarsarchive.byu.edu/cgi/viewcontent.cgi?article=4861&context=etd | 0 | 0 |
| 05:57 | Wayback Machine | https://scholarsarchive.byu.edu/context/jur/article/6517/viewcontent/auto_convert.pdf | 0 | 0 |
| 05:57 | Crossref | carbon nanotube array chemical vapor infiltration pyrolytic carbon composite Gong Li Liang | 1638658 | 0 |
| 05:57 | OpenAlex | aligned carbon nanotube pyrocarbon composite chemical vapor infiltration densification | 31 | 1 |
| 05:57 | OpenAlex (DOI lookup) | 10.1016/j.carbon.2010.10.038 | 1 | 0 (no abstract; not used) |
| 05:57 | OpenAlex (DOI lookup) | 10.1166/jnn.2009.034 | 1 | 1 |
| 05:57 | OpenAlex (DOI lookup) | 10.1016/j.carbon.2011.02.016 | 1 | 0 |
| 05:57 | OpenAlex (DOI lookup) | 10.1016/s0008-6223(02)00275-0 | 1 | 0 |
| 05:57 | OpenAlex (DOI lookup) | 10.1038/s41524-024-01307-5 | 1 | 0 (ICVI surrogate model; not needed) |
| 06:00 | OpenAlex | Structural annealing of carbon coated aligned multi-walled carbon nanotube sheets | 6370 | 1 |
| 06:00 | OpenAlex | Faraji Bradford carbon nanotube sheets pyrolytic carbon chemical vapor deposition 2017 | 10 | 0 |
| 06:00 | OpenAlex (DOI lookup) | 10.1016/j.carbon.2014.07.049 | 1 | 1 |
| 06:00 | Crossref | Mechanical and electrical properties of aligned carbon nanotube carbon matrix composites Bradford | 1553828 | 1 |
| 06:02 | OpenAlex (DOI lookup) | 10.1557/jmr.1989.1515 | 1 | 0 (repeat lookup for the abstract) |
| 06:02 | OpenAlex (DOI lookup) | 10.1111/j.1151-2916.1990.tb07588.x | 1 | 0 (repeat lookup for the abstract) |
| 06:02 | OpenAlex (DOI lookup) | 10.1557/jmr.1991.0810 | 1 | 0 (repeat lookup for the abstract) |
| 06:02 | OpenAlex (DOI lookup) | 10.1063/1.465464 | 1 | 0 (repeat lookup for the abstract) |
| 06:02 | OpenAlex (DOI lookup) | 10.1111/j.1151-2916.1995.tb08457.x | 1 | 0 (repeat lookup for the abstract) |
| 06:02 | OpenAlex (DOI lookup) | 10.1016/j.carbon.2013.12.001 | 1 | 0 (repeat of the 05:53 lookup) |
| 06:04 | Crossref (DOI metadata) | api.crossref.org/works/<doi> for the 47 DOIs in references.bib (authors, title, journal, volume, pages) | 47 | 47 |
| 06:05 | local re-read | Szmyt 2021 Table 3 (PDF p. 14) and Bowden 2025 sec. 2.1 from earlier downloads | 2 | 2 |
| 06:11 | figure image fetch | https://pmc.ncbi.nlm.nih.gov/articles/PMC9418787/bin/c8na00101d-f3.jpg (Noyce 2019 Fig. 3) | 1 | 0 (HTTP Error 404: Not Found) |
| 06:11 | figure image fetch | https://pubs.rsc.org/image/article/2019/na/c8na00101d/c8na00101d-f3_hi-res.gif (Noyce 2019 Fig. 3) | 1 | 0 (HTTP Error 403: Forbidden) |
| 06:12 | OpenAlex | Tomadakis Sotirchos tortuosity percolation threshold fibrous gas diffusion layer effective diffusivity anisotropic [filter is_oa:true] | 28 | 0 |
| 06:12 | repository OA PDF | rgu-repository.worktribe.com file 248380 (Hossain 2012 GDL effective diffusivity, for Tomadakis-Sotirchos constants) | 1 | 0 (HTTP Error 403: Forbidden) |
| 06:12 | arXiv | Tomadakis Sotirchos fibrous tortuosity | 555 | 0 |
| 06:12 | arXiv | effective diffusivity random fibrous media percolation threshold Archie exponent fibers | 1037926 | 0 |
| 06:13 | OpenAlex (citing works) | cites:W2906683271 (10.1039/c8na00101d) | 13 | 0 |
| 06:13 | OpenAlex (citing works) | cites:W2335314615 (10.1109/jmems.2014.2312847) | 21 | 1 |
| 06:13 | PMC idconv API | DOIs: Westover 2022 OE, ACS ANM 2022, JOR 2021, Surf Interfaces 2022 and 2026, Langmuir 2024 | 0 | 0 |
| 06:13 | publisher OA page | doi.org/10.1364/oe.458656 (Westover 2022, Optics Express, open access) | 1 | 0 (bot check page; stopped) |
| 06:13 | Wayback Machine | https://scholarsarchive.byu.edu/context/facpub/article/10542/viewcontent/02_Influence_of_surface_features.pdf | 0 | 0 |
| 06:13 | Wayback Machine | https://scholarsarchive.byu.edu/context/facpub/article/8308/viewcontent/lyons_et_al_2024_drop_retention_and_departure_in_adiabatic_shear_flow_on_structured_superhydrophobic_surfaces.pdf | 0 | 0 |
| 06:13 | Wayback Machine | https://scholarsarchive.byu.edu/context/etd/article/8376/viewcontent/etd10753.pdf | 0 | 0 |
| 06:14 | Wayback Machine | https://scholarsarchive.byu.edu/context/etd/article/8767/viewcontent/etd11222.pdf | 0 | 0 |
| 06:14 | Wayback Machine | https://scholarsarchive.byu.edu/cgi/viewcontent.cgi?article=10542&context=facpub | 0 | 0 |
| 06:14 | Wayback Machine | https://scholarsarchive.byu.edu/cgi/viewcontent.cgi?article=8308&context=facpub | 0 | 0 |
| 06:14 | Wayback Machine | https://scholarsarchive.byu.edu/cgi/viewcontent.cgi?article=8376&context=etd | 1 | 1 (Syme 2019 thesis) |
| 06:14 | Wayback Machine | https://scholarsarchive.byu.edu/cgi/viewcontent.cgi?article=8767&context=etd | 1 | 0 (Dodson 2019 thesis; no infiltration data) |
| 06:15 | Crossref | High-strength carbon nanotube/carbon composite fibers via chemical vapor infiltration Nanoscale 2016 | 1705079 | 1 |
| 06:15 | OpenAlex (DOI lookup) | 10.1039/c6nr06479e | 1 | 1 |
| 06:16 | OpenAlex | pyrolytic carbon density deposited from ethylene atmospheric pressure chemical vapor deposition [filter is_oa:true] | 1288 | 0 |
| 06:17 | local re-read | Sypherd 2019 pp. 7-8 (SEM and weighing method) and pp. 13-14, 23 (to check the Table 2.1 label transposition found by Run 10); Snow 2020 pp. 24-26 (flange and web thickness, capping) | 2 | 2 |
| 06:19 | repo files (read-only) | simulation/infiltration/params.py and calibrate_byu.py; simulation/validation-data/infiltration/sypherd2019_infiltration_matrix.csv and references.md | 4 | 4 (for the params.py comparison and the label correction) |
| 06:23 | OpenAlex | tapered element oscillating microbalance carbon nanotube growth in situ mass [filter is_oa:true] | 78 | 0 |
| 06:23 | local re-read | Li 2008 pp. 7, 9-10 and 20 (rate basis, CVI conditions, Fig. 5 axis); Chollon 2014 PDF pp. 5 and 15 (S/V from initial weight gain; residence-time effect) | 2 | 2 |
