# CAD report: side-view height imaging (OPT-1) on two generic reactors

Built from commit `635bb55` by `design/in-situ/cad/model.py`.
Units: mm. Reactor geometry is an agent-proposed placeholder for the growth-reactor task; optics, posts, viewports, gaskets and fasteners are catalog parts from cad/library (geometry source: drawing); filter cell, backlight bracket and purge spacers are drawn parts in parts/.

## coldwall

Optical axis at z = 4.33 mm; substrate tops at z = 0.50 mm.

| Check | Result | Detail |
|---|---|---|
| interference, all pairs | pass | 4950 pairs; no overlap; threaded or clamped joints within bounds (mm3): lens_clamp/clamp_setscrew 73.8, clamp_setscrew/post_cam 56.2, post_holder_cam/post_cam 0.9, post_holder_cam/base_screw_cam 65.8, post_holder_bl/post_bl 0.9, post_holder_bl/base_screw_bl 65.8 |
| line of sight, every forest's 0 to h_req band, to lens and backlight | pass | clear |
| view volume through ports, windows and filter apertures (no vignetting) | pass | clear |
| field covers every substrate (REQ-402) | pass | substrates span 12.0 mm; field 14.2 mm; margin 0.5 mm each side |
| field covers 0 to h_req above the substrates (REQ-403) | pass | field z -1.00 to 9.65; substrate top 0.50; top of range 6.50 |
| forests within the depth of field | pass | substrates reach +/-2.0 mm from focus; DoF +/-2.1 mm |
| working distance puts focus on the substrates | pass | focus at x = -0.0 mm (tolerance +/-3.0 mm); window and filters shift focus 2.89 mm away from the lens, so it sits that much farther back; lens offset +0.0 mm |
| optics stand off hot parts | pass | lens 18.0 mm, camera 193.0 mm, backlight 15.2 mm (limit 15.0 each); filter cell 5.2 mm (limit 0.9) |
| top viewport sees the middle substrate (OPT-4, OPT-5) | pass | clear |
| G17 viewport (VPZL-450): lens standoff and field through its glass (needs for IF-05, IF-06) | pass | glass 4.801 to 8.433 mm behind the knife face, 63.48 across (page 65.0), n 1.487; focus shift 3.06 mm; the forest may sit up to 131.0 mm from the knife face (lens front 176.1 = air face 17.272 + filters 12.84 + standoff 15); there the field fits the glass with the camera axis up to 20.7 mm off the port axis |
| MK2-M5 head (option C20) at the top port: S35 hang-downs and purge inlet from the library datums (IF-07) | pass | head frame (mounting face center, +Z up): sample S35 seat (39.65, -18.29, -43.55), counterweight seat (-40.35, -18.29, -43.55) (80.00 apart; published 80); NW10 purge inlet face (21.74, 8.67, -55.03); connectors at X -96.83, keep X down to -176.83 clear for the plugs |
| C-Mount seated and filter cell engaged | pass | camera front face 0.00 mm from the lens flange; filter cell M46 x 0.75 engagement 5.0 mm (>= 3 threads = 2.25, <= the lens's 5.5 mm thread) |
| posts seated in their holders | pass | cam: TR6 64.8 mm into the PH6 (>= 20), 75.8 mm above the bore bottom (>= 0.5); bl: TR6 81.7 mm into the PH6 (>= 20), 63.9 mm above the bore bottom (>= 0.5) |
| CF studs and bolts engage the purge spacers' taps and clear their nuts | pass | engagement (mm) cam port 22.0, cam viewport 21.4, bl port 22.0, bl viewport 21.4 (>= 9.5, <= 22.5); port studs 3.4 mm past their nuts, top bolts 2.3 mm past theirs (>= 0.9); faces meet (gap 0), washers 0.813 under heads and nuts |
| CF gaskets crushed in made-up joints (faces meet; Lesker knives on the spacer and port flanges) | pass | port flange / spacer: knives 0.356 / 0.356 mm into the copper, 35.0 % crush, 1.321 mm left between the tips, 0.063 mm to the recess wall; spacer / viewport: knives 0.356 / 0.356 mm into the copper, 35.0 % crush, 1.321 mm left between the tips, 0.063 mm to the recess wall; top port / viewport: knives 0.356 / 0.356 mm into the copper, 35.0 % crush, 1.321 mm left between the tips, 0.063 mm to the recess wall (hand-tight gap 0.711) |
| wrench room at the CF bolts (heads and nuts facing the chamber wall or lid) | pass | closest: cf_nut_top_1 10.9 mm from the wall or lid (>= 6; a 7/16 in. open-end wrench, since a socket cannot reach between the flange and the wall) |

| Part | Material | BOM |
|---|---|---|
| chamber_body | stainless 304 | (growth-reactor task) |
| base_flange | stainless 304 | (growth-reactor task) |
| lid | stainless 304 | (growth-reactor task) |
| aux_blank_kf40 | stainless 304 | reserved: OPT-2 balance or OPT-3 probe |
| port_flange_cam | stainless 304 | (growth-reactor task) |
| gasket_cam_port | OFE copper | C13 |
| purge_spacer_cam | stainless 304L | C11 |
| gasket_cam_vp | OFE copper | C13 |
| viewport_cam | stainless 304L | C10 |
| window_cam | fused silica | C10 |
| cf_stud_cam_port_1 | stainless | C31 |
| cf_nut_cam_port_1 | stainless | C28 |
| cf_stud_cam_port_2 | stainless | C31 |
| cf_nut_cam_port_2 | stainless | C28 |
| cf_stud_cam_port_3 | stainless | C31 |
| cf_nut_cam_port_3 | stainless | C28 |
| cf_stud_cam_port_4 | stainless | C31 |
| cf_nut_cam_port_4 | stainless | C28 |
| cf_stud_cam_port_5 | stainless | C31 |
| cf_nut_cam_port_5 | stainless | C28 |
| cf_stud_cam_port_6 | stainless | C31 |
| cf_nut_cam_port_6 | stainless | C28 |
| cf_bolt_cam_vp_1 | stainless | C28 |
| cf_bolt_cam_vp_2 | stainless | C28 |
| cf_bolt_cam_vp_3 | stainless | C28 |
| cf_bolt_cam_vp_4 | stainless | C28 |
| cf_bolt_cam_vp_5 | stainless | C28 |
| cf_bolt_cam_vp_6 | stainless | C28 |
| port_flange_bl | stainless 304 | (growth-reactor task) |
| gasket_bl_port | OFE copper | C13 |
| purge_spacer_bl | stainless 304L | C11 |
| gasket_bl_vp | OFE copper | C13 |
| viewport_bl | stainless 304L | C10 |
| window_bl | fused silica | C10 |
| cf_stud_bl_port_1 | stainless | C31 |
| cf_nut_bl_port_1 | stainless | C28 |
| cf_stud_bl_port_2 | stainless | C31 |
| cf_nut_bl_port_2 | stainless | C28 |
| cf_stud_bl_port_3 | stainless | C31 |
| cf_nut_bl_port_3 | stainless | C28 |
| cf_stud_bl_port_4 | stainless | C31 |
| cf_nut_bl_port_4 | stainless | C28 |
| cf_stud_bl_port_5 | stainless | C31 |
| cf_nut_bl_port_5 | stainless | C28 |
| cf_stud_bl_port_6 | stainless | C31 |
| cf_nut_bl_port_6 | stainless | C28 |
| cf_bolt_bl_vp_1 | stainless | C28 |
| cf_bolt_bl_vp_2 | stainless | C28 |
| cf_bolt_bl_vp_3 | stainless | C28 |
| cf_bolt_bl_vp_4 | stainless | C28 |
| cf_bolt_bl_vp_5 | stainless | C28 |
| cf_bolt_bl_vp_6 | stainless | C28 |
| port_flange_top | stainless 304 | (growth-reactor task) |
| gasket_top | OFE copper | C13 |
| viewport_top | stainless 304L | C10 (TRR or Raman) |
| window_top | fused silica | C10 |
| cf_bolt_top_1 | stainless | C28 |
| cf_nut_top_1 | stainless | C28 |
| cf_bolt_top_2 | stainless | C28 |
| cf_nut_top_2 | stainless | C28 |
| cf_bolt_top_3 | stainless | C28 |
| cf_nut_top_3 | stainless | C28 |
| cf_bolt_top_4 | stainless | C28 |
| cf_nut_top_4 | stainless | C28 |
| cf_bolt_top_5 | stainless | C28 |
| cf_nut_top_5 | stainless | C28 |
| cf_bolt_top_6 | stainless | C28 |
| cf_nut_top_6 | stainless | C28 |
| heater_stage | boron nitride | (growth-reactor task) |
| stage_posts | alumina | (growth-reactor task) |
| substrate_1 | silicon | (consumable) |
| forest_1 | catalog part | (render only) |
| substrate_2 | silicon | (consumable) |
| forest_2 | catalog part | (render only) |
| substrate_3 | silicon | (consumable) |
| forest_3 | catalog part | (render only) |
| telecentric_lens | catalog part | C1 |
| camera | catalog part | C2 |
| filter_cell | aluminum 6061, black anodized | C7 |
| bandpass_filter | catalog part | C6 |
| kg3_filter | catalog part | C5 |
| retaining_ring | aluminum (Thorlabs) | C15 |
| lens_clamp | aluminum (Edmund) | C9 |
| lens_clamp_caps | aluminum (Edmund) | C9 |
| backlight | catalog part | C3 |
| backlight_bracket | aluminum 6061 | C24 |
| bracket_screw_1 | stainless | C26 |
| bracket_nut_1 | stainless 18-8 | C27 |
| bracket_screw_2 | stainless | C26 |
| bracket_nut_2 | stainless 18-8 | C27 |
| clamp_setscrew | stainless | C18 |
| base_cam | aluminum (Thorlabs) | C17 |
| post_holder_cam | aluminum (Thorlabs) | C16 |
| post_cam | stainless 303 (Thorlabs) | C8 |
| base_screw_cam | stainless | C19 |
| deck_screw_cam_1 | stainless | C25 |
| deck_screw_cam_2 | stainless | C25 |
| base_bl | aluminum (Thorlabs) | C17 |
| post_holder_bl | aluminum (Thorlabs) | C16 |
| post_bl | stainless 303 (Thorlabs) | C8 |
| base_screw_bl | stainless | C19 |
| deck_screw_bl_1 | stainless | C25 |
| deck_screw_bl_2 | stainless | C25 |

## tube

Optical axis at z = -0.67 mm; substrate tops at z = -4.50 mm.

| Check | Result | Detail |
|---|---|---|
| interference, all pairs | pass | 528 pairs; no overlap; threaded or clamped joints within bounds (mm3): lens_clamp/clamp_setscrew 73.8, clamp_setscrew/post_cam 56.2, post_holder_cam/post_cam 0.9, post_holder_cam/base_screw_cam 65.8, post_holder_bl/post_bl 0.9, post_holder_bl/base_screw_bl 65.8 |
| line of sight, every forest's 0 to h_req band, to lens and backlight | pass | clear |
| view volume through ports, windows and filter apertures (no vignetting) | pass | clear |
| field covers every substrate (REQ-402) | pass | substrates span 12.0 mm; field 14.2 mm; margin 0.5 mm each side |
| field covers 0 to h_req above the substrates (REQ-403) | pass | field z -6.00 to 4.65; substrate top -4.50; top of range 1.50 |
| forests within the depth of field | pass | substrates reach +/-2.0 mm from focus; DoF +/-2.1 mm |
| working distance puts focus on the substrates | pass | focus at x = +0.0 mm (tolerance +/-3.0 mm); window and filters shift focus 2.51 mm away from the lens, so it sits that much farther back; lens offset +0.0 mm |
| optics stand off hot parts | pass | lens 75.5 mm, camera 250.4 mm, backlight 20.0 mm (limit 15.0 each); filter cell 62.7 mm (limit 0.9) |
| C-Mount seated and filter cell engaged | pass | camera front face 0.00 mm from the lens flange; filter cell M46 x 0.75 engagement 5.0 mm (>= 3 threads = 2.25, <= the lens's 5.5 mm thread) |
| posts seated in their holders | pass | cam: TR6 64.8 mm into the PH6 (>= 20), 75.8 mm above the bore bottom (>= 0.5); bl: TR6 81.7 mm into the PH6 (>= 20), 63.9 mm above the bore bottom (>= 0.5) |

| Part | Material | BOM |
|---|---|---|
| quartz_tube | fused quartz | (growth-reactor task) |
| furnace_shell | catalog part | (growth-reactor task) |
| quartz_boat | fused quartz | (growth-reactor task) |
| substrate_1 | silicon | (consumable) |
| forest_1 | catalog part | (render only) |
| substrate_2 | silicon | (consumable) |
| forest_2 | catalog part | (render only) |
| substrate_3 | silicon | (consumable) |
| forest_3 | catalog part | (render only) |
| telecentric_lens | catalog part | C1 |
| camera | catalog part | C2 |
| filter_cell | aluminum 6061, black anodized | C7 |
| bandpass_filter | catalog part | C6 |
| kg3_filter | catalog part | C5 |
| retaining_ring | aluminum (Thorlabs) | C15 |
| lens_clamp | aluminum (Edmund) | C9 |
| lens_clamp_caps | aluminum (Edmund) | C9 |
| backlight | catalog part | C3 |
| backlight_bracket | aluminum 6061 | C24 |
| bracket_screw_1 | stainless | C26 |
| bracket_nut_1 | stainless 18-8 | C27 |
| bracket_screw_2 | stainless | C26 |
| bracket_nut_2 | stainless 18-8 | C27 |
| clamp_setscrew | stainless | C18 |
| base_cam | aluminum (Thorlabs) | C17 |
| post_holder_cam | aluminum (Thorlabs) | C16 |
| post_cam | stainless 303 (Thorlabs) | C8 |
| base_screw_cam | stainless | C19 |
| deck_screw_cam_1 | stainless | C25 |
| deck_screw_cam_2 | stainless | C25 |
| base_bl | aluminum (Thorlabs) | C17 |
| post_holder_bl | aluminum (Thorlabs) | C16 |
| post_bl | stainless 303 (Thorlabs) | C8 |
| base_screw_bl | stainless | C19 |
| deck_screw_bl_1 | stainless | C25 |
| deck_screw_bl_2 | stainless | C25 |

Parameters: lens_wd=173.0, lens_len=174.86, lens_d=50.0, lens_na=0.041, lens_dof=2.1, fov_y=14.24, fov_z=10.65, cam_l=38.2, cam_w=29.35, filt_len=12.84, filt_d=58.0, filt_ca=45.0, kg3_t=2.0, bp_t=3.5, n_fs=1.464, n_kg3=1.51, n_bp=1.52, n_kodial=1.487, bl_w=106.7, bl_t=19.1, bl_gap=20.0, clamp_at=37.43, axis_h=294.0, n_sub=3, sub_x=4.0, sub_y=3.0, sub_t=0.5, sub_gap=1.5, h_req=6.0, bottom_margin=1.5, forest_h=(3.2, 4.6, 2.1), ch_id=150.0, ch_wall=3.0, ch_z0=-60.0, ch_z1=60.0, fl_d=200.0, fl_t=12.0, port_od=38.1, port_id=34.8, port_face=115.0, vp_d=69.85, vp_t=12.7, vp_ca=35.6, win_t=3.2, purge_id=38.0, stage_x=6.0, stage_y=20.0, stage_h=8.0, top_port_h=30.0, aux_port_y=66.0, tube_od=50.8, tube_wall=2.0, tube_len=600.0, fur_x=200.0, fur_y=300.0, fur_z=200.0, fur_bore=60.0, slot_y=26.0, slot_z=22.0, boat_x=10.0, boat_y=40.0, boat_top=-5.0, min_standoff=15.0, fov_margin=0.5, wd_tol=3.0, lens_offset=0.0, post_min_insert=20.0, min_engage_d=1.5, wrench_gap=6.0

Versions: cadquery 2.8.0, cadquery-ocp 7.9.3.1.1, pyvista 0.49.3, vtk 9.6.2, numpy 2.5.5, imageio 2.38.2, pillow 13.0.0
