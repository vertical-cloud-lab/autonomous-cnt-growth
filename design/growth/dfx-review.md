# Growth module: design-for-X review

Round 2 of the concept model (commit e9bfdf1, vendor dimensions), reviewed 2026-12-09 by Claude (agent)
against the design-for-x skill. It is a concept review: no part has been built, ordered or quoted, and
every limit marked agent-proposed waits for Rob or Sterling. Gas safety detail belongs to the safety
task ([issue 25](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/25)); this file
lists what the growth design does about each hazard and what it hands to that task.

## 1. Safety

| Hazard (BYU class) | Where in this design | Before controls (consequence, probability, level) | Controls in the design | Owner of the rest |
|---|---|---|---|---|
| Explosion: air in a hot cell or tube holding H2 or C2H4 | cell, preheat tube, gate valve opening for the robot | 1-3 deaths, B, II | vacuum-tight CF cell; rate-of-rise leak test (REQ-306) and pump-and-backfill purge before any flammable gas; the gate opens only with the cell at 1 atm Ar and every flammable valve shut (interlock condition, to be built by issues 24 and 25); stage held below a set temperature (agent-proposed 200 C) for robot hand-off | issue 25: purge criteria, interlock list, what-if or HAZOP |
| Fire: H2 or C2H4 leak at a fitting | gas panel, tube seals | 1-3 deaths, B, II | 316 tubing and compression fittings only (G33, G52 to G56); NC shutoff per flammable line (G32); check valve per line (G55); leak test as an assembly step | issue 25: valve listing, gas detection, excess-flow devices, cylinders and cabinet (NFPA 55 and 45 as EHS decides) |
| Explosion: O2 mix and H2 on one manifold | gas panel, preheater | 1-3 deaths, A, II | O2 only as a certified 1 % mix in Ar (G62), at most 0.2 % O2 in the mixed gas at the worst setting (POC-304); check valves; mix and H2 meet only in the preheater by design | issue 25: confirm the limit and the interlocks |
| Fire: flammable gas in the pump and exhaust | pump (G40), vent branch (G42) | serious injury, B, II | pump used for purge and leak checks with inert gas, or after an Ar purge; atmospheric runs vent through G42 to the building exhaust | issue 25: exhaust treatment (burn-off or dilution) and whether the pump may ever see H2 |
| Pressure: quartz tube | preheat tube cantilevered into the cell | moderate injury, B, I | tube runs at about 1 atm, never pressurized; cell pumped only with the tube's far end closed and supported; tube held by two O-ring couplings, not clamped hard | issue 25: shielding if pumping with the tube in place is kept |
| Elevated temperature: furnace shell, cell walls, heater flange | furnace (1100 C), cell | moderate injury, C, I | cooling coil on all five cell arms (G50) with a flow switch (G51) in the heater interlock; sizing S5: walls would rise a few hundred kelvin uncooled | issue 25: guards and labels |
| Elevated temperature: seals cooked | tube seal, viewport, gate valve | serious injury (leak follows), B, II | model checks: O-ring 100 mm from the furnace body (limit 80), viewport glass 92 mm from the heater (limit 50), gate seal 223 mm (limit 60); FKM seals everywhere | this task (POC-302 measures wall and flange temperatures) |
| Elevated temperature: runaway heater | stage heater, furnace | serious injury, B, II | independent over-temperature controller with its own thermocouple and contactor on each heater (G83, G85, two each) | issue 24 and issue 25: wiring and test |
| Shock | furnace (120 V, 20 A, its own circuit), heater supply (G84), 24 V panel | serious injury, A, I | controls enclosure (G80); heater supply on a contactor; mains away from the robot path (controls box on the lower shelf) | issue 25: lockout point, circuit |
| Exposure: CNT dust when unloading and cleaning | carrier, tube and window cleaning | moderate injury, C, II | carrier leaves the cell on the robot fork and is opened in a hood; wet wipe for cleaning; NIOSH REL 1 ug/m3 (CIB 65, [doi:10.26616/NIOSHPUB2013145](https://doi.org/10.26616/NIOSHPUB2013145)) | issue 25: hood and handling SOP |
| Crushing: gate valve and robot fork | gate (pneumatic, 2.5 in.) | moderate injury, B, I | gate valve's own position indicators read by the controller; the robot moves only with the gate reported open | issue 23: robot risk assessment (ISO 10218, R15.08) |
| Laser | none in the growth module | n/a | n/a | issue 20 (in-situ sensors) |

The levels above come from BYU's matrix and are a first rating by the agent. The safety task owns the
register (`risks.csv` here lists only project risks), and a person reviews every level II row before
anything is built.

**Hand-offs to the safety task (issue 25)**, also listed as open questions in the README:

1. The Lindberg/Blue M Mini-Mite manual lists heating that releases flammable gas as non-intended use
   (vendor lookup, 2026-12-09). Check the MTI OTF-1200X-S manual for the same exclusion before
   choosing it, or say why a sealed tube with an inert-purged furnace body is acceptable.
2. The gate valve's actuator needs clean dry air: a new utility at the bench.
3. Whether the dry scroll pump may ever pump H2 mixtures, and where its exhaust goes.
4. Valve listing for H2 and C2H4 (McMaster's 8214K5xx solenoids do not list either; G32 is left to
   you).
5. Excess-flow limits per cylinder, gas detection, cabinet, regulators: not in this BOM.

## 2. In-situ measurement

| Sensor or access | Line of sight | Reference | Status |
|---|---|---|---|
| Side camera (issue 20) through the zero-length viewport (G17, Kodial, 65 mm view) | model check: clear to the forest's side face | height step on the carrier (to add, issue 20) | window clouding is RISK-303: add an Ar curtain or a shutter once issue 20 picks the camera |
| Top probe or top-down laser (issues 20 and 21) through the 2.75 in. top port | model check: clear to the forest top (8 mm probe) | n/a | top nipple and blank are placeholders (G19, G20) |
| Substrate temperature | thermocouple in the stage; offset calibrated in POC-302 | Al melting point (660.3 C) dot through the viewport | POC-302 |
| Water | hygrometer on the exhaust (G44) | stoichiometric water from the O2 mix | POC-304 |

## 3. Automation

- Software-addressable: every MFC (RS-232 or Modbus, G24 to G28), gate valve (24 V solenoid with
  position indicators, G16), pump valve (G39 with G41), run/vent valve (G34), heater supply (G84),
  furnace (MTI controller; check its remote interface, open), gauges and hygrometer through the DAQ (G81).
- Measured, not assumed: gate position (indicators), pressure, water, temperatures, gas flows (MFC
  readback). **Not yet measured:** shutoff valve positions (the G32 class has no position switch) and
  "carrier present" (camera through the viewport is the likely sensor; issue 20 and issue 23).
- Robot-friendly carrier: one size (44 x 32 x 1.6 mm fused quartz) that overhangs the 1 in. button so
  the fork tines pass beside it; 3.6 mm minimum transit clearance in the model (limit 3.0). To add with
  issue 23: chamfered carrier edges, a locating feature on the stage, a fiducial on the gate flange.
- Safe state on loss of power or network: every gas valve normally closed (G32, G39), heater on a
  contactor that drops out. The interlock chain itself belongs to issues 24 and 25.

## 4. Manufacture

| Custom part | Process and why | Stock |
|---|---|---|
| Deck (G71) | waterjet or mill, 6061, 1/2 in.: flat and stiff under the cell and furnace | larger than McMaster's stocked plate (unverified), so shop stock or a metals supplier |
| Shelf, gas panel (G72, G73) | waterjet or saw and drill, 6061, 1/4 in. | standard plate |
| Cell stands, furnace riser (G60, G61) | mill from 6061 bar | standard bar |
| Quartz tube cut (X1) | glass shop: cut the 1000 mm tube to 750 mm and fire-polish | MTI TQ25D1000 |
| Carrier (G30) | glass shop: cut and grind fused quartz plate to 44 x 32 x 1.6 mm | plate larger than McMaster's 1 x 1 in. sheet |

Everything else is bought: CF and KF vacuum hardware, compression fittings, valves, instruments. No
3D-printed parts on the bench (heat and gas). Drawings with tolerances are still to do for the deck
(stage hole position relative to the cell stands) and the carrier (width, which sets the tine
clearance).

## 5. Assembly

- Build order and insertion paths are replayed against the model by `check_assembly.py`
  (`build/steps.json`, section 3 of the README). The bench is built upright with no flips.
- Fastener families: 5/16-24 CF bolts (Lesker HBS31224200, measured on the vendor page) on every 4.5
  in. joint; 1/4-28 on the 2.75 in. joint (assumed); M8 claw clamps on the ISO63 joint (valve's tapped
  M8, from the vendor page); KF hinged clamps (hand); 1/4 in. compression fittings (9/16 in. wrench,
  assumed). Wrench access around the cross was checked only as the tool cylinders in the assembly
  check, not with a real wrench swing.
- Parts that could go in wrong: the gate valve has a preferred sealing side (atmosphere side toward
  the gate); the cooling coil and the run/vent valve ports are labeled in the steps.

## 6. Test

Each subsystem gets tested on its own, inert first, cold first:

1. Gas panel with Ar: pressure decay, MFC readback against setpoint (POC-304).
2. Cell and pump: pump-down, rate of rise at 1 Torr below 4 mTorr/min (REQ-306).
3. Heater in Ar, then H2/Ar (POC-302); furnace alone to 1000 C under Ar.
4. Start-up self-test, every run: MFCs answer and read zero, gauges plausible, gate indicators agree
   with the command, every interlock trips (instrument-control skill; issue 24 implements it).

## 7. Service

| Part | Fouls, wears or drifts by | How it comes out | Interval (agent-proposed until use shows) |
|---|---|---|---|
| Quartz preheat tube (G2) | carbon on the hot length | release both O-ring couplings, slide the tube 200 mm upstream out of the cell, open the split furnace, lift out; spare tube on the shelf | air bake at 800 C or swap, every 50 runs |
| Carrier (G30) | carbon | robot takes it out through the gate; air bake | each run or swap from a stack of 10 |
| Viewport (G17) | carbon film | unbolt one 4.5 in. CF joint, new gasket | when the camera's contrast drops (issue 20 sets the trigger) |
| Heater (G11) | deposits, element life | from below through the deck's 150 mm hole: unbolt the bottom flange, lower the stage | spare heater once POC-302 shows life |
| CF gaskets (G63, G65) | single use | with the joint | every opening |
| KF centering rings (G49) | compression set | hand clamp | yearly |
| MFCs (G24 to G28) | calibration drift | two compression fittings and the cable | yearly calibration at Alicat |
| Inline filters (G56) | particles | two fittings | yearly |
| Hygrometer (G44) | calibration | per Vaisala | per vendor |
| Pump tip seals (G40) | wear | per Agilent | per vendor |
| Thermocouples (G3) | drift at 900 C | feedthrough fitting | when the Al-dot check disagrees by more than 5 C |

## 8. Cost

`bom-summary.md`: $37.7k to $56.0k for the growth module (70 lines), against no target yet. Rob and
Sterling should set one from the MRI budget; the summary reports against it once set. Quote-only or
unpriced-by-vendor lines (heater, hygrometer, stage flange) are the largest uncertainty, and the vendor
task (issue 26) collects them.

## 9. Not checked

- Wrench swing and hand access around the cross (only tool cylinders in the assembly check).
- Vendor drawings for the furnace body, gate valve body, heater and stage flange: the model uses
  envelopes (marked agent-proposed in `cad/model.py`).
- Thermal and flow behavior near the substrate (simulation task, issue 22: a flow and heat model of the
  tube outlet and the cell would answer whether the 10 mm gap and cold walls quench the preheated gas).
- Interlock logic, gas detection and exhaust treatment (issues 24 and 25).
- Robot reach, approach and gripper (issue 23); the model only checks a fork envelope.
