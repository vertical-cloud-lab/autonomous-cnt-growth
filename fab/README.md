# Fabrication: CAM for every machined piece, sheet files, shop hours

Open-source CAM for the custom pieces in ping B's inventory
([`design/build-animations/custom_parts.md`](../design/build-animations/custom_parts.md)), made the way
digital-alloy-lab made the desktop LPBF's (`desktop-lpbf/fast-track/fab/` on its `claude/desktop-lpbf-fast-track`
branch, MIT): every milled setup programmed in FreeCAD 1.0.2's CAM workbench and posted to G-code, every turned piece
programmed by [`lathe.py`](lathe.py), every program cut on a model of its stock to look for gouges, setup sheets for
the machinist, and shop hours per piece folded into the BOM. Agent-made (PR 70, ping E, 2026-12-12): nothing has been
proved out on a machine. Every program needs the shop's review, the control's graphics and a dry run above the work
before it cuts metal.

## Where each piece is made

63 pieces, from 5 subsystem models (`fab/pieces.py`, one row each with route, process, stock and BOM line):

| Route | Pieces | What happens |
|---|---|---|
| BYU machine shop | 39 (29 milled, 5 turned, 5 turned and milled) | G-code, setup sheet and shop hours below |
| SendCutSend | 12 (8 laser, 3 laser and bend, 1 router) | DXF (flat) or STEP (bent) in [`sheet/`](sheet/), ready to upload; counterbores and taps after, by hand at BYU |
| glass shop | 3 | quartz carriers, preheat tubes, reference sheaths: drawings to a quartz fabricator (their own BOM lines) |
| by hand in the lab | 7 | foil shields and reeds, heater leads, cooling coil, gas lines, panel cut-outs |
| McMaster cut-to-length | 1 | the T-slot rails, cut and tapped by McMaster |
| no model part yet | 1 | the camera shelf (FP-29), drawn only in the integrated animation |

Nothing is bought instead of made yet. The one candidate is the purge spacer (FP-26, below); a CF spool with a
welded tube port is a catalog part at the vacuum vendors.

## Machined pieces

<!-- table:machined -->
| Piece | Qty | Material and stock | Process | Setups | Machine min each | Shop h, expected (low to high) | Cost in | G-code |
|---|---:|---|---|---|---:|---:|---|---|
| [FP-01](setup_sheets/FP-01.md) Stage post | 3 | 304; G12k Accu-Glass 111309 rod, 0.250 in. | lathe+mill | 2 lathe + 1 mill | 6.0 | 5.5 (2.9 to 7.4) | fab | [A1](gcode/FP-01_A1.ngc), [A2](gcode/FP-01_A2.ngc), [B](gcode/FP-01_B.ngc) |
| [FP-02](setup_sheets/FP-02.md) Stage plate | 1 | 304; G12l Accu-Glass 111307 sheet, 0.120 x 6 x 6 in. | mill | 1 mill | 5.5 | 2.3 (1.4 to 3.1) | fab | [A](gcode/FP-02_A.ngc) |
| [FP-03](setup_sheets/FP-03.md) Stem clamp half, +x | 1 | 304; G12m Accu-Glass 111301 bar, 0.375 x 1 x 12 in. | mill | 4 mill | 23.4 | 6.6 (2.7 to 12.7) | fab | [A](gcode/FP-03_A.ngc), [B](gcode/FP-03_B.ngc), [C](gcode/FP-03_C.ngc), [D](gcode/FP-03_D.ngc) |
| [FP-04](setup_sheets/FP-04.md) Stem clamp half, -x | 1 | 304; G12m Accu-Glass 111301 bar, 0.375 x 1 x 12 in. | mill | 4 mill | 23.3 | 6.6 (2.7 to 12.7) | fab | [A](gcode/FP-04_A.ngc), [B](gcode/FP-04_B.ngc), [C](gcode/FP-04_C.ngc), [D](gcode/FP-04_D.ngc) |
| [FP-07](setup_sheets/FP-07.md) Cell stand | 2 | 6061; G60 McMaster 9008K68, 4 x 4 in. x 1 ft | mill | 3 mill | 20.8 | 7.3 (2.9 to 9.8) | fab | [A](gcode/FP-07_A.ngc), [B](gcode/FP-07_B.ngc), [C](gcode/FP-07_C.ngc) |
| [FP-16](setup_sheets/FP-16.md) Furnace foot shim | 4 | 6061; G61a: Ø32 discs lasered from 1/4 in. plate with the shelves | lathe | 2 lathe | 0.3 | 2.4 (2.3 to 3.4) | fab | [A1](gcode/FP-16_A1.ngc), [A2](gcode/FP-16_A2.ngc) |
| [FP-19](setup_sheets/FP-19.md) Valve spacer | 10 | 6061; 6061 bar 3/8 x 1-1/4 in. (G93: bar stock) | mill | 2 mill | 1.2 | 5.7 (3.8 to 7.2) | G93 | [A](gcode/FP-19_A.ngc), [B](gcode/FP-19_B.ngc) |
| [FP-20](setup_sheets/FP-20.md) MFC spacer | 5 | 6061; 6061 bar 1/2 x 1-1/4 in. (G77: bar stock) | mill | 2 mill | 1.5 | 4.5 (2.6 to 6.0) | G77 | [A](gcode/FP-20_A.ngc), [B](gcode/FP-20_B.ngc) |
| [FP-21](setup_sheets/FP-21.md) Metering-valve channel | 1 | 6061; 6061 bar 1-1/2 x 2 in. (G94) | mill | 3 mill | 5.8 | 4.9 (2.0 to 9.6) | G94 | [A](gcode/FP-21_A.ngc), [B](gcode/FP-21_B.ngc), [C](gcode/FP-21_C.ngc) |
| [FP-22](setup_sheets/FP-22.md) Vent bulkhead angle | 1 | 6061; 6061 bar 1-1/2 x 3 in. (G94) | mill | 3 mill | 5.5 | 4.9 (2.0 to 7.2) | G94 | [A](gcode/FP-22_A.ngc), [B](gcode/FP-22_B.ngc), [C](gcode/FP-22_C.ngc) |
| [FP-23](setup_sheets/FP-23.md) V9 bracket | 1 | 6061; 6061 bar 2 x 2 in. (G94) | mill | 3 mill | 4.3 | 5.0 (2.0 to 7.2) | G94 | [A](gcode/FP-23_A.ngc), [B](gcode/FP-23_B.ngc), [C](gcode/FP-23_C.ngc) |
| [FP-24](setup_sheets/FP-24.md) V8 base plate | 1 | 6061; 6061 bar 3/8 x 1-1/4 in. (G93b) | mill | 2 mill | 1.9 | 3.6 (1.6 to 5.1) | G93b | [A](gcode/FP-24_A.ngc), [B](gcode/FP-24_B.ngc) |
| [FP-26](setup_sheets/FP-26.md) Purge spacer, 2.75 in. CF double knife edge | 2 | 304; 304L round bar 5-1/4 in. (as modeled: the port boss reaches 65 mm from the axis) | lathe+mill | 2 lathe + 3 mill | 179.4 | 14.7 (9.8 to 23.8) | C11 | [A1](gcode/FP-26_A1.ngc), [A2](gcode/FP-26_A2.ngc), [B](gcode/FP-26_B.ngc), [C](gcode/FP-26_C.ngc), [D](gcode/FP-26_D.ngc) |
| [FP-27](setup_sheets/FP-27.md) Filter cell | 1 | 6061; 6061 round bar 2-1/2 in. | lathe | 2 lathe + 1 mill | 4.6 | 4.7 (2.0 to 9.1) | C7 | [A1](gcode/FP-27_A1.ngc), [A2](gcode/FP-27_A2.ngc), [B](gcode/FP-27_B.ngc) |
| [FP-28](setup_sheets/FP-28.md) Backlight bracket | 1 | 6061; 6061 bar 3/8 x 1-1/2 in., faced to 8 mm | mill | 1 mill | 1.0 | 2.1 (1.3 to 4.0) | C24 | [A](gcode/FP-28_A.ngc) |
| [FP-30](setup_sheets/FP-30.md) Indenter column (C-frame) | 1 | 6061; 6061 bar 3 x 5 in. (M12) | mill | 3 mill | 67.4 | 7.8 (3.1 to 13.0) | fab | [A](gcode/FP-30_A.ngc), [B](gcode/FP-30_B.ngc), [C](gcode/FP-30_C.ngc) |
| [FP-31](setup_sheets/FP-31.md) Indenter arm (crosshead) | 1 | 6061; 6061 bar 1-3/4 x 3 in. (M12) | mill | 3 mill | 13.0 | 5.1 (2.2 to 9.8) | fab | [A](gcode/FP-31_A.ngc), [B](gcode/FP-31_B.ngc), [C](gcode/FP-31_C.ngc) |
| [FP-32](setup_sheets/FP-32.md) Punch holder | 1 | 304; 304 rod 3/8 in. (M29) | lathe | 2 lathe | 3.2 | 1.8 (1.7 to 2.8) | fab | [A1](gcode/FP-32_A1.ngc), [A2](gcode/FP-32_A2.ngc) |
| [FP-34](setup_sheets/FP-34.md) Load-cell bracket | 1 | 6061; 6061 bar 1/2 x 3/4 in. (M12) | mill | 2 mill | 1.9 | 3.5 (1.6 to 6.8) | fab | [A](gcode/FP-34_A.ngc), [B](gcode/FP-34_B.ngc) |
| [FP-35](setup_sheets/FP-35.md) Laser sensor bracket | 1 | 6061; 6061 bar 2-1/2 x 3 in. (M12) | mill | 5 mill | 32.4 | 8.1 (3.2 to 15.6) | fab | [A](gcode/FP-35_A.ngc), [B](gcode/FP-35_B.ngc), [C](gcode/FP-35_C.ngc), [D](gcode/FP-35_D.ngc), [E](gcode/FP-35_E.ngc) |
| [FP-36](setup_sheets/FP-36.md) Camera bracket | 1 | 6061; 6061 bar 2 x 3 in. (M12) | mill | 3 mill | 10.9 | 5.1 (2.1 to 9.7) | fab | [A](gcode/FP-36_A.ngc), [B](gcode/FP-36_B.ngc), [C](gcode/FP-36_C.ngc) |
| [FP-37](setup_sheets/FP-37.md) Lens clamp | 1 | 6061; 6061 bar 1-1/2 x 3 in. (M12) | mill | 4 mill | 8.5 | 6.4 (2.4 to 12.4) | fab | [A](gcode/FP-37_A.ngc), [B](gcode/FP-37_B.ngc), [C](gcode/FP-37_C.ngc), [D](gcode/FP-37_D.ngc) |
| [FP-38](setup_sheets/FP-38.md) Backlight cradle | 1 | 6061; 6061 bar 1-1/4 x 2-1/2 in. (M12) | mill | 4 mill | 10.8 | 6.4 (2.5 to 12.5) | fab | [A](gcode/FP-38_A.ngc), [B](gcode/FP-38_B.ngc), [C](gcode/FP-38_C.ngc), [D](gcode/FP-38_D.ngc) |
| [FP-39](setup_sheets/FP-39.md) Backlight cap | 1 | 6061; 6061 bar 1-1/4 x 2 in. (M12) | mill | 3 mill | 4.9 | 4.9 (2.0 to 9.6) | fab | [A](gcode/FP-39_A.ngc), [B](gcode/FP-39_B.ngc), [C](gcode/FP-39_C.ngc) |
| [FP-40](setup_sheets/FP-40.md) Specimen riser | 1 | 6061; 6061 bar 2 x 2-1/2 in. (M12) | mill | 2 mill | 3.0 | 3.6 (1.7 to 6.9) | fab | [A](gcode/FP-40_A.ngc), [B](gcode/FP-40_B.ngc) |
| [FP-41](setup_sheets/FP-41.md) Specimen carrier disc | 2 | 304; 304 round bar 1-1/8 in. (M29) | lathe | 2 lathe | 3.8 | 2.1 (2.0 to 3.1) | fab | [A1](gcode/FP-41_A1.ngc), [A2](gcode/FP-41_A2.ngc) |
| [FP-42](setup_sheets/FP-42.md) Bend fixture | 1 | 6061; 6061 bar 3/8 x 3/4 in. (M12) | mill | 2 mill | 0.8 | 3.5 (1.6 to 5.0) | fab | [A](gcode/FP-42_A.ngc), [B](gcode/FP-42_B.ngc) |
| [FP-43](setup_sheets/FP-43.md) Probe spider | 1 | 304; 304 round bar 1-1/2 in. (M29) | lathe+mill | 2 lathe + 1 mill | 14.1 | 4.9 (2.2 to 6.7) | fab | [A1](gcode/FP-43_A1.ngc), [A2](gcode/FP-43_A2.ngc), [B](gcode/FP-43_B.ngc) |
| [FP-45](setup_sheets/FP-45.md) Probe heat shield | 1 | ceramic; machinable ceramic rod 2 in. (M31) | lathe | 2 lathe + 1 mill | 24.9 | 5.1 (2.4 to 7.0) | fab | [A1](gcode/FP-45_A1.ngc), [A2](gcode/FP-45_A2.ngc), [B](gcode/FP-45_B.ngc) |
| [FP-46](setup_sheets/FP-46.md) Substrate post | 1 | ceramic; machinable ceramic bar (M31) | mill | 2 mill | 20.1 | 3.8 (1.9 to 5.4) | fab | [A](gcode/FP-46_A.ngc), [B](gcode/FP-46_B.ngc) |
| [FP-47](setup_sheets/FP-47.md) Reed clamp | 1 | ceramic; machinable ceramic bar (M31) | mill | 2 mill | 11.1 | 3.6 (1.8 to 5.2) | fab | [A](gcode/FP-47_A.ngc), [B](gcode/FP-47_B.ngc) |
| [FP-49](setup_sheets/FP-49.md) Cell hub | 1 | 304; 304 round bar 3/4 in. (M29) | lathe+mill | 2 lathe + 2 mill | 6.0 | 6.1 (2.4 to 11.9) | fab | [A1](gcode/FP-49_A1.ngc), [A2](gcode/FP-49_A2.ngc), [B](gcode/FP-49_B.ngc), [C](gcode/FP-49_C.ngc) |
| [FP-50](setup_sheets/FP-50.md) Cell plate | 1 | 304; 304 bar 1/2 x 1-1/2 in. (M29) | mill | 3 mill | 20.2 | 5.2 (2.3 to 9.9) | fab | [A](gcode/FP-50_A.ngc), [B](gcode/FP-50_B.ngc), [C](gcode/FP-50_C.ngc) |
| [FP-51](setup_sheets/FP-51.md) Push pad | 1 | 304; 304 round bar 1-1/2 in. (M29; the 28 mm square flange's corners reach 18.5 mm) | lathe+mill | 2 lathe + 1 mill | 56.0 | 5.5 (2.9 to 7.6) | fab | [A1](gcode/FP-51_A1.ngc), [A2](gcode/FP-51_A2.ngc), [B](gcode/FP-51_B.ngc) |
| [FP-52](setup_sheets/FP-52.md) Probe frame with split collar | 1 | 6061; 6061 bar 4 x 4-1/2 in. (M12) | mill | 4 mill | 417.7 | 15.2 (9.2 to 23.4) | fab | [A](gcode/FP-52_A.ngc), [B](gcode/FP-52_B.ngc), [C](gcode/FP-52_C.ngc), [D](gcode/FP-52_D.ngc) |
| [FP-53](setup_sheets/FP-53.md) Gripper finger (mirrored pair) | 6 | 6061; R3a McMaster 9008K46, 1-1/2 x 1-1/2 in. | mill | 4 mill | 3.0 | 8.4 (4.5 to 14.5) | R3 | [A](gcode/FP-53_A.ngc), [B](gcode/FP-53_B.ngc), [C](gcode/FP-53_C.ngc), [D](gcode/FP-53_D.ngc) |
| [FP-54](setup_sheets/FP-54.md) V-insert, PEEK | 6 | PEEK; R3b McMaster 9089K124 PEEK 1/2 x 1 in. | mill | 2 mill | 3.6 | 4.9 (3.1 to 6.5) | R3 | [A](gcode/FP-54_A.ngc), [B](gcode/FP-54_B.ngc) |
| [FP-58](setup_sheets/FP-58.md) Sample hotel plate | 1 | 6061; R9a McMaster 89155K29, 1/2 in. 18 x 18 in. | mill | 1 mill | 12.2 | 2.9 (1.5 to 3.7) | R9 | [A](gcode/FP-58_A.ngc) |
| [FP-59](setup_sheets/FP-59.md) Transport pod plate | 1 | 6061; R10a McMaster 89155K442, 1/2 in. 12 x 12 in. | mill | 1 mill | 6.3 | 2.8 (1.4 to 3.6) | R10 | [A](gcode/FP-59_A.ngc) |

All 39 pieces: 208 h expected (104 to 341 h). In the fab BOM (pieces no other line prices): 139 h (66 to 233 h), $3297 to $11663, plus FB3's 10 h of hand work (6 to 16 h).
<!-- /table:machined -->

"Cost in" says which BOM line carries the piece's machining. `fab` means [`bom-fab.csv`](bom-fab.csv)'s shop-hour lines
(FB1 growth, FB2 mechanical). Any other id is a subsystem line that already prices the piece as a made part. Those
pieces' hours are shown for comparison and are not added again. Hours are for the quantity shown, at $50/h, the rate in
design/growth/bom.csv X2 and design/mechanical/bom.csv XM1. FB1 to FB3 replace those two lines' guesses, which are now
marked `dropped`.

## Sheet, laser and router pieces (SendCutSend)

<!-- table:sheet -->
| Piece | Qty | Process | Material | Size (mm) | Upload file | BOM |
|---|---:|---|---|---|---|---|
| FP-11 Deck plate, left | 1 | laser | G71 6061-T651, 1/2 in. | 870 x 600 x 12.70 | [FP-11.dxf](sheet/FP-11.dxf) | G71 |
| FP-12 Deck plate, right | 1 | laser | G71a 6061-T651, 1/2 in. | 600 x 600 x 12.70 | [FP-12.dxf](sheet/FP-12.dxf) | G71a |
| FP-13 Shelf plate, left | 1 | laser | G72 6061-T651, 1/4 in. | 870 x 600 x 6.35 | [FP-13.dxf](sheet/FP-13.dxf) | G72 |
| FP-14 Shelf plate, right | 1 | laser | G72a 6061-T651, 1/4 in. | 600 x 600 x 6.35 | [FP-14.dxf](sheet/FP-14.dxf) | G72a |
| FP-15 Furnace platform | 1 | laser | G61 from G71's 1/2 in. stock | 338 x 378 x 12.70 | [FP-15.dxf](sheet/FP-15.dxf) | G61 |
| FP-18 Gas panel plate | 1 | laser | G73 6061-T651, 1/4 in. | 623 x 710 x 6.35 | [FP-18.dxf](sheet/FP-18.dxf) | G73 |
| FP-33 Punch flag | 1 | laser | 5052 sheet 0.080 in. (2.03 mm; the model's 2.0 mm, agent-proposed) | 40 x 12 x 2.00 | [FP-33.dxf](sheet/FP-33.dxf) | XM1 |
| FP-55 Wrist camera bracket | 1 | laser+bend | 5052-H32 1/8 in. | 46 x 49 x 33 | [FP-55.step](sheet/FP-55.step) | R5 |
| FP-56 Station fiducial plate | 8 | laser | 6061 1/8 in. | 70 x 54 | [FP-56.dxf](sheet/FP-56.dxf) | R6, R6a |
| FP-57 MiR VL-marker | 6 | laser+bend | 5052-H32 1/8 in. | 117 x 611 x 300 | [FP-57.step](sheet/FP-57.step) | R7, R7a |
| FP-60 Hotel and pod lids, polycarbonate | 2 | router | R9b polycarbonate 1/4 in. | 334 x 430 x 6.35 | [FP-60.dxf](sheet/FP-60.dxf) | R9b |
| FP-61 Battery tray, 14 ga steel | 1 | laser+bend | 14 ga (0.075 in.) mild steel | 140 x 157 x 86 | [FP-61.step](sheet/FP-61.step) | E828 |
<!-- /table:sheet -->

The plates' BOM lines (G71, G72, G73, G61) still buy plate from McMaster for cutting at BYU. SendCutSend's price
includes the material, so when its quote is in, switch those lines to SendCutSend; don't add it on top. Nothing has been
uploaded or quoted.

## Checks

- **Voxel gouge check** ([`sim.py`](sim.py), adapted from digital-alloy-lab's): every mill program cut in order on a
  voxel model of its stock (0.1 to 0.65 mm voxels). Reports the piece material removed (gouge), the stock left on the
  piece, and rapid moves through the piece, per operation. ![voxel check](img/sim-check.png)
- **Lathe check** ([`lathe.py`](lathe.py)): both ends' programs swept over the piece's half-section at 0.02 mm. Outside
  tools cut everything outside the lowest point the nose reaches; drills and boring bars cut everything inside the
  highest. ![lathe check](img/lathe-check.png)

<!-- table:checks -->
| Piece | Voxel check: gouge cm3 (deepest mm), left cm3, rapids through | Operations that cut the piece | Lathe check |
|---|---|---|---|
| FP-01 | 0.00 (0.1), 0.00, 0 | none | gouge 0.00/0.00 mm, left 0.00/0.29 mm |
| FP-02 | 0.00 (0.1), 0.00, 0 | none |  |
| FP-03 | 0.00 (0.5), 0.00, 2 | none |  |
| FP-04 | 0.01 (0.8), 0.00, 7 | none |  |
| FP-07 | 0.01 (1.2), 25.10, 0 | none |  |
| FP-16 | (no mill setup) | none | gouge 0.00/0.00 mm, left 0.00/0.00 mm |
| FP-19 | 0.00 (0.1), 0.04, 0 | none |  |
| FP-20 | 0.00 (0.0), 12.68, 0 | none |  |
| FP-21 | 4.36 (1.8), 0.17, 4 | A Step floor at z 3.18 from 46.54, 30 x 32 mm (1.77); A Drill Ø11.40 at 19.2 16.0, z 3.18 to -3.92 (0.22); B Step floor at z -43.37 from 0.00, 30 x 32 mm (1.81) |  |
| FP-22 | 0.00 (0.0), 13.09, 0 | none |  |
| FP-23 | 0.00 (0.2), 2.07, 0 | none |  |
| FP-24 | 0.00 (0.2), 11.82, 0 | none |  |
| FP-26 | 0.07 (1.4), 0.04, 12 | none | gouge 0.00/0.00 mm, left 30.08/1.50 mm |
| FP-27 | 0.01 (0.6), 0.00, 45 | none | gouge 0.00/0.00 mm, left 0.00/0.43 mm |
| FP-28 | 0.00 (0.5), 2.90, 1 | none |  |
| FP-30 | 0.00 (1.3), 3.94, 0 | none |  |
| FP-31 | 11.22 (5.7), 1.56, 308 | A Outside, adaptive, z 40.00 to 0.00 (10.02) |  |
| FP-32 | (no mill setup) | none | gouge 0.00/0.00 mm, left 0.05/0.20 mm |
| FP-34 | 0.10 (1.1), 1.84, 4 | B Step floor at z -1.00 from 0.00, 14 x 42 mm (0.06) |  |
| FP-35 | 4.39 (4.0), 27.92, 387 | A Step floor at z 10.00 from 66.80, 57 x 60 mm (2.14); A Outside, adaptive, z 74.80 to -0.00 (1.52) |  |
| FP-36 | 0.03 (0.9), 4.76, 1 | none |  |
| FP-37 | 2.10 (3.1), 12.58, 20 | C Drill Ø11.20 at 10.0 21.5, z 10.00 to 0.64 (0.77); C Drill Ø11.20 at 60.0 21.5, z 10.00 to 0.64 (0.77); C Drill Ø6.60 at 10.0 21.5, z 4.00 to -2.48 (0.28) and 2 more |  |
| FP-38 | 0.34 (2.0), 60.75, 6 | C Drill Ø11.20 at 10.0 -19.8, z 56.00 to 46.64 (0.12); C Drill Ø11.20 at 160.0 -19.8, z 56.00 to 46.64 (0.12) |  |
| FP-39 | 0.42 (1.6), 27.01, 24 | C Drill Ø7.40 at 90.5 -15.0, z 35.25 to -2.72 (0.18); C Drill Ø7.40 at 5.5 -15.0, z 35.25 to -2.72 (0.17) |  |
| FP-40 | 2.63 (12.4), 35.11, 16 | A Drill Ø6.60 at 60.0 10.0, z 8.00 to -2.48 (0.86); A Drill Ø6.60 at 10.0 10.0, z 8.00 to -2.48 (0.86); B Drill Ø11.20 at 10.0 -10.0, z -8.00 to -18.36 (0.41) and 1 more |  |
| FP-41 | (no mill setup) | none | gouge 0.00/0.00 mm, left 0.00/0.35 mm |
| FP-42 | 0.00 (0.0), 0.16, 0 | none |  |
| FP-43 | 0.00 (0.0), 0.00, 0 | none | gouge 0.00/0.00 mm, left 0.00/0.05 mm |
| FP-45 | 0.00 (0.0), 0.07, 0 | none | gouge 0.00/0.00 mm, left 0.00/0.00 mm |
| FP-46 | 0.00 (0.0), 0.29, 0 | none |  |
| FP-47 | 0.00 (0.1), 0.00, 0 | none |  |
| FP-49 | 0.00 (0.8), 0.09, 2 | none | gouge 0.00/0.00 mm, left 0.00/0.00 mm |
| FP-50 | 0.73 (3.1), 3.03, 368 | A Outside, adaptive, z 17.00 to 0.00 (0.65) |  |
| FP-51 | 0.00 (0.1), 0.00, 0 | none | gouge 0.00/0.00 mm, left 0.00/0.00 mm |
| FP-52 | 52.92 (10.6), 10.14, 13 | A Step floor at z 12.00 from 103.07, 90 x 228 mm (42.47); C Drill Ø7.40 at 207.6 -97.1, z 39.00 to 29.78 (0.12) |  |
| FP-53 | 1.51 (3.7), 7.13, 135 | A Outside, adaptive, z 0.00 to -26.00 (1.33) |  |
| FP-54 | 0.00 (0.0), 0.12, 0 | none |  |
| FP-58 | 0.00 (0.8), 0.84, 0 | none |  |
| FP-59 | 0.04 (0.9), 1.82, 0 | none |  |
<!-- /table:checks -->

## Design changes the CAM forced (proposed; the CAD owners decide)

<!-- list:changes -->
<!-- /list:changes -->

## How it was made, and how to run it again

```bash
# CadQuery venv (Python 3.12) with numpy, scipy, trimesh, matplotlib; FreeCAD 1.0.2 AppImage (freecadcmd)
/tmp/cadvenv/bin/python fab/extract.py                 # the five models' custom solids -> /tmp/cnt-fab/raw/
bash fab/run_cam.sh                                    # FreeCAD CAM, one process per piece -> gcode/, out/cam/
/tmp/cadvenv/bin/python fab/lathe.py                   # lathe programs and their check -> gcode/*_A1, _A2, out/lathe/
/tmp/cadvenv/bin/python fab/sim.py                     # voxel gouge check -> out/sim.json, img/sim-check.png
/tmp/cadvenv/bin/python fab/hours.py                   # shop hours -> out/hours.csv, bom-fab.csv, this README's tables
/tmp/cadvenv/bin/python fab/setup_sheets.py            # setup_sheets/<pid>.md
/tmp/cadvenv/bin/python fab/sheet_files.py             # sheet/<pid>.dxf | .step
python bom/rollup.py                                   # fold bom-fab.csv into bom/bom.csv and bom/cost.md
```

- [`cam.py`](cam.py) finds each piece's features from its B-rep. It orients the piece, picks setups (A from +Z or -Z,
  B flipped, then the sides any hole or floor needs) and works out a bar, plate or block stock. Per setup it programs:
  face; outline (Adaptive, outside); floors (a 3D Pocket for closed ones, MillFace for steps); holes (Helix above 13.2
  mm, peck drill at the tap or standard drill size below). Then it posts with `linuxcnc_post` and recounts each
  operation's time from the posted moves.
- [`tools.py`](tools.py) is the tool library (T1 to T10 plus drills made on first use), with feeds and speeds per
  material (6061 and 5052 at the table values; 304 at 0.3 of the rpm and 0.6 of the chip; PEEK 0.8; machinable ceramic
  0.25 and 0.3).
- [`lathe.py`](lathe.py) writes the turned pieces' programs, because FreeCAD 1.0 has no lathe operations. A1 is the
  first end from the bar and A2 the second end in soft jaws. Paths are the nose center (LinuxCNC tool orientation 9),
  in diameter mode, with constant surface speed capped at 3000 rpm and feed per rev. Small threads are tapped by hand
  at an M0 stop; large ones are single-point G33 passes.
- [`hours.py`](hours.py) uses digital-alloy-lab's allowances (in `tools.ALLOW`). CAM is 0.5 h + 0.6 h per mill setup +
  0.015 h per hole (+1 h if also turned) + 0.25 h per lathe op. Setups are 0.75 h (1.25 h over 200 mm), 0.5 h per lathe
  op, and 5 min per extra part. Machine time is the recount + 4.2 s per tool change + 12 s per tapped hole. Deburr is
  0.25 h (1 h on a sealing face). Low uses 0.7 h of CAM and 20 min setups. High uses 1.5 h setups, machine time × 1.3,
  and the CAM doubled on any piece a check flags.
- Programs post for LinuxCNC. The BYU shop's controls (likely Haas) need the post switched, or the header and tool
  lines edited: the moves are plain G0/G1/G2/G3 and G81/G83.
- Scratch files (exported solids, oriented STL, profiles, voxel masks) live in `/tmp/cnt-fab/` and are rebuilt by the
  commands above. The committed outputs are `gcode/`, `out/`, `setup_sheets/`, `sheet/` and `img/`.
