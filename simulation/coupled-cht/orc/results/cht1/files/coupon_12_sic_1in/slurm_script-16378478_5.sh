#!/bin/bash
#SBATCH --job-name=cht-case
#SBATCH --nodes=1
#SBATCH --ntasks=8
#SBATCH --cpus-per-task=1
#SBATCH --mem=16G
#SBATCH --time=04:00:00
#SBATCH --output=%x-%A_%a.out
# One steady CHT case per array task: line (SLURM_ARRAY_TASK_ID + 1) of the JSONL file in $SPECS.
#   sbatch --array=0-63 --export=ALL,RUN_DIR=...,SPECS=orc/specs/sweep.jsonl,CAMPAIGN=cht1 orc/case.sbatch
# submit.sh sets the array size, time and memory per list. Each task writes its case under $CHT_RUNS/<name>,
# runs post.py (coupon field, uniform zone, heater power) and chem/loop.py (carbon species, reaction heat), and
# records PROVENANCE.json in the case folder.
. "$RUN_DIR/repo/simulation/coupled-cht/orc/lib.sh"
cd "$CC_DIR"
export CHT_NP=${SLURM_NTASKS:-8}
line=$((SLURM_ARRAY_TASK_ID + 1))
spec=$(sed -n "${line}p" "$SPECS")
name=$($PY -c 'import json,sys; print(json.loads(sys.argv[1])["name"])' "$spec")
case_dir="$CHT_RUNS/$name"
mkdir -p "$case_dir"
echo "$spec" > "$case_dir/orc_spec.json"
lock="$case_dir/env_lock.txt"; env_lock > "$lock"
prov begin "$case_dir" --job "$(basename "$SPECS" .jsonl)" --script "$0" --lock "$lock" \
    --input "$SPECS" "$CHT_SIF" "$CC_DIR/cht/case.py" "$CC_DIR/props.py"

# a mesh this list needs and nobody built yet (medium, fine, the coupon geometries): built once, under a lock, by the
# first task. mesh_build is [level, bare] or [level, bare, variant, mesh name].
mb=$($PY -c 'import json,sys,shlex; m=json.loads(sys.argv[1]).get("mesh_build") or []
print(" ".join([m[0], str(int(m[1])), shlex.quote(m[3] if len(m) > 3 else ""),
                shlex.quote(json.dumps(m[2]) if len(m) > 2 else "")]) if m else "")' "$spec")
if [ -n "$mb" ]; then
    eval set -- $mb
    mname=${3:-$1$([ "$2" = 1 ] && echo _bare)}
    ( flock 9
      [ -f "$CC_DIR/out/mesh/$mname/cell.msh" ] || $PY mesh/make_mesh.py --level "$1" $([ "$2" = 1 ] && echo --bare) \
          ${4:+--variant "$4"} ${3:+--name "$3"} > "$WORK/mesh_$mname.log" 2>&1 ) 9> "$WORK/mesh_$mname.lock"
fi
mf=$($PY -c 'import json,sys; print(json.loads(sys.argv[1]).get("mesh_from",""))' "$spec")
prov cmd "$case_dir" -- $PY cht/case.py "$case_dir/orc_spec.json" ${mf:+--mesh-from $mf}
$PY cht/case.py "$case_dir/orc_spec.json" ${mf:+--mesh-from "$mf"} > "$case_dir/case_run.json" 2> "$case_dir/case_run.err"
rc=$?
if [ $rc -eq 0 ]; then
    prov cmd "$case_dir" -- $PY cht/post.py "$name"
    $PY cht/post.py "$name" > "$case_dir/post.json" 2> "$case_dir/post.err" || rc=11
    prov cmd "$case_dir" -- $PY chem/loop.py "$name"
    $PY chem/loop.py "$name" > "$case_dir/chem.log" 2>&1 || rc=12
    cp -f "$CC_DIR/out/cht/${name}"* "$CC_DIR/out/chem/${name}.json" "$case_dir/" 2>/dev/null || true
fi
# keep: the final time folder, logs, postProcessing, dictionaries and the split mesh. Intermediate time folders
# go (every 500 or 1000 iterations; they only restart a run that finished).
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
