#!/bin/bash
#SBATCH --job-name=cht-sweepC
#SBATCH --nodes=1
#SBATCH --ntasks=8
#SBATCH --cpus-per-task=1
#SBATCH --mem=24G
#SBATCH --time=3:00:00
#SBATCH --output=%x-%A_%a.out
# One option C sweep case per array task: line (SLURM_ARRAY_TASK_ID + 1) of $SPECS (orc/specs/{base,grid,mesh}_3d.jsonl).
#   sbatch --array=0-N --export=ALL,RUN_DIR=...,CAMPAIGN=sweepc1,SPECS=... options/sweep-c/orc/c3d.sbatch  (submit.sh)
# Runs options/sweep-c/run3d.py on that row: the 1D tube model for the inlet temperature, the OpenFOAM growth-zone
# case (options/c_case.py), c_post.py and the CalculiX window stress, with PROVENANCE.json in the case folder from the
# parent campaign's tools (../../../orc/lib.sh).
. "$RUN_DIR/repo/simulation/coupled-cht/orc/lib.sh"
cd "$CC_DIR"
export CHT_NP=${SLURM_NTASKS:-8}
if ! command -v ccx > /dev/null; then
    mkdir -p "$WORK/bin"
    printf '#!/bin/bash\nexec apptainer exec --cleanenv "%s" ccx "$@"\n' "$CHT_SIF" > "$WORK/bin/ccx"
    chmod +x "$WORK/bin/ccx"
    export PATH="$WORK/bin:$PATH"
fi
SW="$CC_DIR/options/sweep-c"
row=${SLURM_ARRAY_TASK_ID:-0}
spec=$(sed -n "$((row + 1))p" "$SPECS")
name=$($PY -c 'import json,sys; print(json.loads(sys.argv[1])["name"])' "$spec")
mesh=$($PY -c 'import json,sys; print(json.loads(sys.argv[1]).get("mesh", "c_coarse"))' "$spec")
case_dir="$CHT_RUNS/$name"
mkdir -p "$case_dir"
echo "$spec" > "$case_dir/orc_spec.json"
lock="$case_dir/env_lock.txt"; env_lock > "$lock"
prov begin "$case_dir" --job sweepc --script "$0" --lock "$lock" \
    --input "$SPECS" "$CHT_SIF" "$CC_DIR/options/c_case.py" "$CC_DIR/options/c_gas1d.py" "$CC_DIR/props.py" \
    "$SW/run3d.py" "$SW/common.py" "$CC_DIR/options/out/mesh/${mesh}/cell.msh"
prov cmd "$case_dir" -- $PY options/sweep-c/run3d.py "$SPECS" --row "$row"
$PY options/sweep-c/run3d.py "$SPECS" --row "$row" > "$case_dir/run3d.out" 2> "$case_dir/run3d.err"
rc=$?
cp -f "$SW/out/3d/${name}"* "$case_dir/" 2>/dev/null || true
cp -f "$SW/out/3d/gas1d/${name}.csv" "$case_dir/gas1d.csv" 2>/dev/null || true
# keep: the final time folder, the 0/ folder, logs, postProcessing, dictionaries and the split mesh
latest=$(ls -d "$case_dir"/[0-9]* 2>/dev/null | sort -V | tail -1)
dropped=()
for t in $(ls -d "$case_dir"/[0-9]* 2>/dev/null | sort -V); do
    [ "$t" = "$latest" ] || [ "$(basename "$t")" = 0 ] && continue
    rm -rf "$t"; dropped+=("time folder $(basename "$t"): intermediate field, superseded by $(basename "$latest")")
done
rm -rf "$case_dir"/processor*
dropped+=("processor* folders: decomposed copies of the reconstructed fields")
prov end "$case_dir" --exit $rc --state "$([ $rc -eq 0 ] && echo finished || echo failed)" --dropped "${dropped[@]}"
exit $rc
