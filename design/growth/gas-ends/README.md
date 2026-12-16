# The gas train's ends for option C: exhaust, backflow and pressure protection, water addition

Issue 84 (Sterling's request of 2026-12-16) asked for the two ends of option C's gas train (the proposed hot-wall
baseline, DEC-340, PR 87 and PR 89). Until now they were placeholders: SF25 at quantity 0 ("stainless poppet
check valve ... or an oil bubbler"), tube pressure limits that said "relief and bubbler set the hardware
limit", and a fault table that named an oil bubbler. There was no way to add water, although PR 89's sweep
predicts about 7 times taller forests with 100 ppm of water.

**Status:** designed, costed and checked by agents on 2026-12-16. Agent-proposed and not yet reviewed
(DEC-370 to DEC-372 are proposals). Nothing has been bought, and no vendor has been contacted; the
questions for vendors and BYU EHS are drafts in [`outreach/gas-ends/`](../../../outreach/gas-ends/README.md).

## In short

- **Exhaust:** the gas leaves the tube through a soot and tar trap, a spring check valve, a flashback arrestor
  and an oil bubbler with a float check, then runs in a stainless line. The line ends open, with an air gap,
  in the enclosure's exhaust collar. Two 0.5 psig relief valves have their own line to the same collar. The
  exhaust is diluted to 1.6 % of the lower flammability limit (LFL); nothing is burned.
- **Pressure:** the tube runs at 1.15 to 1.29 kPa gauge across the 1,000 to 1,700 sccm window. A pressure
  transmitter and the software stop gas and heat above 2.5 kPa (F10), the reliefs open at 3.45 kPa, and a
  hardwired pressure switch opens the safety chain at 4.5 kPa (F24). The quartz tube's limit is 20.7 kPa
  (3 psig).
- **Water:** argon from a 50 sccm mass flow controller bubbles through water in a 150 mL stainless saturator,
  held at 10 °C by a thermoelectric cold plate, and joins the process gas 150 mm before the tube. It sets 10
  to 408 ppm at 1,700 sccm, to about 2 % above 50 ppm. The Vaisala hygrometer at the exhaust checks it.
- **Cost:** exhaust lines GE01 to GE19 total 2,993 to 4,715 USD; water lines GW01 to GW16 total 4,787 to
  6,017 USD. Three lines are still to source: a hydrogen-listed pressure switch (GE18), the bubbler's clamp
  and base (GE19) and the saturator's cold block (GW16).
- **Safety check:** 11 failure scenarios, 44 checks, 2 residual risks for EHS: a cracked tube, and a
  regulator failing open (about 2 s above 25 % of the LFL). The check also found that losing instrument air
  stops the purge.

## The parts in flow order

```
 H2, C2H4, Ar MFCs ──► header ──► mixing tee GW13 ──► quartz tube through two MTI OTF-1200X-S ──► KF50 tee GC06 ──► reducer GE01 ──► KF40 cross G22
                                     ▲
 Ar ──► MFC-W GW01 ──► saturator GW03 (10 °C: cold plate GW08, controller GW09) ──► 2 um filter GW11 ──► check valve CV-W GW12 ──► VW1, VW2 GW02

 KF40 cross G22
   +Y  screen GE02 ──► trap GE03 ──► check valve CV-E1 G112 (7 mbar) ──► adapter GE04 ──► arrestor FA-1 GE05 ──► bubbler GE07 ──► 1/2 in. line GE09 ──► open end in the exhaust collar
   +X  tee GE12 ──► reliefs RV-1a and RV-1b GE10 (0.5 psig) ──► tee GE15 ──► 3/8 in. line GE16 ──► open end in the exhaust collar
   -Y  tee GE12 ──► pressure transmitter PT-1 GE17 and pressure switch PS-1 GE18
   -X  hygrometer G44 (Vaisala DMT153)
   -Z  pump valve G39 (leak checks only), through a cutout in the deck
```

![The exhaust end in the CAD model](out/cad/gas_ends_exhaust.png)

The CAD model ([`cad/model_ends.py`](cad/model_ends.py)) adds 56 parts to option C's model, each named with its
BOM line; [`out/cad/checks.md`](out/cad/checks.md) records its 17 checks (no interference, clearances to the
furnace shells, the wet side below the mixing tee, the open ends in the collar), all passing. The short clip of
both ends (21 s) is on YouTube, unlisted:
[youtube.com/watch?v=1rGPJ8oXWwk](https://www.youtube.com/watch?v=1rGPJ8oXWwk); how it was made is in
[`out/cad/README.md`](out/cad/README.md). The cross's bottom face is only 49 mm above the deck, so the main
outlet leaves through the rear port (+Y) and the pump valve takes the bottom port, through a cutout in the deck
plate.

## The exhaust end, part by part

| Part | Why it is there | Source |
|---|---|---|
| Oil bubbler with float check (GE07, Chemglass CG-4522-A-01, 441 USD) | Shows the flow, holds the tube slightly above the room (0.24 kPa of oil) so air cannot diffuse in, and its float closes if the tube pulls a vacuum, so oil cannot be sucked back. Labs that grow forests at 1 atm use a bubbler, BYU's current furnace included. | Robofurnace (Oliver et al. 2013), C. Davis 2025 BYU thesis, Chemglass ([`sources.md`](sources.md)) |
| Check valve CV-E1 (G112, Lesker CV0150SVQF, 7 mbar) | A second one-way barrier ahead of the bubbler, so air or oil needs two failures to reach the hot tube (REQ-374). It opens at 0.70 kPa, which sets most of the tube's back pressure. | Lesker part page |
| Soot and tar trap (GE03, Lesker PFI843KF40B) with a screen ring (GE02) | Catches soot and tars before they reach the check valve, arrestor and oil. The window carries 0.03 to 0.33 g/h, so the element lasts 150 to 1,500 h; it is changed when the clean pressure rises 0.3 kPa. | [`out/sizing.md`](out/sizing.md) S7 |
| Flashback arrestor FA-1 (GE05, WITT 85-10 ES without non-return valve, 143-149) | Keeps a flame at the exhaust's open end from travelling back to the oil or the tube. The version without a non-return valve has a low pressure drop (0.38 kPa per slpm of air). | WITT data sheet; quote drafted |
| Reliefs RV-1a and RV-1b (GE10, Generant VRVI at 0.5 psig) | Vent the tube if the main outlet blocks, with no power, air or valve in their path (REQ-372). Two are needed: one passes only 6.2 slpm at the switch's pressure against 6.1 slpm in. | Generant's rated flow; flow curve requested |
| Pressure transmitter PT-1 (GE17, Setra 264, +-12.4 kPa) | Feeds F10 (above 2.5 kPa) and F23 (below -1.0 kPa, or below 0.5 kPa for 10 s while gas flows, which means a crack or an open joint) | `control/envelope.yaml` |
| Pressure switch PS-1 (GE18, to source) | Hardware trip at 4.5 kPa when both outlets block: opens the safety chain and closes the purge-stop valve V6 while it is tripped (interlock property P10) | [`design/safety/interlocks.md`](../../safety/interlocks.md) note 7 |
| Open ends with an air gap in the exhaust collar (GE09, GE16) | The duct can neither pull on the tube nor block it if the fan stops (REQ-373, IF-24). | NASA NSS 1740.16; Glasgow's dilution box |

**Dilution rather than burn-off.** At the window's top the exhaust is 1.6 % of the LFL once mixed into the
collar's 150 cfm, counted in standard liters at BYU's 85.6 kPa. MTI's hydrogen furnace burns its exhaust at a
lit outlet tube, and commercial systems offer burn boxes. Both add a flame for no gain at these flows, so
DEC-370 leaves them out. BYU EHS is asked to confirm ([`outreach/gas-ends/byu-ehs-gas-ends.txt`](../../../outreach/gas-ends/byu-ehs-gas-ends.txt)).

**Routing.** All three lines (bubbler outlet, relief line, pump exhaust) end in the growth enclosure's
exhaust collar, which PR 86's site requirements put at 150 cfm or more (REQ-931). The collar's exact place in
the new lab layout, and so the line lengths (2.5 m assumed), are still open (IF-24).

![The tube runs at 1.2 to 1.3 kPa; no failure passes a third of its limit](out/figs/pressure_margins.png)

![Growth exhaust is 1.6 % of the LFL](out/figs/exhaust_lfl.png)

The sizing is in [`out/sizing.md`](out/sizing.md): the pressure ladder (S1), the outlet's pressure drop part by
part (S2), the reliefs (S3), a blocked tube (S4), cool-down suck-back (S5), dilution (S6) and the trap's load
(S7). A tube with both outlets blocked rises 1.55 kPa/s at 1,700 sccm, so F10 trips at 0.8 s, PS-1 at 2.1 s,
and the tube would reach its limit at 12.5 s. During cool-down the purge is 587 times the contraction; a
sealed tube would fall to -18.7 kPa.

## Water addition

Four routes were asked for, and two more were checked ([`out/water_options.md`](out/water_options.md) W2):

| Option | Verdict |
|---|---|
| (a) Saturator on a split argon line with an MFC, at a set temperature | **chosen**: 10 to 408 ppm at 1,700 sccm, about 2 % above 50 ppm, seconds to the tee, 4,800 to 6,000 USD |
| (b) Permeation tubes | too small: one tube gives 30,000 to 50,000 ng/min against the 273,000 needed for 200 ppm at 1,700 sccm, and an oven takes 1 to 2 h to settle |
| (c) Commercial vapor delivery (liquid MFC and evaporator, dew-point generator) | the smallest liquid controller starts at 5 mg/h, about 60 ppm here; dew-point generators are not specified for flammable gas |
| (d) Pre-blended moisture cylinders | one concentration per cylinder, blends found only to 100 ppm at +-10 %, and the water drifts as the cylinder empties |
| (e) DEC-303's 1 % O2 in argon, burned with the hydrogen | in option C only 7 to 50 % of the oxygen arrives as water; the rest is CO or still O2 ([`out/o2_water.md`](out/o2_water.md), Cantera with the CRECK mechanism) |
| (f) O2 through a room-temperature deoxo catalyst | untested here; catalysts hold water, so it would lag |

![Without a preheat, dilute O2 turns only 8 to 35 % of its oxygen into water](out/figs/o2_to_water.png)

**The design (DEC-371).** MFC-W (GW01, Alicat MC-50SCCM) meters dry argon into a 150 mL 316L saturator
(GW03 with GW04 to GW07). A TE Technology cold plate (GW08) and controller (GW09) hold it at 10.0 °C, at least
5 °C below the room, so nothing condenses downstream. The argon leaves at 14,097 ppm of water and passes a
2 um droplet filter (GW11), a check valve (GW12) and two normally closed valves (GW02) to a tee 150 mm before
the tube (GW13). For 10 ppm at 1,000 sccm MFC-W sets 0.70 sccm; for 200 ppm at 1,700 sccm, 24.1 sccm. At full
scale it reaches 408 ppm at 1,700 sccm and 680 ppm at 1,000 sccm, and 570 ppm with the saturator at 15 °C.
No flammable gas enters the vessel.

![The saturator line covers 10 to 200 ppm across the window](out/figs/water_range.png)

![The water line in the CAD model](out/cad/gas_ends_water.png)

**Accuracy.** About 2 % of the set point above 50 ppm and 7.9 % at 10 ppm, from the MFC (+-0.5 % of reading
plus 0.1 % of full scale), the process MFCs, the saturator's temperature (0.2 K) and pressure, and
saturation (W4). The DMT153 hygrometer is good to +-2 to 3 °C of frost point, so it reads 100 ppm as 79 to 126
ppm: it checks the line (F25 at a factor of two) but is not the reference. Vaisala does not list hydrogen or
ethylene for it; that question is drafted.

**Response.** The side stream stays saturated, so a new set point reaches the tee in about a second. The tube's
gas turns over in 55 to 94 s. Water on the walls is the slow part: 5 to 15 min to 90 % at the coupon (an
estimate, to be measured at commissioning).

**The twin's campaigns.** Water is a recipe variable (`water_ppm` on reduce and grow steps,
[`control/cntctl/schema/recipe.schema.json`](../../../control/cntctl/schema/recipe.schema.json)), checked
against the envelope's 0 to 300 ppm before every run. Because the walls take minutes, the twin should treat it
as a slow variable: set it when the reduce step starts, and order a campaign so that water changes in a few
large steps. Each run records the set point, the computed value with its uncertainty, the saturator's
temperature, and the hygrometer's dry baseline and reading ([`control/data-format.md`](../../../control/data-format.md)),
so the twin can fit on delivered water rather than the set point.

**What the literature did.** Hata et al. 2004 grew 2.5 mm forests in ethylene with 175 ppm of water at 750 °C
(Maruyama lab's summary); the full text was blocked, so how Hata added the water is not confirmed here.
AIST later held water near 1/1000 of the ethylene's molecules and ran 50 to 500 ppm in an automated reactor.
Hart's group used a wet hydrogen tank, a moisture cylinder and a bubbler, and Robofurnace made water from
dilute O2 in the hot zone. BYU's furnace in C. Davis's thesis runs argon, hydrogen and ethylene with bubblers
only as flow indicators. Quotes and links are in [`sources.md`](sources.md).

## Controls and interlocks

| Code | Trips when | Action |
|---|---|---|
| F10 OVERPRESSURE | PT-1 above 2.5 kPa (normal is 1.2 to 1.4) | safe stop: flammable gas and heat off, purge on; the reliefs carry the purge |
| F23 UNDERPRESSURE | below -1.0 kPa while the tube is closed, or below 0.5 kPa for 10 s while gas flows | safe stop: the tube is cooling unpurged, the pump valve is open, or it has lost its back pressure (a crack) |
| F24 TUBE_PRESSURE_TRIP | PS-1 at 4.5 kPa (hardware) | the chain opens, and the purge stops while the switch stays tripped |
| F25 WATER_DEVIATION | saturator more than 1 °C off, or the hygrometer outside half to twice the computed water (+-20 ppm) for 60 s after 10 min of settling | water valves closed, MFC-W to 0, safe stop |

Every safe stop now also closes the water line. The interlock model (`control/cntctl/interlocks.py`) gains
`tube_pressure_ok` and property P10, and still passes the exhaustive check over all 65,536 input cases. The
simulator models the pressure, the water line, and faults for a blocked outlet, a cracked tube, a dead cooler
and a dry saturator. `control/envelope.yaml` holds the pressure and water limits with their sources. All 92
control tests pass.

## Failure modes

[`out/failure_modes.md`](out/failure_modes.md) runs 11 scenarios through the interlock model and the sizing
numbers: power loss, power loss with the exhaust fan, instrument-air loss, the purge running out, a cracked
tube, the main outlet blocked, both outlets blocked, a normal cool-down, the pump valve opened on a full tube,
a regulator failing open, and the water line failing. Each is checked for tube pressure under half the limit,
no air meeting hot gas after one failure, exhaust under 25 % of the LFL, and detection. Two checks are not met:

- **A cracked tube** (row 5) lets air meet the hot gas at the crack. F23 stops gas and heat within 10 s for any
  crack wider than 1.6 to 2.7 mm² (smaller ones are found by the REQ-306 leak check before the next run).
  RISK-376.
- **A regulator and its MFC failing open** (row 10) takes the exhaust to 29 to 36 % of the LFL for about 2 s
  before F10 closes the valves. Excess-flow valves don't work at flows this small (design/safety), so the
  cylinder orifices, F10 and the detectors are the controls. RISK-372.

It also found that **losing instrument air stops the purge** (row 3): V6 is normally closed and held open by
SF1 with air. The tube is still held by the two one-way barriers, but the safety task should add a check valve
and a small air reservoir on V6's actuator.

## Design-for-X gas-safety items

The design-for-x skill's gas items (section 1), checked for the gas ends:

| Item | How the gas ends meet it |
|---|---|
| LFL values from the supplier's SDS | 4.0 % (hydrogen) and 2.7 % (ethylene) are typical values; check them against the supplier's SDS when the gas is ordered |
| Check valves and flashback arrestors where backflow or flame could travel | CV-E1 and the bubbler's float on the outlet; FA-1 between them and the oil; CV-W on the water line |
| Inert purge after growth | the cool-down purge is 587 times the contraction (REQ-374); the restart purges first |
| Exhaust to an EHS-approved lab exhaust, burn-off or dilution as EHS requires | dilution in the enclosure's 150 cfm collar (1.6 % of the LFL); EHS asked to confirm |
| Keep the quartz tube near atmospheric with a bubbler or relief | 1.15 to 1.29 kPa in growth; two 0.5 psig reliefs; PS-1 at 4.5 kPa |
| Metal tubing in flammable service, no plastic | 316 stainless lines and Swagelok fittings throughout; the glass bubbler has 1/2 in. compression fittings. PT-1's brass barbs are the exception (RISK-375): prefer a stainless, threaded transmitter |
| Leak test in assembly and start-up | the rate-of-rise check through G39 covers the tube and cross up to CV-E1 (REQ-306); F23 checks the back pressure in every run |
| Elastomer seals kept cool | the cross is about 0.5 m of path past the heated zone's end (0.3 m along the tube, 0.19 m down; `out/cad/points.json`) and the gas carries about 45 W of sensible heat at the window's top (agent estimate: 1.27 mmol/s, mean cp 49 J/(mol K), 725 K), so the FKM seals in CV-E1 and the KF joints sit near room temperature; the hygrometer needs the gas under 70 °C |
| Hazards in the risk register with BYU's matrix level | RISK-371 (II), RISK-372, 373 and 375 (I); RISK-374 and 376 are project risks. RISK-371 is level II, so it needs a person's review before anything is built |

## Records

- **Requirements:** REQ-371 (tube pressure window and its sensing), REQ-372 (passive relief), REQ-373 (air-gap
  discharge), REQ-374 (two one-way barriers, cool-down purge, trap), REQ-375 (flashback arrestor), REQ-376
  (water range), REQ-377 (water accuracy), REQ-378 (water line closed and no liquid in the tube).
- **Risks:** RISK-371 (air or oil drawn into the hot tube), RISK-372 (flammable exhaust), RISK-373 (both outlets
  blocked), RISK-374 (wrong water or liquid water), RISK-375 (sensors not listed for hydrogen), RISK-376 (MTI's
  200 sccm caution).
- **Decisions (proposed):** DEC-370 (the exhaust end), DEC-371 (the water source, superseding DEC-303 for
  option C), DEC-372 (the pressure and water faults).
- **Interfaces:** IF-24 (exhaust to the collar) and IF-25 (water line and hygrometer) in
  [`docs/interfaces.md`](../../../docs/interfaces.md).
- **BOM:** GE01 to GE19 and GW01 to GW16 in [`../bom.csv`](../bom.csv); SF25 in
  [`design/safety/bom.csv`](../../safety/bom.csv) now points here.

## Open questions

For Rob:

1. REQ-305 asks for water from 5 to 2,000 ppm; this line reaches 408 ppm at 1,700 sccm. Is 0 to 300 ppm (PR 89's
   window) enough? A 200 sccm MFC-W costs about the same and reaches about 1,500 ppm at 1,700 sccm (2,100 with
   the saturator at 15 °C), but 10 ppm would then fall below its control range.
2. Do your recipes add water today, and how do you know how much?
3. MTI cautions against more than 200 sccm through its quartz tubes (thermal shock), and the window runs 1,000
   to 1,700 sccm. Have you seen tubes crack at high flow?

For the build and the safety task:

4. `control/envelope.yaml` still caps hydrogen at 500 sccm, ethylene at 300 sccm and the total at 600 sccm, below
   the window. That belongs to PR 87 and PR 89.
5. PS-1 needs a switch listed for hydrogen (Group B), unless EHS rules the enclosure unclassified.
6. V6 should keep the purge on through an instrument-air outage (row 3).
7. The supervisor should refuse to open the pump valve G39 while the tube is hot or holds flammable gas (row 9).
8. Where the exhaust collar sits in PR 86's layout, and so how long the lines are.
9. Option C's deck plate needs the cutout for G39's pump line that the CAD model adds. G39 then sits at the
   cross's low point, so anything that condenses before the trap collects on its seat: look at it at the
   first leak checks.
10. The new GE and GW lines have no assembly steps yet: `design/growth/build/steps.json` covers G112 but none
    of them. Write them with the assembly-instructions skill, replayed on [`cad/model_ends.py`](cad/model_ends.py),
    before the first build.

## Files

| File | What it is |
|---|---|
| [`params.yaml`](params.yaml) | every input, with its source or "agent-proposed" |
| [`sizing.py`](sizing.py), writes [`out/sizing.md`](out/sizing.md) | exhaust sizing, S1 to S7 |
| [`water_options.py`](water_options.py), writes [`out/water_options.md`](out/water_options.md) | water options, design, accuracy, response, cost |
| [`o2_water_check.py`](o2_water_check.py), writes [`out/o2_water.md`](out/o2_water.md) | Cantera check of DEC-303's O2 line |
| [`failure_modes.py`](failure_modes.py), writes [`out/failure_modes.md`](out/failure_modes.md) | the failure-modes check |
| [`figures.py`](figures.py), writes [`out/figs/`](out/figs/) | the four figures |
| [`cad/`](cad/), writes [`out/cad/`](out/cad/) | CAD of both ends, stills, clip and checks |
| [`sources.md`](sources.md), [`sources/`](sources/) | sources and the raw research notes |
| [`inputs/`](inputs/) | option C's gas histories and window sweep from PR 89 |

To rebuild: `python3 sizing.py`, `water_options.py`, `failure_modes.py` and `figures.py` in this folder, then
the CAD scripts in `cad/` (Python 3.12 with CadQuery; see the cad-and-visualization skill). The Cantera check
needs Cantera 3.2 and the CRECK mechanism in `simulation/coupled-cht/chem`.
