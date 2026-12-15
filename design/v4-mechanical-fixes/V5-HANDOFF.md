# v5 hand-off: mechanical fixes (issue 84, child 2)

What replaces what in the v4 video ([Z0ajEvhfwhA](https://www.youtube.com/watch?v=Z0ajEvhfwhA)) for Sterling's
notes at 1:58, 2:15, 2:21 and 4:26. Every clip and still is a full 1920 × 1080 frame with its own title, tool
names and REAL, RENDER or SIMULATED tag (doumont-figures skill). Nothing here is built, ordered or approved.

## The chamber build clip, re-rendered

Ping B's reaction-chamber clip is re-rendered with the new supports, the complete cooling circuit and the
gate-valve order: 52 steps, 254.0 s. Upload: [`fE42N5_IY8g`](https://youtu.be/fE42N5_IY8g) (unlisted), replacing `AOsjXiKSUSM` under
the `reaction-chamber` key in v4's `clips.json`.

Its step times moved, so v4's chamber cuts no longer match. [`out/v5_shots.txt`](out/v5_shots.txt) has the
`SHOTS` lines for v5's `build_video.py`, cut from the new upload: the nine chamber beats v4 had, plus two new
ones, `rc_supports` and `rc_holddown`, and `rc_orbit` (the finished chamber). Every step's start and end time
is in [`out/clips.json`](out/clips.json) (`steps`), written by [`cut_clips.py`](cut_clips.py) from the
`step_starts` frames the clip now records.

## Clip by clip

| v4 time | v4 shot it replaces | New clip (unlisted) | Length | Pair it with |
|---|---|---|---|---|
| 1:58 | `rc_gaskets`, 1:49.6 to 2:02.1 (the cross on round cradles while the stage flange is bolted) | `v5_1m58_supports`: chamber steps 1 to 7, 39 and 41 to 43. [`_LMD7ZcmKVo`](https://youtu.be/_LMD7ZcmKVo) | 39.0 s | [`supports_roll.png`](../growth/analysis/out/supports_roll.png) (SIMULATED) |
| 2:15 | `rc_coil`, 2:10.3 to 2:14.8 (ten loose copper rings) | `v5_2m15_cooling`: chamber steps 23 to 26, with the two long camera moves into steps 25 and 26 replaced by 0.6 s dissolves (below). [`W5evawAcsYU`](https://youtu.be/W5evawAcsYU) | 25.2 s | [`cooling_load.png`](../growth/analysis/out/cooling_load.png) (SIMULATED) |
| 2:21 | `rc_gate`, 2:14.8 to 2:21.9 (the gate valve swung onto the front port) | `v5_2m21_gate`: chamber steps 31 to 34. [`Azjds4okdg4`](https://youtu.be/Azjds4okdg4) | 14.7 s | the step table in [`supports.md`](../growth/analysis/out/supports.md) (steps 10 and 11) |
| 4:26 | `floor_area`, 4:22.1 to 4:47.2 (the lab plan's floor area, before and after) | `v5_4m26_site`: two stills, [`out/site_plan.png`](out/site_plan.png) (RENDER: the lab plan with the dimensions and services Facilities must confirm, and the chiller's gap 97 mm short) for 8 s, then [`out/site_checklist.png`](out/site_checklist.png) (REAL: open items counted from the checklist) for 6 s. [`R8Ag-6mCAMs`](https://youtu.be/R8Ag-6mCAMs) | 14.0 s | [`site-requirements.md`](../lab-layout/site-requirements.md) |

## Camera moves that still judder

Every clip and shot above passes `media/narrated/2026-12-13-v4/check_flicker.py`. The full chamber clip does
not quite: in three long camera moves the frame posts near the camera shift by more than their own width per
frame, which the check reads as A-B-A flicker. The moves were slowed once (`slow_moves` in
[`reaction_chamber.py`](../build-animations/clips/reaction_chamber.py): five failing moves became three), and
[`cut_clips.py`](cut_clips.py) handles the rest:

| Full clip | Step | In the cut clips | In `v5_shots.txt` |
|---|---|---|---|
| 124.16 to 126.64 s | 25, under the deck | `v5_2m15_cooling`: a 0.6 s dissolve | left out of `rc_coil` |
| 131.24 to 134.08 s | 26, hoses | `v5_2m15_cooling`: a 0.6 s dissolve | left out of `rc_coil` |
| 203.96 to 207.76 s | 44, the KF40 cross | not in a cut clip | left out of `rc_gauges` |

So use `v5_2m15_cooling` for 2:15 rather than `rc_coil` (its dissolves read better than `rc_coil`'s two jump
cuts). If the full clip is shown whole, those three moves need slowing further (a longer `cap` in `slow_moves`)
and a re-render, about 45 minutes on the runner.

## Suggested narration

Plain lines in the v4 voice, linted with cringe-filter (0 findings). Each tells what was wrong, what changed
and that it works now; none reads a title. Numbers are from the sources below.

- **1:58:** Is the cross stable on its stands? On round cradles it wasn't: only friction kept it from rolling. Now each stand has a V-groove, and four jack screws stop just short of the bottom flange, so the cross is held once in every direction and never twice. Nothing forces the quartz tube: centered in its coupling with a feeler gauge, it sees about a third of the stress it's allowed. A spring hold-down keeps the inlet stand seated when the pump pulls on the exhaust.
- **2:15:** The copper coil used to go nowhere. Now it's one tube with no joints on the cross. Under the deck it passes a flow switch and runs to a 400 watt chiller on the floor beside the enclosure, 1.7 times the heat the model expects at 950 degrees. If the water stops, the switch cuts the heater without waiting for the software.
- **2:21:** The gate valve weighs about 5 kilograms and hangs off to one side, so on the old cradles it would have rolled the cross. Now a rest carries the valve while its four clamps go on, and the locator holds it once the rest comes out. Nobody has to hold it by hand.
- **4:26:** We still need the real dimensions of both rooms. Our plan assumed a room six meters by four point six five, and the gap we left for the chiller is ten centimeters too narrow. This checklist has 48 things to answer or measure in each room, from door widths and floor loading to power, water, exhaust and gas storage.

The MP4s are not committed (`out/clips/` is ignored); [`out/clips.json`](out/clips.json) lists each one's
segments in the chamber clip, length and SHA-256, so `cut_clips.py` rebuilds them from the render.

## Where the numbers come from

- Supports, roll and lift-off: [`supports.py`](../growth/analysis/supports.py) →
  [`out/supports.md`](../growth/analysis/out/supports.md).
- Cooling load, pressure drop, chiller and flow switch: [`cooling.py`](../growth/analysis/cooling.py) →
  [`out/cooling.md`](../growth/analysis/out/cooling.md).
- Open items per room: [`site_figure.py`](site_figure.py), counted from
  [`site-requirements.md`](../lab-layout/site-requirements.md).
- The lab plan's assumed room and the chiller's gap: [`site_plan_figure.py`](site_plan_figure.py), read from ping F's
  [`layout.py`](../lab-layout/layout.py) and the checklist's chiller rows.

## Not redone

- The step pictures in [`ASSEMBLY.md`](../growth/build/ASSEMBLY.md) are re-rendered (all 19; step 11 now shows the
  coil connected to the chiller), but they are stills for the build document, not clips for the video.
- The integrated animation (`design/integrated/animate_assembly.py`) and the robot-cell renders were not
  re-rendered. The chiller and hoses are fitted at step 95, after the steps the integrated animation shows.
- Child 1's hot-wall option (C) would change all four shots. With a hot-wall tube there is no cross to roll,
  the tube needs water only at its end flanges, and the same chiller, flow switch and checklist serve it.
