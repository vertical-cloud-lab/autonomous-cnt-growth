# Sources of every shot

Each beat's shot, in the order it first appears, from `build_video.py`'s `SHOTS` table. Clip segments are in
the clip's own seconds. This folder was started from `claude/video-v3` at 783c5b0; figures and close-up clips
are read from the repo at the commit that builds the video. The narration's facts are checked in
[`factcheck.md`](factcheck.md); the records each scene draws on are named under it in [`script.md`](script.md)
(decisions DEC-524, DEC-711 to DEC-715; `docs/overview.md` section 8; `design/robotics/cell/out/checks.md`;
`design/build-animations/`; `design/growth/build/ASSEMBLY.md`; `bom/cost.md`; NSF 27-500).

| Shot | Source | Segment or build |
|---|---|---|
| `overview` | ping A clip `overview_cad`, [91M_zJVZ8vA](https://youtu.be/91M_zJVZ8vA), rendered from 083a02a | 0 to end s |
| `s2_drive` | ping A clip `S2_cad`, [7_H01WRINeQ](https://youtu.be/7_H01WRINeQ), rendered from 083a02a | 27.2 to 49.6 s |
| `c1` | `media/figures-v3/growth_closeup/out/closeup_1_coupon.mp4` | ping C's close-up phase (`growth_closeup/out/closeup.json`), whole clip |
| `thermal_cut_950` | `media/figures-v3/out/thermal_cut_950.png` | built at 777b1c5; tag: SIMULATED, CalculiX thermal model of the cell (run 1), not validated |
| `c2` | `media/figures-v3/growth_closeup/out/closeup_2_heatup.mp4` | ping C's close-up phase (`growth_closeup/out/closeup.json`), whole clip |
| `offset` | `media/figures-v3/out/offset.png` | built at 7f201e5; tag: SIMULATED, thermal FEA run 1 in 60/40 H₂/Ar, not validated |
| `c3` | `media/figures-v3/growth_closeup/out/closeup_3_gas.mp4` | ping C's close-up phase (`growth_closeup/out/closeup.json`), whole clip |
| `preheat_residence` | `media/figures-v3/out/preheat_residence.png` | built at 745d7c6; tag: SIMULATED, CFD of the preheat tube (run 2) |
| `preheat_methane` | `media/figures-v3/out/preheat_methane.png` | built at 2eedc2b; tag: SIMULATED, gas chemistry of the preheater (run 3), not validated |
| `c4` | `media/figures-v3/growth_closeup/out/closeup_4_growth.mp4` | ping C's close-up phase (`growth_closeup/out/closeup.json`), whole clip |
| `md_activation` | `media/figures-v3/out/md_activation.png` | built at 2eedc2b; tag: SIMULATED, reactive MD on an Fe65 particle (run 8), trends only |
| `infiltration_limit` | `media/figures-v3/out/infiltration_limit.png` | built at 777b1c5; tag: SIMULATED, infiltration model calibrated on BYU data (run 7) |
| `c5` | `media/figures-v3/growth_closeup/out/closeup_5_imaging.mp4` | ping C's close-up phase (`growth_closeup/out/closeup.json`), whole clip |
| `insitu_height_error` | `media/figures-v3/out/insitu_height_error.png` | built at 7f201e5; tag: SIMULATED, camera frames of illustrative growth, not data |
| `c6` | `media/figures-v3/growth_closeup/out/closeup_6_termination.mp4` | ping C's close-up phase (`growth_closeup/out/closeup.json`), whole clip |
| `termination_discrimination` | `media/figures-v3/out/termination_discrimination.png` | built at 40414da; tag: SIMULATED, synthetic 40 min runs from each model (run 9) |
| `c7` | `media/figures-v3/growth_closeup/out/closeup_7_cooldown.mp4` | ping C's close-up phase (`growth_closeup/out/closeup.json`), whole clip |
| `cooldown` | `media/figures-v3/out/cooldown.png` | built at 7f201e5; tag: SIMULATED, thermal FEA run 1 in Ar, tail extrapolated, not validated |
| `c8` | `media/figures-v3/growth_closeup/out/closeup_8_pickup.mp4` | ping C's close-up phase (`growth_closeup/out/closeup.json`), whole clip |
| `runs_per_day` | `media/figures-v3/out/runs_per_day.png` | built at 7f201e5; tag: SIMULATED, sizing S8 and PR 42's cross-check T1, not validated |
| `c9` | `media/figures-v3/growth_closeup/out/closeup_9_indent.mp4` | ping C's close-up phase (`growth_closeup/out/closeup.json`), whole clip |
| `indent_lu2012` | `media/figures-v3/out/indent_lu2012.png` | built at 7f201e5; tag: SIMULATED against published data (run 6, forest model) |
| `s1_cad` | ping A clip `S1_cad`, [bx2Gw0nLWCc](https://youtu.be/bx2Gw0nLWCc), rendered from 083a02a | 12.4 to 22 s, 33.4 to 39.4 s |
| `s1_mujoco` | ping A clip `S1_mujoco`, [9RyVLT_7mhc](https://youtu.be/9RyVLT_7mhc), rendered from 083a02a | 31 to end s |
| `s2_pick` | ping A clip `S2_cad`, [7_H01WRINeQ](https://youtu.be/7_H01WRINeQ), rendered from 083a02a | 11.2 to 15 s, 24.6 to 28.6 s |
| `s2_place` | ping A clip `S2_cad`, [7_H01WRINeQ](https://youtu.be/7_H01WRINeQ), rendered from 083a02a | 49.6 to 56 s, 63 to end s |
| `s2_mujoco` | ping A clip `S2_mujoco`, [o91TkiQ8OEA](https://youtu.be/o91TkiQ8OEA), rendered from 083a02a | 13.4 to 27.2 s |
| `s3_cad` | ping A clip `S3_cad`, [23vcrfzbx-M](https://youtu.be/23vcrfzbx-M), rendered from 083a02a | 53.2 to end s |
| `dock_cad` | ping A clip `dock_cad`, [jo1m4t74Cc4](https://youtu.be/jo1m4t74Cc4), rendered from 083a02a | 0 to end s; then `dock_mujoco` ([U1FC4qTf4gE](https://youtu.be/U1FC4qTf4gE)) 0 to end s |
| `checks` | ping A clip `S3_mujoco`, [lO0Qz2ncM4U](https://youtu.be/lO0Qz2ncM4U), rendered from 083a02a | 7.4 to 30.2 s; then `S4_mujoco` ([YX3vpsXdJuQ](https://youtu.be/YX3vpsXdJuQ)) 0 to end s |
| `rc_stands` | ping B clip `reaction-chamber`, [AOsjXiKSUSM](https://youtu.be/AOsjXiKSUSM) | 3.62 to 15.8 s |
| `rc_stage` | ping B clip `reaction-chamber`, [AOsjXiKSUSM](https://youtu.be/AOsjXiKSUSM) | 16 to 22.5 s, 26.62 to 30.3 s |
| `rc_gaskets` | ping B clip `reaction-chamber`, [AOsjXiKSUSM](https://youtu.be/AOsjXiKSUSM) | 30.5 to 43 s |
| `rc_inlet` | ping B clip `reaction-chamber`, [AOsjXiKSUSM](https://youtu.be/AOsjXiKSUSM) | 68.25 to 72.3 s, 79.88 to 84.04 s |
| `rc_coil` | ping B clip `reaction-chamber`, [AOsjXiKSUSM](https://youtu.be/AOsjXiKSUSM) | 90.75 to 95.3 s |
| `rc_gate` | ping B clip `reaction-chamber`, [AOsjXiKSUSM](https://youtu.be/AOsjXiKSUSM) | 111.75 to 118.8 s |
| `rc_furnace` | ping B clip `reaction-chamber`, [AOsjXiKSUSM](https://youtu.be/AOsjXiKSUSM) | 127.25 to 133.92 s |
| `rc_gauges` | ping B clip `reaction-chamber`, [AOsjXiKSUSM](https://youtu.be/AOsjXiKSUSM) | 141.88 to 144.92 s, 148.12 to 151.67 s |
| `rc_leak` | ping B clip `reaction-chamber`, [AOsjXiKSUSM](https://youtu.be/AOsjXiKSUSM) | 164 to 180 s |
| `b_heater` | ping B clip `heater-stage`, [m5BAo7h129o](https://youtu.be/m5BAo7h129o) | 32.25 to 38.55 s |
| `b_gas` | ping B clip `gas-panel`, [JxT8Hp-TClY](https://youtu.be/JxT8Hp-TClY) | 22.25 to 29.04 s |
| `b_imaging` | ping B clip `imaging-mounts`, [T_M5ktzHBHs](https://youtu.be/T_M5ktzHBHs) | 74.5 to 77.3 s, 101.12 to 105.54 s |
| `b_atline` | ping B clip `atline-indenter`, [HEkVQgnQnOQ](https://youtu.be/HEkVQgnQnOQ) | 28.12 to 31.54 s, 39.75 to 43.04 s, 48.62 to 51.54 s |
| `b_probe` | ping B clip `insitu-probe`, [IWeFVGq8k2Q](https://youtu.be/IWeFVGq8k2Q) | 38 to 43.92 s |
| `b_fixtures` | ping B clip `robot-fixtures`, [jUmavhdoDDs](https://youtu.be/jUmavhdoDDs) | 27.88 to 32.17 s |
| `b_enclosures` | ping B clip `enclosures`, [ZFN3FHg6gRA](https://youtu.be/ZFN3FHg6gRA) | 6.5 to 12.8 s |
| `gas_alarm` | `media/figures-v3/out/gas_alarm.png` | built at 1bbf053; tag: SIMULATED, gas alarm injected into a run on simulated devices |
| `forests_per_year` | `cards.py` card `forests_per_year` | made from this folder; see README |
| `closed_loop_vs_grid` | `media/figures-v3/out/closed_loop_vs_grid.png` | built at 64bc9a6; tag: SIMULATED, growth model fitted to published data; 16 campaigns each |
| `mlip_ranking` | `media/figures-v3/out/mlip_ranking.png` | built at 777b1c5; tag: SIMULATED, benchmark of the potentials (run 11) |
| `gpu_hours` | `media/figures-v3/out/gpu_hours.png` | built at 7f201e5; tag: REAL, Slurm records of run 11's prod1 round on BYU's ORC, 2026-12-12 |
| `fidelity` | `media/figures-v3/out/fidelity.png` | built at 1bbf053; tag: REAL, check results: check_fidelity.py, PR 57 and PR 62 |
| `modules` | `media/figures-v3/out/modules.png` | built at 7f201e5; tag: REAL, BOM prices and estimates, bom/cost.md (2026-12-10) |
| `request` | `media/figures-v3/out/request.png` | built at 7f201e5; tag: REAL, bom/cost.md (2026-12-10), placeholder personnel rates |
| `used` | `media/figures-v3/out/used.png` | built at 7f201e5; tag: REAL, asking prices read 2026-12-11, used-market search (PR 54) |
| `q1` | `cards.py` card `q1` | made from this folder; see README |
| `q2` | `cards.py` card `q2` | made from this folder; see README |
| `q3` | `cards.py` card `q3` | made from this folder; see README |
| `q4` | `cards.py` card `q4` | made from this folder; see README |
| `q5` | `cards.py` card `q5` | made from this folder; see README |
| `q6` | `cards.py` card `q6` | made from this folder; see README |
| `feedback` | `cards.py` card `feedback` | made from this folder; see README |
