# Figures v3: the narrated video's figures, replotted, and a close-up of one growth run

PR 70, ping C. Sterling found the narrated status video ([`media/narrated/2026-12-12/`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/tree/41e91ec/media/narrated/2026-12-12),
PR 65) hard to follow: many figures, hard to connect to what happens in the instrument, odd cropping and vague
wording. This folder has two parts:

1. **Every data figure in that video, replotted from its source data** under the doumont-figures skill's rules
   ([`.claude/skills/doumont-figures/SKILL.md`](../../.claude/skills/doumont-figures/SKILL.md)), with every number
   recounted from its source. 21 old figures become 20 replots (the run's contact sheet and still become one).
2. **A close-up animation of one growth run** in nine phases (coupon on the heater, heat-up, gas on, growth,
   height imaging, termination, cool-down, robot pickup, at-line indentation). Each phase sits beside the plot
   about it, and that plot draws itself in step with the render. The tools in view are named on screen.

CAD renders and build clips are pings A and B's work and are not here.

## The rules every figure passes

[`style.py`](style.py) holds the house style and the checks; `save()` refuses to write a figure that fails them.

- 1920 × 1080 px; title 64 px, every other text at least 48 px; nothing within 40 px of the edge; no two texts
  overlapping. Whole figures: nothing is cropped to fit the video.
- The title is the figure's one message, as a sentence of 5 to 19 words with its numbers.
- Direct labels, no legend boxes. Gray for context, one blue for the message (a second color only where a
  figure needs it).
- Requirements are labeled reference lines (REQ-302: 1 s, REQ-310: 45 min, REQ-401: 2 µm).
- SI units and symbols: °C, µm, MPa, sccm, eV.
- A tag at the bottom left says what the figure is: REAL (measured or counted), RENDER (CAD) or SIMULATED, and
  from which run.
- Plain wording: a number and what it is compared with, not "near the edge of tolerance".

Each figure writes `out/<name>.json` beside its PNG with its sources (path at commit), every number it shows,
notes, the old figure it replaces, the video scene and the results of the checks. Sources are read at pinned
commits ([`sources.py`](sources.py)): main at 604c598, PR 42's simulation wave at 299882d, PR 65 at 41e91ec and
PR 46 at 5922f58. The old figures the video used are byte-identical at those commits.

## Before and after

Scene numbers are the narrated video's ([`script.md`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/41e91ec/media/narrated/2026-12-12/script.md)).
"Pair" is the old figure beside the new one ([`compare.py`](compare.py) builds them from `before/` and `out/`).
PR 65 drew nine of its charts with [`charts.py`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/41e91ec/media/narrated/2026-12-12/charts.py)
while building the video and never committed them; `before/` holds copies made by running that script unchanged.

| Scene | Replot (message as its title) | Old figure | Pair | What the recount found |
|---|---|---|---|---|
| 2 | [`baseline_run`](out/baseline_run.png): One simulated run takes 125 min from load to indent; growth is 15 min of it | [baseline-still](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/09c3963/control/viz/out/baseline-still.png), [baseline-contact](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/09c3963/control/viz/out/baseline-contact.png) | [pair](compare/baseline_run.jpg) | 125.1 min: load and checks 0.4, purge 10.0, heat 39.4 (with a 1.45 min hold), H₂ 5.0, growth 15.0, cool to 50 °C 48.6, then unload, weigh, indent and store 6.7. The indent starts 49.5 min after the gas goes off; the narration says "minutes later". |
| 5 | [`insitu_height_error`](out/insitu_height_error.png): Heights read from the camera are off by 0.9 µm (1σ); REQ-401 allows 2 µm | [growth_sim.mp4](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/09c3963/design/in-situ/cad/out/growth_sim.mp4), bottom-right panel | [pair](compare/insitu_height_error.jpg) | RMS error 0.88 µm over 170 frames, 165 within 2 µm, worst 2.44 µm. The old panel clipped readings below 0 to 0. Growth curves are illustrative, not data. |
| 8 | [`gas_alarm`](out/gas_alarm.png): The safety relay cuts gas and heat at the alarm; the control software follows within 1 s | [gas-alarm-still](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/09c3963/control/viz/out/gas-alarm-still.png) | [pair](compare/gas_alarm.jpg) | C₂H₄ below 1 sccm 3 s after the trip and H₂ below 2 sccm at 4 s; the furnace falls 0.79 °C/s. The code calls the part the safety relay; the narration says "safety controller". |
| 9 | [`thermal_cut_950`](out/thermal_cut_950.png): Of the 171 °C between thermocouple and coupon, 139 °C falls across a 1.35 mm gas gap | [cut_h2ar60_950_bare](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/7820f96/simulation/thermal-fea/out/figures/cut_h2ar60_950_bare.png) | [pair](compare/thermal_cut_950.jpg) | The CalculiX case was re-run from 299882d (the field files are not committed): byte-identical output. The carrier's underside is 805.6 °C in the field; the thermal README says 809 °C. |
| 9 | [`offset`](out/offset.png): The substrate runs 63 to 171 °C below the heater thermocouple, more at higher set points | charts.py `offset` | [pair](compare/offset.jpg) | 63.4, 111.9 and 171.4 °C at set points of 550, 750 and 950 °C. Matches. |
| 9 | [`preheat_residence`](out/preheat_residence.png): At 1200 sccm the gas spends 0.66 s near 750 °C; 1 s needs about 840 sccm or less | charts.py `residence` | [pair](compare/preheat_residence.jpg) | 4.63, 1.48, 0.78 and 0.66 s at 200, 600, 1050 and 1200 sccm; 1 s at 841 sccm or less. The old chart's third bar (649 sccm, 1.6 s) is a different measure (heated-zone time, scaled from another analysis), so it is left out. By this chart's measure 649 sccm gives about 1.35 s (interpolated). |
| 9 | [`preheat_methane`](out/preheat_methane.png): Set to 744 to 792 °C, the preheater makes the methane levels Plata measured in growth runs | [dose_vs_preheat](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/7820f96/simulation/gas-chemistry/out/figures/dose_vs_preheat.png) | [pair](compare/preheat_methane.jpg) | 744 to 792 °C with the CRECK mechanism, 785 to 837 °C with the two others. The narration's "770 to 810 degrees" is a different comparison (BYU's 750 °C hot-wall furnace, 768 to 809 °C), which this figure does not show. |
| 10 | [`cooldown`](out/cooldown.png): A 45 min run leaves 17 min to cool, so the robot must pick at 129 °C | charts.py `cooldown` | [pair](compare/cooldown.jpg) | 778.6 °C at heater off, 77.8 °C at 30 min (end of the simulation), then a fitted tail (time constant 19.9 min). 45 min less the rest of the cycle leaves 17.2 min, at 129 °C. |
| 10, 20 | [`runs_per_day`](out/runs_per_day.png): A run takes 52 to 71 min: 20 to 28 runs a day, not 41 | charts.py `runs_per_day` | [pair](compare/runs_per_day.jpg) | 35, 41.9, 51.8 and 71.4 min a run give 41, 34, 28 and 20 runs a day. The old chart drew REQ-310 at 32 runs a day (1440 / 45); REQ-310 asks for 45 min a run, which its own text says allows 25 or more a day, so the line is now in minutes. |
| 11 | [`indent_lu2012`](out/indent_lu2012.png): Fitted only to compression, the model predicts 0.58 MPa under the punch; Lu 2012 measured 0.50 to 0.60 | [indent_lu2012](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/7820f96/simulation/forest-mechanics/figures/indent_lu2012.png) | [pair](compare/indent_lu2012.jpg) | 0.579 MPa at a depth of 0.10 punch diameters; the six variants give 0.50 to 0.62 MPa. Matches. |
| 11 | [`infiltration_limit`](out/infiltration_limit.png): With the preheater off, 2 mm forests fill evenly to 882 °C; hot-wall furnaces, to 755 °C | [fig_fill_map](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/7820f96/simulation/infiltration/out/fig_fill_map.png) | [pair](compare/infiltration_limit.jpg) | 882 °C (811 to 915 °C over the tortuosity range BYU's two measurements span); 856 °C with the preheater on; 755 °C hot-wall. |
| 12 | [`md_activation`](out/md_activation.png): The hardest step in the atom-scale simulation needs 0.32 eV; forest growth needs 1.0 to 2.8 eV | [fig_arrhenius](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/7820f96/simulation/md/runner/out/fig_arrhenius.png) | [pair](compare/md_activation.jpg) | −0.08 eV (C binds), 0.13 eV (C-H breaks), 0.32 eV (C loses its last H), against 1.0 to 2.8 eV measured for forest growth. The MD gas is about 100 bar, so only slopes compare. |
| 12 | [`termination_discrimination`](out/termination_discrimination.png): Height alone names the right stop mechanism in 33 of 48 runs; height plus mass, 48 of 48 | [discrimination](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/7820f96/simulation/mesoscale/out/termination/discrimination.png) | [pair](compare/termination_discrimination.jpg) | Height alone gets 0 of 8 for "tubes die off, then all stop" (it calls them all "slow, then all stop"). The rows marked "both" score 8 of 8 either way (the gray dot is under the blue one). |
| 12 | [`mlip_ranking`](out/mlip_ranking.png): Of 18 machine-learned potentials, the best has a typical error 1.1 times the tolerance; the pick, 1.3 | [benchmark_heatmap](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/7820f96/simulation/mlip/results/benchmark_heatmap.png) | [pair](compare/mlip_ranking.jpg) | Replaces the narration's "near the edge of tolerance". The best (7net-mf-ompa-omat) skipped the four hydrocarbon tests; grace-2l-omat was picked for its C-C breaking barrier on iron (1.32 eV against 1.25 eV from DFT). No newer scores in run 11's prod1 round. |
| 13 | [`fidelity`](out/fidelity.png): 32 of 113 bought parts now match the maker's CAD within every tolerance, up from 9 | charts.py `fidelity` | [pair](compare/fidelity.jpg) | 113 parts, not 112: PR 62 added the MKS 248A. After the fixes, 32 pass every gate, 32 more miss only on documented exceptions (threads, knurls, lettering, file against drawing) and 49 miss. |
| 14 | [`modules`](out/modules.png): The robot cell is $133k to $214k, more than half of the $246k to $368k in parts | charts.py `modules` | [pair](compare/modules.jpg) | 319 BOM lines; the robot cell is 54 to 58 % of the parts. `bom/cost.md` is dated 2026-12-10; the old chart said 2026-12-11. |
| 14, 17 | [`request`](out/request.png): The science-case request is $0.74M to $1.07M, below NSF's $1.4M line | charts.py `request` | [pair](compare/request.jpg) | $0.735M to $1.075M with placeholder personnel rates. The $1.4M line is not a cap: NSF 27-500 allows $0.1M to $4M, and above $1.4M a proposal must also address regional or national impact and outside access. |
| 14 | [`used`](out/used.png): Used parts could save $16k to $22k, and $23k to $39k more if open questions allow | charts.py `used` | [pair](compare/used.jpg) | $16.5k to $21.6k over 15 lines; $22.9k to $39.2k over 10 more lines that need a check first (for example, whether the integrator will commission a used arm). |
| 15 | [`gpu_hours`](out/gpu_hours.png): Three finished jobs used 14 GPU-hours against 20 planned; the long runs continue | charts.py `gpu_hours` | [pair](compare/gpu_hours.jpg) | The old chart showed the plan only (210 GPU-hours). Used so far: j1a 8.3, j1x 4.2, j3 1.3, total 13.8 against 20 planned for those three. |
| 16 | [`closed_loop_vs_grid`](out/closed_loop_vs_grid.png): After 30 runs, the closed loop's recipe grows 76 % of the best height; the grid's, 42 % | [closed_loop](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/09c3963/simulation/growth-kinetics/out/closed_loop.png) | [pair](compare/closed_loop_vs_grid.jpg) | Medians of 16 campaigns on a growth model fitted to published data; the best is 23.0 µm at 796 °C. |

### For the next cut of the video (ping D)

What the narration says that the recount does not support, scene by scene:

- **Scene 2:** "Minutes later a station indents it": in the simulated run the indent starts 49.5 min after the gas
  goes off, most of it cooling to 50 °C.
- **Scene 8:** the code and the safety design call the hard-wired part the safety relay; the narration says
  "safety controller".
- **Scene 9:** "matches BYU's treatment at a preheater setting of 770 to 810 degrees" is a hot-wall comparison the
  figure does not show; the figure shows Plata's methane at 744 to 792 °C. "About 1.6 seconds" at BYU's current
  flow is a heated-zone time; the residence chart's measure gives about 1.35 s at 649 sccm.
- **Scene 12:** "the best sits near the edge of tolerance": say "the best has a typical error 1.1 times the
  tolerance, and the one picked, 1.3 times".
- **Scene 13:** 32 of 113 parts, not 112.
- **Scenes 14 and 17:** the $1.4M line is where NSF asks for more (regional or national impact), not a limit.

## The growth close-up

[`growth_closeup/closeup.py`](growth_closeup/closeup.py) renders the growth cell (the growth model's `build()`)
and the at-line station (the mechanical model's `build_atline()`) with PyVista, and draws each phase's plot with
the same style module. The whole run is [`closeup_all.mp4`](growth_closeup/out/closeup_all.mp4) (75 s, 1920 ×
1080, 25 fps); each phase is also its own clip, so a video can cut to it beside the figure about it.

![One frame from each of the nine phases](growth_closeup/out/contact_sheet.jpg)

| Phase | Clip | On screen, tools named | The plot beside it, drawing itself | Goes with |
|---|---|---|---|---|
| 1 | [`closeup_1_coupon`](growth_closeup/out/closeup_1_coupon.mp4), 6 s | Cutaway of the cell: Si coupon with catalyst, quartz carrier, HeatWave 1 in. heater, its thermocouple | (full-width render) | `thermal_cut_950` |
| 2 | [`closeup_2_heatup`](growth_closeup/out/closeup_2_heatup.mp4), 9 s | Heater glows as it ramps; heater and coupon temperatures on their labels | Heater and coupon temperature over 12 min: 950 °C reached at 9.3 min, coupon settles at 778 °C | `offset`, `thermal_cut_950` |
| 3 | [`closeup_3_gas`](growth_closeup/out/closeup_3_gas.mp4), 7 s | Gas streaks from the preheater over the coupon to the pump; C₂H₄ + H₂ from the Alicat MFCs | Time near 750 °C against flow; 0.66 s at 1200 sccm against REQ-302's 1 s | `preheat_residence`, `preheat_methane` |
| 4 | [`closeup_4_growth`](growth_closeup/out/closeup_4_growth.mp4), 10 s | Forest rises on the coupon (height drawn ×5); a magnified sketch of tubes growing from catalyst particles | Forest height over growth time, to about 1.2 mm at 5 min | `md_activation`, `closed_loop_vs_grid` |
| 5 | [`closeup_5_imaging`](growth_closeup/out/closeup_5_imaging.mp4), 8 s | Camera's view line through the viewport: Alvium camera, 0.5× telecentric lens, viewport | The same curve with a reading every 10 s, to 1.43 mm | `insitu_height_error`, `baseline_run` |
| 6 | [`closeup_6_termination`](growth_closeup/out/closeup_6_termination.mp4), 7 s | In the sketch, dead catalyst particles turn gray and their tubes lift off; gas off at 10 min | Growth slowing against the starting rate; gas off at 10 min at 1.51 mm | `termination_discrimination` |
| 7 | [`closeup_7_cooldown`](growth_closeup/out/closeup_7_cooldown.mp4), 9 s | Heater fades in an argon purge; coupon temperature on its label | Coupon temperature after the heater turns off; 129 °C at 17.2 min | `cooldown` |
| 8 | [`closeup_8_pickup`](growth_closeup/out/closeup_8_pickup.mp4), 9 s | Front of the cell cut away; the robot fork lifts the carrier out | Minutes per run against the pick temperature: 71, 52 and 45 min at 50, 100 and 129 °C, against REQ-310's 45 min | `runs_per_day`, `cooldown` |
| 9 | [`closeup_9_indent`](growth_closeup/out/closeup_9_indent.mp4), 10 s | At-line station: MTS25 stage, PAS005 piezo, GSO-100 load cell (1 N), alumina punch, forest, laser sensor; then close on the punch squashing the forest | Pressure under the punch against depth, rising to the Lu 2012 band (0.50 to 0.60 MPa) | `indent_lu2012` |

**What is real and what is not.** Every part is the CAD at the commit in `out/closeup.json`, rendered, not a
photo. Temperatures come from the thermal FEA (run 1, not validated) at the 950 °C set point, the case with a
simulated heat-up and cool-down. The residence is the CFD (run 2). The growth curve is the in-situ design's
illustrative model (8 µm/s at first, slowing with a 200 s time constant), not BYU data, and the forest is drawn
five times taller than it is. The gas streaks and the magnified sketch are illustrations, not the CFD field or a
model of the catalyst. The indent curve is the forest model against Lu 2012. The phases follow different
sources, so they do not share one recipe: the control software's simulated run (`baseline_run`) uses a 750 °C
recipe with 15 min of growth, while the close-up follows the thermal model's 950 °C case and the in-situ model's
10 min of growth.

**Something the animation shows that the design has not settled.** The robot lifts a 44 × 32 mm quartz carrier
with a 20 mm coupon out of the cell (phase 8), but the at-line station holds an 8 mm chip on a kinematic disc
(phase 9). Nothing yet moves a forest from one to the other; the robot-cell work (ping A) should decide whether
the carrier changes or a transfer step is added.

**Video:** the full close-up is on YouTube, unlisted, as `Tlc5su6YeC0` (https://youtu.be/Tlc5su6YeC0), uploaded 2026-12-12 from `closeup_all.mp4`.

## Rebuild

Python 3.12 venvs, as the cad-and-visualization skill sets them up.

```bash
export PIP_TIMEOUT=600 PIP_RETRIES=2
python3.12 -m venv /tmp/figvenv && /tmp/figvenv/bin/pip install matplotlib numpy pandas scipy pillow pyyaml
cd media/figures-v3
for f in figs/*.py; do /tmp/figvenv/bin/python "$f"; done   # each writes out/<name>.png and .json, or fails
/tmp/figvenv/bin/python compare.py                          # before/after pairs

# the close-up: CadQuery 2.8 + PyVista venv (/tmp/cadvenv), xvfb and ffmpeg from apt
cd growth_closeup
CNT_VENDOR_CAD=off xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python closeup.py --cache-only  # tessellate the CAD, about 2 min
CNT_VENDOR_CAD=off xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python closeup.py --stills      # 3 stills a phase
CNT_VENDOR_CAD=off xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python closeup.py --video --workers 4
```

The video takes about 30 min on the 4-vCPU runner (software OpenGL). `thermal_cut_950.py` plots from the cut
stored in `data/`; its docstring gives the commands that re-run the FEA and re-cut the field.
