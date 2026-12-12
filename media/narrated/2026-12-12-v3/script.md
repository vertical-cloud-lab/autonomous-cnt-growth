# Narrated status v3, 2026-12-12: script

For Rob Davis and Brian Jensen. This replaces v2 ([kiKcnP2ZDz8](https://www.youtube.com/watch?v=kiKcnP2ZDz8),
script in PR 65's `media/narrated/2026-12-12/`) and answers Sterling's notes on it: the real UR12e on a MiR250,
how the reaction chamber is built, a close-up of one growth run beside each figure, tools named on screen, plain
wording, forests per year, no deadlines for Rob and Brian, and how to comment with a timestamp.

How `narrate.py` and `build_video.py` read this file:

- `##` lines are YouTube chapters; `###` lines are scenes.
- Each line that starts with `[key]` is one beat: the narration after the key is spoken while the shot `key`
  (defined in `build_video.py`'s `SHOTS` table) fills the screen. A beat lasts as long as its narration, or
  longer when its shot asks for a minimum length (the build clips play out in full).
- Every shot is a whole 1920 x 1080 frame with its own title and its REAL, RENDER or SIMULATED tag: the clips
  from pings A and B, the close-up and figures from ping C, and the cards from `cards.py`. Nothing is cropped
  or zoomed.
- The narrator never reads a title; it says what the picture shows and why it matters.

Numbers are from the records named under each scene, at the commits in `SOURCES.md`. Everything shown is a
render, a simulation or published data: nothing is built, ordered or approved.

## What it is for

### 1. Opening

- **Source:** `docs/overview.md` sections 1 and 3; `design/robotics/cell/` (ping A)

[overview] Here's where the autonomous carbon nanotube forest instrument stands. Nothing is built yet: every picture is a render, a simulation or published data, and its gray tag says which. Rob's question drives each choice: what can this do that a commercial CVD furnace can't? Our answer: grow a forest, read its height as it grows, test it right beside the reactor, and let software pick the next recipe.

### 2. Two settled decisions

- **Source:** DEC-711 and DEC-524 in `decisions/decisions.csv`

[s2_drive] Two choices are now settled. The robot is a Universal Robots UR12e arm on a MiR250 mobile base, which drives to each station and parks itself on a charger. And the test station is our own custom indenter, loaded by the robot, not a commercial nanoindenter.

## One growth run, up close

### 3. The coupon on the heater

- **Source:** `media/figures-v3/` (ping C): `closeup_1_coupon`, `thermal_cut_950`; `design/growth/README.md`

[c1] Here is one run, step by step. A 20 millimeter silicon coupon, coated with thin films of alumina and iron, rides on a quartz carrier onto a HeatWave button heater.
[thermal_cut_950] The heater's thermocouple is inside the heater, not on the coupon, so we modeled the heat path. Gas conducts heat poorly, so the thin gas gap under the carrier is where most of the temperature is lost. No measurement has checked this model yet.

### 4. Heat-up

- **Source:** `closeup_2_heatup`, `offset`

[c2] The heater ramps in hydrogen and argon, and the coupon lags behind it.
[offset] So to match a recipe from Rob's tube furnace, the heater has to be set well above the recipe's temperature.

### 5. Gas on

- **Source:** `closeup_3_gas`, `preheat_residence`, `preheat_methane`; Meshot et al. 2009 (decoupled preheating)

[c3] Then the carbon gas goes on. Alicat mass flow controllers meter ethylene and hydrogen through a tube furnace that preheats the gas on its way to the coupon.
[preheat_residence] The faster the flow, the less time the gas spends hot. At the design's top flow, it falls short of the one-second target in requirement REQ-302.
[preheat_methane] A chemistry model predicts what the hot gas carries to the coupon. Desirée Plata measured those gases in growth runs at MIT, so matching her methane tells us where to set the preheater.

### 6. Growth

- **Source:** `closeup_4_growth`, `md_activation`, `infiltration_limit`

[c4] On the hot coupon, the iron film has broken into particles a few nanometers across. Each active particle grows a nanotube, and the tubes start so close together that they crowd each other upward into a forest. This growth curve is illustrative, not BYU data.
[md_activation] This atom-scale simulation follows ethylene breaking down on iron. Even its hardest step is far easier than real growth, so what slows real forests must be something it doesn't include.
[infiltration_limit] The same cell can also fill a grown forest with carbon, as Rob's group does to make stiff microstructures. Because only the coupon is hot, the fill stays even up to a higher temperature than in a hot-wall furnace.

### 7. Height imaging

- **Source:** `closeup_5_imaging`, `insitu_height_error`; `design/in-situ/`

[c5] Through a side viewport, an Allied Vision Alvium camera behind a telecentric lens reads the forest's height from its silhouette against a backlight.
[insitu_height_error] These frames are simulated, with shimmer, vibration and blur at levels we guessed. A proof-of-concept test will measure the real noise at growth temperature.

### 8. Termination

- **Source:** `closeup_6_termination`, `termination_discrimination`; `simulation/mesoscale/`

[c6] Growth slows and stops as the catalyst particles die. Do the tubes slow together, or drop out one by one? That's one of the science questions.
[termination_discrimination] We simulated six ways growth can stop. Height alone confuses two of them. Adding the forest's mass, from an optional balance, tells all six apart, with less margin on a thinner BYU forest.

### 9. Cool-down

- **Source:** `closeup_7_cooldown`, `cooldown`; PR 42's cross-check T1

[c7] When the ethylene goes off, argon purges the cell and the heater turns off.
[cooldown] The model leaves out convection in the argon, so the real cool-down is probably faster than drawn.

### 10. Pickup and cycle time

- **Source:** ping A's S2 clip (the growth module pushes the load-lock tray out; see README on ping C's phase 8), `runs_per_day`; sizing S8; REQ-310

[c8] Once the coupon is cool enough, the carrier comes out through the gate valve to the robot.
[runs_per_day] Our earlier estimates had the stage cooling about three times faster than the thermal model says. With the slower cool-down, a run takes longer than the 45 minutes in requirement REQ-310.

### 11. The indent

- **Source:** `closeup_9_indent`, `indent_lu2012`; `simulation/forest-mechanics/`

[c9] At the custom indenter, a motorized Thorlabs stage lowers a flat punch into the forest. A 100 gram load cell reads the force, a laser sensor reads the depth, and a piezo can make the punch oscillate.
[indent_lu2012] We fitted our forest model only to a published compression test, then had it predict a flat-punch test on the same forest, with no retuning. Its prediction comes within a few percent of the pressure Lu and coworkers measured.

## The robot cell

### 12. Fresh coupon to the growth module

- **Source:** `design/robotics/cell/` (ping A): S1, `out/checks.md`

[s1_cad] Here the robot fetches a fresh coupon from the sample hotel. A RealSense D405 camera on the wrist reads each station's AprilTag, and a Robotiq Hand-E gripper sets the carrier on the growth module's load-lock tray.
[s1_mujoco] Each move is planned once, then run two ways. In the cell's CAD, an exact collision check runs every 10 milliseconds. In MuJoCo, a physics simulator, the fingers really have to hold the carrier.

### 13. Grown forest to the indenter

- **Source:** S2; DEC-714 (load shuttle, proposed)

[s2_pick] After growth, the forest rides in a covered pod on the robot's deck, so loose nanotubes never travel in the open.
[s2_place] At the indenter, a Zaber linear stage slides the seat out from under the punch, so the robot can place from above. The first checks found the punch in the way; this stage is the proposed fix.
[s2_mujoco] In MuJoCo, the carrier slips at most 0.41 millimeters in the fingers, under our half-millimeter limit.

### 14. Back to the archive, then the charger

- **Source:** S3, S4, the charging-spot clips

[s3_cad] After the test, the forest goes back to an archive pocket in the hotel.
[dock_cad] Between jobs, the base parks itself on a MiR Charge 48 volt station. Raspberry Pi cameras, like the vertical lab's, watch the room and each station. A 5 pound carbon dioxide extinguisher rides on the robot, and a 10 pound one hangs by the exit.

### 15. What the checks found

- **Source:** `design/robotics/cell/out/checks.md`, `README.md`

[checks] Across all four trips, about 42,000 checked positions, nothing collides; the closest pass is 2.3 millimeters. It took fixes to get there. At first, swinging straight from the growth tray to the pod put the hand inside the growth enclosure. Now every transfer goes through a high point near the arm's base, and all four trips pass.

## How the reaction chamber is built

### 16. The reaction chamber

- **Source:** `design/build-animations/` (ping B): the reaction chamber clip, `out/reaction-chamber/steps.json`; `design/growth/build/ASSEMBLY.md`

[rc_stands] Now, how the reaction chamber goes together. Two stands are machined from aluminum bar and screwed to the deck, and a stainless six-way cross sits on them.
[rc_stage] The heater stage, built on the bench first, rises into the bottom port on a flange that carries its power and thermocouple pins.
[rc_gaskets] Each ConFlat port seals with a new copper gasket, used once. The bolts are drawn up evenly, a little at a time, until the flanges meet.
[rc_inlet] Adapters on the side ports take the gas inlet and the exhaust.
[rc_coil] A soft copper coil carries cooling water around the cross.
[rc_gate] The front port gets a pneumatic gate valve. The robot loads every run through it.
[rc_furnace] The tube furnace that preheats the gas sits on shims, so its quartz tube lines up with the inlet.
[rc_gauges] A pressure gauge and a hygrometer go on the exhaust side.
[rc_leak] A dry scroll pump goes on the shelf below. Last comes the leak check: pump down to 1 torr, close the valve, and watch for 10 minutes. The cell passes if the pressure rises less than 4 millitorr a minute.

### 17. The other custom pieces

- **Source:** the heater-stage, gas-panel, imaging-mounts, at-line indenter, in-situ probe, robot-fixtures and enclosures clips

[b_heater] The heater stage clamps the button heater between molybdenum heat shields.
[b_gas] The gas panel carries the valves and five flow controllers on one plate.
[b_imaging] The camera and lens mount on one side of the cell, the backlight on the other.
[b_atline] The custom indenter hangs the piezo, load cell and punch from an aluminum column.
[b_probe] The in-situ probe pushes a quartz rod into the forest while it grows.
[b_fixtures] Custom fingers grip each carrier by notches in its sides.
[b_enclosures] And the controls box and safety panel go together on DIN rails.

## Safety

### 18. Hardware trips first

- **Source:** `gas_alarm`; `design/safety/README.md`, `control/README.md`

[gas_alarm] Hydrogen and ethylene are the main hazards. Gas detectors are wired to a safety relay, so the shutoff doesn't wait for software. In this simulated alarm, ethylene flow is nearly zero three seconds after the trip.

## How many forests a year

### 19. From cycle time to forests a year

- **Source:** `runs_per_day` (ping C); the `forests_per_year` card, built up one row a beat (`cards.py`); REQ-708; RISK-953

[fpy_1] Here is the arithmetic once. The run time is from the cross-checked thermal model.
[fpy_2] The schedule is our assumption. The cell runs around the clock on weekdays.
[fpy_3] One day in ten goes to maintenance, like cleaning the cell and swapping cylinders.
[fpy_4] And one day in ten is lost to faults.
[fpy_5] The indenter tests each forest while the next one grows, so every run gives a tested forest.
[fpy_6] Night runs with no one present need BYU's approval. With only a day shift of eight hours, it's about a third as many.
[closed_loop_vs_grid] At that pace, a 30-run campaign takes a day or a day and a half. In simulation, letting a model pick each next recipe beats working through a fixed grid.

## Models and checks

### 20. Atoms, on BYU's supercomputer

- **Source:** `mlip_ranking`, `gpu_hours`; run 11

[mlip_ranking] We scored 18 machine-learned atomic potentials against quantum calculations. None meets every tolerance; we picked one for how well it breaks a carbon-carbon bond on iron.
[gpu_hours] Its runs are on BYU's supercomputer now, asking how fast carbon can arrive before a catalyst particle gets covered.

### 21. Checked against the makers' files

- **Source:** `fidelity`; PR 57 and PR 62

[fidelity] Every bought part in the model is checked against its maker's CAD, to hundredths of a millimeter where parts mate. Most misses are on purpose: threads, lettering, or simple outlines of complex products.

## Cost

### 22. Parts and the request

- **Source:** `modules`, `request`, `used`; `bom/cost.md`; NSF 27-500

[modules] Nearly half of this total is still placeholder prices waiting on quotes, so the ranges will narrow.
[request] NSF's 1.4 million dollar line isn't a cap: above it, a proposal must also show regional or national impact.
[used] The larger saving depends on open questions, like whether an integrator will commission a used arm.

## Questions for Rob and Brian

### 23. What we need from you

- **Source:** `docs/overview.md` section 8, questions 1, 7, 12, 20, 33 to 35, 44, 48, 49 and 56

[q1] Now, what we need from you. First, Rob: all 21 science questions are still proposals. Every part of the design is meant to trace back to the ones you keep, so we need your choice and their order.
[q2] Second: our estimate is 4,000 to 5,600 forests a year. If the science needs far fewer, we can skip night runs.
[q3] Third, Rob and Brian: the indenter can run all three tests. Which one answers the science first? And is there a BYU nanoindenter we could use for the first proof-of-concept test?
[q4] Fourth: today the robot's carrier and the indenter's seat assume different coupon sizes, so the answer decides how a forest gets from the reactor to the test.
[q5] Fifth: the proposal has to name the team, and someone has to keep the instrument's checks and training current.
[q6] And last, for the proposal itself: the go-ahead, the NSF division that would manage it, and a room with the exhaust and power the cell needs. Every open question is listed in section 8 of the design overview.

## How to comment

### 24. Comment with a timestamp

- **Source:** YouTube turns a time such as 2:35 in a comment into a link to that moment (as third-party guides describe it; no YouTube Help page states it)

[feedback] If something here is wrong or unclear, tell us in a comment, and start it with the time on the video's clock, like this example. Each time becomes a link, so we land on the exact moment you mean. Thanks for watching.
