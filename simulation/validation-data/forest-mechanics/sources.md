# Query log (forest mechanics), 2026-12-11

Run 10 forest-mechanics helper (main thread of this subfolder; two sub-helpers searched in parallel and
their logs are appended below under their own headings). Times are UTC. Downloads went to
/tmp/run10/dl/forest-mechanics/ (not committed).

| Time | Engine / site | Query or request | Hits | Kept |
|---|---|---|---|---|
| 05:33 | OpenAlex works search | 24 titles from the task list (Hutchens 2010, 2011; Pathak 2012, 2013; Cao 2005; Suhr 2007; Tong 2008; Yaglioglu 2012; Abadi 2012; Raney 2011; Maschmann 2011, 2012, 2014; Lu 2012; Zhang 2010; Zbib 2008; Mesarovic 2007; Xu 2010; Won 2013; Bradford 2011; Brieland-Shoultz 2014; Deck 2007; Raney 2013) | 3 per title | DOIs confirmed; OA leads: Yaglioglu 2012 and Maschmann 2012 (Deep Blue), Won 2013 (PMC), Lattanzi 2012 (CaltechAUTHORS), Liang 2017, Thevamaran 2015, Lattanzi 2014, Joseph 2013 thesis, Mohan 2014 thesis, Poelma 2014 (TU Delft) |
| 05:35 | OpenAlex works search | 14 thesis and topic queries (Caltech theses, Hart group, forest on foil, flexible substrate bending) | 3 per query | Mohan 2014 (CaltechTHESIS), Park 2014 and Bedewy 2014 (Deep Blue), Polsen 2013 (Deep Blue) |
| 05:37 | Wiley pdfdirect | Yaglioglu 2012, Brieland-Shoultz 2014 | 403 | none (publisher blocks the runner) |
| 05:37 | TU Delft repository | Poelma 2014 accepted manuscript | 200 | read in full |
| 05:37-05:39 | CaltechTHESIS (thesis.library.caltech.edu) | Mohan 2014 thesis PDF | connection timeout (twice) | none |
| 05:38 | OpenAlex DOI lookups (locations) | 9 DOIs | | CaltechAUTHORS records for Hutchens 2010 (SI only), Pathak 2012 (SI only), Pathak 2013 (SI only), Abadi 2012 (full text), Hutchens 2011 (metadata only), Abadi 2013 (full text) |
| 05:38 | CaltechAUTHORS | record pages and files | 6 records | Abadi 2012 and Abadi 2013 full text; Pathak 2012, Pathak 2013 and Hutchens 2010 SI PDFs |
| 05:41 | OpenAlex abstracts | Pathak 2013, Pathak 2012, Hutchens 2010, Hutchens 2011, Yaglioglu 2012, Brieland-Shoultz 2014 | 5 abstracts | context only (abstract-only) |
| 05:46 | OpenAlex | further title searches | HTTP 429 (shared daily budget exhausted until 00:00 UTC) | none |
| 05:46 | Semantic Scholar graph API | 7 title searches | HTTP 429 | none |
| 05:47 | WebSearch | Park 2013 PCCP optical-attenuation density; Yaglioglu thesis | 10 + 10 | Hart-lab page (PDF link 404); MIT DSpace handle 1721.1/40357 |
| 05:48 | CORE download | Yaglioglu thesis | 403 | none |
| 05:49 | MIT DSpace REST API | handle 1721.1/40357 bundles | 1 PDF (24.9 MB) | Yaglioglu 2007 thesis read (OCR text bundle needs login; PDF open) |
| 05:50 | mechanosynthesis.mit.edu | publications page | 69 Dropbox links, all 2022-2026 | none relevant |
| 05:54 | MIT DSpace REST discover | "aligned carbon nanotube array stiffness stochastic three-dimensional morphology" | 5 | Stein 2015 Nanoscale (CC BY 3.0) and Stein 2015 packing paper downloaded; Stein 2015 stiffness read |
| 05:55 | MIT DSpace REST discover | Cebeci, Stein, Wardle 2014 | HTTP 405 "Human Verification" page | stopped using DSpace |
| 05:56 | Deep Blue REST API | hdl 2027.42/94517 (Yaglioglu 2012 manuscript) | HTTP 403 Cloudflare challenge | stopped using Deep Blue |
