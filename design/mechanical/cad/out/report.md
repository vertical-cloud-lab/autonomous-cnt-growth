# CAD report: mechanical testing module, revision B (vendor part library)

Built by `design/mechanical/cad/model.py --cad own` at commit `635bb55` (the commit before these outputs).
Bought parts come from `cad/library/` (see `../LIBRARY.md`); the reactor is a placeholder for the growth child's.
Units: millimeters.

| Part | Group | Material | Volume (cm3) | Mass (g) | BOM | Library source |
|---|---|---|---|---|---|---|
| reactor_tube | context | fused quartz | 341.41 | 751.1 | growth child (placeholder) | drawn here |
| reactor_furnace | context | bought | 26841.89 | not modeled | growth child (placeholder) | drawn here |
| reactor_end_cap | context | stainless 304 | 129.45 | 1035.6 | growth child (placeholder) | drawn here |
| kf_ring_j1 | insitu | stainless 304 | 1.47 | 11.7 | kurt-j-lesker/QF40-150-SRV | kurt-j-lesker/QF40-150-SRV |
| kf_oring_j1 | insitu | bought | 3.34 | not modeled | kurt-j-lesker/QF40-150-SRV | kurt-j-lesker/QF40-150-SRV |
| kf_clamp_j1 | insitu | aluminum 6061 | 32.20 | 86.9 | kurt-j-lesker/QF40-150-C | kurt-j-lesker/QF40-150-C |
| kf_ring_j2 | insitu | stainless 304 | 2.74 | 21.9 | kurt-j-lesker/QF50-200-SRV | kurt-j-lesker/QF50-200-SRV |
| kf_oring_j2 | insitu | bought | 4.29 | not modeled | kurt-j-lesker/QF50-200-SRV | kurt-j-lesker/QF50-200-SRV |
| kf_clamp_j2 | insitu | aluminum 6061 | 63.08 | 170.3 | kurt-j-lesker/QF50-200-C | kurt-j-lesker/QF50-200-C |
| kf_ring_j3 | insitu | stainless 304 | 2.74 | 21.9 | kurt-j-lesker/QF50-200-SRV | kurt-j-lesker/QF50-200-SRV |
| kf_oring_j3 | insitu | bought | 4.29 | not modeled | kurt-j-lesker/QF50-200-SRV | kurt-j-lesker/QF50-200-SRV |
| kf_clamp_j3 | insitu | aluminum 6061 | 63.08 | 170.3 | kurt-j-lesker/QF50-200-C | kurt-j-lesker/QF50-200-C |
| kf_ring_j4 | insitu | stainless 304 | 1.47 | 11.7 | kurt-j-lesker/QF40-150-SRV | kurt-j-lesker/QF40-150-SRV |
| kf_oring_j4 | insitu | bought | 3.34 | not modeled | kurt-j-lesker/QF40-150-SRV | kurt-j-lesker/QF40-150-SRV |
| kf_clamp_j4 | insitu | aluminum 6061 | 32.20 | 86.9 | kurt-j-lesker/QF40-150-C | kurt-j-lesker/QF40-150-C |
| kf_ring_j5 | insitu | stainless 304 | 2.74 | 21.9 | kurt-j-lesker/QF50-200-SRV | kurt-j-lesker/QF50-200-SRV |
| kf_oring_j5 | insitu | bought | 4.29 | not modeled | kurt-j-lesker/QF50-200-SRV | kurt-j-lesker/QF50-200-SRV |
| kf_clamp_j5 | insitu | aluminum 6061 | 63.08 | 170.3 | kurt-j-lesker/QF50-200-C | kurt-j-lesker/QF50-200-C |
| kf_ring_j6 | insitu | stainless 304 | 1.47 | 11.7 | kurt-j-lesker/QF40-150-SRV | kurt-j-lesker/QF40-150-SRV |
| kf_oring_j6 | insitu | bought | 3.34 | not modeled | kurt-j-lesker/QF40-150-SRV | kurt-j-lesker/QF40-150-SRV |
| kf_clamp_j6 | insitu | aluminum 6061 | 32.20 | 86.9 | kurt-j-lesker/QF40-150-C | kurt-j-lesker/QF40-150-C |
| probe_reducer_reactor | insitu | stainless 304 | 27.34 | 218.7 | kurt-j-lesker/QF50XQF40 | kurt-j-lesker/QF50XQF40 |
| probe_kf_tee | insitu | stainless 304 | 73.22 | 585.8 | kurt-j-lesker/QF50-200-T | kurt-j-lesker/QF50-200-T |
| probe_reducer_bellows | insitu | stainless 304 | 27.34 | 218.7 | kurt-j-lesker/QF50XQF40 | kurt-j-lesker/QF50XQF40 |
| probe_reducer_branch | insitu | stainless 304 | 27.34 | 218.7 | kurt-j-lesker/QF50XQF40 | kurt-j-lesker/QF50XQF40 |
| probe_feedthrough | insitu | stainless 304 | 11.41 | 91.3 | accu-glass/100201 | accu-glass/100201 |
| probe_vac_cable | insitu | PEEK | 5.66 | 7.4 | accu-glass/100330 | accu-glass/100330 |
| probe_air_cable | insitu | bought | 21.01 | not modeled | accu-glass/101040 | accu-glass/101040 |
| probe_bellows | insitu | stainless 304 | 156.24 | 1249.9 | accu-glass/112056 | accu-glass/112056 |
| probe_push_pad | insitu | stainless 304 | 9.74 | 77.9 | XM1 (custom: push pad) | drawn here |
| probe_return_spring | insitu | stainless 304 | 3.14 | 25.1 | mcmaster-carr/1986K22 | mcmaster-carr/1986K22 (envelope: coil OD/ID) |
| probe_stage | insitu | bought | 136.95 | not modeled | thorlabs/DRV225 | thorlabs/DRV225 |
| probe_frame | insitu | aluminum 6061 | 312.33 | 843.3 | XM1 (custom: probe frame) | drawn here |
| screw_drv_1 | insitu | stainless 18-8 | 0.64 | 5.1 | SH4MS40 | thorlabs/SH4MS40 |
| screw_drv_2 | insitu | stainless 18-8 | 0.64 | 5.1 | SH4MS40 | thorlabs/SH4MS40 |
| screw_collar | insitu | stainless 18-8 | 0.34 | 2.7 | SH4MS16 | thorlabs/SH4MS16 |
| probe_cell_hub | insitu | stainless 304 | 4.70 | 37.6 | XM1 (custom: cell hub) | drawn here |
| probe_cell_plate | insitu | stainless 304 | 3.41 | 27.2 | XM1 (custom: cell plate) | drawn here |
| probe_load_cell | insitu | bought | 9.51 | not modeled | transducer-techniques/GSO-100 | transducer-techniques/GSO-100 |
| screw_cell_insitu | insitu | stainless 18-8 | 0.26 | 2.1 | 92196A151 | mcmaster-carr/92196A151 |
| screw_hub_1 | insitu | stainless 18-8 | 0.17 | 1.3 | 92196A146 | mcmaster-carr/92196A146 |
| screw_hub_2 | insitu | stainless 18-8 | 0.17 | 1.3 | 92196A146 | mcmaster-carr/92196A146 |
| screw_lug_1 | insitu | stainless 18-8 | 0.20 | 1.6 | 92196A148 | mcmaster-carr/92196A148 |
| screw_lug_2 | insitu | stainless 18-8 | 0.20 | 1.6 | 92196A148 | mcmaster-carr/92196A148 |
| probe_overload_cartridge | insitu | stainless 304 | 1.52 | 12.2 | M42 | drawn here |
| probe_pushrod | insitu | fused quartz | 16.32 | 35.9 | M24 | drawn here |
| probe_tip | insitu | alumina | 0.02 | 0.1 | M25 | drawn here |
| probe_sheath | insitu | fused quartz | 35.24 | 77.5 | M30 | drawn here |
| probe_spider | insitu | stainless 304 | 21.42 | 171.3 | M29 | drawn here |
| probe_heat_shield | insitu | alumina | 3.30 | 12.9 | M31 | drawn here |
| probe_substrate_post | insitu | alumina | 0.10 | 0.4 | M31 | drawn here |
| substrate_insitu | insitu | silicon | 0.03 | 0.1 | specimen | drawn here |
| forest_insitu | insitu | CNT forest | 0.02 | 0.0 | specimen | drawn here |
| reed_clamp | insitu | alumina | 0.58 | 2.2 | M31 | drawn here |
| reed_active | insitu | stainless 304 | 0.01 | 0.0 | M40 | drawn here |
| reed_reference | insitu | stainless 304 | 0.01 | 0.0 | M40 | drawn here |
| forest_reed | insitu | CNT forest | 0.01 | 0.0 | specimen | drawn here |
| reed_sensor | insitu | bought | 130.00 | not modeled | M36 | drawn here |
| probe_thermocouple | insitu | Inconel 600 | 3.80 | 32.2 | omega/KMQIN-062U-24 | omega/KMQIN-062U-24 |
| probe_tc_jack | insitu | glass-filled nylon | 3.07 | not modeled | M26b | omega/KMQIN-062U-24 jack() (SMPW-K-F) |
| probe_tc_leads | insitu | Kapton-insulated type K wire | 0.52 | not modeled | M26b (its two leads, spliced to two M23b conductors) | drawn here |
| atline_base | atline | aluminum 6061 | 2204.73 | 5952.8 | thorlabs/MB3060/M | thorlabs/MB3060_M |
| iso_feet | atline | bought | 57.04 | not modeled | thorlabs/AV4/M | thorlabs/AV4_M |
| screw_specimen_riser_1 | atline | stainless 18-8 | 0.96 | 7.7 | SH6MS20 | thorlabs/SH6MS20 |
| screw_specimen_riser_2 | atline | stainless 18-8 | 0.96 | 7.7 | SH6MS20 | thorlabs/SH6MS20 |
| specimen_riser | atline | aluminum 6061 | 157.11 | 424.2 | XM1 (custom: specimen riser) | drawn here |
| kinematic_base | atline | stainless 304 | 3.50 | 28.0 | thorlabs/KB25/M | thorlabs/KB25_M |
| screw_kb_base | atline | stainless 18-8 | 0.26 | 2.1 | SH4MS10 | thorlabs/SH4MS10 |
| specimen_carrier | atline | stainless 304 | 6.23 | 49.8 | M16 (KB25/M) + XM1 (carrier disc) + SH4MS06 | drawn here |
| substrate_atline | atline | silicon | 0.03 | 0.1 | specimen | drawn here |
| forest_atline | atline | CNT forest | 0.00 | 0.0 | specimen | drawn here |
| atline_punch | atline | alumina | 0.04 | 0.1 | M25 | drawn here |
| atline_tip_holder | atline | stainless 304 | 0.60 | 4.8 | XM1 (custom: punch holder) | drawn here |
| atline_flag | atline | aluminum 6061 | 0.70 | 1.9 | XM1 (custom: flag, bonded to the holder) | drawn here |
| atline_load_cell_1n | atline | bought | 9.51 | not modeled | transducer-techniques/GSO-100 | transducer-techniques/GSO-100 |
| screw_cell_atline | atline | stainless 18-8 | 0.26 | 2.1 | 92196A151 | mcmaster-carr/92196A151 |
| atline_cell_bracket | atline | aluminum 6061 | 4.56 | 12.3 | XM1 (custom: cell bracket) | drawn here |
| screw_piezo_tip | atline | stainless 18-8 | 0.17 | 1.3 | 92196A146 | mcmaster-carr/92196A146 |
| atline_piezo | atline | bought | 6.66 | not modeled | thorlabs/PAS005 | thorlabs/PAS005 |
| atline_z_stage | atline | bought | 107.88 | not modeled | thorlabs/MTS25/M-Z8 | thorlabs/MTS25_M-Z8 |
| atline_arm | atline | aluminum 6061 | 28.39 | 76.7 | XM1 (custom: arm) | drawn here |
| screw_piezo_base | atline | stainless 18-8 | 0.20 | 1.6 | 92196A148 | mcmaster-carr/92196A148 |
| screw_arm_1 | atline | stainless 18-8 | 0.13 | 1.1 | 91292A113 | mcmaster-carr/91292A113 |
| screw_arm_2 | atline | stainless 18-8 | 0.13 | 1.1 | 91292A113 | mcmaster-carr/91292A113 |
| screw_arm_3 | atline | stainless 18-8 | 0.13 | 1.1 | 91292A113 | mcmaster-carr/91292A113 |
| screw_arm_4 | atline | stainless 18-8 | 0.13 | 1.1 | 91292A113 | mcmaster-carr/91292A113 |
| screw_stage_1 | atline | stainless 18-8 | 0.13 | 1.1 | 91292A113 | mcmaster-carr/91292A113 |
| screw_stage_2 | atline | stainless 18-8 | 0.13 | 1.1 | 91292A113 | mcmaster-carr/91292A113 |
| screw_stage_3 | atline | stainless 18-8 | 0.13 | 1.1 | 91292A113 | mcmaster-carr/91292A113 |
| screw_stage_4 | atline | stainless 18-8 | 0.13 | 1.1 | 91292A113 | mcmaster-carr/91292A113 |
| screw_stage_5 | atline | stainless 18-8 | 0.13 | 1.1 | 91292A113 | mcmaster-carr/91292A113 |
| screw_stage_6 | atline | stainless 18-8 | 0.13 | 1.1 | 91292A113 | mcmaster-carr/91292A113 |
| screw_stage_7 | atline | stainless 18-8 | 0.13 | 1.1 | 91292A113 | mcmaster-carr/91292A113 |
| screw_stage_8 | atline | stainless 18-8 | 0.13 | 1.1 | 91292A113 | mcmaster-carr/91292A113 |
| atline_laser_sensor | atline | bought | 74.49 | not modeled | panasonic/HL-G103-S-J | panasonic/HL-G103-S-J |
| laser_bracket | atline | aluminum 6061 | 60.82 | 164.2 | XM1 (custom: laser bracket) | drawn here |
| screw_laser_1 | atline | stainless 18-8 | 0.51 | 4.1 | SH4MS30 | thorlabs/SH4MS30 |
| screw_laser_2 | atline | stainless 18-8 | 0.51 | 4.1 | SH4MS30 | thorlabs/SH4MS30 |
| screw_laser_bracket_1 | atline | stainless 18-8 | 0.34 | 2.7 | SH4MS16 | thorlabs/SH4MS16 |
| screw_laser_bracket_2 | atline | stainless 18-8 | 0.34 | 2.7 | SH4MS16 | thorlabs/SH4MS16 |
| screw_atline_column_1 | atline | stainless 18-8 | 0.84 | 6.7 | SH6MS16 | thorlabs/SH6MS16 |
| screw_atline_column_2 | atline | stainless 18-8 | 0.84 | 6.7 | SH6MS16 | thorlabs/SH6MS16 |
| screw_atline_column_3 | atline | stainless 18-8 | 0.84 | 6.7 | SH6MS16 | thorlabs/SH6MS16 |
| screw_atline_column_4 | atline | stainless 18-8 | 0.84 | 6.7 | SH6MS16 | thorlabs/SH6MS16 |
| atline_column | atline | aluminum 6061 | 905.54 | 2445.0 | XM1 (custom: column) | drawn here |
| atline_lens | atline | bought | 117.07 | not modeled | edmund-optics/63-729 | edmund-optics/63-729 |
| atline_camera | atline | bought | 22.69 | not modeled | thorlabs/CS165MU/M + SM1A10Z | thorlabs/CS165MU_M |
| screw_camera_mount_1 | atline | stainless 18-8 | 0.84 | 6.7 | SH6MS16 | thorlabs/SH6MS16 |
| screw_camera_mount_2 | atline | stainless 18-8 | 0.84 | 6.7 | SH6MS16 | thorlabs/SH6MS16 |
| camera_mount | atline | aluminum 6061 | 26.67 | 72.0 | XM1 (custom: camera bracket) | drawn here |
| screw_camera | atline | stainless 18-8 | 0.67 | 5.4 | SH6MS10 | thorlabs/SH6MS10 |
| screw_lens_mount_1 | atline | stainless 18-8 | 0.84 | 6.7 | SH6MS16 | thorlabs/SH6MS16 |
| screw_lens_mount_2 | atline | stainless 18-8 | 0.84 | 6.7 | SH6MS16 | thorlabs/SH6MS16 |
| lens_mount | atline | aluminum 6061 | 58.57 | 158.1 | XM1 (custom: lens clamp) | drawn here |
| screw_lens_clamp | atline | stainless 18-8 | 0.34 | 2.7 | SH4MS16 | thorlabs/SH4MS16 |
| atline_collimator | atline | bought | 133.31 | not modeled | thorlabs/SM2F32-A | thorlabs/SM2F32-A |
| atline_backlight | atline | bought | 29.03 | not modeled | thorlabs/M530L4 | thorlabs/M530L4 |
| screw_backlight_mount_1 | atline | stainless 18-8 | 0.84 | 6.7 | SH6MS16 | thorlabs/SH6MS16 |
| screw_backlight_mount_2 | atline | stainless 18-8 | 0.84 | 6.7 | SH6MS16 | thorlabs/SH6MS16 |
| backlight_mount | atline | aluminum 6061 | 127.15 | 343.3 | XM1 (custom: backlight cradle) | drawn here |
| backlight_cap | atline | aluminum 6061 | 60.88 | 164.4 | XM1 (custom: backlight cradle cap) | drawn here |
| screw_backlight_cap_1 | atline | stainless 18-8 | 0.34 | 2.7 | SH4MS16 | thorlabs/SH4MS16 |
| screw_backlight_cap_2 | atline | stainless 18-8 | 0.34 | 2.7 | SH4MS16 | thorlabs/SH4MS16 |
| bend_fixture | atline | aluminum 6061 | 3.84 | 10.4 | XM1 (custom: bend fixture) | drawn here |
| bend_rollers | atline | stainless 304 | 0.08 | 0.6 | M15 | drawn here |
| bend_foil | atline | stainless 304 | 0.01 | 0.0 | M40 | drawn here |
| forest_bend | atline | CNT forest | 0.01 | 0.0 | specimen | drawn here |

| Check | Result | Detail |
|---|---|---|
| interference, retracted (127 parts, 8001 pairs) | pass | no overlap (thread engagement and listed contacts: 1312.4 mm3) |
| interference, loaded (127 parts, 8001 pairs) | pass | no overlap (thread engagement and listed contacts: 1313.7 mm3) |
| loaded: in-situ punch is in the forest | pass | 0.2356 mm3 (intended) |
| loaded: at-line punch compresses the forest | pass | 1.115 mm3 (intended) |
| interference, transfer (127 parts, 8001 pairs) | pass | no overlap (thread engagement and listed contacts: 1312.4 mm3) |
| moving probe clears the tee, reducers, thermocouple, its jack and leads over the DRV225's reach | pass | closest 2.55 mm (probe_cell_plate to probe_kf_tee at stroke 0.0 mm); stroke 0 to 13.5 mm (limit 2.5 mm, agent-proposed) |
| KF joints: each clamp bears on both flange tapers, each ring sits in both flanges | pass | 6 joints, all within 0.3 mm |
| pushrod clears the reference sheath | pass | 2.00 mm (limit 1.0 mm, agent-proposed) |
| sample cup clears the reactor tube wall | pass | 10.90 mm (limit 5.0 mm, agent-proposed) |
| in-situ punch retracted above the forest | pass | 0.30 mm |
| at-line punch retracted above the forest | pass | 2.00 mm (limit 1.0 mm) |
| load cell outside the heated length | pass | 367 mm beyond the furnace end (limit 150 mm, agent-proposed) |
| bellows axial load at the lowest rated reactor pressure | pass | 6.5 N at 80 kPa (limit 22.2 N, PHTL-K40-1; bellows dia 37 mm, an upper bound) |
| return spring (1986K22) preloads the push pad and never goes solid | pass | 10.0 N at stroke 0 (need 9.5: pressure + 3 N), 21.1 N at 13.5 mm, length 41.8 mm (solid 30.0); the bellows' own rate is not published |
| probe stroke covers the forest plus margin (REQ-502) | pass | DRV225 reach 13.5 mm, working start 5.0 mm: 8.5 mm past the start, need 5.0 mm |
| thermocouple: bends at 5 x D fit, first bend clear of the junction, 24 in. sheath, junction by the forest | pass | bend radius 7.87 mm (5 x D, WIKA minimum); first bend starts 15.3 mm from the tip (limit 10); bent route 609.6 mm of 609.6; junction 2.05 mm from the forest (limit 3) |
| thermocouple jack mated in the tee, its leads reach the PEEK ribbon, both clear of the walls | pass | jack 2.39 mm and leads 4.86 mm from the tee and reducers (limit 1, agent-proposed); jack on the plug's mating face (0.00 mm); leads end 0.05 mm from the ribbon |
| load noses bear on the GSO's inner block through the U-notch, clear of the housing | pass | nose 5 mm dia (limit 5.24) x 3 mm (limit 2.29 + 0.25); insitu (probe_overload_cartridge): 0.37 mm from the housing, 0.000 mm from the inner block; atline (atline_tip_holder): 0.37 mm from the housing, 0.000 mm from the inner block (limit 0.25 and 0.01) |
| GSO bolt-down screws: thread engagement in the tapped plate (seat at the counterbore floor) | pass | insitu: 92196A151 (19.05 long) engages 6.10 mm of the 9.0 mm tapped through probe_cell_plate (stainless 304); atline: 92196A151 (19.05 long) engages 6.10 mm of the 9.0 mm tapped through atline_cell_bracket (aluminum 6061) (>= 1.5 x D = 5.26 mm, tip inside the plate) |
| reed readout sees the reed tip | pass | clear |
| lens object plane on the forest (63-729, depth of field 1.9 mm) | pass | 0.00 mm from the forest's center (limit 0.95 mm) |
| side camera sees the forest sidewall | pass | clear |
| backlight reaches the forest | pass | clear |
| displacement sensor sees the flag within its 26 to 34 mm range | pass | clear; distance 30.0, 32.5 mm (retracted, loaded; parked for transfer) |
| tool access: hub, lug and at-line cell screws reach a 7/64 in. key; wing nuts have hand room above | pass | all clear |
| robot corridor: carrier lifts 3 mm and slides out 160 mm | pass | clear |

Library geometry used: accu-glass/100201: own, accu-glass/100330: own, accu-glass/101040: own, accu-glass/112056: own, edmund-optics/63-729: own, kurt-j-lesker/QF40-150-C: own, kurt-j-lesker/QF50-200-C: own, kurt-j-lesker/QF50-200-T: own, kurt-j-lesker/QF50XQF40: own, mcmaster-carr/91292A113: own, mcmaster-carr/92196A146: own, mcmaster-carr/92196A148: own, mcmaster-carr/92196A151: own, omega/KMQIN-062U-24: own, panasonic/HL-G103-S-J: own, thorlabs/AV4/M: own, thorlabs/CS165MU/M: own, thorlabs/DRV225: own, thorlabs/KB25/M: own, thorlabs/M530L4: own, thorlabs/MB3060/M: own, thorlabs/MTS25/M-Z8: own, thorlabs/PAS005: own, thorlabs/SH4MS06: own, thorlabs/SH4MS10: own, thorlabs/SH4MS16: own, thorlabs/SH4MS30: own, thorlabs/SH4MS40: own, thorlabs/SH6MS10: own, thorlabs/SH6MS16: own, thorlabs/SH6MS20: own, thorlabs/SM2F32-A: own, transducer-techniques/GSO-100: own

Parameters: tube_od=50.8, tube_wall=2.5, tube_len=900.0, furnace_len=450.0, furnace_w=250.0, furnace_bore=60.0, sight_hole_d=12.0, sight_hole_x=-40.0, cap_od=80.0, cap_len=35.0, cap_recess=17.0, cap_bore=34.8, cap_port_len=10.0, cell_reach=11.6, stroke_ret=5.0, drv_contact_ext=17.0, drv_ext_max=30.5, bellows_axial_max_N=22.2, min_reactor_kPa=80.0, ambient_kPa=86.0, spring_free=67.4624, spring_solid=30.0482, spring_rate=0.8230551181102364, spring_od=15.875, spring_id=13.1318, spring_seat=14.8, min_preload_margin_N=3.0, sheath_od=14.0, sheath_id=10.0, cup_od=24.0, cup_id=20.0, cup_len=34.0, cup_bottom_x=-14.0, pushrod_d=6.0, tip_d=1.0, tip_len=1.5, shank_d=1.9811999999999999, shank_out=2.0, shank_in=4.5, cart_d=9.5, cart_len=24.0, cart_socket=10.0, load_nose_d=5.0, load_nose_len=3.0, min_nose_clear=0.25, cell_screw=92196A151, min_engage_d=1.5, spider_x=400.0, shield_x=300.0, substrate=8.0, substrate_t=0.5, forest_side=4.0, forest_h=1.0, tip_gap=0.3, indent=0.3, tc_y=12.8, tc_y2=16.0, tc_tip=(-4.0, 4.0), tc_leg_dx=15.0, tc_bend_d=5.0, tc_tip_clear=10.0, tc_lead_d=2.0, tc_lead_z=16.0, tc_lead_run_y=8.0, tc_lead_y=-56.0, tc_lead_bend_r=4.0, qf50x_cad_true=False, reed_len=15.0, reed_w=4.0, reed_t_draw=0.1, reed_patch=5.0, reed_sensor_gap=40.0, min_rod_clearance=1.0, min_cup_wall_clearance=5.0, min_cell_from_hot=150.0, min_bore_margin=2.5, min_wall_clear=1.0, x_spec=-87.5, y_spec=-37.5, opt_z=60.0, carrier_d=25.4, carrier_t=5.0, pillar=1.5, pillar_h=1.0, punch_d=1.9811999999999999, punch_out=6.0, atline_gap=2.0, atline_squash=0.5, atline_park=10.0, stage_mid=12.5, laser_range=(26.0, 34.0), flag_dx=-25.0, lens_obj_tol=0.95, backlight_gap=55.0, robot_lift=3.0, robot_reach=160.0, atline_at=(250.0, -430.0, -150.0), base=600.0, base_t=12.7

Files: mechanical_module_revB.step.gz, parts.txt, report.md, overview.png, insitu_hot_end.png, insitu_cold_end.png, insitu_tee_cell.png, atline_station.png, atline_options.png, animation.mp4, animation.gif, turntable.mp4

Versions: cadquery 2.8.0, cadquery-ocp 7.9.3.1.1, pyvista 0.49.3, vtk 9.6.2, numpy 2.5.5, imageio 2.38.2, imageio-ffmpeg 0.8.2
