#!/bin/bash
# Second attempt of the partial post step: the first (array 16646339, shadow campaign transc1post) ran post_c.py and
# stress_c.py but wrote no provenance records, since the session worktree had no run-11 tools (gitignored, from
# get_tools.sh); its outputs stay where they are. Copy the tools from A-transc1/run11 (C-sweep's patched pack.py and the
# pinned provenance.py) into the worktree, make the shadow campaign transc1partial, and submit.
set -euo pipefail
A=$HOME/cnt_hpc/runs/84-51214969545/A-transc1
OLD=$HOME/cnt_hpc/runs/84-49981721876/D-transient/work/campaigns/transc1
T=$A/repo/simulation/coupled-cht/orc/run11; mkdir -p "$T"
cp -n "$A"/run11/{provenance.py,pack.py,request_upload.py} "$T"/
md5sum "$T"/provenance.py "$T"/pack.py | cut -c1-12
S=$A/work/campaigns/transc1partial; mkdir -p "$S"
for m in _csolid_coarse _csolid_medium; do [ -L "$S/$m" ] || ln -s "$OLD/$m" "$S/$m"; done
for n in orc_tc_heatup_center orc_tc_heatup_low orc_tc_heatup_high725 orc_tc_heatup_high775 orc_tc_load_center_w1 \
         orc_tc_load_center_w4 orc_tc_load_center_explicit orc_tc_s_pre_center_medium; do
    mkdir -p "$S/$n"
    for f in run.json solid fluid; do [ -L "$S/$n/$f" ] || ln -s "$OLD/$n/$f" "$S/$n/$f"; done
done
cd "$A" && sbatch --parsable --array=0-7 post_partial.sbatch
