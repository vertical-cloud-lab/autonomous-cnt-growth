# Record changes proposed by the infiltration-stack study (issue 119)

Nothing here is in the shared records: this study writes only in `design/growth/infiltration-stack/`. Decision,
risk and requirement ids are left for the integrator to assign (`DEC-?`, `RISK-?`, `REQ-?`, numbered within this file
as a, b, c so they can refer to each other). "Proposed (Rob)" marks what Rob asked for in the issue 119 comment;
everything else is agent-proposed and needs his or Sterling's OK. Numbers come from [`compare.py`](compare.py)
([`out/compare.md`](out/compare.md)), [`cad/model.py`](cad/model.py) ([`cad/out/report.md`](cad/out/report.md)),
[`cad/robot_path.py`](cad/robot_path.py) ([`cad/out/robot_path.md`](cad/out/robot_path.md)) and [`heat.py`](heat.py)
([`out/heat.md`](out/heat.md)).

## BOM: `metrology/bom.csv`, next to route C's PS50 to PS56 (option lines, qty 0)

The stacked furnace is a variant of route C, so its lines sit with route C's and a budget scenario switches them on.
Ids PS70 to PS79 are free in `metrology/bom.csv` (it uses PS1 to PS35, PS50 to PS56, PS60 to PS63).

**Change one existing row (applies to route C as well):** PS50 names OTF1200XS25V110, the 1 in. tube furnace (G1's
part number, link and price), while its spec says 50 mm tube. An infiltration tube that takes option C's 54 x 30 mm
sled in a 44 mm bore needs the 2 in. furnace (GC01). Route C's parts move from 22,078 to 40,078 USD to 22,180 to 40,180.

```csv
PS50,metrology/pore-structure (infiltration option),"Option (infiltration route C, a second furnace for infiltration only): tube furnace","1200 C, 50 mm OD tube, 200 mm heated length, 120 V 20 A, PID with over-temperature cutout (as GC01)",0,EA,MTI Corporation,OTF1200XS50V110,MTI Corporation,OTF-1200X-S,https://mtixtl.com/products/otf-1200x-s?variant=44631001137400,3498.00,3498.00,fetched,2026-12-15,14,42,estimate (not shown on page),candidate,,,REQ-261; REQ-262,,"Price and part number as GC01 (fetched 2026-12-15); was OTF1200XS25V110, the 1 in. tube furnace (G1), which cannot take option C's sled (design/growth/infiltration-stack/records-proposals.md). Issue 122 (agent-proposed): infiltration/routes.py; budget.yaml switches it on in one scenario."
```

**New rows** (all qty 0, prices estimates unless a fetch date is given; `traces_to` uses route C's REQ-261 and
REQ-262 plus this file's new requirements once they have ids):

```csv
PS70,metrology/pore-structure (infiltration option),"Option (infiltration, stacked furnace): argon purge mass flow controller, 2 SLPM","as G26: 40-2000 sccm, RS-232/Modbus; purges the upper tube's 1.52 L, 5 volumes in 3.8 min, after every drawer opening",0,EA,Alicat Scientific,MC-2SLPM-D-DB9M kit,Alicat Scientific,MC-2SLPM-D-DB9M,https://store.alicat.com/products/flow-controller?variant=36393697214617,1841.00,1841.00,fetched,2026-12-09,3,10,stated on page (ready to ship),candidate,,,REQ-261; REQ-262; REQ-905,,"Price as G26. Issue 119 stacked infiltration furnace (agent-proposed): design/growth/infiltration-stack/."
PS71,metrology/pore-structure (infiltration option),"Option (infiltration, stacked furnace): furnace slide","two 15 mm profile guide rails 1,000 mm, four carriages, 12.7 mm 6061 carriage plate",0,EA,McMaster-Carr,,,,,450.00,1200.00,estimate,2027-01-01,5,20,estimate,to-source,,,REQ-261; REQ-262,,"Estimate: rails 100 to 250 each, carriages 50 to 125 each, plate 50 to 200. Issue 119 stacked furnace (agent-proposed): design/growth/infiltration-stack/cad/model.py up_rails, up_carriage."
PS72,metrology/pore-structure (infiltration option),"Option (infiltration, stacked furnace): furnace slide drive","450 mm stroke screw or belt actuator, stepper and driver, home and end switches, flat cable chain for the furnace's power and thermocouple",0,EA,McMaster-Carr,,,,,500.00,1500.00,estimate,2027-01-01,5,30,estimate,to-source,,,REQ-261; REQ-262,,"Issue 119 stacked furnace (agent-proposed): model.py up_slide_drive, up_cable_chain."
PS73,metrology/pore-structure (infiltration option),"Option (infiltration, stacked furnace): drawer slide and actuator","full-extension slide 450 mm and an electric linear actuator 400 mm stroke with position feedback, behind the tube",0,EA,McMaster-Carr,,,,,200.00,700.00,estimate,2027-01-01,5,20,estimate,to-source,,,REQ-261; REQ-262,,"Issue 119 stacked furnace (agent-proposed): model.py up_drawer_slide, up_drawer_actuator. Sits 75 mm behind the furnace's shell (about 72 C at 900 C): check the actuator's temperature rating."
PS74,metrology/pore-structure (infiltration option),"Option (infiltration, stacked furnace): drawer cap, rod and key","KF50 blank machined as the drawer cap, 10 mm alumina rod 300 mm, cap bracket, key for the sled's post",0,EA,McMaster-Carr,,,,,150.00,400.00,estimate,2027-01-01,7,30,estimate,to-source,,,REQ-261; REQ-262,,"Issue 119 stacked furnace (agent-proposed): model.py up_drawer_cap, up_drawer_rod."
PS75,metrology/pore-structure (infiltration option),"Option (infiltration, stacked furnace): quartz sled with alumina post","as GC17: fused-quartz sled 54 x 30 mm with runners, end stop and finger reliefs; alumina post",0,EA,to-source (custom quartz shop),custom (quote),,,,400.00,1200.00,quote-placeholder,2026-12-15,28,84,estimate (custom glass),to-source,,,REQ-261; REQ-262,,"Price as GC17. Issue 119 stacked furnace (agent-proposed): model.py up_sled."
PS76,metrology/pore-structure (infiltration option),"Option (infiltration, stacked furnace): frame and hood floor","40 mm T-slot posts and beams (about 12 m), feet and brackets; 12.7 mm 6061 plate 1,216 x 510 mm as the hood's floor",0,EA,McMaster-Carr,,,,,850.00,1500.00,estimate,2027-01-01,5,20,estimate,to-source,,,REQ-261; REQ-262,,"Estimate: 0.35 to 0.45 USD/cm of 40 mm T-slot plus 250 to 500 of plate. Issue 119 stacked furnace (agent-proposed): model.py up_posts, up_beams, up_support_plate."
PS77,metrology/pore-structure (infiltration option),"Option (infiltration, stacked furnace): ventilated hood","2 mm aluminum walls and roof, polycarbonate service door with a coded door switch (as SF20), port shutter and actuator, exhaust flow switch (as SF19)",0,EA,McMaster-Carr,,,,,1200.00,3000.00,estimate,2027-01-01,7,161,"estimate; the SF20 switch had a 23-week factory lead at DigiKey (2026-12-10)",to-source,,,REQ-261; REQ-262,,"SF20 194.00 fetched 2026-12-10; SF19 31.97 to 46.04 search snippet 2026-12-09. Issue 119 stacked furnace (agent-proposed): model.py hood_*."
PS78,metrology/pore-structure (infiltration option),"Option (infiltration, stacked furnace): O2 sensor on the upper tube's exhaust","percent-level O2 sensor and transmitter, 4-20 mA; enables the flammable valves only at or below 1 % O2 (REQ-905)",0,EA,to-source,,,,,400.00,1500.00,estimate,2027-01-01,7,30,estimate,to-source,,,REQ-261; REQ-262; REQ-905,,"The drawer lets air into the upper tube every run. Issue 119 stacked furnace (agent-proposed)."
PS79,metrology/pore-structure (infiltration option),"Option (infiltration, stacked furnace): controller I/O and thermocouples","I/O for the slide, drawer, shutter, interlocks and the furnace; thermocouples for the coupling and the hood",0,EA,DigiKey,,,,,800.00,2000.00,estimate,2027-01-01,7,30,estimate,to-source,,,REQ-261; REQ-262,,"Route C's PS56 without its enclosure and bench (PS76, PS77). Issue 119 stacked furnace (agent-proposed)."
```

**Total of the stacked variant** (PS50, PS51, PS53, PS54, PS55, PS70 to PS79): **17,471 to 31,021 USD**, against route
C's 22,078 to 40,078 USD as routes.py costs it (22,180 to 40,180 with PS50 corrected). PS51, PS53, PS54 and PS55 are
used as route C describes them (PS54 also covers the fixed exhaust line; PS55 is the hood's 4 in. duct tie-in and
the second detector at the hood's top).

**budget.yaml: yes, one scenario**, beside route C's, so the proposal can show either:

```yaml
  - name: Hot-wall tube (option C) + stacked infiltration furnace (robot-loaded)
    note: >-
      Option C plus route C's infiltration furnace stacked above the growth furnace and loaded by the robot
      (proposed (Rob), issue 119; design/growth/infiltration-stack/, agent-proposed details): no load lock or
      transfer arm (PS52) and no bench (PS56); a furnace slide, drawer, frame, ventilated hood, argon purge
      controller and O2 sensor instead (PS70 to PS79).
    option: C
    add: [PS50, PS51, PS53, PS54, PS55, PS70, PS71, PS72, PS73, PS74, PS75, PS76, PS77, PS78, PS79]
```

With the option C request at 936,390 to 1,365,313 USD (bom/cost.md, per the main run), this scenario would be about
953,861 to 1,396,334 USD if parts add one for one, as route C's scenario does (958,468 to 1,405,391).

Alternative to PS50 + PS71 + PS72, not costed: MTI's compact automatic sliding furnace for 2 in. tubes
(OTF-1200X-50-SL, about 1.5 kW at 208 to 240 V per MTI's listing, price on request): it would need a 208 to 240 V
circuit (the growth furnaces are 120 V) and a quote.

## Decisions (ids to assign)

| Id | Subsystem | Decision | Options considered | Chosen | Why | Decided by | Evidence |
|---|---|---|---|---|---|---|---|
| DEC-? (a) | growth | Where route C's infiltration furnace stands and how it is loaded | C as in PR 123 (own bench, load lock and magnetic transfer arm); C stacked above the growth furnace, loaded by the robot, the furnace sliding over the sample | C stacked, as the planning variant of route C (DEC-262 stays: route C) | 4,607 to 9,057 USD less in parts (same furnace); same growth pace (25 to 42 runs a day); one robot parking spot serves the lock's lid and the upper tube; no floor space | proposed (Rob), issue 119 comment 2027-01-01: "The robot takes the forest out of the load lock, weighs it and sets it in the upper tube, about 5.5 ft above the floor and 12 in. to the side of the growth tube. The furnace then slides over the sample, so this tube needs no load lock, transfer arm or pump." | design/growth/infiltration-stack/ |
| DEC-? (b) | growth | Which side of the growth tube the upper tube is on | front (toward the robot); rear | front, 304.8 mm (12 in.) from the growth tube's axis | from a parking spot in front of the lock, the arm reaches a carrier 5.5 ft up only within about 650 mm of its shoulder in plan; a rear tube would be about 1,000 mm away; the rear also holds option C's side camera and the growth lid's swing | agent-proposed | cad/model.py SIDE_WHY; report.md |
| DEC-? (c) | growth | How far the carrier comes out | 76.2 mm (Rob's "about 3 in."); 90 mm | 90 mm past the tube's sealed end (the shut cap's face) | the Hand-E body clears the hood's +x wall by 18.5 mm at 90 mm and 4.7 mm at 76.2 mm | agent-proposed (Rob to confirm) | report.md |
| DEC-? (d) | growth | How the sample leaves and enters the upper tube | robot pushes the sled with a tool; drawer with a fixed shelf; drawer with the sled on a rod | drawer: the KF50 cap on a telescopic slide carries option C's sled on a 10 mm alumina rod (284 mm); slide and actuator behind the tube; exhaust from the fixed coupling | a fixed shelf would stand where the cap sweeps; rod sag 0.03 mm (0.24 mm under the gripper's 5 N); slide and actuator in front were in the arm's path; no gas line moves | agent-proposed | report.md; robot_path.md |
| DEC-? (e) | growth | How the upper furnace moves | tube moves through a fixed furnace; furnace slides over a fixed tube; MTI's sliding model | the GC01 furnace on a 400 mm rail slide, held at 900 C, parked toward the gas end while loading (sample 213 mm outside it) | keeps the tube and gas joints fixed; reuses option C's furnace and spares; no ramp per run | proposed (Rob) for the slide, agent-proposed details | report.md |
| DEC-? (f) | growth | Flammable-gas and heat controls at the upper furnace | open frame under room exhaust; ventilated hood | ventilated hood: 4 in. duct to the building exhaust, exhaust flow switch and door switch interlocked to the upper tube's flammable valves, detector at its top, port shutter closed except while the drawer is open; the hood's floor is the heat shield (bare aluminum underside, no water) | ethylene and hydrogen at 900 C above head height; the growth furnace's loss changes by 0.4 to 0.8 W of 189 W, so no other shield | agent-proposed (BYU EHS to review) | heat.md; design/safety |
| DEC-? (g) | growth | Where the robot parks for the stack | separate spots; one spot | one spot: arm base x = 950, y = -600 mm (option C frame), heading +x; docking axis 255 mm off the face line | both hand-offs without a drive; from the lab plan's dock (590 mm) the upper tube is farther (robot_path.md variant) | agent-proposed | robot_path.md |
| DEC-? (h) | metrology | PS50's part number | OTF1200XS25V110 (1 in., as G1); OTF1200XS50V110 (2 in., as GC01) | OTF1200XS50V110 | the infiltration tube takes option C's sled (44 mm bore) | agent-proposed (record fix) | metrology/bom.csv PS50; bom/bom.csv GC01 |

## Risks (ids to assign; BYU matrix fields for the requirements-and-risks pass)

| Id | Kind | Hazard or failure | Cause | Effect | Controls | Verified by |
|---|---|---|---|---|---|---|
| RISK-? (a) | safety (impact) | Head strike on the hood's underside | the hood's floor is 1,344 mm above the floor and overhangs option C's enclosure face by 215 mm | a person standing up at the growth enclosure hits the plate's edge | padded, striped edge; or carry the growth enclosure's face up to the hood so nobody stands under it | walk-through with the real enclosure; BYU EHS |
| RISK-? (b) | safety (fire) | A second point of flammable-gas use above head height (RISK-264 for the stack) | ethylene and hydrogen lines, joints and a furnace at 900 C in a hood 1.3 to 2.0 m up; hydrogen collects at the top | a leak or plume at the upper furnace | the growth module's cabinet, excess-flow orifices and shutoff; detector at the hood's top; exhaust flow switch and door switch on the upper tube's valves; port shutter; BYU EHS review before gas | design-for-x review; BYU EHS |
| RISK-? (c) | safety (fire) | Air in the upper tube every run | the drawer opens the tube to room air twice a run (no load lock) while the parked furnace stays hot over the gas end | a flammable mixture if C2H4 or H2 flowed with air in the tube | flammable valves closed before the drawer opens; argon flowing out of the open end; after it shuts, 5 volumes of argon and O2 at or below 1 % (PS78) before the flammable valves are enabled (REQ-905) | interlock dry run; O2 log |
| RISK-? (d) | technical | The loading-end coupling's O-ring runs hot | the loading end cannot hold MTI's thermal block (the sled passes); the coupling is 100 mm from the furnace's end cap during infiltration | outgassing or a leak | measure at 900 C before the first gas run; FFKM O-ring or a finned coupling if it passes 150 C | thermocouple on the coupling |
| RISK-? (e) | technical (robot) | Little room at the upper tube | the carrier is 1.67 m up beside the hood's wall | a dock error of a few mm puts the wrist into the hood (3.9 mm from wrist 3 to the hood's wall; 1,037 of 1,125 mm reach on the path; from the lab plan's dock 1,126 mm, just past the limit) | robot_path.py at the measured dock pose; the camera kept away from the hood (wrist yaw 180 deg); a taller tower or a lower tube as fallbacks | robot_path.py; commissioning |
| RISK-? (f) | project (layout) | The parking spot the stack needs is not in the lab plan | the plan docks the robot 590 mm off option C's face line; the stack's spot is 255 mm off it, in front of the lock and east of the growth enclosure | the upper tube is out of reach, or the robot's spot overlaps the sputter side | reserve that floor in the lab layout; or move the upper tube toward the robot | design/lab-layout update |
| RISK-? (g) | technical | Cooling sets the upper tube's cycle | the forest and sled cool from 900 C in 3.4 min (to 200 C) to 11.6 min (to 60 C) | the upper tube's cycle stretches to 36 min | open the drawer at 200 C if the finger inserts allow it | timing on the first runs |
| RISK-? (h) | safety (service) | Servicing the upper furnace above a running growth enclosure | the upper furnace is 1.3 to 2.0 m up | a person on a platform above a hot furnace with flammable gas | step platform; the upper tube's own lockout; service with its gas off (door switch) | BYU EHS; service procedure |
| RISK-? (i) | technical | The alumina rod breaks | a robot or drawer fault pushes on the sled | the sled drops in the tube or the hood | spare rods and sleds (PS74, PS75); current limit on the drawer actuator | first runs |

## Requirements (ids to assign)

| Id | Statement | Verified by |
|---|---|---|
| REQ-? (a) | With the drawer open, the carrier's center sits 90 mm (+-5) past the upper tube's sealed end, outside the hood, with 10 mm or more between the gripper's body and the hood's wall. | cad/model.py (report.md) |
| REQ-? (b) | From one parking spot the robot places and picks at the upper tube and picks at the shared lock's lid with the arm at 95 % of its reach or less and 1.5 mm or more to every part, wrist camera and cables included. | cad/robot_path.py (robot_path.md) |
| REQ-? (c) | The upper stack leaves option C's side camera field, backlight field, growth furnace lid swing (0 to 104 deg, 25 mm or more) and the shared lock lid's corridor clear. | cad/model.py (report.md) |
| REQ-? (d) | The hood exhausts at least 100 cfm (estimate; BYU EHS sets the number; the upper furnace's 256 W warms it 4.5 K at 100 cfm), with a flow switch and a door switch that disable the upper tube's flammable valves. | design-for-x review; heat.md |
| REQ-? (e) | Before the upper tube's flammable valves are enabled: at least 5 tube volumes of argon and O2 at or below 1 % at its exhaust (REQ-905 applied to the upper tube, which takes in air every run). | interlock test |
| REQ-? (f) | The upper tube's cycle is no longer than the growth tube's, so infiltration never sets the pace (compare.py: 15 to 36 min against 34 to 57 min). | timing on the first runs |
| REQ-? (g) | The loading-end coupling's O-ring stays at or below 150 C with the upper furnace at 900 C. | thermocouple measurement |
