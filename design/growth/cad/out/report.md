# Growth module CAD report

Built by `design/growth/cad/model.py` at commit `0090953` (the commit before these outputs). Concept model: bought parts are envelopes from listed dimensions or agent-proposed until vendor drawings replace them (README section 7). Units: mm.

| Part | Material | Volume (cm3) | Mass (g) | BOM line | Assembly step |
|---|---|---|---|---|---|
| cell_cross | stainless 304 | 820.4 | 6563 | G10 | 7 |
| inlet_adapter | stainless 304 | 159.1 | 1272 | G13 | 10 |
| hw_inlet_kf | aluminum 6061 | 36.6 | 99 | G49; G114 | 14 |
| tube_seal | stainless 304 | 43.7 | 350 | G14 | 14 |
| gate_adapter | stainless 304 | 189.8 | 1519 | G35 | 13 |
| gate_ring | aluminum 6061 | 25.1 | 68 | G37 | 13 |
| gate_valve | aluminum | 2005.4 | not modeled | G16 | 13 |
| gate_valve_gate | aluminum | 45.2 | not modeled | G16 | 13 |
| gate_claws | aluminum 6061 | 22.2 | 60 | G38 | 13 |
| viewport_flange | stainless 304 | 100.3 | 802 | G17 | 9 |
| viewport_glass | Kodial glass | 13.8 | not modeled | G17 | 9 |
| top_reducer | stainless 304 | 142.0 | 1136 | G18 | 9 |
| top_nipple | stainless 304 | 84.6 | 676 | G19 | 9 |
| top_blank | stainless 304 | 42.8 | 343 | G20 | 9 |
| hw_stage | stainless 304 | 39.3 | 315 | G63; G64 | 8 |
| hw_top | stainless 304 | 105.9 | 847 | G63; G64; G65; G66; G110 | 9 |
| hw_ports | stainless 304 | 78.7 | 630 | G63; G64 | 10 |
| hw_gate | stainless 304 | 39.3 | 315 | G63; G64 | 13 |
| cooling_coil | copper | 69.5 | 623 | G50 | 11 |
| heater_body | alumina | 4.0 | not modeled | G11 | 6 |
| heater_element | Pt/Rh | 0.0 | not modeled | G11 | 6 |
| heater_leads | Pt/Rh (assumed) | 0.1 | not modeled | G11 | 6 |
| heater_tc | alumina | 0.1 | not modeled | G11a | 6 |
| heater_tc_wires | chromel/alumel | 0.0 | not modeled | G11a | 6 |
| stage_clamp_px | stainless 304 | 0.9 | 7 | G12m | 6 |
| stage_clamp_mx | stainless 304 | 0.9 | 7 | G12m | 6 |
| stage_screws | stainless 18-8 | 0.6 | not modeled | G12h; G12i | 6 |
| stage_plate | stainless 304 | 6.7 | 54 | G12l | 6 |
| stage_shield_lower | molybdenum | 0.3 | 3 | G12o | 6 |
| stage_shield_upper | molybdenum | 0.3 | 3 | G12o | 6 |
| stage_posts | stainless 304 | 5.8 | 46 | G12k | 6 |
| stage_post_studs | stainless 18-8 | 0.2 | not modeled | G12j | 6 |
| stage_flange | stainless 304 | 155.4 | 1244 | G12 | 6 |
| stage_feedthrough_pins | chromel/alumel and Ni-Fe Au | 0.1 | not modeled | G12 | 6 |
| stage_connector | PEEK | 8.5 | not modeled | G12a | 6 |
| stage_contacts | Chromel, Alumel (T-1); T-3 socket | 0.5 | not modeled | G12b; G12c; G12d | 6 |
| heater_inline_connectors | BeCu | 0.4 | not modeled | G11b | 6 |
| heater_power_wires | OFE copper | 0.1 | not modeled | G12n | 6 |
| heater_tc_extension | chromel/alumel | 0.0 | not modeled | G11a | 6 |
| heater_beads | alumina | 0.3 | not modeled | G11c | 6 |
| carrier | fused quartz | 2.3 | 5 | G30 | 12 |
| substrate | silicon | 0.2 | 0 | G31 | 12 |
| preheat_tube | fused quartz | 120.6 | 265 | G2 | 8 |
| furnace | envelope | 18231.9 | not modeled | G1 | 7 |
| furnace_chamber | envelope | 8314.2 | not modeled | G1 | 7 |
| furnace_lid | envelope | 9739.8 | not modeled | G1 | 7 |
| inlet_cap | stainless 304 | 106.4 | 851 | G15 | 9 |
| exhaust_adapter | stainless 304 | 159.1 | 1272 | G21 | 10 |
| exhaust_cross | stainless 304 | 80.5 | 644 | G22 | 15 |
| pressure_gauge | envelope | 139.1 | not modeled | G43 | 15 |
| exhaust_blank | stainless 304 | 8.1 | 65 | G113 | 15 |
| hygrometer_flange | stainless 316 | 15.5 | not modeled | G119 | 15 |
| hygrometer | envelope | 54.6 | not modeled | G44; G120 | 15 |
| vent_reducer | stainless 304 | 14.7 | 118 | G47 | 15 |
| vent_valve | stainless 304 | 1006.3 | 8050 | G42 | 15 |
| vent_reducer_2 | stainless 304 | 14.7 | 118 | G47 | 15 |
| vent_check_valve | stainless 304 | 145.7 | 1165 | G112 | 15 |
| pump_valve | aluminum | 858.4 | not modeled | G39 | 15 |
| pump_valve_solenoid | aluminum | 42.5 | not modeled | G41 | 15 |
| drop_reducer | stainless 304 | 14.7 | 118 | G47 | 15 |
| pump | envelope | 6399.7 | not modeled | G40 | 3 |
| pump_reducer | stainless 304 | 8.7 | 69 | G111 | 15 |
| exhaust_line | stainless 304 | 250.8 | 2006 | G23 | 15 |
| hw_exhaust_kf | stainless 304 | 146.3 | 1171 | G49; G114 | 15 |
| hw_vent_kf | stainless 304 | 127.5 | 1020 | G49; G114; G115; G116 | 15 |
| hw_drop_kf | stainless 304 | 149.8 | 1198 | G49; G114; G115; G116; G117; G118 | 15 |
| frame | aluminum 6061 | 2965.5 | 8007 | G70 | 0 |
| frame_top | aluminum 6061 | 1953.6 | 5275 | G70 | 3 |
| shelf | aluminum 6061 | 5560.1 | 15012 | G72 | 1 |
| shelf_screws | stainless 18-8 | 10.9 | not modeled | G70e | 1 |
| deck | aluminum 6061 | 10921.7 | 29489 | G71 | 3 |
| deck_screws | stainless 18-8 | 20.2 | not modeled | G70f | 3 |
| gas_panel_posts | aluminum 6061 | 376.4 | 1016 | G70 | 4 |
| gas_panel | aluminum 6061 | 2798.1 | 7555 | G73 | 4 |
| gas_panel_screws | stainless 18-8 | 4.5 | not modeled | G70e | 4 |
| cell_stand | aluminum 6061 | 2581.9 | 6971 | G60 | 5 |
| cell_stand_screws | stainless 18-8 | 6.9 | not modeled | G60a | 5 |
| furnace_riser | aluminum 6061 | 1608.7 | 4344 | G61 | 5 |
| furnace_riser_screws | stainless 18-8 | 2.9 | not modeled | G70i | 5 |
| furnace_shims | aluminum 6061 | 14.5 | 39 | G61a | 5 |
| controls_hangers | aluminum 6061 | 431.0 | 1164 | G70b | 3 |
| controls_hanger_screws | stainless 18-8 | 3.4 | not modeled | G70h | 3 |
| controls_box | steel, ANSI 61 gray | 1094.6 | not modeled | G80 | 3 |
| controls_subpanel | steel, white | 198.9 | not modeled | G80a | 3 |
| controls_din | steel | 26.9 | not modeled | G80b | 3 |
| contactors | envelope | 1447.8 | not modeled | G85 | 3 |
| breakers | envelope | 404.3 | not modeled | G80c | 3 |
| psu_24v | envelope | 443.1 | not modeled | G82 | 3 |
| terminal_blocks | envelope | 215.4 | not modeled | G80e | 3 |
| limit_controllers | envelope | 307.8 | not modeled | G83 | 3 |
| heater_supply | envelope | 2031.7 | not modeled | G84 | 3 |
| daq | envelope | 371.1 | not modeled | G81 | 3 |
| daq_screws | stainless 18-8 | 0.5 | not modeled | G81a | 3 |
| gas_manual_valves | 316 SS, blue handle | 417.1 | not modeled | G87 | 16 |
| gas_filters | 316L SS | 76.6 | not modeled | G56 | 17 |
| mfc_c2h4 | aluminum body, 316 wetted | 196.3 | not modeled | G24 | 16 |
| gas_mfc_connectors | 316 SS | 33.9 | not modeled | G53 | 17 |
| gas_valves_sw | 316L SS, actuator with switch | 161.0 | not modeled | G86 | 16 |
| gas_check_valves | 316 SS | 56.7 | not modeled | G55 | 17 |
| mfc_h2 | aluminum body, 316 wetted | 196.3 | not modeled | G25 | 16 |
| mfc_o2mix | aluminum body, 316 wetted | 196.3 | not modeled | G28 | 16 |
| gas_valves | 316L SS, aluminum actuator | 154.9 | not modeled | G32 | 16 |
| mfc_he | aluminum body, 316 wetted | 196.3 | not modeled | G27 | 16 |
| gas_tees | 316 SS | 29.1 | not modeled | G52 | 17 |
| mfc_ar | aluminum body, 316 wetted | 196.3 | not modeled | G26 | 16 |
| gas_cross | 316 SS | 12.4 | not modeled | G88 | 17 |
| gas_metering_valve | 316 SS | 12.6 | not modeled | G89 | 16 |
| gas_valves_no | 316L SS, NO actuator (green ring) | 77.4 | not modeled | G34 | 16 |
| gas_tees_deck | 316 SS | 19.4 | not modeled | G52 | 17 |
| gas_valves_deck | 316L SS, aluminum actuator | 77.5 | not modeled | G32 | 17 |
| gas_valves_no_deck | 316L SS, NO actuator (green ring) | 77.4 | not modeled | G34 | 17 |
| gas_bulkhead | 316 SS | 7.0 | not modeled | G54 | 17 |
| gas_kf_adapter | 304L SS | 12.0 | not modeled | G90 | 17 |
| gas_kf_ring | SS ring, FKM O-ring | 2.3 | not modeled | G91 | 17 |
| gas_kf_clamp | aluminum | 24.9 | not modeled | G92 | 17 |
| gas_lines | 316 SS tube 1/4 x 0.035 in. | 45.4 | not modeled | G33 | 17 |
| gas_spacers | aluminum 6061 | 27.8 | 75 | G93 | 16 |
| gas_brackets | aluminum 5052 / 6061 | 10.4 | not modeled | G94 | 16 |
| screws_m5x20 | 18-8 SS | 20.6 | not modeled | G96 | 16 |
| screws_m5x18 | 18-8 SS | 2.0 | not modeled | G97 | 17 |
| screws_832 | 18-8 SS | 3.3 | not modeled | G98 | 16 |
| screws_m5x16 | 18-8 SS | 1.1 | not modeled | G58 | 16 |
| nuts_m5 | 18-8 SS | 0.3 | not modeled | G79 | 16 |
| gas_brackets_deck | aluminum 6061 | 45.8 | 124 | G94 | 17 |
| screws_m5x12_deck | 18-8 SS | 1.8 | not modeled | G99 | 17 |
| gas_spacers_mfc | aluminum 6061 | 88.2 | 238 | G77 | 16 |
| gas_spacers_hv | aluminum 6061 | 27.8 | 75 | G93 | 16 |
| gas_spacers_deck | aluminum 6061 | 13.4 | 36 | G93b | 17 |
| screws_m5x8 | 18-8 SS | 1.6 | not modeled | G59 | 17 |
| screws_m5x16_deck | 18-8 SS | 1.0 | not modeled | G58 | 17 |

| Check | Result | Detail |
|---|---|---|
| interference, run configuration (all pairs) | pass | 8778 pairs; no overlap |
| robot load path: no collision (41 positions, gate open) | pass | clear |
| robot load path: minimum clearance in transit | pass | 3.6 mm (fork_envelope to heater_body at t=0.80); limit 3.0 mm |
| gate valve: open gate clears the bore | pass | gate/carrier overlap 0.000 mm3 |
| robot fork retracts with clearance | pass | 3.3 mm (to gate_adapter at 104 mm out); limit 3.0 mm |
| preheat tube outlet to carrier | pass | 10.0 mm; limit 5.0 mm |
| tube O-ring seal kept out of the hot zone | pass | 100.0 mm from the furnace's end cap; limit 80.0 mm |
| quartz tube runs through the furnace's liner channel and end-cap bores | pass | tube 25.0 mm OD (MTI: +-0.5 mm) in the 26.0 mm liner channel; overlap 0.000 mm3 |
| viewport glass distance from the heater | pass | 103.9 mm; limit 50.0 mm |
| gate seal distance from the heater | pass | 234.9 mm; limit 60.0 mm |
| stage passes the cross bore | pass | 3.1 mm radial (widest 54.0 mm); limit 3.0 mm |
| side camera sees the forest's side face | pass | clear |
| top port reaches the forest top (probe or laser, 8 mm) | pass | clear |
| frame: every slot screw passes its nut and stops 0.5 mm short of the slot floor | pass | 71 joints; window 5.0 to 8.5 mm below the face |
| frame: tapped joints engage at least one diameter and stop 0.5 mm short of the thread bottom | pass | 22 joints, min engagement 7.0 mm |
| frame: furnace feet on shims that can set the tube axis +-4.5 mm | pass | shim 4.50 mm under each foot (range 0 to 9 mm) |
| frame: furnace platform fits the left deck plate's offcut (349 x 610 mm, G71) | pass | 335.7 x 378.0 mm |
| frame: no overlap inside the frame's multi-solid parts (rails, brackets, nuts, screws, feet) | pass | 463 touching or near pairs tested |
| frame: rail lengths are McMaster cut steps (0.25 cm) | pass | 27 rails |

Parameters: cross_tube_od=63.5, cross_wall=1.65, cross_c2f=104.648, cf45_od=114.3, cf45_t=17.272, cf275_od=69.85, cf275_t=12.7, cf275_tube_od=38.1, z_platen=-12.0, carrier_wx=44.0, carrier_wy=32.0, carrier_t=1.6, tine_x0=16.2, tine_w=4.5, tine_t=3.0, lift=4.0, drop=2.0, sub_w=20.0, sub_t=0.5, forest_w=16.0, forest_h=1.0, tube_od=25.0, tube_id=20.5, tube_len=750.0, tube_gap_to_carrier=10.0, furnace_open_deg=0.0, seal_len=45.0, seal_od=44.0, seal_bore_clear=0.25, furnace_to_seal=100.0, gv_adapter_len=109.5, iso63_od=95.0, iso63f_od=130.05, gv_f2f=70.0, gv_body_w=140.0, gv_bonnet_top=230.0, gv_gate_t=9.0, gv_open_lift=158.0, gv_act_d=60.0, gv_act_len=150.0, kf40_od=41.3, exh_adapter_len=49.5, tee_len=130.0, pump_l=358.0, pump_w=140.0, pump_h=181.0, nipple_len=125.222, probe_hole_d=12.0, z_deck=-300.0, deck_t=12.7, deck_x0=-1050.0, deck_x1=420.0, deck_y=300.0, leg_h=710.0, shelf_z=-900.0, min_load_clearance=3.0, min_tube_to_carrier=5.0, min_seal_from_furnace=80.0, min_glass_from_heater=50.0, furnace_shim_range=(0.0, 9.0), min_gate_from_heater=60.0, min_insert_clearance=3.0

Versions: cadquery 2.8.0, cadquery-ocp 7.9.3.1.1, pyvista 0.49.3, vtk 9.6.2, numpy 2.5.5
