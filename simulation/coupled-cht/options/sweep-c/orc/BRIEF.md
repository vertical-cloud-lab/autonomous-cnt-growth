# Brief for an approval-gated ORC session: the option C sweep's full grid (ready to post)

Post this as the comment that starts the ORC session on issue 84 (or on PR 89), with the ORC handle at the start
(CLAUDE.md, "BYU supercomputer"; the handle is named in words only). It runs about **230 core-hours of CPU work
(about 340 allocated)**, no GPUs, in about 3 to 5 hours of wall time if ORC runs 20 or more array tasks at once.

## Size, from the runner's own timings

The runner ran the same scripts on 3 MPI ranks of a 4-vCPU machine (shared with the 1D sweep), so these are
upper bounds per core.

| List | Cases | Per case on the runner | Core-hours of work | Allocated (cores x limit used) | Kept data, raw (zstd) |
|---|---|---|---|---|---|
| `base_3d` (5 mixture classes, 3,000 iterations from a uniform start) | 5 | 13.7 min on 3 cores (c3_00), plus 71 s of CalculiX | 3.5 | 6 | 0.7 GB (0.2) |
| `grid_3d` (300 cases, 2,000 iterations from the class's field, then up to two more blocks of 1,000 while the coupon still moves 0.05 K per 200; the runner's 2,000 sccm cases needed both) | 300 | 8.7 to 21.2 min on 3 cores (10 of the 11 cases started from `c3_00`'s field; `c3_11` took 42 min on one), plus 71 s of CalculiX: 26 to 64 core-minutes, mean 37 | 190 | 290 | 39 GB (9) |
| `mesh_3d` (the runner's 12 cases on `c_medium`, 487,465 cells, 3,000 iterations) | 12 | about 2.3 times a coarse case | 20 | 30 | 3.6 GB (0.8) |
| `grid_1d` (10,800 cases in 8 chunks of 1,350, 8 workers each) | 10,800 | 4.4 s on one core | 13 | 16 | 4 MB |
| **Total** | | | **about 230** | **about 340** | **about 43 GB (10)** |

Kept per 3D case: the final time folder (84 MB), the split mesh in `constant/` (22 MB), `postProcessing/` (9 MB), the
CalculiX window folder (12 MB), logs, `PROVENANCE.json`. Dropped (recorded in each `PROVENANCE.json`): intermediate
time folders and the `processor*` copies, both superseded by the reconstructed final fields.

---

**ORC run: the option C sweep's full grid (`simulation/coupled-cht/options/sweep-c/`).** Work in your run folder
`~/cnt_hpc/runs/<thread>-<run id>` with a worktree of the commit that has `options/sweep-c/orc/` (CLAUDE.md, "BYU
supercomputer"). Read [`../README.md`](../README.md) and the parent campaign's [`orc/README.md`](../../../orc/README.md)
first; this sweep reuses its setup, image, provenance tools and packing.

1. **Setup:** `RUN_DIR=<run folder> bash <run folder>/repo/simulation/coupled-cht/orc/setup.sh` (venv, image, run
   11's provenance tools, CRECK). If the image build fails without root, copy it from the runner as that README
   says. Then build option C's two meshes and the specs:
   `python options/c_mesh.py --level coarse && python options/c_mesh.py --level medium && python options/sweep-c/orc/specs.py`.
   Check that the mesh hashes match `options/out/mesh/c_*/info.json` (coarse 213,810 cells, medium 487,465) and
   report the case counts (5, 300, 12, and 8 chunks of 1,350).
2. **Smoke test:** run line 1 of `specs/base_3d.jsonl` with `iters` set to 50 (copy the line and point `SPECS` at the
   copy) under a 30-minute limit. Check that the case folder has `run3d.out`, a coupon field in the case's JSON, a
   window-stress JSON from CalculiX (the `ccx` wrapper in `c3d.sbatch` runs it from the image), and a
   `PROVENANCE.json` listing inputs and outputs. Run one 1D chunk's first 20 lines the same way.
3. **Submit:** `RUN_DIR=... CAMPAIGN=sweepc1 bash options/sweep-c/orc/submit.sh` (`base` first; `grid` waits on it
   with `afterok`; `mesh` and `1d` run alongside). Post the job ids and array sizes. No QOS; add `CONSTRAINT=zen3`
   if the m8 nodes are slow.
4. **Watch:** `squeue --me`, and each case's JSON as it lands. A case that fails: read `run3d.err` and the solver
   log, fix it in the repo on the thread's branch, resubmit that row alone (`--array=<row>`). List every case whose
   coupon probe still moved more than 0.05 K over its last 200 iterations after the two extra blocks of 1,000.
5. **Pack and bring back:** first, on ORC, run `python options/sweep-c/chem3d.py "orc_*" chem3d_orc.csv` with the
   jobs' `CHT_RUNS` and with `TWIN_ROOT` set to a worktree of `origin/claude/twin-truth` (under 10 s per case, on
   each case's final gas field). It says where along the grid the 1D chemistry departs from the 3D gas; bring back
   `out/chem3d_orc.csv`. Then `bash orc/pack.sh` (bundles of at most 5 GB, sha256 in `MANIFEST.csv`), and on the
   runner fetch with run 11's `pack.py` into `simulation/coupled-cht/options/sweep-c/orc/results/sweepc1/` (check
   the runner's free disk first). Copy back into the repo only the per-case JSON summaries, the gas1d CSVs, the
   coupon and window `.npz` maps and the 1D CSVs (about 60 MB in all; leave the window-stress `.npz` out, 3 MB
   each). The field bundles go to the archive (step 7).
6. **Analyze on the runner:** put the 1D chunks together as `out/1d/grid_1d.csv`, then
   `python options/sweep-c/coupon.py out/1d/grid_1d.csv` (now fitted on 317 3D cases instead of 12: report the
   leave-one-out errors next to the runner's), `TWIN_ROOT=<checkout of claude/twin-truth> python
   options/sweep-c/growth.py out/cases_grid_1d.csv`, and `analysis.py` and `figures.py` on the grid. The mesh list
   answers whether the coarse-mesh coupon offset, spread and window tension hold on the medium mesh: report each
   of the 12 cases' change (the runner's one comparison, at recipe A, agreed within 0.1 K).
6b. **The geometry study (PR 90, `options/geometry-c/`), on the runner side of this session, a few minutes:** its
   preheat, gap and window grids (2,219 1D cases) used the 12-case coupon fits. With the refit `out/coupon_fits.json`,
   rerun only the growth step, `TWIN_ROOT=<twin checkout> python options/geometry-c/run_geom.py
   options/geometry-c/doe/<preheat|gap|window>.csv --growth-only`, then `python options/geometry-c/analysis.py`,
   and report how the hottest in-window preheat for the 2 in. and 10 mm tubes (`out/window_table.csv`) moved. No new
   ORC jobs: its 1D runs take 1.3 s each on the runner. One check it leaves open for a later session needs a case
   script first: buoyant 3D flow in the 2 in. preheat (Richardson number about 9 at 1,300 sccm) against the 1D plug
   flow, which sets the 2 in. tube's over-cracking edge.
7. **Archive:** per CLAUDE.md's ORC provenance rules: scrub, encrypt each bundle to both keys for the Actions
   artifact, a Zenodo dataset record for the campaign (about 10 GB compressed, under its 50 GB), plain copies to
   the Box and OneDrive request folders, and the DOI in `MANIFEST.csv` and this folder's results README.
8. **Report** in the thread: the job table, the coupon-surrogate errors on 317 cases, the mesh check, how the
   operating window and the settings ranking moved from the runner's 886 cases, and the data table (what, size,
   sha256, where each copy lives).

Rules: no QOS; keep output in the thread short; never print the ORC username, home paths or the numeric user id;
ask before deleting anything you didn't make; re-mint the GitHub token each hour.
