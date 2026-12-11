# DRAFT, NOT SENT: request for a budgetary quote and lead time, small 6061 and 304 machined parts, two bent sheet parts and shop hours

| | |
|---|---|
| Status | Draft for Sterling to review and send. The agent has not contacted anyone. |
| To | An outside CNC machine shop near Provo, UT (quoting), as a check on the BYU shop estimate. Personal names and addresses go in `private/`, not here. |
| BOM lines | G93, G93b, G77, G94, C7, C11, C24, R3, R5, R6, R7, R9, R10, E828, G61, G61a, X2, XM1 |
| Drafted | 2026-12-11, issue 51 (BOM audit) |
| Reply needed by | January 6, 2027 (the NSF MRI window is January 4 to 29, 2027) |

---

**Subject:** Budgetary quote and lead time: small 6061 and 304 machined parts, two bent sheet parts and shop hours (BYU, NSF instrumentation proposal)

Hello,

We are preparing a National Science Foundation Major Research Instrumentation proposal at Brigham
Young University for an automated instrument that grows carbon nanotube forests and characterizes
them while they grow. Brackets, spacers, plates and fixtures for the instrument's frame, gas panel, camera and robot stations, drawn by us.

Could you send an itemized budgetary quote for the items below, valid through at least March 31,
2027? NSF asks for representative itemized quotes with the proposal. This is not a purchase order
and makes no commitment to buy.

| Line | Item | Part number | Qty | What it must meet |
|---|---|---|---|---|
| G93 | Valve spacers (machined) | drawing: gas_spacers;gas_spacers_hv | 10 EA | 6061-T6, 26.9 x 26.9 x 8.82 mm, 4 x 5.5 mm holes on a 25.4 mm circle at 45 deg (DP valve mounting pattern): 10 on the panel; puts every DP tube nut 20 mm off its mounting surface; drawn in groups/gas.py |
| G93b | V8 base plate (machined) | drawing: gas_spacers_deck | 1 EA | 6061-T6, 66 x 26.9 x 8.82 mm: V8's four M5 holes (25.4 mm circle at 45 deg) counterbored 9.5 x 5.2 mm deep from below, two 5.5 mm holes 49 mm apart for the deck screws; drawn in groups/gas.py |
| G77 | MFC spacers (machined) | drawing: gas_spacers_mfc | 5 EA | 6061-T6, 60.7 x 26.7 x 11.1 mm, 2 x 4.5 mm holes at the Alicat MC base holes; drawn in groups/gas.py |
| G94 | Gas brackets (machined): metering-valve channel, vent bulkhead angle, V9 bracket | drawing: gas_brackets;gas_brackets_deck | 3 EA | metering-valve channel, 1/8 in. 5052 bent, 11.4 mm hole (SS-SS4 panel hole); vent bulkhead angle, 1/4 in. 6061, 29/64 in. hole, two feet; V9 bracket, 1/2 in. 6061 leg 40 mm wide with the DP 4-hole pattern and a 1/4 in. foot; drawn in groups/gas.py |
| C7 | Filter cell (drawn part, machined) | drawing: filter_cell | 1 EA | 6061-T6, black anodized; M46 x 0.75 male (5.0 long) into C1's filter thread; 50.2 pocket for C6 then C5; SM2 internal thread for C15; 58 OD x 12.84 beyond the lens face |
| C11 | Purge spacer, 2.75 in. CF double knife edge (drawn part) | drawing: purge_spacer_cam;purge_spacer_bl | 2 EA | 304L, 69.85 OD x 25.4, bore 38; 6 x 1/4-28 blind taps 23 deep on each face, offset 30 deg; bore groove fed by a 1/4 in. 316L tube stub (orbital weld); helium leak check |
| C24 | Backlight bracket (drawn part, machined) | drawing: backlight_bracket | 1 EA | 6061-T6, 32 x 84 x 8; 2 x M6 slotted counterbores (+/-6 mm) into C3's nut channel; 8-32 tap for the TR6 stud |
| R3 | Custom gripper fingers with PEEK V-inserts (3 sets: one on the gripper, two spare), machined from R3a-R3e | drawing: fingers | 3 set | 6061-T6511 finger, rack face to tip 45 mm, 24 mm blade, foot on the Hand-E rack's two outer M3 holes and 2 x Ø2 dowels (Robotiq manual Fig. 5-4; the blade's web stands over the middle M3 hole); PEEK 90 deg V-insert (0.3 mm flat, 3.2 mm proud) seats in the c... |
| R5 | Camera bracket on the Hand-E's M4 accessory holes (bent 1/8 in. 5052-H32 sheet from R7a) | drawing: camera_bracket | 1 EA | L bracket: 34 x 33 leg on the Hand-E's +Y flat (2 x M4 x 8 into its M4x0.7 6-deep holes at x = +/-9, z = 76), 46 x 49 shelf under the D405 (2 x M3 x 6 into the camera's back pair); camera glass 133 mm from the UR flange, optical axis along the fingers, 56 m... |
| R6 | Station fiducial plates (AprilTag 36h11, 40 mm) on 1/8 in. 6061 (from R6a) | drawing: fiducials | 8 EA | 70 x 54 x 3.175 mm 6061-T6, black anodize and laser-marked tag (or a printed tag bonded on), two M4 flat-head screws (R6b) at +/-30 mm; one per hand-off point; drawing design/robotics/cad/parts/fiducial_plate |
| R7 | MiR VL-markers for docking, bent 1/8 in. 5052-H32 (from R7a), one per station dock plus a spare | drawing: vl_markers | 6 EA | 120 deg V with 150 mm sides and a 350 mm plate, 300 mm tall (MiR's VL-marker description; developed length 650 mm), two 40 mm feet; placed 150 mm ahead of each docked robot; drawing design/robotics/cad/parts/vl_marker |
| R9 | Sample hotel: 24-pocket carrier plate with finger reliefs and hinged polycarbonate lid (from R9a-R9d) | drawing: hotel_rack | 1 EA | 334 x 430 x 12.7 mm 6061-T651 plate, 4 x 6 pockets on 75 x 66 mm pitch, 1.5 deep with 1.5 mm clearance per side, finger reliefs 30 x 21 mm 6 deep beside each notch, 4 x M6 counterbores to the bench; 1/4 in. polycarbonate lid on two hinges (closed except whi... |
| R10 | Transport pod on the ER-FLEX deck: 6 carrier pockets with a polycarbonate lid (from R10a, R9b-R9d) | drawing: transport_pod | 1 EA | 259 x 218 x 12.7 mm 6061-T651 plate centered at x 235 on the deck, 3 x 2 pockets with the hotel's pocket and relief design, 4 x M6 x 20 into the deck's M6 fixing grid at (+/-100, +/-100) (deck holes at x 135 and 335, y +/-100); 1/4 in. polycarbonate lid on ... |
| E828 | Battery tray (custom) | drawing: batterytray | 1 each | Bent 14 ga steel: 140 x 157 mm base, 70 mm back flange with a 14 mm screw tab, 45 mm side walls, 20 mm front lip; two 8-32 screws |
| G61 | Furnace platform (drawn part, from the G71 offcut) | drawing: furnace_riser | 1 EA | 335.7 x 378.0 x 12.7 mm 6061-T651 from the 349 x 610 mm G71 offcut, flat on the deck; four M6 clearance holes counterbored 11.5 x 4 at the edge midpoints for G70i screws into tapped deck holes |
| G61a | Furnace foot shims (drawn part, from the G72 offcut) | drawing: furnace_shims | 4 EA | four 32 mm 6061 discs faced to the thickness that puts the tube axis on the cell axis: 4.5 mm nominal, 0 to 9 mm range (1/4 in. G72 offcut) |
| X2 | Machine shop hours | service: 26 h, work list in design/growth/cad | 26 h | deck and shelf plates (cut, notch, drill, 150 and 60 mm holes), gas panel, cell stands (rip, face, cradle bore, tap), furnace platform (cut, four counterbored holes), leg taps, door cutouts, T7 taps; about 26 h |
| XM1 | Machining in a BYU shop | service: 40 h, work list in design/mechanical/cad | 40 h | column, arm, mounts, riser, bend fixture, probe frame and pusher (6061); spool, spider, tip holder, carriers (304); tips cut and lapped from carbide rod |

For each item, please tell us:

1. The unit price at this quantity, and any price breaks or academic discount.
2. The lead time after order (stock, built to order, or factory lead time), and which items are long-lead.
3. Whether you can supply STEP models and dimensioned drawings.
4. Where the item is manufactured.
5. STEP files and PDF drawings for every part can be sent on request; quantities are per instrument.
6. C11 needs an orbital-welded 1/4 in. 316L tube stub: say if you weld or subcontract it.
7. Your price with our stock supplied (the BOM's McMaster lines) and with your own stock.

Thank you,

<Sterling fills in the signature>

---

## Notes for Sterling (delete before sending)

- Why this vendor: these lines have no public price or lead time.
- The BOM lines carry `quote-placeholder` or `estimate` prices until a reply comes back; then the reply's
  summary goes in `bom/quotes/` and `quote_ref` points to it (bom-and-sourcing skill).
- The BYU shop lines X2 and XM1 are priced as hours; this RFQ is the outside alternative.
