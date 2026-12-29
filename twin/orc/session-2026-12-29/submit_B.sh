#!/bin/bash
# Issue 72, ORC session 52413025014, part B: the stand-in rows of twin/orc/ENGINE_PLAN.md (engine-search-standin.json,
# 64 rows, one core each), from plan B's worktree at 3a02ccd. Task 63 ran alone as the smoke job (16813325); this
# submits tasks 0 to 62 with the same settings: one CPU, 4 GB, m12's AMD EPYC 7763 nodes (zen3) for every row, so the
# old list's rows (the control) and the new search's run on one CPU model; 24 h a task (the longest estimate is
# 3.4 m12 h; rows don't checkpoint). Each task writes its row, every decision's log and PROVENANCE (prov/task-<k>.json).
set -euo pipefail
GAD=$(readlink -f "$HOME/cnt_hpc/runs/72-52413025014/gad")
cd "$GAD"
sbatch --array=0-62 --time=24:00:00 --mem=4G --cpus-per-task=1 --constraint=zen3 \
    --export=ALL,REPO_DIR="$GAD/standin/repo",PLAN=twin/out/bench/plans/engine-search-standin.json,OUT_DIR="$GAD/standin/out" \
    "$GAD/standin/repo/twin/orc/standin_engine.sbatch"
