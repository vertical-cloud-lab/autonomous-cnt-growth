# v5 hand-off: reactor options C and B (issue 84, child 1)

For the v5 re-cut of the narrated status video. v4 is [Z0ajEvhfwhA](https://www.youtube.com/watch?v=Z0ajEvhfwhA)
(script and tools in [`media/narrated/2026-12-13-v4/`](../../../media/narrated/2026-12-13-v4/)). At 2:14 Rob wrote: "I'm
concerned about having a cold wall reactor for the carbon nanotube growth. … Cold wall reactors are pretty tricky
compared to hot wall furnaces." These clips show what the design work did with that:

- **Option C**, a hot-wall tube with a camera slot and a load lock, is proposed as the baseline.
- **Option B**, today's cell heated from both sides, is the challenger.
- The coupled heat-flow model compares both with today's cell.

The proposal is [DEC-340](../../../decisions/decisions.csv), agent-proposed. DEC-301 stays Rob's and Sterling's
to settle, so the narration should say "we propose", not "we chose".

Child 3 (`claude/v4-video-fixes`, `media/narrated/v5-handoff/`) has the preheater overlay for 2:21.89, including a
hot-wall version (`preheater_hotwall.mp4`) for when v5 presents option C. Child 2 (`claude/v4-mechanical-fixes`)
has the cell's mechanical fixes. Use their clips with these.

## The clips

Every clip is 1920 x 1080 at 24 frame/s (H.264, no sound). Each carries its own one-sentence title, direct labels
and the gray RENDER or SIMULATED tag in the bottom-left corner. Each is uploaded **unlisted** and committed in
[`cad/clips/`](cad/clips/) (v4's `build_video.py` reads repo-committed clips). [`clips.json`](clips.json) has the
same entries in v4's `clips.json` form.

Each clip passed v4's own [`check_frames.py`](../../../media/narrated/2026-12-13-v4/check_frames.py) (size, black or
blank frames, frozen stretches) and [`check_flicker.py`](../../../media/narrated/2026-12-13-v4/check_flicker.py) (no
A-B-A flicker). Both were run, unchanged, through child 3's `check_clips.py`; the results are in
[`clips-checks.json`](clips-checks.json).

<!-- clip table -->
| v4 time | v4 beat | How v5 uses it | Clip | YouTube, unlisted | Length | Spans to use (s) |
|---|---|---|---|---|---|---|
| 2:51.15 | after `rc_leak` (end of scene 4) | new scene, "Rob's concern: a hot-wall baseline", first beat (still) | [`c_overview.png`](cad/img/c_overview.png) | (a still: v5 reads it from the repo) | hold 6 to 8 s | all |
| 2:51.15 | same new scene | second beat | [`c_loading.mp4`](cad/clips/c_loading.mp4) | [DitwPIJWCU8](https://www.youtube.com/watch?v=DitwPIJWCU8) | 12.4 s | all |
| 2:51.15 | same new scene | third beat: the challenger | [`b_reveal.mp4`](cad/clips/b_reveal.mp4) | [8tLmiH2GeTw](https://www.youtube.com/watch?v=8tLmiH2GeTw) | 6.2 s | all |
| 6:15.31 to 6:33.63 | `coupon_sizes` | a beat right after it: the three layouts' coupons | [`heatflow_results.mp4`](cad/clips/heatflow_results.mp4) | [5A6dLe-ByV8](https://www.youtube.com/watch?v=5A6dLe-ByV8) | 20.0 s | 0 to 6.5 |
| 6:56.99 to 7:08.91 | `viewport_stress` | a beat right after it: the windows | same | same | | 13.5 to 20.0 |
| 7:17.51 to 7:30.83 | `chem_preheat` | a beat right after it: option C's gas history | same | same | | 7.0 to 13.0 |
| 8:05.94 to 8:14.51 | `c5` (the side viewport) | a beat right after it: option C's camera path | [`c_imaging.mp4`](cad/clips/c_imaging.mp4) | [QZWUZAPzYOc](https://www.youtube.com/watch?v=QZWUZAPzYOc) | 6.2 s | all |
| 8:50.11 to 9:04.61 | `c7` (cool-down, the 65 min run) | a beat right after it (still) | [`img/cycle_time.png`](img/cycle_time.png) | (a still) | hold 8 s | all |
| 18:01.35 to 18:08.72 | after `q11`, the last question card | a twelfth card, for Rob | [`img/q12_cold_wall.png`](img/q12_cold_wall.png) ([`card_q12.py`](card_q12.py), v4's own `Card` class and rules) | (a still) | hold 6 s or more | all |

The heat-flow clip shows its three figures alone for 6.5, 6.0 and 6.5 s, with 0.5 s fades between them. The
spans above skip the fades, and v5 uses them in v4's order (coupons, windows, gas), not the clip's. Option B keeps today's loading and imaging, so v4's robot shots (`s1_cad`, `s2_tray`) and side-viewport shot
(`c5`) still show it; only its second heater is new, in `b_reveal`. If DEC-301 settles on option C before v5 is cut, scene 4 (1:27.22 to 2:51.15, the cell's build) needs a
build animation of C, which does not exist yet (ping B's build animations, `design/build-animations/`, cover the
cell only).

## Narration for the new beats (a draft; plain words, about 12 to 25 words each)

The narrator never reads a title. Each line says what the picture shows and why it matters, and every number
comes from the file named. The lines pass `cringe-filter lint` (0.2.0, tutorial context: 0 findings).

| Beat | Draft line | Numbers from |
|---|---|---|
| `c_overview` | Rob warned that cold-wall reactors are hard to run well. So we now propose a hot-wall tube furnace, like his, as the baseline. | DEC-340 |
| `c_loading` | The robot sets the carrier on a quartz sled outside a load lock. Two magnetic arms draw it in and push it into the hot zone. | `cad/out/anim_c_loading_check.md` |
| `b_reveal` | Today's cell stays as the challenger, with a second heater above the coupon, the fix one published cold-wall cell needed. | de Villoria 2009, in the cold- versus hot-wall study |
| heat-flow, coupons | In the coupled model, the tube holds a 15 millimeter coupon within 2 degrees. The cell heated from both sides spans 34. | `simulation/coupled-cht/options/out/options_summary.csv` |
| heat-flow, gas history | The tube's larger bore keeps the gas four seconds in the preheater. Above 750 degrees that cracks too much ethylene, so its preheat stops there. | same; RISK-349 |
| heat-flow, windows | The tube's flat window peaks near 3 megapascals, under quartz's 7. A second heater would push the cell's viewport to about 15. | same; RISK-348 |
| `c_imaging` | In the tube, the camera looks through two slots in the furnace, with a blue backlight on the far side. | [`cad/out/report_c.md`](cad/out/report_c.md): the camera's and the backlight's lines of sight |
| `cycle_time` | A run there takes 32 to 53 minutes, against 65 in the cell, because the sled cools in the load lock, away from the furnace. | [`cycle-time.md`](cycle-time.md) |
| card 12, for Rob | (the questions are on the card) Your answers decide whether the cold-wall cell stays as the challenger. | [`outreach/rob-cold-wall-reply.md`](../../../outreach/rob-cold-wall-reply.md) |

## What v4 says that changes if v5 presents option C

| v4 time | v4 says | With option C as the baseline |
|---|---|---|
| 2:14.84 (`rc_gate`) | "The robot loads every run through it." | The robot loads through the load lock's door valve, onto a shelf outside it. |
| 2:21.89 (`rc_furnace`) | The preheat furnace "sits on shims" | It still does. In C the same MTI furnace preheats the gas, and a second one is the growth zone (child 3's hot-wall overlay). |
| 6:56.99 (`viewport_stress`) | The viewport glass reaches 7.9 MPa; "a sapphire window stays the fix" | C has no viewport at the coupon. Its window is the tube's own flat, at 2.9 MPa against quartz's 7. |
| 7:30.83 (`inlet_seals`) | The coupling's O-ring settles near 300 °C | C's O-rings are 105 and 115 mm from the furnaces, and the model puts the quartz there at 22 to 44 °C. |
| 8:05.94 (`c5`) | "Through a side viewport" | Through two slots in the growth furnace. |
| 9:04.61 (`c7`) | "A whole run about 65 minutes" | 32 to 53 minutes, an estimate until a transfer mock-up measures it. |

## Known limits of these clips

- **`c_loading`:** it is framed close on the transfer path. The preheat furnace is cut at the left edge, and the
  arms' drives run off the right and top edges. Play `c_overview` (the whole module) right before it, as the table
  does. The gate valves are drawn open, and the clip is not to time (the real moves take 1 to 2 min each).
- **`b_reveal`:** the cut plane reaches the cross only near the end of its 3 s sweep, so most of the sweep looks
  still. Hold its last frame (the labeled section) longer if the narration needs it.
- **`c_imaging`:** `check_flicker.py` finds one small event from 2.4 to 3.7 s, in 3 blocks (it fails at 5). It is
  where the moving cut plane passes the furnace's heater rods and lining, so the cut faces change from frame to
  frame. If it shows on a large screen, start the clip at 3.7 s, after the sweep.
- **Heat-flow figures:** simulated on the coarse mesh. Option C's medium mesh agrees within 0.1 K; B has no mesh
  check yet (ORC jobs packaged in `simulation/coupled-cht/options/orc/`). B's viewport stress is scaled from A's
  two-way result, not computed.
- **Renders:** every clip draws the parts' own reconstructions, never a maker's CAD file. `libcad` turns vendor
  files off in any process named for rendering or animation.
