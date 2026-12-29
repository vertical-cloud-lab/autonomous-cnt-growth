#!/bin/bash
# Issue 72, ORC session 52413025014: the full submits of plans A and C after their smoke jobs (submit_smoke.sh).
# The session worktree first moves to this thread's branch head (twin_slices.sbatch runs the GP check without the
# decision-log variables). Same settings as the smoke jobs, m12's AMD EPYC 7763 nodes (zen3) throughout.
#   A, twin-fix-chain (FIX_PLAN.md's command, tiers 1 and 2 only; tier 3 is not submitted): TIME=3-00:00:00 CPUS=1
#      MEM=8G CONSTRAINT=zen3 TWIN_CROSS_CPU=1, sparse job worktrees. Tier 1 (the 24 exact-GP one-year rows, one a
#      job) and tier 2's single-row jobs (child 6's twin year, 29 to 60) also keep every decision's raw record
#      (TWIN_DECISION_LOG=declogs, in each job's worktree; logging reads what the search computed and changes no
#      row). Tier 2's packed jobs 24 to 28 run without it: their rows share log-folder names (the same arm and seed
#      on two labs, or new and old code), which would overwrite each other's records.
#   C, c70-ei-1y-orc: every job but the smoke job's, with its decision logs (CAMPAIGN_DECISION_LOG=declogs).
set -euo pipefail
R=$HOME/cnt_hpc/runs/72-52413025014
GAD=$(readlink -f "$R/gad")
BR=claude/issue-72-20261229-0110
git -C "$GAD/clone" fetch -q origin "+refs/heads/$BR:refs/remotes/origin/$BR"
git -C "$GAD/repo" checkout -q --detach "origin/$BR"
echo "session worktree at $(git -C "$GAD/repo" rev-parse --short HEAD), $(git -C "$GAD/repo" status --porcelain | wc -l) changed"
A_COMMIT=$(git -C "$GAD/clone" rev-parse 5efdedbc)
C_COMMIT=$(cat "$GAD/twin/c70-ei-1y-orc/commit")
files() { orcquota 2>/dev/null | sed 's/\x1b\[[0-9;]*m//g' | awk '/USER HOME|USER AUTODELETE|GROUP HOME|GROUP AUTODELETE/{a=$1" "$2} /Your File Usage/{if (a) print a": "$4; a=""}'; }
echo "file counts before submitting:"; files
gad=$(orcquota 2>/dev/null | sed 's/\x1b\[[0-9;]*m//g' | awk '/GROUP AUTODELETE/{f=1} f&&/Your File Usage/{print $4; exit}')
[ "${gad:-0}" -lt 1500000 ] || { echo "group autodelete scratch too close to its 2M-file limit; not submitting"; exit 3; }
cd "$GAD/repo"
A=(env REPO="$GAD/clone" RUN_DIR="$GAD" TIME=3-00:00:00 CPUS=1 MEM=8G CONSTRAINT=zen3 TWIN_CROSS_CPU=1 TWIN_SPARSE=1)
echo "== A, tier 1"
"${A[@]}" TIERS=1 TWIN_DECISION_LOG=declogs bash twin/orc/orc.sh submit twin/out/bench/plans/twin-fix-chain.json "$A_COMMIT"
echo "== A, tier 2, single-row jobs"
"${A[@]}" TIERS=2 JOBS=29-60 TWIN_DECISION_LOG=declogs bash twin/orc/orc.sh submit twin/out/bench/plans/twin-fix-chain.json "$A_COMMIT"
echo "== A, tier 2, packed jobs"
"${A[@]}" TIERS=2 JOBS=24-28 bash twin/orc/orc.sh submit twin/out/bench/plans/twin-fix-chain.json "$A_COMMIT"
echo "== C"
env REPO="$GAD/clone" RUN_DIR="$GAD" TIME=12:00:00 CPUS=1 MEM=6G CONSTRAINT=zen3 TWIN_CROSS_CPU=1 \
    TWIN_SPARSE=twin/orc/sparse-c70-rerun.txt CAMPAIGN_DECISION_LOG=declogs \
    bash twin/orc/orc.sh submit twin/out/bench/plans/c70-ei-1y-orc.json "$C_COMMIT"
echo "file counts after:"; files
squeue --me -h -o "%j %T" | grep cnt- | sort | uniq -c
