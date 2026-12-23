#!/bin/bash
# Issue 84, ORC session 51214969545, part B: the 12 exact-GP qNIPV one-year rows of twin-window-1y-qnipv, rerun at
# the plan's own code (d3341fc, code tree 622b4eb1e1499b99) after all 12 hit their 24 h limit on 2026-12-15
# (job 16383583). Time: m12's longest (3 days; the measured pace puts a row at about 25 to 90 h, most likely 35 to
# 46 h); memory: 320 GB a row (they used 81 to 93 GB at 24 h; the brief's estimate is about 180 GB at a year);
# one row and one CPU a job, as before; m12's AMD EPYC 7763 nodes (zen3), with TWIN_CROSS_CPU=1 as before. The plan
# folder and its 12 job worktrees go in the lab group's autodelete scratch (B-twin/twin-ad); this session's own
# partial clone, not the shared one.
set -euo pipefail
R=$HOME/cnt_hpc/runs/84-51214969545
files() { orcquota 2>/dev/null | sed 's/\x1b\[[0-9;]*m//g' | awk '/USER HOME|USER AUTODELETE|GROUP AUTODELETE/{a=$0} /Your File Usage/{print a": "$4}' | sed 's/^ *//'; }
echo "file counts before submitting:"; files
home=$(orcquota 2>/dev/null | sed 's/\x1b\[[0-9;]*m//g' | awk '/USER HOME/{f=1} f&&/Your File Usage/{print $4; exit}')
[ "${home:-0}" -lt 1950000 ] || { echo "home too close to its 2M-file limit; not submitting"; exit 3; }
cd "$R/repo"
REPO=$R/clone RUN_DIR=$R/B-twin/twin-ad TIME=3-00:00:00 MEM=320G CPUS=1 CONSTRAINT=zen3 TWIN_CROSS_CPU=1 \
    ORC_FACTOR=1.73 bash twin/orc/orc.sh submit twin/out/bench/plans/twin-window-1y-qnipv.json \
    d3341fc5bd17f4af417cb5dfe85bb18428181d53
