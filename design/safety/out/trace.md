# Trace summary

0 science questions, 27 requirements; 0 errors, 0 warnings.

| Question | Status | Requirements | Verified |
|---|---|---|---|

## Agent-proposed numbers waiting for a person

- REQ-901: Keep the total flammable gas (hydrogen plus ethylene) stored and in use in the laboratory at or below 200 cu ft at NTP, so no IFC operational permit is needed, and never above the control area's maximum allowable quantity (1,000 cu ft at NTP before sprinkler and gas-cabinet increases).
- REQ-902: Hold every flammable cylinder in use in an exhausted gas cabinet (12-gauge steel, self-closing doors and access window, negative pressure, at least 300 cfm) fed through a restrictive flow orifice no larger than 0.004 in. for hydrogen and 0.006 in. for ethylene, so that a full-open release stays at or below 25 % of the lower flammable limit in the cabinet exhaust.
- REQ-903: Close a normally closed, spring-return shutoff valve at the source (gas cabinet) and another at the point of use on each flammable line within 1 s of any trip, on loss of power, and without the control computer.
- REQ-904: Trip the instrument (REQ-903 valves closed, heater power off, inert purge on, robot protective stop, alarm) on any of: flammable gas at 25 % LFL at any detector; loss of exhaust flow at the gas cabinet or the enclosure for more than 5 s; heater over-temperature; low flammable delivery pressure (a line break); loss of inert purge pressure; enclosure opened while flammable gas flows; any E-stop. Each trip latches and needs a manual reset by a person on site.
- REQ-905: Purge the reactor with inert gas before any flammable gas enters and after it stops: at least 5 reactor volumes, and an O2 reading at or below 1 % at the reactor exhaust before the flammable valves are enabled.
- REQ-906: Detect flammable gas with fixed catalytic-bead detectors at the gas cabinet exhaust, at the high point of the instrument enclosure and at the ceiling above the instrument; warn at 10 % LFL, trip at 25 % LFL; bump-test monthly and replace each sensor at its end of life (5 years for the candidate).
- REQ-907: Pass an automated pressure-decay leak test with inert gas on every flammable line after any gas-line change and before every unattended campaign: no more than 1 % pressure drop in 15 min at the delivery pressure; sniff-test new joints with a hydrogen-sensitive leak detector.
- REQ-908: Send the reactor effluent through a check valve or oil bubbler into non-recirculating exhaust that keeps the mixture at or below 25 % LFL with every flammable MFC failed fully open (at least 13 cfm; the enclosure exhaust gives 150 cfm).
- REQ-909: Prove exhaust flow continuously at the gas cabinet and the instrument enclosure (differential pressure switch on each duct); flow below its set point for more than 5 s trips the instrument (REQ-904) and blocks flammable gas from opening.
- REQ-911: Give every heater an independent high-temperature limit (its own thermocouple, latching, manual reset) that opens a contactor in the heater supply, separate from the process controller, set no more than 50 C above the highest recipe temperature.
- REQ-913: Guard or label every surface a person can touch that exceeds 60 C at the highest recipe temperature, and keep each elastomer seal below its rated temperature (200 C for FKM).
- REQ-915: Enclose and interlock any Class 3B or 4 in-situ laser so the instrument is Class 1 in operation (a panel opening closes the shutter within 0.1 s), and register it with BYU's Laser Safety Officer before first light; use Class 1, 2 and 3R sensors per the maker's instructions.
- REQ-916: Complete an application risk assessment for the arm and the mobile base before first motion; set safety-rated speed, force and zone limits; let the robot open or reach into the reactor only when the safety controller permits it (flammable valves closed, purge done, hot zone below the hand-off temperature or a load lock reviewed by EHS).
- REQ-917: Place E-stops at the instrument, the robot cell and the room exit; each removes heater power, closes the flammable valves and stops the robot (stop category 0 or 1), with a manual reset outside the hazard zone.
- REQ-920: Run unattended only inside a person-approved operating envelope, with every hardwired trip active, an automated interlock self-test passed within the previous 24 h, and alarms that reach an on-call person within 5 min.
- REQ-921: Reach the safe state (flammable valves closed, heaters off, flow-limited inert purge on, robot stopped) on loss of mains power, network or the controlling process, and stay there until a person resets it on site.
- REQ-922: Keep the room's O2 at or above 19.5 % after a full release of the largest inert-gas cylinder, or install a fixed O2 monitor that alarms at 19.5 %.
- REQ-930: Provide a laboratory of at least 40 m2 with 3 m ceiling, level floor without thresholds on the mobile base's path, automatic sprinklers, card access, and room for the gas cabinet against an outside or shaft wall.
- REQ-931: Provide at least 600 cfm of non-recirculating laboratory exhaust for the instrument (300 cfm gas cabinet, 150 cfm enclosure, 150 cfm HEPA or snorkel station) with fan status available to the interlocks, and make-up air that keeps the room negative to the corridor.
- REQ-932: Provide one 208/240 V single-phase 50 A circuit for the furnace (until the growth task fixes the load), four 120 V 20 A dedicated circuits, a lockable disconnect at the instrument, and at least 30 min of UPS for the safety controller, detectors and alarms.
- REQ-940: Grant independent hands-on use only after BYU lab safety training, the instrument's SOP training and two supervised runs; remote users submit recipes only, each checked against the operating envelope and loaded by staff or the robot.
- REQ-941: Log every session's user, group, affiliation, recipe, hours and downtime automatically, so usage and downtime can be reported to NSF each year.

## Hazards at level II or III (need what-if, HAZOP or fault tree, and review)

- RISK-901 (level II): Hydrogen or ethylene leaks from a cylinder, regulator or supply line and forms a flammable mixture in the room
- RISK-902 (level II): A flammable line breaks inside the instrument enclosure, upstream of the MFCs, near the hot zone
- RISK-903 (level II): Air enters the hot reactor while it holds hydrogen or ethylene
- RISK-905 (level II): A cylinder falls or its valve shears
- RISK-907 (level II): Inert gas (argon, helium, nitrogen) lowers the room's oxygen
- RISK-908 (level II): Airborne carbon nanotubes during unloading, harvesting, cutting for mechanical tests, or cleaning the tube and exhaust
- RISK-911 (level II): Burns from the furnace shell, end flanges, hot samples or tools
- RISK-913 (level II): Runaway heating
- RISK-914 (level II): Shock or arc flash from heater mains wiring (208/240 V, up to 50 A) and the control panel
- RISK-915 (level II): Eye injury from a Class 3B in-situ laser (for example a 532 nm, 100 mW Raman probe)
- RISK-917 (level II): The arm strikes or pinches a person during shared work near the instrument
- RISK-919 (level II): The robot hits the gas manifold, the quartz tube or the cabinet's lines
- RISK-920 (level II): A fault during an unattended run goes unnoticed
- RISK-921 (level II): The AI planner, a bug or a remote user submits an unsafe recipe

## BOM cost by science question

| Serves | Lines | Low (USD) | High (USD) | Unpriced lines |
|---|---|---|---|---|
| enabling: facility, operation | 1 | 150 | 350 | 0 |
| enabling: operation, safety | 1 | 216 | 216 | 0 |
| enabling: regulatory | 3 | 5,000 | 14,000 | 0 |
| enabling: safety | 27 | 18,640 | 37,244 | 0 |
