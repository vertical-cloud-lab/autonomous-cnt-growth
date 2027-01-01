# How the instrument fits federal science priorities

*Status: draft by Claude, 2026-12-31, not reviewed by Rob Davis. It adds the July 2026 report and a check of close competitors to [`proposal/national-priorities.md`](../../proposal/national-priorities.md), which stays the checked mapping of the memo.*

The proposal should lead with reproducible structure. One instrument deposits the iron, measures it before air, grows patterned forests, partly fills them with carbon, and measures their geometry and pores. AI uses every result to choose the next iron thickness, recipe and filling time. Optics and chromatography are the uses that need it. The claim fits the strongest passages in both documents below. It assumes that iron deposition and carbon filling both happen inside the instrument. Where filling happens is still open.

Two sources are cited here. "Memo" is the FY 2028 R&D priorities memorandum (M-26-16, July 2026). "Report" is *Science: A New Golden Age* (July 2026), cited by its printed page numbers. The PDF page is 18 higher.

## The lead claim

**Suggested wording:** *One instrument that deposits the iron catalyst, measures it before exposure to air, grows patterned carbon nanotube forests and partly fills them with carbon. It measures the geometry and porosity of every forest, and the pore size on a plain twin from the same run. AI learns from each result to choose the next iron thickness, growth recipe and filling time, so that a target structure can be made repeatably.*

**It serves the main uses:** patterned forests, partly filled with carbon, for optics and chromatography. The BYU group's papers show each use favoring a different iron thickness:

| Use | Iron the study favored | Source |
| --- | --- | --- |
| Ultra-black coatings | 1 nm | [Laughlin 2022, p. 44](https://scholarsarchive.byu.edu/etd/9579) |
| Chromatography plates | 4 to 6 nm | [Kanyal 2013](https://doi.org/10.1116/1.4795859) |
| Straight patterned walls, as collimators need | 7 to 8 nm | [Moulton 2012, p. 5](https://doi.org/10.1088/0960-1317/22/5/055004) |

These are separate studies with different recipes, so they suggest the pattern but don't prove it.

**Published optics data show the reproducibility problem.** Across three growths of one recipe, reflectance differed five times more between growths than between repeat readings of one sample. The thesis blames "growth-to-growth sample variations in nanotube diameter and density" ([Laughlin 2022, pp. 41-44](https://scholarsarchive.byu.edu/etd/9579)).

**Mechanical tests support the claim.** They show whether a forest survives handling and solvents, and stiffness is a check on density and filling.

**BYU data support it.** In a 2020 BYU study of four factors, growth height was "dominated by the iron thickness, the gas flow rate, and the second order interaction between temperature and flow rate" ([S. Roberts thesis, p. 33](https://physics.byu.edu/docs/thesis/1451)). The strongest factors sit on both sides, catalyst and growth. Today the film is coated in the cleanroom in advance, so a loop could tune only the growth side. That study did not show that the best growth recipe changes with the film. Testing that is a natural lead question.

**The claim needs careful edges, because others are close.**

**The closest is [Zhu et al., October 2026](https://doi.org/10.1093/nsr/nwag583)**, led from Huazhong University of Science and Technology in Wuhan. A model chose how to etch a sputtered iron film and how to anneal and grow on it. It aimed for a set height, density and alignment, and 26 of 27 test batches scored above 95% match. What it leaves open:

- The model was trained once, on 200 recipes. The paper describes no step where test results guide later runs.
- The iron was sputtered outside the automated etching and growth platform. The main text gives no iron thickness, and we have not checked its supplement.
- It reports no measurements during growth, no mechanical tests and no patterned forests. It did hit a target density, which is close to pore structure, so don't claim to be first to control that.

A [November 2026 preprint](https://arxiv.org/abs/2611.00739) from Don Futaba's group predicts forest properties from the growth curve. It used one fixed catalyst, and AI did not choose the runs.

**AIST in Japan is building a closed loop that includes the catalyst.** [Its nano-chemistry group page](https://unit.aist.go.jp/ncm/ja/groups/nanochem-G.html) (in Japanese, read by automatic translation) says nanotube growth is already automated. The group is now adding automated catalyst films and automatic weighing, shape and Raman measurements, with the system setting the next catalyst and growth conditions itself. The page mentions no measurement of the catalyst film, no measurement during growth and no mechanical tests. We found no paper on the system yet, so check again before submitting.

| Earlier system | What its AI already did | What it did not do |
| --- | --- | --- |
| Peking University, CARCO ([2024 preprint](https://arxiv.org/abs/2404.01006), [*Matter* 2025](https://doi.org/10.1016/j.matt.2024.11.007)) | Proposed a titanium-platinum catalyst and planned robotic growth runs | Catalyst was ion-implanted in a separate step. It grew flat arrays, not forests, and measured them after growth |
| Peking University ([2025 preprint](https://arxiv.org/abs/2512.16151)) | Screened 54 catalysts, then tuned growth in a closed loop | Catalyst was spin-coated and baked outside the loop. Flat arrays again |
| Air Force Research Laboratory, ARES ([2016](https://doi.org/10.1038/npjcompumats.2016.31)) | Chose growth conditions from run to run | Avoided forests on purpose, by its authors' later account |

- **Safe to claim:** no system we found deposits the iron, measures it before air, grows and fills patterned forests, measures their porosity and pore size, and uses each result to choose later runs. State the combination whole, and lead with measuring the iron before air and with patterned, filled forests. AIST already plans to measure weight and shape, so those are not new. We found no paper that adjusts filling from measurements, but the search was not exhaustive, so don't write "first", and search again before submitting.
- **Not safe to claim:** the first AI to choose both catalyst and growth recipe, even for forests, the first closed-loop nanotube growth, or the only closed loop that makes its own catalyst.
- **Be exact about timing:** the film can change only between runs. Gas and temperature can also change during a run.

The Wuhan and Peking work also gives a factual line on competition. The report says of autonomous labs that "other countries, including Canada and China, are racing forward" (report, p. 64).

## Where the instrument fits

NSF's solicitation names the memo, so cite the memo first and the report once at most. One or two quotes in the whole narrative are enough. The solicitation's listed review criteria don't mention these priorities, and NSF's December town hall told applicants that "Science drives the request!" ([slides, p. 26](https://nsf-gov-resources.nsf.gov/files/MRI-Dec2026-Townhall.pdf)).

Rows run from strongest fit to weakest.

| Priority | Their words | What we can say | What we still need |
| --- | --- | --- | --- |
| AI built into instruments | "robotics, automated laboratories" (memo, p. 6). "Scientific instruments themselves must be redesigned for automation from the ground up, with open interfaces and standardized data formats" (report, p. 64) | One instrument makes the catalyst, grows the forest and measures its structure, run by open control software | Iron deposition in the core design. A short demonstration of the loop on simulated hardware |
| AI as a tool of discovery | "rather than projects that apply AI for incremental gains or without clear justification for why the problem requires AI-specific methods" (memo, p. 5) | Catalyst and growth both matter, and the combined space is too large to search by hand | A sentence per science question on why AI must choose. See the next section |
| Materials synthesis | "the structure, properties, synthesis, and characterization of materials" (memo, p. 3) | How catalyst, pattern, growth and filling together set a forest's geometry and pore structure | A choice of three or four [lead questions](lead-questions.md) |
| Reproducible science | "reproducibility; transparency; communication of error and uncertainty" (report, p. 65) | Optics and chromatography need the same structure every time, and forests are known for not repeating. Every run is logged and measured the same way | A plan for repeat runs. The BYU group's record is in [the papers review](davis-papers.md) |
| Manufacturing science | "process science, materials science, metrology, automation" (memo, p. 7) | Learning to make a designed structure repeatably is early-stage manufacturing science | A target tolerance for each use, such as channel width or pore size |
| Light and optics | "photonics, addressing the generation, control, and detection of light" (memo, p. 3) | Black coatings and collimators absorb or direct light. Use this as an application, not the lead | An optical measurement, such as reflectance, on the grown samples |
| Data for AI, failures included | "experimental records, negative results, and operational data from laboratory procedures" (memo, p. 6) | We publish every run, including the ones that fail | A named repository and release schedule in the data plan |
| Shared infrastructure | "When broadly accessible, this infrastructure enables scientists to pursue cutting-edge research" (memo, p. 6) | Outside groups send recipes, and the instrument runs them | Two or three detailed use cases, which the town hall asked for. The 25% share for outside users is a placeholder |
| Hands-on training | "meaningful access to advanced scientific instrumentation" (memo, p. 10). The report regrets researchers who "cannot repair the apparatus in their own laboratories" (report, p. 51) | Students build the instrument, then run it | Number of students per semester |

We found no passage on chromatography in either document. Present it as a use of the forests, not as a priority match.

## Why deposit the iron in the instrument: measure it before air does

The main reason is measurement. Iron deposited in the instrument can be measured by ellipsometry while it is still metal. Iron deposited elsewhere is partly oxidized before anyone can measure it, and the AI then learns from a less certain number.

**Suggested wording:** *Each iron film is measured by ellipsometry in the deposition chamber, before exposure to air, so every forest is tied to a known amount of iron.*

**The BYU group's 2026 paper makes the case** ([Allen et al., *J. Vac. Sci. Technol. A* 44, 043406](https://doi.org/10.1116/6.0005371)). It measured evaporated iron films, with targets of 1 to 14 nm, after at least two years in room air. It names in-place measurement as a possible use (p. 8).

| What the paper found | Why measure in the deposition chamber |
| --- | --- |
| The unknown oxide sets the answer. One film reads 4.0 nm of iron, but could be 3.7 to 4.9 nm depending on which oxide formed (p. 10) | Metal measured before air needs no oxide assumption |
| A 1 nm error in the alumina thickness shifts the iron by about 0.2 nm. That matters most for the thinnest films, where readings varied by up to about 25% across a sample (pp. 7 to 10) | The same spot can be measured just before and just after the iron goes on. The paper stresses measuring the same location on each layer |
| Iron's optical constants could not be fitted independently, because every film had some oxide (p. 9) | Unoxidized films of several thicknesses would allow that fit |

**If a reviewer asks why ±0.015 nm in air isn't good enough:** that figure is repeatability at one spot, with the layers beneath and the optical constants held fixed. The oxide assumption alone can move the 4.0 nm result by −0.3 to +0.9 nm.

**What the proposal still has to show.** These are our inferences from the paper's methods:

- **Sensitivity on growth samples.** The paper used a 350 nm silica layer and seven angles from 55° to 85°. The instrument is planned without the silica layer, and a chamber with fixed windows usually gives one angle. So the proposal needs its own sensitivity estimate and should not quote ±0.015 nm as the instrument's performance.
- **Sputtered iron.** The paper's films were thermally evaporated, so its optical constants may not carry over.
- **An independent check.** The paper does not compare its iron results with a second method on the same films. A few calibration films measured another way would settle accuracy.

**Oxidation is a secondary question.** It may not affect growth, and published results conflict: [de los Arcos 2007](https://doi.org/10.1021/jp074928q) found that oxidized iron on alumina grew nanotubes better than metallic iron, and [Bertoni 2004](https://doi.org/10.1016/j.carbon.2003.11.005) found the opposite. Don't claim that air exposure harms growth or explains why runs don't repeat. The measurement argument holds even if the film meets air on its way to the reactor, so it does not need an air-free link.

## Why this needs AI

This is where a skeptical reviewer will push. The report gives a useful test: good problems for AI have "large combinatorial search spaces, substantial quantities of structured data, and clear metrics against which to benchmark progress" (report, p. 62).

- **Large search space: strong.** Eleven growth parameters at three levels make 177,147 runs, "almost a 100 years" at five a day ([Hajilounezhad 2021](https://doi.org/10.1038/s41524-021-00603-8)).
- **Clear metrics: strong on paper.** Height, wall width, porosity, pore size and reflectance are all numbers. The errors expected for porosity and pore size are calculated, not tested. A January test on about ten pairs of samples is proposed in [the lead questions](lead-questions.md).
- **Structured data: weak today.** The instrument would create it. The proposal should say so.

The project's simulations help and hurt, so use them with care. None of this is measured.

- **Helps:** choosing among all ten settings, AI search reached 72% of the tallest possible forest in 140 runs. Random search reached 15%.
- **Hurts:** letting AI choose any film did no better than letting it pick from ten films made in advance (72% against 69%, within the noise). [Source for both](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/72e24a1/design/substrate/catalyst-module/README.md).

So don't argue that making the catalyst in the loop finds tall forests faster. Height alone is a poor target for these uses anyway. Argue that each use needs its own structure, and that iron thickness, pattern, recipe and filling time have to be tuned together to reach it and repeat it. The current proposal is to pattern the alumina ahead of time, so that any pattern can get any iron thickness.

## What to leave out

- **Overclaims.** Don't call it a national user facility, a foundation model, "fully autonomous", or part of the Genesis Mission.
- **Cost sharing.** The memo encourages it, but NSF prohibits voluntary committed cost sharing in MRI.
- **A path to market.** NSF asks for potential impact instead.
- **Semiconductors and critical minerals,** unless one of the lead questions is really about them.
