"""Helpers shared by the robotics model and its library renders: load a library part's build.py by path,
turn CadQuery solids into meshes, and render a part to PNG with a caption.

Loaded by path from model.py (module name 'robotics_cadlib'), so other subsystems' modules can't collide.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
LIB = REPO / "cad" / "library"
PARTS = Path(__file__).resolve().parent / "parts"
_CACHE: dict[str, object] = {}


def load(rel: str):
    """Import cad/library/<rel>/build.py (or design/robotics/cad/parts/<rel>/build.py) once, by path."""
    if rel in _CACHE:
        return _CACHE[rel]
    p = LIB / rel / "build.py"
    if not p.exists():
        p = PARTS / rel / "build.py"
    name = "robotics_lib_" + rel.replace("/", "_").replace("-", "_").replace(".", "_")
    spec = importlib.util.spec_from_file_location(name, p)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    _CACHE[rel] = mod
    return mod


def to_trimesh(shape, tol: float = 0.3):
    import trimesh

    val = shape.val() if hasattr(shape, "val") else shape
    vs, fs = val.tessellate(tol)
    return trimesh.Trimesh(np.array([(v.x, v.y, v.z) for v in vs]), np.array(fs), process=False)


def pv_mesh(m):
    import pyvista as pv

    faces = np.hstack([np.full((len(m.faces), 1), 3), m.faces]).ravel()
    return pv.PolyData(np.asarray(m.vertices), faces)


def render_parts(items, out: Path, title: str, foot: str, view=(1.0, -1.3, 0.9), size=(960, 720), parallel=False,
                 up=(0, 0, 1), zoom: float = 1.0):
    """items: list of (trimesh, color hex, opacity). Writes a PNG with a title bar and a footer."""
    import pyvista as pv
    from PIL import Image, ImageDraw, ImageFont

    pv.OFF_SCREEN = True
    p = pv.Plotter(off_screen=True, window_size=size)
    p.set_background("white")
    p.enable_anti_aliasing("ssaa")
    lo = np.min([m.bounds[0] for m, _, _ in items], axis=0)
    hi = np.max([m.bounds[1] for m, _, _ in items], axis=0)
    for m, c, op in items:
        p.add_mesh(pv_mesh(m), color=c, opacity=op, smooth_shading=True, specular=0.2)
    c = (lo + hi) / 2
    d = np.linalg.norm(hi - lo) * 1.55 / zoom
    v = np.array(view, float)
    v /= np.linalg.norm(v)
    p.camera_position = [tuple(c + d * v), tuple(c), up]
    if parallel:
        p.camera.parallel_projection = True
        p.camera.parallel_scale = max(hi - lo) * 0.62 / zoom
    img = p.screenshot(return_img=True)
    p.close()
    im = Image.fromarray(img)
    dr = ImageDraw.Draw(im)
    try:
        f1 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
        f2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except OSError:
        f1 = f2 = ImageFont.load_default()
    W, H = im.size
    dr.rectangle((0, 0, W, 30), fill=(255, 255, 255))
    dr.text((10, 5), title, fill=(20, 20, 20), font=f1)
    dr.rectangle((0, H - 24, W, H), fill=(255, 255, 255))
    dr.text((10, H - 20), foot, fill=(70, 70, 70), font=f2)
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out)
    return out
