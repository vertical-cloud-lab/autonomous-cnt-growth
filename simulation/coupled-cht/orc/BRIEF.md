# Brief for an approval-gated ORC session: the coupled-cht campaign (ready to post)

Post this as the comment that starts the ORC session on PR 70 (or the issue that replaces it), with the ORC handle
at the start. It runs about 130 core-hours of CPU work (about 260 allocated), no GPUs.

---

**ORC run: the coupled heat, flow and chemistry campaign for the reaction cell (`simulation/coupled-cht/`).**
Work in your run folder `~/cnt_hpc/runs/<thread>-<run id>` with a worktree of the commit that has
`simulation/coupled-cht/orc/` (CLAUDE.md, "BYU supercomputer"). Read [`orc/README.md`](README.md) first.

1. **Setup:** `RUN_DIR=<run folder> bash <run folder>/repo/simulation/coupled-cht/orc/setup.sh`. If the image
   build fails without root, build and copy the image from the runner as `orc/README.md` says ("The solver
   image"), then rerun setup.sh. Report: Python OK, image OK, meshes built, the case counts (2, 4, 2, 64, 20).
2. **Smoke test:** run line 1 of `specs/base.jsonl` with a 30-minute limit and `iters` set to 50 (copy the line,
   edit, and point `SPECS` at the copy). Check that `post.json` has a heater power and a coupon field, and that
   `PROVENANCE.json` lists the inputs and outputs. Cancel nothing you didn't submit.
3. **Submit:** `RUN_DIR=... CAMPAIGN=cht1 bash orc/submit.sh` (all six lists; `base` first, the restarts wait on
   it). Post the job ids and array sizes.
4. **Watch:** `squeue --me`, and the per-case `post.json` as they land. If a case fails, read its `log.solve` and
   `case_run.err`, fix it in the repo (commit on the thread's branch), and resubmit that case alone.
5. **Pack and bring back:** `bash orc/pack.sh`, then on the runner `bash simulation/coupled-cht/orc/get_tools.sh`
   and run 11's `pack.py fetch cht1` with `ORC_WORK_REL` set to the run's work folder (relative to home) and
   `--results simulation/coupled-cht/orc/results/cht1`. Check the runner's free disk first.
6. **Analyze on the runner:**
   - `python simulation/coupled-cht/doe/fit.py --results orc/results/cht1` refits the response surfaces on the 64
     cases;
   - `cht/zone_table.py` remakes `out/uniform_zone.csv` with every case;
   - the mesh and ray studies go into `out/README.md`'s convergence table.
7. **Report** in the thread: the convergence numbers, the refit, what changed in the uniform-zone table (the
   substrate run uses it), and the data table CLAUDE.md asks for (what, size, sha256, where each copy lives).

Rules: no QOS (ORC chooses); `CONSTRAINT=zen3` if the m8 nodes are slow; keep output in the thread short; never
print the ORC username, home paths or the numeric user id; ask before deleting anything you didn't make.
