# Benchtop SEM for imaging the forests: survey and build-or-buy note

**Status:** side note, draft of 2026-12-12. Not for the BOM or the design yet.

**Question:** could a desktop or benchtop scanning electron microscope (SEM) image the CNT forests (multiwall
tubes 5 to 15 nm across, forests micrometers to millimeters tall, on 15 to 20 mm silicon coupons: 15 mm square in the substrate run's current design, 20 mm in `docs/interfaces.md`), possibly loaded
by the robot (UR12e with a Robotiq Hand-E on a MiR250), and could we build our own SEM?

**Method:** plain web searches and page reads on 2026-12-12; without signing in, filling in forms or contacting
anyone. Bracketed numbers point to the sources in section 6; each gives the URL, the kind
of source and the read date. "Snippet" marks a figure seen only in a search-result snippet. Three helper
agents read some of the pages, and those sources say so. The shared web-search budget (200 searches) ran out
partway through, so some gaps remain (section 7). Afterwards the lead run read BYU's facility rates and some
used-instrument listings through the lab Pi (2026-12-12); those additions are marked "lab Pi".

## Short answer

- **Forest morphology, yes; single tubes, only with field emission.** Benchtop makers state 5 to 15 nm
  resolution for their tungsten and CeB6 instruments and <2.0 nm for the one field-emission model, the
  Phenom Pharos G2 [1]. BYU forests grown from 4 nm iron had 89 to 152 tubes per µm² [2], so
  neighboring tubes sit about 80 to 110 nm apart: every benchtop separates them, and alignment, waviness,
  buckles and density changes along a sidewall are within reach. Seeing the 5 to 15 nm tubes themselves
  takes the Pharos G2 or BYU's Verios; tube diameters belong to TEM.
- **Robot loading: plausible, no precedent found.** No published case of a robot arm loading a benchtop SEM
  turned up. The Phenom line has the most usable hook (the PPI Python library, standard on the XL [3])
  and the shortest published load-to-image time (<30 s to <60 s [4][3]). Hitachi added optional
  Python scripting to the TM4000PlusIII [5].
- **Build our own: no.** Ben Krasnow's 2011 build reached about 50 µm for $1,500 and 100 hours
  [6][7]; the best low-cost academic build (UBC) reached a few hundred nanometers for about
  $5,000 plus a pump, after work reported since at least 2019 [8][9]. No homemade SEM is documented at 100 nm, and 10 nm needs a
  commercial-class gun, vacuum and lenses. A refurbished Hitachi TM1000 sells for $14,900 to $16,500
  [10].

## 1. Desktop and benchtop SEMs

Tables 1a and 1b share rows: Table 1a gives what each instrument images and holds, and Table 1b covers automation and buying.
Figures are as each maker states them (best case, on a test sample). Newer generations have replaced several
of the models asked about: Thermo Fisher's XL G3 and Pure G7 datasheets are dated 2025 [3][11] and its
product pages now list the Pure, Pro and ProX G7 [12]; Hitachi launched the TM4000PlusIII and TM4000III on
2024-08-22 [13]; JEOL USA's NeoScope page now shows the JCM-7000Plus [14]. The older generations are
the ones to look for used or as demo units.

### Table 1a. Imaging and sample handling

| Model | Electron source | Resolution, as stated | kV | Magnification | Largest sample | Loading and time to image |
|---|---|---|---|---|---|---|
| Thermo Fisher Phenom Pharos G2 | Schottky field emission, >10,000 h [1] | <2.0 nm SE and 3 nm BSE at 20 kV; 10 nm SE at 3 kV [1] | 1 to 20 [1] | to 2,000,000x; color navigation camera 27 to 160x [1] | 25 mm diameter; options 35 mm diameter and 100 mm height [1] | holder into a vent/load slot; optical image <5 s, electron image <30 s [1] |
| Phenom XL G2 (2020) | CeB6 [15] | <10 nm [15] | 5, 10, 15; 4.8 to 20.5 in advanced mode [15] | 160 to 200,000x; optical 3 to 16x [15] | 100 × 100 mm, 40 mm high [15] | <5 s optical, <60 s electron [15] |
| Phenom XL G3 (2025, current) | CeB6, 3,000 h [3] | <9 nm [3] | 2, 5, 10, 15, 20; 4.8 to 20.5 advanced [3] | 160 to 200,000x [3] | 100 × 100 mm, 40 mm high [3] | <5 s optical, <60 s electron [3] |
| Phenom Pro G6 and ProX G6 (the ProX adds EDS [16]) | CeB6 [4] | ≤6 nm SE, ≤8 nm BSE [4] | 5, 10, 15; 4.8 to 20.5 advanced [4] | 160 to 350,000x; optical 20 to 134x [4] | 25 mm diameter (32 mm option), 35 mm high (100 mm option) [4] | <5 s optical, <30 s electron [4] |
| Phenom Pro G7 and ProX G7 (current) | CeB6 [12] | ≤6 nm [12] | 5 to 15; 4.8 to 20.5 advanced [12] | not on the page | same as Pro G6 [12] | "Electron imaging in just 30 seconds from sample loading" [12] |
| Phenom Pure G6; Pure G7 (2025) | CeB6, 3,000 h [11] | <15 nm (G6 [16]; G7 [11]) | 2, 5, 10 (G7) [11] | 160 to 175,000x [11] | same as Pro G6 [11] | <5 s optical, <30 s electron [11] |
| Hitachi TM4000Plus II and TM4000 II | pre-centered tungsten cartridge [17] | not published | 5, 10, 15, 20 [17] | 10 to 100,000x (photo), 25 to 250,000x (display) [17] | 80 mm diameter, 50 mm thick; stage 40 × 35 mm [17] | not stated; 67 L/s turbo pump and a diaphragm pump [17] |
| Hitachi TM4000PlusIII and TM4000III (2024) | tungsten hairpin cartridge [5] | not published; DTU Nanolab rates the older TM3030Plus at "\~25 nm" in use [18] | 5, 10, 15, 20 [13] | 10 to 100,000x [13] | 80 mm diameter, 50 mm thick [13] | not stated |
| JEOL NeoScope JCM-7000 (2019) | tungsten (as the Plus [14]) | not found | 5, 10, 15 [19] | not found | not found | not stated |
| JEOL JCM-7000Plus (current) | tungsten, Wehnelt-integrated [14] | 6.0 nm SE, 8.0 nm BSE at 20 kV, 12 mm working distance [14] | 5, 10, 15, 20 [14] | ×10 to 100,000 on a 128 × 96 mm frame [14] | 80 mm diameter × 50 mm; stage X and Y 40 mm [14] | not stated |
| Coxem EM-30N and EM-30AXN (the AXN adds EDS) | pre-centered tungsten [20] | <5 nm [20] | 1 to 30 [20] | 20 to 150,000x [20] | 70 mm wide × 45 mm high; stage 35 × 35 mm, tilt 0 to 45° [20] | not stated |
| Coxem EM-40 (newest Coxem) | tungsten [21] | <5 nm [21] | 1 to 30 [21] | ×20 to 250,000 [21] | 70 mm square × 45 mm [22]; stage X, Y and Z 40 mm [21] | not stated |
| SEC SNE-4500M Plus | pre-centered tungsten cartridge [23] | 5 nm SE at 30 kV [23] | 1 to 30 [23] | 20 to 100,000x in the data table, 150,000x in the text [23] | 80 mm diameter × 35 mm; tilt 0 to 45° in the table, −45 to 90° in the text [23] | not stated |
| SEC SNE-Alpha (2023) | pre-centered tungsten cartridge [24] | 5 nm SE at 30 kV [24]; 10 nm BSE at 30 kV (snippet) [25] | 1 to 30 [26] | to 250,000x [26] | 80 mm diameter [26]; 5-axis motorized stage [24] | pump-down 90 s, vent 15 s [24] |
| Hirox SH-5500P | not stated | 5 nm SE [27] | 1 to 30 [27] | to 150,000x [27] | 80 mm diameter × 40 mm; tilt −15 to +90° (also given as −45 to +90°) [27] | not stated |
| Delong LVEM5 and LVEM25E (low-voltage TEMs with an SEM mode) | field emission [28] | TEM 1.2 nm and 1.0 nm; SEM mode not stated [28] | 5; 10, 15, 25 [28] | not stated | the LVEM5 is "designed for particle samples" [28]; built for thin specimens, not 20 mm coupons (our reading) | not stated |
| CIQTEK SEM2100 (compact; CIQTEK's SEM list has no benchtop model) | tungsten [29] | 3 nm SE, 4 nm BSE at 20 kV [29] | 0.2 to 30 [29] | 1 to 300,000x [29] | stage XY 125 mm, Z 50 mm [29] | optional load lock [29] |

Not checked (search budget): Tescan, Zeiss, Emcrafts and Seron compact models.

### Table 1b. Automation, robot precedent, price and lead time

| Model | Automation and API | Robot-loading precedent | New price (how firm) | Used or demo price (asking) | Lead time |
|---|---|---|---|---|---|
| Phenom Pharos G2 | PPI (Python, PyPhenom) optional; Remote UI [1][30] | MIT's CRESt agent drives a Pharos through Python; who loads the samples is not described [31][32] | not published; distributor quotes only [33] | none found | not published |
| Phenom XL G2 and XL G3 | PPI standard on both [15][3] | the EMSBot paper names the Phenom XL and the SNE-Alpha as benchtop SEMs used in self-driving labs (snippet) [34] | not published [33]; NSF award 1919563, $186,635 in 2019, funded a Phenom XL at one college (award total; the XL link is a snippet) [35] | none found | not published |
| Phenom Pro and ProX, G6 and G7 | PPI and PPA listed [12] | none found | not published; a 2023 college board memo puts a ProX G6 with EDS, bought and installed, above $60,000 [36] | used Phenom G6 Pro, $75,000 asking (LabX, lab Pi, 2026-12-12; [`used-market.csv`](used-market.csv)) | not published |
| Phenom Pure G7 | PPI and PPA listed [12] | none found | "Please Inquire" on Thermo Fisher's own LabX listing [37] | none found | not published |
| Hitachi TM4000 II and III | III: recipes, plus optional Python scripting and EM-Flow Creator [5][38] | none found | not published; the discontinued TM3030 at CNY 1.0 to 1.5 million on a Chinese portal (indicative) [39] | refurbished TM1000 $14,900 to $16,500 (dealers on LabX, undated) [10]; TM1000 $22,000 (LabX guide, 2022) [40]; TM-1000 $9,999 on eBay (snippet) [41]; used TM1000 $8,000 asking (LabX, lab Pi, 2026-12-12; [`used-market.csv`](used-market.csv)) | not published |
| JEOL JCM-7000 and JCM-7000Plus | Neo Action option, Montage; no API published [14] | none found | from 6,500,000 yen for the body (JEOL, 2019; about $59,000 at 110 yen per dollar, our conversion) [42]; $97,863 funded for one at a university, 2019 or later [43]; a NeoScope with EDS "just under $120,000" (dealer, 2016) [44] | JCM-5000 (2009) GBP 6,750 ex VAT (university-surplus reseller) [45]; JCM-5000 $11,800 to $27,000 (LabX guide, 2022) [40]; JCM-5000 US $18,004.92 on eBay.de (snippet) [41]; JCM-5000 $22,000 and $11,661 on eBay and GBP 10,000 on LabX, asking (lab Pi, 2026-12-12; [`used-market.csv`](used-market.csv)) | not published |
| Coxem EM-30N and EM-40 | auto focus, filament, brightness and contrast; no API published [20][21] | none found | EM-40 list $84,996, or $64,996 with a trade-in until 2026-12-31 [46]; EM-30N education package $49,995 (ended 2026-07-31) [47] | EM-40 demo with EDS and EBSD $139,000 against a $202,000 list [48]; tradeshow EM-40 $74,995 (ended 2026-07-31) [49] | the tradeshow unit was "in stock" [49]; otherwise not published |
| SEC SNE-4500M Plus and SNE-Alpha | auto start, focus, stigmator and gun alignment; no API published [23][24] | named in the EMSBot paper (snippet) [34] | SNE-4500M at CNY 0.5 to 1.0 million on a Chinese portal (indicative) [50] | none with a price | not published |
| Hirox SH-5500P | "Automatic adjustments"; no API published [27] | none found | not found | not found | not published |
| Delong LVEM5 and LVEM25E | not checked | none found | "about 20% of the cost of a base model HV-EM" [28] | LVEM5 for parts, $23,274 (2026-06-10; snippet) [51] | not published |
| CIQTEK SEM2100 | optional SDK for image acquisition, operating conditions, power and stage [29] | none found | not found | not found | not published |

**Price bands.** Two published bands frame the table: "Benchtop SEMs: $80K–$250K each" from federal
purchase data (R&D World, March 2026; snippet) [52], and SEMs of every kind at $70,000 to $1,000,000 new
and $2,500 to $550,000 used (LabX, 2022) [40]. The firm new prices found are all tungsten: the Coxem
EM-40 at $84,996 list [46] and JEOL's 2019 body price of 6.5 million yen [42]. No Phenom price is
published; the one public record puts a ProX G6 with EDS above $60,000 installed [36]. Field emission costs
more: JEOL says FEG SEMs "typically cost two to four times more than a conventional SEM" [53]. Used
prices run "50 percent or more" below new [54]. No maker or distributor publishes a lead time; a quote
request (a draft for Sterling to send) would give one.

## 2. Can a benchtop SEM do the job?

**What the SEM is for here.** In this project's questions the SEM is a post-growth check: density judged from
SEM images, alignment and density along the forest height, and the structure where a compression test changed
the forest ([`requirements/questions.yaml`](../requirements/questions.yaml) lines 134, 159 and 176;
[`science/questions.md`](../science/questions.md) line 306). None of these needs the tube walls.

**Resolution against feature size.**

| Feature | Size | What resolves it |
|---|---|---|
| A single tube | 5 to 15 nm across (this project) | the Pharos G2 (<2.0 nm at 20 kV) [1] or BYU's Verios; at the limit for the ≤6 nm CeB6 and tungsten benchtops [4][14]; even a field-emission environmental SEM "cannot reliably distinguish individual CNTs from small bundles" [55] |
| Spacing between tubes in BYU forests | about 80 to 110 nm (89 to 152 tubes per µm² [2]; spacing is one over the square root of the density, our arithmetic) | every benchtop in Table 1a; DTU Nanolab rates a TM3030Plus at about 25 nm in practice [18] |
| Bundles, waviness, alignment, buckles | 0.1 to 10 µm | every benchtop; BYU's forest papers used 80x to 25,000x [56] |
| Forest height | 50 to 500 µm in BYU work [2], up to millimeters here | low magnification: JEOL and Hitachi start at 10x [14][17], a 12.8 × 9.6 mm field on JEOL's 128 × 96 mm frame (our arithmetic); Phenom electron images start at 160x, with a color camera below that [4][1] |

**Side view.** Three ways, all used before:

- Cleave the coupon through the forest and image the cleaved face. BYU's carbon-infiltrated forests were
  "scored and snapped" for cross-sections [56]. This ends the coupon's life, which is fine at the end of a run.
- Tilt without cleaving. A forest grown on patterned catalyst has free sidewalls, and BYU's carbon-infiltrated
  forests have been imaged at 80° tilt on the Verios [57]. Benchtop tilt: Coxem EM-30N 0 to 45° [20], SNE-4500M Plus
  0 to 45° [23], Hirox SH-5500P to +90° [27], Phenom tilt-and-rotation holders including a motorized
  one [1]; DTU Nanolab's TM3030Plus has no tilt [18].
- Stand the coupon on edge on a 90° stub. On edge, a 20 mm coupon is 20 mm tall (a 15 mm one, 15 mm): under the 35 mm limit of the
  Phenom Pro and Pure [4] and the 45 to 50 mm limits of the Coxem, JEOL and Hitachi instruments
  [20][14][17].

**Coating.** Forests conduct, so a grounded forest needs no gold or carbon coating, and coating would change
the surface later tests see. In BYU's work, the samples that charged were epoxy-filled forests, not bare ones
[2]. Two cautions for this instrument: the quartz carrier insulates the coupon, so the SEM holder needs a
contact on the coupon or the forest (or the coupon moves onto a metal holder); and where that path is poor, the
low-vacuum (charge-reduction) modes of the Phenom [1], JEOL [19], Hitachi Plus [17] and SEC
[24] instruments help.

**Published examples on a benchtop SEM.** No paper turned up that images VACNT forests on a Phenom, Hitachi TM
or JEOL NeoScope; the search budget ran out before searches on Coxem, SEC and Google Scholar full text. The
vendors use nanotubes as showcase images: a "Carbon Nanotube 'Forest'" at 100,000x with the SE detector, the
file named for the Phenom Pharos [58]; "CNT / 150,000x / 30kV" in the SEC SNE-Alpha brochure
[24]; and "Nano tube (100,000 times)" in Coxem's EM-30 brochure [20]. The fetch tool could not
show the images, so whether single tubes are visible in them is not checked.

**Fit with this instrument's samples.** The 20 × 20 mm coupon is 28.3 mm across its corners
([`docs/interfaces.md`](../docs/interfaces.md)). It does not fit the standard 25 mm holders of the Phenom
Pharos, Pro, ProX and Pure; it fits their 32 mm or 35 mm options [4][1], the Phenom XL
(100 × 100 mm) [3] and the 70 to 80 mm chambers of the Hitachi, JEOL, Coxem, SEC and Hirox instruments.
The 44 × 32 mm growth carrier (54.4 mm across, our arithmetic) fits only the XL and those 70 to 80 mm
chambers. A 15 × 15 mm coupon (21.2 mm across, the agent-proposed fallback in `docs/interfaces.md` and the size in the
substrate run's current design) would fit the standard Phenom holder.

**Robot loading.**

- *Precedent.* None found for a robot arm loading a benchtop SEM. The nearest cases: MIT's CRESt agent operates
  a Phenom Pharos through Python [31] in a platform with "automated electron microscopy" whose sample
  loading is not described [32]; EMSBot, a robot that prepares SEM stubs for self-driving labs and
  names the Phenom XL and SNE-Alpha (snippet) [34]; and AutoRASOR, autonomous imaging on a floor-standing
  Hitachi SU7000 through Hitachi's Python API, where "The user first loads the samples" [59].
- *Software.* Phenom's PPI offers "hundreds of callable functions to control the electron beam, sample stage,
  EDS, and more" and reads status such as kV and vacuum, from a Windows PC on the network [30]. It is
  standard on the XL [15][3] and optional on the Pharos [1]. Hitachi lists Python scripting as a
  TM4000PlusIII option [5][38]. JEOL, Coxem, SEC and Hirox publish automation features but no
  API; CIQTEK's compact SEM2100 has an optional SDK [29].
- *Mechanics.* A Phenom takes a holder through its vent/load mechanism and gives an electron image in <30 s
  (Pharos, Pro, Pure) or <60 s (XL) [1][4][11][3]. SEC gives 90 s to pump down and 15 s to
  vent [24]; the others publish no time. The XL's 100 × 100 mm sample area (up to 36 pin stubs of 12 mm [3]) could take several
  coupons per load. The Phenom imaging modules weigh 50 kg (Pro G6) to 75 kg (XL, Pharos) and want a 120 × 75 cm
  or 150 × 75 cm table [4][3][1]. Whether a UR12e with a Hand-E can open the door, seat a holder
  and close the door on any of these is untested; it needs the maker's holder drawings or a demo.
- *Where the SEM sits.* BYU's facility SEMs are shared, staff-trained instruments in another building, so robot
  loading means an SEM in or next to the robot cell. Whether the robot should carry samples to outside
  instruments is still open (item 29 in [`docs/overview.md`](../docs/overview.md)).

## 3. BYU's SEMs and how to access them

| Instrument | What it is | What it offers for forests | Sources |
|---|---|---|---|
| Thermo Scientific Verios G4 UC | field-emission SEM | "sub-nanometer resolution from 1 to 30 keV"; ETD, BSE, EDS and EBSD detectors; STEM | [60][61]; BYU CNT papers used it, including 80° tilt views [57], and SEM at the facility measured tube diameters [62] |
| Thermo Scientific Apreo C, low vacuum | field-emission SEM | uncoated samples at low kV (an uncoated fruit fly at 2 kV) | [63] |
| FEI Helios NanoLab 600 DualBeam | FIB-SEM | small ion-milled cross-sections, 3D sectioning, EBSD, TEM sample preparation | [64][60] |
| Tecnai TF-20 | TEM | tube diameters and wall counts | [64] |

- **Sample size:** all three SEM chambers take samples up to 12 in. long "with no stage travel" (snippet)
  [64], so a coupon on its carrier fits.
- **Access:** operators are trained by facility staff, and group training is free for BYU students, faculty and
  staff (snippet) [61]. The facility is in the Eyring Science Center Annex, and its stated purpose is
  training (snippet) [65].
- **Rates (read through the lab Pi, 2026-12-12):** the facility's operating cost is about $300 per hour, and BYU
  subsidizes it. Users from the colleges of Computational, Mathematical and Physical Sciences, Engineering and
  Life Sciences pay $30 per hour for the TF-20, Verios, Apreo and Helios ($40 for the Krios), regular or after
  hours. Other BYU users pay $80 (Verios, Apreo), $100 (Helios), $150 (TF-20) and $175 (Krios) per hour.
  BYU users get staff assistance at no extra charge. Off-campus users pay $105 to $200 per hour plus $300 per
  hour of staff assistance [66].
- **Integrated Microfabrication Lab cleanroom:** its equipment list names no SEM or FIB (snippet; the page timed
  out) [67].
- **Department and group SEMs:** the Davis and Vanfleet group's resources page lists no SEM [68].
  Chemistry, Geological Sciences and other departments were not checked.
- **What it means here:** at $30 per hour, the EM-40's $84,996 list price [46] equals about 2,800 hours of
  Verios time (our arithmetic), before a benchtop's service and filaments. The facility
  wins on cost and resolution; it loses on robot access and on turnaround if every coupon is to be imaged.

## 4. Building our own SEM: a feasibility note

**What others built.**

| Project | What it reached | Cost and time |
|---|---|---|
| Ben Krasnow (Applied Science), 2011, from scratch: tungsten filament, two electrostatic lenses of copper pipe and Teflon, 10 kV, phosphor screen and photomultiplier, rotary and diffusion pumps to 7.6 × 10⁻⁴ Torr, a 555-timer scan generator [69] | first scans at about 50 µm resolution (5 kV), aiming for 1 µm [6]; about 50x [7] | $1,500 and 100 hours [7] |
| Ben Krasnow, 2014: a 1980s JEOL JSM-T200, imaged digitally through an oscilloscope [70] | a working commercial SEM | the shipping cost [70] |
| Kuzyk, Dimitrakopoulos and Nojeh (UBC), Nat. Commun. 2025: a laser-heated CNT-forest cathode, a chamber at about 10⁻² Torr, 25 to 35 kV [8] | "a few hundred nanometers", stated conservatively as better than 1 µm; 310 nm probe [8]; an earlier target of 50 nm [9] | about $5,000 without the vacuum pump [8]; work reported since at least 2019 [9]; designs under a UBC non-commercial license [71] |
| Five Hackaday.io builds, 2017 to 2026 | none has posted a first image; three stalled or are on hold [72] | budgets under $5,000 [72] |
| Open Beam Interface (open hardware): a scan generator and capture board that digitizes old SEMs | images up to 16,384 × 16,384 pixels, dwell 50 to 250 ns; set up per microscope [73] | not found |

The UBC microscope's electron source is itself a CNT forest heated by a small laser [8]: interesting for
this group, but a research topic, not a shortcut.

**The hard parts.**

- **Electron source and its vacuum.** A tungsten hairpin emits from about 100 µm, lasts about 100 h and works at
  10⁻¹ to 10⁻⁵ mbar; CeB6 emits from 25 µm, lasts 3,000 h and needs 10⁻⁷ mbar; a Schottky field emitter emits
  from 100 nm, lasts more than 10,000 h and needs 10⁻⁹ mbar [74]. Schottky guns are 100 to 1,000 times
  brighter than tungsten (10⁷ to 10⁸ against 10⁵ A cm⁻² sr⁻¹) with a narrower energy spread (0.5 to 0.6 eV
  against 1 to 3 eV) [75]. A home build can run tungsten. CeB6 and field emission need a differentially
  pumped gun with clean, bakeable seals (ion-pumped for field emission); none of the home or low-cost builds
  found used either. Benchtop tungsten filaments cost about
  $250 each (six for about $1,500) [44].
- **High-voltage and lens-current stability.** Our estimate, with stated assumptions (chromatic aberration
  coefficient 10 mm, beam half-angle 5 mrad, focal length 10 mm, textbook relations, not a maker's
  specification): chromatic blur stays below the probe size if the relative energy spread ΔE/E is under
  2 × 10⁻² for a 1 µm probe, 2 × 10⁻³ for 100 nm and 2 × 10⁻⁴ for 10 nm; focus stays inside the depth of field
  if the lens current holds to 1 % for 1 µm, 0.1 % for 100 nm and 100 ppm for 10 nm. A tungsten gun's own 1 to
  3 eV spread [75] is already 1 to 3 × 10⁻⁴ at 10 kV, the whole 10 nm budget, so the high-voltage
  supply has to hold to tens of ppm and commercial columns reach 10 nm with smaller apertures and higher kV.
  Hobby builds work at the 1 % end.
- **Scan generator and acquisition.** Solved in open hardware: the Open Beam Interface reaches 16,384 × 16,384
  pixels and 50 to 250 ns dwell [73]; Krasnow started with 555 timers and an oscilloscope [69].
- **Vacuum.** Tungsten benchtops use a 67 L/s turbo pump backed by a diaphragm pump [17]; Krasnow used
  rotary and diffusion pumps [69]; the UBC design sidesteps high vacuum by running at about 10⁻² Torr
  [8].
- **Vibration and stray fields.** Coxem asks for a magnetic field below 0.50 mG (50 nT) at its tungsten
  benchtops [20]. A homemade column without mu-metal shielding and a stiff frame will see more than that
  in a lab with a robot, pumps and heaters.
- **Detectors.** An Everhart-Thornley detector needs a scintillator at about +10 kV, a light pipe and a
  photomultiplier [76]; Krasnow used a phosphor screen and a photomultiplier [69]. A photodiode
  backscatter detector is simpler, and an open-hardware design with a BOM was published in HardwareX in 2023
  [77]. Detector prices were not found.

**Rough cost and effort by resolution.**

| Target | Evidence | Money | Effort | Verdict |
|---|---|---|---|---|
| About 1 µm | UBC: a few hundred nanometers for about $5,000 plus a pump [8]; Krasnow: about 50 µm for $1,500 [6][7] | $5,000 to $10,000 with pumps (our estimate from those two builds) | months of skilled part-time work; most hobby builds stall before a first image [72] | feasible, but shows forest height and coarse texture, which a camera already gives |
| About 100 nm | no homemade SEM documented at this level; UBC aimed for 50 nm and reported a few hundred nanometers [9][8] | unknown; a used tungsten floor SEM that already does better sells for $2,300 to $13,850 (Hitachi S-500 series, LabX 2022) [40] | a year or more of an engineer's time (our estimate) | not worth it: buy or borrow |
| About 10 nm | only commercial instruments: CeB6 at 10⁻⁷ mbar or Schottky at 10⁻⁹ mbar [74], with ppm-class supplies (estimate above) | more than a new benchtop (our estimate) | an instrument company's development program | no |

**Verdict.** Don't build one for this project. A homemade SEM is a research project of its own (UBC's ran from a
2019 conference abstract [9] to a 2025 paper [8]), and the best a home build has shown, a few hundred nanometers to 1 µm, covers forest height and coarse
texture, which a camera already gives. The useful range for these forests, 10 to 100 nm, costs $14,900 to
$16,500 as a refurbished TM1000 [10], $2,300 to $13,850 as an old floor SEM [40], or $30
per hour at BYU [66]. If someone wants a side project, restoring an old floor SEM with the Open
Beam Interface [73] teaches the same physics and ends with a working instrument.

## 5. Recommendation

Image the forests at BYU's Electron Microscopy Facility for now: the Verios G4 UC already images this group's
forests, including 80° tilt views [57], resolves single tubes, and takes a coupon on its carrier
[64]. If the robot should image every coupon in the cell, the instrument to ask Thermo Fisher to quote
is a Phenom XL (G3 new, or a G2 used or demo): PPI Python control is standard, the 100 × 100 mm stage takes the
quartz carrier, and an image is ready in under 60 s [3]; choose a Pharos G2 instead only if single tubes must
be seen in the cell (its price is not published; field-emission SEMs typically cost two to four times more
[53]). Do not build an SEM.

## 6. Sources

All sources read 2026-12-12. "By a helper agent" means one of the three research agents read the page and
reported the quoted figure.

1. Thermo Fisher, Phenom Pharos G2 Desktop FEG-SEM datasheet DS0287-EN-10-2021. https://documents.thermofisher.com/TFS-Assets/MSD/Datasheets/desktop-sem-datasheet-pharos-DS0287.pdf. Manufacturer datasheet; read 2026-12-12.
2. S. G. Noyce, R. R. Vanfleet, H. G. Craighead, R. C. Davis, "High surface-area carbon microcantilevers", Nanoscale Adv. 1, 1148 (2019): "areal density numbers of 89–152 nanotubes per µm²" (4 nm Fe), forests 50 to 500 µm tall, epoxy-filled samples charged. DOI 10.1039/c8na00101d; https://pmc.ncbi.nlm.nih.gov/articles/PMC9418787/. Paper (open access); read 2026-12-12.
3. Thermo Fisher, Phenom XL G3 Desktop SEM datasheet DS0328-EN-07-2025 (the XL G2 datasheet address now serves this sheet). https://documents.thermofisher.com/TFS-Assets/MSD/Datasheets/phenom-xl-g2-datasheet.pdf. Manufacturer datasheet; read 2026-12-12.
4. Thermo Fisher, Phenom Pro G6 Desktop SEM datasheet DS0341-EN-10-2021. https://documents.thermofisher.com/TFS-Assets/MSD/Datasheets/desktop-sem-datasheet-pro-DS0310.pdf. Manufacturer datasheet; read 2026-12-12.
5. Hitachi High-Tech America, TM4000PlusIII page (Python scripting and EM-Flow Creator listed as options). https://hte.hitachi-hightech.com/tm4000-plus-iii-tabletop-sem. Manufacturer web page; read 2026-12-12.
6. Hackaday, 2011-03-23, "DIY scanning electron microscope" (Ben Krasnow): first scans "only around 50uM" at a 5 kV potential; goal "resolutions down to the 1uM range". https://hackaday.com/2011/03/23/diy-scanning-electron-microscope. Hackaday article; read 2026-12-12.
7. Popular Science, 2011-08-02, "You Built What?! A Scanning Electron Microscope" (Ben Krasnow): $1,500, 100 hours, about 50x versus 1,000x or more for commercial SEMs, 1/15 s per image; labs pay "upward of $250,000 for a high-end SEM". https://www.popsci.com/diy/article/2011-07/you-built-what-scanning-electron-microscope/. Magazine article; read 2026-12-12.
8. C. Kuzyk, A. Dimitrakopoulos, A. Nojeh, "Concept and Demonstration of a Low-cost Compact Electron Microscope Enabled by a Photothermionic Carbon Nanotube Cathode", Nat. Commun. 16, 8067 (2025), DOI 10.1038/s41467-025-63413-2. Preprint full text: the prototype's "resolution of a few hundred nanometers" and "imaging resolution of better than 1 micrometer"; probe 310 nm; prototype cost "\~$5,000" without the vacuum pump; chamber "typically held at only \~1x10⁻² Torr" (superscript restored); 25 to 35 kV. https://arxiv.org/pdf/2503.22910. Paper (preprint text extracted from the PDF); read 2026-12-12.
9. Kuzyk et al., "AweSEM: Removing Barriers to Innovation with a Tabletop, Low-Cost SEM", EIPBN 2019 abstract: aim of 50 nm resolution at 1 mm working distance, a sealed tube, a laser-heated CNT-forest gun at 30 kV. https://eipbn.org/abstracts/2019/papers/P2-01.pdf. Conference abstract (text extracted from the PDF); read 2026-12-12.
10. LabX, Hitachi SEM listings: refurbished TM1000 at $16,500 (plain), $16,500 (Oxford EDS and motorized stage) and $14,900 (manual stage); refurbished TM3000, TM3030 and TM3030Plus and a new TM4000Plus III "Please Inquire". https://www.labx.com/product/hitachi-scanning-electron-microscope. Marketplace listings (dealer asking prices, undated); read 2026-12-12.
11. Thermo Fisher, Phenom Pure G7 Desktop SEM datasheet DS0311-EN-06-2025. https://documents.thermofisher.com/TFS-Assets/MSD/Datasheets/desktop-sem-datasheet-pure-DS0311.pdf. Manufacturer datasheet; read 2026-12-12.
12. Thermo Fisher, Phenom Pure, Pro and ProX G7 features page (the page's own text also gives 2 to 10 kV for the Pure and 2 to 20.5 kV for the Pro and ProX). https://www.thermofisher.com/us/en/home/electron-microscopy/products/desktop-scanning-electron-microscopes/phenom-pure-pro-prox/features.html. Manufacturer web page; read 2026-12-12.
13. Hitachi, press release 2024-08-22, global launch of the TM4000PlusIII and TM4000III. https://www.hitachi.com/en/press/articles/2024/08/0822/. Manufacturer press release; read 2026-12-12.
14. JEOL USA, NeoScope benchtop SEM page (JCM-7000Plus specifications; Neo Action automation option). https://www.jeolusa.com/PRODUCTS/Scanning-Electron-Microscopes-SEM/Benchtop/NeoScope-Benchtop-SEM. Manufacturer web page; read 2026-12-12.
15. Thermo Fisher, Phenom XL G2 Desktop SEM datasheet DS0328-EN-01-2020, copy hosted by the University of Pittsburgh. https://www.engineering.pitt.edu/contentassets/e4b2102641eb4c8db68a391c0187771d/phenom-xl-g2---thermoscientific-specsheet16.pdf. Manufacturer datasheet (university-hosted copy); read 2026-12-12.
16. Thermo Fisher pages on the Phenom G6 line (ProX G6 = Pro G6 imaging plus integrated EDS; Pure G6 <15 nm, up to 175,000x). https://www.thermofisher.com/mx/es/home/electron-microscopy/products/desktop-scanning-electron-microscopes/phenom-pure-pro-prox/features.html and https://www.thermofisher.com/blog/materials/?p=12967. Manufacturer pages, search snippet only; read 2026-12-12.
17. Hitachi High-Tech America, TM4000 II and TM4000Plus II benchtop SEM page. https://hte.hitachi-hightech.com/benchtop-sem-tm4000. Manufacturer web page; read 2026-12-12.
18. DTU Nanolab LabAdviser, "SEM Tabletop 1" (Hitachi TM3030Plus): resolution "\~25 nm", "strongly dependent on the type of sample and the skills of the operator"; no tilt; suited to "structures in the micrometer range". https://labadviser.nanolab.dtu.dk/index.php/Specific_Process_Knowledge/Characterization/SEM_Tabletop_1. University facility page; read 2026-12-12.
19. King's College London, JEOL JCM-7000 NeoScope facility page (5, 10 or 15 kV; high or low vacuum; EDS). https://www.kcl.ac.uk/research/facilities/equipment/jeol-jcm-7000-neoscope-benchtop-scanning-electron-microscope. University facility page; read 2026-12-12.
20. Coxem, EM-30 series brochure with the EM-30N and EM-30AXN specification table and installation conditions (magnetic field less than 0.50 mG). https://jhtechnologies.com/wp-content/uploads/COXEM-EM-30_Series_brochure_LR.pdf. Manufacturer brochure (hosted by the US distributor); read 2026-12-12.
21. Coxem, EM-40 brochure (2024). https://www.jhtechnologies.com/wp-content/uploads/2025/05/EM40_2024-Brochure.pdf. Manufacturer brochure (hosted by the US distributor); read 2026-12-12.
22. JH Technologies (US Coxem distributor), Coxem EM-30 and EM-40 page (5 nm; 70 mm square by 45 mm high; "contact us" for pricing). https://www.jhtechnologies.com/coxem-tabletop-scanning-electron-microscopes/. Distributor web page; read 2026-12-12.
23. Renex (Polish distributor), SNE-4500M Plus page. https://xray.renex.pl/en/sem-systems/sne-4500m-plus/. Distributor web page; read 2026-12-12.
24. SEC, SNE-Alpha brochure ("brand-new for 2023"; pre-centered tungsten filament cartridge; 5 nm at 30 kV, SE; vacuum 90 s, vent 15 s; sample image "CNT / 150,000x / 30kV"). https://iesmat.com/wp-content/uploads/2024/07/SEC_SNE-ALPHA_Eng.pdf. Manufacturer brochure (hosted by a distributor); read 2026-12-12.
25. SciMed, SNE-Alpha integrated SEM-Raman page (SE 5 nm and BSE 10 nm at 30 kV). https://www.scimed.co.uk/products/sne-alpha-integrated-sem-raman-spectroscopy-system/. Distributor web page, search snippet only; read 2026-12-12.
26. SciMed (UK distributor), SNE-Alpha page. https://www.scimed.co.uk/product/sne-alpha-the-smart-tabletop-sem-by-sec/. Distributor web page; read 2026-12-12.
27. Hirox Europe, SH-5500P tabletop SEM page. https://hirox-europe.com/?p=533. Manufacturer web page; read 2026-12-12.
28. Delong America, LVEM 5 and LVEM 25E page ("about 20% of the cost of a base model HV-EM"; "Contact us for pricing"). https://delongamerica.com/index.php?Itemid=336. Maker's US web page; read 2026-12-12.
29. CIQTEK, SEM2100 compact tungsten SEM page (the SEM2000 address now shows the SEM2100; optional load lock and SDK). https://www.ciqtekglobal.com/tungsten-filament-scanning-electron-microscope-sem2000_p17.html. Manufacturer web page; read 2026-12-12.
30. Nanoscience Instruments (US Phenom distributor), Phenom desktop SEM page: PPI, the PyPhenom Python library ("hundreds of callable functions to control the electron beam, sample stage, EDS, and more"), connection from a Windows PC over the network, and Phenom Process Automation scripts. https://www.nanoscience.com/?p=38470. Distributor web page; read 2026-12-12.
31. Nanoscience Instruments blog, "Harnessing the Power of AI for Automated SEM Explorations", 2023-12-06: the MIT CRESt agent drives a Phenom Pharos through Python (PyPhenom); preprint DOI 10.26434/chemrxiv-2023-tnz1x-v4. https://www.nanoscience.com/blogs/harnessing-the-power-of-ai-for-automated-sem-explorations/. Distributor blog; read 2026-12-12.
32. MIT News, 2025-09-25, on CRESt and the Nature paper "A multimodal robotic platform for multi-element electrocatalyst discovery" ("characterization equipment including automated electron microscopy"). https://news.mit.edu/2025/ai-system-learns-many-types-scientific-information-and-runs-experiments-discovering-new-materials-0925. University news article; read 2026-12-12.
33. Nanoscience Instruments, Phenom desktop SEM pricing page ("Inquire for Pricing" for every model). https://www.nanoscience.com/phenom-desktop-sem-pricing/. Distributor web page; read 2026-12-12.
34. EMSBot, robot-assisted electron microscopy sample preparation for self-driving labs, Digital Discovery (2025), DOI 10.1039/D5DD00116A; snippet: "Benchtop scanning electron microscopes such as the PhenomXL and SNE-Alpha have broadened access ... within self-driving labs". https://doi.org/10.1039/D5DD00116A. Paper, search snippet only (publisher page blocked); read 2026-12-12.
35. Fashion Institute of Technology news, 2019-09-03: NSF award 1919563, $186,635 (the college's facility page ties a Phenom XL to this award: search snippet). https://news.fitnyc.edu/2019/09/03/fit-receives-186k-national-science-foundation-grant/. College news item (award total, not an invoice); read 2026-12-12.
36. Laramie County Community College, memo to the Board of Trustees for 2023-02-15: a Phenom ProX G6 with EDS, "anticipated cost for purchase and installation ... exceeds $60,000". https://www.lccc.wy.edu/Documents/About/Board/Agendas/2023/February_15/Memo%20to%20BOT%20-%20Modified%20Spending%20Authority%20Request_Electron%20Microscope.pdf. College board record (text extracted from the PDF); read 2026-12-12.
37. LabX listing by Thermo Fisher of a new Phenom Pure G7: "Please Inquire for Price" (listed 2022-03-25, updated 2026-10-20). https://www.labx.com/item/phenom-pure-g6-desktop-sem/14138477. Marketplace listing; read 2026-12-12 (by a helper agent).
38. Hitachi High-Tech America blog, "Introducing the TM4000PlusIII Tabletop Microscope", 2026-02-24 (recipes; students "writing Python programs to control the TM4000PlusIII"; high-current mode). https://hte.hitachi-hightech.com/blog/introducing-the-tm4000plusiii-tabletop-microscope. Manufacturer blog; read 2026-12-12.
39. Instrument.com.cn, Hitachi TM3030 reference price CNY 1.0 to 1.5 million. https://instrument.com.cn/show/C177669.html. Chinese instrument portal (indicative, undated); read 2026-12-12.
40. LabX, "Electron microscope price" guide (February 2022): new $70,000 to $1,000,000, used $2,500 to $550,000; used Hitachi TM1000 $22,000, JEOL JCM-5000 $11,800 to $27,000, Hitachi S-500 series $2,300 to $13,850, JEOL JSM-6300 $9,300 to $12,000, JEOL JSM-7700F (field emission) $23,500 to $50,000. https://www.labx.com/resources/electron-microscope-price/425. Marketplace price guide; read 2026-12-12.
41. eBay listings seen only as search snippets: a Hitachi TM-1000 at $9,999 in a dealer's storefront, and a JEOL JCM-5000 at US $18,004.92 on eBay.de (status unknown). Pages blocked: https://www.ebay.com/itm/156738948258, https://www.ebay.com/shop/electron-microscope-sem and https://www.ebay.de/itm/267494477907 (which page carried which price was not confirmed). Marketplace listings, search snippet only; read 2026-12-12 (by a helper agent).
42. JEOL press release (Japanese) on a news wire, 2019-03-11: JCM-7000 on sale from March 2019, body standard price from 6,500,000 yen, 400 units a year. https://newscast.jp/news/0391290. Manufacturer press release; read 2026-12-12.
43. University of Washington Student Technology Fee committee, proposal for a JEOL JCM-7000 (Biology): requested $107,747, funded $97,863 (configuration and year not stated). https://techfee.uw.edu/?p=3182. University funding record; read 2026-12-12.
44. McCrone, "NeoScope vs. full-sized SEM" (2016-01-11 webinar): a NeoScope with EDS "just under $120,000" turnkey; six filaments about $1,500. https://www.mccrone.com/neoscope-vs-full-sized-sem/. Dealer article; read 2026-12-12.
45. Unigreen Scheme, JEOL NeoScope JCM-5000 (2009) with Deben Coolstage, no PC or software, GBP 6,750 ex VAT. https://shop.unigreenscheme.co.uk/microscopy/scanning-electron-microscopes/jeol-neoscope-jcm-5000-sem-w-pc-and-accessories. University-surplus reseller listing; read 2026-12-12.
46. JH Technologies, Coxem NEXTSTEP trade-in program: EM-40 (BSE and SE detectors) list $84,996, up to $20,000 credit, $64,996 net; ends 2026-12-31. https://www.jhtechnologies.com/?p=15006. Distributor promotion; read 2026-12-12.
47. JH Technologies, EM-30N education package (SE detector only) at $49,995 (offer ended 2026-07-31). https://www.jhtechnologies.com/?p=14024. Distributor promotion; read 2026-12-12.
48. JH Technologies, EM-40 with EDS and EBSD, lightly used demo unit with new warranty: list $202,000, demo price $139,000 (2026-09-01 to 2026-12-31). https://www.jhtechnologies.com/?p=15230. Distributor promotion; read 2026-12-12.
49. JH Technologies, EM-40 tradeshow unit at $74,995, in stock (offer ended 2026-07-31). https://www.jhtechnologies.com/?p=12152. Distributor promotion; read 2026-12-12.
50. Instrument.com.cn, SEC SNE-4500M reference price CNY 0.5 to 1.0 million. https://instrument.com.cn/show/C192210.html. Chinese instrument portal (indicative, undated); read 2026-12-12.
51. DOTmed listing of a Delong LVEM5 sold as is for parts, without computer or software: $23,274 plus $969.99 shipping (listed 2026-06-10). https://www.dotmed.com/listing/electron-microscope/delong-instruments/lvem5/5330939. Marketplace listing, search snippet only (page blocked); read 2026-12-12.
52. R&D World, March 2026, "What half a million dollars gets you in electron microscopy" (from USAspending and procurement data): "Benchtop SEMs: $80K–$250K each". https://www.rdworldonline.com/what-half-a-million-dollars-gets-you-in-electron-microscopy/. Trade article, search snippet only (page blocked); read 2026-12-12.
53. JEOL USA FAQ: "FEG SEMs typically cost two to four times more than a conventional SEM". https://www.jeolusa.com/RESOURCES/Electron-Optics/FAQs. Manufacturer FAQ; read 2026-12-12.
54. Lab Manager, "Buying a pre-owned SEM": the gap between new and used prices "can approach 50 percent or more"; budget five years of maintenance. https://www.labmanager.com/buying-a-pre-owned-sem-19283. Trade magazine; read 2026-12-12.
55. Surya et al. (Maschmann group), in-situ forest growth in an FEI Quanta 600F environmental SEM (field emission): SEM "cannot reliably distinguish individual CNTs from small bundles". arXiv:2402.19336. https://arxiv.org/html/2402.19336v1. Preprint; read 2026-12-12 (by a helper agent).
56. S. R. Morco, B. D. Jensen, A. E. Bowden, "Curvature-induced defects on carbon-infiltrated carbon nanotube forests", RSC Adv. 12, 2115 (2022): "Images at various magnifications ranging from 80× to 25 000×"; "The samples were scored and snapped to examine the cross-sections of the CICNT forests under SEM"; forests 63 ± 14 µm and 389 ± 61 µm tall. DOI 10.1039/d1ra07243a; https://pmc.ncbi.nlm.nih.gov/articles/PMC8979125/. Paper (open access); read 2026-12-12.
57. L. C. Bowden, S. T. Sithole, A. E. Bowden, B. D. Jensen, B. K. Berges, "Carbon-Infiltrated Carbon Nanotube Topography Reduces the Growth of Staphylococcus aureus Biofilms", Nanomaterials 15, 510 (2025): "Scanning electron microscopy (SEM) images were taken on a ThermoScientific Verios G4 UC SEM"; 5 kV on a flat stub, and "at an 80° tilt with an accelerating voltage of 10 kV"; thanks the BYU Electron Microscopy facility. DOI 10.3390/nano15070510; https://www.mdpi.com/2079-4991/15/7/510. Paper (open access); read 2026-12-12.
58. Nanoscience Instruments, SEM image gallery: "Carbon Nanotube 'Forest'", "highly aligned carbon nanotubes acquired at 100,000x magnification using the SED" (image file named for the Phenom Pharos; kV not given). https://www.nanoscience.com/?p=49640. Distributor image gallery; read 2026-12-12.
59. K. Zhang et al., "AutoRASOR: Autonomous Rapid Scanning Electron Microscope Operator", arXiv:2609.22411 (2026-09-18): Hitachi SU7000 FE-SEM, Hitachi Python API, "The user first loads the samples". https://arxiv.org/html/2609.22411. Preprint; read 2026-12-12.
60. BYU capabilities page: Verios "sub-nanometer resolution from 1 to 30 keV" with ETD, BSE, EDS and EBSD detectors; Helios ion column images and mills to about 5 nm, used for 3D sectioning, EBSD and TEM sample preparation. https://cfsp.byu.edu/byucapabilities. University web page, search snippet only (page blocked); read 2026-12-12.
61. BYU Electron Microscopy Facility, training page: operators trained by facility staff; group training free for BYU students, faculty and staff; off-campus training at "7 hrs at the staff-assisted hourly rate"; STEM on the Verios and Helios. https://microscopy.byu.edu/training. Facility web page, search snippet only; read 2026-12-12.
62. Roberts, Carter, Jensen, Vanfleet, Davis, Front. Neurosci. (2026): SEM used to measure CNT diameters; thanks the BYU EM facility. DOI 10.3389/fnins.2026.1864874; https://www.frontiersin.org/journals/neuroscience/articles/10.3389/fnins.2026.1864874/full. Paper (open access); read 2026-12-12 (by a helper agent).
63. BYU Electron Microscopy Facility, Apreo page ("ThermoScientific Apreo C Low Vac system"; uncoated fruit fly imaged at 2 kV). https://microscopy.byu.edu/apreo-sem. Facility web page, search snippet only (page blocked); read 2026-12-12.
64. BYU Electron Microscopy Facility, instrument overview: Tecnai TF-20 TEM, Verios SEM, Helios NanoLab 600 DualBeam FIB-SEM, Apreo C SEM; samples up to 12 in. long "with no stage travel". https://microscopy.byu.edu/electron-microscope-overview. Facility web page, search snippet only (page blocked); read 2026-12-12.
65. BYU Electron Microscopy Facility mission statement and BYU faculty research resources (Eyring Science Center Annex; primary purpose is training BYU students, faculty and staff). https://microscopy.byu.edu/byu-electron-microscopy-lab-mission-statement and https://avp.byu.edu/Research/faculty-research-resources. Web pages, search snippets only; read 2026-12-12.
66. BYU Electron Microscopy Facility, services and rates page: operating cost about $300 per hour, subsidized by BYU; $30 per hour for users in the colleges of Computational, Mathematical and Physical Sciences, Engineering and Life Sciences; "General BYU" $80 (Verios, Apreo), $100 (Helios), $150 (TF-20); $300 "Staff Assisted" (probably off campus). https://microscopy.byu.edu/services. Facility web page; first seen as a search snippet, then read in full through the lab Pi by the lead run, which settled the column mapping (BYU table: subsidized colleges, regular and after hours, then the general BYU standard rate; off-campus table: standard rate plus $300 staff assisted); read 2026-12-12.
67. BYU Integrated Microfabrication Lab, equipment list (class 10 cleanroom; metrology lists ellipsometry, profilometry, reflectometry and "microscopic imaging", no SEM or FIB named). https://www.cleanroom.byu.edu/equipment_list. Lab web page, search snippet only (page timed out); read 2026-12-12.
68. BYU nano group (Davis, Vanfleet) resources page: user logs for wafers, thermal evaporator, CVD furnaces, ALD and AFM; no SEM listed. https://nano.byu.edu/resources. Group web page; read 2026-12-12 (by a helper agent).
69. B. Krasnow, "My Scanning Electron Microscope", Make: (2012): tungsten filaments; "2 electrostatic lenses" of copper pipe and Teflon; 10 kV; phosphor screen and photomultiplier; rotary plus diffusion pump (diffusion pump about $200) to "0.00076 torr"; a raster generator "made from 555 timer chips"; oscilloscope display; aim of a research-grade SEM "for under $2,000" against a "$75,000 entry-level commercial model". https://makezine.com/article/science/my-scanning-electron-microscope/. Builder's magazine article; read 2026-12-12.
70. Hackaday, 2014-09-03: Ben Krasnow's 1980s JEOL JSM-T200 (paid only the shipping), video signal captured on an oscilloscope. https://hackaday.com/2014/09/03/ben-krasnow-hacks-a-scanning-electron-microscope. Hackaday article; read 2026-12-12 (by a helper agent).
71. Nojeh lab (UBC), project page: "a few thousand dollars (not including the vacuum pump)"; design documents under a free UBC license for non-commercial use. https://nojeh.ece.ubc.ca/?p=1250. University lab page; read 2026-12-12.
72. Hackaday.io SEM builds: 206273 (budget under $5,000; still on the vacuum system; "My ambitious timeline was stupid"), 186063 (no beam as of 2022), 184197 (halted November 2022), 21831 (on hold since 2019), 18643 (salvaged ISI-100A; stalled 2017). https://hackaday.io/project/206273-diy-scanning-electron-microscope, https://hackaday.io/project/186063-my-little-scanning-electron-microscope, https://hackaday.io/project/184197-my-custom-scanning-electron-microscope, https://hackaday.io/project/21831-3d-printed-scanning-electron-microscope/, https://hackaday.io/project/18643-open-source-freakin-scanning-electron-microscope. Project logs; read 2026-12-12 (by a helper agent).
73. Open Beam Interface, an open-source scan generator and image capture for legacy SEMs: images up to 16,384 x 16,384 pixels, minimum dwell about 50 to 250 ns, set up and calibrated per microscope (news article, 2026-08); 14-bit converters and a CERN-OHL-W license (project docs, search snippet). https://www.opensourceforu.com/2026/08/open-source-interface-digitises-legacy-electron-microscopes/ and https://nanographs.github.io/Open-Beam-Interface/. News article and project docs; read 2026-12-12 (by a helper agent).
74. Nanoscience Instruments blog, "Which Electron Source is Best?", 2023-03-28: emitting diameter 100 µm, 25 µm and 100 nm; resolution at 30 kV 4, 3 and 1 nm; at 1 kV 50, 25 and 5 nm; lifetime 100 h, 3,000 h and >10,000 h; vacuum 10⁻¹ to 10⁻⁵ mbar, 10⁻⁷ mbar and 10⁻⁹ mbar (superscripts restored) (tungsten, CeB6, Schottky). https://www.nanoscience.com/community/blog/which-electron-source-is-best/. Distributor blog; read 2026-12-12.
75. JEOL USA, "Choose the right SEM": brightness 10⁵ (tungsten) versus 10⁷ to 10⁸ A cm⁻² sr⁻¹ (Schottky); energy spread 1 to 3 versus 0.5 to 0.6 eV; tungsten SEMs suit structures of "hundreds of nm". https://www.jeolusa.com/RESOURCES/Electron-Optics/Documents-Downloads/choose-the-right-sem-analysis-edition. Manufacturer web page; read 2026-12-12 (by a helper agent).
76. Wikipedia, "Everhart-Thornley detector" (scintillator biased to about +10 kV, light pipe to a photomultiplier). https://en.wikipedia.org/wiki/Everhart%E2%80%93Thornley_detector. Encyclopedia; read 2026-12-12 (by a helper agent).
77. Hackaday, 2023-04-14, "Building an electron microscope for research": an open-hardware photodiode backscatter detector published in HardwareX (2023) with a BOM and build instructions. https://hackaday.com/2023/04/14/building-an-electron-microscope-for-research. Hackaday article (the HardwareX page was blocked); read 2026-12-12 (by a helper agent).

## 7. Gaps and what to check next

- **Prices:** no public price for any Phenom model, new or used, and no lead time from any maker. A quote request
  for a Phenom XL G3 and a Pharos G2 (drafted for Sterling to send) would settle both.
- **Hitachi TM resolution:** Hitachi publishes none for the TM4000 series.
- **Published forests on benchtop SEMs:** none found; searches on Coxem, SEC and Google Scholar full text
  (for example "Phenom ProX" "carbon nanotube forest", "TM3000" "vertically aligned") were not run.
- **Robot loading:** no maker drawings of the Phenom holder and loading door were checked against the Hand-E.
- **Stability and site numbers:** only Coxem's 0.50 mG was found; no ppm figures for supplies and no floor
  vibration limits. Emitter and detector part prices were not found.
- **Other makers and BYU departments:** Tescan, Zeiss, Emcrafts and Seron, and SEMs in BYU Chemistry, Geological
  Sciences and other departments, were not checked.

### To check through the lab Pi

- blocked: needs the lab Pi. https://microscopy.byu.edu/electron-microscope-overview (instrument list, sample size)
- blocked: needs the lab Pi. https://microscopy.byu.edu/apreo-sem
- blocked: needs the lab Pi. https://cfsp.byu.edu/byucapabilities
- blocked: needs the lab Pi. https://avp.byu.edu/Research/faculty-research-resources
- blocked: needs the lab Pi. https://www.cleanroom.byu.edu/equipment_list (timed out, twice)
- blocked: needs the lab Pi. https://pubs.rsc.org/en/content/articlehtml/2025/dd/d5dd00116a (EMSBot full text)
- blocked: needs the lab Pi. https://hemi.jhu.edu/caimee/center-facilities/aimd-l/sample-handling/ (UR10e arms moving samples between stations in an autonomous lab; may include SEM loading)
- blocked: needs the lab Pi. https://www.rdworldonline.com/what-half-a-million-dollars-gets-you-in-electron-microscopy/ (benchtop price band)
- blocked: needs the lab Pi. https://www.hitachi-hightech.com/global/tm/products/tm4000/ and https://www.hitachi-hightech.com/ca/en/products/microscopes/sem-tem-stem/tabletop-microscopes/tm4000iii.html (Hitachi specification tables)
- blocked: needs the lab Pi. https://abachy.com/products/sne-4500m-plus-highest-end-tabletop-sem
- blocked: needs the lab Pi. https://www.dotmed.com/listing/electron-microscope/delong-instruments/lvem5/5330939
- blocked: needs the lab Pi. https://www.ebay.com/itm/156738948258, https://www.ebay.de/itm/267494477907 and https://www.ebay.com/shop/electron-microscope-sem (used benchtop listings)
- blocked: needs the lab Pi. https://www.wotol.com/product/hitachi-tm3030/2800202
- blocked: needs the lab Pi. https://www.nature.com/articles/s41467-025-63413-2 (UBC microscope, published version)
- blocked: needs the lab Pi. https://www.sciencedirect.com/science/article/pii/S2468067223000202 (open-hardware backscatter detector, HardwareX)
- blocked: needs the lab Pi. https://www.hackster.io/news/the-open-beam-interface-offers-digital-image-capture-from-almost-any-scanning-electron-microscope-17bb72c5d250
- blocked: needs the lab Pi. https://open.library.ubc.ca/collections/24/items/1.0389804 (first author's 2020 thesis)
- blocked: needs the lab Pi. https://pdxscholar.library.pdx.edu/open_access_etds/6885 (a low-vacuum teaching SEM)
