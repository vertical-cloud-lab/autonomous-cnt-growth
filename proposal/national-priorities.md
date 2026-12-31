<!-- memo-quotes: M-26-16 -->
# National R&D priorities: what the FY 2028 memo means for this instrument and the MRI proposal

**Status (2026-12-09):** first mapping, for Rob and Sterling. No number in here is set; requirements
REQ-101 to REQ-107 carry agent-proposed numbers for them to set. Every quote is checked against the
memo's text on the cited page by
[`check_memo_quotes.py`](../.claude/skills/proposal-consistency-check/scripts/check_memo_quotes.py).

**Source:** OSTP and OMB, memorandum M-26-16 (NSTM-5), *Ushering in a New Golden Age of American
Innovation: Fiscal Year 2028 Administration Research and Development Budget Priorities*, July 21,
2026, 14 pages: [`reference/policy/`](../reference/policy/README.md), with the source check. Page
numbers below are the memo's own (they equal the PDF's). Quotes from NSF 27-500 name the
solicitation instead.

## 1. Short answers

1. **Why the memo matters for this proposal.** NSF ties MRI to it in two places. NSF 27-500's
   Introduction: "The Major Research Instrumentation (MRI) Program contributes to the national
   priority to Expand World-Class R&D Infrastructure for Broad Use (FY28 Administration R&D Budget
   Priorities Memorandum, NSTM-5/M-26-16), in particular User Facilities for the S&T Ecosystem". The
   MRI page and the solicitation's synopsis: "The program especially welcomes proposals for
   instruments that will advance discovery in one or more national R&D priority areas, including
   capability for scientifically justified integration with SI-enabled workflows" ("SI" is NSF's
   wording, probably meaning AI; see the [town hall questions](../outreach/mri-town-hall-questions.md)).
2. **Brian is right about the fit.** The memo's bullet "Integration of AI with Scientific
   Instrumentation" (p. 6) asks agencies to invest in "robotics, automated laboratories", and to
   push instruments toward "open interfaces, standardized data formats, and cross-vendor
   interoperability". That is close to a description of this instrument. (Its closed-loop wording
   is attached to user facilities and "large-scale experiments", so it is not quoted as describing
   this instrument; see section 2.)
3. **The fit comes with a condition.** The same section asks for proposals that integrate AI "rather
   than projects that apply AI for incremental gains or without clear justification for why the
   problem requires AI-specific methods" (p. 5). This overlaps with Rob's central question without
   being the same: Rob asks what only this instrument can answer, which in-situ measurement alone
   might settle; the memo asks why the problem needs AI. The proposal needs both answers: why this
   instrument rather than a commercial CVD system, and why a closed loop rather than a person must
   make the decisions. Without the second, the AI language works against the proposal (RISK-101).
4. **Strongest fits, in order:** Integration of AI with Scientific Instrumentation (p. 6); AI as an
   Instrument of Scientific Discovery (p. 5); Scientific Data Generation for AI (p. 6); Expand
   World-Class R&D Infrastructure for Broad Use, the priority NSF itself names (p. 6); foundational
   Chemistry and Materials Science (p. 3) and the mechanics part of Engineering Sciences (pp. 3-4);
   hands-on technical learning (p. 10). Early-career researchers (p. 10) fit moderately; regional
   manufacturing (p. 7) and the Robotics mission (p. 4) fit only loosely.
5. **What not to claim** is in section 4: no user facility, no foundation model, no industrial-scale
   data, no Genesis Mission role, no supply chain, no "fully autonomous", no cost share (NSF 27-500
   prohibits voluntary committed cost sharing even though the memo encourages cost share).
6. **What changes in the design:** seven requirements (section 5), mostly about interfaces and data:
   every device commanded through a documented interface, open data formats (community standards
   where they exist) including failed runs,
   one-driver swaps between makers, a closed loop inside a person-approved envelope, shared access
   for outside users, a U.S.-made preference when parts are otherwise equal, and an open release.

## 2. How to use the memo in the proposal

1. **It directs agencies.** Its verbs are "agencies should". Write "the memorandum
   asks agencies to invest in ..." and show the match; never "the memo requires" or "as mandated".
2. **Quote little, and only where the instrument does what the sentence says.** One or two quotes in
   the Project Description, with page numbers, beat a paragraph of priority language. Reviewers are
   scientists; the program officer checks the fit.
3. **Read each quote in its sentence.** The words "AI systems generate hypotheses, conduct
   experiments, interpret results, and iterate in real time" (p. 6) describe "autonomous control of
   large-scale experiments". This instrument is not a large-scale experiment, so attach it to
   "robotics, automated laboratories" and describe the closed loop in our own words (section 3.1).
4. **Evidence over adjectives.** For each claimed fit, the proposal should point to something a
   reviewer can check: a requirement, a test, a dataset, a released file, a number of students.
5. **Gold Standard Science.** NSF 27-500 says NSF "expects the highest standards of scientific
   rigor, integrity, and adherence to tenets of Gold Standard Science in proposals". The provenance
   record, pass criteria written before data (proof-of-concept skill) and published negative
   results map onto the tenets "reproducible", "transparent", "structured for falsifiability of
   hypotheses" and "accepting of negative results as positive outcomes"
   ([NSF page](../reference/policy/2026-12-09-nsf-gold-standard-science-page.md)). Say so once, in
   the data or management part, not as a slogan.
6. **Broader impacts wording.** NSF's April 2025 statement says broadening-participation activities
   "must aim to create opportunities for all Americans everywhere"
   ([statement](../reference/policy/2025-04-18-nsf-statement-of-priorities.md)). The memo's own
   talent sections say the same in other words: "Exceptional talent is defined by demonstrated
   technical ability, not background or identity" (p. 10). Write training plans as open to all
   students, selected by what they can do.

## 3. Section-by-section mapping

Fit: **strong** (the instrument does what the passage describes), **moderate** (part of it, or as
an application), **weak** (mention at most once, or not at all).

### 3.1 Build the Foundation for a New Era of Scientific Discovery (pp. 5-6)

The section opens by asking agencies to "prepare Federal scientific instrumentation, datasets, and
compute for the AI-for-science transformation" (p. 5). Four bullets follow; three bear on this
instrument.

#### Integration of AI with Scientific Instrumentation (p. 6). Fit: strong

> "Agencies should build on the Genesis Mission by proposing investments in robotics, automated
> laboratories, modernization of user facilities to operate within closed-loop AI scientific
> workflows, and autonomous control of large-scale experiments in which AI systems generate
> hypotheses, conduct experiments, interpret results, and iterate in real time" (p. 6).

> "Agencies should leverage their purchasing power to build domestic supply chains for AI-ready
> scientific instrumentation and drive the redesign of these instruments with open interfaces,
> standardized data formats, and cross-vendor interoperability, making it easier for researchers to
> connect instruments and use the software tools best suited to their work" (p. 6).

**What it means here.** The instrument is a robotic, automated laboratory for one materials system:
growth, in-situ characterization and mechanical testing joined by a robot arm on a mobile base and
run by an AI agent (debrief, 08:31 to 09:26). The second sentence turns into design requirements:
open interfaces (REQ-101), open data formats that use a community standard where one exists
(REQ-102), and swapping one maker's device for another's with one driver (REQ-103). The supply-chain clause is about agencies' purchasing power;
for a single instrument it becomes at most a sourcing preference (REQ-106).

**The closed loop, in our words.** Inside an operating envelope a person approved, the agent proposes
the next experiment with the hypothesis or expected result it tests, the instrument runs it, the
agent compares the measurements with the expectation, and it proposes the next one (REQ-104). Where
the physics allows, it acts on a forest while the forest is still growing, for example by changing
the gas ratio when the in-situ height or mass signal shows growth slowing; otherwise between runs.
Hardware interlocks act regardless of the agent (instrument-control skill).

**Evidence to show.**

1. The control stack with simulated devices, running a closed-loop campaign end to end on the
   runner before submission (TP-104 on simulated devices, with a growth-kinetics model from the
   simulation skill), and its decision log.
2. An interface table: each device, its maker, its documented interface, and whether the project's
   code calls it directly (REQ-101). Vendor answers on interfaces come from the vendor drafts.
3. The data schema and one example run record, opened without vendor software (REQ-102).
4. A driver swap between two makers' simulated devices (REQ-103).

#### AI as an Instrument of Scientific Discovery (p. 5). Fit: strong, if the science questions carry it

> "Agencies should fund research that uses AI as a new instrument of scientific discovery, not
> merely as a tool to augment existing capabilities" (p. 5).

> "Agencies should seek out proposals that thoughtfully integrate AI into scientific workflows,
> rather than projects that apply AI for incremental gains or without clear justification for why
> the problem requires AI-specific methods" (p. 5).

> "Given the scale of private sector investment in AI, agencies should prioritize work that industry
> is unlikely to pursue on its own, including pre-competitive research outputs and enabling platform
> technologies" (p. 5).

**What it means here.** Speeding up runs a person could plan is the "incremental gains" case. The
justification has to come from the science questions (none accepted yet; the science-case child of
issue 9 proposes them). Candidate reasons, each to be checked against the literature before use:

1. Growth changes within one run (catalyst activity, growth rate, termination), so a decision that
   uses an in-situ signal has to be made during that run, faster than a person watching it.
2. The condition space (gas ratios, temperature, catalyst thickness from a library of prepared
   substrates unless catalyst deposition is built in, substrate, water or other additives) is too
   large to grid, and the growth-to-mechanics link needs many forests that were
   each grown and tested.
3. Each forest is grown, measured and mechanically tested with no person handling it, so the
   comparison between conditions does not carry handling differences.

Why new modules rather than the group's present tools (Sterling, after a call with Rob, 2026-12-31). The
group's current sputtering tool "is just really not suited to automation", so catalyst deposition is built
in as a small sputter module that adds the iron coupon by coupon (DEC-210). The growth module keeps two
furnaces with the preheat controlled on its own (SQ-31), another reason for a custom system. Rob should say
what each present tool lacks before the text claims it (the sputter module's README, section 11; the growth
options README, question 7).

Precedent matters here: AFRL's ARES ran closed-loop CVD growth of carbon nanotubes with in-situ
Raman (Nikolaev et al., *npj Computational Materials* 2, 16031, 2016,
[DOI](https://doi.org/10.1038/npjcompumats.2016.31)). The proposal has to say what this instrument
adds (likely forests rather than the nanotubes ARES grew on micropillars, to be confirmed from its
papers; in-situ height, mass and mechanics; growth and testing in one loop); that comparison is the
science-case child's job. The phrase "pre-competitive research outputs and enabling platform
technologies" (p. 5) fits the open control stack and the published data; commercial CVD makers
sell recipe-driven systems run by people.

**Evidence to show.** Per science question, a sentence on why the decisions must be made in a
closed loop; an in-silico comparison of the closed loop with a designed grid on a growth-kinetics
model, giving the number of runs or the time to reach a target (simulation skill); the comparison
with ARES and later systems.

#### Scientific Data Generation for AI (p. 6). Fit: strong for negative results and operating data; weak for scale

> "Agencies should create incentives for researchers to curate and share valuable data that is
> routinely abandoned due to lack of dedicated funding or recognition, including experimental
> records, negative results, and operational data from laboratory procedures" (p. 6).

> "As laboratory automation matures, agencies should propose investments in infrastructure to
> capture data at an industrial scale, laying the groundwork for a future of rapid, autonomous
> scientific discovery" (p. 6).

> "Agencies should further support the creation, curation, and stewardship of ambitious new
> datasets that could open entirely new fields of inquiry or deliver exceptional value to the
> Nation's S&T enterprise" (p. 6).

**What it means here.** A closed-loop instrument records everything anyway; publishing it, including
runs that failed or were stopped, costs little and answers the first sentence directly. One
instrument is not "industrial scale"; say how many runs per year it can do (a number for Rob and
Sterling) and let the reviewer judge. A dataset that links growth conditions, in-situ signals and
mechanics for the same forests may count as an "ambitious new dataset" if none like it exists;
say what is new about it and leave "entirely new fields" to the reviewer.

**Evidence to show.** The Data Management and Sharing Plan names the schema (REQ-102), the
repository and the release cadence; the count of runs released, negative ones included; the
uncertainty recorded with each measured quantity (Gold Standard Science, "communicative of error
and uncertainty").

#### Scientific Foundation Model Development (pp. 5-6). Fit: weak

> "Agencies should propose investments that support domain-specific scientific foundation models
> that enable high-fidelity simulations of natural phenomena" (p. 5).

The project builds no foundation model. Its open data could feed someone else's; say that at most.

### 3.2 Expand World-Class R&D Infrastructure for Broad Use (pp. 6-7)

> "In particular, agencies should propose investments in mid-scale instrumentation, fully funded
> within a fiscal year and aligned with Administration priorities, given it has historically been
> underfunded relative to its scientific importance" (p. 6).

> "When broadly accessible, this infrastructure enables scientists to pursue cutting-edge research
> and focus on conducting their best science, rather than the time and capital required to build
> their own infrastructure and facilities" (p. 6).

> "These assets have long planning horizons, high fixed costs, and operating requirements that
> extend well beyond the grants they support, and are often out of reach for individual
> investigators and institutions" (p. 6).

**Fit: strong as the program's own frame; careful with the word "mid-scale".** NSF 27-500 places
MRI under this priority, so the proposal is answering it by applying. The memo does not define
"mid-scale instrumentation", and in NSF's usage mid-scale implementation projects start where MRI
ends: Mid-scale RI-1 implementation projects run from $4 million to under $20 million (NSF 24-598).
Do not call this instrument mid-scale. The usable points are the second quote (one shared
instrument spares each group from building its own growth, in-situ and testing setup) and the third:
operating costs outlast the award, which is what BYU's operations and maintenance letter, required
by NSF 27-500, answers.

**Evidence to show.** The user base by group and field, with expected hours (NSF 27-500 asks for
it); the allocation policy; the route for outside users (REQ-105); expected usage and downtime.

#### User Facilities for the S&T Ecosystem (pp. 6-7). Fit: strong as NSF's frame; avoid the label

> "...validate new hypotheses, test prototypes, and scale new technologies, lowering barriers to
> frontier research" (p. 7).

> "Proposed investments should be consistent with overarching Administration priorities to both
> maximize the use of existing infrastructure by addressing deferred maintenance and increase
> efficiency by reducing footprints and when necessary, include new infrastructure to achieve the
> greatest utilization by a broad community of researchers, including the private sector and other
> non-Federal researchers" (p. 7).

> "These arrangements should encourage facilities to leverage industry cost-share arrangements and
> user-fee revenue to expand capacity and fund next-generation instrumentation" (p. 7).

**What it means here.** The bullet opens with "cutting-edge R&D infrastructure and instrumentation"
(p. 6), and NSF 27-500 says MRI serves it by providing shared-use instrumentation, so the fit
is strong; only the words "user facility" are wrong for a single MRI instrument (section 4). Two
points carry over:

1. The memo prefers using existing infrastructure and adds new infrastructure "when necessary".
   That is where Rob's central question lands: the proposal has to show why existing and commercial
   instruments cannot answer the science questions.
2. Access. Remote submission (a recipe file checked against the operating envelope, then queued)
   lets users outside BYU, companies included, run growth and testing without coming to Provo,
   once substrates are loaded by the robot or staff load what users send (REQ-105 depends on it).
   A recharge rate for outside users, under BYU's rules, is the MRI version of "user-fee revenue"
   and helps pay for operation after the award; the industry cost-share half of that sentence does
   not apply (section 3.6). Over $1.4 million, NSF 27-500 asks for concrete plans for external
   users anyway.

**Evidence to show.** The access plan with the share of time for users outside the investigators'
groups (REQ-105); a worked example of an outside user's recipe passing the envelope check on
simulated devices; the recharge policy for outside users, if BYU sets one.

#### Advanced Compute for Federal R&D (p. 7). Fit: weak

Federal compute infrastructure. The project uses BYU's HPC for simulation (simulation skill); it
neither builds nor needs Federal compute. Leave it out.

### 3.3 Invest in Foundational Research to Drive Scientific Breakthroughs for Emerging Technologies (pp. 2-4)

> "In their FY 2028 budget submissions to OMB, agencies should seek to increase the share of
> foundational research relative to later-stage development" (p. 2).

> "Agencies are encouraged to prioritize both the absolute level and the relative share of funding
> directed within budget guidance levels to the physical sciences (physics, chemistry, materials
> science, space science, etc.), computer science, and supporting engineering and mathematical
> disciplines" (p. 2).

NSF 27-500 says the same in its own terms: "A proposal should describe the foundational research
for which the instrument will be used." Frame the research activities as foundational physical
science and engineering: growth mechanisms and structure-property relations.

#### Chemistry and Materials Science (p. 3). Fit: strong

> "...the structure, properties, synthesis, and characterization of materials, including condensed
> matter and materials theory, ceramics, metals, polymers and biomaterials" (p. 3).

> "...and catalysis, synthesis, and reaction mechanisms" (p. 3).

> "...the surface, interface, and defect chemistry that governs fabrication and device performance"
> (p. 3).

**What it means here.** Catalytic CVD growth of nanotube forests is synthesis governed by catalysis
and reaction mechanisms, and by the catalyst-substrate interface (substrate type came up in the
debrief, 02:52 to 03:33); in-situ height, mass and optical measurements are characterization; forest
mechanics is the property end. Write the science questions as synthesis-to-structure-to-property
questions in these words.

**Evidence to show.** The accepted science questions (questions.yaml), each naming the synthesis
variable, the structure measured and the property tested.

#### Engineering Sciences (pp. 3-4). Fit: strong for mechanics; weak for control

> "...the thermal, fluid, and mechanical sciences, including solid mechanics and the mechanics of
> materials" (pp. 3-4).

> "...the dynamics, estimation, and control of complex systems" (p. 4).

> "...microelectronics, photonic, quantum, and microsystem device engineering and early-stage
> manufacturing" (p. 3).

**What it means here.** Nanoindentation with shaped indenters, cyclic loading and three-point bending
of forests on thin foil (debrief, 01:18 to 03:45) are mechanics of materials. Estimating a forest's
state from in-situ signals and steering its growth uses estimation and control of a complex system;
claim it as research only if the proposal adds something to control methods (section 4, item 12).
If Rob's science includes infiltrated forests as microfabrication templates (the debrief mentions
infiltration only for mechanical testing, 03:45), the microsystem line may fit; Rob decides.

**Evidence to show.** The mechanical test plan (the mechanical-testing child), with load, depth and
rate ranges as requirements once set.

#### Physical Sciences and Mathematics and Computer Science (p. 3). Fit: weak

Photonics and optimization appear in these bullets, but the instrument uses optics and optimization
as tools. Do not claim foundational research in them.

### 3.4 Advance National Science and Technology Missions (pp. 4-5)

#### Robotics (p. 4). Fit: moderate as a use, weak as a contribution

> "Robotics: General-purpose autonomous systems capable of dexterous manipulation, mobility, and
> reliable operation in real-world environments, to initiate the era of physical AI-driven
> scientific discovery and American reindustrialization" (p. 4).

The arm and mobile base move samples between growth, characterization and testing: an application
of commercial robots to "physical AI-driven scientific discovery" (p. 4). The project does no
robotics research. One sentence at most, with the transfer success rate as evidence once measured.

#### AI and the Genesis Mission (pp. 4-5). Fit: weak (an alignment phrase at most)

> "AI: The Genesis Mission to harness AI to double the productivity and impact of America's research
> enterprise within a decade" (p. 4).

> "Agencies should align R&D funding with the Genesis Mission's National S&T Challenge areas where
> appropriate" (p. 5).

The project has no Genesis Mission role, award or platform access. The challenge areas the memo
lists (p. 5) include advanced manufacturing and critical materials; claim critical materials only
if someone checks the current DOE and USGS lists and finds a real link to this work. "Consistent with the aims of the Genesis
Mission" is the most to write, and only next to the closed loop.

#### Semiconductors (p. 5). Fit: weak

The Semiconductors mission's "novel materials for future semiconductor devices" (p. 5) is a
stretch for forest growth and mechanics unless Rob's science questions are about device uses.
Leave it out.

### 3.5 Leverage R&D to Strengthen Regional Manufacturing and Industry (p. 7). Fit: weak to moderate

> "Manufacturing R&D spans the full research spectrum: the manufacturing science underlying how
> things are made, including process science, materials science, metrology, automation, and the
> underlying physics, chemistry, and engineering" (p. 7).

> "...while earlier-stage manufacturing science should be supported on terms appropriate to
> foundational research" (p. 7).

**What it means here.** Process windows for forest growth, measured in situ and mapped to mechanics,
are process science, metrology and automation for an advanced material: earlier-stage manufacturing
science. The regional and supply-chain parts of this section (manufacturing institutes, pilot lines,
"domestic manufacturing capacity") do not apply. NSF 27-500 adds: "MRI proposals leading to
commercial impact should not directly outline the path to commercialization but rather describe the
potential impact."

**Evidence to show.** Only if real: a one-page letter from a company that is a development partner.
NSF 27-500 accepts partner letters but says "No letter is required or accepted from potential users
after instrument commissioning", so a company that would only use the process maps or the
instrument gets no letter. Name no company without a partnership.

### 3.6 R&D priority practices (pp. 8-13)

These are instructions for running agency programs. A few describe what a proposal can show.

| Practice | Fit | What the proposal can show |
|---|---|---|
| Expand Hands-On Technical Learning (p. 10) | strong | Students build the instrument (machining, assembly, wiring, commissioning) from the assembly instructions, then run it; semester-long roles. The memo: "Placements should be substantive, last at least one semester, and provide participants with meaningful access to advanced scientific instrumentation, datasets, and challenges not available in traditional academic settings" (p. 10). NSF 27-500 already asks for training in the operation of the instrument. |
| Support Early-Career Researchers (p. 10) | moderate | "...strengthen support for graduate students, post-doctoral researchers, and early-career faculty, when research creativity is often highest but institutional support the weakest" (p. 10). The MRI page "encourages proposals from early-career researchers". Name the graduate students and any postdoc the development budget supports; whether any investigator counts as early-career faculty is for Rob and Sterling to state. |
| Drive Greater Integration of Foundational and Applied Research (pp. 12-13) | weak | "In many frontier technologies, scientific discovery, engineering, and manufacturing R&D are not sequential but iterative and tightly coupled" (p. 12) is about discovery, engineering and manufacturing R&D in industry consortia, not about coupling growth and testing; do not use it. Its "publication of foundational discoveries as public goods while licensing specific process innovations" (p. 13) bears on the release licenses (REQ-107). |
| Expand the Use of Non-Federal Cost Share (p. 13) | does not apply | The memo asks agencies to "prioritize support for initiatives that incorporate meaningful non-government cost share" (p. 13), but NSF 27-500: "Inclusion of voluntary committed cost sharing is prohibited." The memo itself expects cost share for later-stage work and says "earlier-stage manufacturing science should be supported on terms appropriate to foundational research" (p. 7). Put no cost share in the budget and no dollar value on institutional support; ask BYU's research office how to describe existing lab space and staff. |
| Integrate Industry in Workforce Training (p. 13) | weak | Only with a real partner (for example vendor training for students on the arm or the indenter), backed by a letter. |
| Support a Diverse Portfolio of Institutions (p. 8) | weak | The "agile, mid-scale science" gap is about "coordinated teams of ten to a hundred people" (p. 8); this team is smaller. Do not claim it. |
| Identify Exceptional Talent Nationwide (p. 10), Expand Advanced K-12 STEM Enrichment Opportunities (p. 10) | weak | Only if a real program exists (for example a high-school summer placement); the hands-on practice mentions "as early as high school" (p. 10). |
| The rest (fast grants, prizes, funding mechanisms, metascience, program officers, administrative burden) | none | Agency practices; nothing for the proposal. |

### 3.7 Implementation (p. 14)

Each agency with $3 billion or more in FY 2026 R&D budget authority owes OSTP and OMB an action
plan for the practices within 90 days, naming actions such as "new funding opportunities, program
solicitations, pilot initiatives" (p. 14). NSF 27-500 cites the memo, so later NSF solicitations and
amendments may carry more of it. Recheck the solicitation for amendments before routing
(proposal-consistency-check skill).

## 4. What this project does not deliver

So nobody overclaims. Numbers 1 to 11 are also warnings in `check_memo_quotes.py` when the words
appear in proposal text (other than this file). Add `overreach: ok` on a line that uses one of them
correctly, for example in a quote.

1. **No foundation model** (p. 5). The data are open; others may train on them.
2. **No user facility.** A shared-use MRI instrument with an access plan, not a Federal facility (pp.
   6-7).
3. **No data "at an industrial scale"** (p. 6). Give the runs per year instead.
4. **No Genesis Mission role**: no award, platform, partnership or DOE link. "Consistent with" at
   most.
5. **No domestic supply chain.** A preference for U.S.-made parts when others are equal is a
   sourcing rule (REQ-106), not the agencies' supply-chain building (p. 6).
6. **Not "fully autonomous".** People approve the operating envelope, change gas cylinders, load
   catalyst substrates until the robot does, review hazards and sign off safety. Say which steps run
   without a person.
7. **No manufacturing institute, pilot line or demonstration facility** (p. 7). Process science only.
8. **No path to commercialization.** NSF 27-500 asks for potential impact instead.
9. **No cost share** of any kind in the budget (NSF 27-500 prohibits voluntary committed cost
   sharing).
10. **No "large-scale experiments"** (p. 6). A laboratory instrument.
11. **Not "mid-scale"** in NSF's sense (Mid-scale RI-1 implementation projects start at $4 million,
    the MRI ceiling).
12. **No foundational research in AI, robotics, optimization or control theory.** The instrument
    applies them; the research contribution is in materials science, mechanics and the instrument.
13. **No critical-materials or semiconductor claim** unless the accepted science questions make one.
14. **No team of "ten to a hundred people"** (p. 8) and no K-12 or high-school program unless one is
    planned and staffed.
15. **The memo does not require anything of proposers.** It guides agencies; write "asks agencies",
    never "requires".

## 5. Requirements and risks added from the memo

In [`requirements/requirements.yaml`](../requirements/requirements.yaml) and
[`requirements/risks.csv`](../requirements/risks.csv) (requirements-and-risks skill). All numbers
are agent-proposed; Rob and Sterling set them. None traces to a science question yet, because none
is accepted; REQ-104 should be re-traced once they are.

| Id | What | Memo source | Number to set |
|---|---|---|---|
| REQ-101 | Every device commanded and read through a documented interface the project's code calls; nothing reachable only through a vendor's program | p. 6, open interfaces | which exceptions are acceptable |
| REQ-102 | Each run's full record, failed and aborted runs included, in open documented formats with a schema, units and uncertainties | p. 6, standardized data formats; negative results and operational data | 24 h to a readable record (public release follows the data plan) |
| REQ-103 | Swap one maker's commodity device (mass flow controller, gauge, camera) for another's by changing only its driver and configuration; major instruments need only a driver and a schema extension | p. 6, cross-vendor interoperability | none |
| REQ-104 | Closed loop inside a person-approved envelope: propose with a hypothesis, run, interpret, iterate; interlocks act regardless; assumes robotic or magazine substrate loading | p. 6, robotics and automated laboratories; p. 5, thoughtful integration with justification | 10 iterations; 10 s to act on a growing forest |
| REQ-105 | Users outside the investigators' groups (other BYU groups, other universities, companies) submit recipes checked against the envelope; a share of time held for them | p. 7, broad community; NSF 27-500 multi-user | 25 % of scheduled time |
| REQ-106 | Country of manufacture recorded for the devices and instruments the control code commands; U.S.-made chosen when otherwise equal | p. 6, domestic supply chains (as a preference) | within 10 % in price and 4 weeks in lead time |
| REQ-107 | Design, control code, drivers, simulated devices and data schema released under open licenses at each release | p. 5, enabling platform technologies; p. 13, public goods and licensing; NSF 27-500 dissemination | licenses, with BYU |
| RISK-101 | Reviewers judge the AI unjustified (p. 5) | p. 5 | severity 4, likelihood 3 |
| RISK-102 | Overclaiming the memo | this section 4 | severity 3, likelihood 3 |
| RISK-103 | A needed commercial instrument has no open interface | p. 6 | severity 4, likelihood 3 |

## 6. Draft sentences

Drafts for Rob and Sterling to cut or rewrite, with a cringe-filter pass (`proposal` context).
Brackets are open items. URLs are not allowed in the Project Description; cite the memo in the
references.

**Intellectual Merit**

> The instrument grows a carbon nanotube forest by chemical vapor deposition, measures the forest as
> it grows, tests its mechanical response in the same instrument, and uses each result to choose
> the next growth condition. The FY 2028 R&D priorities memorandum asks agencies to "seek out
> proposals that thoughtfully integrate AI into scientific workflows, rather than projects that
> apply AI for incremental gains or without clear justification for why the problem requires
> AI-specific methods" (M-26-16, p. 5).
> We give that justification question by question in Section [n]: [the decisions that have to be
> made while a forest is still growing, and the number of grown and tested forests the
> growth-to-mechanics link needs].

> We record every run with its recipe, in-situ signals and operating data in open formats,
> including runs that fail or are stopped early. These are the "experimental records, negative
> results, and operational data from laboratory procedures" (M-26-16, p. 6) that the memorandum
> says are routinely abandoned. Here they become part of the published dataset.

**Broader Impacts**

> Students build the instrument as well as use it. Each semester, [n] students machine, assemble,
> wire and commission subsystems from step-by-step instructions checked against the CAD model, and
> then run experiments on what they built.

> Researchers outside BYU, including those in industry, submit growth recipes remotely. Each recipe
> is checked against the approved operating limits before it is queued, and [25 %] of scheduled
> time is held for users outside the investigators' groups.

> We release the control software, device drivers, data schema and assembly instructions under open
> licenses, so another laboratory can connect a different maker's mass flow controller or camera by
> writing one driver. The memorandum asks agencies to drive the redesign of instruments "with open
> interfaces, standardized data formats, and cross-vendor interoperability" (M-26-16, p. 6), and
> this instrument is designed that way from the start.

**Management**

> Software agents draft designs, recipes and analyses, and people decide. Rob Davis approves the
> science questions, Rob Davis and Sterling Baird approve the requirements and the design at each
> review gate, and BYU Environmental Health and Safety reviews every hazard rated level II or III
> before any gas is turned on. Inside the approved limits the agent runs campaigns on its own.
> Outside them it stops and asks. Hardware interlocks close the gas valves and cut heater power
> without software.

> We record every decision, approval and generated file in the project repository with its source,
> so any number in this proposal can be traced to the person or measurement it came from.
> Generative AI was used to draft parts of this proposal, and the investigators reviewed every
> statement and are responsible for it.

NSF encourages proposers to say whether and how generative AI was used (NSF 27-500 summary in the
proposal-consistency-check skill); keep the last sentence only while it stays true.

## 7. For the issue 9 children (the later integration pass)

What each child should take from the memo. The children may already be running; this is for the
integration pass; nothing here changes their branches.

1. **Science case and precedent.** For each question, say why its decisions need a closed loop
   (p. 5) and put that in `only_this_instrument`; frame questions as synthesis, characterization and
   reaction mechanisms (p. 3) or mechanics of materials (pp. 3-4); state what ARES and later systems
   lacked. Feed RISK-101.
2. **Funding vehicle.** Record in `solicitation.md` that NSF 27-500's Introduction names the memo's
   broad-use priority, the "SI-enabled workflows" sentence, the Gold Standard Science expectation,
   the cost-share prohibition (the memo's p. 13 practice does not carry over), the commercialization
   rule and the over-$1.4 million external-user plan. Add the town hall questions to the timeline.
3. **Growth system and BOM.** Choose controllers, mass flow controllers and gauges with documented
   protocols that the project's code can call (REQ-101, REQ-103); log every signal on one time base
   (REQ-102); fill the BOM's `origin` column and apply the U.S.-made preference only when parts are
   otherwise equal (REQ-106).
4. **In-situ characterization.** Rank each option also by raw-data access and a documented interface
   (a closed vendor program is a mark against it); record uncertainty per measurement; keep data
   from failed runs (REQ-102).
5. **Mechanical testing.** Commercial nanoindenters are normally run from the maker's software; ask
   each maker whether an outside program can start a test and read the raw data, and at what cost,
   before comparing prices (RISK-103). The memo's
   "solid mechanics and the mechanics of materials" (pp. 3-4) is where these questions sit.
6. **Simulation.** The in-silico comparison of the closed loop with a designed grid is the evidence
   for "AI as an Instrument" (p. 5); a growth-kinetics surrogate is enough. Do not frame anything as
   a foundation model (p. 5).
7. **Robotics and the AI-native layer.** This work carries the strongest memo fit, "Integration of
   AI with Scientific Instrumentation" (p. 6); the Robotics mission (p. 4) fits only as a use. Define the closed loop as REQ-104 does, write the agent-to-instrument interface down as
   an open API (REQ-101), log every agent action with its reason, and avoid "fully autonomous".
8. **Vendor landscape and drafts.** Add three questions to every vendor draft: is there a documented
   interface (API, SDK, protocol) and what does it cost; can raw data be exported in an open format;
   where is the product made. Record the answers for REQ-101, REQ-103 and REQ-106.

## 8. Open questions for Rob and Sterling

1. The numbers in REQ-101 to REQ-107 (agent-proposed).
2. Which candidate reasons in section 3.1 hold for the science questions you accept.
3. Whether infiltrated forests (microsystem templates) are in scope (section 3.3).
4. Who counts as early-career faculty on the team, and how many students per semester.
5. Whether to ask the town hall questions (`outreach/mri-town-hall-questions.md`), December 9 or 10.
6. Licenses for the release (REQ-107), with BYU's technology transfer office.

## Sources

- OSTP and OMB, M-26-16, July 21, 2026: [`reference/policy/2026-07-21-m-26-16-fy2028-rd-priorities.pdf`](../reference/policy/2026-07-21-m-26-16-fy2028-rd-priorities.pdf);
  official copy linked from NSF's MRI page (source check in [`reference/policy/README.md`](../reference/policy/README.md)).
- NSF 27-500, [MRI solicitation](https://www.nsf.gov/funding/opportunities/mri-major-research-instrumentation-program/nsf27-500/solicitation),
  read 2026-12-09: Synopsis, I. Introduction, II, V.B; summary in [`nsf-27-500.md`](../.claude/skills/proposal-consistency-check/nsf-27-500.md).
- NSF, [MRI program page](https://www.nsf.gov/funding/opportunities/mri-major-research-instrumentation-program), read 2026-12-09.
- NSF, Gold Standard Science page and implementation plan; Statement of NSF priorities (April 18,
  2025): copies in [`reference/policy/`](../reference/policy/README.md).
- NSF, [Mid-scale RI-1, NSF 24-598](https://www.nsf.gov/funding/opportunities/mid-scale-ri-1-mid-scale-research-infrastructure-1/nsf24-598/solicitation):
  "Implementation" projects from $4 million up to but not including $20 million; design activities
  may request less. Read 2026-12-09.
- P. Nikolaev et al., "Autonomy in materials research: a case study in carbon nanotube growth",
  *npj Computational Materials* 2, 16031 (2016), DOI [10.1038/npjcompumats.2016.31](https://doi.org/10.1038/npjcompumats.2016.31).
- Debrief of 2026-12-08: [`corrected.md`](../meetings/2026-12-08-davis-jensen-debrief/corrected.md).
