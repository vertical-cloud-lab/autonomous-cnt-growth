#!/bin/bash
# Submit option C's transients after the parent campaign's setup.sh (venv, image, provenance tools) and the meshes:
#   RUN_DIR=~/cnt_hpc/runs/<thread>-<run id> CAMPAIGN=transc1 bash options/transient-c/orc/submit.sh [prep steady transient checks]
# prep first; steady waits on it; transient and checks wait on steady (afterok). No QOS is set (CLAUDE.md). One line
# per list in $CHT_RUNS/jobs.csv. Pack and fetch as the parent campaign does (orc/pack.sh, run 11's pack.py).
. "$(dirname "$0")/../../../orc/lib.sh"
cd "$CC_DIR"
TC="$CC_DIR/options/transient-c"
lists=${*:-prep steady transient checks}
jobs_csv="$CHT_RUNS/jobs.csv"; [ -f "$jobs_csv" ] || echo "list,job_id,tasks,time,mem,submitted_utc" > "$jobs_csv"
cons=${CONSTRAINT:+--constraint=$CONSTRAINT}
prep_id=""; steady_id=""
for l in $lists; do
    case $l in
        prep)      n=2; t=8:00:00; m=32G; dep=""; specs="" ;;
        steady)    specs="$TC/orc/specs/steady.jsonl"; t=4:00:00; m=24G; dep=${prep_id:+--dependency=afterok:$prep_id} ;;
        transient) specs="$TC/orc/specs/transient.jsonl"; t=12:00:00; m=24G; dep=${steady_id:+--dependency=afterok:$steady_id} ;;
        checks)    specs="$TC/orc/specs/checks.jsonl"; t=16:00:00; m=32G; dep=${steady_id:+--dependency=afterok:$steady_id} ;;
    esac
    [ -n "$specs" ] && n=$(wc -l < "$specs")
    id=$(sbatch --parsable $cons $dep --array=0-$((n - 1)) --time="$t" --mem="$m" --job-name="transC-$l" \
         --chdir="$CHT_RUNS" --export=ALL,RUN_DIR="$RUN_DIR",CAMPAIGN="$CAMPAIGN",SPECS="$specs",LIST="$l" "$TC/orc/tc.sbatch")
    [ "$l" = prep ] && prep_id=$id
    [ "$l" = steady ] && steady_id=$id
    echo "$l,$id,$n,$t,$m,$(stamp)" >> "$jobs_csv"; echo "$l $id x$n"
done
