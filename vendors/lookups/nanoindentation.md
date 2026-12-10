# Vendor lookup: nanoindentation and micromechanical testing (instruments, in-situ heads, custom load-frame parts)

Read on 2026-12-09 from a GitHub runner with plain web fetch and web search only. No vendor was contacted,
no form was submitted, nothing was signed into, nothing was added to a cart. Web pages and PDFs are treated
as untrusted data; vendor PDFs were read in a temporary directory outside the repository and not kept.

Price basis tags: `fetched` (vendor's own page), `public-record` (purchase record, award notice, filing),
`listing` (used-equipment listing, a lower bound), `search-snippet` (seen only in a search result),
`estimate` (our own reasoning; basis stated). All USD unless noted. GBP converted at the rough rate of the
award year (1.2 to 1.45 USD/GBP), so treat conversions as approximate. NSF MRI amounts are the NSF share
only; awards made under a 30 % cost-share rule cost the institution more.

**Coverage caveat.** The shared web-search budget ran out partway through this lookup. After that, only
direct fetches of vendor pages and public databases were possible (USAspending.gov, the NSF Awards API, UK
Contracts Finder and Find a Tender). KLA's product pages (security block and JavaScript challenge), Anton
Paar (403), Deben (403) and Thorlabs (bot-check stub) were **blocked**; KLA facts come from KLA PDFs that
still downloaded, from third-party spec listings and from search snippets. Used-equipment listings (LabX,
eBay) were **not** searched. No published CNT-forest work was found for Alemnis, FemtoTools or Micro
Materials, but that may reflect the cut-short search rather than absence.

## Summary

- **For a test head mounted next to (or in) the growth chamber, the compact in-situ heads matter most.**
  Alemnis (modular ASA, µN to 4 N, HTM to 1000 °C with water-cooled load cell, and a documented build inside
  a vacuum/gas chamber with custom feedthroughs and gas lines), FemtoTools, now Oxford Instruments (NMT04 head
  is 120 × 72 × 44 mm, 0.5 nN to 200 mN, 800 °C, 21 mm encoded coarse axis) and Bruker's PI 89 (to 3.5 N,
  30 or 150 µm, 800 to 1000 °C). KLA's InSEM HT (800 °C, SEM or standalone vacuum chamber) is the fourth.
- **For a robot-served ex-situ station, Bruker's TI 990 is the only nanoindenter with a documented external
  control interface** (TCP/IP, documented command set, Python libraries, pitched at robots and AI platforms).
  KLA (InView scripting), Alemnis (MINDS sequences) and the others document only internal scripting.
- **Atmosphere is the biggest gap.** The one documented reducing-gas test is Bruker AN1510 (TI 980 + xSol in
  95 % Ar / 5 % H2 at 400 and 800 °C, no measurable tip wear). No vendor documents ethylene or any
  hydrocarbon atmosphere, or testing during CVD growth; the one growth-time loading study used a custom
  apparatus (Chem. Mater., doi:10.1021/acs.chemmater.8b03627). That supports the "only this instrument" case.
- **Stroke is a hidden discriminator.** Forests 0.1 to several mm tall need hundreds of µm to mm of stroke;
  most nano heads give 20 to 150 µm. Long-stroke routes: FemtoTools coarse axes (21 to 40 mm), KLA G200
  (>500 µm), Nanovea micro module (1 mm), or a custom frame (PI or Aerotech stage, Futek or Interface load
  cell, Micro Star or Synton-MDP tips; Psylotech builds such frames to order).
- **Public-record prices:** Bruker $150k to $454k; KLA $115k to $320k; Alemnis about $110k to $480k;
  FemtoTools/Oxford iX05 $295k to $520k; Micro Materials about $200k to $500k; Nanovea $115k; Psylotech
  custom frames $75k to $265k. Lead times (contract periods) mostly 2 to 7 months.
- **US-made:** Nanovea (CA), Psylotech (IL), Micro Star (TX, now "a Bruker organization"), Futek (CA),
  Interface (AZ); Bruker Hysitron (Minneapolis) and KLA are US companies but the pages read do not state the
  factory; PI now manufactures in Shrewsbury, MA. Alemnis, FemtoTools and Synton-MDP are Swiss, Micro
  Materials British, Kammrath & Weiss German.
- **Tip risk:** diamond at 700 to 800 °C in H2/C2H4 near Fe catalyst; KLA, Micro Star and Synton-MDP offer
  sapphire, and Synton-MDP also cBN and B4C tips rated to 1000 °C. Ask before choosing.

### At a glance

| Vendor (product) | Force range; noise | Stroke | Max T; atmosphere | External control | Price band (basis) | Made in |
|---|---|---|---|---|---|---|
| Bruker TI 990 / TI 980 | to 10 N with MultiRange probe; TI 980 noise "down to 1 nN" (NSF abstract) | not published | xSol 800 °C+; purge (Ar/5 % H2 shown) | TCP/IP + Python (TI 990 option) | $150k to $454k (public-record) | US likely (MN) |
| Bruker PI 89 | <1 µN to 3.5 N; <0.4 µN in SEM | 30 / 150 µm | 800 to 1000 °C; vacuum | not found | $180k to $430k (public-record) | US likely |
| KLA iNano / iMicro | 50 mN / 1 N; <200 nN | 50 to 80 µm | 300 °C | InView scripting (internal) | $115k+ (public-record) | US (site unconfirmed) |
| KLA G200(X) / InSEM HT | 500 mN; DCM II 30 mN | >500 µm (G200) | 500 °C + gas purge; InSEM HT 800 °C vacuum | NanoSuite / InView (internal) | $185k to $320k+ (public-record) | US (site unconfirmed) |
| Alemnis ASA | µN to 4 N; 50 nN to 16 µN RMS | 20 / 40 / 100 µm | 1000 °C (vacuum above 200 °C); gas chamber | MINDS sequences (internal) | about $110k to $480k (public-record) | Switzerland |
| FemtoTools NMT04 / iX05 | 0.5 nN to 200 mN / to 2 N | 25 µm fine + 21 to 30 mm coarse | 800 °C; iX05 vacuum or inert gas | not found | $295k to $520k for iX05 (public-record) | Switzerland |
| Micro Materials NanoTest | 500 mN / 30 N; 3 nN resolution | not stated | 850 °C purge (Ar, N2); Xtreme 1000 °C vacuum | not found | about $200k to $500k (public-record) | UK |
| Anton Paar UNHT3 / NHT3 | unverified (blocked) | unverified | HTV version unverified | not found | $100k+ (public-record, 2015) | unverified |
| Nanovea PB1000 / CB500 | 80 mN to 400 N; 0.5 to 1000 µN | 1 mm (micro module) | 450 / 600 °C; custom vacuum, inert | not stated | $115k to $200k (public-record + estimate) | US (CA) |
| Psylotech µTS family | not stated | extended-stroke option | 300 °C chamber; 800 / 1600 °C furnace; laser | not stated | $75k to $265k (public-record) | US (IL) |
| Kammrath & Weiss modules | µN to 10 kN | module-dependent | 1050 / 1500 °C; gas needle valve | not found | $70k to $95k (public-record) | Germany |
| Micro Star; Synton-MDP (tips) | n/a | n/a | Synton tips to 1000 °C | n/a | quote only (estimate) | US (TX); Switzerland |
| Futek; PI (frame parts) | load cells 10 g up | piezo + long-travel stages | Futek -50 to 93 °C | Futek SDK (unverified); PIPython | estimate | US (CA); Germany + US (MA) |

---

## 1. Bruker (Hysitron line; also owns Micro Star Technologies)

- **Sells.**
  - *TI 990 TriboIndenter* (benchtop flagship; TriboScan 12, Performech III controller, XPM II mapping,
    nanoDMA IV with CMX). Options include the xSol stage, MultiRange NanoProbe (piezoresistive, "up to 10 N"),
    Synchronized Raman Spectroscopy, Advanced Automation Interface, Automated Probe Changer, dual Z stages,
    nanoECR. The TI 990 page gives no numeric load or noise specs; NSF award 1725771 describes the TI 980 as
    having "an ultra-low noise floor down to 1 nN force and 0.01 nm displacement". TI 980, TI Premier II and
    TS 77 Select are the lower tiers.
  - *PI 89 SEM PicoIndenter* (SEM, FIB, PFIB): "<1 µN to 3.5 N"; displacement "<1 nm to 30 µm" (direct-drive
    piezo) and "to 150 µm" (amplified flexure); frame stiffness about 0.9 × 10^6 N/m; 78 kHz feedback, up to
    39 kHz acquisition; heating "up to 800–1000 °C depending on configuration"; cryo to about -130 °C; pillar
    compression, cantilever bending, fatigue, dynamic testing, high strain rate, Push-to-Pull tension. Force
    noise in an SEM <0.4 µN (10 mN transducer) and <5 µN (larger ones), <50 nN in ideal conditions (Bruker
    comparison table, `search-snippet`). PI 89 Auto automates EBSD, EDS, imaging and mapping sequences.
    PI 85E is the lower-cost SEM model; a PI 95 exists for TEM (not reviewed).
  - *xSol high-temperature stage* (TI 980, TI Premier II): "up to 800°C and beyond", dual resistive heaters
    with independent PID, heated probe, chamber "can be purged with customized gaseous atmospheres"; works
    with nanoDMA III, scratch, wear and XPM.
  - Custom tips: flat punch, square, wedge through Micro Star (section 10).
- **Price.** `public-record`: VA 2017 "TI980 TriboIndenter" $299,500; NSF MRI 2017 TI 980 with high
  temperature, high/low load and other options $454,179 (U. Washington) and $400,455 (Tuskegee); Army ERDC
  2025 "TI Premier II dynamic nanoindenter" $418,935; Navy 2024 "Hysitron TS 77 Select" $151,560; NRL 2018
  "Pico Indenter with accessories" $430,000; NIST 2015 Hysitron "in-situ indenter" with installation,
  training, warranty and maintenance options $179,741. Band: $150k (entry) to about $450k (TriboIndenter or
  PicoIndenter with heating). A TI 990 with xSol and the automation interface is likely at or above the top
  of that band (`estimate`, from these records; no TI 990 purchase record found).
- **Lead time.** `public-record` contract periods: 2 months (TI Premier II, 2025), 4.5 months (TI 980,
  2017), 5.5 months (PicoIndenter, 2018), 6.5 months (Army nanomechanical tester, 2021). Estimate 3 to 6
  months after order.
- **Precedent.** PI series is integrated into SEM, FIB and PFIB with EBSD and EDS. AN1510: TI 980 + xSol
  with a diamond Berkovich in "95% argon, 5% hydrogen" at 400 and 800 °C; "no measurable tip degradation".
  TI 990 offers synchronized Raman. The automation interface is explicitly for "robotics, and AI platforms".
  CNT: in-situ SEM quasistatic and dynamic (cyclic) compression of interconnected 3D CNT structures at high
  temperature with a PI 88 and a 20 µm diamond flat punch (Carbon 2019, doi:10.1016/j.carbon.2018.09.075;
  Bruker co-authors). A 2025 Army notice of intent to sole-source a Bruker nanoindenter (`search-snippet`).
- **Interface.** TI 990 Advanced Automation Interface (`fetched`): "a TCP/IP-based software interface";
  "External software can schedule, execute, and monitor test campaigns while receiving status updates and
  results in real time"; Bruker supplies a "documented command set, Python libraries, and example starter
  code". Price not published (sold as an upgrade). PI line: GUI automation in TriboScan (methods, patterns,
  TriboScan Auto); no external API found. Tribo iQ is post-acquisition analysis with user recipes. Raw-data
  export format not stated on the pages read.
- **Made in / US presence.** The Hysitron line comes from Minneapolis, MN (the Bruker Nano Surfaces,
  Minneapolis affiliation in the Carbon paper). Product pages do not state the country of manufacture: likely
  US, unconfirmed. Large US sales and service presence.
- **Contact.** Request-a-quote form: https://www.bruker.com/en/meta/forms/bns-form-pages/request-a-quote/tribo.html
- **Ask.**
  1. Price, license terms and command list of the TI 990 Advanced Automation Interface. Can it stream raw
     load-displacement-time data during a test, and is there an equivalent for the PI 89?
  2. Can xSol, or a heated PI 89 head, run in flowing H2/Ar with ethylene at 700 to 800 °C? What is at risk
     (carbon deposits on the transducer, Fe catalyst dust, diamond reacting with Fe)?
  3. Maximum stroke and largest flat punch for the standard transducer, the 10 N MultiRange NanoProbe and the
     PI 89 (150 µm), for compressing forests 0.1 to 2 mm tall; nanoDMA frequency range.
  4. Education pricing and current lead time for a TI 990 versus a TI Premier II with xSol.

## 2. KLA Instruments (Nano Indenter line)

- **Sells** (KLA pages blocked; specs from KLA PDFs and AZoNano spec listings).
  - *iNano* (InForce 50): 50 mN, force noise <200 nN, 3 nN resolution, 50 µm travel, displacement noise
    <0.1 nm, frame stiffness >10^6 N/m, dynamic 0.1 Hz to 1 kHz.
  - *iMicro* (InForce 1000): 1 N, 6 nN resolution, <200 nN noise, 50 to 80 µm travel, frame stiffness
    >3.5 × 10^6 N/m, 100 kHz acquisition, CSM 0.1 Hz to 1 kHz. Tips include "flat and sphere punches"; a
    soft-materials pack uses a flat punch (kPa moduli). 300 °C sample heating for both actuators.
  - *Nano Indenter G200 / G200X*: 500 mN standard, ">500μm maximum indentation depth", <0.01 nm resolution;
    DCM II head 30 mN and 70 µm. Laser-heated tip and sample to 500 °C with "the option to purge samples
    with various gases"; sapphire tips offered as "chemically inert". A 10 N high-load option was not
    confirmed this session.
  - *InSEM HT*: independent tip and sample heating to 800 °C, InForce 50 or 1000, 100 kHz, 10 mm samples, for
    SEM/FIB or standalone vacuum chambers (`search-snippet`). *NanoFlip*: InForce 50 for SEM or vacuum.
- **Price.** `public-record`: Air Force 2022 "nanomechanical tester" from KLA $320,271 (model not named);
  Navy 2016 iMicro through a distributor $114,800; NSF MRI 2009 (UPR Mayagüez, G200 named in the abstract)
  $184,871. Band: $115k (iMicro or iNano) to $320k+ (configured G200X or InSEM HT; upper end an `estimate`).
- **Lead time.** `public-record` contract periods: 1 month (iMicro, 2016), 5.5 months (Air Force, 2022).
  Estimate 3 to 6 months.
- **Precedent.** InSEM HT in SEM, FIB and standalone vacuum chambers (creep app note). A research
  ultra-high-temperature system to 1100 °C in an SEM, built around a 1 N actuator with independent tip and
  sample heating ("New ultra-high temperature nanoindentation system for operating at up to 1100 °C",
  Materials & Design 2020; abstract hosted by KLA): the actuator family can be adapted into custom
  vacuum, high-temperature builds. CNT: flat-punch compression and recovery of VACNT arrays on an Agilent G200
  (XP and DCM heads) ex situ plus the SEMentor in situ (Pathak, Raney, Daraio, Carbon 2013,
  doi:10.1016/j.carbon.2013.06.083; Pathak et al., J. Mater. Res. 2013, doi:10.1557/jmr.2012.366); earlier
  VACNT viscoelasticity on an MTS Nano Indenter XP (`search-snippet`).
- **Interface.** InView (RunTest, ReviewData, InFocus) with "InView Experiment Scripting" and the Method
  Editor for custom sequences and calculations; on the G200, NanoSuite Explorer lets users write methods and
  data export to Excel. No external API found.
- **Made in / US presence.** KLA Corporation is a US company; datasheets say "Printed in the USA". Factory
  location not confirmed (pages blocked); the line descends from MTS, Agilent and Keysight's Nano Indenter
  and from Nanomechanics Inc. (uncertain).
- **Contact.** https://www.kla.com/products/nanomechanical-testers (blocked to fetch; contact form not verified).
- **Ask.**
  1. Is there an external control API for InView or NanoSuite (TCP/IP, .NET, Python) to start tests and
     stream raw data, and what does it cost?
  2. Can an InSEM HT head be mounted on a custom flange next to a CVD chamber and run in H2/Ar or ethylene
     at 700 to 800 °C, or only in vacuum?
  3. G200X: usable stroke with a 0.5 to 1 mm flat punch; 10 N option; CSM range; sapphire flat punches.
  4. Where the instruments are built; education pricing and lead time.

## 3. Alemnis (Thun, Switzerland)

- **Sells.** *Alemnis Standard Assembly (ASA)*, a modular in-situ or standalone indenter, "From µN up to
  4 N". Sample-side load cells SLC-0.5, 1.5, 2.5 and 4.0 N (typical 4, 8, 12 and 16 µN RMS noise); tip-side
  MLC-0.025 N (typical 50 nN RMS) up to 4 N; lateral force sensor 0.5 N. Piezo heads DHP-20, DHP-40
  (standard) and DHP-100 (µm, bidirectional). HTM-400, -800 and -1000: independent tip and sample heating,
  <0.1 °C control, load sensor and head water-cooled to 25 °C; usable "in air up to 200°C. For higher
  temperature, however, the Indenter should operate in vacuum". Cryo to -150 °C; ultra-high strain rate
  module (10^-4 to 10^4 /s, 1 MHz readout); fatigue, DMA/CSM, creep, stress relaxation, impact, scratch,
  tension. Configurations: in-SEM, standalone, desktop SEM, micro-CT, X-ray beamline, AFM.
- **Price.** `public-record`: UKAEA 2022 "in-situ mechanical test stage with high-temperature capability,
  integrated into specific microscopes" £395,000 ex VAT (about $480k); University of Nottingham 2018 Alemnis
  SEM indenter with installation, training and maintenance, through a UK agent, £81,684 (about $110k);
  NIST 2026 "new Alemnis in-situ indenter" $412,051. Band: about $110k (basic ASA) to $480k (high
  temperature, integrated).
- **Lead time.** `public-record`: Nottingham 2018 contract ran May to December 2018 (about 7.5 months);
  NIST 2026 contract period runs to July 2028 (probably includes options). Estimate 4 to 8 months, longer
  for chamber integration.
- **Precedent.** "Modified ASA frames" for synchrotron and tomography; in-situ micro-Raman compression; ASA
  inside a vacuum chamber for "vacuum and controlled gas testing down to < 5 × 10⁻⁷ mbar" with
  "customizable integration with feedthroughs, flanges, and gas lines" and HTM water and LN2 connections;
  the same page proposes hydrogen-hardness mapping "with controlled gas introduction" (described as
  potential, not a demonstrated hot-hydrogen test). Integration at UKAEA into microscopes in a radiological
  area. CNT forests: none found.
- **Interface.** MINDS software: "full control of XYZ positioning, load, and displacement", sequences that
  run "without manual intervention", hardware plug-ins, legacy data import. External API (TCP/IP, Python,
  LabVIEW): not found. Export formats: not stated.
- **Made in / US presence.** Switzerland. US distributor: Angstrom Scientific Inc. (Alemnis distributors page).
- **Contact.** https://alemnis.com/contact/ and https://alemnis.com/distributors/
- **Ask.**
  1. Can the ASA with HTM-800 run in flowing H2/Ar (and ethylene) at 700 to 800 °C in your gas chamber, or
     must the hot zone be in vacuum? What sets that limit?
  2. Is there an external API to launch a MINDS sequence and stream raw load-displacement data, and its cost?
  3. Longest stroke (DHP-100 plus a coarse stage) for mm-tall forests and three-point bending on foil;
     largest flat punch.
  4. Price for ASA + HTM-800 + gas chamber, with US installation and service through the distributor.

## 4. FemtoTools (now part of the Oxford Instruments Group)

- **Sells** (MEMS capacitive force sensing).
  - *NMT04* in-situ SEM/FIB nanoindenter: 0.5 nN to 200 mN with FT-S probes (FT-S200 ±200 µN at 0.5 nN
    noise; FT-S2'000 ±2 mN at 5 nN; FT-S20'000 ±20 mN at 50 nN; FT-S200'000 ±200 mN at 500 nN;
    FT-S200'000-HT, 800 °C, at 1000 nN; 2-axis probes). Piezo 25 µm (0.05 nm noise), coarse 21 mm (1 nm),
    XY 12 × 12 mm; CSM or fatigue to 500 Hz; FT-SEM-HT04 heating to 800 °C; 120 × 72 × 44 mm; tips
    Berkovich, cube corner, flat punch, wedge, conical.
  - *iX05* benchtop "operando" indenter: to 2 N, noise down to 100 pN; fine 20 µm (5 pm noise), coarse 30 mm;
    2 MHz sampling, 500 kHz feedback; integrated vacuum chamber "less than 5⋅10-4 mBar" with "inert gas
    atmosphere or high vacuum"; -150 to +800 °C; high strain rate; 130 × 130 mm stage.
  - *i04* (benchtop, 2 N, 20 µm fine and 40 mm coarse, heating to 400 °C); MTA03 micromanipulation and
    testing; FT-S sensors sold separately.
- **Price.** `public-record`: Army 2024 "iX05 operando indenter" $295,000; NASA 2025 nanoindenter from
  FemtoTools AG $440,685 (model not named in the award; a NASA notice of intent named the iX05,
  `search-snippet`); NASA 2026 "Oxford iX05 nanoindenter purchase" $520,045; NSF MRI 2026 (UT Austin)
  "environmental, multimodal, and high-resolution microelectromechanical system (MEMS)-based
  nanoindenter" $600,678 (brand not named;
  probably this line, an inference). Probes: FT-S270 sensor orders at about $5.9k to $6.1k
  (`search-snippet`). NMT04: no record; `estimate` $200k to $350k from the iX05 and PicoIndenter records.
- **Lead time.** `public-record` contract periods: about 6 months (NASA 2026), 13 to 15 months (NASA 2025,
  Army 2024; probably include warranty or service).
- **Precedent.** NMT04 in SEM/FIB with EBSD and STEM; iX05 vacuum chamber to 800 °C; a NIST sole-source
  notice for an MTA03 (`search-snippet`). CNT forests: none found.
- **Interface.** Brochures describe automated measurement, calibration and mapping; no API or SDK documented.
  Raw-data format not stated.
- **Made in / US presence.** Switzerland (FemtoTools AG, Buchs ZH); femtotools.com now redirects to
  nanoindentation.oxinst.com, "Part of the Oxford Instruments Group". US sales through Oxford Instruments
  America, Inc. (NASA 2026 award).
- **Contact.** https://nanoindentation.oxinst.com/service/contact-us and https://www.oxinst.com/quote-list
- **Ask.**
  1. Can the iX05 chamber be backfilled with H2/Ar at 700 to 800 °C, and do MEMS probes tolerate hydrogen
     and carbon deposits?
  2. Is there a Python or TCP API to start tests and stream the 2 MHz raw data, and its cost?
  3. Largest flat punch on HT and 2 N probes; can the coarse axis drive mm-scale forest compression under
     force feedback?
  4. NMT04 versus iX05 price; US service.

## 5. Micro Materials (Wrexham, UK)

- **Sells.** *NanoTest Vantage* (pendulum with horizontal loading; electromagnetic load, capacitive
  displacement). Standard head 500 mN for indentation and scratch, 100 mN for impact; high-load head 30 N,
  5 N for impact; load resolution 3 nN; displacement resolution 0.002 nm; thermal drift <0.005 nm/s. Options:
  high-temperature stage "to 850 C", "Purge chamber (for purged argon, nitrogen environments)", dual heads,
  liquid cell, humidity 10 to 90 % RH, -20 °C, AFM, ECR, acoustic emission. Nano-impact (strain rate to
  10^4 /s) and impact fatigue; fretting ≤20 Hz, >10^6 cycles; dynamic testing. *NanoTest Xtreme*: vacuum
  (10^-6 mbar per the home page), -40 to 1000 °C, backfill for other low-oxygen environments,
  turbo-pumped in 30 min. *Vantage Alpha* is the entry model. Displacement range not stated.
- **Price.** `public-record`: NPL 2016 "high temperature instrumented indentation tester enclosed in a high
  vacuum chamber" £350,000 (about $470k to $500k; probably an Xtreme, an inference); Centre for Process
  Innovation 2016 £141,992 (about $200k; model not named). `search-snippet`: £220,000 (about 2015) and
  £154,256 (Sheffield, 2019). Band: about $200k to $500k.
- **Lead time.** `public-record`: Centre for Process Innovation contract March to May 2016 (2 months); NPL
  contract 12 months. Estimate 3 to 6 months.
- **Precedent.** Vacuum testing to 1000 °C; purged environments; nano-impact and fatigue (relevant to
  cyclic loading of forests). CNT forests: none found.
- **Interface.** Software links to the Saxonian Institute of Surface Mechanics analysis packages; no external
  control API found.
- **Made in / US presence.** UK ("UK made"). US sales through independent regional representatives listed
  on the Global Representatives page; no US subsidiary found.
- **Contact.** https://www.micromaterials.co.uk/contactus and https://www.micromaterials.co.uk/global-representatives
- **Ask.**
  1. Xtreme: which backfill gases are allowed (H2/Ar, ethylene)? Chamber size; can a robot load samples
     through a load lock?
  2. Usable depth range of the pendulum for compressing tall forests with a large flat punch on the 30 N head.
  3. External control API and raw-data export format.
  4. US installation and service; price for Vantage versus Xtreme.

## 6. Anton Paar (blocked; thin)

- **Sells.** Not verified: the site returned 403. From prior knowledge (verify before use): UNHT3
  ultra-nanoindentation tester (surface-referenced), NHT3 nanoindentation tester and a high-temperature
  vacuum version of the UNHT3.
- **Price.** `public-record`: Navy 2015 "nanoindentation tester" from Anton Paar USA $99,920 (model not
  named). No basis for a high-temperature-vacuum price.
- **Lead time.** `public-record`: 2 months (Navy 2015 contract period).
- **Precedent.** Not assessed (blocked).
- **Interface.** Not found.
- **Made in / US presence.** Not verified (the indentation line is believed to come from Switzerland).
  US subsidiary Anton Paar USA, Inc. (federal record).
- **Contact.** https://www.anton-paar.com/us-en/ (blocked; contact route not verified).
- **Ask.**
  1. Specs of the high-temperature vacuum UNHT3: maximum temperature, vacuum, gas backfill (H2/Ar).
  2. If the UNHT3 references the surface with a second contact (as we understand), does that work on a soft,
     mm-tall forest?
  3. API, price, lead time.

## 7. Nanovea (Irvine, CA; US-made)

- **Sells.** *PB1000* (nano and micro modules together, µN to 400 N, 200 × 150 mm stage) and *CB500* (one
  module). Nano module: 80, 400, 1800 or 4800 mN; noise 0.5, 1, 4 or 12 µN RMS; depth noise 0.04 nm RMS;
  heating 275 or 450 °C; DMA/CSM 0.1 to 100 Hz. Micro module: 20, 40, 200 or 400 N; noise 50 to 1000 µN;
  depth range 1 mm; heating to 600 °C. custom vacuum systems starting at 10⁻⁵ Torr, with humidity, inert gas
  and high-temperature options; fatigue listed.
- **Price.** `public-record`: NIST 2022 "instrumented micro indenter" $115,130. Band: $100k to $200k (upper
  end an `estimate` for a PB1000 with both modules and heating).
- **Lead time.** `public-record`: 6 months (NIST 2022).
- **Precedent.** Custom vacuum and inert-gas systems (vendor page). CNT: none found.
- **Interface.** Not stated.
- **Made in.** US: "engineered and manufactured in California since 2004".
- **Contact.** https://nanovea.com/contact-sales-form/
- **Ask.**
  1. Micro module with its 1 mm depth range and a large flat punch for full-height forest compression, plus
     a three-point bending fixture; force noise at 0.1 to 1 N.
  2. A custom chamber with H2/Ar at 600 to 800 °C?
  3. API for external start and raw-data export; price and lead time.

## 8. Psylotech (Evanston, IL; US-made)

- **Sells.** µTS micro test systems (optical or confocal microscopy, DIC); SEM µTS (vacuum-hardened; a
  lightweight type-c for EBSD); xTS rotating load train for micro- and nano-CT and beamlines; µTS for XRD;
  mixed-mode fracture frame. Options: extended stroke (ring encoder), centering stage, high-speed and
  fatigue (dual crossheads); grips for tension, compression, three- and four-point bending. Heating: chamber
  -100 to 300 °C, 800 °C and 1600 °C furnace designs (licensed from UCL), laser heating to 2500 °C for early
  adopters. Load and resolution specs not on the home page.
- **Price.** `public-record`: Navy 2019 "custom load frame" $74,785; NASA 2018 10 kN premium µTS "with high
  resolution load cell, on-axis displacement and custom" grips $98,330; Navy 2025 small-scale tensile load
  frame $104,079; Navy 2025 micro fatigue load frame $132,149; NIST 2020 and 2021 testing stages $150,285
  and $123,230; Army 2019 micro test system $199,902; Army 2025 10 kN mechanical loading stage "with an in-situ
  integrated direct laser heating system" $264,800; Air Force 2024 X-ray CT load frame $764,650;
  Navy 2021 vacuum strain-gauge load cell $12,368. Band: $75k to $265k for small frames.
- **Lead time.** `public-record`: 7 months (Army 2025 laser-heated stage).
- **Precedent.** Many custom frames for federal labs, including a laser-heated in-situ stage. CNT: none found.
- **Interface.** Not stated.
- **Made in.** US (Evanston, IL).
- **Contact.** https://psylotech.com/contact/
- **Ask.**
  1. A custom long-stroke, low-force frame (0.01 to 10 N; µm to mm stroke) for forest compression and
     three-point bending of forests on 25 to 50 µm stainless foil beside a 750 °C CVD zone, with a cooled
     load cell and hydrogen-compatible materials.
  2. Smallest load cell capacity and its noise floor.
  3. API (Python or LabVIEW), raw-data export, price, lead time.

## 9. Kammrath & Weiss (Germany; Deben was the alternative)

- **Sells.** In-situ tensile and compression modules "from micro newtons to 10 kN" for SEM, light
  microscope, X-ray and glovebox; micro tensile module to 2,000 N (optional 5,000 N), bending to 2,000 N;
  fiber tensile module with force resolution "up to 1×10-5 N"; piezo fatigue module "up to 100 Hz" with a
  laser displacement sensor; bending modules 200 N and 5 kN. Heating modules 300, 500, 800, 1050 and
  1500 °C (high vacuum and variable pressure); the 1050 °C table-top module has an optional "needle valve
  on vacuum flange" for "finely controlled supply of gas or water vapor into the actual heating chamber".
  Custom "special developments".
- **Price.** `public-record` (all to Kammrath & Weiss Technologies Inc): NIST 2019 in-situ miniature tensile
  stage for SEM $71,940; NASA 2016 tensile tester for ceramic matrix composites $82,880; Navy 2021 5 kN
  tensile module $92,130. Band: $70k to $95k per module.
- **Lead time.** `public-record`: 7 months (NIST 2019).
- **Precedent.** Heating with gas or water vapor; glovebox bending; custom builds. CNT: none found.
- **Interface.** "Computer controlled microprocessor unit with extensive software package"; API not found.
- **Made in / US presence.** Germany. US representative SPI Supplies (West Chester, PA); a US entity appears
  in federal records.
- **Contact.** https://www.kammrath-weiss.com/en/contact/ and https://www.kammrath-weiss.com/en/representatives/
- **Deben** (UK, in-situ SEM stages) returned 403 and was not assessed.
- **Ask.**
  1. Can the 1050 °C module's needle valve take H2/Ar and ethylene, and can a 200 N bending module with a
     smaller load cell bend foil-supported forests at 700 to 800 °C?
  2. Lowest-capacity load cell and its noise.
  3. Software API, price, US service.

## 10. Micro Star Technologies (Huntsville, TX; "a Bruker organization")

- **Sells.** Custom indenters in single-crystal diamond (also sapphire, stainless and other hard materials)
  on standard or custom holders: square flat end "Flat 4-side square from 500nm to 200µm" (FP); triangular
  flat end (TP); cylindrical flat-end rods 20 to 200 µm diameter (YP; quote form lists 20, 50, 100 and
  200 µm); flat-end cones 2 to 200 µm (VP); wedges "from 0.3mm to 3mm" long with edge radius <10 nm (WS);
  tapered, cylindrical and rounded wedges; sapphire spheres 130 µm to 2 mm; cones; filament rods. ISO
  14577-2 tolerances; "rigid metal bonding" to steel or titanium holders; holders made to the customer's
  design.
- **Price.** Not published (quote form). `estimate`: low thousands of USD per custom diamond flat punch or
  wedge; weak basis (the only public figure seen is about $6k for a complete FemtoTools MEMS probe with tip,
  `search-snippet`). Needs a quote.
- **Lead time.** Not stated; `estimate` 4 to 8 weeks for custom tips.
- **Precedent.** Makes tips for other makers' holders ("standard design from a manufacturer of nano
  indenting equipment, or a custom design").
- **Interface.** Not applicable.
- **Made in.** US (Huntsville, TX).
- **Contact.** https://microstartech.com/nano-indenter-quote-from-micro-star-technology/ and https://microstartech.com/contact-us/
- **Ask.**
  1. Price and lead time for a 200 µm square diamond flat punch, a 0.5 to 1 mm cylindrical flat (beyond the
     listed 200 µm?) and a 3 mm wedge for three-point bending, on a holder we specify.
  2. Maximum service temperature of the metal bond and holder in H2/Ar or ethylene at 750 °C; sapphire
     versions.
  3. Does Bruker ownership limit supply for a non-Bruker frame?

## 11. Synton-MDP (Switzerland)

- **Sells.** Diamond and other tips for nanoindentation, scratch, compression and bending: Berkovich, cube
  corner, Vickers, Knoop, flat top (flat punch, diameter ≥2 µm, 40, 60 or 90° cone), knives or wedges (60,
  70 or 90°; sharp to 10 µm radius; 10 to 1500 µm long). Materials: diamond, conductive diamond, sapphire,
  ruby, cBN; also WC, SiC and B4C. Holders in titanium, stainless steel, ceramic, Macor, molybdenum or hard
  metal, custom sizes. States it can make tips used "at very high temperatures (up to 1000 °C)" (translated)
  and offers high-vacuum brazing.
- **Price.** Not published; ask.
- **Lead time.** Not stated.
- **Precedent.** High-temperature tips to 1000 °C (vendor statement).
- **Interface.** Not applicable.
- **Made in / US presence.** Switzerland; US distribution not found.
- **Contact.** https://synton-mdp.ch/en/kontakt/
- **Ask.**
  1. Which tip material and braze survive 700 to 800 °C in H2/Ar with ethylene and Fe catalyst contact (cBN,
     sapphire or B4C versus diamond)?
  2. Largest flat punch and longest wedge; price and lead time to the US.

## 12. Futek (Irvine, CA; Interface as the alternative)

- **Sells.** Miniature load cells, e.g. LSB200 S-beam "from 10g to 250g", "nonlinearity starting at ±0.1%",
  "–60 to 200°F (–50 to 93°C)", versions with "vacuum compatibility"; QLA414 "Nano" sensor with 98 kHz
  natural frequency. USB amplifiers and software exist (not reviewed).
- **Price.** Not captured (the item table loads dynamically). `estimate`: hundreds to low thousands of USD
  per miniature load cell plus calibration and amplifier; check the product page.
- **Lead time.** Not captured.
- **Precedent.** Vacuum-compatible versions; no indentation use documented.
- **Interface.** USB amplifiers with an SDK (not verified this session).
- **Made in.** US: "Made in Irvine, CA", "Designed and manufactured in-house".
- **Interface Inc.** (Scottsdale, AZ) designs and manufactures load cells; quote page
  https://www.interfaceforce.com/support/request-for-quote/
- **Contact.** https://www.futek.com/about/contact
- **Ask.**
  1. A vacuum-compatible, low-outgassing 10 g to 1 kg load cell with a temperature rating or water-cooled
     mount for use 10 to 20 cm from a 750 °C zone.
  2. Amplifier sampling rate (≥1 kHz) and a Python-accessible SDK.
  3. Price and lead time with NIST-traceable calibration.

## 13. Physik Instrumente (PI) (Karlsruhe, Germany; Shrewsbury, MA), with Aerotech and Thorlabs

- **Sells.** Piezo nanopositioning stages and actuators, hexapods, motorized stages; PI miCos "Vacuum & Cryo
  Systems"; controllers using the GCS command language.
- **Price.** Not published on the pages read. `estimate`: $5k to $30k for a closed-loop piezo stage with
  controller and $5k to $20k for an encoded long-travel stage (general catalog experience); needs a quote.
- **Lead time.** Not stated.
- **Precedent.** Vacuum and cryo positioning systems (PI miCos).
- **Interface.** PIPython, "Python Library for using PI controllers with GCS command language" (`pip install
  PIPython`, version 2.14.0.0 on PyPI; use is subject to PI's license agreement).
- **Made in / US presence.** Germany; in November 2025 PI's Americas headquarters moved to "a newly
  constructed manufacturing and engineering center in Shrewsbury, MA"; offices in Irvine and Fremont, CA.
- **Contact.** https://www.pi-usa.us/en/contact and https://www.pi-usa.us/en/contact/service/quote-list
- **Aerotech** (headquarters Pittsburgh, PA; manufacturing site not stated on the page): stages and
  Automation1 controllers; Python API not verified this session; https://www.aerotech.com/contact/
- **Thorlabs** (US): piezo and NanoMax stages with list prices and Kinesis software; product page returned a
  bot-check stub (blocked) this session.
- **Ask.**
  1. A vacuum-rated closed-loop piezo stage with ≥100 µm travel on an encoded long-travel stage (≥10 mm) for
     a custom indentation and bending frame; allowed temperature near a 750 °C zone; hydrogen compatibility.
  2. Data-recorder and wave-generator rates through PIPython for oscillatory tests (0.1 to 100 Hz).
  3. Price, lead time, and whether the stage would be built in Shrewsbury.

---

## Sources

All read 2026-12-09. "Fetched" means the page or PDF was read directly; "plain HTTP" means it was read
with a plain HTTP request after the fetch tool was refused; PDFs were read in a temporary directory outside
the repository.

**Bruker**
- https://www.bruker.com/en/products-and-solutions/test-and-measurement/nanomechanical-test-systems/hysitron-ti-990-nanoindenter.html (fetched)
- https://www.bruker.com/en/products-and-solutions/test-and-measurement/nanomechanical-test-systems/nanomechanical-test-system-upgrade-options/automation-interface.html (plain HTTP)
- https://www.bruker.com/en/products-and-solutions/test-and-measurement/nanomechanical-test-systems/nanomechanical-test-system-upgrade-options/multirange-nanoprobe.html (plain HTTP)
- https://www.bruker.com/en/products-and-solutions/test-and-measurement/nanomechanical-test-systems/nanomechanical-test-system-upgrade-options/xsol-high-temperature-stage.html (fetched)
- https://www.bruker.com/en/products-and-solutions/test-and-measurement/nanomechanical-test-systems/resource-library/an-1510-high-temperature-high-throughput-nanoindentation-quantitative-mechanical-property-mapping-and-statistics.html (plain HTTP)
- https://bruker.com/en/products-and-solutions/test-and-measurement/nanomechanical-instruments-for-sem-tem/hysitron-pi-89-sem-picoindenter.html (fetched, first half)
- https://www.bruker.com/en/products-and-solutions/test-and-measurement/nanomechanical-instruments-for-sem-tem/sem-and-tem-heating.html (search snippet)
- https://www.bruker.com/en/products-and-solutions/test-and-measurement/nanomechanical-instruments-for-sem-tem/pi-89-auto.html (search snippet)
- https://www.bruker.com/de/products-and-solutions/test-and-measurement/nanomechanical-instruments-for-sem-tem/tribo-iq-for-picoindenter.html (search snippet)
- https://www.bruker.com/en/meta/forms/bns-form-pages/request-a-quote/tribo.html (link found on the TI 990 page; not opened)
- https://govcontractfinder.com/contracts/notice-of-intent-to-sole-source-purchase-of-a-bruker-nanoind-W912HZ25Q1ALF (search snippet)

**KLA**
- https://www.kla.com/products/instruments/nanoindenters/imicro and https://www.kla.com/products/instruments/nanoindenters/innovation-history (blocked: security block / JavaScript challenge)
- https://www.kla.com/wp-content/uploads/KLA_OptionsDataSheet_Heat-HT.pdf (fetch tool blocked; plain HTTP)
- https://www.kla.com/wp-content/uploads/iMicro.pdf, https://www.kla.com/wp-content/uploads/Nano-Indenter-G200.pdf, https://www.kla.com/wp-content/uploads/NanoFlip.pdf, https://www.kla.com/wp-content/uploads/KLA_AppNote_HighTemp.pdf (plain HTTP)
- https://www.azonano.com/equipment-details.aspx?EquipID=1369 (iNano) and https://www.azonano.com/equipment-details.aspx?EquipID=1357 (iMicro) (fetched; third-party listings of vendor specs)
- https://kla.com/?p=13788 (InSEM HT) and https://kla.com/?p=54884 (1100 °C system abstract) (search snippet; fetch returned empty)
- https://doaj.org/article/e094ae660ed04b73a8af3a3bc6347e4e (Materials & Design 2020, 1100 °C system; search snippet)
- https://www.azom.com/article.aspx?ArticleID=25409 (InView Method Editor; search snippet)
- https://www.kla.com/products/nanomechanical-testers (search result; blocked)

**Alemnis**
- https://alemnis.com/asa/, https://alemnis.com/accessories/load-sensors/, https://alemnis.com/accessories/piezo-actuators/, https://alemnis.com/environmental-control/htm-1000/ (fetched)
- https://alemnis.com/extreme-conditions/vacuum-and-gas-environment/, https://alemnis.com/extreme-conditions/, https://alemnis.com/strain-rate-control/ (fetched)
- https://alemnis.com/asa/minds-software/, https://alemnis.com/modified-asa-frames/, https://alemnis.com/combined-analysis/raman-spectroscopy/ (fetched)
- https://alemnis.com/distributors/, https://alemnis.com/contact/ (fetched)
- https://apps.dtic.mil/sti/trecms/pdf/AD1193190.pdf (DURIP Alemnis upgrade to 1000 °C; search snippet)

**FemtoTools / Oxford Instruments**
- https://www.femtotools.com/ (fetched; 301 redirect to https://nanoindentation.oxinst.com/, fetched)
- https://nanoindentation.oxinst.com/assets/uploads/NMT04_Brochure.pdf (fetched)
- https://nanoindentation.oxinst.com/assets/uploads/2026/Nanoindentation/ix05-brochure.pdf (plain HTTP)
- https://nanoindentation.oxinst.com/assets/uploads/i04_Brochure.pdf (plain HTTP)
- https://nanoindentation.oxinst.com/service/contact-us (link on the home page)
- https://govtribe.com/vendors/femtotools-ag-sjkc5, https://www.governmentcontracts.us/government-contracts/opportunity-details/77512430518800159.htm, https://samsearch.co/gov-explore/federal/combined-ssn-noi-to-sole-source-micromechanical-testing-instrument-for-materials/NIST-SS26-CHIPS-56 (search snippets)

**Micro Materials**
- https://www.micromaterials.co.uk/ , https://www.micromaterials.co.uk/nanotest-xtreme , https://www.micromaterials.co.uk/nanotest-vantage (fetched)
- https://www.micromaterials.co.uk/products/nanotest-vantage , https://www.micromaterials.co.uk/high-temperature , https://www.micromaterials.co.uk/impact , https://www.micromaterials.co.uk/global-representatives (fetched)
- Vantage Alpha datasheet, https://www.micromaterials.co.uk/web/content/217215?unique=12411c94105eaecd52e0cccdc1f8f6beaae34121&download=true (plain HTTP)
- https://www.stotles.com/explore/notices/1e246f9e-9cda-4ab8-8b06-c52346229d44/nano-indentation-equipment-for-material-characterisation-cj-05-15-cat-nanoindent-tr-award (search snippet)

**Other instrument makers**
- https://www.anton-paar.com/us-en/products/details/ultra-nanoindentation-tester-unht3/ and https://www.anton-paar.com/corp-en/products/details/ultra-nanoindentation-tester-unht3/ (blocked, 403)
- https://nanovea.com/mechanical-tester/ (fetched)
- https://www.psylotech.com/ (fetched)
- https://www.kammrath-weiss.com/en/tensile-compression-modules/, https://www.kammrath-weiss.com/en/heaters/, https://www.kammrath-weiss.com/en/bending-modules/, https://www.kammrath-weiss.com/en/special-development/, https://www.kammrath-weiss.com/en/representatives/ (fetched)
- https://deben.co.uk/ (blocked, 403)

**Tips and frame components**
- https://microstartech.com/, https://microstartech.com/nano-indenter-specifications/, https://microstartech.com/contact-us/, https://microstartech.com/nano-indenter-quote-from-micro-star-technology/ (fetched)
- https://www.synton-mdp.ch/ and https://synton-mdp.ch/produkte/nanoindenterspitzen/ (fetched; German, translated)
- https://www.futek.com/store/load-cells/s-beam-load-cells/miniature-s-beam-lsb200 and https://www.futek.com/store/load-cells/load-cells-force-sensors/nano-sensor-qla414 (fetched)
- https://www.interfaceforce.com/ (fetched)
- https://www.pi-usa.us/en/about-pi/ (fetched); https://pypi.org/project/PIPython/ (read through the PyPI JSON API); https://github.com/PI-PhysikInstrumente/PIPython (fetched)
- https://www.aerotech.com/ (fetched)
- https://www.thorlabs.com/thorproduct.cfm?partnumber=MAX381 (blocked: bot-check stub)

**Public purchase records** (USAspending.gov, read through its public API; award page = https://www.usaspending.gov/award/CONT_AWD_<ID>_<agency code>_-NONE-_-NONE-)
- Bruker Nano: N0017318P2038 (NRL, 2018, $430,000, PicoIndenter); W912HZ25PA022 (Army, 2025, $418,935, TI Premier II); VA24017C0070 (VA, 2017, $299,500, TI 980); N0017319P1362 (Navy, 2018, $202,980); W911QY21P0176 (Army, 2021, $169,950); N6893624P0408 (Navy, 2024, $151,560, TS 77 Select); N0042121P0228 (Navy, 2021, $138,360); Hysitron DOCSB134115SU0949 (NIST, 2015, $179,741, in-situ indenter)
- KLA: FA239622P0128 (Air Force, 2022, $320,271); N0018916P1033 (Navy, 2016, $114,800, iMicro through a distributor)
- Alemnis AG: 1333ND26PNB030244 (NIST, 2026, $412,051)
- FemtoTools AG: W911PT25P0030 (Army, 2024, $295,000, iX05); 80TECH25P0001 (NASA, 2025, $440,685); Oxford Instruments America 80TECH26P0015 (NASA, 2026, $520,045, iX05)
- Anton Paar USA: N0017316P0174 (Navy, 2015, $99,920)
- Nanovea: 1333ND22PNB730420 (NIST, 2022, $115,130)
- Psylotech: N0017319P0555, 80NSSC18P3162, N0016725P1159, N0017326P0315, 1333ND20PNB640725, 1333ND21PNB640234, W911QX20P0008, W911QX25PA021, FA239624PB112, N0017322P0429
- Kammrath & Weiss Technologies: 1333ND19PNB680915, NNC16VJ23P, N0017322P0914

**NSF awards** (read through the NSF Awards API; page = https://www.nsf.gov/awardsearch/showAward?AWD_ID=<ID>)
- 1725771 (U. Washington, 2017, $454,179, TI 980); 1725513 (Tuskegee, 2017, $400,455, TI 980); 1726022 (Lamar, 2017, $395,805, brand not named); 2509529 (UT Austin, 2026, $600,678, MEMS-based); 0922994 (UPR Mayagüez, 2009, $184,871, G200); 0959896 (Kentucky, 2010, $580,000, nanoindenter plus nano-impact/fatigue tester, brand not named)

**UK tender records** (fetched)
- https://www.find-tender.service.gov.uk/Notice/025876-2022 (UKAEA, Alemnis, £395,000)
- https://www.contractsfinder.service.gov.uk/Notice/6220f6be-ad26-44e3-b6e3-eb46dd4e6b58 (U. Nottingham, Alemnis SEM indenter, £81,684)
- https://www.contractsfinder.service.gov.uk/Notice/fcf8b4d4-98ef-4028-a331-5b9d1bc8ad31 (NPL, Micro Materials, £350,000)
- https://www.contractsfinder.service.gov.uk/Notice/7a05025e-03a0-4238-a673-fa5a484ef0ed (Centre for Process Innovation, Micro Materials, £141,992)

**CNT papers and precedent**
- High temperature quasistatic and dynamic mechanical behavior of interconnected 3D carbon nanotube structures, Carbon (2019), doi:10.1016/j.carbon.2018.09.075; accepted manuscript https://iris.unitn.it/bitstream/11572/217818/1/1-s2.0-S0008622318308911-main.pdf (plain HTTP)
- Pathak, Raney, Daraio, Carbon 2013, doi:10.1016/j.carbon.2013.06.083; https://raney.seas.upenn.edu/wp-content/uploads/2016/12/Pathak-2013-Effect-of-morphology-on-strain-recovery-of-VACNTs.pdf (plain HTTP)
- Pathak et al., J. Mater. Res. 2013, doi:10.1557/jmr.2012.366 (search snippet)
- In situ mechanochemical modulation of carbon nanotube forest growth, Chem. Mater. 31(2), doi:10.1021/acs.chemmater.8b03627; https://www.osti.gov/biblio/1498100 (fetched)
