# autonomous-cnt-growth

An autonomous instrument for growing carbon nanotube (CNT) forests, with in-situ characterization and
mechanical testing built in, and the proposal to fund it. Rob Davis (BYU Physics) leads as PI; Sterling
Baird (BYU ME) helps with the technical work. The likely vehicle is an NSF Major Research
Instrumentation (MRI) proposal. Sterling recalled the window as opening January 4 and closing January
29, 2027, which matches NSF's own first window under [NSF 27-500](https://www.nsf.gov/funding/opportunities/mri-major-research-instrumentation-program/nsf27-500/solicitation)
(due 5 p.m. local time; no limit on proposals per organization, so no BYU internal round). BYU's
internal Kuali routing deadline comes earlier; see the debrief's [`actions.md`](meetings/2026-12-08-davis-jensen-debrief/actions.md).

Start from [`meetings/2026-12-08-davis-jensen-debrief/corrected.md`](meetings/2026-12-08-davis-jensen-debrief/corrected.md):
it is the founding discussion, with every uncertain word flagged.
For where the design stands, read [`docs/overview.md`](docs/overview.md) (the integrated concept
as of the 2026-12-18 integration, with the open questions for Rob and Brian; option C, a hot-wall tube, is
the proposed reactor baseline, DEC-340 and DEC-390, while DEC-301's cold-wall cell stays open) and
[`docs/interfaces.md`](docs/interfaces.md) (what each subsystem assumes about the others, IF-01 to IF-25).

**National priorities.** The FY2028 R&D priorities memo (OSTP/OMB M-26-16, in
[`reference/policy/`](reference/policy/README.md)) is linked from NSF's MRI page. Its "Integration of AI
with Scientific Instrumentation" and mid-scale instrumentation passages describe this instrument almost
exactly (robotics, automated labs, closed-loop AI experiments, open interfaces and standard data
formats). Tie the science case, design choices and proposal text to the memo's sections where they
genuinely fit, quote it accurately with page numbers, and don't stretch it. The section-by-section
mapping, what not to claim and the requirements it implies (REQ-101 to REQ-107) are in
[`proposal/national-priorities.md`](proposal/national-priorities.md); the proposal-consistency-check
skill's `check_memo_quotes.py` checks every quote against the memo's page.

## Project ground rules

- **The design protocol is the LPBF one.** Follow the approach Sterling used for the laser powder bed
  fusion system in [`vertical-cloud-lab/digital-alloy-lab`](https://github.com/vertical-cloud-lab/digital-alloy-lab):
  concrete parts, a bill of materials with vendor, part number, link, price and lead time, costing, and
  an iterative design that checks itself against processing and assembly. Read how it was done there
  before inventing a new format.
- **Vendors:** consolidate on as few vendors as possible (DigiKey, McMaster-Carr and the like), because
  the build will be hundreds of line items. Link the fully specified part, never a family or configurator
  page.
- **The central question** (Rob's): what scientific questions need answering and can *only* be answered
  by this custom instrument, rather than by a commercial CVD system? Every design choice should trace
  back to one.
- **Never contact anyone** (vendors, Don Futaba, Taylor Sparks, Rob Davis, Brian Jensen or anyone else)
  and never post outside this repo. Draft the message, commit it under `outreach/`, and say it is ready
  for Sterling to send.
- **No financial approvals:** never place, approve or submit an order, quote request with commitment,
  requisition or spend authorization. Prepare it and stop.
- **Proposal prose** gets a cringe-filter pass ([`sgbaird/cringe-filter`](https://github.com/sgbaird/cringe-filter),
  `pip install cringe-filter`) before Sterling sees it. Use US spelling in everything you write
  (comments, commits, docs, figure labels, captions): color, aluminum, center, gray, modeling, license,
  -ize. Leave quotations, proper names and existing identifiers as they are.
- **Installs:** set `PIP_TIMEOUT=600` and `PIP_RETRIES=2` before `pip` or `conda` installs. CadQuery needs
  Python 3.12 (no `cadquery-ocp` wheel for the runner's default Python); see the cad-and-visualization skill.
- **Hand-offs:** this repo's workflow has no Onshape, 3D printer, Tailscale, lab Pi or BYU supercomputer
  credentials. Commit the file (STEP, STL, job script), then ask Sterling to hand the job to a byu-vcl or
  digital-alloy-lab run. Gated handles in those repos are described in words, never written literally.

## Autonomous prototyping

Agent skills in [`.claude/skills/`](.claude/skills/) cover the instrument from science question to
release. The shared records are one file each for the whole instrument (`requirements/questions.yaml`,
`requirements.yaml`, `risks.csv`, `decisions/decisions.csv`; id blocks by subsystem, REQ-951 and up
for integration). Each subsystem keeps its own BOM (`design/<subsystem>/bom.csv`,
`control/bom-control.csv`) because its model's checks read it; edit that file, then run
`python bom/rollup.py` to regenerate `bom/bom.csv` and `bom/cost.md` (`check_all.py` fails if they are
stale). Interfaces between subsystems are checked by `design/integrated/check_interfaces.py`, and the
integrated animation checks every motion before rendering (`design/integrated/animate_assembly.py`). Start with **autonomous-prototyping**: it gives the order, the self-check loop
(`python .claude/skills/autonomous-prototyping/scripts/check_all.py` runs every check that applies), the
repo layout and who decides what. The others, by when they apply:

| Skill | Use it when |
|---|---|
| requirements-and-risks | adding or changing a science question, requirement, number or hazard; before design freeze; writing the budget justification |
| proof-of-concept-tests | the physics or a fit is uncertain enough that a cheap test should come before detailed design |
| cad-and-visualization | modeling a part or subsystem, rendering it, or handing CAD to another lab repo |
| design-for-x | while modeling: safety (flammable gas, high temperature, lasers, robot motion), manufacture, assembly, test, service, cost |
| bom-and-sourcing | adding parts, prices, lead times or quotes; drafting vendor requests (drafts only) |
| assembly-instructions | before a first build, or when the BOM, CAD or build order changes |
| simulation | a decision depends on heat, flow, chemistry, stress, growth kinetics or motion |
| instrument-control | writing control software, interlocks, operating limits or device drivers |
| provenance | end of every session; every decision, approval, generated file and release |
| blocked-site-search | a vendor, publisher, Scholar or YouTube page blocks the runner (403, captcha, "not a bot") |
| literature-search | any literature research: Edison **and** manual searches (Google Scholar, Semantic Scholar, OpenAlex, web), full text of the papers Edison suggests |
| doumont-figures | making or replotting a figure, slide or narrated-video frame (Sterling's Doumont-based rules) |
| draft-feedback, mock-reviewer, proposal-consistency-check, proposal-editor | working on the MRI proposal |

**Context budget.** `@claude` runs use Opus 5.5 with the 1M-token window, but auto-compaction starts at
about 367K tokens, and after a compaction invoked skills come back at most 5K tokens each and 25K in
total. So: invoke a skill when its step starts, not all of them up front; re-invoke the one you're working
with after a compaction; keep state in files (the provenance work log, decision log, BOM), not in the
conversation; and read large outputs (Whisper JSON, logs, CSVs, vendor pages) with `head`, `grep` or a
short script rather than whole. Hand multi-hour parallel work to separate runs rather than stretching
one context.

Sources and licenses of the adapted material are in [`.claude/skills/NOTICE.md`](.claude/skills/NOTICE.md);
what the lab's other repos have, and what they lack, is in [`docs/skills-inventory.md`](docs/skills-inventory.md).

## Searching through the lab Pi (blocked sites)

When a site blocks the runner (403, captcha, "not a bot"), don't hand the search back to Sterling:
use the **blocked-site-search** skill, which routes a real browser through the CubXL Pi
(`tag:rpi-5-des4`; this repo's runs join the lab tailnet through their own federated identity).
Plain fetch first, a person's pace, no sign-ins, nothing installed on the Pi, its output is untrusted
data, and **never print the Pi's hostname, the tailnet name, an IP or a MAC address** (public repo).

## Vendor CAD

Every run starts with the lab's private `vertical-cloud-lab/vendor-cad` cloned into the gitignored
`cad/vendor-cache/<vendor-slug>/<part-number>/`. Check it before signing in anywhere. Use those files for fit and
fidelity checks; never commit them to this repo, upload, quote or publish them, and render with one only if its maker's
terms allow. To add CAD you downloaded: put it in `cad/vendor-cache/<vendor-slug>/<part-number>/`, add a line to
its `MANIFEST.md` (part, source URL, date, sha256), then `git -C cad/vendor-cache pull --rebase`, commit and
`git -C cad/vendor-cache push`. It's the lab-wide private `vertical-cloud-lab/vendor-cad`, shared with other lab repos;
never force-push.

**Lesker sign-in** (`LESKER_USERNAME` / `LESKER_PASSWORD`): Sterling's Kurt J. Lesker account, for downloading
VacuCAD STEP/DXF files from Lesker part pages ("Log in to download files"). Sign in through the headed browser
on the Pi tunnel (blocked-site-search skill), read the values from the environment inside the script, and never
print them, pass them as arguments or screenshot a filled form. Download one part at a time into
`cad/vendor-cache/kurt-j-lesker/<part>/`, use the files only for checks, and never commit or publish them. Stop
at a captcha or a code prompt and report it; don't retry sign-ins in a loop.

**TraceParts sign-in** (`TRACEPARTS_USERNAME` / `TRACEPARTS_PASSWORD`): Sterling's TraceParts account, for
vendor CAD hosted on traceparts.com (Swagelok and other catalogs). Same rules as the Lesker sign-in: headed
browser on the Pi tunnel, values read from the environment inside the script and typed with
`xdotool type --file -`, never printed, passed as arguments or screenshotted in a filled form. TraceParts uses
MTCaptcha; if one appears, stop and report it (never solve it). Files go to
`cad/vendor-cache/<vendor-slug>/<part>/` for checks only. Add new files to the cache as above.

**MKS sign-in** (`MKS_USERNAME` / `MKS_PASSWORD`): Sterling's mks.com account, for CAD on MKS Instruments product pages
(Baratron manometers, valves, gauges). Same rules as the Lesker and TraceParts sign-ins: headed browser on the Pi
tunnel, `xdotool type --file -` from the environment, never printed or screenshotted in a filled form, stop at any
captcha or code prompt, cache only, encrypted hand-over.

## YouTube uploads (renders, animations, build videos)

`YOUTUBE_UPLOAD_TOKEN_PICKLE_B64` uploads to the **BYU Vertical Cloud Lab** channel; it can't edit,
unlist or delete, so the privacy set at upload sticks. `python youtube/yt_service.py upload clip.mp4
--title "..."`. **Sterling's rule:** a finished cut goes up public without notifying subscribers (the
default); a preliminary or partial one `--privacy unlisted`; never private; `--notify` only when asked.

## Transcribing recordings

Audio goes up as a release asset (tag `recordings-<YYYY-MM-DD>`), never committed to the tree. Lessons
from Sterling's earlier Whisper work (`sgbaird/byu-finances`, `scripts/recorder/README.md`):

- Pixel Recorder `.m4a` files carry Recorder's own word-level transcript in a timed-metadata (`mett`)
  track next to the audio. Compare against it, since each catches speech the other misses.
- Use faster-whisper `large-v3`, int8, beam 5. On the 2-vCPU runner it runs at about 1x real time.
- `condition_on_previous_text=False` avoids repetition loops. A one-sentence punctuated `initial_prompt`
  or hotwords keeps punctuation, but it can leak into quiet stretches as fake segments: compare word
  counts per 20 s window against the other transcript and re-run flagged windows with no prompt and no
  VAD.
- faster-whisper 1.2.1 passes `av.open(metadata_errors=...)`, which PyAV 19 rejects: decode with ffmpeg
  to a float32 array and pass that in.
- An **intent and context correction** pass fixes mishearings using what the speaker clearly meant and
  what the project is about (names, instruments, acronyms), and flags every guess in a table instead of
  silently changing meaning.

## BYU supercomputer (ORC)

A comment from Sterling with the ORC handle (the plain handle with `-orc` added) starts the `claude-orc` job in
`.github/workflows/claude.yml`: a session with an open SSH connection to BYU's Office of Research Computing. The run
waits in the `byu-rc` environment until he approves it. A 6-digit verification code he types in the approval's comment box is tried first; if there
is none or it has expired, the job asks in the thread, where a new comment holding just a fresh code (or an edit to
his earlier one) works for 15 minutes. Then it logs in
with the environment's password. The session gets the open connection, never the password, and needs none. The job is
copied from digital-alloy-lab and byu-vcl; byu-vcl has the worked helper: `hpc/byu_rc/orc.sh` and its README there show the setup, a CPU job
array, a GPU job, status polling and fetching results, and are the pattern to follow here. Name the handle in words
only: never write it with its at-sign in a comment, commit or file (the job's own `contains()` checks are the one
exception).

- Run commands as `ssh orc 'bash -lc "<command>"'`. The login shell (`-lc`) is what puts `sbatch`, `squeue` and
  `module` on the PATH. It also prints a banner of tips on stdout first, whose color codes run into your command's
  first line, so match what you need in the output rather than taking whole lines.
- Check the connection with `ssh -O check orc`. If it is gone, say so in the thread and stop; Sterling starts a new ORC
  session. Do not try to log in yourself, and do not ask for the password or a code.
- Keep this repo's work on ORC in `~/cnt_hpc`, with a partial clone of this repo in `~/autonomous-cnt-growth`, apart from
  byu-vcl's `~/byu-vcl` and `~/vcl_hpc`. Sessions from different threads can run at once (one per thread), so each
  works in its own folder, `~/cnt_hpc/runs/<thread>-<run id>` (the job's prompt names it), with its own worktree:
  `git -C ~/autonomous-cnt-growth worktree add -q --detach <folder>/repo <commit>`. Never check out a branch in the shared clone or change another session's folder; shared installs
  (environments, downloads) stay where they are.
- While another run is still pushing to a PR, post the `@claude-orc` ping on its issue instead: the Claude action won't
  start a PR run once commits land after the ping, so a slow approval ends it. Start the ORC session's branch from the
  PR's head and merge it into the PR afterwards.
- What byu-vcl's first run found (2026-12-06): CPU jobs with no constraint land on partition `m8` (older Intel Xeons);
  `CONSTRAINT=zen3` asks for the AMD nodes on `m12`. GPU jobs ran on `m13l` (NVIDIA L40S, 46 GB), whose nodes have
  NVIDIA's Vulkan and EGL drivers. Set no QOS and let ORC choose: the `test` QOS takes at most 3 submitted jobs per
  user, and the L40S partition accepts only the `gpu`, `gstandby` and `standby` QOSes. Docker is not available on the
  nodes, so a job that runs in Docker on a runner (OpenFOAM, for example) needs another way in; check `module avail`
  first.
- Bring results back with `scp orc:cnt_hpc/<path> <dest>` and commit them on the thread's branch.
- The repository is public and so is this run's log. Keep ORC output in the thread short (counts, job ids, summary
  tables) and leave out the ORC username, home directory paths and the numeric user ID (`/run/user/<uid>`): write
  `~/...`, and never print `~/.ssh/config`, which holds the username.
- Ask before anything that deletes files on ORC or cancels jobs you did not submit in this session.
- The GitHub token rules above still apply: re-mint before minute 55 with `python scripts/refresh_github_app_token.py`.

### ORC provenance and data retention

Every ORC result must be reproducible and its data kept, not just its summary.

1. **Keep everything a result depends on.** For each job, keep:
   - the commit, the exact inputs and Slurm script, and the seeds;
   - the environment lock (`pip freeze` or `conda list --explicit`, `module list`, CUDA and driver versions, GPU model);
   - every model, potential or mesh file, with its sha256;
   - the Slurm log, restart and checkpoint files, and the intermediate outputs;
   - trajectories or field outputs at a stated cadence;
   - the analysis scripts with their outputs.

   Save by default. Drop something only for size, and record what was dropped and why.
2. **Provenance files.** Each job writes `PROVENANCE.json` with: the job id, partition and node type, start and end UTC, the commit, the command line, the hash of the environment lock, and every input and output with its size and sha256. Each campaign keeps a `MANIFEST.csv` listing every file and every place a copy lives.
3. **Where data goes, by size:**
   - **Up to about 50 MB per campaign:** in the repo, under the results folder.
   - **Larger:** pack per job (`tar --zstd`, at most about 5 GB per bundle, sha256 in the manifest). Then put the bundles in a public archive: a Zenodo dataset record per campaign (up to 50 GB), or a public Hugging Face dataset for larger or many-file sets. Use CC-BY-4.0, and put the DOI or URL in the manifest and the results README. Keep a backup copy in the lab's OneDrive folder, through its upload-only "Request files" link.
   - **Very large raw data not worth publishing:** the lab's Box folder "VCL ORC data" (BYU Box: no quota, 150 GB per
     file), through its upload-only File Request page (`BOX_ORC_UPLOAD_LINK`, in the `byu-rc` environment). The
     OneDrive request link (`ONEDRIVE_ORC_UPLOAD_LINK`) is the second copy. Upload the bundles plain (both folders are
     private and upload-only) with headless Chromium from the runner. Box's upload page requires ticking "I agree to
     Box's Terms of Service" before Submit; Sterling authorized runs to tick it for these uploads to his own "VCL ORC
     data" folder (2026-12-12). That covers this checkbox on this page only, not any other site's terms. If Box or OneDrive refuses the runner (403, captcha, "unusual traffic"), send the same
     upload through the CubXL Pi tunnel (blocked-site-search skill) at a capped rate, and stop at any captcha. Never
     print either link or send it to ORC.
   - **ORC scratch and home** are working space, not the archive. A file counts as kept only when a copy with a matching sha256 is in one of the places above.
4. **The path:** bundles come back over the session's existing `ssh orc` connection to the runner, in chunks that fit the runner's free disk (check `df` first), and are uploaded from the runner. Never put a token on ORC: its login nodes are shared, and command lines are visible there.
5. **Publishing, no click needed:** review the data against byu-vcl `transcripts-archive/REVIEW.md` (lab members' and Sterling's names are fine), put `REVIEW.json` in the artifact, and dispatch `orc-data.yml` with `mode: publish`. It publishes only if the redaction gate passes, and otherwise leaves a draft. Past 50 GB, use `zenodo: false` with `hf_repo`.
6. **Scrub before anything leaves ORC:** no ORC username, home paths, numeric user id, full hostnames or e-mail addresses (git author lines too; any e-mail fails the gate). Run the repo's scrub or scan on every bundle.
7. **Report:** end each ORC report with a data table: what, size, sha256, and where each copy lives (repo path, Zenodo draft, Hugging Face, OneDrive).

**Public archive workflow (2026-12-11):** `.github/workflows/orc-data.yml` (manual dispatch) calls the lab's `zenodo-dataset.yml` in the `orc-data` environment (never `byu-rc`). It decrypts the run's `*.age` artifacts with `ORC_DATA_AGE_IDENTITY`, checks them against `MANIFEST.csv`, and makes or updates a Zenodo dataset record (`ZENODO_DATASET_TARGET` is `production`), publishing it with `mode: publish` as in point 5.

**Encryption rules for ORC bundles:**
- **Actions artifacts** (the repo is public): encrypt each bundle to both keys, `age -r "$ORC_DATA_AGE_RECIPIENT" -r <transcript recipient>`. `ORC_DATA_AGE_RECIPIENT` is a repo variable.
- **Box and OneDrive copies:** upload them **plain**. Those folders are private and upload-only.
- **`MANIFEST.csv`:** its sha256 values are always of the plain files.
- **Very large campaigns:** send the bulk only to Box and OneDrive. As artifacts, send only what a Zenodo record will hold (50 GB or less).

## `@claude-super`

`@claude-super` (Sterling only) runs a session that *plans* `@claude` hand-offs to other threads in
this repo. A separate job shows every planned ping verbatim in the run summary; Sterling approves the
dispatch job in the `claude-super` environment (Review deployments), and only then are the pings posted
as `vcl-bot[bot]`, each starting an ordinary `@claude` run. Same design as byu-vcl; see the header of
`.github/workflows/claude-super.yml`.

- In a regular `@claude` run, never write the literal handle `@claude-super` in a comment, ping, issue or
  file: it starts the gated workflow. Describe it in words ("the super-Claude workflow").
- **This repo is public.** Commit nothing private: no emails or contact details, budgets from quotes
  marked confidential, unpublished results from Rob's group, student information, or credentials. Also
  keep out (from digital-alloy-lab's list): names of individual staff at vendors and partner companies
  (use their role), partner business specifics (quoted prices marked confidential, rates, license
  terms), signed letters and CVs, private share links, and third-party publisher PDFs (link the DOI).
  Files that must stay private go in `private/`, which `.gitignore` excludes. Ask Sterling before adding
  anything you're unsure about.

## Coding Agent

- In your comment replies, avoid using #<numeral> style info, such as "#1", unless you're specifically referring to an issue or pull request, since this auto-formats as an issue or PR link. Instead, state "No. 1" or "number 1" etc.
- Be cautious with `~` ("approximately") since if you use it too many times it starts causing strikeout formatting in markdown previews
- Include plots directly in your comment reply via `![image name](https://github.com/<user/org>/<repo>/blob/<shortened-commit-hash>/<filename>?raw=true)`. Truncate the commit hash to the first 7 characters only. For example, `https://github.com/AccelerationConsortium/evaluation-metrics/blob/52754e7/scripts/bo_benchmarks/demonstrations/branin_campaign_demonstration_results.png?raw=true`. For provenance, ensure you use the shortened (7-character) commit hash, not the branch name
- If you mention files in your comment reply, add direct hyperlinks based on the shortened (7-character) commit hash
- IMPORTANT: Never echo/grep/print environment secrets. These should never be exposed in your terminal history or other outputs

### Opening a new PR from a run started on a PR

The action's push wrapper (`git-push.sh`) only updates the branch the run
started on, so on an open PR it can't create a branch for separate work. When
the request calls for a new PR (a spin-off, a stacked PR, work that doesn't
belong in this PR's diff), Sterling authorizes this, and it is not a
workaround of the action:

1. Commit the work on a local branch (base it on `main`, or on this PR's branch
   for a stacked PR).
2. `bash <(git show origin/main:scripts/push_new_branch.sh) claude/<slug>`.
   This runs main's copy, which older PR branches don't have and a PR can't
   change. It only creates new `claude/*` branches: it refuses any other name
   and any branch that already exists, and never overwrites.
3. `gh pr create --head claude/<slug> --base <main or this PR's branch>`, and
   link the new PR in your comment.

Everything else keeps the wrapper's rule: never push to `main`, to a person's
branch or to another existing PR's branch, and never force-push. Use the
wrapper for pushes to this run's own branch as usual.

### The GitHub token dies at minute 60 (push early, re-mint to continue)

The GitHub App token a session starts with (`GITHUB_TOKEN`/`GH_TOKEN` in the
session environment, and embedded in the origin remote URL) expires exactly 60
minutes after the Run Claude Code step starts. The session keeps running, but
`git push` fails, `gh` fails, and the MCP tool that updates the progress
comment fails, all with 401, so from the outside the session goes silent while
finished work stops landing.

- Push and update the tracking comment early and often. Treat minute 50 as the
  deadline for anything that must reach GitHub, in case recovery fails.
- At the first 401 from a push or `gh` call (or proactively around minute 55),
  run `python scripts/refresh_github_app_token.py`. It re-runs the action's
  own OIDC exchange, saves a fresh one-hour token to `/tmp/.ghtok` (mode
  0600), and re-points the origin remote at it, so plain `git push` works
  again. Validated live on a 125 minute session that re-minted hourly.
- `gh` keeps reading the dead token from the environment, so prefix each call:
  `GH_TOKEN=$(cat /tmp/.ghtok) gh ...`. Separately, `DEFAULT_WORKFLOW_TOKEN`
  is a distinct token that lasts the whole job and works for reads at any age.
- The MCP comment tool cannot be re-keyed mid-session. After a re-mint, update
  the tracking comment over REST instead: write the body to a file and run
  `GH_TOKEN=$(cat /tmp/.ghtok) gh api -X PATCH
  repos/$GITHUB_REPOSITORY/issues/comments/<comment-id> -F body=@that-file`.
- A re-minted token also lives one hour, so re-run the script each hour it is
  needed. Never echo, log, or commit a token value; the script prints only
  statuses and lengths.

## Edison Scientific

When waiting on an Edison task in GitHub Actions, NEVER run the polling script in the background (run_in_background, nohup, &) — the runner is destroyed the moment you post your final comment, killing background processes. The Monitor tool counts as background and dies the same way, and the harness blocks the shell `sleep` builtin in foreground Bash calls. Put the wait inside ONE blocking Python call (a loop of `client.get_task(...)` and `time.sleep(240)` until the status is final), run as a single foreground Bash call with an explicit long timeout (up to 3600000 ms); digital-alloy-lab's CLAUDE.md has the snippet. Do not post your final comment until results are fetched and committed, or ~45 minutes of wall-clock have elapsed — in which case commit the task-id file and state that a follow-up @claude comment is needed to fetch. If you need to upload files, use analysis query type. See the docs: https://edisonscientific.gitbook.io/edison-cookbook/edison-client. Here is the endpoint you should use: https://api.platform.edisonscientific.com. The API key is `EDISON_PLATFORM_API_KEY`. Don't expose this secret, e.g., by echoing or grepping it. Pass the API key in explicitly:

```
from edison_client import EdisonClient, JobNames
client = EdisonClient(api_key=EDISON_PLATFORM_API_KEY)
```

Whenever you retrieve results (either during the current agent session or during the next session), make sure to fetch and commit all artifacts associated with a trajectory.

If using Edison Analysis, refer to https://docs.edisonscientific.com/edison-client/file-management#upload for instructions on how to upload files. If able to use Context7, to better inform use of EdisonClient, see https://context7.com/future-house/edison-client-docs/llms.txt?tokens=10000
