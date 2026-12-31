# Candidate lead questions for the MRI proposal

*Status: draft by Claude, 2026-12-31. Rob Davis has not picked a question, and nothing here is accepted. Errors, run counts and success rates marked as calculated come from the scripts in [`models/`](models/); none has been measured.*

The proposal should lead with question 1: what makes patterned, partly filled forests differ from run to run, and can the instrument correct for it? Optics and chromatography need the same shape and the same pores every time. Published BYU work reports results that vary at a fixed recipe ([the papers review](davis-papers.md)). Answering the question takes iron measured before air, controlled loading, growth, filling and weighing, all on the same forest.

Questions 2 and 3 give the AI what it needs to know to make those corrections, so all three belong in the proposal. Question 4 shows the payoff, but it needs this instrument least. None of the four counts on new lab results before the January 29 deadline.

| Question | Why this instrument | What the AI chooses | Runs, and days if nonstop |
| --- | --- | --- | --- |
| 1. What makes them differ from run to run | Measures iron before air, controls loading, weighs before and after filling | Growth and filling time to suit the iron and weight each forest has | 76 in 4 to 7 days |
| 2. How iron, growth and filling together set pore size | Sets and measures the iron for every run | Which combinations to try next | 120 in 5 to 10 days |
| 3. How the pattern changes growth and filling | Puts any iron thickness on any pattern | Where a prediction from plain forests is likely to fail | 75 in 3 to 6 days |
| 4. Which structure each use needs | Hardly needs it | Which structure to try next for each use | Uses forests from 1 to 3 |

The counts and days are Claude's estimates for one tube working around the clock, which needs BYU safety approval, with the forests from about 20 runs filled together. By hand, at two to four runs a day, question 1 alone would take 19 to 38 working days.

## The forests and the outcome

The main use is patterned forests, partly filled with carbon or another material, for ultra-black optics, collimators and chromatography. So the outcome to control is the shape and pores of a filled forest.

Every run makes two simple pieces side by side: a sample with one pattern, and a plain twin. Each is 7 × 15 mm with a forest on 6 × 13 mm of it. The two fit the 15 mm pocket already drawn, once a 1 mm rib is added between them. Neither carries any test feature. A test that needs a full 15 mm square would run without a twin.

Three other ideas play a supporting part:

- **Stiffness** shows whether a filled forest survives liquids and handling. It also shows why iron and filling belong together: the stiffest filled beams came from 4 nm of iron after 30 minutes of filling, but from 10 nm after 120 ([Hanna 2014](https://doi.org/10.1109/jmems.2014.2312847), pp. 1334-1335). The paper doesn't say how many wafers each thickness used, so wafer differences could explain part of it.
- **Air exposure of the iron** is a short side test. As drafted, the iron is measured before air but crosses the room once on its way to the tube.
- **Changing the gas during a run** waits for a later phase.

Height and density would not be new targets for AI. [Zhu 2026](https://doi.org/10.1093/nsr/nwag583) hit height, density and alignment targets in 26 of 27 test batches with a model that chose both catalyst and recipe. A group at AIST in Japan is [building a system](https://unit.aist.go.jp/ncm/ja/groups/nanochem-G.html) that will choose both and measure weight and shape. Neither mentions filling, pore size or patterns, and no paper found adjusts the filling of a forest from measurements.

## How shape and pores would be measured

| What it gives | How | On which piece | Expected error between samples |
| --- | --- | --- | --- |
| Porosity | Dry weight, height and area | Both | 0.6 percentage points on a plain forest, 1.5 with 4 µm walls |
| Pore size (the gap between tubes, or the mean 4V/S) | How fast the forest drinks oil from a needle | Plain twin | 4% |
| Porosity a second way. Against the weight, it gives the carbon's density or the sealed-off void, not both | How much oil it takes before it stops | Plain twin | 2 percentage points |
| Walls, openings and lean | Microscope images from above | Sample | Standard |
| Pores inside thin walls, and whether the top has closed | Cross-section SEM of a broken piece | A few samples | Uses up the sample, and is hard to do well: not a routine check |

The errors are calculated for straight, evenly spaced tubes 100 µm tall. They still need a check on about a dozen filled pieces.

**Which pore size.** The gap between neighboring tubes and the mean pore size 4V/S are different numbers. In filled forests the mean is 3 to 5 times larger (54 nm gap, 196 nm mean, calculated). The oil test gives either, and transport equations need the mean ([vocabulary](infiltration-vocabulary.md)).

![Every run makes a patterned sample and a plain twin; the twin takes up oil from a needle; uptake speed gives pore size and the plateau gives porosity](figures/porosity-oil-test.png)

*Calculated curves, not measurements. Method and open points: [`porosity-test.md`](porosity-test.md).*

**Why both weight and oil.** BYU already gets density from weight and size by hand ([Kemper 2025](https://physics.byu.edu/docs/thesis/1845)). But the same weight of carbon can sit on many thin tubes or a few thick ones, and the pores differ. Weight can't tell the two apart, but the speed of the oil can. The total oil uptake adds one more number: the carbon's density, measured first on light fillings where nothing is sealed, and after that the sealed-off void.

**The oil test.** A needle brings a drop of hexadecane, a thin oil that hardly evaporates, into contact with the forest and stays in it. A camera films from the side, as in a contact angle goniometer, so that a pump can keep the wet spot 1 mm wide and supply only what the forest drinks. Nothing has to see the wet front. A twin takes about 6 µL in 11 to 15 minutes, while the next run is growing.

**Its limits.** The test uses up the twin. It shows what the run made, not what the pattern did to it, so pores inside thin walls stay unknown until question 3 is answered. Every method here gives an average; none gives the spread of pore sizes, which matters for chromatography. The calculation assumes that the oil wets the carbon fully, which one drop on a flat, carbon-coated chip can confirm. Bare forests must never be wetted, because they collapse. They should be weighed in dry gas, because in room air they can hold more than their own weight in water ([Stein 2014](https://doi.org/10.1021/nn5002408) (not read in full)).

## 1. What makes filled, patterned forests differ from run to run, and can the instrument correct for it?

Automation alone hasn't solved this. In 26 identical automated runs, height still varied by 15% and density by 23% ([Oliver 2013](https://doi.org/10.1063/1.4826275) (not read in full)). In a BYU thesis on black coatings, separate growths differed about five times more than repeat readings of one sample ([Laughlin 2022](https://scholarsarchive.byu.edu/etd/9579), pp. 41-44).

Two older BYU student reports show how much the wafer and a clean tube can matter. In one, runs at a nominal 5 nm of iron, apparently from separate evaporations, gave forests from about 35 to 147 µm tall ([Hutchison 2008](https://physics.byu.edu/docs/thesis/95), p. 10). In the other, each recipe kept to one wafer, the tube was burned clean before every run, and height varied by only 5 to 10% ([Black 2009](https://physics.byu.edu/docs/thesis/170), pp. 2-3 and Table 3). The recipes differed, so this is only a hint.

There are four suspects, and no study found so far separates them:

- **The iron.** After air, one film in the BYU group's own study could be anything from 3.7 to 4.9 nm, depending on the oxide assumed ([Allen 2026](https://doi.org/10.1116/6.0005371)).
- **Water and oxygen let in at loading,** which loading under argon would control. None of the BYU papers reviewed measured the water.
- **Temperature and gas in the furnace.** In the repository's model, 5 °C changes the filling rate by about 11%.
- **What earlier runs left in the tube.**

The test is four groups of 19 runs, in random order:

1. Iron on target, loaded under argon
2. Iron on target, loaded in room air
3. Iron shifted at random by up to a few tenths of a nanometer, loaded under argon
4. The same shifts, with the AI adjusting growth and filling for each forest

Groups 1 to 3 separate the causes. Group 2 against group 1 shows what loading adds, and group 3 against group 1 shows what the iron adds. The spread left in group 1 comes from the furnace itself: its temperature, its gas, or what earlier runs left in it. The logs of temperature, moisture and runs since the tube was burned clean can narrow that down further. In Claude's simulation, the groups pick out the largest cause about 80 to 100% of the time when it is at least twice the others.

Groups 3 and 4 test the correction, with enough runs to show the spread cut in half. Correcting the filling doesn't need the cause to be known, because it acts on each forest's own height and weight. If the number of tubes varies by 20% between runs, a fixed filling time leaves the pore gap varying by 20%, by Claude's calculation. Weighing each forest bare and again partway, then topping it up, brings that to 7%.

- **Objection to expect:** Cleaner gas may be enough. One lab got height variation under 1% that way, though the gain in density wasn't statistically clear ([Tomaraei 2021](https://doi.org/10.1115/1.4050010)). Groups 1 and 2 test this directly.

## 2. How do iron, growth and filling together set pore size, from top to bottom?

The simplest rule is that the gap equals the spacing between tubes minus the carbon on them. Iron and growth set the spacing, and filling sets the carbon. No paper found tests this rule through a whole forest.

It should fail first at the top. A closed top costs blackness: measured reflectance rose from 0.06% to 3.3% after five minutes of filling, and fell back under 0.1% after a minute of oxygen plasma (Laughlin 2022, pp. 26-28). The repository's model shows the same tendency for a plain forest, with calculated gaps of 54 nm from the base to mid-height and 41 nm at the very top after a light filling at 900 °C.

The iron matters because it changes both the number and the width of the tubes. In the same thesis, 1, 4 and 7 nm of iron gave fewer and wider tubes in that order (p. 38). BYU's best chromatography plates came from 4 and 6 nm ([Kanyal 2013](https://doi.org/10.1116/1.4795859)). All but one of the BYU papers that name their method evaporated the iron, so the best thicknesses may differ for sputtered iron.

The test is about 40 combinations of iron, growth and filling, three times each. The AI picks the ones where the rule is least certain.

- **Objection to expect:** Premade films in a commercial furnace could cover part of this. The case rests on knowing each film's iron and weighing every forest.

## 3. How does the pattern change growth and filling?

A recipe found on plain forests hasn't been shown to carry over to a pattern, for growth or for filling.

**Filling is an open experimental question.** Do patterned walls fill more uniformly than a plain forest, and does the difference grow with infiltration temperature? No measurement found so far compares the two directly. Related measurements:

- Silicon solidly filled only about the top 20 µm of a plain forest, but filled forests up to 200 µm tall from top to bottom once 3 µm holes were patterned ([Hutchison 2010](https://doi.org/10.1109/JMEMS.2009.2035639), Sec. III).
- In solid beams 200 µm wide, 45 minutes of carbon left tubes near the base 68 nm thick at 950 °C, under a carbon cap, and 121 nm thick at 850 °C, with no cap ([Sypherd 2019](https://scholarsarchive.byu.edu/etd/7733), p. 16).
- Collimator walls 4 µm thick, filled for 10 minutes at 900 °C, measured about 500 kg/m³ (Kemper 2025, p. 5).

**Growth changes with the pattern.** On 1 nm of iron, 12.5 µm squares bent strongly at the shortest growth time, while 75 µm squares stood nearly upright ([Simsek 2026](https://doi.org/10.1039/d6ra07679c)). In a BYU thesis, patterns with 50 and 100 µm channels reached 1 mm in 30 minutes, while a 200 µm grid and a plain forest took 60 ([Olsen 2024](https://physics.byu.edu/docs/thesis/1712), p. 55).

The test is five patterns by five settings, three times each, with a plain twin beside every patterned sample. Infiltration temperature is one of the settings. Weighing shows how much carbon a wall took, not how evenly, so uniformity needs cross-section SEM on a few samples. The AI predicts the sample from its twin and spends runs where that fails. The prediction has to allow for the gas, because a plain forest uses more of it. By Claude's gas model, beside a grid with 25 µm openings, the gas that feeds growth is under 1% scarcer above the twin if that gas is ethylene, but 10 to 22% scarcer if it is a trace product such as butadiene. The twin costs the sample about 3% at most.

The question doesn't depend on how the pattern is made. Either way allows any iron thickness on any pattern:

- **Pattern in the alumina,** made ahead of time, with iron over everything. Nothing is done by hand after the iron goes on, but the openings must stay bare. For sputtered iron, that is published only up to about 3 nm ([Noda 2007](https://doi.org/10.1143/JJAP.46.L399)), and BYU's straightest walls came at 7 to 8 nm of evaporated iron ([Moulton 2012](https://doi.org/10.1088/0960-1317/22/5/055004)).
- **Pattern in the iron,** as BYU does now. The coupon arrives with resist on it, the iron is measured on the plain twin before air, and the resist is lifted off afterwards. Every coupon needs that wet step by hand, and its iron meets solvent and air before growth.

The growth test on patterned alumina is [optional before the deadline](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/2a0cc9d/proposal/optional-experiments.md). The proposal should call the first way untested above about 3 nm of iron, name the second as the fallback, and plan the test before the iron module's design is fixed.

- **Objections to expect:** There are no growth results on patterned alumina yet. The fallback answers that, because BYU already makes patterned forests that way. Uniformity is also hard to measure, even for a group that specializes in electron microscopy, so the proposal should say how it will be done and on how many samples.

## 4. Which structure do black coatings, collimators and chromatography each need?

This question tells the others what to aim for. It shouldn't lead, because BYU's benches could test forests made anywhere.

- **Black coatings** need an open top, as the reflectance numbers above show.
- **Collimators** need straight, even walls. In Kemper's masks, acceptance showed no clear trend with filling (p. 20).
- **Chromatography** needs even gaps. Micropillar columns got worse once machining errors of 100 to 200 nm met gaps of 250 nm ([Op de Beeck 2012](https://doi.org/10.1016/j.chroma.2012.03.054) (not read in full)). The instrument fills only with carbon, and most published nanotube plates use silica, so this needs a second coating step elsewhere.

## An optional January test

This test would measure run-to-run spread in BYU's present furnace and show whether it comes from the iron or the furnace. Records of past growths may already show it, if they say which wafer each piece came from. If they don't, about ten runs would do, with plain pieces and sputtered iron:

1. Cut small plain pieces from one reference wafer and from five to ten others, each coated in its own sputter run. Weigh every piece, and keep them under dry nitrogen between runs.
2. Burn the tube clean in air before every run, then grow a reference piece beside a piece from another wafer. Use one recipe over several days and note the room humidity. Weigh each piece again and measure its height.
3. Fill for about five minutes and weigh a third time. In Laughlin's thesis, forests filled for two or three minutes broke up or cracked in water, while four and five minutes held.
4. Give one piece of each pair the oil test. By hand, a small glass tube holding 2 µL of oil can be touched to the forest and filmed from the side as its level falls.
5. Optional: break three or four pieces for cross-section SEM. Judging how evenly a forest filled is hard even for an experienced microscopy group, so plan time for it and don't make the result depend on it.

A steady piece should vary by only 5 to 10%, going by Black's runs. The way the two pieces change then points to the cause. This result needs only heights and weights, not SEM:

| What the heights and weights do | Likely cause of the spread |
| --- | --- |
| Both pieces rise and fall together | Loading, temperature or gas |
| The reference holds, but its neighbors change | Iron that differs between wafers |
| Both change, but not together | Iron that differs across a wafer, or gas that differs across the tube |
| Both hold within about 12% | What the test removes: carbon left in the tube, or iron aging in air |

In the last case, the cure is to keep burning the tube clean and storing wafers under nitrogen. In Claude's simulation, ten runs pick the right row 82 to 98% of the time when the main cause alone gives a 20% spread and the others 5% each.

The test would also measure how much filled forests vary from run to run. It needs only BYU's present furnace and balance, and a camera.

## Question 1 needs filling in the instrument

Where filling happens has not been decided. Question 1 works only if filling is part of the loop. The repository already asks for filling at 800 to 900 °C in the growth cell (REQ-312), with gases the instrument has, so it needs no new parts. Two details should change: allow short fills of 4 to 12 minutes, where it lists 30 to 120, and take the forests out to be weighed first. Forests that need the same filling time would be filled together, and then the tube would be burned clean in air.

If filling stays in BYU's existing furnace, the instrument can no longer correct a forest after weighing it, and question 1 loses its strongest claim. Two risks need a test:

- **Leftover carbon** may change the next growth. A second tube would avoid that, but nobody has priced it.
- **The gas changes along the tube.** In the repository's growth model, acetylene differs by 10 to 33% between two points 18 mm apart, depending on the preheat. So each position in a batch needs its own correction.

## How the papers were read

Claude read Allen 2026 in full. Oliver 2013 would not open, so its numbers come from the repository's notes, and only the abstract of Stein 2014 was read. Several of the others came as an automatic summary of their full text, so check an exact number against the source before it goes in the proposal. Hutchison 2010 and Sypherd 2019 were read in full. The heights from Hutchison 2008 were read off a plot, and the spread from Black 2009 was recalculated, because its table divides by the number of runs instead of one less. [Kumar 2026](https://doi.org/10.1007/s00339-026-10208-x), on how synthesis settings affect the mechanical behavior of forests, is still unread, and someone with library access should read it before the proposal claims a gap on stiffness.

Free in PubMed Central: [Zhu 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC13914173/), [Simsek 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC13575859/).

In the repository, question 1 builds on SQ-08, and question 2 on SQ-07, SQ-34 and SQ-72. None of its 21 questions covers patterned growth.
