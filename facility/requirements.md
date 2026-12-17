# Facility requirements: space, power, exhaust, gases and services

Status (2026-12-09): **agent-proposed, not reviewed.**

- Every number below is a first estimate. BYU Physical Facilities and Risk Management and Safety (EHS)
  set the real ones once a room is named. The growth, mechanical testing and robotics tasks will
  replace the placeholders marked *(task)*.
- The requirement ids are in [`requirements/requirements.yaml`](../requirements/requirements.yaml)
  (REQ-930 to REQ-932 for the room, plus the safety requirements the room must support). The hazards
  behind them are in [`design/safety/README.md`](../design/safety/README.md).

## Who pays for what

The MRI program does not support "building construction or renovation", "sustaining infrastructure
or building systems" (NSF 27-500, II.A; summarized in
[`nsf-27-500.md`](../.claude/skills/proposal-consistency-check/nsf-27-500.md)). So the split is:

- **The MRI budget** pays for the instrument and its own safety hardware: the safety controller,
  detectors, gas cabinet, HEPA enclosure, field evaluation
  ([`design/safety/bom.csv`](../design/safety/bom.csv), $24,006 to $51,810).
- **BYU** provides everything on this page that is part of the building: exhaust ducts and fans, the
  furnace circuit, sprinklers, the room.

The proposal describes BYU's commitment in words, in Facilities, Equipment and Other Resources and in
the required operations and maintenance letter. It gives no dollar value, because voluntary committed
cost sharing is prohibited (NSF 27-500, V.B).

**Decide early (RISK-952):** BYU's routing deadline comes before the January 29, 2027 NSF deadline.
Facilities should confirm the room and the exhaust capacity before then, because a proposal that names
a room which cannot take 750 cfm of exhaust is a weak proposal.

## Requirements

### Space (REQ-930)

| Item | Requirement | Basis |
|---|---|---|
| Floor area | At least 40 m2 (about 430 sq ft) | agent-proposed. Furnace and enclosure about 3 × 1.2 m *(task)*; gas cabinet about 0.6 × 0.5 m; HEPA enclosure about 1.2 × 0.8 m; mechanical testing station *(task)*; mobile base path and parking; a desk for the operator |
| Ceiling | 3 m or more, with a detector mounting point about 0.3 m below it | hydrogen rises (detector maker's instructions) |
| Floor | Level, without thresholds or steps on the mobile base's path; path at least 1.2 m wide | agent-proposed *(robotics task)* |
| Gas cabinet location | Against an outside wall or a shaft, so its exhaust duct is short and the cylinders can be changed from the corridor side | agent-proposed |
| Vibration and temperature | For the indentation and bending tests: ground-floor slab preferred, away from pumps, elevators and the furnace's own fans; room temperature stable to a limit the mechanical testing task sets | *(mechanical testing task, issue 21)* |
| Access | Card access; door window or vision panel; NFPA 704 and hazard signs on the door | NFPA 45 practice; BYU EHS |
| Storage | Only cylinders in use in the room. Spares in BYU's gas storage area | NFPA 45 (2024) 10.1.2 |

### Exhaust and ventilation (REQ-931)

| Item | Requirement | Basis |
|---|---|---|
| Gas cabinet | At least 450 cfm, continuous, with negative pressure | the Matheson 1179F's own requirement (SF22, DEC-981); `safety_calcs.py` keeps REQ-902's 300 cfm floor for its release check: a full release through the 0.004 in. hydrogen orifice reaches 14.3 % of LFL at 300 cfm, about 9.5 % at 450 |
| Instrument enclosure | At least 150 cfm, continuous | captures a line break near the hot zone and dilutes the process exhaust. Both MFCs failed open reach 2.0 % of LFL; 12.3 cfm is the minimum for 25 % |
| HEPA or snorkel station | About 150 cfm | NIOSH CIB 65 controls for nanotube handling (REQ-919) |
| Total | At least 750 cfm of non-recirculating laboratory exhaust | NFPA 45 (2024) 7.3.1, 7.4.1 |
| Fan status | A dry contact per exhaust branch (or a flow switch the instrument supplies, BOM SF19) wired to the safety controller | REQ-909 |
| Room | Negative to the corridor, with make-up air for the 750 cfm; at least 6 air changes an hour used in the calculations | NFPA 45; EHS |
| Emergency power | Exhaust fans on emergency or standby power if the building has it | lets the purge vent safely during an outage (ask Facilities) |

### Electrical (REQ-932)

| Item | Requirement | Basis |
|---|---|---|
| Growth module | Two dedicated 120 V 20 A circuits: the tube furnace (BOM G1, 120 V single phase) and the stage-heater supply (G84) | the growth task's choices (design/growth, PR 31); the earlier 208/240 V 50 A placeholder for a large hot-wall furnace is withdrawn at integration (issue 9, 2026-12-09); confirm with both datasheets *(agent-proposed)* |
| Instrument | Four dedicated 120 V 20 A circuits: control panel, robot charger, in-situ optics and computers, mechanical testing | agent-proposed |
| Disconnect | A lockable disconnect at the instrument, within sight of it | lockout; NFPA 70, 79 |
| Safety loads | Detectors, safety controller and alarms stay up at least 30 min after mains loss. The instrument carries its own UPS (BOM SF12); the room needs only the outlet | REQ-920, REQ-932 |
| Hydrogen generator (option C only) | One more 120 V circuit, and deionized water for the generator | maker's requirements |

### Gases

| Gas | Supply | Basis |
|---|---|---|
| Hydrogen | Small cylinder in the gas cabinet (option B), or a hydrogen generator (option C); not two full-size cylinders unless the Fire Marshal grants a permit (option A) | REQ-901; IFC 2024 (Utah) 105.5.9 |
| Ethylene | Small cylinder in the gas cabinet | REQ-901 |
| Argon or helium (purge, carrier) | Cylinders restrained at the wall, or house supply if the building has it | NFPA 45 10.1.5 |
| Instrument air or nitrogen | For pneumatic valves, if the gas cabinet uses them (about 80 psig, low flow) | maker's requirements *(gas cabinet quote)* |
| Room O2 | Monitor fitted by the instrument (BOM SF16); Facilities provides a mounting point at breathing height and an alarm horn outside the door | REQ-922 |

### Water and cooling

The growth module's reaction cell is water-cooled: one copper coil on the cross (G50), a small recirculating
chiller on the floor beside the growth enclosure (G57, Laird NRC400, 400 W at 20 C; its airflow needs 0.4 m clear in
front and behind and 0.25 m at the sides, so not on the bench shelf), and a flow switch (G51) into the heater
interlock (REQ-912, fault F22). It is self-contained and needs only a 120 V circuit (4.85 A maximum) and room for
about 0.4 kW of heat. Building process water is the alternative, if the room has it: a supply and a return near the
instrument at 15 to 25 C, at least 1.5 bar between them, and a drain (interface IF-13 in
[`docs/interfaces.md`](../docs/interfaces.md); questions for Facilities in
[`design/lab-layout/site-requirements.md`](../design/lab-layout/site-requirements.md)).

### Fire protection

- The room is sprinklered. Sprinklers double the flammable gas maximum allowable quantity (IFC 2024
  Table 5003.1.1(1), note d) and are needed in exhausted enclosures holding flammables (5003.8.5.3).
- The gas cabinet comes with its own sprinkler head, which needs a connection to the building
  sprinkler system.
- A fire extinguisher by the door, of the type EHS specifies.

### Network and alarms

| Item | Requirement | Basis |
|---|---|---|
| Wired network | Two or more Ethernet drops at the instrument (instrument computer; safety controller status, read only) | instrument-control skill |
| Wireless | Coverage for the mobile base across its path | robotics task |
| Remote users | Recipes are submitted through a queue that staff or the robot loads. No inbound remote control of hardware; access follows BYU OIT rules | REQ-940 |
| Alarm path | Gas, O2 and trip alarms reach an on-call person within 5 min (BYU's paging or building automation, to be confirmed) | REQ-920 |

## Open questions for BYU (in the outreach draft)

1. Which room, and does its exhaust system have 750 cfm spare? Is the building sprinklered, and on
   which code edition is it permitted?
2. Can exhaust fan status be brought to the instrument as a dry contact?
3. Can the gas cabinet's sprinkler head connect to the building system, and who does the work?
4. Is there a central paging path (building automation) for alarms, or does the instrument page
   directly?
5. Where do spare cylinders live, and who delivers them?

The draft for Sterling is [`outreach/byu-ehs-safety-prereview.txt`](../outreach/byu-ehs-safety-prereview.txt);
Facilities questions are in the same draft so one message can be forwarded.
