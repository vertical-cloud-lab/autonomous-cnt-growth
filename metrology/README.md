# Catalyst layer thickness: what to measure it with

> **Changed 2026-12-31 (DEC-210, DEC-211; issue 119).** The catalyst is now sputtered Fe on Al2O3 made in BYU's
> cleanroom ([`design/substrate/sputter-module/`](../design/substrate/sputter-module/README.md)). The one FS-8 head
> (MTR1) moves into the sputter chamber at 70 degrees and reads each coupon's Al2O3 and then its Fe as metal before
> air (REQ-205), which removes the oxide bias described below. Each wafer lot's Al2O3 is mapped on the cleanroom's
> own ellipsometer before dicing (REQ-251). The at-line station (MTR2 to MTR13: stage, nest, cover, camera) becomes an
> option at qty 0: what is lost is maps of finished coupons and of thickness wedges (REQ-202). The rest of this page
> is the 2026-12-12 survey, kept as it was.

**Status:** agent-proposed (ping F-metrology on PR 70, 2026-12-12). Nothing here is decided. The choice is
logged as DEC-251 and DEC-252 for Rob and Sterling to accept or change.

**The question.** The instrument deposits its own catalyst: Al2O3, then Fe, a few nanometers each, and on
purpose as thickness wedges across a coupon (the substrate run's evaporator, `design/substrate/`). Growth
depends steeply on the Fe thickness: Noda et al. saw different forests from 0.45, 0.50 and 0.55 nm of Fe
(JJAP 46, L399, 2007, doi:10.1143/JJAP.46.L399). So each coupon needs its Fe and Al2O3 thicknesses measured
where it grew, to about 0.05 nm for Fe. Which method can do that, on a robot's schedule, for what price?

## Short answer

- **Both in situ and at-line, plus an offline reference.**
  1. **In situ:** the evaporator's quartz crystal microbalance (QCM) sets the rate and the dose. It is already
     in the substrate run's design. It reads to 0.005 Å of Fe, but its accuracy depends on calibration (density,
     Z-ratio, tooling factor), and it measures beside the coupon, not on it.
  2. **At-line:** a robot-loaded spectroscopic ellipsometer measures every coupon after deposition. That means
     a Film Sense FS-8 with its 0.25 x 0.55 mm focused beam, on a small custom station: a Zaber stage scans the
     coupon under the spot and a vertical stage sets its height. It maps the bare border, an Al2O3-only strip and
     13 points along the Fe wedge in about 25 s of measuring, about 65 s per coupon with the robot's place and
     pick. That is precise to about 0.01 nm (our model).
  3. **Reference, a few times a year:** RBS (send-out) and AFM steps on calibration coupons fix the accuracy of
     both. Ellipsometry on oxidized nanometer Fe is precise but can be biased by tenths of a nanometer by the
     oxide's optical constants.
- **"Custom system": a custom station around a commercial head, not a custom instrument.** Building our own
  ellipsometer would cost a student year to calibrate and still give us the same physics. The custom parts are
  the ones no vendor sells: robot loading, a nest for the instrument's carrier, a scan along the wedge, and an
  open API into the run record.
- **Not recommended for the Fe layer:**
  - Stylus profilers: floor of about 5 nm.
  - White-light and laser interferometry and optical profilers: the phase change on reflection makes a 1 nm Fe
    step read 27 % wrong.
  - Reflectometers: floor of 3 to 20 nm.
  - X-ray reflectivity at-line: 15 to 30 minutes a point, $180k or more.
  - Imaging ellipsometry: micrometer maps of a millimeter wedge, slow.
  - XRF is the one non-optical method worth a later look (below).

Supporting work in this folder:

| File | What it is |
|---|---|
| [`analysis/thin_film_optics.py`](analysis/thin_film_optics.py) and [`analysis/out/thin_film_optics.md`](analysis/out/thin_film_optics.md) | SIMULATED: thin-film model (Airy recursion, tabulated n and k) for ellipsometry sensitivity and bias, the interferometer phase error, the optical monitor, QCM, XRR fringes and the wedge |
| [`research/optical.md`](research/optical.md) | Ellipsometers (benchtop, mapping, imaging, in situ), reflectometers, white-light interferometers and profilers, laser monitors: 74 sources |
| [`research/nonoptical.md`](research/nonoptical.md) | Stylus, XRR, XRF, QCM and reference methods (RBS, AFM, XPS): 79 sources |
| [`research/byu-facilities.md`](research/byu-facilities.md) | What BYU already has, and how Rob's group measures its catalyst today |
| [`used-market.csv`](used-market.csv) | 31 used listings read through the lab Pi (eBay via PicClick, LabX), 2026-12-12 |
| [`bom.csv`](bom.csv) | The at-line station and the reference work (MTR lines), rolled into [`../bom/bom.csv`](../bom/bom.csv) |
| [`cad/`](cad/) and [`figures/`](figures/) | CadQuery sketch of the station with its checks, its render, and the precision-against-price figure |
| [`cell-layout-notes.md`](cell-layout-notes.md) | Where the station goes in the cell, and what it needs |
| [`worklog.md`](worklog.md) | What this run did, found and left open |
| [`sem-survey.md`](sem-survey.md) | Side note: benchtop SEMs for imaging forests, and whether to build one (don't). Not in the BOM |

## 1. What has to be measured

- **The stack.** Fe 0.5 to 3 nm (Rob's group uses 2 to 7 nm, usually 4 nm) on Al2O3 about 10 nm (the group uses
  20 to 70 nm) on Si with its native oxide ([`research/byu-facilities.md`](research/byu-facilities.md)).
- **Air oxidizes the Fe.** Any measurement after the coupon leaves vacuum sees iron oxide: 1 nm of Fe becomes
  about 2.1 nm of Fe2O3 or Fe3O4 (density ratio). The meaningful number is the Fe areal density, so report
  "Fe-equivalent nm" (nm of bulk Fe at 7.874 g/cm3) and keep the measured oxide thickness beside it.
- **The coupon (substrate run, commit 027edb5).**
  - 15 x 15 x 0.5 mm Si, face down in a 44 x 32 mm deposition carrier.
  - The catalyst covers a 13.0 mm window. A 1.0 mm uncoated ledge border around it is the shadow mask, so
    every coupon carries its own bare-Si reference.
  - Wedges run along the carrier's 44 mm axis: the evaporator moves the carrier across the aperture edge.
    The coupon is then flipped face up onto the growth carrier.
- **Target.** Fe to ±0.05 nm (1σ) or ±10 %, whichever is larger; Al2O3 to ±0.5 nm. At least 5 points along a
  wedge. At most 3 minutes per coupon. Robot-loaded, data into the run record. Proposed as REQ-251 (see
  [`../requirements/requirements.yaml`](../requirements/requirements.yaml)).
- **Why per coupon.** SQ-08 asks how catalyst film variation changes growth. SQ-01, SQ-02 and SQ-04 use the
  Fe thickness as a growth input. A wedge only helps if its thickness profile is measured, not assumed.

## 2. Comparison

All numbers carry a source in the research notes. "Our model" means
[`analysis/out/thin_film_optics.md`](analysis/out/thin_film_optics.md) (SIMULATED, bulk optical constants,
assumed noise of 0.02° in Δ and 0.01° in Ψ). Used prices are asking prices read through the lab Pi on
2026-12-12 ([`used-market.csv`](used-market.csv)). Speed is for one coupon at 9 points. Robot loading is
our reading for the UR12e with Hand-E fingers on the MiR250.

![Ellipsometry reads 1 nm of Fe well inside the 0.05 nm target; profilers and XRR miss it](figures/precision_vs_price.png)

The figure ([`figures/precision_vs_price.py`](figures/precision_vs_price.py)) leaves out XRF, whose precision
figures and prices come from different instruments.

| Method (models) | Fe 0.5 to 3 nm | Al2O3 about 10 nm | Step or mask edge? | Gradients and maps | Time per coupon | Robot-loadable? | Price new | Used (asking) | Lead time | At BYU |
|---|---|---|---|---|---|---|---|---|---|---|
| **Spectroscopic ellipsometer on a stage** (Film Sense FS-8; Woollam alpha 2.0, M-2000, theta-SE; HORIBA Auto SE) | Precision 0.00026 nm (FS-8) and 0.002 nm (M-2000) on 2 nm oxide on Si. Our model: σ 0.001 to 0.004 nm (Fe alone), 0.003 to 0.011 nm with Al2O3 fitted too. Accuracy limited by oxide n,k: wrong oxide gives −0.14 to −0.85 nm bias at 0.5 to 2 nm | ±0.02 nm (HORIBA, NIST 15 nm); our model σ 0.001 to 0.005 nm | No; the bare border is a free reference | Point by point. 0.25 x 0.55 mm focused spot spans 0.03 nm of the substrate run's wedge | About 1 s a point; 30 to 45 s for 9 points with moves | Yes. Open top stage; Film Sense FS-API over TCP/IP; Woollam API protocol not public | No public price. Film Sense: "price point of single wavelength ellipsometer and spectroscopic reflectometer systems" (snippet) | No FS, alpha or M-2000 listed. Woollam VUV-VASE $20,000 and $45,000; Sopra GES-5 GBP 5,500 | Film Sense: "All Instruments In Stock"; others not published | Woollam M-2000 in Physics (Allred group; 2018 theses, status to confirm) |
| **Laser ellipsometer** (Gaertner LSE, Waferskan; Rudolph AutoEL) | One Ψ, Δ pair: one unknown. Can't separate Fe from Al2O3 at one point | Its design case (a dielectric on Si); sub-Å precision | No | Waferskan maps (150 mm + rotary), 1 s a point | Under 1 min | Open table; USB program, no API | "Contact for pricing" | Gaertner $3,250 to $4,301; Rudolph $750 and $2,100 | Not published | Gaertner 1169-AK (1988, manual null, 70°) in the IML cleanroom |
| **Imaging ellipsometer** (Park/Accurion nanofilm_ep4) | "Thickness differences of only 0.2 nm ... can easily be detected" | Yes | No | 1 to 10 µm pixels; field 2 x 2 mm at 2x, so a 13 mm window is 40 or more fields | 10 min or more (estimate) | Possible, slow | No public price | None found | Not published | None found |
| **Spectroscopic reflectometer** (Filmetrics F20, F20-UV, F54) | No. Floor 3 nm (F20-UV), 15 nm (F20), 20 nm (F54) | Marginal at 10 nm; fine at the group's 20 to 70 nm | No | F54 maps 56 points in 29 s | Seconds | Open stage, no API found | F20 "less than $12,000" (1998) | F20-XT $7,000 and $20,000; F20-UV $19,750; F40 $9,500 | Not published | F20 (150 Å floor) and Nanospec AFT 210 in the IML |
| **White-light interferometry, optical profilers** (Zygo NewView 9000, Nexview; Bruker ContourX; KLA Profilm3D; Zeta-20) | No. Topography repeats to 0.08 nm, but the phase change on reflection differs across the edge. Our model: a 1 nm Fe step (2.14 nm of oxide) is off by 0.58 nm, 2 nm by 1.0 nm | No. Same error for a transparent film; 10 nm reads 1.25 nm (helper calculation) | Yes | Area maps of topography, not of thickness | Under 1 min | Yes (motorized stages) | Profilm3D from $25,000 (2016); others not published | Profilm3D-200 (2024) $59,000 | Not published | Zeta-20 optical profiler in the IML |
| **Laser interferometry** (phase-shifting, single wavelength; laser confocal Keyence VK-X1100) | No. Phase-shifting has the WLI phase error; confocal height σ 12 nm at 50x | No | Yes | Area maps | Under 1 min | Yes | VK-X discontinued; no public price | Not checked | Not published | None found |
| **Stylus profiler** (Bruker DektakXT, Dektak Pro; KLA P-7, P-17, Alpha-Step D-600) | No. 0.4 to 0.5 nm 1σ on 0.1 to 1 µm steps; reliable floor about 5 nm | Yes at 20 to 70 nm, ±0.5 to 1 nm; 10 nm is near the floor | Yes. The 1 mm ledge gives one; the tip touches the film | Line scans across the edge; no wedge map | About 5 min (3 to 5 scans) | Partly: hood enclosure, motorized XY on top models | DektakXT-A $75,350 (distributor) | Dektak IIA $12,500 and $15,500; Dektak II/3 $17,500; Alpha-Step 250 $2,700 | DektakXT-A "in stock" (snippet) | Alpha-Step 200 in the IML |
| **X-ray reflectivity** (Rigaku SmartLab; Bruker D8; Panalytical X'Pert3 MRD, Aeris) | About 0.2 nm accuracy, 1 to 200 nm range. Fringe period 8.8° 2θ at 1 nm, so few fringes | Yes; 0.88° fringes at 10 nm | No | Beam footprint along the beam 14 mm at 0.2°: blind to a gradient along the beam | 15 min a scan plus 10 to 15 min alignment; hours for 9 points | Interlocked enclosure; changers exist | $180k to $350k academic (Rigaku guidance) | Not checked | Not published | Not verified (Physics or Chemistry X-ray; open) |
| **X-ray fluorescence** (Fischerscope XDV-SDD; Rigaku ONYX; Thermo ARL QUANT'X; Bruker M4 Tornado) | Counts Fe atoms, whatever the oxide. 0.04 nm Fe-equivalent (QUANT'X coating test, 60 s); 0.005 nm on 1 nm Ru (ONYX, 60 s) | Poor: soft Al Kα, on a Si substrate | No | Spots 10 µm to 3 mm, programmable XY | 1 to 2 min a point; 10 to 20 min for 9 | Hooded; some stages open automatically | M4 Tornado Plus about $0.53M (2021 award); handheld $14k to $40k (no nm data) | Handhelds $14,997 and $19,999; CMI900 $6,000 (not shown on nm films) | Not published | Not verified |
| **QCM, in situ** (Inficon SQM-160, SQC-310C, STM-2) | Reads 0.005 Å of Fe (high-res SQM-160). Accuracy set by density, Z-ratio and tooling factor | Yes, same caveats | No | One crystal beside the tray; the wedge is inferred from the motion | None extra (during deposition) | In the chamber | STM-2 $1,685; SQM-160 $4,295; SQC-310C $7,987; crystals $79 per 10 | SQM-160 $975 to $2,408; high-res $3,755 | Not published | In the group's thermal evaporator and the IML e-beams |
| **Optical monitor, in situ** (laser and photodiode on a glass witness; Intellemetrics IL570) | Our model at 633 nm: metallic Fe cuts transmission 6.8 % (0.5 nm), 12.9 % (1 nm), 23.5 % (2 nm). About 0.01 nm at 0.1 % stability. After oxidation, only about 1.2 %, so read it before venting | Weak (transparent) | No (reads before and after) | One spot on a witness, not the coupon | Continuous | In the chamber | Home-built about $1,000 to $2,000 (estimate); IL570 not published | Not checked | n/a | None |
| **Ellipsometer, in situ** (Film Sense in-situ heads; Woollam iSE) | Metallic Fe before air: our model dΔ/dFe 0.7 to 2°/nm, σ 0.001 to 0.005 nm; resolves sub-monolayer ALD cycles | Yes | No | One spot | Continuous | On 2.75 in. CF ports 60 to 75° from normal; windows sit in the vapor plume | No public price | Not checked | Film Sense in stock | None |
| **References** (RBS service; AFM step; XPS; TEM section) | RBS about 1 % (k = 1), 2 mm spot; AFM on a 1 nm NIST step ±0.015 nm | RBS, XPS (about 1 % on 1.5 to 8 nm oxides), AFM step | AFM needs a step | No | Weeks (send-out) | No | RBS $275 + $125 each extra (Albany); EUR 499 to 569 a sample (Measurlabs) | n/a | 2 to 4 weeks | AFM (Dimension 3100; status to confirm); TEM at the EMF |
| **Custom build** (a home-made ellipsometer from LEDs, polarizers and a rotating compensator; a home-made step interferometer) | Same physics as the commercial heads; precision possible, calibration is the work | Same | As the method | As the method | As the method | Ours by design | Parts about $5,000 to $15,000 (estimate) plus a student year | n/a | Months | n/a |

## 3. Recommendation and reasoning

**In situ: the evaporator's QCM, calibrated (child 4's).** It is the only method that measures during
deposition, it costs little, and the substrate run already puts one beside the tray. Two cautions from the
group's own records: a 2022 procedure used density 7.200 and Z-ratio 0.305 (chromium's) for Fe. The right
numbers are 7.874 and 0.349, so a "4 nm" reading was about 3.7 nm unless the tooling factor was calibrated on
Fe ([`research/byu-facilities.md`](research/byu-facilities.md)). And the QCM sits beside the coupon, so the
wedge's profile comes from the tray motion and a geometry model, not from a measurement.

**At-line: a robot-loaded spectroscopic ellipsometer station (Film Sense FS-8 with the focusing option).** Why
an ellipsometer:

1. It is the one at-line method with enough precision on 0.5 to 3 nm films. Our model gives σ 0.001 to 0.011 nm
   against a 0.05 nm target. It needs no step and no contact. It measures both layers, and it maps a wedge with a
   sub-millimeter spot.
2. Stylus and interferometric methods need a step and miss the target by 10 to 100 times. XRR and XRF are too
   slow for every coupon and cost several times more.

Why the FS-8 over the Woollam heads:

1. **Open API.** It has a documented TCP/IP socket API (FS-API), and Woollam's API protocol is not public.
2. **Small and in stock.** The ex-situ base is 180 x 400 mm and 5 kg, and the maker says every instrument is in
   stock.
3. **Precision.** Its stated precision on 2 nm native oxide is 0.00026 nm, and its eight LED wavelengths (370 to
   950 nm) are enough for a two-layer model.
4. **Path to in situ.** The same head family mounts in situ on 2.75 in. CF ports, so an in-situ upgrade keeps
   one software stack.

If its focused option or price disappoints, the Woollam alpha 2.0 (automated alignment, a spot under 1 mm) is
the spectroscopic fallback, and a used Gaertner laser ellipsometer ($3,250 to $4,301) is a cheap Al2O3-only
check.

**The accuracy problem, and the reference.** Our model's worst finding is bias, not noise. Fitting oxidized Fe
with Fe3O4 constants when the film is Fe2O3 shifts the answer by −0.14 to −0.42 nm at 0.5 to 1 nm, −0.54 to
−0.85 nm at 2 nm, and +4.5 to +5 nm for 4 nm of Fe on 50 nm of Al2O3. Fejes et al. (Appl. Phys. A 118, 855,
2015, doi:10.1007/s00339-014-8965-3) used spectroscopic ellipsometry to control pulsed-laser-deposited Al2O3
and Fe-Co catalyst layers (read as an abstract snippet only). Rob's group showed ellipsometry of 2 to 6 nm Fe at AVS in 2019, and of fully oxidized 2 to 10 nm Fe
at APS in 2025 (ask Rob for these; they may be unpublished). So the chain is:

1. Grow calibration coupons with steps and full-coverage areas at 0.5, 1, 2 and 4 nm.
2. Measure them by RBS (Fe areal density, independent of oxide and optics) and by AFM steps. BYU has the AFM;
   RBS is a send-out.
3. Fit the oxide's effective optical constants to those coupons once, then hold them fixed.
4. Use the at-line ellipsometer to calibrate the QCM's tooling factor for each source pocket.
5. Re-check by RBS each quarter or after any source change. XRF is the later upgrade if a fast,
   oxide-independent Fe count is needed on every coupon.

**Not now: in-situ optics.** An in-situ ellipsometer or a witness transmission monitor reads metallic Fe before
air touches it. That is cleaner physics (the metal's constants are known, there is no oxide bias), and a witness
monitor costs about $1,000 to $2,000. But the coupon faces down over an e-beam source, so any window in view of
the coupon also sits in the vapor plume. Add one only if the at-line SE and the calibrated QCM disagree by more
than the target across runs. It is listed for child 4 below.

## 4. The station (custom part)

The robot places the coupon's carrier in a nest on a linear stage. The stage carries it under a fixed FS-8 at
65°, with the plane of incidence across the wedge (along the carrier's 32 mm axis). It then scans the 13 mm
window along the 44 mm axis, so each elongated spot lies along a line of constant thickness. The measurement
order:

1. The bare ledge: the Si and native-oxide reference for this coupon.
2. The Al2O3-only strip, if the evaporator leaves one (see the note for child 4).
3. 13 points along the wedge, 1 mm apart.
4. The bare ledge again.

A vertical stage sets the height once per carrier from the FS-8's own alignment signal. The fixed head and the
moving sample keep the optics untouched by the robot. The station sits under a light-tight cover with an opening for the robot's hand, a
station camera like the cell's others, Ethernet to the control PC and 24 V for the stages.

![The robot sets each coupon down in the open; the stage scans its wedge under the 65 degree beams](figures/station.png)

The sketch is [`cad/station.py`](cad/station.py) (CadQuery). It is drawn from envelopes: the Zaber bodies and the
Film Sense arms are sized from the makers' specification pages and estimates, not their CAD. It exports
[`cad/out/station_revA.step.gz`](cad/out/station_revA.step.gz) and checks itself on every run
([`cad/out/report.md`](cad/out/report.md)); all ten checks pass:

| Check | Result |
|---|---|
| Interference, every pair, at load and scan ends, Z low and high | none |
| Moving stack against fixed parts over the full travel | 13.5 mm closest (limit 5 mm) |
| Both beams at all 15 measurement points | clear (2 mm radius) |
| Robot corridor above the load end (100 x 150 x 250 mm, estimate) | clear, 5.8 mm to the cover |
| Stage travel | 8.8 mm to spare |
| Height spread of the carrier stack (+/-0.15 mm) | inside the 20 mm Z travel |
| Thickness change inside the spot (0.115 nm/mm x 0.25 mm) | 0.029 nm, against 0.05 nm |
| Points along the wedge | 13, against 5 |
| Time per coupon, robot place and pick included | 65 s, against 180 s |
| On its breadboard | yes, 300 x 600 mm |

The first pass failed two of these: the arms went through their posts and the cover, and the arms (about
400 mm across, as the FS-8's 180 x 400 mm base suggests) did not fit across the board. The board now turns its
600 mm side along the arms, and the posts stop under the arms' sloped undersides.

Parts and costs are in [`bom.csv`](bom.csv): the station is MTR1 to MTR13, the reference work MTR14 and MTR15,
and the options MTR16 to MTR18; MTR19 lists the carrier and coupon, drawn for fit and counted elsewhere. The placement is in [`cell-layout-notes.md`](cell-layout-notes.md). The carrier format is still open (IF-01: the
growth model's 44 x 32 mm quartz plate, the cell's 60 x 30 mm one), so the nest is parametric.

## 5. Note for child 4 (substrate supply and the autonomous evaporator)

- **Iron is banned in the IML cleanroom's Denton and TEMlab e-beam evaporators.** The group deposits Fe in its
  own thermal evaporator ([`research/byu-facilities.md`](research/byu-facilities.md)). The instrument's own
  evaporator avoids that rule. Check whether Al2O3 is on the IML's allowed list before anyone plans to make
  coupons there.
- **QCM settings.** Fe: density 7.874 g/cm3, Z-ratio 0.349. Al2O3: density about 3.95 g/cm3 (bulk; e-beam films
  are less dense), Z-ratio 0.336. Sauerbrey at 6 MHz: 1 nm of Fe is 64.2 Hz, 1 nm of Al2O3 is 24.5 to 32.2 Hz.
  So 0.05 nm of Fe is 3.2 Hz, well inside any controller's resolution. Keep the tooling factor per pocket in
  the run record, as the at-line station calibrates it.
- **Leave references on every coupon.** Keep the 1 mm bare ledge (it is the ellipsometer's substrate reference
  and the AFM's step). If the tray motion allows, leave a 1 to 2 mm Al2O3-only strip at one end of the window
  before the Fe wedge starts. Measuring Al2O3 alone breaks the −0.94 to −0.98 correlation between the two
  layers in a joint fit.
- **Wedge direction.** The at-line station assumes the wedge runs along the carrier's 44 mm axis, as in your
  model. Keep it that way, or tell this folder.
- **Optional in-situ monitor.** A 633 nm laser diode and photodiode reading through a glass witness in a spare
  tray pocket reads metallic Fe to about 0.01 nm (our model). Shutter the windows between runs.
- **Coupon size.** Ellipsometry needs nothing larger than 15 mm. The focused spot plus the 1 mm border leaves
  13 mm for the wedge, so the coupon-size trade can ignore metrology.

## 6. Open questions

1. Rob: is a 0.05 nm (1σ) Fe target right? Noda's 0.05 nm steps suggest yes. What did the 2019 and 2025
   ellipsometry work find on oxide constants, and can its model be reused?
2. Rob and Brian: is RBS at a send-out lab acceptable as the accuracy reference, or is there a BYU or Utah
   source? (The research did not verify XRR, XRF or XPS at BYU.)
3. Sterling: send the Film Sense quote request. Since DEC-211 that is the in-situ one,
   [`../outreach/vendors/film-sense-insitu-2026-12-30.md`](../outreach/vendors/film-sense-insitu-2026-12-30.md) (a draft);
   the earlier at-line request ([`film-sense-2026-12-12.md`](../outreach/vendors/film-sense-2026-12-12.md)) is superseded.
4. Layout run: where the station sits (see [`cell-layout-notes.md`](cell-layout-notes.md)).
5. Edison: the literature query (`literature/edison/`) was not run, because the API key returned 403 at about
   21:00 UTC on 2026-12-12, as on 2026-12-09. The key needs to be regenerated.
