#!/usr/bin/env python3
"""Color stills and a turntable of the Alicat MC reconstruction (our own renders of _mc.parts(); no
third-party imagery). Used for each part's render.png and the progress video.

  python _render.py still out.png --label "Alicat MC-1SLPM-D-DB9M" [--view front-left|back-right|top|...]
  python _render.py turntable out.mp4 --label "..." [--frames 120] [--fps 30]
"""
from __future__ import annotations

import argparse
import math
import subprocess
import sys
import tempfile
from pathlib import Path

import cadquery as cq
import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _mc  # noqa: E402

VIEWS = {  # direction from the part's center to the camera (part frame), up = +z
    "front-left": (-0.55, -1.0, 0.45), "front-right": (0.6, -1.0, 0.45), "back-right": (0.7, 1.0, 0.5),
    "back-left": (-0.7, 1.0, 0.5), "top": (0.0, -0.25, 1.0), "front": (0.0, -1.0, 0.0),
    "outlet-end": (1.0, -0.15, 0.2), "inlet-end": (-1.0, -0.15, 0.2), "bottom": (0.2, -0.4, -1.0),
    "front-ortho": (0.0, -1.0, 0.0), "top-ortho": (0.0, -0.001, 1.0), "outlet-ortho": (1.0, 0.0, 0.0), "bottom-ortho": (0.0, 0.001, -1.0)}
METAL = ("SS", "DB-9")


def meshes(tol: float = 0.01) -> list[tuple[str, pv.PolyData, str]]:
    out = []
    with tempfile.TemporaryDirectory() as td:
        for i, (name, shape, color) in enumerate(_mc.parts()):
            f = Path(td) / f"p{i}.stl"
            cq.exporters.export(cq.Workplane().add(shape), str(f), tolerance=tol, angularTolerance=0.05)
            out.append((name, pv.read(str(f)), color))
    return out


def _plotter(ms, size):
    pl = pv.Plotter(off_screen=True, window_size=size, lighting="none")
    pl.set_background("#f4f5f6", top="#ffffff")
    for pos, inten in (((-300, -400, 500), 0.75), ((400, -250, 200), 0.45), ((100, 500, 300), 0.35),
                       ((0, 0, -400), 0.15)):
        pl.add_light(pv.Light(position=pos, focal_point=(45, 13, 50), intensity=inten, positional=False))
    pl.add_light(pv.Light(light_type="headlight", intensity=0.3))
    for name, m, c in ms:
        metal = any(k in name for k in METAL)
        pl.add_mesh(m, color=c, smooth_shading=True, split_sharp_edges=True, ambient=0.18,
                    diffuse=0.75 if metal else 0.85, specular=0.55 if metal else 0.3, specular_power=35 if metal else 18)
        e = m.extract_feature_edges(28, boundary_edges=False, non_manifold_edges=False, manifold_edges=False)
        if e.n_points:
            pl.add_mesh(e, color="#5b636b" if metal else "#4a4f57", line_width=1)
    return pl


def _caption(img: np.ndarray, label: str, note: str) -> Image.Image:
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    try:
        f1, f2 = ImageFont.load_default(size=20), ImageFont.load_default(size=14)
    except TypeError:
        f1 = f2 = None
    d.text((14, 10), label, fill=(25, 25, 25), font=f1)
    d.text((14, im.height - 24), note, fill=(95, 95, 95), font=f2)
    return im


NOTE = "render of a reconstruction from Alicat's drawing and calibrated photos (not a photo, not vendor CAD); mm"


def still(out: Path, label: str, view: str = "front-left", size=(1000, 820), ms=None, parallel: bool = False) -> None:
    ms = ms or meshes()
    pl = _plotter(ms, size)
    if parallel:
        pl.enable_parallel_projection()
    v = np.array(VIEWS[view], float)
    v /= np.linalg.norm(v)
    c = np.array([46.0, 13.4, 52.0])
    pl.camera_position = [tuple(c + 420 * v), tuple(c), (0, 0, 1) if abs(v[2]) < 0.9 else (0, 1, 0)]
    pl.camera.view_angle = 24
    pl.reset_camera()
    pl.camera.zoom(1.05)
    pl.enable_anti_aliasing("ssaa")
    img = pl.screenshot(return_img=True)
    pl.close()
    _caption(img, label, NOTE).save(out)


def turntable(out: Path, label: str, frames: int = 120, fps: int = 30, size=(960, 760)) -> None:
    ms = meshes()
    pl = _plotter(ms, size)
    c = np.array([46.0, 13.4, 54.0])
    pl.enable_anti_aliasing("ssaa")
    with tempfile.TemporaryDirectory() as td:
        for i in range(frames):
            a = math.radians(-110 + 360 * i / frames)
            r, el = 330.0, math.radians(18 + 10 * math.sin(2 * math.pi * i / frames))
            pos = c + r * np.array([math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)])
            pl.camera_position = [tuple(pos), tuple(c), (0, 0, 1)]
            pl.camera.view_angle = 26
            pl.render()                     # screenshot() alone returns the previous frame's buffer off screen
            img = pl.screenshot(return_img=True)
            _caption(img, label, NOTE).save(Path(td) / f"f{i:04d}.png")
        pl.close()
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", str(Path(td) / "f%04d.png"),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", str(out)], check=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("still", "turntable"))
    ap.add_argument("out", type=Path)
    ap.add_argument("--label", default="Alicat MC mid-range body, DB-9 male (reconstruction)")
    ap.add_argument("--view", default="front-left", choices=sorted(VIEWS))
    ap.add_argument("--frames", type=int, default=120)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--size", default="1000x820", help="WxH of a still")
    ap.add_argument("--parallel", action="store_true", help="orthographic still")
    a = ap.parse_args()
    if a.what == "still":
        still(a.out, a.label, a.view, tuple(int(v) for v in a.size.split("x")), parallel=a.parallel)
    else:
        turntable(a.out, a.label, a.frames, a.fps)
