#!/bin/bash
# Rerun rows a plan made on ORC, on a compute node, and compare each with its staged row bit for bit
# (python -m twin.repro row RUN_ID ROWS: exit 0 identical, 1 not, 2 not under the pin). twin/orc/orc.sh rerun submits
# it with PLAN_DIR, RERUN_IDS and the plan's CONSTRAINT, so the rows are rerun on the CPU model that made them: under
# the portable pin a row replays bit for bit on its own CPU model, not necessarily on another vendor's
# (twin/out/checks/cross_cpu/README.md). Each row's line names the CPU that made it and the one that reran it.

#SBATCH --job-name=cnt-twin-rerun
#SBATCH --time=02:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=16G
#SBATCH --output=logs/%x_%j.out

set -eo pipefail
: "${PLAN_DIR:?}" "${RERUN_IDS:?}"
grep -m1 "model name" /proc/cpuinfo || true
module purge
module load miniforge3
eval "$(conda shell.bash hook)"
conda activate "${TWIN_ENV:-cnt-twin}"
export TWIN_PIN=portable PYTHONHASHSEED=0
cd "$PLAN_DIR/jobs/job-0"
fail=0
for r in $RERUN_IDS; do
    f="$(grep -l "\"run_id\":\"$r\"" "$PLAN_DIR"/stage/rows-*/runs/*.jsonl 2>/dev/null | grep -v errors | head -n1 || true)"
    if [ -z "$f" ]; then
        echo "{\"run_id\": \"$r\", \"error\": \"no staged row with this id\"}"
        fail=1
        continue
    fi
    set +e
    python -m twin.repro row "$r" "$f" 2>/dev/null | tail -n1
    rc=${PIPESTATUS[0]}
    set -e
    [ "$rc" -eq 0 ] || fail=1
done
exit "$fail"
