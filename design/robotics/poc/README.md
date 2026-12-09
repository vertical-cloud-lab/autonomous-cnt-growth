# Robotics proof-of-concept plan

**Status (2026-12-09):** planned; nothing has run. Every pass/fail number is agent-proposed until
Sterling or Rob accepts it. POC folders use the 7xx block so they merge into `poc/` without clashing.

## 1. Ranking: what needs a test before the robotics BOM is final

| Decision | Cost to reverse | Uncertainty | Settled by |
|---|---|---|---|
| Mobile base (MC250) vs. fixed arm (DEC-701) | **high** ($30,000 to $60,000; layout) | **high**: MiR docks to ±3 mm and ±0.5°, the carrier needs ±0.5 mm; the camera correction is unproven here | [POC-702](POC-702-docking-fiducial.md), first |
| Carrier, gripper and pads as the interface every station must meet | **medium-high** (three other tasks build to it) | medium | [POC-703](POC-703-grip-place-cycles.md) |
| Hand-off of a warm carrier at the growth tray (cool-down time vs. throughput) | medium | **high**: finger insert temperature and carrier cool-down unknown | [POC-704](POC-704-warm-carrier.md) |
| Arm model (UR12e-1300 vs. UR7e-920) | medium ($10,000 to $15,000) | low: reach comes from UR's own kinematics, checked in the model (the UR7e fails at the hotel) | the digital twin stands in (maker's data, no fit involved); [POC-701](POC-701-reach-mockup.md) is a cheap physical spot check |
| Tip-over margin with heavy parts (assembly tier 1) | low (an operating limit) | medium: the wheel polygon is assumed | [POC-705](POC-705-tip-over.md), only if tier 1 is funded |
| Assembly tier 1 tools (screwdriver, sniffer holder) | low (options) | medium | [POC-706](POC-706-assembly-tier1.md), only if funded |

The proposal is due January 29, 2027 (internal routing earlier), and the robot won't exist before the
award. POC-702 and POC-703 can run before submission only on a borrowed arm and base (a BYU lab's UR
arm, or a distributor demo asked for in the quote draft). Otherwise they run in the award's first
months, before the MC250 is ordered.

## 2. What a pass or a fail changes

| POC | On pass | On fail |
|---|---|---|
| POC-702 | Keep the mobile base; REQ-702 number accepted | Add a kinematic docking plate at each station (a passive cone pair the base drives against), retest; if still failing, a fixed arm (DEC-701) |
| POC-703 | Freeze the carrier and pad interface; tell the growth, characterization and mechanical tasks | Change the finger inserts or the notch angle; widen the pocket clearance |
| POC-704 | Set REQ-705 at the tested temperature | Add a cool-down shelf beside the load lock, or a ceramic-tipped fork |
| POC-701 | Confirms the model's reach | Move the hotel toward the bench front (the model says the UR7e needs this) |
| POC-705 | Payload and speed limits for assembly | Restrict heavy parts to a folded-arm carry |
| POC-706 | Fund tier 1 tools | Tier 0 only |

## 3. Safety before any of these runs

Robot motion near people needs the design-for-x safety review and a lab SOP approved by a person
(Sterling, with BYU EHS for anything near the growth system). The agent never runs hardware. POC-704
involves a hot surface (above 60 °C) and needs the same approval.
