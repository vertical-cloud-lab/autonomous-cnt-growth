# Sources of the clip

| File | Tag | What it shows | Made by |
|---|---|---|---|
| `transient_c.mp4` | Simulation (silent, 46.5 s at 24 fps) | a cold carrier heating in the hot zone after loading, animated from the two-way run `tc_load_center` (10 s for 480 s simulated: the coupon's temperature next to a section through the tube, sled, carrier and coupon, gray by temperature), then the figures `tc_stress.png`, `tc_switch.png`, `tc_full_run_center_w0.png`, `tc_cycle.png`, `kinetics_link_test.png`, `flats_transmission.png`, `profile_spread.png`, 5 s each with 0.5 s fades | `clip_tc.py` (ffmpeg, libx264) |
| `transient_c_sheet.jpg` | Simulation (contact sheet) | the first, middle and last animation frames and the figures | `clip_tc.py` |
| `flicker.json` | check | `media/narrated/2026-12-13-v4/check_flicker.py` on the clip: 0 A-B-A events | v4's script |

Each figure's own JSON in `../figures/` and the forks' `out/figures/` lists its inputs and numbers. `transient_c.json` records the frame checks (pass) and the upload: https://www.youtube.com/watch?v=gx0KFKlokAk (unlisted, a preliminary cut; it replaces AWIqF3vjSi0 and Iwy8y_ToRPw).
