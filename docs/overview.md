<!-- memo-quotes: M-26-16 -->
# The instrument at a glance

Where the autonomous CNT growth instrument stands after the kickoff's ten tasks were merged (issue 9,
2026-12-09), the eleven fidelity runs were integrated (PR 38, 2026-12-10) and the 18 reconstruction runs
were integrated (PR 40, 2026-12-11). Everything here is a concept: nothing is built, ordered or approved, most numbers are
agent-proposed, and every image is a render, not a photo. The records behind it are
[`requirements/`](../requirements/), [`bom/cost.md`](../bom/cost.md),
[`docs/interfaces.md`](interfaces.md) and [`decisions/decisions.csv`](../decisions/decisions.csv).

**Animated assembly:** [YouTube (unlisted)](https://www.youtube.com/watch?v=dRmWr3xqKoI), or
[`design/integrated/out/assembly.mp4`](../design/integrated/out/assembly.mp4)
(GIF: [`assembly.gif`](../design/integrated/out/assembly.gif)), rendered from the subsystems' CAD by
[`design/integrated/animate_assembly.py`](../design/integrated/animate_assembly.py). The growth module
goes together in its 19 checked steps with the real MTI furnace and HeatWave stage, then the cell (the
camera train on its post stack, the mechanical station, the DMA 850 option, the safety panel and gas
cabinet, and the robot with its real finger pair running one sample's planned path, which stops before
the at-line station, IF-17), then the whole instrument exploded by subsystem with each one's cost and
the G200X option outside the room. Paths are checked before rendering
([`motion_check.md`](../design/integrated/out/motion_check.md)). Since PR 40 every bought part is drawn
from our reconstructions of the makers' drawings, files, photos and video; no vendor file is rendered.
The PR 38 version is [8zQ6chgDsF0](https://www.youtube.com/watch?v=8zQ6chgDsF0), and the kickoff
integration's version, with concept parts, is [hOU6FQiWI-M](https://www.youtube.com/watch?v=hOU6FQiWI-M).

![The integrated cell, with the robot at the growth module's load-lock tray](../design/integrated/out/still_cell.png)

## 1. What it is

One instrument that grows vertically aligned CNT forests, measures them while they grow, and tests
them mechanically, with a robot moving each sample between stations and software that chooses the
next run inside limits a person sets. Rob Davis's test decides what it must do: which questions can
only this instrument answer, rather than a commercial CVD system?

The answer the kickoff gives is **measuring and testing the same forest during and right after its
growth, many times over, without a person in the loop**: height every second (and mass, in the
science-case configuration) while the gas changes mid-run, a probe that loads the forest while it
grows, and a robot that takes it to a balance and an at-line indentation station minutes later. No
commercial CVD system or indenter checked offers that combination (each task's commercial survey is
linked in section 3).

## 2. The driving questions

Eight driving questions came from the science-case task ([`science/questions.md`](../science/questions.md));
the subsystem tasks' candidate questions (SQ-31 and up) refine them. All are `proposed`: Rob accepts,
merges or drops each one ([`requirements/questions.yaml`](../requirements/questions.yaml)).

| Id | Question (short) |
|---|---|
| SQ-01 | What stops a forest from growing: slower growth per tube, or tubes stopping one by one (collective termination)? |
| SQ-02 | How do gas ratios, catalyst thickness and substrate set a forest's density profile, and can a target profile be grown on purpose? |
| SQ-03 | Is catalyst lifetime fixed at the start, or can changing the gases during growth, in response to the measured rate, extend it? |
| SQ-04 | How do growth conditions, through density and structure, set the response to flat and shaped punches and cyclic loads? |
| SQ-05 | When a forest grows against a load, does the load slow each tube or stop some of them? |
| SQ-06 | Grown on thin stainless foil, what stress does a forest exert on its substrate, and what does it add to the foil's stiffness and damping? |
| SQ-07 | How do the density profile and infiltration conditions set how a forest fills, and how do stiffness and strength rise with infiltrated mass? |
| SQ-08 | What makes forests grown to one recipe differ, and can in-situ measurement and correction narrow the spread? |

## 3. The subsystems

| Subsystem | Concept | Render | Parts, low to high |
|---|---|---|---|
| **Growth** ([`design/growth/`](../design/growth/README.md)) | Hybrid reactor: a tube furnace preheats the gas in a 1 in. quartz tube that ends 10 mm upstream of the substrate, which sits on its own heater in a water-cooled 4.5 in. CF six-way cross (the cold-wall cell). Five mass flow controllers (C2H4, H2, Ar, He, 1 % O2 in Ar, the last burned with H2 to make water), a run/vent valve, a dry pump for purges and leak checks, a side viewport, a top port, and a gate valve for robot loading | ![growth](../design/growth/cad/img/overview.png) | $38,131 to $56,239 |
| **In-situ characterization** ([`design/in-situ/`](../design/in-situ/options.md)) | Side-view telecentric shadow imaging (forest height in a 14 x 11 mm field at up to 53 frames per second); in-situ mass (C20) is the distinctive option, decided by POC-IS-02; Raman (C22) is an option | ![in-situ](../design/in-situ/cad/out/coldwall_closeup.png) | $4,821 to $5,766 |
| **Mechanical testing** ([`design/mechanical/`](../design/mechanical/README.md)) | An in-situ probe through a port, loading the forest in the growth gas, and a custom at-line indentation station (1 N load cell, piezo, laser displacement sensor, camera) with a four-point bend fixture for forests on foil | ![mechanical](../design/mechanical/cad/out/atline_station.png) | $18,574 to $27,636 |
| **Robotics** ([`design/robotics/`](../design/robotics/README.md)) | UR12e-1300 arm on a MiR250 base (MiR's MC250 package), Hand-E gripper, wrist camera, sample hotel, transport pod; one sample's path is planned and checked for reach, collisions, tipping and keep-out | ![robotics](../design/robotics/out/cell_overview.png) | $128,330 to $211,347 |
| **Control and data** ([`control/`](../control/README.md)) | `cntctl`: recipes as data, an operating envelope a person approves, a supervisor with fault codes, simulated devices so the whole workflow runs on the runner, one run record per run, an exhaustively checked interlock chain | ![control](../control/viz/out/baseline-still.png) | $1,035 to $2,475 |
| **Safety and facility** ([`design/safety/`](../design/safety/README.md), [`facility/`](../facility/requirements.md)) | Exhausted gas cabinet with restrictive flow orifices, flammable inventory under 200 cu ft, gas detection, a hard-wired safety controller that trips everything, ventilated enclosure | ![safety](../design/safety/out/cad/safety_layout_still.png) | $23,526 to $51,330 |
| **Simulation** ([`simulation/`](../simulation/plan.md)) | A growth-kinetics model with catalyst termination fitted to 25 published height curves, used to size the in-situ sensor and to test the closed loop; reactor and mesoscale models as hand calculations and supercomputer job scripts | ![simulation](../simulation/growth-kinetics/out/closed_loop.png) | none (compute) |

The robotics line is 58 % of the parts total (high end), almost all of it the MC250 package (a quote
placeholder). NSF 27-500 excludes general-purpose equipment (II.A.2), so the arm, the base and the
computers need a reason tied to a measurement, such as moving a forest between growth, in-situ and
test stations without a person touching it ([`proposal/solicitation.md`](../proposal/solicitation.md)).
The vendor survey and the quote drafts are in [`vendors/`](../vendors/) and
[`outreach/vendors/`](../outreach/vendors/), ready for Sterling to send.

## 4. Cost and the MRI request

From [`bom/cost.md`](../bom/cost.md) (generated by [`bom/rollup.py`](../bom/rollup.py) from the six
subsystem BOMs, after removing parts two BOMs both counted):

- **Baseline parts: $246,472 to $367,625** (319 lines with qty > 0, 33 vendors; 2026-12-10, after the
  fidelity runs replaced generic lines with exact part numbers). By price basis, 48 % of the high total
  is quote placeholders, 25 % estimates, 23 % fetched list prices and 5 % search snippets.
- **MRI request** (parts, plus development personnel at placeholder rates, other direct costs, and
  indirect costs at 51.5 % on personnel less tuition; parts treated as fabricated equipment):

| Scenario | Parts | Request |
|---|---|---|
| Baseline | $246,472 to $367,625 | $723,097 to $1,029,612 |
| Science case: adds in-situ mass (C20) | $258,472 to $412,625 | $735,097 to $1,074,612 |
| Science case plus in-situ Raman (C22) | $273,472 to $447,625 | $750,097 to $1,109,612 |
| Commercial indenter route (adds C20, C22 and M90) | $458,472 to $902,625 | $935,097 to $1,564,612 |

NSF 27-500 allows $100,000 to $4,000,000; above $1.4 million the proposal must also show regional or
national impact and concrete plans for outside users. Every scenario but the commercial indenter stays
under that line. The personnel rates are placeholders, not BYU's; SPO sets the rates and the base, and
Rob decides the request. Voluntary committed cost sharing is prohibited.

## 5. Schedule

From [`proposal/timeline.md`](../proposal/timeline.md) (BYU's internal routing comes before NSF's
window; see the debrief's [`actions.md`](../meetings/2026-12-08-davis-jensen-debrief/actions.md)):

| Date | What |
|---|---|
| Wed Dec 16 | Science questions accepted (gate G0); concept and bought-versus-built split per subsystem; quote requests out |
| **Fri Dec 18** | **Go or no-go for January** (questions accepted, team named, request size and managing unit chosen; otherwise the October 2027 window); SPO's six-week notice for a complex proposal |
| Wed Dec 23 | Kuali record populated; first full draft |
| Mon Jan 4 | NSF window opens; draft-feedback and consistency checks |
| **Thu Jan 7** | Complete draft in Kuali, with quotes and letters in hand |
| **Thu Jan 14** | **Kuali deadline (working):** complete and ready for internal approvals |
| Tue Jan 19 to Fri Jan 22 | BYU routing; SPO's five-day mark is Fri Jan 22 |
| Wed Jan 27 | SPO's recommended submission |
| Fri Jan 29, 5 p.m. | NSF deadline (NSF 27-500) |

## 6. Fit with the national R&D priorities

The FY 2028 priorities memo (M-26-16), which NSF's MRI page links, fits this instrument where it
asks agencies to invest in "robotics, automated laboratories" (p. 6) and to redesign instruments "with open
interfaces, standardized data formats, and cross-vendor interoperability" (p. 6), and to support
sharing "experimental records, negative results, and operational data from laboratory procedures"
(p. 6). NSF's own framing is the priority to "Expand World-Class R&D Infrastructure for Broad Use"
(NSF 27-500's introduction). The fit has a condition: the memo wants AI integrated where it is
needed, "rather than projects that apply AI for incremental gains or without clear justification for
why the problem requires AI-specific methods" (p. 5), so the proposal must say why a closed loop, not
a person, should make the decisions. The full mapping, what not to claim (no user facility, no
foundation model, no "fully autonomous", no cost share) and the seven requirements it implies
(REQ-101 to REQ-107) are in [`proposal/national-priorities.md`](../proposal/national-priorities.md).

## 7. Interfaces still open

The subsystems were designed in parallel against placeholders for each other.
[`docs/interfaces.md`](interfaces.md) lists 18 items (IF-01 to IF-17, and IF-11b): 3 pass, 2 were
fixed at integration, and 13 need a decision before design freeze. In short:

1. **One sample carrier** (IF-01): four formats today (growth 44 x 32 x 1.6 mm quartz, robotics
   60 x 30 x 3 mm, mechanical a 25.4 mm disc, in-situ several coupons). Everything else hangs on it.
2. **Transfer into the cell and its height** (IF-02, IF-03): no BOM line moves the carrier from the
   robot's tray into the cell, and the tray and the stage seat are 48 mm apart in height.
3. **Side-view optics** (IF-04, IF-05): the cell has one side window, and the lens's working distance
   comes up 22 mm short through the viewport and filters.
4. **The top port** (IF-07): up to three tools want the cell's one top port.
5. **The room** (IF-08): the safety and robotics tasks drew different rooms; facility sets the real one.
6. **Interlocks and data** (IF-10, IF-11): six safety inputs missing from the control I/O list, seven
   run-record keys missing from the data format.
7. **Purge volume, cooling water, gas set** (IF-12, IF-13, IF-14): the purge calculation assumed a
   smaller volume than the module has, no BOM has a chiller, and burning the O2 mix with H2 needs its
   own line in the hazard review.
8. **Robot's place at the mechanical station** (IF-17, found by the animation's replay): the robot's
   top-down place hits the at-line station's parked punch.

## 7a. Conflicts that need Rob's or Sterling's decision

The eleven fidelity runs of 2026-12-10 replaced placeholders with real parts. Seven results conflict
with a requirement, a maker's own limits or another subsystem. Each is written up below with its options
and what they cost; none is decided here. Prices come from the BOMs, and "no price yet" means no source
gives one.

1. **Preheat residence (REQ-302) against the MTI furnace.** REQ-302 asks for at least 1 s of residence
   at 1200 sccm. The MTI OTF-1200X-S (G1) heats 200 mm of the 20.5 mm ID TQ25D1000 tube (G2), or
   66.0 cm3: 0.88 s at 750 C and 0.71 s at 1000 C (0.99 s at 1000 C counting the whole 280 mm liner).
   The requirement's sizing assumed a 22 mm ID tube heated over 305 mm. MTI also limits flow through this
   tube: "The flow rate for gases should be limited to<200 SCCM (or 200ml/min) to reduce thermal shocks
   to the tube". Its manual for this furnace family adds "MTI never suggest you put any noxious,
   explosive or flammable gas into the tube" (RISK-924, for EHS). Options:
   - a furnace with a longer heated zone: meets 1 s, but the deck layout and the gas inlet move (no price
     yet);
   - a larger tube (MTI sells this furnace with a 1 in. or a 2 in. tube): more gas per unit length, but
     new flanges, a new tube seal (G14) and a new inlet (no price yet);
   - a lower flow: 1 s needs about 1,050 sccm or less at 750 C and 850 sccm or less at 1000 C in the
     present tube, below the 1200 sccm BYU flow the requirement copies; no hardware cost;
   - a revised REQ-302 (its 1 s is agent-proposed): no cost, but SQ-31 assumes the gas reaches the set
     preheat temperature, so the number should come from Rob.

   With any of them, the "<200 SCCM" limit stands until MTI answers (no draft yet) or POC-301 shows the
   tube survives. POC-301 now measures the exit gas temperature at 1200 and 600 sccm. **Rob** (the number)
   **and Sterling** (the hardware). Records: [`requirements/requirements.yaml:202`](../requirements/requirements.yaml),
   [`requirements/risks.csv:14`](../requirements/risks.csv), [`design/growth/poc/POC-301-decoupled-growth/README.md:68`](../design/growth/poc/POC-301-decoupled-growth/README.md)
2. **Robot loading of the commercial nanoindenter (KLA G200X, M90).** *Closed on 2026-12-12: Sterling chose the custom
   at-line indenter (DEC-524), so the G200X is a qty-0 comparison and none of the options below is pursued.* The G200X was the fallback at-line
   indenter (qty 0, $185,000 to $455,000 from NSF award totals; DEC-519 proposes the model). As sold, its
   lid lifts by hand and the tray lock and thumb screws are manual. At the test position the tray sits
   22 mm under the head, so nothing can be placed from above, and the Hand-E gripper's 50 mm stroke cannot
   hold the 100 mm tray. No API was found. So the G200X misses REQ-510 (the robot places carriers) and
   REQ-511 (the instrument's own code runs every channel) (RISK-520). The DMA option (M91) has the same
   problem: its furnace hood opens by hand (RISK-519). Options:
   - the custom at-line station (the present design, about $12k, question 26): meets both by design, with
     IF-17 still open;
   - the G200X with a custom tray that carries a gripper tab and slides in along +y at the stage's front
     limit, plus a lid actuator (no price yet). It needs KLA's answers (questions 6 to 8 of
     `outreach/vendors/13-kla-nano-indenter.txt`, unsent) and either an API or a REQ-101 exception
     (question 58);
   - the G200X loaded by a person: no added hardware, but at-line tests then need someone present.

   **Rob and Sterling**, with question 26. Records: [`requirements/risks.csv:38`](../requirements/risks.csv),
   [`requirements/risks.csv:34`](../requirements/risks.csv), [`requirements/requirements.yaml:609`](../requirements/requirements.yaml)
3. **The in-situ probe's cold end: connector clearance and pushrod length.** The PEEK 9D connector
   (Accu-Glass 100330, M23b, body 1.26 x 0.48 in.) must pass the 33.91 mm bore of the KF50-to-KF40
   reducer (QF50XQF40, M27b). With square corners it hits by 0.17 mm. With 1 mm corner chamfers, which
   its drawing does not show, it clears by 0.16 mm, less than the uncertainty (RISK-521). Separately, the
   cold-end chain needs a 579 mm quartz pushrod, and the listed rod (M24, McMaster 1357T137) is 12 in.
   (305 mm) long (RISK-522). Options:
   - connector: check the part when it arrives (no added cost if it passes), or put a KF40 nipple with a
     1.37 in. bore behind the 9D-K40 (not priced; it lengthens the chain);
   - pushrod: a 24 in. rod (no source or price yet) or two rods joined by a sleeve (POC-502 then
     measures the joint's compliance and drift against REQ-503's 1 um/min).

   **Sterling** (and Rob if the joint costs resolution). Records: [`requirements/risks.csv:39`](../requirements/risks.csv),
   [`requirements/risks.csv:40`](../requirements/risks.csv), [`design/mechanical/bom.csv:30`](../design/mechanical/bom.csv)
4. **Wiring room in the growth controls enclosure.** The 16 x 12 x 8 in. enclosure (AutomationDirect
   SCE-16H1208LP, G80) has no wire duct: its DIN rows leave 10 to 29 mm between them. It hangs in the
   left bay with about 52 mm of height to spare (14 mm under the top ring's corner brackets, 38 mm above
   the shelf ring; DEC-325). Options (from fidelity task 3):
   - a 20 x 16 in. box with 1.5 in. duct (no price yet). A box 4 in. taller does not fit the bay upright, so
     the shelf or the deck moves or the box goes elsewhere on the frame (not modeled);
   - point-to-point wiring in the present box: no added parts, but slower to build, inspect and service,
     and harder to show at the field evaluation that REQ-918 asks for.

   **Sterling**, with whoever wires it (the control and data layer, issue 24). Records:
   [`decisions/decisions.csv:125`](../decisions/decisions.csv), [`design/growth/bom.csv:126`](../design/growth/bom.csv)
5. **The room (IF-08).** The safety layout draws 7 x 6 m (42 m2); the robotics layout draws 7 x 5 m
   (35 m2, under REQ-930's 40 m2). The runs have since added space claims: the control panel's NEC 110.26
   working space (914 mm in front of the back-wall panel, clear of the robot path); the G200X fallback,
   813 x 915 mm plus 300 mm at the sides and rear and 900 mm in front, with its lid peaking at 2534 mm or
   less (under the 2700 mm below the 0.3 m detector zone); and the DMA option, 38 x 47 cm with 31 cm to
   the wall and 686 mm of headroom. The exhaust need is now 750 cfm (REQ-931). Options:
   - a room of 42 m2 or more, as the safety layout draws: both models take its dimensions;
   - a 35 m2 room with REQ-930 lowered: the claims above are not yet checked against it.

   The building work is BYU's to fund (DEC-980), so neither option is in the MRI budget, and neither has a price.
   **Rob**, with BYU (questions 44 and 45). Records: [`requirements/requirements.yaml:1303`](../requirements/requirements.yaml),
   [`requirements/requirements.yaml:1316`](../requirements/requirements.yaml)
6. **The exhaust flow switches' gas rating, for BYU EHS.** Three Dwyer ADPS-08-2-N switches (SF19,
   $31.97 to $46.04 each) watch the cabinet, enclosure and process exhaust branches. Dwyer rates the ADPS
   for air and noncombustible gases only, and the cabinet branch could carry hydrogen after a leak.
   Options:
   - EHS accepts the ADPS on all three branches: no added cost;
   - a switch rated for flammable gas on the cabinet branch (no part chosen and no price yet).

   **BYU EHS**, asked through Sterling (question 13 of the unsent `outreach/byu-ehs-safety-prereview.txt`; nothing
   sent). Record: [`design/safety/bom.csv:20`](../design/safety/bom.csv)
7. **The growth bench lowered 40 mm for the real furnace (DEC-324).** The MTI furnace's tube axis is
   282.8 mm above its feet, so the integration pass lowered the deck to z = -300 mm and shortened the legs
   to 710 mm; the floor, the shelf and the cell height do not move. The furnace stands on a flat 12.7 mm
   platform with 4.5 mm shims under its feet (+/-4.5 mm of adjustment), and the controls enclosure moved
   down 20 mm (DEC-325). The other options were raising the cell 40 mm (it moves the robot's load height
   and the gate) and cutting the furnace's feet (it voids MTI's hardware). Cost: none beyond shop time;
   the deck sits 40 mm lower; REQ-930 is unaffected. Agent-proposed, awaiting **Sterling**. Records:
   [`decisions/decisions.csv:124`](../decisions/decisions.csv), [`design/growth/cad/model.py:101`](../design/growth/cad/model.py)

## 8. Open questions for Rob and Brian

Collected from every subsystem document after the merge and de-duplicated. Each item says who
answers and where it was raised (`path:line` at the integration commit). Nothing here has been sent;
the drafts for Rob, Brian and BYU offices are under [`outreach/`](../outreach/).

Needed first, by the dates in [`proposal/timeline.md`](../proposal/timeline.md):

| By | Questions below |
|---|---|
| Fri Dec 11 | 48 (co-PIs and senior personnel), 49 (instrument manager) |
| Mon Dec 14 | 53 (research security training and SciENcv, each senior person) |
| Wed Dec 16 | 1 (science questions accepted, gate G0), 30 (concept and bought-versus-built split) |
| Fri Dec 18 | 34 (go or no-go), 33 and 35 (request size, managing unit); 29's base-or-arm half was decided on 2026-12-12 (mobile base, DEC-711) |
| Wed Dec 23 (first full draft) | 44 (Instrument Location line), 45 (BYU's commitment to the building work, before routing) |

### Science scope

1. Which of SQ-01 to SQ-08, SQ-31 to SQ-35, SQ-51 to SQ-55 and SQ-71 to SQ-73 (all 21 are still proposed) do you accept, reword or reject as questions only this instrument can answer, not a commercial CVD system, and in what order (DEC-176)? **Rob** (Brian is also asked about SQ-51 to SQ-55). Sources: [`meetings/2026-12-08-davis-jensen-debrief/actions.md:31`](../meetings/2026-12-08-davis-jensen-debrief/actions.md), [`requirements/questions.yaml:6`](../requirements/questions.yaml), [`outreach/mechanical/rob-brian-poc-samples-and-instruments.txt:16`](../outreach/mechanical/rob-brian-poc-samples-and-instruments.txt)
2. Do you accept or reject the simulation plan's candidate questions Q-S1 to Q-S5, each to be tied to an SQ or dropped? **Rob.** Source: [`simulation/plan.md:69`](../simulation/plan.md)
3. Which forests and chemistry come first (multiwall forests from Fe on Al2O3 with ethylene, water-assisted single-wall forests, or both), and what heights, densities, recipes and temperatures does your group grow now? **Rob.** Sources: [`science/questions.md:541`](../science/questions.md), [`simulation/plan.md:348`](../simulation/plan.md), [`design/in-situ/options.md:359`](../design/in-situ/options.md)
4. Is in-situ density (porosity) per layer what you meant, or is weighing the whole forest after growth precise enough, and what range and depth resolution matter (this decides whether in-situ mass, OPT-2, is worth its risk)? **Rob.** Sources: [`meetings/2026-12-08-davis-jensen-debrief/actions.md:36`](../meetings/2026-12-08-davis-jensen-debrief/actions.md), [`design/in-situ/options.md:357`](../design/in-situ/options.md), [`science/questions.md:544`](../science/questions.md)
5. Does carbon infiltration (SQ-07, SQ-34) belong in this instrument or in your existing furnace, and are infiltrated forests as microfabrication templates in scope (which decides whether the proposal claims the microsystem line)? **Rob.** Sources: [`science/questions.md:549`](../science/questions.md), [`design/growth/README.md:244`](../design/growth/README.md), [`proposal/national-priorities.md:313`](../proposal/national-priorities.md)
6. Is growth under load (SQ-05) still worth building for this proposal given Dee et al. 2019, or is it a later extension, and should SQ-51 stay a question or become a capability? **Rob.** Sources: [`science/questions.md:553`](../science/questions.md), [`decisions/decisions.csv:8`](../decisions/decisions.csv), [`requirements/questions.yaml:763`](../requirements/questions.yaml)
7. Which mechanical test comes first (flat punch, cyclic loading or bending on foil), under which condition (at growth temperature, after inert cooling or after air exposure), and which reading answers the science (modulus, buckling onset, recovery, damping, adhesion or rate dependence)? **Rob and Brian** (Brian on punch shapes). Sources: [`science/questions.md:551`](../science/questions.md), [`meetings/2026-12-08-davis-jensen-debrief/actions.md:38`](../meetings/2026-12-08-davis-jensen-debrief/actions.md), [`design/mechanical/literature/review.md:294`](../design/mechanical/literature/review.md)
8. Which growth variables need autonomous control, which decisions inside a run matter (they set DEC-806's declared keys and its 10 s number), and what should a campaign optimize? **Rob.** Sources: [`meetings/2026-12-08-davis-jensen-debrief/actions.md:44`](../meetings/2026-12-08-davis-jensen-debrief/actions.md), [`design/autonomy.md:308`](../design/autonomy.md), [`design/autonomy.md:311`](../design/autonomy.md)
9. Which of the capabilities K1 to K4 carries the science (measuring a forest while it grows, testing it in the growth environment, bending and cyclic tests on foil, or closed-loop campaigns)? **Rob.** Sources: [`vendors/landscape.md:429`](../vendors/landscape.md), [`vendors/landscape.md:79`](../vendors/landscape.md)
10. Which in-situ measurements beyond height are worth a stream (in-situ Raman for G/D, OPT-5, option C22 at $20,000 to $60,000; reflectance; mass), or is ex-situ Raman after the run enough? **Rob.** *Issue 84 proposes, for option C: Raman after growth at a station beside the load lock for every forest (G/D up the forest's side in about 1.3 min, which serves REQ-311), and the in-situ head designed in now but bought only if a heated-forest test reads G/D to ±10 % in 60 s or less. The model gives about 1.8 min for ±5 % in the middle case, and 1 s to 12 h across the published constants ([`design/in-situ/raman-c/README.md`](../design/in-situ/raman-c/README.md), DEC-420). For Rob: is the growth front's D/G during a run worth about $15k to $25k more, for SQ-01, SQ-03 and SQ-32?* Sources: [`design/in-situ/options.md:363`](../design/in-situ/options.md), [`design/autonomy.md:315`](../design/autonomy.md), [`bom/cost.md:56`](../bom/cost.md)
11. Which of SQ-71 to SQ-73, if any, is worth carrying the robot's cost, that is, what do the arm and base let the instrument do that it could not do otherwise? **Rob.** Sources: [`design/robotics/README.md:238`](../design/robotics/README.md), [`meetings/2026-12-08-davis-jensen-debrief/actions.md:49`](../meetings/2026-12-08-davis-jensen-debrief/actions.md)
12. How many grown and tested forests does the science need, and over what time (the growth design allows about 41 runs a day if the robot keeps up, and the proposal needs a runs-per-year number)? **Rob** (the runs-per-year number with Sterling). Sources: [`design/autonomy.md:313`](../design/autonomy.md), [`design/growth/README.md:246`](../design/growth/README.md), [`proposal/national-priorities.md:183`](../proposal/national-priorities.md)
13. How sharp is the growth window in your furnace (does height fall off gradually or drop suddenly away from a good recipe), and is the POC-A06 model fair? **Rob.** Sources: [`simulation/plan.md:365`](../simulation/plan.md), [`control/poc-plan.md:238`](../control/poc-plan.md)
14. Is a molecular dynamics aim worth it for this proposal, or only as a small later effort? **Rob.** Sources: [`simulation/plan.md:358`](../simulation/plan.md), [`meetings/2026-12-08-davis-jensen-debrief/actions.md:46`](../meetings/2026-12-08-davis-jensen-debrief/actions.md)
15. What does AIST's automatic reactor do today, does Muroga et al. 2026 change how SQ-03 is pitched, which telecentric system did AIST use for the height curves in your 2015 Nanoscale paper, and what did NSF's Missouri forest robot (award 2026847) achieve? **Rob.** Sources: [`science/questions.md:559`](../science/questions.md), [`vendors/landscape.md:439`](../vendors/landscape.md), [`science/questions.md:564`](../science/questions.md)
16. Do you or Brian have, or know of, unpublished growth logs, in-reactor indentation or CI-CNT nanoindentation data that could seed or check the models (kept in `private/`)? **Rob and Brian.** Sources: [`science/questions.md:557`](../science/questions.md), [`design/mechanical/literature/review.md:296`](../design/mechanical/literature/review.md), [`design/mechanical/literature/review.md:298`](../design/mechanical/literature/review.md)

### Design choices

17. Hot-wall tube or cold-wall stage (DEC-301 proposes a hybrid, but the in-situ probe was drawn for a hot-wall tube's end cap), and would you trade some temperature uniformity for a viewing slot? **Rob.** Sources: [`design/mechanical/README.md:292`](../design/mechanical/README.md), [`decisions/decisions.csv:14`](../decisions/decisions.csv), [`design/in-situ/options.md:365`](../design/in-situ/options.md)
18. Would you accept a used or demonstration commercial CVD core, or should the hot zone be custom from the start? **Rob.** Source: [`vendors/landscape.md:437`](../vendors/landscape.md)
19. Does low-pressure growth matter for any question, or can the two option lines (G45 at $1,200 to $2,500) stay at qty 0 and the probe stay near-atmospheric only? **Rob.** Sources: [`design/growth/README.md:248`](../design/growth/README.md), [`bom/cost.md:52`](../bom/cost.md), [`design/mechanical/README.md:300`](../design/mechanical/README.md)
20. What substrate size and how many per run (growth assumes 20 x 20 mm coupons, robotics 25 mm squares on a 60 x 30 mm carrier), and can a quartz carrier go into the hot zone (this decides interface IF-01)? **Rob.** Sources: [`design/growth/README.md:247`](../design/growth/README.md), [`design/robotics/README.md:243`](../design/robotics/README.md), [`docs/interfaces.md:82`](../docs/interfaces.md)
21. What tolerance on forest height and G/D counts as reproducing your forests (REQ-311 uses ±25 % and ±20 %), and is at least 50 % of the silicon height right for foil in POC-303? **Rob.** Sources: [`design/growth/README.md:238`](../design/growth/README.md), [`requirements/requirements.yaml:351`](../requirements/requirements.yaml), [`design/growth/poc/POC-303-foil-substrates/README.md:34`](../design/growth/poc/POC-303-foil-substrates/README.md)
22. Which BYU tools deposit your Al2O3 and Fe, is there ALD access (and whose ALD work did you see at AVS), and can catalyst be patterned on 25 and 50 um 304 foil with the same tools? **Rob.** Sources: [`design/growth/README.md:240`](../design/growth/README.md), [`design/growth/poc/POC-303-foil-substrates/README.md:42`](../design/growth/poc/POC-303-foil-substrates/README.md), [`design/mechanical/specimen-prep.md:72`](../design/mechanical/specimen-prep.md)
23. Which stainless foil (304 or 316L, 25 or 50 um), and should a reference foil run beside each sample? **Rob.** Sources: [`design/mechanical/README.md:300`](../design/mechanical/README.md), [`design/mechanical/literature/review.md:293`](../design/mechanical/literature/review.md), [`design/growth/README.md:245`](../design/growth/README.md)
24. Do you accept four-point bending (with three-point kept as a setting) instead of your three-point version, so the rollers touch only bare foil (DEC-505)? **Rob.** Sources: [`decisions/decisions.csv:35`](../decisions/decisions.csv), [`design/mechanical/specimen-prep.md:16`](../design/mechanical/specimen-prep.md)
25. Should the in-situ probe stay below about 8.7 kPa over the contact so it does not disturb growth, or perturb growth on purpose? **Rob.** Sources: [`design/mechanical/README.md:294`](../design/mechanical/README.md), [`design/mechanical/literature/review.md:286`](../design/mechanical/literature/review.md)
26. **Decided by Sterling on 2026-12-12 (DEC-524): the at-line station is the custom indenter**, loaded by the robot. The KLA G200X (M90) stays at qty 0 as a priced comparison only, not a fallback route, so section 7a's item 2 is closed. Was: custom (about $12k) or a commercial indenter ($185k to $455k in the mechanical design; $110k to $520k in public records)? Sources: [`design/mechanical/README.md:302`](../design/mechanical/README.md), [`vendors/landscape.md:432`](../vendors/landscape.md), [`decisions/decisions.csv`](../decisions/decisions.csv) (DEC-524)
27. Do you approve the mechanical module's other proposed decisions, DEC-501 to DEC-504, DEC-506 to DEC-509, DEC-511 and DEC-512 (in-situ probe plus at-line station, a probe for near-atmospheric growth only, foil reeds measured before and after growth, the force path, tips, load cell and vendors)? **Rob and Sterling.** Sources: [`decisions/decisions.csv:31`](../decisions/decisions.csv), [`decisions/decisions.csv:42`](../decisions/decisions.csv)
28. Do you approve side-view imaging (OPT-1) as the first in-situ channel (DEC-401), and a proof-of-concept test before committing to in-situ mass (DEC-402)? **Rob and Sterling** (DEC-402: Rob). Sources: [`decisions/decisions.csv:25`](../decisions/decisions.csv), [`decisions/decisions.csv:26`](../decisions/decisions.csv), [`meetings/2026-12-08-davis-jensen-debrief/actions.md:35`](../meetings/2026-12-08-davis-jensen-debrief/actions.md)
29. **Decided by Sterling on 2026-12-12 (DEC-711): a mobile base**, a UR12e-1300 on a MiR250 with an auto-charging parking spot (MiR Charge 48V); the fixed arm is no longer the fallback. The robot cell built on that decision, with its consumables, collision checks and MuJoCo runs, is [`design/robotics/cell/`](../design/robotics/cell/README.md); its four sequences pass an exact collision check of every 10 ms sample and a MuJoCo run, and four agent-proposed decisions there wait for Sterling (DEC-712 to DEC-715: hub transfers, the at-line dock 250 mm back, a load shuttle under the at-line seat for IF-17, the exit door swinging out). Still open: should the robot also carry samples to outside instruments such as an SEM or a Raman? That changes the route and the battery budget. **Rob and Sterling.** Sources: [`design/robotics/README.md:251`](../design/robotics/README.md), [`decisions/decisions.csv`](../decisions/decisions.csv) (DEC-711)
30. Do you approve the concept and the bought-versus-built split per subsystem, which carries the development case (due Wed Dec 16)? **Rob and Sterling.** Source: [`proposal/timeline.md:129`](../proposal/timeline.md)
31. Which options close the 13 open interfaces (of 18), in particular IF-07? IF-07 is the cell's single top port, claimed by the probe, the balance and the Raman probe, and it decides whether SQ-05 and SQ-01 and SQ-02 can run in one cell. **Rob and Sterling.** Also IF-17, found by the animation: the at-line station's parked punch sits over its seat, where the robot places from above. Sources: [`docs/interfaces.md:16`](../docs/interfaces.md), [`docs/interfaces.md:120`](../docs/interfaces.md), [`docs/interfaces.md:172`](../docs/interfaces.md)
32. Does your group already use a data format or an electronic lab notebook that runs should land in? **Rob.** Sources: [`design/autonomy.md:316`](../design/autonomy.md), [`control/data-format.md:182`](../control/data-format.md)

### Budget and proposal

33. Should the request be above or below $1.4 million (DEC-955)? The request comes to $723,097 to $1,029,612 at baseline and $735,097 to $1,074,612 with in-situ mass (the science case); only the commercial indenter route ($935,097 to $1,564,612) can cross the line. Personnel rates are placeholders. **Rob.** Sources: [`proposal/solicitation.md:322`](../proposal/solicitation.md), [`bom/cost.md:91`](../bom/cost.md), [`bom/cost.md:94`](../bom/cost.md)
34. Go or no-go for the January window on Fri Dec 18 (its conditions are in section 5), with Oct 18 to Nov 19, 2027 as the fallback? **Rob.** Sources: [`proposal/timeline.md:131`](../proposal/timeline.md), [`decisions/decisions.csv:13`](../decisions/decisions.csv)
35. Which managing unit or units in Research.gov: Materials Research (MPS), Civil, Mechanical and Manufacturing Innovation (ENG), or both? **Rob.** Source: [`proposal/solicitation.md:324`](../proposal/solicitation.md)
36. What cost target should each subsystem get from the MRI budget (none is set; baseline parts total $246,472 to $367,625)? **Rob and Sterling.** Sources: [`design/growth/dfx-review.md:119`](../design/growth/dfx-review.md), [`design/mechanical/dfx-review.md:109`](../design/mechanical/dfx-review.md), [`bom/cost.md:7`](../bom/cost.md)
37. Which candidate closed-loop reasons in the national-priorities mapping (section 3.1) hold for the questions you accept? **Rob and Sterling.** Source: [`proposal/national-priorities.md:543`](../proposal/national-priorities.md)
38. Is 25 % of time for outside users right (higher if the request exceeds $1.4 million), could a BYU recharge center host user fees, and which colleges, companies or outside groups should be approached for remote recipes (REQ-105)? **Rob and Sterling.** Sources: [`proposal/shared-use-plan.md:139`](../proposal/shared-use-plan.md), [`proposal/shared-use-plan.md:142`](../proposal/shared-use-plan.md), [`design/autonomy.md:322`](../design/autonomy.md)
39. Will you or Sterling attend an MRI town hall (December 9 or 10) or write to the MRI program to ask whether the integrated instrument counts as development? **Rob and Sterling.** Sources: [`proposal/solicitation.md:331`](../proposal/solicitation.md), [`proposal/timeline.md:123`](../proposal/timeline.md), [`outreach/mri-town-hall-questions.md:3`](../outreach/mri-town-hall-questions.md)
40. Should the proposal name Claude or describe the agent generically, and should the Project Description say how generative AI was used to prepare it? **Rob and Sterling.** Sources: [`design/autonomy.md:320`](../design/autonomy.md), [`proposal/solicitation.md:334`](../proposal/solicitation.md), [`proposal/solicitation.md:185`](../proposal/solicitation.md)
41. Do the vendor reply dates (December 22, January 8; DEC-906) fit BYU's internal routing deadline, and should purchasing plan on duty-free entry for a foreign indenter head or Raman system? **Rob.** Sources: [`vendors/landscape.md:445`](../vendors/landscape.md), [`vendors/landscape.md:444`](../vendors/landscape.md), [`decisions/decisions.csv:68`](../decisions/decisions.csv)
42. Which licenses apply to the release (REQ-107, with BYU's technology transfer office), where do released runs go (Zenodo, Materials Data Facility, NOMAD), and when may your group's real records become public? **Rob and Sterling.** Sources: [`proposal/national-priorities.md:547`](../proposal/national-priorities.md), [`control/data-format.md:189`](../control/data-format.md), [`control/data-format.md:176`](../control/data-format.md)
43. Does your group have an ORC account and allocation, and is HPC time charged (the first round is about 8,000 core-hours)? **Rob.** Sources: [`simulation/plan.md:360`](../simulation/plan.md), [`simulation/plan.md:340`](../simulation/plan.md)

### Facility and safety

44. Which building and room go on the Instrument Location line, given that a room which cannot take 600 cfm of exhaust is a weak proposal? **Rob.** Sources: [`proposal/solicitation.md:159`](../proposal/solicitation.md), [`design/safety/README.md:325`](../design/safety/README.md), [`facility/requirements.md:30`](../facility/requirements.md)
45. Will BYU cover the building work (exhaust, circuits, gas cabinet installation), stated in words only, with Physical Facilities' estimate and the department's commitment before routing (DEC-980, RISK-952)? **Rob** (with BYU). Sources: [`decisions/decisions.csv:82`](../decisions/decisions.csv), [`requirements/risks.csv:76`](../requirements/risks.csv), [`design/safety/README.md:113`](../design/safety/README.md)
46. Gas inventory option B (small cylinders swapped every two weeks) or C (a hydrogen generator, $15,000 to $28,000)? And does BYU have a campus gas supplier contract, gas cabinets or detection, and an EHS contact for hydrogen and ethylene? **Rob** (with BYU EHS). Sources: [`design/safety/README.md:322`](../design/safety/README.md), [`decisions/decisions.csv:72`](../decisions/decisions.csv), [`vendors/landscape.md:442`](../vendors/landscape.md)
47. Should the proposal promise unattended or overnight runs before EHS agrees (RISK-953), should EHS be asked now, and who is present in attended mode? **Rob and Sterling.** Sources: [`design/safety/README.md:324`](../design/safety/README.md), [`proposal/shared-use-plan.md:145`](../proposal/shared-use-plan.md), [`design/autonomy.md:318`](../design/autonomy.md)

### People and collaborators

48. Who are the co-PIs and senior personnel (Sterling, Brian Jensen, others), to be named by Fri Dec 11? **Rob.** Sources: [`proposal/solicitation.md:326`](../proposal/solicitation.md), [`proposal/timeline.md:126`](../proposal/timeline.md)
49. Who is the instrument manager who keeps self-tests and training current, and is the position in the development budget (RISK-956)? **Rob and Sterling.** Sources: [`proposal/solicitation.md:329`](../proposal/solicitation.md), [`proposal/shared-use-plan.md:141`](../proposal/shared-use-plan.md), [`design/safety/README.md:326`](../design/safety/README.md)
50. Who in your group runs POC-301, POC-501 to POC-503, POC-901 and POC-903, with Brian on POC-501's indentation? **Rob** (Brian for POC-501). Sources: [`design/growth/poc/POC-301-decoupled-growth/README.md:7`](../design/growth/poc/POC-301-decoupled-growth/README.md), [`design/mechanical/poc/POC-501-indent-existing-forests/plan.md:7`](../design/mechanical/poc/POC-501-indent-existing-forests/plan.md), [`design/safety/poc-plan.md:31`](../design/safety/poc-plan.md)
51. Should the proposal ask Don Futaba's group or AFRL for a development-partner letter, and Matthew Maschmann's group or the Hart group about their codes? And who makes Benji [Maruyama] aware of the project? **Rob.** Sources: [`science/questions.md:561`](../science/questions.md), [`simulation/plan.md:362`](../simulation/plan.md), [`meetings/2026-12-08-davis-jensen-debrief/actions.md:24`](../meetings/2026-12-08-davis-jensen-debrief/actions.md)
52. Who counts as early-career faculty on the team, and how many students per semester? **Rob and Sterling.** Sources: [`proposal/national-priorities.md:545`](../proposal/national-priorities.md), [`worklog.md:107`](../worklog.md)
53. Does any PI or co-PI have an NSF award that ended in the past five years? And has each senior person confirmed research security training within 12 months and SciENcv access by Mon Dec 14? **Rob and Brian** (each senior person). Sources: [`proposal/solicitation.md:163`](../proposal/solicitation.md), [`proposal/timeline.md:127`](../proposal/timeline.md)
54. Who handles vendor interactions (specifications, 3D dimensions and measurements)? **Rob and Sterling.** Sources: [`meetings/2026-12-08-davis-jensen-debrief/actions.md:48`](../meetings/2026-12-08-davis-jensen-debrief/actions.md), [`meetings/2026-12-08-davis-jensen-debrief/actions.md:21`](../meetings/2026-12-08-davis-jensen-debrief/actions.md)

### Other

55. Can POC-301 and POC-303 run in your furnace in December and January, and is there a second or two-zone furnace? Does your current CVD setup have, or could it take, a side window level with the substrate? **Rob.** Sources: [`design/growth/README.md:242`](../design/growth/README.md), [`design/in-situ/options.md:368`](../design/in-situ/options.md), [`control/poc-plan.md:116`](../control/poc-plan.md)
56. Is there a BYU nanoindenter or low-force tester that you or Brian use for POC-501 in December? Is there a TGA or hang-down microbalance that allows a reactive gas for POC-IS-02? **Rob and Brian.** Sources: [`outreach/mechanical/rob-brian-poc-samples-and-instruments.txt:12`](../outreach/mechanical/rob-brian-poc-samples-and-instruments.txt), [`design/mechanical/README.md:301`](../design/mechanical/README.md), [`design/in-situ/options.md:367`](../design/in-situ/options.md)
57. Do you have forests about 0.2 to 2 mm tall from two growth conditions, plus some infiltrated ones? Could a few forests be grown on 25 and 50 um stainless foil next to a silicon chip? **Rob and Brian.** Sources: [`outreach/mechanical/rob-brian-poc-samples-and-instruments.txt:13`](../outreach/mechanical/rob-brian-poc-samples-and-instruments.txt), [`outreach/mechanical/rob-brian-poc-samples-and-instruments.txt:14`](../outreach/mechanical/rob-brian-poc-samples-and-instruments.txt), [`design/mechanical/README.md:296`](../design/mechanical/README.md)
58. Will you set the agent-proposed numbers in 73 of the 89 requirements, starting with REQ-101 to REQ-107, and record any REQ-101 exception as a DEC row (for example a nanoindenter with no interface)? **Rob and Sterling.** Sources: [`requirements/requirements.yaml:9`](../requirements/requirements.yaml), [`requirements/trace.md:29`](../requirements/trace.md), [`requirements/requirements.yaml:38`](../requirements/requirements.yaml)
59. Will you or Sterling accept the agent-proposed POC pass criteria and approve the operating envelope's process limits before any hardware use? **Rob and Sterling.** Sources: [`design/growth/poc/README.md:4`](../design/growth/poc/README.md), [`design/mechanical/poc/README.md:6`](../design/mechanical/poc/README.md), [`control/envelope.yaml:9`](../control/envelope.yaml)
60. Will you review the decision log? Of its 87 rows, only DEC-901 carries a person's approval (Sterling's) and 20 wait on Rob by name; 54 are plain agent-proposed, for example DEC-301 to DEC-311 (growth) and DEC-801 to DEC-807 (autonomy). **Rob and Sterling.** Sources: [`decisions/decisions.csv:14`](../decisions/decisions.csv), [`design/growth/README.md:4`](../design/growth/README.md)

### Added at the integration pass of the fidelity runs (2026-12-10)

Raised by the eleven fidelity runs and not already above. Low-pressure growth (options G45 and G46) is
question 19, the commercial indenter is question 26, and the seven conflicts are in section 7a.

61. Vaisala publishes no DMT153 price (G44's range starts from the discontinued DMT152's $2,767): should the quote request ask for one? **Sterling.** Source: [`design/growth/bom.csv:84`](../design/growth/bom.csv)
62. If low-pressure growth stays in (question 19), would MKS confirm that the 248D valve (G46) works downstream of the cell? MKS's own page classes the 0248D-10000SV as an upstream flow control valve. **Sterling** (to ask MKS; no draft yet). Sources: [`cad/library/mks-instruments/0248D-10000SV/part.yaml:6`](../cad/library/mks-instruments/0248D-10000SV/part.yaml), [`design/growth/bom.csv:83`](../design/growth/bom.csv)
63. The convection gauge (G43, KJL275808) comes without a power supply and takes 24 V from the controls supply (G82, 6.25 A): does the control layer's power budget allow it? **Sterling** (control layer). Sources: [`design/growth/bom.csv:81`](../design/growth/bom.csv), [`design/growth/bom.csv:138`](../design/growth/bom.csv)
64. Does the MTI furnace's nameplate (MTI lists 120 VAC, 20 A, 1.2 kW) match the 20 A furnace breaker (G80c) and REQ-932's circuit? Check it when the furnace arrives. **Sterling** (with BYU's electrical review). Sources: [`design/growth/bom.csv:129`](../design/growth/bom.csv), [`requirements/requirements.yaml:1329`](../requirements/requirements.yaml)
65. Do the stage-heater supply's rear-panel enable (Z20-10-U, G84) and the two AC-side contactors per heater (G85) together meet the interlock design? **Sterling** (safety and control). Sources: [`design/growth/bom.csv:140`](../design/growth/bom.csv), [`design/growth/bom.csv:141`](../design/growth/bom.csv)
66. Do you accept DEC-326? With the real MTI furnace in place (it stands 67 mm further toward +X than its stand-in), a standard 9/16 in. combination wrench swings at least 60 deg at all 80 gas-tube nuts, so the stubby wrench of DEC-318 is no longer needed (both agent-proposed). **Sterling.** Sources: [`decisions/decisions.csv:126`](../decisions/decisions.csv), [`design/growth/cad/out/gas_wrench_access.csv`](../design/growth/cad/out/gas_wrench_access.csv)
67. Where do the clean dry air (60 to 100 psig) for the gas valves' actuators and their six pilot solenoids (G76, no part number yet) come from? **Sterling** (with the control layer). Source: [`design/growth/bom.csv:119`](../design/growth/bom.csv)
68. Where do the inlet KF25 tee's branch (assumed at x = -777 mm, pointing down) and the vent stub (M6, a field run to the exhaust) actually go? The preheater and exhaust layouts should confirm both. **Sterling.** Sources: [`design/growth/cad/groups/gas.py:51`](../design/growth/cad/groups/gas.py), [`design/growth/cad/groups/gas.py:281`](../design/growth/cad/groups/gas.py)
69. `growth_module.step` grew to 68 MB, over GitHub's 50 MB warning. The integration pass commits it gzipped (`growth_module.step.gz`, 10.9 MB) and ignores the raw file, but the 68 MB version is in a606320's history: squash-merge this PR (main then never holds it), or move the STEP to a release asset? **Sterling.** Sources: [`worklog.md:117`](../worklog.md), [`design/growth/cad/out/.gitignore`](../design/growth/cad/out/.gitignore)
70. The TQ25D1000 tube's OD is 25 +/- 0.5 mm: will the tube seal (G14, QF40XVC100) seal across 24.5 to 25.5 mm, or does the cell need a coupling made for that range? **Sterling** (ask Lesker with the quote, or POC-304's leak check). Sources: [`cad/library/mti/TQ25D1000/part.yaml:54`](../cad/library/mti/TQ25D1000/part.yaml), [`design/growth/bom.csv:6`](../design/growth/bom.csv)
71. Is an unlisted gas cabinet acceptable? The Matheson 1179F (SF22) claims no UL or FM listing, its page does not say the access ports close themselves (IFC 5003.8.6), and it needs 450 scfm of exhaust (DEC-981). **BYU EHS**, asked through Sterling (question 12 of the unsent EHS draft). Sources: [`cad/library/matheson/1179F/part.yaml:57`](../cad/library/matheson/1179F/part.yaml), [`decisions/decisions.csv:121`](../decisions/decisions.csv)
72. Three safety lines are still open: SF32's McMaster 71695K14 came from a search-result copy of McMaster's table and needs confirming on its page, SF35 (the Labconco base stand) is by quote, and E828 (the battery tray) has no drawing. Who confirms, quotes and draws them? **Sterling.** Sources: [`design/safety/bom.csv:35`](../design/safety/bom.csv), [`design/safety/bom.csv:38`](../design/safety/bom.csv), [`control/bom-control.csv:29`](../control/bom-control.csv)
73. Would MiR share the MiR250's center-of-gravity chart (not public)? The tip-over check uses DFKI's wheel geometry and an estimate of the module instead. **Sterling** (to ask MiR; no draft yet). Source: [`design/robotics/out/checks.md:161`](../design/robotics/out/checks.md)
74. Do Robotiq's terms, which forbid redistributing its STEP files, cover renders? If so, the unlisted clip `UAZUd5hCEa8` (its right half rendered from Robotiq's STEP) should be deleted by hand, since the upload token cannot delete. **Sterling.** Source: [`worklog.md:91`](../worklog.md)
75. KLA's public G200X brochure carries a "KLA Confidential | Need-to-Know Only" footer on every page. Is citing it for specifications acceptable, or should the proposal cite only KLA's product page? **Sterling.** Source: [`cad/library/kla/G200X/part.yaml:45`](../cad/library/kla/G200X/part.yaml)
76. The upload token cannot edit playlists: will you add the fidelity runs' unlisted clips to "Autonomous CNT growth instrument: design progression" by hand? Their IDs are in the 2026-12-10 entries of the work log; add the earlier rev A room clip `akDC7QfWnTM` and the integration pass's `8zQ6chgDsF0` too, and leave out `wuyqzIKba0g` (made before the camera was corrected). **Sterling.** Sources: [`worklog.md:46`](../worklog.md), [`worklog.md:130`](../worklog.md)
77. Will you send the new vendor drafts: HeatWave and Accu-Glass on the stage heater, TA on the DMA 850's automation, the two added Netzsch questions, and the KLA draft with the G200X questions merged in? Nothing has been sent. **Sterling.** Sources: [`outreach/growth/README.md:1`](../outreach/growth/README.md), [`outreach/mechanical/ta-dma850-automation.txt:1`](../outreach/mechanical/ta-dma850-automation.txt), [`outreach/vendors/13-kla-nano-indenter.txt:1`](../outreach/vendors/13-kla-nano-indenter.txt)
78. Does REQ-306's pump and backfill (below 10 ppm O2 within 3 min) count as REQ-905's purge before any flammable valve opens? With the 4.31 L purge volume (DEC-983), a flow purge takes 19.7 min at 1 slpm, so two flow purges a run would take most of REQ-310's 45 min. **Sterling**, with BYU EHS. Sources: [`requirements/requirements.yaml:328`](../requirements/requirements.yaml), [`design/safety/out/safety_calcs.md:67`](../design/safety/out/safety_calcs.md)

### Added at the integration pass of the reconstruction runs (2026-12-11)

Raised by the 18 reconstruction runs of PR 40 and not already above. PR 40's description has the same list
beside the comparison of the reconstructions with the makers' own CAD.

79. Macurco's GD-6 is listed (UL 2075) for methane only. Will Macurco confirm a hydrogen listing, or does REQ-906 need another detector? **Rob, Sterling and EHS** (draft: [`outreach/safety/macurco-gd6-hydrogen-listing.txt`](../outreach/safety/macurco-gd6-hydrogen-listing.txt), unsent). Source: [`requirements/requirements.yaml:1101`](../requirements/requirements.yaml)
80. Besides the furnace warning in section 7a, item 1, MTI's FL25 page says MTI does not recommend or endorse flammable gases with its flange assemblies, and the H2 and C2H4 recipe runs through both. Does EHS accept them with the growth module's own leak test, or does the preheater need a furnace and flanges rated for flammable gas? **Sterling, with BYU EHS.** Source: [`requirements/risks.csv:15`](../requirements/risks.csv)
81. A 20 x 20 mm coupon's corners (28.3 mm across) fall outside the 1 in. button heater's 21.3 mm element field. Can the hot zone allow cooler corners, or should the coupon shrink to about 15 x 15 mm (agent-proposed)? It goes with question 20. **Rob.** Source: [`docs/interfaces.md:89`](interfaces.md)
82. With the ER-FLEX module reconstructed (arm at the rear, 95 kg), the sample path keeps a 10 mm tip-over margin at 0.3 g. REQ-707's note proposes reach limits by direction and payload: do you accept them? They rest on the module's estimated center of mass, so weigh it (POC-705): 36 mm further back cuts the 2 kg rear limit from 574 to 355 mm. **Rob and Sterling.** Source: [`requirements/requirements.yaml:772`](../requirements/requirements.yaml)
83. Lesker's drawing gives the QF50XQF40 reducer 43.18 mm face to face, and its 3D model 39.878 mm. At 39.878 the in-situ probe stack comes out 3.30 mm short and the hub's lug hits the shaft screws. Measure the three reducers on arrival, before the probe hub (XM1) is machined. **Sterling.** Source: [`design/mechanical/bom.csv:35`](../design/mechanical/bom.csv)
84. McMaster's STEP draws the 5537T67 T-nut's locating boss 1.2 mm wider than its 3D viewer model, too wide for the rail's 8 mm slot. The model keeps the viewer's 7.78 mm. Measure a nut on arrival. **Sterling.** Source: [`design/integrated/fidelity/vendor_vs_reconstruction.md`](../design/integrated/fidelity/vendor_vs_reconstruction.md)
85. At the assumed 110 deg stop, the G200X lid peaks at 2671 mm. That is above the G200 site guide's 102 in. (2591 mm) and close to the 2700 mm under the detector zone; section 7a's item 5 assumed 2534 mm or less. Question 7 of the KLA draft asks for the real stop. **Sterling** (draft: [`outreach/vendors/13-kla-nano-indenter.txt`](../outreach/vendors/13-kla-nano-indenter.txt), unsent). Source: [`requirements/requirements.yaml:1332`](../requirements/requirements.yaml)
86. IDEC lists MiR's charging station at 237 x 622 x 287 mm, while MiR's own images show 179 x 622 x 345. DEC-710 proposes MiR's numbers for the model. **Sterling.** Source: [`decisions/decisions.csv:130`](../decisions/decisions.csv)
87. Do you accept the decisions this pass proposed? **Sterling, and Rob for DEC-523.** Source: [`decisions/decisions.csv:127`](../decisions/decisions.csv) and the six lines after it.
    - DEC-327: the pump's position, for the bellows route.
    - DEC-522: the GSO load cells' model and datums.
    - DEC-523: the at-line overload stop set by force.
    - DEC-710: the charger's size.
    - DEC-910: the GD-6 plate's size.
    - DEC-984: Lesker's viewer meshes as references.
    - DEC-985: where the private vendor CAD cache may be used.
88. Two parts the models assume have no BOM line yet. One is Omron's E53-COV17 terminal cover, one per E5CC, without which the 100 to 240 VAC terminals are exposed. The other is Omega's SMCL clamp for the thermocouple jack. DigiKey blocks the runner, so who reads their pages and prices them? **Sterling.** Sources: [`design/growth/bom.csv:139`](../design/growth/bom.csv), [`design/mechanical/bom.csv:33`](../design/mechanical/bom.csv)
89. The upload token can't edit playlists: will you add the new assembly video, [dRmWr3xqKoI](https://www.youtube.com/watch?v=dRmWr3xqKoI) (unlisted), to "Autonomous CNT growth instrument: design progression"? **Sterling.**
90. Will you send this pass's vendor drafts? None is sent. **Sterling.** Sources: [`outreach/growth/heatwave-102746-stage-heater.txt`](../outreach/growth/heatwave-102746-stage-heater.txt), [`outreach/mechanical/netzsch-tma-integration-questions.txt`](../outreach/mechanical/netzsch-tma-integration-questions.txt), [`outreach/robotics/enabled-robotics-mc250-payload-envelope.txt`](../outreach/robotics/enabled-robotics-mc250-payload-envelope.txt)
    - HeatWave's five stage-heater questions.
    - NETZSCH's five TMA integration questions.
    - Macurco's listing (question 79).
    - KLA's isolator question (question 9 of its draft).
    - Enabled Robotics' payload envelope.

### For BYU offices (in unsent drafts)

1. EHS: which code editions apply, how are the control area and maximum allowable quantities treated, and does staying under 200 cu ft of flammable gas avoid an operational permit? [`outreach/byu-ehs-safety-prereview.txt:28`](../outreach/byu-ehs-safety-prereview.txt), [`outreach/byu-ehs-safety-prereview.txt:30`](../outreach/byu-ehs-safety-prereview.txt)
2. EHS: is a hydrogen generator acceptable, and who connects the gas cabinet's sprinkler head and exhaust? [`outreach/byu-ehs-safety-prereview.txt:32`](../outreach/byu-ehs-safety-prereview.txt), [`outreach/byu-ehs-safety-prereview.txt:33`](../outreach/byu-ehs-safety-prereview.txt)
3. EHS: would BYU allow unattended or overnight runs with flammable gas, and what would it need to see first? [`outreach/byu-ehs-safety-prereview.txt:34`](../outreach/byu-ehs-safety-prereview.txt)
4. EHS: the detector levels ("10 % warning, 25 % trip", DEC-975), a fixed oxygen monitor, and whether the inert purge stops on an oxygen alarm. [`decisions/decisions.csv:77`](../decisions/decisions.csv), [`outreach/byu-ehs-safety-prereview.txt:43`](../outreach/byu-ehs-safety-prereview.txt)
5. Laser Safety Officer, electrical and pressure-vessel reviews, and industrial hygiene sampling of nanotube exposure. [`outreach/byu-ehs-safety-prereview.txt:37`](../outreach/byu-ehs-safety-prereview.txt), [`outreach/byu-ehs-safety-prereview.txt:41`](../outreach/byu-ehs-safety-prereview.txt), [`outreach/byu-ehs-safety-prereview.txt:46`](../outreach/byu-ehs-safety-prereview.txt)
6. Facilities: which room has 600 cfm of exhaust to spare, plus fan status as a dry contact, sprinkler and paging paths, and where spare cylinders live. [`facility/requirements.md:105`](../facility/requirements.md), [`outreach/byu-ehs-safety-prereview.txt:48`](../outreach/byu-ehs-safety-prereview.txt)
7. Research Development and SPO: is there still an internal MRI step, does the ten-business-day rule give January 14 or January 7 (DEC-181), and is a complex-proposal notice due Friday, December 18 (DEC-182)? [`proposal/timeline.md:154`](../proposal/timeline.md), [`proposal/timeline.md:156`](../proposal/timeline.md), [`proposal/timeline.md:158`](../proposal/timeline.md)
8. SPO: who signs the operations and maintenance letter (awards 2214708 and 2407868), which equipment threshold applies ($10,000 or $5,000), and what are the current indirect and fringe rates? [`proposal/timeline.md:160`](../proposal/timeline.md), [`proposal/timeline.md:162`](../proposal/timeline.md), [`proposal/timeline.md:165`](../proposal/timeline.md)

### Added by the proposal-strategy run (2026-12-12)

- **Question 35 (managing unit):** select Materials Research first and CMMI second, with CBET as the
  third choice (DEC-184, agent-proposed; [`proposal/strategy/divisions.md`](../proposal/strategy/divisions.md)).
  The MRI program managers on recent awards are Krystle Wilson and Beth Masimore (Materials Research),
  Lesley Sneed (CMMI) and Fangyu Cao (CBET). A draft note to Krystle Wilson is in `outreach/nsf/`,
  unsent. **Rob and Sterling.**
- **Question 7 (which test first):** Sterling decided to set up all three tests in parallel
  (DEC-525). The plan validates all three by week 12 or 13 after the go-ahead, with the KDC101's lead
  time on the critical path ([`proposal/strategy/setup-plan.md`](../proposal/strategy/setup-plan.md)).
  The question now only decides which result is reported first. **Rob and Brian:** check the
  durations, owners and pass criteria.
- **Question 26 (commercial price):** in 11 public purchases since 2016, a commercial nanoindenter cost
  $114,800 to $600,678 (median $295,000). A nanoindenter plus a DMA cost $235,520 to $733,978. The
  custom at-line station's parts and shop time come to $16,810 to $19,808
  ([`proposal/strategy/commercial-indenters.md`](../proposal/strategy/commercial-indenters.md)).

### Added by the operations run (ping H, 2026-12-12)

- **Forests a year:** a one-year simulation of the cell on BYU's staffed calendar gives 5,854 tested
  forests a year (5,174 to 6,332 in 9 years of 10), in place of v3's 4,000 to 5,600. It needs a 72-pocket
  sample hotel (DEC-960, agent-proposed: three copies of today's 24-pocket plate; the layout run places
  it) and BYU's approval for unattended nights and weekends (RISK-953). Weeknights only: 3,856. Attended
  hours only: 1,560 ([`operations/README.md`](../operations/README.md)).
- **What limits it:** faults that wait overnight or over a weekend for a person, 1,140 h a year
  (RISK-960). People work 21 h a week, all between 8 am and 5 pm on weekdays; making coupons is the
  biggest job. A tested forest costs $12 to $24 to run, by category in `operations/out/costs.md`.
- **For Sterling and Rob:** the spare heater (DEC-962), the MiR250's 20,000 h design life (RISK-962),
  Type K probes above 920 °C (RISK-964), and whether the catalyst films stay in BYU's cleanroom
  (DEC-304) or move to the substrate run's in-cell evaporator (about 190 person-hours a year less).
- **Maintenance (DEC-965):** the model reads ping E's maintenance schedule
  ([`tools/maintenance.csv`](../tools/maintenance.csv)), with the growth design's quartz tube swap every 50
  runs, the viewport swap every 250 runs and the safety-chain checks. With it the proposed case gives 5,661
  tested forests a year (4,989 to 6,110 in 9 years of 10), 24.5 person-hours a week and $13 to $25 a tested
  forest; the numbers above are from the run before the schedule was read in. The 72-pocket hotel runs along the west bench,
  1,330 x 334 mm (DEC-964). New for Sterling: loaner MFCs for the yearly recalibration (RISK-965; two weeks
  without them costs about 210 forests a year).

### Added by the substrate run (ping I on PR 70, 2026-12-12)

- **Catalyst supply (DEC-202, agent-proposed):** no vendor sells Si with Al2O3 and a chosen Fe thickness off
  the shelf (17 checked; all quote custom work). The cheapest bought route, self-run e-beam at a shared
  nanofab, is about $2.80 to $4.00 a 15 mm coupon and fixes each wafer's Fe weeks ahead. The proposal: keep
  DEC-304 (cleanroom coupons) for phase 1, and add a robot-loaded e-beam catalyst library evaporator as a
  budget option so the loop can choose each coupon's Al2O3 and Fe thickness or lay down a wedge
  ([`design/substrate/README.md`](../design/substrate/README.md)). Its parts are $136,724 to $181,374 (55
  option lines, SB01 to SB56); the scenario "Science case + catalyst evaporator" in
  [`bom/cost.md`](../bom/cost.md) puts the request at $915,109 to $1,340,418, under the $1.4M line at the
  high end. **Sterling:** accept, change, or move it into the baseline.
- **Coupon format (DEC-201, IF-01):** one 15 x 15 mm coupon a run (13 mm catalyst square) on the 44 x 32 x
  1.6 mm growth carrier with the robot's V-notches, at every station. The thermal FE model gives 7.1 K across
  the catalyst square against 39.6 K for a 20 mm coupon. **Rob:** is 15 mm acceptable (growth question 8,
  robotics question 3)? Growth, robotics and mechanical would each re-run their models.
- **Catalyst process questions for Rob** (eight, drafted in
  [`outreach/substrate/rob-questions-2026-12-12.md`](../outreach/substrate/rob-questions-2026-12-12.md)):
  which tool makes today's sputtered Al2O3, whether JIM still makes the Fe, how large the Fe spread is,
  whether blanket coupons would do, and whether a thickness wedge is useful.

### Added by issue 84's child 1 (hot wall versus cold wall, 2026-12-15)

- **Reactor baseline (DEC-340, agent-proposed; DEC-301 stays open):** Rob's v4 comment ("Cold wall reactors are
  pretty tricky compared to hot wall furnaces") and the cold- versus hot-wall study lead to a proposal, worked up
  to the depth of today's cell in [`design/growth/options/`](../design/growth/options/README.md):
  - **Option C, proposed baseline:** a hot-wall tube through two MTI furnaces (preheat and growth). The camera
    looks through two slots, and the robot loads through a load lock with magnetic transfer arms.
  - **Option B, challenger:** today's cell heated from both sides.

  The coupled heat-flow model ([`simulation/coupled-cht/options/`](../simulation/coupled-cht/options/README.md);
  simulated, unmeasured) gives these spreads across a 15 mm coupon: 1.9 K in C, 12.1 K in today's cell and 33.6 K
  in B. It also limits C's preheat to off to 750 C (RISK-349). C's run is 32 to 53 min against 65, but it needs
  3.1 x 1.4 m of bench (RISK-343) and a quote-only transfer system (RISK-344). POC-301's stage C decides, under
  its decision rule. This updates question 17. **Rob and Sterling:** DEC-301 or DEC-340. **Rob:** the five
  questions about his group's cold-wall systems in
  [`outreach/rob-cold-wall-reply.md`](../outreach/rob-cold-wall-reply.md) (a draft for Sterling to send).
