---
name: provenance
description: Keep the CNT growth instrument's record so anyone can tell why each choice was made, where each number came from, which versions made each file, and how to rebuild everything, sized for an academic lab (plain files in git, no QMS software). Use at the end of every working session, whenever a design decision or approval is made, whenever generated files (CAD exports, renders, BOM summaries, plots) are committed, and when preparing a release, a design review or the proposal's dissemination plan.
---

# Provenance

The record answers five questions for Sterling, Rob, a student who joins later, an NSF reviewer and
the next agent run. **Why** (decisions)? **From where** (sources)? **With what** (versions)? **How
to remake it** (rebuild instructions)? **What was released and approved** (releases)? Keep each answer in one place, as plain text in git, and link to it rather than
copying it.

| Record | File | Written when |
|---|---|---|
| Decisions | `decisions/decisions.csv` (DEC-nnn) | a choice between options is made |
| Work log | `worklog.md` | end of every session or agent run |
| Sources | the `source` fields of `requirements/`, `bom/bom.csv`, `docs/sources.md` | a number or claim is used |
| Versions | `MANIFEST.json` beside generated files; pinned environments | outputs are committed |
| Rebuild | each subsystem's `README.md` "How to regenerate" | a subsystem gets its first file |
| Releases | tag + GitHub release notes | a person approves a revision |

## 1. Decisions (`decisions/decisions.csv`)

1. One row per decision that someone could later ask "why?" about: a concept, a vendor, a material,
   a dimension that drives others, a test method, a scope cut. Columns are in the
   [template](templates/decisions.csv).
2. List the **options considered**, the one chosen, and **why**, tied to requirements (REQ-nnn),
   questions (SQ-nn) and data (POC results, quotes, simulation).
3. **Who decided:** a person's decision quotes their words verbatim with a link (issue comment,
   meeting notes); an agent's proposal says `agent-proposed` until a person accepts it. Agents do
   not approve their own proposals.
4. A changed decision gets a new row that names the one it `supersedes`; rows are never edited
   away.

## 2. Work log (`worklog.md`)

Newest at the top, one entry per session or agent run, with a link to the issue and the Actions
run ([template](templates/worklog-entry.md)): asked for, changed, found, working decisions, unsure
or blocked, next, time. State guesses as guesses. The work log records work; approvals live in the
decision log and release notes.

## 3. Sources

1. Every number used in a requirement, BOM line, simulation or proposal says where it came from:
   a person (name, date, link), a paper (DOI), a datasheet or product page (link and date read), a
   measurement (the data file and commit), or `agent-proposed`.
2. Files fetched from outside (vendor STEP files, datasheets) are recorded with URL, date and
   SHA-256. Commit them only when their license allows; otherwise commit the link and the hash.
3. Agent-generated research (Edison and similar) is committed whole with its task id, query and
   date, as CLAUDE.md requires. A claim from it is flagged until checked against the cited source.
4. Media (photos, renders, simulation frames, videos) get a `SOURCES.md` beside them: each file,
   its tag (**Real**, **Render** or **Simulation**), what it shows, and the commit and script that
   made it. A render is never captioned as if it were a photo.

## 4. Versions

1. **Code is the source** for CAD, drawings, plots and the BOM summary; generated files are
   outputs. Never hand-edit an output.
2. Pin each environment (Python version and package versions) in a requirements file beside the
   code. The CAD stack that runs on the runner is in the cad-and-visualization skill.
3. After generating outputs, write a manifest beside them, commit both, and check it in every pull
   request that touches the sources:

   ```bash
   python .claude/skills/provenance/scripts/manifest.py write design/<subsystem>/out \
       --cmd "<the exact command that made them>" --packages cadquery,cadquery-ocp,pyvista \
       --sources design/<subsystem>/cad
   python .claude/skills/provenance/scripts/manifest.py check design/<subsystem>/out
   ```

   `check` fails when an output changed, is missing or is extra, when it was made from uncommitted
   sources, or when the sources changed after the recorded commit (the outputs are stale).
4. Links in issues, pull requests and documents point to a 7-character commit, never a branch.

## 5. Rebuild instructions

Each subsystem has a `README.md` from the [template](templates/subsystem-README.md): a dated status
line, the revision, what it does (REQ and SQ ids), a file table, **How to regenerate** (exact
commands from a clean runner) and **Checks that must pass**. A status line older than the newest
change in the folder is a finding: byu-vcl's stirrer README kept saying "not built" after it was
built and run.

## 6. Builds

Each build gets `builds/B<nnn>/`: the release or commit built from, deviations from the
instructions (redlines, fed back into the next revision), serial or lot numbers of the furnace,
mass flow controllers, sensors and regulators, leak-check and electrical-check results, test
data, and photos. Builds are done by people; the agent prepares the record and fills it from what
they report.

## 7. Releases

1. A revision is released when a person approves it: draft the notes from the
   [template](templates/release-notes.md) (changes, verification table, risks with end states,
   human-review table with each reviewer's words, attached files with hashes), and stop. Create the
   tag (`<name>-rev<X>`) and publish only after the approval is quoted.
2. Nothing in scope is left out of the verification and review tables; unreviewed items say
   **not reviewed**.
3. For the MRI proposal's dissemination of the design: releases with STEP, BOM and assembly files,
   and a DOI per release through Zenodo's GitHub integration. Enabling it, and choosing the
   hardware and software licenses, are decisions for Sterling and Rob; record them in
   `decisions.csv`. The repo has no license yet.

## 8. Keep private things out

This repo is public. Confidential quotes, emails, contact details, student information and
unpublished results stay out of git: put them in `private/` (ignored by git) or do not store them,
and leave a pointer (`quote on request`, `see private/<file>`). Check every commit for them.

## Sources

- Kelvin Chow, minimalQMS rulebook, [minimal-qms-rulebook@55d848d](https://github.com/kelvinchow23/minimal-qms-rulebook/tree/55d848d)
  (MIT, see [`../NOTICE.md`](../NOTICE.md)): the work log entry (SOP-003-A03), quoting approvals
  verbatim, working decisions versus approvals, build records with redlines, release records, and
  showing every requirement's result including those not verified. Sized down here to one decision
  log, one work log and release notes.
- byu-vcl: the media `SOURCES.md` with Real, Render and Simulation tags
  ([byu-vcl@4549479](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/docs/vertical-lab/static/SOURCES.md)),
  the print record with file hashes and approver (`hardware/vial-stirrer-cubxl/print/`), the McMaster
  CAD fetch that recorded SHA-256 (PR 234 at f910ed5), and the stale status lines of the stirrer
  README (see `docs/skills-inventory.md`).
- This repo's `CLAUDE.md`: commit every Edison artifact; link 7-character commits.
