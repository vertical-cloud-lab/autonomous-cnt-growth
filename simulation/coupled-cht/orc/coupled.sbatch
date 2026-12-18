#!/bin/bash
#SBATCH --job-name=cht-coupled
#SBATCH --nodes=1
#SBATCH --ntasks=8
#SBATCH --cpus-per-task=1
#SBATCH --mem=24G
#SBATCH --time=24:00:00
#SBATCH --output=%x-%j.out
# The two-way preCICE heat-up (OpenFOAM gas <-> CalculiX solids with cavity radiation), from cold to 1800 s with
# 10 s coupling windows: twice run_coupled.py's runner settings (900 s, 20 s windows), on the medium solid mesh.
# Six ranks for the gas, two threads for CalculiX (serial-implicit coupling runs them in turn, so they share 8).
#   sbatch --export=ALL,RUN_DIR=...,CAMPAIGN=cht1 orc/coupled.sbatch
. "$RUN_DIR/repo/simulation/coupled-cht/orc/lib.sh"
cd "$CC_DIR"
name=${COUPLED_NAME:-coupled_h2ar60_1800}
spec=${COUPLED_SPEC:-'{"t_end":1800,"window":10,"n_sub":10,"nproc":6,"ccx_threads":2,"max_it":8,"tol_T":1e-3,"tol_q":2e-2,"rays":4000,"solid_level":"medium","src":"base_h2ar60"}'}
run="$CHT_RUNS/$name"; mkdir -p "$run"
lock="$run/env_lock.txt"; env_lock > "$lock"
prov begin "$run" --job coupled --script "$0" --lock "$lock" --input "$CHT_SIF" "$CC_DIR/precice/run_coupled.py"
prov cmd "$run" -- $PY precice/run_coupled.py "$name" --spec "$spec"
$PY precice/run_coupled.py "$name" --spec "$spec" > "$run/run_coupled.log" 2>&1
rc=$?
[ $rc -eq 0 ] && { $PY precice/post_coupled.py "$name" > "$run/post.json" 2> "$run/post.err" || rc=11; }
rm -rf "$run"/fluid/processor*
prov end "$run" --exit $rc --state "$([ $rc -eq 0 ] && echo finished || echo failed)" \
    --dropped "fluid/processor*: decomposed copies of the reconstructed gas fields"
exit $rc
