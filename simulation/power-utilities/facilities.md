# What BYU must provide: power, water, exhaust air and heat (run 5)

**Simulation, not validated by measurement (2026-12-11).** Numbers come from
[`out/run_model.json`](out/run_model.json) (summary in [`out/summary.md`](out/summary.md)); Monte Carlo
values are P50 (P5 to P95). This table adds numbers to the power, water and air rows of
[`facility/requirements.md`](../../facility/requirements.md), which stays the record; the edits it
needs are in [`HANDOFF.md`](HANDOFF.md). Gases, fire protection, network and space are covered there and
not repeated here. Lines marked *agent-proposed* need BYU's electrical or mechanical engineer.

## Electrical (REQ-932, IF-16)

All circuits 120 V, 20 A breaker. NEC 210.19(A)(1) and 210.20(A) limit a continuous load to 80 % of the
breaker, 16 A; 210.23(A)(1) limits one cord-and-plug unit to 16 A on a 20 A circuit; 210.21(B)(1) needs a
20 A receptacle when it is the only one on an individual circuit.

| Circuit | Serves (BOM lines) | Sum of nameplates, A | Simulated peak, A (worst case) | Mean, W | Receptacle at the instrument |
|---|---|---|---|---|---|
| C1, dedicated | Preheat tube furnace G1 (MTI OTF-1200X-S, 1.2 kW) | 10.0 | 6.8 | 454 | single NEMA 5-20R; MTI lists 120 VAC 20 A, plug to confirm on arrival (overview question 64) |
| C2, dedicated | Growth module: stage supply G84, scroll pump G40, 24 V supply G82, limit controllers G83 | 11.0 | 5.2 | 349 | duplex NEMA 5-20R (takes the 5-15P cords of G84 and G40); the G80 box hard-wired or by cord |
| C3, dedicated | Control and safety panel: 24 V supplies E811, SF11, SF12 (the UPS), PLC, supervisor computer, network switch | 6.3 | 1.1 | 98 | hard-wired from the lockable disconnect, or one 5-20R |
| C4, dedicated | Robot charger R11 (MiR Charge 48V) at the dock | 14.0 | 11.1 | 316 | NEMA 5-20R at 120 V (half charging power, enough here: the battery stays above 82 % state of charge over a campaign day) |
| C5, dedicated | In-situ optics and computers: workstation, camera, backlight supply | 2.9 | 1.6 | 117 | duplex NEMA 5-20R |
| C6, dedicated | Mechanical test station: K-Cube supplies, LED driver, camera, balance, reed excitation | 1.7 | 0.8 | 35 | duplex NEMA 5-20R, feeding a fused power strip listed to UL 1363 |
| C7, dedicated | Recirculating chiller (no BOM line yet, IF-13); not needed if building process water is used | 12.0 | 4.0 | 348 | per the chiller's cord (NEMA 5-15P or 5-20P) |
| C8, general purpose | Labconco HEPA enclosure SF28 (3 A at 115 V), staffed hours only | 3.0 | 0.9 | 42 | any 5-20R |

| Item | Number | Basis |
|---|---|---|
| Whole instrument, mean | 1.20 kW; Monte Carlo 1.23 (1.09 to 1.39) kW | running campaign, 34 REQ-310 runs a day |
| Whole instrument, peak | 2.44 kW; Monte Carlo 2.47 (2.28 to 2.65) kW; 3.02 kW with every device at its high value, the preheater at 1000 C and a 0.6 kW chiller | 5 s steps; peak if a robot charging burst coincides with a stage ramp |
| Energy | 28.8 kWh a day; Monte Carlo 29.6 (26.2 to 33.3); 1.09 kWh per REQ-310 run | at Utah's average commercial price, 10.57 cents/kWh (EIA Electric Power Monthly, Table 5.6.A, September 2026), about $3 a day |
| Lockable disconnect | One at the instrument, within sight (REQ-932). With seven dedicated circuits, the simplest single lockout point is a small panelboard at the instrument with a lockable main, fed by one feeder. The nameplates sum to 6.7 kVA: about 28 A a leg at 120/240 V (a 40 A feeder after the 125 % continuous factor) or 19 A a phase at 120/208 V three-phase (a 30 A feeder) | *agent-proposed*; for BYU's electrical engineer |
| 208/240 V | Not needed. Full-power robot charging would need it (per the MiR notes, L6-15R; confirm with MiR) | robot keeps up at 120 V |
| Inrush | Not modeled (scroll pump and chiller compressor starts). Every steady peak leaves at least 8.9 A under the 20 A breaker | inverse-time breakers |

## Cooling water (IF-13, REQ-912)

The growth cell's copper coil (G50: two 10 ft lengths of 1/4 in. OD x 0.030 in. soft copper in series, 6.1 m)
removes most of the stage heater's power. Either a recirculating chiller in the growth BOM (circuit C7) or
building process water.

| Item | Number | Basis |
|---|---|---|
| Heat to the water | 51 W mean, Monte Carlo 50 (41 to 60) W; 105 W peak, 105 (87 to 126) W; 127 W while infiltrating at 900 C | 85 % (75 to 95 %) of the stage's DC power |
| Chiller, if used | At least 200 W of cooling at 20 C (*agent-proposed*, 1.6 x the 127 W peak); its own heat stays in the room (counted in the room load below) | candidates and their draw in [`data/options.csv`](data/options.csv) |
| Process water, if used | 0.5 to 1.0 L/min at the IF-13 supply temperature (20 C used here); supply and return with isolation valves and a strainer | warms 1.8 K at 1 L/min at the peak, 3.7 K at 0.5 L/min |
| Pressure drop through the coil | 26 to 41 kPa (3.8 to 5.9 psi) at 1 L/min; 5 to 8 kPa at 0.5 L/min; add the lines and flow switch G51 | Darcy-Weisbach, coiled-tube factor 1.3 to 2 |
| Interlock | Flow switch G51 into the safety controller; heater power cut on loss of flow | REQ-912 |

## Exhaust and make-up air (REQ-931)

| Item | Number | Basis |
|---|---|---|
| Exhaust | 750 cfm, non-recirculating (450 gas cabinet, 150 enclosure, 150 HEPA or snorkel station), fan status to the interlocks | REQ-931 |
| Standard or actual cfm | At Provo (86 kPa mean station pressure), 1 scfm (70 F, 14.696 psia) is 1.18 acfm at 22 C. Where a maker states scfm (the Matheson 1179F's 450 scfm), the fan must move 18 % more actual air | ERA5 station pressure; ideal gas |
| Make-up air | 750 cfm of 100 % outside air, keeping the room negative to the corridor | REQ-931 |
| Design heating load of the make-up air | 13.4 kW, from NOAA's 99.6 % temperature (-15.0 C) to 22 C | 362 W/K at Provo's air density |
| Design cooling load (sensible) | 8.0 kW, from NOAA's 0.4 % temperature (35.0 C) to a 12.8 C supply; latent small (0.4 to 1.0 MWh a year) | ERA5 humidity, 2015 to 2024 |
| Annual cost to condition and move it | $1,650 to $3,000 a year (supply tempered to what the room needs); $1,900 to $3,250 with a fixed 12.8 C discharge and reheat | gas $0.80 to $1.10 per therm, 80 % boiler; chilled water at COP 3.52; electricity 10.57 cents/kWh; fans 0.6 to 2.0 W per exhausted cfm (PG&E 2011) |
| Heat leaving with the enclosure exhaust | 334 W, Monte Carlo 334 (237 to 435) W | 50 to 90 % of the heat released inside the enclosure |

## Heat to the room

| Item | Number | Basis |
|---|---|---|
| Mean | 0.87 kW; Monte Carlo 0.90 (0.74 to 1.06) kW; 1.9 W/ft2 over the 42 m2 safety layout | everything not carried by the water or the exhaust |
| 15 min peak | 1.66 (1.30 to 1.89) kW; 3.7 W/ft2 | below the 5 to 25 W/ft2 ASHRAE range for labs (Frenze et al. 2005) |
| Instantaneous peak | 2.03 kW nominal; under 3.0 kW in the worst case | stage ramp, robot charging and chiller together |
| Can the make-up air absorb it? | Yes: 750 cfm supplied at 12.8 C absorbs 3.3 kW at a 22 C room | so the instrument needs no cooling beyond the make-up air if the supply is cool enough |
| Room temperature | Open loop (no thermostat), day 1 swings 1.7 to 3.6 K; a thermostat should hold the room within the limit the mechanical testing and in-situ tasks set (REQ-503, IF-08) | room heat capacity 1 to 5 times the air's |

## Emergency and standby power (REQ-920, REQ-921)

| Item | Number | Basis |
|---|---|---|
| Instrument UPS (SF12, in the BOM) | Safety loads in the alarm state, 24.5 W: 3.6 h at end of life with IEEE 485 factors (5.6 h new); with the supervisor computer, SSD and network switch added, 1.9 h; with the PLC too, 1.3 h | two Power-Sonic PS-1270 in series, DRC-100B; REQ-932 asks 30 min |
| What the outage leaves hot | Stage below 60 C 11 to 12 min after mains loss from 750 C (Ar purge at 200 to 2000 sccm); preheat furnace below 400 C after 1.2 h and 100 C after 4.9 h | `run_model.py`, `furnace.py` |
| Building | Exhaust fans on emergency or standby power if the building has it, so the purge vents during an outage (as in `facility/requirements.md`) | REQ-921 |
| Battery service | Replace the two 12 V 7 Ah batteries when a discharge test shows 80 % of rated capacity (the end of life the 1.25 aging factor assumes); comparable blocks are rated for a design life of up to 5 years at 20 C | TSEWG TP-4; Yuasa NP7-12 datasheet |

## If an option is chosen (quantity 0 in the BOM today)

| Option | Adds | Basis |
|---|---|---|
| Hydrogen generator (SF27, gas option C) | One 120 V 20 A circuit; deionized water; 600 W at full flow | maker's stated rating |
| Commercial DMA with Gas Cooling Accessory (M91) | One 120 V 20 A circuit; liquid nitrogen for the GCA (0.9 kVA) | TA site-preparation note |
| Hydrogen-rated TMA (M92) | One 120/208 V circuit (estimate; power not published) | estimate |
| Compressor chiller instead of a thermoelectric or small chiller | 0.5 to 0.95 kW mean (estimated), which also goes to the room | [`data/options.csv`](data/options.csv) |
