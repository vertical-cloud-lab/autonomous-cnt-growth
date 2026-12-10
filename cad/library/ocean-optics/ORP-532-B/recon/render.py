"""Renders of the reconstruction (our geometry only): stills from named views and a turntable.

    xvfb-run -a python recon/render.py still out.png [--barrel lwd47|standard] [--view iso|top|front|rear|bottom]
    xvfb-run -a python recon/render.py turntable out.mp4 [--frames 120]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pyvista as pv

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mesh import meshes  # noqa: E402

VIEWS = {  # camera direction (from the target toward the camera) and view-up, part frame
    "iso": ((-0.55, 0.62, 0.56), (0, 1, 0)),
    "iso_rear": ((-0.45, 0.6, -0.66), (0, 1, 0)),
    "top": ((0, 1, 0), (0, 0, 1)),
    "front": ((-1, 0, 0), (0, 1, 0)),
    "rear": ((0, 0, -1), (0, 1, 0)),
    "bottom": ((0, -1, 0), (0, 0, 1)),
}


def scene(ms, off_screen=True, size=(1600, 1000)):
    pl = pv.Plotter(off_screen=off_screen, window_size=size)
    pl.set_background("white")
    for name, m in ms.items():
        faces = np.hstack([np.full((len(m["F"]), 1), 3), m["F"]]).ravel()
        mesh = pv.PolyData(m["V"], faces)
        metal = "steel" in m["material"] or "armor" in m["material"]
        pl.add_mesh(mesh, color=m["color"], smooth_shading=True, specular=0.6 if metal else 0.15,
                    specular_power=30 if metal else 10, metallic=0.0, ambient=0.18, diffuse=0.85)
    pl.enable_anti_aliasing("ssaa")
    return pl


def set_view(pl, ms, view, zoom=1.0, center=None):
    allV = np.vstack([m["V"] for m in ms.values()])
    c = allV.mean(0) if center is None else np.asarray(center)
    d, up = VIEWS[view] if isinstance(view, str) else view
    d = np.asarray(d, float) / np.linalg.norm(d)
    R = np.linalg.norm(allV.max(0) - allV.min(0))
    pl.camera.position = tuple(c + d * R * 2.2)
    pl.camera.focal_point = tuple(c)
    pl.camera.up = tuple(up)
    pl.camera.view_angle = 30.0
    pl.reset_camera_clipping_range()
    pl.camera.zoom(zoom)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["still", "turntable"])
    ap.add_argument("out")
    ap.add_argument("--barrel", default="lwd47")
    ap.add_argument("--view", default="iso")
    ap.add_argument("--zoom", type=float, default=1.0)
    ap.add_argument("--stub", type=float, default=None)
    ap.add_argument("--frames", type=int, default=120)
    a = ap.parse_args()
    ms = meshes(barrel=a.barrel, stub=a.stub)
    pl = scene(ms)
    if a.mode == "still":
        set_view(pl, ms, a.view, a.zoom)
        pl.screenshot(a.out)
        return
    import imageio.v2 as imageio
    allV = np.vstack([m["V"] for m in ms.values()])
    c = (allV.max(0) + allV.min(0)) / 2
    w = imageio.get_writer(a.out, fps=30, quality=8)
    for i in range(a.frames):
        th = 2 * np.pi * i / a.frames
        d = (np.sin(th) * 0.8, 0.45, np.cos(th) * 0.8)
        set_view(pl, ms, (d, (0, 1, 0)), a.zoom, center=c)
        w.append_data(pl.screenshot(return_img=True))
    w.close()


if __name__ == "__main__":
    main()
