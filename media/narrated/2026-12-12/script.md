# Narrated status, 2026-12-12: script

For Rob Davis and Brian Jensen. One paragraph per scene, read by Kokoro (82M, voice `af_heart`,
speed 1.0); each scene's visuals last exactly as long as its paragraph. `build_video.py` reads this
file: `##` lines are YouTube chapters, `###` lines are scenes, the **Title** is the only text drawn
on screen besides the **Tag** (what the image is), and the paragraph is the narration. Numbers are
from the records named under each scene, rounded to about 1 to 3 %. Everything shown is a render,
a simulation or published data: nothing is built, ordered or approved.

## What it is for

### 1. Opening

- **Visual:** the finished cell, from the start of PR 46's visibility-planned assembly render (`design/integrated/out/still_cell.png` at 4a87ace), slow push in
- **Title:** Grow, measure, test, decide
- **Tag:** Render, not a photo
- **Source:** `docs/overview.md`, sections 1 and 3

This is where the autonomous carbon nanotube forest instrument stands on December 12th. Everything here is a render, a simulation or published data; nothing is built or ordered. Each choice answers Rob's question: what can this instrument do that a commercial CVD system can't? Our answer: measure and test the same forest during and right after growth, many times over, with no one in the loop.

### 2. The growth-then-test loop

- **Visual:** six stills of one simulated run from the control stack: load, purge, growth, unload, indentation, store (`control/viz/out/baseline-contact.png`), then the growth still (`baseline-still.png`)
- **Title:** One run, start to finish
- **Tag:** Simulation on simulated devices
- **Source:** `control/viz/out/SOURCES.md`

Each run goes the same way. The robot loads a coupon, and a forest grows while a camera reads its height every second. Minutes later a test station indents it, and the software picks the next recipe, inside limits a person approves. The whole loop already runs on simulated devices.

## The integrated cell

### 3. Assembly with the real parts

- **Visual:** clips from PR 46's assembly render (`design/integrated/out/assembly.mp4` at 4a87ace, video UNrAEQ3AlH4): the stage rising into the cross with the cross cut open, the exhaust going in behind a see-through cross, the robot carrying a sample, then the cell exploded by subsystem
- **Title:** Built from the makers' drawings
- **Tag:** Render, not a photo
- **Source:** PR 46 (`design/integrated/out/visibility.md`), PR 40

Here's the whole cell, assembled in order from the subsystem models. The camera is planned so each part stays in view as it goes in: parts in front turn see-through, and the cell is cut open when a joint would be hidden. The parts we buy, like the MTI furnace and the robot, are drawn from the makers' own drawings.

## The modules

### 4. Growth cell and gas panel

- **Visual:** the growth module render (`design/growth/cad/img/overview.png`), then the gas panel going in (assembly render)
- **Title:** Gas and substrate heated separately
- **Tag:** Render, not a photo
- **Source:** `design/growth/README.md`

The growth module is a hybrid reactor. A tube furnace preheats the gas, and the substrate sits on its own heater in a water-cooled cross, so the two temperatures are set independently. Five mass flow controllers feed the gases, and a gate valve lets the robot in.

### 5. In-situ height imaging

- **Visual:** the cold-wall cell with the camera's field of view (`design/in-situ/cad/out/coldwall_closeup.png`), then the simulated growth view (`growth_sim.mp4`)
- **Title:** Height every second
- **Tag:** Render, not a photo
- **Source:** `design/in-situ/options.md`

A telecentric camera looks through the side window and reads forest height in a 14 by 11 millimeter field, up to 53 frames a second. Weighing the forest while it grows is the distinctive option, and a proof-of-concept test decides it.

### 6. Mechanical testing

- **Visual:** the at-line station render (`design/mechanical/cad/out/atline_station.png`), then its animation (`animation.mp4`)
- **Title:** Test in the gas, then minutes later
- **Tag:** Render, not a photo
- **Source:** `design/mechanical/README.md`

Mechanical tests happen in two places: a probe that loads the forest in the growth gas, and an at-line station beside the reactor that indents it minutes later, with a four-point bend fixture for forests grown on foil.

### 7. The robot cell

- **Visual:** one sample's planned path (`design/robotics/out/sample_path.mp4`)
- **Title:** One sample's path, checked first
- **Tag:** Render, not a photo
- **Source:** `design/robotics/README.md`, `design/integrated/out/motion_check.md`

A Universal Robots arm on a mobile base carries each sample between stations. Its path is checked for reach, collisions and tipping before it runs, and that check found one open clash, at the test station's parked punch.

### 8. Safety and controls

- **Visual:** the lab's safety layout (`design/safety/out/cad/safety_layout_still.png`), then a simulated gas alarm (`control/viz/out/gas-alarm-still.png`)
- **Title:** Hardware trips first
- **Tag:** Render, not a photo / Simulation
- **Source:** `design/safety/README.md`, `control/README.md`

The flammable gases sit in an exhausted cabinet, under 200 cubic feet in all. Gas detectors feed a hard-wired safety controller that shuts everything off without software, and every recipe is checked against limits a person approves.

## Simulations

### 9. Heat, flow and chemistry

- **Visual:** PR 42's figures: the thermal model of the cell at 950 degrees (`simulation/thermal-fea/out/figures/cut_h2ar60_950_bare.png`), the time each gas parcel spends hot (`simulation/cfd/figures/tube_exposure.png`), species leaving the preheater (`simulation/gas-chemistry/out/figures/dose_vs_preheat.png`)
- **Title:** Ten analyses before anything is bought
- **Tag:** Simulation, not validated
- **Source:** PR 42, `docs/overview.md` section 3a on its branch

Ten analyses tested the concept first. The thermal model puts the substrate 63 to 171 degrees below the heater's thermocouple. The flow model gives the gas only 0.5 to 0.7 seconds near the preheat set point at the top design flow, short of one second, but about 1.6 seconds at the flow Rob's group uses now. The chemistry model puts BYU's hot-wall treatment at a preheater setting of 770 to 810 degrees.

### 10. Cross-checks: cycle time

- **Visual:** PR 42's cross-check figure (cool-down against the cycle requirement; `simulation/integration/xcheck-thermal-flow-power/out/fig_crosscheck.png`), then a chart of runs per day: the sizing estimate against the cross-checked range
- **Title:** 20 to 28 runs a day, not 41
- **Tag:** Simulation, not validated
- **Source:** `simulation/integration/README.md` on PR 42's branch; REQ-310, RISK-315

Checking the analyses against each other changed a requirement. The cycle model had the stage cooling three times too fast. With the thermal model's cool-down, a run takes 52 to 71 minutes: 20 to 28 runs a day, not 41. Picking the carrier hot, near 130 degrees, would get back to 45 minutes. The stage heater also needs a 20 amp supply, not 10.

### 11. Forest mechanics and infiltration

- **Visual:** the blind check against Lu 2012's indentation plateau (`simulation/forest-mechanics/figures/indent_lu2012.png`), then the infiltration fill map (`simulation/infiltration/out/fig_fill_map.png`)
- **Title:** Forest models, checked blind
- **Tag:** Simulation against published data
- **Source:** PR 42, runs 6 and 7

A forest model fitted only to compression data predicted a published indentation plateau blind: 0.50 to 0.62 megapascals, against 0.50 to 0.60 measured. And with the preheater off, forests up to 2 millimeters tall infiltrate evenly up to about 880 degrees, give or take 50.

### 12. Atoms to forests

- **Visual:** which termination hypotheses height alone, and height plus mass, can tell apart (`simulation/mesoscale/out/termination/discrimination.png`), then run 11's benchmark of 18 machine-learned potentials (`simulation/mlip/results/benchmark_heatmap.png`)
- **Title:** What height alone can't tell
- **Tag:** Simulation, not validated
- **Source:** PR 42, runs 8, 9 and 11

The reactive force field gives trends only. Height alone can't tell whether the tubes stop together or one by one; height plus a 10 microgram mass reading can, though on a thin BYU forest the margin is only 1.6 to 3.5. Of 18 machine-learned potentials scored against DFT, the best sits near the edge of tolerance.

## Fidelity

### 13. Hundredths of a millimeter

- **Visual:** a chart of the 112 parts with a maker's CAD file, before and after PR 57's fixes, then the reconstructed KF40 joint (`cad/library/kurt-j-lesker/kf_recon/kf40_joint.gif`)
- **Title:** Checked against the makers' files
- **Tag:** Check results / Render, not a photo
- **Source:** PR 57, `design/integrated/fidelity/vendor_vs_reconstruction.md`

Every bought part is checked against the maker's own CAD at hundredths of a millimeter. Of 112 parts with a maker's file, 9 passed before this week's fixes. Now 31 pass, 32 miss only on explained features like threads, and 49 still miss, mostly complex products drawn as envelopes.

## Cost and sourcing

### 14. Parts, request and the used market

- **Visual:** the cell exploded by subsystem with each module's cost (`design/integrated/out/still_exploded.png` at 4a87ace), then a chart of parts by module with the used-market savings
- **Title:** About $250k to $370k in parts
- **Tag:** Render, not a photo / From bom/cost.md
- **Source:** `bom/cost.md` (2026-12-11), `sourcing/2026-12-11-used-market.md`

Parts come to about 250 to 370 thousand dollars, from 33 vendors, and the robot is more than half of it. With placeholder personnel rates, the science-case request is about 0.74 to 1.07 million dollars, under NSF's 1.4 million line. Used parts could save 16 to 22 thousand dollars, and 23 to 39 thousand more if a used arm fits.

## Running now

### 15. Running now

- **Visual:** a chart of the production round's GPU-hours per job, from its sizing on the J0 smoke test
- **Title:** Queued on BYU's supercomputer
- **Tag:** Job plan, not results
- **Source:** PR 42's ORC session (prod1, submitted 03:14 UTC)

Running now: nine production jobs for the machine-learned potentials, about 210 GPU hours, queued this morning on BYU's supercomputer. A check job holds the three largest until the first one passes.

## Decisions for Rob and Brian

### 16. The science questions

- **Visual:** the closed-loop growth simulation (`simulation/growth-kinetics/out/closed_loop.png`)
- **Title:** 1. Which questions only this can answer?
- **Tag:** Simulation
- **Source:** overview section 8, question 1; due Wednesday, December 16

Five decisions need you. First, Rob: which of the 21 proposed science questions only this instrument can answer, and in what order. It's due Wednesday the 16th, and everything else traces to it.

### 17. Go or no-go

- **Visual:** the request against NSF's $1.4 million line (chart from `bom/cost.md`)
- **Title:** 2. Go or no-go for January?
- **Tag:** From bom/cost.md
- **Source:** overview section 8, questions 33 to 35 and 48; due Friday, December 18

Second, go or no-go for January, by Friday the 18th: the team named, the request size, and which NSF unit manages it.

### 18. Mobile base or fixed arm

- **Visual:** the robot cell (`design/robotics/out/cell_overview.png`)
- **Title:** 3. Mobile base or fixed arm?
- **Tag:** Render, not a photo
- **Source:** overview section 8, question 29

Third, a mobile base or a fixed arm. The base adds 30 to 60 thousand dollars, and NSF wants the robot tied to a measurement, not general-purpose.

### 19. The first mechanical test

- **Visual:** the at-line station (`design/mechanical/cad/out/atline_station.png`)
- **Title:** 4. Which mechanical test first?
- **Tag:** Render, not a photo
- **Source:** overview section 8, questions 7, 26 and 56

Fourth, Rob and Brian: which mechanical test comes first, punch, cyclic or bending on foil, and whether the station beside the reactor stays custom, at about 12 thousand dollars, or becomes a commercial indenter at 185 to 455 thousand. Brian, if a BYU nanoindenter is free, the first test could start in December.

### 20. How many forests

- **Visual:** the runs-per-day chart from scene 10
- **Title:** 5. How many forests a year?
- **Tag:** Simulation, not validated
- **Source:** overview section 8, question 12; question 91

Fifth, how many tested forests the science needs in a year, now that the estimate is 20 to 28 runs a day. Every open question, with its sources, is in section 8 of the overview.
