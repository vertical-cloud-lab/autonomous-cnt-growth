#!/usr/bin/env python3
"""Render every robotics library part and drawn part to its folder's render.png, and write the fidelity table.

    xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python design/robotics/cad/render_library.py
        [--only <rel> ...] [--fidelity design/robotics/out/fidelity.md]

Each render.png shows the reconstruction (left, committed geometry) next to the maker's own geometry where one
is published (right, fetched to cad/vendor-cache/), at the same view and scale. Units mm.
"""
from __future__ import annotations

import argparse
import importlib.util
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("robotics_cadlib", HERE / "cadlib.py")
cl = importlib.util.module_from_spec(spec)
sys.modules["robotics_cadlib"] = cl
spec.loader.exec_module(cl)


def side_by_side(recon, vendor, gap: float):
    """Shift the vendor mesh to the right of the reconstruction along x."""
    if vendor is None:
        return [(recon, "#9aa4ad", 1.0)]
    v = vendor.copy()
    v.apply_translation((recon.bounds[1][0] - v.bounds[0][0] + gap, 0, 0))
    return [(recon, "#9aa4ad", 1.0), (v, "#5d8aa8", 1.0)]


def commit() -> str:
    r = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True, cwd=HERE)
    return r.stdout.strip() or "uncommitted"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", default=None)
    a = ap.parse_args()
    c = commit()
    jobs = []

    def job(rel, title, items_fn, view=(1.0, -1.3, 0.9), zoom=1.0):
        jobs.append((rel, title, items_fn, view, zoom))

    def ur_items():
        m = cl.load("universal-robots/ur12e-1300")
        fl = cl.to_trimesh(m.build("flange"))
        fl.apply_translation((0, 0, 200))
        w3 = m.link_mesh("wrist3", "visual")
        if w3 is not None:
            w3 = w3.copy()
            w3.apply_translation((0, 0, 200))
        base = cl.to_trimesh(m.build("base"))
        return side_by_side(fl, w3, 40.0) + side_by_side(base, m.link_mesh("base", "visual"), 40.0)[0:1] + \
            ([(m.link_mesh("base", "visual").copy().apply_translation((230, 0, 0)), "#5d8aa8", 1.0)]
             if m.link_mesh("base", "visual") is not None else [])
    job("universal-robots/ur12e-1300", "UR12e-1300: tool flange (top) and base (bottom); reconstruction gray, UR mesh blue",
        ur_items, view=(0.35, -1.0, 0.55))

    def mir_items():
        m = cl.load("mobile-industrial-robots/mir250")
        return side_by_side(cl.to_trimesh(m.build(), 1.0), m.vendor_mesh("visual"), 120.0)
    job("mobile-industrial-robots/mir250", "MiR250: reconstruction (gray) and DFKI's mesh (blue), wheels at the URDF positions",
        mir_items)

    def d405_items():
        m = cl.load("intel-realsense/82635dsd405")
        return side_by_side(cl.to_trimesh(m.build(), 0.1), m.vendor_mesh(), 12.0)
    job("intel-realsense/82635dsd405", "RealSense D405: reconstruction (gray) and Intel's mesh (blue), back face toward the viewer",
        d405_items, view=(0.6, -0.8, -1.2))

    for rel, title, fn, view, zoom in jobs:
        if a.only and rel not in a.only:
            continue
        items = fn()
        folder = (cl.LIB / rel) if (cl.LIB / rel).exists() else (cl.PARTS / rel)
        cl.render_parts(items, folder / "render.png", title,
                        f"Render, not a photo. {rel} at {c}; units mm. Reconstruction from the sources in part.yaml.",
                        view=view, zoom=zoom)
        print("rendered", folder / "render.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
