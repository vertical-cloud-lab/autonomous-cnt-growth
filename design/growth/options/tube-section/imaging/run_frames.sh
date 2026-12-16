#!/bin/bash
# All side-view walls, f/8, with a backlight that fills the lens NA and with a 0.5 deg (half-angle) one.
cd "$(dirname "$0")"
source /tmp/cadvenv/bin/activate
python frames.py --frames 8 --round-window ../cht/out/ts_round_slots_Tf750_Q1500_r1.4_poff_window.npz > out/frames_fill.log 2>&1
python frames.py --frames 8 --backlight-deg 0.5 --round-window ../cht/out/ts_round_slots_Tf750_Q1500_r1.4_poff_window.npz > out/frames_bl05.log 2>&1
echo done >> out/frames_bl05.log
