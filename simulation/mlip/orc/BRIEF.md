# Brief for the next approval-gated ORC session (ready to post)

Sterling: to start the session, post the text between the two rules below as a comment on PR 42. Begin
the comment with the ORC handle (the usual Claude handle with `-orc` added; named in words here on
purpose). Approve the run in the `byu-rc` environment, then give it the verification code when it asks.

This is the production round you approved: about 210 L40S GPU-hours (j1a 12, j1b 58, j1c 117, j2 14,
j3 6, j1x 1 + 1), plus about 0.6 for the optional full J0. j1b, j1c and j2 start only if j1a passes the
J1 checks; if it doesn't, Slurm cancels them and the report says why. Most of the GPU time runs after
the session ends: it brings back what has finished, and a later fetch session brings back the rest. Two
things only you can do, and neither blocks this session:
- **Artifact upload:** add the steps in [`workflow-artifacts.yml`](workflow-artifacts.yml) to the
  `claude-orc` job in `.github/workflows/claude.yml`. Until they're there, `fetch` leaves the bundles on
  ORC unless a Box or OneDrive link is set.
- **Box and OneDrive copies:** pass `BOX_ORC_UPLOAD_LINK` and `ONEDRIVE_ORC_UPLOAD_LINK` from the `byu-rc`
  environment to the "Run Claude Code" step's `env:` in the same job, and add the "Connect to Tailscale"
  step from the `claude` job, which the Pi fallback needs (both in the same file's notes).

The plan, sizing, gate and what each job keeps are in [`README.md`](README.md).

---

**ORC session: run 11 (MLIPs), production round `prod1`. Update the setup, submit all six jobs with the
J1 gate, and bring back whatever has finished, with full provenance.** Read
`simulation/mlip/orc/README.md` first ("How to run it", "The gate", "Data kept", "Bring back"). Do every
step with `simulation/mlip/orc/orc_mlip.sh`, and don't write sbatch lines by hand. Use the commit that
last changed `simulation/mlip/orc/` on `claude/simulation-wave`:
`REF=$(git log -1 --format=%H origin/claude/simulation-wave -- simulation/mlip/orc)`. Stop at the first
failed step and report it.

1. **Connection.** Run `ssh -O check orc`. If it is gone, say so in the thread and stop.
2. **Setup at `REF`** (about 10 to 20 min: the environments exist, so this updates the clone, re-checks
   every model and writes `models/models.json`, the sha256 of every model file):
   ```
   ssh orc "bash -lc \"cd ~/autonomous-cnt-growth && git fetch -q origin claude/simulation-wave && git checkout -q --detach $REF\""
   ssh orc "bash -lc \"REF=$REF bash ~/autonomous-cnt-growth/simulation/mlip/orc/orc_mlip.sh setup\"" 2>&1 | tail -n 40
   ```
   Check for "`<name>` exists" for the five environments, `deepcnt-22.pb: OK`, "loaded" for every model,
   "model files hashed" and "setup done". If the command would run past the session's 60 minute limit on
   one command, run it detached as the first session did (`setsid nohup ... > ~/cnt_hpc/mlip/logs/setup_<UTC>.log 2>&1 &`)
   and poll the log.
3. **Size from J0** (the TF32-off J0, job 16289912, is `smoke/latest`; run this before step 5, which
   moves `latest`):
   ```
   ssh orc 'bash -lc "bash ~/autonomous-cnt-growth/simulation/mlip/orc/orc_mlip.sh size grace-2l-omat"'
   ```
   The total should be about 210 GPU-hours. If it is above 250, post the table and ask before step 4.
4. **Submit the round.** First check that the campaign is empty (`orc_mlip.sh tree prod1` says "no
   jobs yet"), then:
   ```
   ssh orc 'bash -lc "bash ~/autonomous-cnt-growth/simulation/mlip/orc/orc_mlip.sh submit production grace-2l-omat grace"'
   ```
   It submits j1a, j3, j1x (ORB-v3-c-inf-MPA and GRACE-2L-OMAT, one job each), the J1 check (`afterany`
   on j1a), j1b, j1c segment 1 and j2 (`afterok` on the check), and j1c segment 2 (`aftercorr` on
   segment 1), and prints the dependency tree. **Post the nine job ids and the tree.**
5. **Optional: the full J0 with TF32 off** (all nine potentials; job 16289912 ran three). It doesn't gate
   anything, so submit it after the round, and skip it if the queue for `m13l` is long:
   ```
   ssh orc 'bash -lc "bash ~/autonomous-cnt-growth/simulation/mlip/orc/orc_mlip.sh smoke"'
   ```
6. **Wait in one foreground loop** (a long timeout, never in the background), running
   `orc_mlip.sh tree prod1` every 15 minutes, until j1a and the check have ended, or until 4.5 hours
   into the session, whichever is first. j1a takes about 1.5 h once it starts; the check a few minutes.
   Post the tree when the check ends:
   - **Check PASS:** j1b, j1c and j2 are queued or running; nothing to do.
   - **Check FAIL:** j1b, j1c and j2 show as cancelled (`DependencyNeverSatisfied`). Post the check's
     "Why it failed" list (`orc_mlip.sh status prod1` prints it). Don't resubmit with looser settings;
     that is Sterling's call (README, "The gate").
7. **Bring back what has finished.** On the runner, in the repo checkout:
   ```
   bash simulation/mlip/orc/orc_mlip.sh fetch prod1
   ```
   It packs every finished run on ORC into scrubbed bundles, copies them one at a time while the
   runner's disk has room, checks every sha256, puts the small files in
   `simulation/mlip/orc/results/prod1/files/`, encrypts each bundle into an artifact slot (only if the
   workflow has the upload steps; it says which), and writes `results/prod1/DATA.md`. Unfinished runs
   stay on ORC for a later fetch. If `BOX_ORC_UPLOAD_LINK` or `ONEDRIVE_ORC_UPLOAD_LINK` is set in this
   run (check with `[ -n "${BOX_ORC_UPLOAD_LINK:-}" ] && echo set`, never by printing it), first install
   Playwright in a venv (`python3 -m venv /tmp/pw && /tmp/pw/bin/pip install playwright`, with
   `PIP_TIMEOUT=600`) and run fetch with `UPLOAD_PYTHON=/tmp/pw/bin/python`. If a service refuses the
   runner, fetch says so; then start the Pi rig as the blocked-site-search skill says (`rig.sh start`, after
   `tailscale status` shows the tailnet) and run fetch again: it sends those uploads through the Pi at
   16 Mbit/s and stops at any captcha. Stop the rig in a Bash call of its own afterwards. If J0 ran and
   has finished, `fetch smoke` brings it back the same
   way. Check that `results/prod1/files/` holds no `/home/` path, username or full hostname
   (`grep -rlE "/home/|/run/user/[0-9]|[A-Za-z0-9-]\.byu\.edu" simulation/mlip/orc/results/prod1` prints
   nothing).
8. **Commit and report.** Commit `simulation/mlip/orc/results/prod1/` (and `results/smoke/`, if J0
   came back) on the thread's branch. Add a row to `simulation/mlip/orc/results/README.md`: the date,
   `REF`, the job ids, the check's verdict, and what came back. The final comment has:
   - the job ids and the dependency tree as of the end of the session;
   - the check's verdict, with its table (`check_j1a.md`), and the J1 checks for j1a's runs;
   - if J0 ran: the energy check per model with TF32 off (energy difference in meV/atom, largest
     force difference), and DeepCNT-22's steps/s at 1, 2, 4 and 8 runs per card;
   - what is still running, and that a later session fetches it with `orc_mlip.sh fetch prod1`;
   - **at the end, the data table** from `results/prod1/DATA.md`: per bundle, what it holds, its size, its
     sha256, and where each copy lives (ORC, the artifact slot and run, Box, OneDrive, the repo).
9. **Rules:**
   - The thread and the run log are public. Post counts, job ids, trees and tables only.
   - Never post the ORC username, a home path or the numeric user id. Write `~/...`, and never print
     `~/.ssh/config`. `pack` scrubs bundles, and `tree` and `status` print no paths.
   - Never put a token on ORC, and never send `BOX_ORC_UPLOAD_LINK` or `ONEDRIVE_ORC_UPLOAD_LINK` there
     or print them.
   - Through the Pi: nothing but the tunnel runs there, no sign-ins, and stop at any captcha.
   - Ask before deleting files on ORC or cancelling a job this session did not submit.
   - Re-mint the GitHub token before minute 55 and each hour after
     (`python scripts/refresh_github_app_token.py`).

---

What comes after (not part of this session): a later ORC session runs `orc_mlip.sh tree prod1`, then
`orc_mlip.sh fetch prod1` for whatever finished since (j1b about 7.3 h, j1c about 29 h and j2 about 2.4 h
after they start), commits `results/prod1/` and posts the updated data table. Nothing on ORC is deleted;
the bundles stay in `~/cnt_hpc/mlip/fetch/prod1/` as the ORC copy.
