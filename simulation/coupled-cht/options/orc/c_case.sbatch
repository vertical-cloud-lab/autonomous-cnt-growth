#!/bin/bash
#SBATCH --job-name=cht-optC
#SBATCH --nodes=1
#SBATCH --ntasks=8
#SBATCH --cpus-per-task=1
#SBATCH --mem=32G
#SBATCH --time=12:00:00
#SBATCH --output=%x-%A_%a.out
# One option C case (hot-wall tube) per array task: line (SLURM_ARRAY_TASK_ID + 1) of options/orc/specs/c_mesh.jsonl.
#   sbatch --array=0-1 --export=ALL,RUN_DIR=...,CAMPAIGN=opt1 options/orc/c_case.sbatch   (submit.sh does this)
# Builds the case's mesh (options/c_mesh.py), runs options/c_case.py, then c_post.py and c_window_stress.py, and
# records PROVENANCE.json in the case folder with the parent campaign's tools (../../orc/lib.sh).
. "$RUN_DIR/repo/simulation/coupled-cht/orc/lib.sh"
cd "$CC_DIR"
export CHT_NP=${SLURM_NTASKS:-8}
# CalculiX for the window stress: the host's ccx if there is one, otherwise the solver image's
if ! command -v ccx > /dev/null; then
    mkdir -p "$WORK/bin"
    printf '#!/bin/bash\nexec apptainer exec --cleanenv "%s" ccx "$@"\n' "$CHT_SIF" > "$WORK/bin/ccx"
    chmod +x "$WORK/bin/ccx"
    export PATH="$WORK/bin:$PATH"
fi
SPECS=${SPECS:-$CC_DIR/options/orc/specs/c_mesh.jsonl}
line=$((SLURM_ARRAY_TASK_ID + 1))
spec=$(sed -n "${line}p" "$SPECS")
name=$($PY -c 'import json,sys; print(json.loads(sys.argv[1])["name"])' "$spec")
lvl=$($PY -c 'import json,sys; print(json.loads(sys.argv[1])["mesh_level"])' "$spec")
case_dir="$CHT_RUNS/$name"
mkdir -p "$case_dir"
echo "$spec" > "$case_dir/orc_spec.json"
lock="$case_dir/env_lock.txt"; env_lock > "$lock"
prov begin "$case_dir" --job c_mesh --script "$0" --lock "$lock" \
    --input "$SPECS" "$CHT_SIF" "$CC_DIR/options/c_case.py" "$CC_DIR/options/c_mesh.py" "$CC_DIR/props.py" \
    "$CC_DIR/options/out/c_gas1d_750.csv"
prov cmd "$case_dir" -- $PY options/c_mesh.py --level "$lvl"
$PY options/c_mesh.py --level "$lvl" > "$case_dir/mesh.json" 2> "$case_dir/mesh.err"
prov cmd "$case_dir" -- $PY options/c_case.py "$case_dir/orc_spec.json"
$PY options/c_case.py "$case_dir/orc_spec.json" > "$case_dir/case_run.json" 2> "$case_dir/case_run.err"
rc=$?
if [ $rc -eq 0 ]; then
    prov cmd "$case_dir" -- $PY options/c_post.py "$name"
    $PY options/c_post.py "$name" > "$case_dir/post.json" 2> "$case_dir/post.err" || rc=11
    prov cmd "$case_dir" -- $PY options/c_window_stress.py "$name"
    $PY options/c_window_stress.py "$name" > "$case_dir/stress.json" 2> "$case_dir/stress.err" || rc=12
    cp -f "$CC_DIR/options/out/${name}"* "$case_dir/" 2>/dev/null || true
fi
# keep: the final time folder, logs, postProcessing, dictionaries and the split mesh (as ../../orc/case.sbatch)
latest=$(ls -d "$case_dir"/[0-9]* 2>/dev/null | sort -V | tail -1)
dropped=()
for t in $(ls -d "$case_dir"/[0-9]* 2>/dev/null | sort -V); do
    [ "$t" = "$latest" ] || [ "$(basename "$t")" = 0 ] && continue
    rm -rf "$t"; dropped+=("time folder $(basename "$t"): intermediate field, superseded by $(basename "$latest")")
done
rm -rf "$case_dir"/processor*
dropped+=("processor* folders: decomposed copies of the reconstructed fields")
prov end "$case_dir" --exit $rc --state "$([ $rc -eq 0 ] && echo finished || echo failed)" \
    --dropped "${dropped[@]}"
exit $rc
