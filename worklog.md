# Work log

Newest at the top. One entry per working session or agent run. A work log entry records work and
working decisions; it is not an approval (approvals are quoted in `decisions/decisions.csv` and in
release notes).

## 2026-12-09: agent run, issue 11 ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48248704638))

- **Asked for:** [issue 11](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/11):
  work the FY 2028 R&D priorities memo (OSTP/OMB M-26-16), which Brian Jensen pointed out, into the
  instrument and the MRI proposal: source check, mapping, requirements, skills, notes for the issue 9
  children.
- **Changed:**
  - `reference/policy/`: README with the source check; the memo's text by page; NSF's Gold Standard
    Science page (snapshot) and implementation plan (PDF); the April 2025 Statement of NSF priorities
    (snapshot). Commit `1aab42f`.
  - `requirements/`: REQ-101 to REQ-107 and RISK-101 to RISK-103 from the memo and NSF 27-500;
    `questions.yaml` left empty for the science-case work. Commit `6d3aa99`.
  - `proposal/national-priorities.md`: the section-by-section mapping. Commit `2939b99`.
  - `.claude/skills/proposal-consistency-check/scripts/check_memo_quotes.py` (new) and its section in
    the skill; memo checks in mock-reviewer and draft-feedback; the science-case pointer in
    autonomous-prototyping; `check_all.py` runs the memo check; bom-and-sourcing gets an optional
    `origin` column (template, `bom_check.py` summary), the U.S.-made preference and interface
    questions (also in the vendor request template).
  - `outreach/mri-town-hall-questions.md`: draft questions for the NSF MRI town halls of December 9
    and 10 (not sent). `decisions/decisions.csv`: DEC-101, DEC-102. CLAUDE.md and README pointers.
- **Found:**
  - The MRI page links the memo once, as "national R&D priority areas", to
    `https://www.whitehouse.gov/wp-content/uploads/2026/07/White-House-Fiscal-Year-2028-RD-Priorities-Memorandum.pdf`.
    That file is byte-identical to Brian's copy (sha256 `27e3f16f...4de7a`); both extract to the same
    text with pypdf 7.3.1 and pdfminer.six 20260107.
  - NSF 27-500's Introduction names the memo: MRI "contributes to the national priority to Expand
    World-Class R&D Infrastructure for Broad Use ... in particular User Facilities for the S&T
    Ecosystem".
  - NSF writes "SI-enabled workflows" on both the page and the solicitation; probably "AI-enabled",
    not confirmed.
  - NSF 27-500 prohibits voluntary committed cost sharing, so the memo's cost-share practice (p. 13)
    does not carry over.
  - In NSF's usage, mid-scale implementation projects start at $4 million (Mid-scale RI-1, NSF
    24-598), the MRI ceiling, so the memo's "mid-scale instrumentation" sentence supports the case
    but the instrument should not be called mid-scale. CLAUDE.md's National priorities paragraph
    says the mid-scale passage describes the instrument; left as Sterling wrote it, with the caveat
    in the mapping.
  - The quote checker found one wrong page in the first draft of the mapping (a p. 10 quote cited as
    p. 9), now fixed.
  - An independent read of the mapping against the memo (a separate agent, no edits) found
    paraphrases read out of context and inconsistent ratings. Fixed: the p. 6 closed-loop wording
    belongs to user facilities and "large-scale experiments", so REQ-104 now cites "robotics,
    automated laboratories" (p. 6) and p. 5; the memo's question (why AI) overlaps with Rob's (why
    this instrument) without being the same; NSF 27-500 accepts no letters from potential users;
    User Facilities rated strong as NSF's frame; REQ-102 uses community standard formats where they
    exist; REQ-103 and REQ-106 narrowed to commodity devices and to the parts the control code
    commands; REQ-104 states its substrate-loading assumption; four missing fits added (operating
    costs, new datasets, surface and interface chemistry, user fees) and the p. 7 cost-share
    qualifier.
- **Decided (working):** quote style `"..." (p. N)` with a `memo-quotes` marker so quotes are
  machine-checked; page 1 of the memo is a scan with OCR errors, so it is not quoted; the draft
  sentences use "we" and no semicolons after the cringe-filter score flagged them (lint 0 findings,
  score -10.8 log-odds in the proposal context).
- **Unsure / blocked:**
  - Every number in REQ-101 to REQ-107 is agent-proposed (Rob and Sterling set them).
  - The candidate reasons why the science needs a closed loop (mapping, section 3.1) are unchecked
    against the literature; the science-case child does that.
  - Whether infiltrated forests are in scope, who counts as early-career, licenses for the release.
  - The issue 9 children have not been posted yet; their notes are in section 7 of the mapping.
- **Next:** Rob and Sterling read sections 1, 4 and 8 of the mapping and set the numbers; decide on
  the town hall questions; the integration pass applies section 7 to the children's outputs.
- **Time:** agent about 0.6 h (source check, mapping, requirements, skills); person hands-on 0 h.
