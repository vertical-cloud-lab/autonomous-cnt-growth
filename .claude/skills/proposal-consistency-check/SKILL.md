---
name: proposal-consistency-check
description: Check the NSF MRI proposal text against proposal/canonical.yaml (the one place each number, date, spec and the title are stated) and against bom/bom.csv with check_consistency.py. It catches tagged and phrase-matched values that drifted, budget lines that do not add up, a parts total outside the BOM range, record ids that do not exist, broken NSF 27-500 rules (title prefix, budget range, duration, Instrument Location line, required Project Description parts), contact details, British spelling and leftover placeholders. A second script, check_memo_quotes.py, checks every quote of the FY 2028 national R&D priorities memo (M-26-16) against the memo's text on the cited page and warns on claims the project does not deliver (overreach). Use after any edit that touches a number or spec, after the BOM or a requirement changes, before every draft-feedback or mock-reviewer pass, and before the internal routing deadline. Exit 1 means something to fix.
---

# Proposal consistency check

A proposal states the same budget, temperature and deadline in many places, and they drift. DAL's
Genesis proposal kept its canonical numbers as constants in the checker script and again in three
agent files, and those files disagree on the BYU share of the budget. Here every fact lives once,
in `proposal/canonical.yaml`; the script and the other proposal skills read it from there.

The NSF rules they rely on are summarized, with sources, in [`nsf-27-500.md`](nsf-27-500.md).

## Set up (once)

1. Copy [`templates/canonical.yaml`](templates/canonical.yaml) to `proposal/canonical.yaml`.
2. Fill in a value only when it is settled, and give it a `source`: a record id (`SQ-01` in
   `requirements/questions.yaml`, `REQ-012` in `requirements/requirements.yaml`, `RISK-003` in
   `requirements/risks.csv`, `DEC-004` in `decisions/decisions.csv`, `POC-002` in `poc/`), a file at a
   7-character commit (`bom/summary.md at abc1234`), or the solicitation. Leave the rest `TBD`.
3. Tag each number that matters, right after it: `$1,250,000<!-- canonical: budget.total_usd -->` in
   Markdown (invisible when rendered), or `\$1,250,000 % canonical: budget.total_usd` at the end of a
   LaTeX line. Untagged mentions are still caught when they follow one of the fact's `near` phrases
   ("the total project cost is $1.3 million").
4. Link the parts-and-materials line to the BOM (`bom: all`, or a list of BOM id letters such as
   `[G, C, M, S, R, E, F]`) and the total to its lines (`sum_of`).

## Run

```bash
python .claude/skills/proposal-consistency-check/scripts/check_consistency.py
python .claude/skills/proposal-consistency-check/scripts/check_consistency.py --md proposal/reviews/<YYYY-MM-DD>-consistency.md
python .claude/skills/proposal-consistency-check/scripts/check_consistency.py --final   # before routing
```

Run from the repo root. It needs only the standard library: PyYAML if installed, otherwise a
built-in parser for the template's YAML subset (so keep `canonical.yaml` in block style, without
`{...}` mappings). Exit 0 means no errors, 1 means fix something, 2 means `canonical.yaml` is missing
or unreadable. `--strict` makes warnings fail too.

## What it checks

| Check | Level |
|---|---|
| A tagged value, or the first value after a `near` phrase in the same sentence, differs from `canonical.yaml`. A rounded mention ("$1.25 million") passes when the canonical value rounds to it | error |
| A tag names a fact that is not in `canonical.yaml` | error |
| A `sum_of` does not add up (the budget lines against the total) | error |
| A fact with `bom:` is outside the low-high total of `bom/bom.csv` (same rules as `bom_check.py`: dropped lines and qty 0 left out) | error; unpriced lines are a warning |
| A cited `SQ`, `REQ`, `RISK`, `DEC` or `POC` id does not exist | error |
| NSF 27-500: title prefix (`MRI Development:`), total between $100,000 and $4 million, at most 60 months for development, an `Instrument Location:` line that matches, headings for Research Activities, Description of Instrument and Needs, Instrument Management Plan and Broader Impacts | error |
| Emails or phone numbers anywhere in `proposal/` (public repo) | error |
| A settled fact with no source; URLs in the Project Description; cost-sharing, commercialization-path or support-letter wording; British spelling; a `terms` variant; over $1.4 million with no external-user plan; a Project Summary without Overview, Intellectual Merit and Broader Impacts parts | warning |
| Placeholders (TBD, TODO, XX) and unsettled facts; the Project Description's word count | info; errors with `--final` |

`proposal/reviews/` is skipped, so a review that quotes an old number is not a mismatch. A line
containing `canonical: ignore` is skipped (a deliberately quoted old figure, say).

Tested on 2026-12-09 with a fixture that planted ten problems: a wrong total, a wrong temperature
after a `near` phrase, a shortened title, an unknown tag, a missing requirement id, an email, a
British spelling, cost-sharing wording, a URL and an unpriced BOM line. All ten were reported with
exit code 1, and exit code 0 after the fixes. The two YAML parsers gave identical reports.

## Memo quotes and overreach: `check_memo_quotes.py`

NSF 27-500 ties MRI to the FY 2028 R&D priorities memo (OSTP/OMB M-26-16), so the proposal will
quote it. [`proposal/national-priorities.md`](../../../proposal/national-priorities.md) maps the memo
to this instrument; this script keeps the quotes honest.

```bash
python .claude/skills/proposal-consistency-check/scripts/check_memo_quotes.py            # whole repo
python .claude/skills/proposal-consistency-check/scripts/check_memo_quotes.py proposal/   # one folder
```

1. **Quotes.** A quote is checked when a memo page citation sits next to it: `"..." (M-26-16, p. 6)`,
   `M-26-16, p. 6: "..."`, or `(M-26-16, pp. 6-7)`. A file that starts with
   `<!-- memo-quotes: M-26-16 -->` may use a bare `(p. 6)`. Ellipses and `[bracketed edits]` split a
   quote into fragments that must appear in order. Matching ignores case, quote style, line breaks,
   blockquote markers and hyphens split across lines. **Error:** not in the memo as quoted, or on a
   different page than cited. **Warning:** runs onto the next page but cites one.
2. **Overreach** (warnings, proposal text only, not `national-priorities.md`): "foundation model",
   "user facility", "industrial scale", a Genesis Mission "partner", "platform" or "award",
   "domestic supply chain", "fully autonomous", a commercialization "path", "cost share",
   "manufacturing institute" or "pilot line", "large-scale experiment" and "mid-scale". Each points
   to its item in section 4 of `national-priorities.md`. Put `overreach: ok` on a line that uses one
   correctly (inside a quote, say).
3. It reads the memo from `reference/policy/2026-07-21-m-26-16-fy2028-rd-priorities.txt` (text by
   page, generated from the PDF; page 1 is a scan, so quote page 1 from the PDF). Standard library
   only. Exit 1 on any error; `--strict` makes warnings fail too. `check_all.py` runs it.

Tested on 2026-12-09 with a fixture of nine quotes and one overreach line: a wrong page and a changed
word were errors, a quote running onto the next page was a warning, the six correct quotes (straight
and curly quotes, a bracketed edit, a split hyphen, `pp.`, the citation-first form) passed, and three
overreach phrases were warned. On its first real run it caught a quote in `national-priorities.md`
cited to p. 9 that is on p. 10.

## What it cannot check

Whether a claim is true, whether the central question is answered, figures, citations, the page
count of the compiled PDF, and anything stated only once. For the memo: whether a correct quote is
used in its context and backed by evidence (draft-feedback and mock-reviewer check that). Those belong to draft-feedback and
mock-reviewer.

## When a check fails

1. Decide which is right, the text or `canonical.yaml`. If the fact changed, record why (a `DEC-nnn`
   line, provenance skill), change `canonical.yaml` first, then every mention.
2. Never change a number in the text alone to quiet the check.
3. A BOM-range error means the budget and `bom/bom.csv` disagree: rerun `bom_check.py`
   (bom-and-sourcing skill), regenerate `bom/summary.md`, and cite its commit in the `source`.
4. Rerun until it exits 0, and put the command and its summary line in the pull request.

## Keep the rules current

The NSF 27-500 constants sit at the top of the script with the date they were read. When an
amendment, a new solicitation or a new NSF guide changes them, update the constants,
[`nsf-27-500.md`](nsf-27-500.md), the template and this page in one pull request, with the source.

## Sources

- DAL's `proposal-consistency-check` skill, its `check_consistency.py` and the
  `proposal-consistency-checker` agent,
  [digital-alloy-lab@f0b86da](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/f0b86da/.github/skills/proposal-consistency-check)
  and [agent file](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/f0b86da/.github/agents/proposal-consistency-checker.agent.md)
  (MIT, see [`../NOTICE.md`](../NOTICE.md)): the idea of a scripted pass over numbers, terms,
  cross-references and funder rules, with severity levels. Rewritten so the facts live in a data
  file, the budget is checked against the BOM, and the rules carry their source and date.
- NSF 27-500 and PAPPG 24-1, summarized in [`nsf-27-500.md`](nsf-27-500.md).
- OSTP and OMB, M-26-16, July 21, 2026, with its source check, in
  [`reference/policy/`](../../../reference/policy/README.md).
