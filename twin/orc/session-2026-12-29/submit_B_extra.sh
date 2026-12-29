#!/bin/bash
# Issue 72, ORC session 52413025014, part B (extra, about 5 m12 core-hours): the stand-in arms that make no
# acquisition search, on ORC beside plan B's BO arms, so the ORC tables compare ORC rows only (random search in the
# cell, ten years; the sweeps in the furnace without and with water control, ten years, and in the cell, five years;
# 16 seeds each, the runner's horizons). The plan file (twin/out/bench/plans/engine-search-standin-extra.json on this
# thread's branch) is copied next to plan B's worktree (3a02ccd, unchanged), and its rows and provenance go to their
# own folder, out-extra (its task numbers repeat plan B's). Same settings as plan B.
set -euo pipefail
GAD=$(readlink -f "$HOME/cnt_hpc/runs/72-52413025014/gad")
P=$GAD/standin/engine-search-standin-extra.json
[ -s "$P" ] || { echo "copy the plan file first"; exit 2; }
cd "$GAD"
sbatch --array=0-63 --time=24:00:00 --mem=4G --cpus-per-task=1 --constraint=zen3 \
    --export=ALL,REPO_DIR="$GAD/standin/repo",PLAN="$P",OUT_DIR="$GAD/standin/out-extra" \
    "$GAD/standin/repo/twin/orc/standin_engine.sbatch"
