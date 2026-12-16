# Narrated status v5, 2026-12-16: script

For Rob Davis and Brian Jensen. This replaces v4 ([Z0ajEvhfwhA](https://www.youtube.com/watch?v=Z0ajEvhfwhA),
script in `media/narrated/2026-12-13-v4/`) and answers the comments on it: Rob's concern about the cold-wall
reactor (2:14) and Sterling's notes at 0:53, 1:33, 1:58, 2:15, 2:21, 4:26 and 4:59. The README lists them note by
note. v4's construction-first order stays; Rob's comment is answered in the opening and in its own chapter right
after the chamber build, and every replacement clip from the three hand-offs on issue 84 goes in at the v4 time the
hand-off gives.

How `narrate.py` and `build_video.py` read this file (same format as v4):

- `##` lines are YouTube chapters; `###` lines are scenes.
- Each line that starts with `[key]` is one beat: the narration after the key is spoken while the shot `key`
  (defined in `build_video.py`'s `SHOTS` table) fills the screen.
- Every shot is a whole 1920 x 1080 frame with its own title, tool names and REAL, RENDER or SIMULATED tag. A
  source of another shape is letterboxed on white, never cropped or zoomed.
- The narrator never reads a figure's title; it says what the picture shows and why it matters. The question
  cards are the exception: each shows its question, numbered, and the narration gives the reason behind it.

Numbers are from the records named under each scene. Everything shown is a render, a simulation or published
data: nothing is built, ordered or approved. DEC-340 (a hot-wall tube as the baseline) is agent-proposed;
DEC-301 is Rob's and Sterling's to settle.

## What it is for

### 1. Opening

- **Source:** `docs/overview.md` sections 1 and 3; `design/lab-layout/` (ping F, overview clip NcJe108tX54); Rob's
  YouTube comment on v4 at 2:14; DEC-340 (`claude/hot-vs-cold-wall` at 232e6a8)

[lab_overview] This is the fifth status update on the autonomous carbon nanotube forest instrument. Nothing is built yet: the gray tag on each picture says whether it's a render, a simulation or real data. The instrument grows a forest, reads its height as it grows, tests it beside the reactor, and lets software pick the next recipe. Rob's question still drives each choice: what can it do that a commercial CVD furnace can't?
[rob_comment] Rob, at 2:14 of the last version you wrote that cold-wall reactors are tricky compared with hot-wall furnaces. The papers bear that out for a layout like ours. So we now propose a hot-wall tube furnace, loaded by the robot through a load lock, as the baseline, and keep the cold-wall cell as the challenger. That choice is yours and Sterling's. The chapter after the chamber build shows the evidence, and the test that would decide it.

## The parts, out of their boxes

### 2. Every part we would buy

- **Source:** `media/parts-kit/` (ping G): full cut YX33mS3i3WU, `out/full/steps.json`; child 3 on issue 84 (`claude/v4-video-fixes` at dc3d76f): `kit-inserts.mp4`, `robotics-robot.mp4`, `media/narrated/v5-handoff/packaging.md`

[kit_open] It starts with the parts. Here is every part on last week's list, 309 lines from 34 vendors, each out of its packaging with its part number and price.
[kit_growth] The growth module is 125 lines, 50 to 60 thousand dollars: an MTI tube furnace, in a crate on a pallet, Lesker vacuum parts, a HeatWave heater, Alicat flow controllers and Swagelok valves.
[kit_robot] The robot cell is the biggest kit. The MiR250 base and UR12e arm arrive assembled, on a pallet inside stacked pallet collars, as the integrator's unboxing video shows. Their price is a placeholder until a distributor quotes it.
[kit_total] These bought parts come to 264 to 383 thousand dollars; machined parts, wiring, tools and services make up the rest.

### 3. Real threads and makers' marks

- **Source:** `media/parts-kit/out/marks/` (ping G, clip c7hM7PXaPX8); `design/integrated/fidelity/vendor_vs_reconstruction.md`

[marks] Library parts now carry real threads and makers' marks. Checked against the makers' own CAD, 54 of 113 parts match within every tolerance, up from 32.

## How the cold-wall cell is built

### 4. The reaction chamber, with the fixes from the notes

- **Source:** child 3 (`fab/machining_clips.py`, FP-07 clip boOaenDjSWg); child 2 on issue 84 (`claude/v4-mechanical-fixes` at 9891533): the re-rendered chamber clip fE42N5_IY8g and its step times (`design/v4-mechanical-fixes/out/clips.json`), the cooling clip W5evawAcsYU, `design/growth/analysis/out/supports.md`, `supports_roll.png`, `cooling.md`, `cooling_load.png`; child 3's preheater overlay S_SbeP9MX_o (ping J's numbers)

[rc_machine] Now the reaction chamber, the cold-wall cell as drawn. Its two stands are machined from aluminum bar: here FreeCAD's shop program cuts a computer model of the bar, the top face first, then the outline.
[rc_stands] That program still cuts the first design's round cradle. The stands now have a V-groove instead, and are screwed to the deck from below.
[rc_supports] Is the cross stable on them, without forcing the quartz? On round cradles only friction kept it from rolling. Now it sits in the two V-grooves, and four jack screws stop just short of its bottom flange, so it's held once in every direction and never twice.
[supports_roll] Each bar is the twist on the cross at one build step; the red line is the most that friction on the old cradles could resist. Once the five kilogram gate valve hangs off the front, the twist is three and a half times that.
[rc_stage] The heater stage, built on the bench first, rises into the bottom port on a flange that carries its power and thermocouple pins.
[rc_gaskets] Each ConFlat port seals with a new copper gasket, used once. The bolts are drawn up evenly, a little at a time, until the flanges meet.
[rc_inlet] Adapters on the side ports take the gas inlet and the exhaust.
[rc_coil] The cooling coil used to go nowhere. Now it's one copper tube with no joints on the cross. Under the deck it passes a flow switch, then runs in hoses to a 400 watt chiller on the floor. If the water stops, the switch cuts the heater without waiting for the software.
[cooling_load] At 950 degrees the heat-flow model puts 235 watts into the water, well inside the chiller's 400. A rough hand estimate goes as high as 628, so the first heater test measures the real load.
[rc_gate] The gate valve weighs about 5 kilograms and hangs to one side, so in the old order someone had to hold it. Now a rest carries it while its four clamps go on, and slides out after. The robot loads every run through this valve.
[rc_furnace] The tube furnace sits on shims, and its quartz tube is centered in the coupling with a feeler gauge before the coupling is tightened. Nothing bends the quartz: it sees about a third of the stress it's allowed.
[preheater] This furnace is the preheater. It heats the gas on its way in, so the gas reaches the catalyst partly broken down, as it would in a hot-wall furnace. In the model, acetylene at the catalyst rises from 29 to 576 parts per million.
[rc_holddown] With the cell pumped down, the exhaust bellows pulls hard enough to lift the inlet stand off its groove. A spring hold-down keeps it seated.
[rc_gauges] A pressure gauge and a hygrometer go on the exhaust side.
[rc_leak] A dry scroll pump goes on the shelf below. Last comes the leak check: pump down to 1 torr, close the valve, and watch for 10 minutes. The cell passes if the pressure rises less than 4 millitorr a minute.

## Rob's concern: a cold wall or a hot wall

### 5. What the papers say, and what we propose

- **Source:** `research/edison/2026-12-15-cold-vs-hot-wall/README.md` (sections 1 to 6; five Edison tasks and manual searches, claims checked in full text where tagged); Guzmán de Villoria et al., Nanotechnology 20, 405611 (2009), doi:10.1088/0957-4484/20/40/405611; Hart, van Laake and Slocum, Small 3, 772 (2007); Meshot et al., ACS Nano 3, 2477 (2009); Oliver et al., Rev. Sci. Instrum. 84, 115105 (2013), and the same group's manual study, Oliver et al., ACS Nano 7, 3565 (2013); Li et al., J. Phys. Chem. C 120, 11277 (2016), also Hart's group; BYU senior thesis 1769 (2025); child 1 on issue 84 (`claude/hot-vs-cold-wall` at 232e6a8): DEC-340, `design/growth/options/` (`bom-delta.md`, `cycle-time.md`, `twin-ops-cost.md`), the clips DitwPIJWCU8 and 8tLmiH2GeTw, RISK-349; child 3's hot-wall preheater overlay (`preheater_hotwall.mp4`, gmJlwYDGlGQ, 0 to 17.96 s, before its closing still); POC-301's extension and POC-IS-01's stage T; see `factcheck.md`

[cw_evidence] Here's why we changed course. This study built a cold-wall chamber much like ours: a small tube furnace preheating the gas, and the same kind of catalyst. Heated only from below, it grew sparse, poorly aligned forests, at every preheat and heater setting tried. A second heater above the sample fixed that, but it still grew under a millimeter where their tube furnace, tuned over years, grew one to three.
[cw_preheat] Is a furnace upstream usual? Yes. In the cold-wall work that succeeded, the gas was broken down first, by a preheater at 775 to 1,120 degrees, or acetylene was fed straight in. Our preheater runs at 750, and holds the gas 0.88 seconds, short of the 1 second we asked for.
[c_overview] So we propose option C: a hot-wall tube, the kind of furnace BYU's recipe already runs in, with a camera looking through slots in the growth furnace and a load lock for the robot. It adds 12 to 43 thousand dollars in parts, mostly waiting on quotes, and needs about twice the bench length.
[c_gas] A transfer arm sets the coupon in the growth furnace, which stays hot all day, and today's furnace still preheats the gas. The wider tube holds the gas in the preheater 4.2 seconds, against 0.88 today. The growth furnace alone already gives the catalyst acetylene, and the preheater doubles it. At 850 degrees and above, the feed would crack into tar and soot.
[c_loading] The robot sets the carrier on a quartz sled outside the load lock, and two magnetic arms draw it in and push it into the hot zone.
[c_scatter] Tube furnaces scatter from run to run, BYU's included. In one group, an automated furnace scattered half as much as their manual runs. A magnetic arm that keeps the sample out of the hot zone while the gas changes over cut the scatter by three quarters.
[b_reveal] The cold-wall cell stays as the challenger, with a second heater eight millimeters above the coupon, the fix that published cell needed.
[poc_tests] First, the extended POC-301. It grows forests in the cell's own heating layout, from below only and then from both sides, next to tube-furnace growths. It also sweeps the preheat from off to 950 degrees, with thermocouples on a dummy coupon to check the heater's reading. Second, POC-IS-01 puts a camera on the end of Rob's tube furnace, with no change to the furnace, to measure height noise, glow, and how fast the tube clouds over.
[poc_rule] If the cell heated from below matches the tube furnace's forests, it stays. If only the one heated from both sides does, the two are compared on cost and imaging. If neither does, we build the tube. Either way, the decision is Rob's and Sterling's; our record only proposes.

## Shop programs, wiring and custom pieces

### 6. Shop programs, wiring and tools

- **Source:** `fab/` (ping E; FreeCAD 1.0.2 CAM), `fab/README.md`, DEC-992; child 3's machining clips (FP-07 boOaenDjSWg, FP-01 OZpruFlTx6w, FP-26 at4CcjQcM9U; `fab/machining_clips.py`, `fab/lathe_sim.py`); `electronics/` (harness clip DQHplrCvWH8); `tools/tools.csv`, `tools/bom-tools.csv`

[cam_post] The 39 parts for BYU's machine shop each have a FreeCAD program, tried first by cutting a computer model of the stock. This heater-stage post takes two lathe operations and one mill setup.
[cam_spacer] Those checks changed a design: the purge spacer would need a five-and-a-quarter-inch bar, hours of milling, and a groove too narrow for the shop's 3 millimeter blade, so we'd buy a catalog spool instead.
[harness] The wiring is seven harnesses, 638 conductors, each with its gauge, length, ends and label, and no custom circuit board. Building and servicing it all takes 49 tools; the 13 we'd buy cost about 4,200 to 5,000 dollars.

### 7. The other custom pieces

- **Source:** the heater-stage, gas-panel, imaging-mounts, at-line indenter, in-situ probe, robot-fixtures and enclosures clips (ping B)

[b_heater] The heater stage clamps the button heater between molybdenum heat shields.
[b_gas] The gas panel carries the valves and five flow controllers on one plate.
[b_imaging] The camera and lens mount on one side of the cell, the backlight on the other.
[b_atline] Our custom indenter hangs the piezo, load cell and punch from an aluminum column.
[b_probe] The in-situ probe pushes a quartz rod into the forest while it grows.
[b_fixtures] Custom fingers grip each carrier by notches in its sides.
[b_enclosures] And the controls box and safety panel go together on DIN rails.

## The lab and the robot

### 8. Two benches and a hood, in a room we still have to measure

- **Source:** `design/lab-layout/` (ping F; agent-proposed, not yet compared with the real room): `out/floor_area_before_after.png`, `out/room_calcs.json` (oxygen); OSHA 29 CFR 1910.146(b) (19.5 %); child 2: `design/lab-layout/site-requirements.md`, clip R8Ag-6mCAMs (`site_plan.png`, `site_checklist.png`)

[floor_area] Modeled on Rob's lab, with two long benches and a fume hood, the cell fits in 27.9 square meters, a fifth less than our first plan; the robot's turning circle and corridor set that size. In a room this small, one argon cylinder let out would bring the oxygen down to 18.65 percent, below OSHA's 19.5, so an oxygen monitor is required.
[site] We still need the real rooms' dimensions. The plan assumes a room 6 by 4.65 meters, and the gap it leaves for the chiller is 10 centimeters too narrow. A checklist for Facilities asks 48 things about each room, from door widths and floor loading to power, water, exhaust and gas storage.

### 9. A fresh coupon to the growth module

- **Source:** S1 on the lab plan, re-rendered with the zooms (child 3: zTOQF2PAaxU, KGzggkm5WYY; ping A's `render.py clip --zoom`); DEC-711, DEC-524

[s1_cad] Two choices are settled: a UR12e arm on a MiR250 base, and our own indenter. The view now zooms in at each grip and place: the Robotiq Hand-E gripper lifts a fresh coupon's carrier from the sample hotel and sets it on the growth module's load-lock tray.
[s1_mujoco] Each move is planned once and run twice: an exact collision check in CAD, and MuJoCo, a physics simulator, where the fingers must really hold the carrier.

### 10. The grown forest to the indenter

- **Source:** S2 on the lab plan, with the zooms (child 3: p6gw5QlqUb0); DEC-714 (load shuttle, proposed)

[s2_tray] After growth, the module pushes its tray out, and the gripper lifts the forest off it.
[s2_seat] At the indenter, a Zaber stage slides the seat out from under the punch so the robot can place the forest from above, then carries it back.

### 11. Back to the archive, then the charger

- **Source:** S3 with the zoom (child 3: ApkIm6rVs98); S4 on the lab plan (ping F, KZIfSn59Rrc); the charging-spot clip (ping G, Swgyo0bvYxo); DEC-716; `design/lab-layout/out/cell/results.json`

[s3_cad] After the test, the forest goes back to an archive pocket in the hotel.
[dock_cad] In version three the robot stopped 13 millimeters short of its charger, a number typed in and never checked. Now it docks as MiR specifies: its pads rest on the charger's contacts with 5.4 millimeters to spare, and 2.4 at the worst docking error MiR quotes.
[checks] Across about 42,000 checked positions in all four trips, nothing collides; the closest pass is 2.3 millimeters, and all nine faults we planted were caught.

## One growth run, up close

### 12. The coupon on the heater

- **Source:** `media/figures-v3/growth_closeup/` (ping C); `simulation/coupled-cht/` (ping J): `out/figures/coupon_sizes.png`, `out/uniform_zone.csv`; child 1: `simulation/coupled-cht/options/` (`heatflow_results.mp4`, 5A6dLe-ByV8; `options_summary.csv`)

[c1] Now one run, close up, in the cell as drawn. A silicon coupon coated with alumina and iron rides on a quartz carrier onto the HeatWave heater.
[coupon_sizes] A 3D model solves the gas and the solids together. The heater's hot zone is smaller than a 20 millimeter coupon, so its corners run 60 degrees colder than its center; a 15 millimeter coupon spans 12 degrees, a 10 millimeter one 7.5.
[hf_coupons] Run on the other two layouts, the model shows why the tube appeals: the whole coupon is within 2 degrees of its center. With a top heater, the cell's coupon spans 34 degrees, against 12 today.

### 13. Heat-up

- **Source:** `closeup_2_heatup`; ping J's heat-up clip OHe7TkZMkos, `out/coupled/heatup_h2ar60.json`, `out/figures/viewport_stress.png`; child 1's window results (RISK-348)

[c2] The heater ramps in hydrogen and argon, and the coupon lags behind it.
[cht_heatup] Here gas and metal swap heat every 20 seconds as the heater ramps. After 15 minutes the coupon is at 765 degrees, 13 below the older model, which had to guess how much the gas cools it.
[viewport_stress] Solved this way, the viewport glass reaches 7.9 megapascals at its rim, above the 4 to 6 allowed for glass under load, so a sapphire window stays the fix.
[hf_window] The tube's window is a flat section of the quartz itself, and it stays well inside quartz's limit. A second heater in the cell would nearly double the stress in its viewport, to about 15 megapascals.

### 14. Gas on

- **Source:** `closeup_3_gas`; ping J: `out/figures/chem_preheat.png`, `out/figures/inlet_seals.png`, RISK-312; child 1: RISK-349

[c3] Then the carbon gas goes on: Alicat flow controllers meter ethylene and hydrogen through the preheating tube furnace.
[chem_preheat] The preheater's job is chemistry: it raises the acetylene at the catalyst twentyfold and leaves the coupon's temperature alone.
[hf_gas] In the hot-wall tube, each curve follows the gas on its way to the coupon: hot in the preheater, cooler in the gap between the furnaces, then hot again around the coupon. The blue curve, at 750 degrees, is the hottest preheat the model found usable.
[inlet_seals] The preheater also heats the inlet. In the cell as drawn, the coupling that grips the quartz tube settles near 300 degrees, past its O-ring's 204. The fix proposed is a water-cooled adapter, with a thermocouple there in the first heater test.

### 15. Growth and height imaging

- **Source:** `closeup_4_growth`, `closeup_5_imaging`, `insitu_height_error` (ping C); `design/in-situ/`; child 1: `c_imaging.mp4` (QZWUZAPzYOc), `design/growth/options/cad/out/report_c.md`

[c4] On the hot coupon the iron breaks into particles a few nanometers across. Each active particle grows a nanotube, and the crowded tubes push each other up into a forest. This curve is an illustration; there is no BYU data yet.
[c5] Through a side viewport, an Allied Vision Alvium camera with a telecentric lens reads the forest's height from its silhouette.
[c_imaging] In the hot-wall tube, the camera looks through two slots in the growth furnace, with a blue backlight on the far side.
[insitu_height_error] In simulated frames with shimmer, vibration and blur, its heights are off by 0.9 micrometers, against the 2 allowed. A first test will measure the real noise at growth temperature.

### 16. Termination, cool-down and the indent

- **Source:** `closeup_6_termination`, `termination_discrimination`, `closeup_7_cooldown`, `closeup_9_indent`, `indent_lu2012` (ping C); `operations/data/params.yaml` (cycle); child 1: `design/growth/options/cycle-time.md`, `img/cycle_time.png`

[c6] Growth slows and stops as the particles die. Do the tubes slow together, or drop out one by one? That's one of the science questions.
[termination_discrimination] We simulated six ways growth can stop, eight runs each. Height alone names the right one in 33 of the 48 runs; adding the forest's mass, from an optional balance, names it in all 48.
[c7] Ethylene off, argon purge, heater off: the coupon is down to 129 degrees in 17 minutes. Letting the carrier cool to 60 before the robot takes it makes a whole run about 65 minutes.
[cycle_time] In the tube, nothing waits for the furnace to cool: the sled cools in the load lock while the furnace stays hot. That puts a run at 32 to 53 minutes, around the 45 we asked for, an estimate until a mock-up times it.
[c9] At our indenter, a Thorlabs stage lowers a flat punch into the forest. A 100 gram load cell reads the force, a laser reads the depth, and a piezo can oscillate the punch.
[indent_lu2012] Fitted only to a published compression test, our forest model predicts a flat-punch test on the same forest with no retuning: 0.58 megapascals, inside the 0.50 to 0.60 that Lu and coworkers measured.

## The coupons and their catalyst

### 17. Buy the coupons, or make them

- **Source:** `design/substrate/` (ping I): evaporator clip W8GmTF9kDoo (`cad/out/clip/evaporator_concept.mp4`), `research/vendor_survey_raw.md`, `out/throughput.md`, `bom.csv`; DEC-201 to DEC-203

[evap_load] Every run needs a fresh coupon with a chosen catalyst, and none of the 17 vendors we checked sells iron at a thickness we pick. So one concept builds coupon-making into the loop: the robot loads eight carriers, face down, into a load lock.
[evap_dep] One electron-beam gun lays down alumina, then iron, without opening to air; a thermal evaporator can't make the alumina. A crystal monitor sets each thickness, and sliding a coupon across the opening's edge grades the iron from half a nanometer to two, with no lithography.
[evap_cost] A batch of eight takes 71 minutes in the model: nearly a thousand coupons a week, against the 154 the cell can use. At 137 to 181 thousand dollars in parts, it stays a budget option.

### 18. One coupon format

- **Source:** `design/substrate/figs/out/coupon_count.png`, DEC-201 (ping I); `simulation/coupled-cht/out/uniform_zone.csv` (ping J)

[coupon_count] So the proposal is one carrier everywhere, with one 15 millimeter coupon: 21 from a 100 millimeter wafer, and room for nine indents where the tests need four. The 3D model says its catalyst square should be 10 to 12 millimeters.

### 19. Measuring the catalyst

- **Source:** `metrology/` (ping F-metrology): `figures/precision_vs_price.png`, `figures/station.png`, REQ-251, DEC-251, DEC-252; Noda et al., Jpn. J. Appl. Phys. 46, L399 (2007), doi:10.1143/JJAP.46.L399, Fig. 2b (v4's `factcheck.md`)

[metro_price] On an iron gradient, Noda's group saw forests go from 0.1 to 1 millimeter tall between 0.36 and 0.43 nanometers of iron, so the films need measuring to about a twentieth of a nanometer. On a finished coupon, a calibrated ellipsometer can do that; stylus profilers and X-ray reflectivity can't.
[metro_station] The proposal is a Film Sense FS-8 ellipsometer on a small station the robot loads, where a Zaber stage scans each coupon's wedge in about a minute. A few outside measurements a year keep it honest.

## How many forests a year

### 20. The year, step by step

- **Source:** `operations/` (ping H): `figures/out/cards/forests_per_year_1.png` to `_9.png`, `out/summary.json`, `out/results.json`, `data/params.yaml`

[fpy_1] Here is the year, from 200 simulated years of operation of today's cell. A run takes 65 to 68 minutes, so a year with no stops would hold about 7,700 runs.
[fpy_2] The biggest loss: a fault at night or on a weekend waits for people to come in. That costs about a thousand runs.
[fpy_5] Maintenance and self-tests cost about 500, mostly swapping the quartz tube every 50 runs. Waiting for spare parts costs about 300, and the repairs themselves about 100.
[fpy_8] After a few dozen runs cut short or waiting on an empty hotel, that leaves about 5,700 tested forests a year, and 5,000 to 6,100 in nine years out of ten. The limit is people: anything that goes wrong waits for staffed hours.
[fpy_9] That needs a bigger hotel and BYU's approval to run unattended. With the hotel as drawn, it's 4,600. With someone present for every run, 1,400. The hot-wall tube's shorter runs haven't been put through this model yet.

### 21. Where people come in

- **Source:** `operations/figures/out/typical_week.mp4` (ping H), `out/people.md`, `figures/out/hotel_footprint.png`, `out/hotel.md`

[typical_week] In a typical simulated week, people work about 23 hours, all on weekdays between 8 and 5: making coupons, restocking the hotel, swapping the quartz tube. A weekend fault waits for Monday.
[hotel_footprint] A weekend needs 61 pockets, so three copies of today's 24-pocket plate go along the first bench.

### 22. What a year costs

- **Source:** `operations/out/costs.md`, `figures/out/cost_breakdown.png` (ping H)

[cost_breakdown] Running it costs 74 to 139 thousand dollars a year, or 13 to 25 dollars a tested forest, kept by category. People put in about 1,300 hours a year: about 870 undergraduate hours, and 190 from a graduate student, a fifth of one half-time assistantship.

## Models and checks

### 23. Why simulate atoms

- **Source:** `media/narrated/2026-12-13-v4/cards.py` (`mlip_why`); v4's `factcheck.md`; `media/figures-v3/out/mlip_ranking.json`, `md_activation.json`, `gpu_hours.json` (ping C, run 11 of PR 42)

[mlip_why] Why simulate atoms? To learn how growth stops. Each way it can stop leaves its own mark in what this instrument records. If carbon smothers the iron particles, growth stops sooner when it starts faster; if the iron is lost into the alumina, the carbon feed doesn't matter. Machine-learned potentials, fitted to quantum calculations, can follow one particle for tens of nanoseconds, too long for quantum calculations alone.
[mlip_ranking] We scored 18 published potentials against quantum calculations. None meets every tolerance; our pick is the best at breaking the carbon-carbon bond on iron, the step that turns the gas into carbon.
[md_activation] Its first runs find even the hardest step of ethylene breaking down on iron far easier than real growth, so something else slows real forests, such as carbon covering the particle.
[gpu_hours] Runs on BYU's supercomputer now feed carbon at three rates to find where a particle gets covered. The instrument can then test that by sweeping the ethylene at a fixed temperature.

### 24. Letting software choose the next recipe

- **Source:** `media/figures-v3/out/closed_loop_vs_grid.png` (ping C), `simulation/growth-kinetics/`

[closed_loop_vs_grid] In simulation, letting a model choose each recipe beats a fixed grid: after 30 runs, its best recipe grows 76 percent of the best height, the grid's 42. Thirty runs take this cell about a day and a half.

## The cell against a hand-run furnace

### 25. The digital twin: one year, then ten

- **Source:** issue 72's digital twin, as in v4 (`twin_numbers.json`: child 6 at 364e669, child 3 at bb1cd83); PRELIMINARY

[twin_1] A digital twin, still preliminary, runs a year of this lab against a tube furnace run by hand. The cell grows forests 56 percent of the year, the furnace 10, so it tests about 18 times as many, at 40 dollars a forest against 267, though it costs more each year.
[twin_3] A second model, run for ten simulated years, gives the cell a smaller lead: 11 times as many tested forests for 1.7 times the cost, or 31 dollars a tested forest against 205. By hand, about two thirds of the money pays for people's time; in the cell, about two thirds buys supplies and equipment.
[twin_2] It doesn't win everything. If the tallest forest only needs the water set right, a furnace with a bubbler gets within 5 percent of it in 14 of 16 simulated tries, the cell in 6. The gap is how the cell picks recipes, so that's what we'd tune next.

## Cost and the proposal

### 26. Parts and the request

- **Source:** `bom/cost.md` as rolled up on `claude/v4-mechanical-fixes` at 9891533 (today's cell with child 2's supports and cooling lines; child 1's option lines are qty 0); `bom/budget.yaml`; NSF 27-500; child 1: `design/growth/options/bom-delta.md`

[cost_parts] With the chiller and the new supports, the parts list comes to 304 to 475 thousand dollars, the robot cell close to half. Six placeholder prices waiting on quotes make up half of the high end. The hot-wall tube would add 12 to 43 thousand.
[cost_request] With people and indirect costs, the recommended request is about 790 thousand to 1.18 million dollars, under the 1.4 million line above which NSF also asks for regional or national impact. With indirect costs on the parts too, it could reach 1.45 million.

### 27. The custom indenter, against buying one

- **Source:** `proposal/strategy/out/indenter_cost.png`, `commercial-indenters.md` (ping K); `design/mechanical/bom.csv`

[indenter_cost] Purchase records show a commercial nanoindenter at 115 to 601 thousand dollars, and a benchtop tester at 12 to 77 thousand. Our station's parts and shop time come to 17 to 20 thousand. It can't resolve nanometers, but these forests are millimeters tall, and its 25 millimeter stroke can crush them.

### 28. Which NSF unit, and the setup plan

- **Source:** `proposal/strategy/` (ping K): `out/divisions_card.png`, `divisions.md`, DEC-184; `out/setup_gantt.png`, `setup-plan.md`, DEC-525

[divisions_card] We'd name Materials Research first, since 9 of the 21 science questions ask how growth sets a forest's structure, and CMMI second, for the 10 on mechanics.
[setup_gantt] All three tests get set up in parallel: about 15 weeks from the go-ahead, set by a six-week wait for one motor controller.

## Questions for Rob and Brian

### 29. Sixteen questions, one at a time

- **Source:** `docs/overview.md` section 8; the reports of pings F, H, I, K and F-metrology on PR 70; DEC-184, DEC-201, DEC-202; child 2's `site-requirements.md`; questions 12 to 16 from `research/edison/2026-12-15-cold-vs-hot-wall/README.md` section 6 and child 1's card 12

[q1] Here are our questions, each on screen with its number, so you can answer at that time. First, Rob: the whole design traces back to the science questions you keep.
[q2] We'd match the first recipes to what your group grows now.
[q3] Fifteen millimeters keeps the catalyst within ten degrees on this heater, and fits the robot, the camera and the indenter.
[q4] With no lithography, a wedge or stripes would let the loop vary the iron on every coupon.
[q5] The evaporator's parts cost 137 to 181 thousand dollars; it saves about 190 hours of hand work a year.
[q6] Run unattended, the cell tests about 5,700 forests a year; run only while someone is present, about 1,400.
[q7] The plan gives 15 weeks from the go-ahead, mostly student time.
[q8] The thickness stations are sized to that number, so it sets what they cost.
[q9] The proposal has to name the team, and someone has to keep the checks and training current.
[q10] This sets who reviews the proposal.
[q11] The checklist for Facilities lists what we need to know about each room.
[q12] Rob, the last five are about your concern. Your answers decide whether the cell stays in the running.
[q13] This tells us which failure to test for first, and how to read the coupon's temperature.
[q14] That spread is the yardstick the instrument has to beat.
[q15] If a probe has to touch the growing forest, a tube furnace can't do that, and we'd need a cold window over a hot zone.
[q16] The first camera test needs no change to your furnace.

## How to comment

### 30. Comment with a timestamp

- **Source:** YouTube turns a time such as 2:35 in a comment into a link to that moment (v3's `factcheck.md` row 23)

[feedback] To answer, or to tell us something is wrong or unclear, start a comment with the time on the video's clock, like this. Each time becomes a link to that moment. Thanks for watching.
