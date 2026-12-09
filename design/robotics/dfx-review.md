# Design-for-X review: robotics (revision A, 2026-12-09)

Reviewed by Claude (issue 23) against the design-for-x skill, section 9. **No person has reviewed
it.** The level I hazards below still need Sterling's review, and the level II hazard (RISK-703) needs
BYU EHS before anything is built (gate G2).

## 1. Custom parts: process and why

| Part (model name) | Process | Material | Why | Measured or assumed |
|---|---|---|---|---|
| Sample carrier (`carrier`) | Glass shop: cut, grind notches, etch a 2D code | Fused quartz | Goes into the hot zone with the substrate (no metal near the catalyst); one carrier for every station | Assumed 60 x 30 x 3 mm; material to agree with the growth task |
| Finger bodies (`fingers`) | CNC, BYU shop | 6061 aluminum | Stiff, light, and the Hand-E finger pattern is machined anyway | Finger interface from Robotiq's drawing (to fetch) |
| V-inserts | CNC or bought ceramic | PEEK first; alumina if POC-704 needs it | Self-centering on the carrier's notches; PEEK tolerates a warm carrier | Assumed, to test (POC-703, POC-704) |
| Camera bracket (`camera_bracket`) | 3D print through byu-vcl's gated print workflow | PETG | Away from heat and gas; cheap to iterate | Assumed |
| Hotel tray and lid (`hotel_rack`) | CNC | 6061 aluminum, anodized | Flat pockets with finger reliefs; the lid keeps forests covered | Pocket clearance 1.5 mm per side (agent-proposed, checked) |
| Transport pod (`transport_pod`) | CNC or print | 6061 or PETG | Holds six carriers through 0.5 g braking under a lid | Assumed |
| Fiducial plates (`fiducials`) | Laser-marked anodized plate | 6061 | Flat, stable, cleanable; one per hand-off | Tag size 40 mm (agent-proposed) |
| VL-markers (`vl_markers`) | Cut and bend to MiR's drawing | Aluminum or plywood | MiR's docking target | MiR drawing needed |

Standard sizes: one screw family (M4 and M6 socket head, 18-8 stainless) for every bracket and plate;
stock 6061 plate in 6, 10 and 15 mm. Tolerances only on the carrier notches, the finger V-inserts
and the hotel pockets; those go on a drawing marked "not checked" until a person checks it.

## 2. Assembly

| Step | Insertion path | Flip | Tool and access |
|---|---|---|---|
| Arm onto the top module | Vertical, onto the integrator's flange | none | Integrator's job (MC250); 4 x M8 per UR's base flange pattern |
| Gripper onto the tool flange | Along the tool axis, ISO 9409-1-50-4-M6 | none | Hex key, from the side; done with the arm in a service pose |
| Camera bracket between coupling and gripper | Along the tool axis | none | Same screws as the gripper coupling (check length) |
| Fingers onto the Hand-E | Along the finger slide, 2 screws each | none | Hex key from below the gripper |
| Hotel, pod, fiducials | Drop-in, pinned, 2 screws | none | Hex key from above |

Parts locate themselves before they are fastened (pins on the hotel and the pod, the tool flange's
pilot and dowel). The carrier is symmetric end for end, so it can't be loaded backward; its code
tells the software which way it faces. The fingers are keyed by their two-screw pattern.

## 3. Test

- Each part can be tested alone: the arm and base by their own self-tests; the gripper from the
  pendant; the camera from a laptop; the fiducial correction (POC-702) without the growth system.
- Start-up self-test (for the autonomy task's supervisor): base localized, arm at stow, gripper
  open and closed with the expected widths, camera reads the charger's tag, transport pod empty or
  its carriers' codes read.

## 4. Service

| Wears, fouls or gets swapped | How it comes out | How often (estimate) |
|---|---|---|
| V-inserts | 2 screws, no other part removed | when POC-703 shows wear; spares in R3 |
| Fingers | 2 screws each | spare sets in R3 |
| Quartz carriers | lift out of the hotel | when chipped or carbon-coated; 24 in R8 |
| Camera (lens fouling by carbon dust) | 2 screws; wipe the lens monthly | monthly |
| Base battery | MiR's quick battery swap | MiR's schedule |
| Wheels, scanners' windows | MiR service | MiR's schedule |
| Arm joints | UR swaps joints and aims at five business days for joint service (UR FAQ) | rare |

Everything is connected, not glued or soldered, except the fiducial plates' adhesive backing (they're
also screwed).

## 5. Automation

1. Every action is software-addressable: arm (RTDE or the ROS 2 driver), base (MiR REST API),
   gripper (Hand-E over the tool flange), camera (USB). The autonomy task owns the drivers.
2. Every state that matters is measured: carrier present (gripper width and the camera), carrier
   identity (2D code), base docked (MiR's dock status plus the fiducial), lids open or closed (a
   sensor on each lid: open item for the hotel and the pod).
3. Robot-friendly parts: one carrier size everywhere; V-notches for self-centering; pads that leave
   finger relief; a 40 mm AprilTag per hand-off.
4. Safe default on loss of network: MiR and UR both stop on a protective stop; the gripper holds its
   position on power loss (to confirm on Robotiq's datasheet).

## 6. Safety

| Hazard | BYU level | Controls | Where |
|---|---|---|---|
| Arm or base strikes or pinches a person (RISK-701) | I | collaborative application with a risk assessment; MiR scanners; arm speed and force limits; reduced-speed zones at stations | REQ-711 |
| Hot carrier or tray (RISK-702) | I | tray presented only at 60 °C or below; robot never crosses the enclosure face (UR safety plane, keep-out check: 22 mm closest) | REQ-704, REQ-705 |
| Robot as an ignition source near flammable gas (RISK-703) | **II** | robot, charger and route only in unclassified space; 500 mm from the gas cabinet; gas detection stops the robot (safety task) | REQ-712 |
| CNT exposure from a carried or dropped forest (RISK-704) | I | lidded hotel and pod; gripper touches the carrier only; spill procedure | REQ-706 |
| Base battery fire (RISK-705) | I | charger away from the gas cabinet and flammables | |
| Tip-over with heavy parts (RISK-706) | I | payload and speed limits (the model fails 12.5 kg at full reach with 0.3 g) | REQ-707 |
| Electric shock (RISK-711) | I | listed charger and controller; lockout | |

The robot-safety items the safety task should carry are in [`safety-open-items.md`](safety-open-items.md).

## 7. In-situ measurement

The robot doesn't measure the forest; the camera only localizes. Two effects on the other tasks'
measurements:

- **Vibration:** the base and arm shake the floor. The indenter needs isolation, and the robot should
  leave the docking lane (or stop) during a test; the autonomy task's scheduler should enforce that.
- **Balance:** the robot near the weighing table causes drafts and floor tilt. The balance reading
  should start only after the arm has withdrawn and a settling time has passed (characterization
  task to set the time).

## 8. Cost

| Item | Low (USD) | High (USD) | Note |
|---|---|---|---|
| Robotics BOM, qty > 0 | 128,330 | 211,347 | [`bom.csv`](bom.csv), 2026-12-09 |
| of which MC250 | 110,000 | 170,000 | placeholder, not a quote |
| Target | none set | | Rob and Sterling to set from the MRI budget (open question) |

Off the shelf before custom: arm, base, top module, gripper, camera and charger are all catalog
products. The custom parts are small and cost under $4,000 together. Vendor count: one
distributor for the arm, base, charger and integration (UR and MiR are both Teradyne Robotics), plus
Robotiq, DigiKey, McMaster-Carr stock and a quartz shop.

## 9. Proofs of concept

| POC | Status |
|---|---|
| POC-701 reach mock-up | digital twin passed; physical not run |
| POC-702 docking plus fiducial correction | not run (the riskiest; decides DEC-701) |
| POC-703 grip and place cycles | not run |
| POC-704 warm carrier | not run |
| POC-705 tip-over | not run (tier 1 only) |
| POC-706 assembly tier 1 | not run (tier 1 only) |

## 10. Not checked

- The real geometry of the Hand-E, the top module, the MiR wheel layout and the charger (envelopes
  in the model). The tip-over margin depends on the wheel layout.
- Cable dress along the arm (camera USB, gripper cable) against the arm's motion.
- Docking repeatability on BYU's floors (MiR's figure is "in controlled conditions").
- Doors, elevators and Wi-Fi coverage if the robot leaves the room.
- Every station's geometry: placeholders until the growth, characterization and mechanical tasks
  model theirs.
- Dynamic loads during a protective stop (the 0.3 g lateral figure is assumed).
