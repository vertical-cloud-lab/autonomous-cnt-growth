# In-situ characterization for CNT forest growth: options, ranking and the top option (2026-12-09)

**Status (2026-12-09, round 1).** First survey for task 4 of the issue 9 kickoff (issue 20). Nothing
is bought, nothing is drawn into a reactor design that another task has chosen, and nothing here has
been reviewed by Rob, Sterling or BYU EHS. Every score, requirement number and candidate science
question is agent-proposed for Rob and Sterling to set. Rounds are logged in [`worklog.md`](worklog.md).

| File | What |
|---|---|
| this file | the survey, ranking, top option, POC plans, design-for-X review, cost, open questions |
| [`analysis/options.csv`](analysis/options.csv), [`analysis/rank.py`](analysis/rank.py), [`analysis/out/ranking.md`](analysis/out/ranking.md) | scores with their sources; the weighted ranking and how robust it is to the weights |
| [`analysis/insitu_numbers.py`](analysis/insitu_numbers.py), [`analysis/out/numbers.md`](analysis/out/numbers.md) | hand estimates: optics, thermal glow, mass resolution, fringe spacing, Raman depth, window heating |
| [`cad/model.py`](cad/model.py), [`cad/out/`](cad/out/) | CadQuery model of the top option on a generic cold-wall chamber and a slotted tube furnace, its checks, STEP/STL, renders |
| [`poc/`](poc/) | proof-of-concept plans: POC-IS-01 (top option) and POC-IS-02 (in-situ mass) |
| [`bom.csv`](bom.csv) | BOM rows in this repo's DAL-LPBF format (checked with `bom_check.py`) |
| [`literature/`](literature/) | queries, engines and dates; `references.bib`; the Edison attempt |
| [`decisions.csv`](decisions.csv), [`worklog.md`](worklog.md) | provenance for this task (kept here so the parallel branches merge cleanly) |

## 0. Short answer

1. **Build first: side-view telecentric shadow imaging (OPT-1).** A monochrome camera behind a
   0.5X telecentric lens looks across the substrate stage through one window, against a 470 nm
   collimated backlight through the opposite window. It gives the height of every forest in a
   14 x 11 mm field (several substrates per run) at up to 53 frames per second, the onset time,
   growth rate and lifetime, and the morphology (tilt, top crust, lift-off) that a single-point sensor
   misses. It also watches an indenter or probe meet the forest, which the mechanical-testing task
   needs. It has more precedent than any option but one (Hart 2007, Puretzky 2008, Abdulhafez and
   Bedewy 2020, Dee 2018), its BOM lines total $4,350 to $5,265 (list prices plus estimates, three
   viewports included; [bom_summary.md](bom_summary.md)), and it ranks first under 79 % of random weightings of the criteria
   ([ranking](analysis/out/ranking.md)).
2. **What makes the instrument distinctive: in-situ mass (OPT-2), read together with OPT-1.** Mass gain
   divided by height gain is the density of each layer as it grows, which is Rob's porosity question
   (debrief, 03:33) answered during the run instead of after it. Nobody appears to have done this on
   forests: Dee et al. (2018) wrote that their forests "were too small for the mass to be obtained
   with a microbalance", and Futaba's group showed this autumn that growth curves predict height,
   lifetime and yield but not density or G/D, "which forest height does not record" (Muroga et al.
   2026). Microbalances do follow CNT growth below 1 µg on powders and on Si (TEOM; Švrček et al.
   2006). It is the riskiest option (hanging the substrate from a balance in hot flowing gas conflicts
   with a fixed heated stage, robot loading and in-situ indentation), so **POC-IS-02 decides it**
   before any reactor layout is frozen.
3. **Cheap additions that share the windows:** time-resolved reflectivity from above (OPT-4, about
   0.24 µm per fringe at 470 nm over the first few micrometers, 3 to 8 µm in Geohegan et al. 2003,
   where the camera's 7 µm pixels cannot see) and, as a support channel, a humidity (dew point) sensor in the feed: water and H2 were the
   most informative gas variables for growth curves (Muroga 2026), and moisture transients drive
   run-to-run scatter (Li et al. 2016).
4. **Raman (OPT-5) is worth a port but not first money.** From above it sees only the top 1 to 2 µm
   (analysis section 5), which in a base-grown forest is the oldest material. A side-view Raman
   focused at the base of the forest wall would see the newest growth; no precedent found, so it is a
   research option, not a plan.
5. **Not recommended:** a QCM (quartz stops being piezoelectric at 573 °C, and a tall compliant forest
   is not the rigid film the Sauerbrey relation assumes); laser triangulation needs a cap carried on
   the forest (Meshot and Hart 2008), which interferes with free growth and mechanical tests; optical
   transmission needs transparent substrates, not the Si or stainless foil Rob mentioned; in-situ
   X-ray needs beamtime (a collaboration route, not an in-lab channel).
6. **What this asks of the reactor (growth-reactor task):** two opposed side windows level with the
   substrate top, a top window, a purge on each window, and, if POC-IS-02 passes, a top port for a
   hang-down balance. A cold-wall chamber makes all of this easy; a hot-wall tube furnace needs a
   viewing slot through the furnace shell, which costs temperature uniformity (section 4.3).
7. **Is it "only this instrument"?** Not by imaging alone: commercial makers sell a "process camera"
   for viewing (AIXTRON BM Pro, per 2012 trade-press reports), and CVD Equipment built Bedewy's custom
   rapid-thermal reactor with a camera port for height kinetics (Abdulhafez and Bedewy 2020). Closed-loop control of forest height is not new either: Yasuda et al. (2008, AIST) controlled
   forest height automatically from a telecentric height monitor. What no one sells, and what we found
   no research reactor doing, is height, mass and gas state measured together on forests that a robot
   loads and that are then tested mechanically in place, with a closed loop acting mid-run on the
   density and the predicted outcome, not only the height. That combination is the case; section 1 states it as candidate
   questions.

## 1. What only this instrument can answer: candidate questions

Rob's test (debrief, 04:08): which questions can *only* this custom instrument answer? These are
candidates for the science-case task to adopt, merge or drop; none is accepted. Each names the
in-situ channels it needs.

| ID | Candidate question | Channels | Why a commercial CVD system cannot answer it | Literature that leaves it open |
|---|---|---|---|---|
| IS-Q1 | How does the density (porosity) of each layer of a forest change while it grows, what sets it (gas ratios, catalyst thickness, substrate), and can a closed loop hold it to a target by changing the gas mid-run? | OPT-1 + OPT-2, humidity | No commercial system measures mass or height during a run; density is otherwise known only after the run, by weighing the whole forest or by X-ray mapping at a synchrotron | Bedewy 2009 tracked forest mass and height over time and mapped alignment by synchrotron X-ray: a steady stage at constant CNT number density, then decay, then abrupt termination (abstract; how the mass was taken is to be read in the full text); Dee 2018 could not weigh its forests; Muroga 2026: height does not record density |
| IS-Q2 | Do signals in the first part of a run (onset time, peak rate, rate decay, mass rate) predict the final height, lifetime and density well enough to stop or redirect the run? | OPT-1, OPT-4, OPT-2 | Needs the signals in real time and the authority to act on them inside the run | Yasuda 2008 stopped growth at a set height from a telecentric monitor; Muroga 2026 estimated height and lifetime "with moderate accuracy midway through the 10-min growth" and proposes mid-growth decision points, but its growth curves were height only |
| IS-Q3 | How does the density profile a forest grew with set its mechanical response (indentation, buckling under compression), measured on the same forest without removing it? | OPT-1 + OPT-2, mechanical test | Growth history and mechanics on the same forest, no handling between them | Pathak 2013: local failure and compressive stress "uniquely linked to relative density gradients", which they estimated afterwards from SEM images; Hutchens 2010: bottom-to-top sequential buckling, with density gradients "believed to play a role"; Raney 2011 tuned microstructure and mechanics with the H2 fraction during synthesis. None had the growth history of the forest it tested |
| IS-Q4 | How do substrate (Si vs thin stainless foil) and catalyst thickness change the incubation time and the first few micrometers of growth? | OPT-4 + OPT-1 | Needs sub-µm height resolution at the start of the run | Geohegan 2003 and Puretzky 2005 measured this on Si with TRR; foil substrates are untested in situ as far as we found |

**Why a closed loop rather than a person** (the memo asks for "clear justification for why the
problem requires AI-specific methods", M-26-16, p. 5): in IS-Q1 and IS-Q2 the decision has to be made
during a growth that lasts minutes, from several signals at once, before the catalyst dies. Muroga et
al. reached the same conclusion for height alone ("mid-growth decision points for autonomous
synthesis"). The memo's "Integration of AI with Scientific Instrumentation" bullet (p. 6) asks for
"robotics, automated laboratories" and instruments with "open interfaces, standardized data formats,
and cross-vendor interoperability"; section 4.5 turns that into requirements for these channels.

## 2. The options

Resolution and rate are what the literature or the datasheet reports; "integration" is the difficulty
of fitting it to a hot reactor (1 easy, 5 hard), with the reason. Costs are parts for one channel;
quotes are needed where marked.

| ID | Option | What it tells you | Resolution and rate | Precedent on CNT growth | Cost, vendor | Integration with a hot reactor |
|---|---|---|---|---|---|---|
| OPT-1 | Side-view telecentric shadow imaging | height of each forest in view, onset, rate, lifetime, morphology, probe contact | 6.9 µm/px at 0.5X; edge to about 1 to 2 µm with averaging (to measure); up to 53 fps | Hart, van Laake and Slocum 2007 (desktop cold-wall reactor, in situ imaging); Puretzky 2008 (time-lapse photography); Abdulhafez and Bedewy 2020 (computer vision in an RTP reactor, 6.2 mm forest); Dee 2018 (side camera) | $4.35k to $5.27k (bom.csv); Edmund (lens, camera, backlight, filters), McMaster | 2: two opposed windows at stage height; blue light and filters beat the glow (analysis section 2); windows foul with carbon (purge) |
| OPT-2 | In-situ mass, hang-down microbalance | deposited mass vs time; with OPT-1, density of each layer | needs 1 to 10 µg noise for 10 % density on 10 to 100 µm layers of a 1 cm2 forest (analysis section 3); TEOM: below 1 µg | Švrček 2006 and Le Normand 2009 (TEOM, CNT on powders and Si; abstracts only); none on forests found | $12k to $45k (estimate; weigh cell or TGA balance head, quote) | 5: vertical hang-down through a top port, buoyancy and drag in flowing gas, no fixed stage contact; conflicts with robot loading and indentation unless designed in |
| OPT-3 | Contact probe (force and height) | height by probe position; force on the growing forest | 0.1 to 10 g (1.2 to 125 kPa on a 1 mm forest), optical encoder | Dee 2018 (cold-wall reactor, voice coil, load cell) | $8k to $20k (estimate) | 3: a quartz rod through a top port; belongs to the mechanical-testing task |
| OPT-4 | Time-resolved reflectivity | height over the first few micrometers; incubation and early rate | 0.24 µm per fringe at 470 nm, 0.32 µm at 633 nm; kHz | Geohegan 2003 ("the first 3–8 μm of growth"); Puretzky 2005; Kim 2003 (rate steadied after about 2 µm); US patent 7763353 ("the first 20 microns") | $1.2k to $2.5k (laser diode, photodiode, DAQ channel) | 2: one window above the substrate near normal incidence |
| OPT-5 | In-situ Raman (532 nm) | G/D, crystallinity, SWCNT diameters (RBM), temperature from the G-band shift | one spectrum per 1 to 60 s; top 1 to 2 µm only | ARES (Nikolaev 2016) and Rao 2012 on micropillars; Picher 2009; Finnie 2009; Dee 2020 thesis (in situ Raman on forests) | $20k to $60k (estimate; spectrometer, probe, laser; quote) | 3: top window, long-working-distance optics, Class 3B laser, blackbody background above 800 °C |
| OPT-6 | Through-beam telecentric micrometer | one height edge | ±0.1 µm repeatability, ±2 µm accuracy, 16 kHz (Keyence LS-9030M) | Yasuda et al. 2008 (AIST): a telecentric height monitor with 1 µm resolution, a 5 mm forest, and automatic control of forest height; the group's 2013 paper names the Keyence LS7030M | $8k to $15k (estimate; quote) | 3: transmitter to receiver 160 ± 40 mm, so the chamber or tube must fit between them |
| OPT-7 | Laser triangulation from above (405 nm) | height at one point | sub-µm, kHz (Micro-Epsilon BL series made for glowing surfaces) | Meshot and Hart 2008 (cap on the forest); Abdulhafez 2020: direct use limited by the forest's optics | $3k to $9k (estimate; quote) | 3: top window; needs a cap the forest lifts |
| OPT-8 | In-situ X-ray (SAXS, WAXS, attenuation) | diameter, alignment, volume fraction along the height | 15 µm beam steps (Dee 2018, ex situ) | Meshot 2012 (in situ SAXS); Landois 2015 (WAXD) | beamtime | 5: synchrotron only |
| OPT-9 | Optical transmission | areal CNT mass of thin forests | until saturation (thin SWCNT forests) | Einarsson 2008 | $0.8k to $2k | 3: transparent substrate needed |
| OPT-10 | QCM (GaPO4 or langasite crystal) | mass of the first nanometers | ng, but only for rigid thin films | none found for forests | $3k to $8k | 5: crystal in the hot zone; quartz fails above 573 °C |

**Support channels every option needs** (not ranked): substrate temperature (thermocouple in the
stage and a pyrometer on the forest top; a forest is close to a black body, so the stage's radiative
loss rises as the forest grows and the stage temperature drifts unless controlled); a dew point or
humidity sensor in the feed (Li 2016; Muroga 2026); gas flows and pressure from the gas-handling task;
and, as an option, a residual gas analyzer on the exhaust (Plata 2010 tied alkynes from thermal
pretreatment of the feed to faster growth).

## 3. Ranking

From [`analysis/rank.py`](analysis/rank.py) on [`analysis/options.csv`](analysis/options.csv). Scores
are 1 (worst) to 5 (best), agent-proposed, each row with its sources. "Only this" is Rob's test: data a
commercial CVD system, or the usual research reactor, does not give.

| Rank | Option | Science | Only this | Precedent | Integration | Cost | Automation | Total | Ranked first, random weights |
|---|---|---|---|---|---|---|---|---|---|
| 1 | OPT-1 Side-view telecentric imaging | 4 | 3 | 5 | 4 | 4 | 5 | 4.05 | 79 % |
| 2 | OPT-2 In-situ mass (hang-down balance) | 5 | 5 | 2 | 2 | 3 | 4 | 3.75 | 21 % |
| 3 | OPT-3 Contact probe (mechanical-testing task) | 4 | 4 | 3 | 3 | 3 | 4 | 3.60 | 0 % |
| 4 | OPT-4 Time-resolved reflectivity | 3 | 2 | 5 | 4 | 5 | 4 | 3.55 | 0 % |
| 5 | OPT-5 In-situ Raman | 4 | 3 | 4 | 3 | 2 | 4 | 3.40 | 0 % |
| 6 | OPT-6 Through-beam micrometer | 3 | 2 | 5 | 3 | 3 | 5 | 3.30 | 0 % |
| 7 | OPT-7 Laser triangulation (cap) | 3 | 2 | 3 | 3 | 3 | 5 | 3.10 | 0 % |
| 8 | OPT-8 In-situ X-ray | 5 | 4 | 4 | 1 | 1 | 2 | 3.05 | 0 % |
| 9 | OPT-9 Optical transmission | 2 | 2 | 4 | 3 | 5 | 4 | 3.00 | 0 % |
| 10 | OPT-10 QCM | 2 | 3 | 1 | 1 | 3 | 3 | 2.15 | 0 % |

Weights: science 0.25, only this 0.20, precedent 0.10, integration 0.20, cost 0.10, automation 0.15.
Under 20,000 random weightings around these (Dirichlet, concentration 20), OPT-1 ranks first 79 % of
the time and OPT-2 the rest; nothing else ever ranks first. If Rob weights "only this" and science
above everything, OPT-2 moves to first, which is why it gets its own POC now.

**Shortlist, in build order:** OPT-1 (build now), OPT-4 (add with OPT-1; shares the top window and the
DAQ), OPT-2 (after POC-IS-02 passes), OPT-5 (a reserved top port; buy when a question needs G/D in
situ). OPT-6 is the fallback if POC-IS-01 misses its precision target. OPT-3 goes to the
mechanical-testing task.

## 4. The top option: side-view telecentric shadow imaging

### 4.1 How it works

The forest's side wall is opaque. Seen side-on against a collimated backlight, each forest is a dark
block on a bright field; its top edge, fitted column by column, gives the height. The substrate top
surface is the zero, measured before growth in the same frame. A telecentric lens keeps the scale
constant if a substrate sits a millimeter nearer or farther, so several substrates in a row read
correctly without refocusing (depth of field ±2.1 mm at f/10 for the 0.5X lens).

### 4.2 Numbers ([`analysis/out/numbers.md`](analysis/out/numbers.md))

| Quantity | Value | Basis |
|---|---|---|
| Lens | Edmund 0.50X SilverTL #63-074: WD 120 ± 3 mm, DoF ±2.1 mm at f/10, object NA 0.041, telecentricity < 0.012°, 1/1.8" max sensor, $1,295 | Edmund page, fetched 2026-12-09 |
| Camera | Allied Vision Alvium 1800 U-319m (IMX265, 3.45 µm, 2064 x 1544, 53 fps, USB 3), $610 | Edmund #14-871, fetched 2026-12-09 |
| Object pixel and field | 6.9 µm; 14.2 x 10.7 mm | computed |
| Diffraction limit at 470 nm | 7.0 µm | 0.61 λ / NA |
| Height precision | 2 µm target (REQ-IS-01); the fit's statistical floor is far lower, so roughness, vibration and heat shimmer will set it | POC-IS-01 measures it |
| Fastest growth followed at one pixel per frame | 366 µm/s at 53 fps; forests grow at about 0.1 to 10 µm/s (Dee 2018: 0.08 to 0.25 µm/s; super-growth faster) | computed |
| Glow vs backlight, 465-475 nm, at 800 °C | backlight about 3 x 10^6 times brighter; without filters only about 4 times at 800 °C and about equal at 900 °C | Planck; assumed backlight radiance |
| Data | 3.2 MP x 12 bit at 1 fps is about 4.8 MB/s raw; store edge traces every frame and full frames every 10 s and at events | REQ-IS-06 |

### 4.3 Integration with a reactor

The growth-reactor choice belongs to another task, so the model ([`cad/model.py`](cad/model.py)) fits
the channel to two generic reactors and checks both:

- **Cold-wall chamber (preferred for in situ).** A stainless chamber with a heated stage, the camera
  and backlight on opposed side viewports level with the substrate tops, a top viewport for TRR or
  Raman, a top port reserved for a hang-down balance or probe, and a purge ring behind each window.
  The model checks that the line of sight from every substrate's top edge to the lens is clear of the
  stage, heater and chamber walls up to the tallest forest (REQ-IS-03), that the lens front sits at
  its working distance outside the window, that all substrate fronts lie inside the depth of field,
  and that the camera and backlight stay beyond the distance where their temperature limits hold.
- **Hot-wall tube furnace with a viewing slot.** The camera looks through a slot in the furnace shell
  and the quartz tube. The slot costs temperature uniformity at the substrate (a question for the
  simulation task) and the tube's carbon deposit clouds the view; the model checks the same line of
  sight through the slot and the tube.

Renders and the model's check report are in [`cad/out/`](cad/out/) (section 4.4).

### 4.4 Renders

*(Round 1: added after the model runs; see `cad/out/`.)*

### 4.5 Interfaces and data (M-26-16, p. 6)

- The camera is GenICam and USB3 Vision compliant, so open drivers (Aravis, Harvesters) work and a
  different maker's camera is a configuration change (the national-priorities mapping's REQ-101 and
  REQ-103 on branch `claude/issue-11-20261209-0703`, not yet on `main`).
- One time base: every frame and edge trace carries the instrument's timestamp, alongside the recipe
  step, stage temperature and flows (instrument-control skill).
- Open formats: edge traces as CSV or HDF5 with units; frames as lossless PNG or TIFF; calibration
  images kept with each run; failed and stopped runs kept too (memo p. 6, "negative results").

## 5. Proof-of-concept plans

Written before any data, with pass criteria (proof-of-concept-tests skill):

- [`poc/POC-IS-01-side-view-height/README.md`](poc/POC-IS-01-side-view-height/README.md): can the
  side-view imaging measure forest height to 2 µm at growth temperature through a window, on three
  substrates at once, with the glow, shimmer and window fouling of a real run? Uses an existing tube
  furnace or hot plate in Rob's lab and the parts in `bom.csv` lines C1 to C9.
- [`poc/POC-IS-02-in-situ-mass/README.md`](poc/POC-IS-02-in-situ-mass/README.md): what is the mass
  noise of a hang-down balance at 750 °C in the growth gas flow, and is it below the 10 µg that a 10 %
  density on 100 µm layers of a 1 cm2 forest needs? Uses a TGA if one is available at BYU, before any
  balance is bought.

## 6. Design-for-X review (top option)

Rows follow the design-for-x skill's checklist. "Level" is BYU's risk level for hazards (I low, II
medium, III high), agent-proposed; level II and III rows need a person's review.

| Aspect | Finding | Action | Level |
|---|---|---|---|
| Safety: hot surfaces | camera and backlight are rated 0 to 50 °C and 0 to 35 °C; viewports near an 800 °C stage intercept up to about 2.7 W at 90 mm (analysis section 6) | mount both on brackets off the chamber, not on the window flange; KG3 heat glass in front of the lens; the model checks standoff | I |
| Safety: flammable gas (ethylene, H2) | windows are part of the gas boundary; a cracked window leaks flammable gas | use rated CF viewports from the chamber's vendor, not custom glass; leak check after each window change; no electronics inside the gas boundary | II (review with the gas-handling task) |
| Safety: light | 470 nm LED backlight and camera: no laser. OPT-4 (TRR) adds a Class 2 or 3R diode laser; OPT-5 (Raman) a Class 3B laser | enclose the TRR and Raman beams; laser safety review before OPT-4 or OPT-5 | I (OPT-1); II (OPT-4, OPT-5) |
| Safety: robot | the camera and backlight sit on the sides where the robot does not reach; the robot loads from the front or top | keep the side arms out of the robot's load path (robotics task to confirm) | I |
| Manufacture | no custom optics: catalogue lens, camera, backlight, filters; brackets from T-slot extrusion and plate | brackets are McMaster parts plus one plate each, drilled on a mill or laser-cut | I |
| Assembly | camera and backlight slide on T-slot rails to set the working distance; a dowelled base sets the optical axis | assembly steps go to the assembly-instructions task once the reactor is chosen | I |
| Test | the system tests itself: the backlight's level in empty parts of the frame tracks window fouling; a calibration step block in the stage checks the scale | log both each run; stop and clean when the window transmission drops below a set level | I |
| Service | windows coat with carbon; KG3 and filters may need cleaning | purge flow on each window; removable window cover slides inside the viewport where the chamber allows; air bake-out between runs (growth task) | I |
| Automation | USB3 camera on the control computer; software trigger per frame; edges computed in real time | runs on simulated frames on the runner before hardware arrives (instrument-control skill) | I |
| Cost | $4,350 to $5,265 for the channel, of which $3,825 is fetched list prices (section 7) | optics on one vendor (Edmund), viewports from the vacuum vendor (Lesker), rail and cable from McMaster and DigiKey | I |
| Environment | 24 V backlight supply and USB3 cable to the rack | route away from heater power; ferrites per DigiKey | I |

## 7. BOM and cost

Rows are in [`bom.csv`](bom.csv) (this repo's DAL-LPBF format, checked with `bom_check.py`). Round 1
covers OPT-1 in full (fetched list prices) and OPT-2, OPT-4 and OPT-5 as priced estimates marked
`to-source`.

*(Round 1 totals are added once `bom.csv` passes its check.)*

## 8. Requirements and risks proposed for the shared register

Agent-proposed numbers for Rob and Sterling to set; to move into `requirements/requirements.yaml` and
`risks.csv` when those files land on `main`.

| ID | Requirement | Number (proposed) | Traces to | Verified by |
|---|---|---|---|---|
| REQ-IS-01 | Forest height precision during growth | ≤ 2 µm (1σ) at ≥ 1 Hz, at stage temperatures to 900 °C | IS-Q1, IS-Q2 | POC-IS-01 |
| REQ-IS-02 | Substrates measured at once | ≥ 3 | IS-Q1, IS-Q3 | POC-IS-01; CAD check |
| REQ-IS-03 | Height range | 0 to 6 mm per forest (the field is 10.7 mm; Abdulhafez 2020 grew 6.2 mm) | IS-Q1 | CAD check |
| REQ-IS-04 | In-situ mass noise | ≤ 10 µg (1σ, 10 s average) at 750 °C in the growth flow | IS-Q1, IS-Q3 | POC-IS-02 |
| REQ-IS-05 | Early-growth height resolution | ≤ 0.5 µm over the first 5 µm | IS-Q4 | OPT-4 POC (later) |
| REQ-IS-06 | Data | one time base with the recipe log; open formats; every frame's edge trace stored; failed runs kept | memo p. 6; REQ-101, REQ-102 (issue 11) | control-software dry run |

| ID | Risk | Likelihood, consequence (proposed) | Mitigation |
|---|---|---|---|
| RISK-IS-01 | Windows coat with carbon and the image fades during a run | likely, moderate | purge on each window; transmission logged from the backlight level; air bake |
| RISK-IS-02 | Heat shimmer and vibration limit height precision above 2 µm | possible, moderate | averaging along the edge and over frames; POC-IS-01 measures it; OPT-6 fallback |
| RISK-IS-03 | A hang-down balance cannot reach 10 µg in hot flowing gas | possible, high (loses IS-Q1 in situ) | POC-IS-02 before design freeze; fallback: weigh before and after on a microbalance with the robot, and density from final mass and height only |
| RISK-IS-04 | The reactor task picks a hot-wall furnace without a viewing slot | possible, high | this file's section 4.3 and the open questions ask for side windows; the slotted-furnace model shows the cost |

## 9. Open questions

**For Rob:**

1. Is in-situ density (porosity) per layer the porosity question you meant (debrief, 03:33), or is the
   whole-forest density after growth enough? The answer decides whether OPT-2 is worth its risk.
2. What forest heights, densities and substrate sizes does your group grow now (typical and maximum),
   and at what temperatures? REQ-IS-01 to REQ-IS-04 scale with them.
3. Do you want several substrates per run (a catalyst-thickness or substrate library) or one forest at
   a time? Side-view imaging favors a row of substrates across the field.
4. Is G/D or crystallinity during growth a question you need answered (OPT-5), or is ex-situ Raman
   after the run enough?
5. Would you trade some of the reactor's temperature uniformity for a viewing slot, if the growth
   reactor turns out hot-wall?
6. Is there a TGA or a hang-down microbalance at BYU that POC-IS-02 could borrow?

**For the sibling tasks (via issue 9):** the growth reactor (side and top windows, purge, a top port for
a balance or probe); gas handling (a dew point sensor in the feed; window purge flows); mechanical
testing (OPT-3 and the side camera watching the probe); robotics (the side arms out of the load path);
control (camera driver, one time base); simulation (the slot's effect on temperature uniformity; the
stage's emissivity change as the forest grows).

## 10. Sources

Full list with DOIs and how each was read in [`literature/references.bib`](literature/references.bib)
and [`literature/sources.md`](literature/sources.md). Edison was unavailable for this run (its login
returned HTTP 403 twice), so this survey rests on manual searches; see `literature/sources.md`.
