# Design-for-X review: safety system

Status (2026-12-09, round 3): **agent review, not a design review.**
- Sterling and BYU EHS hold the real review at design freeze (gate G2).
- The rows follow section 9 of the design-for-x skill.
- The safety system is almost entirely bought and listed hardware, so most custom-part rows are
  short. The long rows are hazards, test and service.

## Custom parts and how they are made

| Part | Process | Why |
|---|---|---|
| Safety control panel (SF1 to SF12 on DIN rail) | Built to UL 508A, ideally by a UL 508A panel shop, then field evaluated with the instrument (XS1) | A listed panel avoids most field-evaluation findings; an in-house panel needs BYU's electrical team to accept it (REQ-918) |
| Detector and switch mounting brackets | Bent 5052 aluminum sheet, or PETG prints where the surface stays below 60 °C | Not in the hot zone or on its supports (design-for-x 1.2); prints only for mounts away from heat and gas lines |
| Gas panel plate (pressure switches, point-of-use valves) | 304 stainless or 6061 aluminum plate, machined | Stiff, flat and away from heat; standard compression fittings bought, not made |
| Laser enclosure cover switch bracket | Machined aluminum *(in-situ task)* | Must hold the switch actuator within its 10 mm misalignment tolerance (SF20 family) |

## Assembly

| Check | Result |
|---|---|
| Insertion path | DIN rail parts snap on from the front. Detectors and switches mount on walls or duct with screws from the front. The gas cabinet stands on the floor and anchors to wall and floor. Nothing needs a flip |
| Seismic | Utah is seismically active. The gas cabinet, cylinder brackets and the instrument frame need anchoring that Facilities and EHS approve (not yet designed) |
| Fasteners | Panel: maker's DIN rail and terminal screws. Brackets: one screw size per assembly (assumed M5 or #10; not yet measured) |
| Parts that must not be swapped | Hydrogen and ethylene both use CGA 350 cylinder connections, so the regulators could be swapped. Controls: label and color-code each line; use a different tube size or keyed fitting downstream of each regulator (for example 1/4 in. hydrogen, 1/8 in. ethylene; the gas-handling task decides); the cabinet's two positions are labeled. Inert gas uses CGA 580, which cannot be swapped with either |
| Tool access | Each detector head, flow switch and pressure switch reachable from the floor or a step stool, with the cover off |

## Test (design for test)

| Function | How it is tested without creating the hazard | How often |
|---|---|---|
| Gas detection | Non-flammable bump gases (2 % hydrogen, 1.35 % ethylene; SF14, SF15) through the maker's cup | monthly; full calibration as the maker requires |
| Exhaust loss | Close a damper, or cover the pitot, at each flow switch | at commissioning, then every 6 months |
| Over-temperature | Thermocouple simulator on the limit relay input | at commissioning, then every 6 months |
| Low supply and purge pressure | Close the cylinder valve and vent the line through the test port | every cylinder change |
| Door, E-stop, laser cover | Operate each one during a dry run | daily self-test (doors, E-stops via the supervisor's prompts), monthly by hand |
| Chain outputs and contactor welding | Supervisor drops each permit and reads each mirror contact (REQ-920) | every 24 h before unattended runs |
| Valve closing time | POC-902 bench method on the installed valves | at commissioning, then yearly |
| Leak tightness | Automated pressure decay with inert gas (REQ-907); handheld detector (SF21) after any fitting is broken | before every run; after maintenance |

## Service

| Part | Wear or drift | How it comes out | Interval |
|---|---|---|---|
| Catalytic detector heads (SF13) | Sensitivity loss, poisoning (silicones, sulfur, lead) | Plug-in sensor or whole head from the front | bump monthly; replace at 5 years or on a failed bump (RISK-954) |
| O2 monitor sensor (SF16) | Electrochemical cell ages | Plug-in sensor | maker's interval (about 2 to 3 years; check the manual) |
| Test gases (SF14, SF15) | Shelf life | Disposable cylinders | maker's expiry date |
| UPS battery (SF12) | Capacity loss | From the front of the panel | 3 to 5 years; tested yearly |
| Gas cabinet door closer and window | Wear | Maker's parts | yearly inspection |
| E-stops, contactors | Contact wear | Front of panel or station box | mirror contacts monitored every reset |
| Cylinders with orifices | Empty | Change inside the cabinet, then leak test | about every 15 days (small hydrogen cylinder, option B) |

## Hazards

See [`README.md`](README.md) (top hazards) and [`risks.csv`](../../requirements/risks.csv). 14 of the 23 safety hazards
are level II before controls. None is level III, and all are level I after controls; those residual
levels are agent-proposed. Every level II row needs a what-if or HAZOP and a person's review before
build.

## In-situ lines of sight (safety sensors)

| Sensor | Placement | Why |
|---|---|---|
| Hydrogen detection | Near the ceiling and at the enclosure's high point | Hydrogen rises (relative density 0.07) |
| Ethylene detection | Covered by the same heads; the cabinet exhaust head sees both | Ethylene is close to air (0.97), so a ceiling head may see it late. The cabinet-exhaust and enclosure heads are the main ethylene coverage |
| Stack light | Visible from the door and from the robot's path | People see the state before entering |

## Robot hand-offs

- The robot opens or reaches into the reactor only on the safety controller's permissive: flammable
  valves closed, purge complete, below the hand-off temperature (REQ-916).
- The robot's own safety I/O does the stopping.
- The gas lines and cabinet sit outside the robot's safety-rated zone. If they cannot, they get a
  guard (RISK-919).

## Cost

- The safety hardware and services come to $24,006 to $51,810 ([`out/bom-summary.md`](out/bom-summary.md)).
- No cost target is set yet. Rob and Sterling should set one per subsystem from the budget range.
- The widest ranges are quote-only items: the gas cabinet ($8,000 to $18,000), the HEPA enclosure
  and the services. A quote for the cabinet narrows the range most.

## POCs

POC-901 to POC-906 are planned, none run ([`poc-plan.md`](poc-plan.md)).

## Not checked

- No CAD of the safety layout. Bracket fasteners are assumed, not measured.
- Detector placement is not modeled for airflow. A CFD or smoke-test check belongs to POC-905.
- Seismic anchoring is not designed.
- The hazardous-location classification inside the gas cabinet is not decided (EHS).
- US prices for SF11 and SF20 were seen only on regional DigiKey sites.
- The OX-6 link comes from a search extract and was not opened.
- McMaster part numbers are missing (the site blocked the runner and the lab Pi).
