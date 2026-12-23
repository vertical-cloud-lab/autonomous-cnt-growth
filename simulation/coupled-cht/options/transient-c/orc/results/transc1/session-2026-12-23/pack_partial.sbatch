#!/bin/bash
#SBATCH --job-name=transC-packpartial
#SBATCH --cpus-per-task=4
#SBATCH --mem=8G
#SBATCH --time=1:00:00
#SBATCH --output=%x-%j.out
# Issue 84, ORC session 51214969545: pack the partial post campaign (array 16646417) with run 11's patched pack.py.
export RUN_DIR=$HOME/cnt_hpc/runs/84-51214969545/A-transc1 CAMPAIGN=transc1partial PY=$HOME/cnt_hpc/shared/venv-optc/bin/python
. "$RUN_DIR/repo/simulation/coupled-cht/orc/lib.sh"
"$PY" "$RUN_DIR/run11/pack.py" pack "$CHT_RUNS" --out "$WORK/fetch/$CAMPAIGN" --threads 4
