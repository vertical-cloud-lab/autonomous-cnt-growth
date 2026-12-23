#!/bin/bash
#SBATCH --job-name=cht-transC
#SBATCH --nodes=1
#SBATCH --ntasks=8
#SBATCH --cpus-per-task=1
#SBATCH --mem=24G
#SBATCH --time=12:00:00
#SBATCH --output=%x-%A_%a.out
# One option C transient per array task: line (SLURM_ARRAY_TASK_ID + 1) of $SPECS (options/transient-c/orc/specs/).
#   sbatch --array=0-N --export=ALL,RUN_DIR=...,CAMPAIGN=transc1,SPECS=... options/transient-c/orc/tc.sbatch (submit.sh)
# LIST=prep runs steady3d.py on a row of doe/steady3d_orc.csv (the OpenFOAM steady case whose gas mesh the coupled runs
# use); otherwise coupled.py builds and runs the two-way preCICE case (6 OpenFOAM ranks, CalculiX on 2 threads, run
# in turn by the serial-implicit scheme), post_c.py summarizes it, and the row's post-steps run (oneway_c.py, unload_c.py,
# stress_c.py). PROVENANCE.json in the case folder from the parent campaign's tools (../../../orc/lib.sh).
. "$RUN_DIR/repo/simulation/coupled-cht/orc/lib.sh"
cd "$CC_DIR"
export CHT_NP=${SLURM_NTASKS:-8} OPENBLAS_NUM_THREADS=1
if ! command -v ccx > /dev/null; then
    mkdir -p "$WORK/bin"
    printf '#!/bin/bash\nexec apptainer exec --cleanenv "%s" ccx "$@"\n' "$CHT_SIF" > "$WORK/bin/ccx"
    chmod +x "$WORK/bin/ccx"
    export PATH="$WORK/bin:$PATH"
fi
TC="$CC_DIR/options/transient-c"
row=${SLURM_ARRAY_TASK_ID:-0}
if [ "${LIST:-}" = prep ]; then
    name=$(sed -n "$((row + 2))p" "$TC/doe/steady3d_orc.csv" | cut -d, -f1)
    case_dir="$CHT_RUNS/$name"; mkdir -p "$case_dir"
    lock="$case_dir/env_lock.txt"; env_lock > "$lock"
    prov begin "$case_dir" --job transc-prep --script "$0" --lock "$lock" \
        --input "$TC/doe/steady3d_orc.csv" "$CHT_SIF" "$CC_DIR/options/c_case.py" "$CC_DIR/options/sweep-c/run3d.py"
    prov cmd "$case_dir" -- $PY options/transient-c/steady3d.py doe/steady3d_orc.csv --row "$row"
    $PY options/transient-c/steady3d.py doe/steady3d_orc.csv --row "$row" > "$case_dir/steady3d.out" 2> "$case_dir/steady3d.err"
    rc=$?
    cp -f "$TC/out/steady3d/${name}"* "$case_dir/" 2>/dev/null || true
    rm -rf "$case_dir"/processor*
    prov end "$case_dir" --exit $rc --state "$([ $rc -eq 0 ] && echo finished || echo failed)" \
        --dropped "processor* folders: decomposed copies of the reconstructed fields"
    exit $rc
fi
line=$(sed -n "$((row + 1))p" "$SPECS")
get() { $PY -c 'import json,sys; v=json.loads(sys.argv[1]).get(sys.argv[2], ""); print(json.dumps(v) if isinstance(v,(dict,list)) else v)' "$line" "$1"; }
name=$(get name); spec=$(get spec); post=$($PY -c 'import json,sys; print(" ".join(json.loads(sys.argv[1]).get("post", [])))' "$line")
gsrc=$(get gas_src); export TC_GAS_SRC=${gsrc:-tc_center_ss}
case_dir="$CHT_RUNS/$name"
mkdir -p "$case_dir.meta"
echo "$line" > "$case_dir.meta/orc_spec.json"
lock="$case_dir.meta/env_lock.txt"; env_lock > "$lock"
prov begin "$case_dir.meta" --job transc --script "$0" --lock "$lock" \
    --input "$SPECS" "$CHT_SIF" "$TC/coupled.py" "$TC/csolid.py" "$TC/cases.py" "$CC_DIR/precice/fluid.py" \
    "$CC_DIR/precice/viewfactors.py" "$CC_DIR/options/c_mesh.py" "$CC_DIR/props.py"
prov cmd "$case_dir.meta" -- $PY options/transient-c/coupled.py "$name" --spec "$spec"
$PY options/transient-c/coupled.py "$name" --spec "$spec" > "$case_dir.meta/coupled.out" 2> "$case_dir.meta/coupled.err"
rc=$?
if [ $rc -eq 0 ]; then
    $PY options/transient-c/post_c.py "$name" --steady-json options/transient-c/out/steady3d/tc_center_ss.json \
        > "$case_dir.meta/post.json" 2> "$case_dir.meta/post.err" || rc=11
    for p in $post; do
        case $p in
            oneway) $PY options/transient-c/oneway_c.py "$name" --mode radiation >> "$case_dir.meta/post_steps.log" 2>&1
                    $PY options/transient-c/oneway_c.py "$name" --mode frozen --gas-from "${name/load/s_pre}" \
                        >> "$case_dir.meta/post_steps.log" 2>&1 ;;
            unload) for g in AR HE; do
                        $PY options/transient-c/unload_c.py "$name" --gas $g >> "$case_dir.meta/post_steps.log" 2>&1
                        $PY options/transient-c/unload_c.py "$name" --gas $g --stroke-C 385 >> "$case_dir.meta/post_steps.log" 2>&1
                    done ;;
            stress) case $name in
                        *load*)   st="0 2 4 8 16 30 60 120 300 600" ;;
                        *cool*)   st="0 300 600 1200 1800 2700 3600 5400" ;;
                        *heatup*) st="300 600 1200 1800 2400 3000 3300" ;;
                        *)        st="0" ;;
                    esac
                    $PY options/transient-c/stress_c.py "$name" --times $st >> "$case_dir.meta/post_steps.log" 2>&1 ;;
        esac
    done
    cp -f "$TC"/out/{coupled,unload,stress}/"$name"* "$case_dir.meta/" 2>/dev/null || true
fi
# keep: the solid's .frd (every window), the deck, logs, the gas's final and every written time folder (12 per run),
# postProcessing; drop the decomposed processor copies
rm -rf "$case_dir"/fluid/processor*
prov end "$case_dir.meta" --exit $rc --state "$([ $rc -eq 0 ] && echo finished || echo failed)" \
    --dropped "fluid/processor*: decomposed copies of the reconstructed gas fields"
exit $rc
