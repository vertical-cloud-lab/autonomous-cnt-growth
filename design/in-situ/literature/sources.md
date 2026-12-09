# Literature sources for the in-situ survey (2026-12-09)

Run for issue 20 (task 4 of issue 9). Literature-search skill: Edison plus manual searches, full text
where a claim rests on it. Downloads stayed in `/tmp`; nothing copyrighted is committed.

## Edison

Two LITERATURE tasks were prepared in [`edison/edison_run.py`](edison/edison_run.py) (questions in the
script). Both submissions failed at login: `POST /auth/login` on `api.platform.edisonscientific.com`
returned HTTP 403 `{"detail":"Forbidden"}` at 07:47 and 07:50 UTC with the key in
`EDISON_PLATFORM_API_KEY` (set, 213 characters; value never printed). No task ID exists, so there
are no trajectories to fetch. Re-run `python edison_run.py submit` (Python 3.12 with
`edison-client`) once the key works, then `wait` and `fetch`, and compare Edison's answer with
`references.bib`.

## Manual searches

| Date (UTC) | Engine | Query or target | Results used |
|---|---|---|---|
| 2026-12-09 07:47 | OpenAlex API | 15 title searches for known in-situ papers (Meshot 2008, Oliver 2013, Futaba 2005, Puretzky 2005 and 2008, Geohegan 2003, Einarsson 2008, Picher 2009, Nikolaev 2016, Meshot 2012, Bedewy 2009, Stadermann 2009, Meshot 2009, Plata 2010, Li 2016) | DOIs confirmed; found Dee 2018, Abdulhafez 2020, Landois 2015, Finnie 2009 |
| 2026-12-09 07:48 | OpenAlex API | in-situ mass, TGA, TEOM, density vs time, growth marks, Davis group CNT-M, high-temperature QCM, in-situ absorbance, in-situ Raman on forests | Dee 2018 (OA), Abdulhafez 2020 (NSF PAR), Bedewy 2014 thesis, Liu 2005 growth marks, Hutchison 2010 (Davis group) |
| 2026-12-09 07:49 | WebSearch | Robofurnace in situ height laser displacement sensor Hart | Dee 2020 thesis record; no confirmation of a laser sensor on Robofurnace |
| 2026-12-09 07:49 | WebSearch | Abdulhafez and Bedewy in situ RTP | NSF PAR full text |
| 2026-12-09 07:51 | WebSearch | AIXTRON Black Magic in-situ; TEOM CNT growth; Futaba telecentric; Micro-Epsilon blue laser | ORNL in-situ page; US 7763353; TEOM abstract; Muroga 2026 (arXiv); Micro-Epsilon BL series |
| 2026-12-09 07:52 | arXiv API | 2611.00739 | Muroga, Tsuji, Sakurai, Futaba 2026 abstract |
| 2026-12-09 07:53 | Crossref, Semantic Scholar | TEOM carbon nanotube growth | Švrček 2006; Le Normand 2009 |
| 2026-12-09 07:58 | OpenAlex abstracts | 15 DOIs | claims in options.md checked against abstracts |
| 2026-12-09 08:02 | PMC (plain fetch) | Futaba group, Materials 2013 (PMC5521222) | LS7030M named; Yasuda 2008 APL found and its abstract read |
| 2026-12-09 07:59 | WebSearch | AIXTRON BM Pro features; CVD Equipment EasyTube | commercial check (section 1 of options.md) |

Blocked or unavailable: Edmund's family pages return 410 to plain fetches (product and search pages
work); Thorlabs product pages render only with JavaScript (no price read, so no Thorlabs rows yet);
RSC's author-version PDF returned 403; the CAS catalogue page is behind Anubis. Google Scholar was
not used in this run (no Pi session was opened), so citation chasing is one-sided (OpenAlex, Crossref,
Semantic Scholar).

## How each source was read

See the `note` field of each entry in [`references.bib`](references.bib): `verified-full-text` (open
copy read; section named) or `abstract-only`. Claims in `options.md` that rest on an abstract say so.
Full text read: Dee 2018 (OSTI accepted manuscript), Abdulhafez 2020 (NSF PAR), Futaba 2013 Materials
(PMC, one sentence checked).

## Commercial check (Rob's test)

| System | Source | Offers | No sign of |
|---|---|---|---|
| AIXTRON BM Pro (4 and 6 inch) | trade press 2012 (AZoNano on UMass Lowell's and Osaka's orders); 2016 SEC filing | thermal and plasma CVD, fast heaters, top-side wafer temperature control, automatic recipes, an "integrated reactor camera for safe process viewing", remote operation over TCP/IP | height, mass or Raman measurement during growth (AIXTRON's current datasheet not read) |
| CVD Equipment EasyTube 3000EXT | UT Austin facility page; vendor brochures (search snippets) | hot-wall tube CVD for graphene and vertically aligned CNTs, recipes, glovebox, load lock, custom option modules | in-situ metrology options; but CVD Equipment built Bedewy's custom RTP reactor with a camera port (Abdulhafez 2020), so a camera port can be bought as a custom build |
