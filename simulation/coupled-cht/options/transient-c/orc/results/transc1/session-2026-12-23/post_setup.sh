#!/bin/bash
# The shadow campaign transc1post: one folder per stalled run with links to its run.json, solid/ and fluid/ in session
# 84-49981721876's campaign (read only), plus the solid models; stress_c.py writes its decks here, not there.
set -euo pipefail
A=$HOME/cnt_hpc/runs/84-51214969545/A-transc1
OLD=$HOME/cnt_hpc/runs/84-49981721876/D-transient/work/campaigns/transc1
[ -L "$A/repo" ] || ln -s ../repo "$A/repo"
S=$A/work/campaigns/transc1post; mkdir -p "$S"
for m in _csolid_coarse _csolid_medium; do [ -L "$S/$m" ] || ln -s "$OLD/$m" "$S/$m"; done
for n in orc_tc_heatup_center orc_tc_heatup_low orc_tc_heatup_high725 orc_tc_heatup_high775 orc_tc_load_center_w1 \
         orc_tc_load_center_w4 orc_tc_load_center_explicit orc_tc_s_pre_center_medium; do
    mkdir -p "$S/$n"
    for f in run.json solid fluid; do [ -L "$S/$n/$f" ] || ln -s "$OLD/$n/$f" "$S/$n/$f"; done
done
ls "$S" | wc -l
test -f "$A/repo/simulation/coupled-cht/options/transient-c/out/steady3d/tc_center_ss.json" && echo steady_json_ok
cd "$A" && sbatch --parsable --array=0-7 post_partial.sbatch
