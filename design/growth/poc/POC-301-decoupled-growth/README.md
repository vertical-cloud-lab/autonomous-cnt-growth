# POC-301: Do BYU's forests grow on a separately heated substrate fed by a hot-wall preheater?

| | |
|---|---|
| Subsystem | growth |
| Status | planned |
| Owner | a person in Rob Davis's group (to be named); plan drafted by Claude (agent), 2026-12-09 |
| Traces to | SQ-31, REQ-301, REQ-302, REQ-311, RISK-301, RISK-310, DEC-301, DEC-322 |

## Decision this de-risks

DEC-301 picks a hybrid reactor: a hot-wall tube furnace that only preheats the gas, feeding a cold-wall
cell whose substrate sits on its own heater. Reversing it after the cell, gate valve and heater are
bought costs most of the reaction-cell budget (about $8k to $12k of `bom.csv`) and the robot interface.
No one has grown BYU's catalyst this way. Meshot et al. (2009, ACS Nano 3, 2477,
[doi:10.1021/nn900446a](https://doi.org/10.1021/nn900446a)) decoupled preheat from substrate
temperature with another catalyst and recipe, and Giannetto et al. (2023, ACS Nanosci. Au 3, 182,
[doi:10.1021/acsnanoscienceau.2c00052](https://doi.org/10.1021/acsnanoscienceau.2c00052)) grew in a
cold-wall reactor with an added alkyne.

- **Pass:** order the cell hardware (G10 to G23, G35) and keep the hybrid.
- **Fail on height or quality only:** rerun with the preheat and gap (`tube_gap_to_carrier`) varied;
  if it still fails, fall back to option B in the README (a plain hot-wall tube, Robofurnace style,
  with the cell kept only as a load lock), and drop SQ-31.
- **Fail on the preheat effect only:** keep the hardware (it still gives fast heating, a side view and
  robot loading), but SQ-31 no longer supports it; say so in the proposal.

## Question and hypothesis

- Question: with gas preheated in a tube furnace and the substrate heated on its own a few centimeters
  downstream, does BYU's Fe/Al2O3 catalyst grow a forest comparable to the hot-wall reference, and does
  the preheat temperature change the growth rate?
- Hypothesis: at a substrate temperature of 750 C and a preheat of 750 to 850 C, the 10 min forest
  height is within 25 % of the hot-wall reference on the same catalyst batch, and turning the preheat
  off lowers the growth rate by at least 20 % (Meshot et al. 2009 report that preheating changes growth
  rate and catalyst lifetime; read as abstract only, so the 20 % is a guess to check).

## Pass/fail criteria (set before running)

| Criterion | Limit | Source of the limit |
|---|---|---|
| Forest height, decoupled vs hot-wall reference, same catalyst batch, 10 min growth | within +-25 % (mean of 3) | REQ-311 (agent-proposed tolerance, Rob to set) |
| Raman G/D ratio, decoupled vs reference | within +-20 % | REQ-311 (agent-proposed) |
| Area of the 16 x 16 mm catalyst square covered by aligned forest | at least 80 % | agent-proposed |
| Growth-rate change between preheat off and preheat 800 C at the same substrate temperature | at least 20 % | agent-proposed from Meshot et al. 2009 |
| Gas temperature on the tube axis at the heated zone's exit, 1200 sccm, zone at 750 and 1000 C | within 25 C of the zone set point | REQ-302 (agent-proposed tolerance) |
| Growth rate at 1200 sccm against 600 sccm at the same composition, preheat 800 C | records whether the shorter residence changes growth; no limit until Rob sets one | REQ-302 (open, docs/overview.md section 7a) |

## Setup

- Equipment (existing first): Rob's 1 in. tube furnace (BYU's growth recipe used a Lindberg/Blue M
  EW-33850, Hutchison 2008 thesis) as the preheater; a second furnace or a separately heated
  downstream stage as the substrate heater. Two stages, cheapest first:
  - **A (no purchase):** two furnaces in series on one tube, or a two-zone furnace if BYU has one.
    The first zone preheats; the substrate sits in the second at its own temperature. Tests the
    preheat effect, not the cold wall.
  - **B (cold wall):** the substrate on a Joule-heated, degenerately doped Si strip (10 x 40 mm,
    clamped between copper electrodes) in a small KF cross just past the furnace outlet, temperature by
    a thermocouple cemented to a twin strip and an optical pyrometer through a viewport (borrow both).
    Same geometry as the cell: tube outlet 10 mm upstream of the sample.
- Catalyst: BYU's standard e-beam Al2O3/Fe on Si, one deposition run for all samples (POC-303 shares
  the run).
- Parts to get (columns as `bom.csv`, notes = poc): KF40 cross and electrical feedthrough, copper
  clamps, doped Si strips, DC supply (borrow); about $600 to $1,200, plus the MFCs if Rob's existing
  rotameters can't hold the recipe.
- Time: stage A two days; stage B one week to build and two days to run.

### REQ-302 residence (added 2026-12-10, integration pass)

The chosen preheater falls short of REQ-302 on paper (fidelity task 8, RISK-310). The MTI OTF-1200X-S heats
200 mm and the TQ25D1000 tube is 20.5 mm ID: 66.0 cm3, so 0.88 s at 750 C and 0.71 s at 1000 C at 1200 sccm,
against the 1 s that REQ-302 asks (its source, sizing S2, assumed a 22 mm ID tube heated over 305 mm). MTI's
tube page also says "The flow rate for gases should be limited to<200 SCCM (or 200ml/min) to reduce thermal
shocks to the tube". This POC measures what the shortfall does before anyone changes the furnace, the tube,
the flow or the requirement:

- Rob's furnace stands in for the MTI unit in stage A; note its heated length and tube ID, and compute the
  residence at each flow (heated volume x 273.15 / T(K) / flow at standard conditions).
- A bare Type K thermocouple on the tube axis at the heated zone's exit reads the gas temperature at 200, 600
  and 1200 sccm of the growth mixture (Ar in its place for the first pass), zone at 750 and 1000 C.
- Run 1200 sccm only in a spare tube (G2 has one) that is inspected for cracks after each run, because of
  MTI's flow limit.

## Method

1. Reference: three 10 min growths at 750 C in the hot-wall furnace with BYU's recipe (H2 ramp, then
   C2H4 with H2; Hutchison 2008, Wood 2011), same catalyst batch.
2. Stage A: three growths with zone 1 at 800 C and zone 2 (substrate) at 750 C; three with zone 1 at
   room temperature.
3. Stage B: three growths with the strip at 750 C and the furnace at 800 C; three with the furnace off.
4. Measure height (SEM cross-section or optical side view), Raman G/D at three spots, and the covered
   area from a top photo.
5. REQ-302 residence: log the exit gas temperature at 200, 600 and 1200 sccm with the zone at 750 and 1000 C,
   then three growths at 600 sccm against the three at 1200 sccm (same composition, preheat 800 C).
   The CFD's prediction to check (run 2 of the simulation wave, PR 42; simulation): tube-outlet gas 42 C at
   1200 sccm and 39 C at 600 sccm (750 C set point, mixing-cup), quartz outer surface at the KF O-ring 45 C
   (1200 sccm). A thermocouple reading far above these means the outside-furnace convection assumed there is
   too high.
6. Exit-gas sampling (added 2026-12-11 from run 3 of the simulation wave; it is how the restated REQ-302,
   proposed in DEC-330, would be verified): a gas bag or syringe after the tube outlet, analyzed off-site by
   GC-FID/TCD, at preheat 700, 750, 800 and 850 C and 1200 and 600 sccm of the BYU feed, and from the hot-wall
   furnace at 750 C, with 1-butene, n-butane and propene in the GC method. It picks the kinetic mechanism and
   sets the dose scale for SQ-31. Predictions, written before the measurement
   ([`simulation/gas-chemistry/out/poc301/predictions.csv`](../../../../simulation/gas-chemistry/out/poc301/predictions.csv)):
   at preheat 750 C and 1200 sccm, methane 1,000 to 2,300 ppm with CRECK (wall bracket) against 44 to 55 ppm
   with AramcoMech 3.0 and Norinaga-Deutschmann; a reading above about 250 ppm favors CRECK. Sample the whole
   outlet flow (from the exhaust line or a small mixing volume), not a thin probe at one radius: single
   molecules leave the tube with 0.3 to 2.8 times the mean treatment's methane (run 2's parcel spread), while
   the mixed gas is within 13 % of it. With 25 to 1000 ppm O2 dosed, also read CO and water (run 3: most of
   the O2 leaves as CO with ethylene present; RISK-925).

Repeats: 3 per condition. Held constant: catalyst batch, gas flows, growth time, substrate temperature,
tube-to-sample gap.

## Safety

| Hazard (BYU checklist category) | Consequence | Probability (A-E) | BYU level (I/II/III) | Control |
|---|---|---|---|---|
| Fire and explosion: H2 and C2H4 leak or air in a hot tube | 1-3 deaths | A | II | Existing lab SOP for Rob's furnace; leak check before heating; purge with Ar before H2; exhaust to the building exhaust; safety task (issue 25) reviews stage B before first heat |
| Elevated temperature: furnace shell, hot strip, quartz | moderate injury | C | I | Guards, gloves, cool to below 200 C under Ar before opening |
| Cutting: quartz tube cracks from thermal shock at 1200 sccm (above MTI's 200 sccm limit) | moderate injury | B | I | Spare tube only, inspected after each run; tube covered by the furnace lid and end shields; flow ramped, not stepped |
| Shock: strip power supply | serious injury | A | I | Low-voltage DC supply (under 30 V), covered terminals |
| Exposure: CNT handling | moderate injury | B | I | NIOSH REL 1 ug/m3 (CIB 65): handle forests in a hood, wet wipe, nitrile gloves |

A person approves the lab SOP for stage B before any test with flammable gas: name, date and place to be
recorded here.

## Data and analysis

- Raw data: `poc/POC-301-decoupled-growth/data/<YYYY-MM-DD>_<run>.csv` (setpoints, flows, thermocouple
  logs) with SEM and photo files named by run.
- Analysis: `poc/POC-301-decoupled-growth/analyze.py`, producing `height_vs_condition.png` (mean and
  range by condition against the +-25 % band).

## Results (after running)

**What we learned:** not run yet.

| Criterion | Limit | Result | Pass/fail |
|---|---|---|---|
