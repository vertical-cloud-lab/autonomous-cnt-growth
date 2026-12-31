# Room needs: what the lab layout depends on

Status (2026-12-12): **agent-proposed; nobody has checked it against a real room yet.** Every box below is a number the lab layout
relies on. Take this list and a tape measure through Rob's lab. Where the room differs, change `DEFAULTS` in
[`layout.py`](layout.py) and re-run the checks (the commands are at the end).

The layout assumes Rob's lab is "two long lab benches and a fume hood" (Sterling's comment on video v3 at 4:40).
We have no drawing of that room, so the plan is the smallest rectangle that holds those pieces and the robot cell,
**6.0 × 4.65 m = 27.9 m²**, with a 3.0 m ceiling. Coordinates are in mm: x runs east along the south wall from the
west wall, y runs north from the south wall. The general facility requirements (REQ-930 to REQ-932) are in
[`facility/requirements.md`](../../facility/requirements.md). This file adds what this particular layout needs.

## What sets the room's size

`python design/lab-layout/check_layout.py --search` shrinks one side of the room 25 mm at a time and reports the
first rule that fails ([`out/layout_search.json`](out/layout_search.json)):

| Side | Plan | Smallest that passes | What fails one step smaller |
|---|---|---|---|
| Width (north-south) | 4,650 | 4,625 | The robot's path enters the 1,000 mm zone in front of the hood's sash |
| Length (east-west) | 6,000 | 6,000 | MiR's 1,800 mm turn circle at the at-line entry hits the charger |
| Width, no hood | 4,650 | 4,600 | The growth module's docking marker enters MiR's 1,450 mm corridor |
| Length, no hood | 6,000 | 6,000 | Same as with the hood |

Five rules set the room's size. MiR's corridor is 1,450 mm wide; centered 725 mm from the at-line docking marker,
it puts the travel line at y = 2,400. MiR's pivot circle is 1,800 mm. Each docking marker needs 2,400 mm clear in
front of it, and the south benches have two of them in a row. The charger needs 2,800 mm clear in front of it, over
its width plus 550 mm each side, so its docking line sits at y = 2,000, 400 mm south of the travel line. Last, the
hood's face zone.

## 1. Room, ceiling and door

- [ ] **Clear floor at least 6.0 × 4.65 m**, with nothing else standing in the robot's lane (the band 1,675 to
      3,125 mm from the south wall, from x = 750 to x = 4,903, then the charger's lane at y = 1,275 to 2,725). Keep
      the floor in front of the charger clear: x = 3,021 to 5,821, y = 1,331 to 3,053.
      *layout.py; MiR250 Specifications (2023)*
- [ ] **Ceiling at least 3.0 m**, with a mounting point for the hydrogen detectors about 0.3 m below it. The
      exhaust drops and the gas lines run at 2.15 to 2.4 m. *REQ-930*
- [ ] **Door: 36 in. leaf, at least 32 in. (813 mm) clear, swinging out**, in the south wall at x = 4,350 to 5,265,
      with a 915 × 1,000 mm landing inside kept clear. The hood must be 10 ft (3,048 mm) or more from it: 4,840 mm in
      the plan. *ADA 2010 404.2.3; hood rule in layout.py*
- [ ] **The robot never drives through the door at work.** MiR lists 1,500 mm as its operational doorway width with
      the default safety fields (1,000 mm dynamic, 800 mm with muted fields), so it comes in once, pushed with its
      brakes released or driven with muted fields under supervision.
- [ ] **Delivery through the door:** the 1179F gas cabinet (1,016 × 493 × 1,903 mm) passes upright, turned
      sideways. The growth enclosure as drawn (1,800 × 750 × 2,100 mm) does not pass an 80 in. (2,032 mm) door
      upright: it comes in as panels, or the door must be 84 in. *ping A's enclosure box; Matheson drawing*
- [ ] **Room volume about 84 m³** (27.9 m² × 3.0 m). The safety numbers below use it.

## 2. Benches and hood: models and positions

| Item | Model (BOM) | Size | Position in the plan | Holds |
|---|---|---|---|---|
| Bench S1 | Uline H-11220, 72 × 30 in., phenolic top (LL1) | 1,829 × 762 mm, top at 35 in. (889 mm) | x 0 to 1,829 against the south wall | Sample hotel (plate 334 × 430 mm, its robot-side edge 60 mm behind the bench front, center at x = 895), balance (pan at x 1,450, y 592) |
| Bench S2 | Uline H-11221, 72 × 36 in., phenolic top (LL2) | 1,829 × 914 mm, top at 29 in. (737 mm) | x 2,480 to 4,309 against the south wall | At-line indenter: enclosure front at y = 900, the robot's hand-off at x = 3,300 |
| Fume hood | Labconco Protector XStream 4 ft, 110410000, 115 V (LL3, option) | 48 W × 37.75 D × 59 H in. | North-west corner, x 0 to 1,219, sash face at y = 3,691 | Loose-CNT handling (REQ-919), waste bagging |
| Hood base | Labconco Protector 48 in. storage base (LL4, option) | 35.5 in. high | Under the hood | |
| Growth module | ping A's enclosure (placeholder) | 1,800 × 750 × 2,100 mm | x 2,035 to 3,835 against the north wall | Load-lock tray at x = 3,250, 1,059 mm high |
| Gas cabinet | Matheson 1179F, 3 cylinders (safety SF22) | 1,016 × 493 × 1,903 mm | x 4,132 to 5,148 against the north wall | H2, C2H4 and a third cylinder |
| Charger | MiR Charge 48V (robotics R11) | 179 mm deep, 622 mm wide | East wall, unit centered at y = 2,192; its plate and the robot's docking line at y = 2,000 | MiR's plate is 192 mm right of the unit's center |
| Safety panel | ping A's panel (control BOM) | 209 mm deep | East wall, y 600 to 1,210 | |
| Consumables cabinet | ping A's placeholder | 520 × 900 mm | North-east corner | Carriers, quartz, tips |
| Waste container | ping A's placeholder | 400 × 320 mm | Between the benches, x 1,889 to 2,289 | Sealed CNT waste |
| Extinguisher | Amerex 330, 10 lb CO2 (robotics R19) | | South wall east of the door, x 5,400 to 5,630, bottom 450 mm | |

- [ ] **Measure Rob's benches** (length, depth, top height, leg positions) and **his hood** (model, width, depth,
      sash height, face velocity, which wall). The Uline and Labconco models stand in for them; Rob's lab already
      has its benches and hood, so LL3 and LL4 are options at quantity 0 for a room without one.
- [ ] **Bench heights matter more than bench models.** The robot's hand-offs were checked at 889 mm (hotel) and
      737 mm (at-line bench). Another height needs no new hardware, only a re-run of the robot checks.
- [ ] **The hood face zone:** nothing of the robot's within 1,000 mm of the sash over the hood's width (a person
      stands there). The robot's swept area stays 23 mm outside it. *agent-proposed; BYU EHS to confirm*

## 3. Exhaust

| Branch | cfm | Basis |
|---|---|---|
| Gas cabinet, Matheson 1179F (8 in. stack, 279 mm from the back) | 450 | the cabinet's own requirement, REQ-931 |
| Growth enclosure | 150 | REQ-931 |
| HEPA or snorkel station for CNT handling | 150 | REQ-931, REQ-919 |
| **REQ-931 total** | **750** | |
| Fume hood, 4 ft, 18 in. sash (38.1 in. wide inside): 60 to 100 fpm face velocity | 286 to 476 | 4.76 ft² × face velocity |
| **Total with the hood** | **1,036 to 1,226** | [`out/room_calcs.json`](out/room_calcs.json) |
| Total if the hood also does the HEPA station's job | 886 to 1,076 | |

- [ ] **Is Rob's hood already on the building exhaust, and at what cfm?** If so, the instrument adds 600 to 750 cfm
      to the room. If the hood also serves CNT handling, the plan has no bench space for the 3 ft XPert Nano
      enclosure (safety SF28). The hood exhausts unfiltered, so EHS decides whether it can stand in.
- [ ] **Make-up air for about 1,000 to 1,200 cfm** into an 84 m³ room (about 21 air changes an hour), the room
      negative to the corridor, and the door still easy to open against it.
- [ ] **Fan status:** a dry contact per exhaust branch to the safety controller (REQ-909).
- [ ] **Exhaust drops in the plan:** the gas cabinet's 8 in. stack (x = 4,640, 279 mm from the north wall), the
      growth enclosure (x = 3,550, 300 mm from the north wall), the hood's 12.8 in. collar (x = 610).

## 4. Electrical

| Where | Circuit | For |
|---|---|---|
| North wall at the growth module | 2 × 120 V 20 A dedicated | Tube furnace (growth G1), stage-heater supply (G84), REQ-932 |
| North wall at the growth module | 1 × 120 V 20 A dedicated | In-situ optics and computers, REQ-932 |
| East wall at the safety panel | 1 × 120 V 20 A dedicated | Control panel and its UPS (safety SF12), REQ-932 |
| East wall at the charger, 450 mm up | 1 dedicated; see the note | MiR Charge 48V, REQ-932 |
| South wall at bench S2 | 1 × 120 V 20 A dedicated | At-line indenter and its stage, REQ-932 |
| South wall at bench S1 | 120 V 20 A, general | Balance, hotel and balance cameras |
| North wall at the hood | 115 V | Hood light and airflow monitor (existing) |

- [ ] **The charger's circuit: 208 V is the safer request.** The MiR Charge 48V takes 100 to 240 V AC and charges at
      up to 35 A at 48 V (MiR250 Specifications), about 2 kW. At 120 V that is about 17 to 19 A, above the 16 A that
      NEC's 80 % rule allows on a 20 A circuit for a continuous load. A 208 V 20 A circuit carries it at about 10 A.
      Confirm the input current on MiR's charger data sheet.
- [ ] **A lockable disconnect** within sight of the instrument; **30 min UPS** for the safety loads (REQ-932).
- [ ] **Working space at the safety panel:** 914 mm deep, 762 mm wide, 1,981 mm high in front of it, clear of the
      robot's lane (NEC 110.26(A)); clear in the plan.

## 5. Gases and cylinders

- [ ] **The gas cabinet's wall is an outside wall or a shaft** (REQ-930): which wall of Rob's lab is that? The plan
      puts the cabinet on the north wall, 45 mm east of the growth module's docking marker, with 914 mm clear in
      front of its doors.
- [ ] **The cabinet's sprinkler head** (1/2 in. NPT on top, 140 mm from the back) connects to the building system.
- [ ] **Five process lines** (H2, C2H4, Ar, He, O2 mix), 1/4 in. 316L, from the cabinet's west side up to 2.15 m,
      along the north wall to the growth module's gas panel: 3.2 m each, 4.2 m with 1 m for fittings and service
      loops, **21.0 m in all. The growth BOM line G33 buys 18.3 m** (10 × 6 ft); two more lengths cover it (a note for
      the growth BOM; this run leaves G33 as it is).
- [ ] **Cylinders:** H2 and C2H4 in the cabinet; argon and helium chained to a wall (NFPA 45 10.1.5) or in the
      cabinet's third position. The plan leaves 332 mm between the gas cabinet and the consumables cabinet, room for
      one size 300 cylinder (235 mm across); the second needs a spot, or house argon. Spares stay in BYU's gas store
      (NFPA 45 10.1.2).
- [ ] **No house vacuum or nitrogen** is needed by the layout. Instrument air or nitrogen only if the gas cabinet's
      valves are pneumatic (about 80 psig, low flow; facility/requirements.md).
- [ ] **Oxygen:** a whole size 300 argon cylinder (336 cu ft) released into this 84 m³ room leaves **18.65 % O2**
      (19.38 % in the 126 m³ candidate room), below OSHA's 19.5 %. So the fixed O2 monitor (safety SF16) is
      required here, at breathing height, with a horn outside the door (REQ-922). *room_calcs.py with
      design/safety/safety_calcs.py*
- [ ] **Hydrogen in the room:** a full release through the hydrogen cylinder valve's 0.004 in. restrictive flow orifice, well mixed
      at 6 air changes an hour, reaches 14.5 % of the lower flammable limit (ethylene 11.4 %), under the 25 % limit. The flammable gas
      allowance (MAQ) is per control area and does not change with the room's size.

## 6. Floor (for the MiR250)

- [ ] **Level along the lane:** MiR allows ±5 % incline at 0.5 m/s; docking to ±3 mm assumes a flat floor. No water,
      oil or dirt (MiR250 Specifications).
- [ ] **No thresholds or gaps on the robot's path:** MiR crosses 0 to 20 mm; above 20 mm only with its instructions,
      above 30 mm not recommended, above 50 mm prohibited. The plan has none inside the room.
- [ ] **Floor tape:** the lane's edges at MiR's 1,450 mm corridor (yellow), and the charger's keep-clear zone
      (robotics R21).
- [ ] **Vibration:** a ground-floor slab is preferred for the at-line indenter, away from pumps and elevators
      (facility/requirements.md).

## 7. The robot's clearances

| Rule | Value | In the plan | Source |
|---|---|---|---|
| Corridor along the lane | 1,450 mm | 1,459 mm or more on every leg | MiR250 Specifications (default SICK fields) |
| Pivot (turn in place) circle | 1,800 mm | free at every turn spot: on y = 2,400 at x = 1,647, 1,900, 3,150, 3,200 and 4,903, and at the charger's entry (4,208, 2,000) | MiR250 Specifications |
| Docking marker front zone | 2,400 mm ahead, 150 mm to the sides | free for the hotel, at-line and growth markers | MiR250 Specifications |
| Docking marker wall spacing | 500 mm left, 450 mm right | 500 (hotel), 640 (at-line), 590 (growth) mm | MiR250 Specifications, read as from the docking axis |
| Charger front | 2,800 mm from its face, over its width plus 550 mm each side | free; the panel 121 mm and the growth marker 126 mm away | MiR250 Specifications p. 5, read as ping G's dock.py does |
| Charger sides | 550 mm | free | MiR250 Specifications p. 8 |
| Charger's marker to the side walls | 700 mm right, 350 mm left | 2,317 and 2,333 mm | MiR250 Specifications p. 7 |
| Docked on the charger | pads on the contacts at ±3 mm | pads 5.4 mm inside the contacts (2.4 mm at the worst error); bumper 12.6 mm from the face | MiR250 Specifications p. 4; operating guide pp. 17 to 19; dock.py |
| Gas cabinet keep-out | 500 mm | 583 mm (plan view) | REQ-704 |
| Growth module face keep-out | 20 mm | from the 3-D check | REQ-704 |

- [ ] **Ask MiR's distributor how to read two rules** (no message is needed yet; this goes into the quote request
      when Sterling sends it): whether the station's own bench may lie inside its marker's 2,400 × 150 mm front zone
      (the plan allows the station's own bench or enclosure and nothing else), and whether the 500 mm wall spacing
      is measured from the docking axis (the plan's reading) or from the robot's side.

## 8. Network

- [ ] **Wi-Fi over the whole room** for the MiR250 (2.4 GHz 802.11 g/n or 5 GHz 802.11 a/n/ac).
- [ ] **Ethernet:** the instrument computer, the safety controller's status (read only), and seven camera Pi 5s
      (two overview cameras, hotel, growth load-lock, at-line, balance, charger): a drop each, or a small switch on
      each bench and wall.
- [ ] **Alarm path** to an on-call person within 5 min (REQ-920).

## 9. Fire, egress and anchoring

- [ ] **Sprinklered room** (REQ-930); 18 in. clear below the sprinkler deflectors. The tallest items are the hood
      (2.40 m with its base) and the growth enclosure (2.10 m), under 3.0 m − 0.46 m = 2.54 m.
- [ ] **Extinguisher** by the door: the farthest walk to it is 5.8 m (NFPA 10 allows 9.1 m; `routes.py`).
- [ ] **Walking routes:** every person's route to each station is 711 mm wide on foot (28 in., OSHA 29 CFR
      1910.37(a)(3)) and 860 mm with a two-cylinder hand truck (agent-proposed) (`routes.py`).
- [ ] **Anchoring:** the gas cabinet and every cylinder to the wall or floor, and the two benches if they carry tall
      loads (Facilities sets the method; the Wasatch Front is a high seismic area).
- [ ] **Signs and access:** NFPA 704 placard and hazard signs on the door; card access (REQ-930).

## 10. Changes that would move the layout

- **DEC-960 (agent-proposed, operations run): a 72-pocket hotel of three R9 plates, 1,042 × 430 mm.** Centered on
  the robot's arm on bench S1, it would run from about x = 340 to 1,380, where the balance now sits. The balance moves to bench S2's west end or a
  short third bench, and the robot checks are re-run.
- **REQ-930's 40 m² is larger than this plan's 27.9 m².** REQ-930 counts an operator's desk and the HEPA enclosure.
  In Rob's lab those can sit outside the robot's lane, so the proposed change is 28 m² for the instrument's cell
  (agent-proposed decision, for Sterling).
- **The charger as MiR documents it** (the parts-kit run's fix, DEC-716): the robot docks with its pads on the
  contacts, the unit hangs 192 mm north of its plate, and MiR asks for 2,800 mm clear in front. On the travel line
  that zone covered 274 mm of the growth module's docking marker, so the lab moved the charger's docking line 400 mm
  south (agent-proposed, DEC-938). If MiR reads the 2,800 mm as the robot's width only, the charger can go back on the
  travel line.

## The tidy room (the most likely home, DEC-939)

Updated 2026-12-31: Sterling, after a call with Rob, says the tidy room is now the most likely home, as an autonomous
lab, and that it has a fume hood; the choice can still change. Its building, room number and dimensions are still to come.
Without option C or the sputter module, the pieces in this file still need about 6.0 × 4.6 m; with them the plan needs
8.3 × 5.1 m, hood included ([`fit.md`](../substrate/sputter-module/fit/out/fit.md)). Leaving the hood off the robot's
side of the room would save only 50 mm of width (the table above), because the robot's corridor and the docking markers
set the size. A cleared room changes other things:

- no shared benches or foot traffic in the robot's lane, so fewer stops by the MiR's safety scanners;
- the gas cabinet can go on an outside or shaft wall and the door where the plan wants it;
- space outside the lane for a desk and the XPert Nano enclosure (SF28);
- no hood to buy, since it has one (BOM options LL3 and LL4, $13,411 to $15,650 together, stay at quantity 0); where
  it stands goes into the layout check.

## Re-running with Rob's real room

```bash
python design/lab-layout/check_layout.py            # 25 plan-view rules -> out/layout_checks.json
python design/lab-layout/check_layout.py --search   # what sets the size -> out/layout_search.json
python design/lab-layout/room_calcs.py              # O2, hydrogen, gas lines, exhaust -> out/room_calcs.json
CNT_CELL_LAYOUT=lab python design/robotics/cell/run.py --workers 4   # ping A's robot checks on this plan
```
