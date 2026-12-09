# CAD report: mechanical testing module, concept round 2 (KF40)

Built by `design/mechanical/cad/model.py` at commit `164b201` (the commit before these outputs).
Concept: every bought part is an envelope, and the reactor is a placeholder for the growth child's.
Units: millimeters.

| Part | Group | Material | Volume (cm3) | Mass (g) | BOM |
|---|---|---|---|---|---|
| reactor_tube | context | fused quartz | 341.41 | 751.1 | growth child (placeholder) |
| reactor_furnace | context | envelope | 26841.89 | not modeled | growth child (placeholder) |
| reactor_end_cap | context | stainless 304 | 123.53 | 988.3 | growth child (placeholder) |
| probe_kf_tee | insitu | stainless 304 | 43.37 | 347.0 | M27 |
| probe_feedthrough | insitu | stainless 304 | 34.00 | 272.0 | M23 |
| probe_bellows | insitu | stainless 304 | 124.14 | 993.1 | M20 |
| probe_frame | insitu | aluminum 6061 | 131.54 | 355.2 | M12 |
| probe_stage | insitu | envelope | 168.00 | not modeled | M21 |
| probe_pusher | insitu | aluminum 6061 | 13.82 | 37.3 | M12 |
| probe_shaft | insitu | stainless 304 | 6.03 | 48.3 | M20 |
| probe_load_cell | insitu | envelope | 7.09 | not modeled | M03 |
| probe_tip | insitu | alumina | 0.00 | 0.0 | M25 |
| probe_pushrod | insitu | fused quartz | 11.74 | 25.8 | M24 |
| probe_sheath | insitu | fused quartz | 35.24 | 77.5 | M30 |
| probe_spider | insitu | stainless 304 | 21.45 | 171.6 | M29 |
| probe_heat_shield | insitu | alumina | 3.31 | 12.9 | M31 |
| probe_substrate_post | insitu | alumina | 0.10 | 0.4 | M31 |
| substrate_insitu | insitu | silicon | 0.03 | 0.1 | specimen |
| forest_insitu | insitu | CNT forest | 0.02 | 0.0 | specimen |
| reed_clamp | insitu | alumina | 0.58 | 2.2 | M31 |
| reed_active | insitu | stainless 304 | 0.01 | 0.0 | M40 |
| reed_reference | insitu | stainless 304 | 0.01 | 0.0 | M40 |
| forest_reed | insitu | CNT forest | 0.01 | 0.0 | specimen |
| reed_sensor | insitu | envelope | 130.00 | not modeled | M36 |
| atline_base | atline | aluminum 6061 | 1143.00 | 3086.1 | M11 |
| iso_feet | atline | envelope | 23.56 | not modeled | M17 |
| atline_column | atline | aluminum 6061 | 840.00 | 2268.0 | M12 |
| atline_punch | atline | tungsten carbide | 0.01 | 0.1 | M13 |
| atline_tip_holder | atline | stainless 304 | 0.94 | 7.5 | M29 |
| atline_load_cell_1n | atline | envelope | 3.52 | not modeled | M02 |
| atline_piezo | atline | envelope | 1.57 | not modeled | M06 |
| atline_arm | atline | aluminum 6061 | 17.64 | 47.6 | M12 |
| atline_flag | atline | aluminum 6061 | 0.84 | 2.3 | M12 |
| atline_z_stage | atline | envelope | 168.00 | not modeled | M01 |
| atline_carriage | atline | envelope | 10.80 | not modeled | M01 |
| atline_laser_sensor | atline | envelope | 56.16 | not modeled | M05 |
| specimen_riser | atline | aluminum 6061 | 48.00 | 129.6 | M12 |
| kinematic_base | atline | stainless 304 | 7.74 | 61.9 | M16 |
| specimen_carrier | atline | stainless 304 | 2.53 | 20.3 | M29 |
| substrate_atline | atline | silicon | 0.03 | 0.1 | specimen |
| forest_atline | atline | CNT forest | 0.00 | 0.0 | specimen |
| atline_lens | atline | envelope | 125.66 | not modeled | M09 |
| atline_camera | atline | envelope | 27.00 | not modeled | M08 |
| camera_mount | atline | aluminum 6061 | 50.40 | 136.1 | M12 |
| atline_backlight | atline | envelope | 28.27 | not modeled | M10 |
| backlight_mount | atline | aluminum 6061 | 19.80 | 53.5 | M12 |
| bend_fixture | atline | aluminum 6061 | 3.84 | 10.4 | M12 |
| bend_rollers | atline | stainless 304 | 0.08 | 0.6 | M15 |
| bend_foil | atline | stainless 304 | 0.01 | 0.0 | M40 |
| forest_bend | atline | CNT forest | 0.01 | 0.0 | specimen |

| Check | Result | Detail |
|---|---|---|
| interference, retracted (50 parts, 1225 pairs) | pass | no overlap |
| interference, loaded (50 parts, 1225 pairs) | pass | no overlap |
| loaded: in-situ punch is in the forest | pass | 0.236 mm3 (intended) |
| loaded: at-line punch compresses the forest | pass | 1.117 mm3 (intended) |
| pushrod clears the reference sheath | pass | 2.00 mm (limit 1.0 mm, agent-proposed) |
| sample cup clears the reactor tube wall | pass | 10.90 mm (limit 5.0 mm, agent-proposed) |
| in-situ punch retracted above the forest | pass | 0.30 mm |
| at-line punch retracted above the forest | pass | 2.00 mm (limit 1.0 mm) |
| load cell outside the heated length | pass | 190 mm beyond the furnace end (limit 150 mm, agent-proposed) |
| bellows axial load at the lowest rated reactor pressure | pass | 9.1 N at 80 kPa (limit 22.2 N, PHTL-K40-1) |
| probe stroke covers the forest plus margin (REQ-502) | pass | stroke 25.4 mm, need 5.0 mm |
| reed readout sees the reed tip | pass | clear |
| side camera sees the forest sidewall | pass | clear |
| backlight reaches the forest | pass | clear |
| displacement sensor sees the flag | pass | clear |
| robot corridor: carrier lifts 3 mm and slides out 160 mm | pass | clear |

Parameters: tube_od=50.8, tube_wall=2.5, tube_len=900.0, furnace_len=450.0, furnace_w=250.0, furnace_bore=60.0, sight_hole_d=12.0, sight_hole_x=-40.0, cap_od=80.0, cap_len=35.0, cap_recess=17.0, cap_bore=34.8, kf_od=55.0, tee_len=80.0, tee_od=38.1, tee_branch=45.0, bellows_len=60.0, bellows_od=44.0, stroke=25.4, bellows_axial_max_N=22.2, min_reactor_kPa=80.0, ambient_kPa=86.0, shaft_d=6.0, sheath_od=14.0, sheath_id=10.0, cup_od=24.0, cup_id=20.0, cup_len=34.0, cup_bottom_x=-14.0, pushrod_d=6.0, cell_d=19.0, cell_len=25.0, spider_x=400.0, shield_x=300.0, substrate=8.0, substrate_t=0.5, forest_side=4.0, forest_h=1.0, tip_d=1.0, tip_len=4.0, tip_gap=0.3, indent=0.3, reed_len=15.0, reed_w=4.0, reed_t_draw=0.1, reed_patch=5.0, reed_sensor_gap=40.0, min_rod_clearance=1.0, min_cup_wall_clearance=5.0, min_cell_from_hot=150.0, base=300.0, base_t=12.7, column_w=60.0, column_d=50.0, column_h=280.0, column_y=70.0, stage_len=140.0, stage_w=40.0, stage_t=30.0, carrier_d=25.4, carrier_t=5.0, kin_t=12.0, riser_h=30.0, pillar=1.5, pillar_h=1.0, punch_d=2.0, atline_gap=2.0, atline_squash=0.5, atline_park=10.0, lens_wd=65.0, lens_len=100.0, lens_d=40.0, robot_lift=3.0, robot_reach=160.0, atline_at=(250.0, -430.0, -150.0)

Files: mechanical_module_revA.step, parts.txt, report.md, overview.png, insitu_hot_end.png, insitu_cold_end.png, atline_station.png, animation.mp4, animation.gif

Versions: cadquery 2.8.0, cadquery-ocp 7.9.3.1.1, pyvista 0.49.3, vtk 9.6.2, numpy 2.5.5, imageio 2.38.2, imageio-ffmpeg 0.8.2
