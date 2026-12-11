# Needs full text or a browser fetch: thermal

Pages and papers the runner could not read, with the exact number needed. Priority: high (Run 1 needs it
for a limit), medium (a property where another source exists), low (cross-check only).

## Parent thread (part ratings)

- (resolved, see the RESOLVED 05:44 line below) **high** Omega (Dwyer Omega) SMPW-K-F product page, https://www.dwyeromega.com/en-us/miniature-thermocouple-connectors/SMPW-SMP-HMP-HMPW/p/SMPW-K-F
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
- NOT FOUND 07:27 UTC by Run 10's main thread: through the lab browser, schott.com showed a "temporarily unavailable" error page; the Internet Archive's only capture of the brochure (2024-07-18) is truncated at 1 MiB (no pages), twice. Try again in a later run.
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
- RESOLVED 06:30 UTC by Run 10's main thread: the INFICON CF-F datasheet above (downloaded through the lab Pi's browser). Specifications table, p. 2: bakeout 400 C for every size, maximum absolute pressure 2 bar (1.5 bar at 200 C, 1 bar at 400 C), DN 63 CF-F window 3.5 mm; no heating or cooling rate limit is stated. Cited as INFICON_CFF_DS in part_ratings_compiled.csv.
- NOT FOUND 06:25 UTC by Run 10's main thread: the Vacgen Kodial datasheet still returns 403, through the lab Pi too. MDC's Zero Profile 7056 page, rendered in the lab Pi's browser, gives no bakeout temperature or heating rate in its specification table, and its drawings and data sheets need an account (not signed in). Accu-Glass's general viewport precautions sheet (2022-02-01) was read instead and gives 250 C for Corning 7056 and 10 C/min; it is already cited as AccuGlass_VPprecautions.

## CNT forest properties (forest-properties helper, 2026-12-11)

Thermal conductivity and specific heat of the CNT forest for Run 1. Every number quoted below was seen only in an abstract
or in a citing thesis, so none is in a CSV. The runner reached the open theses and PMC papers now in
`forest_thermal_conductivity_compiled.csv`; these did not open (IOP and AIP return a Cloudflare challenge, OSTI full text
returns 403, MIT DSpace and Stanford SearchWorks show a human-verification page, OpenAlex and Semantic Scholar return 429).

- **high** Jakubinek, White, Li, Jayasinghe, Cho, Schulz and Shanov, Thermal and electrical conductivity of tall, vertically
  aligned carbon nanotube arrays, Carbon 48, 3947-3952 (2010), doi 10.1016/j.carbon.2010.06.063 (closed; not in Dalhousie's
  repository, which has only Jakubinek's 2010 APL composite paper). Needed: k of the mm-tall, low-density arrays and its
  temperature dependence, with array density and the method (steady state). Bougher's thesis (p. 35) cites it as 0.5-1.2 W/(m K)
  and Lin's thesis (p. 78) as about 1 W/(m K): the closest match to Run 1's forest, and the only candidate found for k(T).
- **high** Akoshima, Hata, Futaba, Mizuno, Baba and Yumura, Thermal Diffusivity of Single-Walled Carbon Nanotube Forest Measured
  by Laser Flash Method, Jpn. J. Appl. Phys. 48, 05EC07 (2009), doi 10.1143/JJAP.48.05EC07 (bronze OA on IOP, but
  iopscience.iop.org returns a Cloudflare challenge to the runner). Needed: alpha of super-growth SWCNT forests with their density,
  the laser-penetration correction, any temperature dependence. Bougher's thesis cites k of about 2 W/(m K).
- **high** Okamoto, Gunjishima, Inoue, Akoshima et al., Thermal and electrical conduction properties of vertically aligned carbon
  nanotubes produced by water-assisted chemical vapor deposition, Carbon 49, 294-298 (2011), doi 10.1016/j.carbon.2010.09.024
  (closed). Bougher's thesis cites 0.5-1.5 W/(m K) by laser flash; needed with density and temperature.
- **medium** Ivanov, Puretzky, Eres, Wang, Pan, Cui, Jin, Howe and Geohegan, Fast and highly anisotropic thermal transport through
  vertically aligned carbon nanotube arrays, Appl. Phys. Lett. 89, 223110 (2006), doi 10.1063/1.2397008 (closed; OSTI 938730
  has no full text). Needed: axial and lateral diffusivity (one of two anisotropy measurements on forests found, with
  Borca-Tasciuc 2005 below), density, height, temperature range.
- **medium** Borca-Tasciuc, Vafaei, Borca-Tasciuc, Wei, Vajtai and Ajayan, Anisotropic thermal diffusivity of aligned multiwall
  carbon nanotube arrays, J. Appl. Phys. 98, 054309 (2005), doi 10.1063/1.2034079 (closed; found in the reference list of
  PMC3757357). Needed: diffusivity along and across the tubes with the arrays' density and height, to test the agent's
  0.05 W/(m K) across-tube value.
- **low** Xie, Cai and Wang, Thermal diffusivity and conductivity of multiwalled carbon nanotube arrays, Phys. Lett. A 369,
  120-123 (2007), doi 10.1016/j.physleta.2007.02.079 (closed). Needed: the arrays' diffusivity with density, height and any
  temperature range, and whether the stated conductivity uses the forest or the tube density.
- **low** Zhang, Li, Zhang, Yao, Liu and Wang, Electrical and thermal properties of carbon nanotube bulk materials: experimental
  studies for the 328-958 K temperature range, Phys. Rev. B 75, 205407 (2007), doi 10.1103/physrevb.75.205407 (closed). A bulk
  CNT material, not a forest, but by its title it spans most of Run 1's 300-1200 K range; needed for the shape of k(T) only.
- **medium** Panzer, Duong, Okawa, Shiomi, Wardle, Maruyama and Goodson, Temperature-Dependent Phonon Conduction and Nanotube
  Engagement in Metalized Single Wall Carbon Nanotube Films, Nano Lett. 10, 2395-2400 (2010), doi 10.1021/nl100443x (closed).
  Needed: film k against temperature (the range above 300 K).
- **medium** Marconnet, Panzer and Goodson, Thermal conduction phenomena in carbon nanotubes and related nanostructured materials,
  Rev. Mod. Phys. 85, 1295-1326 (2013), doi 10.1103/RevModPhys.85.1295 (closed): the compiled figure of film k against volume
  fraction. Also Marconnet et al., ACS Nano 5, 4818 (2011), doi 10.1021/nn200847u (closed; MIT DSpace lists an author copy,
  hdl 1721.1/71651, but its API answers the file request with HTTP 405 and the web page with a human-verification page), which
  Bougher cites as 0.3-3.6 W/(m K) by IR microscopy.
- **medium** Hu, Padilla, Xu, Fisher and Goodson, 3-Omega Measurements of Vertically Oriented Carbon Nanotubes on Silicon,
  J. Heat Transfer 128, 1109 (2006), doi 10.1115/1.2352778. The Purdue e-Pubs record (docs.lib.purdue.edu/nanopub/5) links
  only to the publisher; its abstract gives 74-83 W/(m K) at 295-323 K including voids (a 13 um PECVD bamboo-type MWCNT array, per Lin's thesis, p. 78). Needed: the
  film density and whether the value is layer or tube based.
- **low** Panzer et al., J. Heat Transfer 130, 052401 (2008), doi 10.1115/1.2885159; Bauer et al., Appl. Phys. Lett. 105,
  151909 (2014), doi 10.1063/1.4898708; Shaikh, Li, Lafdi and Huie, Carbon 45, 2608-2613 (2007), doi 10.1016/j.carbon.2007.08.011;
  Yang et al., Phys. Rev. B 66, 165440 (2002), doi 10.1103/PhysRevB.66.165440; Zhao, Futaba, Yasuda, Akoshima et al., ACS Nano
  (2009), doi 10.1021/nn800648a (forest diffusivity against structure). All closed to the runner.
- **low** APL Materials 7, 020902 (2019), Vertically aligned carbon nanotube arrays as a thermal interface material,
  doi 10.1063/1.5083868 (gold OA, CC BY, but pubs.aip.org returns a Cloudflare challenge and the Internet Archive holds only
  the challenge page). A review with a compiled table of array conductivities.
- **low** Specific heat of CNTs or forests measured above 400 K in an open full text: none found on this run.
  graphite_cp_janaf.csv stands in; Park 2026's 1.254 J/(g K) at 25 C (DSC) is the only open forest measurement read.

## Forest emissivity (Run 10 emissivity fork)

- **high** Shimizu et al., Blackbody thermal radiator with vertically aligned carbon nanotube coating, Jpn. J. Appl. Phys. 53, 068004 (2014), doi 10.7567/JJAP.53.068004 (bronze OA per Unpaywall, but iopscience.iop.org answers the runner with a Cloudflare challenge, 2026-12-11). Needed: the measured emissivity (spectral and total) of the VACNT coating at the radiator's operating temperatures, with forest height, density and the temperature range, and the page and figure. This is the most likely open source of a forest emissivity above 100 C.
- **high** Oikawa et al., A compact high-emissivity variable-temperature blackbody furnace with carbon-nanotube coated bottom, SICE Annual Conference 2017, doi 10.23919/SICE.2017.8105729 (closed, IEEE). Needed: effective and material emissivity of the CNT-coated bottom against temperature (the furnace's range), with the coating's height and type.
- **medium** Fainchtein et al., Time-dependent near-blackbody thermal emission from pulsed laser irradiated vertically aligned carbon nanotube arrays, Phys. Rev. B 85, 125432 (2012), doi 10.1103/PhysRevB.85.125432 (closed; no arXiv copy found). Needed: any emissivity the paper derives for the VACNT array at high temperature, with the temperature and array height.
- **medium** Theocharous et al., The partial space qualification of a vertically aligned carbon nanotube coating on aluminium substrates for EO applications, Opt. Express 22, 7290 (2014), doi 10.1364/OE.22.007290 (gold OA, but opg.optica.org returns a captcha page to curl; NPL e-print 6188 has no full text). Needed: hemispherical reflectance or emissivity of the VACNT coating (UV to far IR), before and after thermal cycling or any heating, with coating height.
- **medium** Chunnilall, Lehman, Theocharous and Sanders, Infrared hemispherical reflectance of carbon nanotube mats and arrays in the 5-50 um wavelength region, Carbon 50, 5348 (2012), doi 10.1016/j.carbon.2012.07.014 (closed; NPL e-print 5610 has no full text). Needed: hemispherical reflectance of the VACNT arrays at 5-50 um with their heights; the 5-20 um band matters for emission at 750 C.
- **low** Mizuno et al. 2009 Supporting Information (PNAS 106, 6044), SI Fig. S1 (emissivity against forest height, 2-460 um) and Table S1: PMC's SI PDF sits behind a proof-of-work browser challenge and pnas.org returns 403. Needed: the height series values, to say how fast a forest becomes opaque. Update, integration pass 2026-12-11: an Internet Archive capture of 2018-04-11 of the pnas.org SI PDF was read (see references.md). Fig. S1 plots 2, 53, 118, 210 and 460 um forests over 5-12 um; a check read of the 2 um curve gives 0.968-0.987 (mean 0.974) and of the 53 um curve 0.981-0.987 (mean 0.984) (verification/check_mizuno2009_si.py). The five curves have not yet been extracted as dataset rows.
- **low** Yang et al., Experimental observation of an extremely dark material made by a low-density nanotube array, Nano Lett. 8, 446 (2008), doi 10.1021/nl072369t (closed). Needed: the visible reflectance spectra and the array's height and density (Run 1 quotes 0.045 % from the abstract only).
- **low** Wasik et al., Limitations of blackbody behavior of vertically aligned multi-walled carbon nanotubes arrays, Mater. Lett. (2014), doi 10.1016/j.matlet.2014.08.141 (closed). Needed: the measured reflectance or emissivity and what limits it (height, density, wavelength).
- **low** Wang et al., Visible and near-infrared radiative properties of vertically aligned multi-walled carbon nanotubes, Nanotechnology 20, 215704 (2009), doi 10.1088/0957-4484/20/21/215704 (bronze OA, IOP Cloudflare). Cross-check only: its samples appear to be those of Wang 2011 thesis Ch. 4, which is in the CSV.
- **low** Rana et al., Enhancement of reflectance of densified vertically aligned carbon nanotube forests, Carbon Letters 18, 67 (2016), doi 10.5714/CL.2016.18.067 (koreascience.or.kr gave an empty reply). Needed: reflectance of as-grown against densified forests, with densities (relevant to forest tops crushed by mechanical testing).
