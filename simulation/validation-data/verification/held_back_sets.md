# Batch 2's held-back datasets: reference check

Run 10 reference check, 2026-12-11. It covers the five datasets that batch 2 listed in `INDEX.csv` but
did not commit. The tables come from `check_held_back_refs.py` (this folder), run after the fixes
below. The PDF page counts were checked by hand (see Fixes).

## How the five were identified

- Batch 2, commit 4907071 (05:54 UTC), rewrote `INDEX.csv` with 56 rows. Five of those rows name a
  CSV that is not in that commit's tree (compare `git show 4907071:simulation/validation-data/INDEX.csv`
  with `git ls-tree -r --name-only 4907071 simulation/validation-data`):
  `forest-mechanics/forest_mechanics_anisotropy.csv`, `forest-mechanics/forest_mechanics_temperature.csv`,
  `growth/byu_baseline_growth.csv`, `growth/byu_forest_density.csv` and `growth/run_to_run_variation.csv`.
  `growth/references.md` did not exist yet at 4907071.
- The run's 05:58 UTC report said five datasets were "held back until their references are written".
  The run then ran out of usage credits.
- Batch 3, commit 6d7ab57 (06:07 UTC), is the retry. Its message reads: "its uncommitted work, with the
  missing references written (growth/references.md, Won2013, Bhowmick2018) and the Geohegan 2003 row
  upgraded from abstract-only to the full text". That commit added the five CSVs, created
  `growth/references.md` and added Won2013 and Bhowmick2018 to `forest-mechanics/references.md`.
  Four of the five CSVs changed again in batch 4 (27106d1, 0a14281), so this check uses the current
  versions.

## What was checked

- **Keys.** Every `source_key` in the rows, and which `references.md` entries (bullets that start
  `- **key**:`) hold it, in which folder. `check_datasets.py` accepts a key if `**key**` appears anywhere
  in any `references.md`. That rule also passes a key whose only entry is in another topic folder, or one
  that appears only as bold text outside an entry, so the script flags both.
- **doi cells.** Each row's `doi` cell must equal the first link of every entry for its key. Where one
  key has entries in several folders, the entries must agree on title, first author, year, link and
  PDF page count.
- **DOIs.** For each DOI, the script queries Crossref (`api.crossref.org/works/<doi>`, generic user
  agent, no e-mail, about one request per second). It compares the title, each author's surname and the
  author count, and the year (issued, print or online) with the entry. It also compares the journal,
  volume and pages wherever the entry gives them. A DOI cited only in passing (the journal version of a
  thesis, or Maschmann et al. 2014 in the anisotropy header) is compared with the text just before it.
- **Theses (no DOI).** The script fetches each BYU ScholarsArchive landing page
  (`scholarsarchive.byu.edu/etd/<n>`) and compares its `bepress_citation_*` title, author, date and degree,
  and its "College and Department" field, with the entry. All 12 pages returned HTTP 200 to a plain
  request. The one thesis PDF link tried directly (Kane 2018) returned HTTP 403 with a Cloudflare
  "Just a moment..." page, as the entries say, so the PDFs were opened from the Internet Archive.

| Dataset | Source keys | DOIs | ScholarsArchive URLs | Outcome |
|---|---|---|---|---|
| `forest-mechanics/forest_mechanics_anisotropy.csv` | 4 | 2 | 2 | all match; 3 entries added |
| `forest-mechanics/forest_mechanics_temperature.csv` | 1 | 1 | 0 | match |
| `growth/byu_baseline_growth.csv` | 14 | 2 | 12 | all match; 2 PDF page counts fixed |
| `growth/byu_forest_density.csv` | 3 | 0 | 3 | all match; the same 2 page counts fixed |
| `growth/run_to_run_variation.csv` | 8 | 5 | 3 | all match after 1 author fix |

Across the five sets there are 22 distinct keys, 10 distinct DOIs and 12 distinct ScholarsArchive URLs
in the rows, plus 5 DOIs cited in passing. That makes 15 Crossref records and 12 landing pages, and all
of them match their entries after the fixes.

## Results

"references.md entry" gives `<folder>:<line>` of `<folder>/references.md` after the fixes. The title,
first author and year come from Crossref for DOIs and from the landing page for theses.

### `forest-mechanics/forest_mechanics_anisotropy.csv`

| source_key | Rows | DOI or URL | references.md entry | Crossref or landing page: title / first author / year | Result |
|---|---|---|---|---|---|
| Won2013 | 2 | 10.1073/pnas.1312253110 | forest-mechanics:13 | Zipping, entanglement, and the elastic modulus of aligned single-walled carbon nanotube films / Won (8 authors) / 2013 | match |
| Roberts2026 | 3 | 10.3389/fnins.2026.1864874 | forest-mechanics:19, infiltration:13 | Mechanical characterization of vertically aligned carbon nanotube forest microelectrodes for neural interfacing / Roberts (5 authors) / 2026 | fixed (entry added to forest-mechanics; before, it resolved only through infiltration); citation matches |
| Fazio2012 | 7 | https://scholarsarchive.byu.edu/etd/3224 | forest-mechanics:20, growth:13, infiltration:11 | Mechanical Properties and MEMS Applications of Carbon-Infiltrated Carbon Nanotube Forests / Fazio, Walter C. / 2012 (MS, HTTP 200) | fixed (entry added to forest-mechanics; before, it resolved only through growth and infiltration); citation matches |
| Sypherd2019 | 1 | https://scholarsarchive.byu.edu/etd/7733 | forest-mechanics:21, growth:16, infiltration:8 | Effects of Infiltration Temperature, Time, and Gas Flow Rate on Material Properties of Carbon Infiltration Carbon Nanotubes / Sypherd, Shane Dirk / 2019 (MS, HTTP 200) | fixed (entry added to forest-mechanics; before, it resolved only through growth and infiltration); citation matches |

### `forest-mechanics/forest_mechanics_temperature.csv`

| source_key | Rows | DOI or URL | references.md entry | Crossref or landing page: title / first author / year | Result |
|---|---|---|---|---|---|
| Bhowmick2018 | 11 | 10.1016/j.carbon.2018.09.075 | forest-mechanics:14 | High temperature quasistatic and dynamic mechanical behavior of interconnected 3D carbon nanotube structures / Bhowmick (9 authors) / 2019 | match (Crossref: issued 2019, print February 2019, record created 2018-10-08; OpenAlex publication date 2018-10-08; the entry gives 2019, online 2018) |

### `growth/byu_baseline_growth.csv`

| source_key | Rows | DOI or URL | references.md entry | Crossref or landing page: title / first author / year | Result |
|---|---|---|---|---|---|
| Moulton2010 | 6 | https://scholarsarchive.byu.edu/etd/2413 | growth:11 | Straightness of Growth for Carbon Nanotube Microelectromechanical Systems / Moulton, Kellen S. / 2010 (MS, HTTP 200) | match |
| Song2011thesis | 2 | https://scholarsarchive.byu.edu/etd/3086 | growth:12 | Fabrication and Application of Vertically Aligned Carbon Nanotube Templated Silicon Nanomaterials / Song, Jun / 2011 (PhD, HTTP 200) | match |
| JensenDS2012 | 1 | https://scholarsarchive.byu.edu/etd/3862 | growth:14 | Microfabrication, Characterization, and Application of Carbon Nanotube Templated Thin Layer Chromatography Plates, and Functionalization of Porous Graphitic Carbon / Jensen, David S. / 2012 (PhD, HTTP 200) | fixed (entry said 261 PDF pages, the file has 287); citation matches |
| Fazio2012 | 2 | https://scholarsarchive.byu.edu/etd/3224 | forest-mechanics:20, growth:13, infiltration:11 | Mechanical Properties and MEMS Applications of Carbon-Infiltrated Carbon Nanotube Forests / Fazio, Walter C. / 2012 (MS, HTTP 200) | match |
| Tanner2013 | 1 | 10.5194/ms-4-397-2013 | growth:22 | Power-free bistable threshold accelerometer made from a carbon nanotube framework / Tanner (2 authors) / 2013 | match |
| Kane2018 | 1 | https://scholarsarchive.byu.edu/etd/7124 | growth:15, infiltration:16 | Penetration Depth Variation in Atomic Layer Deposition on Multiwalled Carbon Nanotube Forests / Kane, David Alan / 2018 (MS, HTTP 200) | fixed (growth entry said 36 PDF pages, the file has 39); citation matches |
| Sypherd2019 | 2 | https://scholarsarchive.byu.edu/etd/7733 | forest-mechanics:21, growth:16, infiltration:8 | Effects of Infiltration Temperature, Time, and Gas Flow Rate on Material Properties of Carbon Infiltration Carbon Nanotubes / Sypherd, Shane Dirk / 2019 (MS, HTTP 200) | match |
| Fagergren2018 | 2 | https://scholarsarchive.byu.edu/etd/8817 | growth:17, infiltration:10 | Using Non-Destructive Testing to Predict Bending Modulus of Carbon Infiltrated-Carbon Nanotubes / Fagergren, Fred Stile / 2018 (MS, HTTP 200) | match |
| Lund2019 | 2 | https://scholarsarchive.byu.edu/etd/7769 | growth:18 | Advanced Techniques for Carbon Nanotube Templated Microfabrication / Lund, Jason Matthew / 2019 (PhD, HTTP 200) | match |
| Roberts2023 | 1 | https://scholarsarchive.byu.edu/etd/10639 | growth:19 | Mechanical Characterization of Vertically Aligned Carbon Nanotube Forest Microelectrodes for Neural Interfacing / Roberts, Spencer McLeod / 2023 (MS, HTTP 200) | match |
| Olsen2024 | 1 | https://scholarsarchive.byu.edu/etd/10940 | growth:20 | Extreme Ultraviolet and Xray Applications of Carbon Nanotube Devices / Olsen, Scott / 2024 (PhD, HTTP 200) | match |
| Stevens2018 | 1 | 10.1063/1.5034471 | growth:23 | Superhydrophobic, carbon-infiltrated carbon nanotubes on Si and 316L stainless steel with tunable geometry / Stevens (8 authors) / 2018 | match (3 authors + et al.; Crossref lists 8) |
| Syme2019 | 1 | https://scholarsarchive.byu.edu/etd/7376 | growth:29 | Microfabrication and Characterization of Freestanding and Integrated Carbon Nanotube Thin Films / Syme, Derric Benjamin / 2019 (MS, HTTP 200) | match |
| Robison2015 | 16 | https://scholarsarchive.byu.edu/etd/5816 | growth:21 | A Study of Carbon Infiltrated Carbon Nanotubes Fabricated on Convex Cylindrical Substrates for the Creation of a Coronary Stent / Robison, Warren Beecroft / 2015 (MS, HTTP 200) | match |

### `growth/byu_forest_density.csv`

| source_key | Rows | DOI or URL | references.md entry | Crossref or landing page: title / first author / year | Result |
|---|---|---|---|---|---|
| Kane2018 | 6 | https://scholarsarchive.byu.edu/etd/7124 | growth:15, infiltration:16 | Penetration Depth Variation in Atomic Layer Deposition on Multiwalled Carbon Nanotube Forests / Kane, David Alan / 2018 (MS, HTTP 200) | fixed (growth entry said 36 PDF pages, the file has 39); citation matches |
| Roberts2023 | 1 | https://scholarsarchive.byu.edu/etd/10639 | growth:19 | Mechanical Characterization of Vertically Aligned Carbon Nanotube Forest Microelectrodes for Neural Interfacing / Roberts, Spencer McLeod / 2023 (MS, HTTP 200) | match |
| JensenDS2012 | 1 | https://scholarsarchive.byu.edu/etd/3862 | growth:14 | Microfabrication, Characterization, and Application of Carbon Nanotube Templated Thin Layer Chromatography Plates, and Functionalization of Porous Graphitic Carbon / Jensen, David S. / 2012 (PhD, HTTP 200) | fixed (entry said 261 PDF pages, the file has 287); citation matches |

### `growth/run_to_run_variation.csv`

| source_key | Rows | DOI or URL | references.md entry | Crossref or landing page: title / first author / year | Result |
|---|---|---|---|---|---|
| Oliver2013RSI | 12 | 10.1063/1.4826275 | growth:24 | Robofurnace: A semi-automated laboratory chemical vapor deposition system for high-throughput nanomaterial synthesis and process discovery / Oliver (7 authors) / 2013 | match |
| Meshot2020 | 3 | 10.1016/j.carbon.2019.12.023 | growth:25 | High-yield growth kinetics and spatial mapping of single-walled carbon nanotube forests at wafer scale / Meshot (10 authors) / 2020 | fixed (7th author's surname, Aji LBB to Bayu Aji LB); otherwise matches |
| Stadermann2009 | 1 | 10.1021/nl803277g | growth:26 | Mechanism and Kinetics of Growth Termination in Controlled Chemical Vapor Deposition Growth of Multiwall Carbon Nanotube Arrays / Stadermann (12 authors) / 2009 | match |
| OliverStats2013 | 1 | 10.1021/nn400507y | growth:27 | Statistical Analysis of Variation in Laboratory Growth of Carbon Nanotube Forests and Recommendations for Improved Consistency / Oliver (7 authors) / 2013 | match |
| Ogilvie2023 | 1 | 10.1115/DETC2023-116763 | growth:28 | Effects of Gas Flow Rates and Sample Position on Carbon-Infiltrated Carbon Nanotube Growth / Ogilvie (5 authors) / 2023 | match (Crossref also gives article number V009T09A005, not in the entry) |
| Fagergren2018 | 2 | https://scholarsarchive.byu.edu/etd/8817 | growth:17, infiltration:10 | Using Non-Destructive Testing to Predict Bending Modulus of Carbon Infiltrated-Carbon Nanotubes / Fagergren, Fred Stile / 2018 (MS, HTTP 200) | match |
| Song2011thesis | 2 | https://scholarsarchive.byu.edu/etd/3086 | growth:12 | Fabrication and Application of Vertically Aligned Carbon Nanotube Templated Silicon Nanomaterials / Song, Jun / 2011 (PhD, HTTP 200) | match |
| Lund2019 | 1 | https://scholarsarchive.byu.edu/etd/7769 | growth:18 | Advanced Techniques for Carbon Nanotube Templated Microfabrication / Lund, Jason Matthew / 2019 (PhD, HTTP 200) | match |

### DOIs cited in passing

| Where | DOI | Crossref: title / first author / year | Result |
|---|---|---|---|
| anisotropy CSV header (`notes`) | 10.1016/j.carbon.2013.09.013 | Continuum analysis of carbon nanotube array buckling enabled by anisotropic elastic measurements and modeling / Maschmann (5 authors) / 2014 | match: all five surnames, Carbon 66, 377 (2014) |
| growth:11 (Moulton2010, journal version) | 10.1088/0960-1317/22/5/055004 | Effect of iron catalyst thickness on vertically aligned carbon nanotube forest straightness for CNT-MEMS / Moulton (7 authors) / 2012 | match: J. Micromech. Microeng. 22, 055004 (2012) |
| growth:12 (Song2011thesis, related paper) | 10.1002/adfm.201001851 | Carbon-Nanotube-Templated Microfabrication of Porous Silicon-Carbon Materials with Application to Chemical Separations / Song (10 authors) / 2011 | match: Adv. Funct. Mater. 21, 1132-1139 (2011) |
| infiltration:10 (Fagergren2018, journal version) | 10.1088/1361-6439/ab3fd2 | Using non-destructive testing to predict bending modulus of carbon infiltrated-carbon nanotubes / Fagergren (5 authors) / 2019 | match: J. Micromech. Microeng. 29, 115015, 2019 |
| infiltration:11 (Fazio2012, conference version) | 10.1115/IMECE2011-64168 | Material Properties of Carbon-Infiltrated Carbon Nanotube-Templated Structures for Microfabrication of Compliant Mechanisms / Fazio (6 authors) / 2011 | match: first author and paper number; the entry gives no year or pages |

## Fixes

1. **`forest-mechanics/references.md`: entries added for Roberts2026, Fazio2012 and Sypherd2019.**
   Before: `forest_mechanics_anisotropy.csv` uses these keys in 11 of its 13 rows, but they resolved only
   through `infiltration/references.md` (Roberts2026), or through `growth/` and
   `infiltration/references.md` (Fazio2012, Sypherd2019). `forest-mechanics/references.md`, which
   promises one bullet per source used in the folder's CSVs, had none of the three. After: each key has
   its own entry in the folder. The citation was checked against Crossref or the landing page, and the
   entry lists the pages that the anisotropy rows cite (taken from their `location` cells, not re-read).
   The Roberts2026 entry lists all five authors; the infiltration entry gives three and "et al.".
2. **`growth/references.md`, Meshot2020, seventh author.** Before: "Schaible E, Aji LBB, Kucheyev SO".
   After: "Schaible E, Bayu Aji LB, Kucheyev SO". Crossref gives the family name "Bayu Aji" and the
   given name "Leonardus Bimo".
3. **`growth/references.md`, Kane2018, page count.** Before: "(36 PDF pages)". After: "(39 PDF pages)".
   The Internet Archive capture of 2024-06-06 that the entry names has 39 pages when opened in
   PyMuPDF, and the entry's own PDF page numbers fit that file (printed page 21 is PDF p. 28).
   `infiltration/references.md` already gave 39. The `file` utility reports 36 for this PDF, which is
   likely where the old number came from.
4. **`growth/references.md`, JensenDS2012, page count.** Before: "(261 PDF pages)". After:
   "(287 PDF pages)". The 2024-07-22 capture has 287 pages (its last page carries printed page 262).
   The entry's PDF pp. 119, 120 and 193 hold the cited catalyst, growth and 0.009 g/cm3 text in that
   file. `file` reports 261.

No `doi` or `source` cell in the five CSVs was wrong, so no CSV was changed. No builder script writes
these five CSVs (only `synthesis/requirement_checks.py` reads them).

### PDF page counts

These were checked by hand, not by the script, once the two Kane2018 entries disagreed (fix 3). Each
Internet Archive capture named in a `growth/references.md` thesis entry was downloaded (outside the
repository) and opened with PyMuPDF (`fitz.open(path).page_count`). The live ScholarsArchive PDF links
return the Cloudflare challenge, so the captures were the only way in.

| Key | Capture | Entry said | PyMuPDF | Result |
|---|---|---|---|---|
| Moulton2010 | 2024-09-15 | 42 | 42 | match |
| Song2011thesis | 2024-02-18 | 98 | 98 | match |
| Fazio2012 | 2024-07-12 | 166 | 166 | match |
| JensenDS2012 | 2024-07-22 | 261 | 287 | fixed (fix 4) |
| Kane2018 | 2024-06-06 | 36 (growth), 39 (infiltration) | 39 | fixed (fix 3) |
| Sypherd2019 | 2023-02-11 | 34 | 34 | match |
| Fagergren2018 | 2024-09-10 (the archive served its nearest capture, 2023-02-12) | 71 | 71 | match |
| Lund2019 | 2023-02-11 | 129 | 129 | match |
| Roberts2023 | 2025-05-24 | 64 | 64 | match |
| Olsen2024 | 2026-09-18 | 123 | 123 | match |
| Robison2015 | 2025-03-24 | 145 | 145 | match |
| Syme2019 | 2024-08-02 | 75 | 75 | match |

## Limits

- This is a citation check, not a value check. The numbers in the rows and the page and table
  locations were not re-read against the full texts.
- Crossref lists no online date for Bhowmick2018. Its record was created on 2018-10-08, and OpenAlex
  (looked up by hand, not by the script) gives 2018-10-08 as the publication date. Both fit the entry's
  "2019; online 2018", but no publisher page was opened.
- Crossref returned HTTP 200 for every DOI, and every landing page returned HTTP 200, so no request
  needed the lab browser. The Internet Archive answered some of the PDF downloads with HTTP 429 or a
  refused connection; spaced retries got all twelve files.

## Re-run

From the repository root (needs `requests`; makes 15 Crossref and 12 ScholarsArchive requests in
about 40 s; exit 0 means everything matches):

```bash
python simulation/validation-data/verification/check_held_back_refs.py
```

`--no-network` runs only the key and `doi`-cell checks. Last full run: 2026-12-11 at 11:09 UTC (40 s,
exit 0), ending "15 Crossref records and 12 landing pages fetched; 0 problem(s)."
