# What a C2H4/H2 preheat does to the feed: literature survey (Run 3, gas-phase chemistry)

Synthesis of the API and open-access pass (2026-12-11) plus the publisher full text read through the lab
Pi ([`pi-fulltext.md`](pi-fulltext.md)). Queries are in [`sources.md`](sources.md) and
[`sources-pi.md`](sources-pi.md), citations in [`references.bib`](references.bib), digitized data in
[`validation_data/`](validation_data/), mechanism candidates in [`mechanisms.md`](mechanisms.md).
Tags: **[full text, p. N]** = checked in the full text at that page; **[abstract-only]** = not checked
beyond the abstract or metadata; **[ours]** = our own calculation or inference, not a source's claim.

**Our regime.** C2H4/H2 (Ar or He), ppm H2O, 600-1000 C over a 200 mm heated zone of a 20.5 mm ID tube,
1 atm, 200-1200 sccm, so roughly 0.7-4 s at temperature, then a 10 mm gap to a 550-950 C substrate.

## 1. Measured data that can validate a plug-flow model

| Data set | Reactor and conditions | Gas-phase species measured | File |
|---|---|---|---|
| Plata 2009 thesis, Ch. 4 Fig. 3 (journal version: Plata et al. 2009 ES&T) | 4 mm ID quartz, 75 mm heated; wall (outside) 690-1040 C; C2H4/H2 70/330 sccm; 1 atm implied; cold transit 130 ms [full text, p. 152], about 30-35 ms when hot [ours] | H2, ethene, ethane, methane, propene, propyne, 1,3-butadiene, 1,2-butadiene, vinylacetylene, diacetylene, benzene, cyclopentadiene, C3-C5 alkanes; **no acetylene** (co-eluted, p. 153) | `plata2009_thesis_effluent.csv` |
| Plata 2009 thesis, Ch. 4 Fig. 5a | as above at 920 C, feed pH2 0, 0.5, 0.8 atm | major species | same file (F5 rows) |
| Plata 2009 thesis, Ch. 5 Table S1 (journal version: Plata et al. 2010 ACS Nano) | preheater 1000 C vs off, C2H4/H2/He 120/310/174 sccm, sampled after a 725 C substrate | C1-C4 and benzene; PAHs (Table S2) | same file (T5 rows) |
| Meshot et al. 2009 Fig. 2 (Pi) | 4 mm ID quartz preheater, about 1020 C, C2H4/H2 0.2/0.8 atm, under 0.1 s (reproduces Plata's data); in-line RGA | as Plata; RGA masses | `meshot2009-*-pi.csv` |
| Nessim 2009 thesis, Fig. 9.4 | 22 mm ID fused silica, three-zone furnace, 1 atm; preheat 710-770 C; C2H4/H2/Ar 150/400/200 sccm; sampled after a 475 C growth zone [full text, p. 200-208] | H2, Ar, ethylene, ethane, methane, benzene; propylene and 1,3-butadiene tentative | `nessim2009_thesis_effluent.csv` |
| Nakashio, Sakai, Haraguchi 1972 | annular alumina reactor (1 mm gap), measured T(z), Tmax 900/1000/1100 C, 10-15% C2H4 in H2, 1 atm, tau_e 0.008-0.88 s [full text, p. 1223-1224] | C2H4, CH4, C2H6, C2H2, trace C3H6 | `nakashio1972_*.csv` (with the T(z) profiles) |
| Norinaga et al. 2008 (Pi) | pure C2H4 at 8 kPa, 1073-1373 K, 0.5 s in the isothermal zone, measured T(z) | C2H4, H2, C2H2, CH4, C6H6, 1,3-C4H6, C4H4 | `norinaga2008-*-pi.csv` |
| Soler Vallés 2024 master's thesis (Zaragoza; same experiments as Viteri et al. 2025) | 3% C2H4 in Ar, 1000/1100/1200 C, 1 atm, 3.27/3.03/2.83 s; vector figure, so values are exact to about 500 ppm | C2H4, C2H2, CH4; H2 plotted but fails the mass balance (flagged) | `soler2024_tfm_ethylene_pyrolysis.csv` |
| Viteri et al. 2025 | 45 mm ID quartz, 160 mm reaction zone, 3% C2H4 in Ar, 1275-1475 K, 1 atm, tr = 4168/T s [full text, p. 2] | light gases, soot, PAH (with and without NH3); "C2H4 conversion is nearly 100%"; figure not digitized (see the row above) | none |

Growth-response data (no gas analysis) are in `plata2009_thesis_growth_vs_preheat.csv`,
`nessim2009_thesis_growth_vs_preheat.csv` and `bonaparte2009_thesis_O2_series.csv` (O2 added upstream of
the preheater and assumed to burn to H2O).

Only Nessim, Nakashio and the Zaragoza data overlap our residence time. Plata and Meshot heat for tens
of milliseconds at a hotter wall, so their data test the onset chemistry, not the 1-4 s regime
**[ours]**. Ruiz et al. 2007
(neat C2H4, Zaragoza flow reactor) and Kunugi et al. 1969 are closed and were not read; Towell and Martin
1961 has an open copy on Deep Blue (hdl 2027.42/37321), which blocks the runner, so it needs the Pi route.

## 2. What the measurements say about our regime

1. **In H2-rich feeds below about 950 C the main first product is ethane, not acetylene.** At Tmax 900 C,
   ethane is the largest product and ethylene is mostly hydrogenated [full text, Nakashio p. 1225]; in
   Plata's preheater ethane is 0.87-1.15% of the gas from 690 to 920 C and methane overtakes it only at
   1040 C (1.7% vs 1.0%) [full text, Plata Fig. 3, p. 136]; Nessim's 710-770 C preheat gives 3.9-6.8%
   ethane against at most 1.3% methane [full text, Fig. 9.4, p. 205]. Thermodynamics agrees
   **[ours, ABF thermo data]**: K for C2H4 + H2 = C2H6 is 33, 4.4, 0.84, 0.21 and 0.067 atm^-1 at 600,
   700, 800, 900 and 1000 C, so at pH2 = 0.8 atm the equilibrium ethane/ethylene ratio falls from about
   27 (600 C) to 0.7 (800 C) and 0.05 (1000 C). The 900 C ratio in Nakashio's Fig. 3 (0.29 at 0.65 s)
   is near this limit once the cooler outlet section is allowed for; Nessim's 710 C ratio (0.25 at
   pH2 = 0.5) is far below it, so it is kinetics-limited there **[ours]**.
2. **Methane rises steeply with temperature and is the largest product near 1000 C.** Plata: 0.06%
   (690 C), 0.55% (920 C), 1.7% (1040 C) [full text, Fig. 3]; Nessim: 0.19% (710 C) to 1.3% (770 C)
   [full text, Fig. 9.4]; Nakashio at 1000 C: CH4 4.8 mol% from 10% C2H4 at tau_e 0.61 s, with about equal
   ethane and acetylene near 1 mol% [full text, Fig. 4, p. 1224-1225].
3. **Acetylene is held down by H2 at 900 C and below.** K for C2H4 = C2H2 + H2 gives an equilibrium
   C2H2/C2H4 ratio of 0.0013, 0.011, 0.067 and 0.30 at 700, 800, 900 and 1000 C and pH2 = 0.8 atm
   **[ours]**. Nakashio measured ratios of about 0.18 at 1000 C and 0.70 at 1100 C (3.6 mol% C2H2, the
   largest product) [full text, Figs. 4-5], i.e. approaching these caps (about 0.28 and 1.0 at their
   pH2 of about 0.87) **[ours]**. Plata could not quantify acetylene
   [full text, p. 153] and Meshot's Fig. 2b does not plot it (Pi helper), so **no CNT study gives measured
   acetylene for a C2H4/H2 preheat**; Norinaga 2008 (pure C2H4, no H2) gives 3% at 1173 K and 14% at
   1323-1373 K (Pi helper).
4. **H2 moves products from C4 toward saturated C1-C2.** At 920 C in Plata's Fig. 5a, the ethane/ethylene
   ratio goes 0.007, 0.037, 0.067 and methane/ethylene 0.001, 0.017, 0.032 as feed pH2 goes 0, 0.5, 0.8
   atm, while 1,3-butadiene/ethylene peaks at 0.5 atm (0.024) [full text, Figs. 3 and 5a, p. 136-139;
   ratios ours]. Forest height after this preheat rose with H2: 230, 1,300 and 1,950 um at pH2 0, 0.5 and
   0.8 atm [full text, p. 139].
5. **Heavier species are at the 0.01-0.4% level and grow with temperature.** 1,3-Butadiene 0.14-0.37%,
   vinylacetylene 0.007-0.014%, propyne 0.004-0.05%, benzene 0.005-0.15% from 690 to 1040 C (Plata
   Fig. 3). Plata found growth rate correlated with methane, benzene and vinylacetylene (r = 0.99) and
   forest height with ethane (r = 0.97) [full text, p. 138; n = 3 preheat settings]: correlations across
   one temperature series, not causes. **Disagreement:** Nakashio saw no C4+ at all by GC [full text,
   p. 1225], while both MIT preheaters show about 0.2% butadiene; the cause (GC column, wall temperature,
   reactor material) is unresolved.
6. **Solid carbon in the preheater is small.** 0.2-4 mg C per g C fed at 860-1040 C in Plata's tube
   [full text, Table 2, p. 147]; soot negligible from Nakashio's C and H balances [full text, p. 1225].
7. **Water made from O2 has been measured only without ethylene.** Bonaparte added 1% O2 in Ar upstream
   of the preheater; 5 sccm in about 1,450 sccm (about 70 ppm H2O if all O2 burns) gave the tallest
   forests, 10 sccm and up less [full text, p. 25, 29]. Nessim et al. 2012 measured the water with C2H4
   replaced by Ar: it forms from about 530 C, and 1 sccm O2 in 500 sccm H2 gave about 1,110 ppm against
   2,231 ppm for full conversion; the baseline was 90 ppm, 39 ppm with a Ti getter; a 10 cm preheat path
   was too short [full text, p. 4005-4006, CNT pass]. What ppm water does with C2H4 at 700-1000 C has not
   been measured in any source found (section 4).
8. **At 1000 C, seconds are enough to consume most of the ethylene.** In 3% C2H4 in Ar at 1000 C and
   3.3 s, 94% of the ethylene was converted and only about a third of its carbon stayed in CH4 (1.1%),
   C2H2 (0.23%) and C2H4; the rest went to soot and PAH [full text, Soler 2024 Fig. 4.4 and Table 3.1;
   carbon balance ours]. With H2 present, Nakashio converted 46% of 10% C2H4 at Tmax 1000 C in tau_e
   0.61 s [full text, Fig. 4]. Our 0.7-4 s at 1000 C will therefore change the feed a lot. Near 700 C the
   change is mainly hydrogenation: the ethane/ethylene ratio was about 0.05 after Plata's tens of
   milliseconds and 0.25 after Nessim's seconds [ours, from the digitized data; Plata's ethene readings
   scatter too much to compute a conversion].

## 3. Mechanisms

Details, download URLs and terms are in [`mechanisms.md`](mechanisms.md). In short: no candidate has a
published check against seconds-long, 1 atm ethylene pyrolysis, let alone in H2. CRECK C1-C3 HT (114
species) is the practical base case: it has O2/H2 chemistry, Ar and He, and the 2 C2H4 initiation step
[file-inspected]. NUIGMech1.1 HT is the only one with a verified near-1-atm ethylene pyrolysis comparison
(shock tube, milliseconds) [full text, Nagaraja et al. 2020, Figs. 1-2]. The Norinaga-Deutschmann
mechanism was built and validated for carbon CVD from ethylene (pure C2H4 at 8 kPa, measured T(z)) but
its public file (DETCHEM, March 2005, 230 species) has only C and H, so it needs an added inert and no
O2 [file-inspected]. Each must be run against the data in section 1 before its preheater predictions
are used.

## 4. CNT studies with thermal treatment or in-situ gas analysis

The forward-citation pass (OpenAlex `cites:` on Meshot 2009 and Plata 2010: 198 and 100 citing works,
258 unique, 22 kept) and the Hart lab's author PDFs give this picture (details and page numbers in the
CNT pass notes in `sources.md`, section C):

- **Preheat precedents.** Hart and Slocum 2006 (22 mm tube, 750 C, no gas analysis) [full text];
  van Laake et al. 2007: heating the 75 mm delivery pipe gave 2.0 mm forests in 15 min against 0.1 mm
  with only the platform heated [full text, p. 6-7]; Meshot 2009: Tp up to 1,120 C, residence under 0.1 s,
  catalyst lifetime set mainly by Tp and highest near Tp 950 C, and an in-line RGA found the composition
  "indifferent to Ts" [full text, p. 2479-2482]; Nessim 2011: in a hot-wall furnace, 730-750 C preheat
  gave over 95% amorphous fibers, 770 C crystalline CNTs, and above 790 C liquid condensed at the outlet
  [full text, p. 807]; Lee, Abdulhafez and Bedewy 2019: preheater placed right next to the cold-wall growth
  zone, growth jumps above 800 C preheat [full text of the conference version]; Shin et al. 2025 (two
  zones, 500-900 C preheat, micro-GC) and Chen, Sugime and Noda 2026 (C3 feeds, 0.7-10 s, GC plus a kinetic
  simulation) [abstract-only].
- **Which species act.** Added at 9.8e-3 atm to an unheated feed, acetylene and propyne each gave
  4.1 um/s against 2.9 um/s with the preheater on; vinylacetylene gave 3.1 um/s at 3.0e-3 atm; 1,3-butadiene
  1.1, benzene 0.4 and methane 0.4-0.7 um/s [full text, Plata 2010, p. 7187]. So alkynes drive growth and
  methane and benzene are only markers of how hard the gas was cooked. Gas analysis during C2H4
  super-growth tied growth to the consumption of acetylene and 1,3-butadiene [abstract-only, Shibuya 2020].
- **Water.** Hygrometers are "sensitive to, and contaminated by, the hydrocarbons", so Oliver et al.
  calibrated the exhaust MS signal at m/z 18 against a hygrometer with heated H2 + O2 [full text, 2013,
  p. 3571]; wall outgassing dominates reactor humidity (Tomaraei 2022, conference full text) and moisture
  transients set run-to-run spread (Li 2016: 80-95 ppm in growth, +30% growth rate from under 15 to
  40 ppm) [author manuscript]. No direct measurement of ppm H2O reacting with C2H4 in the gas phase at
  700-1000 C was found; the homogeneous reverse water-gas shift is slow in quartz [abstract-only,
  Bustamante 2004]; in a cold-wall reactor, gas-phase reactions were called "extremely low or
  nonexistent" and the water source was a surface reaction, CO + H2 to C + H2O [author manuscript,
  Everhart 2020]. Our inference: gas-phase water is close to inert in a quartz preheater; the model should
  carry C/H/O chemistry to check it.
- **Mechanisms in CNT work.** None of the CNT papers read in full names a gas-phase mechanism (Meshot 2009,
  Plata 2009 and 2010, Nessim 2011); Plata judged that one "cannot rely on existing reaction kinetics
  models" from combustion [full text, thesis p. 130-131]. Shibuya 2020 used a semi-empirical kinetic model
  and Chen 2026 an unnamed mechanism [abstract-only]. See `mechanisms.md` for the candidates.

## 5. What this means for the model and for the in-situ analyzer

- **Validate first against Nakashio 1972, Soler 2024 and Nessim 2009**, the sets at our residence time
  (Nakashio and Nessim in H2); use Plata and Meshot for the onset (tens of milliseconds, wall temperatures) and Norinaga 2008 for neat
  C2H4 above 1,073 K. A mechanism that fails the C2H4 + H2 = C2H6 and C2H4 = C2H2 + H2 equilibria at
  900-1100 C fails before any kinetics matter [ours].
- **Expected levels at our conditions** (H2-rich feed, 600-1000 C, 1-4 s) [ours, from section 2]: ethane
  0.5-7%, methane 0.1% to several percent, 1,3-butadiene about 0.1-1%, propene, propyne and vinylacetylene
  10-2,000 ppm, benzene 5-1,500 ppm; acetylene below about 0.3% at 800 C and 0.03% at 700 C
  (equilibrium caps for 10-25% C2H4 at pH2 = 0.8) but about 1% at 1000 C.
- **Analyzer species**: H2 and C2H4 (majors); CH4 and C2H6 (hydrogenation and hydrogenolysis products); C2H2, propyne and
  vinylacetylene (the active species); 1,3-butadiene and benzene (markers); H2O (ppm); CO, CO2 and O2 when
  O2 is dosed. Acetylene needs a separate measurement: a HayeSep-Q GC column did not resolve it from
  ethylene [full text, Plata thesis p. 153], and with 10-25% C2H4 the m/z 26 fragment of ethylene swamps an
  RGA [ours]; a GC column that resolves C2H2, FTIR or laser absorption is needed. Water by a calibrated
  MS m/z 18 rather than a hygrometer (Oliver 2013).

## 6. Not verified

- Plata's ES&T figure values were not compared with the thesis version digitized here; the ACS Nano
  Table S1 values (typed from the journal SI by the Pi helper, `plata2010-tableS1-voc-effluent-pi.csv`)
  match the thesis Table S1 exactly for every species checked.
- Butadiene and propylene in Nessim's Fig. 9.4 are assigned from gray levels (tentative).
- The temperatures in Plata's data are outside-wall readings, and Nakashio's tau_e is referenced to
  Tmax over the whole reactor; neither is a gas residence time at a known temperature.
- O2 to H2O conversion was measured only with Ar in place of C2H4 (Nessim 2012); Bonaparte's ppm values
  assume complete conversion.
- Abstract-only, not relied on for numbers: Shin 2025, Chen 2026 (two papers), Shibuya 2020, Yasuda 2011,
  Bustamante 2004, Rokstad 2014, Zhong 2009, Eres 2005, Lee 2019 (journal version), Tomaraei 2024.
- The equilibrium constants, residence times, expected levels and the RGA overlap are our calculations.
