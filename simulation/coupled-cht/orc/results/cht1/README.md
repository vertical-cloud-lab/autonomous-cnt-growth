# `cht1` on ORC: the data brought back

The coupled heat, flow and chemistry campaign that issue 72's ORC session ran (run 49308360949, folder
`~/cnt_hpc/runs/72-49308360949/cht`, commit `a665978`), packed and fetched by issue 84's session (run 49981721876)
on 2026-12-18. Everything is simulated. The held mesh list was not submitted and is not here.

## What is where

| What | Where |
|---|---|
| Every file of the campaign (39,009 files, 26 GB raw), in 9 zstd bundles (8.2 GB) | Actions artifacts `orc-data-01` (6 bundles, 4.0 GB) and `orc-data-02` (3 bundles, 4.3 GB) of run 49981721876, age-encrypted to the ORC-data key and the archive key, each with the `MANIFEST.csv` (sha256 `c59a39d7…`) inside; plain copies in the Box "VCL ORC data" folder and the lab's OneDrive folder; ORC's scratch (autodelete, so not a keeper) |
| Each file's size and sha256, and the bundle it is in | [`MANIFEST.csv`](MANIFEST.csv) |
| Each bundle's size, sha256 and copies | [`bundles.csv`](bundles.csv), [`DATA.md`](DATA.md) |
| Which artifact holds which bundles, with the `MANIFEST.csv` inside | [`artifacts.csv`](artifacts.csv) |
| Each case's `PROVENANCE.json`, env lock, Slurm script and segment records | [`files/<case>/`](files/) |
| The post-processed results that the brief's step 6 reads (`out/cht/<case>.json`, coupon maps and zone CSVs; `out/chem/<case>.json`; `out/mesh_check/`; `out/coupled/coupled_h2ar60_1800*`; each new mesh's `out/mesh/<mesh>/info.json`) | `simulation/coupled-cht/out/`, at the same paths as in the ORC worktree that wrote them |

`DATA.md` says the repo copies are "under `simulation/mlip/orc/results/cht1/files/`". That line is hardcoded in run
11's `pack.py`; the files are in this folder's `files/`.

The post-processed results are the 391 files that issue 72's jobs wrote into that worktree's `out/` (19.4 MB,
untracked there, none colliding with a tracked file). They left ORC as one tarball,
`cht1_out_from_72_worktree.tar.gz` (sha256 `e2ea2831742523bed465eb552522371adcd6864b523eb89ffb93de24d5cf26ea`), and
were scanned for private strings on ORC and on the runner. The 17 new meshes' `cells.npz` (266 MB) were left out,
since `mesh/make_mesh.py` remakes them; their `info.json` records the cell counts and hashes.

## How it was packed

Run 11's `pack.py` at `c227301`, with three local changes in the session's copy (`run11/pack_local.diff` in the
session folder):

1. `PACK_MANIFEST` puts the campaign's `MANIFEST.csv` beside the bundles, because the user's autodelete scratch, which
   holds the campaign, was over its 2,000,000-file limit and refused new files. The campaign folder was only read.
2. `TERMINAL` includes `continued`. `orc/continue.sbatch` ends a successful continuation with the state "continued",
   which `pack.py` did not count as finished, so its first pass skipped the 58 continued runs (`orc025` and the
   others, about 320 MB each). Fix it upstream in one of the two places before the next continued campaign.
3. The per-file sha256 and private-string scan run on `--threads` processes before the bundling loop. One process
   reads about 7 MB/s, held back by the private-string patterns. A test campaign gave the same `MANIFEST.csv` rows
   both ways.

Two passes: jobs 16501908 (the first 4 bundles, 11,575 files) and 16503523 (the 5 bundles of the continued runs,
27,434 files). Two fetches brought them to the runner (04:38 to 04:49 and 05:24 to 05:48 UTC). Each bundle's sha256
was checked against `bundles.csv`, and every file in it against the bundle's own list (sha256) and for private
strings, before its Box, OneDrive and artifact copies were made. Its small files went into `files/` (473 files,
7.2 MB). The brief's informational pre-scan (`provenance.py scan`, job 16501907) ran beside them; its output is
`scan_before_pack.txt` in the session folder.

## Still to do

- A Zenodo dataset record: review the data against byu-vcl's `transcripts-archive/REVIEW.md`, add `REVIEW.json`,
  and dispatch `orc-data.yml` with `mode: publish`, then put the DOI here and in `MANIFEST.csv`.
- The brief's step 6 analysis on the runner: `doe/fit.py`, `cht/zone_table.py` and `cht/mesh_study.py`.
