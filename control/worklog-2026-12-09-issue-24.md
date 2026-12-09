# Work log entry: issue 24 (task 8, autonomy, control and data)

This is a separate file so that parallel branches do not collide on `worklog.md`. Move it to the top of
`worklog.md` when the branches are joined.

## 2026-12-09: Claude (agent run: [Actions run 48254363206](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48254363206))

- **Asked for:** task 8 of 10 from the issue 9 kickoff, posted on issue 24. The task covers the AI-native
  layer (access, drivers, closed loop, simulated devices, guardrails, data model). Outputs:
  `design/autonomy.md`, a `control/` skeleton that runs a recipe end to end on simulated devices, and
  `control/data-format.md`.
- **Changed:**
  - `control/` (cntctl 0.1.0): envelope, recipe schema, supervisor, 21 fault codes, interlock check,
    simulated instrument, a second MFC maker's driver with a fake port, event-model record, closed
    loop, steering, agent tools and CLI, with 80 tests.
  - Example records in `control/examples/`.
  - The 3D animation script and its outputs in `control/viz/`.
  - `control/poc-plan.md`, `control/dfx-review.md`, `control/io-list.csv` and
    `control/bom-control.csv`.
  - Proposed requirements, risks and decisions (8xx blocks).
  - `design/autonomy.md`.
  - Commits: 5841f8f, dc26283, 2af6498 and later on `claude/issue-24-20261209-0743` (PR 32).
- **Found:**
  - The interlock check's first version wrongly counted a welded single contactor as detected. It was
    rewritten to DAL's rule: a hazard after demand is UNSAFE.
  - The end-cap had to be a non-latching permissive (DEC-802).
  - The baseline recipe's 60 °C pick limit tripped on sensor noise, so the cool step now ends at 50 °C.
  - The animation's motion check found the arm's elbow sweeping through the exhaust line and a link
    hitting the arm's pedestal. The schematic arm base was moved.
  - A 2,755-document run validates against event-model 1.24.0.
  - The 10-run simulated campaign made seven predictions: five were consistent and two were refuted,
    both at the edges of the space. Its best forest (234 µm) beat the baseline (206 µm).
  - SSAA rendering took 2.5 s a frame at 720p on the runner; FXAA took about 1 s.
- **Decided (working):** an 8xx id block for REQ, RISK, DEC and BOM lines, so that this branch does not
  collide with PR 15's 1xx block. The animation's geometry is schematic and labeled so.
- **Unsure / blocked:**
  - Every envelope number is a placeholder.
  - No device's real interface has been checked (POC-A01).
  - The in-situ height signal at temperature is the largest technical unknown (POC-A02).
  - Nothing is wired.
  - The CI file needs a person to install it.
  - Open questions for Rob are in `design/autonomy.md`.
- **Next:**
  - Rob answers the open questions.
  - Sterling sends the vendor interface questions (POC-A01), installs `control/ci/control-tests.yml`,
    and merges the 8xx records into the shared files after PR 15.
- **Time:** agent about 4 h on code, tests, documents and renders; person hands-on 0 h.
