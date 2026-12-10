# Growth module CAD report

Built by `design/growth/cad/model.py` at commit `001f7f7` (the commit before these outputs). Concept model: bought parts are envelopes from listed dimensions or agent-proposed until vendor drawings replace them (README section 7). Units: mm.

| Part | Material | Volume (cm3) | Mass (g) | BOM line | Assembly step |
|---|---|---|---|---|---|
| cell_cross | stainless 304 | 820.4 | 6563 | G10 | 7 |
| inlet_adapter | stainless 304 | 159.1 | 1272 | G13 | 10 |
| hw_inlet_kf | aluminum 6061 | 36.6 | 99 | G49; G114 | 14 |
| tube_seal | stainless 304 | 43.7 | 350 | G14 | 14 |
| gate_adapter | stainless 304 | 189.8 | 1519 | G35 | 13 |
| gate_ring | aluminum 6061 | 27.9 | 75 | G37 | 13 |
| gate_valve | aluminum | 2005.4 | not modeled | G16 | 13 |
| gate_valve_gate | aluminum | 45.2 | not modeled | G16 | 13 |
| gate_claws | aluminum 6061 | 22.2 | 60 | G38 | 13 |
| viewport_flange | stainless 304 | 100.3 | 802 | G17 | 9 |
| viewport_glass | Kodial glass | 13.8 | not modeled | G17 | 9 |
| top_reducer | stainless 304 | 142.0 | 1136 | G18 | 9 |
| top_nipple | stainless 304 | 84.6 | 676 | G19 | 9 |
| top_blank | stainless 304 | 42.8 | 343 | G20 | 9 |
| hw_top | stainless 304 | 105.9 | 847 | G63; G64; G65; G66; G110 | 9 |
| hw_ports | stainless 304 | 78.7 | 630 | G63; G64 | 10 |
| hw_gate | stainless 304 | 39.3 | 315 | G63; G64 | 13 |
| cooling_coil | copper | 69.5 | 623 | G50 | 11 |
| stage_flange | stainless 304 | 208.6 | 1669 | G12 | 6 |
| heater | molybdenum | 17.0 | 174 | G11 | 6 |
| carrier | fused quartz | 2.3 | 5 | G30 | 12 |
| substrate | silicon | 0.2 | 0 | G31 | 12 |
| preheat_tube | fused quartz | 120.6 | 265 | G2 | 8 |
| furnace | envelope | 37053.9 | not modeled | G1 | 7 |
| inlet_cap | stainless 304 | 106.4 | 851 | G15 | 9 |
| exhaust_adapter | stainless 304 | 159.1 | 1272 | G21 | 10 |
| exhaust_cross | stainless 304 | 80.5 | 644 | G22 | 15 |
| pressure_gauge | envelope | 139.1 | not modeled | G43 | 15 |
| exhaust_blank | stainless 304 | 8.1 | 65 | G113 | 15 |
| hygrometer_flange | stainless 316 | 16.5 | not modeled | G119 | 15 |
| hygrometer | envelope | 54.1 | not modeled | G44; G120 | 15 |
| vent_reducer | stainless 304 | 14.7 | 118 | G47 | 15 |
| vent_valve | stainless 304 | 402.3 | 3219 | G42 | 15 |
| vent_reducer_2 | stainless 304 | 14.7 | 118 | G47 | 15 |
| vent_check_valve | stainless 304 | 149.2 | 1193 | G112 | 15 |
| pump_valve | aluminum | 858.4 | not modeled | G39 | 15 |
| pump_valve_solenoid | aluminum | 42.5 | not modeled | G41 | 15 |
| drop_reducer | stainless 304 | 14.7 | 118 | G47 | 15 |
| pump | envelope | 6356.9 | not modeled | G40 | 3 |
| pump_reducer | stainless 304 | 8.7 | 69 | G111 | 15 |
| exhaust_line | stainless 304 | 250.8 | 2006 | G23 | 15 |
| hw_exhaust_kf | stainless 304 | 146.3 | 1171 | G49; G114 | 15 |
| hw_vent_kf | stainless 304 | 127.5 | 1020 | G49; G114; G115; G116 | 15 |
| hw_drop_kf | stainless 304 | 149.8 | 1198 | G49; G114; G115; G116; G117; G118 | 15 |
| mfc_c2h4 | envelope | 251.3 | not modeled | G24 | 13 |
| mfc_h2 | envelope | 251.3 | not modeled | G25 | 13 |
| mfc_ar | envelope | 251.3 | not modeled | G26 | 13 |
| mfc_he | envelope | 251.3 | not modeled | G27 | 13 |
| mfc_o2mix | envelope | 251.3 | not modeled | G28 | 13 |
| gas_valves | stainless 304 | 337.5 | 2700 | G32 | 13 |
| gas_lines | stainless 304 | 36.8 | 294 | G33 | 14 |
| run_vent_valve | stainless 304 | 64.0 | 512 | G34 | 14 |
| cell_stand | aluminum 6061 | 1716.0 | 4633 | G60 | 2 |
| furnace_riser | aluminum 6061 | 6954.0 | 18776 | G61 | 2 |
| deck | aluminum 6061 | 10941.1 | 29541 | G71 | 1 |
| frame | aluminum 6061 | 9720.0 | 26244 | G70 | 0 |
| shelf | aluminum 6061 | 4834.9 | 13054 | G72 | 1 |
| gas_panel | aluminum 6061 | 2044.8 | 5521 | G73 | 1 |
| controls_box | envelope | 38400.0 | not modeled | G80 | 1 |

| Check | Result | Detail |
|---|---|---|
| interference, run configuration (all pairs) | pass | 1891 pairs; no overlap |
| robot load path: no collision (41 positions, gate open) | pass | clear |
| robot load path: minimum clearance in transit | pass | 3.6 mm (fork_envelope to heater at t=0.80); limit 3.0 mm |
| gate valve: open gate clears the bore | pass | gate/carrier overlap 0.000 mm3 |
| robot fork retracts with clearance | pass | 3.3 mm (to gate_adapter at 104 mm out); limit 3.0 mm |
| preheat tube outlet to carrier | pass | 10.0 mm; limit 5.0 mm |
| tube O-ring seal kept out of the hot zone | pass | 100.0 mm from the furnace body; limit 80.0 mm |
| viewport glass distance from the heater | pass | 94.6 mm; limit 50.0 mm |
| gate seal distance from the heater | pass | 225.6 mm; limit 60.0 mm |
| heater body passes the cross bore | pass | 8.1 mm radial; limit 3.0 mm |
| side camera sees the forest's side face | pass | clear |
| top port reaches the forest top (probe or laser, 8 mm) | pass | clear |

Parameters: cross_tube_od=63.5, cross_wall=1.65, cross_c2f=104.648, cf45_od=114.3, cf45_t=17.272, cf275_od=69.85, cf275_t=12.7, cf275_tube_od=38.1, heater_d=25.4, heater_h=12.7, shield_d=44.0, shield_gap=5.0, shield_t=3.0, heater_post_d=10.0, z_platen=-12.0, ft_d=20.0, ft_len=50.0, carrier_wx=44.0, carrier_wy=32.0, carrier_t=1.6, tine_x0=16.2, tine_w=4.5, tine_t=3.0, lift=4.0, drop=2.0, sub_w=20.0, sub_t=0.5, forest_w=16.0, forest_h=1.0, tube_od=25.0, tube_id=20.5, tube_len=750.0, tube_gap_to_carrier=10.0, furnace_len=406.0, furnace_d=279.0, furnace_h=330.0, furnace_bore_h=165.0, furnace_bore_d=32.0, seal_len=45.0, seal_od=44.0, seal_bore_clear=0.25, furnace_to_seal=100.0, gv_adapter_len=109.5, iso63_od=95.0, iso63f_od=130.05, gv_f2f=70.0, gv_body_w=140.0, gv_bonnet_top=230.0, gv_gate_t=9.0, gv_open_lift=158.0, gv_act_d=60.0, gv_act_len=150.0, kf40_od=41.3, exh_adapter_len=49.5, tee_len=130.0, pump_l=358.0, pump_w=140.0, pump_h=181.0, nipple_len=125.222, probe_hole_d=12.0, z_deck=-260.0, deck_t=12.7, deck_x0=-1050.0, deck_x1=420.0, deck_y=300.0, leg_h=750.0, shelf_z=-900.0, min_load_clearance=3.0, min_tube_to_carrier=5.0, min_seal_from_furnace=80.0, min_glass_from_heater=50.0, min_gate_from_heater=60.0, min_insert_clearance=3.0

Versions: cadquery 2.8.0, cadquery-ocp 7.9.3.1.1, pyvista 0.49.3, vtk 9.6.2, numpy 2.5.5
