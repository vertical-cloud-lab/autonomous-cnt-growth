# Full text read through the lab Pi (Run 3, gas-phase chemistry)

What the lab Pi route (a browser on BYU's network, 2026-12-11) could and could not reach for the
gas-phase chemistry run. Every page visit is in [`sources-pi.md`](sources-pi.md); digitized data are in
[`validation_data/`](validation_data/) (`*-pi.csv`, each with a commented header giving source, figure,
conditions, units and how the values were read). Summaries and short quotes below are my reading of the
papers, with page, figure and table references; nothing here replaces reading the paper.

**Access route key:** `byu-network` = full text read on the publisher's site through BYU's network;
`abstract-only` = the publisher's bot check (captcha) or a paywall stopped the visit, so nothing beyond
what is publicly indexed was read here; `captcha` notes which check.

## Summary of access

| Target | Paper | Route | Result |
|---|---|---|---|
| 1 | Meshot et al. 2009, ACS Nano 3, 2477 | pubs.acs.org | `byu-network` on the second visit (first visit: Cloudflare captcha, not solved); HTML full text and figures; PDF link behind a captcha |
| 2 | Plata et al. 2010, ACS Nano 4, 7185 | pubs.acs.org | `byu-network` (HTML full text and figures; SI read in the embedded figshare viewer; "Open PDF" hit a captcha) |
| 2 | Plata et al. 2009, Environ. Sci. Technol. 43, 8367 | pubs.acs.org | `byu-network` (HTML full text; inline figures at 200% zoom because "View Large" hit a captcha; SI read in the embedded viewer) |
| 3c | Norinaga, Janardhanan, Deutschmann 2008, Int. J. Chem. Kinet. 40, 199 | onlinelibrary.wiley.com | `byu-network` (full text in Wiley's reader; the PDF download link hit a captcha) |
| 3a | Norinaga & Deutschmann 2007, Ind. Eng. Chem. Res. 46, 3547 | pubs.acs.org; figshare | `byu-network` (HTML full text; inline figures because "View Large" hit a captcha; 50-page SI read in the viewer and downloaded from figshare to the runner's temporary folder) |
| 3 | Mechanism files, detchem.com v1.0 (2005) | detchem.com | open site (plain fetch and through the tunnel); CHEMKIN, DETCHEM and thermo files downloaded to the runner's temporary folder; no license text |
| 3b | Norinaga et al. 2009, J. Anal. Appl. Pyrolysis 86, 148 | sciencedirect.com | `abstract-only` (Cloudflare captcha, not solved) |
| 5 | Ruiz et al. 2007, J. Anal. Appl. Pyrolysis 79, 244 | sciencedirect.com | `abstract-only` (captcha, not solved) |
| 5 | Kunugi, Sakai, Soma, Sasaki 1969, Ind. Eng. Chem. Fundam. 8, 374 | pubs.acs.org | `abstract-only` plus the first-page preview (captcha on the first visit, not solved; page loaded on return; PDF not tried) |
| 4 | Google Scholar, three queries | scholar.google.com | captcha on the home page before any query (reCAPTCHA, not solved) |

---

## Norinaga, Janardhanan and Deutschmann 2008 (target 3, second paper)

K. Norinaga, V. M. Janardhanan, O. Deutschmann, "Detailed chemical kinetic modeling of pyrolysis of
ethylene, acetylene, and propylene at 1073-1373 K with a plug-flow reactor model," *Int. J. Chem.
Kinet.* **40** (2008) 199-208. [doi:10.1002/kin.20302](https://doi.org/10.1002/kin.20302)

**Access:** `byu-network`. Article page showed "Full Access" through BYU's Harold B. Lee Library; read
all 10 pages in Wiley's online reader (screenshots). The reader's PDF download went to a Cloudflare
check, so no PDF was saved.

**Why it matters for Run 3:** it is the temperature-varying validation of the Norinaga-Deutschmann
mechanism (the 2007 Ind. Eng. Chem. Res. mechanism, target 3) for pure ethylene at 8 kPa from 1073 to
1373 K with a measured axial temperature profile, which is close to the hot-zone conditions of the CNT
instrument. It gives the experimental data (Fig. 5) and the temperature profiles (Fig. 2) needed to
re-run the same validation in Cantera before trusting the mechanism on our temperature profile.

**Mechanism (pp. 200-202):**
- 227 species and 827 elementary reactions, 798 of them reversible; "No adjustments were made to the
  kinetic parameters of any chemical reaction" (p. 201). 33 reactions have third-body efficiencies, 31
  of them with Troe falloff parameters (p. 201).
- The mechanism, reaction references, thermodynamic data and species abbreviations "are given in the
  previous work [8] and can also be downloaded (www.detchem.com)" (p. 201), where [8] is Norinaga and
  Deutschmann, Ind. Eng. Chem. Res. 2007, 46, 3547.
- PAH growth chemistry is taken from Richter and Howard's flame model, "applicable only at high
  temperature" (p. 206); HACA only.
- Pressure dependence was checked in [8] at 1173 K and 2-15 kPa (p. 201).

**Model (p. 202):** DETCHEM-PLUG (one-dimensional, steady, ideal gas) with the measured temperature
profile imposed (energy equation not solved), LIMEX solver; no surface reactions. A 2-D
DETCHEM-CHANNEL check found the gas temperature almost uniform radially (pp. 202-203). Pathway analysis
used HOMREA.

**Experiment (pp. 200-201, Fig. 1):**
- Vertical flow reactor, 440 mm long; alumina deposition space 22 mm i.d. x 40 mm with a cordierite
  channel insert (400 channels per square inch); 8 mm i.d. inlet and outlet tubes joined by conical
  nozzles. Idealized for the model as a 9.7 mm i.d. tube with a 92 mm deposition space beginning at
  174 mm (Fig. 1, right).
- Pure source gas (ethylene, acetylene or propylene from Air Liquide), "maintained at 8 kPa without
  inert diluent gas" (p. 201); flow set so the space time in the isothermal zone was 0.5 s; inlet
  velocity 0.05 m/s in the model (Fig. 4 caption).
- Isothermal-zone temperature 1073-1373 K (seven settings, 50 K apart). Temperature profiles measured
  with a type K thermocouple moved axially **under argon flow** (p. 201), not under the reacting gas.
- Analysis at the outlet: on-line GC (Siemens Sichromat 3, Porapak N, TCD) for H2 and C1-C4; liquids in
  two cold traps at 195 K, GC-FID (CP-Sil 8 CB). Stated uncertainties: +-9% gaseous species, +-28%
  major condensing products, +-32% minor condensing products (p. 201).
- Conversion of the source hydrocarbon to solid carbon is "a few percent (C1 base) for ethylene and
  propylene" and several percent for acetylene (p. 201).

**Results relevant to ethylene (pp. 203-206, Figs. 3-5, 8):**
- Fig. 3: up to 0.12 m (wall about 1120 K) the velocity rises only from heating; beyond it ethylene's
  velocity rises further from decomposition (computed C2H4 peak about 0.24 m/s at 1273 K).
- Fig. 4a (computed, 1273 K): products form from about 0.12 m on; little change beyond 0.3 m because
  the gas cools.
- Fig. 5 (digitized, see below): major products versus isothermal-zone temperature. Major species agree
  well, but "1,3-butadine for ethylene pyrolysis and vinylacetylene ... are overpredicted by factors of
  3-4" (p. 204, their spelling).
- Fig. 8: minor ethylene products (propene, propyne, allene, vinylacetylene, styrene, toluene,
  phenylacetylene, indene, naphthalene, acenaphthylene, biphenyl), not digitized. Styrene overpredicted
  about 3-fold at low temperature; biphenyl overpredicted about 40-fold at lower temperature (p. 205).
- Larger PAHs: underpredicted by 2-5 orders of magnitude at low temperatures, better above 1323 K
  (p. 206). Ethylene PAH figures are in the Supporting Information (p. 205 footnote).
- Benzene in ethylene pyrolysis comes mainly from 1,3-cyclohexadiene dehydrogenation (82% at 1073 K,
  34% at 1373 K), with C3+C3 and C4+C2 routes growing with temperature (p. 207).

**Data extracted:**
- [`validation_data/norinaga2008-fig5-ethylene-8kPa-pi.csv`](validation_data/norinaga2008-fig5-ethylene-8kPa-pi.csv):
  measured outlet mole fractions of C2H4, H2, C2H2, CH4, C6H6, 1,3-C4H6 and C4H4 at 1073-1373 K
  (reading uncertainty about +-5%, +-15-20% where markers overlap). For example, C2H4 falls from 0.95
  (1073 K) to 0.71 (1173 K), 0.26 (1273 K) and 0.055 (1373 K); H2 rises from 0.037 to 0.20, 0.54 and
  0.70; C2H2 reaches 0.031 at 1173 K and 0.14 at 1323-1373 K; CH4 0.022 at 1173 K and 0.08-0.09 above
  1273 K; benzene 0.010 at 1173 K and about 0.04 above 1273 K.
- [`validation_data/norinaga2008-fig2-temperature-profiles-pi.csv`](validation_data/norinaga2008-fig2-temperature-profiles-pi.csv):
  the seven measured axial temperature profiles (21 positions, 0 to 0.44 m), which are the inputs needed
  to repeat the plug-flow validation.

**Cautions:** the mole fractions are of the outlet gas after the cool-down section; the temperature
profiles were measured under argon and are the wall-or-gas thermocouple readings, not reacting-gas
temperatures; the plateau (quasi-isothermal) zone is about 0.15-0.29 m, longer than the 40 mm
deposition space alone.

---

## Meshot et al. 2009 (target 1)

E. R. Meshot, D. L. Plata, S. Tawfick, Y. Zhang, E. A. Verploegen, A. J. Hart, "Engineering vertically
aligned carbon nanotube growth by decoupled thermal treatment of precursor and catalyst," *ACS Nano*
**3** (2009) 2477-2486. [doi:10.1021/nn900446a](https://doi.org/10.1021/nn900446a)

**Access:** `byu-network`. The first visit (05:29 UTC) hit a Cloudflare checkbox and was abandoned; a
second visit at 05:50 loaded the article ("Subscribed", Brigham Young Univ) with no challenge. Read the
HTML full text and the "View Large" figures from screenshots. The PDF link was not tried for this paper
(it hit a captcha for Plata 2010 on the same site). The Supporting Information is described in the
article as SAXS fitting, I-q plots and TEM diameter statistics only, with no gas-phase data, so it was
not opened.

**Why it matters for Run 3:** this is the decoupled preheat experiment behind Q-S5. Its gas composition
data (Fig. 2) and growth kinetics versus preheat temperature (Fig. 8) are the closest published
validation targets for a "preheat, then cool, then grow" chemistry model.

**Reactor and conditions (pp. 2478 and Methods):**
- Custom atmospheric-pressure cold-wall reactor (SabreTube, Absolute Nano): substrate on a resistively
  heated Si platform at Ts (heats at about 200 C/s), forest height by laser displacement sensor
  (Keyence LK-G152), "Reactions were performed at atmospheric pressure."
- Preheater: "a heated quartz pipe (4 mm i.d.) that is maintained at temperature Tp", wrapped with a
  resistively heated coil, "~70 mm long heated zone", Tp measured "by a thermocouple placed halfway along
  the length of the coil" (Methods). "The residence time of the reactant mixture in the heated pipe is
  less than 0.1 s, and the gas cools to ambient (room) temperature before entering the reaction chamber"
  (p. 2478); chamber quartz wall at most 70 C.
- Matrix: Ts = 675, 725, 775, 825, 875 C; Tp = 900, 950, 980, 1000, 1020, 1040, 1070, 1120 C (Methods).
- Catalyst: 1/10 nm Fe/Al2O3 by e-beam evaporation on Si(100) with 100 nm thermal SiO2; 1 cm2 pieces.
- Sequence: He flush 10 min; 310/300 sccm H2/He for 2 min; substrate heated to Ts for 2 min (anneal);
  then 120/310/180 sccm C2H4/H2/He for the whole growth; gas always passes the preheater, which is at
  Tp before the substrate is heated.
- My estimate, not the paper's: 610 sccm through a 4 mm x 70 mm zone (0.88 cm3) at 1020 C and 1 atm gives
  about 0.02 s at temperature, consistent with "less than 0.1 s".
- Online RGA: Pfeiffer OmniStar GSD 301 on the chamber exhaust through a stainless capillary.

**Gas composition after the preheater (Fig. 2, p. 2478):**
- No kinetic mechanism, software or gas-phase model is used in this paper; the composition is measured.
- Fig. 2a: in-situ RGA of the exhaust for Ts/Tp = 25/25, 25/1020 and 825/1020 C, C2H4/H2 = 0.2/0.5 atm
  with He, ion current normalized to mass 4 (digitized). Thermal treatment raises masses 15-16 (CH4) by
  about 4x and 60x, and brings up 30, 39-42, 50-54 and 78 (C2H6, C3, C4, benzene fragments); 825 C at the
  substrate raises several of them a further 1.5-3x, although the text says the composition "is
  indifferent to Ts when the gas is thermally treated at Tp".
- Fig. 2b: "a thermally treated gas mixture of C2H4/H2 = 0.2/0.8 atm, analyzed ex situ by GC-MS and
  GC-FID" at about Tp = 1020 C, from Plata et al. (their ref. 45, the same group's gas analysis; Methods
  describe foam filters for PAHs plus a canister for gases, GC-MS, GC-FID and GC-TCD). Digitized: ethylene
  0.25 atm untreated vs 0.19 atm treated; CH4 0.018, C2H6 0.0098, 1,3-butadiene 0.0037, benzene 0.0015,
  propene 5.8e-4, propyne 4.6e-4, pentane 2.8e-4, vinylacetylene 1.5e-4, 1,2-butadiene 4.2e-5,
  1,3-butadiyne 3.3e-5, "1,3-CPD" 1.8e-5 atm, then PAHs from naphthalene 3.2e-7 atm down to about 1e-9
  to 1e-10 atm for 3-4 ring PAHs. **Acetylene is not plotted.**
- The text calls this "a highly polydisperse atmosphere" and says one or more species is "responsible
  for enhanced growth rates" without identifying it (p. 2478).

**Growth versus preheat temperature (Figs. 7-8, Table 1, pp. 2481-2483):**
- Growth rate rises with both Ts and Tp; lifetime falls with Tp above 950 C; terminal height peaks at
  intermediate Tp. "r_avg = 18.5 um/s at Ts/Tp = 875/1120 C, but here the terminal height is only
  0.5 mm, compared to nearly 4 mm at ... 825/1020 C".
- Catalyst lifetime "reaches a maximum at Tp = 950 C, but below this temperature, it drops severely
  again".
- Apparent activation energies from Arrhenius fits over Ts (Fig. 8d legend): 1.02, 1.28, 1.44 and
  1.88 eV/atom at Tp = 980, 1020, 1070 and 1120 C; "the synergy between Ts and Tp appears to only be
  activated at Ts = 775 C and above."
- Kinetics self-similar after normalization; neither diffusion-limited nor catalyst-decay models capture
  the abrupt termination (Fig. 7c).
- Diameter depends on Ts only (8.0 nm TEM at 675/1020, 10.5 nm at 875/1020); IG/ID rises with Ts and
  falls with Tp (2.3 at 825/900 vs 1.2 in a single-zone tube furnace at 775 C).

**Data extracted:**
- [`validation_data/meshot2009-fig8-kinetics-vs-Tp-pi.csv`](validation_data/meshot2009-fig8-kinetics-vs-Tp-pi.csv):
  average growth rate, terminal height and catalyst lifetime for 26 (Ts, Tp) pairs.
- [`validation_data/meshot2009-fig2b-preheater-species-pi.csv`](validation_data/meshot2009-fig2b-preheater-species-pi.csv):
  partial pressures of 21 species after the preheater (GC, Plata et al.).
- [`validation_data/meshot2009-fig2a-rga-pi.csv`](validation_data/meshot2009-fig2a-rga-pi.csv):
  RGA ion currents (normalized to mass 4) for 28 masses at three Ts/Tp settings.

**Cautions:** Tp is the coil thermocouple reading, not the gas temperature; the gas may not reach Tp in
0.02-0.1 s in a 4 mm pipe. The GC data (Fig. 2b) were taken without He (0.2/0.8 atm) while growth used
120/310/180 sccm C2H4/H2/He, so species partial pressures in the growth runs differ. The Fig. 8 legend
says "T_P" for what are clearly the Ts series. The printed r_avg formula reduces to h_term/t_life, which
several plotted points do not satisfy (see the CSV header).

**Cross-check found later (Plata 2009, below):** the Fig. 2b species values match Plata et al. 2009 Fig. 1a
at Tp = 1040 C within about 5% for every species (CH4 0.0168 vs 0.018, C2H6 0.0098 vs 0.0098,
1,3-butadiene 0.0036 vs 0.0037, benzene 0.0015 vs 0.0015, CPD 1.77e-5 vs 1.8e-5 atm), so Meshot's
"approximately Tp = 1020 C" panel is the same measurement as Plata's 1040 C column. Use 1040 C (the
original paper's value) and the Plata 2009 file for it.

---

## Plata et al. 2010 (target 2, first paper)

D. L. Plata, E. R. Meshot, C. M. Reddy, A. J. Hart, P. M. Gschwend, "Multiple alkynes react with
ethylene to enhance carbon nanotube synthesis, suggesting a polymerization-like formation mechanism,"
*ACS Nano* **4** (2010) 7185-7192. [doi:10.1021/nn101842g](https://doi.org/10.1021/nn101842g)

**Access:** `byu-network`. Article page loaded with no challenge ("Subscribed", Brigham Young Univ);
HTML full text and "View Large" figures read from screenshots. "Open PDF" hit a Cloudflare captcha (not
solved). The Supporting Information PDF (nn101842g_si_001.pdf, 647 kB) was read page by page in the
publisher's embedded figshare viewer on the article page; it was not downloaded.

**Why it matters for Run 3:** it names the species that matter. It ties growth rate to methane, benzene,
vinylacetylene and propyne made in the preheater (Fig. 2), then delivers candidates directly, without
preheating, to see which ones actually speed growth (Fig. 3). Its SI tables give effluent VOC and PAH
values with and without the preheater.

**Reactor and conditions (Methods; SI Fig. S4):**
- Same group and same type of cold-wall reactor as Meshot 2009. Gases premixed, passed through a
  "resistively heated quartz preheater tube (4 x 300 mm (i.d. x length))", cooled to room temperature,
  then into a quartz reactor tube (4.8 x 22.9 cm). Catalyst Fe (1 nm)/Al2O3 (10 nm) on Si (675 um)
  on a resistively heated Si platform at 725 C "except where noted", IR-controlled; height by a laser
  displacement sensor; reactor outer wall at most 70 C; online MS at 2 sccm.
- Preheater "on" at 1000 C or "off" at room temperature (21 C). Test gases (methane, ethane,
  1,3-butadiene, acetylene, propyne, 1-butyne, vinylacetylene, benzene) were added after the preheater
  with it off, replacing part of the He. Total flow 604 sccm except where noted.
- Typical program: He 1000 sccm for 8 min; He/H2 174/310 sccm for 4 min; then C2H4 120, H2 310, test gas
  plus He for the growth.
- Acetylene was filtered through a cryogenic Porasil-C column to remove acetone (below 1 ppmv by MS);
  the paper says this is the first acetylene-fed CNT study without acetone as a co-reactant.
- VOCs: stainless canisters downstream of the reactor tube, flushed for the whole growth and sealed just
  after it; GC-FID-TCD, detection limit about 0.1 ppmv; He and H2 by GC-TCD. PAHs: polyurethane foam
  filters, GC-MS.

**Species that correlated with growth (Fig. 2 and text):**
- Fig. 2 (C2H4/H2/He = 70/330/0 sccm, Tp 860-1040 C): growth rate is linear in methane, benzene and
  vinylacetylene partial pressures (R2 = 0.99, n = 4) and hyperbolic in propyne. Digitized in
  `plata2010-fig2-growth-vs-species-pi.csv`.
- Direct delivery without preheating (Fig. 3): acetylene and propyne at 9.8e-3 atm both gave 4.1 um/s,
  above the 2.9 um/s with the preheater on; vinylacetylene at 3.0e-3 atm gave 3.1 um/s; 1,3-butadiene
  gave 1.1 um/s; at 3.3e-4 atm vinylacetylene gave 0.9 and 1-butyne 0.6 um/s.
- Benzene at 3.3e-4 atm "did not enhance CNT formation (0.4 um s-1)"; methane gave 0.7 and 0.4 um/s at
  9.8e-3 and 3.3e-4 atm. The authors conclude benzene and methane are correlated with growth rate but not
  reactants: "they where synthesized in concert or sequence with another critical component".
- On an equal-carbon-mass basis (5.5 +/- 0.4 ug C per sccm): vinylacetylene > acetylene > propyne >
  1,3-butadiene > methane (Fig. 3c).
- Fig. 6 (acetone-free acetylene at 1.0e-3 atm, total 604 sccm): growth rate rises with C2H4 partial
  pressure (H2 fixed at 0.51 atm); catalyst lifetime depends strongly on H2 partial pressure (C2H4 fixed
  at 0.20 atm). Not digitized.

**Effluent with and without preheating (SI Tables S1-S2, typed into CSVs):**
- With the preheater on (1000 C), the effluent holds 3.7e-3 atm methane, 1.7e-2 ethane, 3.6e-3
  1,3-butadiene, 7.1e-4 propene, 3.1e-4 benzene, 2.7e-4 vinylacetylene, 1.7e-4 propyne (atm).
- With it off, methane falls to 6.7e-5 and 1,3-butadiene to 8.4e-5 atm, but ethane stays high (8.8e-3
  atm). That points to ethane forming at the hot platform or entering with the feed, not in the preheater.
- Acetylene, ethylene, H2 and He are not tabulated.
- The main text's fold-changes do not all match the tables: it says fluoranthene and pyrene fell 60-
  and 40-fold, but the table gives 6- and 5-fold. Use the tables.

**Data extracted:**
- [`validation_data/plata2010-fig2-growth-vs-species-pi.csv`](validation_data/plata2010-fig2-growth-vs-species-pi.csv)
- [`validation_data/plata2010-tableS1-voc-effluent-pi.csv`](validation_data/plata2010-tableS1-voc-effluent-pi.csv)
  (14 VOCs x 7 cases, with standard deviations)
- [`validation_data/plata2010-tableS2-pah-effluent-pi.csv`](validation_data/plata2010-tableS2-pah-effluent-pi.csv)

**Cautions:**
- The VOC values are reactor effluent (preheater plus the cold-wall reactor with its hot platform).
- In the vinylacetylene test-gas case the effluent shows only 4.3e-5 atm vinylacetylene against 3.0e-3
  atm delivered. Either the canister lost it or the platform consumed it; the paper does not say.
- The SI captions refer to "Figure 2a" for the test-gas growth curves, which are Fig. 3 in the published
  article.
- The Fig. 2 methane axis is split into two segments, and I assumed the right segment is linear.
- The Fig. 2 species values at 860-1040 C differ from Plata 2009 Fig. 1a at the same Tp by up to 3-4
  times (methane at 860 C: 3.9e-3 here vs 1.1e-3 in 2009; vinylacetylene is 2-4 times lower here). The
  growth rates are identical, so the species values come from a different measurement or a different
  sampling point. Use Plata 2009 for the preheater output.

---

## Plata et al. 2009 (target 2, second paper)

D. L. Plata, A. J. Hart, C. M. Reddy, P. M. Gschwend, "Early evaluation of potential environmental
impacts of carbon nanotube synthesis by chemical vapor deposition," *Environ. Sci. Technol.* **43**
(2009) 8367-8373. [doi:10.1021/es901626p](https://doi.org/10.1021/es901626p)

**Access:** `byu-network`. Article page loaded with no challenge ("Subscribed", Brigham Young Univ);
HTML full text read from screenshots. Figure 1's "View Large" hit a Cloudflare captcha (not solved), so
the inline figures were read at 200% browser zoom instead. The 13-page SI was read in the embedded
figshare viewer and not downloaded.

**Why it matters for Run 3:** this is the measured preheater output (the "B" sampling point, before the
catalyst) for C2H4/H2 = 70/330 sccm at five preheater temperatures. It is the original source of
Meshot 2009 Fig. 2b, and it also gives how much carbon the preheater tube itself takes out.

**Reactor and conditions (Experimental Methods; SI Section S1 and Fig. S1):**
- Quartz preheater tube "4 mm i.d. x 300 mm long, 75 mm heated zone". "The transit time of the gas
  through the heated zone was roughly 130 ms", and heat transfer analysis gave "roughly 30 ms" to reach
  the target temperature. SI Fig. S1: tau_res,tube = 0.6 s and tau_res,coil zone = 140 ms.
- Those residence times equal the room-temperature volumetric flow (400 sccm through 0.94 cm3). At
  1000 C the gas expands about 4.3 times, so the hot residence time is about 30-35 ms. That is my
  arithmetic, not the paper's, and Run 3 should check which basis it uses.
- Gas then cooled to room temperature and delivered to a quartz reactor tube (4.8 cm i.d. x 22.9 cm,
  tau_res,tube = 62 s; platform about 4-5 cm). Catalyst Fe (1.2 nm)/Al2O3 (10 nm) on Si (600 um) on a
  resistively heated Si platform; the substrate temperature is not stated.
- Preheater tubes were "precombusted before each experiment".
- Program: He 2000 sccm for 8 min; He/H2 70/330 sccm for 4 min (substrate on after 2 min); then
  C2H4/H2 = 70/330 sccm, no He.
- Sampling points (SI Fig. S1): VOCs at B (after the preheater, before the reactor), PAHs at C (reactor
  exit). "VOCs were not retained on the reactor walls, and comparisons at sampling points B and C did
  not show distinct differences."
- The Fig. 1 caption instead says "content of the gas leaving the reactor tube"; the SI is more specific.
- 300 mL stainless canisters (about 45 s integrated sample), GC-FID (HayeSep-Q), GC-MS, GC-TCD for H2,
  He and CO2. Acetylene could not be quantified: "the large quantity of ethene in our samples inhibited
  the quantification of ethyne".

**Species and concentrations versus preheater temperature (Fig. 1a, digitized):**
- Five temperature columns (21, 690, 860, 920 and 1040 C) with 14 species, in
  `plata2009-fig1a-voc-vs-Tp-pi.csv`.
- At 690 C: ethane 8.7e-3, 1,3-butadiene 1.35e-3, methane 5.9e-4, benzene 4.8e-5 atm.
- At 1040 C: methane 1.68e-2, ethane 9.8e-3, 1,3-butadiene 3.6e-3, benzene 1.5e-3, propene 5.5e-4,
  propyne 4.6e-4, pentane 2.8e-4, vinylacetylene 1.4e-4, CPD 1.8e-5 atm.
- Ethylene falls only from the 0.175 atm feed to about 0.18-0.19 atm, which is within reading error;
  H2 stays about 0.78-0.80 atm.
- Calibration checks against the six values quoted in the text all agree within 4%.
- Text: "Relatively small increases in the preheater temperature led to order-of-magnitude increases"
  in methane, benzene, propyne and pentane; ethane and the butadienes were less sensitive.
- Fig. 1b (Tp = 920 C, pH2 = 0, 0.5 and 0.8 atm) plots each species' partial pressure divided by
  ethene's. Digitized in `plata2009-fig1b-voc-vs-pH2-920C-pi.csv`.
  - Its 0.8 atm column times pC2H4 = 0.171 atm reproduces the Fig. 1a 920 C values within 1%.
  - With no H2 fed, the preheater makes its own (H2/C2H4 about 6.7e-3), and most products are 4-20
    times lower than at 0.5 atm H2. Methane is 17 times lower (9.5e-4 vs 1.6e-2) and propyne 18 times
    lower.
  - From 0.5 to 0.8 atm H2, methane (2x) and ethane (1.8x) rise. 1,3-butadiene, propene, propyne and
    vinylacetylene fall 15-30%, and benzene is unchanged (2.0e-3).
  - All of these are ratios to ethene.
  - Text: "Ethane and methane abundance relative to ethene increased with pH2, while all the other VOCs
    showed a maximum presence at mid pH2." The flows for this series are not given.
  - Terminal heights were 230, 1300 and 1950 um at pH2 = 0, 0.5 and 0.8 atm. The 1950 um at 920 C and
    0.8 atm differs from the 3.6 mm in Fig. 2c at the same nominal condition, so run-to-run spread
    in terminal height is large.

**Growth (Fig. 2, digitized):**
- Growth rate: 0.10, 0.17, 0.30, 0.55 and 0.52 mm/min at Tp = 860, 920, 970, 1040 and 1200 C.
- Terminal height: 0.81, 3.6, 1.5, 0.52 and 0.52 mm at the same temperatures.
- Text: growth rate correlated with methane, benzene and 1-buten-3-yne (r = 0.99, n = 3); terminal
  height correlated with ethane (r = 0.97, n = 3).

**Carbon left in the preheater (SI Tables S2-S3):**
- Solid carbon deposits: 0.22, 1.9, 4.0 and 2.6 mg C per g C fed at 860, 920, 970 and 1040 C (pH2 =
  0.8 atm).
- At 920 C: 3.2, 3.6 and 1.9 mg per g at pH2 = 0, 0.5 and 0.8 atm.
- At most 0.4% of the feed carbon, deposited only in the heated zone.

**Data extracted:**
- [`validation_data/plata2009-fig1a-voc-vs-Tp-pi.csv`](validation_data/plata2009-fig1a-voc-vs-Tp-pi.csv)
- [`validation_data/plata2009-fig1b-voc-vs-pH2-920C-pi.csv`](validation_data/plata2009-fig1b-voc-vs-pH2-920C-pi.csv)
- [`validation_data/plata2009-fig2-growth-vs-Tp-pi.csv`](validation_data/plata2009-fig2-growth-vs-Tp-pi.csv)
- [`validation_data/plata2009-tableS2-S3-preheater-carbon-pi.csv`](validation_data/plata2009-tableS2-S3-preheater-carbon-pi.csv)

**Cautions:**
- Tp is the preheater set point; the gas temperature profile is not reported.
- The 860 C benzene value is tentative because its marker overlaps another.
- No acetylene data.
- The abstract's "up to 36000 ppmv" conflicts with the 3600 ppmv in the text and figure.
- The paper gives no kinetic model or mechanism.

---

## Norinaga & Deutschmann 2007 (target 3, first paper) and the mechanism files

K. Norinaga, O. Deutschmann, "Detailed kinetic modeling of gas-phase reactions in the chemical vapor
deposition of carbon from light hydrocarbons," *Ind. Eng. Chem. Res.* **46** (2007) 3547-3557.
[doi:10.1021/ie061207p](https://doi.org/10.1021/ie061207p)

**Access:** `byu-network`. Article page loaded with no challenge ("Subscribed", Brigham Young Univ);
HTML full text read from screenshots. Figure 1's "View Large" hit a Cloudflare captcha (not solved), so
the figures were read inline at 100-200% zoom.

The 50-page Supporting Information was read in the embedded figshare viewer. It was then downloaded
with curl through the tunnel from the viewer's own download link
(`https://ndownloader.figstatic.com/files/4706962`) to the runner's temporary folder only, not the repo:
- file `ie061207p_si_001.pdf`, 513,233 bytes, 50 pages, sha256 starts `31ecec018c4683c9`;
- PDF metadata: made 2007-02-16 from a Word file;
- no license or copyright text inside the file.

**Experiment (Section 2.1, from the authors' earlier database, their ref. 37):**
- Vertical flow reactor at 900 C, 2-15 kPa, residence times up to 1.6 s.
- "No inert diluent gas was used", so the pressure is the hydrocarbon partial pressure.
- "A 4-cm-long isothermal zone was located at the center of the reactor (total length of 44 cm)",
  holding a cordierite honeycomb (400 channels per square inch).
- On-line and off-line GC. Uncertainties: +/-9% (gases), +/-28% (major condensing products),
  +/-32% (minor condensing products, mainly PAHs).
- Model inputs (Table 1): ethylene 0.994 C2H4 + 0.002 CH4 + 0.004 C2H6. Acetylene 0.980 C2H2 +
  0.002 CH4 + 0.018 acetone, because acetylene cylinders carry acetone (measured 2% by GC/MS).
- "the calculation always led to incorrect predictions if pure (100%) hydrocarbons were used as the
  input"; trace impurities start the chemistry.

**Model (Sections 2.2-2.3):**
- Mechanism: 227 species and 827 reactions (798 reversible), built from Wang & Frenklach / Appel et
  al., Marinov, Hidaka, Tsang and Richter (PAHs up to coronene). It includes acetone reactions for the
  acetylene feed. NASA polynomial thermo.
- Computed with HOMREA, isobaric and isothermal. DETCHEM-PLUG with the measured axial temperature
  profile gave "almost the same outputs", so pre- and post-reactions outside the hot zone were
  neglected.

**Results that matter for Run 3:**
- Ethylene at 8 kPa (Fig. 1): the model predicts ethylene consumption and the formation of H2,
  acetylene and methane. It overpredicts 1,3-butadiene at all residence times and benzene slightly at
  short ones.
- Rate analysis at 0.5 s (Fig. 2): ethylene is consumed mainly by H abstraction (C2H4 + H -> C2H3 + H2,
  44%) and vinyl addition to 1,3-butadiene (C2H4 + C2H3 -> 1,3-C4H6 + H, 31%).
- Acetylene comes mainly from vinylacetylene decomposition (C4H4 -> 2 C2H2, 40%) and C2H3 + M (16%).
- Methane comes mainly from CH3 + H2 (31%) and CH3 + C2H4 (25%).
- Benzene comes mainly from 1,3-cyclohexadiene (52%), which comes from 1,3-C4H6 + C2H3.
- Sensitivity (Fig. 7): ethylene consumption is most sensitive to E07 (C2H4 + H) and E08 (C2H4 + C2H3).
- Pressure (Fig. 8, 2-15 kPa): the trends are captured. Acetylene "is maximal at 8 kPa at longer
  residence times" and is consumed faster at 15 kPa.
- Acetylene feed (Section 3.2): consumption is well predicted; vinylacetylene is "significantly
  overpredicted".

**Data extracted (experimental symbols only, not the model lines):**
- [`validation_data/norinaga2007-fig1-ethylene-900C-8kPa-pi.csv`](validation_data/norinaga2007-fig1-ethylene-900C-8kPa-pi.csv):
  C2H4, H2, C2H2, CH4, 1,3-C4H6 and C6H6 at 0.24, 0.48, 0.71 and 0.95 s. For example, C2H4 falls from
  0.82 to 0.56, H2 rises from 0.11 to 0.27, C2H2 rises from 0.024 to 0.051, and CH4 from 0.017 to
  0.060.
- [`validation_data/norinaga2007-fig8-ethylene-900C-pressure-pi.csv`](validation_data/norinaga2007-fig8-ethylene-900C-pressure-pi.csv):
  the same six species at 2, 4, 8 and 15 kPa (96 points). The 8 kPa points agree with Fig. 1 within 4%.
- [`validation_data/norinaga2007-fig3-acetylene-900C-8kPa-pi.csv`](validation_data/norinaga2007-fig3-acetylene-900C-8kPa-pi.csv):
  acetylene feed (modeled as 0.980 C2H2 + 0.018 acetone + 0.002 CH4) at 0.27-1.18 s.
  - C2H2 falls from 0.83 to 0.61.
  - H2 rises from 0.072 to 0.23, benzene from 0.024 to 0.086, and CH4 from 0.0068 to 0.024.
  - Vinylacetylene stays at 0.014-0.021, and C2H4 rises from 0.0044 to 0.013.
- [`validation_data/norinaga2007-figS6-ethylene-minor-species-8kPa-pi.csv`](validation_data/norinaga2007-figS6-ethylene-minor-species-8kPa-pi.csv):
  vinylacetylene (1.3-1.7e-3), propylene (2.5-5.0e-3), propyne (2.4-3.1e-3) and allene (about 6e-4),
  plus toluene, phenylacetylene, xylenes plus ethylbenzene, styrene, naphthalene, indene, biphenyl and
  acenaphthylene (48 points).
- Comparison with Norinaga 2008 Fig. 5 at 1173 K and a 0.5 s space time (both 8 kPa pure ethylene, 900 C):
  - Ethylene agrees: 0.704 here at 0.48 s against 0.707 in 2008.
  - The products do not: H2 0.176 vs 0.200, C2H2 0.042 vs 0.031, CH4 0.034 vs 0.022, benzene 0.0062
    vs 0.0099.
  - The two papers define time differently (effective residence time in a 4 cm isothermal zone here,
    space time with the measured profile in 2008). Do not merge the two sets without that context.

**Where the mechanism is, and which version:**
1. *SI Table S1-S3 (2007, the version validated in this paper).* Table S1 is the reaction mechanism
   (A in cm3 mol-1 s-1, Ea in kJ, numbered 1-827, with LOW/TROE lines). Table S2 lists the species and
   Table S3 gives NASA-7 thermo, as PDF text.
   - `pdftotext -layout` extracts it cleanly; 740 of the 827 reactions parse with a simple regex.
   - It is not a CHEMKIN file and would need converting.
   - It is ACS Supporting Information: use it for research, but do not commit the PDF or a verbatim
     copy of the table to this public repo without checking ACS's terms.
2. *detchem.com, version 1.0 (March 2005).* Page "Pyrolysis of ethylene, acetylene, and propylene in
   CVD of carbon"; reference Norinaga & Deutschmann, Proc. EUROCVD-15, Bochum, 2005; its header says
   "That is a first version that needs further improvements."
   - Three files (fetched at 05:46 by plain fetch; the thermo file fetched again at 06:18 through the
     tunnel with an identical sha256), kept in the runner's temporary folder:

     | File | Bytes | sha256 starts |
     |---|---|---|
     | `gm_C2H4_C2H2_C3H6_2005_chemkin.txt` | 66,249 | `947731dd` |
     | `gm_C2H4_C2H2_C3H6_2005_detchem.txt` | 64,808 | `5fd9ffc5` |
     | `td__C2H4_C2H2_C3H6_2005.txt` | 75,445 | `8a043785` |

   - The thermo file (NASA-7, CRLF line ends, 921 lines ending in `END`, 230 species records) has no
     link on the page. The "Thermodynamic data" tab shows it as text, and the file name sits in the
     page's embedded data. Its direct URL is
     `https://detchem.com/mechanisms/pyrolysis-of-ethylene-acetylene-and-propylene-in-cvd-of-carbon-10-march-2005/download/td__C2H4_C2H2_C3H6_2005.txt`
     (note the double underscore). The `www.` host answers with a 301 to the bare host.
   - First five lines:
     ```
     1-C6H12           T 5/83C   6H  12    0    0G   300.     4000.    1000.        1
      0.18663635E+02 0.20971451E-01-0.31082809E-05-0.68651618E-09 0.16023608E-12    2
     -0.13590895E+05-0.70915860E+02 0.19686203E+01 0.47656231E-01 0.66015373E-05    3
     -0.37148173E-07 0.16922463E-10-0.77118789E+04 0.20859230E+02-0.50138854E+04    4
     1CH2     CH2(S)    31287C   1H   2          G  0300.00   4000.00  1000.00      1
     ```
   - The page's "Export" dialog says "No guarantee is made that the data is complete or correct" and
     offers only a DETCHEM-format export. Its "Compact" or "Original" thermo option and its transport
     data are "generated from the master species database", so they are not part of the original
     mechanism. Nothing was exported.
   - No license or terms text anywhere on the page or in the files. The imprint names the provider
     (omegadot software & consulting GmbH) and says DETCHEM is a registered trademark of Olaf
     Deutschmann.

**The two versions differ, and the detchem CHEMKIN file has a units bug:**
- *Size.* detchem v1.0 has 230 species and 758 reactions; the 2007 SI has 227 species and 827
  reactions. The 2008 paper (above) uses the 227/827 version and points to detchem.com for it, but the
  site still serves v1.0.
- *Matching reactions.* Of the 740 SI reactions I could parse, 565 appear in the detchem
  DETCHEM-format file with identical A, n and Ea, and 50 have different parameters. Another 125 were
  not found by exact string; some are only reordered reactants.
- *Ethylene initiation differs.* C2H4 + C2H4 = C2H3 + C2H5 is A = 4.82e14, Ea = 299.33 kJ in the SI
  versus 5.01e14 and 270.72 kJ in detchem v1.0. That is a 29 kJ difference in an ethylene initiation
  step.
- *Other examples:* CH + H = C + H2 (1.5e14 vs 1.1e14), C3H6 = C2H2 + CH4 (1.8e12 vs 3.5e12), and
  C3H6 + C2H3 = AC3H5 + C2H4 (2.2 T^3.5 vs 1.0e12).
- *Units bug.* In the detchem CHEMKIN-format file, all 23 matched falloff reactions have k_inf
  A-factors 1e6 too large and LOW A-factors 1e6 too small compared with the DETCHEM-format file. Some
  LOW values also lack the "E" (for example `3.800+121`).
- The DETCHEM-format file agrees with the SI on these falloff entries, for example 3CH2 + H (+M):
  k_inf 2.5e16, LOW 3.2e27, TROE 0.68/78/1995/5590. So the CHEMKIN file is the outlier.
- The 664 other matched reactions agree exactly between the two detchem files.

**Recommendation for Run 3:** to reproduce the 2007/2008 papers, build the mechanism from the SI
tables (2007 version) rather than detchem v1.0. If v1.0 is used anyway, take the falloff parameters
from the DETCHEM-format file, not the CHEMKIN file, and say which version was used.

---

## Norinaga et al. 2009 (target 3, third paper)

K. Norinaga, V. M. Janardhanan, O. Deutschmann, et al., *J. Anal. Appl. Pyrolysis* **86** (2009) 148.
[doi:10.1016/j.jaap.2009.05.001](https://doi.org/10.1016/j.jaap.2009.05.001)

**Access:** `abstract-only`. ScienceDirect showed "Are you a robot?" with a Cloudflare checkbox at
05:30; not solved. Nothing was read through the Pi.

---

## Ruiz et al. 2007 and Kunugi et al. 1969 (target 5, if time allowed)

- M. P. Ruiz, A. Callejas, A. Millera, et al., "Soot formation from C2H2 and C2H4 pyrolysis at
  different temperatures," *J. Anal. Appl. Pyrolysis* **79** (2007) 244-251,
  [doi:10.1016/j.jaap.2006.10.012](https://doi.org/10.1016/j.jaap.2006.10.012).
  `abstract-only` (ScienceDirect captcha at 06:43, not solved).
- T. Kunugi, T. Sakai, K. Soma, Y. Sasaki, "Kinetics and mechanism of thermal reaction of ethylene,"
  *Ind. Eng. Chem. Fundam.* **8** (1969) 374-383,
  [doi:10.1021/i160031a002](https://doi.org/10.1021/i160031a002).
  - **Access:** `abstract-only`, plus the first page. The first visit (06:43) hit a Cloudflare checkbox,
    which was not clicked. Four minutes later the browser's Back button returned to the article page,
    which then loaded ("Subscribed", BYU).
  - Only the "Article PDF first page preview" (p. 374: abstract, Table I) could be read: "This content
    is only available via PDF", and the PDF was not tried.
  - Conditions: 703-854 C, atmospheric pressure, with and without N2 dilution.
  - Primary products: "hydrogen, ethane, acetylene, propylene, 1-butene, and 1,3-butadiene".
    Secondary: "methane, cycloolefins, and aromatics".
  - Mechanism: product ethane is the initiator, and butadiene slows H2, ethane and butadiene formation
    by trapping H atoms. Confirmed with added ethane and butadiene.
  - Global rate: ethylene disappearance is 3/2 order, "k = 10^11.72 exp(-49,600/RT), cc.^1/2 x
    (mole^1/2 sec.)^-1", which I read as cal/mol.
  - My extrapolation, not the paper's: at 1000 C and 0.2 atm C2H4 this gives a pseudo-first-order rate
    of about 2.2 s-1. A 30 ms hot residence would convert about 6% of the ethylene, consistent with the
    nearly unchanged ethylene in Plata 2009 Fig. 1a.
  - Use this only as an order-of-magnitude check above 854 C.
  - Table I gives the GC columns (molecular sieve 5A for H2, silica gel for C1-C2, and so on).
- DOIs from Crossref (plain fetch).

---

## Google Scholar (target 4)

The Scholar home page redirected to Google's "unusual traffic" page with a reCAPTCHA at 05:30, before
any query was typed. None of the three queries were run and no results were recorded. The helper's
OpenAlex, Semantic Scholar and Crossref searches have to stand in for Scholar in this run.
