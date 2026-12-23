# `transc1` on ORC: option C's transients

Option C's transients (this folder's brief, `../../BRIEF.md`) were submitted by issue 84's ORC session (run 49981721876)
on 2026-12-18 in `~/cnt_hpc/runs/84-49981721876/D-transient`, and fetched whole by issue 84's ORC session
51214969545 on 2026-12-23. Everything is simulated.
- [`../../../../orc-session-2026-12-18.md`](../../../../orc-session-2026-12-18.md) has the submission, the job
  table and the start states.
- [`../../../../orc-session-2026-12-23.md`](../../../../orc-session-2026-12-23.md) has the fetch, how each run ended,
  the stalled runs, the post step this session added, the findings and the data table.

## What is where

| What | Where |
|---|---|
| Every file of the campaign (38,031 files, 37 GB raw), in 9 zstd bundles (6.2 GB) | Actions artifacts `orc-data-01` (6 bundles, 4.6 GB) and `-02` (3, 1.6 GB) of run 51214969545 ([`artifacts.csv`](artifacts.csv)), age-encrypted to the ORC-data key and the archive key, each with the `MANIFEST.csv` (sha256 `38d986f4…`) inside; plain copies in the Box "VCL ORC data" folder and the lab's OneDrive folder; ORC's group scratch (autodelete, so not a keeper) |
| Each file's size and sha256, and the bundle it is in | [`MANIFEST.csv`](MANIFEST.csv) |
| Each bundle's size, sha256 and copies | [`bundles.csv`](bundles.csv), [`DATA.md`](DATA.md) |
| Each case's `PROVENANCE.json`, env locks, Slurm script and segment records, and each bundle's own file list (`<job>.BUNDLE-NN.json`) | [`files/`](files/) |
| The brief's step 5 files: the post steps' per-window CSVs and summaries, gas heat flows, stress and unload JSONs | [`out/coupled/`](out/coupled/), [`out/stress/`](out/stress/), [`out/unload/`](out/unload/) |
| Each case's `post.json` and preCICE iteration and convergence logs | [`cases/<case>/`](cases/) |
| Where each of those came from on ORC, with the sha256 of the original and of the scrubbed copy | [`SMALL_MANIFEST.csv`](SMALL_MANIFEST.csv), [`SMALL_MANIFEST_oneway.csv`](SMALL_MANIFEST_oneway.csv) |
| The post step for the 7 stalled runs, the medium start and the 8 one-way runs (campaign `transc1partial`: 3 bundles, 55 MB) | [`partial-post/`](partial-post/): its records, as `pack.py` writes them; bundles in `orc-data-03` of run 51214969545, Box and OneDrive |
| The runner-against-ORC table (the brief's step 6) | [`compare/compare.md`](compare/compare.md) and `compare.json`, from `../../compare_transc1.py` |
| The 2026-12-18 session's job list and smoke tests | [`session-2026-12-18/`](session-2026-12-18/) |
| The 2026-12-23 session's ORC scripts (closing the timed-out records, the post step, the small-file gathering, the packs and fetches) | [`session-2026-12-23/`](session-2026-12-23/) |

`DATA.md` says the repo copies are "under `simulation/mlip/orc/results/transc1/files/`". That line is hardcoded in run
11's `pack.py`; the files are in this folder's `files/`. `MANIFEST.json`'s command names run 11's MLIP fetch for the
same reason. This folder's own record of what made each file is the session note.

### Where the small files came from

- `out/` comes from the post steps' outputs, which `tc.sbatch` wrote into session 84-49981721876's worktree (in home).
  The bundles don't hold that worktree, so `out/` and the bundles' `.meta` copies are separate records.
- The `.meta` copies lack the stress summaries: `tc.sbatch` copies `out/{coupled,unload,stress}/<name>*` in one
  `cp`, and the stress summary has the same name as the coupled one.
- For the 8 runs that stopped before their post step, and for the 8 one-way runs, `out/` and `cases/` hold this
  session's post step (arrays 16646417 and 16646567).
- 16 files held the ORC home path and were scrubbed with run 11's `provenance.py scrub` before they left ORC (the
  `scrubbed` column).
- Two gas heat-flow CSVs contain a number whose digits match a pattern the runner-side scan looks for. They are data,
  not identifiers, and were kept.
- The partial post's 32 provenance files (`partial-post/files/*.post/`) recorded the old campaign's inputs by their
  path in the group's scratch, which names the ORC group. The repo copies have that root replaced with
  `<group scratch>` (111 places), so their sha256 differ from `partial-post/MANIFEST.csv`. The bundles hold the
  originals. Commit `3ca7faf` on this branch still has the unscrubbed copies.

### The 2026-12-18 smoke tests

The steady smoke's `post.json` and CSV come from `357af4a`'s `post_c.py`. They show the problem that `e5b5680` fixes:
10 rows, one per implicit iteration. Rerun with `e5b5680`, the same case gives 3 windows, with the final coupon center
unchanged at 728.9 °C. The load smoke's `PROVENANCE.json` records commit `357af4a`, the commit when the job started.
Its `post.json` came from `e5b5680`'s `post_c.py`, because the worktree moved to that commit while the job ran (only
`post_c.py` and `stress_c.py` changed).

## Still to do

- A Zenodo dataset record (the brief's step 7) for artifacts `orc-data-01` to `-03` of run 51214969545, within their
  90 days:
  - review the data against byu-vcl's `transcripts-archive/REVIEW.md`. `transc1partial`'s two post bundles hold
    32 provenance files with the group's scratch path, which needs redacting; the `transc1` files checked
    (`run.json`, `precice-config.xml`, the `.meta` folders, the gas logs) hold none;
  - add `REVIEW.json`;
  - dispatch `orc-data.yml` with `mode: publish`;
  - put the DOI here and in `MANIFEST.csv`.
- `figures_tc.py` on the ORC runs. Its close-ups read each run's `solid/solid.frd` from the bundles, and its names are
  the runner's.
- `full_run.py <point>` with the ORC coupon histories.
