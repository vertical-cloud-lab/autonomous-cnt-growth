#!/usr/bin/env python3
"""Color stills and a turntable of the Alicat MC reconstruction (our own renders of _mc.parts(); no
third-party imagery). Used for each part's render.png and the progress video.

  python _render.py still out.png --label "Alicat MC-1SLPM-D-DB9M" [--view front-left|back-right|top|...]
  python _render.py turntable out.mp4 --label "..." [--frames 120] [--fps 30]
  python _render.py sheet views.png --label "..."      # five orthographic views at one scale, third-angle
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
METAL = ("stainless", "DB-9")   # part names in _mc.parts() that get metallic shading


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


SHEET = {  # third-angle layout: (camera direction from the part, view up), all at one scale
    "top": ((0, 0, 1), (0, 1, 0)), "front": ((0, -1, 0), (0, 0, 1)), "inlet end (left side)": ((-1, 0, 0), (0, 0, 1)),
    "outlet end (right side)": ((1, 0, 0), (0, 0, 1)), "bottom": ((0, 0, -1), (0, -1, 0))}


def sheet(out: Path, label: str, ppm: float = 6.0, ms=None) -> None:
    """Five orthographic views at one scale (ppm px per mm), third-angle layout, with the published W, D, H and A
    dimensioned from the views' own projection, and a 20 mm scale bar."""
    ms = ms or meshes()
    win, c = 900, np.array([46.0, 13.4, 54.0])
    crops, frames = {}, {}
    for name, (dv, up) in SHEET.items():
        pl = _plotter(ms, (win, win))
        pl.set_background("white")
        pl.enable_parallel_projection()
        pl.camera_position = [tuple(c + 500 * np.array(dv, float)), tuple(c), up]
        pl.camera.parallel_scale = win / ppm / 2
        pl.enable_anti_aliasing("ssaa")
        pl.render()
        img = pl.screenshot(return_img=True)
        pl.close()
        ink = np.where((np.abs(img.astype(int) - 255).sum(axis=2) > 24))
        y0, y1, x0, x1 = ink[0].min(), ink[0].max() + 1, ink[1].min(), ink[1].max() + 1
        crops[name] = Image.fromarray(img[y0:y1, x0:x1])
        upv = np.array(up, float)
        frames[name] = (np.cross(-np.array(dv, float), upv), upv, x0, y0)     # image right, image up, crop offset
    gap, head = 100, 52
    F, T, B = crops["front"], crops["top"], crops["bottom"]
    L, R = crops["inlet end (left side)"], crops["outlet end (right side)"]
    W = L.width + F.width + R.width + 4 * gap
    H = head + T.height + F.height + B.height + 4 * gap + 40
    sheet_im = Image.new("RGB", (W, H), "white")
    fx, fy = L.width + 2 * gap, head + T.height + 2 * gap
    pos = {"front": (fx, fy), "top": (fx, fy - gap - T.height), "bottom": (fx, fy + F.height + gap),
           "inlet end (left side)": (fx - gap - L.width, fy), "outlet end (right side)": (fx + F.width + gap, fy)}
    d = ImageDraw.Draw(sheet_im)
    try:
        f1, f2 = ImageFont.load_default(size=20), ImageFont.load_default(size=14)
    except TypeError:
        f1 = f2 = None
    for name, (x, y) in pos.items():
        sheet_im.paste(crops[name], (x, y))
        d.text((x, y - 20), name, fill=(70, 70, 70), font=f2)

    def px(view, X):
        r, u, x0, y0 = frames[view]
        q = np.array(X, float) - c
        return (pos[view][0] + win / 2 + ppm * r @ q - x0, pos[view][1] + win / 2 - ppm * u @ q - y0)

    def dim(view, A, B_, off, text):
        a, b = np.array(px(view, A)), np.array(px(view, B_))
        o = np.array(off, float)
        col = (180, 40, 40)
        for e in (a, b):                                   # extension lines
            d.line([tuple(e + o / np.linalg.norm(o) * 3), tuple(e + o * 1.15)], fill=col, width=1)
        a2, b2 = a + o, b + o
        d.line([tuple(a2), tuple(b2)], fill=col, width=1)
        t = (b2 - a2) / np.linalg.norm(b2 - a2)
        n = np.array([-t[1], t[0]])
        for e, s_ in ((a2, 1), (b2, -1)):                  # arrowheads
            d.polygon([tuple(e), tuple(e + s_ * 9 * t + 3.5 * n), tuple(e + s_ * 9 * t - 3.5 * n)], fill=col)
        m = (a2 + b2) / 2
        w = d.textlength(text, font=f2) if hasattr(d, "textlength") else 7 * len(text)
        if abs(t[0]) > abs(t[1]):
            d.text((m[0] - w / 2, m[1] + (4 if o[1] > 0 else -20)), text, fill=col, font=f2)
        else:
            d.text((m[0] + (6 if o[0] > 0 else -w - 6), m[1] - 8), text, fill=col, font=f2)

    M = _mc
    dim("front", (0, 0, 0), (M.W, 0, 0), (0, 34), f"W {M.W}")
    dim("front", (M.W, 0, 0), (M.W, 0, M.H), (40, 0), f"H {M.H}")
    dim("outlet end (right side)", (M.W, 0, 0), (M.W, M.D, 0), (0, 34), f"D {M.D}")
    dim("outlet end (right side)", (M.W, M.D, 0), (M.W, M.D, M.PORT_Z), (22, 0), f"A {M.PORT_Z}")
    sx, sy = 24, H - 60
    d.line([(sx, sy), (sx + 20 * ppm, sy)], fill=(30, 30, 30), width=3)
    for t in (0, 20 * ppm):
        d.line([(sx + t, sy - 6), (sx + t, sy + 6)], fill=(30, 30, 30), width=2)
    d.text((sx, sy + 8), "20 mm", fill=(30, 30, 30), font=f2)
    d.text((14, 10), label + ": third-angle views at one scale, published dimensions (mm)",
           fill=(25, 25, 25), font=f1)
    d.text((14, H - 24), NOTE, fill=(95, 95, 95), font=f2)
    sheet_im.save(out)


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
    ap.add_argument("what", choices=("still", "turntable", "sheet"))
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
    elif a.what == "sheet":
        sheet(a.out, a.label)
    else:
        turntable(a.out, a.label, a.frames, a.fps)
