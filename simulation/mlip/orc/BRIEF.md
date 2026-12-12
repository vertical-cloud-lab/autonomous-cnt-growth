# Brief for the next approval-gated ORC session (ready to post)

Sterling: to start the session, post the text between the two rules below as a comment on PR 42. Begin
the comment with the ORC handle (the usual Claude handle with `-orc` added; named in words here on
purpose). Approve the run in the `byu-rc` environment, then give it the verification code when it asks.

**When:** once j1b, j1c and j2 have ended. At the end of the first session (2026-12-12) Slurm's start
estimates, which come from time limits and run late more often than early, were 06:47 UTC on 2026-12-12
for j1b's waiting tasks, 14:00 UTC on 2026-12-13 for j1c, and 15:00 UTC on 2026-12-14 for j2's last four.
A j1b run takes about 5.2 h and a j1c run about 21 h, inside its first 24 h segment if the speed holds; the
second segment continues any run that didn't finish.
Posting earlier does no harm: the session fetches whatever has finished and says what is left.

**What's new since the first session (rules of 2026-12-12, CLAUDE.md "Encryption rules for ORC
bundles"):** artifact copies are encrypted to two keys (the lab's ORC-data key, which `orc-data.yml`
decrypts with, and the transcript key) and carry `MANIFEST.csv.age`; the Box and OneDrive copies are
plain; the uploader ticks "I agree to Box's Terms of Service" on the Box page only, as you authorized
for your "VCL ORC data" folder. Nothing in the workflow needs changing: the `claude-orc` job already has
both upload links, the Tailscale step and the 12 artifact slots (PR 60).

**The first session's five bundles** (125 MB): Box got none of them, and their artifact copy (`orc-data-01`
of run 48873495249) is encrypted to the transcript key alone and has no manifest, so `orc-data.yml`
can't use it. This session copies each from ORC again, sends Box the plain bundle, and re-encrypts it to
both keys in its own artifact. OneDrive keeps the five encrypted copies it already has (to the transcript
key) and doesn't get them again. If you'd rather OneDrive had plain copies too, say so in the comment and
the session blanks those five OneDrive cells in `bundles.csv` before fetching.

The plan, sizing, gate and what each job keeps are in [`README.md`](README.md).

---

**ORC session: run 11 (MLIPs), production round `prod1`, second fetch. Bring back j1b, j1c and j2 with
full provenance, under the upload rules of 2026-12-12, and give the round's first five bundles their Box
copy.** Read `simulation/mlip/orc/README.md` first ("Bring back", "Checks on what comes back"). Do the
copies with `simulation/mlip/orc/orc_mlip.sh` on the runner, in this run's checkout. Stop at the first
failed step and report it.

1. **Connection.** Run `ssh -O check orc`. If it is gone, say so in the thread and stop.
2. **Leave ORC's clone alone.** Don't run `setup`, and don't check out, pull or change anything in
   `~/autonomous-cnt-growth`: tasks of j1c (its second segment) or j2 that are still waiting run the scripts
   in it, at `7820f96`. Report what it is at (expect `7820f96`; the login banner prints first, so match the
   hash in the output):
   ```
   ssh orc 'bash -lc "git -C ~/autonomous-cnt-growth rev-parse --short HEAD"'
   ```
   On ORC, `fetch` runs that clone's `orc_mlip.sh pack`, whose packing hasn't changed since `7820f96`. The
   new parts (two keys, plain copies, Box's terms box) run on the runner, from this checkout. This session
   writes nothing on ORC outside the campaign's own folders under `~/cnt_hpc/mlip/`, so it needs no
   worktree in its session folder.
3. **Where the round stands.**
   ```
   ssh orc 'bash -lc "bash ~/autonomous-cnt-growth/simulation/mlip/orc/orc_mlip.sh status prod1"'
   ```
   Post the tree (j1b **16307106**, j1c **16307107** then **16307108**, j2 **16307112**). Whatever is
   still pending or running stays on ORC for a later fetch; give its expected end from the J1 progress
   lines.
4. **The J1 checks on j1b and j1c,** for each set whose runs have all ended, so their reports go into the
   bundles (standard library only; if the login node's `python3` is older than 3.8, `module load
   miniforge3` first):
   ```
   ssh orc 'bash -lc "cd ~/cnt_hpc/mlip/campaigns/prod1 && python3 ~/autonomous-cnt-growth/simulation/mlip/orc/check_j1.py --campaign-dir . --set j1b --out-dir check/j1b"'
   ```
   and the same with `j1c`. They write `check/<set>/check_<set>.md`. A failed check doesn't stop the
   fetch; report it.
5. **Try both upload pages first** (on the runner). Check that the links are set without printing them:
   `for v in BOX_ORC_UPLOAD_LINK ONEDRIVE_ORC_UPLOAD_LINK; do [ -n "${!v:-}" ] && echo "$v set"; done`.
   Then:
   ```
   bash simulation/mlip/orc/orc_mlip.sh upload-test
   ```
   It installs Playwright if the runner lacks it, sends one small file, `ORC_upload-test_<UTC>.txt`, to Box
   (ticking "I agree to Box's Terms of Service") and to OneDrive, and prints what each page said. Exit 0
   means both pages confirmed.
   - If a page refuses the runner (HTTP 403 or 429, a captcha, "unusual traffic"), start the Pi rig as
     the blocked-site-search skill says (`tailscale status` shows the tailnet, then `rig.sh start`) and run
     `upload-test` again: it goes through the Pi at 16 Mbit/s and stops at any captcha, which is never
     solved. Stop the rig in a Bash call of its own when the uploads are done.
   - If Box fails at any other step, post the lines it printed (the step, and the "the form:" lines,
     which list the page's buttons and checkboxes and no link), leave Box out of this session's fetch
     with `env -u BOX_ORC_UPLOAD_LINK` in front of the fetch command, and go on. Don't look for other ways
     through the form, and tick nothing anywhere else. The same goes for OneDrive.
6. **Fetch** (on the runner, in one foreground command with a long timeout, never in the background):
   ```
   bash simulation/mlip/orc/orc_mlip.sh fetch prod1
   ```
   - It packs j1b's, j1c's and j2's finished runs and the campaign's new files on ORC, then takes the
     bundles one at a time while the runner's disk has room: sha256 checked, members checked and scanned,
     small files into `simulation/mlip/orc/results/prod1/files/`.
   - Each bundle goes into an artifact slot encrypted to both keys. Its first lines must say
     `artifact copies: encrypted to the ORC-data key and transcript key`; if they name any other key, stop
     and report. Each slot also gets `MANIFEST.csv.age`.
   - The plain bundle goes to Box, then OneDrive. A service that fails once is skipped for the rest of
     the fetch, and its bundles wait for the next.
   - The five bundles from the first session (`prod1_campaign_01`, `prod1_check-j1a_01`, `prod1_j1a_01`,
     `prod1_j1x_01`, `prod1_j3_01`) are copied again for their Box copy and their artifact copy to both
     keys; nothing new from them goes into the repo, and OneDrive doesn't get them again. The summary line
     should say "5 copied again for missing copies" (or say why not). Only if Sterling's comment asks for
     plain OneDrive copies of these five: blank their `onedrive` cells in `results/prod1/bundles.csv`
     before the fetch, and it sends them too.
   - It records everything only at the end. The round's new bundles are about 1.5 GB: minutes directly
     from the runner, but through the Pi each GB takes about 9 minutes per service. If the uploads go
     through the Pi, fetch in batches that fit the 60 minute limit on one command, for example
     `orc_mlip.sh fetch prod1 --max-bundles 3`, repeated until it says "0 left on ORC".
7. **Check what came back.** `grep -rlE "/home/|/run/user/[0-9]|[A-Za-z0-9-]\.byu\.edu" simulation/mlip/orc/results/prod1`
   prints nothing. In `results/prod1/bundles.csv`, every bundle has an `artifact` cell naming this run,
   and `box` and `onedrive` cells (the five earlier OneDrive cells name their `.age` files; every new cell
   ends in "plain"). `python .claude/skills/provenance/scripts/manifest.py check simulation/mlip/orc/results/prod1`
   says ok (fetch re-records `MANIFEST.json` itself). Then the README's "Checks on what comes back" for
   J1 (the two `check_<set>.md` tables) and J2 (C and H conserved; the census at 1 ps against the runner's
   10 ps run).
8. **Commit and report.** Commit `simulation/mlip/orc/results/prod1/` on the thread's branch, and add a
   row to `simulation/mlip/orc/results/README.md`: the date, this checkout's commit, the job ids, the
   checks' verdicts, what came back, and where the copies are. The final comment has:
   - what `upload-test` printed for each page (whether it confirmed, and what the page said);
   - the tree at the end of the session, and what is still on ORC;
   - the J1 check tables for j1b and j1c, and J2's checks;
   - **at the end, the data table** from `results/prod1/DATA.md`: per bundle, what it holds, its size, its
     sha256 and where each copy lives (ORC, the artifact and run, Box, OneDrive, the repo), and the
     artifacts table under it (each artifact's name and the sha256 of the `MANIFEST.csv` inside, which
     publishing needs).
9. **Rules:**
   - The thread and the run log are public. Post counts, job ids, trees and tables only.
   - Never post the ORC username, a home path or the numeric user id. Write `~/...`, and never print
     `~/.ssh/config`. `pack` scrubs bundles, and `tree` and `status` print no paths.
   - Never put a token on ORC, and never send `BOX_ORC_UPLOAD_LINK` or `ONEDRIVE_ORC_UPLOAD_LINK` there
     or print them.
   - The Terms of Service box is ticked only by `request_upload.py`, only on the Box page opened from
     `BOX_ORC_UPLOAD_LINK`. That authorization covers nothing else.
   - Through the Pi: nothing but the tunnel runs there, no sign-ins, and stop at any captcha.
   - Ask before deleting files on ORC or cancelling a job this session did not submit.
   - Publishing to Zenodo (CLAUDE.md, point 5) is not part of this session unless Sterling's comment asks
     for it.
   - Re-mint the GitHub token before minute 55 and each hour after
     (`python scripts/refresh_github_app_token.py`).

---

What comes after (not part of this session): if j1c or j2 were still running, a later session repeats
steps 1 to 8. Once the whole round is back, publishing follows CLAUDE.md's point 5: a review against byu-vcl
`transcripts-archive/REVIEW.md`, `REVIEW.json` (with the `manifest_sha256` from `results/prod1/artifacts.csv`)
in the artifact, and `orc-data.yml` with `mode: publish` for each artifact listed there. Nothing on ORC is
deleted; the bundles stay in `~/cnt_hpc/mlip/fetch/prod1/` as the ORC copy.
