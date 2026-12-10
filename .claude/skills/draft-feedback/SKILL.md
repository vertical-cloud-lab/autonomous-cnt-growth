---
name: draft-feedback
description: Constructive feedback on a draft of the NSF MRI proposal, or one section of it, from three colleague voices (a CNT growth co-investigator, an instrument builder and an MRI-experienced colleague), ending in a triaged list of what to fix next. Checks the central question, why a custom instrument rather than a commercial CVD system, the budget-to-BOM trace, the management plan, the risks and the fit with the FY 2028 national R&D priorities memo (M-26-16) without overreach, without rewriting the authors' voice. Placeholders and TBD numbers are known open items, not defects. Use while Rob and Sterling are drafting, after a section is rewritten, or when asked what to work on next; use mock-reviewer once the draft is close to final.
---

# Draft feedback

Friendly senior colleagues read the draft to help the PI finish it; the hostile panel is
mock-reviewer. The answer to give is: what should the next drafting session fix?

## Rules

1. **Read before writing:** the draft under `proposal/`; `proposal/canonical.yaml`; the science
   questions and the central question in `requirements/questions.yaml`; `requirements/requirements.yaml`
   and `requirements/risks.csv`; `bom/summary.md`; `decisions/decisions.csv`;
   [`nsf-27-500.md`](../proposal-consistency-check/nsf-27-500.md); and
   [`proposal/national-priorities.md`](../../../proposal/national-priorities.md). Run both
   proposal-consistency-check scripts (`check_consistency.py`, `check_memo_quotes.py`) first and fold
   their errors into the triage instead of redoing arithmetic or quote checks by hand.
2. **Inventory placeholders first.** TBD numbers, empty figure boxes, "quote pending" and sections not
   yet written go under *Known open items*. Flag a placeholder only when it overclaims, would reach
   the submitted PDF, or breaks a reference.
3. **Flag overclaiming even in a draft:** a render or simulation described as built or measured
   hardware; a `quote-placeholder` or `estimate` price described as a quote; a capability that no
   requirement or proof-of-concept test supports; "autonomous" or "AI-native" with no description of
   what the software decides and what people approve; anything on the "does not deliver" list in
   section 4 of `proposal/national-priorities.md`.
4. **Do not rewrite.** Quote the sentence, say what is wrong, say in one sentence how to fix it. Offer
   at most one example rewrite per item, marked as a suggestion. Rob is the PI: his framing of the
   science stands unless it is wrong, and then say why.
5. **Cite** file and line (or heading) for every concrete point.
6. **Public repo:** quote no confidential prices, unpublished results from Rob's group or personal
   details in the feedback file.

## The six things every pass checks

1. **Central question.** Is it stated on the first page, in one sentence, as a question that only
   this instrument can answer? Does every research activity trace to a science question (`SQ-nn`)?
2. **Custom versus commercial.** For each science question: what does the closest commercial CVD
   system, or a commercial system plus separate characterization, fail to provide (a measurement
   during growth, mechanical testing without removing or exposing the forest, a closed loop, the
   throughput), and is there a source for that claim (a spec sheet, a paper)? Reviewers score this as
   "appropriateness of submission as a development proposal" and "need for development", and
   "components simply combined in a new system" is not development.
3. **Budget-to-BOM trace.** Every dollar figure in the text equals `canonical.yaml`; the parts total
   sits inside the `bom/summary.md` range at a stated commit; each major item has a representative,
   itemized quote or a dated plan to get one; no ineligible items (building work, general-purpose
   equipment, user-research supplies) and no cost-sharing language.
4. **Management plan.** A work breakdown for design, construction and commissioning; a schedule with
   the long-lead BOM items on the critical path, starting no earlier than October 1, 2027; people
   and cost per phase; decision points; acceptance tests at commissioning; shared use, training and
   access after commissioning; knowledge transfer (the open design in this repo).
5. **Risks.** Technical, schedule, budget and safety risks from `requirements/risks.csv`, each with a
   mitigation. Flammable gas at high temperature is visible, with BYU's safety review named for
   Level II and III risks; nothing safety-related is left only to software.
6. **National priorities.** Where the draft invokes the memo (M-26-16): the quote is exact with its
   page (`check_memo_quotes.py`), it comes from a section that fits (section 3 of
   `national-priorities.md`) and is read in its context, and evidence sits next to it (a
   requirement, a test, a dataset, a number of students). The AI is justified by the science
   questions, since the memo asks for "clear justification for why the problem requires AI-specific
   methods" (M-26-16, p. 5). One or two quotes in the Project Description are plenty. A missing fit
   statement is a high-value next edit, never a blocker; overreach on cost share or
   commercialization is a blocker (NSF 27-500).

## The panel

All three read the whole draft. No real names; these are roles.

- **C1, co-investigator in CNT synthesis.** The science: is the question important and open, would
  the in-situ data actually answer it, are growth claims (temperatures, gases, growth rates,
  termination, density) plausible and cited, are preliminary data labeled for what they are
  (measured, simulated, from the literature)? Asks: "Would I put my name on this science?"
- **C2, instrument builder.** The machine: is it really development, does the description match the
  CAD, requirements and BOM, are the in-situ and mechanical measurements feasible inside a hot,
  flammable-gas reactor, are lead times and staffing realistic, is the safety engineering credible?
  Asks: "Could we build this in the time and money stated?"
- **C3, colleague who has been through MRI.** The mechanics: the title prefix, the `Instrument
  Location:` line, every required Project Description part, Broader Impacts as its own heading,
  page limits, the supplementary documents (operations and maintenance letter, itemized quotes,
  partner letters only if there are partners, no letters from potential users), the multi-user plan
  and named major users, external users if over $1.4 million, Results of Prior NSF Support, the
  generative-AI statement NSF encourages, the national-priority sentence the MRI page welcomes
  (accurate, with its page), and the BYU routing date. Asks: "What would bounce this or
  make the program officer write back?"

Each colleague gives three short lists, with no grades:

- **What I'd fix first:** one to three items, ranked, cited, each with how to fix it.
- **What's already good:** one or two things to protect from over-editing.
- **Questions for the PI:** one to three questions whose answers unblock the next revision.

## Triage (last)

- **Blocker:** must be fixed before routing (consistency errors, a missing required part,
  overclaiming, a budget that does not trace).
- **High-value next edit:** the biggest improvement for the next session.
- **Parking lot:** real but can wait.
- **Known open items, tracked by the authors:** each placeholder with what resolves it (a quote, a
  POC result, a decision).

## Output

Write `proposal/reviews/<YYYY-MM-DD>-draft-feedback.md` (the consistency check skips this folder)
and put the triage in the reply.

```markdown
# Draft feedback: <section or whole draft>, <commit>

## C1, CNT synthesis
**What I'd fix first**
1. ... (proposal/project-description.md:42) How to fix: ...
**What's already good**
- ...
**Questions for the PI**
- ...

## C2, instrument builder
(same structure)

## C3, MRI-experienced colleague
(same structure)

## Triage
**Blocker** ... **High-value next edit** ... **Parking lot** ... **Known open items** ...
```

Variants: "what should we work on next?" (triage plus each colleague's first item); "C3 pass only"
(compliance); "is this figure honest?" (C1 and C2 on one figure).

## Not this skill

Scores against the review criteria: mock-reviewer. Numbers, terms and required parts:
proposal-consistency-check. Making the edits: proposal-editor.

## Sources

- DAL's `draft-feedback` skill and agent,
  [SKILL.md](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/f0b86da/.github/skills/draft-feedback/SKILL.md)
  and [agent file](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/f0b86da/.github/agents/draft-feedback.agent.md)
  at digital-alloy-lab@f0b86da (MIT, see [`../NOTICE.md`](../NOTICE.md)): three colleague voices,
  placeholders as known open items, the fix-first / good / questions format and the four-way triage.
  Adapted from a DOE topic to an NSF MRI development proposal, with the five checks above.
- NSF 27-500 and PAPPG 24-1, summarized in [`nsf-27-500.md`](../proposal-consistency-check/nsf-27-500.md).
- OSTP and OMB, M-26-16 (FY 2028 R&D priorities), mapped to this proposal in
  [`proposal/national-priorities.md`](../../../proposal/national-priorities.md).
