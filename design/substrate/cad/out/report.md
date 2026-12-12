# Catalyst library evaporator: model checks

Built from commit `0c122f5` by `design/substrate/cad/model.py`. Concept, agent-proposed: catalog parts are envelopes from published dimensions (README section 5), custom parts as drawn.

| Check | Result | Detail |
|---|---|---|
| interference, loading (lid open, gate shut) | pass | 79 touching pairs checked; no overlap |
| interference, pocket 1 over the source | pass | 88 touching pairs checked; no overlap |
| interference, pocket 8 over the source | pass | 87 touching pairs checked; no overlap |
| tray travel clears everything fixed (rails carry it) | pass | 32 positions, closest 3.8 mm (dc1 to load_lock at tray x 524); limit 2.0 mm (266 s) |
| source sees the whole window of the carrier over it | pass | 5 rays to the 13 mm window's corners and center, throw 373 mm |
| the aperture plate shadows the neighboring carriers | pass | rays to the near edges of both neighbors' windows (x = +/-42.1 mm) blocked |
| QCM sees the source | pass | clear |
| thickness fall-off across a 13 mm window (cos^2 source) | pass | 0.12 % at the window corner, throw 373 mm; limit 1 % |
| tray and carriers pass the spool and the 4 in. gate valve | pass | tray corner at 34.6 mm from the axis; smallest bore radius 48.7 mm (spool), limit 45.7 mm |
| transfer arm stroke covers the tray's travel | pass | travel 740 mm, stroke 914 mm (20 mm kept in reserve) |
| gun envelope fits the source cross (pocket anywhere from -60 to +60 mm on the body) | pass | pocket at -60 mm: 20.3 mm; pocket at +0 mm: 20.3 mm; pocket at +60 mm: 20.3 mm to the cross's wall (limit 5.0 mm; Telemark 244 drawing envelope, ends at one end) |
| robot reaches every tray pocket through the open lid | pass | finger blades at least 35.0 mm from the end walls and 29.0 mm from the side walls (limit 3 mm); pocket depth below the lid's sealing face 10 mm to the carriers' bottoms |

## Parameters

| Name | Value | Source |
|---|---|---|
| cf10_od | 254.0 | 10 in. CF flange OD |
| cf10_t | 24.64 | 10 in. CF flange thickness, 0.97 in. (Lesker F1000X000N page) |
| cf10_tube_od | 203.2 | 8 in. OD tube (Lesker C6-1000 page) |
| cf10_wall | 3.05 | tube wall 0.120 in., bore about 197 mm (inferred: Lesker gives the OD only) |
| cross_ff | 381.0 | Lesker C6-1000: 381.0 mm face to face, 190.5 center to face, all three axes (page Dim A) |
| cf6_od | 152.4 | 6 in. CF flange OD |
| cf6_t | 19.8 | 6 in. CF flange thickness (0.78 in.) |
| cf6_tube_od | 101.6 | 4 in. OD tube of a 6 in. CF nipple |
| cf6_wall | 2.1 | nipple tube wall, 0.083 in. (typical; inferred) |
| cf275_od | 69.85 | 2.75 in. CF flange OD |
| cf275_t | 12.7 | 2.75 in. CF flange thickness |
| ext_len | 203.2 | Lesker FN-CA13D080, 10 in. CF full nipple, 8.00 in. overall (tray over-travel on -x) |
| gun_body_l | 163.45 | Telemark 244 body length (drawing R244-0001, research/ebeam_source_raw.md) |
| gun_body_w | 100.48 | Telemark 244 body width (same drawing) |
| gun_body_h | 92.96 | Telemark 244 body height (same drawing) |
| gun_pocket_z | 81.53 | pocket top above the gun's base (same drawing) |
| gun_ends_l | 70.25 | coil connector and water fittings beyond the body: 233.7 overall less 163.45, all at one end (worst case for the fit; inferred from the drawing's two lengths) |
| gun_ends_w | 50.0 | width of the connector and fittings (UNCONFIRMED; agent's envelope) |
| pocket_in_body | 0.0 | UNCONFIRMED: the working pocket's offset from the body's center along its length (not read from the drawing); the fit check sweeps -60, 0 and +60 mm |
| pocket_d | 25.4 | 7 cc pocket, 1 in. (Lesker EVCFABEB-23 liner for Telemark 7 cc pockets) |
| pocket_r | 30.0 | pocket circle radius on the 4-pocket hearth (agent's envelope inside the 100.48 mm body) |
| src_base_z | -60.0 | gun base below the source cross's center, on a pedestal (agent-proposed: the body section stays about 20 mm inside the 197 mm arm bore) |
| src_clear | 5.0 | agent-proposed: gun envelope to the source cross, above the envelope's uncertainty |
| dc_l | 44.0 | deposition carrier = growth carrier outline (design/growth/cad/model.py carrier_wx) |
| dc_w | 32.0 | growth carrier carrier_wy |
| dc_t | 3.0 | 6061 plate (agent-proposed: stiff enough to machine the ledge) |
| notch | 3.0 | 90 deg V-notch depth, as the robotics carrier (design/robotics/cad/parts/carrier) |
| coupon | 15.0 | coupon side, design/substrate/coupon/trade.py (agent-proposed format, DEC-201) |
| coupon_t | 0.5 | 100 mm Si wafer, 500 um (growth BOM G31) |
| recess | 15.6 | coupon + 0.3 mm a side |
| recess_depth | 1.0 | deeper than a 0.7 mm coupon (REQ-307's thickest) |
| window | 13.0 | catalyst square: coupon minus a 1.0 mm ledge a side |
| n_pockets | 8 | carriers per batch (agent-proposed; throughput.py) |
| pitch | 48.0 | pocket pitch along x: 44 mm carrier + 4 mm web |
| tray_w | 64.0 | 32 mm carrier + 16 mm finger relief a side (Hand-E V-insert blades, robotics fingers part) |
| tray_t | 8.0 | 6061 tray plate |
| tray_z | 10.0 | tray top above the cross axis (carrier bottoms here) |
| aperture_gap | 6.0 | aperture plate top below the tray bottom (edge blur about gap x pool / throw) |
| aperture_x | 24.0 | aperture opening along x (exposes one 13 mm window with 5.5 mm margin a side) |
| aperture_y | 24.0 | aperture opening along y |
| reducer_t | 24.64 | Lesker RF1000X600 zero-length reducer, 10 in. to 6 in. CF (page; small side tapped) |
| reducer_bore | 101.6 | RF1000X600 small-side bore (page) |
| spool_len | 50.8 | short 6 in. CF spool, clearance-hole flanges, 2.0 in. overall (agent-proposed: the reducer's small side and the gate valve are both tapped, research/evaporator_parts_notes.md) |
| gv_ff | 75.4 | Lesker SG0400PVCF 4 in. gate valve, face to face (valve catalog Fig. 2) |
| gv_w | 143.5 | SG0400PVCF body width (same figure) |
| gv_h | 459.0 | SG0400PVCF height with the actuator (same figure) |
| gv_below | 76.2 | valve body below the bore axis (UNCONFIRMED; taken as the 6 in. CF flange radius) |
| gv_bore | 100.0 | 4 in. gate valve bore (101.6 nominal, taken smaller) |
| ll_in | 430.0 | load-lock inner length (8 pockets + 46 mm) |
| ll_iw | 110.0 | load-lock inner width |
| ll_ih | 40.0 | load-lock inner height: floor 22 mm under the tray, lid face 8 mm over the carriers |
| ll_wall | 16.0 | 6061 wall |
| ll_lid_t | 19.05 | 3/4 in. 6061 lid with a Viton cord O-ring |
| arm_stroke | 914.4 | transfer arm stroke, 36 in. (Nor-Cal MLR-275-050-36 page) |
| arm_body_od | 88.1 | transfer arm magnet carriage OD (Nor-Cal MLR page) |
| arm_body_len | 1118.6 | transfer arm length on the air side (Nor-Cal MLR page) |
| qcm_y | 72.0 | QCM head center off the tray axis (beside the tray, facing down) |
| qcm_head | 40.0 | QCM sensor head envelope, 40 x 40 x 25 mm (INFICON SL-A0E48 head 27 x 61.47 x 17.53 fits) |
| turbo_d | 144.0 | HiPace 300 housing diameter (Pfeiffer manual) |
| turbo_l | 207.0 | HiPace 300 DN100CF-F, base to inlet (Pfeiffer manual) |
| z_center | 1000.0 | cross axis above the floor: the tray at about the robot's other hand-offs (1010 to 1059 mm) |
| min_clear | 2.0 | agent-proposed: moving tray and carriers against anything fixed |
| max_nonuniformity | 0.01 | agent-proposed: cosine-law thickness fall-off across a 13 mm window |
