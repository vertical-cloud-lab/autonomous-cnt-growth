# Catalyst library evaporator: model checks

Built from commit `8952e7e` by `design/substrate/cad/model.py`. Concept, agent-proposed: catalog parts are envelopes from published dimensions (README section 5), custom parts as drawn.

| Check | Result | Detail |
|---|---|---|
| interference, loading (lid open, gate shut) | pass | 68 touching pairs checked; no overlap |
| interference, pocket 1 over the source | pass | 75 touching pairs checked; no overlap |
| interference, pocket 8 over the source | pass | 74 touching pairs checked; no overlap |
| tray travel clears everything fixed (rails carry it) | pass | 31 positions, closest 3.8 mm (dc1 to load_lock at tray x 496); limit 2.0 mm (229 s) |
| source sees the whole window of the carrier over it | pass | 5 rays to the 13 mm window's corners and center, throw 306 mm |
| the aperture plate shadows the next carrier | pass | ray to the next window's center blocked |
| QCM sees the source | pass | clear |
| thickness fall-off across a 13 mm window (cos^2 source) | pass | 0.18 % at the window corner, throw 306 mm; limit 1 % |
| tray and carriers pass the 4 in. gate valve bore | pass | tray corner at 34.6 mm from the axis, bore radius 50.0 mm (3 mm margin) |
| robot reaches every tray pocket through the open lid | pass | finger blades at least 35.0 mm from the end walls and 29.0 mm from the side walls (limit 3 mm); pocket depth below the lid's sealing face 10 mm to the carriers' bottoms |

## Parameters

| Name | Value | Source |
|---|---|---|
| cf10_od | 254.0 | 10 in. CF flange OD |
| cf10_t | 24.6 | 10 in. CF flange thickness (0.97 in.) |
| cf10_tube_od | 203.2 | 8 in. OD tube for a 10 in. CF cross |
| cf10_wall | 2.1 | tube wall, 0.083 in. |
| cross_ff | 406.4 | flange face to flange face, 16.0 in. (agent's estimate until the BOM line's drawing) |
| cf6_od | 152.4 | 6 in. CF flange OD |
| cf6_t | 19.8 | 6 in. CF flange thickness (0.78 in.) |
| cf275_od | 69.85 | 2.75 in. CF flange OD |
| cf275_t | 12.7 | 2.75 in. CF flange thickness |
| ext_len | 203.2 | 10 in. CF full nipple on -x, 8 in. (tray over-travel; agent-proposed) |
| src_ext_len | 152.4 | source well under the cross, 6 in. (longer throw; agent-proposed) |
| cf13_od | 336.55 | 13.25 in. CF flange OD (DN250CF) |
| cf13_t | 28.4 | 13.25 in. CF flange thickness (1.12 in.) |
| cf13_tube_od | 254.0 | 10 in. OD tube for 13.25 in. CF |
| cf13_wall | 3.0 | tube wall (agent's estimate) |
| adapter_t | 31.8 | 13.25 in. to 10 in. CF zero-length reducer (1.25 in.; envelope) |
| gun_l | 165.0 | source body length along x (agent's envelope of a 4 x 7 cc 270 deg gun) |
| gun_w | 125.0 | source body width along y |
| gun_h | 95.0 | mounting face to crucible top |
| pocket_d | 25.4 | 7 cc pocket, 1 in. diameter (typical 4 x 7 cc hearth) |
| pocket_r | 38.0 | pocket circle radius on the indexed hearth (agent's envelope) |
| dc_l | 44.0 | deposition carrier = growth carrier outline (design/growth/cad/model.py carrier_wx) |
| dc_w | 32.0 | growth carrier carrier_wy |
| dc_t | 3.0 | 6061 plate (agent-proposed: stiff enough to machine the ledge) |
| notch | 3.0 | 90 deg V-notch depth, as the robotics carrier (design/robotics/cad/parts/carrier) |
| coupon | 15.0 | coupon side, design/substrate/coupon/trade.py (agent-proposed format, DEC-XXX) |
| coupon_t | 0.5 | 100 mm Si wafer, 500 um (growth BOM G31) |
| recess | 15.6 | coupon + 0.3 mm a side |
| recess_depth | 1.0 | deeper than a 0.7 mm coupon (REQ-307's thickest) |
| window | 13.0 | catalyst square: coupon minus a 1.0 mm ledge a side |
| n_pockets | 8 | carriers per batch (agent-proposed; trade.py throughput) |
| pitch | 48.0 | pocket pitch along x: 44 mm carrier + 4 mm web |
| tray_w | 64.0 | 32 mm carrier + 16 mm finger relief a side (Hand-E V-insert blades, robotics fingers part) |
| tray_t | 8.0 | 6061 tray plate |
| tray_z | 10.0 | tray top above the cross axis (carrier bottoms here) |
| aperture_gap | 6.0 | aperture plate top below the tray bottom (edge blur about gap x pool / throw) |
| aperture_x | 24.0 | aperture opening along x (exposes one 13 mm window with 5.5 mm margin a side) |
| aperture_y | 24.0 | aperture opening along y |
| gv_ff | 80.0 | 4 in. gate valve face to face (envelope; to be replaced by the BOM line's drawing) |
| gv_body | 230.0 | gate valve body height incl. actuator (envelope) |
| gv_bore | 100.0 | 4 in. gate valve bore |
| reducer_t | 30.0 | 10 in. to 6 in. CF zero-length reducer thickness (envelope) |
| ll_in | 430.0 | load-lock inner length (8 pockets + 46 mm) |
| ll_iw | 110.0 | load-lock inner width |
| ll_ih | 40.0 | load-lock inner height: floor 22 mm under the tray, lid face 8 mm over the carriers |
| ll_wall | 16.0 | 6061 wall |
| ll_lid_t | 19.05 | 3/4 in. 6061 lid with a Viton cord O-ring |
| arm_stroke | 914.4 | transfer arm stroke, 36 in. (agent-proposed) |
| arm_body_od | 44.0 | transfer arm outer carriage OD (envelope) |
| arm_body_len | 1150.0 | transfer arm body beyond its mounting flange (envelope) |
| qcm_y | 72.0 | QCM head center off the tray axis (beside the tray, facing down) |
| qcm_head | 40.0 | QCM sensor head envelope, 40 x 40 x 25 mm |
| turbo_d | 150.0 | HiPace 300 envelope diameter |
| turbo_l | 220.0 | HiPace 300 envelope length |
| z_center | 1000.0 | cross axis above the floor: the tray at about the robot's other hand-offs (1010 to 1059 mm) |
| min_clear | 2.0 | agent-proposed: moving tray and carriers against anything fixed |
| max_nonuniformity | 0.01 | agent-proposed: cosine-law thickness fall-off across a 13 mm window |
