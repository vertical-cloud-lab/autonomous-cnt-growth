#!/bin/bash
# Submit the option C sweep after the parent campaign's setup.sh (venv, image, provenance tools) and the meshes:
#   RUN_DIR=~/cnt_hpc/runs/<thread>-<run id> CAMPAIGN=sweepc1 bash options/sweep-c/orc/submit.sh [base grid mesh 1d]
# base first; grid waits on it (afterok); mesh and 1d run alongside. No QOS is set (CLAUDE.md). Records one line
# per list in $CHT_RUNS/jobs.csv. Pack and fetch as the parent campaign does (orc/pack.sh, run 11's pack.py).
. "$(dirname "$0")/../../../orc/lib.sh"
cd "$CC_DIR"
SW="$CC_DIR/options/sweep-c"
lists=${*:-base grid mesh 1d}
jobs_csv="$CHT_RUNS/jobs.csv"; [ -f "$jobs_csv" ] || echo "list,job_id,tasks,time,mem,submitted_utc" > "$jobs_csv"
cons=${CONSTRAINT:+--constraint=$CONSTRAINT}
base_id=""
for l in $lists; do
    case $l in
        base) specs="$SW/orc/specs/base_3d.jsonl"; t=4:00:00; m=24G; dep="" ;;
        grid) specs="$SW/orc/specs/grid_3d.jsonl"; t=3:00:00; m=24G
              dep=${base_id:+--dependency=afterok:$base_id} ;;
        mesh) specs="$SW/orc/specs/mesh_3d.jsonl"; t=12:00:00; m=32G; dep="" ;;
        1d)   n=$(ls "$SW"/orc/specs/grid_1d_*.csv | wc -l)
              id=$(sbatch --parsable $cons --array=0-$((n - 1)) --chdir="$CHT_RUNS" \
                   --export=ALL,RUN_DIR="$RUN_DIR",CAMPAIGN="$CAMPAIGN" "$SW/orc/c1d.sbatch")
              echo "1d,$id,$n,2:00:00,8G,$(stamp)" >> "$jobs_csv"; echo "1d $id x$n"; continue ;;
    esac
    n=$(wc -l < "$specs")
    id=$(sbatch --parsable $cons $dep --array=0-$((n - 1)) --time="$t" --mem="$m" --job-name="sweepC-$l" \
         --chdir="$CHT_RUNS" --export=ALL,RUN_DIR="$RUN_DIR",CAMPAIGN="$CAMPAIGN",SPECS="$specs" "$SW/orc/c3d.sbatch")
    [ "$l" = base ] && base_id=$id
    echo "$l,$id,$n,$t,$m,$(stamp)" >> "$jobs_csv"; echo "$l $id x$n"
done
