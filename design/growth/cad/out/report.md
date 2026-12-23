# Growth module CAD report

Built by `design/growth/cad/model.py` at commit `2585ec7` (the commit before these outputs). Concept model: bought parts are envelopes from listed dimensions or agent-proposed until vendor drawings replace them (README section 7). Units: mm.

| Part | Material | Volume (cm3) | Mass (g) | BOM line | Assembly step |
|---|---|---|---|---|---|
| cell_cross | stainless 304 | 809.7 | 6478 | G10 | 7 |
| inlet_adapter | stainless 304 | 156.3 | 1250 | G13 | 10 |
| hw_inlet_kf | aluminum 6061 | 37.0 | 100 | G49; G114 | 14 |
| tube_seal | stainless 304 | 32.1 | 257 | G14 | 14 |
| gate_adapter | stainless 304 | 183.3 | 1466 | G35 | 13 |
| gate_ring | aluminum 6061 | 14.6 | 39 | G37 | 13 |
| gate_valve | aluminum | 1772.4 | not modeled | G16 | 13 |
| gate_valve_gate | aluminum | 74.3 | not modeled | G16 | 13 |
| gate_claws | aluminum 6061 | 33.2 | 90 | G38 | 13 |
| viewport_flange | stainless 304 | 97.4 | 779 | G17 | 9 |
| viewport_glass | Kodial glass | 11.5 | not modeled | G17 | 9 |
| top_reducer | stainless 304 | 138.1 | 1105 | G18 | 9 |
| top_nipple | stainless 304 | 78.5 | 628 | G19 | 9 |
| top_blank | stainless 304 | 41.3 | 330 | G20 | 9 |
| hw_stage | stainless 304 | 35.2 | 282 | G63; G64 | 8 |
| hw_top | stainless 304 | 93.4 | 747 | G63; G64; G65; G66; G110 | 9 |
| hw_ports | stainless 304 | 70.4 | 563 | G63; G64 | 10 |
| hw_gate | stainless 304 | 35.2 | 282 | G63; G64 | 13 |
| cooling_coil | copper | 112.8 | 1010 | G50 | 11 |
| heater_body | alumina | 3.9 | not modeled | G11 | 6 |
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
| furnace | envelope | 18362.2 | not modeled | G1 | 7 |
| furnace_chamber | envelope | 5250.4 | not modeled | G1 | 7 |
| furnace_lid | envelope | 5311.7 | not modeled | G1 | 7 |
| inlet_cap | stainless 304 | 106.4 | 851 | G15 | 9 |
| exhaust_adapter | stainless 304 | 156.3 | 1250 | G21 | 10 |
| exhaust_cross | stainless 304 | 78.4 | 628 | G22 | 15 |
| pressure_gauge | envelope | 120.6 | not modeled | G43 | 15 |
| exhaust_blank | stainless 304 | 9.8 | 79 | G113 | 15 |
| hygrometer_flange | stainless 316 | 14.8 | not modeled | G119 | 15 |
| hygrometer | envelope | 54.6 | not modeled | G44; G120 | 15 |
| vent_reducer | stainless 304 | 14.7 | 118 | G47 | 15 |
| vent_valve | stainless 304 | 739.3 | 5914 | G42 | 15 |
| vent_reducer_2 | stainless 304 | 14.7 | 118 | G47 | 15 |
| vent_check_valve | stainless 304 | 86.4 | 691 | G112 | 15 |
| pump_valve | aluminum | 626.8 | not modeled | G39 | 15 |
| pump_valve_solenoid | aluminum | 34.8 | not modeled | G41 | 15 |
| drop_reducer | stainless 304 | 14.7 | 118 | G47 | 15 |
| pump | envelope | 6328.9 | not modeled | G40 | 3 |
| pump_reducer | stainless 304 | 8.4 | 68 | G111 | 15 |
| exhaust_line | stainless 304 | 40.7 | 325 | G23 | 15 |
| hw_exhaust_kf | stainless 304 | 148.0 | 1184 | G49; G114 | 15 |
| hw_vent_kf | stainless 304 | 125.8 | 1006 | G49; G114; G115; G116 | 15 |
| hw_drop_kf | stainless 304 | 147.5 | 1180 | G49; G114; G115; G116; G117; G118 | 15 |
| frame | aluminum 6061 | 2962.8 | 8000 | G70 | 0 |
| frame_top | aluminum 6061 | 1952.0 | 5270 | G70 | 3 |
| shelf | aluminum 6061 | 5560.1 | 15012 | G72 | 1 |
| shelf_screws | stainless 18-8 | 11.4 | not modeled | G70e | 1 |
| deck | aluminum 6061 | 10916.8 | 29475 | G71 | 3 |
| deck_screws | stainless 18-8 | 20.8 | not modeled | G70f | 3 |
| gas_panel_posts | aluminum 6061 | 376.9 | 1018 | G70 | 4 |
| gas_panel | aluminum 6061 | 2798.1 | 7555 | G73 | 4 |
| gas_panel_screws | stainless 18-8 | 4.7 | not modeled | G70e | 4 |
| cell_stand | aluminum 6061 | 2512.2 | 6783 | G60 | 5 |
| cell_stand_screws | stainless 18-8 | 7.1 | not modeled | G60a | 5 |
| furnace_riser | aluminum 6061 | 1619.8 | 4373 | G61 | 5 |
| furnace_riser_screws | stainless 18-8 | 3.0 | not modeled | G70i | 5 |
| furnace_shims | aluminum 6061 | 15.4 | 42 | G61a | 5 |
| cell_locator | aluminum 6061 | 558.3 | 1507 | G60c | 5 |
| cell_locator_screws | stainless 304 | 21.6 | 173 | G60d; G60b | 7 |
| cell_holddown | aluminum 6061 | 48.3 | 130 | G60e | 15 |
| cell_holddown_brackets | aluminum 6061 | 25.3 | 68 | G60f | 15 |
| cell_holddown_hw | stainless 304 | 19.9 | 159 | G60g; G60h; G60i; G60j | 15 |
| controls_hangers | aluminum 6061 | 430.8 | 1163 | G70b | 3 |
| controls_hanger_screws | stainless 18-8 | 3.5 | not modeled | G70h | 3 |
| controls_box | steel, ANSI 61 gray | 1094.6 | not modeled | G80 | 3 |
| controls_subpanel | steel, white | 197.8 | not modeled | G80a | 3 |
| controls_din | steel | 26.3 | not modeled | G80b | 3 |
| contactors | envelope | 1447.9 | not modeled | G85 | 3 |
| breakers | envelope | 404.2 | not modeled | G80c | 3 |
| psu_24v | envelope | 442.5 | not modeled | G82 | 3 |
| terminal_blocks | envelope | 215.3 | not modeled | G80e | 3 |
| limit_controllers | envelope | 249.5 | not modeled | G83 | 3 |
| limit_controller_adapters | envelope | 22.3 | not modeled | G83 | 3 |
| heater_supply | envelope | 2045.9 | not modeled | G84 | 3 |
| daq | envelope | 446.1 | not modeled | G81 | 3 |
| daq_screws | stainless 18-8 | 0.6 | not modeled | G81a | 3 |
| gas_manual_valves | 316 SS, blue handle | 331.7 | not modeled | G87 | 16 |
| gas_filters | 316L SS | 67.8 | not modeled | G56 | 17 |
| mfc_c2h4 | stainless flow body | 198.0 | 544 | G24 | 16 |
| gas_mfc_connectors | 316 SS | 29.9 | not modeled | G53 | 17 |
| gas_valves_sw | 316L SS, actuator with switch | 170.2 | not modeled | G86 | 16 |
| gas_check_valves | 316 SS | 49.8 | not modeled | G55 | 17 |
| mfc_h2 | stainless flow body | 198.0 | 544 | G25 | 16 |
| mfc_o2mix | stainless flow body | 198.0 | 544 | G28 | 16 |
| gas_valves | 316L SS, aluminum actuator | 161.1 | not modeled | G32 | 16 |
| mfc_he | stainless flow body | 198.0 | 544 | G27 | 16 |
| gas_tees | 316 SS | 25.7 | not modeled | G52 | 17 |
| mfc_ar | stainless flow body | 198.0 | 544 | G26 | 16 |
| gas_cross | 316 SS | 10.6 | not modeled | G88 | 17 |
| gas_metering_valve | 316 SS | 11.2 | not modeled | G89 | 16 |
| gas_valves_no | 316L SS, NO actuator (green ring) | 80.6 | not modeled | G34 | 16 |
| gas_tees_deck | 316 SS | 17.1 | not modeled | G52 | 17 |
| gas_valves_deck | 316L SS, aluminum actuator | 80.6 | not modeled | G32 | 17 |
| gas_valves_no_deck | 316L SS, NO actuator (green ring) | 80.6 | not modeled | G34 | 17 |
| gas_bulkhead | 316 SS | 6.7 | not modeled | G54 | 17 |
| gas_kf_adapter | 304L SS | 8.3 | not modeled | G90 | 17 |
| gas_kf_ring | SS ring, FKM O-ring | 3.8 | not modeled | G91 | 17 |
| gas_kf_clamp | aluminum | 22.1 | not modeled | G92 | 17 |
| gas_lines | 316 SS tube 1/4 x 0.035 in. | 45.6 | not modeled | G33 | 17 |
| gas_spacers | aluminum 6061 | 27.8 | 75 | G93 | 16 |
| gas_brackets | aluminum 5052 / 6061 | 10.4 | not modeled | G94 | 16 |
| screws_m5x20 | 18-8 SS | 20.6 | not modeled | G96 | 16 |
| screws_m5x18 | 18-8 SS | 2.0 | not modeled | G97 | 17 |
| screws_832 | 18-8 SS | 3.3 | not modeled | G98 | 16 |
| screws_m5x16 | 18-8 SS | 1.1 | not modeled | G58 | 16 |
| nuts_m5 | 18-8 SS | 0.4 | not modeled | G79 | 16 |
| gas_brackets_deck | aluminum 6061 | 45.8 | 124 | G94 | 17 |
| screws_m5x12_deck | 18-8 SS | 1.8 | not modeled | G99 | 17 |
| gas_spacers_mfc | aluminum 6061 | 88.2 | 238 | G77 | 16 |
| gas_spacers_hv | aluminum 6061 | 27.8 | 75 | G93 | 16 |
| gas_spacers_deck | aluminum 6061 | 13.4 | 36 | G93b | 17 |
| screws_m5x8 | 18-8 SS | 1.6 | not modeled | G59 | 17 |
| screws_m5x16_deck | 18-8 SS | 1.0 | not modeled | G58 | 17 |
| water_fittings | brass | 19.1 | 163 | G50a; G50d | 11 |
| flow_switch | brass | 50.5 | 429 | G51 | 11 |
| water_hoses | PVC, clear | 567.7 | 710 | G50e | 95 |
| chiller | envelope | 45299.9 | 25000 | G57 | 95 |

| Check | Result | Detail |
|---|---|---|
| interference, run configuration (all pairs) | pass | 10153 pairs; no overlap |
| robot load path: no collision (41 positions, gate open) | pass | clear |
| robot load path: minimum clearance in transit | pass | 3.7 mm (fork_envelope to heater_body at t=0.80); limit 3.0 mm |
| gate valve: open gate clears the bore | pass | gate/carrier overlap 0.000 mm3 |
| robot fork retracts with clearance | pass | 3.3 mm (to gate_adapter at 0 mm out); limit 3.0 mm |
| preheat tube outlet to carrier | pass | 10.0 mm; limit 5.0 mm |
| tube O-ring seal kept out of the hot zone | pass | 100.1 mm from the furnace's end cap; limit 80.0 mm |
| quartz tube runs through the furnace's liner channel and end-cap bores | pass | tube 25.0 mm OD (MTI: +-0.5 mm) in the 25.0 mm liner channel; overlap 0.000 mm3 |
| viewport glass distance from the heater | pass | 96.9 mm; limit 50.0 mm |
| gate seal distance from the heater | pass | 237.1 mm; limit 60.0 mm |
| stage passes the cross bore | pass | 3.1 mm radial (widest 54.0 mm); limit 3.0 mm |
| side camera sees the forest's side face | pass | clear |
| top port reaches the forest top (probe or laser, 8 mm) | pass | clear |
| frame: every slot screw passes its nut and stops 0.5 mm short of the slot floor | pass | 71 joints; window 5.0 to 8.5 mm below the face |
| frame: tapped joints engage at least one diameter and stop 0.5 mm short of the thread bottom | pass | 30 joints, min engagement 7.0 mm |
| frame: furnace feet on shims that can set the tube axis +-4.5 mm | pass | shim 4.80 mm under each foot (range 0 to 9 mm) |
| frame: furnace platform fits the left deck plate's offcut (349 x 610 mm, G71) | pass | 338.0 x 378.0 mm |
| frame: no overlap inside the frame's multi-solid parts (rails, brackets, nuts, screws, feet) | pass | 499 touching or near pairs tested |
| frame: rail lengths are McMaster cut steps (0.25 cm) | pass | 27 rails |
| Params agree with the library parts (cross, adapters, nipple, pump, stage frame) | pass | 9 numbers agree |
| exhaust bellows: route as long as the hose, no bend tighter than MH-QF-B24's single static bend | pass | tightest centerline radius 104.1 mm, limit 81.0 (Leybold DN25 rule; 121.0 for repeated flexing); 609.6 mm along the route for the 609.6 mm hose (neither stretched nor compressed), bow 34.4 mm, drop 545.4, offset 162.1 |
| pump exhaust: 80 mm in front of the hose barb free for its hose (16 mm) | pass | barb tip at (175.0, 199.8, -851.2) pointing (0, 1, 0); clear |
| convection gauge DE-9P: 45 mm in front of it free for the plug (30 mm) | pass | clear |
| gate valve position-switch cables and plugs (AGV0250PVIF part='connectors') clear | pass | clear |
| MFC DB-9 hood and cable bend room, 60 mm (5 MFCs) | pass | clear |
| -CM-2 switch, boot and cable bend room above V1 and V2 (96 mm, 2 valves) | pass | clear |
| limit controllers with their E53-COV17 terminal covers (72.1 mm behind the door's face) clear | pass | clear |
| heater supply Z20-10-U rear keep-out clear (55 mm x 70 wide x 89.5 tall) | pass | clear |
| heater supply Z20-10-U knob room clear (11.3 mm x 70 wide x 89.5 tall) | pass | clear |
| LabJack T7 keyhole screws M4 x 14: head 7.6 mm through the 8.64 mm relief, shank in the 4.32 mm lobe, head 0.4 mm over the bosses, at least 5.0 mm of thread (1.25 d, agent-proposed) and no tip below the 6.35 mm shelf | pass | 5.47 mm of thread (an M4 x 10 would leave 1.47 mm); slide 7.62 mm |
| planted fault found: -x bolts on a 17.272 grip through the 19.05 rotatable ring | pass | 1298 mm3 bolt/cross overlap |
| planted fault found: studs drawn at a 5.41 tap drill in the 5.367 holes | pass | 9.9 mm3 with the fault, 0.000 mm3 as built |
| planted fault found: inlet KF40 ring and clamp 0.3 mm into the adapter's face | pass | 181.60 mm3 with the fault, 0.000 mm3 as built |
| planted fault found: +y viewport gasket pressed with the knives swapped | pass | 37.0 mm3 with the fault, 0.000 mm3 as built |

Parameters: cross_tube_od=63.5, cross_wall=1.65, cross_c2f=104.775, cf45_od=114.3, cf45_t=17.272, cf275_od=69.85, cf275_t=12.7, cf275_tube_od=38.1, z_platen=-12.0, carrier_wx=44.0, carrier_wy=32.0, carrier_t=1.6, tine_x0=16.2, tine_w=4.5, tine_t=3.0, lift=4.0, drop=2.0, sub_w=20.0, sub_t=0.5, forest_w=16.0, forest_h=1.0, tube_od=25.0, tube_id=20.5, tube_len=750.0, tube_gap_to_carrier=10.0, furnace_open_deg=0.0, seal_len=45.0, seal_od=44.0, seal_bore_clear=0.25, furnace_to_seal=100.0, gv_adapter_len=109.601, iso63_od=95.0, iso63f_od=130.05, gv_f2f=70.0, gv_body_w=140.0, gv_bonnet_top=230.0, gv_gate_t=9.0, gv_open_lift=158.0, gv_act_d=60.0, gv_act_len=150.0, kf40_od=41.3, exh_adapter_len=49.657, tee_len=130.0, pump_l=357.91, pump_w=139.7, pump_h=181.12, nipple_len=125.197, probe_hole_d=12.0, z_deck=-300.0, deck_t=12.7, deck_x0=-1050.0, deck_x1=420.0, deck_y=300.0, leg_h=710.0, shelf_z=-900.0, min_load_clearance=3.0, min_tube_to_carrier=5.0, min_seal_from_furnace=80.0, min_glass_from_heater=50.0, furnace_shim_range=(0.0, 9.0), min_gate_from_heater=60.0, min_insert_clearance=3.0

Versions: cadquery 2.8.0, cadquery-ocp 7.9.3.1.1, pyvista 0.49.3, vtk 9.6.2, numpy 2.5.5
