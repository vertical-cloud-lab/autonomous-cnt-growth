#!/bin/bash
#SBATCH --job-name=transC-pack
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=16G
#SBATCH --time=4:00:00
#SBATCH --output=%x-%j.out
# Issue 84, ORC session 51214969545 (2026-12-23), part A: close the provenance records of the 8 transc1 runs Slurm
# ended at their time limit (close_timeouts.py), then pack the whole campaign with run 11's pack.py at c227301 plus
# session 84-49981721876's parallel scan (pack_local.diff), as orc-session-2026-12-18.md's fetch item 1 says.
export RUN_DIR=$HOME/cnt_hpc/runs/84-49981721876/D-transient CAMPAIGN=transc1 PY=$HOME/cnt_hpc/shared/venv-optc/bin/python
. "$RUN_DIR/repo/simulation/coupled-cht/orc/lib.sh"
ME=$HOME/cnt_hpc/runs/84-51214969545/A-transc1
T11=$ME/run11
echo "close start $(stamp)"
"$PY" "$ME/close_timeouts.py" "$T11" "$CHT_RUNS" --apply orc_tc_heatup_center orc_tc_heatup_low orc_tc_heatup_high725 \
    orc_tc_heatup_high775 orc_tc_load_center_w1 orc_tc_load_center_w4 orc_tc_load_center_explicit \
    orc_tc_s_pre_center_medium || { echo "close failed $(stamp)"; exit 3; }
echo "pack start $(stamp)"
"$PY" "$T11/pack.py" pack "$CHT_RUNS" --out "$WORK/fetch/$CAMPAIGN" --threads 8; rc=$?
echo "pack exit $rc $(stamp)"
tail -3 "$CHT_RUNS/MANIFEST.csv" | cut -c1-160
exit $rc
