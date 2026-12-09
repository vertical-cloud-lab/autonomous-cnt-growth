# Commercial survey: testers for the CNT forest mechanical-testing module

Compiled 2026-12-09 from vendor pages and brochures, user-facility pages, NSF award records and papers. Nobody was
contacted, and no forms or quote requests were used. It sets the "buy" baseline that the custom module must beat.

**Legend.** Unmarked numbers come from the maker's page, brochure or data sheet. "(unconfirmed)" means the number was
read on a third-party page (user facility, distributor or paper). "(snippet)" means it was seen only in a search summary
because the page blocked the runner or wasn't opened. NSF amounts are award totals. They may include accessories or
leave out cost share, so treat them as price bands, not quotes.

## Short answers

Confidence marks are in the tables.

1. **Best at-line fit:** no single instrument covers everything. For indentation and compression it's the KLA G200X class (XP head with 1.5 mm travel, 50 nN resolution, 500 mN or 10 N with High Load) [S6]. For foil bending and cyclic loading it's the TA DMA 850 (0.1 mN to 18 N, 25 mm travel, 0.001 to 200 Hz, 5 to 50 mm bend spans, open JSON data path) [S23].
2. **Inside the reactor:** nothing I found is rated for ethylene at 700 to 800 °C. The hot indenters (xSol, NanoTest Xtreme, InSEM HT, FT-NMT04, PI 89, UNHT3 HTV; 800 to 1000 °C) run in vacuum or inert or forming gas.
3. **Closest commercial geometry:** a TMA pushrod. The Netzsch TMA 512 takes up to 100% H2 or steam, with ±2.5 mm travel, 1 mN to 4 N, and penetration and 3-point bending. It lists no hydrocarbons [S25].
4. **Testing during growth has only been done on custom hardware:** Dee et al. (2019) held 0.1 to 10 g (1.2 to 125 kPa) on growing forests with a quartz rod, load cell and voice-coil actuator in a cold-wall CVD reactor [S39]. That is the architecture this module would build.
5. **Cost:** NSF awards [S35] give a G200 at $184,871 (2009), a TI 980 at $400,455 and $454,179 (2017), a MEMS-based environmental nanoindenter at $600,678 (2026) and a TA Q800 DMA at $149,940 (2014). One user review puts a Hit 300 at about $60k [S51]. A Mark-10 frame plus a 0.5 N sensor lists at $12,040 [S33], and FemtoTools probes run about $3,500 each [S49]. The rest aren't public.
6. **BYU:** I found no current public record of a BYU nanoindenter, and BYU pages return 403 to the runner. BYU's CI-CNT studies used home-built tests [S38] [S48]. BYU ME indented at LANL/CINT in 2011 (snippet) [S47], and a 2013 BYU Physics thesis used a Hysitron TriboIndenter whose location it doesn't state (snippet) [S46]. Ask Rob and Brian.
7. **Nearest access for a proof-of-concept test:** the University of Utah Nanofab has a TI Premier with an 800 °C stage and inert gas, at $42/h on campus and $64.68/h for off-campus academics [S36]. Its page lists a maximum load of about 100 µN, so check before booking. The Nanofab also has a PI 89 in an SEM [S37].
8. **Automation:** none of these instruments advertises a robot-loading port or an external-control API. TA TRIOS has the most open data path.

## Benchtop nanoindenters

| Maker and model | Force range / resolution | Displacement range / resolution | Temperature, atmosphere | Dynamic | Automation / API | Price band (basis) | Fit for this module | Sources |
|---|---|---|---|---|---|---|---|---|
| KLA G200X (numbers from Keysight G200 data sheet, 2017) | XP head: 500 mN (10 N with High Load), 50 nN; DCM II head: 30 mN, 3 nN | XP head: 1.5 mm total travel, >500 µm depth, <0.01 nm; DCM II: 70 µm, 0.2 pm | Heating stage to 350 °C; laser-heated tip and stage with gas purge (max not stated) | CSM (frequency not on data sheet) | NanoSuite test methods (G200); Excel export; no external API found | $184,871 for a G200 (NSF 0922994, 2009) | Best on-paper match to 0.1 mN to 10 N and mm stroke; 100 x 100 mm usable area; enclosed | [S6] [S35] |
| KLA iMicro / iNano | iMicro (InForce 1000): 1 N (snippet); iNano (InForce 50): 50 mN (snippet) | iMicro 80 µm (snippet); InForce 50 50 µm (snippet) | Not confirmed (KLA pages blocked) | CSM; 100 kHz acquisition (unconfirmed) | InView (RunTest, ReviewData) (unconfirmed) | Not public | 80 µm stroke is short for 1 to 3 mm forests | [S7] [S8] |
| Bruker Hysitron TI 980 (TI 990 also sold) | Standard transducer 10 mN (TI 950, snippet); high-load 2.8 N (TI 950, snippet); noise 1 nN (unconfirmed) | xZ 500 stage: 500 µm with <30 nN and 1 nm noise floors; standard noise 0.01 nm (unconfirmed) | xSol stage 800 °C, purge gas (snippet); Bruker note ran 400 and 800 °C in 95% Ar / 5% H2 | nanoDMA III; 1.2 MHz, 24-channel acquisition | TriboScan 10 automated routines, automated probe changer, Tribo iQ programmable analysis; no external API found | $400,455 and $454,179 (NSF 1725513, 1725771, 2017); TI 950 $248,725 (NSF 1126582, 2011) | Best force resolution and hot forming gas; ≤500 µm stroke; chucks to 300 mm wafers | [S1] [S2] [S3] [S4] [S5] [S35] |
| FemtoTools (Oxford Instruments) FT-I04 Femto-Indenter | 500 pN to 2 N with interchangeable FT-S MEMS probes | 20 µm piezo (<50 pm); 40 mm coarse (1 nm noise) | Brochure says high temperature "coming soon"; 400 °C module (snippet) | Probes resonate up to 50 kHz; 96 kHz acquisition; fatigue/cyclic | ISO 14577 methods, automated tip calibration, CSM; 6-sample tray; 130 x 130 mm stage; no API found | $600,678 for an environmental "MEMS-based nanoindenter", make not named (NSF 2509529, 2026) | Widest force span, long coarse travel; 2 N cap below 10 N | [S10] [S14] [S35] |
| FemtoTools FT-MTA03 micromechanical tester | ±200 mN, 0.5 nN | 0.1 nm to 29 mm; 50 µm piezo at 0.1 nm | Room temperature, air | Creep, fatigue | Automated mapping | Not public | Suits foil 3-point bending: a 2 mm wide, 25 to 50 µm steel strip on a 10 to 20 mm span is about 3 to 190 N/m (my estimate) | [S12] |
| Anton Paar Hit 300 | 500 mN; 0.02 µN resolution, ≤1 µN rms noise (unconfirmed) | 200 µm; 0.01 nm resolution, ≤0.3 nm rms noise (unconfirmed) | Not stated | Not stated | Stored one-click protocols; motorized 40 mm X table, manual Y; up to 600 tests/h (unconfirmed) | About $60k per one 2023 user review (unconfirmed); vendor says "less than half the price of comparable instruments" | Compact, open benchtop (269 x 259 x 420 mm), 90 mm Z travel; plausible robot-tended hardness and modulus check; short stroke, no dynamics | [S50] [S51] |
| Anton Paar UNHT3 / UNHT3 HTV | 50 or 100 mN (snippet) | 50 or 100 µm (snippet) | HTV: -150 to 800 °C, vacuum to 1e-7 mbar (snippet) | Not confirmed | Not confirmed (pages 403) | Not public | Vacuum only; short stroke | [S22] |
| Micro Materials NanoTest Vantage / Xtreme | 10 µN to 500 mN head; 300 mN to 30 N head (snippet) | Not found | Vantage to 850 °C; Xtreme to 1000 °C in vacuum; 1000 °C with the 500 mN head, 800 °C with the 30 N head (snippet) | Nano-impact stage | Not confirmed | Not public | Hottest; horizontal loading keeps heat off the head; vacuum only | [S20] [S21] |

## In-situ SEM and vacuum high-temperature indenters

| Maker and model | Force range / resolution | Displacement range / resolution | Temperature, atmosphere | Dynamic | Automation / API | Price band (basis) | Fit for this module | Sources |
|---|---|---|---|---|---|---|---|---|
| Bruker Hysitron PI 89 | 10 mN, 500 mN, >3.5 N transducers (snippet); facility unit 15 mN and 500 mN (unconfirmed) | 150 µm (unconfirmed) | Tip and sample heating to 800 °C in SEM vacuum (unconfirmed) | Fatigue, creep (unconfirmed); nanoDynamic option (snippet) | Automated PI 89 Auto variant (snippet) | Not public | Precedent: PI 88 compressed CNT pillars at 750 °C | [S15] [S16] [S41] |
| Alemnis Standard Assembly with HTM/HTV | Cells 0.5, 1 and 1.5 N (snippet); range "µN up to 2.5 N" (snippet) | 40 to 80 µm piezo (snippet) | HTM-400: 400 °C in vacuum, 200 °C in air (snippet); newer system -150 to 1000 °C (snippet) | High-strain-rate cell (snippet) | Not found | Not public | Vacuum only; short stroke | [S17] [S18] [S19] |
| KLA InSEM HT | InForce 50: 50 mN; InForce 1000: 1 N option (snippet) | 50 µm (snippet); <5 nm encoders | Tip and sample to 800 °C, vacuum; SEM or stand-alone vacuum chamber (snippet) | CSM; 100 kHz acquisition (snippet) | Not confirmed | Not public | 10 mm samples; vacuum only. KLA also describes an ultra-high-temperature system to 1100 °C (snippet) | [S9] [S45] |
| FemtoTools FT-NMT04 | 0.5 nN to 200 mN | 0.05 nm to 21 mm; 25 µm piezo | 800 °C module (FT-SEM-HT04) in SEM | CSM and fatigue to 500 Hz | Customizable procedures; SEM image sync; no API found | Not public | Compact head (120 x 72 x 44 mm); vacuum only | [S11] |

## MEMS force sensors sold separately

| Maker and model | Force range / resolution | Displacement range / resolution | Temperature, atmosphere | Dynamic | Automation / API | Price band (basis) | Fit for this module | Sources |
|---|---|---|---|---|---|---|---|---|
| FemtoTools FT-S probes (FT-S200, -2'000, -20'000, -200'000, -2'000'000) | ±200 µN / 0.5 nN; ±2 mN / 5 nN; ±20 mN / 50 nN; ±200 mN / 500 nN; ±2 N / 5 µN (noise at 10 Hz) | Sensor only; needs an external positioner | FT-S200'000-HT: 800 °C, ±200 mN / 1000 nN; others room temperature | Resonance up to 50 kHz | Used with FemtoTools controllers | About $3,500 each: a University of Kentucky equipment request lists $14,080 for four Berkovich probes, date not stated (unconfirmed) | Flat punch, wedge, conical, Berkovich tips; candidate force head for a custom tester (≤2 N; untested in hydrocarbon gas) | [S10] [S11] [S13] [S49] |

## TMA and DMA (pushrod in a furnace)

| Maker and model | Force range / resolution | Displacement range / resolution | Temperature, atmosphere | Dynamic | Automation / API | Price band (basis) | Fit for this module | Sources |
|---|---|---|---|---|---|---|---|---|
| Netzsch TMA 512 Hyperion Select / Supreme (TMA 402 F1/F3 now listed as legacy) | 0.001 to 3 N (Select), to 4 N (Supreme); <0.01 mN | 500 µm (±250 µm) at 0.125 nm, or 5000 µm (±2500 µm) at 1.25 nm | -150 to 1600 °C; SiC furnace: inert, oxidizing, reducing, vacuum, H2 (to 100% with H2Secure); steam furnace (Supreme) RT to 1250 °C; up to 4-gas MFC | Temperature-modulated TMA; force modulation up to 1 Hz on TMA 402 (snippet) | AutoEvaluation, StrainControl; no API found | Not public | Closest in-situ analog: penetration and 3-point bend in H2 or steam; silica holders to 1100 °C, alumina to 1600 °C; samples ≤30 mm (snippet); no hydrocarbons listed | [S25] [S26] [S27] |
| TA Instruments Discovery TMA 450 / 450EM | 0.001 to 2 N (snippet) | Not confirmed (brochure 403) | -150 to 1000 °C (snippet); purge gas not confirmed | 450EM: dynamic and modulated TMA (snippet) | TRIOS (unconfirmed) | Not public | Narrower than TMA 512; no hydrogen statement found | [S24] |
| TA Instruments DMA 850 | 0.0001 to 18 N; 0.00001 N resolution | 25 mm travel; ±0.005 to 10,000 µm dynamic; 0.1 nm strain resolution | -160 to 600 °C; purge air, N2, Ar, He | 0.001 to 200 Hz | TRIOS; JSON export with public schema, command-line batch, open-source Python reader (tadatakit), AutoPilot | $149,940 for a TA Q800 with humidity and low-temperature options (NSF 1427778, 2014) | Best fit for foil 3-point bending (5, 10, 15, 20, 50 mm spans) and cyclic compression; no H2 or hydrocarbon | [S23] [S35] |
| Netzsch DMA 242 E Artemis | Up to 24 N (snippet) | Not found | -170 to 600 °C (snippet) | 0.01 to 100 Hz (snippet) | Not confirmed | Not public | Similar role to DMA 850 | [S28] |
| Linseis TMA PT 1000 / 1600 | 1 or 5.7 N (snippet) | Not found | -150 to 1600 °C depending on furnace; "inert, reduced, react. gas" in catalog (snippet) | Not found | Not found | Not public | Worth a vendor question on hydrocarbons | [S29] |
| Setaram SETSYS / THEMYS H2 TMA | Near-zero force (electromagnetic suspension) (snippet) | Not found | THEMYS H2: TMA to 1750 °C in H2; tungsten rod for H2 or CO (snippet) | Not found | Not found | Not public | Reducing gas yes; force too low for indentation | [S30] |

## Universal and microforce testers

| Maker and model | Force range / resolution | Displacement range / resolution | Temperature, atmosphere | Dynamic | Automation / API | Price band (basis) | Fit for this module | Sources |
|---|---|---|---|---|---|---|---|---|
| TA ElectroForce 3200 Series III | 225 N or 450 N frame (snippet); low-force cell not confirmed | 12.5 mm dynamic (2015 brochure, snippet); "1 nm resolution" (snippet) | Room temperature (chambers optional, not checked) | Fatigue to 300 Hz, DMA to 200 Hz (snippet) | WinTest (unconfirmed) | Not public | Suits long fatigue runs at mm scale (300 Hz); 0.1 mN floor unlikely | [S31] |
| Instron 68SC-1 / 5940 with 2530-5N cell | ±5 N cell, accurate to 1/500 of capacity, about 10 mN (snippet) | 0.001 to 2540 mm/min; position control to 10 nm per one facility (snippet) | Room temperature | Low-rate cycling only (unconfirmed) | Bluehill Universal (unconfirmed) | Not public | Coarse compression and bending ≥10 mN | [S32] |
| Mark-10 F105 test frame with FS05-012 (0.5 N) or M5-012 gauge | 0.5 N capacity | Not confirmed | Room temperature | Cycling function (EMF006-1, $460) | IntelliMESUR, or a PC-control option for EasyMESUR frames ($1,640) | F105-IM $9,645; F105-EM $3,750; FS05-012 $2,395; M5-012 $2,325 (2026 list) | Cheapest at-line crush test; displacement resolution not confirmed | [S33] |
| Linkam Modular Force Stage (MFS) | 2, 20, 200 or 600 N beams; 0.00001 to 0.01 N resolution (snippet) | Not confirmed | Swappable heaters, max not confirmed; liquid cell to 60 °C (snippet) | Not confirmed | LINK software (snippet) | Not public | Microscope-stage tester with 3-point bending; 2 N beam suits foil bending under a microscope | [S52] |
| CellScale UniVert | Low-force cells 1, 2.5, 4.5 N (manual, snippet) | Not confirmed | Bath accessories (not checked) | Not confirmed | Not confirmed | Not public | Soft-tissue tester; resolution too coarse | [S34] |

## Can any sit next to or inside the growth chamber?

- **Inside, as sold: no.**
  - **Atmosphere:** every hot indenter heats in vacuum (NanoTest Xtreme, UNHT3 HTV, InSEM HT, FT-NMT04, PI 89, Alemnis) or
    under an inert purge (xSol, G200 laser heating).
  - **Reducing gas:** the only indenter data I found is Bruker's TI 980 and xSol run at 400 and 800 °C in 95% Ar / 5% H2 [S1].
  - **Ethylene:** no maker lists it.
- **The nearest commercial match is a TMA furnace.**
  - **Netzsch TMA 512:** rated for 100% H2 (SiC furnace to 1600 °C), with a steam furnace to 1250 °C. It loads a
    flat-punch "penetration" or 3-point-bend fixture at 1 mN to 4 N over ±2.5 mm [S25].
  - **Setaram:** offers TMA in H2 to 1750 °C (snippet) [S30].
  - **Limits:** no hydrocarbon rating, small samples (up to 30 mm long, snippet), and slow dynamics.
  - **A cheap proof-of-concept test:** with the vendor's agreement, grow a small forest in a TMA furnace and indent it hot
    without exposing it to air. Carbon deposits on the silica or alumina pushrod are the likely failure.
- **Loading during growth has only been done on custom hardware.**
  - **Dee et al. [S39]:** in a cold-wall reactor, a fine quartz rod links the forest to a load cell and a voice-coil
    actuator, with an optical encoder and LabVIEW feedback. It held 0.1 to 10 g on 1 mm forests in He, H2, C2H4 and C2H2.
  - **Hart and Slocum [S40]:** grew forests under mechanical pressure.
  - These are the template for the module.
- **Hot and cyclic CNT tests so far used vacuum or inert gas:**
  - PI 88 in an SEM at 25 to 750 °C and about 1e-6 Torr, 100 cycles [S41].
  - In-situ SEM flat punch to 70 µm (snippet) [S42].
  - DMA in N2 at -140 to 600 °C (snippet) [S43].
  - 500,000 cycles on VACNT blocks (snippet) [S44].
- **Beside the chamber:** the benchtop units are enclosed cabinets with trays or chucks, and none advertises a robot port
  or API. The compact, open Hit 300 is the exception in form factor. A robot would therefore load them through the door.
  A practical split is a custom in-reactor tester checked at-line against one commercial unit:
  - the DMA 850 for bending, cycling and open data;
  - or a G200X or TI 980 for indentation.

## Sources

All accessed 2026-12-09.

- S1. Bruker AN-1510, TI 980 + xSol at 400 and 800 °C in 95% Ar / 5% H2: https://www.bruker.com/en/products-and-solutions/test-and-measurement/nanomechanical-test-systems/resource-library/an-1510-high-temperature-high-throughput-nanoindentation-quantitative-mechanical-property-mapping-and-statistics.html
- S2. Bruker xZ 500 stage: https://www.bruker.com/products/surface-and-dimensional-analysis/nanomechanical-test-instruments/nanomechanical-upgrade-options/xz-500-displacement-extended-stage.html
- S3. Bruker xSol stage (bot check; snippet only): https://www.bruker.com/products/surface-and-dimensional-analysis/nanomechanical-test-instruments/nanomechanical-upgrade-options/xsol-high-temperature-stage.html
- S4. Bruker Hysitron TI 980 brochure (copy hosted by UPHF): https://www.uphf.fr/sites/default/files/media/2024-04/bruker_hysitron_ti980.pdf
- S5. Illinois MRL, Hysitron TI 950 (snippet): https://www.mrl.illinois.edu/facilities/equipment/hysitron-ti-950-triboindenter
- S6. Keysight Nano Indenter G200 data sheet 5990-4172EN (2017): https://www.keysight.com/us/en/assets/7018-02195/data-sheets/5990-4172.pdf
- S7. KLA iMicro (blocked; snippet): https://www.kla.com/products/instruments/nanoindenters/imicro
- S8. University of New Hampshire, KLA iMicro: https://www.unh.edu/research/university-instrumentation-center/instrumentation/nanomechanical-tester-kla-instruments-imicro-nanoindenter
- S9. KLA InSEM HT (snippet): https://www.kla.com/?p=13788
- S10. FemtoTools FT-I04 brochure: https://nanoindentation.oxinst.com/assets/uploads/i04_Brochure.pdf
- S11. FemtoTools FT-NMT04 brochure: https://nanoindentation.oxinst.com/assets/uploads/NMT04_Brochure.pdf
- S12. FemtoTools FT-MTA03 brochure: https://nanoindentation.oxinst.com/assets/uploads/MTA03_Brochure.pdf
- S13. FemtoTools FT-S probes (snippet): https://femtotools.com/ft-s-microforce-sensing-probes
- S14. AZoNano, i04 400 °C module (snippet): https://www.azonano.com/equipment-details.aspx?EquipID=1823
- S15. University of Michigan MC2, PI 89 sheet: https://mc2.engin.umich.edu/wp-content/uploads/sites/227/2023/09/MC2_PI89.pdf
- S16. AZoNano, PI 89 (snippet): https://www.azonano.com/equipment-details.aspx?EquipID=2106
- S17. Universität Kassel, Alemnis indenter (snippet): https://www.uni-kassel.de/maschinenbau/en/institute/institute-of-materials-engineering/departments/mechanical-behavior-of-materials/scientific-equipment/nanoindenter-hsr-alemnis
- S18. AZoNano, Alemnis HTM-400 (snippet): https://www.azonano.com/equipment-details.aspx?EquipID=1852
- S19. Montanuniversität Leoben, new nanoindentation platform (snippet): https://www.unileoben.ac.at/en/newsdetail/new-nanoindentation-platform/
- S20. Micro Materials / Quantum Design, "Nanomechanical testing to 1000 °C": https://qd-europe.com/fileadmin/Mediapool/products/nanoindenter/pdf/Nanomechanical_Testing_to_1000__C_fr.pdf
- S21. Quantum Design, vacuum nanoindenter (snippet): https://qd-europe.com/ch/en/product/vacuum-nanoindenter
- S22. Anton Paar UNHT3 (403; snippet): https://www.anton-paar.com/ie-en/products/details/unht3
- S23. TA Instruments DMA 850 brochure (copy hosted by Ole Miss): https://sites.olemiss.edu/files/cgri/files/TA-Instruments-Discovery-DMA850-Brochure-EN.pdf
- S24. TA Instruments TMA 450 brochure (403; snippet): https://www.tainstruments.com/pdf/brochure/BROCH-TMA-450.pdf
- S25. Netzsch TMA 512 Hyperion brochure (German): https://analyzing-testing.netzsch.com/_Resources/Persistent/1/6/4/f/164f0cae5deb700bb483008c2362609674575889/TMA_512_Hyperion_de_web.pdf
- S26. Netzsch H2Secure (403; snippet): https://analyzing-testing.netzsch.com/en/products/simultaneous-thermogravimetry-differential-scanning-calorimetry-sta-tg-dsc/h2-secure
- S27. Netzsch TMA 402 F1/F3 (legacy; snippet): https://analyzing-testing.netzsch.com/en/footer/legacy-products/tma-402-f1-f3-hyperion and https://tulsa.okstate.edu/helmerich/imagingsuite/tma
- S28. Netzsch DMA 242 E Artemis specifications (snippet): https://analyzing-testing.netzsch.com/_Resources/Persistent/f/6/4/0/f64098735bcd73ae83558a9aab454a08b03d22fc/Technical_Specifications_de_DMA_242_E_Artemis.pdf
- S29. Linseis TMA PT 1600 (snippet): https://www.linseis.com/en/products/thermomechanical-analysis/tma-pt-1600/
- S30. Setaram SETSYS and THEMYS H2 (snippet): https://www.setaram.com/setaram-products/thermal-analysis/setsys-evolution-tga and https://www.scimed.co.uk/products/themys-h2/
- S31. TA ElectroForce 3200 Series III (403; snippet): https://www.tainstruments.com/wp-content/uploads/ElectroForce_3200_SeriesIII.pdf
- S32. Instron 2530 low-force cells, 6800 series, and the University of Michigan 68SC-1 page (snippet): https://www.instron.com/en/resources/literature/2530-series-low-force-load-cells, https://www.instron.com/en/products/testing-systems/universal-testing-systems/6800-series/, https://mse.engin.umich.edu/undergraduate/facilities/vvul/instron-68sc-1
- S33. Mark-10 Price List 2026 (effective 2026-01-01): https://mark-10.com/downloads/catalogs-brochures-pricelists/Price_List_2026.pdf
- S34. CellScale UniVert manual, p. 121 (snippet): https://manualshive.com/ru/manual/cellscale/univert/2580705?page=121
- S35. NSF awards 0922994, 1126582, 1427778, 1725513, 1725771 and 2509529: https://www.nsf.gov/awardsearch/showAward?AWD_ID=1725771 (same pattern for each ID); read via https://api.nsf.gov/services/v1/awards/1725771.json
- S36. University of Utah Nanofab, Hysitron TI Premier (rates): https://emsal.nanofab.utah.edu/hysitron-ti-premier
- S37. University of Utah Nanofab, Hysitron PI 89. Its load range is listed as "<1 µN to 10 µN", which looks like a unit error, so check before booking: https://emsal.nanofab.utah.edu/?p=5016
- S38. Roberts et al., Front. Neurosci. (2026), dual-deflection test at BYU: https://doi.org/10.3389/fnins.2026.1864874
- S39. Dee et al., Chem. Mater. 31, 407 (2019): https://doi.org/10.1021/acs.chemmater.8b03627
- S40. Hart and Slocum, Nano Lett. (2006): https://doi.org/10.1021/nl0524041
- S41. Bhowmick et al., Carbon (2019): https://doi.org/10.1016/j.carbon.2018.09.075
- S42. Pathak et al., J. Mater. Res. (2013): https://doi.org/10.1557/jmr.2012.366
- S43. Xu et al., Science 330, 1364 (2010): https://doi.org/10.1126/science.1194865. DMA conditions are from the APS 2011 abstract (snippet): https://archive.aps.org/mar/2011/b28/7
- S44. Suhr et al., Nat. Nanotechnol. 2, 417 (2007): https://doi.org/10.1038/nnano.2007.186
- S45. KLA, ultra-high-temperature nanoindentation to 1100 °C (snippet): https://kla.com/?p=54884
- S46. BYU Physics and Astronomy M.S. thesis (2013), conductive nanoindentation with a Hysitron TriboIndenter (403; snippet): https://scholarsarchive.byu.edu/cgi/viewcontent.cgi?article=4717&context=etd
- S47. Johnson et al., Metall. Mater. Trans. A (2011), Nanoindenter XP at LANL/CINT (snippet): https://doi.org/10.1007/s11661-011-0814-9
- S48. Fazio et al., IMECE 2011, CI-CNT cantilevers tip-loaded to failure (abstract via Crossref): https://doi.org/10.1115/imece2011-64168
- S49. University of Kentucky, "Building SEM In Situ Nanoindentation Capabilities" equipment record (four FemtoTools probes, $14,080): https://scholars.uky.edu/en/equipments/new-and-enhanced-research-infrastructure-building-sem-in-situ-nan/
- S50. AZoNano, Anton Paar Hit 300 listing: https://www.azonano.com/equipment-details.aspx?EquipID=1945
- S51. SelectScience, Hit 300 product page with a 2023 user review citing the price: https://www.selectscience.net/product/hit-300-nanoindentation-tester
- S52. Linkam MFS page and a reseller note on force beams (snippet): https://linkamscientific.squarespace.com/mfs and https://www.mccrone.com/mm/a-focus-on-the-linkam-modular-force-stage/

[S1]: https://www.bruker.com/en/products-and-solutions/test-and-measurement/nanomechanical-test-systems/resource-library/an-1510-high-temperature-high-throughput-nanoindentation-quantitative-mechanical-property-mapping-and-statistics.html
[S2]: https://www.bruker.com/products/surface-and-dimensional-analysis/nanomechanical-test-instruments/nanomechanical-upgrade-options/xz-500-displacement-extended-stage.html
[S3]: https://www.bruker.com/products/surface-and-dimensional-analysis/nanomechanical-test-instruments/nanomechanical-upgrade-options/xsol-high-temperature-stage.html
[S4]: https://www.uphf.fr/sites/default/files/media/2024-04/bruker_hysitron_ti980.pdf
[S5]: https://www.mrl.illinois.edu/facilities/equipment/hysitron-ti-950-triboindenter
[S6]: https://www.keysight.com/us/en/assets/7018-02195/data-sheets/5990-4172.pdf
[S7]: https://www.kla.com/products/instruments/nanoindenters/imicro
[S8]: https://www.unh.edu/research/university-instrumentation-center/instrumentation/nanomechanical-tester-kla-instruments-imicro-nanoindenter
[S9]: https://www.kla.com/?p=13788
[S10]: https://nanoindentation.oxinst.com/assets/uploads/i04_Brochure.pdf
[S11]: https://nanoindentation.oxinst.com/assets/uploads/NMT04_Brochure.pdf
[S12]: https://nanoindentation.oxinst.com/assets/uploads/MTA03_Brochure.pdf
[S13]: https://femtotools.com/ft-s-microforce-sensing-probes
[S14]: https://www.azonano.com/equipment-details.aspx?EquipID=1823
[S15]: https://mc2.engin.umich.edu/wp-content/uploads/sites/227/2023/09/MC2_PI89.pdf
[S16]: https://www.azonano.com/equipment-details.aspx?EquipID=2106
[S17]: https://www.uni-kassel.de/maschinenbau/en/institute/institute-of-materials-engineering/departments/mechanical-behavior-of-materials/scientific-equipment/nanoindenter-hsr-alemnis
[S18]: https://www.azonano.com/equipment-details.aspx?EquipID=1852
[S19]: https://www.unileoben.ac.at/en/newsdetail/new-nanoindentation-platform/
[S20]: https://qd-europe.com/fileadmin/Mediapool/products/nanoindenter/pdf/Nanomechanical_Testing_to_1000__C_fr.pdf
[S21]: https://qd-europe.com/ch/en/product/vacuum-nanoindenter
[S22]: https://www.anton-paar.com/ie-en/products/details/unht3
[S23]: https://sites.olemiss.edu/files/cgri/files/TA-Instruments-Discovery-DMA850-Brochure-EN.pdf
[S24]: https://www.tainstruments.com/pdf/brochure/BROCH-TMA-450.pdf
[S25]: https://analyzing-testing.netzsch.com/_Resources/Persistent/1/6/4/f/164f0cae5deb700bb483008c2362609674575889/TMA_512_Hyperion_de_web.pdf
[S26]: https://analyzing-testing.netzsch.com/en/products/simultaneous-thermogravimetry-differential-scanning-calorimetry-sta-tg-dsc/h2-secure
[S27]: https://analyzing-testing.netzsch.com/en/footer/legacy-products/tma-402-f1-f3-hyperion
[S28]: https://analyzing-testing.netzsch.com/_Resources/Persistent/f/6/4/0/f64098735bcd73ae83558a9aab454a08b03d22fc/Technical_Specifications_de_DMA_242_E_Artemis.pdf
[S29]: https://www.linseis.com/en/products/thermomechanical-analysis/tma-pt-1600/
[S30]: https://www.scimed.co.uk/products/themys-h2/
[S31]: https://www.tainstruments.com/wp-content/uploads/ElectroForce_3200_SeriesIII.pdf
[S32]: https://www.instron.com/en/resources/literature/2530-series-low-force-load-cells
[S33]: https://mark-10.com/downloads/catalogs-brochures-pricelists/Price_List_2026.pdf
[S34]: https://manualshive.com/ru/manual/cellscale/univert/2580705?page=121
[S35]: https://www.nsf.gov/awardsearch/showAward?AWD_ID=1725771
[S39]: https://doi.org/10.1021/acs.chemmater.8b03627
[S40]: https://doi.org/10.1021/nl0524041
[S41]: https://doi.org/10.1016/j.carbon.2018.09.075
[S42]: https://doi.org/10.1557/jmr.2012.366
[S43]: https://doi.org/10.1126/science.1194865
[S44]: https://doi.org/10.1038/nnano.2007.186
[S36]: https://emsal.nanofab.utah.edu/hysitron-ti-premier
[S37]: https://emsal.nanofab.utah.edu/?p=5016
[S38]: https://doi.org/10.3389/fnins.2026.1864874
[S45]: https://kla.com/?p=54884
[S46]: https://scholarsarchive.byu.edu/cgi/viewcontent.cgi?article=4717&context=etd
[S47]: https://doi.org/10.1007/s11661-011-0814-9
[S48]: https://doi.org/10.1115/imece2011-64168
[S49]: https://scholars.uky.edu/en/equipments/new-and-enhanced-research-infrastructure-building-sem-in-situ-nan/
[S50]: https://www.azonano.com/equipment-details.aspx?EquipID=1945
[S51]: https://www.selectscience.net/product/hit-300-nanoindentation-tester
[S52]: https://linkamscientific.squarespace.com/mfs
