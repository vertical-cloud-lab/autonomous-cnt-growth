#!/bin/bash
#SBATCH --job-name=transC-postpartial
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=32G
#SBATCH --time=3:00:00
#SBATCH --output=%x-%A_%a.out
# Issue 84, ORC session 51214969545 (2026-12-23), part A: the post step that tc.sbatch never reached for the 7 transc1
# runs that stalled in their last coupling window, and for the medium steady start (4 of 40 windows), run on their
# partial outputs: post_c.py (per-window CSV and summary) and, for the heat-ups, stress_c.py at tc.sbatch's times
# (3300 s falls on the last finished window, 3290 s). The cases are read from session 84-49981721876's campaign through
# links in this session's shadow campaign (transc1partial); nothing is written there. CalculiX's stress decks go into
# the shadow case folders, and the summaries into this session's worktree (main at 1014b72) and <name>.post/.
names=(orc_tc_heatup_center orc_tc_heatup_low orc_tc_heatup_high725 orc_tc_heatup_high775 orc_tc_load_center_w1
       orc_tc_load_center_w4 orc_tc_load_center_explicit orc_tc_s_pre_center_medium)
name=${names[${SLURM_ARRAY_TASK_ID:-0}]}
export RUN_DIR=$HOME/cnt_hpc/runs/84-51214969545/A-transc1 CAMPAIGN=transc1partial PY=$HOME/cnt_hpc/shared/venv-optc/bin/python
. "$RUN_DIR/repo/simulation/coupled-cht/orc/lib.sh"
cd "$CC_DIR"
export CHT_NP=${SLURM_CPUS_PER_TASK:-2} OPENBLAS_NUM_THREADS=1
if ! command -v ccx > /dev/null; then
    mkdir -p "$WORK/bin"
    printf '#!/bin/bash\nexec apptainer exec --cleanenv "%s" ccx "$@"\n' "$CHT_SIF" > "$WORK/bin/ccx"
    chmod +x "$WORK/bin/ccx"
    export PATH="$WORK/bin:$PATH"
fi
TC="$CC_DIR/options/transient-c"
OLD=$HOME/cnt_hpc/runs/84-49981721876/D-transient/work/campaigns/transc1
pdir="$CHT_RUNS/$name.post"; mkdir -p "$pdir"
lock="$pdir/env_lock.txt"; env_lock > "$lock"
prov begin "$pdir" --job transc-postpartial --script "$RUN_DIR/post_partial.sbatch" --lock "$lock" \
    --input "$OLD/$name/run.json" "$OLD/$name/solid/solid.frd" "$OLD/$name/solid/nodes.npz" \
    "$OLD/$name/solid/precice-Solid-iterations.log" "$TC/post_c.py" "$TC/stress_c.py" "$TC/out/steady3d/tc_center_ss.json" "$CHT_SIF"
rc=0
prov cmd "$pdir" -- $PY options/transient-c/post_c.py "$name" --steady-json options/transient-c/out/steady3d/tc_center_ss.json
$PY options/transient-c/post_c.py "$name" --steady-json options/transient-c/out/steady3d/tc_center_ss.json \
    > "$pdir/post.json" 2> "$pdir/post.err" || rc=11
case $name in
    *heatup*)
        prov cmd "$pdir" -- $PY options/transient-c/stress_c.py "$name" --times 300 600 1200 1800 2400 3000 3300
        $PY options/transient-c/stress_c.py "$name" --times 300 600 1200 1800 2400 3000 3300 \
            >> "$pdir/post_steps.log" 2>&1 || rc=12 ;;
esac
cp -f "$TC"/out/{coupled,stress}/"$name"* "$pdir/" 2>/dev/null || true
prov end "$pdir" --exit $rc --state "$([ $rc -eq 0 ] && echo finished || echo failed)"
exit $rc
