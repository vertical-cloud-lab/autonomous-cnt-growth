# Build animations: every custom piece, and the reaction chamber

Animated build-ups of each custom (made, not bought) piece of the instrument, and of the reaction chamber as
the centerpiece. They are for the playlist "Autonomous CNT growth instrument: design progression" (PR 70, ping B,
2026-12-12).

Each clip starts from raw stock or the bare part. It then adds the fasteners, seals, feedthroughs and mating
bought parts in the order a person would build it, with the step and the tool on screen. Torques appear only
where a document in the repo gives one; everywhere else the screen says "Snug; no torque given". The custom pieces,
with their stock, process, BOM line and CAD source, are listed in [`custom_parts.md`](custom_parts.md).

## Clips

Nine clips, 248 steps and 17.5 min in all, each 1920 x 1080 at 25 fps. The reaction chamber is the centerpiece. 244 of the 248 steps meet issue 41's visibility targets; the four that don't are listed below.

| Clip | Video | Length | Steps | Steps meeting the visibility targets | Tools and torques on screen |
|---|---|---|---|---|---|
| Reaction chamber: the full build | [`fE42N5_IY8g`](https://youtu.be/fE42N5_IY8g) | 254.0 s | 52 | 52 of 52 | 4 mm hex key; 1/2 in. socket; 1/2 in. combination wrench; 7/16 in. wrench; 13 mm wrench; feeler gauges (0.15 and 0.20 mm); straightedge; KF clamps hand tight; torque: 25 N m on the hygrometer's hex |
| Heater stage: from stock to a wired stage | [`m5BAo7h129o`](https://youtu.be/m5BAo7h129o) | 71.2 s | 18 | 16 of 18 | 3/32 in. hex key; 0.050 in. hex key; Accu-Glass T-1 (100190) and T-3 (101080) crimp tools |
| Bench and frame: from cut rails to a level deck | [`ZMWURkECLnk`](https://youtu.be/ZMWURkECLnk) | 74.7 s | 17 | 17 of 17 | 4 mm hex key, ball end; straightedge |
| Gas panel: plate, valves, MFCs and tubing | [`JxT8Hp-TClY`](https://youtu.be/JxT8Hp-TClY) | 88.9 s | 19 | 19 of 19 | 4 mm hex key; 9/64 in. hex key; tube cutter, deburring tool, MS-HTB-4 bender; back-up wrench; MS-IG-468 gap gauge; torque: 2.5 N m into the valve bodies |
| Imaging mounts: camera, backlight and purged viewports | [`T_M5ktzHBHs`](https://youtu.be/T_M5ktzHBHs) | 113.7 s | 27 | 26 of 27 | 1/8 in. hex key; 7/16 in. wrenches; 3/16 in. hex key; SM2 spanner wrench; 5 mm hex key |
| At-line indenter: the custom frame and its stack | [`HEkVQgnQnOQ`](https://youtu.be/HEkVQgnQnOQ) | 136.6 s | 38 | 37 of 38 | 5 mm hex key; 3 mm hex key; 2.5 mm hex key; 7/64 in. hex key |
| In-situ probe: sheath, pushrod, load cell and drive | [`IWeFVGq8k2Q`](https://youtu.be/IWeFVGq8k2Q) | 141.2 s | 36 | 36 of 36 | 7/64 in. hex key; 3 mm hex key; KF clamps hand tight |
| Robot fixtures, carriers and racks | [`jUmavhdoDDs`](https://youtu.be/jUmavhdoDDs) | 74.7 s | 17 | 17 of 17 | 2 mm hex key; 2.5 mm hex key; 3 mm hex key; 5 mm hex key |
| Enclosures: controls box and safety panel | [`ZFN3FHg6gRA`](https://youtu.be/ZFN3FHg6gRA) | 97.9 s | 24 | 24 of 24 | drill and M6 tap; 4 mm hex key; 5 mm hex key |

All videos are unlisted. The upload token can't edit playlists, so Sterling adds them to the playlist by hand. It can't delete videos either: an earlier gas-panel upload, `s7vYOc2CIeI`, is superseded by `JxT8Hp-TClY`, and the first reaction-chamber upload, `AOsjXiKSUSM` (40 steps), by `fE42N5_IY8g` (issue 84: the V-groove supports, the cooling circuit and the gate-valve rest); both stay on the channel until someone removes them. Three long camera moves in the new chamber clip (steps 25, 26 and 44) still fail the v4 flicker check: the frame posts judder. The v5 cuts dissolve or skip them; see `design/v4-mechanical-fixes/V5-HANDOFF.md`.
Contact sheets (one frame per step) and step lists are in `out/<clip>/`. The MP4s aren't committed.

**How the frames were checked.** Every clip's contact sheet, and the full-size key frame of any step that looked doubtful, was checked by eye before upload. The rule: the step's moving part and the assembly it attaches to are whole in the view, and nothing important is hidden behind another part. In close-ups, large context (the bench, the deck, the breadboard, the chamber) may run past the frame's edge. The engine also records, for each step, the share of the moving part inside the view (`in_frame` in `steps.json`). It is 1.0 for every step of every uploaded clip.

## What didn't assemble, and the fixes

Every clip assembled from its model's parts. The build-up did find three things to fix in the sources:
- one documented build order that can't work;
- one BOM line that disagrees with its model;
- gaps where a clip had to name, or stand in for, something the model doesn't draw.

- **Heater stage: the upper Mo shield has to go on before the stem clamp.** The heater's own build-up
  ([`render.py`](../../cad/library/heatwave-labs/102746/render.py), its `order` list) fits the split stem clamp
  first and the upper shield after it. But the shield's 7 mm center hole can't pass the 26 mm heater button.
  **Fix in the clip:** the upper shield goes onto the stem first, then the clamp closes on the groove. The
  heater's build order should change to match.
- **Battery tray screws (safety panel).** BOM line E828 in [`bom-control.csv`](../../control/bom-control.csv) says
  the tray takes "two 8-32 screws". But [`panel.py`](../safety/cad/panel.py) draws two M6 x 10 cap screws (E827)
  through 6.5 mm holes in the tray's tab. **Fix in the clip:** it shows the model's M6 screws. One of the two
  records needs to change; M6 matches the subpanel's other screws and tapped holes.
- **In-situ probe: there's no written build order yet.**
  [`dfx-review.md`](../mechanical/dfx-review.md) section 5 says the instructions "come before the first build".
  **Fix in the clip:** it follows that review's insertion paths:
  - the sheath and spider slide into the tube with the end cap;
  - the pushrod goes into the sheath from the cold end;
  - the electrical feedthrough closes the tee's branch.

  The model drives the hub, lug and load-cell screws along +y, that is through the KF50 tee's branch. So the
  force train goes in through the branch before the feedthrough closes it. The stack's length still waits on
  the KF50-to-KF40 reducers: 43.18 mm face to face on Lesker's drawing, 39.878 mm in its 3D model
  ([overview](../../docs/overview.md) question 83).
- **At-line indenter: the IF-17 load shuttle isn't in the model yet.** Ping A's Zaber X-LSM150A stage is in the
  mechanical BOM. But [`model.py`](../mechanical/cad/model.py) still draws the 41.4 mm specimen riser.
  **Fix in the clip:** it builds the riser as modeled. Re-render the clip when the model has the stage.
- **Robot fixtures: the robotics parts don't draw their screws.** **Fix in the clip:** each screw is named on
  screen with its hex key:

  | Part | Screws | Key |
  |---|---|---|
  | Fingers | M3 x 8 cap screws, two each | 2.5 mm |
  | V-inserts | M3 flat head | 2 mm |
  | Camera bracket | M4 x 8 | 3 mm |
  | D405 camera | M3 x 6 | 2.5 mm |
  | Hotel and pod plates | M6 x 20 | 5 mm |
  | Fiducials | M4 flat heads | |
  | VL-markers | M6 floor anchors | |

  The fiducial's AprilTag etch is too fine to draw at this scale.
- **The carrier's size is still open (IF-01).** The robotics carrier is 60 x 30 x 3 mm; the growth model's is
  44 x 32 mm. Each clip uses its own model's carrier.
- **Placeholders in the models.** These are shown as the models draw them:
  - the imaging-mount clip's chamber is the in-situ model's placeholder cylinder, and the shelf under the
    camera has no model part;
  - the in-situ probe's reactor tube and end cap are the mechanical model's placeholders (overview question 17:
    hot-wall tube or cold-wall stage).
- **The leak checks are procedures, not results.** The chamber clip ends with the rate-of-rise check from step 18
  of [`ASSEMBLY.md`](../growth/build/ASSEMBLY.md): pump to 1 Torr, isolate, and log the rise for 10 min against
  4 mTorr/min (REQ-306). The gas panel ends with an argon pressure-decay check whose pass limit the lab's gas
  SOP (issue 25) hasn't set yet.
- **The clips don't re-check interference.** They only move parts to where each model places them, and each
  model's own checks (run by `check_all.py`) test the fits.

**Fixed after the frame checks.** Each clip's quick render was checked one frame per step before its full render, and each full render was checked again before upload. Those checks found 18 shots in five clips to reframe and re-render; the [work log](worklog.md) lists each one and its fix.

## Steps short of the visibility targets

Four of the 236 steps fall short. Each is a screw or ring that sits inside the part it holds, so some of it
can't be seen from any outside view. In all four, the joint itself (its mating features) is fully in view.

| Clip, step | Part in view | Why |
|---|---|---|
| Heater stage, 13: clamp the stem | 45.5 % | the two screws run across the split inside the clamp; only their heads show |
| Heater stage, 14: screw the clamp down | 69.6 % | the screws come up from below through the plate and shield |
| Imaging mounts, 13: lock the filters in | 61.7 % | the SM2 retaining ring threads into the filter cell's bore |
| At-line indenter, 21: bolt the cradle from below | 69.6 % | the screws come up through the breadboard's holes |

`python summary.py --short` lists them from each clip's `steps.json`.

## How a clip is made

- **Geometry comes only from the subsystem models.** [`meshcache.py`](meshcache.py) calls each model's own
  `build()`: growth, in-situ, mechanical, robotics (the end effector placed as `design/robotics/cad/model.py` places it)
  and the safety panel. It caches one triangle mesh per solid, so a clip can drive one screw at a time out of a
  part that the model draws as a compound.
- **Drawn here, and only for show:** stock blanks (blocks, rods and sheets around a part), plus copies of the
  robotics carrier in the gripper and the pockets.
- **Frames** ([`engine.py`](engine.py)) are 1920 x 1080 at 25 fps:
  - a 176 px title band with a 64 px bold title;
  - a 736 px view;
  - a 168 px band with the tool line, the note line and the RENDER tag, all at 48 px (doumont-figures sizes).
- **The camera is planned for every step.** The engine renders an id pass and a depth pass from 36 candidate views
  (12 azimuths x 3 elevations) plus the current view and the clip's preferred one. It scores each view by how
  much of the moving part and of its mating features the camera sees, and penalizes long camera moves.
- **Issue 41's visibility rules** are the ones in PR 46's `design/integrated/visibility.py`:
  - parts that block the view become 15 % ghosts;
  - fitted parts are muted toward gray;
  - the active part is outlined in orange;
  - section cuts have red edges;
  - foreground clutter cut by the frame edge becomes see-through.

  Each step records the visible fraction of the part (target 70 %) and of its mating features within 4 mm of
  the joint (target 90 %).
- **Captions are checked before a render.** [`lint_captions.py`](lint_captions.py) checks every caption
  against the band rules (a title of at most two lines, each band line on one line), and the engine refuses
  any that fail. [`summary.py`](summary.py) builds the table above from each clip's `steps.json`.

```
python design/build-animations/meshcache.py growth insitu mechanical robotics safety      # caches, once
python design/build-animations/lint_captions.py                                          # captions fit
xvfb-run -a -s "-screen 0 1920x1080x24" python design/build-animations/clips/<clip>.py [--quick]
python design/build-animations/summary.py                                                # the clip table
```

You need CadQuery 2.8 on Python 3.12, plus pyvista, Pillow and ffmpeg (see the cad-and-visualization skill). On
the runner's software OpenGL a full clip renders at about 0.6 s a frame on its own, and 1 to 2 s a frame with several clips at once. `--quick` renders three frames a step,
which is enough to check the plan.

**Two runner faults, and the fixes:**

- pyvista's off-screen `screenshot()` renders only on its first call and returns a stale buffer after that,
  so the engine calls `render()` before every frame.
- A new plotter's first render sometimes fails to get a GL context, so the engine warms up each plotter and
  rebuilds it until it renders.
