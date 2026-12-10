#!/usr/bin/env python3
"""Orbit video of the checked cold-wall integration (render, not a photo).

    xvfb-run -a -s "-screen 0 1920x1080x24" python orbit.py --out out     # writes coldwall_orbit.mp4
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import model as M  # noqa: E402


def main() -> int:
    import imageio.v2 as imageio
    import pyvista as pv
    from PIL import Image

    import render as R

    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=HERE / "out")
    ap.add_argument("--frames", type=int, default=72)
    a = ap.parse_args()
    p = M.Params()
    parts, meta = M.build_coldwall(p)
    res = M.check(parts, meta, p)
    if not all(ok for _, ok, _ in res):
        print("checks fail; not rendering")
        return 1
    # Meshes only: write the STLs, not the STEP, so the committed STEP and its manifest hash stay put.
    stl = M.stl_dir(a.out)
    stl.mkdir(parents=True, exist_ok=True)
    for n, d in parts.items():
        f = stl / f"coldwall_{n}.stl"
        if not f.exists():
            M.cq.exporters.export(d["shape"], str(f), tolerance=0.05, angularTolerance=0.2)
    ms = R.meshes(parts, a.out, "coldwall")
    commit = R._commit()
    frames = []
    for k in range(a.frames):
        ang = -2.0 + 2 * math.pi * k / a.frames
        pl = pv.Plotter(off_screen=True, window_size=(1280, 720))
        pl.set_background("white")
        for n, d in parts.items():
            pl.add_mesh(ms[n], color=d["color"], opacity=d["opacity"], smooth_shading=True, split_sharp_edges=True)
        r = 720
        pl.camera_position = [(-95 + r * math.cos(ang), r * math.sin(ang), 330), (-95, 0, 5), (0, 0, 1)]
        pl.enable_anti_aliasing("ssaa")
        img = pl.screenshot(return_img=True)
        pl.close()
        frames.append(R.caption(img, "Side-view height imaging on a generic cold-wall chamber (OPT-1)",
                                f"Render of the checked model at {commit}; reactor is a placeholder for the growth-reactor task; not a photo"))
    with imageio.get_writer(a.out / "coldwall_orbit.mp4", fps=24, codec="libx264", quality=8) as w:
        for f in frames:
            w.append_data(f)
    Image.fromarray(frames[0]).save(a.out / "coldwall_orbit_first.png")
    print("wrote coldwall_orbit.mp4")
    return 0


if __name__ == "__main__":
    sys.exit(main())
