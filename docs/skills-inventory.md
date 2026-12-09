# Skills inventory: how the lab already builds hardware with agents

Written for issue 6 on 2026-12-09, from these commits:

| Repository | Commit read | Also read |
|---|---|---|
| [vertical-cloud-lab/byu-vcl](https://github.com/vertical-cloud-lab/byu-vcl/tree/4549479) | `4549479` (main, 2026-12-08) | PR 491 at `f0f6ca2`, PR 234 at `f910ed5`, PR 331 at `1be1fdd`, merged PRs 269 and 174 |
| [vertical-cloud-lab/digital-alloy-lab](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/f0b86da) (DAL) | `f0b86da` (main, 2026-12-07) | PR 266 at `811d3c6`, PR 303 at `ec97c78`, PR 312 at `8c6f035` |
| [kelvinchow23/minimal-qms-playbook](https://github.com/kelvinchow23/minimal-qms-playbook/tree/2a4288b) | `2a4288b` (2026-12-07) | |
| [kelvinchow23/minimal-qms-rulebook](https://github.com/kelvinchow23/minimal-qms-rulebook/tree/55d848d) | `55d848d` (2026-12-07, release QMS-rev-A) | |
| [kelvinchow23/minimal-qms-hello-pilot-lab-sensor-node](https://github.com/kelvinchow23/minimal-qms-hello-pilot-lab-sensor-node/tree/cd3f36c) | `cd3f36c` (2026-12-07) | releases LSN-A-0001-revA and revB |

How to read the tables: **Reuse** is *yes* (take it as it is), *adapt* (take the idea and rewrite it
for CNT growth) or *no*. **Taken by** names the skill in [`.claude/skills/`](../.claude/skills/) that
carries it. **Out of date** says what no longer matches the repository it lives in, and why.

**In short.** Neither lab repository has a hardware skill on `main`. The fullest record of
agent-designed hardware is DAL's desktop LPBF machine (PR 266: open, 1,917 files, nothing built). The
only agent-designed device that was built and run is byu-vcl's vial stirrer (PR 269). The reusable
tooling sits on open branches: byu-vcl PRs 491 and 234, DAL PRs 312 and 303. Kelvin Chow's minimalQMS
supplies what the lab repositories lack: a process (gates, requirements, risks, decisions, releases),
skills for assembly instructions and design for X, and a pilot taken all the way to a release.

## 1. byu-vcl

### 1.1 Hardware generated end to end

| Item | What it is | Reuse | Taken by | Out of date |
|---|---|---|---|---|
| [`hardware/vial-stirrer-cubxl/`](https://github.com/vertical-cloud-lab/byu-vcl/tree/4549479/hardware/vial-stirrer-cubxl) ([PR 269](https://github.com/vertical-cloud-lab/byu-vcl/pull/269), merged at `a88bce8`) | The one complete loop on `main`: Edison survey, Onshape FeatureScript, STEP and STL, BOM, build guide, assembly video, six print records, MuJoCo and magpylib analysis, bench fixes from 62 human comments | adapt: the folder layout and the order of work | autonomous-prototyping, cad-and-visualization | README and BOM still say "designed, not built", though the README reports spins on 2026-11-03 to 11-05; three documents call the compact holder "STL only", though its STEP was added on 11-05 |
| [`BUILD.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/hardware/vial-stirrer-cubxl/BUILD.md) | "Measure first", **Check** steps, a troubleshooting table, "What to report back" | yes | assembly-instructions, proof-of-concept-tests | status line, as above |
| [`BOM.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/hardware/vial-stirrer-cubxl/BOM.md) | Buy, print and in-lab tables with dated prices | adapt: add part numbers and lead times | bom-and-sourcing | status line, as above |
| [`build_onshape.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/hardware/vial-stirrer-cubxl/build_onshape.py), [`onshape/vial_stirrer.fs`](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/hardware/vial-stirrer-cubxl/onshape/vial_stirrer.fs), [`onshape/import_steps.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/hardware/vial-stirrer-cubxl/onshape/import_steps.py) | FeatureScript is the source. The script renders, exports STL and STEP, and imports STEP into lab-owned documents (7 documents in 24 API calls on 2026-11-05) | adapt: needs Onshape keys this repo does not have | cad-and-visualization (hand-off to byu-vcl) | |
| [`compact/build_compact.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/hardware/vial-stirrer-cubxl/compact/build_compact.py) | CadQuery port of the FeatureScript, checked against the Onshape volumes | yes | cad-and-visualization | |
| [`assembly_video.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/hardware/vial-stirrer-cubxl/assembly_video.py) | PyVista, one part per step, MP4, GIF and contact sheet | yes | cad-and-visualization, assembly-instructions | cites `docs/assembly-instruction-videos.md`, which exists only on PR 234's branch |
| [`analysis/`](https://github.com/vertical-cloud-lab/byu-vcl/tree/4549479/hardware/vial-stirrer-cubxl/analysis), [`wiring_diagram.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/hardware/vial-stirrer-cubxl/wiring_diagram.py) | MuJoCo rotor sweep, magpylib calibrated on one observation, each with a committed `_output.txt`; a wiring diagram that refuses to draw unless its netlist checks pass | yes (the pattern) | simulation, instrument-control | |
| [`print/`](https://github.com/vertical-cloud-lab/byu-vcl/tree/4549479/hardware/vial-stirrer-cubxl/print) | A `print.json` per print: request, approver, commit, file MD5s, slicer changes | yes (the pattern) | provenance | |
| [`modules/electromagnetic-capper/`](https://github.com/vertical-cloud-lab/byu-vcl/tree/4549479/modules/electromagnetic-capper) ([PR 174](https://github.com/vertical-cloud-lab/byu-vcl/pull/174), `9d551b9`) | A module replicated from a paper: licenses, GPL CAD, a BOM with part numbers; the physical build was filmed | adapt | bom-and-sourcing, provenance | |
| [`modules/miniature-powder-doser/`](https://github.com/vertical-cloud-lab/byu-vcl/tree/4549479/modules/miniature-powder-doser) | Concept renders and video from another repository's build123d STEP | adapt | cad-and-visualization | |

### 1.2 Tooling, skills and documents

| Item | What it is | Reuse | Taken by | Out of date |
|---|---|---|---|---|
| [PR 491](https://github.com/vertical-cloud-lab/byu-vcl/pull/491) (open, [`f0f6ca2`](https://github.com/vertical-cloud-lab/byu-vcl/tree/f0f6ca2/.claude/skills)): skills `cad-renders`, `visual-requests`, `vertical-lab-design` | Render recipe (PyVista off-screen under Xvfb, PIL text, GIFs under 5 MB), how to ask for a visual, examples of what went wrong | yes: the nearest thing to this issue's goal | cad-and-visualization | not merged |
| [PR 234](https://github.com/vertical-cloud-lab/byu-vcl/pull/234) (open, [`f910ed5`](https://github.com/vertical-cloud-lab/byu-vcl/tree/f910ed5/ot2-overhead-camera/lid-mount)): OT-2 lid camera mount | CadQuery model with pairwise interference checks that exit non-zero; gmsh and CalculiX FEA; a drill template; Onshape REST and browser scripts; McMaster STEP fetched through a Pi with SHA-256 ([`parts.json`](https://github.com/vertical-cloud-lab/byu-vcl/blob/f910ed5/ot2-overhead-camera/lid-mount/hardware/mcmaster/parts.json)); the Bambu Studio runbook; [`docs/assembly-instruction-videos.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/f910ed5/docs/assembly-instruction-videos.md) | yes | cad-and-visualization, simulation, bom-and-sourcing | not merged, yet `main`'s CLAUDE.md and `assembly_video.py` point at files on it |
| [PR 331](https://github.com/vertical-cloud-lab/byu-vcl/pull/331) (merged into PR 318's branch; [`vertical-lab/procurement/` at `1be1fdd`](https://github.com/vertical-cloud-lab/byu-vcl/tree/1be1fdd/vertical-lab/procurement)) | Per-vendor specifications, open questions and quote-request drafts; `headed_chromium.py` for sites that block headless browsers | adapt: drop the contact columns, since this repo is public | bom-and-sourcing (`templates/vendor-request.md`) | not on `main` |
| [`docs/digital-pipette-300ul-bom-build.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/docs/digital-pipette-300ul-bom-build.md), [`docs/findus-p200-bom-build.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/docs/findus-p200-bom-build.md) | Desk-research BOMs and build notes | no: approximate costs, no part numbers | | |
| [`docs/lab-supplies.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/docs/lab-supplies.md) | One ME purchase request per vendor, with receipts | adapt | bom-and-sourcing | |
| [`docs/pipette-selection-cubxl.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/docs/pipette-selection-cubxl.md) | Requirements, then options, then an Edison cross-check (which caught an mL-for-µL error) | adapt | requirements-and-risks | |
| [`hardware/dummy-pipette-p20/`](https://github.com/vertical-cloud-lab/byu-vcl/tree/4549479/hardware/dummy-pipette-p20) | Keyless mirror of an Onshape document | adapt | cad-and-visualization | says to add Onshape keys, which now exist |
| [`bambu/studio/setup_runner.sh`](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/bambu/studio/setup_runner.sh), [`.github/workflows/claude-print.yml`](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/.github/workflows/claude-print.yml) | Bambu Studio on a runner (about 100 s cold); the approval-gated print workflow | adapt only if printing: this project's prints go through byu-vcl | cad-and-visualization (hand-off) | the print workflow does not call the setup script (PR 317 open) |
| [`docs/vertical-lab/static/SOURCES.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/docs/vertical-lab/static/SOURCES.md), `make_media.py` | Every media file made from a pinned commit and tagged Real, Render or Simulation | yes | provenance, cad-and-visualization | |
| [`hpc/byu_rc/README.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/hpc/byu_rc/README.md), `orc.sh` | BYU supercomputer helper: CPU job array, GPU job, polling, fetching results | yes, by hand-off: this repo has no ORC job | simulation | |
| [Risk assessment matrix](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/byu-engineering-safety-and-health-risk-assessment-matrix-v2.pdf), [hazard checklist](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/byu-engineering-safety-and-health-hazard-checklist.pdf), [SOP template](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/byu-engineering-sop-template.md), [lab safety plan](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/byu-engineering-lab-safety-plan-chemical-hygiene-plan-2024.pdf) | BYU College of Engineering safety forms | yes: link them, do not copy them | design-for-x, requirements-and-risks, proof-of-concept-tests | |
| [`.claude/skills/higgsfield/`](https://github.com/vertical-cloud-lab/byu-vcl/tree/4549479/.claude/skills/higgsfield) | Higgsfield video generation through a Pi browser | no | | the subscription was cancelled (issue 6), but the skill and its secrets are still listed in CLAUDE.md and `claude.yml` |

### 1.3 Instructions in byu-vcl's CLAUDE.md

| Section | Reuse | Where it goes here |
|---|---|---|
| [Coding Agent](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/CLAUDE.md?plain=1#L1-L7): `PIP_TIMEOUT=600` and `PIP_RETRIES=2`, images and file links with 7-character hashes, never print secrets, US spelling in commits, captions and on-screen text too | yes | this repo's CLAUDE.md |
| [Edison](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/CLAUDE.md?plain=1#L69-L101): wait inside one blocking Python call, never with shell `sleep`, the Monitor tool or a background job | yes | this repo's CLAUDE.md |
| [Tailscale and the Pis](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/CLAUDE.md?plain=1#L103-L146) | no: no tailnet access here. The vendor-lookup lessons carry over | bom-and-sourcing |
| [Onshape](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/CLAUDE.md?plain=1#L735-L835): REST API first, browser through a Pi tunnel, sign out every time | by hand-off | cad-and-visualization |
| [BYU supercomputer (ORC)](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/CLAUDE.md?plain=1#L836-L873) | by hand-off | simulation |
| [Printing](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/CLAUDE.md?plain=1#L559-L647) through the approval-gated print job | by hand-off | cad-and-visualization |

### 1.4 Lessons from the record that the skills carry

- **Vendor pages.** DigiKey and Mouser block even the lab's Pi; Amazon blocks runners; plain `curl` to
  McMaster's CAD returns 403, and headless Chromium on a Pi over CDP got the STEP. Hitachi, KLA and
  Instron opened only in headed Chromium. Listings leave out what a fit depends on (a washer's
  thickness), so BUILD.md gained "Measure first"; a part drawn from a datasheet envelope did not fit
  (a 1.4 mm board that was 2.0 mm). Use the maker's STEP, and treat a margin smaller than the input
  uncertainty as a failure ([PR 491 `examples.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/f0f6ca2/.claude/skills/cad-renders/examples.md)).
  Stock drifts ("Only 4 left"), so keep a second source. (bom-and-sourcing)
- **Fits do not carry over.** A 0.05 mm press fit picked by a printed sweep did not carry to another
  part's pockets ([issue 354](https://github.com/vertical-cloud-lab/byu-vcl/issues/354)). (proof-of-concept-tests)
- **Calibrated models fix real faults.** The stirrer's fan stalled with a vial in place; a MuJoCo sweep,
  magpylib calibrated on one observation and a 4.6 mm spacer fixed it. (simulation)
- **Visuals.** Stick figures were rejected. Name the medium and link exemplars, draw no people, bring
  in cutaways only when the step goes inside. (cad-and-visualization)
- **Code CAD keeps the reasoning; GUI CAD loses it** ([issue 187](https://github.com/vertical-cloud-lab/byu-vcl/issues/187)). (cad-and-visualization, provenance)
- **Runs.** Renders started in the background were lost, and the one-hour token expired mid-run.

## 2. digital-alloy-lab (DAL)

### 2.1 On `main` (`f0b86da`)

| Item | What it is | Reuse | Taken by | Out of date |
|---|---|---|---|---|
| [CLAUDE.md, "This repository is public"](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/f0b86da/CLAUDE.md?plain=1#L1-L20) | What never to commit (per-person pay, signed letters, partner staff names, partner quotes and rates, private share links, publisher PDFs); private files go in a git-ignored `private/` folder | yes | this repo's CLAUDE.md, bom-and-sourcing | |
| [Spelling](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/f0b86da/CLAUDE.md?plain=1#L22-L24) | US spelling everywhere, quotations and identifiers left alone | yes | this repo's CLAUDE.md | the same file writes "modelling" ([line 436](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/f0b86da/CLAUDE.md?plain=1#L436)) |
| [Edison](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/f0b86da/CLAUDE.md?plain=1#L26-L57) | The blocking-Python wait, with the reason (shell `sleep` is blocked, Monitor dies with the runner) | yes | this repo's CLAUDE.md | [`AGENTS.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/f0b86da/AGENTS.md) says a task takes "up until 10 minutes" |
| [LaTeX proposal build](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/f0b86da/CLAUDE.md?plain=1#L59-L68) | One source file; `make draft`, `clean-pdf`, `final` set by build toggles, never by hand | adapt | proposal-editor | written for the Genesis Mission proposal |
| [Token expiry, opening a new PR](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/f0b86da/CLAUDE.md?plain=1#L70-L118) | Re-mint the token; push new `claude/*` branches | already here | | |
| [Atomizer Pis over Tailscale](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/f0b86da/CLAUDE.md?plain=1#L323-L383) | Inspect read-only first; `sudo -S -k`; record every change made on a Pi in the repo; never print hostnames or addresses | adapt (the lessons) | instrument-control | |
| [Onshape through the browser](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/f0b86da/CLAUDE.md?plain=1#L385-L449), [ORC](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/f0b86da/CLAUDE.md?plain=1#L451-L480) | Browser export route; ORC partitions (`m8`, `m12` with `zen3`, `m13l` L40S), no QOS, no Docker | by hand-off | cad-and-visualization, simulation | |
| Printing, agent-staging, CubOS, YouTube sections | Credentials and procedures for other lab systems | no | | |
| [`.github/skills/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/f0b86da/.github/skills) with [`.github/agents/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/f0b86da/.github/agents) (last changed `8477dee`, 2026-10-15) | Four proposal skills: `draft-feedback` (three supportive colleagues, who list placeholders as known open items), `mock-reviewer` (three reviewers and a program officer), `proposal-consistency-check` (a 589-line script), `proposal-editor` (surgical edits that keep page count and citations) | adapt | draft-feedback, mock-reviewer, proposal-consistency-check, proposal-editor | written for the FLAIME Genesis Mission (DOE) proposal: file paths, personas and budget patterns are hard-wired ([`check_consistency.py` lines 25-27](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/f0b86da/.github/skills/proposal-consistency-check/check_consistency.py#L25-L27)); kept in Copilot's `.github/skills/`, which Claude Code does not load |
| [`THIRD_PARTY_ASSETS.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/f0b86da/THIRD_PARTY_ASSETS.md) | Source and terms of every file that is not the lab's own work | adapt | provenance | |

### 2.2 The LPBF design protocol ([PR 266](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266), open, `811d3c6`)

This repo's CLAUDE.md says to follow this protocol. It lives only on PR 266's branch, opened on
2026-11-13 for issue 260. PR 281 (monitoring) and PR 270 (used listings) were merged into that branch
on 2026-12-05, and PR 294 (a smaller fast-track machine) is stacked on it.

| Item | What it is | Reuse | Taken by | Out of date |
|---|---|---|---|---|
| [`README.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/811d3c6/desktop-lpbf/README.md) | Status block at the top, then one row per note; short answers; requirements; phased plan; BOM (section 6); open questions | adapt | autonomous-prototyping | British spellings against DAL's own rule ("aluminium" 21 times, "catalogue", "centre", "colour", "modelled") |
| [`bom.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/811d3c6/desktop-lpbf/bom.csv), [`bom_table.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/811d3c6/desktop-lpbf/bom_table.py) | 67 lines: id, subsystem, item, spec, candidate, alternative, qty, unit low and high, price basis, source, notes. The README's table is generated from it | adapt: this repo's BOM adds vendor, part number, link, lead time, status and quote columns to each line | bom-and-sourcing | the candidate column mixes part number, quote and prose; no lead time column |
| Price basis vocabulary ([README section 6](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/811d3c6/desktop-lpbf/README.md?plain=1#L543-L560)) | fetched, agent-sourced, estimate, quote; a range runs from the cheapest listed option to the premium one | yes | bom-and-sourcing | |
| [`mcmaster-parts.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/811d3c6/desktop-lpbf/mcmaster-parts.csv), [`fasteners.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/811d3c6/desktop-lpbf/fasteners.csv), [`options-vendors.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/811d3c6/desktop-lpbf/options-vendors.csv), [`vendor-lookups.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/811d3c6/desktop-lpbf/vendor-lookups.csv) | Each part number read off its own product page, with the fetch time | yes (the pattern) | bom-and-sourcing | the side lists agree with `bom.csv` only through a script; `vendor-lookups.csv` links Thorlabs family pages where each part's own page belongs |
| [`cad/cad-manifest.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/811d3c6/desktop-lpbf/cad/cad-manifest.csv), [`cad/fetch_cad.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/811d3c6/desktop-lpbf/cad/fetch_cad.py) | Vendor CAD listed with size and SHA-256, fetched again when needed, never committed | yes | cad-and-visualization | |
| [`completeness-audit.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/811d3c6/desktop-lpbf/completeness-audit.md), [`analysis/audit/bom_reconcile.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/811d3c6/desktop-lpbf/analysis/audit/bom_reconcile.py) | Every model part checked against the BOM: priced, generic, custom, missing, inconsistent | yes | bom-and-sourcing (`bom_check.py --model-parts`) | |
| [`robot-build/lead-times.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/811d3c6/desktop-lpbf/robot-build/lead-times.md), [`leadtime-lookups.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/811d3c6/desktop-lpbf/analysis/robotbuild_data/leadtime-lookups.csv) | 128 lead times, each with its URL and read time | adapt: the lead time belongs on each BOM line | bom-and-sourcing | its own header says its totals lag `bom.csv` |
| [`cost-scenarios.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/811d3c6/desktop-lpbf/cost-scenarios.md), [`cost/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/811d3c6/desktop-lpbf/cost) | New, used and cheaper-equivalent scenarios, compared at the design's spec | adapt | bom-and-sourcing | |
| [`quotes/ipg-ylr-500-u3-sm-ac.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/811d3c6/desktop-lpbf/quotes/ipg-ylr-500-u3-sm-ac.md) | A budgetary quote's record: model, price, lead time, open items | adapt: here a quoted price stays out of the public repo and the BOM says "on request" | bom-and-sourcing | see the upstream list |
| [`decisions.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/811d3c6/desktop-lpbf/decisions.md) | Every open decision in one list, with what waits on it and a suggested pick | yes | provenance, autonomous-prototyping | |
| [`analysis/interference.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/811d3c6/desktop-lpbf/analysis/interference.py), [`operations.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/811d3c6/desktop-lpbf/operations.md), [`analysis/rerun_all.sh`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/811d3c6/desktop-lpbf/analysis/rerun_all.sh) | Exact OpenCascade interference in every state and sweep; every hand and robot operation checked; everything re-run in sequence under memory caps | yes | cad-and-visualization, assembly-instructions | |
| [`safety.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/811d3c6/desktop-lpbf/safety.md) | Hazards (Class 4 laser, metal powder, argon), BYU safety programs by role, an SOP outline | adapt | design-for-x | covers inert gas only; no flammable gas |
| README section 4, [`requirements-later.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/811d3c6/desktop-lpbf/requirements-later.md) | Requirement, target, design response | adapt: no IDs, no link to a science question, no verification method | requirements-and-risks | |
| [`outsourcing.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/811d3c6/desktop-lpbf/outsourcing.md), [`outsourcing-quotes.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/811d3c6/desktop-lpbf/outsourcing-quotes.csv), [`machining.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/811d3c6/desktop-lpbf/machining.md), [`drawings/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/811d3c6/desktop-lpbf/drawings) | Make or buy, instant-quote screenshots, CAM hours per part, 163 drawing sheets | adapt | design-for-x, bom-and-sourcing | |
| [`notes/pain-points.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/811d3c6/desktop-lpbf/notes/pain-points.csv) | Pain points collected from conversations | adapt | requirements-and-risks | |

### 2.3 Open PRs that add skills

| Item | What it is | Reuse | Taken by | Out of date |
|---|---|---|---|---|
| [PR 303](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/303) ([`ec97c78`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/ec97c78/.claude/skills)) | Moves the Edison, Onshape browser, atomizer Pi, CubOS and YouTube procedures from CLAUDE.md into `.claude/skills/` (30.2k to 18.6k characters) and keeps every "never" and approval rule in CLAUDE.md | yes (the pattern) | this repo's CLAUDE.md layout | not merged since 2026-11-28 |
| [PR 312](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/312): [`machine-design-visuals`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/8c6f035/.claude/skills/machine-design-visuals) | The LPBF recipe: one `build()` that every analysis imports, interference sweeps, CalculiX, OpenFOAM, LIGGGHTS, MuJoCo and FCL operations, an [exhaustive interlock-logic check](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/8c6f035/.claude/skills/machine-design-visuals/interlock-check.md), [failure modes](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/8c6f035/.claude/skills/machine-design-visuals/failure-modes.md) (the runner was killed at 86 min without memory caps; the caps broke rendering after 4.5 h), [tools and versions](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/8c6f035/.claude/skills/machine-design-visuals/tools-and-versions.md) | yes | cad-and-visualization, simulation, instrument-control | not merged |
| PR 312: [`instrument-run-postmortem`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/8c6f035/.claude/skills/instrument-run-postmortem) | Why a run failed, from operator notes, video, the instrument's displays and earlier runs, with every claim tied to evidence | adapt later, for failed growth runs | not taken yet | |
| PR 312: [`agent-work-case-study`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/8c6f035/.claude/skills/agent-work-case-study), [`agent-session-video`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/8c6f035/.claude/skills/agent-session-video) | A case study as a flowchart with verbatim quotes; a short video of one session | adapt later, for proposal figures | not taken yet | |
| [PR 302](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/302), [PR 331](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/331) (collection cup) | A smaller part taken through design, FEA, CAM, drawings and a fully priced BOM | the pattern | | |

## 3. Kelvin Chow's minimalQMS

### 3.1 Playbook (`2a4288b`, MIT)

| Skill | What it is | Reuse | Taken by |
|---|---|---|---|
| [`assembly-instructions`](https://github.com/kelvinchow23/minimal-qms-playbook/blob/2a4288b/skills/assembly-instructions/SKILL.md) | Flat-pack style, callout classes, parts gallery, wires first, buildability checks in the CAD model, review | adapt | assembly-instructions |
| [`design-for-x`](https://github.com/kelvinchow23/minimal-qms-playbook/blob/2a4288b/skills/design-for-x/SKILL.md) | Manufacture, assembly and service rules, 3D printing, tool access, test pieces | adapt | design-for-x, proof-of-concept-tests |
| [`purchasing`](https://github.com/kelvinchow23/minimal-qms-playbook/blob/2a4288b/skills/purchasing/SKILL.md) | One request per supplier, order records; the agent never orders | adapt | bom-and-sourcing |
| [`onshape-cad`](https://github.com/kelvinchow23/minimal-qms-playbook/blob/2a4288b/skills/onshape-cad/SKILL.md), [`fusion-cad`](https://github.com/kelvinchow23/minimal-qms-playbook/blob/2a4288b/skills/fusion-cad/SKILL.md) | Modeling to part numbers; releasing exports and the BOM | adapt (the rules: neither tool runs on this repo's runner) | cad-and-visualization |
| [`lab-drivers`](https://github.com/kelvinchow23/minimal-qms-playbook/blob/2a4288b/skills/lab-drivers/SKILL.md), [`naming`](https://github.com/kelvinchow23/minimal-qms-playbook/blob/2a4288b/skills/naming/SKILL.md), [`raspberry-pi`](https://github.com/kelvinchow23/minimal-qms-playbook/blob/2a4288b/skills/raspberry-pi/SKILL.md) | One serial protocol for every device, proven sensor practice; names that lead back to records; a Pi set up with a name and remote login | adapt | instrument-control |
| [`kicad-design`](https://github.com/kelvinchow23/minimal-qms-playbook/blob/2a4288b/skills/kicad-design/SKILL.md) | Schematics and boards where every component maps to a part number | adapt when a custom board is needed | not taken yet |
| [`3d-printing`](https://github.com/kelvinchow23/minimal-qms-playbook/blob/2a4288b/skills/3d-printing/SKILL.md) | Slicing to a ready-to-print file, print records | no for now: prints go through byu-vcl | |

### 3.2 Rulebook (`55d848d`, QMS-rev-A, MIT)

| Item | Reuse | Taken by |
|---|---|---|
| [SOP-004 design planning](https://github.com/kelvinchow23/minimal-qms-rulebook/blob/55d848d/sops/SOP-004-design-planning/SOP-004-design-planning.md) and [`gates.yaml`](https://github.com/kelvinchow23/minimal-qms-rulebook/blob/55d848d/product-template/00_planning/gates.yaml): gates G0 to G4 with three levels of human involvement | adapt: the gates mapped onto the prototyping order at the "agent-driven" level | autonomous-prototyping |
| [`requirements.yaml`](https://github.com/kelvinchow23/minimal-qms-rulebook/blob/55d848d/sops/SOP-004-design-planning/SOP-004-A03-requirements.yaml) and [`risks.csv`](https://github.com/kelvinchow23/minimal-qms-rulebook/blob/55d848d/sops/SOP-004-design-planning/SOP-004-A04-risks.csv) (severity and likelihood 1 to 5) | adapt: requirements traced to science questions; safety rows scored on BYU's matrix | requirements-and-risks |
| [SOP-003 design review](https://github.com/kelvinchow23/minimal-qms-rulebook/blob/55d848d/sops/SOP-003-design-review/SOP-003-design-review.md): `worklog.md`, findings, review package and minutes, every approval quoted exactly | adapt | provenance |
| [SOP-001](https://github.com/kelvinchow23/minimal-qms-rulebook/blob/55d848d/sops/SOP-001-document-and-change-control/SOP-001-document-and-change-control.md) change requests and deviations; [SOP-008](https://github.com/kelvinchow23/minimal-qms-rulebook/blob/55d848d/sops/SOP-008-nonconformance-corrective-action/SOP-008-nonconformance-corrective-action.md) nonconformance | adapt, lighter: one decision log and findings | provenance |
| [SOP-002 BOM form](https://github.com/kelvinchow23/minimal-qms-rulebook/blob/55d848d/sops/SOP-002-parts-revisions-classes/SOP-002-A02-bom.csv), [SOP-005 purchasing and suppliers](https://github.com/kelvinchow23/minimal-qms-rulebook/blob/55d848d/sops/SOP-005-purchasing-suppliers/SOP-005-purchasing-suppliers.md) | adapt | bom-and-sourcing |
| [SOP-006 build records](https://github.com/kelvinchow23/minimal-qms-rulebook/blob/55d848d/sops/SOP-006-inspection-build-records/SOP-006-inspection-build-records.md), [SOP-007 test and release](https://github.com/kelvinchow23/minimal-qms-rulebook/blob/55d848d/sops/SOP-007-test-release/SOP-007-test-release.md) (`release.yaml`) | adapt | provenance, assembly-instructions, proof-of-concept-tests |
| [`copier.yml`](https://github.com/kelvinchow23/minimal-qms-rulebook/blob/55d848d/copier.yml) product template | no: more structure than a one-off academic instrument needs; take single files instead | |

### 3.3 Pilot (`cd3f36c`, no license: described and linked, nothing copied)

The lab sensor node LSN-A-0001: revision A released on 2026-12-04 with two units built, revision B on
2026-12-07 (documents only).

| Item | What it shows | Taken by |
|---|---|---|
| [`02_design/build_document/`](https://github.com/kelvinchow23/minimal-qms-hello-pilot-lab-sensor-node/tree/cd3f36c/02_design/build_document) | The build document is generated from `steps.json` and stops if a BOM line goes unused | assembly-instructions (`check_assembly.py` written independently) |
| [README, "Human review" column](https://github.com/kelvinchow23/minimal-qms-hello-pilot-lab-sensor-node/blob/cd3f36c/README.md) | Each released document states how far a person checked it | provenance |
| [`builds/`](https://github.com/kelvinchow23/minimal-qms-hello-pilot-lab-sensor-node/tree/cd3f36c/builds), [`deviations/`](https://github.com/kelvinchow23/minimal-qms-hello-pilot-lab-sensor-node/tree/cd3f36c/deviations), [`purchasing/`](https://github.com/kelvinchow23/minimal-qms-hello-pilot-lab-sensor-node/tree/cd3f36c/purchasing) | Build records, deviations and requisitions for a real release | provenance, bom-and-sourcing |

## 4. This repo before issue 6 (`66d56e5`)

| Item | Why it is out of date or missing | Fix |
|---|---|---|
| [CLAUDE.md lines 6-7](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/66d56e5/CLAUDE.md?plain=1#L6-L7): the January 4 to 29 window is "probably BYU's internal limited-submission round" | NSF 27-500, the MRI solicitation posted on 2026-11-06, has that window itself (January 4 to 29, 2027, 5 p.m. submitting organization's local time) and drops the limit on proposals per organization ([solicitation](https://www.nsf.gov/funding/opportunities/mri-major-research-instrumentation-program/nsf27-500/solicitation)) | Name the solicitation and its dates; ask BYU's research office whether it still sets an internal deadline |
| [Edison section](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/66d56e5/CLAUDE.md?plain=1#L121-L123): "loop on short calls (sleep 240 + fetch --once)" | The harness blocks foreground shell `sleep`. byu-vcl and DAL wait inside one blocking Python call | Take DAL's text |
| No `PIP_TIMEOUT` or `PIP_RETRIES` | byu-vcl sets them before every install | Add |
| Short spelling and public-repo rules | byu-vcl and DAL cover commits, captions and on-screen text, and list more never-commit items, with a git-ignored `private/` folder | Add |
| No hardware or prototyping instructions, and the protocol CLAUDE.md points to is only on DAL's open PR 266 | | The skills in this PR and a short "Autonomous prototyping" section |
| [`claude.yml`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/66d56e5/.github/workflows/claude.yml) has one job and only the Edison key | No Onshape, Pi or Tailscale, ORC, printer or Zenodo access. Onshape documents, vendor pages that block runners, HPC runs and prints go to byu-vcl or to a person | Hand-off notes in cad-and-visualization, simulation and bom-and-sourcing |

## 5. Main gaps

| Gap | Where it shows | Filled here by | Still missing |
|---|---|---|---|
| 1. A trace from science question to requirement, design choice and test | No repository has one. DAL lists requirement, target and design response with no IDs; Kelvin's requirements have no "why only this instrument" | requirements-and-risks | the science questions themselves, from Rob Davis |
| 2. Flammable gas, high temperature, vacuum and mains heaters | No skill or checklist anywhere. DAL's `safety.md` covers a laser, metal powder and argon only | design-for-x (section 1), requirements-and-risks (BYU matrix), instrument-control (hardware interlocks) | review by BYU EHS and the fire marshal; gas detection and ventilation for the actual room |
| 3. Proof-of-concept tests before the full BOM | None; fit sweeps were ad hoc (byu-vcl issue 354) | proof-of-concept-tests | |
| 4. One BOM with vendor, part number, full link, price, lead time and quote on every line, checked by a script, on few vendors | byu-vcl has five or more BOM formats and no lead times; DAL keeps lead times and vendor lists apart from `bom.csv` | bom-and-sourcing (`bom_check.py`) | DigiKey and McMaster API keys; a route to vendor pages that block runners |
| 5. Assembly instructions proven against CAD and BOM | Kelvin's pilot checks BOM use; DAL checks operations, not an instruction document | assembly-instructions (`check_assembly.py`) | a first build to validate the checks |
| 6. One decision log, and a hardware release (tag, DOI, human-review status) | byu-vcl and DAL scatter decisions across notes and comments and have no release step; Kelvin's rulebook has both but is heavy for a lab | provenance | Zenodo access in this repo |
| 7. Simulation of CVD growth: gas flow and heat in the furnace, growth kinetics, forest mechanics, validated against measurements | byu-vcl simulated a stirrer; DAL simulated LPBF | simulation | any model validated on this instrument; ORC runs from this repo |
| 8. Instrument control for a gas-and-furnace system: interlocks that do not depend on software, fail-safe states, an exhaustive logic check, simulated devices | DAL's interlock check (PR 312) and Kelvin's `lab-drivers` cover parts of it | instrument-control | |
| 9. Proposal skills for an NSF MRI | DAL's four are DOE-specific and live in Copilot's folder | the four proposal skills | |
| 10. Not covered by any skill yet | custom electronics (Kelvin's `kicad-design`), 3D printing (byu-vcl's gated print job), run post-mortems and case-study figures (DAL PR 312) | | take them when the work needs them |

## 6. License and reuse

- **byu-vcl and DAL:** MIT, Copyright (c) 2026 Vertical Cloud Lab @ BYU. Same lab, but credited the
  same way as outside sources.
- **minimal-qms-playbook and minimal-qms-rulebook:** MIT, Copyright (c) 2026 Kelvin Chow. Their own
  NOTICE files list what they adapt (the rulebook's part numbers come from git-plm/parts, MIT).
- **The pilot** has no license file, so nothing from it is reused: the skills describe it and link to it.
- **Text was rewritten for this project.** Each skill names its sources with links pinned to a commit, and
  [`.claude/skills/NOTICE.md`](../.claude/skills/NOTICE.md) keeps the MIT notices.
- **BYU's safety forms** are BYU documents. Link to the copies in byu-vcl; do not copy them here.
- **Vendor CAD and datasheets** are the vendors' copyrighted files. As DAL and byu-vcl do, record the
  file's name, size and SHA-256 and fetch it again when needed; never commit it.
- **Publisher PDFs:** link the DOI (DAL's rule). The NSF solicitation is a US government work.

## 7. Upstream improvements (for Sterling; nothing was posted in either repository)

### byu-vcl

Skills it could take from here:
- **design-for-x** with process-gas, high-temperature, vacuum and mains safety, scored on the BYU matrix
  that byu-vcl already keeps.
- **proof-of-concept-tests**: fit sweeps (issue 354) become planned tests with pass criteria.
- **bom-and-sourcing** with `bom_check.py`: one BOM format with part numbers, full links and lead
  times, in place of five or more markdown formats.
- **assembly-instructions** with `check_assembly.py`: BUILD.md steps replayed against the CadQuery model.
- **requirements-and-risks** and **provenance**: a decision log and a release step (tag and DOI; the
  Zenodo token is already in byu-vcl).
- Merge PR 491's skills, and move what is reusable from PR 234 (McMaster fetch, FEA, Bambu runbook)
  onto `main`.

Out of date on `main` (`4549479`):
- Higgsfield is cancelled, but [its skill](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/.claude/skills/higgsfield/SKILL.md),
  its [secret inventory row](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/CLAUDE.md?plain=1#L304) and its
  [`claude.yml` entries](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/.github/workflows/claude.yml#L150-L157)
  are still live. The [Epic Games row](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/CLAUDE.md?plain=1#L305)
  says that account is only for Unreal Engine on Higgsfield and never for anything else, while
  [the ORC section](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/CLAUDE.md?plain=1#L863-L866)
  hands Epic's engine link to ORC for PR 488's Unreal renders. Say what the account is for now.
- [The Onshape section](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/CLAUDE.md?plain=1#L744-L748)
  says the REST key has returned 402 since 2026-10-29 and the browser is the only way, but
  [`import_steps_2026-11-05.json`](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/hardware/vial-stirrer-cubxl/onshape/import_steps_2026-11-05.json)
  records 7 documents imported over the API on 2026-11-05. Test one call and update the text.
- [The printing section](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/CLAUDE.md?plain=1#L613-L640)
  points to `bambu/README.md` and `bambu/studio/README.md`, and `assembly_video.py` to
  `docs/assembly-instruction-videos.md`; all three exist only on PR 234's branch.
- [The stirrer README](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/hardware/vial-stirrer-cubxl/README.md?plain=1#L11)
  and [BOM](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/hardware/vial-stirrer-cubxl/BOM.md?plain=1#L13)
  say "designed, not built" after the spins of 2026-11-03 to 11-05; three documents still call the
  compact holder "STL only".
- [`hardware/dummy-pipette-p20/`](https://github.com/vertical-cloud-lab/byu-vcl/tree/4549479/hardware/dummy-pipette-p20) asks for Onshape keys that now exist.
- [`setup_runner.sh`](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/bambu/studio/setup_runner.sh) is not called by the print workflow (PR 317 open).
- "modelling" at [CLAUDE.md line 789](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/CLAUDE.md?plain=1#L789), against its own US-spelling rule.

### digital-alloy-lab

Skills it could take from here:
- The same hardware set (design-for-x, proof-of-concept-tests, assembly-instructions,
  requirements-and-risks, provenance, instrument-control), which PR 266 did by hand in notes.
- **bom-and-sourcing** with `bom_check.py`: vendor, part number, link, lead time, status and quote on
  each line of `bom.csv`, so the side lists and `lead-times.md` cannot drift from it.
- The four proposal skills, rewritten to read facts from one canonical file instead of hard-wired
  paths, so the next proposal does not need a new script.

Out of date or contradictory on `main` (`f0b86da`) and its open PRs:
- [The four proposal skills](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/f0b86da/.github/skills)
  (last changed 2026-10-15) are hard-wired to the Genesis Mission LaTeX and live in `.github/skills/`,
  which Claude Code does not load.
- [`AGENTS.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/f0b86da/AGENTS.md) says Edison
  takes "up until 10 minutes", against [CLAUDE.md's](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/f0b86da/CLAUDE.md?plain=1#L26-L57)
  blocking wait of up to 45 minutes.
- The LPBF design protocol (BOM, price basis, lead times, quotes, audits) exists only on PR 266's
  branch, open since 2026-11-13, and `main`'s CLAUDE.md does not mention it. PR 303 (procedures moved
  into skills) and PR 312 (machine-design-visuals and three more skills) are also unmerged.
- PR 266 commits a vendor's budgetary quote with price and lead time
  ([`quotes/ipg-ylr-500-u3-sm-ac.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/811d3c6/desktop-lpbf/quotes/ipg-ylr-500-u3-sm-ac.md)),
  while [`main`'s public-repo rule](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/f0b86da/CLAUDE.md?plain=1#L1-L20)
  bars "quotes and rates" for a named partner. Say whether vendor quotes count.
- In PR 266, [`lead-times.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/811d3c6/desktop-lpbf/robot-build/lead-times.md)
  says its own totals lag `bom.csv`, and [`vendor-lookups.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/811d3c6/desktop-lpbf/vendor-lookups.csv)
  links Thorlabs family pages where each part's own page belongs.
- British spellings against the US-spelling rule: "modelling" at
  [CLAUDE.md line 436](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/f0b86da/CLAUDE.md?plain=1#L436),
  and "aluminium" 21 times plus "catalogue", "centre", "colour" and "modelled" in
  [PR 266's README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/811d3c6/desktop-lpbf/README.md).
