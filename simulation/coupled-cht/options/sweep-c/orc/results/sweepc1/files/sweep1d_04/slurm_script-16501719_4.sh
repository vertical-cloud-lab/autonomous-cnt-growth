#!/bin/bash
#SBATCH --job-name=sweepC-1d
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=8G
#SBATCH --time=2:00:00
#SBATCH --output=%x-%A_%a.out
# One chunk of the 1D grid per array task: orc/specs/grid_1d_<NN>.csv through options/sweep-c/run1d.py (the whole
# tube's thermal history and CRECK chemistry per case), 8 workers. Output: out/1d/grid_1d_<NN>.csv, copied with
# PROVENANCE.json into $CHT_RUNS/sweep1d_<NN>/.
. "$RUN_DIR/repo/simulation/coupled-cht/orc/lib.sh"
cd "$CC_DIR"
SW="$CC_DIR/options/sweep-c"
nn=$(printf '%02d' "${SLURM_ARRAY_TASK_ID:-0}")
chunk="$SW/orc/specs/grid_1d_${nn}.csv"
dir="$CHT_RUNS/sweep1d_${nn}"
mkdir -p "$dir"
lock="$dir/env_lock.txt"; env_lock > "$lock"
prov begin "$dir" --job sweepc1d --script "$0" --lock "$lock" \
    --input "$chunk" "$SW/run1d.py" "$SW/common.py" "$CC_DIR/options/c_gas1d.py" "$CC_DIR/props.py" \
    "$CC_DIR/chem/mech-cache/creck.yaml"
prov cmd "$dir" -- $PY options/sweep-c/run1d.py "$chunk" --workers "${SLURM_CPUS_PER_TASK:-8}"
$PY options/sweep-c/run1d.py "$chunk" --workers "${SLURM_CPUS_PER_TASK:-8}" > "$dir/run1d.out" 2> "$dir/run1d.err"
rc=$?
cp -f "$SW/out/1d/grid_1d_${nn}.csv" "$dir/" 2>/dev/null || rc=13
prov end "$dir" --exit $rc --state "$([ $rc -eq 0 ] && echo finished || echo failed)"
exit $rc
