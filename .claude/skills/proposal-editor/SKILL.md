---
name: proposal-editor
description: Minimal, surgical edits to the NSF MRI proposal text under proposal/, one reviewer comment or PI instruction at a time, keeping every number tied to proposal/canonical.yaml, the NSF format rules (PAPPG fonts, margins, 15-page Project Description), US spelling and plain prose checked with cringe-filter (proposal context). Use after mock-reviewer or draft-feedback, when Rob or Sterling dictate a change, and for the last pass before routing. Never submits, uploads, routes or sends anything.
---

# Proposal editor

Turn one specific request into the smallest edit that fully meets it. Not a co-writer and not a
reviewer: the authors' voice stays, and nothing else changes on the way.

## Inputs

1. A reviewer comment (from mock-reviewer, draft-feedback or a real reviewer): find the passage and
   fix the point raised.
2. A PI instruction ("move the safety paragraph into the management plan").
3. A targeted rewrite ("cut this paragraph by two sentences, keep the central question").
4. A fact or term change: change `proposal/canonical.yaml` first, then every mention.

If the request is ambiguous, ask one question in the thread; in an unattended run, make the
smallest reasonable edit and state the assumption in the pull request.

## Rules

1. **Edit in place.** The files under `proposal/` are the only copy: no `-v2` or `-clean` files. The
   PI reviews the diff in the pull request.
2. **Touch only what was asked.** Note any other problem in the report; do not fix it silently.
3. **Numbers come from `canonical.yaml`.** Change a number there first (with its source and, if a
   decision changed, a `DEC-nnn` line), then grep for every mention, then run
   `python .claude/skills/proposal-consistency-check/scripts/check_consistency.py` until it exits 0.
4. **Invent nothing:** no data, results, quotes, user groups, team experience or citations. If a
   comment needs a number or a reference that does not exist yet, say so and name where it would
   come from (a POC test, a quote, a requirement).
5. **Keep the claims honest:** the instrument is proposed ("we will develop"). Renders and
   simulations are labeled as such. A price is a quote only if the BOM line says `quote` with a
   `quote_ref`. Autonomy is described concretely: what the software decides, what a person approves.
6. **Keep what NSF requires** (see [`nsf-27-500.md`](../proposal-consistency-check/nsf-27-500.md)):
   the `MRI Development:` title prefix; the `Instrument Location:` line; the required Project
   Description parts; "Broader Impacts" as a heading on its own line; no URLs in the Project
   Description; no cost-sharing language; commercial impact described only as potential impact; a
   Project Summary with overview, intellectual merit and broader impacts. Move these if asked, never
   drop them.
7. **Format** (PAPPG 24-1; check whether NSF's new Guidance on Financial Assistance is in effect on
   the due date): Arial, Courier New or Palatino Linotype at 10 pt or larger, or Times New Roman or
   Computer Modern at 11 pt or larger; at most six lines per inch; margins of at least one inch with
   nothing in them; letter paper; no page numbers. Project Description at most 15 pages including at
   most 5 for Results of Prior NSF Support; Project Summary one page; budget justification at most 5
   pages; data management and sharing plan at most 2.
8. **US spelling and plain words:** color, aluminum, center, fiber, meter, vapor, modeling,
   characterize, optimize, analyze. The consistency check flags common British spellings.
9. **Cringe pass:** `cringe-filter lint --context proposal <files>` on every file touched (it is
   installed with `pip install cringe-filter`). Fix what it flags, or say in the report why a flagged
   phrase stays. `--against <old file>` reports only what the edit added.
10. **Generative AI:** NSF encourages proposers to say in the Project Description whether and how
    generative AI was used to prepare the proposal, and holds them responsible for its accuracy. Keep
    the statement Rob and Sterling approve; do not write or change it on your own.
11. **Public repo:** no emails, phone numbers or personal details, no prices from quotes marked
    confidential, no unpublished results from Rob's group, no student information. Use roles for
    anyone not already named in the repo.

## Never

Submit or upload anything to Research.gov, route the proposal through BYU, sign or request
signatures, or contact anyone. Letters the proposal needs (the operations and maintenance
commitment, partner letters, vendor quotes) are drafted under `outreach/` for Sterling to send; say
they are ready.

## Steps

1. Read the request and the passage, with enough context to see every place the change reaches.
2. List every affected site first if the change cascades (a number, a renamed section, a moved
   figure).
3. Apply the edit; update cross-references and figure numbers.
4. Check: `check_consistency.py` exits 0; `cringe-filter lint --context proposal` on touched files;
   if the proposal has a PDF build, rebuild it and report the Project Description page count,
   otherwise report its word count and say the PDF still decides.
5. Commit on the branch with a message that names the request; the PI approves through the pull
   request.

## Report

```markdown
### Revision applied
**Request:** <one line>
**Where:** proposal/<file>, lines <a>-<b>, section <name>
**Change:** before -> after (one bullet per site); side effects (canonical.yaml, cross-references)
**Checks:** consistency check exit 0; cringe-filter: <n> findings, <fixed or kept, why>; pages or words
**Follow-ups:** anything noticed but not changed
```

## Sources

- DAL's `proposal-editor` skill and agent,
  [SKILL.md](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/f0b86da/.github/skills/proposal-editor/SKILL.md)
  and [agent file](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/f0b86da/.github/agents/proposal-editor.agent.md)
  at digital-alloy-lab@f0b86da (MIT, see [`../NOTICE.md`](../NOTICE.md)): one source file, minimal
  edits, list every site before changing a number, no invented data or citations, no silent extra
  fixes, a short report. Adapted to an NSF MRI proposal in Markdown or LaTeX, with numbers held in
  `canonical.yaml`, the cringe-filter pass and the repo's no-contact and public-repo rules.
- [sgbaird/cringe-filter](https://github.com/sgbaird/cringe-filter) (version 0.2.0 on the runner,
  `--context proposal`).
- NSF 27-500, PAPPG 24-1 and NSF's generative AI notice, summarized in
  [`nsf-27-500.md`](../proposal-consistency-check/nsf-27-500.md).
