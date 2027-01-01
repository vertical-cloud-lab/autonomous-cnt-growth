# What the BYU group's papers show for the MRI proposal

*Status: Claude's review of the 135 entries on Rob Davis's BYU publication list, 2026-12-31, not yet reviewed by a person. It cites published papers and public theses only.*

These papers support an instrument in which AI sets both the catalyst and the growth recipe. Each changes forest height several-fold, and which iron gives the stiffest filled forest depends on how long it is filled. They also show why the iron should be measured before it meets air.

- **Catalyst.** In one 2008 study, iron of 1 nm or less grew nothing ([Hutchison 2008, p. 10](https://physics.byu.edu/docs/thesis/95)). A year later, with a different recipe, 0.3 nm grew forests 1.1 mm tall ([Black 2009, p. 7](https://physics.byu.edu/docs/thesis/170)).
- **Catalyst and process together.** After 30 minutes of filling with carbon, 4 nm of iron gave the stiffest beams. After 120 minutes, 10 nm did ([Hanna 2014, p. 1334](https://doi.org/10.1109/jmems.2014.2312847)). Film and recipe need to be searched together. Part of this could be wafer differences, since the paper doesn't say how many wafers each thickness had.
- **Sputtered iron.** The group now grows mostly on sputtered iron, with good results. These papers don't show that yet. Apart from one study ([Pei 2011, pp. 453-454](https://doi.org/10.1166/nnl.2011.1195)), those that name a method evaporated the iron. Check their best thicknesses against current growths before the proposal quotes them.
- **Measuring the iron.** Ellipsometry repeats to about ±0.015 nm. After air, though, a film read as 4.0 nm could hold anywhere from 3.7 to 4.9 nm of iron ([Allen 2026, pp. 8, 10](https://doi.org/10.1116/6.0005371)). Reading the metal in the deposition chamber would remove that doubt.
- **Growth settings.** All 18 BYU papers that state a growth temperature used 750 °C. Yet in a 2020 capstone, 20 °C moved average height by 23 to 41% ([S. Roberts 2020, p. 33](https://physics.byu.edu/docs/thesis/1451)). Doubling hydrogen left forests three to five times shorter ([Black 2009, p. 6](https://physics.byu.edu/docs/thesis/170)).
- **Repeatability.** At least fifteen papers and theses report results that vary at a fixed recipe. In 2008, separate evaporations of nominally 5 nm gave forests from 35 to 147 µm tall ([Hutchison 2008, p. 10](https://physics.byu.edu/docs/thesis/95)). In 2009, pieces of one wafer in a freshly cleaned tube varied by only 5 to 10% ([Black 2009, p. 7](https://physics.byu.edu/docs/thesis/170)). In 2026 the stiffness of posts filled for the same time varied by 34 to 74% ([Roberts 2026](https://doi.org/10.3389/fnins.2026.1864874)).
- **What stops growth.** Faster growth meant earlier death across about 330 forests ([Chen 2015](https://doi.org/10.1039/c5nr01125f)). Every growth study read here fixed its recipe before the run. Whether changing the gas mid-run can beat that limit is still open.
- **Testing after growth.** Stiffness runs from 60 kPa to about 120 GPa across the papers, all of it measured after growth. Filling with carbon starts to close a forest's top within 5 minutes ([Noyce 2015, p. 26](https://physics.byu.edu/docs/thesis/694)).
- **AI record.** The AI case rests on Sterling Baird's record. These papers add automation since 2004 ([Owen 2004](https://doi.org/10.1039/b405809g)) and one neural network ([Anderson 2025](https://doi.org/10.1109/mwscas53549.2025.11244556)). None has software choose the next experiment.

Claude has read 134 of the 135 entries on [BYU's list](https://physics.byu.edu/department/publications/davisr) in full. The other, [Lunt 2010](https://physics.byu.edu/docs/publication/2143), is available only as a short abstract. [All 135 entries](davis-papers-entries.md) has a line on each, and [Growth recipes](davis-papers-growth-recipes.md) lists the settings each forest was grown with.

A citation marked "(not read in full)" rests on the abstract unless the sentence names another source.

## The best iron thickness depends on the recipe and on the goal

In 2008, iron of 1 nm or less grew nothing, 1.4 to 2 nm grew the tallest forests, and nothing grew from 19 nm up ([Hutchison 2008, p. 10](https://physics.byu.edu/docs/thesis/95)). Each run also sat at its own level. An AI planner will have to repeat points across runs before it trusts a trend.

![Forests peaked at 1.4 to 2 nm of iron, and runs differed fourfold at 5 nm](figures/height-by-iron.png)

*Read off Figure 2.2(b) of Hutchison 2008 (p. 10), to about 2 µm. Four runs, 5 minutes at 750 °C on 22 nm of alumina. Data: [`data/hutchison-2008-fig-2-2b.csv`](data/hutchison-2008-fig-2-2b.csv).*

The lower cutoff isn't settled. That same year, films under 1 nm "grew so fast that the height of the VACNT forest was difficult to control" ([Turner 2008, p. 4](https://physics.byu.edu/docs/thesis/100)). In 2009, 0.3 nm grew 1.1 mm at 770 °C with less than half the hydrogen ([Black 2009, p. 7](https://physics.byu.edu/docs/thesis/170)).

The best film may shift with the recipe, or some thickness readings may have been off. An instrument that measures each film and then sets the recipe could tell which.

The goal moves the best thickness too:

| What the forest is for | Best iron | Source |
| --- | --- | --- |
| Tallest | 0.3 to 4 nm, depending on the study | [Black 2009, p. 7](https://physics.byu.edu/docs/thesis/170); [Hutchison 2008, p. 10](https://physics.byu.edu/docs/thesis/95); [S. Roberts 2020, p. 33](https://physics.byu.edu/docs/thesis/1451); [Moulton 2010](https://scholarsarchive.byu.edu/etd/2413) (not read in full), from [the repository's data file](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/main/twin/data/literature/growth__byu_baseline_growth.csv); [Dodson 2017, p. 11](https://physics.byu.edu/docs/thesis/774) |
| Blackest | 1 nm | [Laughlin 2022, p. 44](https://scholarsarchive.byu.edu/etd/9579) |
| "Stable, repeatable" | 2 nm | [Turner 2008, p. 4](https://physics.byu.edu/docs/thesis/100) |
| Most even | 3 to 5 nm | [Hutchison 2008, p. 9](https://physics.byu.edu/docs/thesis/95) |
| Chromatography plates | 4 to 6 nm | [Kanyal 2013](https://doi.org/10.1116/1.4795859) |
| Straightest walls | 7 to 8 nm | [Moulton 2012, p. 5](https://doi.org/10.1088/0960-1317/22/5/055004); [Allen 2026, p. 1](https://doi.org/10.1116/6.0005371) |
| Stiffest once filled | 4 nm after 30 minutes of filling, 10 nm after 120 | [Hanna 2014, p. 1334](https://doi.org/10.1109/jmems.2014.2312847) |

Thickness sets the tubes as well as the height. From 1 to 7 nm of iron, density fell from 110 to 70 tubes per µm² and tube width rose from 8.2 to 12.5 nm ([Laughlin 2022, p. 39](https://scholarsarchive.byu.edu/etd/9579)). The tallest forests weren't the best made: those grown from 0.3 to 0.5 nm bowed and tore ([Black 2009, pp. 8-13](https://physics.byu.edu/docs/thesis/170)).

Filling time can reverse which iron is best. In 167 filled beams, thicker iron gave softer material after 30 minutes and stiffer material after 120 ([Hanna 2014, p. 1334](https://doi.org/10.1109/jmems.2014.2312847)):

| Iron | Stiffness after 30 minutes | Stiffness after 120 minutes |
| --- | --- | --- |
| 4 nm | 8.7 ± 3.2 GPa | 7.4 ± 1.4 GPa |
| 7 nm | 5.4 ± 1.3 GPa | 9.4 ± 1.0 GPa |
| 10 nm | 4.1 ± 1.6 GPa | 15.7 ± 2.3 GPa |

The pairing of iron and filling time was statistically significant for stiffness, while iron alone was not (p. 1335). This is the strongest evidence in these papers for letting AI set both together. The authors suggest that thicker iron leaves a more open forest, which takes longer to fill.

Thin films are the least forgiving. Forests on 3 nm of iron grew about 50% faster than on 2 nm, while 7 and 10 nm differed by less than 10% ([Moulton 2012, p. 5](https://doi.org/10.1088/0960-1317/22/5/055004)). A few extra atoms on one side of a feature may bend it as it grows, so read the iron at more than one spot.

Wafer differences may explain part of these thickness effects. [Black 2009, p. 3](https://physics.byu.edu/docs/thesis/170) put each thickness on its own wafer, and [Hanna 2014](https://doi.org/10.1109/jmems.2014.2312847) and [Moulton 2012](https://doi.org/10.1088/0960-1317/22/5/055004) don't say how many wafers each had. Measuring every film before growth would help tell the two apart.

The group now grows mostly on sputtered iron, with good results.

These papers don't show that yet. Apart from one study, every BYU paper and thesis here that names its method evaporated the iron. Check the best thicknesses above against current growths before the proposal quotes them.

The exception is a 2011 paper. It reports "slower nanotube growth" than on evaporated iron, and tubes that seemed to hold to the wafer better ([Pei 2011, pp. 453-454](https://doi.org/10.1166/nnl.2011.1195)). It gives no numbers, and its growths took a second or two, so today's growths are the better guide.

Rob Davis's work with AIST also supports sputtering. The 2016 paper found the preparation method "irrelevant" if particle size and spacing match ([Chen 2016, p. 164](https://doi.org/10.1039/c5nr05537g)). Its forests were single-walled and grown with water, unlike BYU's.

Film thickness alone can't set both size and spacing, because it moves them together. AIST lengthened the heating step before growth to spread the particles out ([Chen 2016, p. 168](https://doi.org/10.1039/c5nr05537g)). That step should be a setting for the AI too.

Three questions from this record need the iron varied or measured:

1. How do iron and gas together set density, tube width and stiffness?
2. Does the best thickness differ between patterned and unpatterned growth?
3. How much of the difference between runs comes from the iron that was really there?

Films made beforehand could answer the first two in coarse steps. The third needs iron that is measured before it meets air.

## Air makes iron hard to measure, so read it before it leaves the chamber

Spectroscopic ellipsometry (SE) repeats to about ±0.015 nm on these films, but air leaves doubt about what a reading means ([Allen 2026, pp. 8, 10](https://doi.org/10.1116/6.0005371)). Every film in that paper had been in air for at least two years (p. 3). Five things get harder:

1. **The oxide has to be guessed.** A film read as 4.0 nm could hold anywhere from 3.7 to 4.9 nm of iron, depending on which oxide formed (p. 10).
2. **There is more to fit.** The film becomes a mix of iron and oxide (p. 2). The authors could not analyze either one alone, because every film had some oxide (p. 9).
3. **The film swells.** The 4 nm film read as about 8 nm thick, over 90% of it oxide (Fig. 5c, p. 6). The 1 nm film had no metal left.
4. **Thickness and metal content can trade places in the fit.** The 4 and 7 nm films came out about 1 nm apart in thickness but 40 points apart in metal content (p. 10). The authors suspect the fit or uneven processing, and say the iron total is partly protected.
5. **The answer changes with age.** A 1965 study it cites found 1.6 nm of oxide on iron after a day and 3.5 nm after a year (p. 2).

Reading the metal in the deposition chamber avoids all five. The paper didn't try it, but says the method "could enable in situ or ex situ SE measurements of iron films" (p. 8). It would also tell the AI how much iron each forest grew from. The film ordered at 14 nm read as about 12 nm.

Five cautions carry over to the instrument:

- **Read the alumina first, at the same spot.** An error of 1 nm in the alumina shifts the iron by about 0.2 nm (p. 7). Alumina ordered at 50 nm came out at 52 to 59 nm (p. 6).
- **Calibrate on iron from the instrument's own gun.** Below 10 nm, thickness and optical constants are hard to tell apart (p. 2), and this paper's films were evaporated and oxidized. A 42 nm sputtered film in another study read as 53.8 nm until its roughness and voids were modeled ([H. Wang 2014, p. 127](https://doi.org/10.1016/j.tsf.2014.08.026)).
- **Check the thickness a second way.** The group has measured sputtered films as thin as 3.6 nm by masking an edge and scanning the step with an atomic force microscope ([Acosta 2005, p. 36](https://physics.byu.edu/docs/publication/1164)). It has also used such steps to get optical constants for sputtered films ([Abbott 2010, p. 2374](https://doi.org/10.1021/am100383j)).
- **Keep the gun for iron alone, and pump down well.** One carbon film carried zinc from an earlier job in the same deposition system ([H. Wang 2014, conference paper](https://physics.byu.edu/docs/publication/2658)). Sputtered carbon films picked up 9 to 18% oxygen ([Bagley 2014](https://physics.byu.edu/docs/publication/2656)).
- **Don't quote ±0.015 nm for the instrument.** That is repeatability, not accuracy, and Allen 2026 got it with seven angles and a 350 nm silica layer (p. 4). The planned coupons and ellipsometer have neither, and simulations in [draft PR 114](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/pull/114) support that once the iron is calibrated. Leaving out the silica shouldn't change growth, since forests grew alike on silicon and three other layers under the alumina ([Hutchison 2010, p. 77](https://doi.org/10.1109/jmems.2009.2035639)).

None of this needs an air-free path to the furnace. Loading under argon would help for two other reasons:

- **Moisture.** It would keep room water out of the tube. The 2020 study says water "has a large impact on growth" but didn't control it ([S. Roberts 2020, p. 13](https://physics.byu.edu/docs/thesis/1451)).
- **Air.** If the iron stays under argon too, the instrument could test what air does to growth. No paper read here varied that on its own.

## Gas flow moves height as much as iron does, and settings interact

In the 2020 study, raising total gas flow from 500 to 800 sccm cut average height about as much as doubling the iron did ([S. Roberts 2020, p. 33](https://physics.byu.edu/docs/thesis/1451)). Averages from that study were computed for this review from its plotted points.

| Setting | Change | Effect on height | Source |
| --- | --- | --- | --- |
| Iron | 2 to 4 nm | 607 to 350 µm on average | [S. Roberts 2020, p. 33](https://physics.byu.edu/docs/thesis/1451) |
| Total gas flow | 500 to 800 sccm | 626 to 335 µm on average | [S. Roberts 2020, p. 33](https://physics.byu.edu/docs/thesis/1451) |
| Temperature, at 500 sccm | 740 to 760 °C | 519 to 734 µm on average | [S. Roberts 2020, p. 33](https://physics.byu.edu/docs/thesis/1451) |
| Temperature, at 800 sccm | 740 to 760 °C | 382 to 294 µm on average | [S. Roberts 2020, p. 33](https://physics.byu.edu/docs/thesis/1451) |
| Hydrogen | 190 to 378 sccm | 3 to 5 times shorter, and less even | [Black 2009, pp. 6-7](https://physics.byu.edu/docs/thesis/170) |
| Ethylene | 59 to 174 sccm | 1.5 to 1.9 times taller | [Black 2009, p. 7](https://physics.byu.edu/docs/thesis/170) |
| Both gases equally | 20 to 200 sccm each | 15 to 60 µm, then no gain up to 500 sccm | [Noyce 2015, p. 97](https://physics.byu.edu/docs/thesis/694) |
| Gas flow | 20% up or down | Negligible | [Ogilvie 2023](https://doi.org/10.1115/DETC2023-116763) (not read in full), not on the BYU list |
| Alumina under the iron | 20 nm or more | "Little effect." No upright forest below about 4 nm | [Hutchison 2008, p. 8](https://physics.byu.edu/docs/thesis/95) |

Temperature is the setting this group has varied least. All 18 BYU papers that state a growth temperature used 750 °C. Yet in the 2020 study, 20 °C raised average height by 41% at one gas flow and cut it by 23% at another.

The 2020 study can't say which settings interact. The thesis names temperature with gas flow (p. 33). But it ran half of the possible recipes (p. 14), and iron with gas ratio fits its 27 heights about as well.

The instrument could separate such pairs quickly. With repeats, four settings take 48 runs at two levels or 243 at three ([S. Roberts 2020, p. 14](https://physics.byu.edu/docs/thesis/1451)). At the 20 to 28 runs a day [the repository](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/main/docs/overview.md) estimates, that is about 2 days or 9 to 12 days. An AI planner could start with the runs that separate the competing explanations.

What ends growth is also open. Across about 330 AIST forests, faster growth meant an earlier end, and each forest kept one recipe throughout ([Chen 2015](https://doi.org/10.1039/c5nr01125f)). BYU's studies report final heights, so they can't show when growth stopped. Changing the gas during a run, guided by measured height, is the test these papers leave undone.

## Runs of one recipe do not repeat

At least fifteen papers and theses from 2008 to 2026 report results that vary when the recipe does not. They blame nearly as many causes. The clearest set is a 2020 capstone that ran most recipes three times ([S. Roberts 2020, pp. 32-33](https://physics.byu.edu/docs/thesis/1451)).

![Three runs of one recipe gave heights up to 2.5 times apart](figures/height-by-recipe.png)

*Read off Figure 13 of S. Roberts 2020 (p. 33), to about 2 µm. 27 runs, 10 recipes. Data: [`data/roberts-2020-fig-13.csv`](data/roberts-2020-fig-13.csv).*

The 4 nm iron films repeated worse than the 2 nm films (spread is the standard deviation of repeat runs, pooled over recipes). That comparison was made for this review from the plotted points, and it rests on few runs (F-test on log height, p = 0.02). The group's own advice conflicts here. [Turner 2008, p. 4](https://physics.byu.edu/docs/thesis/100) chose 2 nm for "stable, repeatable" forests, while [Dodson 2017, p. 11](https://physics.byu.edu/docs/thesis/774) got "the tallest and most consistent growths" from 4 nm.

Eleven more reports, newest first:

| Source | Held the same | How far results varied | Cause the authors name |
| --- | --- | --- | --- |
| [Roberts 2026](https://doi.org/10.3389/fnins.2026.1864874) | Infiltration time | Post stiffness: standard deviation 34 to 74% of the mean. One array was 10 times stiffer than its group | "Significant temperature and gas composition gradients" in the tube furnace |
| [C. Davis 2025, p. 1](https://physics.byu.edu/docs/thesis/1769) | Gas flows and times | "Different growth lengths for each student and even for different samples for the same student" | Errors in timing and other steps done by hand |
| [DeFord 2023, p. 13](https://physics.byu.edu/docs/thesis/1656) | Alumina coating cycles | Post stiffness: standard deviation 19 to 62% of the mean, well above the measurement error | None named. Posts often grow bent (p. 12) |
| [Laughlin 2022, pp. 41-44](https://scholarsarchive.byu.edu/etd/9579) | Whole recipe, three growths | Reflectance differed five times more between growths than between repeat readings of one sample | "Growth-to-growth sample variations in nanotube diameter and density" |
| [Westover 2022](https://doi.org/10.1364/oe.458656) | One sample | Height varied by up to 10 to 15% across it | None named |
| [Kane 2018, p. 11](https://physics.byu.edu/docs/thesis/1364) | Whole recipe, a few weeks apart | All six forests in one set cleaved cleanly. In the next set, "none cleaved cleanly" | None named |
| [Boyer 2016, p. 28](https://physics.byu.edu/docs/thesis/1308) | Whole recipe | Height and straightness were "not consistent" | Contamination on the wafer, or gas variation |
| [Noyce 2015, pp. 95-96](https://physics.byu.edu/docs/thesis/694) | Identical samples, moved along the tube | Height ran from 0 to about 105 µm | Position in the furnace |
| [Wood 2011, p. 26](https://physics.byu.edu/docs/thesis/282) | Iron thickness and infiltration time | "Some samples with low and some with high Young's modulus values" | "Some uncontrolled synthesis parameters" |
| [Black 2009, pp. 7, 11](https://physics.byu.edu/docs/thesis/170) | Recipe and wafer | 1147 µm with 99.5% pure ethylene, about 772 µm with 99.95% | Ethylene purity |
| [Hutchison 2008, pp. 8-10](https://physics.byu.edu/docs/thesis/95) | Recipe and nominal iron thickness | "Significant difference in forest height from run to run" | How recently the tube was cleaned, annealing times, sample preparation |

Three more papers mention it in passing:

- Black coatings from one recipe came out 0.6 to 0.9 mm tall because of "growth-to-growth variation" ([Laughlin 2022 paper, p. 6991](https://doi.org/10.1021/acsanm.2c00947)).
- Equal growth times did not give "exactly the same height every time" ([Moulton 2012, p. 3](https://doi.org/10.1088/0960-1317/22/5/055004)).
- Breaking strain varied about as much within one kind of filled beam as between kinds ([Fazio 2011, p. 6](https://doi.org/10.1115/imece2011-64168)).

Most of these causes are guesses, because nobody measured them during a run. The 2020 study said water "has a large impact on growth" and still left it out. Controlling it "would require extensive modifications to our growth system" (p. 13). That is the case for a custom instrument in the group's own words.

Some of the older spread may have come from the wafers. Two theses bear on that:

- **Separate evaporations.** In 2008, three runs at a nominal 5 nm gave 35, 54 and 147 µm. The plotted thickness steps show that the iron for the 35 and 147 µm runs was evaporated separately ([Hutchison 2008, p. 10](https://physics.byu.edu/docs/thesis/95)).
- **One wafer, clean tube.** In 2009, five recipes were each run three times, with each recipe kept to one wafer. The tube was burned clean before every run, and height varied by only 5 to 10% ([Black 2009, pp. 2-3, 7](https://physics.byu.edu/docs/thesis/170)).
- **One wafer, tube not always freshly cleaned.** In the 2008 study, 13 pieces of one wafer with at least 20 nm of alumina varied by 14%. The author suspected how recently the tube was cleaned, among other causes ([Hutchison 2008, pp. 8-10](https://physics.byu.edu/docs/thesis/95)).

The percentages are standard deviations. Neither thesis set out to separate wafer from furnace, so this is a hint and not a test. Most of the other studies don't say which wafer each piece came from, so their spreads mix the two.

Growth records that name each wafer could separate the two. If pieces of one wafer vary between runs by much more than the 5 to 10% seen in 2009, the furnace is the likelier cause.

Posts from one array can agree while whole arrays do not. In 2026 the array that was 10 times stiffer was also the most uniform, with a spread of 4.8% among its own posts. The authors suspect forest density, which they did not measure ([Roberts 2026](https://doi.org/10.3389/fnins.2026.1864874)). So the run is the unit to measure, and density is the first quantity to record.

Brian Jensen's group saw a similar spread in work outside this list. In 144 samples from one growth recipe, average height ran from 224 to 633 µm ([Fagergren 2018](https://scholarsarchive.byu.edu/etd/8817) (not read in full), from [the repository's data file](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/main/twin/data/literature/growth__byu_baseline_growth.csv)). Those heights were taken after filling, which varied by design.

The 2025 computer-run furnace closes part of the gap. It sets and logs temperature, gas flow and time, but it does not watch the forest. Nobody has yet tested whether its runs agree better than hand-run ones ([C. Davis 2025, p. 14](https://physics.byu.edu/docs/thesis/1769)).

## Patterns change how fast and how straight a forest grows

Some patterns halve the time to a tall forest. Grids with 50 and 100 µm channels reached 1 mm in 30 minutes, while a 200 µm grid and unpatterned samples took 60 ([S. Olsen 2024, p. 55](https://physics.byu.edu/docs/thesis/1712)). The thesis gives no reason and used one iron thickness, 4 nm.

Narrow features need neighbors to stand up. Lone 3 µm walls bend, but the same walls crossed into a grid grew up to 1 mm tall ([Hutchison 2008, pp. 12-13](https://physics.byu.edu/docs/thesis/95)). Posts grown inside "sacrificial hedges," which are etched away afterward, stood over 1.2 mm tall ([Roberts 2023, p. 7](https://physics.byu.edu/docs/thesis/1671); [Chen 2018, p. 1903](https://doi.org/10.1021/acsbiomaterials.8b00038)).

Patterned alumina may be the way to pattern iron that never meets air. BYU's usual lift-off step puts the iron through air and solvent ([Noyce 2015, p. 7](https://physics.byu.edu/docs/thesis/694)). Without a barrier such as alumina, "no CNT growth occurs" ([Dodson 2017, p. 11](https://physics.byu.edu/docs/thesis/774)). [Turner 2008, p. 8](https://physics.byu.edu/docs/thesis/100) did see a sparse mat on bare silicon dioxide, so check the gaps at each iron thickness.

A mask held against the wafer is another dry route. The group has patterned silicon through a stencil with 5 µm openings ([F. Zhang 2009, p. 1290](https://doi.org/10.1021/la803408x)) and sputtered metal past a razor blade to leave a clean edge ([Acosta 2005, p. 34](https://physics.byu.edu/docs/publication/1164)). Neither has been tried for iron.

## Filling a forest with carbon starts to seal its top within minutes

Filling time sets density, which rose from under 100 to over 1000 kg/m³ in 18 minutes ([Noyce 2019](https://doi.org/10.1039/c8na00101d)). After only 5 minutes "capping is becoming a concern" ([Noyce 2015, p. 26](https://physics.byu.edu/docs/thesis/694)). Silicon fills unevenly too: the top of a 400 µm forest took up about twice as much as the bottom ([Song 2011, p. 25](https://physics.byu.edu/docs/thesis/847)).

Strength and blackness pull against each other. Forests filled for 2 minutes broke into clumps in water, and those filled for 4 survived. But 5 minutes raised reflectance from 0.06% to 3.3% ([Laughlin 2022, p. 26](https://scholarsarchive.byu.edu/etd/9579)). A plasma etch won most of that back.

Filling also stresses what the forest stands on. Steel shim curled further as its forest was filled ([S. Olsen 2024, p. 75](https://physics.byu.edu/docs/thesis/1712)), and nobody measured the stress. The group has measured film stress from wafer curvature, on silicon after deposition ([Rowley 2016](https://doi.org/10.1116/1.4961451)).

## Stiffness spans about six orders of magnitude, all measured after growth

| What was tested | Stiffness | How | Source |
| --- | --- | --- | --- |
| Unfilled forest | 60 ± 20 kPa | Three-point bending | [Laughlin 2022, p. 26](https://scholarsarchive.byu.edu/etd/9579) |
| Forest filled for 5 minutes | 7.0 ± 1.0 MPa | Three-point bending | [Laughlin 2022, p. 29](https://scholarsarchive.byu.edu/etd/9579) |
| Posts filled for 0, 15 and 30 s | 20, 68 and 168 MPa on average | Dual deflection | [Roberts 2026](https://doi.org/10.3389/fnins.2026.1864874) |
| Posts with 0 to 100 alumina coating cycles | 4.2 to 364 MPa | Dual deflection | [DeFord 2023, p. 13](https://physics.byu.edu/docs/thesis/1656) |
| Beams filled for 30 or 120 minutes, across the tubes | 4.1 to 15.7 GPa | Cantilever bending | [Hanna 2014, p. 1334](https://doi.org/10.1109/jmems.2014.2312847) |
| Beams filled for 30 minutes, along the tubes | 11.0 ± 1.9 GPa | Three-point bending | [Hanna 2014, p. 1337](https://doi.org/10.1109/jmems.2014.2312847) |
| Nickel-plated beams | 20 to 65 GPa, mean 42 | Cantilever bending | [Barrett 2014, p. 13](https://physics.byu.edu/docs/thesis/649) |
| Single-walled forest densified into beams | 47 GPa | Resonance | [Hayamizu 2009](https://doi.org/10.1103/PhysRevLett.102.175505) |
| Beams filled with silicon | About 120 GPa | Cantilever bending | [Hutchison 2010, p. 79](https://doi.org/10.1109/jmems.2009.2035639) |

Testing after growth fits this record, and handling is its weak point. Clamp alignment and pressure were "difficult to control and assess" ([Noyce 2019](https://doi.org/10.1039/c8na00101d)). A 2 × 2 mm forest came off silicon at about 0.03 N ([Hampson 2026, p. 23](https://physics.byu.edu/docs/thesis/1849)).

Pressing on a standing forest first would avoid clamps, glue and transfer. Weighing each forest as well would give the density that [Roberts 2026](https://doi.org/10.3389/fnins.2026.1864874) suspects behind its spread.

## The group builds its own instruments, and Sterling Baird's record supplies the AI

| Year | What was built or automated | Source |
| --- | --- | --- |
| 2025 | Computer-run growth furnace that sets and logs temperature, gas flow and time | [C. Davis 2025](https://physics.byu.edu/docs/thesis/1769) |
| 2025 | Neural network that corrects a force sensor below 1 N, cutting its error from about 0.02 N to under 0.005 N | [Anderson 2025](https://doi.org/10.1109/mwscas53549.2025.11244556) |
| 2023 | Infrared spectrometer, 3 × 4 × 14 mm, with a nanotube forest as its light filter | [Westover 2023](https://doi.org/10.1117/1.APN.2.6.066003) |
| 2021 | Automated burst tester for thin films | [Rowley 2021, pp. 29-30](https://physics.byu.edu/docs/thesis/1464) |
| 2020 | Gas column with 21 heaters. Four neighbors were held within 1 °C together, and control of all 21 was left for later | [Schnepf 2020](https://doi.org/10.1109/jmems.2019.2953152) |
| 2008 | Computer-timed growths as short as 2 s | [Turner 2008, p. 6](https://physics.byu.edu/docs/thesis/100) |
| 2005 | Underground electron microscopy lab. Vibration, sound and magnetic fields met the makers' limits, but the temperature of one energy filter did not | [Farrer 2005](https://doi.org/10.1017/s1431927605509061) |
| 2004 | Liquid-handling robot that ran eight timed deposits on one chip | [Owen 2004](https://doi.org/10.1039/b405809g) |
| 1995 | Near-field microscope probe that senses light with a submicron photodiode | [Davis 1995](https://doi.org/10.1063/1.114223) |

No paper on the list has software choose the next experiment. The closest is AIST's automated furnace, which tracked each forest's height as it grew ([Chen 2015](https://doi.org/10.1039/c5nr01125f)). Rob Davis co-wrote that paper and its 2016 follow-up, about 670 forests in all.

The AI case therefore rests on Sterling Baird, whose field it is. One example is a 2022 article on the smallest working self-driving laboratory ([Baird 2022](https://doi.org/10.1016/j.matt.2022.11.007) (not read in full)). Which of Sterling's projects and papers to cite is still to be chosen.

Working across separate tools has held at least one study back. A 2013 paper says its plates needed "multiple pieces of equipment at two academic institutions," which made a larger data set hard to collect ([D. Jensen 2013, p. 7](https://doi.org/10.1116/1.4801834)). One instrument that deposits, measures, grows and tests forests would answer that.

## Each use needs a different forest, and most papers have student authors

| Use | Forest needed | Source |
| --- | --- | --- |
| Windows for extreme ultraviolet light | 0.5 to 1.2 mm tall, straight 25 to 50 µm channels | [S. Olsen 2020](https://doi.org/10.1117/12.2569049); [S. Olsen 2024, p. 26](https://physics.byu.edu/docs/thesis/1712) |
| Light filters for wearable sensors | About 400 µm, even height | [Westover 2023](https://doi.org/10.1117/1.APN.2.6.066003) |
| Brain electrodes | Posts 1 mm tall and 25 to 40 µm wide, straight | [Chen 2018](https://doi.org/10.1021/acsbiomaterials.8b00038); [Roberts 2026](https://doi.org/10.3389/fnins.2026.1864874) |
| Ultra-black coatings | 1 nm iron, lightly filled | [Laughlin 2022](https://scholarsarchive.byu.edu/etd/9579) |
| Electron emitters | 1 mm, level tops | [S. Olsen 2024, p. 55](https://physics.byu.edu/docs/thesis/1712) |
| Battery electrodes | 70 to 400 µm, coated with carbon and silicon | [Fan 2017](https://doi.org/10.1149/2.1161704jes); [Barrett 2017](https://doi.org/10.1116/1.4984807) |
| Chromatography plates | About 50 µm, patterned, silica-coated | [Kanyal 2013](https://doi.org/10.1116/1.4795859) |
| X-ray window supports | Thin sheets or filled frames | [Boyer 2017](https://doi.org/10.1088/2053-1591/aa55a4) |

These uses give the AI real targets. Height alone would be a poor target for most of them.

Students are co-authors of 116 of the 135 entries, and undergraduates of 56. A 2025 lab display counts over 81 undergraduate and 21 graduate projects and over 30 patents ([BYU ScholarsArchive](https://scholarsarchive.byu.edu/facpub/7539)). Among the proposal's team, Richard Vanfleet is on at least 51 entries, Brian Jensen on at least 11, and Sterling Baird on one, as an undergraduate.

Two lines of this work reached the market. BYU licensed its chromatography particles to Diamond Analytics, whose Flare column is based on them ([Hung 2013, pp. 3828-3829](https://doi.org/10.1002/jssc.201300988)). The M-Disc, a permanent DVD, came out of work at BYU and Millenniata ([Lunt 2013](https://physics.byu.edu/docs/publication/2112)).

The papers acknowledge five numbered NSF awards: PHY-0552795, CBET-0708347, CTS-0457370, CBET-1160289 and CMMI-1562729. Their dates and lead investigators weren't checked for this review.

## Some numbers need settling before the proposal quotes them

| Quantity | What the record says | Suggested use |
| --- | --- | --- |
| Stiffness gained from 5 minutes of filling | About 500 times in the text, about 117 times from the printed averages ([Laughlin 2022, p. 29](https://scholarsarchive.byu.edu/etd/9579)) | Quote the two averages |
| Stiffness of posts filled for 30 s | 678 MPa ([S. Roberts 2020, p. 39](https://physics.byu.edu/docs/thesis/1451)); 168 MPa ([Roberts 2026](https://doi.org/10.3389/fnins.2026.1864874)) | The 2026 value |
| Tubes per µm² from 4 nm of iron | 2990, estimated ([Kanyal 2013](https://doi.org/10.1116/1.4795859)); 83 to 152, counted ([Laughlin 2022, p. 39](https://scholarsarchive.byu.edu/etd/9579); [Noyce 2019](https://doi.org/10.1039/c8na00101d)) | The counted values |
| Iron thickness by ellipsometry | Repeats to about ±0.015 nm. After air, a film read as 4.0 nm could hold 3.7 to 4.9 nm ([Allen 2026, pp. 8, 10](https://doi.org/10.1116/6.0005371)) | Quote both |
| Most repeatable iron | 2 nm ([Turner 2008, p. 4](https://physics.byu.edu/docs/thesis/100)); 4 nm ([Dodson 2017, p. 11](https://physics.byu.edu/docs/thesis/774)) | Leave open |
| Tallest forest | Forests become "difficult to grow past 1000 microns" ([S. Olsen 2020](https://doi.org/10.1117/12.2569049)); 1.3 mm in 50 minutes ([Kane 2018, p. 6](https://physics.byu.edu/docs/thesis/1364)); a limit of "approximately 3 mm" ([Noyce 2015, p. 10](https://physics.byu.edu/docs/thesis/694)) | About 1 mm as routine |

## Eight things no paper read here shows

- Software choosing the next growth.
- A growth setting changed during a run in response to the forest.
- Iron thickness measured on the wafer before air reached it.
- Time in air varied on its own, at BYU.
- Water in the growth gas measured or controlled, at BYU.
- A forest's weight or density recorded during growth or filling.
- Stiffness measured at growth temperature.
- Bending of the substrate recorded during growth or filling.

Each could support a claim about what this group has left open, once the group confirms that current work hasn't already covered it. Other groups' papers weren't searched for this list, so it can't support the word "first" on its own.

## How the papers were read

| How read | Entries |
| --- | --- |
| In full, from the paper's own text | 134 |
| Short abstract, because the department's file holds nothing more | 1 |

More than 40 student theses were read as well, in full or by the relevant chapters.

Coverage: most papers came from the department's own PDFs. Scanned pages and several tables were read from the page images. Heights from Hutchison 2008 and S. Roberts 2020 were read off figures, so treat them as approximate. Spreads from Black 2009 were recomputed with n − 1, because the capstone's table appears to divide by n.

Free in PubMed Central: [Roberts 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC13422402/), [Noyce 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC9418787/).

Four sources outside the 135 entries are still marked "(not read in full)":

- [Moulton 2010](https://scholarsarchive.byu.edu/etd/2413) and [Fagergren 2018](https://scholarsarchive.byu.edu/etd/8817) are student theses. Their heights come from [the repository's data file](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/main/twin/data/literature/growth__byu_baseline_growth.csv).
- [Ogilvie 2023](https://doi.org/10.1115/DETC2023-116763) and [Baird 2022](https://doi.org/10.1016/j.matt.2022.11.007) were read as abstracts.
