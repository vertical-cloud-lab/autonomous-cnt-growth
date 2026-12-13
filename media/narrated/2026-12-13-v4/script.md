# Narrated status v4, 2026-12-13: script

For Rob Davis and Brian Jensen. This replaces v3 ([9ttOTTqbNMw](https://www.youtube.com/watch?v=9ttOTTqbNMw),
script in `media/narrated/2026-12-12-v3/`) and answers Sterling's 18 timestamped comments on it (listed in the
README, comment by comment): construction first (the parts out of their boxes, then the chamber build), the lab
as it really is (two benches and a fume hood), the docking gap fixed, more close-ups, no flicker, the MLIP work
with its reason, an honest forests-a-year number with its limiting factor, costs by category, the coupons and
their catalyst, the NSF units, and each open question on screen for at least 5 s with its number.

How `narrate.py` and `build_video.py` read this file (same format as v3):

- `##` lines are YouTube chapters; `###` lines are scenes.
- Each line that starts with `[key]` is one beat: the narration after the key is spoken while the shot `key`
  (defined in `build_video.py`'s `SHOTS` table) fills the screen.
- Every shot is a whole 1920 x 1080 frame with its own title, tool names and REAL, RENDER or SIMULATED tag: the
  clips and stills of the runs on PR 70 and the cards from `cards.py`. Nothing is cropped or zoomed.
- The narrator never reads a figure's title; it says what the picture shows and why it matters. The question
  cards are the exception the comments asked for: each shows its question, numbered, and the narration gives
  the reason behind it.

Numbers are from the records named under each scene. Everything shown is a render, a simulation or published
data: nothing is built, ordered or approved.

## What it is for

### 1. Opening

- **Source:** `docs/overview.md` sections 1 and 3; `design/lab-layout/` (ping F, overview clip NcJe108tX54)

[lab_overview] This is the fourth status update on the autonomous carbon nanotube forest instrument. Nothing is built yet: the gray tag on each picture says whether it's a render, a simulation or real data. The instrument grows a forest, reads its height as it grows, tests it beside the reactor, and lets software pick the next recipe. Rob's question still drives each choice: what can it do that a commercial CVD furnace can't?

## The parts, out of their boxes

### 2. Every part we would buy

- **Source:** `media/parts-kit/` (ping G): full cut YX33mS3i3WU, `out/full/steps.json`, `out/kit.json`, `out/growth/steps.json`, `out/robotics/steps.json`

[kit_open] It starts with the parts. Here is every part we'd buy, 309 lines from 34 vendors, each out of its vendor's box with its part number and price.
[kit_growth] The growth module is 125 lines, 50 to 60 thousand dollars: an MTI tube furnace, Lesker vacuum parts, a HeatWave heater, Alicat flow controllers and Swagelok valves.
[kit_robot] The robot cell is the biggest kit, mostly the MiR250 base and UR12e arm, a placeholder price until a distributor quotes it.
[kit_total] These bought parts come to 264 to 383 thousand dollars; machined parts, wiring, tools and services make up the rest.

### 3. Real threads and makers' marks

- **Source:** `media/parts-kit/out/marks/` (ping G, clip c7hM7PXaPX8); `design/integrated/fidelity/vendor_vs_reconstruction.md`; `cad/library/standards/THREADS.md`, `MARKINGS.md`

[marks] Library parts now carry real threads and makers' marks. Checked against the makers' own CAD, 54 of 113 parts match within every tolerance, up from 32.

## How the reaction chamber is built

### 4. The reaction chamber

- **Source:** `design/build-animations/` (ping B): reaction chamber clip AOsjXiKSUSM, `out/reaction-chamber/steps.json`; `design/growth/build/ASSEMBLY.md`; v3's step choices, read again with OCR

[rc_stands] Now the reaction chamber. Two stands are machined from aluminum bar and screwed to the deck, and a stainless six-way cross sits on them.
[rc_stage] The heater stage, built on the bench first, rises into the bottom port on a flange that carries its power and thermocouple pins.
[rc_gaskets] Each ConFlat port seals with a new copper gasket, used once. The bolts are drawn up evenly, a little at a time, until the flanges meet.
[rc_inlet] Adapters on the side ports take the gas inlet and the exhaust.
[rc_coil] A soft copper coil carries cooling water around the cross.
[rc_gate] The front port gets a pneumatic gate valve. The robot loads every run through it.
[rc_furnace] The tube furnace that preheats the gas sits on shims, so its quartz tube lines up with the inlet.
[rc_gauges] A pressure gauge and a hygrometer go on the exhaust side.
[rc_leak] A dry scroll pump goes on the shelf below. Last comes the leak check: pump down to 1 torr, close the valve, and watch for 10 minutes. The cell passes if the pressure rises less than 4 millitorr a minute.

### 5. Shop programs, wiring and tools

- **Source:** `fab/` (ping E): FP-01 clip O4VFE1SYSoY, FP-26 clip _5DYZqFcQRU, `fab/README.md`, DEC-992; `electronics/` (harness clip DQHplrCvWH8, `connections.csv`, `pinouts.md`, DEC-995); `tools/tools.csv`, `tools/bom-tools.csv`

[cam_post] The 39 parts for BYU's machine shop each have a FreeCAD program, tried first by cutting a computer model of the stock. This heater-stage post takes two lathe operations and one mill setup.
[cam_spacer] Those checks changed a design: the purge spacer would need a five-and-a-quarter-inch bar and a groove too narrow for the shop's 3 millimeter blade, so we'd buy a catalog spool instead.
[harness] The wiring is seven harnesses, 638 conductors, each with its gauge, length, ends and label, and no custom circuit board. Building and servicing it all takes 49 tools; the 13 we'd buy cost about 4,200 to 5,000 dollars.

### 6. The other custom pieces

- **Source:** the heater-stage, gas-panel, imaging-mounts, at-line indenter, in-situ probe, robot-fixtures and enclosures clips (ping B)

[b_heater] The heater stage clamps the button heater between molybdenum heat shields.
[b_gas] The gas panel carries the valves and five flow controllers on one plate.
[b_imaging] The camera and lens mount on one side of the cell, the backlight on the other.
[b_atline] Our custom indenter hangs the piezo, load cell and punch from an aluminum column.
[b_probe] The in-situ probe pushes a quartz rod into the forest while it grows.
[b_fixtures] Custom fingers grip each carrier by notches in its sides.
[b_enclosures] And the controls box and safety panel go together on DIN rails.

## The lab and the robot

### 7. Two benches and a hood

- **Source:** `design/lab-layout/` (ping F; agent-proposed, not yet compared with the real room): `out/floor_area_before_after.png`, `out/layout_search.json`, `out/room_calcs.json` (oxygen), `bom.csv` LL1 to LL3, DEC-930 to DEC-938; OSHA 29 CFR 1910.146(b) (19.5 %)

[floor_area] Modeled on Rob's lab, with two long benches and a fume hood, the cell fits in 27.9 square meters, a fifth less than our first plan; the robot's turning circle and corridor set that size. In a room this small, one argon cylinder let out would bring the oxygen down to 18.65 percent, below OSHA's 19.5, so an oxygen monitor is required.

### 8. A fresh coupon to the growth module

- **Source:** S1 on the lab plan (ping F, -yQtbAJKs0E and l1VZjr1746A); DEC-711, DEC-524

[s1_cad] Two choices are settled: a UR12e arm on a MiR250 base, and our own indenter. Here the Robotiq Hand-E gripper lifts a fresh coupon's carrier from the sample hotel and sets it on the growth module's load-lock tray.
[s1_mujoco] Each move is planned once and run twice: an exact collision check in CAD, and MuJoCo, a physics simulator, where the fingers must really hold the carrier.

### 9. The grown forest to the indenter

- **Source:** S2 on the lab plan (ping F, ZpkKmkxU-Rc); DEC-714 (load shuttle, proposed)

[s2_tray] After growth, the module pushes its tray out, and the gripper lifts the forest off it.
[s2_seat] At the indenter, a Zaber stage slides the seat out from under the punch so the robot can place the forest from above, then carries it back.

### 10. Back to the archive, then the charger

- **Source:** S3 and S4 on the lab plan (ping F, t4ZL6yPkBvs, KZIfSn59Rrc); the charging-spot clip (ping G, Swgyo0bvYxo); DEC-716; `design/lab-layout/out/cell/results.json`

[s3_cad] After the test, the forest goes back to an archive pocket in the hotel.
[dock_cad] In version three the robot stopped 13 millimeters short of its charger, a number typed in and never checked. Now it docks as MiR specifies: its pads rest on the charger's contacts with 5.4 millimeters to spare, and 2.4 at the worst docking error MiR quotes.
[checks] Across about 42,000 checked positions in all four trips, nothing collides; the closest pass is 2.3 millimeters, and all nine faults we planted were caught.

## One growth run, up close

### 11. The coupon on the heater

- **Source:** `media/figures-v3/growth_closeup/` (ping C); `simulation/coupled-cht/` (ping J): `out/figures/coupon_sizes.png`, `out/uniform_zone.csv`

[c1] Now one run, close up. A silicon coupon coated with alumina and iron rides on a quartz carrier onto the HeatWave heater.
[coupon_sizes] A new 3D model solves the gas and the solids together. The heater's hot zone is smaller than a 20 millimeter coupon, so its corners run 60 degrees colder than its center; a 15 millimeter coupon spans 12 degrees, a 10 millimeter one 7.5.

### 12. Heat-up

- **Source:** `closeup_2_heatup`; ping J's heat-up clip OHe7TkZMkos, `out/coupled/heatup_h2ar60.json`, `out/figures/viewport_stress.png`, `out/stress/`

[c2] The heater ramps in hydrogen and argon, and the coupon lags behind it.
[cht_heatup] Here gas and metal swap heat every 20 seconds as the heater ramps. After 15 minutes the coupon is at 765 degrees, 13 below the older model, which had to guess how much the gas cools it.
[viewport_stress] Solved this way, the viewport glass reaches 7.9 megapascals at its rim, above the 4 to 6 allowed for glass under load, so a sapphire window stays the fix.

### 13. Gas on

- **Source:** `closeup_3_gas`; ping J: `out/figures/chem_preheat.png`, `out/figures/inlet_seals.png`, RISK-312

[c3] Then the carbon gas goes on: Alicat flow controllers meter ethylene and hydrogen through a tube furnace that preheats them.
[chem_preheat] The preheater is there for the chemistry: a chemistry model says it raises the acetylene at the catalyst from 29 to 576 parts per million, and it leaves the coupon's temperature alone.
[inlet_seals] It also heats the inlet. The coupling that grips the quartz tube settles near 300 degrees here, and above 240 in every preheated case we ran, past its O-ring's 204. The fix proposed is a water-cooled adapter, with a thermocouple there in the first heater test.

### 14. Growth and height imaging

- **Source:** `closeup_4_growth`, `closeup_5_imaging`, `insitu_height_error` (ping C); `design/in-situ/`

[c4] On the hot coupon the iron breaks into particles a few nanometers across. Each active particle grows a nanotube, and the crowded tubes push each other up into a forest. This curve is an illustration; there is no BYU data yet.
[c5] Through a side viewport, an Allied Vision Alvium camera with a telecentric lens reads the forest's height from its silhouette.
[insitu_height_error] In simulated frames with shimmer, vibration and blur, its heights are off by 0.9 micrometers, against the 2 allowed. A first test will measure the real noise at growth temperature.

### 15. Termination, cool-down and the indent

- **Source:** `closeup_6_termination`, `termination_discrimination`, `closeup_7_cooldown`, `closeup_9_indent`, `indent_lu2012` (ping C); `operations/data/params.yaml` (cycle)

[c6] Growth slows and stops as the particles die. Do the tubes slow together, or drop out one by one? That's one of the science questions.
[termination_discrimination] We simulated six ways growth can stop, eight runs each. Height alone names the right one in 33 of the 48 runs; adding the forest's mass, from an optional balance, names it in all 48.
[c7] Ethylene off, argon purge, heater off: the coupon is down to 129 degrees in 17 minutes. Letting the carrier cool to 60 before the robot takes it makes a whole run about 65 minutes.
[c9] At our indenter, a Thorlabs stage lowers a flat punch into the forest. A 100 gram load cell reads the force, a laser reads the depth, and a piezo can oscillate the punch.
[indent_lu2012] Fitted only to a published compression test, our forest model predicts a flat-punch test on the same forest with no retuning: 0.58 megapascals, inside the 0.50 to 0.60 that Lu and coworkers measured.

## The coupons and their catalyst

### 16. Buy the coupons, or make them

- **Source:** `design/substrate/` (ping I): evaporator clip W8GmTF9kDoo (`cad/out/clip/evaporator_concept.mp4`), `research/vendor_survey_raw.md`, `out/throughput.md`, `bom.csv`; DEC-201 to DEC-203

[evap_load] Every run needs a fresh coupon with a chosen catalyst, and none of the 17 vendors we checked sells iron at a thickness we pick. So one concept builds coupon-making into the loop: the robot loads eight carriers, face down, into a load lock.
[evap_dep] One electron-beam gun lays down alumina, then iron, without opening to air; a thermal evaporator can't make the alumina. A crystal monitor sets each thickness, and sliding a coupon across the opening's edge grades the iron from half a nanometer to two, with no lithography.
[evap_cost] A batch of eight takes 71 minutes in the model: nearly a thousand coupons a week, against the 154 the cell can use. At 137 to 181 thousand dollars in parts, it stays a budget option.

### 17. One coupon format

- **Source:** `design/substrate/figs/out/coupon_count.png`, DEC-201 (ping I); `simulation/coupled-cht/out/uniform_zone.csv` (ping J)

[coupon_count] So the proposal is one carrier everywhere, with one 15 millimeter coupon: 21 from a 100 millimeter wafer, and room for nine indents where the tests need four. The 3D model says its catalyst square should be 10 to 12 millimeters.

### 18. Measuring the catalyst

- **Source:** `metrology/` (ping F-metrology): `figures/precision_vs_price.png`, `figures/station.png`, REQ-251, DEC-251, DEC-252; Noda et al., Jpn. J. Appl. Phys. 46, L399 (2007), doi:10.1143/JJAP.46.L399, Fig. 2b (gradient samples, 10 min; see `factcheck.md`)

[metro_price] On an iron gradient, Noda's group saw forests go from 0.1 to 1 millimeter tall between 0.36 and 0.43 nanometers of iron, so the films need measuring to about a twentieth of a nanometer. On a finished coupon, a calibrated ellipsometer can do that; stylus profilers and X-ray reflectivity can't.
[metro_station] The proposal is a Film Sense FS-8 ellipsometer on a small station the robot loads, where a Zaber stage scans each coupon's wedge in about a minute. A few outside measurements a year keep it honest.

## How many forests a year

### 19. The year, step by step

- **Source:** `operations/` (ping H): `figures/out/cards/forests_per_year_1.png` to `_9.png`, `out/summary.json`, `out/results.json`, `data/params.yaml`

[fpy_1] Here is the year, from 200 simulated years of operation. A run takes 65 to 68 minutes, so a year with no stops would hold about 7,700 runs.
[fpy_2] The biggest loss: a fault at night or on a weekend waits for people to come in. That costs about a thousand runs.
[fpy_5] Maintenance and self-tests cost about 500, mostly swapping the quartz tube every 50 runs. Waiting for spare parts costs about 300, and the repairs themselves about 100.
[fpy_8] After a few dozen runs cut short or waiting on an empty hotel, that leaves about 5,700 tested forests a year, and 5,000 to 6,100 in nine years out of ten. The limit is people: anything that goes wrong waits for staffed hours.
[fpy_9] That needs a bigger hotel and BYU's approval to run unattended. With the hotel as drawn, it's 4,600. With someone present for every run, 1,400.

### 20. Where people come in

- **Source:** `operations/figures/out/typical_week.mp4` (ping H), `out/people.md`, `figures/out/hotel_footprint.png`, `out/hotel.md`

[typical_week] In a typical simulated week, people work about 23 hours, all on weekdays between 8 and 5: making coupons, restocking the hotel, swapping the quartz tube. A weekend fault waits for Monday.
[hotel_footprint] A weekend needs 61 pockets, so three copies of today's 24-pocket plate go along the first bench.

### 21. What a year costs

- **Source:** `operations/out/costs.md`, `figures/out/cost_breakdown.png` (ping H)

[cost_breakdown] Running it costs 74 to 139 thousand dollars a year, or 13 to 25 dollars a tested forest, kept by category. People put in about 1,300 hours a year: about 870 undergraduate hours, and 190 from a graduate student, a fifth of one half-time assistantship.

## Models and checks

### 22. Why simulate atoms

- **Source:** `media/narrated/2026-12-13-v4/cards.py` (`mlip_why`); `factcheck.md`; `media/figures-v3/out/mlip_ranking.json`, `md_activation.json`, `gpu_hours.json` (ping C, run 11 of PR 42)

[mlip_why] Why simulate atoms? To learn how growth stops. Each way it can stop leaves its own mark in what this instrument records. If carbon smothers the iron particles, growth stops sooner when it starts faster; if the iron is lost into the alumina, the carbon feed doesn't matter. Machine-learned potentials, fitted to quantum calculations, can follow one particle for tens of nanoseconds, too long for quantum calculations alone.
[mlip_ranking] We scored 18 published potentials against quantum calculations. None meets every tolerance; our pick is the best at breaking the carbon-carbon bond on iron, the step that turns the gas into carbon.
[md_activation] Its first runs find even the hardest step of ethylene breaking down on iron far easier than real growth, so something else slows real forests, such as carbon covering the particle.
[gpu_hours] Runs on BYU's supercomputer now feed carbon at three rates to find where a particle gets covered. The instrument can then test that by sweeping the ethylene at a fixed temperature.

### 23. Letting software choose the next recipe

- **Source:** `media/figures-v3/out/closed_loop_vs_grid.png` (ping C), `simulation/growth-kinetics/`

[closed_loop_vs_grid] In simulation, letting a model choose each recipe beats a fixed grid: after 30 runs, its best recipe grows 76 percent of the best height, the grid's 42. Thirty runs take this cell about a day and a half.

## The cell against a hand-run furnace

### 24. The digital twin: one year, then ten

- **Source:** issue 72's digital twin, child 6's comparison (PRELIMINARY), branch `claude/twin-compare` at 364e669: `twin/report/out/twin/tables.md`, `twin/report/out/twin/fig/cost_by_category.png`, `twin/report/README.md` ("Where the autonomous lab doesn't win"); and child 3's ten-year costs (supply and economics, PRELIMINARY), branch `claude/twin-econ` at bb1cd83: `twin/econ_out/facility_cost_by_year.md` (16 runs of 10 years, middle prices from `twin/prices.csv`, capital amortized every year); the numbers used are copied, with their files, into `twin_numbers.json`

[twin_1] A digital twin, still preliminary, runs a year of this lab against a tube furnace run by hand. The cell grows forests 56 percent of the year, the furnace 10, so it tests about 18 times as many, at 40 dollars a forest against 267, though it costs more each year.
[twin_3] A second model, run for ten simulated years, gives the cell a smaller lead: 11 times as many tested forests for 1.7 times the cost, or 31 dollars a tested forest against 205. By hand, about two thirds of the money pays for people's time; in the cell, about two thirds buys supplies and equipment.
[twin_2] It doesn't win everything. If the tallest forest only needs the water set right, a furnace with a bubbler gets within 5 percent of it in 14 of 16 simulated tries, the cell in 6. The gap is how the cell picks recipes, so that's what we'd tune next.

## Cost and the proposal

### 25. Parts and the request

- **Source:** `bom/cost.md` (roll-up of the 13 subsystem BOMs on this branch); `bom/budget.yaml`; NSF 27-500

[cost_parts] The parts list now comes to 300 to 471 thousand dollars, the robot cell close to half. Six placeholder prices waiting on quotes make up half of the high end.
[cost_request] With people and indirect costs, the recommended request is 790 thousand to 1.18 million dollars, under the 1.4 million line above which NSF also asks for regional or national impact. With indirect costs on the parts too, it could reach 1.44 million.

### 26. The custom indenter, against buying one

- **Source:** `proposal/strategy/out/indenter_cost.png`, `commercial-indenters.md` (ping K); `design/mechanical/bom.csv`

[indenter_cost] Purchase records show a commercial nanoindenter at 115 to 601 thousand dollars, and a benchtop tester at 12 to 77 thousand. Our station's parts and shop time come to 17 to 20 thousand. It can't resolve nanometers, but these forests are millimeters tall, and its 25 millimeter stroke can crush them.

### 27. Which NSF unit, and the setup plan

- **Source:** `proposal/strategy/` (ping K): `out/divisions_card.png`, `divisions.md`, DEC-184; `out/setup_gantt.png`, `setup-plan.md`, DEC-525

[divisions_card] We'd name Materials Research first, since 9 of the 21 science questions ask how growth sets a forest's structure, and CMMI second, for the 10 on mechanics.
[setup_gantt] All three tests get set up in parallel: about 15 weeks from the go-ahead, set by a six-week wait for one motor controller.

## Questions for Rob and Brian

### 28. Eleven questions, one at a time

- **Source:** `docs/overview.md` section 8 (questions 1, 3, 48, 49); the reports of pings F, H, I, K and F-metrology on PR 70 (what each needs from Rob or Brian); DEC-184, DEC-201, DEC-202

[q1] Here are our questions, each on screen with its number, so you can answer at that time. First, Rob: the whole design traces back to the science questions you keep.
[q2] We'd match the first recipes to what your group grows now.
[q3] Fifteen millimeters keeps the catalyst within ten degrees on this heater, and fits the robot, the camera and the indenter.
[q4] With no lithography, a wedge or stripes would let the loop vary the iron on every coupon.
[q5] The evaporator adds 137 to 181 thousand dollars in parts and saves about 190 hours of hand work a year.
[q6] About 5,700 tested forests a year with unattended runs; about 1,400 without.
[q7] The plan gives 15 weeks from the go-ahead, mostly student time.
[q8] The thickness stations are sized to that number, so it sets what they cost.
[q9] The proposal has to name the team, and someone has to keep the checks and training current.
[q10] This sets who reviews the proposal.
[q11] The cell fits in about 28 square meters; the floor plan would settle the exhaust, power and doors.

## How to comment

### 29. Comment with a timestamp

- **Source:** YouTube turns a time such as 2:35 in a comment into a link to that moment (as third-party guides describe it; v3's `factcheck.md` row 23)

[feedback] To answer, or to tell us something is wrong or unclear, start a comment with the time on the video's clock, like this. Each time becomes a link to that moment. Thanks for watching.
