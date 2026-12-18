# `sweepc1` on ORC: option C's steady grid

Option C's steady grid (this folder's brief, `../../BRIEF.md`), submitted by issue 84's ORC session (run 49981721876)
on 2026-12-18 in `~/cnt_hpc/runs/84-49981721876/C-sweep`, from commit `357af4a` of `claude/option-c-orc-84`.
Everything is simulated. [`../../../../orc-session-2026-12-18.md`](../../../../orc-session-2026-12-18.md) has the job
table, the file-limit failure and reruns, the iteration counts and the mesh check.

## What is where

| What | Where |
|---|---|
| Every file of the campaign (66,093 files, 45.7 GB raw), in 14 zstd bundles (14.5 GB) | Actions artifacts `orc-data-04` (7 bundles, 4.5 GB), `-05` (3, 4.3 GB), `-06` (3, 4.3 GB) and `-07` (1, 1.5 GB) of run 49981721876 ([`artifacts.csv`](artifacts.csv)), age-encrypted to the ORC-data key and the archive key, each with the `MANIFEST.csv` (sha256 `054e1c8e…`) inside; plain copies in the Box "VCL ORC data" folder and the lab's OneDrive folder; ORC's group scratch (autodelete, so not a keeper) |
| Each file's size and sha256, and the bundle it is in | [`MANIFEST.csv`](MANIFEST.csv) |
| Each bundle's size, sha256 and copies | [`bundles.csv`](bundles.csv), [`DATA.md`](DATA.md) |
| Each case's `PROVENANCE.json`, env locks, Slurm script and segment records, and each bundle's own file list (`<job>.BUNDLE-NN.json`) | [`files/`](files/), 1,096 files, 26 MB |
| The post-processed results the brief's step 6 reads: each case's JSON summary, coupon and window maps (`_coupon.npz`, `_window.npz`), gas profile (`_gas_x.csv`), window-stress JSON, 1D inlet history (`3d/gas1d/`), the 1D chunks (`1d/grid_1d_*.csv`) | `options/sweep-c/out/`, 1,918 files, 59 MB, with `chem3d_orc.csv` |
| chem3d on every 3D case's final gas field (the brief's step 5): where the 1D chemistry departs from the 3D gas | `options/sweep-c/out/chem3d_orc.csv`, 317 cases |
| The smoke tests, the list of every job, the failed rows, the rebuilt records and the window-stress redo (`redo/`) | [`session-2026-12-18/`](session-2026-12-18/) |

`DATA.md` says the repo copies are "under `simulation/mlip/orc/results/sweepc1/files/`". That line is hardcoded in run
11's `pack.py`; the files are in this folder's `files/`.

The case JSON summaries held the ORC home path and username in their case paths, so the copies in `out/3d/` were
scrubbed with `provenance.py scrub` and scanned clean on ORC and on the runner. The bundles hold the originals,
scrubbed the same way where `pack.py` found those strings (the `scrubbed` column of `MANIFEST.csv`). The window-stress
fields (`_window_stress.npz`, 296 files, 838 MB) are only in the bundles, as the brief says.

## The window-stress redo

22 grid cases kept their thermal result but lost the CalculiX window-stress step while the group scratch was at its
file limit (04:18 to 04:25 UTC). `session-2026-12-18/redo/redo_post.py` reran `run3d.py`'s post step for each, as a
new provenance segment in the case folder. Attempt 1 (job 16505460) ran outside the image, where `ccx` is not on the
path, and failed in every case. Attempt 2 (16505581 and 16505623) used `orc/c3d.sbatch`'s `ccx` wrapper and
finished in every case: 2.48 to 3.16 MPa peak tension on the flat window, coupon center and spread unchanged. Each
case's JSON keeps the first error and the failed attempt under `post_redone`, and each case folder's
`PROVENANCE.json` lists three segments: the solve, the failed redo and the redo (state `finished`). A second pack pass took the changed and new files.

## How it was packed

Run 11's `pack.py` at `c227301`, with the parallel scan from the `cht1` fetch (`C-sweep/repo/simulation/coupled-cht/orc/run11/pack_local.diff`
on ORC): the per-file sha256 and private-string scan run on 8 processes before the bundling loop, with the same
`MANIFEST.csv` rows as one process on a test campaign. Job 16503629 read the 45.5 GB in 21 min and made 13 bundles (65,676
files). The brief's informational pre-scan (`provenance.py scan`, job 16503628) ran beside it. A second pass (16505824)
took the redo's 417 new and changed files into a 14th bundle, `sweepc1_sweepc-post_01`. Two fetches brought all 14
to the runner (05:41 to 06:51 UTC) through an outbox of their own, so they could not touch the `cht1` and twin
artifact slots. Each bundle's sha256 was checked against `bundles.csv`, and every file in it against the bundle's own
list and for private strings, before its Box, OneDrive and artifact copies were made.

In the repo the campaign's records take 51 MB: `MANIFEST.csv` (25.5 MB, 66,093 rows) and `files/` (26 MB, half of it
the bundles' own file lists). With the 59 MB of outputs in `out/`, that is past CLAUDE.md's "about 50 MB per
campaign". The outputs are what the brief's step 5 lists, and the records are what `pack.py` commits for every
campaign. If that's too much for the repo, the bundles' file lists and the window maps are the first to leave,
since both are in the archive.

## Still to do

- The brief's step 6 analysis on the runner (`coupon.py` on the 317 3D cases, `growth.py`, `analysis.py`,
  `figures.py`), from the files in `options/sweep-c/out/`.
- A Zenodo dataset record (step 7): review the data against byu-vcl's `transcripts-archive/REVIEW.md`, add
  `REVIEW.json`, and dispatch `orc-data.yml` with `mode: publish`, then put the DOI here and in `MANIFEST.csv`.
