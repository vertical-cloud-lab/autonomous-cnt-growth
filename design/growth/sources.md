# Growth module: sources

Where the numbers and claims in `design/growth/` come from. Read on 2026-12-09 by Claude (agent) for
issue 19. Tags: `verified-full-text` (the part relied on was read in the paper or thesis),
`abstract-only` (only the abstract was read, so no key claim rests on it alone), `page-read` (a vendor
or agency page, read on the date given).

## Literature

| Source | How read | Used for |
|---|---|---|
| Oliver et al. 2013, "Robofurnace: a semi-automated laboratory chemical vapor deposition system for high-throughput nanomaterial synthesis", Rev. Sci. Instrum. 84, 115105, [doi:10.1063/1.4826275](https://doi.org/10.1063/1.4826275) ([PMC3838427](https://pmc.ncbi.nlm.nih.gov/articles/PMC3838427)) | verified-full-text | dynamic recipes (Table 5) and their 6x density change; water from 0.5 % O2 in He, 50 to 10,000 ppm; humidity as a cause of run-to-run variation; 16 runs in 24 h; Mini-Mite furnace with a 1 in. tube (SQ-32, SQ-35, DEC-303, sizing S1, S3, S8) |
| Giannetto et al. 2023, "Modifying the molecular structure of carbon nanotubes through gas-phase reactants", ACS Nanosci. Au 3, 182-191, [doi:10.1021/acsnanoscienceau.2c00052](https://doi.org/10.1021/acsnanoscienceau.2c00052) | verified-full-text (open access) | MIT cold-wall reactor with a resistively heated substrate and a laser height sensor; 604 sccm, 50 % H2, 20 % C2H4, 1 % alkyne (sizing S1; precedent for DEC-301) |
| Meshot et al. 2009, "Engineering vertically aligned carbon nanotube growth by decoupled thermal treatment of precursor and catalyst", ACS Nano 3, 2477-2486, [doi:10.1021/nn900446a](https://doi.org/10.1021/nn900446a) | abstract-only | precursor preheating changes growth rate, terminal height and lifetime (SQ-31; the 20 % criterion in POC-301 is a guess to check) |
| Meshot and Hart 2008, Appl. Phys. Lett., [doi:10.1063/1.2889497](https://doi.org/10.1063/1.2889497) | abstract-only | abrupt growth termination (SQ-32 background) |
| Bedewy et al. 2009, J. Phys. Chem. C, [doi:10.1021/jp904152v](https://doi.org/10.1021/jp904152v) | abstract-only | collective growth and termination (SQ-32 background) |
| Hata et al. 2004, Science, [doi:10.1126/science.1104962](https://doi.org/10.1126/science.1104962) | abstract-only | ppm-level water changes forest growth (SQ-35 background) |
| Hiraoka et al. 2006, J. Am. Chem. Soc., [doi:10.1021/ja0643772](https://doi.org/10.1021/ja0643772) | abstract-only | forests on metal foils (SQ-33 background) |
| Talapatra et al. 2006, Nat. Nanotechnol., [doi:10.1038/nnano.2006.56](https://doi.org/10.1038/nnano.2006.56) | abstract-only | direct growth on alloy substrates (SQ-33 background) |
| Hutchison 2008, BYU senior thesis (R. C. Davis, advisor), sec. 2.3.1 | verified-full-text | BYU's growth recipe: 1 in. quartz tube furnace (Lindberg/Blue M EW-33850), 500 sccm H2 ramp, 700 sccm C2H4 at 750 C; Ar 350 sccm cool-down (sizing S1) |
| Wood 2011, BYU honors thesis (R. Davis, advisor), secs. 3.5-3.6 | verified-full-text | growth 6 min at 750 C; amorphous-carbon infiltration at 900 C for 30 or 120 min (REQ-312, SQ-34) |
| NIOSH CIB 65 (2013), [doi:10.26616/NIOSHPUB2013145](https://doi.org/10.26616/NIOSHPUB2013145) | cited through the requirements-and-risks skill, not re-read | REL 1 ug/m3 for CNT exposure (dfx-review, POC safety tables) |

Every DOI above was checked against Crossref on 2026-12-09. The thesis links on BYU ScholarsArchive were
read in the earlier part of this session but not recorded; add them when the theses are next opened.

**Search route.** Crossref and OpenAlex APIs (titles, abstracts, DOIs), publisher and PubMed Central
pages, BYU ScholarsArchive, and general web search for vendor and product pages. Google Scholar was not
used in this run, and the per-query log was not kept: both are gaps against the literature-search skill.
Edison could not run ([`edison/README.md`](edison/README.md)).

## Policy

| Source | How read | Used for |
|---|---|---|
| OSTP/OMB M-26-16, FY2028 R&D priorities, p. 6, PDF in [`reference/policy/`](../../reference/policy/README.md) | quotes checked against the PDF text, 2026-12-09 | README section 10 |

## Vendor pages (page-read 2026-12-09)

Prices and dimensions in [`bom.csv`](bom.csv) and `cad/model.py` cite these; each BOM line carries its
own link and date.

| Vendor | Pages | Route |
|---|---|---|
| Kurt J. Lesker | C6-0450, F0450X000N, RF450X275, F0450XQF25, F0450XQF40, F0450XQF63, VPZL-450, AGV0250PVIF (and AGV0150PVQF), C41311000, KJL275808, QF40-150-T, QF25-100-T, QF25XVC100, MH-QF-B20, GA-0450, GA-0275, HBS31224200, KF clamps and rings | plain fetch |
| Alicat | store product JSON for the MC flow controller kits (100 SCCM to 100 SLPM), MC manual gas list | plain fetch |
| MTI Corporation | OTF-1200X-S product page (variants and specs), TQ25D1000 tube, OTF-1200X-HVC3 | plain fetch |
| DigiKey | LabJack T7, Mean Well HDR-150-24, Omron E5CC-QX2ASM-800 | lab Pi browser (exits on BYU's network) |
| Thermo Fisher | Mini-Mite TF55030A-1 and TF55035A-1 (both discontinued) and manual 304243H02-EN Rev D | lab Pi browser; Fisher Scientific returned 403 |
| Ideal Vacuum | Agilent IDP-3 kit P103088 and its data sheet | plain fetch |
| HeatWave Labs | heater list page (102746) | plain fetch |
| Vaisala | DMT152 page (being discontinued) | plain fetch |
| McMaster-Carr | family pages for quartz tube, shim stock, tubing, fittings, solenoids, KF rings, quartz sheet | WebFetch of server-rendered pages (prices masked); the site returns 403 to the Pi browser, so prices need a person |
