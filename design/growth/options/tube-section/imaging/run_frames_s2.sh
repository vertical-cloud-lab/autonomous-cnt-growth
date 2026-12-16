#!/bin/bash
# Section 2 again with its own CHT window field (the first pass used PR 87's square-section field as a proxy).
cd "$(dirname "$0")"
source /tmp/cadvenv/bin/activate
DW=../cht/out/ts_dflat_Tf750_Q1500_r1.4_poff_window.npz
python frames.py --frames 8 --only S2_dflat_polished --dflat-window $DW > out/frames_fill_s2.log 2>&1
python frames.py --frames 8 --backlight-deg 0.5 --only S2_dflat_polished --dflat-window $DW > out/frames_bl05_s2.log 2>&1
cd .. && python figures.py frames > out/figures_frames.log 2>&1
echo done >> imaging/out/frames_bl05_s2.log
