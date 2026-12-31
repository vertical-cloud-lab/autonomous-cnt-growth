# Substrate and catalyst supply: buy coated coupons, or build an evaporator; and the coupon size

> **Superseded for the catalyst (2026-12-31, DEC-210).** Rob proposed in PR 114, and Sterling agreed, that the
> cleanroom makes the Al2O3 (blanket or patterned) and a small sputter gun on the instrument adds only the Fe. The live
> design is [`sputter-module/`](sputter-module/README.md). This folder's e-beam evaporator (DEC-203), its CAD, BOM and
> reports, and the robot-served module in [`catalyst-module/`](catalyst-module/README.md) (DEC-204) stay as a record.
> The coupon format (DEC-201) and the supply survey (DEC-202) still apply; this BOM is no longer in the roll-up.

Ping I on PR 70, answering three of Sterling's comments on the v3 status video (8:55, 10:46 and 10:49): the
instrument needs catalyst-coated coupons, the catalyst thickness should be a variable the loop can tune, and
the coupon size and coupons per run have to be chosen. Everything here is **agent-proposed** until Sterling
accepts it and Rob confirms the science (DEC-201 to DEC-203 in [`decisions/decisions.csv`](../../decisions/decisions.csv)).

**In short**

1. **Buying:** none of the 17 vendors checked sells silicon coated with Al2O3 and a chosen Fe thickness off
   the shelf. All of them quote custom work, and nobody sells gradient libraries. The cheapest route is to
   run e-beam yourself at a shared nanofab and scribe the wafers, about **$2.80 to $4.00 a 15 mm coupon**.
   It fixes each wafer's Fe thickness weeks before the loop asks for it.
2. **Building:** a robot-loaded **e-beam catalyst library evaporator** coats 8 coupons a batch, about 70 min
   door to door. That is **989 coupons a week** if it ran around the clock, against the growth cell's
   **154 a week** at most. The control software chooses each coupon's Al2O3 and Fe thickness, or lays
   down an Fe wedge with no lithography. Its parts cost **$136,724 to $181,374** (55 option lines in
   [`bom.csv`](bom.csv), section 8). With operations' labor model it saves $20,942 to $37,184 and 193
   person-hours a year against cleanroom coupons, a payback of 3.7 to 8.7 years. The case for building it
   rests on the science (section 1).
3. **Coupon size:** on today's quartz carrier, a **15 x 15 mm coupon** keeps its 13 x 13 mm catalyst square
   within **7.1 K**, inside REQ-301's 10 K; an 18 mm coupon spans 15.6 K and a 20 mm one **39.6 K**. Proposed:
   **one 15 mm coupon a run** on the 44 x 32 x 1.6 mm growth carrier, with the robot's two V-notches, at
   every station. That closes IF-01 if growth, robotics and mechanical adopt it (section 6).

| File | What it is |
|---|---|
| [`research/vendor_survey_raw.md`](research/vendor_survey_raw.md) | 17 vendors, deposition and dicing services, published cleanroom rates, the cost of each route |
| [`research/literature_raw.md`](research/literature_raw.md) | what BYU's group does now (theses 2008 to 2026), gradient methods, thermal vs e-beam vs sputtering, coupon sizes elsewhere, questions for Rob |
| [`thermal/coupon_field.py`](thermal/coupon_field.py) | reruns the simulation wave's thermal FE model (`claude/simulation-wave` at `f041611`) for other coupon sizes and carrier materials |
| [`coupon/trade.py`](coupon/trade.py), [`coupon/out/trade.json`](coupon/out/trade.json) | coupon side against heater uniformity, indent sites, camera field, coupons per wafer |
| [`cad/model.py`](cad/model.py), [`cad/out/report.md`](cad/out/report.md) | the evaporator's CadQuery model and its twelve checks; STEP files in `cad/out/*.step.gz` |
| [`cad/render.py`](cad/render.py) | the concept clip (section 10) |
| [`throughput.py`](throughput.py), [`out/throughput.md`](out/throughput.md) | batch time, coupons a week, cost against buying |
| [`figs/coupon_trade.py`](figs/coupon_trade.py) | the two coupon-size figures |
| [`bom.csv`](bom.csv) | the evaporator's parts, as options (qty 0) in the repo's BOM format |
| [`../../outreach/substrate/`](../../outreach/substrate/) | quote-request draft and the questions for Rob (drafts, not sent) |
| [`sputter-module/`](sputter-module/README.md) | draft alternative of 2026-12-30: a small sputter gun for iron only, on alumina made (and patterned) beforehand (DEC-205) |
| [`V4-HANDOFF.md`](V4-HANDOFF.md) | clips, numbers and narration lines for the v4 video |
| [`catalyst-module/`](catalyst-module/README.md) | after Rob's call of 2026-12-28: four ways to join this evaporator to the closed loop, what air exposure does, per-coupon films against pre-made lots in the twin, and the fit beside option C (issue 84) |

## 1. Which questions need it

Rob's test: what can only this instrument answer? The catalyst thickness is a growth variable in five of
the proposed questions: SQ-02 (porosity and profile), SQ-04 and SQ-53 (mechanics), SQ-71, and SQ-72, which
asks whether a closed loop that chooses the substrate and catalyst finds the dependence in fewer runs than a
grid. SQ-08 lists catalyst-film variation as a source of run-to-run spread. A commercial CVD system takes
whatever coupons it is given. A loop can treat catalyst thickness as a variable only if the next coupon's
thickness can be chosen when the loop asks for it; bought or cleanroom-made wafers fix it in advance, a batch at a time. Two more questions only an integrated evaporator can answer cheaply:

- **Does an air break between the Al2O3 and the Fe matter?** BYU's process puts the alumina through resist,
  developer (which removes about 3 nm of it, Hutchison 2008) and air before the Fe goes on. No controlled
  study was found (`literature_raw.md` Q3e). The evaporator makes both films in one pump-down, and can make
  the air-break case on purpose.
- **Forest height and mechanics against Fe thickness in one run:** Noda's group mapped height against Fe
  thickness on one 20 mm coupon (forests from 0.4 nm, peak 1.2 mm at 0.5 nm; Q2). Here the wedge runs
  across the side camera's view, so one run gives growth kinetics against thickness, and the at-line
  indenter tests the same forest at several thicknesses.

New requirements: **REQ-201** (both films per coupon, Fe within 10 % or 0.1 nm), **REQ-202** (a wedge or
three stripes with no lithography), **REQ-203** (at least 154 coupons a week, robot-loaded).

## 2. Can the coupons be bought?

From [`research/vendor_survey_raw.md`](research/vendor_survey_raw.md) (2026-12-12; pages read, no vendor
contacted):

- **No stock product.** MTI, University Wafer, MSE Supplies, Sigma-Aldrich, Nanochemazone, NanoAndMore, Ted
  Pella, SPI Supplies, Platypus, Biolin, Alfa Chemistry, ACS Material, Nanografi, Graphene Supermarket,
  Sil'tronix, Inseto and MicroChemicals: none lists Fe/Al2O3/Si with a chosen Fe thickness. What is sold
  off the shelf is finished forests, for example Nanografi's arrays at $706.42 per 1 cm2.
- **Quote only:** University Wafer has quoted this stack for CNT growth before (its reference 215005). SVM
  lists both films. Where a lower limit is published it is 1 nm or more (Silson and MSE "1-500 nm"; the
  University of Iowa's e-beam 5 nm), so 0.5 to 1 nm has to be agreed with witness pieces.
- **No gradient libraries for sale:** NREL, NIST and Intermolecular make them only as custom or collaborative work.
- **Cost of each route, per 15 x 15 mm coupon (21 to 24 a 100 mm wafer), estimates from published rates:**

| Route | $ a 15 mm coupon | Source |
|---|---|---|
| A. Self-run e-beam at the Utah Nanofab ($120.12/h off-campus academic), scribe and cleave in our lab | 2.80 to 4.00 | vendor survey (c) |
| B. As A, with Utah's dicing saw ($104.72/h) | 4.30 to 6.40 | vendor survey (c) |
| C. Mail-in (staff-run) e-beam and dicing at Utah | 9 to 12 | vendor survey (c) |
| BYU cleanroom, people (DEC-304; operations' base case) | not public | ask Rob |
| In house with the evaporator: bare prime Si ($23 a wafer, RVM W100S-1), cut by hand or at a saw, sources | 1.20 to 3.99 | [`throughput.py`](throughput.py) |

A quote request to University Wafer is drafted in
[`outreach/substrate/university-wafer-2026-12-12.md`](../../outreach/substrate/university-wafer-2026-12-12.md),
ready for Sterling to send.

## 3. What BYU's group does now

From public BYU theses read in full (`literature_raw.md` Q1; names and quotes there):

| Period | Al2O3 | Fe | Patterning | Growth |
|---|---|---|---|---|
| 2008 to 2019 | 20 to 50 nm, e-beam (Denton tools) | 4 nm standard (2 to 7), thermal, alumina-coated W basket | AZ resist, lift-off | 1 in. tube, 750 C, H2 + C2H4 |
| 2020 to 2026 | 30 to 70 nm, sputtered ("reactive", "UHV"; tool not named) | 4 nm (2 nm for neural probes), the group's own thermal evaporator "JIM" | AZ3330, NMP lift-off | 1 in. tube, 750 C, 311 sccm H2, 338 sccm C2H4 |

One coupon a run, cut from 3 cm squares or diced dies. A 2025 capstone notes that growth "is inconsistent,
giving different growth lengths for each student and even for different samples for the same student". BYU
checked its crystal monitor against AFM once (Black 2009: slope 1.013 over 0 to 3 nm Fe). How sure: high for
the 2008 to 2019 process, medium for the current sputtered alumina.

## 4. Thermal or e-beam

| | Thermal (resistive) | **E-beam (chosen)** | Sputter-down |
|---|---|---|---|
| Al2O3 for forests | no forest paper used it (Q3a); only Al metal oxidized in air | yes (BYU 2008 to 2019) | yes (BYU now) |
| Fe at 0.5 to 2 nm | yes, from an alumina-coated W basket (BYU's JIM); Fe attacks bare W | yes, rated excellent | needs a magnetron made for magnetic targets |
| Both films in one pump-down | no (Al2O3) | yes, one 4-pocket gun | yes, two magnetrons and an RF supply |
| Masks and wedges | sharp shadows | sharp shadows (penumbra about 0.2 mm here) | gas scattering blurs edges (Noda uses this for gradients) |
| Coupon orientation | face down (flip needed) | face down (flip needed) | face up in the growth carrier, no flip |
| Cost and hazard | lowest | gun and 10 kV supply; X-rays (RISK-201, RISK-205) | RF supply, process gas |

E-beam is chosen because one gun makes both films without an air break. That keeps the barrier's thickness
a variable, and REQ-311's baseline needs real Al2O3, not oxidized Al. At 1 nm the crystal monitor's 0.37 A
resolution is not the limit. Accuracy rests on calibration (tooling factor from thick films, AFM steps or
sheet resistance on witnesses, POC-201), and that is the same for any source. The cheaper fallback is
thermal Fe only, on wafers coated with Al2O3 in bulk, which is what BYU does today. Sputter-down is the
alternative that avoids the coupon flip; it is a question for Rob and Sterling (section 9).

## 5. The evaporator concept

![Evaporator concept: tray stepping over the source](cad/out/clip/still_5.png)

How a batch runs (CAD in [`cad/model.py`](cad/model.py); clip in section 10):

1. **Load.** The robot (UR12e and Hand-E, no tool change) sets 8 **deposition carriers** into the tray in
   the open load lock. Each carrier is 6061, 44 x 32 x 3 mm (the growth carrier's footprint, with the same
   V-notches), with a coupon face down on a 1.0 mm ledge. The ledge masks a 1 mm border and leaves a 13 mm
   window. Bare coupons go into deposition carriers by hand at each restock, as operations' H04 places
   coupons today.
2. **Pump.** The O-ring lid closes. The 2 L load lock roughs down, then the 4 in. gate valve opens into a
   10 in. CF six-way cross pumped by a HiPace 300 turbo.
3. **Transfer and index.** A motorized, magnetically coupled transfer arm (UHV Design LPP40, 914 mm stroke;
   quote) pushes the tray along
   rails until one carrier sits over a 24 x 24 mm opening in a fixed aperture plate. The plate shadows the
   other seven (checked by ray casting).
4. **Deposit.** A 4-pocket e-beam gun (Telemark 244-28) sits on a pedestal in a second 10 in. CF six-way
   cross bolted under the first, 373 mm below the coupon. It makes Al2O3 for every coupon, then Fe. A crystal
   monitor beside the opening, under the aperture plate, closes the loop on rate, and the control software
   sets each coupon's thickness by time. The cosine fall-off across a 13 mm window is 0.12 %. A paddle
   shutter on a 90 degree pneumatic feedthrough covers the pocket while the rate settles.
5. **Wedge.** To grade the Fe, the arm moves a carrier across the opening's edge at a set speed. The edge
   that enters first gets the most Fe: for 0.5 to 2 nm at 0.1 A/s, hold 50 s after a 150 s crossing
   (0.087 mm/s). With the 48 mm pitch, a 24 mm opening and a 13 mm window, the carrier starts fully
   shadowed while its neighbors stay outside the opening (5.5 mm margins). Three stripes are three stops
   instead of a ramp.
6. **Unload and flip.** The tray returns, the load lock vents, and the robot takes each carrier to a
   **flipper**: a passive jig that holds an empty growth carrier inverted over the deposition carrier and
   turns both 180 degrees, so the coupon drops 0.8 mm into the growth carrier's pocket, catalyst up. The
   flipper is not modeled yet (RISK-203); the fallback is a person with tweezers.

**Checks** ([`cad/out/report.md`](cad/out/report.md), all 12 pass on rev A1):

- no interference in three configurations (79 to 88 touching pairs);
- the tray's travel clears every fixed part by 3.8 mm or more (limit 2 mm, 32 positions);
- line of sight from the source to the window's corners, with both crosses and the gun counted as blockers;
- both neighboring carriers shadowed;
- the crystal monitor sees the source;
- 0.12 % fall-off (limit 1 %);
- the tray passes the spool and the 4 in. gate valve (34.6 mm from the axis, limit 45.7 mm);
- the transfer arm's 914 mm stroke covers the 740 mm travel;
- the gun clears the source cross by 20.3 mm wherever its working pocket turns out to be (swept from -60 to
  +60 mm along the body, because the drawing's pocket position was not read);
- the robot's finger blades clear the load lock's walls by 29 mm or more.

What the checks and the parts agent found along the way:

1. A 4-pocket gun does not fit a 10 in. CF tube (about 197 mm bore). Telemark's drawing of the 244 gives
   163.45 x 100.48 x 92.96 mm, 233.7 mm long with its coil connector and water fittings. Rev A put the gun
   in a 13.25 in. well, which fit only if the pocket sat at one end of the body. Rev A1 puts it on a pedestal
   in a second 10 in. cross with its long axis along the arms, as the parts agent suggested, one cross down
   so the tray keeps the process cross's center.
2. The gate valve's flanges and the reducer's small side are both tapped, so they cannot bolt together. A
   short 6 in. CF spool with clearance holes goes between them (SB07).
3. The first shutter pivot put the open paddle into the source cross's wall where the arms meet (29 mm3). The
   pivot moved to (30, 65) mm.
4. The neighbor-masking check aimed at the web between carriers in rev A; it now aims at the near edges of
   both neighbors' windows.

**Throughput** ([`out/throughput.md`](out/throughput.md)): about 71 min a batch of 7 coupons and a witness.
At 30 nm Al2O3 at 5 A/s and 1 nm Fe at 0.1 A/s, that gives 989 coupons a week at most, 6.4 times the demand.
Meeting the demand takes 22 batches and 26 h of evaporator time a week, and 9.7 h of robot time. It replaces
about 4.6 person-hours a week of cleanroom work.

**Safety** (design-for-x): 10 kV and soft X-rays (RISK-201, RISK-205). HV is allowed only through a hardware
interlock chain: chamber closed, below 1e-4 Torr, water flowing, enclosure shut. Viewports are leaded or
covered, a dose survey is done at first power-up, and the robot is kept out while HV is on. No flammable
gas is used.

## 6. Coupon size and coupons per run

![Spread across the catalyst square against coupon side](figs/out/coupon_spread.png)

The simulation wave's thermal FE model (HeatWave 1 in. button heater, 44 x 32 x 1.6 mm carrier, 60 % H2
in Ar, heater at 950 C, coupon about 775 C) was rerun with the coupon resized. The forest covers the
catalyst square, 1 mm in from each edge. Spread across the catalyst square, by coupon side:

| Coupon (catalyst) | Quartz carrier (today's) | SiC carrier | Polished Mo carrier |
|---|---|---|---|
| 10 mm (8 mm) | 2.0 K | 2.1 K | 1.1 K |
| 12 mm (10 mm) | 4.6 K | 3.1 K | 1.4 K |
| 15 mm (13 mm) | **7.4 K** (medium mesh 7.1 K) | 5.7 K (medium 4.9 K) | 2.1 K |
| 18 mm (16 mm) | 15.6 K | 18.8 K | 4.4 K |
| 20 mm (18 mm) | **42.7 K** (medium 39.6 K) | 33.0 K (medium 32.7 K) | 8.7 K |

Coarse mesh unless marked. In the four cases run on both meshes, the medium mesh gives 1 to 14 % less, so the coarse numbers are on the safe side.

All 15 runs, and the 15 mm coupon on quartz at heater set points of 750 and 1100 C (9.0 and 5.3 K across
the catalyst), are in [`coupon/out/trade.json`](coupon/out/trade.json). On quartz the spread passes 10 K
between 15 and 18 mm (about 16 mm by interpolation), so 15 mm is the largest round size with margin. A
low-emissivity, conducting carrier widens the zone: polished Mo (emissivity 0.15) holds a 20 mm coupon
within 10 K. SiC does not help much,
because it radiates more. Mo carburizes and soots in C2H4, so its emissivity rises with use; it stays an
option.

![Coupons per wafer and indent sites against coupon side](figs/out/coupon_count.png)

| Coupon side | 10 | 12 | 15 | 18 | 20 mm |
|---|---|---|---|---|---|
| Coupons per 100 mm wafer (0.1 mm kerf, 3 mm edge exclusion) | 52 | 37 | 21 | 12 | 12 |
| Indent sites, 1 mm punch (3 diameters apart and from the edge) | 1 | 4 | 9 | 16 | 25 |
| Indent sites, 0.5 mm punch | 16 | 25 | 49 | 81 | 121 |
| Whole catalyst square in the camera's 14.2 mm field | yes | yes | yes | no | no |

**Proposed format (DEC-201, closes IF-01 if adopted):**

- **Coupon:** 15 x 15 x 0.5 mm Si with a 13 x 13 mm catalyst square, one a run (the literature norm is one
  coupon of about 1 cm2 a run; Q4).
- **Carrier:** the growth carrier, 44 x 32 x 1.6 mm fused quartz, with a 15.6 mm pocket 0.3 mm deep over the
  heater's center and the robot's two 90 degree V-notches, 3 mm deep, centered on the 44 mm sides. The
  fingers close across 32 mm, and the pocket clears the 26 mm between the notch tips.
- **Everywhere:** the same carrier goes in the hotel, under the camera and on the at-line seat (3 pads, 3
  edge pins and a spring pusher on an XY stage, for REQ-510's 10 um). The evaporator's deposition carriers
  share its outline and notches.
- **REQ-402's three substrates:** three 4 mm catalyst stripes (0.5 mm apart) or a wedge on the one coupon,
  across the camera's view. Stripes give 7 spots each with a 0.5 mm punch (REQ-504 asks for 4); use uniform
  coupons for the 1 mm punch.
- **Caveat:** the wedge runs along x, which is also the gas-flow direction in the growth cell. A uniform
  control coupon, or the same wedge turned 180 degrees (the carrier is symmetric), separates the two.

What each subsystem would change (their models, not this folder): growth, the coupon from 20 to 15 mm and a
centered pocket; robotics, the carrier from 60 x 30 x 3 to 44 x 32 x 1.6 mm (finger V-inserts and hotel
pockets re-run); mechanical, the 25.4 mm disc and KB25/M base replaced by a carrier seat on an XY stage; in-situ,
the three 4 x 3 mm pieces replaced by stripes on one coupon.

## 7. Measured vs assumed

| Number | Value | Status |
|---|---|---|
| Heater, carrier and gas in the FE model | as the simulation wave's | modeled, not measured (heater element radius assumed) |
| Coupon spread, 15 mm on quartz | 7.1 K | simulated, medium mesh; coarse 7.4 K |
| Cross, nipple, flanges, reducers | Lesker C6-1000 381.0 mm face to face; F1000X000N 24.64 mm | vendor pages; tube wall 3.05 mm inferred |
| E-beam gun envelope | 163.45 x 100.48 x 92.96 mm, 233.7 mm with fittings, pocket top 81.53 mm | Telemark drawing R244-0001 as read by the parts agent; pocket position on the body and fittings' width unconfirmed |
| Gate valve | 75.4 mm face to face, 143.5 wide, 459 tall | Lesker valve catalog; body below the bore axis assumed |
| Turbo | 144 mm diameter, 207 mm base to inlet | Pfeiffer manual |
| Transfer arm | 88.1 mm carriage, 1118.6 mm air side | Nor-Cal MLR page; the motorized LPP40's envelope comes with its quote |
| Load lock, tray, carriers, aperture plate | as drawn | agent-proposed custom parts |
| Batch steps (pump-down 12 min, rates) | see throughput.py | assumptions; the first build measures them |
| Fe accuracy at 1 nm | 10 % or 0.1 nm | requirement (REQ-201); POC-201 tests it |

## 8. BOM and cost

[`bom.csv`](bom.csv) lists the evaporator's 55 parts at qty 0 (an option, outside the baseline total); each
note ends "Evaporator option (ping I, DEC-202)". `bom/rollup.py` reads it as the `substrate` module, and
the scenario "Science case + catalyst evaporator" in `bom/budget.yaml` adds every line at one set.

| Group | Lines | Parts, low to high |
|---|---|---|
| Chamber: two 10 in. CF crosses, nipple, flanges, reducers, spool, gaskets, bolts, viewports | SB01 to SB15 | $21,250 to $27,000 |
| Source: Telemark 244-28 gun, ST-6 supply, sweep, feedthroughs, indexer, shutter drive, liners, Fe, Al2O3 | SB16 to SB27 | $47,572 to $68,572 |
| Thickness monitor: STM-2 (USB, built-in oscillator), sensor, crystals | SB28, SB30, SB31 | $2,752 |
| Motion: motorized transfer arm (UHV Design LPP40) | SB32 | $9,000 to $16,000 |
| Vacuum: gate valve, HiPace 300, scroll pump, gauges, valves, chiller, foreline | SB33 to SB46 | $44,459 to $44,859 |
| Made here: load lock, lid, tray, carriers, pedestal, flipper, frame, interlocks | SB47 to SB54 | $10,500 to $21,000 |
| Coupons: wafers, scribe-and-cleave kit | SB55, SB56 | $1,191 |
| **Total** | 55 | **$136,724 to $181,374** |

- **Price basis:** 38 lines were read from vendor pages on 2026-12-12 by the parts agent
  ([`research/evaporator_parts_raw.csv`](research/evaporator_parts_raw.csv), 65 rows with alternatives);
  17 are estimates, and they carry 64 % of the high total. The six quote-only items (the crosses, the gun,
  the supply, the sweep, the indexer and the transfer arm) are estimated from NASA purchase records and
  similar parts, and have drafts for Sterling to send in
  [`outreach/vendors/telemark-2026-12-12.md`](../../outreach/vendors/telemark-2026-12-12.md) and
  [`outreach/vendors/kurt-j-lesker-evaporator-2026-12-12.md`](../../outreach/vendors/kurt-j-lesker-evaporator-2026-12-12.md).
- **Vendors:** Kurt J. Lesker (23 lines) and Ideal Vacuum (11) carry most of it; Telemark (7) for the
  source. DigiKey and McMaster-Carr do not sell e-beam sources, CF chambers or turbos; the made parts' bar
  stock, the frame and the foreline hardware go to McMaster-Carr first.
- **Long lead:** the ST-6 supply, 8 to 10 weeks after order (NASA notice, July 2026), and the QCM sensor and
  STM-2 monitor, 6 to 7 weeks. The supply needs 208 V three-phase at 23 A.
- **Against the budget** ([`bom/cost.md`](../../bom/cost.md), as rolled up since the integration of
  2026-12-18): the science case alone requests $847,601 to $1,277,652; with the evaporator, $984,326 to
  $1,459,026, **$59,026 over** NSF 27-500's $1.4M line at the high end, and $102,298 over with option C's tube
  as well ([`catalyst-module/out/arrangements.md`](catalyst-module/out/arrangements.md)). Personnel rates there
  are placeholders, not BYU's. (This bullet said $915,109 to $1,340,418, under the line, before the roll-up
  grew.)

## 9. Questions

For Rob (drafted in [`outreach/substrate/rob-questions-2026-12-12.md`](../../outreach/substrate/rob-questions-2026-12-12.md)):

1. Which tool and recipe make today's 50 to 70 nm Al2O3, and did forests change when the group moved from
   e-beam to sputtering?
2. Is the Fe still made in JIM from an alumina-coated W basket? Base pressure, rate, tooling factor, and the
   last check against AFM?
3. How large is the run-to-run Fe spread, and how much of the growth spread does Rob put on the catalyst?
4. Would blanket coupons (no lithography) do for the instrument's questions, so both films go on in one
   pump-down?
5. Is a thickness wedge on one coupon useful, and over which Fe range (2 to 4, 0.3 to 0.5 or 7 to 8 nm)?
6. Is a 15 x 15 mm coupon, one a run, acceptable (BYU uses 3 cm squares)? Oxide or not, n-type (100)?
7. Has the Lesker ALD-150LX been tried for the barrier?
8. How was the catalyst varied in the AIST forest studies Rob co-authored, and does coupon aging in air
   matter?

For Sterling: accept or change DEC-201 (format), DEC-202 (evaporator as a budget option) and DEC-203
(e-beam). Should sputter-down be studied instead, because it avoids the flip? Should the evaporator go in
the baseline budget?

## 10. Visuals

- Concept clip: [`cad/out/clip/`](cad/out/clip/) (`evaporator_concept.mp4`; YouTube ID in
  [`V4-HANDOFF.md`](V4-HANDOFF.md)). Every part comes from `model.build()`; the plume and the thickness inset
  are drawn. Tag: RENDER, concept, agent-proposed.
- Figures: [`figs/out/coupon_spread.png`](figs/out/coupon_spread.png) and
  [`figs/out/coupon_count.png`](figs/out/coupon_count.png) (SIMULATED), drawn with ping C's
  `media/figures-v3/style.py`, whose checks pass.

## Rebuild

```bash
# thermal runs (system python with numpy and scipy, CadQuery venv for the mesh; about 2.5 min a coarse case)
RUN1_PY312=/tmp/cadvenv/bin/python python3 design/substrate/thermal/coupon_field.py \
    --fea <checkout of claude/simulation-wave f041611>/simulation/thermal-fea --level coarse \
    --sizes 15 --carriers quartz --tsets 950 --out /tmp/coupon_out
/tmp/cadvenv/bin/python design/substrate/coupon/trade.py
/tmp/cadvenv/bin/python design/substrate/figs/coupon_trade.py
python3 design/substrate/throughput.py
xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python design/substrate/cad/model.py --out design/substrate/cad/out
xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python design/substrate/cad/render.py
# the figure clip (the two figures, 8 s each), from design/substrate/figs/out
ffmpeg -y -loop 1 -t 8 -i coupon_spread.png -loop 1 -t 8 -i coupon_count.png -filter_complex \
    "[0:v]scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:white,setsar=1,fps=24[a];[1:v]scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:white,setsar=1,fps=24[b];[a][b]concat=n=2:v=1:a=0,format=yuv420p[v]" \
    -map "[v]" -c:v libx264 -crf 20 -movflags +faststart coupon_trade.mp4
# provenance for cad/out (move the ignored STL folders, plain STEP files and clip frames out first)
python .claude/skills/provenance/scripts/manifest.py write design/substrate/cad/out --cmd "<the model and render commands above>" \
    --sources design/substrate/cad/model.py design/substrate/cad/render.py
```

Units are millimeters in the model and its exports.
