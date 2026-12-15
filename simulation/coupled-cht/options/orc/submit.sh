#!/bin/bash
# Submit the reactor-options mesh checks, after the parent campaign's setup.sh (venv, image, tools):
#   RUN_DIR=~/cnt_hpc/runs/<thread>-<run id> CAMPAIGN=opt1 bash options/orc/submit.sh [b_mesh c_mesh]
# b_mesh runs on the parent campaign's case.sbatch; c_mesh on options/orc/c_case.sbatch. No QOS is set (CLAUDE.md).
# Records one line per list in $CHT_RUNS/jobs.csv. Then pack and fetch as the parent campaign does (orc/pack.sh).
. "$(dirname "$0")/../../orc/lib.sh"
cd "$CC_DIR"
lists=${*:-b_mesh c_mesh}
jobs_csv="$CHT_RUNS/jobs.csv"; [ -f "$jobs_csv" ] || echo "list,job_id,tasks,time,mem,submitted_utc" > "$jobs_csv"
cons=${CONSTRAINT:+--constraint=$CONSTRAINT}
for l in $lists; do
    specs="$CC_DIR/options/orc/specs/$l.jsonl"
    n=$(wc -l < "$specs")
    if [ "$l" = b_mesh ]; then
        script=orc/case.sbatch; t=24:00:00; m=48G
    else
        script=options/orc/c_case.sbatch; t=12:00:00; m=32G
    fi
    id=$(sbatch --parsable $cons --array=0-$((n - 1)) --time="$t" --mem="$m" --job-name="cht-$l" --chdir="$CHT_RUNS" \
         --export=ALL,RUN_DIR="$RUN_DIR",CAMPAIGN="$CAMPAIGN",SPECS="$specs" "$script")
    echo "$l,$id,$n,$t,$m,$(stamp)" >> "$jobs_csv"; echo "$l $id x$n"
done
