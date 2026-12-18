# Hand-offs from run 5 (power, heat and utilities)

Run 5 edits only `simulation/power-utilities/`. Each item below names the file another task or the
integration pass should change, the exact change, and why. Numbers are from
[`out/run_model.json`](out/run_model.json) (summary in [`out/summary.md`](out/summary.md));
they are simulation results, not measurements. Nothing here has been sent to anyone: drafts to vendors
or BYU are for Sterling to send.

## H1. Stage supply G84 is too small (growth)

- **Target:** [`design/growth/bom.csv`](../../design/growth/bom.csv), line G84 (now "Heater power supply,
  programmable DC, 20 V 10 A (TDK-Lambda Z20-10-U)", DigiKey 285-2199-ND).
- **Change:** a 20 V 20 A (400 W) supply of the same Z+ family (Z20-20 with the same interface suffix, or
  equal), with the fully specified DigiKey page, price and lead time found by the bom-and-sourcing skill
  (not looked up here). Then rerun `python bom/rollup.py`.
- **Reason:** the stage model needs 12.9 A at 9.6 V (124 W DC) to hold a 750 C substrate in the growth gas
  (Ar 400, H2 200, C2H4 100 sccm), 13.8 A at 900 C, and 15.9 A at 900 C in He/H2
  ([`out/stage_heater_nominal.json`](out/stage_heater_nominal.json)). On the REQ-310 recipe the 10 A
  supply stalls at 480 C. TDK's Z+ datasheet lists the Z20-20 (0 to 20 V, 0 to 20 A, 400 W) at 81 %
  efficiency at 100 VAC with a power factor of 0.99 ([`literature/sources.md`](literature/sources.md),
  3.9), so at full output it draws about 5.0 A at 100 VAC and 4.2 A at 120 V. The budget carries 5.5 A,
  and circuit C2's nameplates sum to 11.0 A (16 A limit).

## H2. Ask HeatWave about current, not only power (growth, draft only)

- **Target:** [`outreach/growth/heatwave-102746-stage-heater.txt`](../../outreach/growth/heatwave-102746-stage-heater.txt),
  question 3.
- **Change:** append to question 3: "Our model of the button on a quartz carrier needs about 13 A at a
  750 °C substrate (button near 855 °C) and up to 16 A at 900 °C in helium and hydrogen, above the 9.5 A
  your drawing lists at 1200 °C in vacuum. What is the button's maximum continuous current, and does a
  cooler element allow more?"
- **Reason:** in 1 atm of gas the button runs cooler but at more current than any operating point on the
  drawing. The 101470-03 connectors are rated 20 A (Run 10's
  [`part_ratings_compiled.csv`](../validation-data/thermal/part_ratings_compiled.csv), HeatWave accessories
  page 7.1.1) and the feedthrough's power pins 20 A, so the open question is the button's element. POC-302
  measures it.

## H3. REQ-310 cycle: the purge-out sets the cool step (growth, safety; Rob and Sterling decide)

- **Target:** [`design/growth/analysis/sizing.py`](../../design/growth/analysis/sizing.py), S8.
- **Change:** replace the step "cool stage to 150 C in Ar, 8 min" with "cool to 50 C and purge out 6 cell
  volumes in Ar: 14.1 min at 1000 sccm (2.92 L), 7.0 min at 2000 sccm, then limited by the stage's
  13.5 min (1000 sccm) or 12.8 min (2000 sccm) to 50 C". S8's total becomes 41.9 min (34 runs a day), not 35.
- **Reason:** the baseline recipe (`control/recipes/baseline-grow-and-indent.yaml`) cools below 50 C,
  under the 60 C robot-pick limit, and purges 6 volumes after flammable gas; S8 has neither. The Monte
  Carlo gives 41.9 (41.9 to 45.9) min, 10.5 % of samples over 45 min; with the cool and purge-out at
  2000 sccm (G26's full scale), 40.9 (37.2 to 45.0) min and 4.7 %. With the safety calculation's 4.31 L,
  48.7 min at 1000 sccm. The samples over 45 min are the ones with a heavy stage: its heat capacity
  (20 to 35 J/K, agent-proposed) has a rank correlation of +0.80 with the cell time
  ([`out/sensitivity.md`](out/sensitivity.md)), so the carrier's and clamp's mass is worth keeping low.
- **Target:** [`requirements/requirements.yaml`](../../requirements/requirements.yaml), REQ-310 `source`.
- **Change:** append "; run 5 (simulation/power-utilities) gives 41.9 min with 6 volumes of 2.92 L purged
  at 1000 sccm (P95 45.9 min), 40.7 min at 2000 sccm (P95 45.0 min), 48.7 min with 4.31 L at 1000 sccm".
  The 45 min stays; whether the REQ-310 recipe cools at 2000 sccm is a decision (decisions.csv).

## H4. Cell volume: one number for IF-12 (safety, growth, control)

- **Target:** [`docs/interfaces.md`](../../docs/interfaces.md), IF-12, and
  [`control/envelope.yaml`](../../control/envelope.yaml) `tube.volume_L` (now 1.66 L, "placeholder: 46 mm
  bore x 1.0 m quartz tube").
- **Change:** pick one volume for the growth module with its lines (IF-12 says 2.92 L; the safety
  calculation uses 4.31 L), write it in both places, and point the envelope's source at IF-12.
- **Reason:** the volume sets the purge-out and so the cycle time (H3): 6 volumes take 14.1 min at
  1000 sccm with 2.92 L and 20.8 min with 4.31 L. The envelope's 1.66 L belongs to the earlier hot-wall
  tube and makes `cntctl`'s own time estimate short.

## H5. The open-below check should read the stage, not the furnace (control)

- **Target:** [`control/envelope.yaml`](../../control/envelope.yaml), `handling.open_below_C` (100 C), and
  the fault text in `control/cntctl/supervisor.py` ("furnace at ... C").
- **Change:** say the limit applies to the substrate stage's thermocouple (G11), not to the preheat
  furnace, and read that channel in the supervisor's check.
- **Reason:** REQ-310 keeps the preheat furnace at 750 C all day, so a check on the furnace would stop
  every unload. The stage reaches 100 C 8.7 min after the heater goes off (1000 sccm Ar) and 50 C after
  13.5 min. `envelope.py` also estimates cooling at 10 C/min; the cold-wall stage averages about 75 C/min
  to 100 C.

## H6. REQ-932 and the facility file: seven dedicated circuits (facility)

- **Target:** [`requirements/requirements.yaml`](../../requirements/requirements.yaml), REQ-932 `statement`.
- **Change:** "four more 120 V 20 A dedicated circuits" becomes "five more 120 V 20 A dedicated circuits
  (control panel, robot charger, in-situ optics and computers, mechanical testing, and the cell's chiller
  unless building process water cools it), a general-purpose 120 V 20 A outlet for the HEPA enclosure".
- **Target:** [`facility/requirements.md`](../../facility/requirements.md), "Electrical (REQ-932)" table.
- **Change:** replace the "Instrument" row's "Four dedicated" with the five above; add a row "Receptacles:
  NEMA 5-20R; single 5-20R for the furnace (NEC 210.21(B)(1))"; add a row "Lockable disconnect: one
  lockout point for seven circuits is simplest as a small panelboard at the instrument with a lockable
  main on one feeder (6.7 kVA of nameplates: a 40 A 120/240 V or 30 A 120/208 V feeder,
  agent-proposed)"; and link [`facilities.md`](facilities.md) for loads per circuit.
- **Reason:** every circuit's simulated peak, and its nameplate sum, is under 16 A
  ([`facilities.md`](facilities.md)). 208/240 V is not needed: at 120 V the robot charger keeps the battery
  above 82 % state of charge. The furnace and the stage supply keep their own circuits (C1, C2).

## H7. Cooling water numbers (growth owns IF-13)

- **Target:** [`docs/interfaces.md`](../../docs/interfaces.md), IF-13, and the "Water and cooling"
  paragraph of [`facility/requirements.md`](../../facility/requirements.md).
- **Change:** add "Heat to the water 51 W mean and 105 W peak on the REQ-310 cycle (Monte Carlo P95
  126 W), 127 W infiltrating at 900 C. A recirculating chiller of at least 200 W at 20 C, or process water
  at 0.5 to 1.0 L/min (1.8 K rise at 1 L/min). The G50 coil drops 26 to 41 kPa at 1 L/min."
- **Target:** [`design/growth/bom.csv`](../../design/growth/bom.csv): a chiller line, if a chiller is
  chosen. Candidates and their power are in [`data/options.csv`](data/options.csv) (NB3 rows); a
  thermoelectric unit (ThermoCube 400, 7 A at 100 VAC) adds 0.3 to 0.6 kW to the room, a compressor unit
  0.5 to 0.95 kW (mean, estimated).
- **Reason:** IF-13 is open and no BOM has a chiller; the chiller is the biggest unknown in the energy
  total (4.4 to 22.8 kWh a day).

## H8. Put the supervisor and switch on the UPS bus (safety, control)

- **Target:** [`design/safety/bom.csv`](../../design/safety/bom.csv) SF12 note and
  [`control/bom-control.csv`](../../control/bom-control.csv) E812 (DDR-30G-5 for the supervisor Pi and SSD)
  and E813 (network switch).
- **Change:** feed E812 and E813 from the SF12 27.6 V bus instead of E811.
- **Reason:** REQ-920's alarms must reach a person within 5 min, which during an outage needs the
  supervisor and the network unless the building's paging path carries them. Both accept the bus range
  (DDR-30G-5 9 to 36 V in; the switch 12 to 48 V) down to the 22 V battery-low trip. Runtime at end of
  life, with IEEE 485 factors: 1.9 h (40.7 W), against 3.6 h for the safety loads alone; REQ-932 asks
  30 min. Keep the PLC, the MFCs, the contactor coils and the pilot solenoids off this bus: 27.6 V float
  is above their ratings (P1-540 24 V +/-2 %; Alicat MC 12 to 24 V; WEG CWBS coils and Swagelok pilots at
  most 26.4 V), as found in [`data/nameplates/growth_control_notes.md`](data/nameplates/growth_control_notes.md), item 4.

## H9. Lines missing from the BOMs (control, robotics, mechanical, growth)

| Line in `devices.csv` | What | Proposed BOM | Power used here |
|---|---|---|---|
| NB1 | Operator and imaging workstation with monitor | control or in-situ | 40 to 150 W |
| NB2 | Semi-micro balance at the weighing station (robotics README, section 3) | robotics | 4 to 10 W |
| NB3 | Recirculating chiller (H7) | growth | modeled; candidates in `options.csv` |
| DS12 | 12 V 1 A supply for the UPLED driver (Thorlabs DS12 or equal; M10b's own note) | mechanical | counted in the LED's 4 to 5 W |

Each needs a fully specified link, price and lead time (bom-and-sourcing skill).

## H10. Standard or actual cfm (safety, facility; ask EHS and Matheson through Sterling)

- **Target:** [`requirements/requirements.yaml`](../../requirements/requirements.yaml) REQ-931 and the
  "Exhaust and ventilation" table of [`facility/requirements.md`](../../facility/requirements.md).
- **Change:** state that the 750 cfm are actual cfm at the instrument, and add "At Provo (86 kPa), 1 scfm
  is 1.18 acfm at 22 C; if the Matheson 1179F's 450 scfm is at standard conditions, the cabinet needs
  531 acfm and the total is about 830 acfm." Add the question to the Matheson draft
  ([`outreach/vendors/51-nippon-sanso-matheson.txt`](../../outreach/vendors/51-nippon-sanso-matheson.txt)):
  "Is the 450 scfm exhaust requirement at standard conditions, and at what reference temperature and
  pressure? Our lab is at about 4,550 ft."
- **Reason:** at BYU's altitude the difference is 18 %, enough to matter for a fan selection.

## H11. Make-up air in the facility request (facility; Rob, question 45)

- **Target:** [`facility/requirements.md`](../../facility/requirements.md), "Exhaust and ventilation" table,
  row "Room".
- **Change:** add "Make-up air design loads for 750 cfm of outside air: heating 13.4 kW (NOAA 99.6 %,
  -15.0 C, to 22 C), sensible cooling 8.0 kW (0.4 %, 35.0 C, to a 12.8 C supply); about $1,650 to $3,000
  a year to condition and move it (run 5). The instrument adds 0.9 kW mean and 1.9 kW (P95) 15 min peak
  to the room; make-up air supplied at 12.8 C absorbs 3.3 kW."
- **Reason:** the make-up air is the largest facility load the instrument creates (more than ten times
  the instrument's own 1.2 kW mean), and question 45 asks who pays for the building work.

## H12. Room temperature limit (in-situ and mechanical testing)

- **Target:** [`facility/requirements.md`](../../facility/requirements.md), row "Vibration and temperature".
- **Change:** when the in-situ and mechanical tasks set the limit, add the open-loop result: with no
  thermostat action the room would swing 1.7 to 3.6 K over day 1, at up to 0.11 to 0.58 K/min; the HVAC
  must hold it to the limit with the instrument's 0.9 kW mean and 2.0 kW peak.
- **Reason:** REQ-503 (in-situ drift below 1 um/min) and the indentation tests are sensitive to room drift;
  the run-to-run heat pulses are large enough to see if the thermostat is slow.

## H13. Measurements for the proof-of-concept plans (growth)

| POC | Add | Checks |
|---|---|---|
| POC-302 (stage heater in H2) | Log the Z+ supply's voltage and current readback at 650, 750, 850 and 900 C in Ar, Ar/H2 and the growth gas, and time the cool-down from 750 C to 50 C with the heater off | the stage model: 124 W at 12.9 A at 750 C in growth gas; Hart 2006's relative penalties; the stage heat capacity (13.5 min to 50 C at 27 J/K), which decides REQ-310's tail |
| POC-304 (gas, water, purge) | Coil inlet and outlet water temperatures and the flow, during a hold and a ramp; the exhaust O2 reading during the purge-out | heat to the water (105 W peak); the purge-out time (14.1 min for 6 volumes at 1000 sccm) |
| First furnace bake-out (POC-301 or commissioning) | Holding power at 750 C with a logging plug-in power meter or clamp meter | the furnace model's 189 W (Carbolite-based 162 to 324 W) |

## H14. Proposed decision rows (decisions)

- **Target:** [`decisions/decisions.csv`](../../decisions/decisions.csv); ids assigned at integration
  (the simulation block ends at DEC-607 today).
- **Change:** append these rows; all are agent-proposed until a person accepts them.

```csv
DEC-6xx,2026-12-11,growth,Stage-heater supply (G84),"keep the Z20-10-U (20 V 10 A, 200 W); a 20 V 20 A Z+ (400 W); a supply with a higher voltage and the same current","20 V 20 A Z+ (400 W), same family and interface","the stage model needs 12.9 A at 750 C in the growth gas and 15.9 A at 900 C in He/H2; the 10 A supply stalls at 480 C on the REQ-310 recipe; a higher voltage does not help a 0.7 to 0.9 ohm button; the 400 W unit draws about 5.0 A at 100 VAC and keeps circuit C2 under 16 A","REQ-301; REQ-310; REQ-932",agent-proposed,,simulation/power-utilities/out/stage_heater_nominal.json; simulation/power-utilities/out/run_model.json,
DEC-6xx,2026-12-11,growth,Flow for the cool and purge-out step of the REQ-310 cycle,"1000 sccm Ar (as in the recipe); 2000 sccm Ar (G26's full scale); pump-and-backfill purge-out (REQ-306)","none yet: for Rob and Sterling","at 1000 sccm the run takes 41.9 min (P95 45.9; 10.5 % of samples over 45); at 2000 sccm 40.7 min (P95 45.0; 4.7 %); with 4.31 L instead of 2.92 L, 48.7 min at 1000 sccm; pump-and-backfill would leave the stage's own cooling (13.5 min to 50 C) as the limit","REQ-310; REQ-306; IF-12",agent-proposed (options only),,simulation/power-utilities/out/run_model.json,
DEC-6xx,2026-12-11,facility,Branch circuits for the instrument,"six dedicated 120 V 20 A circuits as in REQ-932; seven (adding the chiller) plus a general-purpose outlet; a 208/240 V circuit for full-power robot charging","seven dedicated 120 V 20 A circuits plus a general-purpose outlet for the HEPA enclosure; six if building process water cools the cell; no 208/240 V","every simulated peak and every circuit's nameplate sum is under 16 A; at 120 V the robot charger keeps the battery above 82 % state of charge over a campaign day","REQ-932; IF-13; IF-16",agent-proposed,,simulation/power-utilities/facilities.md,
```

## H15. Work log (integration)

- **Target:** [`simulation/worklog.md`](../worklog.md).
- **Change:** copy the entry in [`worklog.md`](worklog.md) (this folder) to the top of the simulation work
  log at integration.
- **Reason:** the ten runs keep their logs in their own folders so their pushes do not collide.

## No change needed (checked)

- **24 V supplies:** the simulated peak bus loads are G82 41 W (HDR-150-24, 127 W at 115 VAC), E811 34 W
  (SDR-240-24), SF11 49 W (SDR-120-24) and SF12 10 to 12 W normal, 24.5 W in alarm (DRC-100B, 62 W load), with
  every device at its high value. None is near its rating.
- **Circuits C1 to C8** all under 16 A, including the worst case (3.02 kW total).
- **UPS:** REQ-932's 30 min is met with a large margin by SF12 and SF31 as they are.
