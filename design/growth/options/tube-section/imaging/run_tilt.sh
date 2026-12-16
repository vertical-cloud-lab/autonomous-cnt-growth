#!/bin/bash
# Backlight pointing (or far-window wedge) sweep for section 2 with the 0.5 deg backlight: issue 84 tube-section study.
cd "$(dirname "$0")"
W=../cht/out/ts_dflat_Tf750_Q1500_r1.4_poff_window.npz
for t in 0.5 1 2; do
  /tmp/cadvenv/bin/python frames.py --backlight-deg 0.5 --backlight-tilt-mrad $t --dflat-window $W \
      --only S2_dflat_polished > out/frames_tilt${t}.log 2>&1
done
echo done >> out/frames_tilt2.log
