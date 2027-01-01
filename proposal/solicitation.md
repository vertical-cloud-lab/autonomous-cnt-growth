# NSF 27-500 (MRI): the solicitation as a checklist

Status, 2026-12-09: read today from NSF's and BYU's pages. Nothing here has been confirmed by
NSF, BYU's offices or Rob. The solicitation and the PAPPG in effect on the due date decide. Dates and
BYU's routing steps are in [`timeline.md`](timeline.md); open questions are at the end.

**Sources** (all read 2026-12-09; section numbers below are NSF 27-500's unless marked otherwise):

| Document | What it settles |
|---|---|
| [NSF 27-500 solicitation](https://www.nsf.gov/funding/opportunities/mri-major-research-instrumentation-program/nsf27-500/solicitation), posted November 6, 2026, replaces NSF 23-519 | everything specific to MRI |
| [MRI program page](https://www.nsf.gov/funding/opportunities/mri-major-research-instrumentation-program), last updated December 7, 2026 | windows, town halls |
| [Research.gov steps for MRI](https://www.nsf.gov/funding/opportunities/mri-major-research-instrumentation-program/updates/120539), November 20, 2026 | how the proposal is started in Research.gov |
| [PAPPG 24-1, Chapter II](https://www.nsf.gov/policies/pappg/24-1/ch-2-proposal-preparation), [Supplement 1 (NSF 26-200)](https://www.nsf.gov/policies/document/pappg24-1-supplement-1), [Supplement 2 (NSF 26-202)](https://www.nsf.gov/policies/document/pappg24-1-supplement-2) | page limits and the documents every NSF proposal needs |
| [Important Notice 149](https://www.nsf.gov/notices/important/important-notice-no-149-updates-nsf-research-security/in149) | research security training and certifications |
| [NSF notice on generative AI](https://www.nsf.gov/policies/ai/merit-review) | saying how AI was used to write the proposal |
| [NSF Super Intelligence page](https://www.nsf.gov/focus-areas/si) | what "SI" means in the solicitation |
| [NSF 23-519](https://www.nsf.gov/funding/opportunities/mri-major-research-instrumentation-program/nsf23-519/solicitation), posted November 23, 2022 | what changed; older example proposals follow it |

**Which PAPPG.** NSF's [PAPPG page](https://www.nsf.gov/policies/pappg) says PAPPG 24-1 is current.
It also says the Guidance on Financial Assistance (GFA) "will replace the current 24-1 version of the
Proposal and Award Policies and Procedures Guide (PAPPG) after the GFA requirements become effective
in early 2027". NSF 27-500 says "Always use the version of the PAPPG in effect on your proposal's due date." If
the GFA takes effect before January 29, 2027, the page limits and document list below may change, so
[`timeline.md`](timeline.md) has a weekly check.

## 1. Short answers

1. **Window:** January 4 to January 29, 2027, "due by 5 p.m. submitting organization's local time",
   which for BYU is 5 p.m. Mountain Time on Friday, January 29. The later windows are October 18 to
   November 19, 2027 and October 16 to November 17, 2028.
2. **There are no tracks.** The revision notes say: "Tracks have been eliminated (though Helium
   recovery equipment proposals will still be considered separately from those for research
   instruments)." NSF 23-519 had Track 1 ($100,000 to under $1.4 million), Track 2 ($1.4 million to
   $4 million) and Track 3 (helium). BYU Research Development's MRI page still shows the old tracks.
3. **Budget:** "MRI proposals may request between $100,000 to $4 million" (V.A.c). The old track line
   survives as a threshold: a request over $1.4 million "should address the potential impact of the
   instrument on the research community of interest at the regional or national level, including
   concrete plans for enabling access by external users" (V.A.b), and reviewers judge that impact
   (VI.A).
4. **No submission limits,** per organization or per PI or co-PI (IV). This is new: "Organizational
   submission limits have been eliminated." BYU's internal selection round (a one-page summary to
   Research Development) served the old limits; BYU should confirm it no longer applies.
5. **No cost sharing.** "Inclusion of voluntary committed cost sharing is prohibited." (V.B) This is <!-- canonical: ignore -->
   not new: NSF 23-519 already waived the program's statutory cost sharing for five years from the <!-- canonical: ignore -->
   FY 2023 competition and prohibited voluntary committed cost sharing. Example proposals with a <!-- canonical: ignore -->
   cost-sharing section predate 2023. <!-- canonical: ignore -->
6. **Development is the likely category** (II.A.1.b): an instrument development "builds a new or
   extensively upgraded instrument with groundbreaking performance that enables potentially
   transformative research opportunities and/or opens new areas of research". Duration up to 60
   months (V.A.a); earliest start October 1, 2027 for the January window (III).
7. **Money:** "Estimated Number of Awards: 60" and "Anticipated Funding Amount: $50,000,000", down
   from $75,000,000 in NSF 23-519. By our arithmetic that averages $0.83 million per award.
8. **What a reviewer asks of a development proposal** (VI.A, quoted in section 3.9): is development
   the right category; does the instrument do better than existing ones or measure something new, and
   does a wider community need it; and does the management plan have a realistic schedule and ways to
   handle risk. The middle question is Rob's central question in NSF's words.
9. **Ask NSF early.** For an instrument assembled from components (growth reactor, in-situ sensors,
   mechanical tester, robot), the Introduction says: "Such integrations may be acquisition or
   development, depending on the advances in measurement capabilities and level of risk and effort to
   successfully build the instrument. PIs should discuss these projects with cognizant MRI program
   officers in the relevant Directorate(s)." The town halls (December 9 and 10, 2026) and the MRI
   program's address in the solicitation (VIII) are the routes.
10. **"SI" means super intelligence.** The program "especially welcomes proposals for instruments
    that will advance discovery in one or more national R&D priority areas, including capability for
    scientifically justified integration with SI-enabled workflows" (Synopsis). NSF's Super
    Intelligence page explains the term: "Per the Sept. 29, 2026, Executive Order 14434: Inaugurating
    the Era of Super Intelligence, NSF is working to update its communications to incorporate the term
    'super intelligence' as directed." The page still links to NSF's AI programs (the National AI
    Research Institutes, for example), so "SI" stands where "AI" used to.

## 2. What it means for this instrument

Each point ties back to Rob's central question: which science questions need answering that only this
instrument can answer, and a commercial CVD system cannot?

1. **The development case is Rob's question.** Reviewers judge "the need for development of a new
   instrument" (VI.A), so each science question (child 1's `requirements/questions.yaml`) needs a
   sentence naming the measurement that no commercial CVD system makes, and who else needs it.
2. **One integrated instrument.** MRI does not support "multiple, independent instruments"
   (II.A.2). The furnace, the in-situ sensors, the mechanical tester and the robot have to read as one
   instrument with one purpose, and the solicitation sends such integrations to a program officer
   (section 1, item 9).
3. **Buying and connecting is not development.** "The acquisition of components simply combined in a
   new system" is not instrument development (II.A.1). A purchased CVD furnace, nanoindenter and arm
   wired together reads that way. Nobody sells the development content: measuring a forest in a hot
   reactor, testing it mechanically without handling it, the closed loop. Each design child (3 to 7)
   should say what is bought, what is built, and why.
4. **General-purpose equipment is excluded** (II.A.2). The UR arm, the MiR250 base and the computers
   need a reason tied to a measurement (for example, moving a forest between growth, in-situ and test
   stations without a person touching it), or reviewers may read them as general purpose.
5. **Autonomy has to be scientifically justified** (section 1, item 10). PR 15's mapping of the FY
   2028 priorities memo covers the closed loop and what not to claim:
   [`proposal/national-priorities.md`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/65c0995/proposal/national-priorities.md).
6. **The $1.4 million line.** Above it, the proposal should cover regional or national impact and
   concrete plans for external users, and reviewers assess that impact. The BOM total from children 3 to 5 and 7 decides
   which side the request falls on; Rob decides the request.
7. **Development budgets are narrow** (V.B.b): parts and materials for construction, commissioning,
   people "engaged strictly in the instrument development effort" (each position justified), training
   justified by project needs, travel integral to the development, and publication costs for
   disseminating the design. "No other costs are allowed for development proposals." Items to check
   against that list: AI model and cloud fees (eligible only as part of building and commissioning,
   which is an open question), consumables for science campaigns after commissioning, and an
   instrument manager's time after commissioning.
8. **Industry partners.** "A development proposal with private-sector partners must build capacity for
   instrument development within the submitting organization(s); a proposal that 'outsources' the
   development to the partner will be considered an acquisition proposal" (II.A.1). This matters if a
   CVD maker from child 8's list builds the reactor core. Commercial impact is described as potential
   impact only (II.A.1).
9. **Indirect costs.** "In alignment with Executive Order 14332 (Improving Oversight of Federal
   Grantmaking), all else being equal after merit review, NSF may give preference to institutions with
   lower indirect cost rates" (VI.B), and awards "may include termination for convenience provisions"
   (VII.B). Nothing to do but know it.

## 3. Checklist

Tick an item when the file that meets it is in the repo or the step is done, and add the commit or
link.

### 3.1 Fit and eligibility

- [ ] BYU is eligible as an accredited U.S. institution of higher education (IV).
- [ ] The research lies "predominantly in fields that are typically supported by NSF programs" (II.B):
  here materials, mechanics and manufacturing.
- [ ] The proposal justifies development (II.A.1.b; V.A.b) and steers clear of what NSF says is not
  development: components simply combined, an upgrade purchase, early-phase enabling technology,
  devices, products or protocols, computers with ported software (II.A.1).
- [ ] One well-integrated instrument, used mainly for research, with nothing general purpose,
  ancillary or supporting and no building work or sustaining infrastructure (II.A.2). Requests that
  include these "may be returned without review or declined".
- [ ] An MRI program officer has heard the integrated design before submission (I); the answer is
  recorded verbatim in the decision log.
- [ ] The instrument is operational by the end of the award and is "a stable instrument at the end of
  the award period that will serve multiple researchers for an extended period of time" (II.A.1.b).
- [ ] BYU agrees to operate and maintain it for a community of users; user fees are allowed but
  optional (II.C).
- [ ] If it will sit outside BYU, the MRI program is told first (II.D). Not expected.

### 3.2 Research.gov and the cover sheet

- [ ] In Research.gov (recommended): Prepare New, Full Proposal, funding opportunity NSF 27-500, the
  directorate or office and managing unit ("You may select and save more than one NSF managing
  unit"), proposal type "Equipment", Single or Collaborative
  ([steps](https://www.nsf.gov/funding/opportunities/mri-major-research-instrumentation-program/updates/120539); V.A).
- [ ] The title begins "MRI Development:"; Research.gov adds "Equipment:" in front (V.A.a).
- [ ] Duration at most 60 months (V.A.a); start date October 1, 2027 or later (III).
- [ ] BYU's Sponsored Projects Office submits it, or authorizes the PI to (BYU's routing,
  [`timeline.md`](timeline.md)).

### 3.3 Project Summary (PAPPG II.D.2.b)

- [ ] At most one page: an overview, a statement on intellectual merit and a statement on broader
  impacts.

### 3.4 Project Description (V.A.b; PAPPG II.D.2.d)

- [ ] At most 15 pages, figures included, with Results from Prior NSF Support limited to five of them;
  "strictly enforced". No URLs (PAPPG).
- [ ] A line on its own: "Instrument Location: ...". The building and room are Rob's call; the tidy room is the
  most likely, not final (DEC-939, 2026-12-31).
- [ ] **Research Activities:** the research and the training in operating the instrument that it
  enables; current and potential funding; personnel by research area, number and role; the major
  users' research objectives.
- [ ] **Results of Prior NSF Support,** if any PI or co-PI has an NSF award that ended in the past five
  years or current NSF funding (PAPPG). MRI prefers instrumentation awards and asks for operations,
  maintenance, downtime and usage history. NSF's award API (2026-12-09) lists no BYU award with an end
  date in 2022 or later that names Rob Davis, Brian Jensen or Sterling Baird as PI or co-PI; each
  person confirms, including awards held elsewhere.
- [ ] **Broader Impacts** as a heading on its own line (PAPPG), covering how the instrument makes "a
  substantial improvement in the organization's capabilities to conduct leading-edge research and
  training"; over $1.4 million, regional or national impact with concrete plans for external access.
- [ ] **Description of instrument and needs** (development): why development; how the planned research
  drives the capabilities; "significant new capabilities that are not available through an instrument
  acquisition"; why it must be built in-house; the team's expertise; confirmation that it is available
  for shared use at the end of the award.
- [ ] **Instrument Management Plan,** the parts every proposal needs: the space; who operates and
  maintains it; user training; how access is allocated; attracting and supporting new users; expected
  usage and downtime.
- [ ] **Instrument Management Plan,** the development additions: project management for design,
  construction and commissioning (recommended: a high-level work breakdown structure, parts and
  materials, deliverables, schedule and cost per phase); personnel and cost per phase with each
  member's expertise; a risk plan for scope, schedule and budget; knowledge transfer and dissemination
  of the design. The autonomous-prototyping skill's steps and gates are the starting material.
- [ ] Optional: whether and how generative AI was used to write the proposal. NSF's notice: "Proposers
  are encouraged to indicate in the project description the extent to which, if any, generative AI
  technology was used and how it was used to develop their proposal." Rob and Sterling decide.
- [ ] Gold Standard Science: NSF "expects the highest standards of scientific rigor, integrity, and
  adherence to tenets of Gold Standard Science in proposals" (Synopsis); PR 15's mapping covers it.

### 3.5 Budget and budget justification (V.A.c; V.B; PAPPG II.D.2.f)

- [ ] $100,000 to $4 million, with yearly and cumulative budgets; justification at most five pages
  (PAPPG).
- [ ] No voluntary committed cost sharing anywhere in the budget or the text (V.B). <!-- canonical: ignore -->
  Existing BYU resources go under Facilities without dollar values; SPO says how BYU wants them
  described.
- [ ] Only the eligible development costs (section 2, item 7), each position with its
  responsibilities and why it is needed for design, construction and commissioning.
- [ ] Prices net of all discounts; no salary for Federal or FFRDC employees (V.B).
- [ ] The equipment line: NSF's equipment threshold is now $10,000 a unit (Supplement 1, item 13),
  while BYU's Sponsored Projects Handbook (December 2022) treats items over $5,000 as capital
  equipment, exempt from indirect costs. BYU also has a "Permission to fabricate capital equipment"
  form, and its handbook expects fabrication to take "less than six months", which a multi-year
  development does not fit. SPO says which threshold applies and how the built instrument's parts are
  budgeted.
- [ ] Indirect costs at BYU's negotiated rate on modified total direct costs (SPO's FAQ gives 51.5%,
  effective January 1, 2022; SPO confirms the current rate).

### 3.6 Facilities, people and senior personnel documents

- [ ] Facilities, Equipment and Other Resources, with "a listing of similar and/or related
  instrumentation at or near the performing organization as 'Other Resources'" (V.A.d).
- [ ] A biographical sketch (SciENcv) for each senior or key person, and one for "the individual most
  responsible for the management of the instrument if not a PI, Co-PI, or senior personnel" (V.A.e).
- [ ] For each senior or key person: Current and Pending (Other) Support (SciENcv), Synergistic
  Activities (up to one page, up to five examples) and Collaborators and Other Affiliations (NSF's
  template, a single-copy document) (PAPPG).
- [ ] References Cited (PAPPG).
- [ ] Optional: suggested reviewers, or reviewers not to include (PAPPG II.D.1.b).

### 3.7 Supplementary documents (V.A.f): "No other supplementary documents are allowed"

- [ ] **Required:** a 1 to 2 page letter of BYU's commitment to operations and maintenance over the
  instrument's lifetime, which "must also list the MRI awards made to the organization with a start
  date in the previous five calendar years and briefly describe the status of the instrumentation
  obtained from each award".
  NSF's award API (2026-12-09) finds two:
  [2214708](https://www.nsf.gov/awardsearch/showAward?AWD_ID=2214708) (started August 1, 2022,
  "MRI: Acquisition of the LanguageLens for Large-Scale Language Modeling") and
  [2407868](https://www.nsf.gov/awardsearch/showAward?AWD_ID=2407868) (started January 1, 2025,
  "Equipment: MRI: Track 1 Acquisition of a multipurpose X-ray diffractometer for materials
  research"). SPO confirms the list and says who at BYU signs.
- [ ] **Required:** "Representative, itemized vendor quotes". In the event of an award, BYU's own
  procurement rules still pick what is bought. Quote requests are drafted by child 8 (under
  `outreach/vendors/`) for Sterling to send.
- [ ] When it applies: a one-page letter from each private-sector or other partner, or from a large
  formalized collaboration.
- [ ] When it applies: a one-page host-organization letter if the instrument sits outside BYU. Not
  expected.
- [ ] Optional: commitment letters from key collaborators who are not senior personnel, in the PAPPG
  II.D.2.i(iv) format only. "No letter is required or accepted from potential users after instrument
  commissioning."
- [ ] PAPPG: the Data Management and Sharing Plan, now written in Research.gov's DMSP tool (released
  April 27, 2026) rather than uploaded as a two-page PDF; it must provide for sharing "all data
  supporting NSF funded publications at the time of publication" (Supplement 2, item 3).
- [ ] PAPPG: a one-page Mentoring Plan if the budget supports postdoctoral scholars or graduate
  students.

### 3.8 Certifications and registrations

- [ ] Research security training for each senior or key person "within 12 months prior to proposal
  submission", certified by each person and by BYU's authorized organizational representative
  (Important Notice 149, item 2, effective December 2, 2025). For a late-January 2027 submission,
  training finished after late January 2026 counts.
- [ ] The malign foreign talent recruitment program certification by each senior or key person
  (Important Notice 149, item 4).
- [ ] BYU's registration in SAM is active. SPO's FAQ gives its end date as March 4, 2027: after
  submission, before any award. SPO renews it.
- [ ] Kuali Research, BYU's side: every BYU PI, co-PI and key person completes the Proposal Person
  Certification; the BYU Questionnaire and the NSF BYU Questionnaire are answered; a scope of work, a
  budget justification and a detailed budget are in Kuali before routing
  ([BYU's guide](https://spo.byu.edu/00000194-fb10-dde7-afbf-ffbe08f60001/guide-to-complete-proposals-and-submit-for-review-pdf)).
  Dates are in [`timeline.md`](timeline.md).

### 3.9 Review criteria (VI.A)

Intellectual Merit and Broader Impacts, the National Science Board's two criteria, each judged on the
elements in [PAPPG III.A](https://www.nsf.gov/policies/pappg/24-1/ch-3-proposal-processing-review).
Within them, for all MRI proposals, reviewers assess:

- "The extent to which the proposed project will make a substantial improvement in the organization's
  capabilities to conduct leading-edge research."
- "The extent to which the instrument will be used for multi-user, shared-use research."
- "The organization's commitment to ensuring successful operations and maintenance over the expected
  lifetime of the instrument."
- "For proposals requesting over $1.4 million, the potential impact of the instrument on the research
  community of interest at the regional or national level."

And for development proposals:

- "The appropriateness of submission as a development proposal."
- "The need for development of a new instrument. Will the proposed instrument enable enhanced
  performance over existing instruments, or new types of measurement or information gathering? Is
  there a strong need for the new instrument in the larger user community to advance new frontiers of
  research?"
- "The adequacy of the instrument management plan. Does the plan have a realistic schedule that is
  described in sufficient detail to be assessed? Are mechanisms described to mitigate and deal with
  potential risks?"

Process (VI.B): a compliance check, then a program officer, and "in most cases, two or more experts"
as ad hoc reviewers, panelists or both.

### 3.10 After an award (II.E; VII.C)

- Development reports cover the status of the development, broader impacts, new industrial
  partnerships and technology transfer (for example, the design) where they apply, deviations,
  setbacks and timeline changes.
- Success is an operational instrument (commissioning data, trained operators), usage including
  external users, and for development, publications that describe the instrument with performance
  metrics, plus patents, invention disclosures and licenses where they apply.
- The repo's decision log, work log and releases (provenance skill) are the raw material for these
  reports.

## 4. What changed from NSF 23-519 (for reading older examples)

Example proposals from colleagues will mostly follow NSF 23-519. Do not copy its track language or
limits.

| | NSF 23-519 (posted November 2022) | NSF 27-500 (posted November 2026) |
|---|---|---|
| Tracks | Track 1: $100,000 to under $1.4 million; Track 2: $1.4 million to $4 million; Track 3: helium | none; helium proposals "considered separately" |
| Proposals per organization | 2 in Track 1, 1 in Track 2, 1 in Track 3 | no limit |
| Cost sharing | statutory requirement waived for five years from FY 2023; voluntary committed sharing prohibited | voluntary committed sharing prohibited | <!-- canonical: ignore -->
| Money | about $75 million | $50 million, about 60 awards |
| Development | "up to 1/3 of the MRI awards are expected to support instrument development" | no share stated |
| Priorities | not mentioned | FY 2028 R&D priorities memo, "SI-enabled workflows", Gold Standard Science |
| Executive Order 14332 | not applicable | lower indirect cost rate may be preferred; termination for convenience |

## 5. Open questions

For Rob:

1. Above or below $1.4 million? Above adds the regional or national impact requirement and its review
   criterion.
2. Which managing unit or units to pick in Research.gov: for example, Materials Research (MPS),
   Civil, Mechanical and Manufacturing Innovation (ENG), or both? The steps allow more than one.
3. Who are the co-PIs and senior personnel (Sterling, Brian Jensen, others)? This sets BYU's routing
   (two departments in two colleges if Sterling or Brian is a co-PI) and whether SPO treats it as a
   complex proposal ([`timeline.md`](timeline.md)).
4. Who will manage the instrument (a biographical sketch is needed if that person is not senior
   personnel), and where will it sit (the Instrument Location line)?
5. Will you or Sterling attend a town hall (December 9 or 10) or write to the MRI program about the
   integrated-instrument question (section 1, item 9)? PR 15 drafted questions; its first question,
   on what "SI" means, is answered above.
6. Should the Project Description say how generative AI was used to prepare the proposal, and how
   much?

For BYU's Research Development Office and SPO, Sterling asks the questions listed in
[`timeline.md`](timeline.md), section 5. They cover the internal deadline, the complex-proposal steps,
the operations and maintenance letter and BYU's MRI awards, and the budget rules (equipment, the
indirect cost rate, existing resources).
