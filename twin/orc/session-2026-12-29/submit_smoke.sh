#!/bin/bash
# Issue 72, ORC session 52413025014: one short smoke job per plan before the full arrays, each with the plan's own
# settings, on m12's AMD EPYC 7763 nodes (CONSTRAINT=zen3) like everything this session submits.
#   A: twin-fix-chain (chained), plan job 30 alone (tier 2, twin_conventional+sparse_hybrid_s0_1y, about 0.3 h): the
#      GP check, the chain's lock, its successor queued at the start, the row's checkpoints, the done verdict. Job
#      worktrees at 5efdedbc (d4413c3 plus the plan file; the plan's code tree f935f5ee7f6d5d0e), sparse.
#   B: engine-search-standin, task 63 alone (conv_bo~list, five years, seed 15: about a minute).
#   C: c70-ei-1y-orc, plan job 12 alone (c70_ei_s0_1y, the old list: minutes), decision logs on.
# Plus a check of checkpoint and resume on an m12 node: twin/tests/test_checkpoint.py (the slow tests too) in a
# sparse worktree at 5efdedbc. Prints no paths.
set -euo pipefail
R=$HOME/cnt_hpc/runs/72-52413025014
GAD=$(readlink -f "$R/gad")
C_COMMIT=$(git -C "$GAD/clone" rev-parse origin/claude/issue-72-20261229-0110)
A_COMMIT=$(git -C "$GAD/clone" rev-parse 5efdedbc)
files() { orcquota 2>/dev/null | sed 's/\x1b\[[0-9;]*m//g' | awk '/USER HOME|USER AUTODELETE|GROUP HOME|GROUP AUTODELETE/{a=$1" "$2} /Your File Usage/{if (a) print a": "$4; a=""}'; }
echo "file counts before submitting:"; files
gad=$(orcquota 2>/dev/null | sed 's/\x1b\[[0-9;]*m//g' | awk '/GROUP AUTODELETE/{f=1} f&&/Your File Usage/{print $4; exit}')
[ "${gad:-0}" -lt 1500000 ] || { echo "group autodelete scratch too close to its 2M-file limit; not submitting"; exit 3; }
cd "$GAD/repo"
echo "== A smoke"
REPO=$GAD/clone RUN_DIR=$GAD TIERS=1,2 JOBS=30 TIME=3-00:00:00 CPUS=1 MEM=8G CONSTRAINT=zen3 TWIN_CROSS_CPU=1 \
    TWIN_SPARSE=1 bash twin/orc/orc.sh submit twin/out/bench/plans/twin-fix-chain.json "$A_COMMIT"
echo "== C smoke"
REPO=$GAD/clone RUN_DIR=$GAD JOBS=12 TIME=12:00:00 CPUS=1 MEM=6G CONSTRAINT=zen3 TWIN_CROSS_CPU=1 \
    TWIN_SPARSE=twin/orc/sparse-c70-rerun.txt CAMPAIGN_DECISION_LOG=declogs \
    bash twin/orc/orc.sh submit twin/out/bench/plans/c70-ei-1y-orc.json "$C_COMMIT"
echo "== B smoke"
cd "$GAD"
sbatch --array=63 --time=24:00:00 --mem=4G --cpus-per-task=1 --constraint=zen3 \
    --export=ALL,REPO_DIR="$GAD/standin/repo",PLAN=twin/out/bench/plans/engine-search-standin.json,OUT_DIR="$GAD/standin/out" \
    "$GAD/standin/repo/twin/orc/standin_engine.sbatch"
echo "== checkpoint tests on m12"
[ -d "$GAD/ckpt-test" ] || {
    git -C "$GAD/clone" worktree add -q --no-checkout --detach "$GAD/ckpt-test" "$A_COMMIT"
    git -C "$GAD/ckpt-test" sparse-checkout set --no-cone --stdin <"$GAD/sparse-worktree.txt"
    git -C "$GAD/ckpt-test" read-tree -mu HEAD
}
sbatch --job-name=cnt-twin-ckpt-test --time=02:00:00 --cpus-per-task=2 --mem=8G --constraint=zen3 \
    --output="$GAD/logs/%x_%j.out" --wrap "module purge; module load miniforge3; eval \"\$(conda shell.bash hook)\"; conda activate cnt-twin; cd $GAD/ckpt-test; grep -m1 'model name' /proc/cpuinfo; export TWIN_PIN=portable PYTHONHASHSEED=0; python -m pytest -q -p no:cacheprovider twin/tests/test_checkpoint.py twin/tests/test_orc_chain.py 2>&1 | grep -v -E 'FutureWarning|warnings.warn' | tail -15"
squeue --me -h -o "%.14i %.32j %.8T %.10l %R" | grep cnt- || true
