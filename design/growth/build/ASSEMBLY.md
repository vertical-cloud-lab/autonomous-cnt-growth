# Assembly instructions: growth module (issue 19), concept round 2

Rev A. **Draft:** generated from [`steps.json`](steps.json) by `make_build_doc.py` and replayed against the CAD model and the BOM by `check_assembly.py` ([`check_assembly.txt`](check_assembly.txt)). Nobody has built from it yet; the first build is the final check. Callout letters are assembly classes (A custom, B bought, H hardware, W wires, G gas and vacuum fittings), not BOM ids.

![Finished module](../cad/img/overview.png)

## Before you start

**Tools:**

- 1/2 in. socket set and combination wrench (CF 5/16-24 bolts)
- 7/16 in. wrench (1/4-28 bolts)
- 13 mm wrench (M8 claw clamps)
- 9/16 in. and 1/2 in. wrenches (1/4 in. compression fittings)
- tube cutter, deburring tool, tube bender
- gap gauge for compression fittings
- torque-limited hex drivers for T-slot fasteners

**Consumables:**

- nitrile gloves, lint-free wipes, isopropanol
- anti-seize for CF bolts (stainless on stainless)

**Safety:**

- No gas connected until step 18; cylinders stay closed at the cabinet.
- Furnace and heater unplugged until the electrical check.
- Two people to lift the furnace and the deck.

Time: not estimated until a build has been timed.

## Parts

| Callout | Part | Qty | BOM line |
|---|---|---|---|
| A1 | Bench frame, 30 mm T-slot, 1470 x 600 x 750 mm | 1 | G70 |
| A2 | Shelf plate, 6061, 1/4 in. | 1 | G72 |
| B1 | Dry scroll pump, Agilent IDP-3 | 1 | G40 |
| B2 | Controls enclosure with DIN rail | 1 | G80 |
| B3 | DAQ, LabJack T7 | 1 | G81 |
| B4 | 24 V DC DIN-rail supply, Mean Well HDR-150-24 | 1 | G82 |
| B5 | Over-temperature limit controller, Omron E5CC | 2 | G83 |
| B6 | Heater power supply (programmable DC) | 1 | G84 |
| B7 | Heater safety contactor, two in series per heater | 4 | G85 |
| A3 | Deck plate, 6061, 1/2 in., 150 mm stage hole | 1 | G71 |
| A4 | Gas panel plate, 6061, 1/4 in. | 1 | G73 |
| A5 | Cell stands, 6061 (pair) | 1 | G60 |
| A6 | Furnace riser, 6061 | 1 | G61 |
| B8 | 6-way cross, 4.5 in. CF, Lesker C6-0450 | 1 | G10 |
| B9 | Button heater, 1 in., with post and shield | 1 | G11 |
| B10 | Stage flange, 4.5 in. CF, power and TC feedthroughs | 1 | G12 |
| B11 | Thermocouple probe, Type K, 1/16 in. Inconel | 3 | G3 |
| H1 | Copper gasket, 4.5 in. CF (pack of 10) | 2 | G63 |
| H2 | Bolt set, 5/16-24 x 2 in., stainless (pack of 25) | 2 | G64 |
| B12 | Viewport, 4.5 in. CF zero-length, Kodial | 1 | G17 |
| G1 | Reducer, 4.5 in. to 2.75 in. CF | 1 | G18 |
| G2 | Nipple, 2.75 in. CF, about 100 mm | 1 | G19 |
| G3 | Blank, 2.75 in. CF | 1 | G20 |
| H3 | Copper gasket, 2.75 in. CF (pack of 10) | 1 | G65 |
| H4 | Bolt set, 1/4-28, for 2.75 in. CF | 1 | G66 |
| G4 | Adapter, 4.5 in. CF to KF25 (tube inlet) | 1 | G13 |
| G5 | Adapter, 4.5 in. CF to KF40 (exhaust) | 1 | G21 |
| B13 | Cooling coil, 1/4 in. soft copper, 10 ft | 2 | G50 |
| B14 | Cooling water flow switch | 1 | G51 |
| A7 | Carrier, fused quartz, 44 x 32 x 1.6 mm | 1 | G30 |
| B15 | Si wafer, 100 mm (coupons 20 x 20 mm) | 1 | G31 |
| G6 | Nipple, 4.5 in. CF to ISO63-K, 4.31 in. | 1 | G35 |
| H5 | Centering ring, ISO63, FKM | 1 | G37 |
| H6 | Claw clamps, ISO63-K to tapped ISO63-F (set of 4) | 1 | G38 |
| B16 | Gate valve, 2.5 in., pneumatic, ISO63-F | 1 | G16 |
| G7 | Tube coupling, KF25 to 1 in. O-ring (cell side) | 1 | G14 |
| B17 | Tube furnace, MTI OTF-1200X-S, 1 in. | 1 | G1 |
| B18 | Quartz tube, 25 x 20.5 mm, cut to 750 mm | 1 | G2 |
| G8 | Tube coupling, KF25 to 1 in. O-ring (inlet) | 1 | G15 |
| G9 | Tee, KF25 (gas in, thermocouple) | 1 | G36 |
| G10 | Tee, KF40 (exhaust) | 1 | G22 |
| B19 | Convection gauge, KF40, Lesker KJL275808 | 1 | G43 |
| G11 | Bellows, KF25, 20 in. | 1 | G23 |
| B20 | Angle valve, KF25, pneumatic, normally closed | 1 | G39 |
| B21 | Pilot solenoid, 24 V DC, for B20 | 1 | G41 |
| G12 | Reducers, KF40 to KF25 and KF25 to KF16 | 1 | G47 |
| H7 | KF clamps and centering rings (8 joints) | 1 | G49 |
| B22 | Hygrometer, dew point to -80 C | 1 | G44 |
| G13 | Vent branch: NC valve, check valve, KF25 fittings | 1 | G42 |
| B23 | MFC, C2H4, 1 SLPM, Alicat MC | 1 | G24 |
| B24 | MFC, H2, 1 SLPM, Alicat MC | 1 | G25 |
| B25 | MFC, Ar, 2 SLPM, Alicat MC | 1 | G26 |
| B26 | MFC, He, 1 SLPM, Alicat MC | 1 | G27 |
| B27 | MFC, 1 % O2 in Ar, 100 sccm, Alicat MC | 1 | G28 |
| B28 | Shutoff valve, NC, 24 V DC, H2 and C2H4 rated | 5 | G32 |
| G14 | Tube, 1/4 in. 316, 6 ft | 4 | G33 |
| G15 | Tee, 1/4 in. tube, 316 | 6 | G52 |
| G16 | Adapter, 1/8 NPT male to 1/4 in. tube, 316 | 10 | G53 |
| G17 | Union or elbow, 1/4 in. tube, 316 | 10 | G54 |
| G18 | Check valve, 1/4 in. tube, 316 | 5 | G55 |
| G19 | Inline filter, 1/4 in. tube, 316 | 5 | G56 |
| B29 | Run/vent valve, 3-way, 1/4 in., actuated | 1 | G34 |
| B30 | Cylinder, 1 % O2 in Ar, certified | 1 | G62 |
| B31 | Quartz tube, spare (uncut 1000 mm) | 1 | G2 |
| A8 | Carrier, fused quartz, spares | 9 | G30 |
| B32 | Si wafers, stock for catalyst coupons | 24 | G31 |
| B33 | 316 foil, 0.001 in., 6 x 50 in. roll | 1 | G67 |
| B34 | 316 foil, 0.002 in., 6 x 50 in. roll | 1 | G68 |

Parts cards with a picture of each part come with the vendor drawings; for now the BOM ([`../bom.csv`](../bom.csv)) carries the part numbers and links.

## 1. Build the frame

![Step 1](img/step01.png)

**Parts:** A1 x1

Assemble the T-slot frame on a flat floor and level it.

- [ ] **Check:** Diagonals of the top rectangle equal within 2 mm

## 2. Drop in the shelf

![Step 2](img/step02.png)

**Parts:** A2 x1

Lower the shelf plate onto the lower rails and fasten it.


## 3. Slide in the pump and the controls box

![Step 3](img/step03.png)

**Parts:** B1 x1, B2 x1, B3 x1, B4 x1, B5 x2, B6 x1, B7 x4

Slide the pump and the controls enclosure onto the shelf from the front; mount the DAQ, supplies, limit controllers and contactors on the enclosure's DIN rail.

- [ ] **Check:** Pump inlet (NW16) directly under the deck's exhaust hole
- [ ] **Check:** Mains wiring stays inside the enclosure; no wiring yet (issue 24 wires it)

## 4. Lay the deck

![Step 4](img/step04.png)

**Parts:** A3 x1

Lower the deck onto the top rails, stage hole to the right of center, and fasten it.

- [ ] **Check:** Stage hole (150 mm) and exhaust hole (60 mm) line up over the pump and the open shelf area

## 5. Stand up the gas panel

![Step 5](img/step05.png)

**Parts:** A4 x1

Lower the gas panel plate onto the back edge of the deck and bolt it.


## 6. Set the stands and the riser

![Step 6](img/step06.png)

**Parts:** A5 x1, A6 x1

Bolt the two cell stands either side of the stage hole and the furnace riser on the left.


## 7. Set the cross

![Step 7](img/step07.png)

**Parts:** B8 x1

Lower the 6-way cross onto the stands, one arm pointing front (-Y) for the gate valve, one left (-X) for the tube.

- [ ] **Check:** Arms square to the deck edges
- Note: Wear clean gloves for every vacuum part from here on.

## 8. Raise the stage into the bottom port

![Step 8](img/step08.png)

**Parts:** B9 x1, B10 x1, B11 x2, H1 x1, H2 x2

**Tools:** 1/2 in. socket on extension (assumed size)

On the bench, fit the heater and both thermocouples to the stage flange. Raise the stage through the deck hole into the bottom port with a new gasket and bolt it.

- [ ] **Check:** Button centered in the bore (8.1 mm radial clearance in the model)
- [ ] **Check:** Thermocouple polarity: yellow (+) and red (-) for Type K
- Note: CF bolts: tighten in a star pattern in small steps until the flanges meet (Lesker's CF instructions).

## 9. Close the side and top ports

![Step 9](img/step09.png)

**Parts:** B12 x1, G1 x1, G2 x1, G3 x1, H3 x1, H4 x1

Bolt the viewport to the back (+Y) port, then the reducer, nipple and blank on top, each with a new gasket.

- [ ] **Check:** Viewport faces the front gate across the stage

## 10. Fit the inlet and exhaust adapters

![Step 10](img/step10.png)

**Parts:** G4 x1, G5 x1

**Tools:** 1/2 in. combination wrench (assumed size)

Bolt the KF25 adapter to the left (-X) port and the KF40 adapter to the right (+X) port, new gaskets.


## 11. Wind the cooling coil

![Step 11](img/step11.png)

**Parts:** B13 x2, B14 x1

Wind two turns of soft copper tube on each of the five arms next to the body, clamp them, and fit the flow switch on the return.

- [ ] **Check:** Water in at the bottom arm, out at the top; the flow switch trips when the water stops
- Note: The coil is wound in place, so the replay does not sweep it.

## 12. Place the first carrier

![Step 12](img/step12.png)

**Parts:** A7 x1, B15 x1

Slide a carrier with a coupon through the open front port and set it on the button, long side across the arm (robots load later runs through the gate valve).

- [ ] **Check:** Carrier overhangs the button equally left and right

## 13. Fit the gate valve

![Step 13](img/step13.png)

**Parts:** G6 x1, H5 x1, H6 x1, B16 x1

Bolt the CF-ISO63 nipple to the front port, then clamp the gate valve to it with the centering ring and claw clamps.

- [ ] **Check:** Gate valve's sealing side faces the cell's vacuum per the valve manual
- [ ] **Check:** Position indicators read 'closed' with no air

## 14. Fit the preheater

![Step 14](img/step14.png)

**Parts:** G7 x1, B17 x1, B18 x1, G8 x1, G9 x1, B11 x1

Clamp the cell-side tube coupling to the inlet adapter. Lower the furnace onto the riser. Slide the tube through the furnace and the couplings until its end is 10 mm short of the carrier. Fit the inlet coupling and tee upstream, with a thermocouple through the tee.

- [ ] **Check:** Tube end 10 mm from the carrier edge (model; measure through the viewport)
- [ ] **Check:** O-ring coupling at least 80 mm from the furnace body
- Note: Clean the tube with isopropanol and lint-free wipes before it goes in; hand-tighten the O-ring couplings only.

## 15. Fit the exhaust

![Step 15](img/step15.png)

**Parts:** G10 x1, B19 x1, G11 x1, B20 x1, B21 x1, G12 x1, H7 x1, B22 x1, G13 x1

Clamp the KF40 tee and gauge, then the reducer, angle valve, bellows and pump inlet; fit the hygrometer and the vent branch to the building exhaust.

- [ ] **Check:** Angle valve arrow points toward the pump
- [ ] **Check:** Vent branch check valve points away from the cell

## 16. Mount the MFCs and shutoff valves

![Step 16](img/step16.png)

**Parts:** B23 x1, B24 x1, B25 x1, B26 x1, B27 x1, B28 x5

Lower each MFC onto its bracket on the gas panel in the order C2H4, H2, Ar, He, O2 mix (left to right), then the shutoff valve above each.

- [ ] **Check:** Each MFC's flow arrow points down toward the manifold
- [ ] **Check:** Label each line with its gas at both ends

## 17. Run the gas lines

![Step 17](img/step17.png)

**Parts:** G14 x4, G15 x6, G16 x10, G17 x10, G18 x5, G19 x5, B29 x1

Cut, deburr and bend the 1/4 in. tubing; fit filters ahead of each MFC and check valves after; join the five lines at the manifold to the run/vent valve and up to the inlet tee.

- [ ] **Check:** Which gas goes to which MFC: trace each line from cylinder to MFC before opening any valve
- Note: Compression fittings: follow the maker's instructions (Swagelok gives 1-1/4 turns past finger-tight for 1/4 in. tube); gap-gauge every fitting.
- Note: The tubing is routed in place, so the replay does not sweep it.

## 18. Leak check and electrical check

![Step 18](img/step18.png)

**Parts:** B30 x1

With argon only: pressure-decay test the gas panel, then pump the cell to 1 Torr, isolate it and log the rate of rise for 10 min. A qualified person checks the heater supply, contactors and limit controllers.

- [ ] **Check:** Leak check: gas panel pressure decay with Ar, limit from the lab SOP (issue 25)
- [ ] **Check:** Leak check: cell rate of rise below 4 mTorr/min at 1 Torr (REQ-306)
- [ ] **Check:** Electrical check by a qualified person: each limit controller drops its heater's contactor
- Note: Connect the O2/Ar cylinder at the gas cabinet only after the safety task's SOP is approved.

## 19. Shelve the spares

![Step 19](img/step19.png)

**Parts:** B31 x1, A8 x9, B32 x24, B33 x1, B34 x1, H1 x1

Store the spare tube, carriers, wafers and foil rolls in the labeled bin under the bench.


## What the replay cannot see

Hands, tube stiffness, wrench swing (only tool cylinders were checked, at assumed sizes), forces, and bought parts drawn as envelopes until the vendors' drawings replace them (furnace body, gate valve body, heater, stage flange, MFCs, pump). The cooling coil and the gas tubing are fitted in place and are not swept.
