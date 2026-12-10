# Work log

Newest at the top. One entry per working session or agent run. A work log entry records work and
working decisions; it is not an approval (approvals are quoted in `decisions/decisions.csv` and in
release notes).

## 2026-12-10: agent run, fidelity task 3 of 11, growth frame, controls and services ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48443813268))

- **Asked for:** Sterling's comment on PR 38: make the `growth: frame`, `growth: controls` and `growth: services`
  BOM lines faithful (exact McMaster, AutomationDirect and DigiKey parts, drawn plates with real hole patterns,
  real joints), with library parts, a fidelity comparison, a passing assembly replay and an unlisted clip.
- **Frame:** `design/growth/cad/groups/frame.py` builds the bench from `cad/library/mcmaster-carr/` parts
  (5537T902 rails cut in McMaster's 2.5 mm steps, 5537T536 brackets with their screws and drop-in nuts, 5537T67
  end-feed T-nuts, 5537T983 leveling mounts in tapped leg ends, 92095A M6 and M8 button heads). Deck and shelf
  are two plates each (McMaster's largest stocked 6061 plate is 24 x 48 in.) with the seam on a doubled cross
  rail; riser platform from the deck offcut on four tapped rail posts, which now step clear of the top-ring
  rails and the enclosure (the furnace moved 42 mm with fidelity task 1). Checks: screw reach in every slot
  joint (window 5.0 to 8.5 mm), thread engagement in every tapped joint, no overlap inside the compounds, cut
  steps.
- **Controls:** `groups/controls.py` hangs a Saginaw SCE-16H1208LP (AutomationDirect) on two 675 mm rails
  between the back legs (M6 x 12 with 91116A150 oversized washers into T-nuts), SCE-16P12 subpanel, three DIN
  rows (4 WEG CWBS12-33-30C03; Eaton FAZ-C20/C6 and Mean Well HDR-150-24; 16 DN-T12-A, end cover, 2 DN-G10),
  two Omron E5CC in door cutouts, TDK-Lambda Z20-10-U (DigiKey 285-2199-ND) and LabJack T7 on the shelf.
  Contactor, breakers, ground block and end cover are side outlines measured on the makers' STEP files
  (AutomationDirect downloads, not committed); DN-T12-A and DN-EB35 reuse the safety run's models.
- **Working decisions (agent-proposed, for Sterling):** enclosure center x = -830 mm (left bay, clear of the
  riser screws); step 3 lowers the pump, heater supply and DAQ before the deck goes on (it used to slide the
  pump in over the shelf screw heads); CWBS12 drawn to its STEP (137.45 mm deep) rather than the PDF drawing
  (101.2 mm).
- **BOM:** G60 to G61c, G70 to G73 and G80 to G85 rewritten with exact part numbers, links, prices and lead
  times; X2 shop work listed (26 h). 92095A190 (M4 x 10 for the T7) confirmed on McMaster's page after a throttled
  first try ($9.44 per 100). Mean Well's HDR-150 STEP (plain download) now gives the 24 V supply's outline.
- **Checks:** model.py 16 pass; exact pairwise interference over all 79 growth parts: none; bom_check: no
  errors; check_assembly structure, BOM quantities and CAD replay: 0 failures (replay 2 min 52 s with the new
  bounding-box prefilter in check_assembly.py, over 25 min without).
- **Outputs:** `design/growth/cad/out/fidelity_frame_controls.md`, a render.png per library part,
  turntable clip [I9pqTwAadwE](https://www.youtube.com/watch?v=I9pqTwAadwE) (unlisted).

## 2026-12-09: agent run, issue 9 integration ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48380935322))

- **Asked for:** Sterling's comment on [issue 9](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/9):
  merge the kickoff's children into one integration branch, make the subsystems consistent, one
  rolled-up BOM with cost per driving question and the MRI budget against NSF 27-500, `check_all.py`
  clean, an animated assembly from the CAD (unlisted on YouTube), and an overview. PR 37 (license and
  Zenodo) left alone; the child PRs are not closed or edited.
- **Merged** into `claude/integrate-kickoff` from `main` (50749e7), in this order: PR 15 (national
  priorities), PR 36 (science case), PR 30 (solicitation and timeline), PR 31 (growth), PR 35
  (in-situ), PR 29 (mechanical), PR 27 (robotics), PR 32 (control), PR 33 (simulation), PR 28
  (vendors), PR 34 (safety and facility). One textual conflict: `requirements/questions.yaml`, where
  PR 15 left the file empty for the science case; PR 36's version kept.
- **Records consolidated** (DEC-951 to DEC-954): each child's questions, requirements, risks and
  decisions moved into the shared files under `requirements/` and `decisions/`, and the per-folder
  copies deleted. Id map: `REQ-IS-0n` to `REQ-40n`, `RISK-IS-0n` to `RISK-40n`, `DEC-IS-00n` to
  `DEC-40n`, `DEC-SIM-00n` to `DEC-60n`; RISK-803 and RISK-804 classed `other` (trace_check's hazard
  classes). Subsystem questions SQ-31 and up now say which driving question (SQ-01 to SQ-08) they
  refine, and 71 requirement traces gained their driving questions.
- **BOM:** the six subsystem BOMs stay as sources; `bom/rollup.py` writes `bom/bom.csv` and
  `bom/cost.md` and checks both (`--check`). Parts counted twice now have one owner (SF7, SF9,
  E801 to E804 and C23 at qty 0 with a pointer; G85 is four contactors, two in series per heater).
  Baseline parts $214,417 to $354,794; MRI request $0.69M to $1.02M baseline and $0.70M to $1.06M for
  the science case, with placeholder personnel rates (`bom/budget.yaml`, DEC-955).
- **Interfaces:** `design/integrated/check_interfaces.py` (14 scripted checks, run by `check_all.py`)
  and `docs/interfaces.md` (18 items): 3 pass, 2 fixed (the hard-wired chain's parts, the growth
  module's two 120 V circuits in REQ-932, RISK-914 and `facility/requirements.md`), 13 open, IF-17 new
  from the animation's motion check (the robot's top-down place at the at-line station hits the parked
  punch, arm and z-stage).
- **Animation:** `design/integrated/animate_assembly.py` replays the robot's 1346 planned frames
  against the integrated cell at 1.5 mm and sweeps the camera train, post, riser and at-line station
  before drawing anything; the growth steps reuse `check_assembly.py`'s insertion directions. Frames
  0 to 967 are clear; the place at the mechanical station fails, so the path is animated up to the drive
  before it. Placements are DEC-956.
- **Outputs:** `design/integrated/out/assembly.mp4` (92.5 s, rendered at 8678b0a), `assembly.gif` and three
  stills, uploaded unlisted to the lab's YouTube channel (https://www.youtube.com/watch?v=hOU6FQiWI-M);
  `docs/overview.md` with 60 open questions for Rob and Brian (and 8 for BYU offices), each with its
  source line, de-duplicated from the subsystem documents.
- **Checks on the final tree:** `check_all.py` 36 of 36 pass (exit 0, 3 min 46 s); trace check 0 errors,
  2 warnings (SQ-72 and SQ-73 have no commercial check yet); interface check 3 pass, 11 known open, 0
  unexpected; memo quotes 74 checked in 95 files (now including `docs/`), 0 errors.
- **Other fixes:** `check_all.py` now runs every subsystem BOM and assembly replay, the roll-up check,
  the interface check and each task's own self-check; the robotics check needed `python-fcl` in the
  CAD venv; stale manifests (growth build images, in-situ analysis and CAD) regenerated; two DOIs added
  to `science/literature/bib.csv`.
- **Unsure / blocked:** every number added at integration is agent-proposed; the 13 open interfaces
  need decisions by the owners named in `docs/interfaces.md`; all eight driving questions are still
  `proposed` until Rob accepts them.
- **Next:** Rob and Brian answer the open questions in `docs/overview.md` section 8; one carrier format
  (IF-01) first, then the transfer into the cell (IF-02, IF-03) and the at-line place (IF-17).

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
