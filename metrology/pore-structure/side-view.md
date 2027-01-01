# The side view with the needle kept in the drop, checked for this instrument (issue 122 follow-up)

**Status (2027-01-01, agent-proposed; CALCULATED, nothing measured).** Sterling's follow-up on PR 123 asked to rebuild
the droplet station around what Rob asks for in [PR 124](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/pull/124).
Rob's list, "What the test has to respect", is in PR 124's
[`porosity-test.md`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/1e24cf6/research/proposal-background/porosity-test.md);
the rest of that page is Claude's, calculated and untested, so this note checks it rather than copying it. The
scripts are [`droplet/side_view.py`](droplet/side_view.py) (physics, fill curve and a 600-run Monte Carlo per forest
type) and [`droplet/figure_side_view.py`](droplet/figure_side_view.py); every number below is in
[`droplet/out/side_view.md`](droplet/out/side_view.md) unless a source is named.

## In short

- **The method works on filled forests, on paper.** A needle brought into contact with the forest and kept in the
  drop, a side camera that holds the drop's foot about 1 mm wide, and the volume the pump feeds against time: the
  volume curve gives a flow-equivalent pore size to about 2 % from the instrument's own noise, and its plateau gives
  porosity to 1.6 to 4.2 points. A filled 6 x 13 mm window takes 3.6 to 53 uL in 11 to 17 min.
- **The side camera does not need to measure the foot's absolute width,** only to hold it steady,
  because fitting the source radius from the curve itself removes the meniscus and forest-top biases a side view
  has. The pump's 2.1 nL steps, evaporation (1 to 2 nL a test) and the meniscus on the needle (up to about 20 nL,
  formed once) are small; the syringe's thermal expansion (0.11 uL per K) is not, so the fluid path is held at 28 C
  (DEC-268).
- **PR 124's 4 % and this study's 8 to 9 % and 14 % measure different things.** 4 % is the instrument's noise alone;
  8 to 9 % adds an ASSUMED 8 % per-run model error; 13 to 16 % adds the campaign's systematic errors after SEM
  calibration. Run through one model with the same assumptions, the three readings differ less than the kinds of error
  do (table in section 2).
- **The twin format already agrees.** PR 124's two 7 x 15 mm pieces split along the gas flow with a 1 mm rib are
  DEC-208 on `main`; only this study's station CAD had the pieces turned 90 degrees. It now uses DEC-208's format
  (DEC-269).

## 1. The test and its physics (item 1)

### 1.1 What happens

The fork brings the twin under a vertical 32 G needle. The needle comes down to 0.3 mm above the forest, the pump feeds
a drop until it touches, and from then on the side camera reads the width of the drop's foot on the forest, against a
collimated backlight, about once a second. The pump feeds whatever keeps that width about 1 mm, so the volume it has
fed is the volume the forest has drunk, plus the small, measured change of the drop between needle and forest. The
forest fills outward from the foot until the 6 x 13 mm window is full; then the feed stops (the plateau).

### 1.2 A forest of finite height in a 6 x 13 mm window

Four stages, for the forest types in the table below (hexadecane at 25 C, hexagonal lattice of coated tubes,
Drummond and Tahir's permeabilities, the same capillary pressure as PR 124):

1. **Down.** Under the foot, the liquid reaches the silicon in h^2 / 2D_z: 0.01 s at 50 um, 3 s at 700 um.
2. **Near the foot the flow is three-dimensional.** Flow along the tubes is about twice as easy as across them
   (K_par / K_perp about 2), so within about three heights of the foot the liquid also runs down and out. An
   axisymmetric solve gives the foot's effective radius as a source: 0.97 of its true radius at 50 um, 0.93 at
   100 um, 0.68 at 500 um and 0.55 at 700 um. A tall forest's foot acts like a smaller one.
3. **Two-dimensional spreading** from 4 to 34 s: the wet radius R follows R^2 ln(R/a) - R^2/2 + a^2/2 = 2Dt, the
   law PR 124 uses (it writes D' = 2D).
4. **The edges.** The front meets the window's long edges, 3 mm from the center, after 131 to 227 s; from then on the
   wet area grows along the 13 mm length only, and the curve leaves the radial law. A fill solver on a grid gives the
   whole curve to the end (corrected for the grid's stepped source, so 0.1, 0.05 and 0.025 mm grids agree to
   0.03 %). A foot 0.1 mm off the window's center changes the fitted D by 0.09 %.

| Filled forest (twin) | Solid | Gap (nm) | 4V/S (nm) | D (mm^2/s) | Foot's effective radius | Edges (s) | 90 % full (s) | Full (min) | Uptake (uL) | Feed at the start of 2-D flow (nL/s) |
|---|---|---|---|---|---|---|---|---|---|---|
| Chromatography, 10 nm C, 50 um | 7.4 % | 70 | 351 | 0.046 | 0.97 | 131 | 539 | 10.7 | 3.6 | 18 |
| PR 124's example, 18 nm C, 100 um | 18.3 % | 54 | 197 | 0.041 | 0.93 | 150 | 611 | 12.2 | 6.4 | 28 |
| Collimator, 10 nm C, 500 um | 7.4 % | 70 | 351 | 0.046 | 0.68 | 165 | 625 | 12.3 | 36.1 | 117 |
| Collimator, 25 nm C, 500 um | 31.7 % | 40 | 125 | 0.034 | 0.67 | 227 | 857 | 16.9 | 26.6 | 61 |
| Ultra-black twin, 5 nm C, 700 um | 3.0 % | 72 | 515 | 0.039 | 0.55 | 217 | 789 | 15.5 | 53.0 | 99 |

PR 124's "about 6 uL in 11 to 15 minutes" matches its own 100 um example here (6.4 uL, 12.2 min). Taller forests take
up to nine times more liquid, which sets the syringe at 100 uL (PS12).

**After the window is full.** The forest stops drinking at its edges, where the twin's 0.5 mm margin of bare silicon
begins. Whether hexadecane then creeps onto the margin is untested; the controller stops the pump once the feed stays
below a few nL/s, and the fit uses the curve up to that point.

**Bare forests are left out.** PR 124 says bare forests must never be wetted, because they collapse, and Zhao et al.
2016 saw the same (literature/droplet-physics.md). The bare rows in `side_view.md` are there only to compare with the
earlier table.

### 1.3 Can the side camera hold the foot's width well enough?

Yes for holding it steady, no for measuring it absolutely, and the reading does not need the absolute width.

- **What the camera sees.** The 1X telecentric lens puts 3.45 um on a pixel, so a 1 mm foot is 290 pixels wide and its
  silhouette edge is found to about a pixel in each frame. But the liquid wets the filled forest, so the drop meets the
  forest's top almost tangentially, and the silhouette's edge sits 40 to 70 um inside the true contact line (agent
  estimate: where a surface curved to about 0.5 mm radius rises a pixel or two above the forest's top). Tops that are
  uneven by a few microns hide the lowest part of the foot. Both are biases of a few percent of the width that stay
  roughly the same through a test.
- **How the width enters.** Through ln(R/a), but not weakly: d ln D / d ln a is about -1 / (ln(R/a) - 1/2), so a 5 %
  error in the foot's radius moves D by about 4 % when the front is 2.5 mm out and 2.5 % at 6 mm. That is why the
  whole-curve reading treats the source radius as a free parameter, which also takes care of the foot's shrinking
  effective radius on tall forests (section 1.2). D's instrument error is then 1.0 to 2.8 %, against 2.9 to 4.2 % if
  the width is taken from the image and known only to 6 %, and 3.3 to 7.6 % for PR 124's circular-phase reading with
  the same 6 % (1.9 to 2.3 % for the whole curve with the width known to 3 %, the base case).
- **Holding it.** The model lets the foot wander 5 % with a 2 s correlation time, around a value 3 % off from run to
  run. The drop between needle and forest holds about 0.1 uL; its change as the width wanders is read from the same
  silhouette (as a body of revolution) to a few nL and subtracted.
- **The loop (agent estimate).** The drop gains 0.5 to 0.8 nL per micron of foot radius (a cap 0.3 mm high on a 1 mm
  foot), so one pump step (2.1 nL) moves the radius by 3 to 4 um, about one pixel, and the camera sees a change of
  about 1 % in the width. At 10 frames a second (the camera does 50) the forest drinks 2 to 12 nL between frames when
  the flow turns two-dimensional, one to six steps. A feed-forward from the last few seconds' uptake plus a
  proportional correction should hold the width to 1 to 2 %, inside the 5 % the error model allows. One caution: on a
  saturated forest the foot spreads readily when the pump runs ahead but hardly recedes when it lags (the drop thins
  instead), so the loop should aim slightly low and also watch the drop's height in the same silhouette. In POC-261
  the capillary's tip fixes the foot, so the loop is first tried on the station.

### 1.4 The pump's resolution

A 100 uL syringe over the Cavro's 30 mm stroke in its 48,000-step mode is 2.1 nL a step (to confirm in the manual).
The forest drinks 18 to 117 nL/s when the flow turns two-dimensional, falling to a few nL/s near the end, so at one
correction a second one step is 2 to 12 % of a second's feed early on and more near the end. Those steps average out
over an 11 to 17 min curve: quantization adds nothing visible to the errors below. A 0.5 % error in the pump's scale
(calibrated by weighing dispensed hexadecane) moves the plateau, and so porosity, but not the whole-curve D, which is
scaled by its own plateau. The needle's pressure drop is at most 5.4 kPa, so the line's compliance matters only if it
holds a bubble: a 1 uL bubble would give about 50 nL at 5 kPa, so the line is primed bubble-free (PS14).

**Temperature is the real drift.** The syringe and line hold 100 to 125 uL; hexadecane expands 0.088 % per K, so
0.05 K of drift during a test is 4 to 6 nL and 0.5 K (a room's air) is 44 to 55 nL, 1.2 to 1.5 % of a 50 um forest's
3.6 uL. D itself moves 1.6 % per K through the viscosity. Hence DEC-268: the box at 28 C (above the room, so heating
alone holds it), the syringe in an aluminum jacket with its own RTD, and D corrected to the logged temperature.
Hexadecane melts at 18 C, so the box also keeps it 10 K clear of freezing in a cold lab.

### 1.5 Evaporation and creep

- **Evaporation.** Hexadecane's vapor pressure is about 0.2 Pa. A diffusion estimate over the wetted area gives 1.0
  to 1.5 nL lost over a whole test at 25 C and 1.6 to 2.3 nL at 30 C, under 0.05 % of the uptake. Rob's "the liquid
  should not evaporate" is met.
- **Creep up the needle.** On a 0.235 mm needle the meniscus climbs about 0.4 mm (the needle's radius times the log of
  twice the capillary length over it), which holds up to about 20 nL. It forms when the drop first wets the needle and
  then stays put, so it shifts the start of the curve, not its shape. A thinner film creeping further up the steel over
  minutes holds far less. Neither shows in the errors.
- **Creep at the twin's edge** is the untested one (section 1.2).

### 1.6 What PR 124's page gets right, and what this study changes

| PR 124 says | Checked here |
|---|---|
| Side view, needle kept in the drop, pump holds the wet spot 1 mm wide | Adopted (DEC-267). |
| About 6 uL in 11 to 15 minutes | 6.4 uL, 12.2 min for its 100 um example; 3.6 to 53 uL and 11 to 17 min across the filled types. |
| The uptake speed gives pore size to about 4 % | The instrument's noise alone: 5.0 % on the gap for its reading with this model's noise, 2.1 % from the whole curve. No model error is in it (section 2). |
| The total gives porosity to about 2 points | 2.4 points for its example; 1.6 to 4.2 across the types (4.2 on a 50 um forest). |
| Hold the station at 25 C | 28 C instead, so heating alone holds it (DEC-268). |
| Its permeability formula | Its script uses the across-the-tubes prefactor with the along-the-tubes constants; D differs by about 1.4 %, too little to matter. |

## 2. One model for both methods, every forest type (item 2)

Three readings share one forest model, one noise model and 600 simulated runs per type: **A**, the free drop seen
from above (this study before; it assumes the front shows, which Rob's list says it does not); **B**, PR 124's
reading (needle in the drop, circular phase up to 2.5 mm, porosity and height measured); **C**, the needle's whole
curve, fitted to the fill model and scaled by its own plateau, so height and porosity drop out (proposed).

Four kinds of error, each in the same units (one standard deviation of the log; 0.08 is about 8 %):

- **Instrument:** the noise of the camera, pump, balance, temperature and height, with a perfect model.
- **Run to run:** plus an **ASSUMED 8 % per-run model error**, standing for bundling, waviness and a crust that change
  from one run to the next. Nobody has measured it; POC-261 is the first chance to.
- **After SEM:** plus the campaign's systematic errors once the model's constant is calibrated against SEM cross
  sections: viscosity 3 %, surface tension 1 %, the carbon's density 10 %, the permeability ratio 30 %, and the
  calibrated constant itself 10 % (ASSUMED).
- **Before SEM:** uncalibrated. Published capillary-pressure models differ by 3 to 5 times on coated forests, so the
  error is a factor of about 2 (0.68 to 0.76 in the log).

**Gap between tubes** (the hexagonal spacing less two coated diameters), filled forests:

| Filled forest | Instrument: A / B / C | Run to run: A / B / C | After SEM: A / B / C |
|---|---|---|---|
| Chromatography, 10 nm C, 50 um | 3.0 / 6.5 / 2.1 % | 8.7 / 10.1 / 8.0 % | 14.2 / 14.5 / 14.4 % |
| PR 124's example, 18 nm C, 100 um | 2.6 / 5.0 / 2.1 % | 8.5 / 8.8 / 8.0 % | 13.6 / 13.0 / 13.3 % |
| Collimator, 10 nm C, 500 um | 3.2 / 3.5 / 2.3 % | 8.6 / 8.8 / 8.3 % | 12.8 / 13.7 / 13.1 % |
| Collimator, 25 nm C, 500 um | 2.3 / 4.1 / 2.3 % | 8.5 / 9.1 / 8.7 % | 14.0 / 15.3 / 13.7 % |
| Ultra-black twin, 5 nm C, 700 um | 4.8 / 2.2 / 2.1 % | 9.3 / 8.2 / 8.1 % | 15.0 / 15.7 / 14.4 % |

**Mean pore size 4V/S** (four times the pore volume over the wetted area, 3 to 7 times the gap on these forests):
its errors are within 2 points of the gap's on every row, and usually within 1; full table in `side_view.md`.

![Errors by reading and forest type](droplet/out/fig_side_view_errors.png)

**Why the numbers differed.** PR 124's 4 % is the instrument column: it has no model error in it. This study's 8 to
9 % is the run-to-run column, and it is almost all the assumed 8 %: once that is in, the method hardly matters (8.0 to
10.1 % across all three readings). The 14 % is the after-SEM column, which adds the campaign's systematics. So what
the instrument measures well, to about 2 %, is the flow-equivalent pore size: the one that sets how fast a liquid or
gas moves through this forest. Turning it into a geometric gap or 4V/S adds the model's error, which only
measurements can pin down. The proposal should quote the 2 % for comparing runs of one forest type through the
uptake itself, and the 8 to 9 % and 14 % for the geometric pore size, with the 8 % named as an assumption.

**Which pore size each number means.** "Gap" is the hexagonal spacing minus two coated tube diameters (54 nm for PR
124's example); "4V/S" is four times the pore volume over the wetted surface, 2a(1 - solid)/solid for coated tubes of
radius a (197 nm there, PR 124's 196 nm). The reading gives either, with nearly the same error; which one each use
needs is still Rob's call (README question list).

## 3. The station (item 3)

Rebuilt around the side view: [`station/cad/model.py`](station/cad/model.py), checks in
[`station/cad/out/checks.md`](station/cad/out/checks.md).

- **One camera,** on the 1X telecentric lens, looking south across the twin's 7 mm width at the drop, against the
  collimated backlight on the far side. No camera above: the top camera, its lens, ring light, supply and cable are
  options at qty 0 (PS2, PS4, PS8 to PS10), restored only if POC-261's one-minute check from above sees the wet front.
- **A vertical needle** on the 20 mm lift, coming down over the window's center to 0.3 mm above the forest; it was
  tilted 45 degrees only so the top camera could see past it.
- **Temperature:** the box at 28 C by a small fan heater through a relay on the station computer's PID, with a 50 C
  snap-disc cutout in series that needs no software, and the syringe in an aluminum jacket with its own RTD (PS33 to
  PS35, DEC-268).
- **A 100 uL syringe** (was 50 uL), for up to 53 uL a test.
- **The twin in DEC-208's format,** moved east along the gas-flow axis on the fork, 110 mm into the box; lift pins
  on the twin's center line (DEC-269).
- **Checks:** 35 poses with exact booleans over every pair of parts, clearances where anything slides, 25 rays from
  the camera to the backlight across the drop (also 0.1 mm over a 50 um forest), the robot's 70 x 60 x 220 mm column
  and the footprint. A planted fault (pins lifting 1 mm) fails two checks.
- **Parts:** $10,839 to $14,769 (PS1 to PS35 at qty above 0), down from $12,241 to $15,781. The request with option C
  goes from $993,072 to $1,454,029 on `main` (PR 121, with the bench balance and the sputter module) to **$1,003,911
  to $1,468,798** with the station, and to $1,025,989 to $1,508,876 with the infiltration furnace
  ([`bom/cost.md`](../../bom/cost.md)).

![The station](station/cad/out/station.png)

## 4. The twin format (item 4)

| | This study's station before 2027-01-01 | DEC-208 on `main` and PR 124 |
|---|---|---|
| Pieces | twin and sample 7 mm along the gas flow and 15 mm across (turned 90 degrees) | two 7 x 15 mm pieces side by side, 15 mm along the gas flow, split along it |
| Between them | no rib | a 1 mm rib in the 15.6 mm pocket |
| Forest window | 6 x 13 mm | 6 x 13 mm (the sputter mask has two 6 x 13 mm openings and a 2 mm strip) |
| Gas | as drawn, one piece sat upstream of the other, so one would feed on the other's leftover gas | both see the same gas along their length; a plain forest uses more of a trace product, costing the sample about 3 % at most (PR 124's gas model) |

**Recommendation: DEC-208's format, which is PR 124's.** It is already what the carrier (IF-01), the sputter module's
mask and the ellipsometer's spot assume; only the station's CAD differed. What it changes:

- **The carrier:** the 1 mm rib (already in DEC-208) and, for the station, two 1.8 mm holes through the pocket's floor
  under the twin, on its center line 4 mm either side of its center (IF-01, open; DEC-264's pins, moved by DEC-269).
  Whether holes under the twin change its temperature in the tube is unchecked.
- **The robot:** nothing. It still handles only the carrier and sets it in the nest with the gas-flow axis along the
  station's length and the sample away from it. The station lifts the twin (the piece nearer the robot) on its pins
  and slides the fork under it along the gas-flow axis; the tines stay 1.4 mm clear of the sample and never pass over
  it.
- **Weighing:** the bench balance weighs the carrier with both pieces. Weighing the carrier again after the station
  has taken the twin out gives the twin's share by difference, with no new handling (the sample-only weight would
  come from the same difference). PR 124 leaves "the robot lifts one half at a time onto the balance" open; this
  avoids it.

## 5. What differs between `proposal/reproducibility-theme.md` and PR 124's `lead-questions.md` (item 6)

PR 124's [`lead-questions.md`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/1e24cf6/research/proposal-background/lead-questions.md)
is Claude's draft too; Rob has not picked a question in either. Where they agree: reproducibility of filled, patterned
forests should lead; a plain twin beside every sample; weighing on every run; filling needed before the drop. Where
they disagree, for Rob to settle (shortest first in the README's question list):

| | This PR (`reproducibility-theme.md`) | PR 124 (`lead-questions.md`) |
|---|---|---|
| The study | 130 runs: 30 repeats, then 6 causes changed one at a time (10 runs each), then 20 runs corrected and 20 not | 76 runs: 4 groups of 19 in random order (iron on target, loaded under argon or in room air; iron shifted at random; the same shifts corrected by the AI) |
| Causes tested on purpose | water in the gas, tube history, alumina lot, preheat, position in the tube, minutes in air | the iron's thickness, and loading in room air against argon; the furnace's share left to the logs |
| How a run is corrected | the optimizer's repeatability option, in general terms | weigh each forest bare and partway through filling, then top it up (brings a 20 % gap spread to 7 %, calculated) |
| Where filling happens | a second furnace for filling only (route C, DEC-262), or a burn-off in the growth tube after every fill (route A) | in the growth tube (REQ-312), 4 to 12 min fills instead of 30 to 120, forests needing the same time filled together, then the tube burned clean; a second tube "nobody has priced" |
| Runs a day | 25 to 42 | 76 runs in 4 to 7 days (11 to 19 a day), with the forests from about 20 runs filled together |
| Pore-size error to quote | absolute only after SEM calibration | 4 % between samples; SEM is "not a routine check" |
| SEM | a calibration: about 6 twins per forest type at BYU's facility (DEC-266) | a check on about a dozen filled pieces, not planned as routine |
| Density as an AI target | the optimizer option shows a density target helps (README section 8) | height and density would not be new AI targets (Zhu 2026 hit them in 26 of 27 batches) |

This note's section 2 reconciles the pore-size error: both are right about different kinds of error. The rest are
choices for Rob.
