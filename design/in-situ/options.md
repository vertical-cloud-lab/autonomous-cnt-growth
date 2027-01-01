# In-situ characterization for CNT forest growth: options, ranking and the top option (2026-12-09)

**Status (2026-12-09, round 4).** Task 4 of the issue 9 kickoff (issue 20). Rounds 1 to 4 cover the
survey and ranking, the CAD model with its checks and renders, the POC plans, the BOM, and two
corrections the checks missed until round 4 (focus shift, filter aperture). Nothing is bought, no POC
has run, the reactor in the model is a placeholder for another task, and nothing here has been
reviewed by Rob, Sterling or BYU EHS. Every score, requirement number and candidate science
question is agent-proposed for Rob and Sterling to set. Rounds are logged in [`worklog.md`](worklog.md).

| File | What |
|---|---|
| this file | the survey, ranking, top option, POC plans, design-for-X review, cost, open questions |
| [`analysis/options.csv`](analysis/options.csv), [`analysis/rank.py`](analysis/rank.py), [`analysis/out/ranking.md`](analysis/out/ranking.md) | scores with their sources; the weighted ranking and how robust it is to the weights |
| [`analysis/insitu_numbers.py`](analysis/insitu_numbers.py), [`analysis/out/numbers.md`](analysis/out/numbers.md) | hand estimates: optics, thermal glow, mass resolution, fringe spacing, Raman depth, window heating |
| [`cad/model.py`](cad/model.py), [`cad/out/`](cad/out/) | CadQuery model of the top option on a generic cold-wall chamber and a slotted tube furnace, its checks, STEP/STL, renders |
| [`poc/`](poc/) | proof-of-concept plans: POC-IS-01 (top option) and POC-IS-02 (in-situ mass) |
| [`bom.csv`](bom.csv), [`bom_summary.md`](bom_summary.md) | BOM lines C1 to C23 in this repo's DAL-LPBF format, and the summary `bom_check.py` writes (no errors) |
| [`literature/`](literature/) | queries, engines and dates; `references.bib`; the Edison attempt |
| [`decisions.csv`](../../decisions/decisions.csv), [`worklog.md`](worklog.md) | provenance for this task (kept here so the parallel branches merge cleanly) |

## 0. Short answer

1. **Build first: side-view telecentric shadow imaging (OPT-1).** A monochrome camera behind a
   0.5X telecentric lens looks across the substrate stage through one window, against a 470 nm
   collimated backlight through the opposite window. It gives the height of every forest in a
   14 x 11 mm field (several substrates per run) at up to 53 frames per second, the onset time,
   growth rate and lifetime, and the morphology (tilt, top crust, lift-off) that a single-point sensor
   misses. It also watches an indenter or probe meet the forest, which the mechanical-testing task
   needs. It has more precedent than any option but one (Hart 2007, Puretzky 2008, Abdulhafez and
   Bedewy 2020, Dee 2018), its BOM lines total $4,821 to $5,766 (list prices plus estimates, 50 mm
   filters and three viewports included; [bom_summary.md](bom_summary.md)), and it ranks first under 79 % of random weightings of the criteria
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

The literature or the datasheet gives resolution and rate; "integration" is the difficulty
of fitting it to a hot reactor (1 easy, 5 hard), with the reason. Costs are parts for one channel;
quotes are needed where marked.

| ID | Option | What it tells you | Resolution and rate | Precedent on CNT growth | Cost, vendor | Integration with a hot reactor |
|---|---|---|---|---|---|---|
| OPT-1 | Side-view telecentric shadow imaging | height of each forest in view, onset, rate, lifetime, morphology, probe contact | 6.9 µm/px at 0.5X; edge to about 1 to 2 µm with averaging (to measure); up to 53 fps | Hart, van Laake and Slocum 2007 (desktop cold-wall reactor, in situ imaging); Puretzky 2008 (time-lapse photography); Abdulhafez and Bedewy 2020 (computer vision in an RTP reactor, 6.2 mm forest); Dee 2018 (side camera) | $4.82k to $5.77k (bom.csv); Edmund (lens, camera, backlight, filters), McMaster | 2: two opposed windows at stage height; blue light and filters beat the glow (analysis section 2); windows foul with carbon (purge) |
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
| Height precision | 2 µm target (REQ-401); the fit's statistical floor is far lower, so roughness, vibration and heat shimmer will set it | POC-IS-01 measures it |
| Fastest growth followed at one pixel per frame | 366 µm/s at 53 fps; forests grow at about 0.1 to 10 µm/s (Dee 2018: 0.08 to 0.25 µm/s; super-growth faster) | computed |
| Glow vs backlight, 465-475 nm, at 800 °C | backlight about 3 x 10^6 times brighter; without filters only about 4 times at 800 °C and about equal at 900 °C | Planck; assumed backlight radiance |
| Data | 3.2 MP x 12 bit at 1 fps is about 4.8 MB/s raw; store edge traces every frame and full frames every 10 s and at events | REQ-406 |

### 4.3 Integration with a reactor

The growth-reactor choice belongs to another task, so the model ([`cad/model.py`](cad/model.py)) fits
the channel to two generic reactors and checks both:

- **Cold-wall chamber (preferred for in situ).** A stainless chamber with a heated stage, the camera
  and backlight on opposed side viewports level with the substrate tops, a top viewport for TRR or
  Raman, a top port reserved for a hang-down balance or probe, and a purge ring behind each window.
  The model checks that the line of sight from every substrate's top edge to the lens is clear of the
  stage, heater and chamber walls up to the tallest forest (REQ-403), that the lens front sits at
  its working distance outside the window, that all substrate fronts lie inside the depth of field,
  and that the camera and backlight stay beyond the distance where their temperature limits hold.
- **Hot-wall tube furnace with a viewing slot.** The camera looks through a slot in the furnace shell
  and the quartz tube. The slot costs temperature uniformity at the substrate (a question for the
  simulation task) and the tube's carbon deposit clouds the view; the model checks the same line of
  sight through the slot and the tube.

Renders and the model's check report are in [`cad/out/`](cad/out/) (section 4.4).

### 4.4 Renders

Renders of the checked model at `1dba893` ([`cad/model.py`](cad/model.py); every check passes, see
[`cad/out/report.md`](cad/out/report.md)). The reactors are placeholders for the growth-reactor task.
These are renders, not photos.

![Cold-wall chamber with the side-view imaging channel](cad/out/coldwall_overview.png)

*Cold-wall chamber. The camera and 0.5X telecentric lens sit on a rail at left, then the purged side
viewports, then the 470 nm collimated backlight at right. A top viewport serves TRR or Raman, and a
reserved port takes a balance or probe.*

![Cutaway along the optical axis](cad/out/coldwall_section.png)

*Cutaway along the optical axis. Yellow is the 0 to 6 mm height band checked for line of sight to the
lens and to the backlight; orange is the camera's field.*

![Three substrates in the camera field](cad/out/coldwall_closeup.png)

*Three substrates in the 14.2 x 10.7 mm field. The forests are drawn as blocks 2.1 to 4.6 mm tall.*

![Hot-wall tube furnace with viewing slots](cad/out/tube_overview.png)

*Hot-wall tube furnace. The same optics look through slots in the shell and through the quartz tube.*

Videos (preliminary cuts, unlisted on the lab's YouTube channel):

- Simulated growth measurement: [YouTube](https://www.youtube.com/watch?v=n_OFBdAF3AM),
  [`growth_sim.mp4`](cad/out/growth_sim.mp4), [GIF](cad/out/growth_sim.gif). The 3D view is at
  left. At top right is the simulated camera frame with the detected edges, and at bottom right is
  height against time for three substrates. This is a simulation, not data: the growth curves are
  illustrative.
- Orbit of the cold-wall integration: [YouTube](https://www.youtube.com/watch?v=_N3pb-Pggs4),
  [`coldwall_orbit.mp4`](cad/out/coldwall_orbit.mp4).
- The uploads show round 2. The MP4s in `cad/out/` are round 4 (`1dba893`): the backlight sits 20 mm
  off the viewport, the filters are 50 mm, and the lens sits 2.9 mm farther back for the focus shift.

Simulated camera frame used by the height self-test:
[`analysis/out/camera_view_sim.png`](analysis/out/camera_view_sim.png).

**What the model checks** (all pass on both reactors; each planted fault fails as designed):

- interference over every pair of parts (276 pairs for the cold wall, 78 for the tube);
- line of sight from each forest's 0 to 6 mm band to the lens and to the backlight;
- the lofted view volume through the ports, purge rings, windows and the filters' clear aperture,
  with no vignetting;
- field coverage (REQ-402, REQ-403) and depth of field;
- working distance, including the window and filters' focus shift (2.9 mm for the cold wall, 2.5 mm
  through the tube wall), with the lens position read from the geometry;
- standoff: lens, camera and backlight at least 15 mm from hot or vacuum parts;
- the top viewport's view of the middle substrate.

The planted faults:

- `--fault port`: an 18 mm purge-ring bore vignettes the view.
- `--fault wd`: the lens sits 6 mm too close, so the focus misses and the lens is 14 mm from hot
  parts.
- `--fault backlight`: round 2's 10 mm backlight gap, which round 3's corrected standoff check now
  rejects.
- `--fault filter`: round 3's 25 mm filters, whose 21 mm clear aperture clips the field.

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

Rows follow the design-for-x skill's checklist (its section 9). "Level" is BYU's risk level for
hazards (I low, II medium, III high), agent-proposed; a person reviews level II and III rows.

| Aspect | Finding | Action | Level |
|---|---|---|---|
| Safety: hot surfaces | The camera is rated 0 to 50 °C and the backlight 0 to 35 °C (Edmund pages). A viewport near an 800 °C stage intercepts up to about 2.7 W at 90 mm (analysis section 6). | Mount both on brackets off the chamber, not on the window flange, with KG3 heat glass in front of the lens. The model keeps lens, camera and backlight at least 15 mm (agent-proposed) from hot or vacuum parts. Round 3 found that the backlight check compared the backlight with its own 10 mm gap, so it could not fail; the limit now applies to all three, and the backlight sits at 20 mm. The 15 mm limit is a proxy; the simulation task should replace it with the temperature each part reaches. | I |
| Safety: flammable gas (ethylene, H2) | The windows are part of the gas boundary, so a cracked window leaks flammable gas. | Use rated CF viewports (Lesker VPZL-275Q, C10), not custom glass. Leak check after each window change. No electronics inside the gas boundary. | II (review with the gas-handling task) |
| Safety: light | The 470 nm LED backlight and camera involve no laser. OPT-4 (TRR) adds a Class 2 or 3R diode laser; OPT-5 (Raman) adds a Class 3B laser. | Enclose the TRR and Raman beams. Laser safety review before OPT-4 or OPT-5. | I (OPT-1); II (OPT-4, OPT-5) |
| Safety: robot | The camera and backlight sit on the sides, where the robot does not reach; the robot loads from the front or top. | Keep the side arms out of the robot's load path (robotics task to confirm). | I |
| Safety: electrical | The channel uses a 24 V supply (C4) and USB3, with no mains. | Route away from heater power and gas lines; add ferrites on the camera cable. | I |
| In-situ: line of sight | CAD checks every forest's 0 to 6 mm band against the lens and the backlight, through the purge rings, windows and filters, on both reactors. The window and the two filters leave a telecentric image's scale alone but push the focus 2.9 mm away from the lens (2.5 mm through the tube wall); round 4 places the lens for it. Round 4 also put the filters' clear aperture in the view-volume check: 25 mm filters (21 mm aperture) clipped the field, so the design uses 50 mm filters (+$451). Heat shimmer in the gas, and the tube wall's curvature, are not modeled. | POC-IS-01 measures shimmer (criterion 1). | - |
| In-situ: reference | The stage top, seen in the gaps between substrates, is the zero in every frame, so stage drift cancels: on simulated frames a 40 µm drift leaves at most 0.8 µm of error. A step block on the stage checks the scale. | Keep the gaps clear in the substrate-holder design (robotics and growth tasks). | - |
| Manufacture | Three parts are custom: C7 filter tube for the two 50 mm filters (turned aluminum, or a catalog 50 mm holder on the rail); C9 lens mount and backlight bracket (milled 6061 plate; printed copies for fit checks only, never in a heated test); C11 purge rings (turned 316 stainless, because they sit in the gas boundary next to heat). Everything else is catalog. | Draw them with only the functional tolerances (ring bore concentric with the port; 40 mm lens clamp bore) once the reactor is chosen. | I |
| Assembly | Each purge ring slides into its port along the port axis before the viewport goes on. The viewport bolts to its CF flange. Lens and camera slide along the rail, and the backlight drops onto its bracket. Nothing needs flipping. Fasteners are CF flange bolts (sizes assumed from the flange standard; none measured) and the rail's T-nuts. | Run the assembly replay (assembly-instructions skill) once the reactor is chosen; not done yet. | I |
| Test | The system tests itself: the backlight level in empty parts of the frame tracks window fouling, and a step block on the stage checks the scale. Camera and backlight can be tested on the bench before the chamber exists (POC-IS-01 stage A). | Log both on every run; stop and clean when window transmission drops below a set level. | I |
| Service | Windows coat with carbon (RISK-401). A window comes out by venting and unbolting its viewport, with a new copper gasket (C13) each time. The filters lift out of C7 without opening the vacuum. Each purge ring comes out with its viewport. | Purge flow on each window; log transmission every run; clean or swap at a set loss; buy one spare viewport at build time. | I |
| Automation | The USB3 camera connects to the control computer, with a software trigger per frame and edges computed in real time. | The code runs on simulated frames on the runner before the hardware arrives (instrument-control skill). | I |
| Cost | $4,821 to $5,766 for the channel (section 7). No cost target is set yet. | Rob and Sterling set a target per subsystem from the MRI budget. | I |
| Proof of concept | POC-IS-01 and POC-IS-02 are planned, with criteria set before any data. Only the dry run on simulated frames has run. | Run POC-IS-01 before the reactor's ports are fixed. | - |
| Not checked | Temperatures of the backlight, camera and windows (standoff proxy only); heat shimmer and vibration; viewport bake and wall-temperature limits; tool access and the assembly replay; fastener sizes; robot paths near the side arms. | Hand to the simulation, assembly-instructions and robotics tasks. | - |

## 7. BOM and cost

The lines are in [`bom.csv`](bom.csv), one per part in DAL's LPBF columns, checked with
`bom_check.py`; the summary is [`bom_summary.md`](bom_summary.md). The ids use `C` (in-situ
characterization), the prefix the bom-and-sourcing skill assigns, and keep it when the lines are
merged into the instrument's single `bom/bom.csv`.

| Lines | USD |
|---|---|
| OPT-1 channel, C1 to C14 (qty > 0) | **4,821 to 5,766** |
| of which list prices read on 2026-12-09 (C1 to C6, C10) | 4,276 |
| of which estimates (machined parts, rail, purge, gaskets, cable) | 545 to 1,490 |
| Options at qty 0, not in the total: C20 in-situ mass (OPT-2) | 12,000 to 45,000 (estimate) |
| C21 time-resolved reflectivity (OPT-4) | 1,200 to 2,500 (estimate) |
| C22 in-situ Raman (OPT-5) | 20,000 to 60,000 (estimate) |
| C23 dew point sensor (belongs with the gas-handling task) | 1,500 to 4,000 (estimate) |

- **Check:** no errors. The checker gives three kinds of warning, none of them a defect:
  - `traces_to` names REQ-IS ids, which the checker flags until the shared register assigns REQ
    numbers.
  - Three links don't contain the part number: Edmund's URLs use a slug and an internal id, and
    Lesker lists VPZL-275Q only as a row in a table.
  - Lesker has only two lines. Vacuum hardware is a stated exception to DigiKey and McMaster.
- **How prices were read (2026-12-09):**
  - C1 and C2 came from Edmund's product pages.
  - C3 to C6 and Lesker's C10 were read through the lab Pi browser after Edmund's site started
    challenging the runner. C5 and C6 are the 50 mm filters that round 4's aperture check called for. C3's page confirmed the model's 106.7 x 106.7 x 19.1 mm housing, and
    Lesker's drawing gave C10's 35.6 mm aperture and 3.2 mm window, now in the model.
  - McMaster refused both the runner and the Pi (403), so C8 has no part number yet.
  - DigiKey blocks both (bom-and-sourcing skill), so C14 waits too.
- **Quotes:** none are needed for the OPT-1 channel, since every item has a public price and is under
  $5,000. C20 and C22 will need itemized quotes (NSF 27-500 asks for them for major items) once a POC
  or a question calls for them.
- **Lead times:** C3's page showed "CONTACT US" instead of a stock count (estimated 2 to 8 weeks; the
  4 x 4 in version, #73-837, was in stock at $900 but needs a bigger bracket). Nothing else in the
  channel is over 8 weeks.

**The bench balance (Sterling's follow-up on issue 119, 2026-12-31).** The robot's path, the control simulator and
bench S1 all had a balance for weighing each forest before and after growth, but no BOM line bought one.
[`analysis/bench_balance.py`](analysis/bench_balance.py) picks it from the samples
([output](analysis/out/bench_balance.md)). On one 6 x 13 mm window at 0.03 g/cm3, a 50 um chromatography pattern
holds about 0.05 mg of forest and a 500 um collimator grid about 0.3 mg. A forest's mass is the difference of
two weighings, so a 0.01 mg balance gives 19 to 27 % on the smaller one, and the digital twin's 0.02 mg gives
38 %. The proposed balance is a Mettler Toledo XPR106DUH (C72, $36,350 at a GSA reseller): 0.002 mg readability,
0.003 mg typical repeatability at the carrier's 5.0 g (about 8 % on the 0.05 mg window), and motorized doors
opened by a documented command (MT-SICS). With an ionizer (C76), a stone slab on bench S1 (C77) and a carrier nest
on the pan (C78), it adds $42,312 to $43,962 to every scenario (REQ-424). The 1 ug class gives about 2 %, but its
motorized models cost $55,100 or more and their 83 mm chambers take neither the robot's hand nor the 44 mm
carrier (C75). Two things limit any balance: air buoyancy, which a reference carrier weighed alongside cancels,
and the twin piece, whose forest is weighed with the sample's. The robot's hand reaches the pan through the XPR's
top door only if the nest holds the carrier 16 mm off center, away from the wrist camera: it then clears the
chamber by 16 mm ([`balance_reach.md`](analysis/out/balance_reach.md); door openings assumed until Mettler's
drawing gives them).

## 8. Requirements and risks proposed for the shared register

Agent-proposed numbers for Rob and Sterling to set; to move into `requirements/requirements.yaml` and
`risks.csv` when those files land on `main`.

| ID | Requirement | Number (proposed) | Traces to | Verified by |
|---|---|---|---|---|
| REQ-401 | Forest height precision during growth | ≤ 2 µm (1σ) at ≥ 1 Hz, at stage temperatures to 900 °C | IS-Q1, IS-Q2 | POC-IS-01 |
| REQ-402 | Substrates measured at once | ≥ 3 | IS-Q1, IS-Q3 | POC-IS-01; CAD check |
| REQ-403 | Height range | 0 to 6 mm per forest (the field is 10.7 mm; Abdulhafez 2020 grew 6.2 mm) | IS-Q1 | CAD check |
| REQ-404 | In-situ mass noise | ≤ 10 µg (1σ, 10 s average) at 750 °C in the growth flow | IS-Q1, IS-Q3 | POC-IS-02 |
| REQ-405 | Early-growth height resolution | ≤ 0.5 µm over the first 5 µm | IS-Q4 | OPT-4 POC (later) |
| REQ-406 | Data | one time base with the recipe log; open formats; every frame's edge trace stored; failed runs kept | memo p. 6; REQ-101, REQ-102 (issue 11) | control-software dry run |

| ID | Risk | Likelihood, consequence (proposed) | Mitigation |
|---|---|---|---|
| RISK-401 | Windows coat with carbon and the image fades during a run | likely, moderate | purge on each window; transmission logged from the backlight level; air bake |
| RISK-402 | Heat shimmer and vibration limit height precision above 2 µm | possible, moderate | averaging along the edge and over frames; POC-IS-01 measures it; OPT-6 fallback |
| RISK-403 | A hang-down balance cannot reach 10 µg in hot flowing gas | possible, high (loses IS-Q1 in situ) | POC-IS-02 before design freeze; fallback: weigh before and after on a microbalance with the robot, and density from final mass and height only |
| RISK-404 | The reactor task picks a hot-wall furnace without a viewing slot | possible, high | this file's section 4.3 and the open questions ask for side windows; the slotted-furnace model shows the cost |

## 9. Open questions

**For Rob:**

1. Is in-situ density (porosity) per layer the porosity question you meant (debrief, 03:33), or is the
   whole-forest density after growth enough? The answer decides whether OPT-2 is worth its risk.
2. What forest heights, densities and substrate sizes does your group grow now (typical and maximum),
   and at what temperatures? REQ-401 to REQ-404 scale with them.
3. Do you want several substrates per run (a catalyst-thickness or substrate library) or one forest at
   a time? Side-view imaging favors a row of substrates across the field.
4. Is G/D or crystallinity during growth a question you need answered (OPT-5), or is ex-situ Raman
   after the run enough? **Answered by Rob, 2027-01-01 (DEC-424): neither is needed in the instrument; Raman elsewhere on
   campus if essential.**
5. Would you trade some of the reactor's temperature uniformity for a viewing slot, if the growth
   reactor turns out hot-wall?
6. Is there a TGA or a hang-down microbalance at BYU that POC-IS-02 could borrow?
7. Is there a balance at BYU the instrument could use instead of buying C72: 0.002 mg readability or finer,
   motorized doors and a computer interface? **Answered by Rob, 2027-01-01: no, so C72 stays.**
8. Weighing a carrier gives the sample's and its plain twin's forests together, and at 50 um the twin holds
   more forest than a patterned window (0.12 against 0.05 mg). On density runs, should the twin be left off?
9. Does your current CVD setup have, or could it take, a side window level with the substrate? If so,
   stage B of POC-IS-01 can run there before the instrument's reactor exists.

**For Sterling:**

1. McMaster refused the runner and the lab Pi, so C8 (20 mm T-slot rail) has no part number; could
   you pick it, and C14 (DigiKey cable), by hand?
2. The 15 mm standoff for the lens, camera and backlight is a proxy. Should the simulation task replace
   it with part temperatures before design freeze?
3. The DoF figure (±2.1 mm) is quoted at f/10, the resolution figures at f/6 (NA 0.041). POC-IS-01
   holds f/8. Is that a fair compromise, or should the test sweep the aperture?

**For the sibling tasks (via issue 9):** the growth reactor (side and top windows, purge, a top port for
a balance or probe); gas handling (a dew point sensor in the feed, C23; window purge flows, C12); mechanical
testing (OPT-3 and the side camera watching the probe); robotics (the side arms out of the load path);
control (camera driver, one time base); simulation (the slot's effect on temperature uniformity; the
stage's emissivity change as the forest grows).

## 10. Sources

Full list with DOIs and how each was read in [`literature/references.bib`](literature/references.bib)
and [`literature/sources.md`](literature/sources.md). Edison was unavailable for this run (its login
returned HTTP 403 twice), so this survey rests on manual searches; see `literature/sources.md`.
