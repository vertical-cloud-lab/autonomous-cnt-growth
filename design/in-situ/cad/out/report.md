# CAD report: side-view height imaging (OPT-1) on two generic reactors

Built from commit `1dba893` by `design/in-situ/cad/model.py`.
Units: mm. Reactor geometry is an agent-proposed placeholder for the growth-reactor task; optics are Edmund catalogue parts.

## coldwall

Optical axis at z = 4.33 mm; substrate tops at z = 0.50 mm.

| Check | Result | Detail |
|---|---|---|
| interference, all pairs | pass | 276 pairs; no overlap |
| line of sight, every forest's 0 to h_req band, to lens and backlight | pass | clear |
| view volume through ports, windows and filter apertures (no vignetting) | pass | clear |
| field covers every substrate (REQ-IS-02) | pass | substrates span 12.0 mm; field 14.2 mm; margin 0.5 mm each side |
| field covers 0 to h_req above the substrates (REQ-IS-03) | pass | field z -1.00 to 9.65; substrate top 0.50; top of range 6.50 |
| forests within the depth of field | pass | substrates reach +/-2.0 mm from focus; DoF +/-2.1 mm |
| working distance puts focus on the substrates | pass | focus at x = -0.0 mm (tolerance +/-3.0 mm); window and filters shift focus 2.89 mm away from the lens, so it sits that much farther back; lens offset +0.0 mm |
| optics stand off hot parts | pass | lens 22.9 mm, camera 175.9 mm, backlight 20.0 mm (limit 15.0 each); filter tube 1.0 mm (limit 0.9) |
| top viewport sees the middle substrate (OPT-4, OPT-5) | pass | clear |

| Part | Material | BOM |
|---|---|---|
| chamber_body | stainless 304 | (growth-reactor task) |
| base_flange | stainless 304 | (growth-reactor task) |
| lid | stainless 304 | (growth-reactor task) |
| aux_blank_kf40 | stainless 304 | reserved: OPT-2 balance or OPT-3 probe |
| viewport_cam | stainless 304 | C10 |
| window_cam | fused silica | C10 |
| purge_ring_cam | stainless 316 | C11 |
| viewport_bl | stainless 304 | C10 |
| window_bl | fused silica | C10 |
| purge_ring_bl | stainless 316 | C11 |
| viewport_top | stainless 304 | C10 (TRR or Raman) |
| window_top | fused silica | C10 |
| heater_stage | boron nitride | (growth-reactor task) |
| stage_posts | alumina | (growth-reactor task) |
| substrate_1 | silicon | (consumable) |
| forest_1 | catalogue part (envelope) | (render only) |
| substrate_2 | silicon | (consumable) |
| forest_2 | catalogue part (envelope) | (render only) |
| substrate_3 | silicon | (consumable) |
| forest_3 | catalogue part (envelope) | (render only) |
| filter_tube | aluminum | C5, C6, C7 |
| telecentric_lens | catalogue part (envelope) | C1 |
| camera | catalogue part (envelope) | C2 |
| optics_rail | aluminum 6063 | C8 |
| lens_mount | aluminum 6061 | C9 |
| backlight | catalogue part (envelope) | C3 |
| backlight_bracket | aluminum 6061 | C9 |

## tube

Optical axis at z = -0.67 mm; substrate tops at z = -4.50 mm.

| Check | Result | Detail |
|---|---|---|
| interference, all pairs | pass | 78 pairs; no overlap |
| line of sight, every forest's 0 to h_req band, to lens and backlight | pass | clear |
| view volume through ports, windows and filter apertures (no vignetting) | pass | clear |
| field covers every substrate (REQ-IS-02) | pass | substrates span 12.0 mm; field 14.2 mm; margin 0.5 mm each side |
| field covers 0 to h_req above the substrates (REQ-IS-03) | pass | field z -6.00 to 4.65; substrate top -4.50; top of range 1.50 |
| forests within the depth of field | pass | substrates reach +/-2.0 mm from focus; DoF +/-2.1 mm |
| working distance puts focus on the substrates | pass | focus at x = -0.0 mm (tolerance +/-3.0 mm); window and filters shift focus 2.51 mm away from the lens, so it sits that much farther back; lens offset +0.0 mm |
| optics stand off hot parts | pass | lens 22.5 mm, camera 175.5 mm, backlight 20.0 mm (limit 15.0 each); filter tube 1.0 mm (limit 0.9) |

| Part | Material | BOM |
|---|---|---|
| quartz_tube | fused quartz | (growth-reactor task) |
| furnace_shell | catalogue part (envelope) | (growth-reactor task) |
| quartz_boat | fused quartz | (growth-reactor task) |
| substrate_1 | silicon | (consumable) |
| forest_1 | catalogue part (envelope) | (render only) |
| substrate_2 | silicon | (consumable) |
| forest_2 | catalogue part (envelope) | (render only) |
| substrate_3 | silicon | (consumable) |
| forest_3 | catalogue part (envelope) | (render only) |
| filter_tube | aluminum | C5, C6, C7 |
| telecentric_lens | catalogue part (envelope) | C1 |
| camera | catalogue part (envelope) | C2 |
| optics_rail | aluminum 6063 | C8 |
| lens_mount | aluminum 6061 | C9 |
| backlight | catalogue part (envelope) | C3 |
| backlight_bracket | aluminum 6061 | C9 |

Parameters: lens_wd=120.0, lens_len=153.0, lens_d=40.0, lens_na=0.041, lens_dof=2.1, fov_y=14.24, fov_z=10.65, cam_l=38.0, cam_w=29.0, filt_len=12.0, filt_d=58.0, filt_ca=45.0, kg3_t=2.0, bp_t=3.5, n_fs=1.464, n_kg3=1.51, n_bp=1.52, bl_w=106.7, bl_t=19.1, bl_gap=20.0, n_sub=3, sub_x=4.0, sub_y=3.0, sub_t=0.5, sub_gap=1.5, h_req=6.0, bottom_margin=1.5, forest_h=(3.2, 4.6, 2.1), ch_id=150.0, ch_wall=3.0, ch_z0=-60.0, ch_z1=60.0, fl_d=200.0, fl_t=12.0, port_od=38.1, port_id=34.8, vp_face=100.0, vp_d=69.85, vp_t=12.7, vp_ca=35.6, win_t=3.2, purge_id=31.0, stage_x=6.0, stage_y=20.0, stage_h=8.0, top_port_h=30.0, aux_port_y=66.0, tube_od=50.8, tube_wall=2.0, tube_len=600.0, fur_x=200.0, fur_y=300.0, fur_z=200.0, fur_bore=60.0, slot_y=26.0, slot_z=22.0, boat_x=10.0, boat_y=40.0, boat_top=-5.0, min_standoff=15.0, fov_margin=0.5, wd_tol=3.0, lens_offset=0.0

Versions: cadquery 2.8.0, cadquery-ocp 7.9.3.1.1, pyvista 0.49.3, vtk 9.6.2, numpy 2.5.5, imageio 2.38.2, pillow 13.0.0
