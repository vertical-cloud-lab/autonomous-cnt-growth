#!/usr/bin/env python3
"""Every frame's camera on the lab plan stays out from behind the walls the lab cell draws (north and west).

Ping A's renderer blends shots by orbiting the look point. On the lab plan the room shot (camera outside the room,
south-east, high) and the at-line shot face each other, so the orbit swung the camera behind the drawn north or west
wall for about half a second in S2 and S3, and those frames showed the wall from outside. lab_cell.blend_straight
moves the camera along a straight line instead. This check walks the camera track of S1 to S4 as render.py builds it
(same plan.pkl, shots and blend) and fails if any camera stands more than 50 mm behind either wall.

    CNT_CELL_LAYOUT=lab CNT_VENDOR_CAD=off python design/lab-layout/check_cameras.py   # after run.py
"""
from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CELL = HERE.parents[0] / "robotics" / "cell"


def cam_pos(shot):
    look, d, az, el = shot
    a, e = math.radians(az), math.radians(el)
    return np.asarray(look, float) - d * np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])


def main() -> int:
    if os.environ.get("CNT_CELL_LAYOUT") != "lab":
        print("set CNT_CELL_LAYOUT=lab (the check is for the lab plan's renders)")
        return 2
    sys.path.insert(0, str(CELL))
    sys.argv = [sys.argv[0]]
    import render as R          # ping A's renderer first: cell.py puts design/robotics/cad (another render.py) on the path
    CM = sys.modules["cell"]
    L, W = CM.rob.P["room_x"], CM.rob.P["room_y"]
    samples, _ = R.load_inputs()
    out, bad_all = {}, 0
    for seq in ("S1", "S2", "S3", "S4"):
        frames = R.timeline(samples, seq)
        cams, _ = R.camera_track(samples, frames)
        bad = [f for f, c in enumerate(cams) if cam_pos(c)[0] < -50.0 or cam_pos(c)[1] > W + 50.0]
        out[seq] = dict(frames=len(frames), behind_wall=len(bad), first=bad[0] if bad else None)
        bad_all += len(bad)
        print(f"{seq}: {len(frames)} frames, {len(bad)} with the camera behind the north or west wall")
    (HERE / "out" / "camera_check.json").write_text(json.dumps(dict(
        room_mm=[L, W], blend=R.blend_shot.__name__, seqs=out, ok=bad_all == 0), indent=1) + "\n")
    print("PASS" if bad_all == 0 else "FAIL")
    return 0 if bad_all == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
