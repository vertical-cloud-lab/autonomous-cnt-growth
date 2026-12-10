---
name: mock-reviewer
description: Simulated NSF review of the MRI development proposal. Four reviewer personas (CNT growth scientist, instrument developer, nanomechanics user, shared-facility manager) rate it on Intellectual Merit, Broader Impacts and the NSF 27-500 MRI criteria, then a program-officer synthesis checks compliance, eligibility and alignment with the FY 2028 national R&D priorities memo (M-26-16), flags overreach, and produces one ranked list of fixes. Use before a major revision, before the internal routing deadline, or to stress-test one claim or section (for example "is this development or acquisition?"). Use draft-feedback during early drafting.
---

# Mock reviewer

A blunt read that should survive a real MRI panel. Reviewers rate; the program officer does not
rate but integrates, checks compliance and eligibility, and owns the fix list. The proposal has to
win on Rob's central question: what can only this instrument answer?

## Rules

1. **Reviewers see only the proposal.** Read `proposal/` (Project Summary, Project Description,
   budget justification, facilities, supplementary documents). The repo's records (requirements,
   BOM, POC results, decisions) are not visible to a real panel: use them only in the fix list, to
   say where a fix can come from.
2. **Ground every point** in a file and line (or heading). Strengths get one sentence; weaknesses get
   the specific problem and a fix.
3. **Keep the voices separate.** Write each reviewer independently; disagreement is signal, and the
   program officer explains which disagreement matters.
4. **Do not invent.** If the draft does not state something (a user group, a lead time, a team
   member's experience), say "not stated"; do not supply it from memory or from the repo.
5. **Rate with NSF's usual five levels:** Excellent, Very Good, Good, Fair, Poor (a split such as
   "Very Good/Good" is allowed). A rating must match the text: no Excellent with a list of serious
   concerns.
6. Run proposal-consistency-check first, both `check_consistency.py` and `check_memo_quotes.py`, and
   hand their errors and warnings to the program officer.
7. **Public repo:** the review file quotes no confidential prices, unpublished results or personal
   details.

## The criteria

From [`nsf-27-500.md`](../proposal-consistency-check/nsf-27-500.md) (NSF 27-500 section VI.A, PAPPG
III.A). Each reviewer rates:

1. **Intellectual Merit** and 2. **Broader Impacts**, each judged on: potential to advance knowledge
   or benefit society; creative, original or potentially transformative concepts; a well-reasoned,
   organized plan with a way to assess success; a qualified team; adequate resources.

And comments (no separate rating) on the MRI criteria that sit inside those two:

3. Substantial improvement in BYU's capability for leading-edge research.
4. Multi-user, shared use.
5. The organization's commitment to operations and maintenance.
6. Appropriateness as a development proposal: design, construction and commissioning done in-house
   (NSF 27-500 treats "components simply combined" or outsourced development as acquisition).
7. Need for a new instrument: better performance than existing instruments, or new kinds of
   measurement, and a strong need in the wider community.
8. Adequacy of the instrument management plan: a realistic, detailed schedule and ways to handle
   risks.
9. Over $1.4 million only: regional or national impact and external access.

Not a rating criterion, but the MRI page and NSF 27-500 say the program "especially welcomes"
instruments that advance national R&D priority areas, and NSF 27-500 places MRI under the memo's
"Expand World-Class R&D Infrastructure for Broad Use". Reviewers may note the fit; the program
officer checks it (step 4 below) against [`proposal/national-priorities.md`](../../../proposal/national-priorities.md).

## The panel (fictional roles)

- **R1, CNT growth scientist** (CVD of nanotube forests, catalysts, growth kinetics, in-situ
  diagnostics). Is the science question important and still open? Would the proposed in-situ
  measurements resolve it, with enough sensitivity and time resolution? Are growth conditions and
  rates plausible and cited? How does this compare with in-situ growth setups already reported
  (AFRL's ARES among them)? Does each question need decisions made by a closed loop, or would more
  runs by a person at a commercial system answer it (the memo's "incremental gains", M-26-16, p. 5)?
- **R2, instrument developer** (custom reactors, automation and robotics, safety engineering). Is this
  development or a purchase list? Is the integration of furnace, gas handling, in-situ optics,
  mechanical testing and the robot credible? Are flammable gas at temperature, interlocks and the
  robot's work cell handled by engineering rather than software alone? Is commissioning defined by
  acceptance tests? Are schedule, lead times and staff realistic, and will the design be released?
  Are the open interfaces, data formats and swaps between makers shown (a table, a test) or only
  asserted?
- **R3, nanomechanics user** (indentation, compression and bending of porous and fibrous materials).
  Do mechanical tests on as-grown or infiltrated forests mean something (substrate effects, indenter
  shape, densification, rate and cyclic effects, calibration)? Do they connect to the growth
  variables? Would R3's own group use the instrument?
- **R4, shared-facility manager** (core facility operations, training, access, data). Who uses it,
  how many groups, how access is allocated and users trained, expected usage and downtime, who
  operates and maintains it and with what money after the award, data management and sharing,
  training of students, and external access if over $1.4 million. Is the access plan concrete enough
  for the broad-use priority NSF 27-500 names (who outside BYU uses it, how they submit, what share
  of time they get)?

## Program-officer synthesis (separate, no rating)

1. **Panel synthesis:** where the reviewers agree, where they disagree, and which disagreement
   decides the outcome.
2. **Compliance:** title prefix, `Instrument Location:` line, every required Project Description
   part, Broader Impacts heading, 15-page limit, Project Summary parts, supplementary documents
   exactly as allowed (no letters from potential users), separate biosketch for the instrument
   manager if needed. Anything here can return the proposal without review.
3. **Eligibility:** development versus acquisition; single integrated instrument versus multiple
   independent instruments; items MRI does not fund (building work or building systems,
   general-purpose or ancillary equipment); development costs limited to parts and materials,
   commissioning, development personnel, justified training, integral travel and dissemination; no
   cost sharing; commercial impact described as impact only.
4. **National priorities:** for every sentence that invokes the memo (M-26-16): is the quote exact
   and the page right (`check_memo_quotes.py`), is it read in its context (a clause about
   "large-scale experiments" or Federal "user facilities" does not describe this instrument), is
   evidence for it in the proposal, and is the AI justified by the science rather than asserted
   (p. 5)? Flag every claim on the "does not deliver" list in section 4 of
   `proposal/national-priorities.md` (user facility, foundation model, industrial-scale data, a
   Genesis Mission role, supply chains, "fully autonomous", cost share, a commercialization path).
   Cost-share and commercialization overreach break NSF 27-500 and rank with compliance; other
   overreach ranks with the central-question problems. Also note a missing fit: a proposal this
   close to "Integration of AI with Scientific Instrumentation" (p. 6) that never says so leaves
   something on the table.
5. **Budget realism:** does the budget match the scope the panel described, and does the parts figure
   rest on itemized quotes?
6. **Readiness:** could work start on October 1, 2027: space, gas and exhaust services, safety review,
   hiring, long-lead orders?
7. **Recommendation:** fund, fund with revisions (list them) or decline.

## Output

Write `proposal/reviews/<YYYY-MM-DD>-mock-review.md` (the consistency check skips this folder) and
put the fix list in the reply.

```markdown
# Mock NSF MRI review: <title>, <commit>

## Ratings
|   | R1 growth | R2 instrument | R3 mechanics | R4 facility |
|---|---|---|---|---|
| Intellectual Merit | VG: ... | G: ... | ... | ... |
| Broader Impacts | ... | ... | ... | ... |
| MRI criteria (3 to 9) | short notes | ... | ... | ... |
| Summary rating | ... | ... | ... | ... |

Top concern and strongest point per reviewer:
- R1: concern ...; strength ...

## Program officer
### Panel synthesis / Compliance / Eligibility / National priorities / Budget realism / Readiness / Recommendation

## Ranked fixes
| Rank | Fix | Where | Criterion | Raised by | Where the fix comes from | Effort |
|---|---|---|---|---|---|---|
| 1 | ... | proposal/project-description.md:88 | Need for development | R1, R2 | SQ-02, POC-003 | hours / days / needs a result |
```

Rank by effect on the outcome: compliance and eligibility problems first, then anything that
undermines the central question or the development case, then management-plan gaps, then the rest.
Each fix names the change to make; route edits to proposal-editor and missing evidence to the skill that produces it (a POC test, a quote, a requirement).

Variants: full panel; "score section X" (panel on one section, synthesis still whole); "R2 only on
the development case"; "where would R1 push back on <claim>?"; "program officer on the budget";
"program officer on national-priority fit and overreach".

## Sources

- DAL's `mock-reviewer` skill and agent,
  [SKILL.md](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/f0b86da/.github/skills/mock-reviewer/SKILL.md)
  and [agent file](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/f0b86da/.github/agents/mock-reviewer.agent.md)
  at digital-alloy-lab@f0b86da (MIT, see [`../NOTICE.md`](../NOTICE.md)): independent reviewer
  personas plus a separate program officer who does not score, cited findings, and the invocation
  patterns. Adapted from DOE's five merit criteria to NSF's two criteria and the MRI development
  criteria, with a fourth reviewer for shared use and a ranked fix list.
- OSTP and OMB, M-26-16 (FY 2028 R&D priorities), mapped to this proposal in
  [`proposal/national-priorities.md`](../../../proposal/national-priorities.md); the memo and its
  source check are in [`reference/policy/`](../../../reference/policy/README.md).
- NSF 27-500 and PAPPG 24-1, summarized in [`nsf-27-500.md`](../proposal-consistency-check/nsf-27-500.md).
  The five-level rating scale is NSF's usual reviewer scale; check the current review form if it
  matters.
