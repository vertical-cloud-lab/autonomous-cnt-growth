# Plan `twin-fix-chain`, tier 2's single rows: decision logs (issue 72, ORC session of 2026-12-29)

The raw record of every decision (`TWIN_DECISION_LOG=declogs`) of the 28 tier-2 single-row jobs that had one by
03:08 UTC: the 27 finished rows (jobs 29 to 60, except 30, which ran as the smoke job without logging, and 31, 38, 56
and 59, which failed) and the partial log of job 59 up to its failure. One folder a job (`job-<k>/declogs/<arm>_s<seed>`),
48,102 files, 1.69 GB plain, packed by `twin/orc/session-2026-12-29/pack_declogs.sh` as
`cnt-twin-twin-fix-chain-declogs_16814079_01.tar.zst` (sha256 in `bundle.sha256`).

The per-file list (path, bytes and sha256 of all 48,102 files, 6.7 MB) is the bundle's own
`twin-fix-chain-declogs/MANIFEST.csv`. It stays in the bundle and its archive copies rather than in git because of
its size. This folder's `MANIFEST.csv` gives that file's sha256, and `JOBS.csv` gives each job's row, files and bytes.
Every file was checked against the list on the runner (0 mismatches). The copies are listed in
`twin/out/bench/orc/BUNDLES.csv`.
