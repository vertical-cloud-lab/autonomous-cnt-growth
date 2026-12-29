# S1 as planned: problems found before and while rendering (issue 112)

Clip `S1_path.mp4`: 1287 frames at 30 fps plus a 6 s card, sha256 `5aad0711b6072213338362287d6eeaf8988c08019be5a3aabba715f08e9568c6`, from commit `0dbf874` (lab layout). Check: **PASS** ([`checks.json`](checks.json), per frame in [`frame_checks.csv`](frame_checks.csv)).

| Kind | Problem |
|---|---|
| tight | A finger passes 2.3 mm from the hotel rack at t = 45.2 s (the Hand-E lifting a fresh coupon's carrier from the hotel): 0.8 mm over the 1.5 mm threshold, less than MiR's 3 mm docking error, so this hand-off depends on the wrist D405 correcting for it from the station's AprilTag (POC-702, DEC-705) |
| tight | At the place, a finger passes 2.3 mm from the growth tray pads, a placeholder: the margin is provisional until the tray is designed |
| tight | Keep-out, growth enclosure: wrist 3 passes 23 mm from it, against 20 mm (REQ-704) |
| view | Drawn see-through while they hid the hand or the carrier: balance draft shield, gate valve, growth enclosure, upper arm, wall outlets |
| approximate | The Hand-E and its coupling are envelope models from Robotiq's manual and drawings (Robotiq's STEP may not be published); their insides, cables and lettering are not drawn |
| approximate | The MiR250's body is DFKI's community mesh (its origin is not stated) with wheels drawn from MiR's drawing; the ER-FLEX top module is reconstructed from Enabled Robotics' drawings |
| placeholder | The load-lock tray is the growth module's placeholder with no locating features, so the carrier is set on flat pads (IF-01, the carrier format, is open) |
| not simulated | The hotel lid opens as a 2 s station event, not an arm motion; what opens it is open |
| not simulated | The base docks exactly at each station; MiR docks within 3 mm and 0.5 deg, which the wrist D405's AprilTag reading corrects (POC-702), not drawn here |
