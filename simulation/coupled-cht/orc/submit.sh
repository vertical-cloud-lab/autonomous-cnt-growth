#!/bin/bash
# Submit the whole campaign in one go, the later lists waiting on the base cases they restart from:
#   RUN_DIR=~/cnt_hpc/runs/<thread>-<run id> CAMPAIGN=cht1 bash orc/submit.sh [base mesh rays sweep coupons coupled]
# Prints one line per list: name, job id, array size, limits. No QOS is set: ORC chooses (CLAUDE.md).
# CONSTRAINT=zen3 asks for the AMD nodes on m12; unset, jobs land wherever there is room.
. "$(dirname "$0")/lib.sh"
cd "$CC_DIR"
lists=${*:-base mesh rays sweep coupons coupled}
jobs_csv="$CHT_RUNS/jobs.csv"; [ -f "$jobs_csv" ] || echo "list,job_id,tasks,time,mem,submitted_utc" > "$jobs_csv"
cons=${CONSTRAINT:+--constraint=$CONSTRAINT}
declare -A TIME=([base]=04:00:00 [mesh]=24:00:00 [rays]=04:00:00 [sweep]=03:00:00 [coupons]=06:00:00)
declare -A MEM=([base]=16G [mesh]=48G [rays]=16G [sweep]=16G [coupons]=16G)
base_id=""
for l in $lists; do
    dep=""; [ -n "$base_id" ] && [ "$l" != base ] && [ "$l" != mesh ] && [ "$l" != coupons ] && dep="--dependency=afterok:$base_id"
    if [ "$l" = coupled ]; then
        id=$(sbatch --parsable $cons $dep --export=ALL,RUN_DIR="$RUN_DIR",CAMPAIGN="$CAMPAIGN" \
             --chdir="$CHT_RUNS" orc/coupled.sbatch)
        echo "coupled,$id,1,24:00:00,24G,$(stamp)" >> "$jobs_csv"; echo "coupled $id"
        continue
    fi
    n=$(wc -l < "orc/specs/$l.jsonl")
    id=$(sbatch --parsable $cons $dep --array=0-$((n - 1)) --time="${TIME[$l]}" --mem="${MEM[$l]}" \
         --job-name="cht-$l" --chdir="$CHT_RUNS" \
         --export=ALL,RUN_DIR="$RUN_DIR",CAMPAIGN="$CAMPAIGN",SPECS="$CC_DIR/orc/specs/$l.jsonl" orc/case.sbatch)
    [ "$l" = base ] && base_id=$id
    echo "$l,$id,$n,${TIME[$l]},${MEM[$l]},$(stamp)" >> "$jobs_csv"; echo "$l $id x$n"
done
