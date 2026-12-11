#!/usr/bin/env python3
"""Cutaway render of the probe's plug end in the mechanical module's KF50 tee, mated to its SMPW-K-F jack.

    xvfb-run -a -s "-screen 0 1920x1080x24" python recon/render_in_tee.py --out .

Uses design/mechanical/cad/model.py with our reconstructions (never vendor CAD) and this folder's
build.py for the jack; everything but the probe and jack is cut away above z = 9.5 mm.
"""
from __future__ import annotations

import argparse
import importlib.util
import math
import sys
import tempfile
from pathlib import Path

import cadquery as cq
import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT / "design" / "mechanical" / "cad"))
import model as M  # noqa: E402

spec = importlib.util.spec_from_file_location("kmqin_build", HERE.parent / "build.py")
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)

X0, X1, Y0, Y1, ZCUT = 380.0, 760.0, -260.0, 60.0, 9.5


def mesh(shape, tol=0.08):
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "m.stl"
        cq.exporters.export(shape, str(f), tolerance=tol, angularTolerance=0.25)
        return pv.read(str(f))


def font(size):
    try:
        return ImageFont.truetype("DejaVuSans.ttf", size)
    except OSError:
        return ImageFont.load_default()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=HERE.parent)
    a = ap.parse_args()
    M.L.PREFER = "own"
    p = M.Params()
    parts = M.build(p, "retracted", None)
    route = M.tc_route(p)
    probe = B.parts(path=route)
    keep = cq.Workplane("XY").box(X1 - X0, Y1 - Y0, 400, centered=False).translate((X0, Y0, -400 + ZCUT))
    window = cq.Workplane("XY").box(X1 - X0, Y1 - Y0, 400, centered=False).translate((X0, Y0, -200))
    pl = pv.Plotter(off_screen=True, window_size=(1600, 1000))
    pl.set_background("white")
    pl.enable_anti_aliasing("ssaa")
    for n, v in parts.items():
        if n == "probe_thermocouple":
            continue
        b = v["shape"].val().BoundingBox()
        if b.xmax < X0 or b.xmin > X1 or b.ymax < Y0 or b.ymin > Y1:
            continue
        try:
            s = v["shape"].intersect(keep)
            if not s.vals():
                continue
            pl.add_mesh(mesh(s), color=v.get("color") or "#b8c4ce", smooth_shading=True, split_sharp_edges=True,
                        specular=0.2)
        except Exception as e:  # noqa: BLE001
            print("skip", n, type(e).__name__)
    for n, color, spec_ in (("sheath", "#9e9a93", 0.5), ("plug", "#e2be12", 0.25), ("pins", "#cfcfcf", 0.7),
                            ("jack", "#efd24d", 0.25)):
        s = probe[n].intersect(window) if n == "sheath" else probe[n]
        pl.add_mesh(mesh(s, 0.02), color=color, smooth_shading=True, split_sharp_edges=True, specular=spec_)
    c = np.array([585.0, -55.0, 0.0])
    v = np.array([0.18, -0.42, 1.0]); v /= np.linalg.norm(v)
    pl.camera_position = [tuple(c + 520 * v), tuple(c), (0, 1, 0)]
    pl.camera.view_angle = 30.0
    img = pl.screenshot(return_img=True)
    pl.close()
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    d.text((22, 14), "KMQIN-062U-24 in the mechanical module's KF50 tee, mated to its SMPW-K-F jack",
           fill=(20, 20, 20), font=font(30))
    d.text((22, 56), "cut away above z = 9.5 mm; the sheath comes in from the reactor (left) beside the reference sheath "
           "and pushrod;", fill=(70, 70, 70), font=font(18))
    d.text((22, 80), "plug 2.15 mm and jack 2.39 mm from the tee wall, both 4.0 mm from the cell hub; the vacuum cable runs down "
           "the branch to the 9D feedthrough", fill=(70, 70, 70), font=font(18))
    d.text((22, im.height - 34), "render of our CAD reconstructions (not photos, not vendor CAD); "
           "the jack's leads to the feedthrough are not modeled", fill=(90, 90, 90), font=font(17))
    im.save(a.out / "in_tee.png")
    print("wrote", a.out / "in_tee.png")


if __name__ == "__main__":
    main()
