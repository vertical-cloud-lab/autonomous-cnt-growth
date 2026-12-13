#!/usr/bin/env python3
"""Check the lab clips' frames before upload: every frame a whole 1920 x 1080 image, and no label that alternates
between two spots from one frame to the next (frame i differs from both neighbors while the neighbors match each
other, the A-B-A pattern two render processes with separate label memories made). Writes out/frame_check.json.

    CNT_CELL_LAYOUT=lab /tmp/cadvenv/bin/python design/lab-layout/check_frames.py [clip ...]

The frames live in design/robotics/cell/build/lab/frames/<clip>/ (not committed), so this runs where the clips were
rendered.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
FRAMES = HERE.parents[0] / "robotics" / "cell" / "build" / "lab" / "frames"
CLIPS = ["overview_cad", "S1_cad", "S2_cad", "S3_cad", "S4_cad", "S1_mujoco", "S2_mujoco", "S3_mujoco", "S4_mujoco"]
W, H = 1920, 1080
TOP, BOT = 50, 880            # the scene band (the title bar and the caption lines change with the text)
DIFF = 40                     # gray levels: a pixel counts as changed past this
MIN_PX = 600                  # changed pixels (at 480 x 270) for a frame to count as different from its neighbor:
                              # labels alternating in the first two-process S1 render changed about 3,600; the robot
                              # turning in place with a label that stays put (S3 frame 493) changed 400 to 550


def small(f: Path) -> np.ndarray:
    im = Image.open(f)
    if im.size != (W, H):
        raise ValueError(f"{f.name} is {im.size[0]} x {im.size[1]}")
    g = np.asarray(im.convert("L").resize((480, 270)), dtype=np.float32)
    return g[TOP * 270 // H: BOT * 270 // H]


def check(clip: str) -> dict:
    fs = sorted((FRAMES / clip).glob("*.jpg"))
    if not fs:
        return dict(frames=0, ok=False, note="no frames")
    bad_size, flick = [], []
    p2 = p1 = None
    for i, f in enumerate(fs):
        try:
            cur = small(f)
        except ValueError as e:
            bad_size.append(str(e))
            p2 = p1 = None
            continue
        if p2 is not None:
            n01 = int((np.abs(p1 - p2) > DIFF).sum())
            n12 = int((np.abs(cur - p1) > DIFF).sum())
            n02 = int((np.abs(cur - p2) > DIFF).sum())
            if min(n01, n12) > MIN_PX and n02 < 0.5 * min(n01, n12):
                flick.append(i - 1)
        p2, p1 = p1, cur
    return dict(frames=len(fs), wrong_size=bad_size[:5], n_wrong_size=len(bad_size), aba_frames=flick[:20],
                n_aba=len(flick), ok=not bad_size and not flick)


def main() -> int:
    clips = sys.argv[1:] or CLIPS
    out = HERE / "out" / "frame_check.json"
    res = json.loads(out.read_text()) if out.exists() else {}
    for c in clips:
        res[c] = check(c)
        r = res[c]
        print(f"{c}: {r['frames']} frames, {r.get('n_wrong_size', 0)} not 1920 x 1080, {r.get('n_aba', 0)} A-B-A "
              f"frames {'PASS' if r['ok'] else 'FAIL'}", flush=True)
    out.write_text(json.dumps(res, indent=1) + "\n")
    return 0 if all(res[c]["ok"] for c in clips) else 1


if __name__ == "__main__":
    sys.exit(main())
