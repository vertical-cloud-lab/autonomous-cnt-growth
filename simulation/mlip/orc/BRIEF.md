# Brief for the approval-gated ORC session (ready to post)

Sterling: to start the session, post the text between the two rules below as a comment on PR 42. Begin
the comment with the ORC handle (the usual Claude handle with `-orc` added; named in words here on
purpose). Approve the run in the `byu-rc` environment, then give it the verification code when it asks.

It costs about 1.5 L40S GPU-hours for J0. The three slices it may start without asking cost about 26
GPU-hours more (J1a 11, J3 9, J1x 3 for each of two potentials, before J0's measured speeds). Everything else waits for your go-ahead on
the rescaled table. The plan, sizing and checks are in [`README.md`](README.md).

---

**ORC session: run 11 (MLIPs). Set up, run the GPU smoke test (J0), size the production runs from
it, and start the first slices.** Read `simulation/mlip/orc/README.md` first. Do every step with
`simulation/mlip/orc/orc_mlip.sh`, and don't write sbatch lines by hand. Use the commit that last
changed `simulation/mlip/orc/` on `claude/simulation-wave`:
`REF=$(git log -1 --format=%H origin/claude/simulation-wave -- simulation/mlip/orc)`. Stop at the first
failed check and report it.

1. **Connection.** Run `ssh -O check orc`. If it is gone, say so in the thread and stop.
2. **Setup on the login node** (30 to 60 min; compute nodes have no internet):
   ```
   ssh orc 'bash -lc "[ -d ~/autonomous-cnt-growth/.git ] || git clone -q --filter=blob:none --no-checkout https://github.com/vertical-cloud-lab/autonomous-cnt-growth.git ~/autonomous-cnt-growth"'
   ssh orc "bash -lc \"cd ~/autonomous-cnt-growth && git fetch -q origin claude/simulation-wave && git checkout -q --detach $REF\""
   ssh orc "bash -lc \"REF=$REF bash ~/autonomous-cnt-growth/simulation/mlip/orc/orc_mlip.sh setup\"" 2>&1 | tail -40
   ```
   Check for:
   - one line per environment (`mlip-deepmd`, `mlip-orb`, `mlip-grace`, `mlip-sevenn`, `mlip-mace`)
     with its torch or TensorFlow, deepmd-kit and LAMMPS versions;
   - `deepcnt-22.pb: OK` from the sha256 check;
   - "loaded" for every model, and "setup done" at the end. UMA is skipped on purpose (gated on
     Hugging Face).

   The clone is shared with this repo's other ORC work (`simulation/orc/HANDOFF-orc.md`). A detached
   checkout of a later commit on the same branch is fine for both.
3. **J0.** Submit it and post the job id:
   ```
   ssh orc 'bash -lc "bash ~/autonomous-cnt-growth/simulation/mlip/orc/orc_mlip.sh smoke"'
   ```
   Wait in one foreground loop with a long timeout, not in the background. Run `orc_mlip.sh status`
   every 10 minutes until the job has left the queue. It runs for at most 1.5 h once it starts.
4. **Bring J0 back and check it.** On the runner, in the repo checkout:
   `bash simulation/mlip/orc/orc_mlip.sh fetch smoke`. It unpacks into
   `simulation/mlip/orc/results/smoke/<stamp>/`. Check what the README's "Checks on what comes back"
   lists for J0:
   - `gpu.json` names an L40S;
   - every `energy_<model>.json` says PASS (10^-3 eV/atom, 0.05 eV/Å against the runner);
   - each `lammps_p<P>_c<n>.log` has a "Performance" line and no ERROR;
   - `throughput.json` lists every potential.

   Then size the rest from J0's speeds, with the pick from `simulation/mlip/README.md`, section 2
   (`grace-2l-omat`, environment `grace`, unless that section says otherwise):
   ```
   ssh orc 'bash -lc "bash ~/autonomous-cnt-growth/simulation/mlip/orc/orc_mlip.sh size grace-2l-omat"'
   ```
5. **Start the first slices, if J0 passed:**
   - `submit j1a` if the rescaled J1a is at most 25 GPU-hours.
   - `submit j3 grace-2l-omat grace` if the rescaled J3 is at most 20 GPU-hours.
   - `submit j1x orb-v3-c-inf-mpa orb` and `submit j1x grace-2l-omat grace` (the carbon-supply
     cross-check with two more potentials; one job each) if each rescaled J1x row is at most 10
     GPU-hours.

   Post the job ids. Do not submit `j1b`, `j1c` or `j2`: they wait for Sterling's go-ahead on the
   rescaled table. If either slice is over its limit, post the table and ask.
6. **Commit and report.** Commit `results/smoke/<stamp>/` on the thread's branch. Add a row to
   `simulation/mlip/orc/results/README.md` (create it if needed) with:
   - the date, the commit (`REF`) and the job ids;
   - J0's wall time;
   - PASS or FAIL per check;
   - the sizing table.

   Before the session ends, post `orc_mlip.sh status`. J1a takes about 5 h per task, so a later
   session brings it back with `fetch j1`, J3 with `fetch j3` and J1x with `fetch j1x`. The final comment has:
   - the energy check per model (energy difference in meV/atom, largest force difference);
   - DeepCNT-22's steps/s at 1, 2, 4 and 8 runs per card;
   - seconds per step for each foundation potential;
   - the rescaled GPU-hour table;
   - the job ids, and the error line of anything that failed.
7. **Rules:**
   - The thread and the run log are public. Post counts, job ids and tables only.
   - Never post the ORC username, a home path or the numeric user id. Write `~/...`, and never print
     `~/.ssh/config`. `orc_mlip.sh pack` scrubs them, and `fetch` warns about any left.
   - Ask before deleting files on ORC or cancelling a job this session did not submit.
   - Re-mint the GitHub token before minute 55 and each hour after
     (`python scripts/refresh_github_app_token.py`).

---

What comes after (not part of this session): when J1a and J3 are back, Sterling decides on `j1b`
(53 GPU-hours before J0), `j1c` (106) and `j2` (31 with GRACE-2L-OMAT). Each is one `submit` line,
and `submit` is safe to repeat: resubmitting a J1 set continues its unfinished runs from their restart
files.
