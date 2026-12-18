# Work log entry: issue 72, the ORC session of 2026-12-14 (MLIP fetch, coupled heat-flow campaign, twin grid)

A separate file, like the other twin entries, so parallel branches don't collide in `worklog.md`. No rows in
`decisions/decisions.csv`: the choices below are how the session ran its jobs, not instrument decisions.

## 2026-12-14: agent run, issue 72, ORC session ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/49308360949))

- **Asked for** (Sterling's comment on issue 72 starting the approval-gated ORC session; three briefs in one
  session, run folder `~/cnt_hpc/runs/72-49308360949` with `cht/` and `twin/`):
  - A: the coupled heat-flow campaign `cht1` (`simulation/coupled-cht/orc/BRIEF.md`): setup, smoke test, submit;
  - C: the MLIP fetch for run 11's round `prod1` (`simulation/mlip/orc/BRIEF.md`): J1 checks, fetch, copies;
  - B: the twin: smoke and GP check, calibration on ORC, sizing from ORC's timings, the brief rendered, tier 1
    submitted if at most 5,000 ORC core-hours, and everything that finishes brought back with its copies.
  - The shared clone `~/autonomous-cnt-growth` was not touched: `7820f96` at the start and at the end.
- **C, MLIP** (branch `claude/mlip-prod1-fetch-20261214`, draft PR 82 into `claude/simulation-wave`): J1 checks on
  j1b and j1c passed; 9 bundles fetched with encrypted artifact copies (slot 01) and plain Box and OneDrive copies;
  `request_upload.py` waits out Box's WAITING state (`4dd9957`).
- **A, coupled heat flow** (branch `claude/cht1-orc-20261214`, draft PR 83 into `claude/video-v3`):
  - The first submit (18:11 UTC) failed when 21 cases writing decomposed fields at once ran out home's shared
    2M-file limit; the case folders moved to ORC's autodelete scratch behind a link, and the resubmit (18:36) ran
    every list but the held mesh list: 2 base, 2 rays, 64 sweep, 20 coupon cases and the 1,800 s coupled transient.
  - Mesh check (brief step 6): all four medium and fine meshes have a few bad faces beside the stage posts at 225°
    and 315°; gmsh's Netgen optimizer traded them for worse non-orthogonality and was reverted (`369c7af`). The
    mesh list stays held for the model's owner.
  - Settling check (brief step 4): 58 of 88 steady cases moved by 2 K or more between their last two writes; all
    58 were continued by 3,000 iterations (`continue.sbatch`, `a665978`; jobs 16381350 and 16381511). The coupon's
    mean temperature moved a median 0.6 K (at most 4.1 K) and heater power 0.17 % (at most 0.64 %); the quartz tube
    and the top fittings still drift (median 5.4 K over the 3,000 iterations).
  - Not fetched in this session: 26 GB in 39,009 files in the autodelete scratch.
- **B, twin** (branch `claude/issue-72-20261214-1709`):
  - Plans `orc-smoke`, `orc-calib`, `orc-calib-extra`, `orc-calib-gp2` (`6a7b648`, `431fb61`); smoke and
    calibration rows fetched and folded (`42a6507`, `c28aa9e`, `27da30b`).
  - Determinism: the GP check is accepted under `TWIN_CROSS_CPU=1` on m12 (AMD EPYC 7763, glibc 2.34; only torch's
    groups differ from the Intel reference); three ORC rows rerun bit for bit on this runner (same CPU model).
  - ORC's factor against the runner: 1.33 (`twin/out/bench/orc_factor.json`, `1a8c11a`), from a sparse qNIPV
    daily-plan row that ran on both (27.6 ORC CPU-s against 20.8 on the runner's Intel to day 120). The GP checks
    alone gave 0.63 to 0.76, and the campaign engine's qNIPV rows 0.86 to 1.01 of their runner estimates: the GP
    check times torch's fits, which run faster on ORC, while the twin's rows are mostly the facility's Python.
    `factor.py` now skips GP checks from jobs with fewer than 3 CPUs (`75ac891`) and row pairs with no decisions.
  - Sizing (`twin/sizing.py`): rows made on ORC count at their own seconds; memory taken to each row's horizon (the
    exact-GP daily-plan rows keep what every fit leaves); TIME doubles for rows far past their measured horizon,
    jobs are packed to the plain budget, and long rows get jobs of their own (`twin/orc/brief.py plans`).
  - Tier 1 submitted (388 ORC core-hours by the rendered brief at `9ad1161`, longest row 8.6 h, under m12's 3-day
    limit): c70-decade (16380806, 16381908), twin-decade (16381165) and twin-window-1y split by arm
    (`twin/orc/split_plan.py`; 16382906, 16383401, 16383583). Tier 2 (944 ORC core-hours then, 1,700 after the
    factor moved) was not submitted.
  - Fetched with `orc.sh fetch` and committed: 200 rows (52.8 ORC CPU-hours). c70-decade 106 of 109 (`b3036a0`;
    the grid rows at seeds 1, 2 and 10 fail every time in the campaign engine's `SparseGP` Cholesky), twin-decade's
    48 sparse rows (`988d454`), twin-window-1y's 36 (`3d5f1d0`), plus the smoke and calibration rows.
  - Copies: 5 bundles, each encrypted to both keys in artifact `orc-data-02` and uploaded plain to Box and OneDrive;
    `twin/out/bench/orc/BUNDLES.csv` and `MANIFEST.csv` (written by `twin/orc/records.py`) list every file, its
    sha256 and where each copy lives.
  - Brief re-rendered from ORC's timings (`1a8c11a`): no placeholder left; what remains of tier 1 is 63 ORC
    core-hours, tier 2 1,700.
- **Left for a later session** (fetch commands and settings in `twin/orc/session-2026-12-14.md`):
  - twin: twin-decade task 12 (112 cheap ten-year rows, 29 written at 22:17 UTC), the 12 exact-GP UCB and 12
    exact-GP qNIPV daily-plan one-year rows (48 h and 24 h limits), the exact-GP UCB calibration row (16377389) and
    the 200-day exact-GP qNIPV insurance row (16379750, 62 GB at 2 h 52 min, 96 GB limit);
  - cht1: fetch the 26 GB from the autodelete scratch soon, before the purge; the mesh list stays held;
  - child 4's exact-GP daily-plan rows keep what every fit leaves (about 0.56 GB a simulated day for qNIPV), which
    the policy code should free; tier 2's exact-GP decade needs it.
- **Privacy note:** two local listings printed the ORC username, and one the numeric user id, into this run's tool
  output (an `ls -la` owner column, and `quota -s`). Neither was posted, committed or sent anywhere by the session,
  which then used only filtered listings; if the run's Actions log shows full tool output, that log may hold them.
