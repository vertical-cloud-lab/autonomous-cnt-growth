<!-- memo-quotes: M-26-16 -->
# Science case: questions only this instrument can answer

Status (2026-12-09): eight candidate science questions, SQ-01 to SQ-08, all `proposed` and none accepted.
Rob Davis accepts, rewords or drops each (section 7); a question becomes `accepted` when his words are
quoted with a link in [`requirements/questions.yaml`](../requirements/questions.yaml). Written for
issue 17 (task 1 of the kickoff in issue 9). The test throughout is Rob's: which scientific questions
can only be answered by this custom instrument, rather than by a commercial CVD system
([debrief](../meetings/2026-12-08-davis-jensen-debrief/corrected.md)).

## 1. Short answers

**Are there questions only this instrument can answer?** Yes, eight candidates, if Rob accepts them. Each
rests on a measurement or an action that no commercial CVD system offers (section 5) and no precedent has
combined (section 4). The core is C1: the height and the deposited mass of the same forest, measured
during every run, give the density of each slice as it forms. That density history has so far been
computed from many forests, each grown for a different time and weighed afterward
([Bedewy et al. 2009](https://doi.org/10.1021/jp904152v)), which carries the run-to-run scatter (63 % in
density across 280 forests, [Oliver et al. 2013](https://doi.org/10.1021/nn400507y)); height alone
misreads density ([Meshot et al. 2020](https://doi.org/10.1016/j.carbon.2019.12.023);
[Muroga et al. 2026](https://arxiv.org/abs/2611.00739)).

**Ranking (agent-proposed, for Rob to change).** By how much only this instrument can answer it, how
strongly a closed loop is needed, and how risky the hardware is:

| Rank | Question | Only this instrument because | Closed loop | Hardware risk |
|---|---|---|---|---|
| 1 | [SQ-01](#sq-01-what-stops-a-forest-from-growing) What stops a forest from growing? | Density of each new slice on one forest, plus perturbations timed to its state | Strong | Mass in hot flowing gas |
| 2 | [SQ-03](#sq-03-is-catalyst-lifetime-fixed-at-the-start-or-can-growth-be-steered-to-extend-it) Can growth be steered to extend catalyst lifetime? | Gas changed during the run in response to the measured rate | Strongest | Gas response time |
| 3 | [SQ-04](#sq-04-how-does-a-forests-growth-history-set-its-mechanics) How does growth history set mechanics? | Each forest tested in the chamber with its own measured history, without handling | Strong | Force range |
| 4 | [SQ-02](#sq-02-can-porosity-be-set-and-graded-during-growth) Can porosity be set and graded during growth? | Density measured and steered as it forms in a millimeter-tall forest | Strong | As SQ-01 |
| 5 | [SQ-08](#sq-08-why-do-nominally-identical-runs-differ-and-can-in-situ-feedback-remove-the-difference) Why do identical runs differ? | Per-run density and correction during the run | Moderate | Low |
| 6 | [SQ-05](#sq-05-when-a-forest-grows-against-a-load-do-its-tubes-slow-down-or-stop) Do loaded tubes slow down or stop? | Weighing the forest under a controlled load | Strong | Highest |
| 7 | [SQ-07](#sq-07-how-does-a-forests-porosity-steer-infiltration-and-how-do-properties-rise-with-infiltrated-mass) Infiltration of one forest, step by step | Same forest weighed and tested at each infiltrated mass | Weak | Infiltration conditions |
| 8 | [SQ-06](#sq-06-what-stress-does-a-forest-put-on-a-thin-metal-foil-during-growth-and-after) Stress on a thin foil | Same foil tested before, during and after growth | Weak | Catalyst on foil |

**What earlier systems lacked.** ARES (AFRL) closes the loop between runs on sparse nanotubes grown on
micropillars and avoided forests on purpose; AIST watches forest height in situ and has begun to predict
lifetime mid-run, without mass or a loop; Hart's group held a controlled force on growing forests by
hand, without mass; an NSF-funded robot at Missouri worked mostly in simulation. None weighs a forest as
it grows, changes the gas in response, or tests the same forest mechanically in the chamber (section 4).

**What a commercial or vendor-built system covers.** Recipes with timed gas changes, height by camera,
humidity logging and mechanics on a separate nanoindenter after handling (section 5). Parts of SQ-08 and
of SQ-01 can be done that way, and the proposal should say so.

**Riskiest assumption.** That deposited mass can be measured to about 10 µg at 1 Hz on a 1 cm² substrate
at growth temperature in flowing gas ([in-silico check](insilico/README.md)). A blank-substrate test
should come before the design is fixed (in-situ task, issue 20).

## 2. What this instrument does that others don't

From the debrief, the instrument grows forests by CVD under software control of the gas ratios
(ethylene and others), the catalyst thickness and the substrate (02:52 to 03:33); measures them in
situ by optical and laser-based methods, with porosity from deposited mass (02:52, 03:33); and tests
them mechanically by nanoindentation with shaped punches, including "piercing the forest ... while
we're growing it" (01:41 to 02:13), cyclic loading (02:13) and three-point bending of forests grown on
thin stainless foil (02:24), infiltrated or not (03:45); with a robot arm and an AI agent running the
loop (08:31 to 09:41). The design tasks (issues 19 to 25) decide how. For the science case, five
capabilities matter, and it is their combination in one chamber that nothing listed in sections 4 and
5 has:

| | Capability | What it gives the science |
|---|---|---|
| C1 | Height **and** deposited mass of the same forest, in situ, every run | The density (porosity) of each slice as it forms: rho_new = (dm/dt)/(A dH/dt). Height alone cannot separate "each tube slows" from "fewer tubes grow" ([in-silico check](insilico/README.md)) |
| C2 | Gas composition changed during a run in response to C1 | Perturbation experiments timed to the state of that forest, and feedback on growth |
| C3 | Mechanical tests (shaped punches, cyclic loading, bending of foil substrates) in the growth chamber | The same forest, with its measured growth history, tested without cooling, handling or air exposure (or with each of those as a controlled variable); tests during growth |
| C4 | A complete, time-stamped record of every run | Every depth of a forest mapped to the time and conditions it grew under, so a post-growth depth profile (SEM, Raman, X-ray) becomes a time series; failed runs kept |
| C5 | A closed loop (agent plus robot) choosing the next experiment and acting within a run | Decisions at the moment the physics needs them, and campaigns that cover a condition space too large to grid |

![Simulation (not measured): two growth scenarios with identical height curves, separated only by mass](insilico/out/density_from_height_and_mass.png)

*Simulation.* Two simulated forests whose height curves are identical, one in which every tube slows and one in which tubes stop one by one, differ only in deposited mass; height plus mass recovers the density of each new slice ([in-silico check](insilico/README.md)).

## 3. The candidate questions

Each question gives what is known and open (cited; *abstract* marks a claim read only in an abstract),
why only this instrument can answer it (the commercial check is in section 5), why its decisions need a
closed loop, what it needs measured (these become requirements; every number is agent-proposed), what
would count as an answer, and its riskiest part.

### SQ-01. What stops a forest from growing?

When a forest's growth slows and stops, is it because each nanotube grows more slowly (catalyst particles
deactivating: Ostwald ripening, diffusion into the support, carbon encapsulation), because nanotubes stop
one by one until too few remain to carry the forest (collective termination), or because the carbon
source no longer reaches the base (diffusion through the forest)? And which wins as the ethylene,
hydrogen and water levels, the temperature, the catalyst thickness and the substrate change?

**Known and open.** Growth curves fit an initial rate and a catalyst lifetime,
H(t) = βτ(1 − e^(−t/τ)) ([Futaba et al. 2005](https://doi.org/10.1103/PhysRevLett.95.056104), *abstract*;
[Einarsson et al. 2008](https://doi.org/10.1016/j.carbon.2008.02.021)), but many forests stop abruptly
after a steady decay, which neither decay-limited nor diffusion-limited models capture
([Meshot and Hart 2008](https://doi.org/10.1063/1.2889497), *abstract*). Three explanations compete.
Ostwald ripening and loss of iron into the alumina support are "widely established" to occur
([Rao et al. 2018](https://doi.org/10.1021/acsnano.8b06511); [Kim et al. 2010](https://doi.org/10.1021/jz9004762),
*abstract*), and a pretreatment that suppressed the diffusion tripled growth through a longer lifetime
([Lee et al. 2021](https://doi.org/10.1021/acs.chemmater.0c04692)). Carbon encapsulation was proposed
([Stadermann et al. 2009](https://doi.org/10.1021/nl803277g)) and then ruled out by the same group with
purified gases ([In et al. 2011](https://doi.org/10.1021/nn2028715), both *abstract*). In the collective
mechanism, the number of growing tubes decays until the base loses alignment, near 1.7 × 10⁹ tubes/cm²
([Bedewy et al. 2009](https://doi.org/10.1021/jp904152v)); that density history was computed from many
forests, each grown for a different time and weighed after growth. Whether feedstock diffusion limits
growth depends on the forest ([Xiang et al. 2008](https://doi.org/10.1021/jp710730x), *abstract*;
[Einarsson et al. 2008](https://doi.org/10.1016/j.carbon.2008.02.021)). No paper read measured catalyst
loss and density decay on the same forest as it grew, and gas conditions alone predict the initial rate
but not the lifetime ([Muroga et al. 2026](https://arxiv.org/abs/2611.00739), preprint).

**Only this instrument.** Height plus deposited mass of the same forest gives the density of each new
slice (C1): the calculation Bedewy et al. made across many forests, made here on one forest as it grows.
Height alone cannot separate "each tube slows" from "fewer tubes grow" (the in-silico check). In a
commercial cold-wall system the height rate rose from 2.4 to 3.8 µm/min over five runs while the mass
rate stayed steadier, so the number of tubes fell as the height rate rose
([Meshot et al. 2020](https://doi.org/10.1016/j.carbon.2019.12.023)). The perturbations that separate
catalyst ageing from supply limits (stop the carbon feed for a set time, step the hydrogen, water or
ethylene) are issued when that forest reaches a given state, for example when its rate has fallen to
half (C2). The ex-situ alternatives, growth marks and interrupted runs, change the state of the catalyst
they are meant to observe ([Abdulhafez et al. 2020](https://doi.org/10.1115/1.4046033)).

**Why a closed loop.** The moment to perturb depends on the forest's own measured kinetics, which vary
from run to run (SQ-08), so the decision is made during the run within seconds. Across runs, the agent
picks the next condition and perturbation that best separates the candidate mechanisms; the space
(gases, temperature, catalyst, substrate, perturbation kind and timing) is too large to grid.

**Measurements.** Forest height, 0 to 5 mm, noise 1 µm or better at 1 Hz or faster (0.3 µm to see a 10 %
rate change within 10 s at 1 µm/s). Deposited mass on the growth substrate, 0 to 50 mg (a 5 mm forest at
0.1 g/cm³ on 1 cm²) on top of the substrate and holder, noise about 10 µg at 1 Hz on a 1 cm² substrate
(3 µg on 5 × 5 mm), drift under 10 µg over 10 min. An oscillating microbalance has reached under 1 µg
during growth on catalyst-coated silicon ([Švrček et al. 2006](https://doi.org/10.1063/1.2192515),
*abstract*), one candidate for the in-situ task. Gas changes reaching the substrate within 10 s.
Substrate temperature to ±2 °C. Water and oxygen in the feed at ppm level.

**An answer looks like.** For each condition: the rate of each tube and the density of growing tubes over
time, the response to each perturbation, and which mechanism the data support, with the odds.

**Riskiest part.** In-situ mass at growth temperature in flowing gas (buoyancy and drag drift); a
blank-substrate test should come first (in-situ task, issue 20).

### SQ-02. Can porosity be set, and graded, during growth?

How do the gas ratios, the catalyst thickness and the substrate set a forest's porosity (mass density) and
its profile from top to bottom, and can a forest be grown to a target profile (uniform, or graded on
purpose) by changing the gas during growth in response to the measured density?

**Known and open.** As-grown forests are mostly empty space: reported densities run from 0.018 to
0.95 g/cm³ (the range [Pathak et al. 2013](https://doi.org/10.1021/nn402710j) cite), against 2.2 g/cm³
for graphite, the value Bedewy et al. (2009) used for the tube walls. Density changes along the height:
the number of growing tubes rises and then decays ([Bedewy et al. 2011](https://doi.org/10.1021/nn203144f),
*abstract*), the active fraction of the catalyst falls as the nucleation temperature rises
([Lee et al. 2019b](https://doi.org/10.1021/acs.jpcc.9b07894)), and alignment follows density
([Xu et al. 2012](https://doi.org/10.1021/nn300142j), *abstract*). Pulsing the gas changed array density
by up to a factor of 1.6, read in real time by reflectivity on short arrays
([Jackson et al. 2010](https://doi.org/10.1021/nn102029y), *abstract*). For millimeter-tall forests,
density is one number per forest (mass over volume) or a profile measured after growth by X-ray or SEM.

**Only this instrument.** C1 measures the density of each slice as it forms in a millimeter-tall forest;
C2 changes the gas to hold or grade it. A commercial system gives the average after growth (weigh it,
measure it); a profile needs X-ray attenuation or sectioning afterward, and nothing steers it while it
forms. Optical methods read density during growth only while the forest is short enough for light to
pass ([Jackson et al. 2010](https://doi.org/10.1021/nn102029y); [Abdulhafez et al. 2020](https://doi.org/10.1115/1.4046033)).

**Why a closed loop.** Holding density on target is feedback during the run. Learning how gas changes
move density, across catalysts and substrates, takes many runs in a space too large to grid; the agent
chooses runs where its model of that response is least certain.

**Measurements.** As SQ-01, plus a post-growth check of the profile (weighing and X-ray attenuation or
SEM along the height).

**An answer looks like.** A response model (gas and catalyst settings to density of the next slice) with
its uncertainty, and forests grown to three target profiles, checked after growth.

**Riskiest part.** As SQ-01; and whether a gas change moves density fast enough to grade it within one
forest's lifetime.

### SQ-03. Is catalyst lifetime fixed at the start, or can growth be steered to extend it?

Is a forest's catalyst lifetime set by the starting conditions, or does it depend on the path: can
changing the ethylene, hydrogen and water during growth, in response to the measured growth rate, give a
longer lifetime and a taller forest than the best constant recipe? If it can, which deactivation
mechanism does the winning path avoid?

**Known and open.** Constant recipes have been tuned for height and lifetime: trace water
([Hata et al. 2004](https://doi.org/10.1126/science.1104962), *abstract*), separate heating of the gas
([Meshot et al. 2009](https://doi.org/10.1021/nn900446a), *abstract*;
[Lee et al. 2019a](https://doi.org/10.1115/msec2019-2847)), a carbon supply held below a threshold
([Hasegawa and Noda 2011](https://doi.org/10.1021/nn102380j), *abstract*) and a catalyst pretreatment that
slows its loss into the support ([Lee et al. 2021](https://doi.org/10.1021/acs.chemmater.0c04692)). Across
about 330 forests grown at constant conditions, growth rate and lifetime were inversely related over a
1000-fold range, so that it is "fundamentally difficult to achieve a fast growth with a long lifetime"
([Chen et al. 2015](https://doi.org/10.1039/c5nr01125f), *abstract*; Rob is a co-author). In-situ signals
have been used to control forest height automatically ([Yasuda et al. 2008](https://doi.org/10.1063/1.2987480),
*abstract*) or when termination is detected ([Lee et al. 2019b](https://doi.org/10.1021/acs.jpcc.9b07894)).
AIST's 2026 preprint predicts the lifetime about halfway through a 10-minute growth and sets the goal "to
respond while the catalyst remains active" ([Muroga et al. 2026](https://arxiv.org/abs/2611.00739)).
Changing the gas during a run in response to the forest's own growth, to beat the rate-lifetime
trade-off, has not been reported.

**Only this instrument.** It needs the forest's growth rate and density during the run (C1) and the
authority to change the gas within seconds (C2). Commercial systems run recipes written beforehand: a
recipe can change the gas at set times but cannot respond to the forest. ARES chooses each next run's
conditions from earlier runs, and grows sparse nanotubes on micropillars rather than forests (section 4).

**Why a closed loop.** This is the clearest case: the decision exists only inside a run, it depends on
what that forest is doing, and the space of time-varying recipes is far too large to search by hand. The
agent learns a policy (when and how far to change each gas) from the in-situ signal.

**Measurements.** As SQ-01; gas changes reaching the substrate within 10 s; flow and composition logged
on the same time base as height and mass.

**An answer looks like.** A steered recipe that lands above the rate-lifetime trade-off of constant
recipes by more than the run-to-run spread, repeated, with the mechanism tested by SQ-01's
perturbations.

**Riskiest part.** Gas residence time in the reactor longer than the forest's response time; the gas
flow and heat model (simulation task, issue 22) should check it before the reactor is chosen.

### SQ-04. How does a forest's growth history set its mechanics?

How do the gas ratios, the catalyst thickness and the substrate, through the density profile and
structure they produce, set a forest's response to flat and shaped punches and to cyclic loading:
stiffness, where and at what stress buckling starts, how much it recovers, and how much energy it
dissipates? Does the in-situ density of a slice predict where buckling starts? And does a forest tested
hot in the growth chamber respond the same as after cooling in inert gas, and after air exposure?

**Known and open.** Growth conditions set density, and density sets stiffness and where buckling starts:
less hydrogen during growth gave denser, stiffer arrays ([Raney et al. 2011](https://doi.org/10.1016/j.carbon.2011.04.066),
*abstract*); failure and compressive stress were "uniquely linked to relative density gradients", with
buckling running up from a low-density base ([Pathak et al. 2013](https://doi.org/10.1021/nn402710j);
[Hutchens et al. 2010](https://doi.org/10.1002/adfm.201000305), *abstract*); fixed and floating catalysts
span three decades of energy absorption ([Yaglioglu et al. 2012](https://doi.org/10.1002/adfm.201200852),
*abstract*). The numbers do not transfer between groups, whose reactors, punches and strain rates
differ. Testing changes the forest: stiffness rose fivefold from the first to the third load cycle in a
growth chamber ([Hart 2014](https://doi.org/10.2172/1160219), a grant report), and condensed vapor raised
micropillar modulus more than a thousandfold ([De Volder et al. 2011](https://doi.org/10.1088/0960-1317/21/4/045033),
*abstract*). One study found a forest's collapse stress "comparable both during and after growth" with
one flat probe ([Dee et al. 2019](https://doi.org/10.1021/acs.chemmater.8b03627)); none found measured
how humidity, air exposure or cooling changes a forest's compressive response. BYU's microelectrode
forests showed 34 to 74 % scatter in modulus ([Roberts et al. 2026](https://doi.org/10.3389/fnins.2026.1864874)).

**Only this instrument.** Every tested forest has its measured growth history and density profile (C1,
C4), and is tested in the growth chamber without being cooled, handled or exposed to air, or with each
of those as a controlled variable on the same forest (C3). A commercial furnace plus a commercial
nanoindenter maps recipe to mechanics, one handled forest per test, which is how the work above was
done; its maps carry the scatter of forests grown to one recipe (63 % in density,
[Oliver et al. 2013](https://doi.org/10.1021/nn400507y)) and of "nominally identical" forests that either
recover or deform permanently ([Pathak et al. 2013](https://doi.org/10.1021/nn402710j)).

**Why a closed loop.** Each data point costs a growth and a test. A full grid of 11 growth parameters at
three levels is 177,147 runs, "almost a 100 years" at five runs a day, and "ARES-style experimental
campaigns interrogating CNT forests have not yet been reported"
([Hajilounezhad et al. 2021](https://doi.org/10.1038/s41524-021-00603-8)). The agent picks the next growth
and test where the mechanics model is least certain; the simulation task (issue 22) should say how many
runs that saves against a designed grid.

**Measurements.** Stresses of interest run from about 1 kPa (as-grown) to about 1 GPa (infiltrated):
1 kPa on a 1 mm² punch is 1 mN, and 1 GPa on a 100 µm square punch is 10 N, so interchangeable load cells
or punch sizes, with noise near 1 µN at the low end. Displacement over 2 mm or more with noise near
0.1 µm; cyclic loading from 0.01 to 10 Hz; flat, square and sharp punches; tests at growth temperature
and after cooling (agent-proposed; the mechanical task, issue 21, sets them); plus SQ-01's height and
mass.

**An answer looks like.** A model from growth history (density profile, kinetics) to mechanics, tested
on forests it did not see, and the size of the hot, cooled and air-exposed differences.

**Riskiest part.** Indenting sparse as-grown forests gives weak signals (the debrief, 03:45); the
mechanical task's first test, indenting forests grown in an existing furnace, settles the force range.

### SQ-05. When a forest grows against a load, do its tubes slow down or stop?

When a forest grows against a load, does the load slow each tube, or stop tubes so that fewer keep
growing, and how does that depend on the catalyst and the gas? How do shaped punches and cyclic loads,
applied at chosen points of a forest's own kinetics, change its growth rate, structure and termination?

**Known and open.** A growing forest lifts a weight: about 0.16 nN per nanotube, with film thickness and
alignment falling as a dead weight placed before growth increased
([Hart and Slocum 2006](https://doi.org/10.1021/nl0524041)). In a custom cold-wall reactor with a
force-controlled quartz probe, a hundredfold increase in force (1.2 to 125 kPa on a 1 mm forest) slowed
the average lengthening rate about fourfold and hastened collective termination
([Dee et al. 2019](https://doi.org/10.1021/acs.chemmater.8b03627)). The authors note that mechanochemical
effects "may still be present, but are obscured by variations in density, diameter, and tortuosity", and
that the forests were "too small for the mass to be obtained with a microbalance"; the group's grant
report names the load cell's force resolution as a limit ([Hart 2014](https://doi.org/10.2172/1160219)).
Simulations put forces of hundreds of nanonewtons on the catalyst particles
([Hajilounezhad et al. 2019](https://doi.org/10.1016/j.mtla.2019.100371), *abstract*). Shaped punches,
cyclic loads and loads timed to the forest's kinetics have not been reported.

**Only this instrument.** It puts a force-controlled punch on the forest in the hot zone while it grows
(Sterling's "piercing the forest ... while we're growing it", debrief 02:08) and weighs the same forest meanwhile
(C1, C3), which separates slower tubes from fewer tubes, the ambiguity Dee et al. name. Shaped and cyclic
punches, and loads applied at set points of that forest's kinetics (C2), go beyond the one constant-force
flat probe built so far. No commercial CVD system has a load frame in the hot zone, and commercial heated
indenters work in SEM vacuum.

**Why a closed loop.** The punch must follow a surface rising at micrometers per second under force
control, and loads are best applied at set points of that forest's own kinetics (for example at half its
expected lifetime), which only the in-situ signal reveals.

**Measurements.** To weigh the loaded forest, the punch must cover it: a 5 × 5 mm forest under a 5 × 5 mm
punch, where Dee et al.'s 2 to 125 kPa is 50 mN to 3 N (0.16 nN per tube at 10⁹ to 10¹⁰ tubes per cm² is
about 2 to 16 kPa). Force noise near 10 µN; displacement noise near 0.1 µm while tracking a surface rising
at up to 10 µm/s, at 600 to 850 °C in growth gas; punch materials that survive the gas and shed carbon
deposits; plus SQ-01's height and mass (3 µg noise on 0.25 cm², from the in-silico check).

**An answer looks like.** Lengthening rate and number of growing tubes against applied stress, from zero
to the stall stress, for two or three catalysts; the same for cyclic loads and shaped punches; and
post-growth structure (SEM) showing where load changed it.

**Riskiest part.** A probe in the hot zone combined with weighing: thermal drift, carbon deposits on the
punch, the gas flow it disturbs, and a load path that must not upset the mass reading. Highest risk of
the set; the mechanical and growth tasks (issues 21 and 19) should say whether it is feasible before the
proposal promises it.

### SQ-06. What stress does a forest put on a thin metal foil, during growth and after?

Grown on thin stainless steel foil, how much stress does a forest exert on its substrate as it grows, and
what does it add to the foil's bending stiffness and damping afterward, as-grown and infiltrated?

**Known and open.** Forests grow directly on metals, including stainless steel, often without a barrier
layer or added catalyst ([Talapatra et al. 2006](https://doi.org/10.1038/nnano.2006.56), *abstract*;
[Moyer-Vanderburgh et al. 2023](https://doi.org/10.1016/j.carbon.2023.02.054)), and BYU has grown
carbon-infiltrated forests on 316L stainless steel without an added catalyst
([Stevens et al. 2018](https://doi.org/10.1063/1.5034471), *abstract*). The mechanics of forests on metal
substrates have not been studied thoroughly ([Roumeli et al. 2019](https://doi.org/10.3390/nano9030444));
the 2023 review of forests on flexible metals covers friction but no bending or compression. BYU has
bent infiltrated beams in three-point bending ([Hanna et al. 2014](https://doi.org/10.1109/JMEMS.2014.2312847),
*abstract*). Rob's idea (debrief 02:24) is to grow on thin foil and use three-point bending to separate
the forest's response from the foil's. Growth stresses have been simulated
([Maschmann 2015](https://doi.org/10.1016/j.carbon.2015.01.013); Hajilounezhad et al. 2019) and inferred
from residual stress in pristine forests (Hart 2014); twelve searches found no measurement of substrate
curvature during forest growth.

**Only this instrument.** The foil's own bending response is measured in the chamber after the same heat
treatment and before growth, then again after growth, on the same specimen (C3), which separates the
foil's own change during the thermal cycle from the forest's contribution; its curvature is followed
during growth (a multi-beam optical stress sensor, section 5). A commercial bend tester needs the foil
removed, which adds handling and gives only one of the two states per specimen.

**Why a closed loop.** Weak; this is mainly about measuring one specimen before, during and after growth
without handling, which a scripted sequence does. The agent's role is choosing foil treatments and
catalysts in a campaign.

**Measurements.** Foil curvature during growth (radius of curvature to meters or better on a 10 to 50 µm
foil, agent-proposed), three-point bend force and deflection on foil before and after growth (forces
around 1 mN to 1 N), temperature uniformity along the foil.

**An answer looks like.** Growth stress against time and height for two or three conditions, and the
forest's bending stiffness and damping, separated from the foil's, for as-grown and infiltrated forests.

**Riskiest part.** Catalyst and support on stainless foil (adhesion, iron diffusing into the foil); the
growth task (issue 19) owns the substrate choice.

### SQ-07. How does a forest's porosity steer infiltration, and how do properties rise with infiltrated mass?

How do the as-grown forest's density profile and the infiltration conditions set how carbon (or another
material) fills the forest, and how do stiffness and strength rise with infiltrated mass, measured on the
same forest step by step?

**Known and open.** BYU's carbon-nanotube-templated microfabrication grows patterned forests and
infiltrates them with carbon or silicon so they can be released and handled
([Hutchison et al. 2010](https://doi.org/10.1109/JMEMS.2009.2035639);
[Song et al. 2011](https://doi.org/10.1002/adfm.201001851), both *abstract*). Infiltration time sets
stiffness: BYU's microelectrode forests went from 19.6 to 168 MPa effective modulus between 0 and 30 s of
infiltration at 900 °C, with 34 to 74 % scatter, and the authors report "no effective way to measure the
potential spatial gradient of carbon deposition and forest density"
([Roberts et al. 2026](https://doi.org/10.3389/fnins.2026.1864874)). Batch scatter forces destructive
testing ([Fagergren et al. 2019](https://doi.org/10.1088/1361-6439/ab3fd2), *abstract*), coatings
penetrate less deeply with each cycle in a 1.3 mm forest ([Kane et al. 2019](https://doi.org/10.1116/1.5085051),
*abstract*, atomic layer deposition), and coatings tune the modulus over about three decades
([Brieland-Shoultz et al. 2014](https://doi.org/10.1002/adfm.201400851), *abstract*). Infiltration-property
curves so far use a separate specimen for each infiltration time.

**Only this instrument.** It weighs the forest during infiltration (C1) and tests it at chosen
infiltrated masses without removing it (C3), so the starting forest is the same at every step and its
growth history is known (C4). In a commercial furnace each infiltration level is a new specimen grown in
another run.

**Why a closed loop.** Stopping infiltration at a target mass is simple feedback. Choosing growth and
infiltration together to reach a target property is where the agent helps; this question leans more on
automation than on AI.

**Measurements.** Mass gain during infiltration (resolution as SQ-01, range up to tens of milligrams),
height (shrinkage), punch and bend tests as SQ-04 and SQ-06.

**An answer looks like.** Infiltration kinetics against the starting density profile, and stiffness and
strength against infiltrated mass fraction for single forests, compared with BYU's earlier
separate-specimen data.

**Riskiest part.** Infiltration conditions (900 °C in BYU's process, and its gases) beyond the growth
envelope; the growth and safety tasks (issues 19 and 25) need them early.

### SQ-08. Why do nominally identical runs differ, and can in-situ feedback remove the difference?

What makes forests grown to the same recipe differ, in height and density and in the pore structure, walls
and openings that collimators, ultra-black coatings and chromatography plates depend on? How much of the
spread does each cause explain (water and oxygen transients, the tube's history, the catalyst film and its
minutes in air, the preheat, the position in the tube, infiltration), how much comes from growth and how much
from infiltration, and can measuring every run and correcting the recipe during the run make forests
reproducible? (Revised 2026-12-31, issue 122, agent-proposed: pore structure, patterned geometry and
infiltration added after Sterling's follow-up; the draft for the proposal is
[`proposal/reproducibility-theme.md`](../proposal/reproducibility-theme.md).)

**Known and open.** Across 280 forests grown to one recipe, the coefficient of variation was 31 % for
height and 63 % for density; humidity, barometric pressure and sample position contributed, and isolating
the system and automating sample placement cut the variation by more than half
([Oliver et al. 2013](https://doi.org/10.1021/nn400507y)). Transients in moisture and carbon contribute
significantly, and a decoupled recipe cut the height variation from 20 % to 4 % ([Li et al. 2016](https://doi.org/10.1021/acs.jpcc.6b02878)).
Baking the reactor cut the height variation sixfold, but the residual "might be caused by variations in
the chemical state of catalyst nanoparticles" ([Lee et al. 2019c](https://doi.org/10.1021/acs.iecr.9b01725));
leaving the reactor idle for 90 days instead of 1 gave forests more than ten times taller, traced to
water from the walls ([Tomaraei et al. 2022](https://doi.org/10.1115/msec2022-85633)). In a commercial
system the height rate drifted from run to run while the mass rate stayed steadier
([Meshot et al. 2020](https://doi.org/10.1016/j.carbon.2019.12.023)). How much of the spread comes from
the catalyst, the reactor's history or the gas, run by run, is open. So is everything beyond height and
density: no run-to-run spread of pore structure, of patterned walls and openings, or of infiltrated carbon
has been published ([spreads-and-sem.md](../metrology/pore-structure/literature/spreads-and-sem.md)), and
Rob's patterned, partly infiltrated forests need "reproducible geometry and pore structure" (PR 114).

**Only this instrument.** Every run's kinetics, height and mass, logged with humidity, oxygen,
temperature and reactor history on one time base (C1, C4), with correction during the run (C2). Much of
the variance budget can be built on a well-instrumented vendor-built reactor: Bedewy's group watches
height and logs humidity in a reactor CVD Equipment built to its design
([Lee et al. 2019a](https://doi.org/10.1115/msec2019-2847); Abdulhafez et al. 2020; Tomaraei et al. 2022). What needs this
instrument is the per-run density, which height misreads (Meshot et al. 2020), and the correction during
the run; and, for pore structure, the catalyst read on every coupon before air (REQ-205), a plain twin
beside every patterned sample (REQ-206), its mass and pore structure read after every run (REQ-424,
REQ-261), and infiltration in its own furnace, so growth and infiltration separate (DEC-262).

**Why a closed loop.** Correction has to happen during the run, from the forest's own signal; anomaly
detection across hundreds of runs is a pattern problem suited to the agent.

**Measurements.** SQ-01's height and mass; water and oxygen in the feed and exhaust at ppm level; reactor
state (bake history, idle time, wall deposits) recorded per run; the twin's pore structure after
infiltration (REQ-261), the carbon infiltration adds, and the sample's wall and opening widths.

**An answer looks like.** A variance budget (how much of the spread in lifetime, height, density, pore
structure and patterned geometry each factor explains, with growth and infiltration separated), and the
spread with and without feedback for one recipe over many runs: about 130 runs over six to eight weeks
([the study](../proposal/reproducibility-theme.md), section 4).

**Riskiest part.** Low: it needs the instrument running many runs, which SQ-01 to SQ-07 provide.

## 4. Precedent: what has been built, and what it lacked

Automated and closed-loop growth of carbon nanotubes is established; what has not been combined is
in-situ height and mass of a forest, decisions made inside a run, and mechanical tests of the same forest
in the growth chamber. Rows marked *abstract* rest on an abstract (bibliography tags).

| System | Group, years | What it grew | Measured during growth | Decision loop | Throughput | What it lacked for these questions |
|---|---|---|---|---|---|---|
| ARES ([Nikolaev et al. 2016](https://doi.org/10.1038/npjcompumats.2016.31); [Chang et al. 2020](https://doi.org/10.1038/s41598-020-64397-3); [Rao et al. 2021](https://doi.org/10.1038/s41524-021-00629-y); [Waelder et al. 2024](https://doi.org/10.1016/j.carbon.2024.119356), [2025](https://doi.org/10.1063/5.0267704)) | AFRL (Maruyama), 2014 to 2026 | Single-wall nanotubes as sparse films and bundled mats on laser-heated 10 µm silicon pillars | Raman G and D bands about every 5 s; pillar temperature from the silicon band | Between runs: random forest with a genetic algorithm (2016), then Bayesian optimization (2020 to 2025) | Up to 100 runs a day; about 100 planned runs in about 8 h (2020) | Forests avoided on purpose: "we explicitly desire sparse growth, not forests, since the CNT forest occludes the silicon substrate from the laser" (Waelder et al. 2024, preprint p. 9). Bundles too sparse for "counting or weight gain measurements" (Rao et al. 2021, p. 5). No height, mass or density; no mechanics |
| AIST water-assisted growth and automatic reactor ([Hata et al. 2004](https://doi.org/10.1126/science.1104962); [Yasuda et al. 2008](https://doi.org/10.1063/1.2987480); [Chen et al. 2015](https://doi.org/10.1039/c5nr01125f); [Lin et al. 2023](https://doi.org/10.1021/acsnano.3c07587); [Muroga et al. 2026](https://arxiv.org/abs/2611.00739)) | AIST (Hata, Futaba), 2004 to 2026 | Millimeter-tall single-wall forests | Forest height by a telecentric monitor with 1 µm resolution, used for automatic control of forest height (2008, *abstract*) | Offline machine learning on 585 runs from "an automatic synthesis reactor" (2023, *abstract*); in-situ height curves proposed for "mid-growth decision points" (2026 preprint, not yet run in a loop) | About 330 forests in one study (Chen et al. 2015, *abstract*) | No in-situ mass or density. In the 2026 preprint, the height curve improved predictions of yield and height but not of density or G/D ratio, and the authors call for "complementary in-situ signals". No mechanics |
| Robofurnace ([Oliver et al. 2013, RSI](https://doi.org/10.1063/1.4826275)) | MIT and Michigan (Hart), 2013 | Multiwall forests in a tube furnace | Height of the tallest point by camera through a quartz viewport; growth rate from it | Scripted recipes; a 10-sample magazine and transfer arm | 16 or more runs a day, under 1 h of user time | Neither density nor alignment during growth; scripted, with no planner and no mechanical testing. It cut the coefficient of variation of height and density to 15 % and 23 %, against 31 % and 63 % by hand |
| In-situ kinetics reactors ([Bedewy et al. 2009](https://doi.org/10.1021/jp904152v); [Meshot et al. 2012](https://doi.org/10.1021/nn300758f); [Puretzky et al. 2008](https://doi.org/10.1088/0957-4484/19/05/055605)) | ORNL and Michigan, 2008 to 2012 | Forests | Height by laser displacement or imaging; nucleation and alignment by synchrotron X-ray scattering (2012, *abstract*) | None; constant recipes | Low | Mass weighed after growth, so density of new growth came from many forests, each grown for a different time (Bedewy et al. 2009). No mechanics |
| Load-probe reactor ([Dee et al. 2019](https://doi.org/10.1021/acs.chemmater.8b03627)) | MIT (Hart) with AFRL and Brookhaven, 2019 | Forests under compressive load | Force under feedback control, displacement, side camera | None; manual experiments | Low | Compression only; "still limited to observing average mechanochemical effects on the CNT ensemble"; no mass, so a slower forest under load cannot be split into slower tubes or fewer tubes; no planner |
| Autonomous research robot ([NSF award 2026847](https://www.nsf.gov/awardsearch/showAward?AWD_ID=2026847)) | Missouri (Maschmann), 2020 to 2024 | Forests in an environmental SEM on a thin-film heater | SEM images (growth rate, areal density) | Knowledge-based control proposed; machine learning trained on simulated forests | Not reported | The outcomes report describes no closed-loop growth and no measured mechanics of real forests ("initial results were generated considering only 2D simulations") |
| CARCO ([Li et al. 2025](https://doi.org/10.1016/j.matt.2024.11.007)) | Peking University and others, 2024 to 2025 | Horizontal nanotube arrays on sapphire | None; SEM after growth | Random forest and language models | More than 30 runs a day | Sensing only after growth, on horizontal arrays rather than forests, and without mechanical testing |
| Neighbors: autonomous pulsed laser deposition ([Harris et al. 2024](https://doi.org/10.1002/smtd.202301763)); BEAR ([Gongora et al. 2020](https://doi.org/10.1126/sciadv.aaz1708), *abstract*) | ORNL, 2024; Boston University, 2020 | Thin films; 3D-printed structures | Reflectivity and Raman; compression tests | Bayesian optimization | 21 samples a day (PLD) | PLD: not nanotubes, plume data "currently used only for correlation". BEAR: mechanics in a loop, with no synthesis |

What the record shows, and what this instrument adds:

1. **Forest mass has not been measured during growth.** Density histories came from many forests weighed
   after growth (Bedewy et al. 2009), and AIST's 2026 preprint finds the height curve alone does not
   predict density (Muroga et al. 2026). C1 adds the mass.
2. **Closed loops on nanotubes choose between runs.** ARES picks each next run's conditions; in-situ
   signals in such systems "typically serve to evaluate the outcome of each experiment" (Muroga et al.
   2026). Decisions inside a run are proposed there but not yet demonstrated. C2 and C5 make them.
3. **Mechanics during growth was done once, by hand, without mass.** Dee et al. (2019) held a
   compressive force on growing forests and found that a hundredfold increase in force slowed the average
   lengthening rate about fourfold. C1 and C3 add which of the two (slower tubes or fewer tubes), and
   tests of the same forest after growth.
4. **Not found in any paper read:** forests grown on thin stainless foil and bent in the reactor, cyclic
   loading or shaped punches tied to each forest's growth record, or step-by-step infiltration of one
   forest. That is an absence from the sources read; someone may still have done it.
5. **Run-to-run scatter is the known limit** (20 to 30 % in ARES, [Nikolaev et al. 2016](https://doi.org/10.1038/npjcompumats.2016.31);
   15 to 63 % in Hart's forests, above). Every question here leans on per-run measurement for that reason.

Rob is a co-author of two of AIST's high-throughput studies, about 330 and 340 forests
([Chen et al. 2015](https://doi.org/10.1039/c5nr01125f); [Chen et al. 2016](https://doi.org/10.1039/c5nr05537g),
both *abstract*); section 7 asks what AIST's reactor does now.

## 5. Commercial check

Rob's test needs the commercial alternatives named, with what each offers and lacks for these
questions. Product pages read on 2026-12-09; nothing below came from a vendor conversation, and
prices are left to the vendor survey task (issue 26).

| System | What it is | Offers (from the page) | Lacks for these questions |
|---|---|---|---|
| [CVD Equipment ET3000EXT](https://cvdequipment.com/firstnano-systems/easytube-3000ext/) (FirstNano EasyTube 3000EXT) | General-purpose hot-wall tube CVD, "for University Labs and Industry R&D Facilities" | 3-zone furnace to 1200 °C; up to 16 mass-flow-controlled gas lines; CVD_WinPrC software with "real-time process control, data logging, and recipe editing"; hardware and software interlocks; residual gas analyzer option | The page lists no measurement of the forest during growth (height, mass, optical or Raman) and no mechanical testing, and names no external programming interface |
| Vendor-built custom reactor (CVD Equipment, to Bedewy's design; [Lee et al. 2019a](https://doi.org/10.1115/msec2019-2847)) | Cold-wall rapid-thermal reactor with a separate gas preheater, built by a CVD vendor to a research group's design | Gas preheater; 12 infrared lamps in three zones; a camera port, used to measure forest height by video ([Abdulhafez et al. 2020](https://doi.org/10.1115/1.4046033)); programmable recipes with logged temperature, pressure and flows; a humidity sensor added on the exhaust ([Tomaraei et al. 2022](https://doi.org/10.1115/msec2022-85633)) | Shows that a vendor will build height imaging and logging into a custom reactor. The papers report no mass measurement during growth, no mechanical testing and no planner changing the gas during a run |
| Aixtron BM Pro (formerly Black Magic) | Cold-wall thermal and plasma CVD for CNTs and graphene. No current product page found on aixtron.com; read from a [university facility listing](https://www.polyu.edu.hk/umf/facility/cleanroom/aixtron-bm-pro-4-pecvd/) | Substrates to 4 in; heater ramps to 300 °C/min; closed-loop infrared wafer temperature control; thermal and plasma modes; automatic process control | The listing names no in-situ measurement of the film or forest and no mechanical testing |
| [Moorfield nanoCVD-8G](https://qdusa.com/siteDocs/productBrochures/Moorfield_Nanotechnology_nanoCVD-8G_Graphene_Brochure.pdf) (brochure via a distributor) | Benchtop rapid-heating CVD | 1100 °C; 20 × 40 mm² substrates; touchscreen recipes; data logging and recipe upload through NanoConnect | Marketed for graphene; the brochure lists neither in-situ monitoring of the film nor mechanical testing |
| [Linkam CCR1000](https://www.linkam.co.uk/ccr1000) catalysis cell | Heated gas cell under a microscope for in-situ Raman | Ambient to 1000 °C at up to 200 °C/min; gas flow; lid windows for brightfield and Raman microscopy | Holds a sample on a filter under a microscope window for optical and Raman measurement; the page states no sample height (a millimeter-tall forest is unlikely to fit) and offers neither mass nor mechanical measurement |
| [Bruker Hysitron PI 89 with heating](https://www.bruker.com/en/products-and-solutions/test-and-measurement/nanomechanical-instruments-for-sem-tem/sem-and-tem-heating.html) | In-situ nanomechanical testing in an SEM | Indentation and compression with sample and probe heaters, options to 800 °C and 1000 °C; SEM "high vacuum environment limits the oxidation of the sample" | Tests in SEM vacuum: the forest must first be cooled, taken out of the reactor, exposed to air and mounted |
| [k-Space kSA MOS](https://k-space.com/product/mos/) | Multi-beam optical sensor for substrate curvature (film stress) during deposition | Real-time "curvature, stress, reflectivity and growth rate", stress from curvature through Stoney's equation; radius-of-curvature resolution "in the 20-50km range"; applications listed include sputtering, PVD coatings, MBE and MOCVD; optics "mounted directly to the vacuum or process chamber viewport" | A sensor only: none of the CNT systems above offers it, and it needs a viewport facing the substrate. A candidate part for SQ-06 (in-situ task, issue 20) |

**What a commercial system can do.** A tube furnace or cold-wall CVD system with mass flow controllers
grows forests to a recipe, and recipes can change gas flows at set times. A vendor will also build a
custom reactor with a camera port, a gas preheater and logging to a group's design (the CVD Equipment
row); such a system watches height, logs humidity and can stop growth when termination is detected
([Lee et al. 2019b](https://doi.org/10.1021/acs.jpcc.9b07894)). Paired with a commercial nanoindenter, a
furnace maps recipe settings to mechanics, one forest at a time, after each forest is cooled, removed and
mounted ([Raney et al. 2011](https://doi.org/10.1016/j.carbon.2011.04.066) did this for hydrogen
concentration). Interrupted runs and growth marks recover a height history, and density profiles have
come from forests weighed after growth and mapped at a synchrotron
([Bedewy et al. 2009](https://doi.org/10.1021/jp904152v); [Meshot et al. 2020](https://doi.org/10.1016/j.carbon.2019.12.023),
in a commercial Aixtron system). Mass during growth has been measured with an oscillating microbalance
on catalyst powders and catalyst-coated silicon ([Švrček et al. 2006](https://doi.org/10.1063/1.2192515);
[Le Normand et al. 2009](https://doi.org/10.1021/jp8111952), both *abstract*); no paper read weighs a forest
while measuring its height. None of these measures a forest's height and mass together during every run, changes
the gas in response, and tests the same forest mechanically without handling it.

## 6. Where the national priorities memo fits (M-26-16)

The FY 2028 R&D priorities memo is in [`reference/policy/`](../reference/policy/README.md); NSF 27-500
places MRI under its "Expand World-Class R&D Infrastructure for Broad Use" priority. The full mapping
is issue 11's work (`proposal/national-priorities.md`, PR 15). For the science case, four passages bear
directly; every quote below was checked against the memo's text on the cited page (the page numbers
printed on the memo equal the PDF's).

1. **The questions are foundational materials science.** The memo asks agencies to prioritize "the
   structure, properties, synthesis, and characterization of materials" and "catalysis, synthesis, and
   reaction mechanisms" (p. 3). SQ-01 to SQ-03 and SQ-08 are questions about a catalytic synthesis and
   its mechanisms; SQ-02 and SQ-04 to SQ-07 join synthesis to structure and properties.
2. **The mechanics questions are mechanics of materials.** "...the thermal, fluid, and mechanical
   sciences, including solid mechanics and the mechanics of materials" (pp. 3-4): SQ-04 to SQ-07.
3. **The memo's condition on AI.** Agencies "should seek out proposals that thoughtfully integrate AI into
   scientific workflows, rather than projects that apply AI for incremental gains or without clear
   justification for why the problem requires AI-specific methods" (p. 5). Each question in section 3
   says why its decisions need a closed loop, and the reasons differ in strength. The strongest are
   decisions made inside a run, at a moment that differs from run to run (SQ-08): SQ-03 changes the gas
   as the measured growth rate falls, SQ-01 times a perturbation to that forest's measured state, and
   SQ-05 keeps a punch on the rising forest and chooses when to load it. SQ-02 and SQ-04 are costly
   experiments in a large space, where picking the next condition by the model's uncertainty is the
   planner's job. SQ-06 and SQ-07 rest more on automation than on AI (a scripted sequence measures the
   same specimen before, during and after a step), and the proposal should say so.
4. **Robotics and automated laboratories; experimental records.** The memo asks for "investments in
   robotics, automated laboratories" (p. 6), and for incentives to share "experimental records, negative
   results, and operational data from laboratory procedures" (p. 6). Every question here depends on the
   complete record of every run, failed and stopped runs included (SQ-08 most of all). The same sentence's
   "autonomous control of large-scale experiments in which AI systems generate hypotheses, conduct
   experiments, interpret results, and iterate in real time" (p. 6) is attached to large-scale
   experiments and user facilities; this instrument is neither, so describe its loop in our own words
   (as PR 15 advises) rather than quote that clause about it.

Not claimed here: mid-scale instrumentation, a user facility, industrial-scale data, a foundation model,
or "fully autonomous" operation (PR 15, section 4).

## 7. Questions for Rob

1. **Which of SQ-01 to SQ-08 does your group most want answered?** Accept, reword or drop each; the
   accepted ones need your words quoted (requirements-and-risks skill). Are any already answered by work
   we haven't found, including your own?
2. **Which forests matter most?** Multiwall forests from Fe on Al2O3 with ethylene, as in BYU's
   CNT-templated microfabrication, or water-assisted single-wall forests, or both? This sets the
   temperature, gases and density range the instrument must cover.
3. **Porosity.** Your group's 2026 microelectrode paper reports "no effective way to measure the potential
   spatial gradient of carbon deposition and forest density" (Roberts et al. 2026). Is that the problem
   SQ-02 and SQ-07 should lead with? What range and depth resolution of density matter to you, and what
   is porosity for in your work (infiltration templates, separations, something else)? Is weighing after growth precise
   enough for any of your questions, or is the in-situ profile the point?
4. **Infiltration.** Carbon infiltration as in CNT-M, in the same chamber at higher temperature, or other
   materials? Does SQ-07 belong in this instrument or in your existing furnace?
5. **Mechanics.** Which test first: flat punch, cyclic loading, or bending of forests on foil? At growth
   temperature, after cooling in inert gas, or after air exposure? Brian may have a view on punch shapes.
6. **Growth under load (SQ-05).** Hart's group has already held a controlled force on growing forests
   (Dee et al. 2019). What is new here is weighing the loaded forest (slower tubes or fewer tubes) and
   shaped or cyclic punches, on the riskiest hardware in the set (a punch in the hot zone next to a
   balance). Still worth it for the proposal, or a later extension?
7. **Prior data.** Do you have growth logs or mechanical data (published or not) that could seed the
   models? Unpublished data would stay out of this public repo (in `private/`).
8. **Precedent.** You co-authored AIST's high-throughput forest studies (Chen et al. 2015, 2016). What
   does AIST's automatic reactor do today, and does their 2026 preprint on mid-growth decisions (Muroga
   et al. 2026) change how SQ-03 should be pitched? Should the proposal ask Don Futaba's group, or AFRL,
   for a letter as a development partner? (Drafts would go under `outreach/` for Sterling; nothing is
   sent from here.) Separately, NSF funded an "intelligent autonomous research robot" for nanotube
   forests at Missouri (award 2026847, 2020 to 2024); reviewers may know it, so do you know what it
   achieved beyond its outcomes report?

## 8. How this was made, and its limits

Searches were manual, on 2026-12-09: the Crossref, OpenAlex and Semantic Scholar APIs, arXiv, OSTI and
general web search, with backward and forward citation chasing for the key papers, in three parallel
threads (precedent; growth and termination; mechanics and porosity), about 300 logged queries and
lookups. The log is [`literature/sources.md`](literature/sources.md). Every DOI was checked at Crossref
(the bibliography builder re-checks them). Full text was read for open-access copies (publisher open
access, arXiv, PubMed Central, OSTI, NSF's public access repository, university repositories) and,
through the lab Pi browser on BYU's network, for four key paywalled papers (Bedewy et al. 2009, Hart and Slocum
2006, Oliver et al. 2013, Pathak et al. 2013). ScienceDirect showed a captcha and AIP a security check
through the Pi, so neither was used further. Papers read only as abstracts are tagged `abstract-only` in
the [bibliography](bibliography.md) and marked *abstract* where cited. Google Scholar was not used, and
the Semantic Scholar API was rate-limited for most of the run.

Edison was not used: its login returned 403 Forbidden for the repository's key on every try
([`literature/edison/README.md`](literature/edison/README.md)). The four queries are committed so a later
run can submit them and compare.

The commercial check uses product pages only, read on 2026-12-09 (section 5); no vendor was contacted.

Every number in the measurement lists is agent-proposed. The in-silico check gives the basis for the
height and mass figures; the in-situ and mechanical tasks (issues 20 and 21) own the methods and will
revise them.
