# Robot-safety open items for the safety task (issue 25)

The safety, facility and shared-use task (issue 25) owns the instrument's hazard analysis and the BYU
EHS review. This file hands it the hazards that come from the robot, so they can go into its
register. Each one is **open** until that task and BYU EHS close it. Risk ids refer to
[`requirements/risks.csv`](../../requirements/risks.csv); levels use BYU's risk matrix and are
agent-proposed.

## Standards that apply to the robot (EHS decides)

| Standard | What it covers here |
|---|---|
| ISO 10218-1:2025 (robots) and ISO 10218-2:2025 (robot applications and cells); U.S. adoption ANSI/A3 R15.06-2025 | Arm and cell safety. The 2025 edition speaks of "collaborative applications" rather than collaborative robots, and folds in the content of ISO/TS 15066 ([A3 summary](https://www.automate.org/robotics/industry-insights/ansi-a3-publish-revised-r15-06-industrial-robot-safety-standard)) |
| ANSI/A3 R15.08-1-2020 (R2026), R15.08-2-2023, R15.08-3-2026 | Industrial mobile robots: the maker's design, then integration (a mobile manipulator is IMR Type C), then use, including the user's risk assessment ([ANSI blog, Part 2](https://blog.ansi.org/ansi/ansi-a3-r15-08-2-2023-industrial-mobile-robots/), [Part 3](https://blog.ansi.org/ansi/ansi-a3-r15-08-3-2026-industrial-mobile-robot/)) |
| ISO 3691-4 | Driverless trucks; MiR lists it for the MiR250, with exclusions (clauses 4.4, 4.9.4, 5.1, 6 and Annex A) |
| NFPA 70 Articles 500/505, NFPA 497; NFPA 45 and 55 | Whether any part of the robot's path is a classified location; lab and gas storage rules |

The UR12e-1300 is certified to EN ISO 10218-1 and EN ISO 13849-1 (PLd, Category 3) per its tech sheet
(November 2026). The MiR250 lists ISO 13849-1, ISO 13850, ISO 12100, ITSDF B56.5 and RIA R15.08-1.
Neither is rated for hazardous (classified) locations on the pages read.

## Open items

| No. | Hazard | Agent-proposed level | What the robotics design does | Open question for the safety task and EHS |
|---|---|---|---|---|
| 1 | Robot as an ignition source near hydrogen or ethylene (RISK-703) | **II** | Robot, charger and route outside any classified area; 500 mm from the gas cabinet (the model places the cabinet in the far corner, away from the route) | Is any part of the room classified? What distance from the gas cabinet and the growth enclosure does EHS want? Should a gas alarm stop the robot and send it to a set spot? |
| 2 | Arm reaching toward the hot zone or into the gas enclosure (RISK-702) | I | Hand-off only at a tray outside the enclosure face; a UR safety plane at the face (PLd); the model checks a 20 mm margin (closest 22 mm) | Is a safety plane in the arm's controller enough, or does EHS want a hardware handshake (tray-presented contact) wired into the arm's safety inputs? |
| 3 | Hot carrier or tray (RISK-702) | I | Tray presented only at 60 °C or below (growth system's reading); PEEK or alumina inserts (POC-704) | Which temperature does EHS accept for a robot-carried part in a room with people? |
| 4 | Person struck or pinched by the arm or base (RISK-701) | I | Collaborative application with a written risk assessment; MiR scanners; arm speed and force limits; reduced speed at stations | Does EHS require an extra area scanner at the docked work zone (BOM option)? Who signs the risk assessment (R15.08-3 puts it on the user)? |
| 5 | CNT exposure from a carried or dropped forest (RISK-704) | I | Lidded hotel and transport pod; gripper never touches the forest; a spill procedure | Exposure assessment for robotic transfer; is a ventilated hotel needed? |
| 6 | Base battery fire while charging (RISK-705) | I | Charger on a wall away from the gas cabinet and flammables | Does EHS have rules for lithium-ion charging in labs with flammable gas? |
| 7 | Tip-over with heavy parts during assembly (RISK-706) | I | Payload and speed limits; the model's tip-over check fails 12.5 kg at full reach with 0.3 g | Accept the limits, or keep assembly work to light parts only? |
| 8 | Electric shock (RISK-711) | I | Listed charger and controller; lockout before service | None beyond the lab's electrical rules |
| 9 | Robot blocks an exit or an emergency route | I | Docking lanes along benches; the robot parks at the charger | Which aisles must stay clear (NFPA 45 egress), and where may the robot park? |
| 10 | Shared-use operation (outside users' recipes moving the robot) | I | The autonomy task's envelope check before every recipe; the robot's safety configuration is fixed and password-protected | Training and access rules for users who never see the robot |

## What the robotics task needs back

1. The room and its layout (aisles, doors, where the gas cabinet and exhaust go), so the route and
   keep-out checks can be rerun on the real room.
2. EHS's distances from the gas cabinet and the growth enclosure (the model uses 500 mm and 20 mm).
3. Whether the gas-detection system has an output the robot should obey.
