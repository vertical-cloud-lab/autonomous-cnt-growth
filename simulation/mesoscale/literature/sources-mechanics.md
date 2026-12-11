# Query log: forest mechanics literature (run 9, mesoscale)

Every search behind [`forest-mechanics.md`](forest-mechanics.md) and
[`../data/forest_modulus_literature.csv`](../data/forest_modulus_literature.csv). Date of all queries:
2026-12-11 (UTC). Hit counts are the engine's reported total for the query at that time; "top hits
used" lists what was kept. Requests used a generic client name; no personal names or emails were sent.

| # | Engine | Query (verbatim) | Hits | Top hits used |
|---|---|---|---|---|
| 1 | OpenAlex `works/doi:` lookup | 22 candidate DOIs from the brief (Cao 2005, Hutchens 2010, Pathak 2009/2012/2013, Zbib 2008, Qi 2003, Raney 2011, Misra 2011, Maschmann 2012 DIC, Brieland-Shoultz 2014, Poelma 2014, Bradford 2011, Hajilounezhad 2021, Volkov & Zhigilei 2010 x2, Zhigilei 2005) | 18 resolved | 4 DOIs from memory were wrong (Abadi 2012, Tong 2008, Mesarovic 2007, McCarter 2006, Maschmann 2015): corrected by title search below |
| 2 | OpenAlex search | Effects of morphology on the micro-compression response of carbon nanotube forests | 1801 | 10.1039/c2nr30474k (Abadi 2012); 10.1016/j.ijsolstr.2017.06.025 (Liang 2017, OA); 10.1063/1.4802080 (Abadi 2013, OA) |
| 3 | OpenAlex search | Height independent compressive modulus of vertically aligned carbon nanotube arrays | 1590 | 10.1021/nl072709a (Tong 2008) |
| 4 | OpenAlex search | Mechanical behavior of a carbon nanotube turf | 336 | 10.1016/j.scriptamat.2006.09.021 (Mesarovic 2007) |
| 5 | OpenAlex search | Mechanical compliance of photolithographically defined vertically aligned carbon nanotube turf | 16 | 10.1007/s10853-006-0870-5 (McCarter 2006) |
| 6 | OpenAlex search | Analysis of uniaxial compression of vertically aligned carbon nanotubes | 2827 | 10.1016/j.jmps.2011.05.002 (Hutchens 2011) and erratum 10.1016/j.jmps.2012.06.002; 10.1088/0957-4484/26/24/245701 (OA) |
| 7 | OpenAlex search | Integrated simulation of active carbon nanotube forest growth and mechanical compression | 1140 | 10.1016/j.carbon.2015.01.013 (Maschmann 2015) |
| 8 | OpenAlex search | Mesoscopic modeling of the uniaxial compression and recovery of vertically aligned carbon nanotube forests | 35 | 10.1016/j.compscitech.2018.03.014 (Wittmaack 2018 CST, accepted manuscript OA); 10.1016/j.carbon.2022.05.047; 10.1063/5.0025505 |
| 9 | OpenAlex search | Mesoscopic modeling of structural self-organization of carbon nanotubes into vertically aligned networks of nanotube bundles | 208 | 10.1016/j.carbon.2017.12.078 (Wittmaack 2018 Carbon, accepted manuscript OA) |
| 10 | OpenAlex search | Phase transformation as the mechanism of mechanical deformation of vertically aligned carbon nanotube arrays mesoscopic | 449 | 10.1016/j.carbon.2018.11.066 (Wittmaack 2019 Carbon, accepted manuscript OA) |
| 11 | Google Scholar (Chrome on a virtual display through the lab Pi tunnel, BYU network exit) | "Mesoscopic modeling of the uniaxial compression and recovery of vertically aligned carbon nanotube forests" | n/a | **Blocked: Google's "unusual traffic" captcha page on the first query (05:33 UTC). Scholar was not used again in this run.** |
| 12 | ScienceDirect accepted-manuscript page (same browser) | S0266353817330683 (Wittmaack 2018 CST) | n/a | **Blocked: Elsevier/Cloudflare "Are you a robot?" checkbox captcha; not solved, per the rules. Plain curl through the tunnel also got the captcha page.** No Elsevier full text was read in this run. |
| 13 | Wiley `pdfdirect` and Deep Blue (runner and tunnel, curl) | OA copies of 10.1002/adfm.201200676 and 10.1002/adfm.201400851 | n/a | Cloudflare 403 / "Just a moment" on both routes |
| 14 | IOP `article/.../pdf` (tunnel, curl) | 10.1088/0957-4484/22/42/425705 (Misra 2011), 10.1088/0957-4484/26/24/245701 | n/a | Full text downloaded (OA) |
| 15 | Wiley `pdfdirect` (Chrome through the tunnel) | 10.1002/adfm.201400851 (Brieland-Shoultz 2014, OA) | n/a | **Blocked: Cloudflare "Verify you are human" checkbox; not solved.** Browser closed after this (05:35 UTC); publisher full text from Elsevier and Wiley was not reachable in this run, and ACS and Science were not tried in the browser. |
| 16 | OpenAlex DOI lookup, all `locations` | Wittmaack 2018 CST, 2018 Carbon, 2019 Carbon; Hutchens 2011; Maschmann 2015; Pathak 2012, 2013; Hutchens 2010 | 8 | Only ScienceDirect accepted manuscripts for Wittmaack (captcha); CaltechAUTHORS records for the Greer-group papers |
| 17 | CaltechAUTHORS API (`/api/records?q=`) | DOI and title queries for Hutchens 2010, 2011, 2012; Pathak 2012, 2013; Abadi 2012, 2013 | 1 hit each | Public files: Abadi 2012 Nanoscale full text and ESI; Abadi 2013 APL; Hutchens 2012 APL; supporting information of Hutchens 2010, Pathak 2012 and Pathak 2013. Hutchens 2011 JMPS files restricted |
| 18 | OpenAlex `abstract_inverted_index` | 12 DOIs (Cao 2005, Tong 2008, Qi 2003, Zbib 2008, Mesarovic 2007, McCarter 2006, Raney 2011, Bradford 2011, Pathak 2012, 2013, Hutchens 2010, 2011) | 7 abstracts | Abstract-only facts for Tong 2008 (0.25 MPa, 15-500 um), Pathak 2012 (strain rates) |
