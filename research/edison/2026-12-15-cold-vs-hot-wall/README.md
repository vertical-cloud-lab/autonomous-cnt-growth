# Cold-wall or hot-wall growth for the CNT forest instrument

Rob Davis, commenting on the v4 status video ([Z0ajEvhfwhA](https://www.youtube.com/watch?v=Z0ajEvhfwhA) at 2:14):
"I'm concerned about having a cold wall reactor for the carbon nanotube growth. I know the optics are nice,
but the cold wall reactors are kind of tough to deal with. We've had a lot of problems with them in the
past. … Cold wall reactors are pretty tricky compared to hot wall furnaces."

The current design ([DEC-301](../../../decisions/decisions.csv), [`design/growth/`](../../../design/growth/README.md))
is a cold-wall cell. An MTI tube furnace preheats the gas, and the tube ends 10 mm short of a 1 in. HeatWave
button heater. The heater sits under the coupon's quartz carrier in a water-cooled 4.5 in. CF six-way cross,
which has a purged side viewport, a top port and a gate valve for the robot. BYU's own recipe (Fe on Al₂O₃,
C₂H₄ and H₂, about 750 °C) runs in a hot-wall tube furnace.

This study (2026-12-15) used five Edison Scientific tasks and manual searches. Every claim below is tagged
**verified-full-text** (checked against the paper this session or in an earlier session's survey) or
**abstract-only**. Edison's readings that weren't checked are marked "Edison". The search log, access routes
and disagreements are in [`sources.md`](sources.md), and Edison's answers are in [`edison/`](edison/). No CAD,
BOM or decision record was changed.

## 1. Short answer

- **Rob's concern has a specific, documented cause, and the current cell has it.** The closest published
  match to our layout is Guzmán de Villoria et al. 2009. It used a cold-wall chamber, a 1 in. quartz tube
  furnace as a gas preheater, 1 nm Fe on 10 nm Al₂O₃ and atmospheric ethylene and hydrogen. Heating the
  substrate from below only "was found to result in sparse and unaligned CNT forests regardless of various
  pre-heater and heater temperature combinations attempted". A second heater above the substrate fixed that.
  Even then the cell needed a heater about 75 °C hotter than the tube furnace's zone and 65 % more ethylene,
  and it grew 0.9 mm in 30 min where the tube furnace grew 1 to 3 mm
  ([doi:10.1088/0957-4484/20/40/405611](https://doi.org/10.1088/0957-4484/20/40/405611), verified-full-text).
  Our cell heats the coupon from below only.
- **Cold walls are not inherently worse, but they need to be engineered for.** No paired study shows a cold-wall
  penalty in height, density, Raman G/D or reproducibility at matched conditions (Edison q1 found none, and
  neither did the manual search). Groups that built around cold walls grow millimeter forests. One decoupled
  cold-wall reactor even beat a single-zone tube on Raman quality for the same catalyst (I_G/I_D 2.3 against
  1.2, Meshot 2012, verified-full-text). In each case the reactor was designed around strong gas preheating
  and careful thermometry, or the feed contained acetylene.
- **The optics and the robot don't need cold walls.** Hot-wall tube furnaces have carried in-situ height
  imaging through a slot and a square quartz section (In 2011), an end window (Robofurnace, 2013), side windows
  and laser reflectivity, as well as robotic loading through a load lock (Robofurnace). Robofurnace's automation
  cut a tube furnace's run-to-run spread by half or more (verified-full-text).
- **Recommendation (section 5):** make a hot-wall tube with in-situ imaging and automated transfer (option C)
  the baseline for the first build, running BYU's recipe unchanged. Keep the cold-wall cell, upgraded to heat
  from both sides (option B), as a challenger that must match the hot-wall baseline in an extended POC-301
  before its parts are ordered. Ask Rob the questions in section 6 first.

## 2. Evidence for and against cold-wall growth of forests

### What cold-wall reactors have done

| Reactor | Result | Tag |
|---|---|---|
| Suspended Joule-heated Si platform with a hot gas pipe (Hart, van Laake and Slocum 2007, [doi:10.1002/smll.200600716](https://doi.org/10.1002/smll.200600716)) | millimeter monoliths at 1 atm; "a 20-fold increase in CNT growth rate by thermal pretreatment of the reactant mixture"; Edison reads the text as about 0.1 mm in 15 min without gas preheating and 1.5 mm with it, at 810 °C | abstract-only |
| SabreTube cold-wall with a 4 mm preheater pipe, less than 0.1 s residence (Meshot 2012 dissertation, ch. 5, reprinting [doi:10.1021/nn900446a](https://doi.org/10.1021/nn900446a)) | nearly 4 mm at substrate/preheat 825/1020 °C; I_G/I_D 2.3 against 1.2 for the same catalyst in a single-zone tube at 775 °C; chamber wall at or below 70 °C | verified-full-text ([survey note](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/f041611/simulation/cfd/literature/survey-reactor.md), lines 103 to 114) |
| Cold-wall chamber with a built-in mechanical probe (Dee et al. 2019, [doi:10.1021/acs.chemmater.8b03627](https://doi.org/10.1021/acs.chemmater.8b03627)) | forests grown against loads (about 1000 µm at 0.1 g, 80 µm at 10 g); side camera; ethylene with acetylene | verified-full-text |
| ARES, laser-heated 10 µm Si pillars (Nikolaev et al. 2016, [doi:10.1038/npjcompumats.2016.31](https://doi.org/10.1038/npjcompumats.2016.31)) | up to 100 experiments a day, closed loop, in-situ Raman; temperature to 10 to 20 °C | verified-full-text |
| IR-lamp rapid thermal CVD with a separate resistive preheater (Lee, Abdulhafez and Bedewy 2019, [doi:10.1021/acs.jpcc.9b07894](https://doi.org/10.1021/acs.jpcc.9b07894); Najaf Tomaraei et al. 2025, [doi:10.1021/acs.iecr.4c03787](https://doi.org/10.1021/acs.iecr.4c03787)) | Fe on Al₂O₃ with ethylene; catalyst formation, gas preheat and growth set independently | 2025: verified-full-text; 2019: abstract-only |
| Commercial showerhead tool, AIXTRON Black Magic (Moyer-Vanderburgh et al. 2022, [doi:10.1021/acsami.2c18396](https://doi.org/10.1021/acsami.2c18396)) | single-wall forests over 100 cm², up to 790 mbar, with acetylene and water | Edison |
| Low-pressure cold-wall with acetylene (Zhong et al. 2009, [doi:10.1021/jp905134b](https://doi.org/10.1021/jp905134b)) | tall forests; acetylene identified as the key precursor | abstract-only |

What the forest-scale reactors share (ARES, at the 10 µm scale, is a different case): the carbon arrives
already activated. Either a preheater runs at or above the growth temperature (775 to 820 °C in de Villoria's
cell, 900 to 1120 °C in Meshot's, 825 °C with 10.4 s residence in Lee's, Edison), or the feed contains
acetylene. The more careful ones also measure the substrate's own temperature rather than the heater's: a
thermocouple bonded under Hart's platform (Edison), and the Si Raman shift in ARES.

The cold-wall reactors offer things a tube does not: heating and cooling in seconds, gas and substrate
temperatures set separately, free optical access from the side and top, and room for a probe on the forest
during growth (Dee 2019). The last matters for SQ-05 (growth under load).

### Where cold-wall reactors fall short

- **Untreated gas grows poorly.** Preheating raised the growth rate 20-fold on a Joule-heated platform
  (Hart 2007, abstract-only). With growth at 620 °C, forests stayed very short below a 750 °C preheat and rose
  sharply above 800 °C (Lee 2019, Edison). With the substrate at 525 °C, crystalline walls needed a 900 to
  1000 °C preheat in a short-residence cold-wall pipe (Nessim et al. 2011,
  [doi:10.1016/j.carbon.2010.10.018](https://doi.org/10.1016/j.carbon.2010.10.018), Edison). The SabreTube
  preheater's gas "cools to ambient (room) temperature before entering the reaction chamber", so what matters
  is the stable species made upstream, not hot gas (Meshot 2012, verified-full-text).
- **Heating from one side failed, and recipes didn't transfer.** In the de Villoria cell (section 1), the
  temperature came from an IR reading of the bottom heater, which was "equated to the growth temperature". The
  authors put the extra 75 °C down to "thermal losses of the heating elements and substrate to the relatively
  large volume of the cold-wall growth chamber". Height was skewed toward the gas nozzle, and the paper
  concludes "thermal uniformity appears to be the critical parameter". The authors add that their tube recipe
  had years of tuning behind it and the cell's had not (verified-full-text). The same group
  later found its hot-wall batch forests longer than its cold-wall ones "although the same gas mixtures and
  temperatures are applied" (Guzmán de Villoria et al. 2011, [MIT DSpace](https://hdl.handle.net/1721.1/87560),
  verified-full-text).
- **The substrate temperature is hard to know and moves with the gas.** In a cold-wall reactor "a cold gas can
  actually cool the substrate when gas flow speed is high". In 2011 estimates that switching from nitrogen to
  hydrogen lowers the substrate temperature markedly, and notes that natural convection, a general CVD
  effect, thins deposits toward the center of a heated area (In 2011 thesis,
  [eScholarship](https://escholarship.org/uc/item/2ng22957), verified-full-text). Changing only the chip
  holder changed forest shape and gave dome-shaped forests with poor edges. The authors note a "lack of
  systematic studies" of uniformity, "especially for cold-walled reactors" (Najaf Tomaraei 2025,
  verified-full-text).
- **Fast heating changes the catalyst.** A cold-wall forest densified about half as fast early on as a hot-wall
  one that had a longer anneal, possibly from less complete Fe reduction (Bedewy et al. 2011,
  [doi:10.1021/nn203144f](https://doi.org/10.1021/nn203144f), abstract-only, Edison). One cold-wall group
  covers the catalyst with its probe during the anneal "to prevent excessive heat dissipation in the cold-wall
  system so that the catalyst particles properly form" (Dee 2019, verified-full-text).
- **Cold walls still need bake-outs.** Dee's cold-wall system is "baked out by heating the closed system to
  900 °C for 20 minutes to burn away carbon deposits" before each experiment (verified-full-text).

### Hot-wall furnaces have their own variability

- BYU's own tube-furnace process "is inconsistent, giving different growth lengths for each student and even
  for different samples for the same student". The tube is burned out in air after runs (BYU senior thesis
  2025, [thesis 1769](https://physics.byu.edu/docs/thesis/1769), verified-full-text).
- A manual tube furnace gave height and density coefficients of variation of 31 % and 63 % over 26 identical
  runs. Robofurnace's automated version of the same furnace type gave 15 % and 23 % (Oliver et al. 2013,
  [doi:10.1063/1.4826275](https://doi.org/10.1063/1.4826275), verified-full-text).
- Inserting the sample quickly with a magnetic transfer arm, and controlling moisture, raised height 21 % and
  cut the run-to-run variance by 76 % in a hot-wall furnace. The moisture came from polymer tubing, the gas
  supply and sample exchange (Li et al. 2016, [doi:10.1021/acs.jpcc.6b02878](https://doi.org/10.1021/acs.jpcc.6b02878),
  verified-full-text).
- Wall memory isn't unique to hot walls. In a multizone rapid thermal reactor with a lamp-heated growth zone,
  water outgassing from the reactor walls between runs changed yield tenfold (Najaf Tomaraei et al. 2024,
  [doi:10.1115/1.4063965](https://doi.org/10.1115/1.4063965), abstract-only).
- Hot walls crack the gas everywhere and coat the tube: In 2011 burned the tube out in air at 850 °C for
  10 min before every run (verified-full-text).

## 3. What Rob is likely remembering, and whether the current design addresses it

The numbers for the current design come from the coupled heat-flow model on this PR
([`simulation/coupled-cht/README.md`](../../../simulation/coupled-cht/README.md), commit 64f055d): BYU
recipe A, heater set to 950 °C, 1200 sccm, quartz carrier.

| Likely problem | Evidence | Current design | Addressed? |
|---|---|---|---|
| Short, sparse or poorly aligned forests from untreated gas | Hart 2007; Lee 2019; Nessim 2011; Meshot 2012 | MTI preheater at 750 °C with 0.88 s residence; the model puts 576 ppm acetylene at the catalyst with it on against 29 ppm off | **Partly.** 750 °C is below the preheats that worked (775 to 1120 °C), and residence falls short of REQ-302's 1 s (RISK-310). Untested (POC-301). |
| Coupon heated from one side in a cold box | de Villoria 2009 failed bottom-only and worked top-and-bottom | coupon on a quartz carrier over a 1 in. button; the cross is water-cooled. The model puts only 1.9 mL of the cell's 2.24 L of gas above 700 °C (preheater off) | **No.** This is the closest documented failure, and POC-301 stage B (a Joule-heated strip) would not catch it. |
| Substrate temperature unknown | de Villoria 2009; In 2011; Najaf Tomaraei 2025 | the model puts the coupon center 171 K below the heater, mostly across a 1.35 mm gas pocket under the carrier | **Partly.** The offset comes from the model alone; a calibration on a dummy coupon would measure it (section 5). |
| Uneven temperature across the sample | de Villoria 2009; Najaf Tomaraei 2025 | a 20 mm coupon spans 60 K; the 15 mm coupon (DEC-201) spans 12.1 K and a 10 mm one 7.5 K; a 10 to 12 mm catalyst square is the safe reading | **Partly, on paper.** The smaller coupon follows the model; nothing has been measured. |
| Tube-furnace recipe needs re-tuning | de Villoria 2009 (+75 °C, 65 % more ethylene) and 2011 | POC-301 compares against the hot-wall reference with pass limits (±25 % height, ±20 % G/D) | **Planned.** POC-301 hasn't run yet. |
| Gas switching and flow cool the substrate | In 2011 | heater under closed-loop control; the preheater changes the coupon's spread by only 1.7 K | **Partly.** Transients at the H₂ and C₂H₄ switches are not modeled. |
| Different catalyst formation from fast heating | Bedewy 2011; Dee 2019 | anneal recipe copied from the hot-wall process | **Open.** Match the anneal's time at temperature as well as its setpoint. |
| Carbon on windows, heater and walls | Dee 2019; In 2011 | purge ring behind each window, transmission logged every run, air bake, spare viewport (RISK-303, RISK-401); viewport glass at 7.9 MPa against a 4 to 6 MPa allowable, hence sapphire | **Partly.** No published lifetime for a purged window in forest growth; the only purge shown to keep deposits off is on X-ray windows (Landois et al. 2015, Edison). Whether the button heater tolerates an air bake is unknown. |
| Heater or seal failure in hot H₂ and hydrocarbon | not in the papers read | heater life in H₂ is POC-302; with the preheater on, inlet seals reach up to 299 °C (coupling) and 240 °C (KF40 ring) against FKM's 204 °C (RISK-312) | **Not yet.** Both are open in the design. |
| Run-to-run scatter | Oliver 2013; Li 2016; BYU thesis 1769 | hygrometer, purge to 10 ppm O₂ in 3 min, rate-of-rise leak checks (REQ-306), gate valve | **Partly.** These controls help either reactor type, so they don't favor the cell. |

## 4. Architecture options

| | A. Cell as drawn | B. Cell heated from both sides | C. Hot-wall tube, imaging, automated transfer | D. Vertical hot-wall tube, cold top window |
|---|---|---|---|---|
| What it is | DEC-301: preheater, 1 in. button under a quartz carrier, water-cooled CF cross, purged windows | A plus a second heater or a heated quartz or SiC lid over the coupon, with a slot for the camera (de Villoria's fix) | coupon on a quartz boat at the center of a tube furnace; load lock and transfer rod at the cold end; camera through a slot and a polished square quartz section (In 2011) or along the axis through a purged end window (Robofurnace); optional moving furnace; the MTI furnace upstream as a second zone | split tube furnace stood upright; coupon raised into the hot zone on a pedestal from below; camera through a slot; cold, purged top window or port for optics or a probe |
| Growth quality against BYU's recipe | unproven; the closest copy failed bottom-only | better odds than A; still needs re-tuning (0.9 against 1 to 3 mm in de Villoria) | same reactor type as BYU's recipe; automation cut the spread by half or more (Robofurnace) | likely close to C; no forest precedent found |
| Uniformity over a 15 mm coupon | modeled 12.1 K across the coupon, 171 K below the heater, cold gas above it; unmeasured | vertical gradient reduced; lateral unmodeled | tube zones hold about ±5 °C over 20 cm (Munro 2008 thesis, Edison); slot and square section didn't change growth (In 2011) | as C if the hot zone is long; open top costs some uniformity; unmodeled |
| Optical access | best: side windows level with the coupon, top port, purge rings | side view through a slot; top-down only through the lid's hole | side view at 1 Hz (In) or axial view at 2 Hz, 635 mm working distance, 20 µm resolution (Robofurnace); wall carbon adds noise, so bake every run; top-down optics and probing awkward | side view through a slot; top-down Raman or a probe on the forest through the cold window; window fouling untested |
| Robot loading | gate valve; short reach | as A, with a lid to clear | robot hands the coupon to a boat at the cold end; 10-boat magazine and 15 min load and unload in Robofurnace; magnetic arm in Li 2016 | bottom-loading elevator; custom |
| Cycle time | about 10 min to temperature at the model's 100 °C/min ramp, and fast cooling; bake schedule unknown (Dee bakes 20 min per run) | close to A | 140 min to cool with the furnace in place; 2.7 min to 100 °C with a moving furnace and fan; 10 to 30 min bake per run | fast cool by lowering the coupon; bake needed |
| Reactor-specific cost | reaction cell $11,139 to $15,057 and preheater $4,020 to $4,170 (sums of the growth BOM's lines) | A plus a second heater of the G11 class ($2,000 to $5,000) and a custom lid | removes the reaction cell group; adds a slotted or square-section tube, load lock, transfer arm and optional rail (not priced) | furnace, elevator and top flange, all custom and unpriced |
| Main risk | growth falls short of the hot-wall reference; heater life in H₂; seal temperatures | hot parts close to windows and seals | tube and window fouling; less room for a probe and top-down Raman (SQ-05) | no precedent; buoyant flow in a vertical hot tube |

The reaction cell and preheater groups are about $15,000 to $19,000 of the growth BOM's $51,662 to $66,066
([`bom/cost.md`](../../../bom/cost.md)). Gas handling, exhaust, controls and the frame serve any of the four
options, so the choice moves roughly a quarter of the subsystem's cost.

## 5. Recommendation

1. **Baseline: option C.** It runs the recipe Rob's group already uses, in the reactor type they trust. Its
   in-situ imaging and robot loading have direct precedents (Robofurnace, In 2011, Li 2016), and its known
   problems (fouling, wall moisture, run-to-run scatter) are the ones SQ-08 sets out to measure. The current
   preheater furnace can become its second zone, which keeps a gas-preheat knob in an all-hot environment. That
   separation is partial: "due to heat conduction and convection, it was not possible to totally dissociate the
   gas preheat from the substrate heating" (Nessim 2009 thesis, p. 253, verified-full-text in the
   [survey note](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/f041611/simulation/cfd/literature/survey-reactor.md),
   lines 169 and 170).
2. **Challenger: option B.** If the cold-wall cell stays, it should heat the coupon from above as well
   as below. Expect its heater setpoint, ethylene flow and preheat temperature to differ from the tube recipe.
3. **Extend POC-301 before anything for the cell is ordered** (it already gates G10 to G23 and G35):
   - add a stage with the cell's own heating layout: a coupon on a quartz carrier over a radiant heater, run
     bottom-only and then with a top shield or second heater. Stage B's Joule-heated strip is closer to Hart's
     platform, which worked, than to our cell;
   - sweep the preheat at 750, 850 and 950 °C;
   - measure the coupon's top-surface temperature against the heater thermocouple on a dummy coupon, with
     cemented thermocouples at the center and one corner;
   - keep the hot-wall reference runs as the yardstick, with POC-301's pass limits.
4. **Run POC-IS-01 in Rob's tube furnace now.** It is already planned for an existing furnace. A camera through
   the tube end or a slot gives the hot-wall in-situ baseline, the fouling rate and the height precision. That
   answers the optical half of the question without buying anything.
5. **Keep option D as a note for SQ-05** (growth under load). If a probe has to touch the growing forest, a
   cold top window on a hot zone is the only option here that allows it without a cold-wall growth zone. No CNT
   precedent was found, so it would need its own proof of concept.
6. **Decision rule for Rob and Sterling:** if the upgraded cell meets POC-301's limits against the hot-wall
   reference, keep the cell for its speed and access. If not, build option C and drop the cell's long-lead
   parts. Either way, record the result in DEC-301. This study changes no decision record.

## 6. Questions for Rob

1. Which cold-wall systems has your group used: home-built or commercial, roughly when, and which heater
   (resistive stage, button, lamp, laser, Joule-heated strip)? Was the sample heated from below only?
2. Did they have a gas preheater, and at what temperature and flow?
3. What went wrong? For example short or sparse forests, poor alignment, no growth, different results from the
   tube furnace at the same setpoint, uneven growth across the sample, run-to-run scatter, soot, window
   fogging, heater or thermocouple failures, leaks or cracked windows.
4. How did you measure the substrate temperature, and how far was it from the setpoint?
5. Did you carry the tube-furnace recipe over unchanged, and what had to change (temperature, ethylene,
   hydrogen, water, pressure)?
6. How much do your hot-wall heights vary now, run to run and between people, and what do you do between runs
   (air burn-out, tube swaps)?
7. Would a tube furnace with a camera looking through a slot or the tube end, and a robot loading coupons
   through a load lock, do what you want from in-situ imaging?
8. Which in-situ measurements matter most to you beyond height: Raman, mass, or a probe on the forest during
   growth (SQ-05)? From which direction would a probe have to come?
9. Can POC-IS-01 and POC-301 stage A run in your furnace, and what are its heated length and tube diameter?
   Could it take a slot or a square quartz section?

## 7. Files

| File | What it holds |
|---|---|
| [`sources.md`](sources.md) | search log, access route and tag for every paper, disagreements |
| [`worklog.md`](worklog.md) | what was done when, tool versions, commits |
| [`edison/queries.md`](edison/queries.md), [`edison/task-ids.json`](edison/task-ids.json) | the five queries and task ids |
| `edison/<label>-<task id>/answer.md` | each task's answer with its references, as returned (unverified) |
| `edison/<label>-<task id>/files/` | Edison's summary table for each task |
| `edison/<label>-<task id>/trajectory-steps.json` | every step of the trajectory (tool calls, searches, the agent's text, and which papers and pages each result came from), without the papers' text |
| `edison/<label>-<task id>/withheld.json` | the raw agent-state dumps and PaperQA pickles left out of this public repo (verbatim paper text, page images, e-mail addresses, files over 100 MB), with size and sha256; they can be fetched again from Edison by task id |
| [`edison/edison_tasks.py`](edison/edison_tasks.py) | submit, wait, fetch, scrub, withhold and scan |
