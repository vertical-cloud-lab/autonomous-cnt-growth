#!/bin/bash
# The one-way runs' post step: links for their run.json and solid/ in the shadow campaign transc1partial, then submit.
set -euo pipefail
A=$HOME/cnt_hpc/runs/84-51214969545/A-transc1
OLD=$HOME/cnt_hpc/runs/84-49981721876/D-transient/work/campaigns/transc1
S=$A/work/campaigns/transc1partial
for p in center low high725 high775; do for m in frozen radiation; do
    n=orc_tc_load_${p}_ow_$m; mkdir -p "$S/$n"
    for f in run.json solid; do [ -L "$S/$n/$f" ] || ln -s "$OLD/$n/$f" "$S/$n/$f"; done
done; done
cd "$A" && sbatch --parsable --array=0-7 post_oneway.sbatch
