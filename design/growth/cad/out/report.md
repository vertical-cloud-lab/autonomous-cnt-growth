# Growth module CAD report

Built by `design/growth/cad/model.py` at commit `da1dd08` (the commit before these outputs). Concept model: bought parts are envelopes from listed dimensions or agent-proposed until vendor drawings replace them (README section 8). Units: mm.

| Part | Material | Volume (cm3) | Mass (g) | BOM line | Assembly step |
|---|---|---|---|---|---|
| cell_cross | stainless 304 | 884.0 | 7072 | G10 | 3 |
| cell_stand | aluminum 6061 | 1714.3 | 4629 | G60 | 2 |
| stage_flange | stainless 304 | 208.9 | 1671 | G12 | 6 |
| heater | molybdenum | 17.0 | 174 | G11 | 6 |
| carrier | fused quartz | 2.3 | 5 | G30 | 12 |
| substrate | silicon | 0.2 | 0 | G31 | 12 |
| preheat_tube | fused quartz | 120.6 | 265 | G2 | 8 |
| inlet_adapter | stainless 304 | 168.7 | 1349 | G13 | 4 |
| tube_seal | stainless 304 | 45.4 | 364 | G14 | 5 |
| furnace | envelope | 37053.9 | not modeled | G1 | 7 |
| furnace_riser | aluminum 6061 | 6954.0 | 18776 | G61 | 2 |
| inlet_cap | stainless 304 | 106.4 | 851 | G15 | 9 |
| gate_adapter | stainless 304 | 204.9 | 1639 | G35 | 10 |
| gate_valve | aluminum | 2755.6 | not modeled | G16 | 10 |
| gate_valve_gate | aluminum | 61.6 | not modeled | G16 | 10 |
| viewport_flange | stainless 304 | 122.7 | 982 | G17 | 4 |
| viewport_glass | Kodial glass | 10.9 | not modeled | G17 | 4 |
| top_reducer | stainless 304 | 161.1 | 1288 | G18 | 4 |
| top_nipple | stainless 304 | 87.3 | 698 | G19 | 4 |
| top_blank | stainless 304 | 47.2 | 378 | G20 | 4 |
| exhaust_adapter | stainless 304 | 164.2 | 1314 | G21 | 4 |
| exhaust_tee | stainless 304 | 79.5 | 636 | G22 | 11 |
| pressure_gauge | envelope | 137.4 | not modeled | G43 | 11 |
| exhaust_line | stainless 304 | 981.0 | 7848 | G23 | 11 |
| hygrometer | envelope | 84.8 | not modeled | G44 | 11 |
| cooling_coil | copper | 69.5 | 623 | G50 | 5 |
| deck | aluminum 6061 | 10941.1 | 29541 | G71 | 1 |
| frame | aluminum 6061 | 9720.0 | 26244 | G70 | 0 |
| shelf | aluminum 6061 | 4834.9 | 13054 | G72 | 1 |
| pump | envelope | 9071.7 | not modeled | G40 | 11 |
| controls_box | envelope | 38400.0 | not modeled | G80 | 1 |
| gas_panel | aluminum 6061 | 2044.8 | 5521 | G73 | 1 |
| mfc_c2h4 | envelope | 251.3 | not modeled | G24 | 13 |
| mfc_h2 | envelope | 251.3 | not modeled | G25 | 13 |
| mfc_ar | envelope | 251.3 | not modeled | G26 | 13 |
| mfc_he | envelope | 251.3 | not modeled | G27 | 13 |
| mfc_o2mix | envelope | 251.3 | not modeled | G28 | 13 |
| gas_valves | stainless 304 | 337.5 | 2700 | G32 | 13 |
| gas_lines | stainless 304 | 36.8 | 294 | G33 | 14 |
| run_vent_valve | stainless 304 | 64.0 | 512 | G34 | 14 |

| Check | Result | Detail |
|---|---|---|
| interference, run configuration (all pairs) | pass | 903 pairs; no overlap |
| robot load path: no collision (41 positions, gate open) | pass | clear |
| robot load path: minimum clearance in transit | pass | 3.6 mm (fork_envelope to heater at t=0.80); limit 3.0 mm |
| gate valve: open gate clears the bore | pass | gate/carrier overlap 0.000 mm3 |
| robot fork retracts with clearance | pass | 3.3 mm (to cell_cross at 0 mm out); limit 3.0 mm |
| preheat tube outlet to carrier | pass | 10.0 mm; limit 5.0 mm |
| tube O-ring seal kept out of the hot zone | pass | 100.0 mm from the furnace body; limit 80.0 mm |
| viewport glass distance from the heater | pass | 91.6 mm; limit 50.0 mm |
| gate seal distance from the heater | pass | 222.6 mm; limit 60.0 mm |
| heater body passes the cross bore | pass | 8.1 mm radial; limit 3.0 mm |
| side camera sees the forest's side face | pass | clear |
| top port reaches the forest top (probe or laser, 8 mm) | pass | clear |

Parameters: cross_tube_od=63.5, cross_wall=1.65, cross_c2f=104.6, cf45_od=114.3, cf45_t=17.3, cf275_od=69.85, cf275_t=12.7, cf275_tube_od=38.1, heater_d=25.4, heater_h=12.7, shield_d=44.0, shield_gap=5.0, shield_t=3.0, heater_post_d=10.0, z_platen=-12.0, ft_d=20.0, ft_len=50.0, carrier_wx=44.0, carrier_wy=32.0, carrier_t=1.6, tine_x0=16.2, tine_w=4.5, tine_t=3.0, lift=4.0, drop=2.0, sub_w=20.0, sub_t=0.5, forest_w=16.0, forest_h=1.0, tube_od=25.0, tube_id=20.5, tube_len=750.0, tube_gap_to_carrier=10.0, furnace_len=406.0, furnace_d=279.0, furnace_h=330.0, furnace_bore_h=165.0, furnace_bore_d=32.0, seal_len=45.0, seal_od=44.0, seal_bore_clear=0.25, furnace_to_seal=100.0, gv_adapter_len=109.5, iso63_od=95.0, iso63f_od=130.05, gv_f2f=70.0, gv_body_w=140.0, gv_bonnet_top=230.0, gv_gate_t=9.0, gv_open_lift=158.0, gv_act_d=60.0, gv_act_len=150.0, kf40_od=41.3, exh_adapter_len=49.5, tee_len=130.0, pump_l=358.0, pump_w=140.0, pump_h=181.0, nipple_len=100.0, probe_hole_d=12.0, z_deck=-260.0, deck_t=12.7, deck_x0=-1050.0, deck_x1=420.0, deck_y=300.0, leg_h=750.0, shelf_z=-900.0, min_load_clearance=3.0, min_tube_to_carrier=5.0, min_seal_from_furnace=80.0, min_glass_from_heater=50.0, min_gate_from_heater=60.0, min_insert_clearance=3.0

Versions: cadquery 2.8.0, cadquery-ocp 7.9.3.1.1, pyvista 0.49.3, vtk 9.6.2, numpy 2.5.5
