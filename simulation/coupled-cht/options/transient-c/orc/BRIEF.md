# Brief for an approval-gated ORC session: option C's transients (ready to post)

Post this as the comment that starts the ORC session on issue 84 (or on this PR), with the ORC handle at the start
(CLAUDE.md, "BYU supercomputer"; the handle is named in words only). It can share one session with PR 89's steady
grid ([`../../sweep-c/orc/BRIEF.md`](../../sweep-c/orc/BRIEF.md)), the twin's remaining jobs and the `cht1` fetch
([`../../../orc/BRIEF.md`](../../../orc/BRIEF.md)): the lists are independent, so submit them side by side.

It runs about **140 core-hours of CPU work (about 240 allocated)**, no GPUs: 34 jobs of 8 cores, about 5 to 6 hours
of wall time if ORC runs 20 or more at once, and keeps about 16 GB raw (4.5 GB compressed). With PR 89's steady grid
(230 core-hours of work, 340 allocated) the shared session comes to about 370 core-hours of work and 580 allocated.

## What runs, and why each case

The runner ran these with **explicit** coupling (one exchange per window) and long windows to fit its 4 cores. ORC
reruns them with **serial-implicit** coupling (IQN-ILS, up to 8 iterations per window until the temperature and heat
flux settle, ping J's settings), shorter windows, and 4,000 rays for the view factors, at all four points of the
steady window (`../cases.py`):

| List | Jobs | What | Why |
|---|---|---|---|
| `prep` | 2 | OpenFOAM steady growth-zone cases whose gas meshes the coupled runs use: the coarse mesh (`tc_center_ss`, as on the runner) and the medium mesh (`orc_med_tc_center_ss`) | the coupled runs take their gas mesh and first flow field from these |
| `steady` | 6 | Two-way steady state in the pre-growth gas at each point, plus the medium-mesh and hydrogen-only starts the checks need | the start of every transient, and the check against PR 89's steady OpenFOAM model (the runner's coupled center sits 9 K below it) |
| `transient` | 20 | At each point: heat-up from cold (20 °C/min, 3,300 s), cold-carrier load (600 s), warm-carrier load (the stroke's 290 to 335 °C, 600 s), gas switch (300 s), cool-down (5,400 s); the load runs then run the one-way comparisons, the unload in the load lock (argon and helium) and the thermal stress at 10 times | the runner ran these with explicit coupling only: the steady start, the cold load and the gas switch at all four points, the heat-up and cool-down at three (not 1,700 sccm at 725 °C), the unload at the center only, and no warm-carrier load |
| `checks` | 6 | At the center: the load with 1 s and 4 s windows and with explicit coupling (the runner's scheme), the load on the medium meshes, the BYU-style switch (hydrogen alone first), the heat-up at 10 °C/min | do the runner's answers hold with implicit coupling, shorter windows and a finer mesh? |

## Size, from the runner's own timings

The runner's coupled runs used 2 OpenFOAM ranks and CalculiX on 1 thread, sharing 4 vCPUs with other work, so these
are upper bounds per core. One explicit window with 12 gas iterations took 6.5 to 13 s of wall time (0.2 to 0.5
core-minutes; the 4 s load at the center: 120 windows in 778 s); one steady pseudo-window with 40 gas iterations took
43 to 50 s. Implicit coupling averages about 2.5 iterations per window (ping J: 2.2), so an ORC window costs about 2.5
times an explicit one: about 50 core-seconds (0.014 core-hours), and 0.07 core-hours for a steady pseudo-window. The
allocation assumes 60 % parallel efficiency on 6 OpenFOAM ranks of the coarse mesh; the medium mesh costs about 3
times the coarse. Read every size as plus or minus 50 %. Kept data: CalculiX writes 0.67 MB per window and the gas
14 MB per written time (runner's `tc_load_center`: 80 MB and 12 times); both are text and compress about 3.5 times.

| List | Windows | Core-hours of work | Allocated (8 cores x wall) | Kept data, raw (zstd) |
|---|---|---|---|---|
| `prep` | (2 OpenFOAM steady cases, 2,000 and 3,000 iterations) | 3 | 10 | 1.5 GB (0.4) |
| `steady` | 6 x 40 (one on the medium mesh) | 22 | 37 | 2 GB (0.5) |
| `transient` | 4 x (330 + 300 + 300 + 150 + 270) = 5,400, plus the post-steps | 79 | 140 | 9 GB (2.5) |
| `checks` | 600 + 150 + 150 + 300 (medium) + 150 + 560 | 32 | 53 | 4 GB (1.1) |
| **Total** | 34 jobs | **about 140** | **about 240** | **about 16 GB (4.5)** |

Kept per coupled case: CalculiX's `.frd` (every window), the deck, the view factors' hash (the 0.2 GB file itself is
rebuilt from the mesh and the seed), the gas's written time folders (12 per run), `postProcessing/` (probes, wall
heat flows), preCICE's convergence and iteration logs, the post-step outputs, `PROVENANCE.json`. Dropped (recorded in
each `PROVENANCE.json`): the `processor*` copies, superseded by the reconstructed fields.

---

**ORC run: option C's transients (`simulation/coupled-cht/options/transient-c/`).** Work in your run folder
`~/cnt_hpc/runs/<thread>-<run id>` with a worktree of the commit that has `options/transient-c/orc/` (CLAUDE.md, "BYU
supercomputer"). Read [`../README.md`](../README.md) and the parent campaign's [`orc/README.md`](../../../orc/README.md)
first; this reuses its setup, image (OpenFOAM v2412, preCICE 3.5.0, the CalculiX 2.20 adapter), provenance tools and
packing.

1. **Setup:** `RUN_DIR=<run folder> bash <run folder>/repo/simulation/coupled-cht/orc/setup.sh` (venv, image, run
   11's provenance tools, CRECK), if the session has not run it for PR 89's grid already. Then build option C's two
   meshes and the specs: `python options/c_mesh.py --level coarse && python options/c_mesh.py --level medium &&
   python options/transient-c/orc/specs.py`. Check the mesh hashes against `options/out/mesh/c_*/info.json` and
   report the list sizes (2, 6, 20, 6).
2. **Smoke test:** run `prep` row 0 with 50 iterations (copy `doe/steady3d_orc.csv`, set `iters` to 50), then one
   coupled case for 3 windows: line 1 of `specs/steady.jsonl` with `t_end` set to 3. Check that the case folder has
   `solid/solid.frd`, `fluid/log.fluid`, `precice-run`'s iteration log, `<name>.meta/post.json` and a
   `PROVENANCE.json` listing inputs and outputs. The CalculiX side builds its view factors once
   (`_csolid_coarse/cavity_r4000.vwf`, a few minutes); later jobs reuse it.
3. **Submit:** `RUN_DIR=... CAMPAIGN=transc1 bash options/transient-c/orc/submit.sh` (`prep`, then `steady` with
   `afterok`, then `transient` and `checks` with `afterok` on `steady`). Post the job ids and array sizes. No QOS;
   add `CONSTRAINT=zen3` if the m8 nodes are slow.
4. **Watch:** `squeue --me`, and each case's `post.json` as it lands. A case that fails: read `coupled.err`,
   `solid/log.ccx` and `fluid/log.fluid`, fix it in the repo on the thread's branch, resubmit that row alone
   (`--array=<row>`). Report any window that hit 8 implicit iterations without converging.
5. **Pack and bring back:** `bash orc/pack.sh` (bundles of at most 5 GB, sha256 in `MANIFEST.csv`), and on the runner
   fetch with run 11's `pack.py` into `simulation/coupled-cht/options/transient-c/orc/results/transc1/` (check the
   runner's free disk first). Copy into the repo only the `post.json`, the per-window CSVs (`out/coupled/`), the
   stress and unload JSONs and the preCICE convergence logs (under 20 MB in all); the bundles go to the archive.
6. **Analyze on the runner:** `python options/transient-c/figures_tc.py` on the ORC CSVs, and a table of each
   runner case against its ORC rerun: the time to come within 2 K after loading, the window's lowest outer
   temperature and peak tension during the load, the switch's coupon step, and the cool-down's time to 300 °C. Then
   `python options/transient-c/full_run.py <point>` at the four points with the ORC coupon histories.
7. **Archive:** per CLAUDE.md's ORC provenance rules: scrub, encrypt each bundle to both keys for the Actions
   artifact, a Zenodo dataset record for the campaign (about 4.5 GB compressed, under its 50 GB), plain copies to the
   Box and OneDrive request folders, and the DOI in `MANIFEST.csv` and this folder's results README.
8. **Report** in the thread: the job table, the runner-against-ORC table, whether implicit coupling or the medium
   mesh moves any answer by more than 2 K or 0.3 MPa, and the data table (what, size, sha256, where each copy lives).

Rules: no QOS; keep output in the thread short; never print the ORC username, home paths or the numeric user id;
ask before deleting anything you didn't make; re-mint the GitHub token each hour.
