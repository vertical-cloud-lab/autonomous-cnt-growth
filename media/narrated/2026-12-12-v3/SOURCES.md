# Sources of every shot

Every beat's shot, in the order it first appears (`build_video.py`'s `SHOTS` table, as the final cut used it),
with the tag it carries on screen. Clip segments are in the clip's own seconds. Pings A and B's clips are the
lab's unlisted uploads (fetched by `fetch_clips.py`); ping C's close-up and figures are read from this repo; the
cards are made by `cards.py` and committed in [`out/cards/`](out/cards). The narration's facts are checked in
[`factcheck.md`](factcheck.md); the records each scene draws on are named under it in [`script.md`](script.md).

| Shot | Tag on screen | Source | Segment |
|---|---|---|---|
| `overview` | RENDER (cell CAD) | ping A `overview_cad` [91M_zJVZ8vA](https://youtu.be/91M_zJVZ8vA), rendered from 083a02a | 0 to end s |
| `s2_drive` | RENDER (cell CAD) | ping A `S2_cad` [7_H01WRINeQ](https://youtu.be/7_H01WRINeQ), rendered from 083a02a | 27.2 to 49.6 s |
| `c1` | RENDER of the growth cell CAD, cut away | ping C close-up `media/figures-v3/growth_closeup/out/closeup_1_coupon.mp4` | whole clip |
| `thermal_cut_950` | SIMULATED, CalculiX thermal model of the cell (run 1), not validated | ping C figure `media/figures-v3/out/thermal_cut_950.png`, built at 777b1c5 | still |
| `c2` | RENDER, CAD cut away; SIMULATED, thermal FEA | ping C close-up `media/figures-v3/growth_closeup/out/closeup_2_heatup.mp4` | whole clip |
| `offset` | SIMULATED, thermal FEA run 1 in 60/40 H₂/Ar, not validated | ping C figure `media/figures-v3/out/offset.png`, built at 7f201e5 | still |
| `c3` | RENDER; gas parcels illustrative; SIMULATED, CFD run 2 | ping C close-up `media/figures-v3/growth_closeup/out/closeup_3_gas.mp4` | whole clip |
| `preheat_residence` | SIMULATED, CFD of the preheat tube (run 2) | ping C figure `media/figures-v3/out/preheat_residence.png`, built at 745d7c6 | still |
| `preheat_methane` | SIMULATED, gas chemistry of the preheater (run 3), not validated | ping C figure `media/figures-v3/out/preheat_methane.png`, built at 2eedc2b | still |
| `c4` | RENDER; height drawn ×5; SIMULATED, illustrative model | ping C close-up `media/figures-v3/growth_closeup/out/closeup_4_growth.mp4` | whole clip |
| `md_activation` | SIMULATED, reactive MD on an Fe65 particle (run 8), trends only | ping C figure `media/figures-v3/out/md_activation.png`, built at 2eedc2b | still |
| `infiltration_limit` | SIMULATED, infiltration model calibrated on BYU data (run 7) | ping C figure `media/figures-v3/out/infiltration_limit.png`, built at 777b1c5 | still |
| `c5` | RENDER; height drawn ×5; SIMULATED, illustrative model | ping C close-up `media/figures-v3/growth_closeup/out/closeup_5_imaging.mp4` | whole clip |
| `insitu_height_error` | SIMULATED, camera frames of illustrative growth, not data | ping C figure `media/figures-v3/out/insitu_height_error.png`, built at 7f201e5 | still |
| `c6` | RENDER; height drawn ×5; SIMULATED, illustrative model | ping C close-up `media/figures-v3/growth_closeup/out/closeup_6_termination.mp4` | whole clip |
| `termination_discrimination` | SIMULATED, synthetic 40 min runs from each model (run 9) | ping C figure `media/figures-v3/out/termination_discrimination.png`, built at 40414da | still |
| `c7` | RENDER, CAD cut away; SIMULATED, thermal FEA | ping C close-up `media/figures-v3/growth_closeup/out/closeup_7_cooldown.mp4` | whole clip |
| `cooldown` | SIMULATED, thermal FEA run 1 in Ar, tail extrapolated, not validated | ping C figure `media/figures-v3/out/cooldown.png`, built at 7f201e5 | still |
| `c8` | RENDER (cell CAD) | ping A `S2_cad` [7_H01WRINeQ](https://youtu.be/7_H01WRINeQ), rendered from 083a02a | 2.2 to 11 s |
| `runs_per_day` | SIMULATED, sizing S8 and PR 42's cross-check T1, not validated | ping C figure `media/figures-v3/out/runs_per_day.png`, built at 7f201e5 | still |
| `c9` | RENDER of the at-line station CAD; SIMULATED vs. Lu 2012 data | ping C close-up `media/figures-v3/growth_closeup/out/closeup_9_indent.mp4` | whole clip |
| `indent_lu2012` | SIMULATED against published data (run 6, forest model) | ping C figure `media/figures-v3/out/indent_lu2012.png`, built at 7f201e5 | still |
| `s1_cad` | RENDER (cell CAD) | ping A `S1_cad` [bx2Gw0nLWCc](https://youtu.be/bx2Gw0nLWCc), rendered from 083a02a | 12.4 to 22 s, 33.4 to 39.4 s |
| `s1_mujoco` | SIMULATED (MuJoCo) | ping A `S1_mujoco` [9RyVLT_7mhc](https://youtu.be/9RyVLT_7mhc), rendered from 083a02a | 31 to end s |
| `s2_pick` | RENDER (cell CAD) | ping A `S2_cad` [7_H01WRINeQ](https://youtu.be/7_H01WRINeQ), rendered from 083a02a | 11.2 to 15 s, 24.6 to 28.6 s |
| `s2_place` | RENDER (cell CAD) | ping A `S2_cad` [7_H01WRINeQ](https://youtu.be/7_H01WRINeQ), rendered from 083a02a | 49.6 to 56 s, 63 to end s |
| `s2_mujoco` | SIMULATED (MuJoCo) | ping A `S2_mujoco` [o91TkiQ8OEA](https://youtu.be/o91TkiQ8OEA), rendered from 083a02a | 13.4 to 27.2 s |
| `s3_cad` | RENDER (cell CAD) | ping A `S3_cad` [23vcrfzbx-M](https://youtu.be/23vcrfzbx-M), rendered from 083a02a | 53.2 to end s |
| `dock_cad` | RENDER (cell CAD); then SIMULATED (MuJoCo) | ping A `dock_cad` [jo1m4t74Cc4](https://youtu.be/jo1m4t74Cc4), rendered from 083a02a | 0 to end s; then `dock_mujoco` ([U1FC4qTf4gE](https://youtu.be/U1FC4qTf4gE)) 0 to end s |
| `checks` | SIMULATED (MuJoCo); then SIMULATED (MuJoCo) | ping A `S3_mujoco` [lO0Qz2ncM4U](https://youtu.be/lO0Qz2ncM4U), rendered from 083a02a | 7.4 to 30.2 s; then `S4_mujoco` ([YX3vpsXdJuQ](https://youtu.be/YX3vpsXdJuQ)) 0 to end s |
| `rc_stands` | RENDER (build animation) | ping B `reaction-chamber` [AOsjXiKSUSM](https://youtu.be/AOsjXiKSUSM) | 3.62 to 15.8 s |
| `rc_stage` | RENDER (build animation) | ping B `reaction-chamber` [AOsjXiKSUSM](https://youtu.be/AOsjXiKSUSM) | 16 to 22.5 s, 26.62 to 30.3 s |
| `rc_gaskets` | RENDER (build animation) | ping B `reaction-chamber` [AOsjXiKSUSM](https://youtu.be/AOsjXiKSUSM) | 30.5 to 43 s |
| `rc_inlet` | RENDER (build animation) | ping B `reaction-chamber` [AOsjXiKSUSM](https://youtu.be/AOsjXiKSUSM) | 68.25 to 72.3 s, 79.88 to 84.04 s |
| `rc_coil` | RENDER (build animation) | ping B `reaction-chamber` [AOsjXiKSUSM](https://youtu.be/AOsjXiKSUSM) | 90.75 to 95.3 s |
| `rc_gate` | RENDER (build animation) | ping B `reaction-chamber` [AOsjXiKSUSM](https://youtu.be/AOsjXiKSUSM) | 111.75 to 118.8 s |
| `rc_furnace` | RENDER (build animation) | ping B `reaction-chamber` [AOsjXiKSUSM](https://youtu.be/AOsjXiKSUSM) | 127.25 to 133.92 s |
| `rc_gauges` | RENDER (build animation) | ping B `reaction-chamber` [AOsjXiKSUSM](https://youtu.be/AOsjXiKSUSM) | 141.88 to 144.92 s, 148.12 to 151.67 s |
| `rc_leak` | RENDER (build animation) | ping B `reaction-chamber` [AOsjXiKSUSM](https://youtu.be/AOsjXiKSUSM) | 164 to 180 s |
| `b_heater` | RENDER (build animation) | ping B `heater-stage` [m5BAo7h129o](https://youtu.be/m5BAo7h129o) | 32.25 to 38.55 s |
| `b_gas` | RENDER (build animation) | ping B `gas-panel` [JxT8Hp-TClY](https://youtu.be/JxT8Hp-TClY) | 22.25 to 29.04 s |
| `b_imaging` | RENDER (build animation) | ping B `imaging-mounts` [T_M5ktzHBHs](https://youtu.be/T_M5ktzHBHs) | 74.5 to 77.3 s, 101.12 to 105.54 s |
| `b_atline` | RENDER (build animation) | ping B `atline-indenter` [HEkVQgnQnOQ](https://youtu.be/HEkVQgnQnOQ) | 28.12 to 31.54 s, 39.75 to 43.04 s, 48.62 to 51.54 s |
| `b_probe` | RENDER (build animation) | ping B `insitu-probe` [IWeFVGq8k2Q](https://youtu.be/IWeFVGq8k2Q) | 38 to 43.92 s |
| `b_fixtures` | RENDER (build animation) | ping B `robot-fixtures` [jUmavhdoDDs](https://youtu.be/jUmavhdoDDs) | 27.88 to 32.17 s |
| `b_enclosures` | RENDER (build animation) | ping B `enclosures` [ZFN3FHg6gRA](https://youtu.be/ZFN3FHg6gRA) | 6.5 to 12.8 s |
| `gas_alarm` | SIMULATED, gas alarm injected into a run on simulated devices | ping C figure `media/figures-v3/out/gas_alarm.png`, built at 1bbf053 | still |
| `fpy_1` | SIMULATED run time; schedule assumed | `cards.py`: `out/cards/forests_per_year_1.png` | still |
| `fpy_2` | SIMULATED run time; schedule assumed | `cards.py`: `out/cards/forests_per_year_2.png` | still |
| `fpy_3` | SIMULATED run time; schedule assumed | `cards.py`: `out/cards/forests_per_year_3.png` | still |
| `fpy_4` | SIMULATED run time; schedule assumed | `cards.py`: `out/cards/forests_per_year_4.png` | still |
| `fpy_5` | SIMULATED run time; schedule assumed | `cards.py`: `out/cards/forests_per_year_5.png` | still |
| `fpy_6` | SIMULATED run time; schedule assumed | `cards.py`: `out/cards/forests_per_year_6.png` | still |
| `closed_loop_vs_grid` | SIMULATED, growth model fitted to published data; 16 campaigns each | ping C figure `media/figures-v3/out/closed_loop_vs_grid.png`, built at 64bc9a6 | still |
| `mlip_ranking` | SIMULATED, benchmark of the potentials (run 11) | ping C figure `media/figures-v3/out/mlip_ranking.png`, built at 777b1c5 | still |
| `gpu_hours` | REAL, Slurm records of run 11's prod1 round on BYU's ORC, 2026-12-12 | ping C figure `media/figures-v3/out/gpu_hours.png`, built at 7f201e5 | still |
| `fidelity` | REAL, check results: check_fidelity.py, PR 57 and PR 62 | ping C figure `media/figures-v3/out/fidelity.png`, built at 1bbf053 | still |
| `modules` | REAL, BOM prices and estimates, bom/cost.md (2026-12-10) | ping C figure `media/figures-v3/out/modules.png`, built at 7f201e5 | still |
| `request` | REAL, bom/cost.md (2026-12-10), placeholder personnel rates | ping C figure `media/figures-v3/out/request.png`, built at 7f201e5 | still |
| `used` | REAL, asking prices read 2026-12-11, used-market search (PR 54) | ping C figure `media/figures-v3/out/used.png`, built at 7f201e5 | still |
| `q1` | OPEN QUESTION; REAL counts | `cards.py`: `out/cards/q1.png` | still |
| `q2` | OPEN QUESTION; SIMULATED run time, schedule assumed | `cards.py`: `out/cards/q2.png` | still |
| `q3` | OPEN QUESTION; RENDER frames of ping B's indenter clip | `cards.py`: `out/cards/q3.png` | still |
| `q4` | OPEN QUESTION; RENDER to scale (IF-01) | `cards.py`: `out/cards/q4.png` | still |
| `q5` | OPEN QUESTION | `cards.py`: `out/cards/q5.png` | still |
| `q6` | OPEN QUESTION; facility/requirements.md | `cards.py`: `out/cards/q6.png` | still |
| `feedback` | EXAMPLE of a comment | `cards.py`: `out/cards/feedback.png` | still |
