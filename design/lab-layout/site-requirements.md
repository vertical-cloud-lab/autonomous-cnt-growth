# Site requirements: what the CNT growth instrument needs from a room

**Draft (2026-12-15), agent-proposed; nobody has checked it against a real room, and nothing has been sent.** A
checklist for Sterling to send to BYU Facilities with the cover note
[`outreach/facilities-site-survey.md`](../../outreach/facilities-site-survey.md). It answers his note on the v4
status video at 4:26: "would be great if we could get the dimensions of the potential installation locations."
Every number in the "Instrument needs" column traces to the file or id beside it. All are first estimates that
Facilities and EHS can overrule.

Sources, shortened: **RN** = [`ROOM-NEEDS.md`](ROOM-NEEDS.md) (with its section number); **FAC** =
[`facility/requirements.md`](../../facility/requirements.md); **calcs** = [`out/room_calcs.json`](out/room_calcs.json);
**search** = [`out/layout_search.json`](out/layout_search.json). REQ ids are in
[`requirements/requirements.yaml`](../../requirements/requirements.yaml), DEC ids in
[`decisions/decisions.csv`](../../decisions/decisions.csv), and BOM lines in each subsystem's `bom.csv` (G growth,
SF safety, R robotics, LL lab layout). In the room columns, **to measure** (or **to check**) means a walk-through
answers it; **Facilities to supply** means it needs building records or Facilities' judgment; **none needed** means
the row is instrument data only. Any other entry is a fact from the repo, with its source.

## The two candidate rooms

- **The tidy room** (the most likely home, not final; DEC-939, 2026-12-31): a room cleared and laid out for the
  instrument alone, as an autonomous lab. Sterling, after a call with Rob: "Tidy room could become the autonomous lab.
  Seems like the most likely. Also has a fumehood." Building, room number and dimensions: _[Sterling to fill in]_.
  The repo does not know them yet, so every plan below keeps its assumed shape.
- **Rob Davis's lab** (the fallback; the default under DEC-930 until DEC-939). Building and room: _[Sterling to fill
  in]_. The repo knows only that it has "two long lab benches and a fume hood" (Sterling, video v3 at 4:40). There is
  no drawing; the lab plan ([`layout.py`](layout.py)) assumed 6.0 × 4.65 m with a 3.0 m ceiling.

**The fume hood is already in the plan.** Every plan in this repo includes one: a 4 ft bench-top hood (the Labconco
Protector XStream's footprint, 1,219 × 959 mm, on its base) in the north-west corner, with 1,000 mm in front of its
sash kept free of robot motion and the hood more than 10 ft from the door. With option C and the sputter module on the
shared load lock (DEC-214 option B, 2027-01-01) the room needs 6.05 × 5.80 m (35.1 m²), hood included
([`shared-lock/fit/out/fit.md`](../substrate/shared-lock/fit/out/fit.md)); with two load locks (option A, superseded)
it needed 8.3 × 5.1 m (42.3 m²); option C alone needs 6.0 × 5.1 m, also with the hood (section 11;
[`fit.md`](../substrate/sputter-module/fit/out/fit.md)). Because the tidy room has its own hood, none is bought (LL3
and LL4 stay at quantity 0). Its width, wall and sash still go into the layout check when Facilities sends the plan:
a hood on another wall can change the room's size.

## What we already know

- **Size.** Two benches (sample hotel and balance; at-line indenter), the growth module, its gas cabinet, the
  robot's charger, the safety panel and one robot lane fit 6.0 × 4.65 m (27.9 m²) with a 3.0 m ceiling. The mobile
  robot's 1,450 mm corridor and 1,800 mm turning circle set the size, so a room with no hood is only 50 mm
  narrower: 6.0 × 4.60 m (search). REQ-930 still asks for 40 m²; DEC-937 proposes 28 m² for the cell, with the
  operator's desk and the HEPA enclosure outside the robot's lane. With option C (the hot-wall tube, DEC-340) and the
  sputter module on the shared load lock the plan needs 6.05 × 5.80 m (35.1 m²), hood included (section 11; 8.3 × 5.1 m
  with option A's two load locks).
- **Exhaust.** 750 cfm of non-recirculating exhaust for the instrument (REQ-931), plus 286 to 476 cfm for a 4 ft
  fume hood: 1,036 to 1,226 cfm in the room (calcs).
- **Power.** Six dedicated 120 V 20 A circuits and a lockable disconnect (REQ-932). The robot's charger is safer
  on 208 V (RN 4), and the chiller adds one 120 V circuit.
- **Cooling water.** About 0.24 kW into the reaction cell's cooling coil at the hottest growth set point (950 C;
  0.63 kW on a hand upper bound), at about 1 L/min. The plan is a small chiller on the floor beside the growth
  enclosure (G57, Laird NRC400); building process water is the alternative.
- **Gases.** Hydrogen and ethylene in an exhausted three-cylinder gas cabinet, at most 200 cu ft of flammable gas
  in the lab (REQ-901); argon and helium cylinders; clean dry air at 60 to 100 psig for valve actuators (G76).
- **Oxygen and hydrogen.** A whole argon cylinder released into an 84 m³ room leaves 18.65 % O2 (19.38 % in
  126 m³), under OSHA's 19.5 %, so a fixed O2 monitor is required (REQ-922). A full hydrogen release through the
  cylinder's 0.004 in. orifice reaches 14.5 % of the lower flammable limit at 6 air changes an hour (limit 25 %)
  (calcs).
- **Who pays.** The MRI budget buys the instrument and its safety hardware; BYU provides the building work
  (exhaust, circuits, sprinklers, the room), described in words in the proposal with no dollar value (DEC-980).
- **When.** The proposal names the room. BYU's internal routing is about January 14, 2027, before NSF's January
  29 deadline ([`actions.md`](../../meetings/2026-12-08-davis-jensen-debrief/actions.md); RISK-952).

## 1. Room size and layout

| Item | Instrument needs (source) | Rob's lab | Tidy room |
|---|---|---|---|
| Floor plan | 6.05 × 5.80 m with option C and the sputter module on the shared load lock (8.3 × 5.1 m with option A's two load locks), 6.0 × 5.1 m with option C alone, both with the hood (section 11); the earlier plan without them, 6.0 × 4.65 m (6.0 × 4.60 m with no hood; search). Another shape works if the layout checks pass on it (RN, last section) | Plan assumes 6.0 × 4.65 m. To measure, or a dimensioned plan (PDF or CAD) | The most likely home (DEC-939): a dimensioned plan, Facilities to supply; add room for a desk and the HEPA enclosure, 908 × 740 mm (SF28): REQ-930's 40 m² counted both |
| Ceiling | 3.0 m or more (REQ-930) | Plan assumes 3.0 m. To measure | Facilities to supply |
| Clear height under ducts, pipes and lights | The tallest items stand 2.40 m (hood on its base) and 2.10 m (growth enclosure) and need 18 in. (457 mm) clear below sprinkler deflectors (RN 9). Gas lines and exhaust drops run at 2.15 to 2.4 m (RN 1) | To measure | Facilities to supply |
| Benches, hood, columns, sinks, fixed casework | Their positions decide where each station goes; the robot lane is 1,450 mm wide (DEC-931) | Two long benches and a fume hood (v3 video, 4:40). Bench length, depth, top height and legs; hood model, width, sash height and wall: to measure | It has a fume hood (Sterling, 2026-12-31), so LL3 and LL4 stay at quantity 0. Hood model, width, sash height and wall, and any benches and casework: Facilities to supply |
| Outside or shaft wall | The gas cabinet stands against one, so its duct is short (REQ-930) | Which wall: Facilities to supply | Facilities to supply |
| Room volume | Sets the O2 and hydrogen numbers above: 84 m³ in the plan (calcs) | From the measured plan | Facilities to supply |

## 2. Doors and the delivery path

| Item | Instrument needs (source) | Rob's lab | Tidy room |
|---|---|---|---|
| Room door | At least 32 in. (813 mm) clear (ADA 404.2.3), swinging out (DEC-715), with a vision panel (FAC). Height: the gas cabinet (SF22) is 1,903 mm tall, 1,963 mm to the top of its exhaust stack ([part.yaml](../../cad/library/matheson/1179F/part.yaml)), so upright and turned sideways it clears an 80 in. (2,032 mm) door by only 69 mm (RN 1). The growth enclosure as drawn, 1,800 × 750 × 2,100 mm (a placeholder), comes in as panels unless the door is 84 in. (RN 1) | Width, height, swing, threshold: to measure | Facilities to supply |
| Route from BYU receiving | Narrowest door, tightest turn, ramps and thresholds for a pallet jack (27 × 48 in. forks) carrying the crated mobile robot, about 300 kg ([`tools.csv`](../../tools/tools.csv) TL-45), the heaviest item known; the gas cabinet's own mass is not in the repo. (The commercial nanoindenter, M90, a fallback at quantity 0, would come in three crates of about 1,100 lb in all; [G200X part.yaml](../../cad/library/kla/G200X/part.yaml).) | Facilities to supply | Facilities to supply |
| Elevator, if the room is not on the dock's floor | Car size, door opening and rated load for the 300 kg crate, the pallet jack and two people | Facilities to supply | Facilities to supply |
| The robot at the door | It drives through only once, at delivery: MiR asks for 1,500 mm doorways with its default safety fields (RN 1) | none needed | none needed |

## 3. Floor

| Item | Instrument needs (source) | Rob's lab | Tidy room |
|---|---|---|---|
| Load rating and construction | Growth module: about 140 kg counted so far (112 kg of modeled parts in [`report.md`](../growth/cad/out/report.md), the 18 kg furnace and a pump of about 10 kg, an estimate, TL-47), plus its controls and enclosure, not yet weighed, on six leveling feet with 25 mm pads, each rated 750 lb (G70g), under a 1,470 × 600 mm deck. Gas cabinet: 1,016 × 493 mm on four 1/2 in. floor anchors (SF22), holding up to three size 300 cylinders of about 60 kg each (TL-46). Mobile robot: 209 to 229 kg ([ER-FLEX part.yaml](../../cad/library/enabled-robotics/102450/part.yaml)) on two 200 mm drive wheels and four 125 mm casters, 800 × 580 mm ([MiR250 part.yaml](../../cad/library/mobile-industrial-robots/mir250/part.yaml)) | Rated live load, slab or suspended floor, finish: Facilities to supply | Facilities to supply |
| Flat, level robot lane | Up to ±5 % slope; docking to ±3 mm needs a flat floor; thresholds 20 mm or less (over 50 mm not allowed); dry and clean (RN 6) | Slopes, joints, thresholds: to measure | Facilities to supply |
| Vibration | Ground-floor slab preferred for the at-line indenter, away from pumps, elevators and fans; no limit set yet (FAC) | Floor level and nearby machinery: Facilities to supply | Facilities to supply |
| Anchoring | Gas cabinet and every cylinder fixed to the wall or floor; the Wasatch Front is a high seismic area (RN 9) | Method: Facilities to supply | Facilities to supply |

## 4. Electrical

| Item | Instrument needs (source) | Rob's lab | Tidy room |
|---|---|---|---|
| Growth module | Two dedicated 120 V 20 A circuits: tube furnace (G1, 1.2 kW) and stage-heater supply (G84) (REQ-932) | Spare circuits and panel capacity: Facilities to supply | Facilities to supply |
| Other dedicated circuits | Four 120 V 20 A: control and safety panel with its UPS, robot charger, in-situ optics and computers, at-line mechanical testing (REQ-932) | Facilities to supply | Facilities to supply |
| Robot charger | MiR Charge 48V: 100 to 240 V AC, up to about 2 kW. At 120 V it draws 17 to 19 A, over the 16 A continuous limit of a 20 A circuit, so a 208 V 20 A circuit is the safer request; MiR's data sheet to confirm (RN 4) | Is 208 V in the room? Facilities to supply | Facilities to supply |
| Chiller | One more 120 V circuit, if the chiller route is chosen (section 5) | Facilities to supply | Facilities to supply |
| General outlets | 120 V 20 A at the sample-hotel bench (balance, cameras) (RN 4); 115 V plugs for the scroll pump (G40) and the HEPA enclosure (SF28) | Existing outlets and circuits: to measure | Facilities to supply |
| Receptacle types | NEMA 5-20R for 120 V 20 A and 6-20R for 208 V 20 A (agent-proposed; check each data sheet) | Existing types: to measure | Facilities to supply |
| Disconnect | A lockable disconnect within sight of the instrument (REQ-932) | Facilities to supply | Facilities to supply |
| Emergency power | None for the instrument: its own UPS keeps the safety loads up 30 min or more (SF12; REQ-932). Exhaust fans on emergency or standby power if the building has it (FAC) | Facilities to supply | Facilities to supply |

## 5. Cooling water and room temperature

| Item | Instrument needs (source) | Rob's lab | Tidy room |
|---|---|---|---|
| Heat, flow and pressure drop | 0.17 kW into the cell's cooling coil at 750 C and 0.24 kW at 950 C (0.63 kW on a hand upper bound); about 1 L/min; 0.22 to 0.33 bar through the coil, fittings and flow switch (G50, G51; [`cooling.py`](../growth/analysis/cooling.py), run; the upper bound matches [`sizing.md`](../growth/analysis/out/sizing.md) S5, 648 W at 1,000 C) | none needed | none needed |
| Plan of record: chiller | A small self-contained recirculating chiller on the floor beside the growth enclosure: Laird NRC400 (G57), 400 W at 20 C, 100 to 230 V, 4.85 A at most, 413 x 274 x 400 mm, 24 kg. Air enters its front and leaves its back; Laird asks for 0.4 m clear in front and behind and 0.25 m at each side (manual section 9, fig. 6), so it cannot sit inside the bench. In the lab plan it stands in the 816 mm gap between the fume hood and the growth enclosure, back 0.4 m from the wall, which leaves 201 mm at each side, 49 mm short of Laird's 0.25 m: move the enclosure 50 mm east, find another spot, or ask Laird whether 0.2 m will do (open item). It needs one 120 V circuit and puts the coil's heat plus its own power draw (about 0.6 kW at most) into the room | Can the room's cooling take it? Facilities to supply | Facilities to supply |
| Chiller's floor spot | 0.91 × 1.07 m with Laird's clearances (413 × 274 mm unit, 0.25 m each side, 0.4 m in front and behind), within about 2 m of the growth module's left end for the hoses (groups/water.py). The lab plan's gap between the hood and the growth enclosure is 816 mm wide: 97 mm short across | Check the gap on the measured plan, or name another spot: Facilities to supply | Facilities to supply |
| Alternative: process water | Supply and return within reach of the growth module, 15 to 25 C, at least 1.5 bar between supply and return, and a drain nearby; the flow switch (G51) trips the heater on low flow (REQ-912) | Is there process cooling water in or near the room? Facilities to supply | Facilities to supply |
| Room temperature | Stable for the mechanical tests; no limit set yet (FAC). The tube furnace adds up to 1.2 kW (G1) | Set point and daily swing: Facilities to supply | Facilities to supply |

## 6. Gases and compressed air

| Item | Instrument needs (source) | Rob's lab | Tidy room |
|---|---|---|---|
| Gas cabinet | Matheson 1179F (SF22), 1,016 × 493 mm footprint, against an outside or shaft wall (REQ-930), 914 mm clear in front of its doors (RN 5) | Which wall can take it: Facilities to supply | Free to go on an outside or shaft wall, with the door where the plan wants it (RN, tidy-room option); which wall: Facilities to supply |
| Cylinders | Only cylinders in use stay in the room; spares in BYU's gas store (NFPA 45 10.1.2). H2 and C2H4 in the cabinet; argon and helium chained to a wall or in the cabinet's third spot (NFPA 45 10.1.5; RN 5) | Where spares are kept now, and who delivers: Facilities to supply | Facilities to supply |
| Flammable gas limit | At most 200 cu ft at NTP of H2 plus C2H4 in the lab; never above the control area's allowance, 1,000 cu ft before sprinkler and cabinet increases (REQ-901) | Floor level, and flammable gas already kept in the same control area: Facilities or EHS to supply | Facilities or EHS to supply |
| House gases | None needed; house argon would replace one cylinder. No house vacuum (RN 5) | House argon or nitrogen? Facilities to supply | Facilities to supply |
| Compressed air | Clean, dry, oil-free air at 60 to 100 psig, low flow, for the air-actuated gas valves (G32, G34, pilots G76), the gate valve (G16) and the pump valve (G39); no BOM line supplies it yet ([`overview.md`](../../docs/overview.md) question 67) | House air or nitrogen at the instrument? Facilities to supply | Facilities to supply |
| Process gas lines | Five 1/4 in. 316L stainless lines, cabinet to growth module, about 21 m in all, on the wall at about 2.15 m (calcs; RN 5) | Who installs them: Facilities to supply | Facilities to supply |

## 7. Exhaust and ventilation

| Item | Instrument needs (source) | Rob's lab | Tidy room |
|---|---|---|---|
| Gas cabinet branch | At least 450 cfm, continuous, through its 8 in. stack (SF22; REQ-931) | Facilities to supply | Facilities to supply |
| Growth enclosure branch | At least 150 cfm, continuous; the reactor vent and pump exhaust join it (REQ-931; [`interfaces.md`](../../docs/interfaces.md)) | Facilities to supply | Facilities to supply |
| CNT handling station | About 150 cfm; the HEPA enclosure's canopy has a 6 in. collar (SF28, SF34; REQ-919) | Facilities to supply, or EHS accepts the existing hood instead (DEC-932) | Facilities to supply |
| Instrument total | At least 750 cfm of non-recirculating laboratory exhaust (REQ-931) | Spare capacity: Facilities to supply | Facilities to supply |
| Fume hood | 286 to 476 cfm for a 4 ft hood at 60 to 100 fpm with an 18 in. sash (calcs) | Existing hood: its flow, face velocity and last certification: Facilities to supply | It has one (Sterling, 2026-12-31): its flow, face velocity and last certification, Facilities to supply |
| Room total | 1,036 to 1,226 cfm with the hood; 886 to 1,076 cfm if the hood also serves CNT handling (calcs) | Facilities to supply | Facilities to supply |
| Fan status | A dry contact per exhaust branch to the safety controller, or the instrument's own pressure switches (REQ-909; SF19) | Facilities to supply | Facilities to supply |
| Make-up air | Room negative to the corridor, make-up air for the total, at least 6 air changes an hour, and a door still easy to open (REQ-931; FAC; RN 3) | Present air changes and pressure: Facilities to supply | Facilities to supply |

## 8. Network and alarms

| Item | Instrument needs (source) | Rob's lab | Tidy room |
|---|---|---|---|
| Wired network | Two or more drops at the instrument (FAC); the plan has nine wired devices (instrument computer, safety controller status, seven camera Pi 5s), so drops or small switches (RN 8) | Existing drops: to measure | Facilities to supply |
| Wi-Fi | Coverage over the whole room for the mobile robot, 2.4 GHz 802.11 g/n or 5 GHz 802.11 a/n/ac (RN 8) | Facilities or OIT to supply | Facilities or OIT to supply |
| Remote access | No inbound remote control of hardware; access follows BYU OIT rules (REQ-940) | none needed | none needed |
| Alarm path | Gas, O2 and trip alarms reach an on-call person within 5 min (REQ-920): a building automation point or paging path | Facilities to supply | Facilities to supply |

## 9. Fire protection and gas detection

| Item | Instrument needs (source) | Rob's lab | Tidy room |
|---|---|---|---|
| Sprinklers | Room sprinklered (REQ-930); the gas cabinet's own 155 F head (1/2 in. NPT on top) connects to the building system (SF22; FAC) | Sprinklered? Who connects the cabinet's head? Facilities to supply | Facilities to supply |
| Hydrogen detectors | A catalytic detector at the ceiling above the instrument, about 0.3 m below it, on a 4 in. square electrical box that the electrical contractor supplies (REQ-906, REQ-930; SF32) | Ceiling type and mounting point: to measure | Facilities to supply |
| O2 monitor | Fixed monitor at breathing height, horn outside the door (SF16; REQ-922) | Wall space and conduit: Facilities to supply | Facilities to supply |
| Extinguisher | By the door, type set by EHS; the plan has a 10 lb CO2 unit (R19; FAC) | Existing unit and type: to measure | Facilities to supply |

## 10. Access and safety

| Item | Instrument needs (source) | Rob's lab | Tidy room |
|---|---|---|---|
| Access | Card access; door window or vision panel (REQ-930; FAC) | To check | Facilities to supply |
| Signs | NFPA 704 placard and hazard signs on the door (REQ-930) | To check | Facilities to supply |
| Eyewash and safety shower | No corrosive liquids at the instrument (isopropanol only, for optics; [`maintenance.csv`](../../tools/maintenance.csv)), so the repo sets no need; EHS decides | Nearest of each and walking distance: to measure | Facilities to supply |

## 11. The sputter module for the iron (DEC-210, agreed 2026-12-31)

Rewritten 2026-12-31 (issue 119). Rob and Sterling replaced the e-beam evaporator with a small sputter gun that adds
only the iron to Al2O3 made beforehand in the cleanroom (DEC-210). The fit check in
[`design/substrate/sputter-module/fit/`](../substrate/sputter-module/fit/out/fit.md) puts option C's hot-wall module
(DEC-340) and the robot-served sputter module into this plan; the layout and the numbers below are agent-proposed.
The e-beam version of this section (208 V three-phase, X-ray survey) is in this file's history at commit 1479a6e.

| Item | Instrument needs (source) | Rob's lab | Tidy room |
|---|---|---|---|
| Floor plan | About 6.05 × 5.80 m (35.1 m²) for option C and the sputter module on the shared load lock (issue 119, 2027-01-01; shared-lock/fit/out/fit.md); 8.3 × 5.1 m (42.3 m²) with option A's two load locks (the e-beam needed 8.4 × 5.1 m); about 6.0 × 5.1 m for option C alone (RISK-343). Both include the 4 ft hood in the north-west corner | Facilities to supply | Facilities to supply |
| Ceiling | About 2.25 m clear over the module for a target change: the gun lifts 0.29 m out of its nipple, its top reaches 2.08 m, and 0.15 m is kept for hands; about 1.96 m if the nipple comes off with the gun (top at 1.81 m) (sputter-module/cad/out/report.md) | to measure | to measure |
| 208 V three-phase | Not needed: it was for the e-beam supply, which is gone | none needed | none needed |
| 120 V | Two 20 A circuits at the module: the chiller alone on one; the DC sputter supply (PD500X2, 1 kW out), turbo controller, scroll pump, gauges, crystal monitor and argon flow controller on the other. The supply's input rating is not yet read from Lesker's sheet | Facilities to supply | Facilities to supply |
| Cooling water | Proposed (Rob, 2027-01-01; DEC-217): building chilled water for the gun and the crystal sensor instead of the chiller, about 3.8 L/min at 15 to 25 C and 2 C above the dew point, conductivity to check if the gun's water is at cathode potential (REQ-933; shared-lock/process/README.md section 4 lists the questions for Facilities). Before: none from the building: the chiller (SB45, 1.4 kW) cools the gun (about 200 W at the highest film power), the turbo and the crystal monitor; the gun's minimum flow is not published (the vendor draft asks) | none needed | none needed |
| Argon | One UHP argon cylinder for the gun (SP04, SP08): at most about 41 sccm while sputtering (2 mTorr at the turbo's 260 l/s; sputter-module/out/results.md); separate from the growth gases or shared, as Facilities and EHS prefer | Cylinder spot: to check | Facilities to supply |
| Floor load | Less than the evaporator's 306 kg (one 10 in. cross instead of two, no source cross); the rack is smaller (about 110 kg, an assumption) | Rated live load: Facilities to supply | Facilities to supply |
| Nitrogen and compressed air | Dry nitrogen to vent the load lock and chamber; compressed air for the gate valve, lid and shutter (SB33, SB44, SB48, SP17) | House nitrogen or air at the instrument? (question 12) | Facilities to supply |
| Electrical safety | Up to 1,000 V DC at the gun's connector (RISK-208): a covered connector and an interlock chain that cuts the supply on water, vacuum and cover (SB54, SP06). No X-rays, so no dose survey | none needed | none needed |

## Questions for Facilities

For the tidy room (the most likely home, DEC-939) and for Rob's lab (the fallback):

1. Building, room number and a dimensioned floor plan (PDF or CAD) showing walls, columns, doors, windows,
   benches, sinks and fixed casework. Which walls are outside walls or next to a shaft?
2. Ceiling height, and the lowest clear height under ducts, pipes, lights and sprinkler deflectors.
3. The route from BYU receiving: the narrowest door (clear width and height), tightest turn, ramps and
   thresholds; for an elevator, its car size, door opening and rated load. Can receiving bring in a 300 kg crate
   and a 1.9 m tall gas cabinet?
4. The floor: slab on grade or suspended, rated live load and finish. May a gas cabinet be anchored to it with
   four 1/2 in. anchors? Are pumps, elevators or air handlers nearby?
5. Electrical: how much spare capacity does the room's panel have? Can it take seven dedicated 20 A circuits (six
   at 120 V, and one at 208 V for the robot's charger) and a lockable disconnect near the instrument? Which
   receptacle types are there now? For the sputter module (section 11): two more 120 V 20 A circuits (no
   three-phase is needed now that the e-beam evaporator is dropped).
6. Is the building on emergency or standby power, and are the lab exhaust fans on it?
7. Cooling: is there process cooling water in or near the room (supply temperature, pressure difference between
   supply and return, pipe size, a drain)? If not, can the room's air conditioning take a small chiller's heat?
8. What is the room's temperature set point, and how much does it swing in a day?
9. Exhaust: how much non-recirculating exhaust is spare for this room? The instrument needs at least 750 cfm in
   three branches (450 cfm through the gas cabinet's 8 in. stack, 150 cfm for the growth enclosure, about 150 cfm
   for a HEPA enclosure), plus any fume hood. Does the exhaust run around the clock?
10. For the hood in the tidy room (and in Rob's lab): its width, sash height, wall, exhaust flow, face velocity
    and last certification date.
11. Can each exhaust branch's fan status reach the instrument as a dry contact? What are the room's present air
    changes an hour and pressure relative to the corridor, and can make-up air be added for 1,000 to 1,200 cfm
    (750 cfm in a room with no hood)?
12. Is there house compressed air (clean, dry, oil-free, 60 to 100 psig) or house nitrogen at the instrument?
    House argon?
13. Who installs process gas lines (five 1/4 in. stainless lines, about 21 m), where are spare cylinders stored,
    and who delivers them?
14. Is the room sprinklered, and who would connect the gas cabinet's 1/2 in. sprinkler head? Which floor is the
    room on, and what flammable gas is already kept in the same control area?
15. Can hydrogen detectors go on the ceiling, an O2 monitor at breathing height and a horn outside the door? Is
    there a building automation point or paging path that can carry the instrument's alarms to an on-call person?
16. How many wired network drops does the room have, can more be added, and does BYU's Wi-Fi cover the whole
    room on 2.4 and 5 GHz?
17. Is the door on card access with a vision panel, and how far is the nearest eyewash and safety shower?
18. Can Facilities confirm the chosen room's exhaust and power before about January 14, 2027, so the proposal can
    name it?
