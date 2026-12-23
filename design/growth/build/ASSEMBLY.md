# Assembly instructions: growth module (issue 19), concept round 2

Rev A. **Draft:** generated from [`steps.json`](steps.json) by `make_build_doc.py` and replayed against the CAD model and the BOM by `check_assembly.py` ([`check_assembly.txt`](check_assembly.txt)). Nobody has built from it yet; the first build is the final check. Callout letters are assembly classes (A custom, B bought, H hardware, W wires, G gas and vacuum fittings), not BOM ids.

![Finished module](../cad/img/overview.png)

## Before you start

**Tools:**

- 1/2 in. socket set and combination wrench (CF 5/16-24 bolts)
- 7/16 in. wrench (1/4-28 bolts)
- 13 mm wrench (M8 claw clamps)
- 9/16 in. and 1/2 in. wrenches (1/4 in. compression fittings)
- tube cutter, deburring tool, 1/4 in. hand tube bender (Swagelok MS-HTB-4, G74)
- gap inspection gauge for 1/4 in. Swagelok fittings (MS-IG-468, G75)
- torque-limited hex drivers for T-slot fasteners
- 4 mm and 9/64 in. hex keys (M5 and 8-32 socket heads on the gas panel and deck)

**Consumables:**

- nitrile gloves, lint-free wipes, isopropanol
- anti-seize for CF bolts (stainless on stainless)
- PTFE tape for the 1/8 NPT MFC connectors (two wraps, none on the first thread)

**Safety:**

- No gas connected until step 18; cylinders stay closed at the cabinet.
- Furnace and heater unplugged until the electrical check.
- Two people to lift the furnace and the deck.

Time: not estimated until a build has been timed.

## Parts

| Callout | Part | Qty | BOM line |
|---|---|---|---|
| B1 | Dry scroll pump, Agilent IDP-3 (IDP3B01) | 1 | G40 |
| B2 | Enclosure 16 x 12 x 8 in., wall mount (Saginaw SCE-16H1208LP) | 1 | G80 |
| B3 | DAQ, LabJack T7 | 1 | G81 |
| B4 | 24 V DC DIN-rail supply, Mean Well HDR-150-24 | 1 | G82 |
| B5 | Over-temperature limit controller, Omron E5CC-QX2ASM-800 | 2 | G83 |
| B106 | Mounting adapter for the E5CC (in the controller's box) | 0 | G83 |
| B6 | Heater power supply, TDK-Lambda Z20-10-U | 1 | G84 |
| B7 | Safety contactor, WEG CWBS12-33-30C03 | 4 | G85 |
| B8 | 6-way cross, 4.5 in. CF, Lesker C6-0450 | 1 | G10 |
| B9 | Button heater, HeatWave 102746-01, with its element and leads | 1 | G11 |
| B10 | Stage flange, Accu-Glass 15D-4TC2P-450 (100800), with its pins | 1 | G12 |
| B11 | Thermocouple probe, Type K, 1/16 in. Inconel | 3 | G3 |
| H1 | Copper gaskets, 4.5 in. CF, Lesker GA-0450 (pack of 10) | 2 | G63 |
| H2 | Bolt sets, 5/16-24 x 2 in., stainless, Lesker HBS31224200 (pack of 25) | 2 | G64 |
| B12 | Viewport, 4.5 in. CF zero-length, Kodial | 1 | G17 |
| G1 | Reducer, 4.5 in. to 2.75 in. CF | 1 | G18 |
| G2 | Nipple, 2.75 in. CF full, 4.93 in., Lesker FN-0275 | 1 | G19 |
| G3 | Blank, 2.75 in. CF, Lesker F0275X000N (12 mm probe hole for now) | 1 | G20 |
| H3 | Copper gaskets, 2.75 in. CF, Lesker GA-0275 (pack of 10) | 1 | G65 |
| H4 | Bolt sets, 1/4-28 x 1-3/8 in., Lesker HBS25028138 (pack of 25) | 1 | G66 |
| G4 | Adapter, 4.5 in. CF to KF40 (tube inlet), Lesker F0450XQF40 | 1 | G13 |
| G5 | Adapter, 4.5 in. CF to KF40 (exhaust), Lesker F0450XQF40 | 1 | G21 |
| B13 | Copper tube, 1/4 in. soft, 20 ft (one continuous coil) | 1 | G50 |
| B14 | Flow switch, Gems FS-380, 0.15 gpm, brass, 3/8 NPT | 1 | G51 |
| A7 | Carrier, fused quartz, 44 x 32 x 1.6 mm | 1 | G30 |
| B15 | Si wafer, 100 mm (coupons 20 x 20 mm) | 1 | G31 |
| G6 | Nipple, 4.5 in. CF to ISO63-K, 4.31 in., Lesker F0450XQF63 | 1 | G35 |
| H5 | Centering ring, ISO63, Lesker QF63-SAVR | 1 | G37 |
| H6 | Claw clamp, ISO63-K to tapped ISO63-F, M8, Lesker QF-SSC-ALM | 4 | G38 |
| B16 | Gate valve, 2.5 in., pneumatic, ISO63-F, Lesker AGV0250PVIF | 1 | G16 |
| G7 | Tube coupling, KF40 to 1 in. O-ring (cell side), Lesker QF40XVC100 | 1 | G14 |
| B17 | Tube furnace, MTI OTF-1200X-S, 1 in. | 1 | G1 |
| B18 | Quartz tube, 25 x 20.5 mm, cut to 750 mm | 1 | G2 |
| G8 | Tube coupling, KF25 to 1 in. O-ring (inlet) | 1 | G15 |
| G9 | Tee, KF25 (gas in, thermocouple) | 1 | G36 |
| G10 | Cross, KF40 6-way (exhaust), Lesker QF40-150-6X | 1 | G22 |
| B19 | Convection gauge, KF40, Lesker KJL275808 | 1 | G43 |
| G11 | Bellows, KF25, 24 in., Lesker MH-QF-B24 | 1 | G23 |
| B20 | Angle valve, KF40, pneumatic, normally closed, Lesker C41411000 | 1 | G39 |
| B21 | Pilot solenoid, 3-way, 24 V DC, Lesker SE024D3XX | 1 | G41 |
| G12 | Reducing nipple, KF40 to KF25, Lesker QF40XQF25 | 3 | G47 |
| H7 | Clamp, KF40, Lesker QF40-150-C | 9 | G49 |
| B22 | Hygrometer, Vaisala DMT153 (DMT153A2AA1A1A0A0N) | 1 | G44 |
| G13 | Vent valve, KF25, 24 V DC, Lesker ASVQF25-24DC | 1 | G42 |
| B23 | MFC, C2H4, 1 SLPM, Alicat MC | 1 | G24 |
| B24 | MFC, H2, 1 SLPM, Alicat MC | 1 | G25 |
| B25 | MFC, Ar, 2 SLPM, Alicat MC | 1 | G26 |
| B26 | MFC, He, 1 SLPM, Alicat MC | 1 | G27 |
| B27 | MFC, 1 % O2 in Ar, 100 sccm, Alicat MC | 1 | G28 |
| B28 | Shutoff valve, NC, Swagelok 6LVV-DPS4-C (V3, V6) | 2 | G32 |
| G14 | Tube, 1/4 x 0.035 in. 316 SS, 6 ft (McMaster 89785K824) | 12 | G33 |
| G15 | Union tee, Swagelok SS-400-3 (header, Ar purge tap) | 3 | G52 |
| G16 | Male connector, 1/4 in. tube x 1/8 NPT, Swagelok SS-400-1-2 | 10 | G53 |
| G17 | Bulkhead union, Swagelok SS-400-61 (vent outlet) | 1 | G54 |
| G18 | Check valve, 1/3 psig, Swagelok SS-4C-1/3 | 6 | G55 |
| G19 | Inline filter, 7 um, Swagelok SS-4FW-7 | 5 | G56 |
| B29 | Purge valve, NO, Swagelok 6LVV-DPS4-O (V7) | 1 | G34 |
| B30 | Cylinder, 1 % O2 in Ar, certified | 1 | G62 |
| B31 | Quartz tube, spare (uncut 1000 mm) | 1 | G2 |
| A8 | Carrier, fused quartz, spares | 9 | G30 |
| B32 | Si wafers, stock for catalyst coupons | 24 | G31 |
| B33 | 316 foil, 0.001 in., 6 x 50 in. roll | 1 | G67 |
| B34 | 316 foil, 0.002 in., 6 x 50 in. roll | 1 | G68 |
| H8 | Stud set, 1/4-28 x 1.25 in., blind-tapped 2.75 in. CF, Lesker HSS25028125P-7 | 1 | G110 |
| H9 | Centering ring, KF40, Lesker QF40-150-SRV | 9 | G114 |
| H10 | Centering ring, KF25, Lesker QF25-100-SRV | 4 | G115 |
| H11 | Clamp, KF25, Lesker QF25-100-C | 4 | G116 |
| H12 | Centering ring, KF16, Lesker QF16-075-SRV | 1 | G117 |
| H13 | Clamp, KF16, Lesker QF16-075-C | 1 | G118 |
| G20 | Reducing nipple, KF25 to KF16, Lesker QF25XQF16 | 1 | G111 |
| G21 | Check valve, KF40 (vent), Lesker CV0150SVQF | 1 | G112 |
| G22 | Blank, KF40, Lesker QF40-150-SB | 1 | G113 |
| B35 | NW40 mounting flange for the hygrometer, Vaisala 225220SP | 1 | G119 |
| B36 | Copper sealing rings for the hygrometer, Vaisala 221524SP (set of 3) | 1 | G120 |
| A2 | Shelf plate, left, 870 x 600 x 1/4 in., 6061 (from 89155K117) | 1 | G72 |
| A20 | Shelf plate, right, 600 x 600 x 1/4 in., 6061 (from 89155K26) | 1 | G72a |
| A3 | Deck plate, left, 870 x 600 x 1/2 in., 6061 (from 89155K137) | 1 | G71 |
| A30 | Deck plate, right, 600 x 600 x 1/2 in., 6061, 150 mm stage hole (from 89155K46) | 1 | G71a |
| A4 | Gas panel plate, 710 x 523 x 1/4 in., 6061 (from 89155K116) | 1 | G73 |
| A5 | Cell stands, 2 x 4 in. 6061 blocks, V-grooved (pair, from 9008K68) | 1 | G60 |
| A6 | Furnace platform, 1/2 in. 6061, four counterbored M6 holes | 1 | G61 |
| B70 | T-slot rail 30 mm, 717.5 mm (leg), tapped M8 one end (5537T902) | 6 | G70 |
| B71 | T-slot rail 30 mm, 705.0 mm (5537T902) | 4 | G70a |
| B72 | T-slot rail 30 mm, 675.0 mm (5537T902) | 6 | G70b |
| B73 | T-slot rail 30 mm, 540.0 mm (5537T902) | 11 | G70c |
| B74 | T-slot rail 30 mm, 480.0 mm, gas-panel post (5537T902) | 2 | G70d |
| B75 | Furnace foot shims, 32 mm 6061 discs, 4.5 mm nominal | 4 | G61a |
| B76 | Leveling mount, M8 stem, 25 mm base (5537T983) | 6 | G70g |
| H70 | Gusset bracket 30 mm with 2 M6 x 12 screws and drop-in nuts (5537T536) | 46 | G70e |
| H71 | T-nut 30 mm, M6, end feed, pack of 10 (5537T67) | 7 | G70f |
| H73 | M6 x 12 button head, 18-8, pack of 50 (92095A226) | 1 | G70h |
| H74 | M6 x 20 button head, 18-8, pack of 25 (92095A240) | 2 | G70i |
| H75 | M6 x 25 button head, 18-8, pack of 25 (92095A242) | 1 | G60a |
| H76 | M6 x 20 button head, 18-8 (from the G70i packs) | 0 | G70i |
| B80 | Subpanel 13 x 9 in. (Saginaw SCE-16P12) | 1 | G80a |
| B81 | DIN rail 35 x 7.5 mm, cut to 3 x 200 mm (DN-R35S1-2) | 1 | G80b |
| B82 | Breaker, 2-pole 20 A C curve (Eaton FAZ-C20-2-NA-L) | 1 | G80c |
| B83 | Breaker, 2-pole 6 A C curve (Eaton FAZ-C6-2-NA-L) | 1 | G80d |
| B84 | Feed-through terminal, DN-T12-A, pack of 100 (16 used) | 1 | G80e |
| B85 | Ground terminal, DN-G10-10, pack of 10 (2 used) | 1 | G80f |
| B86 | End bracket, DN-EB35MN, pack of 20 (6 used) | 1 | G80g |
| B87 | End cover, DN-EC1210MN, pack of 25 (1 used) | 1 | G80h |
| H80 | M4 x 14 button head, 18-8 (92095A193) | 1 | G81a |
| H81 | Oversized washer M6, 18 mm OD, 18-8, pack of 50 (91116A150) | 1 | G80i |
| A41 | Valve spacer, 6061 (V1 to V3, V6, V7) | 5 | G93 |
| A42 | Metering-valve bracket, 5052 channel | 1 | G94 |
| A43 | Vent bulkhead angle and V9 bracket, 6061 | 2 | G94 |
| A44 | MFC spacer, 6061 (5) | 5 | G77 |
| A45 | Valve spacer, 6061 (HV1 to HV5) | 5 | G93 |
| A46 | V8 base plate, 6061 (on the deck) | 1 | G93b |
| B90 | Run valve, NC, Swagelok 6LVV-DPS4-C (V8) | 1 | G32 |
| B91 | Vent valve, NO, Swagelok 6LVV-DPS4-O (V9) | 1 | G34 |
| B92 | Shutoff valve, NC, position switch, Swagelok 6LVV-DPS4-CM-2 (V1 H2, V2 C2H4) | 2 | G86 |
| B93 | Manual valve, lockable, Swagelok 6LVV-DPLS4 (HV1 to HV5) | 5 | G87 |
| B94 | Purge metering valve, Swagelok SS-SS4 (NV6) | 1 | G89 |
| G40 | Union tee, Swagelok SS-400-3 (run/vent split, purge join) | 2 | G52 |
| G41 | Union cross, Swagelok SS-400-4 (header) | 1 | G88 |
| G42 | KF25 to 1/4 in. tube adapter, Agilent KASW025025 | 1 | G90 |
| G43 | KF25 centering ring, Lesker QF25-100-SRV | 1 | G91 |
| G44 | KF25 clamp, Lesker QF25-100-C | 1 | G92 |
| H90 | Screw, M5 x 20 mm socket head, 18-8 SS (panel valves, from behind) | 40 | G96 |
| H91 | Screw, 8-32 x 7/8 in. socket head, 18-8 SS (MFCs, from behind) | 10 | G98 |
| H92 | Screw, M5 x 18 mm socket head, 18-8 SS (V9, from the front) | 4 | G97 |
| H93 | Screw, M5 x 16 mm socket head, 18-8 SS (metering-valve channel, with H95 nuts) | 2 | G58 |
| H94 | Screw, M5 x 12 mm socket head, 18-8 SS (vent angle and V9 bracket, tapped deck) | 4 | G99 |
| H95 | Locknut, M5 nylon insert, 18-8 SS | 2 | G79 |
| H96 | Screw, M5 x 8 mm socket head, 18-8 SS (V8 to its base plate, from below, at the bench) | 4 | G59 |
| H97 | Screw, M5 x 16 mm socket head, 18-8 SS (V8 base plate to the deck, from above) | 2 | G58 |
| B95 | Heater thermocouple, Type K, HeatWave 101689-01 | 1 | G11a |
| B96 | Inline power connections, HeatWave 101470-03 | 2 | G11b |
| B97 | Fish-spine beads, HeatWave 101471-01 | 1 | G11c |
| B98 | In-vacuum connector, Accu-Glass 100970 | 1 | G12a |
| B99 | T-1 sockets, Chromel, Accu-Glass 100980 (pack of 5) | 1 | G12b |
| B100 | T-1 sockets, Alumel, Accu-Glass 100990 (pack of 5) | 1 | G12c |
| B101 | T-3 power sockets, Accu-Glass 101000 (pack of 5) | 1 | G12d |
| B102 | Crimp tool, T-1 contacts (Accu-Glass 100190) | 1 | G12e |
| B103 | Crimp tool, T-3 contacts (Accu-Glass 101080) | 1 | G12f |
| B104 | Air-side cable, 2 TC pairs and 2 power, 96 in. (Accu-Glass 100840) | 1 | G12g |
| H98 | Vented 4-40 x 1/4 in. socket head screws, 18-8 (Accu-Glass 210003, pack of 10) | 1 | G12h |
| H99 | Vented 4-40 x 3/8 in. socket head screws, 18-8 (Accu-Glass 210005, pack of 10) | 1 | G12i |
| H100 | Vented 4-40 x 1/2 in. set screws, 18-8 (Accu-Glass 210426, pack of 10) | 1 | G12j |
| A47 | Stage posts, 3 x 2.50 in., 304 (from Accu-Glass 111309 rod) | 1 | G12k |
| A48 | Stage plate, 54 mm, 304 (from Accu-Glass 111307 sheet) | 1 | G12l |
| A49 | Stem clamp halves, 304 (from Accu-Glass 111301 bar) | 1 | G12m |
| B105 | OFE copper, 16 AWG, 2 ft (Accu-Glass 111321) | 2 | G12n |
| A50 | Mo radiation shields, 2 x 40 mm (from Thermo 010044.GH foil) | 1 | G12o |
| A51 | Roll-locator posts, 2 x 1 in. 6061, 218 mm, M8 tapped through (pair, from G60c) | 1 | G60c |
| H101 | M8 socket head jack screws, 18-8: 80 mm (2, through the stands), 50 mm (2, through the posts); with the posts' 4 M6 x 20 (G70i) | 4 | G60d |
| H102 | M8 jam nut, thin (DIN 439), 18-8 | 4 | G60b |
| A52 | Hold-down bar, 1/2 x 1 in. 6061, 152 mm | 1 | G60e |
| A53 | Hold-down brackets, 1-1/2 in. 6061 angle, 30 mm (pair) | 1 | G60f |
| H103 | Die spring, ISO 10243 light (green), 16 x 25 mm; with rods, nuts, washers and M6 x 16 | 2 | G60g |
| H104 | M6 threaded rod, 18-8, cut to 217 mm | 1 | G60h |
| H105 | M6 hex nut, 18-8 (91828A251) | 1 | G60i |
| H106 | M6 washer and M6 x 16 button head, 18-8 | 1 | G60j |
| B107 | Shim stock, 0.001 in. (0.025 mm), stainless | 1 | G60k |
| A54 | Gate valve rest, 2 x 2 in. 6061, 235 mm (assembly fixture) | 1 | G60l |
| B108 | Chiller, Laird NRC400, 400 W | 1 | G57 |
| G45 | CPC PLCD hose-end coupling, 3/8 in. barb | 2 | G57a |
| G46 | Compression adapter, 1/4 in. tube x 1/4 NPT male (50915K315) | 2 | G50a |
| G47 | Reducing coupling, 1/4 x 3/8 NPT female, brass | 1 | G50b |
| G48 | Silicone sleeve, 1/4 in. ID, 30 mm | 1 | G50c |
| G49 | Hose barb, brass, 3/8 in. hose | 2 | G50d |
| G50 | PVC hose, 3/8 in. ID x 5/8 in. OD, with clamps | 1 | G50e |
| G51 | Cushioned loop clamp, 3/4 in., screwed under the deck | 3 | G50f |

Parts cards with a picture of each part come with the vendor drawings; for now the BOM ([`../bom.csv`](../bom.csv)) carries the part numbers and links.

## 1. Build the lower frame

![Step 1](img/step01.png)

**Parts:** B70 x6, B76 x6, B71 x2, B72 x2, B73 x5, H70 x18, H71 x7

Thread a leveling mount into the tapped end of each leg and set 5.5 mm of stem showing under the jam nut. Stand the six legs up and join them with the shelf ring: 2 x 705 and 2 x 675 mm X rails, 3 Y rails and 2 cross rails (540 mm), one gusset bracket under each rail end (18). Before each rail is closed in, slide its end-feed T-nuts into the top slot (22 for the shelf screws, as the model's hole pattern). Open all T-nut packs now and keep the rest for steps 3, 4 and 5.

- [ ] **Check:** Diagonals of the shelf ring equal within 2 mm
- [ ] **Check:** Leg ends 32.5 mm above the floor; level within 1 mm over the bench
- [ ] **Check:** Count the T-nuts in each top slot before closing the rail (they cannot be added later)

## 2. Drop in the shelf

![Step 2](img/step02.png)

**Parts:** A2 x1, A20 x1, H73 x1

Lower the two shelf plates over the legs (notches at the legs, seam over the cross-rail pair) and screw them down with 22 M6 x 12 button heads into the T-nuts. Keep the rest of the M6 x 12 pack for step 5.

- [ ] **Check:** Each screw pulls its nut up against the slot lip (snug, 4 mm hex key)

## 3. Hang the controls enclosure; set the pump, heater supply and DAQ

![Step 3](img/step03.png)

**Parts:** B72 x2, H70 x4, B2 x1, H73 x0, H81 x1, B80 x1, B81 x1, B7 x4, B82 x1, B83 x1, B4 x1, B84 x1, B85 x1, B86 x1, B87 x1, B5 x2, B106 x0, B1 x1, B6 x1, H80 x1, B3 x1

**Tools:** 4 mm hex key, ball end (M6 button head), 4 mm hex key, ball end (M6 button head), 4 mm hex key, ball end (M6 button head), 4 mm hex key, ball end (M6 button head), 2.5 mm hex key (M4 button head), 2.5 mm hex key (M4 button head)

Slide two end-feed T-nuts into the front slot of each 675 mm hanger rail, then lower the two rails between the back legs at the enclosure's foot heights (436.6 mm apart, the feet's 17.19 in. hole pitch) and fix each end with a gusset bracket (4). Off the bench, cut the DIN rail into three 200 mm pieces, screw them to the subpanel, snap on the rows (top: four contactors; middle: 20 A and 6 A breakers and the 24 V supply; bottom: 16 terminals, end cover and 2 ground blocks; an end bracket at both ends of each row) and bolt the subpanel onto the enclosure's studs. Hold the enclosure against the rails and fix its four feet with M6 x 12 button heads and oversized washers. Push the two limit controllers (packing on) into the door's 45 mm cutouts from the front, then slide each one's mounting adapter over its body from behind (it cannot pass the cutout) and tighten its two screws until the bezel seats. Lower the pump (exhaust end toward the back, NW16 inlet right of its centerline) and the heater supply onto the right shelf plate (the deck is not on yet). For the DAQ, turn two M4 x 14 button heads into the shelf's tapped holes until each head's top stands 10.7 mm above the plate (5.5 mm of thread in it). Lower the DAQ over them, 7.6 mm back and right of its place, so both heads pass up through its floor keyholes, then slide it 7.6 mm toward the front left until both shanks sit in the keyholes' narrow lobes.

- [ ] **Check:** Pump NW16 inlet 150 mm toward -X and 60 mm toward +Y (the back) of the deck hole's axis, so the bellows runs as a gentle S with no bend tighter than 81 mm radius; 14 mm between the pump's front end and the DAQ
- [ ] **Check:** DAQ: both screw shanks in the keyholes' narrow lobes; lift each end of the DAQ and it stays down
- [ ] **Check:** Enclosure feet flat on the rail faces, washers under every head; open the door to 90 deg and check it clears the front-left leg
- [ ] **Check:** Each DIN row closed by an end bracket at both ends; nothing hangs past the subpanel
- [ ] **Check:** Mains wiring stays inside the enclosure; no wiring yet (issue 24 wires it)

## 4. Close the top ring and lay the deck

![Step 4](img/step04.png)

**Parts:** B71 x2, B72 x2, B73 x6, H70 x20, A3 x1, A30 x1, H74 x2

Join the leg tops with the top ring: 2 x 705 and 2 x 675 mm X rails, 3 Y rails and 3 cross rails (540 mm), 20 gusset brackets, with 33 T-nuts slid into the top slots (30 for the deck, 3 in the back face of the back rail for the gas panel). Lower the two deck plates (stage hole right of the seam) and fasten them with 30 M6 x 20 button heads.

- [ ] **Check:** Stage hole (150 mm) and exhaust hole (60 mm) line up over the pump and the open shelf area
- [ ] **Check:** Seam step between the deck plates under 0.3 mm (shim under the thinner plate if not)

## 5. Stand up the gas panel

![Step 5](img/step05.png)

**Parts:** B74 x2, H70 x4, A4 x1, H73 x0

Slide 3 T-nuts into the back slot of each 480 mm post from its top end. Bolt each post to the deck with two gusset brackets (deck-side screws into the tapped M6 holes; the spare drop-in nuts go in the parts bin). Hang the gas panel plate on the posts and the back top rail with 9 M6 x 12 button heads.

- [ ] **Check:** Posts plumb within 1 mm over their height

## 6. Set the stands and the furnace platform

![Step 6](img/step06.png)

**Parts:** A5 x1, H75 x1, A6 x1, H76 x0, B75 x4, A51 x1, H101 x4, H102 x4

**Tools:** 4 mm hex key, ball end (M6 button head), 4 mm hex key, ball end (M6 button head), 4 mm hex key, ball end (M6 button head), 4 mm hex key, ball end (M6 button head), 4 mm hex key, ball end (M6 button head), 4 mm hex key, ball end (M6 button head), 4 mm hex key, ball end (M6 button head), 4 mm hex key, ball end (M6 button head), 4 mm hex key (M6 button head in its counterbore), 4 mm hex key (M6 button head in its counterbore), 4 mm hex key (M6 button head in its counterbore), 4 mm hex key (M6 button head in its counterbore)

Set the two cell stands either side of the stage hole and screw them down from under the deck (8 M6 x 25). Lay the furnace platform on the deck over its four tapped holes and screw it down (4 M6 x 20, heads in the counterbores). Set a shim on the platform under each of the furnace's four feet (positions marked from the furnace). Screw the two roll-locator posts down beside the stage hole (4 M6 x 20 up through the deck). Thread an M8 jam nut onto each jack screw and run the screws into the stands and the posts, backed well off.

- [ ] **Check:** Cradle bottoms coplanar within 0.1 mm (straightedge)
- [ ] **Check:** Shim thickness from the measured furnace: the tube axis must sit 300.0 mm above the deck top; the platform is 12.7 mm and MTI's axis 282.8 mm above the feet, so 4.5 mm nominal (0 to 9 mm available)

## 7. Set the cross in the V-grooves and set the locator

![Step 7](img/step07.png)

**Parts:** B8 x1

Lower the 6-way cross into the stands' V-grooves, one arm pointing front (-Y) for the gate valve, one left (-X) for the tube. Then run each of the four jack screws in until a 0.15 mm feeler just slides between its tip and the bottom port's flange, and lock its jam nut.

- [ ] **Check:** Arms square to the deck edges
- [ ] **Check:** Each jack screw: 0.15 mm feeler slides, 0.20 mm does not (TL-17)
- [ ] **Check:** Pushed at a side flange, the cross neither rolls nor slides
- Note: Wear clean gloves for every vacuum part from here on.
- Note: The V-grooves hold the cross up and sideways; the jack screws stop it rolling or sliding, each with 0.15 mm of play so nothing is held twice (design/growth/analysis/supports.py).

## 8. Raise the stage into the bottom port

![Step 8](img/step08.png)

**Parts:** B9 x1, B95 x1, A49 x1, H98 x1, H99 x1, B96 x2, A50 x1, A48 x1, A47 x1, H100 x1, B97 x1, B105 x2, B99 x1, B100 x1, B101 x1, B98 x1, B102 x1, B103 x1, B104 x1, B10 x1, B11 x2, H1 x1, H2 x1

**Tools:** 1/2 in. socket on extension (assumed size)

On the bench, build the stage on the flange in the heater task's order (cad/library/heatwave-labs/102746/README.md): sockets crimped onto the thermocouple and copper and seated in the 100970, the connector on the insert, studs and posts, plate, shields, the clamp on the heater's stem groove, beads on the copper runs. Raise the stage through the deck hole into the bottom port with a new gasket and bolt it (8 bolt sets, heads up).

- [ ] **Check:** Button centered in the bore; the 54 mm plate clears the bore by 3.1 mm radial (model)
- [ ] **Check:** Thermocouple polarity: Chromel (+) in the 100980, Alumel (-, magnetic) in the 100990
- [ ] **Check:** Every blind tapped hole vents (vented screws, vented studs, cross-drilled posts)
- Note: CF bolts: tighten in a star pattern in small steps until the flanges meet (Lesker's CF instructions).
- Note: The replay raises the built stage as one sub-assembly ("as_unit") from 400 mm below, through the deck hole and the stands into the port; the heater task's stage.py checks the bench build itself (36 checks).
- Note: Open: the two G3 probes were for the concept stage. The real stage reads the heater's own 101689-01 on one of the 100800's two Type K pairs; the second pair is free for one probe.

## 9. Close the side and top ports

![Step 9](img/step09.png)

**Parts:** B12 x1, G1 x1, G2 x1, G3 x1, H3 x1, H4 x1, H8 x1

Bolt the viewport to the back (+Y) port and the zero-length reducer to the top port, each with a new 4.5 in. gasket and 8 bolt sets. Thread 6 studs 9 mm into the reducer's blind holes, drop the nipple's rotatable flange over them with a 2.75 in. gasket and nut them down; bolt the blank on the nipple with 6 bolt sets and a gasket.

- [ ] **Check:** Viewport faces the front gate across the stage
- [ ] **Check:** Every CF joint: flanges meet all round (feeler gauge), bolts torqued in a star pattern
- [ ] **Check:** Top blank bolts show 0.7 mm past the nut (1-3/8 in. bolts); use 1-1/2 in. if a nut does not start

## 10. Fit the inlet and exhaust adapters

![Step 10](img/step10.png)

**Parts:** G4 x1, G5 x1, H2 x1

**Tools:** 1/2 in. combination wrench (assumed size)

Bolt the KF40 adapters to the left (-X, tube inlet) and right (+X, exhaust) ports, new gaskets, 8 bolt sets each, heads on the cross side.


## 11. Bend the cooling coil and connect it to the chiller

![Step 11](img/step11.png)

**Parts:** B13 x1, B14 x1, G48 x1, G46 x2, G47 x1, G49 x2, G50 x1, G45 x2, G51 x3, B108 x1

Set the chiller on the floor beside the growth enclosure, display to the room, back 0.4 m from the wall. Bend one 1/4 in. copper tube in place: up through the left deck hole behind the cross, two turns on the left (inlet) arm, then the front, right and back arms, joined by quarter bends under them, then up behind the back arm to two and a half turns on the top arm, and down through the right deck hole. Pull each turn tight and clamp it. Slide a silicone sleeve over the tube at each deck hole. Under the deck: a compression adapter on each tail; on the return, the reducing coupling and the flow switch, arrow down; a hose barb on each; hoses west under the deck, out through the enclosure's side wall, to the chiller's couplings (supply to its outlet). Clamp both adapters and the flow switch to the deck's underside with the loop clamps, so the hoses pull on the deck, not on the coil.

- [ ] **Check:** One continuous tube: no joints on the cross, no bend tighter than 15 mm radius
- [ ] **Check:** Flow switch's arrow points with the flow (down, toward the chiller)
- [ ] **Check:** Chiller running: the flow switch closes (continuity); chiller stopped: it opens
- [ ] **Check:** No drips at any fitting after 10 min at 1 L/min
- Note: Compression fittings: 1-1/4 turns past finger-tight for 1/4 in. tube (Swagelok's rule; check the maker's instructions for these brass fittings).

## 12. Place the first carrier

![Step 12](img/step12.png)

**Parts:** A7 x1, B15 x1

Slide a carrier with a coupon through the open front port and set it on the button, long side across the arm (robots load later runs through the gate valve).

- [ ] **Check:** Carrier overhangs the button equally left and right

## 13. Fit the gate valve

![Step 13](img/step13.png)

**Parts:** G6 x1, H5 x1, H6 x4, B16 x1, A54 x1

Bolt the CF-to-ISO63 nipple to the front port (new gasket, 8 bolt sets). Set the ISO63 centering ring on its ISO-K face. Stand the valve rest on the deck under where the valve's body will be, offer the gate valve up so it sits on the rest, and pull it on with 4 claw clamps, M8 into the valve's tapped face, tightened evenly. Then take the rest out.

- [ ] **Check:** Before the valve goes on: all four jack screws are set and locked (step 7). Without them the valve's 5 kg rolls the cross (13.6 N m against 3.8 N m of friction, supports.py)
- [ ] **Check:** The rest comes out only after all four claws are tight
- [ ] **Check:** Gate valve's sealing side faces the cell's vacuum per the valve manual
- [ ] **Check:** Position indicators read 'closed' with no air

## 14. Fit the preheater

![Step 14](img/step14.png)

**Parts:** G7 x1, H9 x1, H7 x1, B17 x1, B18 x1, G8 x1, G9 x1, B11 x1, B107 x1

Clamp the cell-side tube coupling to the inlet adapter. Lower the furnace onto the riser. Slide the tube through the furnace and the couplings until its end is 10 mm short of the carrier. Before tightening the cell-side O-ring nut, center the tube in the coupling's bore: feeler gauge at 12, 3, 6 and 9 o'clock, within 0.05 mm, trimming the furnace's foot shims with 0.001 in. shim stock (or sliding the furnace) to get there. Fit the inlet coupling and tee upstream, with a thermocouple through the tee.

- [ ] **Check:** Tube end 10 mm from the carrier edge (model; measure through the viewport)
- [ ] **Check:** O-ring coupling at least 80 mm from the furnace body
- [ ] **Check:** Tube centered in the cell-side coupling within 0.05 mm before its nut is tightened (supports.py: 0.45 mm off-center would bend it to its 6.8 MPa allowable)
- [ ] **Check:** Only tubes of 25.0 to 25.4 mm OD (calipers, TL-18)
- Note: Clean the tube with isopropanol and lint-free wipes before it goes in; hand-tighten the O-ring couplings only.

## 15. Fit the exhaust

![Step 15](img/step15.png)

**Parts:** A52 x1, A53 x1, H103 x2, H104 x1, H105 x1, H106 x1, G10 x1, B19 x1, G22 x1, B35 x1, B22 x1, B36 x1, G12 x1, G13 x1, G12 x1, G21 x1, B20 x1, B21 x1, G12 x1, G20 x1, G11 x1, H9 x8, H7 x8, H10 x4, H11 x4, H12 x1, H13 x1

First fit the spring hold-down on the inlet stand: the two brackets on stand A's sides (2 M6 x 16 each), the bar across the top of the inlet flange pair, a rod through each end of the bar, and under each bracket a spring, washer, nut and jam nut; compress each spring to 18 mm (100 N). Then: Clamp the KF40 6-way to the exhaust adapter. On its ports: the gauge on top, the blank underneath, the hygrometer's NW40 flange in front with the DMT153 (copper ring, 25 N m on its 30 mm hex), the vent branch behind (reducer, vent valve side port first, reducer, check valve pointing down) and the angle valve on the +X port with its axial port down. Under the angle valve fit a reducer, feed the 24 in. bellows down through the deck hole and clamp it to the KF25-to-KF16 reducer on the pump inlet. Every KF joint gets a centering ring and a clamp, wing nuts finger tight.

- [ ] **Check:** Hold-down springs at 18 mm (100 N each) before the first pump-down: the pumped bellows pulls 77 N, enough to lift the inlet stand's V without it (supports.py)
- [ ] **Check:** Angle valve's arrow points toward the pump
- [ ] **Check:** Vent check valve points away from the cell (flow down)
- [ ] **Check:** Bellows bends no tighter than 51 mm radius (66 mm in the model) and is not twisted
- [ ] **Check:** Every clamp's wing nut can be turned by hand
- Note: The bellows is threaded down through the deck hole by hand, so the replay does not sweep it.

## 16. Build the gas panel

![Step 16](img/step16.png)

**Parts:** A41 x5, B29 x1, B28 x2, B92 x2, A44 x5, B23 x1, B24 x1, B25 x1, B26 x1, B27 x1, H91 x10, A45 x5, B93 x5, A42 x1, H95 x2, H93 x2, B94 x1, H90 x40

Screw the spacers on from behind. Working up each column, set the diaphragm valves and then the MFCs on their spacers (flow arrows down) and screw them from behind: the normally closed valves V1, V2, V3 and the purge valves V7 and V6 first, then the MFCs (C2H4, H2, O2 mix, He, Ar from left to right), then the lockable manual valves at the top. Fit NV6 through the metering-valve channel's front flange (panel nut) on the bench, then screw the channel to the panel above V6.

- [ ] **Check:** Each MFC's and valve's flow arrow points down (toward the header)
- [ ] **Check:** Lockable valves HV1 to HV5 closed and locked before any line is pressurized
- [ ] **Check:** Label each column with its gas at the top and the bottom
- Note: M5 screws to 2.5 N m into the valve bodies' tapped holes (6.4 mm thread depth); 8-32 into the MFC base.
- Note: Panel parts are lowered into place up each column in this order, so nothing already fitted is in the way.

## 17. Fit the inline parts and the run/vent block, then run the tubing

![Step 17](img/step17.png)

**Parts:** A43 x2, G17 x1, A46 x1, B90 x1, H96 x4, H97 x2, B91 x1, H92 x4, H94 x4, G16 x10, G19 x5, G18 x6, G15 x3, G41 x1, G40 x2, G42 x1, G43 x1, G44 x1, G14 x12

**Tools:** KF25 adapter with its centering ring, raised from below onto the inlet tee's branch

Set the vent angle and the V9 bracket on the deck and fit the bulkhead union through the angle. At the bench, screw V8 to its base plate from below (four M5 x 8 in the counterbores); set the plate on the deck and screw it down from above (two M5 x 16 into tapped holes). Set V9 behind its bracket, actuator toward the panel, sliding it in from the right just above the deck's screw heads (its actuator hangs 1 mm off the deck), and screw it from the front; then screw the angle and the bracket to the deck (the bracket's foot screws sit under V9's screw heads, so they go in last). Wrap the MFC connectors' threads with PTFE tape and screw them into the MFC ports. Seat the centering ring on the KF25 adapter's flange, raise the adapter from below onto the inlet tee's branch and close the clamp. Then cut the tubing to the cut list, deburr, bend with the MS-HTB-4 at the marks, and make up each fitting: filters above the MFCs, check valves below the shutoff valves, header tees and cross, the run/vent tees, and the feed into the adapter last.

- [ ] **Check:** Which gas goes to which MFC: trace each line from cylinder to MFC before opening any valve
- [ ] **Check:** Gap-gauge every Swagelok nut (MS-IG-468): the gauge must not enter the gap
- [ ] **Check:** Every tube end is bottomed in its fitting before the nut is tightened (mark the tube 15.2 mm from the end)
- [ ] **Check:** Wrench room: every tube nut (80) has a clear 60 deg swing for a 9/16 in. combination wrench (groups/gas.py --wrench); the real MTI furnace stands 67 mm further toward +X than its stand-in, so no nut needs the stubby wrench any more
- Note: Swagelok 1/4 in. tube fittings: 1-1/4 turns past finger-tight, holding the body with a second wrench (9/16 in. nuts, 1/2 in. or 9/16 in. body hexes).
- Note: Cut list and bend marks: design/growth/cad/out/gas_cut_list.csv; every straight is at least 20.6 mm from a bend to a fitting (Swagelok MS-01-107).
- Note: The KF25 clamp is hinged and closes around the two flanges, so the replay does not sweep it.
- Note: The KF25 adapter and its centering ring go up onto the inlet tee's branch from below, a path the straight 400 mm sweep cannot follow (the deck is 206 mm below the flange); the tools_at check clears a 41 mm cylinder 190 mm down from the flange instead, before the clamp and the tubing.
- Note: V8's four M5 x 8 go into it through its base plate at the bench, before the plate goes on the deck, so the replay does not sweep them.
- Note: The tubing and the inline fittings are made up in place, so the replay does not sweep them.
- Note: V9 is lowered onto the deck beside its tee and slid onto its fittings from +X; the replay checks the last 100 mm of that slide (further out, the furnace platform is in the way).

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
