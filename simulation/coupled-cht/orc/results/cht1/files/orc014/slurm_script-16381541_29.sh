#!/bin/bash
#SBATCH --job-name=cht-continue
#SBATCH --nodes=1
#SBATCH --ntasks=8
#SBATCH --cpus-per-task=1
#SBATCH --mem=16G
#SBATCH --time=01:00:00
#SBATCH --output=%x-%A_%a.out
# Brief step 4: continue a case whose solids had not settled (post.py's parts_change.largest_change.K at or above
# 2 K between its last two writes) by ITERS more iterations from its last write, with chem/loop.py's continue_case
# (the solver is called directly, so a chemistry source stays in place and nothing is meshed again), then rerun
# cht/post.py and chem/loop.py as case.sbatch does.
#   sbatch --array=0-57 --export=ALL,RUN_DIR=...,CASES=<file, one case name a line>,ITERS=3000 orc/continue.sbatch
# continue_case writes every gcd(start, ITERS) iterations, so a case at 3,000 writes once more (at 6,000) and
# post.py's parts_change then spans the whole continuation; a case at 5,000 writes every 1,000.
# Kept: the case's earlier last write (the new writes go beside it) and the earlier post outputs, in
# before_continue/. Dropped: the processor* folders (decomposed copies of the reconstructed fields). The case's
# PROVENANCE.json gets one more segment.
. "$RUN_DIR/repo/simulation/coupled-cht/orc/lib.sh"
cd "$CC_DIR"
export CHT_NP=${SLURM_NTASKS:-8}
ITERS=${ITERS:-3000}
name=$(sed -n "$((SLURM_ARRAY_TASK_ID + 1))p" "$CASES")
case_dir="$CHT_RUNS/$name"
[ -n "$name" ] && [ -d "$case_dir" ] || { echo "no case on line $((SLURM_ARRAY_TASK_ID + 1)) of $CASES"; exit 2; }
before=$(ls -d "$case_dir"/[0-9]* 2>/dev/null | sort -V | tail -1)
mkdir -p "$case_dir/before_continue"
for f in post.json post.err chem.log "$name.json" "${name}_coupon.npz" "${name}_zone.csv"; do
    [ -f "$case_dir/$f" ] && cp -p "$case_dir/$f" "$case_dir/before_continue/"
done
lock="$case_dir/env_lock.txt"; env_lock > "$lock"
prov begin "$case_dir" --job continue --script "$0" --lock "$lock" \
    --input "$CASES" "$CHT_SIF" "$CC_DIR/chem/loop.py" "$CC_DIR/cht/case.py" "$CC_DIR/cht/post.py"
cont='import sys
from pathlib import Path
sys.path[:0] = ["chem", "cht"]
from loop import continue_case
sys.exit(continue_case(Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])))'
prov cmd "$case_dir" -- $PY -c "$cont" "$case_dir" "$ITERS" "$CHT_NP"
$PY -c "$cont" "$case_dir" "$ITERS" "$CHT_NP" > "$case_dir/continue.log" 2>&1
rc=$?
after=$(ls -d "$case_dir"/[0-9]* 2>/dev/null | sort -V | tail -1)
if [ $rc -eq 0 ] && [ "$after" != "$before" ]; then
    prov cmd "$case_dir" -- $PY cht/post.py "$name"
    $PY cht/post.py "$name" > "$case_dir/post.json" 2> "$case_dir/post.err" || rc=11
    prov cmd "$case_dir" -- $PY chem/loop.py "$name"
    $PY chem/loop.py "$name" > "$case_dir/chem.log" 2>&1 || rc=12
    cp -f "$CC_DIR/out/cht/${name}"* "$CC_DIR/out/chem/${name}.json" "$case_dir/" 2>/dev/null || true
elif [ $rc -eq 0 ]; then
    rc=13   # the solver returned 0 but wrote no new time folder
fi
rm -rf "$case_dir"/processor*
prov end "$case_dir" --exit $rc --state "$([ $rc -eq 0 ] && echo continued || echo failed)" \
    --dropped "processor* folders: decomposed copies of the reconstructed fields"
echo "$name: from $(basename "$before") to $(basename "$after"), exit $rc"
exit $rc
