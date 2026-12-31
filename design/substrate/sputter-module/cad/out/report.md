# Sputter module: model checks

Built from commit `1e531ef` by `design/substrate/sputter-module/cad/model.py`. Agent-proposed layout; catalog parts drawn from their makers' drawings and pages (sources below), made parts as drawn. **Render** and calculation, nothing built.

| Check | Result | Detail |
|---|---|---|
| interference, depositing at 200 mm, shutter open | pass | 43 parts, all valid solids; 69 touching pairs checked; no overlap |
| interference, depositing, shutter closed | pass | 43 parts, all valid solids; 69 touching pairs checked; no overlap |
| interference, loading (lid open, gate shut) | pass | 43 parts, all valid solids; 64 touching pairs checked; no overlap |
| interference, gun at 150 mm | pass | 43 parts, all valid solids; 68 touching pairs checked; no overlap |
| interference, gun at 250 mm | pass | 43 parts, all valid solids; 68 touching pairs checked; no overlap |
| gun fits the 6 in. nipple and the reducer (pins at 3.53 in.) | pass | radial gap 3.86 mm in the nipple, 5.97 mm in the reducer's bore (bores measured on Lesker's VacuCAD files in the private cache: FN-0600 97.38 mm over 269.75 mm (sha256 7c4003869538), RF1000X600 101.6 mm (sha256 aaa2d1cba03c)); CAD distance at 200 mm 3.86 mm; limit 2.0 mm |
| gun settings 150, 200 and 250 mm: chimney, head and stem fit | pass | 150 mm: chimney 6.5 above the shutter, head 207.0 below the nipple top, stem block 66.3 above the coupler; 200 mm: chimney 56.5 above the shutter, head 157.0 below the nipple top, stem block 116.3 above the coupler; 250 mm: chimney 106.5 above the shutter, head 107.0 below the nipple top, stem block 166.3 above the coupler |
| target change: gun and mount lift straight out of the nipple | pass | lift 293 mm in 9 steps, closest 3.86 mm to the nipple or reducer (chimney included; limit 1 mm while guided by hand); top of the gun 2.08 m above the floor (ceiling 2.44 m, 150 mm kept for hands); lifting the nipple with it instead: 1.81 m; running at 250 mm: 1.83 m |
| shutter: closed hides the whole target from both openings, open blocks none of it | pass | 150 mm: closed hides 100 % of 250 target-to-opening lines, open (with the QCM and chimney) blocks 0 %; 200 mm: closed hides 100 % of 250 target-to-opening lines, open (with the QCM and chimney) blocks 0 %; 250 mm: closed hides 100 % of 250 target-to-opening lines, open (with the QCM and chimney) blocks 0 % |
| shutter stroke clears the chimney, QCM, plate, snouts and walls | pass | disk swept 0 to -80 mm at the 150 and 250 mm gun settings: closest 6.5 mm (limit 2.0 mm) |
| ellipsometer beam at 70 deg reaches the twin and both heads (90 rays) | pass | clear of every part, including the mask, plate, snouts, shutter (open) and chimney; spot inside the 6 x 14 mm opening with 1.0 mm a side across and 1.5 mm at each end |
| 0.1 mm mask does not cut the beam at the opening's ends | pass | the outermost ray is 0.55 mm above the coupon at the opening's edge; the sheet's top is 0.40 mm (a 13 mm opening would give 0.36 mm) |
| windows out of the target's sight (chimney and snouts) | pass | 150 mm: 0 of 450 target-to-window lines open; 200 mm: 0 of 450 target-to-window lines open; 250 mm: 0 of 450 target-to-window lines open |
| gate valve out of the target's sight | pass | 150 mm: 0 of 725 lines open; 200 mm: 0 of 725 lines open; 250 mm: 0 of 725 lines open |
| sled travel clears everything fixed | pass | 36 positions from the load lock to the gun, closest 2.5 mm (piece_sample to aperture_plate at sled x 161); limit 2.0 mm |
| coupon passes under the fixed mask | pass | closest 0.30 mm (limit 0.2 mm; the mask hangs 0.3 mm above the coupon face) |
| sled's center stays over its rails across the gate valve | pass | rails from the cross through the spool end at x 264, the load lock's start at x 343 (gap 79 mm, the valve); sled 200 mm long; 36 positions, the center at least 5 mm inside its contact with the rails |
| sled, carrier and rails pass the spool and the 4 in. gate valve | pass | farthest corner 32.2 mm from the axis; smallest bore radius 48.7 mm; limit 45.7 mm |
| transfer arm stroke covers the travel | pass | travel 413 mm, stroke 457 mm (10 mm in reserve) |
| robot blades reach the turned carrier through the open lid | pass | blades (24 mm wide, gripping the carrier's x sides) at least 41.0 mm from the cavity's end walls and 43.0 mm from its side walls (limit 3 mm); carrier center 70 mm from the gate-side wall |
| pocket rib holds each 7 mm piece; mask opening stays on the piece | pass | slack 0.30 mm a piece (PR 114: about 0.3); mask opening 6 mm on a 7 mm piece leaves 0.20 mm of border at the worst placement; the beam has 1.0 mm a side inside the opening, which is fixed to the chamber, not the carrier |
| heights: turbo above the floor, gun top under the ceiling | pass | turbo ends 578 mm above the floor; gun top at the 250 mm setting 1834 mm; ceiling 2438 mm |
| assembly: plate and mask, then the -x multiport with the shutter and QCM, slide in along +x | pass | plate and mask: closest 11.5 mm (rail_n); multiport's shutter and QCM: closest 4.6 mm (aperture_plate), 13 positions each from outside the flange to home; limit 2.0 mm. Not drawn: the plate's supports and the QCM's water lines outside |

## Parameters

| Name | Value | Source |
|---|---|---|
| cf10_od | 254.0 | 10 in. CF flange OD |
| cf10_t | 24.64 | 10 in. CF flange thickness, 0.97 in. (Lesker RF1000X600 drawing) |
| cf10_tube_od | 203.2 | 8 in. OD tube (Lesker C6-1000 page) |
| cf10_wall | 3.05 | tube wall 0.120 in. (inferred: Lesker gives the OD only) |
| cross_cf | 190.5 | Lesker C6-1000 drawing: 7.50 in. center to face, all three axes |
| cf6_od | 152.4 | 6 in. CF flange OD (Lesker FN-0600 page: DN100CF, 6.00 in.) |
| cf6_t | 19.81 | 6 in. CF flange thickness, 0.78 in. (Lesker RF600X275 drawing) |
| cf6_tube_od | 101.6 | 4 in. OD tube (Lesker FN-0600 page) |
| cf6_wall | 2.11 | nipple tube wall 0.083 in., bore 97.4 mm (INFERRED: Lesker's page gives the OD and length only; the VacuCAD file is the check when cached) |
| red10_6_bore | 101.6 | RF1000X600 small-side bore, 4.00 in. (Lesker drawing) |
| nipple_len | 269.75 | Lesker FN-0600, 6 in. CF full nipple, 10.62 in. overall (page) |
| mount_t | 19.81 | Lesker RF600X275 zero-length reducer, 6 in. to 2.75 in. CF, 0.78 in. (drawing) |
| mount_bore | 39.88 | RF600X275 small-side bore, 1.57 in. (drawing) |
| coupler | (38.0, 45.0) | quick coupler for the 3/4 in. stem on the 2.75 in. side: diameter and height (ESTIMATE; part in SP07) |
| cf275_od | 69.85 | 2.75 in. CF flange OD |
| cf275_t | 12.7 | 2.75 in. CF flange thickness |
| cf275_tube | 38.1 | 1.5 in. OD port tube of a 2.75 in. CF port |
| gun_body_d | 85.09 | TORUS 3 body, 3.35 in. (drawing) |
| gun_pin_d | 89.66 | over its pins, 3.53 in., 'fits thru a 4" tube' (drawing) |
| gun_front_l | 44.5 | front body at 3.35 in. diameter: 1.75 in., scaled from the axial-stem drawing (ESTIMATE) |
| gun_mid | (78.7, 34.9) | flange and bolt section: 3.1 in. by 1.37 in., scaled from the drawing (ESTIMATE) |
| gun_back_d | 50.8 | back body, 2.00 in. (drawing) |
| gun_head_l | 116.1 | target face to stem, 4.57 in. (axial-stem drawing; drawn with a 0.25 in. target) |
| gun_stem_d | 19.05 | stem 3/4 in. (scaled from the drawing; ESTIMATE) |
| gun_total_l | 571.8 | target face to connector end with the 14 in. stem: 18.51 in. for the 10 in. stem (drawing) plus 4 in. |
| gun_block | (42.0, 117.6) | air-side block and connectors: about 1.65 in. by 4.63 in. (scaled; ESTIMATE) |
| target_d | 76.2 | 3 in. iron target |
| target_t | 2.29 | 0.090 in. iron target (Lesker EJTFEXX353A.09, DEC-209) |
| throw | 200.0 | target to coupon (DEC-209); the stem slides for 150 to 250 mm |
| throws | (150.0, 200.0, 250.0) | the settings the checks cover (README section 2) |
| chim_od | 89.0 | chimney on the gun's front body, no wider than its pins so it lifts out through the nipple |
| chim_wall | 1.0 | 304 sheet |
| chim_below | 102.0 | chimney reaches this far below the target face, so at the 150 mm setting it ends 48 mm above the coupon, clear of the shutter |
| shutter_d | 50.0 | PR 114: a 50 mm disk 40 mm above the coupon hides the target from the opening |
| shutter_h | 40.0 | disk underside above the coupon face |
| shutter_t | 1.5 | 304 disk |
| shutter_stroke | 80.0 | pneumatic linear drive along -x from the -x flange (agent-proposed; replaces the rotary drive SB23, whose swing hits the chimney or the sled) |
| qcm_c | (-35.0, 38.0, 20.0) | head center x, y and height above the coupon (agent-proposed) |
| qcm_box | (27.0, 61.5, 17.5) | sensor head, x by y by z (e-beam model's source note) |
| qcm_tube_r | 4.8 | water and signal tube radius, 3/8 in. (ESTIMATE; INFICON's bent feedthrough tubes) |
| carrier | (44.0, 32.0, 1.6) | growth carrier, fused quartz (DEC-201); turned 90 deg: 44 along y, 32 along x |
| pocket | (15.6, 0.3) | pocket side and depth (DEC-201) |
| rib_w | 1.0 | PR 114: a 1 mm rib down the pocket holds each piece to about 0.3 mm (DEC-208) |
| piece | (7.0, 15.0, 0.5) | sample and twin pieces, x by y by thickness (REQ-206; 525 um wafers drawn 0.5) |
| piece_x | 4.0 | piece centers at x = +-4 mm (1 mm between them) |
| mask_open | (6.0, 14.0) | mask openings, x by y, centered on each piece (agent-proposed: 14 mm along y, not PR 114's 13, so that a mask 0.3 mm above the coupon does not cut the 11 mm spot) |
| mask_strip | 2.0 | strip over the gap between the pieces (PR 114) |
| mask_t | 0.1 | 304 sheet (PR 114) |
| mask_gap | 0.3 | mask underside above the coupon face: fixed in the chamber, the coupon slides under it |
| plate | (1.0, 2.5, 24.0, 36.0) | aperture plate: thickness, underside above the coupon, opening x and y (the beam's lowest ray is 4.5 mm up at the opening's y edge, 1 mm over the plate) |
| z_face | 11.8 | coupon face: the carrier's seat floor at z = 10 (sled top 10.8), carrier 1.6, pocket 0.3, piece 0.5 |
| sled | (200.0, 60.0, 8.0) | sled length x, width y, thickness: its center stays over the rails across the 79 mm gap at the gate valve, with 10 mm on the far rails |
| pocket_x | -60.0 | carrier center from the sled's center (toward -x, the chamber end) |
| seat_d | 0.8 | carrier seat in the sled's top: depth; 1 mm a side larger than the carrier (agent-proposed) |
| relief | (5.0, 16.0) | finger reliefs beside the carrier's x sides: from 5 mm inside to 16 mm outside its edges, |y| < 14, floor 2 mm above the sled's underside (fit/reach.py: at 4 and 14 the open Hand-E blades come within 0.45 mm of the relief walls at release; at 5 and 16, 2.0 mm) |
| rail_y | 31.5 | rails' inner edge from the axis |
| rail_w | 10.0 | rail width |
| spool_len | 50.8 | 6 in. CF spool, 2.0 in. (e-beam model, SB07) |
| gv_ff | 75.4 | Lesker SG0400PVCF face to face (e-beam model) |
| gv_w | 143.5 | SG0400PVCF body width (e-beam model) |
| gv_h | 459.0 | SG0400PVCF height with actuator (e-beam model) |
| gv_below | 76.2 | valve body below the bore axis (UNCONFIRMED, e-beam model) |
| gv_bore | 100.0 | 4 in. gate valve bore (101.6 nominal, taken smaller) |
| ll_in | (232.0, 110.0, 34.0) | load-lock cavity x, y, z: the sled plus 16 mm at each end (agent-proposed); 34 mm tall, not 40: at 40 the wrist camera (D405) hits the -y wall as the hand comes down to the pocket (fit/reach.py; 36 or less clears it) |
| ll_wall | 16.0 | 6061 wall |
| ll_lid_t | 19.05 | 3/4 in. 6061 lid |
| arm_stroke | 457.2 | transfer arm stroke, 18 in. (SB32; PR 114) |
| arm_body | (88.1, 671.0) | arm OD and air-side length (PR 114: 0.67 m, scaled from another maker's drawing) |
| turbo_d | 144.0 | HiPace 300 housing diameter (Pfeiffer manual) |
| turbo_l | 207.0 | HiPace 300 DN100CF-F, base to inlet (Pfeiffer manual) |
| aoi | 70.0 | angle of incidence (DEC-206) |
| beam_x | 4.0 | plane of incidence at x = +4 mm, on the twin (DEC-208) |
| beam_d | 4.0 | Film Sense standard beam, 4 mm across (4 x 9 mm spot at 65 deg; README section 5) |
| spot_l | 11.0 | spot length along y at 70 deg (README section 5) |
| port_out | 60.0 | tilted port tube beyond the flange's outer face, along the beam (agent-proposed) |
| head | (45.0, 110.0) | FS-8 head envelope, diameter and length (ESTIMATE, as metrology/cad/station.py) |
| adapter_l | 35.0 | head adapter and tilt stage on the window (ESTIMATE) |
| snout | (14.0, 10.0, 100.0) | window snout OD, ID and inner end's distance from the spot (agent-proposed) |
| z_center | 1000.0 | cross axis above the floor (PR 114 and the e-beam model) |
| ceiling | 2438.4 | 8 ft ceiling (PR 114's case; the room is not chosen) |
| min_clear | 2.0 | agent-proposed: moving parts against anything fixed |
| mask_clear | 0.2 | agent-proposed: coupon face under the fixed mask while the sled moves |
| gun_clear | 2.0 | agent-proposed: gun to the nipple and reducer bores (pins and tube straightness) |
| head_room | 150.0 | agent-proposed: hands and the gun's top below the ceiling during a target change |
