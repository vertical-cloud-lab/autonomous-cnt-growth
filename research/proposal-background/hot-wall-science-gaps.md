# Where the science case and the hot-wall tube don't match yet

*Status: Claude's reading of the repository at commit [72e24a1](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/tree/72e24a1) (2026-12-29), written up 2026-12-31. It predates [PR 121](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/pull/121) (sputtering) and [PR 123](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/pull/123) (pore structure). The last column of each table is a judgment, not a measurement.*

Seven of the eight ranked science questions lean on weighing or testing a forest inside the reactor. The hot-wall tube (option C) has [no opening above the forest](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/72e24a1/docs/interfaces.md), so a balance or a probe can only work after growth. The questions need rewriting around that, and [four candidates](lead-questions.md) are drafted.

## What each ranked question could still do

| Ranked question | What only this instrument would do | In the proposed tube |
| --- | --- | --- |
| 1. What stops a forest from growing (SQ-01) | Get the density of each new slice from height and mass | Not in one run. A series of 4 to 7 stopped runs could stand in, but Bedewy's group published that method in 2009. |
| 2. Steering growth to extend catalyst lifetime (SQ-03) | Change the gas in response to the forest's own growth rate | Yes, from height alone. New gas takes 43 to 50 s to arrive in simulation, and the science case asks for 10 s. |
| 3. How growth history sets mechanics (SQ-04) | Test in the growth chamber, without cooling or handling | Partly. Each forest is tested beside the reactor after it cools, with its full growth record. |
| 4. Setting and grading porosity (SQ-02) | Measure and steer the density as it forms | No. Each run gives one average density, weighed afterward. |
| 5. Why identical runs differ (SQ-08) | Track density in every run and correct the recipe during it | Mostly. Height during growth and weight after it, for every run. |
| 6. Whether loaded tubes slow down or stop (SQ-05) | Weigh a forest while it grows under a controlled load | No. The repository says this needs a vertical tube. |
| 7. Infiltrating one forest step by step (SQ-07) | Weigh and test it at each step, in place | Only by taking the forest out at each step. |
| 8. Stress a forest puts on thin foil (SQ-06) | Test the same foil before, during and after growth | Partly. Bending tests beside the reactor, before and after growth. |

Questions 2, 3 and 5 carry over best. None of the repository's 21 questions covers patterned growth or the effect of air on the iron.

## What AI-directed catalyst and growth still needs

| The claim needs | What there is | What is missing |
| --- | --- | --- |
| A catalyst the AI sets for each forest | A [draft sputter module](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/pull/114) replaces the repository's earlier [e-beam evaporator](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/72e24a1/design/substrate/catalyst-module/README.md) | Done since: [PR 121](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/pull/121) draws and prices it |
| Iron that is measured, and ideally kept from air | The same draft moves the planned ellipsometer into the sputter chamber and prices an air-free link to the reactor | A choice on the link. Without it, or a shared load lock, every sample sees some air, so there is no unexposed control |
| A lead question that needs both | The [candidate lead questions](lead-questions.md). SQ-72 asks whether the best recipe changes with catalyst thickness and substrate | SQ-72 isn't ranked, and nothing yet shows that the answer is yes |
| Evidence that both matter | A BYU [2020 study](https://physics.byu.edu/docs/thesis/1451): height was dominated by iron thickness, gas flow, and temperature and flow together | With 24 planned runs and two iron thicknesses, it couldn't show whether the best recipe moves with the iron |
| A reason it takes AI | Eleven growth settings at three levels each would take [177,147 runs](https://www.nature.com/articles/s41524-021-00603-8) | In the repository's [simulation](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/72e24a1/design/substrate/catalyst-module/twin-lots/README.md), AI free to choose any film did no better than AI choosing from ten films made in advance: 72% against 69% of the tallest forest |
| Something not done before | The repository found no closed loop run on forests, and no commercial system that makes its own catalyst | A Peking University group has published AI-chosen catalysts and closed-loop growth for flat arrays. The [priorities notes](federal-priorities-fit.md) have safe wording |
| Patterned growth | The draft module takes alumina patterned beforehand, so the AI can still set the iron | A science question about it. The repository's [sample design](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/72e24a1/design/substrate/README.md) assumed plain films |
| Weighing after growth | The robot's route already stops at [a balance](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/72e24a1/design/robotics/README.md) before and after growth | The balance has no line in the parts list |

**Aim the AI at structure, not height.** In the repository's simulation, the best of ten ready-made films already grows 97% of the tallest forest, so a freely chosen film has little height left to win. Density, porosity and pore size are the better targets.

## Where reviewers may press

- **Is this development?** NSF doesn't count "the acquisition of components simply combined in a new system" ([solicitation](https://www.nsf.gov/funding/opportunities/mri-major-research-instrumentation-program/nsf27-500/solicitation)). The case has to rest on what the team would design and build: the iron module that measures its own film, the windowed tube and its load lock, the custom indenter, and the AI that joins them.
- **Hasn't this been done?** The closest precedent is [Robofurnace](https://doi.org/10.1063/1.4826275) (2013), a robot-loaded tube furnace that filmed forest height over 16 or more runs a day. It ran scripted recipes, made no catalyst and tested no mechanics. Air exposure isn't a new topic either, though published results conflict. The [priorities notes](federal-priorities-fit.md) cover the other close systems and say what is safe to claim. The repository's December 9 search skipped patents and Google Scholar.
- **Why does it need AI?** The priorities memo asks for "clear justification for why the problem requires AI-specific methods" (p. 5). The strongest answers are choosing the iron and the gas together, and changing the gas during a run.
- **Is it safe unattended?** The tube runs above the ignition temperatures of hydrogen and ethylene, and the furnace's manual advises against flammable gas. The repository found no BYU precedent.
- **Can the simulations carry weight?** The digital twin is [provisional by its own label](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/72e24a1/twin/PROVISIONAL.md). Cite only results that have been redone.

## Tests the existing furnace could run

None of these has been run, and no one is named to run them. The proposal shouldn't assume any result. A test that separates iron from furnace effects is in [the lead questions](lead-questions.md#an-optional-january-test).

| Test | What it would show | Effort |
| --- | --- | --- |
| **Iron thickness against gas recipe** | Whether the best recipe moves with the iron | Claude's suggestion, not in the repository's plan. Needs the existing furnace and iron films of several thicknesses |
| **Air exposure of the iron** | Whether minutes, days or weeks in air change the height and its spread | [Proposed in the repository](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/72e24a1/research/edison/2026-12-29-rob-call/README.md). One deposition batch, split, with some pieces kept in vacuum or nitrogen, grown in random order |
| [Iron over patterned alumina](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/26a8ac5/design/substrate/poc/POC-204-patterned-alumina-contrast/README.md) | How little grows off the alumina at 1, 2 and 4 nm of iron | Patterned wafers, three iron depositions and nine growths |
| [Camera through the end of the furnace](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/72e24a1/design/in-situ/poc/POC-IS-01-side-view-height/README.md) | Whether height can be read in a hot-wall furnace | $300 to $600 plus a borrowed long-distance lens. A day to fit, then three growths |
| [Flow series](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/72e24a1/simulation/coupled-cht/options/sweep-c/README.md) at 200, 325, 649, 1,000 and 1,500 sccm, 750 °C | Which growth model holds: one keeps rising, the other peaks near 325 sccm | Five growths of 5.5 minutes, no new hardware |
| [Furnace temperature profile](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/72e24a1/simulation/coupled-cht/options/transient-c/README.md) | The real profile behind the simulations | About 3.5 hours, $60 to $270 |
| [Indent existing forests](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/72e24a1/design/mechanical/poc/POC-501-indent-existing-forests/plan.md) | Whether the custom indenter is good enough | About 3 student-days. No parts if BYU has a tester, otherwise $4,000 to $6,000 |
