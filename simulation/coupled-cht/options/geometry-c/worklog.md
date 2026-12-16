# Work log: option C's tube geometry and downstream condensation (issue 84)

All times UTC, 2026-12-16, one agent run ([Actions run 49749271718](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/49749271718)),
08:03 to about 10:00, on branch `claude/option-c-geometry` (draft PR 90, stacked on PR 89's `claude/option-c-sweep`),
in its own worktree. Runner: 2 vCPU. Python 3.12 venv with Cantera 3.2, NumPy, SciPy, pandas, Matplotlib and Pillow;
ffmpeg from Ubuntu. The twin is PR 76's `claude/twin-truth` at 787867a, checked out beside the repo as `TWIN_ROOT`.

- **Asked for:** (Sterling, issue 84) option C's preheat tube diameter and heated length as design variables, to
  separate "how hot" from "how long" at 1,000 to 1,700 sccm, with pressure drop and flow regime; the 280 mm gap
  against a shorter gap, one multi-zone furnace and an insulated or heat-traced gap, bounded over the wall profile;
  where tars, PAHs, water and soot condense downstream, how much per run, what it means for maintenance and the
  bake schedule, and whether a hot outlet, a cold trap or a planned cooling rate puts it somewhere easy to clean,
  with the numbers for the gas-ends run; a recommendation with CAD changes proposed and the BOM delta; Doumont
  figures and an unlisted clip; ORC additions to PR 89's brief if needed.
- **Changed:** this folder (new: model, sweeps, analysis, downstream, laminar check, figures, clip, README, CAD
  proposal, BOM delta); `decisions/decisions.csv` (DEC-380 to DEC-382, agent-proposed); `requirements/risks.csv`
  (RISK-380 to RISK-382); `requirements/requirements.yaml` (REQ-380; a proposed note in REQ-302's result note);
  `requirements/trace.md` (regenerated); PR 89's `../sweep-c/orc/BRIEF.md` (step 6b: rerun this folder's growth step
  after the coupon refit; no new ORC jobs). Nothing in `../transient-c/` (the transient run's) or in the CAD.
- **Found:**
  - A narrow preheat tube makes cleaner gas at equal acetylene (10 mm against 2 in., both 200 mm heated: 7 times less
    benzene, 4.6 times less methane) and moves the preheat's edge inside PR 89's limits up 100 to 150 K. But no
    preheat grows taller forests than the preheat off (best 4 %, inside the spread): the height lost follows one
    cracking extent, each 50 K hotter costing the same in about a third of the time.
  - Today's 280 mm gap does no harm. Closing or heating it, or one two-zone furnace, keeps the gas hot for longer and
    costs height (295 to 42 µm with the 10 mm preheat at 900 °C in one two-zone furnace). Narrowing the tube after
    the preheat changes nothing.
  - Tar condenses in the tube's outlet end and the tee, in the sled's path, where the 800 °C burn-out never reaches
    (wall above 400 °C only to x = 168 mm). Held at 150 °C, those parts collect none at any setting in the window; a
    cooled trap with a coalescer after the tee takes it. Benzene passes as vapor; water never condenses.
  - The laminar bound: if species did not cross streamlines at all, the window's preheat edges would sit 24 to 28 K
    lower, alike for every tube.
  - Fixed along the way: the first "how hot against how long" map used today's tube after an ideal preheat (now an
    ideal quench from x = −260 mm, rerun); the condensation model used solid vapor pressures above the melting point
    (now the liquid branch); a shared-CSV edit rewrote embedded carriage returns (restored from HEAD, rows appended
    only); BLAS threads oversubscribed the 2 vCPU runner (single-thread environment variables).
- **Decided (working, for Sterling and Rob):** DEC-380 (keep the 2 in. tube with the preheat off; a 10 mm insert as
  an optional kit), DEC-381 (keep today's gap), DEC-382 (hold the outlet end and tee at 150 °C, trap after the tee).
  Proposals only; the CAD changes are not applied because the tube-section run is changing option C's CAD now.
- **Unsure:** the insert is modeled as a tube on its own in the furnace's channel; plug flow in the 2 in. preheat
  (buoyancy); CRECK's lumped tar (an upper bound, volatility bracketed); no soot model; PR 89's coupon fits from 12
  3D cases and its agent-proposed wall profile.
- **Next:** the gas-ends run designs the trap and decides the hygrometer's place from
  [`out/downstream_for_gas_ends.md`](out/downstream_for_gas_ends.md); apply the CAD proposal after the tube-section
  run lands; weigh the outlet deposit after the first 20 runs (REQ-380); a thermocouple inside the insert if the kit
  is built; PR 89's ORC brief step 6b after the coupon refit.
- **Outputs:** figures and clip with `MANIFEST.json` (checks pass); the clip is unlisted at
  https://www.youtube.com/watch?v=tW89SpCBFzE.
