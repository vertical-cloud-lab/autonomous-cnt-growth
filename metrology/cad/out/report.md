# Thickness station, rev A: checks

Written by [`station.py`](../station.py); concept sketch from envelopes (see the parameter sources in
`checks.json`). Units: mm.

| Check | Result | Detail |
|---|---|---|
| no interference (5 configurations, every pair) | pass | largest overlap 0.0000 mm3 |
| moving stack clears everything fixed over the full travel | pass | closest 13.5 mm (nest_pins to cover at carriage -22.3 mm, Z 20 mm); limit 5.0 mm |
| both beams clear at every measurement point | pass | 15 points x 2 beams, 2 mm clearance radius |
| nothing fixed in the robot's corridor at the load position | pass | 100 x 150 x 250 mm corridor; closest fixed part 5.8 mm away |
| stage travel covers the load position and every point | pass | carriage -85.8 to 7.0 mm used of -85.8 to 15.8 mm (8.8 mm spare) |
| Z travel covers the carrier stack's height spread | pass | needs 9.85 to 10.15 mm of 0 to 20 mm |
| thickness change inside the spot is below the Fe target | pass | 0.115 nm/mm x 0.25 mm (short axis along the wedge) = 0.029 nm; target 0.05 nm |
| enough points along the wedge | pass | 13 wedge points at 1.0 mm plus 2 bare-ledge points; REQ-251 asks for 5 |
| time per coupon including robot place and pick | pass | 65 s = place 15 + align 5 + 15 points 22.5 + travel 7.1 + pick 15; limit 180 s |
| station stays on its 300 x 600 mm breadboard | pass | x -150 to 150 mm, y -300 to 300 mm, height 207 mm |

| Part | Material | BOM | Moves |
|---|---|---|---|
| base_plate | 6061 (Thorlabs) | MTR6 | no |
| x_stage | Zaber X-LSM100A body (envelope) | MTR2 | no |
| x_carriage | X-LSM100A carriage (envelope) | MTR2 | yes |
| adapter | 6061 | MTR8 | yes |
| z_stage | Zaber X-VSR20A (envelope) | MTR3 | yes |
| nest | 6061 | MTR8 | yes |
| nest_pins | steel dowel pins | MTR8 | yes |
| carrier | fused quartz | (growth G30) | yes |
| coupon | Si | (substrate) | yes |
| catalyst_window | Al2O3 and Fe wedge (drawn 0.05 mm thick) | (substrate) | yes |
| head_source | Film Sense FS-8 arm (envelope) | MTR1 | no |
| post_source | 6061 | MTR7 | no |
| saddle_source | 6061 | MTR7 | no |
| head_detector | Film Sense FS-8 arm (envelope) | MTR1 | no |
| post_detector | 6061 | MTR7 | no |
| saddle_detector | 6061 | MTR7 | no |
| cover | black ABS | MTR9 | no |
