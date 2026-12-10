"""Tessellate build.parts() into named triangle meshes (numpy), cached per configuration.

Used by the renders (pyvista) and by the silhouette fitting (a numpy/OpenCV rasterizer), so both see
exactly the geometry build.py makes. Units mm, part frame.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PART = HERE.parent


def load_build():
    spec = importlib.util.spec_from_file_location("orp_build", PART / "build.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules["orp_build"] = m
    spec.loader.exec_module(m)
    return m


def tess(shape, tol=0.02, ang=0.2):
    verts, tris = shape.tessellate(tol, ang)
    V = np.array([(p.x, p.y, p.z) for p in verts], float)
    F = np.array(tris, int).reshape(-1, 3)
    return V, F


def meshes(barrel="lwd47", fibers=True, markings=True, stub=None, tol=0.02, ang=0.2, build=None):
    b = build or load_build()
    out = {}
    for name, (shape, color, material) in b.parts(barrel=barrel, fibers=fibers, markings=markings, stub=stub).items():
        V, F = tess(shape, tol, ang)
        out[name] = {"V": V, "F": F, "color": color, "material": material}
    return out
