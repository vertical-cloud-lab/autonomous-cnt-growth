# Water delivery for the CNT growth instrument: 0 to 200 ppmv in 1,000 to 1,700 sccm at 1 atm

Research notes, 2026-12-16. Search and reading only; nobody was contacted, nothing was signed into or
requested. Every fact has a URL and a short verbatim quote ("p." = PDF page of the file at that URL).
Quotes from web pages give the section heading instead. Items marked **[computed]** are my arithmetic,
not quotes. Items marked **[not verified]** could not be read in full text.

## Key findings (read this first)

1. **Robofurnace did not use 1 % O2 in Ar or a separate preheater.** It used "0.5% O2 in He" on one MFC,
   merged with all other gases (ethylene included) "to a single line before the reactor entry", reacting
   "with H2 in the heated zone of the reactor" for "between 50 and 10 000 ppm"; baseline "10 and 15 ppm"
   after purging; conversion was not reported (section 1.6, 4.1). The preheated-O2 method is Nessim et al.
   2012, Carbon 50, 4002 (closed, not read).
2. **Hart's 2016 study used every option:** a wet H2 tank (about 300 ppm), a certified "100 ppm of H2O in
   He" cylinder, a bubbler giving "approximately 10−900 ppm", and a Kahn Cermet II that lagged badly at
   500 to 600 sccm (rated 1 to 5 L/min) (section 1.7).
3. **Target ratio:** AIST's optimum water is "∼1/1000th the molecular number of the carbon feedstock
   (ethylene)" (Futaba 2005 via the 2018 paper); AIST's standard recipe is about 100 sccm C2H4 in 1 L/min
   with "water (50 to 500 ppm)" (section 1.2, 1.3).
4. **DMT153 accuracy is ±2 C (−80 to −40 C) and ±3 C (−40 to −20 C) frost point,** about −21 to −28 % /
   +26 to +38 % in ppmv over 10 to 200 ppmv. t63 [t90]: wetting 2 s [5 s], drying 30 s [7.5 min]. It outputs
   ppmv. Listed gases exclude H2 and ethylene (section 3).
5. **Permeation tubes cannot reach the top end alone:** 273,000 ng/min is needed for 200 ppmv in 1,700
   sccm; VICI's typical maximum is 50,000 ng/min per tube; ovens settle in 1 to 2 h after a temperature
   change (section 2A).
6. **Liquid flow control is too coarse:** the smallest Bronkhorst controller (µ-FLOW L01V12) is "5…100
   mg/h"; the target is 0.48 to 16 mg/h (section 2B).
7. **Moisture cylinders drift:** "The moisture content of the gas may increase as the cylinder empties"
   (Panametrics); off-the-shelf blends found only to 100 ppm, ±10 % (section 2A).
8. **Saturate-then-dilute is the proven metrology route:** a 2022 NIST/LNE-Cnam generator mixing MFC
   streams agreed with a chilled mirror "to within 1 %" from 50 to 5000 ppm (section 2B).
9. **Room-temperature deoxo exists as a packaged part:** Matheson 64-1008, "usually accomplished at room
   temperature", "less than one ppm of Oxygen" out, inlet O2 up to "1% by volume", 8 SCFH, 1/4 in. FPT,
   $884.09 (2026-12-16). Bulk Pd deoxo catalysts are rated "50 – 100°C" typical (BASF); supported
   catalysts hold water, so expect lag (section 4.2).

## 0. Scale of the problem [computed]

Water molar volume basis 22,414 cm3/mol (sccm at 0 C, 1 atm); water 18.015 g/mol.

| Case | Water vapor flow | Water mass flow | 1 % O2 mix needed (2 H2 + O2 -> 2 H2O) | Carrier through a 20 C saturator (2.34 kPa, 2.31 % at 1 atm) |
|---|---|---|---|---|
| 10 ppmv in 1,000 sccm | 0.010 sccm | 8,000 ng/min (0.48 mg/h) | 0.50 sccm | 0.42 sccm |
| 50 ppmv in 1,000 sccm | 0.050 sccm | 40,000 ng/min | 2.5 sccm | 2.1 sccm |
| 200 ppmv in 1,000 sccm | 0.20 sccm | 161,000 ng/min | 10 sccm | 8.5 sccm |
| 200 ppmv in 1,700 sccm | 0.34 sccm | 273,000 ng/min (16 mg/h) | 17 sccm | 14.4 sccm |

Permeation-device concentration: C (ppmv) = E (ng/min) x 1.244 / F (sccm), where 1.244 = 22.4/18.015.
So the 50,000 ng/min top of VICI's typical tubular range (section 2.1) gives only 62 ppmv in 1,000 sccm
and 37 ppmv in 1,700 sccm.

Robofurnace's actual mix was 0.5 % O2 in He (section 1.6), which doubles the mix flows in the table.

## 1. Supergrowth and water-assisted CVD practice

### 1.1 Hata et al. 2004, Science 306, 1362 (doi:10.1126/science.1104962)

- Abstract (PubMed 15550668, https://pubmed.ncbi.nlm.nih.gov/15550668/): "We demonstrate the efficient
  chemical vapor deposition synthesis of single-walled carbon nanotubes where the activity and lifetime
  of the catalysts are enhanced by water."
- Water level as later cited by Hart's group (Li et al. 2016, MIT manuscript
  https://dspace.mit.edu/handle/1721.1/119379, p. 2): "since Hata and colleagues reported that rapid
  atmospheric pressure synthesis of millimeter-tall CNT forests can be aided by ∼100 ppm levels of
  moisture in the CVD system".
- **[not verified]** How Hata delivered water (bubbler or otherwise), how it was measured, and the
  exact optimum: the Science full text and its supporting material returned 403 to the runner
  (science.org, Cloudflare), CiteSeerX timed out, and OpenAlex lists no open copy. The blocked-site-search
  route (lab Pi) was not used, per the task's "note it and move on" rule.

### 1.2 Futaba et al. 2005, Phys. Rev. Lett. 95, 056104 (doi:10.1103/PhysRevLett.95.056104)

- Abstract (PubMed 16090893, https://pubmed.ncbi.nlm.nih.gov/16090893/): "An in-depth analysis based on
  this growth model revealed the kinetics of the supergrowth CVD, showing a scale relationship between
  the carbon source and water, and elucidated the role of water as a catalyst activity enhancer and
  preserver."
- The ratio, as stated by the same group (Matsumoto, ..., Hata, Futaba, RSC Adv. 2018, 8, 7810,
  open access, https://pmc.ncbi.nlm.nih.gov/articles/PMC9078519/, Introduction; their ref. 14 is
  Futaba 2005 PRL): "The appropriate amount of growth enhancer was found to be exceptionally small,
  ∼1/1000th the molecular number of the carbon feedstock (ethylene)."
- Independent confirmation (Magrez et al., Materials 2010, 3, 4871, review,
  https://www.mdpi.com/1996-1944/3/11/4871/pdf?version=1288611839, p. 9): "the maximum height is
  obtained by introducing 800 ppm of water. This corresponds to a H2O/C2H4 ratio of about 1/1000, which
  is in agreement with the results obtained by the group of Hata [22]" ([22] = Futaba 2005 PRL); and
  p. 9: "A slight deviation from this value dramatically decreases the forest height indicating that the
  ethylene/water ratio is one of the most critical parameters to control". Figure 4 caption, p. 11:
  "Whereas the thickest carpet is produced at 800 ppm, the best alignment is obtained at 1,200 ppm."
- **[computed]** At 1/1000, the instrument's 0 to 200 ppmv water matches 0 to 20 % ethylene; growth
  gases with more ethylene would want proportionally more water (the 200 ppmv ceiling could bind).
- **[not verified]** Futaba 2005 full text (water and ethylene levels tested) and Futaba et al. 2009,
  Adv. Mater. 21, 4811, "General rules governing the highly efficient growth of carbon nanotubes"
  (doi:10.1002/adma.200901257): both closed; no open copy found (OpenAlex).

### 1.3 AIST conditions in later open papers

- Matsumoto et al. 2018 (https://pmc.ncbi.nlm.nih.gov/articles/PMC9078519/, Results): "the growth was
  carried out using the water-assisted CVD method with a total flow of 1500 sccm, an acetylene (C2H2)
  carbon feedstock at 0.6% concentration, H2O at about 800 ppm in a helium (He) carrier gas at 815 °C";
  optimized: "total gas flow of 2000 sccm, acetylene concentration 1.2%, ∼1600 ppm H2O". Same
  introduction: "as the scale of the flat substrate increases, the uniform delivery of this
  exceptionally small ratio throughout a substrate surface becomes increasingly challenging."
- AIST's "standard Super-growth CVD process" as stated by the group in Kimura, Goto, Yasuda, Sakurai,
  Yumura, Futaba, Hata, Sci. Rep. 3, 3334 (2013), open access, https://www.nature.com/articles/srep03334.pdf,
  p. 2: "SWCNT forests were synthesized with a C2H4 carbon feedstock ([~]100 sccm), water (50 to 500 ppm)
  growth enhancer, and He as a carrier gas (total flow 1 liter per minute) with a growth time of 10
  minutes." (the PDF renders "~" as ","). Methods, p. 5: "All syntheses were performed using a 10
  fully-automated CVD system equipped with an exchange chamber to enable the numerous ([~]2000) required
  syntheses with a controlled and stable ambient." and "The growth temperature and water level were
  optimized at a fixed specific hydrocarbon flow rate". The water delivery and measurement hardware is
  not described in this paper.
- Note on "Yasuda et al. 2009 Nano Lett.": Nano Lett. 9, 769 (doi:10.1021/nl803389v) is about
  carbonaceous impurities, not the water/ethylene ratio (PubMed 19199754 abstract: "the kinetics was
  used to extract a power scaling law revealing the carbonaceous impurity level to solely depend on the
  total volume of carbon exposure"). Yasuda et al. 2011, Nano Lett. 11, 3617 is on gas dwell time
  (PubMed 21823602: "When the dwell time was raised to 7 s from the 4 s used for standard growth, the
  growth rate increased to 620 μm/min"). The ratio statement belongs to Futaba 2005 (above).
- Rob Davis is a co-author of an AIST kinetics paper: Chen, Davis, Kimura, Sakurai, Yumura, Futaba,
  Hata, Nanoscale 2015, 7, 8873 (doi:10.1039/c5nr01125f; PubMed 25913386): "We report an inverse
  relationship between the carbon nanotube (CNT) growth rate and the catalyst lifetime by investigating
  the dependence of growth kinetics for ∼330 CNT forests". Its water method was not read (RSC blocks the
  runner with a JavaScript check).

### 1.4 Amama et al. 2009, Nano Lett. 9, 44 (doi:10.1021/nl801876h)

- Abstract (PubMed 19046079, https://pubmed.ncbi.nlm.nih.gov/19046079/): "The addition of H2O in super
  growth of single-walled carbon nanotube carpets is observed to inhibit Ostwald ripening due to the
  ability of oxygen and hydroxyl species to reduce diffusion rates of catalyst atoms."
- **[not verified]** Water levels and delivery: full text closed, no open copy found.

### 1.5 Hart group: the O2-to-water method, statistics, and moisture transients

- **Nessim et al. 2012**, Carbon 50, 4002-4009 (doi:10.1016/j.carbon.2012.04.043), title (Crossref):
  "Synthesis of tall carpets of vertically aligned carbon nanotubes by in situ generation of water vapor
  through preheating of added oxygen". This, not Robofurnace, is the preheater-plus-O2 paper; Robofurnace
  cites it (ref. 18) for its water method. **[not verified]** Abstract elided by the publisher in
  Crossref and Semantic Scholar; no open copy found.
- **Oliver, Polsen et al. 2013**, ACS Nano 7, 3565 (doi:10.1021/nn400507y; PubMed 23464741):
  "Statistical analysis of 280 samples showed that ambient humidity, barometric pressure, and sample
  position in the CVD furnace contribute significantly to experiment-to-experiment variation." Also: "it
  is well known that CNT growth can be influenced by small concentrations of water vapor, carbon deposits
  on the reactor wall, and experiment-to-experiment variations in pressure".

### 1.6 Oliver et al. 2013, Robofurnace, Rev. Sci. Instrum. 84, 115105 (doi:10.1063/1.4826275)

Full text: https://pmc.ncbi.nlm.nih.gov/articles/PMC3838427/ (HTML, so section headings instead of pages).

- Gas path, "Gas delivery system": "The gas delivery system is comprised of 4–10 digital mass flow
  controllers (Alborg FMA 5500), which connect the tank regulators to the inlet of the reactor; all the
  output lines merge to a single line before the reactor entry."
- Water method and range, "Water vapor control system": "A downstream hygrometer (Khan Cermet II) is used
  to measure the water vapor within the system and has a bypass to prevent contamination. A tank of 0.5%
  O2 in He is connected to one of the MFCs, enabling addition of this gas which reacts with H2 in the
  heated zone of the reactor to create a controlled amount of water vapor between 50 and 10 000 ppm
  (Figure S3 in the supplementary material)." (cites refs. 12 = Oliver 2013 ACS Nano, 18 = Nessim 2012).
- Baseline, Table 1 (design specifications): "Minimum baseline moisture level | 5 ppm".
- Baseline measured, "CNT forest growth": "The reactor moisture level (Figure 11c), as measured by a
  hygrometer, varies between 10 and 15 ppm throughout the experiment. This is a baseline value for the
  reactor after purging."
- Control band, "Reduced process variation": "Robofurnace uses stainless steel tubing with a hygrometer to
  monitor and adjust the reactor water vapor level to within 50 ppm H2O, which gives 100-fold less
  variability in the moisture level inside the tube compared to a manual tube furnace with PTFE tubing."
- Hygrometer position is inconsistent in the paper: "downstream" in the text above, but the Figure 11
  caption says "Moisture level of input gas flow, measured using hygrometer upstream of reactor at
  position shown in Figure 1."
- Recipe flows (Table 5 / "Dynamic CVD growth"): growth at "400/100/100 sccm He/H2/C2H4", i.e. 600 sccm.
- See section 4.1 for where the O2 joined and what was (not) measured about conversion.

### 1.7 Li, Bedewy, Orbaek White, Polsen, Tawfick, Hart 2016, J. Phys. Chem. C 120, 11277

doi:10.1021/acs.jpcc.6b02878. Author manuscript (MIT open access):
https://dspace.mit.edu/handle/1721.1/119379 (PDF via
https://dspace.mit.edu/server/api/core/bitstreams/e2b2fd5d-2f11-4064-965f-b3bbbd53b168/content).
This paper used all three sources (contaminated tank, certified cylinder, bubbler) and a hygrometer.

- Hardware, p. 4: "Five digital MFCs (Aalborg) are used to control the gas flows: helium (He; main
  stream, dry), helium (through water bubbler), hydrogen (H2), ethylene (C2H4), and air." and "To monitor
  the moisture level entering the furnace, a hygrometer (Kahn Cermet II) was installed immediately
  upstream of the inlet to the furnace tube".
- Gas supplies as a water source, p. 3: "These fluctuations can be caused by diffusion of ambient moisture
  through polymer tubing, ∼10−100 ppm levels of moisture present in high purity gas supplies, and
  adsorption of moisture inside the reactor during sample exchange."
- Case I, p. 5: "the moisture measured in the gas mixture entering the CVD system during the annealing
  step (step 4) was about 250 ppm, and this resulted from a H2 tank that contained a high moisture level
  of approximately 300 ppm."
- Case II (dry), p. 5: "following an overnight purge of the CVD system with flowing He (100 sccm), the
  moisture levels measured during the annealing and growth steps were always <10 ppm".
- Calibrated cylinder, case III, p. 5: "a mixture of 100 ppm of H2O in He (A31 certified mixture,
  CryogenicGases) was delivered to add moisture to the system."
- Bubbler, case IV, p. 5: "the moisture level was varied during the process by diverting a portion of the
  UHP He flow to the furnace through a bubbler. The bubbler module is described in the Supporting
  Information and enabled adjustment of the steady-state moisture level from approximately 10−900 ppm".
  The bubbler flow was held "for 22 min (instead of the nominal 7 min of Step 6 to stabilize the
  moisture level)".
- Hygrometer lag at low flow, p. 5: "the true moisture transients during our experiments are likely
  faster than the response of the hygrometer; this is because our experiments were carried out with
  500−600 sccm total gas flow, compared to the recommended flow rate of 1000−5000 sccm for the
  hygrometer. For example, in experiments where the moisture recorded during growth is 22−30 ppm (case
  III, decoupled recipe), the measurement settled to 60−70 ppm after 90 min of continuous flow".
- Transients, p. 7: "The moisture level during annealing is approximately 250 ppm, yet drops when the gas
  mixture is switched"; the sample was reinserted "when the moisture level has stabilized (80−95 ppm".
- Effect size, p. 3: "A 30% improvement in growth rate is observed going from the baseline condition
  (<15 ppm) to 40 ppm, compared to less than 10% of additional improvement when further increasing the
  moisture concentration to 450 ppm." and "the increased moisture concentration does not improve the
  catalyst lifetime, nor CNT forest density."
- Tanks, p. 8: "the moisture level in all gas tanks (He, H2, and C2H4) were conﬁrmed to be <10 ppm."

### 1.8 Other groups: bubblers, wall outgassing, a commercial CVD bubbler option

- Bedewy group (Pittsburgh), Lee, Abdulhafez, Bedewy, MSEC2019-2847 (accepted manuscript,
  https://par.nsf.gov/servlets/purl/10188084), p. 3 (Figure 2 notes): "The addition of H2O is well
  controlled via a bubbler with accurate temperature and pressure control." and "Pressure and temperature
  of bubbler can be controlled. Trace gas line is heated. Has a bypass." p. 2: "Noy et al. reported that
  trace amount of water vapor (~ 1 ppm) can significantly affect the growth".
- Tomaraei, Abdulhafez, Bedewy, MSEC2022-85633 (https://par.nsf.gov/servlets/purl/10389937), p. 1:
  "uncontrolled amounts of water vapor desorbing from reactor walls during growth are modelled in this
  work"; pp. 5-6: "the humidity level in the reactor is dominated by the outgassing of water vapor
  molecules from all internal walls of the reactor and plumbing system."
- Commercial tool with a bubbler (CVD Equipment FirstNano EasyTube 3000), Processes 2023, 11, 1587
  (https://www.mdpi.com/2227-9717/11/6/1587), Section 2: "an optional 500 mL H2O bubbler"; Section 2.1:
  "600 sccm Ar flowing into an H2O bubbler, which was heated to 30 °C"; Section 3: "an optimum rate of
  approximately 200 ppm partial water vapor pressure or 15 sccm Ar flow". No hygrometer is described:
  the ppm is inferred from the bubbler, not measured.
- **[not found]** A CNT-growth paper that doses water from a permeation tube. Li et al. 2016 is the one
  found that used a certified moisture cylinder. No paper found that quantifies bubbler instability in
  CNT growth; the closest are Li 2016's slow settling and the Pitt group's temperature- and
  pressure-controlled bubbler with heated line.

### 1.9 The precedent hygrometer: Kahn (Michell) Cermet II, used by Robofurnace and Li 2016

- Michell Cermet II datasheet (Instrumart copy, https://core.instrumart.com/assets/Michell-Cermet-II-Hygrometer-datasheet.pdf),
  p. 4: "Measurement Range -100 to +20°C (-148 to +68°F) dew point"; "Accuracy (dew point) ±1°C from -60
  to +20°C dew point ... ±2°C from -100 to -60°C dew point"; "Flow Rate 1 to 5 l/min (2.1 to 10.5 scfh)".
  The 1 to 5 L/min matches Li 2016's "recommended flow rate of 1000−5000 sccm for the hygrometer" (their
  500 to 600 sccm was below it, hence the lag). The DMT153 states "Sample flow rate No effect on
  measurement accuracy", but Vaisala's FAQ still asks for >1 L/min through a sampling cell (section 3).

### 1.10 Measurement reliability at trace levels (context)

- Abe (AIST), Synthesiology English ed. 2009, 2, 206
  (https://www.aist.go.jp/pdf/aist_e/synthesiology_e/vol2_no3/vol2_03_p206_p220.pdf), p. 1: "in the
  range of trace moisture of 1 µmol/mol (ppm) or less, the measured value of humidity may vary with the
  instrument used even if the measurement is performed under the same conditions." p. 10 (aluminum oxide
  sensors): "it was reported that some sensors required 8 h or more to respond to the moisture
  concentration change of 300 nmol/mol (ppb)". (Sub-ppm; the instrument works at 10 to 200 ppm.)

## 2. Products for ppm water delivery

### 2A. Permeation devices, permeation ovens and moisture-in-gas cylinders

Found by a parallel search; key quotes spot-checked (VICI Dynacal brochure p. 2, KIN-TEK Span Pac H2O p. 1, Panametrics white paper p. 7).

Product research only (searched and read 2026-12-16; nobody contacted, no sign-ins, no quotes requested).
PDF page numbers are the PDF's own page index (PyMuPDF), not the printed folio.

#### What the requirement needs (arithmetic)

C(ppmv) = E(ng/min) x 1.244 / F(sccm), using 22.414 L/mol at 0 C (MFC standard conditions).
VICI's G-Cal sheet uses K = 1.358 for water (24.46 L/mol, 25 C reference), so a VICI rate quoted for 25 C
reference gives a concentration about 9% higher than the 0 C formula. Make sure you know which reference is in use.

| Case | Emission needed |
|---|---|
| 200 ppmv in 1,700 sccm (top end) | 273,300 ng/min (0.27 mg/min) |
| 200 ppmv in 1,000 sccm | 160,800 ng/min |
| 10 ppmv in 1,000 sccm | 8,040 ng/min |
| 1 ppmv in 1,700 sccm | 1,370 ng/min |

**Can one water permeation device reach 273,000 ng/min?** No published water rate does.
- VICI's typical tubular range tops out at 50,000 ng/min, so you would need at least 6 tubes at the top of that range.
- VICI's G-Cal water devices top out at 30,000 ng/min, so you would need at least 10.
- KIN-TEK publishes no ng/min figure for water. Its Span Pac H2O "Low Level" page claims 0.1 to 10,000 ppm with
  0.25 to 5 lpm of dilution and a 20:1 range per oven. If 10,000 ppm is reached at 0.25 slpm, the source emits
  about 2,000,000 ng/min (10,000 x 250 / 1.244). That would be about 7 times our top end, which points to the
  refillable LFH tube. **This is an inference, not a stated spec.** It needs KIN-TEK's confirmation, which only Sterling can request.
- Dilution or a split cannot raise the delivered water mass rate. They only lower it. So the top end needs at least
  about 273 µg/min from the source, whether that is several tubes or one high-rate refillable. A split is the right
  tool for the *low* end and for setting the value in software:
  - Keep the oven at constant temperature and constant sweep flow.
  - Meter a variable fraction of the wet sweep into the process gas and vent the rest.
  - Example: 273 µg/min in a 100 sccm Ar sweep is about 3,400 ppmv, well below saturation at room temperature.
    Metering 0 to 100 sccm of it into 1,700 sccm gives 0 to about 200 ppmv.
- Both KIN-TEK and VICI build this approach into their products (KIN-TEK SD module and VICI 505 vent switching, both quoted below).
- Temperature changes take 1 to 2 h to settle, so software set-points should move the flow split, not the oven temperature.
- None of these generators is specified for H2 or ethylene in the oven. They list air, N2 or Ar. Design note
  (inference): sweep the oven with Ar or N2 and inject downstream into the process line.

#### A. VICI Metronics (Dynacal tubes, G-Cal devices, Dynacalibrator ovens)

**Dynacal tubular permeation tubes (water is offered)**
- URL: https://cdn.shopify.com/s/files/1/0262/9389/5223/files/Metronics_Dynacal_Permeation_Tubes_3.pdf
  - p.1, typical compounds list: "... Toluene | Water | Xylene"
  - p.2: "A wide range of rates can be achieved by varying the length and thickness of the tube, with typical rates
    ranging from 5 ng/min to 50,000 ng/min. We can supply tubular permeation devices with active lengths (the length
    of the permeable section) ranging from 0.5 cm to 20 cm."
  - p.2, certification: "Permeation tube rates can be certified using standards traceable to NIST by the most basic
    and accurate laboratory procedure – measuring the gravimetric weight loss over a known period of time at a known
    temperature." **No numeric accuracy (+/- %) is stated for Dynacal tubes.**
  - p.2, extended-life (XLT) devices: "significantly enhanced lifetime – by a factor of 3 for a 5 cm (active length)
    device or a factor of 12 for a 1 cm device."
- URL: https://www.vici.com/calib/perm_dyna.php
  - Lists "Water | 7732-18-5". Says tubes "Require a temperature-controlled environment" and are "More accurate than
    G-Cal devices". Price: "Request a quote". No public price.
- **Not found:** a water-specific rate table (ng/min per cm at stated temperatures) or a recommended water operating
  temperature.
  - TechNote 1001, which the brochure (p.2) names as where more information is, is not on the TechNote menu
    (https://www.vici.com/support/tn/tnmenu.php).
  - https://www.vici.com/support/tn/tn1001.pdf returns 404.
  - https://www.vici.com/calib/ itself returned 403.

**G-Cal devices (room-temperature, polymer membrane; water listed)**
- URL: https://cdn.shopify.com/s/files/1/0262/9389/5223/files/G-Cal_Permeation_Device.pdf
  - p.4, substance table: "Water 1.358 GC23-7322, 3, 4 F". The note reads "F. Requires heating: 50-80ºC, depending on
    desired rate". The part numbers are GC23-7322, GC23-7323 and GC23-7324.
  - p.2, rate code by last digit: "2 200 to 4,999", "3 5,000 to 14,999", "4 15,000 to 30,000" (ng/min).
    "Permeation rates and sizes shown are approximate."
  - Sizes for codes 3 and 4: "1” x 6.5”" and "1.5” x 6.5”".
  - p.2: "The permeation rate of the polymer used in G-Cal devices changes only 1-3% per ºC" and "Each G-Cal device is
    individually calibrated and verified to generate a given output (ng/min) vs. temperature."
  - Accuracy: the only stated figure is for methane (p.4: "Certified at 25ºC ± 5% accuracy"). None is stated for water.
  - Fit for us: the maximum is 30,000 ng/min per device, which is about 37 ppmv at 1,000 sccm. That suits the low end
    (10 ppmv at 1,000 sccm needs 8,040 ng/min, a GC23-7323). Reaching 200 ppmv in 1,700 sccm would take at least 10 devices.

**Dynacalibrator ovens**
- Model 150, https://www.vici.com/calib/dyna150.pdf, p.2:
  - "Range: 30°C to 110°C"
  - "Accuracy: ±0.01°C at a set point from 5°C above ambient to 110°C"
  - "Carrier Flow Recommended range of 100 to 1200 mL/min"
  - The product page (https://www.vici.com/calib/model_150.php) gives the same: "Temperature control with an accuracy
    of ±0.01°C up to 110°C". Price: "Contact us".
- Model 505 (two chambers, touch screen), https://www.vici.com/calib/dyna505.pdf:
  - p.4: "Carrier Flow Rate (nominal) 100 sccm"
  - p.4: "Dilution Flow Rate Range (nominal) 1 to 20 SLPM (depending on model)"
  - p.4: "Dilution Flow Accuracy +/- 1% of setpoint from 20% to 100% of full scale"
  - p.4: "Temperature Range 30ºC to 110ºC (must be at least 2ºC above ambient)"
  - p.4: "Temperature Setpoint Accuracy +/- 0.05ºC (NIST - Traceable)"
  - p.4: "Temperature Setpoint Repeatability +/- 0.01ºC at any fixed ambient temperature"
  - p.4: "Temperature Equilibrium Time 1.5 hours for highly dynamic changes"
  - p.4: "Accepts deices [sic] up to 23.5 cm x 1.6 cm diameter"
  - p.3: "Switchable carrier flow – dilution or vent | Two separate permeation chambers with independent temperature
    control"
  - Model 500 page: "from 5°C above ambient to 110°C", "±0.01°C". Its brochure PDF has no extractable text.
- Part numbering, https://www.vici.com/calib/dynacalibrator-part-numbers.pdf, p.1:
  - Dilution capacity codes run from "3 - 1 L/min" to "8 - 20 L/min". Carrier codes: "A - 80 cc/min", "B - 175 cc/min".
  - "M - Constructed for use with moisture and moisture-sensitive compounds" (footnote: "Available only on models with
    electronic flow control").
  - "Internal pump not available on Model 500/505, or on any model constructed for use with moisture (Option M)".
- Manual, Models 235/345/505,
  https://cdn.shopify.com/s/files/1/0262/9389/5223/files/VICI_Metronics_User_Manual_Dynacalibrator_235-345-505.pdf:
  - p.12: "The Model 235 for moisture must have an extremely clean, dry source of either Air or N2 ... use only
    metallic tubing and high-purity regulator and fittings".
  - p.22-23: "resetting the permeation chamber temperature from 30°C to 75°C could require up to two hours to reach
    equilibration".
  - p.25: "The equilibration period for Flow is five minutes." and "The equilibrium period for temperature is one hour."
- Model 190, 230, 340 and 450 specs were not read: the dyna230/340/450 PDF URLs return an HTML page. No public USD
  price for any VICI oven or tube.

#### B. KIN-TEK Analytical (Trace Source tubes, Span Pac H2O, FlexStream)

**Trace Source tubes**
- URL: https://kin-tek.com/wp-content/uploads/2020/02/KIN-TEK-PermBrochure_rev-0004_web.pdf
  - p.2: "concentrations from sub-ppb to over 50ppm can be created using disposable tubes."
  - p.2: "HRT are generally used for water, common solvents and lower vapor pressure compounds."
  - p.3, LFH refillable: "Used to generate moderate to high concentration mixtures of low vapor liquids and/ or solids
    such as Water, Benzene, various Sulfur compounds, and Formaldehyde."
  - p.4: "The accuracy of most Trace SourceTM Disposable tubes is +/-2%." and "Each tube is numbered and laboratory
    certified at the temperature(s) specified by the customer."
  - p.4, what a quote needs: "Compound / CAS#", "Concentration (ppmv)", "Minimum Flow Rate (sccm)".
- URL: https://kin-tek.com/disposable-tubes
  - HRT: "These compounds include C2H5SH, CCl4, Acrylonitrile, Benzene, Styrene and Water." and "Typical emission
    rates yield concentrations of 1 to 20 ppm, depending on the compound, operating temperature and dilution flow rate."
  - No ng/min values. Storefront note: "All prices listed are in USD", but no water-tube price was found.
- URL: https://kin-tek.com/liquid-filled-lfh
  - "such as acrylonitrile, benzene, methanol and water"
  - "Tube dimensions: 1¾ inch diameter by 6 inch height plus approx. 2 inch height of protruding tubing."
  - **No emission rate is published.**
- URL: https://kin-tek.com/frequently-asked-questions-faqs
  - "for each 10 °C increase in temperature, the emission rate roughly doubles", described as "a rough rule of thumb for
    disposable tubes, and can be highly inaccurate".

**Span Pac H2O (trace-moisture generator)**
- URL: https://kin-tek.com/wp-content/uploads/2025/02/KT-SPAN-PAC61_H2O-R0003-Web.pdf
  - p.1: "provides trace concentration moisture calibration from above 100 ppm to 100 ppb using a mass flow meter for
    measuring dilution flow from 0.25 to 5.0 slpm"
  - p.1: "(Temperature range: 30 ˚C to 150 ˚C)"
  - p.1: "measures the dilution flow to 1% of full scale"
  - p.1: "A small controlled flow of Ultra-High Purity Nitrogen passes through the oven"
  - p.2: "Oven Capacity: Up to six 1/4” dia. X 5” long disposable water permeation tubes or one refillable water
    permeation tube." and "Flow Range: 0.25 to 5.0 standard liters per minute"
  - Models: SP61-H2O, SP261-H2O (two ovens), SP61-H2O-W (welded) and SP61-H2O-W-SD.
- URL: https://kin-tek.com/the-span-pac-h2o-low-level
  - "0.1 to 10,000 ppm" (single oven, 61-H2O), "a 20:1 range", "0.25 to 5 lpm", "Other flow range options are available".
  - The 261-H2O gives "over a 400:1 range".
- URL: https://kin-tek.com/span-pac-h2o-system
  - "Concentrations within 0.01 to 10,000 ppm H2O range depending on model selection."
- URL: https://kin-tek.com/wp-content/uploads/2025/02/KIN-TEK-GenBrochure_rev-0009-0225-Web.pdf
  - p.3: "The basic system provides the 100 ppb to 100 ppm range ... the Span PacTM H2O-SD system can be used for very
    wide ranges from <1 ppb to >1000 ppm. Span PacTM H2O systems are manually operated."

**FlexStream / 491Flex / EcoFlex**
- URL: https://kin-tek.com/flexstream-system
  - "Accepts up to 8 disposable tubes per oven with maximum 6 inch length x 1/4 inch diameter", or "one of KIN-TEK
    refillable LFH, and 57 Series tubes per oven"
  - Oven "controlled to 0.01 °C"
  - ModBus, RS-232 and Ethernet remote control
- URL: https://kin-tek.com/wp-content/uploads/2017/06/Comparison-of-All-Modules-FS-491F-EcoF-1.pdf, p.1:
  - "NIST Traceable Oven temperature control from 30°C to 150°C", "±0.01°C"
  - "Factory calibrated flow subsystem (0.25 slpm to 5.0 slpm)"
  - "Flow rate accuracy Lesser of ±1.5% reading and ±1%FS"
  - "Uses inert, non-reactive, non-hazardous dry carrier gas (N2, Air, Ar)"
  - "External PC remote control via Modbus® RTU, Ethernet, or RS232"
- GenBrochure (URL above), p.2, SD module: "The SD module can also give variable concentration into a fixed output
  flow." This is the split approach the requirement needs.
- 491M: not on the current site (only 491Flex). No public prices for any KIN-TEK generator.
- Not found: settling time and a water ng/min figure.

#### C. Owlstone OVG-4

- URL: https://www.owlstoneinc.com/products/ovg-4/ (current page)
  - Output: "parts per trillion to parts per thousand"
  - Sample outlet "20–250 ml/min"; exhaust "0 ml/min to >3000 ml/min"
  - "30–100°C ±0.1°C in 0.1°C increments"; "Oven Diameter" "40mm"
  - Price: "For information regarding pricing and availability get in touch with our team."
- URL: https://www.owlstoneinc.com/media/uploads/files/OVG-4_User_Guide.pdf (2008 edition)
  - p.9: "The oven chamber can hold up to three 6cm length, ¼” diameter PTFE permeation sources and the temperature is
    digitally controlled from 30 to 100C±0.1C in 0.1oC increments."
  - p.9 table: "Gas Air / nitrogen"; "Sample flow 50ml min-1 to 500ml min-1"; "Split flow range 50ml min-1 to 1000ml
    min-1"
  - p.14: "0.2C variation means a 98% accuracy of the certified permeation rate is obtained" and "It is recommended that
    each new device loaded into the permeation oven has a 2 day incubation period before use."
  - p.16: "analogue mass flow controller with a 1.5% accuracy of the maximum flow"
- Gen-Sys FAQ, https://www.owlstoneinc.com/gensys-faq/. This comes from the search-result text only; the page was not
  opened. "standard spec is 50–500 ml/min" (customizable "up to several liters per minute") and "can have 2 to 3 tubes".
- The OVG-4 Technical Specification PDF is image-only, so no text could be extracted.
- Fit: with 2 to 3 short tubes, the OVG-4 cannot plausibly reach 273,000 ng/min of water (3 x 50,000 is at most
  150,000). Air or N2 only. Its sample flow is 20 to 250 ml/min, a side stream to inject into the process line.
  No water-specific rate is published.

#### D. Pre-blended moisture-in-gas cylinders

**Products found**
- Nippon Gases (Europe) AccuDew. The source is the search-engine text of
  https://nippongases.com/no-no/-/media/ng-scandinavia/medisink--spesialgass/no-spesialgass--medisink-brosjyrer/ng-eng-accudew.pdf.
  - The PDF itself redirects to a country selector, so the values are **unverified**.
  - Ranges: "20 – 50 ppm - AccuDew®30" and "50 – 100 ppm - AccuDew®80", in nitrogen or methane.
  - Uncertainty "±10%" relative; stability "36" months; 10 or 50 L bottles; delivery "5-7 weeks".
  - No part numbers or prices.
  - Note: a 100 ppm maximum cannot be blended up to 200 ppmv. A blend-down cylinder must be above the highest target.
- Airgas nitrogen-balance mixtures catalog, https://www.airgas.com/airgascatalog/catalog/M24_Gas_Mixtures_Nitrogen.pdf
  (1 page). It lists N2 as a minor component and does not list water.
  - No Airgas, Linde/Spectra, Matheson, Mesa, Cryogenic Gases or Gasco moisture-in-N2/Ar/He product page with a part
    number, tolerance, shelf life or price was found.

**Moisture standards in cylinders are unstable: sources**
- Panametrics (Baker Hughes) white paper, "The Proper Mechanisms for Field Validating Moisture Analyzers". This is a
  moisture-analyzer maker, not a cylinder or permeation seller.
  https://dam.bakerhughes.com/asset/55b5a86a-8dbc-43c8-8389-7732c406c250/The-Proper-Mechanisms-for-Field-Validating-Moisture-Analyzers-White-Paper.pdf
  - p.7: "There are several manufacturers of calibration cylinders for water vapor. Typically, these are provided with
    nitrogen as a background gas. Although available down to 1 ppmv, practically, 10 ppmv has been the lower limit."
  - p.7: "Water will adsorb to the inner surface of the cylinder. The moisture content of the gas may increase as the
    cylinder empties and the adsorbed water molecules desorb into the exiting gas."
  - p.7: "Regulators need to be properly purged so as not to introduce excess moisture into the analyzer"
  - p.3, on lines and settling: "Water molecules adsorb onto metallic surfaces and accumulate in dead legs, on soft
    wetted materials such as fittings and gaskets, and in filter elements." and "This adsorption will also lead to long
    system drydown times."
- CCQM-P193, BIPM pilot study (Brewer et al., NPL and NOAA), "10 µmol mol-1 water vapour in nitrogen":
  https://www.bipm.org/documents/20126/44396524/CCQM-P193.pdf/500c4369-b14e-ae22-762b-f1a99bece7eb
  - p.1: "The calibration of such instruments is a difficult exercise because of the very limited availability of
    accurate water vapour standards."
  - p.4: "This approach circumvents the challenges encountered in preparing static water standards in high-pressure
    cylinders, as hydrogen does not suffer the same adsorption losses."
  - Counterpoint, p.3 and p.7: 15 mixtures were "prepared by a speciality gas company ... in 10 litre aluminium
    cylinders (Luxfer)". The travelling standards were chosen for "the lowest drift rates". Their "maximum drift 0.43
    nmol mol-1 day-1 corresponds to a drift of 0.8% over 6 months".
  - So cylinders selected and characterized by a national lab can be stable at 10 ppm. Off-the-shelf certification
    tolerances (about ±10%) are much looser.
- VICI Dynacal brochure (sells the competing method, so biased), Dynacal PDF URL above, p.2: "Bottled standards can
  also have problems arising from degradation of the standard within the cylinder, from changes in the concentration
  levels as the cylinder pressure changes, and from interaction of calibration components and surfaces."

#### Could not find

- **Water emission rates:**
  - Any vendor's published water emission rate in ng/min per cm or per device at a stated temperature (VICI TechNote
    1001 and the rate table are not online).
  - KIN-TEK HRT, ELHRT and LFH water rates in ng/min.
  - A recommended water operating temperature for Dynacal or KIN-TEK tubes. The only one is G-Cal water: "50-80ºC".
- **Prices:** no public USD price for any VICI, KIN-TEK or Owlstone product (all are quote or contact only), nor for any
  moisture cylinder.
- **Other specs:**
  - Dynacalibrator 190, 230, 340 and 450 specs (their PDFs did not resolve). Owlstone OVG-4 water-specific output.
  - Moisture-cylinder part numbers, blend tolerances and shelf lives from Airgas, Linde/Spectra, Matheson, Mesa,
    Cryogenic Gases or Gasco.
- **Blocked or failed fetches:** https://www.vici.com/calib/ and the envirotech-online KIN-TEK "trace moisture
  standards in reactive gases" article both returned 403. The Nippon Gases AccuDew PDF redirects to a country selector.

### 2B. Liquid-flow evaporators, humidifiers, dew point generators, bubblers and vapor pressure equations

Found by a parallel search; key values spot-checked (Bronkhorst L01 datasheet "min. 5…100 mg/h", Krackeler listing of Sigma-Aldrich Z527068 at $3888.50). Quotes marked (WebFetch) came through a page summarizer and were not re-checked character by character.

Researched 2026-12-16 (UTC), about 18 minutes, search and read only. No one was contacted, nothing was
signed into, quoted or ordered. Quotes marked (WebFetch) come from a page summarizer that was asked for
verbatim text; quotes marked (PDF p. N) were checked by me in text extracted with PyMuPDF from a PDF
downloaded to `/tmp/research/dl3/`. Prices are list prices seen on 2026-12-16 unless stated otherwise.

#### Target, in the units vendors use (my arithmetic)

Assumes sccm at 0 °C and 1 atm (22.414 L/mol), water 18.015 g/mol, 101,325 Pa total pressure, and no
enhancement factor (about 0.5 % at 1 atm). Vapor pressure over ice from Hardy (1998) ITS-90 coefficients
(section F), checked against the PDF; script `/tmp/research/scripts3/frost.py`.

| Case | Water vapor | Liquid water |
|---|---|---|
| 10 ppmv in 1,000 sccm | 0.010 sccm | 0.48 mg/h |
| 10 ppmv in 1,700 sccm | 0.017 sccm | 0.82 mg/h |
| 200 ppmv in 1,000 sccm | 0.20 sccm | 9.6 mg/h |
| 200 ppmv in 1,700 sccm | 0.34 sccm | 16.4 mg/h |

| ppmv at 1 atm | Frost point |
|---|---|
| 1 | -76.2 °C |
| 10 | -60.5 °C |
| 50 | -47.9 °C |
| 100 | -42.1 °C |
| 200 | -35.9 °C |

Reverse direction: 5 mg/h = 0.104 sccm (104 ppmv in 1,000 sccm, 61 ppmv in 1,700 sccm); 50 mg/h = 1.04 sccm
(1,037 / 610 ppmv); a 0 °C dew point at 1 atm is 611 Pa, about 6,030 ppmv.

**Whole envelope: 0.48 to 16.4 mg/h liquid, frost point -60.5 to -35.9 °C.**

#### Summary judgment

| Product | Smallest range | Reaches 0.5 to 16 mg/h (10 to 200 ppmv) directly? |
|---|---|---|
| Bronkhorst µ-FLOW L01 / L01V12 (meter / controller) | 5 to 100 mg/h | Top end only (about 61 to 200 ppmv at 1,700 sccm; 104 to 200 at 1,000 sccm). Below 5 mg/h needs a split/dilution stage. Accuracy wording needs clarifying (see A). |
| Bronkhorst CEM evaporator W-101A (for µ-FLOW) | current page: 1 g/h H2O min, "lower flows on request" | No. The evaporator's stated minimum is about 60x above our top flow; would need dilution or a factory low-flow version. |
| Bronkhorst mini CORI-FLOW ML120V21 | min. full scale 5 g/h, min. flow 50 mg/h, zero stability < ±10 mg/h | No. Zero drift alone is comparable to the whole target. Dilution only. |
| Bronkhorst LIQUI-FLOW L13V12 | 0.25 to 5 g/h | No. |
| Brooks Quantim QMC (Coriolis) | 10 g/h (search summary only) | No. |
| RASIRC RainMaker | 1 sccm water vapor min (2007) | No (1 sccm is about 590 ppmv in 1,700 sccm), and not listed on rasirc.com now. |
| LI-COR LI-610 | dew point 0 to 50 °C | No. Cannot reach frost points; lowest output about 6,000 ppmv. 30x to 600x dilution needed. |
| Michell DG2 / ADG400 / VDS3, Thunder Scientific 3900 | frost points to -75, -80, -100, -95 °C | Yes on humidity level and flow (1 to 10 L/min), but they make humid air or N2 for calibration, not humid Ar/He/H2/C2H4; DG2 is manual; ADG400 (USB serial commands) and VDS3 (USB PC control) are remotely settable; 3900 remote control not checked, and it is no longer sold. |
| Saturator/bubbler + MFC dilution (two-stage) | any, set by saturator dew point and flow ratio | Yes with dilution; this is how NIST and LNE-Cnam reach ppm levels (section E). |

#### A. Bronkhorst CEM and the smallest matching liquid flow controllers

**CEM concept, ranges and claims** (Bronkhorst "CEM Liquid Delivery System with Vapour Control" brochure,
distributor copy: https://www.insatech.com/media/zd4jxgsf/cem-system_bu_e.pdf; undated)
- System range (PDF p. 1): "vaporising liquid flows from 0,25 to 1200 g/h of water".
- Pairing (PDF p. 1): "measured by a liquid mass flow meter type µ-FLOW, LIQUI-FLOWTM or mini CORI-FLOWTM."
- Capacity table (PDF p. 2): "W-101A-9N0-K 10 W (for µ-FLOW) 2 g/h liquid 4 ln/min gas"; "W-102A-NN0-K 10 W
  30 g/h liquid 4 ln/min gas"; footnote "depends on liquid and process pressure; table based on water at 1
  atmosphere."
- Liquid meters (PDF p. 2): "Bronkhorst® offers liquid flow meters for 1,5…30 mg/h up to 0,4…20 kg/h of
  water equivalent." (older figure; the current L01 datasheet below says 5…100 mg/h).
- Carrier gas (PDF p. 2): "We advise a certain minimum of carrier gas flow for the transportation of the
  liquid source from the mixing valve into the heat-exchanger"; "approx. 10 ln/min and 4 ln/min respectively
  for the smaller units." The minimum-gas diagrams did not extract as text.
- Evaporator (PDF p. 2): "(Tmax 200°C / Pmax 100 bar)". Connections options include "1/8” OD compression
  type" and "1/4” Face Seal female/male".
- Response and humidity claim (PDF p. 3): "virtually any concentration can be made in a matter of seconds
  with high accuracy and repeatability." (PDF p. 4): "the moisture level can be controlled with great
  flexibility from only a few ppm up to virtually 100%". No numeric minimum ppm, accuracy or settling time
  for the CEM itself is given.

**Current CEM range** (Bronkhorst Dutch product page, https://www.bronkhorst.com/nl/producten/damp-flow/cem;
WebFetch): "Capaciteit, vloeistof: Van 1 g/u tot 1200 g/u H₂O ... Op verzoek zijn lagere debieten mogelijk."
(= from 1 g/h to 1,200 g/h H2O; lower flows possible on request), "Capaciteit, carrier gas: Van 50 mln/min
tot 100 ln/min", "Drukclassificatie: 100 bar", "Max. verwarmingstemperatuur: 200°C". English pages
(`/products/vapour-flow/w-101a/`, `/int/products/vapour-flow/cem/`) returned no spec text or 404.

**µ-FLOW L01 (meter)** (datasheet https://products.bronkhorst.com/media/sijinylm/3017-l01-en-datasheet.pdf,
"Last modified 15-12-2026"; PDF p. 1): "Flow range min. 5…100 mg/h max. 0.1…2 g/h (liquid, flow based on
H2O)"; "Accuracy ±2% FS (based on sensor max)"; "Repeatability < 0.2% FS (typical H2O)"; "Turndown ratio up
to 1:20"; "Response time (sensor) ≤ 2 sec."; "Warm-up time 30 minutes"; "Pressure rating (PN) - in barg 400".
**Open question:** "based on sensor max" could mean ±2 % of 2 g/h (±40 mg/h, larger than our whole range)
rather than ±2 % of a 100 mg/h calibrated range (±2 mg/h, ±12 % at 16 mg/h). Ask Bronkhorst before relying on it.

**µ-FLOW L01V12 (controller)** (LIQUI-FLOW brochure incl. µ-FLOW,
https://products.bronkhorst.com/media/gvld1eh1/960021-liqui-flow-en.pdf): PDF p. 3 table "Liquid Mass Flow
Controllers; PN100 ... L01V12 5…100 mg/h 0,1…2 g/h"; "Accuracy, standard (based on actual calibration) L01
Series ±2% FS"; "Turndown L01/L10 Series 1: 20 (5 … 100%)"; "Settling time (controller) L01 Series 2…4
seconds"; "L13V12 / L13I+C2I 0,25…5 g/h 5…100 g/h". PDF p. 2: "μ-FLOW series thermal ... ranges from 5…100
mg/h up to 0,1…2 g/h with a pressure rating up to 400 bar."

**mini CORI-FLOW ML120V21** (datasheet https://products.bronkhorst.com/media/e55puy4u/3154-ml120v21-en-datasheet.pdf,
"Last modified 26-11-2026"; PDF p. 1): "liquid: 0…200 g/h"; "Accuracy ±0.2 % Rd (liquids)"; "Turndown ratio up
to 1:100"; "Settling time (in control, typical) 80 ms"; "Zero point stability (ZS) < ±10 mg/h"; "Full scale
(FS) value is user-configurable (5...200 g/h)". So the lowest controllable flow is about 50 mg/h, with ±10 mg/h
zero drift: not usable for 0.5 to 16 mg/h without dilution.

**Price:** none public for any Bronkhorst item. Not a DigiKey/McMaster item; Bronkhorst USA is the vendor.

#### B. RASIRC

- RainMaker Humidification System (2007 news item, https://www.azonano.com/news.aspx?newsID=4917, dated Sep 12
  2007; WebFetch): "adding between 1 sccm (0.0008 grams/minute) and 1000 sccm (0.8 grams/minute) of water
  vapor into a carrier gas stream"; "It can humidify inert, corrosive, and flammable gases, such as hydrogen
  and oxygen". Membrane-based (non-porous hydrophilic membrane). No accuracy or carrier-flow figure found.
  The 1 sccm floor is about 590 ppmv in 1,700 sccm, so it would need a dilution stage too.
- RASIRC Steamer '02 (datasheet hosted by DTU Nanolab,
  https://labadviser.nanolab.dtu.dk/images/2/2c/RASIRC_Steam_generator.pdf; PDF p. 1): "Flow rates up to 50 slm";
  order example (PDF p. 2) "Flow Rate Range of 2.5 slm to 25 slm". Steam for oxidation, far too large.
- **Current status:** rasirc.com (WebFetch of http://rasirc.com/) lists only "BRUTE® Hydrazine", "BRUTE®
  Peroxide" and "Peroxidizer®"; RainMaker is not listed. I found no current RainMaker datasheet or price.

#### C. LI-COR LI-610 portable dew point generator

Spec page https://www.licor.com/products/gas-analysis/LI-610/specs (fetched and parsed by me):
- "Dew Point Range: 0 to 50 °C (limited to 35 °C below the cooling water temperature)" [sic, as printed]
- "Accuracy: ± 0.2 °C (0-50 °C)"; "Stability: <0.02 °C per day at 25 °C typical"
- "Response Time: Typically 15 seconds per °C when changing from ambient to a higher dew point; 30 seconds
  per °C for dew points lower than ambient"
- "Flow Rate: Adjustable; typically 2.0 liters per minute"; "Maximum Input Flow: 2 liters per minute."
- Product page https://www.licor.com/products/gas-analysis/LI-610 (WebFetch): air is "bubbled through water
  reservoirs in two nickel-plated condensers", "controlled to the target dew point by Peltier thermoelectric
  coolers"; "An internal pump provides typical flow rates of 0 to 2.0 liters per minute."
- Price: not public ("Get a Quote"). A search summary said it is discontinued; the LI-COR page does not say so.
  Status unverified.

**Verdict:** it cannot reach ppm level. Its floor is a 0 °C dew point, about 6,030 ppmv at 1 atm; 10 to 200
ppmv needs frost points of -60 to -36 °C. It would need a 30x to 600x dilution, and it is built for air
with an internal pump and plastic tubing (my judgment: not a fit for a flammable H2/C2H4 stream).

#### D. Trace-moisture and low-frost-point generators; Brooks

**Michell Instruments** (dew-point generator datasheet set, 2023, third-party mirror:
https://propribory.ru/static/upl/05-07-2024/KvbhVQjCfvgKphhK/Michell_Instruments_Dew-Point_Generators_EN_Datasheet_v1.pdf;
Michell page https://www.processsensing.com/en-us/products/dew-point-generators.htm)
- DG2 (PDF p. 1): "two stages of gas-flow mixing which allow it to generate dew points down to -75 °Cdp";
  "Humidity range -75...+20 °Cdp"; "Gas output 1...5 Nl/min (2.1...10.6 scfh) air @ 0.5...1 barg"; "Simple
  operation through manual flow mixing". Manual valves, so not software-set. One distributor (Alpha Controls)
  lists it as no longer available.
- ADG400 (PDF p. 2): "Output Range -80 °C...+20 °C dew point"; "Output Stability < 0.05 °C"; "Repeatability
  0.5 °C"; "Gas Input Requirements Compressed air from PSD2 Pressure Swing Dryer"; "Gas Output Flow Rate 5
  Nl/min from -80 °C...-10 °C frost point"; "Change set points using serial commands via built-in USB port";
  "Gas Connections 6 mm Swagelok® Tube". "based on the volumetric mixing of dry and wet gases. It gives the
  fastest response when changing between set points".
- VDS3 (PDF p. 3): "-100...+20 °Cdp"; "Output stability ±0.5ºC"; "Humidity injection is achieved by a liquid
  mass flow controller and controlled evaporation system"; "Required gas supply 30 Nl/min (63.6 scfh) @ 4.8
  barg (70 psig) pressure and <13.8 ppbV"; "Gas output 10 Nl/min".
- No prices public. All three output humid air (or the supplied dry gas), sized for hygrometer calibration.
  Feeding air into the growth gas would add O2/N2; using one would mean running it on Ar/He (not stated as
  supported) or using it only to calibrate the in-line hygrometer.

**Thunder Scientific 3900** (Alpha Controls page,
https://www.alphacontrols.com/products/3900-two-pressure-two-temp-low-humidity-generator; WebFetch):
"frost/dew point range of –95.0 °C to 10.0 °C"; "0.05 to 12000 PPMv"; uncertainty "(–70 to 10 °C) 0.1 °C";
flow "0.1 to 5 L/min" (option "0.5 to 10 L/min"); "NIST proven two-pressure principle"; "This product is no
longer sold" (successor: 3920). No price. The 3920 datasheet link at atecorp returned 404.

**MBW:** only a research paper on MBW's own low-range primary generator (Int. J. Thermophys. 2018,
https://link.springer.com/article/10.1007/s10765-018-2436-6; search summary: -90 °C frost point, 4.5 L/min);
no commercial MBW generator datasheet found. **Edgetech:** nothing found. **Vaisala HMK15:** salt calibrator,
not relevant (as noted in the brief).

**NIST Hybrid Humidity Generator** (reference, not a product; NIST SP 250-83r1,
https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.250-83r1.pdf, PDF p. 4): "water amount
fractions (water mole fractions) ranging from 1.0×10−7 to 0.57 using calibration gas flows up to 150
standard liters per minute"; "For frost points at or below –10.3 °C, the water-vapor/air mixture is produced
by mixing metered streams of moist air produced by the two-pressure method with purified, dry air."

**Brooks Instrument:** the Quantim pages failed (one 404, one over the 10 MB fetch limit). A search summary
reported the current Quantim QMC liquid range as "10 - 27,000 gram/hr" with 0.2 % of rate accuracy, and older
material claiming 1 g/h; I could not verify either on a Brooks page. Either way it is far above 16 mg/h. No
Brooks water-vapor delivery product with a published low range was found.

#### E. Bubblers/saturators, temperature control, output stability, two-stage dilution

**Hardware (316L, VCR):**
- Sigma-Aldrich (Aldrich) Z527068, 300 mL. Krackeler listing https://krackeler.com/catalog/sigma/ALDRICH/Z527068
  (WebFetch): "Vertical, dual-valve bubblers equipped with a 1/2 in. fill port and 1/4 in. VCR inlet and outlet
  valves"; "the inlet and outlet have female VCR fittings"; "316L stainless steel"; "$3888.50". No pressure
  rating shown.
- Sigma-Aldrich Z553360, 1.2 L. https://krackeler.com/catalog/sigma/ALDRICH/Z553360 (WebFetch): same valve and
  fitting text; "Operating temperature: -40° to +160°F (-40° to +71°C)"; leak test at "250 psig inlet
  pressure"; "Not DOT rated"; "$4646.00".
- Sigma-Aldrich Z557870, 100 mL: seen in search results only, not verified.
  (sigmaaldrich.com pages timed out from the runner.)
- Gelest zBUB-S-0150 (150 mL), zBUB-S-1000 (1 L), zBUB-S-4000 (4 L). https://www.gelest.com/?p=25639 (WebFetch):
  "fabricated from 316L stainless steel, rated at 260psi"; "Valve connections are SS-4-VCR-3; Fillport is
  modified SS-8-VCR-1-8."; "They have both above liquid level access and dip tubes."; "manufactured to DOT
  specification DOT-4B 260". No price shown.
- Strem 08-96-4153, "Stainless steel bubbler, 150ml, vertical, electropolished with fill-port, PCTFE valve
  stem tip with rotated handles" (CymitQuimica,
  https://cymitquimica.com/products/08-96-4153/stainless-steel-bubbler-150ml-vertical-electropolished-with-fill-port-pctfe-valve-stem-tip-with-rotated-handles/;
  WebFetch): "3,441.00€VAT not included". Fittings not stated. Search snippets (not opened) gave Strem 96-4149
  (150 mL, dip tube cut to 5 cm) at $2,343 and 98-0276 (150 mL, 315 °C valves) at $2,707 on ChemicalBook,
  March 2024. Fisher Scientific listings of Strem bubblers returned 403 (bot block).
- None of these are DigiKey or McMaster parts. All are sized for organometallic precursors; for water a
  small 316L/VCR bubbler or a permeation-tube saturator would do.

**How saturator temperature is held:** Peltier (LI-610, above: condensers "controlled to the target dew point
by Peltier thermoelectric coolers"); liquid bath (NIST HHG, SP 250-83r1 PDF p. 4: saturator "immersed in a
temperature-controlled bath stable to within 1 mK"; LNE-Cnam generator: "5 m of silicone tubing immersed in
water", humid gas "saturated at 28 ◦C").

**Bubbler output depends on temperature, flow, level and pressure:**
- US 4,436,674 "Vapor mass flow control system", https://patents.google.com/patent/US4436674A/en (WebFetch):
  "correction factors, dependent upon bubbler geometry, temperature, liquid level, and flow rate"; "simple
  changes in atmospheric pressure can produce undesirable errors in the vapor mass flow"; "significant
  evaporative cooling which requires ten to fifteen minutes to stabilize the temperature".
- Bronkhorst CEM brochure (above, PDF p. 3, vendor claim): bubbling "requires optimium pressure and temperature
  control of the bubbler system, which is expensive. Moreover, the response time is very slow, the absolute
  accuracy is low and the bubbler system has a poor long term stability."
- Counterpoint: Kamphorst, Palings, Wagner, van Ommen, "Saturation behavior in a bubbler-based vapor delivery
  system", J. Vac. Sci. Technol. A 44(4), 043411 (2026), https://doi.org/10.1116/6.0005484 (record:
  https://repository.tudelft.nl/record/uuid:363276b1-bc1c-4f14-a0f3-3aa4b60a0ab7; WebFetch of abstract): N2
  through water, stainless bubbler, 1 atm; "Saturation of the outlet stream was tested as a function of inlet
  gas flow rate and vessel fill level"; "outlet measurements showed near-complete saturation across all tested
  conditions." So a well-sized water bubbler saturates; the error budget is then temperature and pressure.
- I found no source saying a bubbler alone is unstable specifically at ppm levels; the problem at ppm is that a
  saturator at any convenient temperature gives thousands of ppmv, so ppm needs dilution.

**Two-stage (saturate at a set dew point, then dilute):**
- NIST SP 250-83r1 (PDF p. 8): "The divided-flow method [6] involves diluting the saturated gas with dry gas
  using precisely metered streams of gas. Such a technique allows generation of arbitrarily low humidity values
  while operating the saturator at convenient temperatures."
- Berg, Chiodo, Georgin, "Silicone tube humidity generator", Atmos. Meas. Tech. 15, 819-832 (2022),
  https://doi.org/10.5194/amt-15-819-2022, CC BY 4.0 (PDF p. 1, abstract): "uses mass ﬂow controllers to mix a
  stream of dry gas with a stream of humid gas saturated at 28 ◦C"; "mole fractions in the range of 0.7×10−6 <
  x < 9000×10−6, without using low temperature or high pressure"; "At mole fractions of 50×10−6 < x < 5000×10−6,
  the generator's output mole fraction xgen agreed to within 1 % with the value xcm measured by a calibrated
  chilled-mirror hygrometer". The MFC calibration sets the accuracy ("after correcting the calibrations of the
  mass ﬂow controllers that determined the mixing ratio"). This is the closest published template for a
  software-set 10 to 200 ppmv source, and it uses no liquid flow controller.
- Michell DG2 (two mixing stages) and VDS3 (liquid MFC + controlled evaporation + three-stage MFC dilution) are
  commercial versions of the same idea.
- Scale check (my arithmetic, x_out ≈ x_sat × Q_wet / Q_total): with a saturator at a 0 °C dew point (about
  6,030 ppmv), the wet stream must run 1.7 sccm (10 ppmv in 1,000 sccm) to 56 sccm (200 ppmv in 1,700 sccm), a
  34:1 span. That is at the bottom edge of a 100 sccm MFC, so plan two wet-side MFCs (for example 10 and 100
  sccm) or a second dilution stage. The wet carrier should be the inert gas (Ar/He), not H2 or C2H4.

#### F. Vapor-pressure equation sources

- **Wagner and Pruss 1993** (IAPWS saturation properties, ITS-90): "International Equations for the Saturation
  Properties of Ordinary Water Substance. Revised According to the International Temperature Scale of 1990.
  Addendum to J. Phys. Chem. Ref. Data 16, 893 (1987)", J. Phys. Chem. Ref. Data 22, 783 (1993),
  https://doi.org/10.1063/1.555926, free reprint https://srd.nist.gov/jpcrdreprint/1.555926.pdf. Form:
  ln(p/pc) = (Tc/T)(a1 τ + a2 τ^1.5 + a3 τ^3 + a4 τ^3.5 + a5 τ^4 + a6 τ^7.5), τ = 1 - T/Tc (form as given on
  https://cires1.colorado.edu/~voemel/vp.html; the PDF's equation did not extract as text). PDF p. 5 (journal p. 786):
  "Tc = 647.096 K", "pc = 22.064 MPa", "at = -7.85951783" [a1, OCR]. PDF p. 6 (journal p. 787): valid
  "273.16 K:S:; T:S:; 647.096 K" [OCR of 273.16 K ≤ T ≤ 647.096 K]. **Liquid water only, above the triple
  point: it does not cover frost points.** Over ice, the IAPWS equivalent is Wagner, Riethmann, Feistel,
  Harvey, "New Equations for the Sublimation Pressure and Melting Pressure of H2O Ice Ih", J. Phys. Chem. Ref.
  Data 40, 043103 (2011), https://doi.org/10.1063/1.3657937 (metadata checked on Crossref; text not read).
- **Buck 1981:** A. L. Buck, "New Equations for Computing Vapor Pressure and Enhancement Factor", J. Appl.
  Meteorol. 20(12), 1527-1532, https://doi.org/10.1175/1520-0450(1981)020%3C1527:NEFCVP%3E2.0.CO;2 (Crossref
  verified). The AMS page returned 403 and no open PDF or abstract was found, so I could not quote Buck's own
  accuracy statement. Equation forms as quoted on https://cires1.colorado.edu/~voemel/vp.html (WebFetch):
  water "e_w = 6.1121 e17.502 t / (240.97 + t)" and ice "e_i = 6.1115 e22.452 t / (272.55+t)" (t in °C, hPa;
  exponent is 17.502 t/(240.97 + t)); that page notes the Buck formulations "include an enhancement factor".
- **Hardy 1998:** B. Hardy, "ITS-90 Formulations for Vapor Pressure, Frostpoint Temperature, Dewpoint
  Temperature, and Enhancement Factors in the Range -100 to +100 C", Proc. Third Int. Symp. on Humidity &
  Moisture, Teddington, April 1998. Thunder Scientific's own URL
  (https://www.thunderscientific.com/tech_info/reflibrary/its90formulas.pdf) returned an HTML page, not the PDF;
  copy used: https://www.label.pl/po/its90form.pdf. Water (PDF p. 2-3, eq. 2): ln e_s = Σ(i=0..6) g_i T^(i-2) +
  g7 ln T, ITS-90 coefficients "g0 = -2.8365744x103" ... "g7 = 2.7150305"; accuracy (PDF p. 3): "within 0.05
  ppm from –100 to 100°C" of Wexler's formulation, "Since this is more than 2 orders of magnitude below
  Wexler's stated experimental uncertainties, his estimates of uncertainty remain applicable". Ice (PDF p. 3,
  eq. 3): ln e_i = Σ(i=0..4) k_i T^(i-1) + k5 ln T, "k0 = -5.8666426x103" ... "k5 = 6.7063522x10-1"; "within
  0.3 ppm from –100 to 0.01°C". Equation forms reconstructed from garbled PDF text and matched to the
  coefficients; the frost-point table above uses them.

#### Could not find

- Any Bronkhorst, Michell, Thunder, LI-COR or Brooks price; the RainMaker's current status beyond its absence
  from rasirc.com; a W-101A-specific minimum liquid flow or minimum carrier-gas curve (diagrams not in text);
  a numeric CEM accuracy or settling time; the meaning of "±2% FS (based on sensor max)" on the L01.
- Brooks Quantim specs on a Brooks page; Thunder 3920 datasheet (404); Edgetech or commercial MBW generators.
- Buck 1981 full text or abstract (AMS 403).
- Pressure rating for the Sigma bubblers; fittings for the Strem bubblers; Fisher listings (403).
- A source stating bubbler output is unstable specifically at ppm level.

## 3. Vaisala DMT153 dew point transmitter

Datasheet B212905EN-B (© Vaisala 2026): https://docs.vaisala.com/access/sources/ud/document?aton_code=B212905EN
(redirects to a viewer; PDF at https://docs.vaisala.com/api/khub/documents/5HUip59nJ_gvbL2b1ip6mQ/content).
Product page: https://www.vaisala.com/en/products/dew-point-transmitter-dmt153. Launched March 2026
(https://www.vaisala.com/en/news/2026-03/vaisala-launches-dmt153-dew-point-transmitter-ultra-dry-processes).

- Range, p. 2: "Measurement range −80 … −20 °C (−112 … −4 °F) Td/f (non-calibrated range −100 … +20 °C
  (−148 … +68 °F) Td/f)". Sensor: "DRYCAP® 180U".
- Accuracy, p. 2: "−80 … −40 °C (−112 … −40 °F) ±2 °C (3.6 °F) Td/f" and "−40 … −20 °C (−40 … −4 °F)
  ±3 °C (5.4 °F) Td/f"; footnote: "Including calibration uncertainty, hysteresis, non-linearity, and
  repeatability."
- Response, p. 2: "Typical response time 63 % [90 %] at gas temperature +20 °C (+68 °F) and pressure of
  1 bar: −20 … −80 °C Td/f 30 s [7.5 min] −80 … −20 °C Td/f 2 s [5 s]". So wetting (dry to wet) is
  2 s [5 s]; drying (wet to dry) is 30 s [7.5 min].
- Stability, p. 2: "Better than ±2 °C (3.6 °F) Td/f/ year".
- ppmv output, p. 2: "Water concentration (ppmv or ppbv) 3)" and "Water mass fraction (ppmw) 3)", with
  footnote 3: "Calculated on a wet basis." Measurement cycle "1 s"; resolution "0.01 °C Td/f at digital
  output"; warm-up "10 min (15 min to full specification)".
- Temperature, p. 2: "Operating temperature −40 … +70 °C (−40 … +158 °F)"; the accuracy chart's gas
  temperature axis runs to +70 °C ("Area not recommended for continuous measurement" marked). No separate
  maximum gas temperature is stated; the exhaust must be cooled to below 70 °C before the probe.
- Pressure, p. 2: "Operating process pressure 0–50 bar (0–725 psi), absolute". FAQ: ppm outputs need "the
  pressure setting for DMT153 is representative of the actual measurement environment."
- Gases, p. 2: "For air, nitrogen, argon, helium, oxygen, and vacuum 2) 3)"; footnote 2: "Consult Vaisala
  if other chemicals are present. Consider safety regulations with flammable gases. DMT153 is not
  Ex-certified for use in potentially explosive environments." Hydrogen and ethylene are not on the list:
  a question for Vaisala before the growth exhaust goes through it.
- Flow, p. 2: "Sample flow rate No effect on measurement accuracy". FAQ
  (https://www.vaisala.com/en/blog/2026-05/frequently-asked-questions-about-vaisala-dew-point-transmitter-dmt153):
  "When using a sampling cell, maintain a continuous flow (>1 l/min) so the cell is constantly refreshed
  and does not act as a stagnant volume."
- Outputs and mounting, pp. 1-3: "RS-485 digital output with Modbus RTU support", "Voltage (V) and
  current (mA) analog outputs"; threads "ISO G1/2"", "1/2" NPT", "3/4"-16 UNF"; sampling cells include
  "Sampling cell with 1/4" Swagelok VCR connectors DSCVCR14" and "Sampling cell with Swagelok male
  connectors for 1/4" tubing DMT242SC2"; "NW40 mounting flange 225220SP".
- Price: not public. The store page (https://store.vaisala.com/en/products/DMT153) showed no price to the
  runner; the product page has a "Buy now" link only.
- **[computed]** What the frost point accuracy means in ppmv at 1 atm (Hardy 1998 ice equation, section
  2B; script `/tmp/research/scripts/frostacc.py`):

  | Water | Frost point | Spec band | ppmv range |
  |---|---|---|---|
  | 5 ppmv | -65.5 C | ±2 C | 3.8 to 6.6 (-25 % / +33 %) |
  | 10 ppmv | -60.5 C | ±2 C | 7.6 to 13.1 (-24 % / +31 %) |
  | 50 ppmv | -47.9 C | ±2 C | 39 to 64 (-22 % / +27 %) |
  | 100 ppmv | -42.1 C | ±2 C | 79 to 126 (-21 % / +26 %) |
  | 200 ppmv | -35.9 C | ±3 C | 144 to 277 (-28 % / +38 %) |

  So the DMT153 is good for trending, baseline and fault checks, but its absolute ppmv is only good to
  roughly ±25 to 35 %. A metered source (O2 MFC with complete conversion, or saturator plus MFC dilution)
  should set the absolute value; the hygrometer confirms it. Its 7.5 min t90 when drying also means a
  step down in water reads slowly; a step up reads in seconds.

## 4. Catalytic H2 + O2 recombiner (deoxo) and where Robofurnace added O2

### 4.1 Robofurnace: injection point and conversion

- Where the O2 joined: one MFC among 4 to 10, all merged before the reactor: "all the output lines merge
  to a single line before the reactor entry" ("Gas delivery system", PMC3838427). So the 0.5 % O2 in He
  entered with the ethylene, hydrogen and helium in one line.
- Where it reacted: "which reacts with H2 in the heated zone of the reactor" ("Water vapor control
  system"). There was no separate preheater in Robofurnace; the paper's moving furnace and single tube
  are the only heated zone described.
- Conversion: not measured or reported. The main text gives no O2-flow-versus-water data; it points to
  "Figure S3 in the supplementary material" for the water system, which was not read (AIP supplement).
  The water level was read from the Kahn Cermet II hygrometer, which the text places "downstream" and the
  Figure 11 caption "upstream of reactor".
- The preheating version is Nessim et al. 2012 (section 1.5), cited by Robofurnace as ref. 18; its
  details were not read (closed).
- **[inference, not a quote]** With the O2 mixed into the ethylene line and burned only in the growth
  zone, some O2 may oxidize ethylene rather than H2 and the water would form at the sample's own
  temperature; neither Robofurnace nor Li 2016 reports the split. A room-temperature catalytic
  recombiner on the H2 line, before ethylene joins, would remove that question.

### 4.2 Deoxo catalysts, packaged units, and recombination as a water standard

Found by a parallel search; spot-checked: the Matheson 64-1000 datasheet ("usually accomplished at room temperature", "less than one ppm", "Maximum O2 removal = 1% by volume.") and the store page's price meta tag ("product:price:amount" content="884.09", page default part SEQ641008), and Krackeler's $602.97 and $1444.30 for Sigma-Aldrich 205745.

Searched 2026-12-16 (UTC), product and literature research only: no contact, no sign-in, no quote request,
no order. Quotes are verbatim from the PDF text (page numbers given) or from the fetched web page. Items
marked "search summary only" were not confirmed on the page itself and should not be quoted as is.

#### Bottom line

- **Room temperature: yes, for packaged hydrogen-only deoxo units, by vendor claim.** Matheson's Model
  64-1000 series says the reaction "is usually accomplished at room temperature" and delivers H2 with
  "less than one ppm of Oxygen" from up to 1 vol% O2 at the inlet. Trajan's (formerly CRS) Infinity H2
  says it "removes oxygen from hydrogen at ambient temperature" to "Oxygen < 5 ppb". Neither unit traps
  the water: both say to put a moisture trap downstream.
- **Bulk catalyst datasheets are more conservative.** BASF's Pd deoxo grades (R4586, R4578, Purivate Pd15)
  all give "Typical reaction temperatures ... 50 – 100°C". BASF's web table gives "> 30°C" for DeOxo
  with H2 addition. Only BASF's Pt grade (DeOxo R, R4755) says the temperature "might be as low as ambient
  temperature". No BASF or JM document found gives an outlet O2 number or a space-velocity limit.
- **Known-ppm water by catalytic recombination is an established calibration method**, but the
  published one (NOAA, Rollins et al. 2011) uses a *heated* Pt surface (200 °C for full conversion;
  incomplete below 100 °C on bare Pt metal, in air, with H2 as the limiting reagent). Industrial
  semiconductor water vapor generators (Fujikin) run Pt-coated reactors at 350 to 450 °C.
- **For this instrument (my arithmetic, not a source):** 200 ppmv H2O in 1,700 sccm is 0.34 sccm H2O,
  which needs 0.17 sccm O2 (17 sccm of 1 % O2 in Ar). If that goes into, say, 500 sccm H2, the deoxo inlet
  is about 330 ppm O2, far below Matheson's 1 % limit. Matheson's "< 1 ppm" outlet then implies at least
  99.7 % conversion at that inlet level. Adiabatic rise from BASF's -242 kJ/mol H2O and cp about
  29 J/(mol K) for an H2-rich gas: about 17 K per 1,000 ppm O2 (about 170 K per 1 % O2), so about 5 K at
  330 ppm. The exotherm matters at percent-level O2 only.
- **Main caveat for a "known" water value:** porous alumina supports hold water, so expect a lag after
  start-up and set-point changes; an old moisture-standard patent rejected supported Pd and Rh for exactly
  this reason (quote in (c)). Verify the delivered water with a hygrometer (or the downstream O2 with a
  trace O2 sensor) rather than assuming 100 % conversion.

#### (a) Catalog Pd or Pt on alumina catalysts and vendor deoxo statements

| Vendor | Product / part no. | URL | Price (USD, date seen) | Temperature | Outlet O2 / conversion claim | Flow / SV | Form |
|---|---|---|---|---|---|---|---|
| Sigma-Aldrich (Merck) | 205745, Palladium on alumina, 0.5 wt. % loading, 3.2 mm, pellets | https://www.sigmaaldrich.com/US/en/product/aldrich/205745 (timed out from the runner; no Sigma price seen) | Via distributor Krackeler: 45-205745-50G, 50 g, $602.97; 45-205745-250G, 250 g, $1,444.30 (2026-12-16), https://krackeler.com/catalog/sigma/ALDRICH/205745 | Not stated | None (research chemical, not a rated deoxo product) | Not stated | 3.2 mm pellets, glass bottle |
| Thermo Scientific Chemicals (Alfa Aesar) | 038786.14, Palladium, 0.5% on 3.18 mm (0.125 in) alumina pellets, reduced; Fisher US cat. AA3878614 | https://www.fishersci.com/shop/products/palladium-0-5-3-18mm-0-125in-alumina-pellets-reduced-thermo-scientific/AA3878614 (403 from the runner) | US price not seen; UK 25 g listed at GBP 392.96 (search summary only) | Not stated | None | Not stated | Pre-reduced pellets |
| BASF | 0.5% Pd/AT R4586 "DeOxo D" | https://download.basf.com/p1/8a8082048fa5910c018fc44d68ea6428/en/0.5%2525_PdAT_R4586DeOxo_D_Datasheet | Not public; drums only (25 kg, 180 kg) | 50 to 100 °C typical, 500 °C max | None stated | None stated | 3 x 3 mm tablets |
| BASF | 0.3% Pd/AS R4578 "DeOxo DS3" | https://chemical-catalysts-and-adsorbents.basf.com/dam/jcr:43e1c197-c9a6-4975-bb96-b21fa3d486fa/BF-10621_BASF_0.3-Pd_AS-R4578_2024-01.pdf | Not public; drums (30 kg, 140 kg) | 50 to 100 °C typical, 500 °C max | None stated | None stated | 2.4 to 4 mm spheres, pre-reduced |
| BASF | Purivate Pd15 S 2-4 mm (0.15 % Pd) | https://download.basf.com/p1/8a808263938c2cec0193aa875be300d7/en/Purivate%E2%84%A2_Pd15_Spheres_2_-_4_mm_Technical_Data_Sheet_English.pdf | Not public; drums (25 kg, 140 kg) | 50 to 100 °C typical, 300 °C max in H2 | None stated | None stated | 2 to 4 mm spheres |
| BASF | 0.3% Pt/AT R4755 "DeOxo R" | https://chemical-catalysts-and-adsorbents.basf.com/dam/jcr:b2ec30b4-c9b7-4f50-a3e0-9fdba4aa3e43/BF10562_0.3-Pt_AT-R4755_R20-12.pdf | Not public | 130 to 200 °C in urea service; "as low as ambient" otherwise; 500 °C max | "quantitatively remove" (general) | None stated | 3 x 3 mm tablets |
| BASF | PuriStar R0-20 | Guideline: https://chemical-catalysts-and-adsorbents.basf.com/dam/jcr:4dd6ddc8-9763-4198-af46-349f13043fb3/BF-10445_PuriStarR0-20_TechnicalGuideline_Rev2020-07.pdf ; web table: https://chemical-catalysts-and-adsorbents.basf.com/global/en/adsorbents/petrochemical-purification/purification-products-for-sustainability-markets | Not public | "> 30°C" for DeOxo with H2 addition (web table); activation at about 120 °C | "Enables meeting pipeline O2 specs" (no number) | None stated | Industrial beds |
| Johnson Matthey (purification pages now redirect to Honeywell) | PURAVOC GREEN | https://matthey.com/jm-tech-supporting-shell | Not public | "relatively low temperatures" (no number) | "to meet oxygen specifications" (no number) | None stated | Not stated |

Quotes:

- **Sigma-Aldrich 205745** (Krackeler page): "Palladium on alumina (Pd/Al2O3) (0.5 wt % loading, 3.2 mm, pellets)
  is a widely utilized catalyst"; application given is "Pd/Al2O3 can be used as a catalyst in the
  enantioselective hydrogenation reaction." No deoxo, temperature or outlet statement. (Search summaries
  also mention Sigma 520667, 0.5 % Pd on alumina, and 520675, spheres; not checked.) Note: an unreduced
  catalyst may need activation; BASF's R0-20 guideline activates in H2 at about 120 °C (below).
- **BASF R4586 DeOxo D** (p. 1): "R4586 is typically used for the conversion of hydrogen in the presence of
  oxygen to form water (De-oxo reaction)"; "This reaction can be applied in the production of pure hydrogen
  or in the production of inert gases like N2 or He, when adding hydrogen to remove oxygen."; "Due to the
  high exotherm of reaction (1), proper instrumentation and safety measures always need to be put in place
  to assure full control of the reaction."; "Typical reaction temperatures are in the range of 50 – 100°C /
  120 – 210°F. The maximum allowable temperature is 500°C / 930°F." Reaction (1) is given as
  "H2 + ½ O2 → H2O (v) (∆RH) = - 242 kJ/mol".
- **BASF R4578 DeOxo DS3** (p. 1): "The material is delivered dry and pre-reduced."; "This reaction can be
  applied in the production of pure hydrogen (e.g. as green hydrogen)"; "Typical reaction temperatures are
  in the range of 50 – 100°C / 120 – 210°F."
- **BASF Purivate Pd15** (p. 1): "Purivate™ Pd15 is a newly developed catalyst for the removal of oxygen by
  reaction with hydrogen (De-oxo reaction) with a focus on H2 generated in electrolysis."; "Typical reaction
  temperatures are in the range of 50 – 100°C / 120 – 210°F. The maximum allowable temperature in H2
  containing streams is 300°C / 570°F."
- **BASF R4755 DeOxo R (Pt)** (p. 1): "Alternative uses are the conversion of oxygen with hydrogen or carbon
  monoxide or the conversion of hydrogen with oxygen to quantitatively remove these impurities in the
  respective gas streams."; "Typical reaction temperatures are in the range of 130 – 200°C / 265 – 390°F for
  the application in Urea units. For other applications, the temperature might be as low as ambient
  temperature."
- **BASF PuriStar R0-20 guideline** (p. 2): "The reduction is done by exposing the catalyst to hydrogen at
  temperatures of about 120°C / 250 °F."; (p. 3): "Conditions where there is no flow or only a very small
  flow through the catalyst bed must be avoided. Indeed as all these reactors are typically operated in
  adiabatic mode, the most important way to remove the heat generated during the reaction is the gas flow
  through the bed." Caution: the guideline's start-up text mentions "the hydrogen to acetylene ratio", so
  it is a generic handling guideline, not deoxo-specific. BASF web table (fetched page): operating mode
  "Catalytic “DeOxo” by addition of H2", reaction "H2 + ½ O2 → H2O", condition "> 30°C", feature
  "Enables meeting pipeline O2 specs."
- **BASF Puristar R3-11:** not on BASF's sustainability-markets page (only R3-12, a sulfur guard); no
  datasheet found.
- **Johnson Matthey PURAVOC GREEN** (fetched page): "JM's catalysts will be used to remove trace oxygen to meet
  oxygen specifications."; the catalyst must work at "relatively low temperatures" and with "intermittent
  feed flows"; "PURAVOC GREEN catalysts have been carefully designed to be highly efficient within a broad
  operation envelope". No JM "Deoxo" or PURASPEC product for O2 in H2 was found; the old
  matthey.com purification-by-catalytic-oxidation page returns a 301 to honeywell.com.
- **Shell DO-748** (search summary only, page not fetched): operation "from 50°C up",
  https://www.shell.com/business-customers/catalysts-technologies/resources-library/trade-release-deoxygenation-catalyst-qualified-for-green-hydrogen-purification.html
- **Heraeus HeraPur** (page returned 503; search summary only): low-temperature performance is limited by
  the dew point, since "condensation in the catalyst bed must be avoided",
  https://www.heraeus-precious-metals.com/en/products-solutions/category/hydrogen-systems/hydrogen-purification/
  (Not a concern at 200 ppmv water, whose frost point is far below room temperature.)

#### (b) Packaged inline deoxo cartridges for lab gas lines

| Vendor | Product / part no. | URL | Price (USD, date seen) | Temperature | Outlet O2 | Inlet O2 limit | Flow rating | Fittings | Traps the water? |
|---|---|---|---|---|---|---|---|---|---|
| Matheson | Model 64-1000 series Oxygen Removing Hydrogen Purifier; smallest is 64-1008 (store SKU SEQ641008) | Datasheet: https://www.mathesongas.com/pdfs/gasequipment/Model-64-1000-Oxygen-Removing-Purifiers.pdf ; store: https://store.mathesongas.com/64-1000-series-purifier-for-hydrogen-removes-oxygen/ | $884.09 for SEQ641008 (store, 2026-12-16; a site banner also mentions AUD, the product price is shown in USD) | Room temperature | < 1 ppm | 1 % by volume | 64-1008: 8 SCFH (about 3.8 slpm); 64-1015: 15 SCFH; up to 100 SCFH; 1800 psig max | 1/4 in. FPT (needs male NPT to tube adapters) | No; datasheet says add a Model 450B or 460 moisture purifier downstream |
| Trajan (formerly CRS) | Infinity H2 purifier, 202381-SS (1/4 in. stainless compression); Fisher cat. 50-272-4340 (search summary) | Datasheet PD-1225-G RevB (02/2024): https://chromspec.com/content/TRJ08-Infinity-H2-Purifiers.pdf (same sheet: https://cdn.shopify.com/s/files/1/0767/9441/files/PD-1225-G_RevB_1.pdf); product page: https://www.trajanscimed.com/products/pdpn-1225-g | Not found (Trajan page shows no price; Fisher page returned 403) | Ambient | < 5 ppb at nominal flow | Not stated (marketed for trace O2 from H2 generators) | 0.5 mL/min to 30 SLPM; 1000 psi | 1/4 in. stainless compression | No; says pair with a separate moisture filter |

Quotes:

- **Matheson 64-1000** (datasheet, 1 page, catalog p. 342): "This Oxygen Removing Purifier removes Oxygen as an
  impurity from Hydrogen and delivers Hydrogen with less than one ppm of Oxygen. This catalytic combination
  of Hydrogen and Oxygen is usually accomplished at room temperature and results in the formation of water
  vapor. This water vapor should also be removed with Model 450B or 460 Purifiers installed on the outlet
  side of this Purifier."; "Since the operating principle of these purifiers requires an abundance of
  hydrogen, these units are functional with hydrogen gas only."; "Maximum O2 removal = 1% by volume."; table
  row "64-1008 8 1800 1/4” FPT 5" x 1-1/2"" (Max Flow Capacity SCFH, Max Operating Pressure psig,
  connections, L x D). Store page: "Maximum Allowable Oxygen Level (inlet): 1% by volume".
- **Trajan Infinity H2** (p. 1): "The Infinity H2 Purifier is a self-regenerating purifier that removes oxygen
  from hydrogen at ambient temperature. The reaction consumes the oxygen and creates an excess of water
  vapor. When paired with an additional moisture filter it is the perfect solution for hydrogen
  generators."; "For use at ambient temperatures."; "For use with hydrogen only."; specification row:
  volume "32 cc", outlet "Oxygen < 5 ppb", flow "0.5 mL/min - 30 SLPM", "68.9 bar / 1000 psi",
  "3.175 cm x 8.89 cm", "1/4" stainless steel compression". The catalyst "can be easily contaminated by
  oil, organic solvents, heavy metals, sulfur compounds etc."
- **Not suitable (they trap O2, and in combination units also water):** Matheson PUR-Gas in-line traps
  (SEQPURILOT1 "PUR-Gas In-Line Oxygen (O2) Trap", rated for "He/N2/Ar" with a finite capacity, and the
  combi O2/moisture traps for H2), https://www.mathesongas.com/pdfs/gasequipment/PurGas-In-Line-Purifier-Systems.pdf.
  Agilent OT3-4 / OT1-4, Labclear OxiClear and Supelco 503088 appeared in searches as O2 traps; not opened
  (Agilent returned 403).
- **Not found:** a catalytic-only deoxo cartridge from Restek, Agilent, Supelco, VICI, Entegris, SAES,
  Alltech or Chromres. SAES and Entegris lines were not checked in the time available.

#### (c) Catalytic H2/O2 recombination used to make known water concentrations

- **Rollins, Thornberry, Gao, Hall and Fahey (NOAA), "Catalytic oxidation of H2 on platinum: a robust method
  for generating low mixing ratio H2O standards", Atmos. Meas. Tech. 4, 2059–2064 (2011),
  doi:10.5194/amt-4-2059-2011, CC BY 3.0,** https://amt.copernicus.org/articles/4/2059/2011/amt-4-2059-2011.pdf
  - p. 1 (journal p. 2059): "We describe and evaluate a system for reliably and quantitatively converting
    mixtures of H2 in air to H2O on a heated platinum surface"; range "(≈1 ppm −2 %)"; accuracy "nearly
    that of the available H2 standards (≈±2 %)".
  - p. 2 (p. 2060): "demonstrate the ability to produce H2O concentrations down to ≈0.5 ppm in a flow of
    1500 standard cubic centimeters per minute (sccm)." Catalyst: Pt tubing and Pt gauze (Sigma-Aldrich
    298093), 14 cm long, in a heated copper block.
  - p. 3 (p. 2061): "In all cases 200 ◦C was observed to be sufficient for full conversion"; "greater than
    99 % conversion was observed for flow rates up to 500 sccm with 503 ppm and 2.00 % H2"; "Typically, at
    lower temperatures (<100 ◦C) where H2 was not fully converted to H2O, a small increase (1–2 %) in the
    conversion efficiency was observed upon increasing the catalyst operating pressure."
  - p. 4 (p. 2062): "The time typically required to achieve a steady measurement of H2O after changing the
    H2 flow was 10s." p. 5 (p. 2063): response "consistently less than 10 s".
  - Relevance: same flow range as this instrument (100 sccm through the catalyst, diluted into 1500 to
    2475 sccm), but O2 is in excess and H2 limits (the reverse of a deoxo in H2), and the catalyst is
    non-porous Pt metal, heated. It cites an earlier use for water standards (Mackrodt and Fernandes,
    PTB coulometric humidity generator, TEMPMEKO 2001; not retrieved).
- **Fujikin, US 7,368,092 (assignee Fujikin Incorporated), moisture generator with Pt-coated reactor,**
  https://patentimages.storage.googleapis.com/4d/8b/5a/ce85d21bd0a919/US7368092.pdf
  - p. 13: "hydrogen and oxygen instantaneously react into moisture at a temperature lower than the
    ignition point of the mixed gas without high-temperature combustion"; "can produce more than 1,000
    cc/minute in a standard state"; "hydrogen and oxygen are handled at a temperature, e.g., 400° C., at which
    no spontaneous ignition takes place."
  - p. 14 (exotherm at percent levels): "since the moisture-generating reaction is an exothermic reaction,
    the generated reaction heat will overheat the whole of the reactor shell 1 and the generated vapor
    steam. For example, when water vapor is produced at the rate of 1,000 cc/minute, the temperature of water
    vapor reaches 400-450° C. because of self-heating. If the moisture generation is further increased, the
    temperature of water vapor will exceed 450° C. and approach the ignition point of hydrogen and oxygen or
    560° C., bringing about a very dangerous state." (That is about 3,000 times the 0.34 sccm water needed
    here.)
- **Fujikin, US 7,258,845** (Google Patents page, quotes via the fetch tool), https://patents.google.com/patent/US7258845:
  "the quantity of unreacted H2 is at most some 0.08 percent"; "the temperature of the reactor for
  generating moisture is set at 350° C., for example."; "the ignition point of hydrogen in the reactor is
  about 560° C."
- **Fujikin WVG(FS) product listing**, https://pr.mono.ipros.com/en/fujikin/product/detail/2000387947:
  "is a water generation device that utilizes catalytic reactions for ultra-high purity applications.";
  "Reaction furnace utilizing a catalyst."; "Various interlocks." No conversion, temperature or range on
  the page; the catalog PDF was not retrieved.
- **US 3,804,595 A, gaseous moisture calibration standards** (H2 + N2O over Ag on alumina),
  https://patents.google.com/patent/US3804595A/en: "Catalysts such as palladium and rhodium, supported on
  kaolin, were found to absorb moisture even at high operating temperatures"; "the catalyst chamber is
  maintained at between 120 and 180C"; "The data above show that complete conversion was achieved in all of
  the examples". This is the clearest warning that a supported catalyst stores water and delays a set point.
- **Exotherm and percent-level O2, vendor statements:** BASF R4586, R4578, Purivate Pd15 and R4755 all say
  "Due to the high exotherm of reaction (1), proper instrumentation and safety measures always need to be put
  in place to assure full control of the reaction." Matheson caps the inlet at "1% by volume". BASF's R0-20
  guideline warns against no-flow conditions in adiabatic beds (quote in (a)).
- **Unverified lead:** Kim, Balla, Shin, Kim et al., "A comparison of γ-Al2O3-supported deoxo catalysts for
  the selective removal of oxygen from high-concentration hydrogen streams", Int. J. Hydrogen Energy 51
  (2024) 396–409, doi:10.1016/j.ijhydene.2023.06.227 (closed access; no abstract from Crossref or Semantic
  Scholar). A search summary claimed up to 99.99 % O2 removal and 99.95 % over 500 h on Pd/Al2O3; the
  temperature and inlet O2 could not be checked. Read it before relying on it.

#### Not found or not verified

- Sigma-Aldrich's own US price for 205745 (sigmaaldrich.com timed out); the Krackeler distributor price is
  given instead.
- A price for the Trajan Infinity H2 202381-SS (Fisher 403; Trajan shows no price).
- Any BASF or JM outlet-O2 number, space-velocity (GHSV) limit, or room-temperature rating for a Pd deoxo
  catalyst; BASF's Pd sheets say 50 to 100 °C typical. JM's PURAVOC GREEN page gives no numbers.
- A Fujikin WVG catalog with ppm range or O2 conversion figure; any SEMI, ISO or ASTM standard that uses
  catalytic recombination to set a ppm water value.
- A peer-reviewed room-temperature conversion measurement for O2 at 100 to 1,000 ppm in H2 over Pd/Al2O3
  (the IJHE 2024 paper above may have it; not read).
- BASF Puristar R3-11 datasheet.

## 5. Not found or blocked

- **Hata 2004:** how water was delivered and measured, and the optimum level, are unverified: science.org
  (article and supplement) returned 403, CiteSeerX timed out, no open copy exists (OpenAlex). Only the
  abstract and the "∼100 ppm" secondary citation (Li 2016) are quoted.
- **Futaba 2005 PRL and Futaba 2009 Adv. Mater.:** closed; the 1/1000 water/ethylene ratio is quoted from
  the same group's 2018 open paper and from Magrez 2010, not from the PRL itself.
- **Amama 2009:** water levels and delivery unverified (closed; abstract only).
- **"Yasuda et al. 2009 Nano Lett." on the water/ethylene ratio:** no such paper found; Nano Lett. 9, 769
  is on carbon impurities (section 1.3).
- **Nessim et al. 2012 (preheated O2 to water):** abstract elided in Crossref and Semantic Scholar, no
  open copy; conversion data and preheater temperature unknown.
- **Robofurnace Figure S3** (water system; AIP supplement) not read; PMC's PDF needs a browser check.
- **A CNT paper using a permeation tube**, or one quantifying bubbler instability, was not found.
- **DMT153:** no public price; hydrogen and ethylene are not on the listed measurement gases ("Consult
  Vaisala if other chemicals are present").
- **Products:** no public price for VICI, KIN-TEK, Owlstone, Bronkhorst, Michell, LI-COR, Brooks or any
  moisture cylinder; no published water emission rate (ng/min) for VICI Dynacal or KIN-TEK tubes; no
  moisture-in-gas cylinder part numbers from Airgas, Linde, Matheson, Mesa, Cryogenic Gases or Gasco
  (Li 2016 names a "100 ppm of H2O in He (A31 certified mixture, CryogenicGases)").
- **Deoxo:** no price for Trajan Infinity H2 202381-SS (Fisher 403); no BASF or JM outlet-O2 number or
  space-velocity limit; no measured room-temperature conversion of 100 to 1,000 ppm O2 in H2 over
  Pd/Al2O3 (IJHE 2024 lead not read); no Fujikin WVG range or conversion data.
- **Blocked (403 or JavaScript check):** science.org, pubs.rsc.org, sigmaaldrich.com (timeouts),
  vici.com/calib/ index, Fisher Scientific, AMS journals (Buck 1981), one KIN-TEK article.
