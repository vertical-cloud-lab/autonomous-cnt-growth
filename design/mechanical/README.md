# Mechanical testing module

**Status (2026-12-09, round 3):** concept modeled and self-checked: 16 model checks pass, and three
planted faults fail as they should. The BOM is priced at **$18,574 to $27,636** across 47 lines,
with 20 prices read from vendor pages and the rest estimated. Three proof-of-concept plans are
written; none has been run. Nothing here has been accepted by Rob or Sterling yet: every science
question, number and decision is `agent-proposed`.

**Revision:** A (not released). Work for issue 21 (task 5 of the issue 9 kickoff), pull request 29.

![Overview: in-situ probe on the reactor's end cap, at-line station beside it](cad/out/overview.png)

The animation shows the forest growing against the in-situ punch while the reeds vibrate, then the
at-line station compressing, cycling and parking, then the robot carrier sliding out. It is a
render, not a photo, and the design is preliminary, so the video is
[on YouTube, unlisted](https://www.youtube.com/watch?v=zhsnmFVwyRw). The same clip is also
[`cad/out/animation.mp4`](cad/out/animation.mp4) and [`cad/out/animation.gif`](cad/out/animation.gif).

## 1. Where it stands

| Round | Date | What changed | Checks |
|---|---|---|---|
| 0 | 2026-12-09 | Sizing estimates ([`calc/sizing.py`](calc/sizing.py)), five candidate questions, 13 requirements, 18 risks | trace check: 0 errors |
| 1 | 2026-12-09 | CAD of both stations (50 parts), renders and animation | 16 model checks pass; each of 3 planted faults fails its check |
| 2 | 2026-12-09 | Vendor lookups moved the probe to KF40 and limited it to near-atmospheric growth. Also added: commercial survey, POC plans, BOM, design-for-X review, specimen prep, literature review (61 DOIs), decision log, outreach drafts | model checks, BOM check and trace check all pass |
| 3 | 2026-12-09 | Literature values put into the sizing inputs (softest forests now 5 kPa at buckling onset); in-situ cell changed to 1 N with an overload cartridge so REQ-501 is met on paper (DEC-512) | all checks pass |

Work log: [`worklog.md`](worklog.md). Decisions: [`decisions.csv`](../../decisions/decisions.csv) (DEC-501 to DEC-512).

## 2. Short answers

1. **What only this instrument can measure.** It measures a forest's mechanical response at
   growth temperature in the growth gas, while the forest grows and while it is infiltrated. It
   then tests the same forest minutes later at a cool station, and both results go into the
   recipe's log. Five candidate questions are in
   [`requirements/questions.yaml`](../../requirements/questions.yaml). Each one is checked against
   commercial instruments (table below), and Rob decides which pass his test.
2. **Commercial instruments.** None of the indenters, DMAs or TMAs found is rated for ethylene, so
   none can sit inside the growth gas. The closest geometry is a TMA pushrod: the Netzsch TMA 512
   takes up to 100 % hydrogen and does penetration and three-point bending, but lists no
   hydrocarbons. Beside the reactor, a KLA G200X-class indenter or a TA DMA 850 could do most of
   the at-line tests. NSF award records put the price at $150k to $455k. None of these instruments
   advertises a robot-loading port or an external control API. Details are in
   [`commercial-survey.md`](commercial-survey.md).
3. **Precedent.** Dee et al. (2019, [10.1021/acs.chemmater.8b03627](https://doi.org/10.1021/acs.chemmater.8b03627))
   held 0.1 to 10 g on growing forests with a quartz rod, a load cell and a voice coil in a
   cold-wall reactor. Growth was unchanged below 0.7 g; from 8.7 kPa up, the forests densified or
   tangled. Hart and Slocum (2006, [10.1021/nl0524041](https://doi.org/10.1021/nl0524041)) grew
   forests under dead weights. Three things were not found anywhere:
   - indenting a growing forest with a tip smaller than the forest;
   - measuring stiffness or damping during growth;
   - continuing a measurement through infiltration.

   The search was manual only. Edison returned 403, and Google Scholar and patents are not yet
   searched. See [`literature/review.md`](literature/review.md).
4. **Brian's indentation and custom tips.**
   - At-line: interchangeable punches of 0.1 to 2 mm, square punches, a wedge or needle for
     penetration ("piercing the forest"), and a sphere (REQ-504).
   - In situ: alumina tips on the quartz pushrod. They pierce the forest at fresh spots during growth
     (SQ-52), and touch it lightly enough not to disturb growth, below Dee's threshold.
5. **Rob's oscillatory loading.**
   - At-line: a preloaded piezo superposes 0.1 to 15 um at 0.1 to 100 Hz on a static load, for
     10^4 cycles or more (REQ-506).
   - In situ: the oscillation is a foil reed vibrating in the hot zone, read without contact through
     a furnace port, next to a reference reed with no catalyst (REQ-508).
6. **Rob's foil bending.** Sizing says an un-infiltrated forest adds little bending stiffness to a
   25 um foil. It can be resolved only if the forest's in-plane modulus is above about 0.05 MPa
   (0.5 mm forest). Infiltrated forests are easy to resolve.

   So:
   - the design uses four-point bending, with three-point as a setting (DEC-505);
   - the rollers touch bare foil only;
   - every strip is measured bare and then coated (DEC-507), because stiffness scales with the cube
     of foil thickness.

   POC-503 tests this on the bench before anything is built for it.
7. **Infiltrated versus un-infiltrated.** At buckling onset (5 kPa to 5 MPa, from the literature's
   moduli and onset strains), a 0.1 to 2 mm punch on an un-infiltrated forest needs 0.04 mN to 16 N.
   So the softest forests need punches of 0.5 mm or more to reach 20 times the 1 N cell's noise, and
   the stiffest need the 10 N cell. A long-infiltrated forest needs the 10 N cell and 0.1 to 0.25 mm
   punches ([`calc/out/flat_punch_forces.png`](calc/out/flat_punch_forces.png)). The literature spans 20 MPa to 20 GPa for BYU
   carbon-infiltrated forests, so the frame must stay stiff across about 100 N/m to 2 MN/m of
   contact stiffness. Infiltration also changes the substrate: the process carburizes 316L.
8. **Cost.** Parts cost $18.6k to $27.6k. Of that, $11.4k to $11.7k is the at-line station, which
   is the part a commercial indenter would replace, and $4.8k to $11.0k is the in-situ probe. A
   commercial nanoindenter alone costs $185k to $455k.
9. **Before building**, three proof-of-concept tests ([`poc/`](poc/README.md)):
   - POC-501 indents forests Rob's group already grows, on a borrowed or rented indenter.
   - POC-502 heats a quartz pushrod in an existing furnace: argon first, growth gas only under an
     approved SOP.
   - POC-503 runs paired foil bending and reed tests.

   The pass criteria are written down before any data is taken.

### Rob's test, question by question

| Question (candidate) | What only this instrument gives | Commercial check | Precedent |
|---|---|---|---|
| SQ-51 Growth under load: how stress during growth changes rate, termination, density and alignment | A force-controlled punch in the growth zone, at temperature, in the growth gas, logged with the recipe | No CVD system senses force; hot indenters and TMAs run in vacuum or inert gas | **Dee et al. 2019 did this** (whole forest, constant load, cold wall). New here would be a local tip in a hot-wall tube, and its link to SQ-52 |
| SQ-52 Stiffness and penetration resistance through the height, from nucleation to termination, on one forest at temperature | Repeated shallow indents and full-depth penetration on fresh spots of the same substrate, without cooling | Commercial indenters test only cooled, removed forests | None found |
| SQ-53 Which growth conditions set modulus, buckling, recovery, dissipation and fatigue, and steering toward a target | Every forest is tested the same way within minutes of growth in dry gas, and the next recipe is chosen from the result | CVD plus a nanoindenter works only by hand, a few forests a day, with air exposure | Closed-loop CNT growth exists: ARES learned to grow single-walled CNTs at target growth rates (Nikolaev et al. 2016, [10.1038/npjcompumats.2016.31](https://doi.org/10.1038/npjcompumats.2016.31)); Futaba's group decides mid-growth from height curves; the Missouri group uses images and simulation. None has a mechanical channel |
| SQ-54 Stiffness rising during infiltration, and stopping at a target | Reed resonance and bending read every few seconds through growth and infiltration | No CVD system or DMA reads stiffness in the growth gas | None found |
| SQ-55 Lateral coupling (in-plane stiffness) and how it develops | Foil bending at-line plus the same reed read during growth | A DMA can bend a forest on foil after cooling and handling | None found that separates the layer |

### National priorities (OSTP/OMB M-26-16, [`reference/policy/`](../../reference/policy/README.md))

- **p. 6, Integration of AI with Scientific Instrumentation:** "proposing investments in robotics,
  automated laboratories, modernization of user facilities to operate within closed-loop AI
  scientific workflows". The memo also asks to "drive the redesign of these instruments with open
  interfaces, standardized data formats, and cross-vendor interoperability". In this module, that
  is:
  - the robot-loaded at-line station (REQ-510);
  - the closed loop of SQ-53;
  - REQ-511: every channel is driven by the instrument's own code through a documented interface,
    raw data included. This is why no part of the measurement depends on a vendor's program.
- **pp. 3 to 4, Engineering Sciences:** "the thermal, fluid, and mechanical sciences, including solid
  mechanics and the mechanics of materials". **p. 3, Chemistry and Materials Science:** "the
  structure, properties, synthesis, and characterization of materials". These are SQ-51 to SQ-55,
  which link synthesis conditions to mechanical properties.
- The memo's mid-scale instrumentation passage (p. 6) concerns the whole instrument's budget, so it
  is left to the proposal.

## 3. What already exists

From [`commercial-survey.md`](commercial-survey.md) (52 sources, each marked unconfirmed or
search-snippet where it was not read on the maker's page):

| Option | Fits | Lacks for this module | Price band |
|---|---|---|---|
| KLA G200X (XP head, High Load option) | 500 mN (10 N with High Load), 1.5 mm travel, CSM | Air at room temperature, or a heated stage; no growth gas, no external API found | $184,871 (NSF award, 2009) |
| Bruker Hysitron TI 980 with the xSol stage | nanoDMA, 800 C in purge gas | 500 um stroke at most (short for 1 to 3 mm forests); no hydrocarbon | $400,455 and $454,179 (NSF awards, 2017) |
| TA Instruments DMA 850 | 0.1 mN to 18 N, 3-point bending over 5 to 50 mm spans, 0.001 to 200 Hz, open JSON data path | Not a growth environment | Q800 at $149,940 (NSF award, 2014) |
| Netzsch TMA 512 Hyperion with H2Secure | Pushrod penetration and bending, 1 mN to 4 N, up to 100 % hydrogen | No hydrocarbon rating; ±2.5 mm travel | Not public (question drafted) |
| FemtoTools FT-I04 and FT-S probes | 500 pN to 2 N, MEMS probes sold separately (about $3,500 each) | Room temperature or 400 C module; no growth gas | Not public |
| Hot vacuum indenters (Micro Materials NanoTest Xtreme, Anton Paar UNHT3 HTV, Bruker PI 89, Alemnis) | 800 to 1000 C | Vacuum or inert only; short strokes | Not public |
| Custom: Dee et al. 2019 reactor probe | Growth under a controlled load | Whole-forest constant load; no indentation or dynamic measurement | Research hardware |

Nearest access for POC-501: the University of Utah Nanofab's TI Premier, at $64.68/h for
off-campus academics. Its page lists a maximum load of about 100 uN, which is too low, so ask
before booking ([draft](../../outreach/mechanical/utah-nanofab-indentation-access.txt)). No public
record of a BYU nanoindenter was found; ask Rob and Brian
([draft](../../outreach/mechanical/rob-brian-poc-samples-and-instruments.txt)).

## 4. The concept

Two stations (DEC-502), modeled in [`cad/model.py`](cad/model.py):

**In-situ probe** (DEC-503, DEC-504, DEC-513). It hangs from the KF40 port of the reactor's downstream
end cap; its load cell sits in a KF50 tee (Lesker QF50-200-T) between KF50-to-KF40 reducers.
- **Actuation.** A Thorlabs DRV225 actuator outside the gas pushes the shaft of an Accu-Glass
  PHTL-K40-1 bellows feedthrough.
- **Load cell.** A 1 N load cell sits inside the gas envelope at the cold end, 190 mm beyond the
  furnace. Because the cell is inside the bellows, the bellows' spring and pressure loads stay out of
  the measurement. A spring cartridge preloaded to about 1.2 N protects the cell from the actuator
  (DEC-512).
- **Pushrod and drift compensation.** A fused-quartz pushrod runs inside a fused-quartz reference
  sheath. The sheath carries the sample cup, so the punch is read relative to the substrate, as in
  a dilatometer. That cancels most of the rod's thermal growth. Dee et al. measured 0.08 um/s drift
  against 0.19 to 0.25 um/s growth with a single rod.
- **Hot zone.** A radiation shield and a spool and spider in the cap bore hold the sheath. Foil
  reeds (active and reference) on an alumina clamp sit beside the substrate and are read through a
  furnace port.
- **Pressure limit.** The bellows is rated for 22 N axial, so the probe is limited to
  near-atmospheric growth (80 kPa or more inside). Near vacuum the pressure load would be about
  119 N.

![In-situ probe, hot end](cad/out/insitu_hot_end.png)
![In-situ probe, cold end](cad/out/insitu_cold_end.png)

**At-line station** (DEC-508). It sits on a 300 mm breadboard beside the reactor.
- **Motion and force.** A Thorlabs MTS25/M-Z8 stage drives the punch. The load cells are 1 N and
  10 N (Transducer Techniques GSO-100, GSO-1K), and a PAS005 piezo provides cycling.
- **Imaging and displacement.** A side camera (CS165MU/M with an Edmund 63-729 telecentric lens and
  backlight) images the forest sidewall during compression. A laser displacement sensor reads the
  punch.
- **Specimens.** The robot places specimen carriers on a kinematic base. A four-point bend fixture
  takes the foil strips.

![At-line station](cad/out/atline_station.png)

The commercial fallbacks it would replace, the KLA G200X (M90) and the TA DMA 850 (M91), both at qty 0 and
reconstructed from the makers' renders and video, are drawn beside it to scale (a size comparison, not a
layout; loading either by robot is conflict 2 in [`docs/overview.md`](../../docs/overview.md), section 7a):

![The custom at-line station beside the G200X and DMA 850 options, to scale](cad/out/atline_options.png)

Specimens ([`specimen-prep.md`](specimen-prep.md), DEC-510):
- Each specimen is grown to its final shape from patterned catalyst, so nothing is cut.
- Foil strips and reeds are measured bare and then coated.
- The foil gets a diffusion barrier on both sides to limit curl and carburization.
- Infiltrated and un-infiltrated specimens come from the same run.
- Specimens move to test in dry inert gas within 10 min (REQ-512).

[`dfx-review.md`](dfx-review.md) covers the design-for-X review: safety, in-situ sensing, automation,
manufacture, assembly, test, service and cost. Three hazards are level II and need a what-if
analysis and a person's review before any gas is turned on:
- RISK-501, a flammable gas leak through the probe;
- RISK-502, air entering through a failed bellows;
- RISK-503, ignition at the load cell in the gas envelope.

## 5. Requirements and how the concept meets them

13 requirements in [`requirements/requirements.yaml`](../../requirements/requirements.yaml), traced in
[`requirements/trace.md`](../../requirements/trace.md) (0 errors). Every number is `agent-proposed`.

| Requirement | Met by | Verified by | Status |
|---|---|---|---|
| REQ-501 in-situ force 0.1 mN to 1 N, 0.05 mN resolution, at temperature in the growth gas | 1 N cell in the gas envelope at the cold end with an overload cartridge (DEC-512), quartz pushrod | POC-502 | met on paper (noise about 0.05 mN, sizing estimate); the cartridge is not modeled yet |
| REQ-502 in-situ stroke of 5 mm or more, 0.1 um steps, position to 1 um | DRV225 (25 mm, 2.4 nm microstep) and PHTL-K40-1 (25.4 mm) | CAD check (stroke); POC-502 | modeled |
| REQ-503 drift under 1 um/min | quartz reference sheath (differential) | POC-502 | open |
| REQ-504 interchangeable tips; 4 spots per substrate in situ | carbide (at-line) and alumina (in situ) tips | inspection | in-situ multi-spot not yet modeled (needs a lateral move) |
| REQ-505 at-line 0.05 mN to 10 N in two ranges, 5 mm or more at 0.2 um | MTS25/M-Z8, GSO-100, GSO-1K, LabJack T7-PRO | POC-501 | modeled |
| REQ-506 oscillation 0.1 to 15 um at 0.1 to 100 Hz, 10^4 cycles | PAS005 piezo, KPC101 | POC-501 | modeled |
| REQ-507 four-point and three-point bending of 25 and 50 um foil, bare-foil contact | bend fixture, 2 mm rollers | POC-503 | modeled |
| REQ-508 reed resonance to 1e-4 every 10 s in the hot zone | foil reeds, port readout (M36, M37 to source) | POC-503; CAD line-of-sight check | readout not chosen |
| REQ-509 side imaging at 5 um/pixel or finer, 30 frames/s | CS165MU/M and a telecentric lens | CAD line-of-sight check | modeled |
| REQ-510 robot-placed carriers on a kinematic mount repeating to 10 um | KB25/M base, carriers | CAD robot-corridor check | modeled |
| REQ-511 every channel on a documented interface, raw data | Thorlabs Kinesis, LabJack, camera SDK, sensor interface | review | modeled; commercial fallback fails this unless the vendor answers yes |
| REQ-512 growth to test in dry inert gas within 10 min | transfer path (robot and growth children) | test | open |
| REQ-513 leak-tight over 10^4 strokes; hardware overload stop | bellows feedthrough; hardwired overload trip | POC-502 leak test | open |

### Measured versus assumed (the model's dimensions)

| Kind | Dimensions |
|---|---|
| Measured | none yet |
| Maker's STEP (rev B; every axis within 2 %, [`cad/out/library_fidelity.md`](cad/out/library_fidelity.md)) | bellows push-pull feedthrough (Accu-Glass 112056, PHTL-K40-1), the KF40 9-pin and thermocouple feedthroughs (100201, 100791), actuator (Thorlabs DRV225), Z stage (MTS25/M-Z8), piezo (PAS005), kinematic base (KB25/M), breadboard (MB3060/M, 600 x 300 mm, for the 490 mm optical axis), bumper feet (AV4/M), camera (CS165MU/M), LED and collimator (M530L4, SM2F32-A), telecentric lens (Edmund 63-729), displacement sensor (Panasonic HL-G103-S-J) |
| Maker's page, drawing or standard | KF40 and KF50 flanges (ISO 2861); KF50 tee that holds the load cell (Lesker QF50-200-T: center to face 70.10 mm from the product page, wall and flange medium confidence; Lesker's STEP needs a login); KF50-to-KF40 reducers (QF50XQF40); thermocouple (Omega KMQIN-062U-24, 24 in.: sheath 1.575 x 609.6 mm from the product page, molded plug an envelope, low confidence); load cell (Transducer Techniques GSO-100 drawing); PEEK 9D cable (Accu-Glass 100330 drawing, corner chamfers assumed); pushrod diameter (bought rod) |
| Envelope, unconfirmed (replace with the maker's STEP or drawing) | return spring (McMaster 1986K22: OD, ID, free and solid lengths from a search listing, because the page did not render; confirm them); McMaster and Thorlabs screws (sizes from the makers' tables) |
| Model check | probe reach: the load cell travels 13.5 mm inside the tee's branch with 2.5 mm clearance at both ends, 8.5 mm past the working start (REQ-502); the DRV225's ball meets the push pad at 17 mm extension (agent-proposed) |
| Placeholder from other modules | reactor tube, furnace, end cap and the reed view port (growth and in-situ children) |
| Agent-proposed | sheath and cup, spider, radiation shield, substrate and forest sizes, tips, clearance limits, column, carrier, riser |

Rev B (fidelity task 5, 2026-12-10) compares 14 parts against the maker's STEP from
`cad/vendor-cache/` (cached, not committed); the other 22 library parts have no vendor CAD, and each
one's `part.yaml` records the drawing or page it follows and the confidence of each feature. Lesker's
and McMaster's files need a sign-in or do not reach the runner; see
[`cad/library/MANUAL_DOWNLOADS.md`](../../cad/library/MANUAL_DOWNLOADS.md).

## 6. Phased plan

| Phase | When | Work | Go / no-go | Commercial fallback |
|---|---|---|---|---|
| 0 | December 2026 to January 2027 (before the proposal) | POC-501 on Rob's forests, on a borrowed or rented indenter, plus the same tests on the bench rig if time allows | Go if the force at 10 % strain is at least 20 times the noise on un-infiltrated forests, and two growth conditions differ by at least 3 times the spot scatter | If the bench rig cannot resolve un-infiltrated forests: put a commercial at-line indenter (BOM M90) in the budget, or test only infiltrated forests at-line |
| 1 | Award year 1 | Build the at-line station; POC-503 (foil bending and reed at room temperature, then hot in argon) | Go on the reed if repeat readings reach 1e-4 and the mass-loading shift matches the model within 20 %; go on bending if an infiltrated forest's stiffness is at least 3 times the paired scatter | Drop the reed; keep at-line bending, or a DMA (M91) for foil bending |
| 2 | Award year 1 to 2 | POC-502: hot pushrod in an existing furnace, argon first, growth gas only under an approved SOP | Go if drift is under 1 um/min, noise under 0.05 mN, the load cell stays under 50 C, and leakage is under 1e-8 mbar L/s after 1000 strokes | Drop the in-situ probe: SQ-51 and SQ-52 go, the at-line station and the reed remain. A hydrogen-rated TMA (M92) can test post-growth annealing |
| 3 | Award year 2 | Integrate with the growth reactor, the robot and the closed loop (SQ-53) | Every channel is driven from the instrument's code on simulated devices first (instrument-control skill) | none |

## 7. BOM

[`bom.csv`](bom.csv) is in DAL's LPBF format, one line per part with the vendor, part number,
link, price basis and lead time. [`bom-summary.md`](bom-summary.md) is generated by `bom_check.py`
and reports 0 errors.

| Subsystem | Low (USD) | High (USD) |
|---|---|---|
| at-line station | 11,449 | 11,671 |
| in-situ probe | 4,805 | 10,995 |
| shared (DAQ, calibration, shop time) | 2,290 | 4,850 |
| specimens | 30 | 120 |
| **Total** | **18,574** | **27,636** |

Price basis: 20 fetched from vendor pages, 24 estimates (mostly McMaster-Carr lines, whose prices
the runner cannot read), 1 search snippet, and 2 unpriced (M32, M92). Vendors: McMaster-Carr 17
lines, Thorlabs 14, DigiKey 2. The exceptions, with reasons in DEC-509: Transducer Techniques,
Accu-Glass, Edmund Optics, Omega and a glassblower.

The commercial options are qty 0, so they are not in the total:
- nanoindenter (M90): $185k to $455k;
- DMA (M91): $100k to $160k;
- hydrogen TMA (M92): price not public.

Change log:
- 2026-12-09: first priced BOM.
- 2026-12-09: KF40 feedthroughs replaced the KF25 placeholders (M20, M23, M27).

## 8. Vendor parts behind the model

| CAD part | BOM line | Part |
|---|---|---|
| probe_bellows, probe_shaft | M20 | Accu-Glass PHTL-K40-1 (112056) |
| probe_feedthrough | M23 | Accu-Glass 9D-K40 (100201) |
| probe_kf_tee | M27 | Kurt J. Lesker QF50-200-T (KF50 tee holding the load cell) |
| probe_reducer_reactor, probe_reducer_bellows, probe_reducer_branch | M27b | Kurt J. Lesker QF50XQF40 (KF50 to KF40) |
| probe_stage | M21 | Thorlabs DRV225 |
| probe_load_cell | M02 | Transducer Techniques GSO-100 (1 N), with the M42 overload cartridge (its 5 mm nose bears on the cell's inner block inside the U-notch) |
| probe_thermocouple | M26 | Omega KMQIN-062U-24 (bent at 5 x D, first bend 15 mm from the junction) |
| probe_tc_jack, probe_tc_leads | M26b | Omega SMPW-K-F jack mated in the tee, and its two leads to the PEEK ribbon (M23b) |
| probe_pushrod | M24 | McMaster-Carr 1357T137 fused quartz rod (12 in.; the probe needs 579 mm, RISK-522) |
| probe_sheath | M30 | custom glasswork (14/10 mm tube and cup) |
| atline_z_stage, atline_carriage | M01 | Thorlabs MTS25/M-Z8 |
| atline_load_cell_1n | M02 | Transducer Techniques GSO-100 |
| atline_piezo | M06 | Thorlabs PAS005 |
| atline_laser_sensor | M05 | Panasonic HL-G103-S-J (DigiKey 1110-1751-ND) |
| atline_camera, atline_lens, atline_backlight | M08, M09, M10 | Thorlabs CS165MU/M, Edmund 63-729, Thorlabs M530L4 |
| kinematic_base | M16 | Thorlabs KB25/M |
| atline_base, iso_feet | M11, M17 | Thorlabs MB3060/M, AV4/M |

The full list is in [`cad/out/parts.txt`](cad/out/parts.txt) and the `cad_part` column of the BOM.

## 9. Open questions for Rob

1. Which of SQ-51 to SQ-55 pass your test? SQ-51 has precedent (Dee et al. 2019), so it is the
   weakest unless the local tip and the hot-wall tube matter to you.
2. Hot-wall tube or cold-wall stage? The probe assumes the growth module's hot-wall tube, with access
   through the end cap.
3. Should the in-situ probe measure without disturbing growth, staying below about 8.7 kPa over the
   contact as Dee et al. found? Or should it perturb on purpose, to study growth under load?
4. What heights, densities and recipes does your group grow now? Do you have forests from two
   conditions, and infiltrated ones, that POC-501 could test in December?
5. Is in-situ infiltration part of the test sequence? It sets the tip and frame stiffness, which spans
   about 100 N/m to 2 MN/m.
6. Which stainless foil (304 or 316L, 25 or 50 um), and is a near-atmospheric-only probe acceptable?
7. Is there a nanoindenter or microforce tester at BYU you or Brian use?
8. Should the at-line station be custom (about $12k) or a commercial indenter in the budget
   ($185k to $455k)?

## How to regenerate

```bash
export PIP_TIMEOUT=600 PIP_RETRIES=2
python3.12 -m venv /tmp/cadvenv
/tmp/cadvenv/bin/pip install "cadquery==2.8.0" pyvista pillow imageio imageio-ffmpeg matplotlib
/tmp/cadvenv/bin/python design/mechanical/calc/sizing.py
xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python design/mechanical/cad/model.py \
    --out design/mechanical/cad/out --render
```

Units are millimeters throughout the model and the STEP export (`cad/out/mechanical_module_revB.step.gz`,
which excludes the reactor placeholders and the specimens).

## Checks that must pass

```bash
/tmp/cadvenv/bin/python design/mechanical/cad/model.py --out design/mechanical/cad/out
/tmp/cadvenv/bin/python design/mechanical/cad/model.py --out /tmp/f --fault narrow-sheath   # must fail
python3 .claude/skills/bom-and-sourcing/scripts/bom_check.py design/mechanical/bom.csv \
    --model-parts design/mechanical/cad/out/parts.txt --md design/mechanical/bom-summary.md
python3 .claude/skills/requirements-and-risks/scripts/trace_check.py --dir requirements \
    --bom design/mechanical/bom.csv --md requirements/trace.md
python3 .claude/skills/provenance/scripts/manifest.py check design/mechanical/cad/out
python3 .claude/skills/provenance/scripts/manifest.py check design/mechanical/calc/out
```

## Files

| Path | What it is |
|---|---|
| [`calc/sizing.py`](calc/sizing.py), [`calc/out/`](calc/out/) | Force, foil-bending and reed estimates with plots |
| [`requirements/`](../../requirements/) | Questions, requirements, risks, generated trace |
| [`commercial-survey.md`](commercial-survey.md) | Commercial instruments, prices, fit |
| [`literature/`](literature/) | Review, sources and search log, bibliography (61 DOIs) |
| [`cad/model.py`](cad/model.py), [`cad/render.py`](cad/render.py), [`cad/out/`](cad/out/) | Parametric model, checks, STEP, renders, animation |
| [`poc/`](poc/README.md) | POC-501 to POC-503 plans |
| [`bom.csv`](bom.csv), [`bom-summary.md`](bom-summary.md) | Bill of materials and its check |
| [`dfx-review.md`](dfx-review.md) | Design-for-X review |
| [`specimen-prep.md`](specimen-prep.md) | Specimen preparation and what the growth module needs to provide |
| [`decisions.csv`](../../decisions/decisions.csv) | DEC-501 to DEC-512 |
| [`vendor-questions.md`](vendor-questions.md), [`../../outreach/mechanical/`](../../outreach/mechanical/) | Questions and drafts for Sterling to send (nothing sent) |
| [`worklog.md`](worklog.md) | Round summaries |
