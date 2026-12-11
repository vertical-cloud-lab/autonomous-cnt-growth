# Query log: md-mesoscale (Run 10 helper, 2026-12-11)

All requests by plain `curl` with a generic user agent, no sign-in, no email, no Google Scholar, no proxy.
Downloads went to `/tmp/run10/dl/md-mesoscale/` (outside the repo) and were read with `pdftotext`
and PyMuPDF. Times UTC.

| Time | Engine / API | Query | Hits | Kept |
|---|---|---|---|---|
| 05:32 | OSTI API | `records/1081572` | 1 | Zou 2012 record; full-text link `servlets/purl/1081572` |
| 05:33 | OSTI | `servlets/purl/1081572` (PDF) | 1 | published 11-page PDF; read in full; Figs. 3-5 are vector graphics, extracted with `digitize_zou2012.py` |
| 05:34 | OpenAlex | `works/doi:10.1039/c5cp06108c` (Islam 2016) | 1 | closed; no repository copy |
| 05:34 | OSTI API | title "Interactions of hydrogen with the iron and iron carbide interfaces" | 0 relevant | nothing kept |
| 05:35 | OpenAlex | `search=ReaxFF iron carbon nanotube growth` | 446 | leads only (no open Fe/C/H ReaxFF validation tables) |
| 05:35 | OpenAlex | `search=ReaxFF iron carbide carbon diffusion` | 275 | Lu 2018 PCCP (RPOIC-2017 Fe-C ReaxFF, closed), Guo 2024 J. Catal. (SSRN preprint), Grain-boundary C diffusion JPCC 2018 (closed) |
| 05:35 | OpenAlex | `search=ReaxFF Fe/C/H force field` | 1853 | Zou and van Duin JOM 2012 (closed) |
| 05:35 | OpenAlex | `search=reactive force field iron carbon hydrogen catalyst` | 38629 | confirms Zou 2012 OSTI copy |
| 05:36 | GitHub raw | `lammps/develop/potentials/ffield.reax.Fe_O_C_H` | 1 | file read; parameters compared with Zou 2012 |
| 05:36 | GitHub API | commits for that file | 3 | last change 41e050aa8aed (2020-06-14) |
| 05:37 | OpenAlex | `works/doi:10.1016/j.jcat.2024.115719`, `10.1039/c7cp05958b` | 2 | Guo 2024 green OA via SSRN; Lu 2018 closed |
| 05:37 | SSRN | `papers.cfm?abstract_id=4868544` | 403 | Cloudflare check; not used |
| 05:37 | Semantic Scholar | `paper/DOI:10.1039/c7cp05958b` | 1 | closed, abstract elided |
| 05:38 | Europe PMC | `EXT_ID:29177358` (Lu 2018), `EXT_ID:26626108` (Islam 2016) | 2 | abstracts read (no numbers) |
| 05:38 | OSTI API, OpenAlex | JOM 2012 Zou and van Duin | 1 | closed, no abstract |
| 05:39 | OpenAlex | DOIs of Wert 1950, da Silva and McLellan 1976, Agren 1986, Jiang and Carter 2003 | 4 | all closed (Agren DOI not resolved) |
| 05:39 | arXiv API | `all:"carbon diffusion" AND all:iron` | 4 | 2507.16090 and cond-mat/0510589 read; no tabulated experimental D0, Q |
| 05:40 | OSTI API | "diffusion of carbon in alpha iron", "diffusivity of carbon in austenite", "solubility of carbon in alpha iron" (has_fulltext) | 12 each | none relevant (date-sorted results) |
| 05:40 | OpenAlex (is_oa) | carbon diffusion ferrite austenite Arrhenius; Fe-C potential migration energy; diffusivity carbon iron catalyst nanotube growth | 4; 408; 7589 | Meng 2025 JOM (Osaka repository, read), Acta Mater. 2024 alpha-Fe-C MLIP (Osaka repository, read: DFT only), Nanomaterials 2021 CNT-on-iron review (read: no diffusivity data) |
| 05:41 | HAL theses | tel-03860321 (C electromigration in iron) | 1 | Anubis bot check; not used |
| 05:41 | MDPI | Metals 8, 646 (2018) | 1 | read; no diffusivity values |
| 05:42 | GitHub raw | `doc/src/pair_mesocnt.rst`, `bond_mesocnt.rst`, `angle_mesocnt.rst` | 3 | read in full |
| 05:42 | LAMMPS download | `potentials/C_10_10.mesocnt` (HEAD, then bytes 0-90000) | 1 | header and table 1 read |
| 05:43 | GitHub API/raw | `examples/PACKAGES/mesont/` (README, in, log, data head) | 6 files | read |
| 05:43 | GitHub raw | `src/MESONT/bond_mesocnt.cpp`, `angle_mesocnt.cpp` | 2 | preset formulas read |
| 05:43 | UVA group site | `faculty.virginia.edu/CompMat/publications.html` and article PDFs | 403 | Cloudflare check |
| 05:43 | Internet Archive | publications page snapshot 2021-03-05 | 1 | PDF links identified (CST18, Carbon18, Carbon18b, JPC10a) |
| 05:44 | Internet Archive | snapshots of CST18.pdf, Carbon18.pdf, Carbon18b.pdf, JPC10a.pdf | 4 | all truncated at 1 MB, unreadable |
| 05:44 | Semantic Scholar | the three Wittmaack DOIs and Volkov-Zhigilei 2010 | 4 | ScienceDirect accepted-manuscript links (bot check, 403); Volkov 2010 closed |
| 05:45 | Internet Archive | ScienceDirect AM snapshots (2024) | 2 | bot-check pages only |
| 05:45 | WebSearch | Wittmaack dissertation mesoscopic modeling vertically aligned carbon nanotube University of Virginia libra | 10 | UVA Libra record qv33rx066 kept |
| 05:45 | UVA Libra | `public_view/qv33rx066` and its PDF download | 1 | dissertation (CC BY 4.0, 180 pages) read; Figs. 4.2 and 5.9 digitized |
