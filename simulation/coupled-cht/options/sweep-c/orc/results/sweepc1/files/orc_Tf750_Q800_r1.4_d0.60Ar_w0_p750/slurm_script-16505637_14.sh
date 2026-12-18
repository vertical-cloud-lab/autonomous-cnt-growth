#!/bin/bash
#SBATCH --job-name=sweepC-post
#SBATCH --nodes=1
#SBATCH --ntasks=2
#SBATCH --cpus-per-task=1
#SBATCH --mem=8G
#SBATCH --time=1:00:00
#SBATCH --output=%x-%A_%a.out
# Session 84-49981721876, part C: redo run3d.py's post step for the cases whose window stress failed on the group
# scratch's file limit (one case a task, from redo_post_cases.txt), as a new provenance segment in the case folder.
export RUN_DIR=$HOME/cnt_hpc/runs/84-49981721876/C-sweep CAMPAIGN=sweepc1 PY=$HOME/cnt_hpc/shared/venv-optc/bin/python
. "$RUN_DIR/repo/simulation/coupled-cht/orc/lib.sh"
cd "$CC_DIR"
# CalculiX runs in the image, through the same ccx wrapper as orc/c3d.sbatch (attempt 1, job 16505460, ran without it)
if ! command -v ccx > /dev/null; then
    mkdir -p "$WORK/bin"
    [ -x "$WORK/bin/ccx" ] || { printf '#!/bin/bash\nexec apptainer exec --cleanenv "%s" ccx "$@"\n' "$CHT_SIF" > "$WORK/bin/ccx"; chmod +x "$WORK/bin/ccx"; }
    export PATH="$WORK/bin:$PATH"
fi
export CHT_NP=${SLURM_NTASKS:-2} SW="$CC_DIR/options/sweep-c"
name=$(sed -n "$((SLURM_ARRAY_TASK_ID + 1))p" "$RUN_DIR/redo_post_cases.txt")
case_dir="$CHT_RUNS/$name"
lock="$case_dir/env_lock_post.txt"; env_lock > "$lock"
prov begin "$case_dir" --job sweepc-post --script "$0" --lock "$lock" \
    --input "$CHT_SIF" "$SW/run3d.py" "$CC_DIR/options/c_post.py" "$CC_DIR/options/c_window_stress.py" "$RUN_DIR/redo_post.py"
prov cmd "$case_dir" -- $PY "$RUN_DIR/redo_post.py" "$name"
$PY "$RUN_DIR/redo_post.py" "$name" > "$case_dir/redo_post.out" 2> "$case_dir/redo_post.err"
rc=$?
cp -f "$SW/out/3d/${name}"* "$case_dir/" 2>/dev/null || true
prov end "$case_dir" --exit $rc --state "$([ $rc -eq 0 ] && echo finished || echo failed)"
exit $rc
