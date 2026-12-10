#!/usr/bin/env python3
"""Render the CAD model (../build.py) through a fitted reference camera: our own render, no third-party pixels.

    python render_views.py fit_result.yaml VIEW OUT.png [--scale 0.5] [--label TEXT]

The fitted pinhole (focal f, pose r, t, principal point cx, cy) becomes a pyvista camera: center C = -R^T t, looking
along R's third row, up = -R's second row, vertical view angle 2 atan(H / 2f). VTK puts the principal point at the
window center, so the model is rendered on a larger canvas centered on (cx, cy) and cropped back to the image frame.
Radial distortion (k1) is not applied; it is zero for KLA's renders and under 1 % at the edges of the video frames.
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))


def rodrigues(r):
    import cv2
    return cv2.Rodrigues(np.asarray(r, float))[0]


def render_view(res, view, out, scale=0.5, label=None):
    import build
    from PIL import ImageDraw
    rv = res["views"][view]
    f = rv["f_px"][0] * scale
    cx, cy = rv["cx"] * scale, rv["cy"] * scale
    W, H = int(round(2 * rv["cx_center"][0] * scale)), int(round(2 * rv["cx_center"][1] * scale))
    R = rodrigues(rv["r"]); t = np.asarray(rv["t"], float)
    C = -R.T @ t
    fwd, up = R[2], -R[1]
    # canvas centered on the principal point, large enough to hold the whole image frame
    hw = int(math.ceil(max(cx, W - cx))); hh = int(math.ceil(max(cy, H - cy)))
    Wc, Hc = 2 * hw, 2 * hh
    va = math.degrees(2 * math.atan(Hc / 2 / f))
    big = build.render(None, "open" if rv["lid_deg"][0] else "closed", size=(Wc, Hc), label=False,
                       lid_deg=rv["lid_deg"][0] or None, camera=(tuple(C), tuple(C + 1000 * fwd), tuple(up), va))
    x0, y0 = int(round(hw - cx)), int(round(hh - cy))
    im = big.crop((x0, y0, x0 + W, y0 + H))
    d = ImageDraw.Draw(im)
    txt = label or (f"Our model of the KLA G200X through the camera fitted to reference view {view} "
                    f"(f {rv['f_px'][0]:.0f} px, lid {rv['lid_deg'][0]:.1f} deg). Render, not a photo.")
    d.rectangle([0, im.height - 30, im.width, im.height], fill=(255, 255, 255))
    d.text((10, im.height - 22), txt, fill=(40, 40, 40))
    im.save(out)
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("result"); ap.add_argument("view"); ap.add_argument("out")
    ap.add_argument("--scale", type=float, default=0.5)
    ap.add_argument("--size", default="", help="W,H of the reference image (default: from the annotations file)")
    ap.add_argument("--annotations", default=str(HERE / "annotations.yaml"))
    ap.add_argument("--label", default=None)
    a = ap.parse_args()
    res = yaml.safe_load(open(a.result))
    if a.size:
        W, H = (int(v) for v in a.size.split(","))
    else:
        W, H = yaml.safe_load(open(a.annotations))["views"][a.view]["size"]
    res["views"][a.view]["cx_center"] = [W / 2, H / 2]
    render_view(res, a.view, a.out, a.scale, a.label)


if __name__ == "__main__":
    main()
