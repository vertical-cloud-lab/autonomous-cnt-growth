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
| 3c | Norinaga, Janardhanan, Deutschmann 2008, Int. J. Chem. Kinet. 40, 199 | onlinelibrary.wiley.com | `byu-network` (full text in Wiley's reader; the PDF download link hit a captcha) |
| 3b | Norinaga et al. 2009, J. Anal. Appl. Pyrolysis 86, 148 | sciencedirect.com | `abstract-only` (Cloudflare captcha, not solved) |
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
