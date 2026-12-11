# Needs full text or a browser fetch: thermal

Pages and papers the runner could not read, with the exact number needed. Priority: high (Run 1 needs it
for a limit), medium (a property where another source exists), low (cross-check only).

## Parent thread (part ratings)

- **high** Omega (Dwyer Omega) SMPW-K-F product page, https://www.dwyeromega.com/en-us/miniature-thermocouple-connectors/SMPW-SMP-HMP-HMPW/p/SMPW-K-F
  (curl 403 on dwyeromega.com, omega.com and omega.co.uk, 2026-12-11). Needed for REQ-515: the "Operating Temperature, Max" and
  "Min" values in the specification table, and any note about discoloration between 150 and 180 C; also, on the family page
  https://www.dwyeromega.com/en-us/miniature-thermocouple-connectors/p/SMPW-SMP-HMP-HMPW , the SMPW (glass-filled nylon)
  temperature range and whether the 220 C figure is an "ambient" or a short-term rating.
- **medium** Chemours Viton technical information (viton.com returns 403 to curl): the Viton selection guide or technical
  bulletin that gives the continuous service temperature of standard Viton A/B/GF compounds and the service life in hours
  at elevated temperature (e.g. at 204, 232, 260, 288 and 316 C), with its page. Start from https://www.viton.com/en/products
  and its "Technical Information" downloads. Parker ORD 5700 (read in full) already gives 204 C for FKM; this is a cross-check.
- RESOLVED 05:44 UTC by Run 10's main thread (lab-browser-values.md): the Omega SMPW-K-F item above; cited as Omega_SMPWKF_page in part_ratings_compiled.csv.
- **low** INFICON CF viewport datasheet, https://www.inficon.com/media/5562/download/Datasheet_DN16-DN160CF_en-us.pdf
  (JavaScript cookie challenge to curl, 2026-12-11). Needed as a third maker's cross-check for G17: the bakeout temperature
  of the Kodial (borosilicate) CF viewports and any maximum heating or cooling rate, with the page.
- **low** Vacgen Kodial zero-length viewport datasheet, https://vacgen.com/mpattachments/file/viewonline/id/1504/product_id/800
  (403). Same two values (maximum temperature for CF Kodial viewports, heating rate), cross-check only.
- **SCHOTT Technical Glasses, Physical and Technical Properties (brochure, 2020-04-14)**, https://www.schott.com/-/media/project/onex/shared/downloads/melting-and-hot-forming/390768-row-schott-technical-glasses-view-2020-04-14.pdf (secure.schott.com host not resolvable from the runner; www.schott.com returns 429). Needed: the glass 8250 row (Kovar-sealing borosilicate, closest SCHOTT match to the Kodial viewport glass): upper working temperature in the annealed condition for normal service (about 10^4 h) and extreme limit (about 10 h), and the thermal stress resistance R (K). Priority: high (Run 1 compares the 3.5 mm viewport window's thermal stress against it; neither the 8250 data sheet nor Corning's 7056 sheet gives a strength, delta-T or service-temperature figure). For materials_kodial_glass.csv. (fork B)
- **FKM (Viton) physical properties: density, thermal conductivity, specific heat**. Candidate maker sources: Parker compound data sheet for V0747-75 (FKM 75, the usual KF centering-ring compound; parker.com returns 403) for specific gravity; Chemours/Viton technical information giving typical thermal conductivity (W/(m K)) and specific heat (J/(kg K)) of a Viton A or B compound (viton.com selection guide has neither). Priority: medium (Run 1 can use a generic elastomer value meanwhile, but O-ring temperature is the REQ-913 check). For materials_polymers.csv. (fork B)
- **Celanese (formerly DuPont) Delrin 100P NC010 maker data sheet** (density, modulus, HDT, CLTE, solid thermal conductivity), e.g. via https://www.materialdatacenter.com/ms/en/Delrin/DuPont/Delrin%C2%AE+100+NC010/6fc48544/791 (connection timed out from the runner). Priority: low (the 500P NC010 values from UL Prospector are in materials_polymers.csv). (fork B)
- **low** MDC Precision, Zero Profile 7056 Glass viewport, https://www.mdcprecision.com/products/zero-profile-7056-glass
  (the page builds its specification table in the browser; curl gets the description only, and the older part URLs
  such as /450000-... now return 404). Needed: the bakeout temperature and any heating-rate limit for the 4.5 in. CF
  (DN63CF) version, as a third maker's cross-check for G17.
- NOT FOUND 05:50 UTC by Run 10's main thread (lab-browser-values.md): the Chemours Viton hours-at-temperature table was not reachable on viton.com; third-party re-uploads are not used. Parker ORD 5700 Fig. 2-28 (parker_fkm_seal_life_fig2_28.csv) now gives FKM time at temperature instead.
- **ASM/MatWeb 6061-T6 page** (low; fork A, metals): https://asm.matweb.com/search/SpecificMaterial.asp?bassnum=MA6061t6 timed out from the runner. Needed: typical (not minimum) density, E, Poisson's ratio, yield and ultimate strength, thermal conductivity at 25 C (the commonly quoted 167 W/(m K)), specific heat, and mean CTE 20-100 C, to set against MIL-HDBK-5J and NIST values in materials_al6061t6.csv (which give k 152-154 W/(m K)).
- UPDATE 05:53 UTC: the Chemours selection guide PDF itself is reachable by curl at https://www.viton.com/en/-/media/files/viton/viton-selection-guide.pdf (C-11021, 9/19); its service limits are now in part_ratings_compiled.csv (Chemours_VitonSG). The Chemours item above is closed.
- **Heraeus, Quartz Glass for Optics - Data and Properties (data sheet HQS-SO-DS, Heraeus Quarzglas)**, the maker's own copy (only third-party mirrors were found; the LBL mirror returns 404). Needed: thermal conductivity of fused quartz at several temperatures up to 950-1000 C, mean specific heat over 0-100, 0-500 and 0-900 C, and the strain, annealing and softening points by grade family (Homosil/Herasil vs Suprasil). Priority: medium (cross-checks the three-point k(T) and the cp labels of the HBQ 100 sheet in materials_fused_quartz.csv). (fork B)
- **Total emissivity of fused quartz and of Kodial/7056 glass against temperature and thickness** (for the 1 in. preheat tube at up to 1000 C and the 3.5 mm viewport window): any open measured source (e.g. a NIST or NASA report, or Touloukian and DeWitt, Thermal Radiative Properties: Nonmetallic Solids, TPRC Data Series vol. 8, 1972, fused silica and borosilicate tables). Priority: medium (no row in materials_emissivity.csv yet; both glasses are semi-transparent below about 3-4 um, so a thickness-dependent or band model is needed). (fork B)
