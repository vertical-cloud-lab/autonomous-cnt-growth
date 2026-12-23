# Option C's transients on ORC (`transc1`): the fetch, session of 2026-12-23

Issue 84's ORC session (run 51214969545) fetched the transient campaign that the 2026-12-18 session
([`orc-session-2026-12-18.md`](orc-session-2026-12-18.md)) left running. It worked in
`~/cnt_hpc/runs/84-51214969545`, with its own partial clone and worktree at `main`'s `1014b72`: `A-transc1` here, and
`B-twin` for the twin ([`../../../twin/orc/session-2026-12-23.md`](../../../twin/orc/session-2026-12-23.md)).

It read session 84-49981721876's folders and changed them only as that note's fetch item 1 asks:
- it closed the 8 timed-out runs' provenance records;
- `pack.py` wrote the campaign's `MANIFEST.csv` and the `fetch/transc1/` folder.

Nothing on ORC was deleted, and no job this session didn't submit was cancelled. Everything is simulated. The
session's scripts are in
[`transient-c/orc/results/transc1/session-2026-12-23/`](transient-c/orc/results/transc1/session-2026-12-23/).

## What survived

Everything. The campaign folder in the group's autodelete scratch still held all 134 entries: 38,031 files, about
29 GB. Nothing had been purged five days after the runs ended.

File counts before anything was submitted (limits 2M):
- home: 1,865,295;
- group autodelete: 207,704;
- user autodelete: 2,000,649, still over its limit and not used.

## How the runs ended

`sacct` for the 2026-12-18 lists:

| List | Job | Completed | Hit the time limit | Other |
|---|---|---|---|---|
| prep (rerun) | 16502532 | 1 | | |
| steady | 16502533 | rows 0 to 3 and 5 (43 to 55 min) | row 4, the medium-mesh start (4 h) | |
| transient | 16502534 | 16 (12 min to 1 h 34 min) | rows 0, 5, 10 and 15: the four heat-ups at 20 °C/min (12 h) | |
| checks | 16502535 | 4, the BYU-style switch (18 min); 5, the heat-up at 10 °C/min (1 h 59 min) | 0 to 2: the center's load with 1 s and 4 s windows and with explicit coupling (16 h) | 3, the medium-mesh load, cancelled when row 4 timed out |

**No window in any run hit 8 implicit iterations without converging.**

| Runs | Windows | Implicit iterations | Most in one window |
|---|---|---|---|
| Steady starts (4 coarse, BYU-style) | 40 | 50 to 51 (BYU 64) | 5 |
| Cold loads (4) | 300 of 2 s | 382 to 386 | 4 |
| Warm loads (4) | 300 of 2 s | 360 to 364 | 4 |
| Gas switches (4, BYU-style) | 150 of 2 s | 154 to 155 (BYU 158) | 3 |
| Cool-downs (4) | 270 of 20 s | 541 | 3 |
| Heat-up at 10 °C/min | 560 of 10 s | 1,002 | 4 |
| Heat-ups at 20 °C/min (4, stalled) | 329 of 330 of 10 s | 551 to 565 | 4 |
| Load, 1 s windows (stalled) | 599 of 600 | 720 | 4 |
| Load, 4 s windows (stalled) | 149 of 150 | 207 | 4 |
| Load, explicit 4 s (stalled) | 149 of 150, one exchange each | – | – |
| Medium-mesh start | 4 of 40 | 12 | 5 |

**Seven runs stalled in their last coupling window and hung until Slurm's limit.**
- The four heat-ups at 20 °C/min stopped between 07:01 and 07:17 UTC and were ended at 18:14.
- The three load checks stopped between 06:45 and 07:13 and were ended at 22:30.
- In each one, CalculiX finished its last step, while OpenFOAM's log ends at the next-to-last window's "All
  converged" and never starts the last window.
- The finished runs end with OpenFOAM's "Finalising parallel run". Every run uses preCICE's `max-time` (3,300 s,
  600 s), and the heat-up at 10 °C/min, with the same 10 s windows, finished, so the cause is not settled.
- About 720 core-hours went to the hangs (7 runs on 8 cores, 11 to 16 h each).

Before the next coupled campaign:
- add a watchdog to `coupled.py` that ends the pair when neither log has changed for 20 min and then runs the post
  step;
- try `max-time-windows` in place of `max-time`.

The medium-mesh start ran at about 18 min per implicit iteration (the CalculiX radiation solve) and was still
running at its limit.

**Closing the 8 records.** Slurm ended these 8 tasks before `tc.sbatch` reached its post step and `prov end`, so their
`.meta/PROVENANCE.json` were unwritten. [`close_timeouts.py`](transient-c/orc/results/transc1/session-2026-12-23/close_timeouts.py)
closed each open segment:
- end time from `sacct`'s End, exit 124, state `failed`;
- a `timeout` field with the windows done and planned and the newest file's time;
- a note that the outputs are partial;
- the inputs hashed.

It ran inside the pack job (16645920).

## The post step these runs never got

`tc.sbatch` runs its post step only when `coupled.py` exits 0, and it never ran `post_c.py` on the one-way
comparisons. So this session ran it in a shadow campaign: per-case links to the old `run.json`, `solid/` and
`fluid/`, so nothing was written into the old campaign.
- [`post_partial.sbatch`](transient-c/orc/results/transc1/session-2026-12-23/post_partial.sbatch), array 16646417:
  `post_c.py` on the 7 stalled runs and the medium start, and `stress_c.py` on the four heat-ups at
  `tc.sbatch`'s times. Its 3,300 s is the field at 3,290 s, the last finished window.
- [`post_oneway.sbatch`](transient-c/orc/results/transc1/session-2026-12-23/post_oneway.sbatch), array 16646567:
  `post_c.py` on the 8 one-way runs (the gas frozen at the steady start, or left out).

All 16 finished with exit 0, each with its own `PROVENANCE.json` (job `transc-postpartial` or `transc-postoneway`).
A first try (16646339) ran the same steps but wrote no records, because the session's worktree lacked run 11's tools.
Its outputs are byte-identical to the second try's (24 summaries and 50 stress results compared), so they stay in
scratch (`transc1post`) and are not archived.

**`tc.sbatch`'s `.meta` folders have no stress summary.** It copies `out/{coupled,unload,stress}/<name>*` into
`<case>.meta/` in one `cp`. The stress summary has the same name as the coupled summary, and `cp` won't overwrite a
file it has just created. The summaries were still in the old session's worktree (in home, not in any bundle), and
the repo copy below takes them from there.

## Packing and fetching

| Step | Job or run | What |
|---|---|---|
| Pack `transc1` | 16645920 (m9, 17 min) | Run 11's `pack.py` with the parallel scan (C-sweep's `pack_local.diff`), 8 threads: 9 bundles, 38,031 files, 6.2 GB compressed |
| Fetch `transc1` | runner, 04:04 to 04:26 UTC | 9 bundles: sha256 checked, every member checked against the bundle's list and scanned for private strings; plain copies to Box and OneDrive (9 and 9 confirmed by the pages); encrypted to the ORC-data key and the transcript key into `orc-data-01` (6 bundles) and `-02` (3) |
| Pack `transc1partial` | 16646529, 16646661 | 3 bundles: the stress decks and summaries of the post step above |
| Fetch `transc1partial` | runner | Its own outbox, with slots 01 and 02 holding sparse placeholders, so it opens `orc-data-03` and can't rewrite `transc1`'s `MANIFEST.csv.age` |
| Small files | runner | The brief's step 5 files, gathered on ORC by [`collect_small.py`](transient-c/orc/results/transc1/session-2026-12-23/collect_small.py), scrubbed, scanned and listed with sha256 |

## What the runs say

[`transient-c/orc/compare_transc1.py`](transient-c/orc/compare_transc1.py) writes the brief's step 6 table,
[`compare.md`](transient-c/orc/results/transc1/compare/compare.md).

- **Implicit coupling doesn't move any answer by 2 K or 0.3 MPa.** At all four points:
  - the cold load's time to come within 2 K of steady: 5.69 to 6.26 min (runner 5.75 to 6.34);
  - the window flat's lowest outer temperature: within 0.4 K, at 56 to 60 s;
  - its peak tension: 2.91 to 3.22 MPa, within 0.03 MPa of the runner's;
  - the switch step: 0.08 to 0.16 K larger;
  - the cool-down to 300 °C: within 0.05 min;
  - the heat-up's time to come within 2 K: 0.4 min earlier.

  The coupon's history differs in the first seconds: the runner's explicit 4 s windows are 11.5 K behind at 4 s and
  4 K at 54 s. ORC's own explicit 4 s run reproduces the runner's within 0.24 K, so that difference is the coupling
  scheme alone.
- **Window size:** 1 s against 2 s windows moves the coupon by at most 2.0 K (at 3 s) and the time to 2 K by 2 s;
  4 s windows move it by up to 3.4 K (at 80 s) and the time to 2 K by 5 s.
- **New cases:**
  - The warm carrier (from the stroke's 290 to 335 °C) settles in 5.0 to 5.6 min, 0.7 min sooner than a cold one.
    The window's dip is 20 to 23 K shallower, the sled's peak tension is 1.5 MPa against 2.7 to 2.9, and the
    window flat peaks at 2.85 to 3.17 MPa.
  - The heat-up at 10 °C/min settles 2.6 min after its ramp ends.
  - The BYU-style switch (hydrogen first) cools the coupon by 1.0 K instead of 1.9.
  - At 1,700 sccm and 725 °C, the first heat-up and cool-down run at that point settle in 38.8 min and reach 300 °C
    in 45.6 min.
- **One-way models:** with the gas frozen, the coupon is up to 72 to 73 K warm at 1 min and settles 1.4 to 1.6 min
  early; with radiation only, it is up to 40 to 42 K cool and settles within 3 s of the two-way runs. This is the runner's finding at all four
  points.

**The medium-mesh case is not worth its 130 core-hours now.**
- Every answer above moves by less than its threshold between schemes and window sizes.
- C's steady grid moved the coupon by at most 0.5 K and the tension by 0.01 MPa between the coarse and medium meshes.
- The medium start's 4 windows say nothing about its steady state.
- The largest open uncertainty is the coupon's absolute offset from the set point: 12 to 25 K, set by the unmeasured
  furnace profile and the 9 K gap between the coupled and steady models. POC-301's thermocouple measures that.

If the medium mesh is wanted later, run only the steady start, with a cheaper radiation solve on the medium solid
mesh, not the load check.

## ORC files

| | Start (03:46 UTC) | End (04:31 UTC) | Limit |
|---|---|---|---|
| Home | 1,865,295 | 1,879,116 | 2,000,000 |
| Group autodelete | 207,704 | 257,363 | 2,000,000 |
| User autodelete (not used) | 2,000,649 | 2,000,649 | 2,000,000 |

- The session's folder in home holds 13,815 entries: its partial clone and worktree at `1014b72`, the scripts and
  logs, and the run-11 tools.
- In the group scratch it added:
  - the twin's 12 job worktrees, about 40,000 files;
  - the shadow post campaigns, about 1,700 files;
  - `fetch/transc1partial/`.
- Left in scratch for the purge:
  - `transc1post`, the first post try's byte-identical copy;
  - both campaigns' `fetch/` bundles.
- The shared clone `~/autonomous-cnt-growth` was `7820f96` at the start and at the end.

## Data

| What | Size | sha256 | Where |
|---|---|---|---|
| 9 `transc1` bundles | 6.2 GB (38,031 files, 37 GB unpacked) | in [`bundles.csv`](transient-c/orc/results/transc1/bundles.csv) | Actions artifacts `orc-data-01` and `-02` of run 51214969545 (two keys, 90 days); Box "VCL ORC data"; the lab's OneDrive folder; ORC group scratch (autodelete) |
| 3 `transc1partial` bundles | 55 MB | in [`partial-post/bundles.csv`](transient-c/orc/results/transc1/partial-post/bundles.csv) | `orc-data-03` of run 51214969545; Box; OneDrive; ORC group scratch |
| Each file's size and sha256 | 13.5 MB | `MANIFEST.csv`: `38d986f4…` | [`results/transc1/MANIFEST.csv`](transient-c/orc/results/transc1/MANIFEST.csv) |
| The brief's step 5 files | 294 files, 6.7 MB | in `SMALL_MANIFEST.csv` and `SMALL_MANIFEST_oneway.csv` | [`results/transc1/out/`](transient-c/orc/results/transc1/out/) and [`cases/`](transient-c/orc/results/transc1/cases/) |

A Zenodo record (the brief's step 7) is still to do: review against byu-vcl's `transcripts-archive/REVIEW.md`, add
`REVIEW.json`, and dispatch `orc-data.yml` with `mode: publish` for artifacts 01 to 03 within 90 days.
