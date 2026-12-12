# Custom pieces: what is made here, not bought

Every part of the instrument that a shop, a glass shop or a person makes, cuts, bends or winds, from the
subsystem BOMs (`design/*/bom.csv`, `control/bom-control.csv`) and the CAD models, with the CAD it is drawn
in and the build-animation clip that shows it going together (PR 70, ping B, 2026-12-12). Bought parts appear
in the clips only where a custom piece mates with them.

"Made from" is the stock line the BOM buys for it. "CAD" is the file and the part key its `build()` returns.
Sizes and processes are the models' (mostly agent-proposed); nothing here has been made yet.

## Reaction cell and heater stage (growth)

| Piece | Made from | Process | BOM | CAD | Clip |
|---|---|---|---|---|---|
| Stage posts (3), 2.50 in., 304 | Accu-Glass 111309 rod | turn to length, drill and tap both ends, cross-drill vents | G12k | `cad/library/heatwave-labs/102746/stage.py` `posts` (growth `stage_posts`) | heater stage; reaction chamber |
| Stage plate, 54 mm, 304 | Accu-Glass 111307 sheet | cut, drill the post and stem holes | G12l | `stage.py` `mount_plate` (`stage_plate`) | heater stage |
| Stem clamp halves, 304 | Accu-Glass 111301 bar | mill, drill and tap 4-40 | G12m | `stage.py` `stem_clamp_px`, `stem_clamp_mx` | heater stage |
| Radiation shields (2), Mo | Thermo 010044.GH foil | shear 40 mm squares, punch the stem hole | G12o | `stage.py` `shield_lower`, `shield_upper` | heater stage |
| Heater power leads, OFE copper | Accu-Glass 111321 wire | cut, form, crimp T-3 contacts | G12n | `stage.py` `power_wires` | heater stage |
| Cell stands (pair), 6061 | 4 x 4 in. bar, McMaster 9008K68 | saw, mill to 2 x 4 in., bore the cradle, drill and tap M6 | G60 | `design/growth/cad/groups/frame.py` `cell_stand` | bench and frame; reaction chamber |
| Sample carrier, fused quartz, 44 x 32 x 1.6 mm | quartz plate (glass shop) | cut, grind the gripper notches, etch the 2D code | G30, R8 | growth `carrier`; `design/robotics/cad/parts/carrier/` | reaction chamber; robot fixtures, carriers and racks |
| Preheat tube, 25 x 20.5 mm quartz, 750 mm | MTI 1000 mm tube | cut and fire-polish (glass shop, X1) | G2 | growth `preheat_tube` | reaction chamber |
| Cooling coil, 1/4 in. soft copper | 10 ft coils | wound on the five arms in place | G50 | `design/growth/cad/groups/cell.py` `cooling_coil` | reaction chamber |

## Bench and frame (growth)

| Piece | Made from | Process | BOM | CAD | Clip |
|---|---|---|---|---|---|
| Deck plates, left and right, 1/2 in. 6061 | McMaster 89155K137, 89155K46 | saw, CNC: 150 mm stage hole, 60 mm exhaust hole, counterbored and tapped M6 | G71, G71a | `frame.py` `deck` | bench and frame |
| Shelf plates, left and right, 1/4 in. 6061 | McMaster 89155K117, 89155K26 | saw, notch at the legs, drill | G72, G72a | `frame.py` `shelf` | bench and frame |
| Furnace platform, 1/2 in. 6061 | G71 offcut | cut, four counterbored M6 holes | G61 | `frame.py` `furnace_riser` | bench and frame |
| Furnace foot shims (4), 32 mm discs | G72 offcut | cut, face to the measured thickness | G61a | `frame.py` `furnace_shims` | bench and frame |
| T-slot rails cut to length (legs tapped M8) | McMaster 5537T902 | cut and tapped by the vendor; assembled here | G70 to G70d | `frame.py` `frame`, `frame_top`, `gas_panel_posts`, `controls_hangers` | bench and frame |

## Gas panel (growth)

| Piece | Made from | Process | BOM | CAD | Clip |
|---|---|---|---|---|---|
| Gas panel plate, 710 x 523 x 1/4 in. 6061 | McMaster 89155K116 | saw, CNC: M5 and 8-32 clearance holes for every valve and MFC | G73 | `design/growth/cad/groups/gas.py` `gas_panel` | gas panel |
| Valve spacers (10), 6061 | bar stock | saw, mill, drill | G93 | `gas.py` `gas_spacers`, `gas_spacers_hv` | gas panel |
| MFC spacers (5), 6061 | bar stock | saw, mill, drill | G77 | `gas.py` `gas_spacers_mfc` | gas panel |
| Metering-valve channel, 5052 | channel stock | cut, punch the panel-nut hole | G94 | `gas.py` `gas_brackets` | gas panel |
| Vent bulkhead angle and V9 bracket, 6061 | angle and bar | cut, drill, tap | G94 | `gas.py` `gas_brackets_deck` | gas panel |
| V8 base plate, 6061 | bar stock | mill, counterbore M5 | G93b | `gas.py` `gas_spacers_deck` | gas panel |
| Gas lines, 1/4 x 0.035 in. 316 tube | McMaster 89785K824 | cut, deburr, bend to the cut list (`design/growth/cad/out/gas_cut_list.csv`) | G33 | `gas.py` `gas_lines` | gas panel |

## In-situ imaging mounts (in-situ)

| Piece | Made from | Process | BOM | CAD | Clip |
|---|---|---|---|---|---|
| Purge spacers (2), 2.75 in. CF double knife edge, 304L | bar | turn the knife edges, drill the purge port | C11 | `design/in-situ/cad/model.py` `purge_spacer_cam`, `purge_spacer_bl` | imaging mounts |
| Filter cell, 6061, black anodized | bar | turn, bore the filter seats, thread for the retaining ring | C7 | `model.py` `filter_cell` | imaging mounts |
| Backlight bracket, 6061 | bar | mill, drill | C24 | `model.py` `backlight_bracket` | imaging mounts |
| Camera shelf, 1/2 in. 6061 (interface item, no BOM line yet) | plate | saw, drill | none | drawn in `design/integrated/animate_assembly.py` | not animated (no model part yet) |

## Custom at-line indenter and its frame (mechanical; DEC-524)

| Piece | Made from | Process | BOM | CAD | Clip |
|---|---|---|---|---|---|
| Column (C-frame), 6061 | M12 bar | saw, mill, drill and tap | M12, XM1 | `design/mechanical/cad/model.py` `atline_column` | at-line indenter |
| Arm (crosshead), 6061 | M12 bar | mill, drill | M12, XM1 | `model.py` `atline_arm` | at-line indenter |
| Punch holder, 304, and its flag, 6061 | M29 rod, M12 bar | turn; cut and bond | M29, XM1 | `model.py` `atline_tip_holder`, `atline_flag` | at-line indenter |
| Load-cell bracket, 6061 | M12 bar | mill, drill | XM1 | `model.py` `atline_cell_bracket` | at-line indenter |
| Laser bracket, 6061 | M12 bar | mill, drill | XM1 | `model.py` `laser_bracket` | at-line indenter |
| Camera bracket and lens clamp, 6061 | M12 bar | mill, bore, slit | XM1 | `model.py` `camera_mount`, `lens_mount` | at-line indenter |
| Backlight cradle and cap, 6061 | M12 bar | mill, bore | XM1 | `model.py` `backlight_mount`, `backlight_cap` | at-line indenter |
| Specimen riser, 6061 | M12 bar | mill, drill | XM1 | `model.py` `specimen_riser` | at-line indenter |
| Specimen carrier disc (on KB25/M) | M29 bar | turn, drill | M16, XM1 | `model.py` `specimen_carrier` | at-line indenter |
| Bend fixture, 6061 | M12 bar | mill | XM1 | `model.py` `bend_fixture` | at-line indenter |

## In-situ probe (mechanical)

| Piece | Made from | Process | BOM | CAD | Clip |
|---|---|---|---|---|---|
| Probe spider, 304 | M29 bar | turn, mill the legs | M29 | `model.py` `probe_spider` | in-situ probe |
| Reference sheath with sample cup, fused quartz | glass shop | custom glasswork | M30 | `model.py` `probe_sheath` | in-situ probe |
| Heat shield, substrate post, reed clamp, ceramic | M31 machinable ceramic | turn, mill | M31 | `model.py` `probe_heat_shield`, `probe_substrate_post`, `reed_clamp` | in-situ probe |
| Reeds (2), 304 foil | M40 foil | shear | M40 | `model.py` `reed_active`, `reed_reference` | in-situ probe |
| Cell hub, cell plate and push pad (304); probe frame with its split collar (6061) | M29 rod, M12 bar | turn, mill, drill and tap 6-32 and M4 | XM1 | `model.py` `probe_cell_hub`, `probe_cell_plate`, `probe_push_pad`, `probe_frame` | in-situ probe |

## Robot fixtures (robotics)

| Piece | Made from | Process | BOM | CAD | Clip |
|---|---|---|---|---|---|
| Gripper fingers with PEEK V-inserts (3 sets) | 6061 bar 1-1/2 in. square (R3a), PEEK | mill, pocket the inserts | R3, R3a | `design/robotics/cad/parts/fingers/` | robot fixtures, carriers and racks |
| Camera bracket on the Hand-E, bent 1/8 in. 5052 | sheet | laser-cut, brake-bend | R5 | `design/robotics/cad/parts/camera_bracket/` | robot fixtures, carriers and racks |
| Station fiducial plates (8), AprilTag 36h11 on 1/8 in. 6061 | R6a sheet | cut, print or engrave the tag | R6, R6a | `design/robotics/cad/parts/fiducial_plate/` | robot fixtures, carriers and racks |
| MiR VL-markers (6), bent 1/8 in. 5052 | R7a sheet | laser-cut, brake-bend | R7, R7a | `design/robotics/cad/parts/vl_marker/` | robot fixtures, carriers and racks |
| Sample hotel: 24-pocket plate with finger reliefs and a hinged lid | R9a plate, 1/2 in. 6061 | CNC pockets and reliefs, hinge holes | R9, R9a | `design/robotics/cad/parts/hotel_rack/` | robot fixtures, carriers and racks |
| Transport pod on the ER-FLEX deck: 6 pockets, polycarbonate lid | R10a plate, 1/2 in. 6061 | CNC pockets, lid hinge | R10, R10a | `design/robotics/cad/parts/transport_pod/` | robot fixtures, carriers and racks |

## Enclosures (control and safety)

| Piece | Made from | Process | BOM | CAD | Clip |
|---|---|---|---|---|---|
| Battery tray, bent 14 ga steel | sheet | cut, bend, two 8-32 holes | E828 | `design/safety/cad/panel.py` `battery tray` | enclosures |
| Safety and control panel: cut-outs and DIN layout in a bought 30 x 24 x 8 in. enclosure | AutomationDirect SCE-30H2408LP | drill and punch the door and subpanel; rails cut to length | E817 | `design/safety/cad/panel.py` | enclosures |
| Growth controls enclosure: door cut-outs for the two E5CC limit controllers, subpanel with three 200 mm DIN rails | Saginaw SCE-16H1208LP and SCE-16P12 | punch 45 mm cut-outs, cut the rail | G80, G80a, G80b | `design/growth/cad/groups/controls.py` | enclosures |
