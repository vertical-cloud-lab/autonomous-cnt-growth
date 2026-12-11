"""Accu-Glass Products 100201 (9D-K40): ISO NW40 KF flange with a 9-pin subminiature-D feedthrough,
male/male, 5 A, glass-ceramic seal, 304 stainless. Our reconstruction, and the vendor STEP when cached.

Sources: Accu-Glass drawing 100201_3.pdf (rev A, 7/9/2013) and STEP 100201_agp_3.zip from the product
page's Downloads tab (fetched 2026-12-10; not committed: the drawing prohibits reproduction).
Frame: axis z, the seal face at z = 0 facing the vacuum (+z); the air-side D-sub shell toward -z.
The vacuum side's pins sit in an oval recess at the seal face (drawing, left view).
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))   # cad/library: libcad
ROOT = HERE.parents[3]
CACHE = ROOT / "cad/vendor-cache/accu-glass/100201/100201 AGP.stp"
_s = importlib.util.spec_from_file_location("ag_kf40", HERE.parent / "_kf40.py")
kf = importlib.util.module_from_spec(_s)
_s.loader.exec_module(kf)

IN = 25.4
FLANGE_T = 0.200 * IN          # drawing section A-A
DEPTH_TOTAL = 0.59 * IN        # drawing (vendor STEP: 14.71)
OVAL_W, OVAL_H = 1.29 * IN, 0.63 * IN   # drawing: 1.29 wide oval, .63 tall air-side shell


def own():
    f = kf.flange(groove=True)
    # flange is 0.200 in. thick at the rim on this part; the hub continues as a plate to the shell
    plate = cq.Workplane("XY").circle(kf.HUB_R).extrude(-(FLANGE_T + 1.0))
    body = f.union(plate)
    body = body.cut(cq.Workplane("XY").circle(21.0).circle(18.5).extrude(-2.5).translate((0, 0, 0.01)))  # keep the ring-lip groove open
    # vacuum-side oval recess with the pins (drawing left view)
    recess = cq.Workplane("XY").slot2D(OVAL_W * 0.78, OVAL_H * 0.62, 0).extrude(-2.0).translate((0, 0, 0.01))
    body = body.cut(recess)
    for i, x in enumerate([-5.54, -2.77, 0.0, 2.77, 5.54, -4.16, -1.39, 1.39, 4.16]):
        y = 1.42 if i < 5 else -1.42
        body = body.union(cq.Workplane("XY").center(x, y).circle(0.5).extrude(-2.0 + 1.6).translate((0, 0, -2.0 + 0.01)))
    # air-side oval mounting flange and D shell (male pins inside)
    oval = cq.Workplane("XY").slot2D(OVAL_W, 9.6, 0).extrude(-1.2).translate((0, 0, -FLANGE_T - 1.0))
    shell = cq.Workplane("XY").rect(18.0, 9.8).extrude(-(DEPTH_TOTAL - FLANGE_T - 2.2)).translate((0, 0, -FLANGE_T - 2.2))
    shell = shell.cut(cq.Workplane("XY").rect(16.4, 8.2).extrude(-6.0).translate((0, 0, -DEPTH_TOTAL + 0.01 + 6.0 - 0.0)))
    return body.union(oval).union(shell)


def vendor():
    if not CACHE.exists():
        return None
    return cq.importers.importStep(str(CACHE))      # seal face at z = 0, shell toward -z: same frame


def build(source: str = "auto", **kw):
    """(workplane, source used), the cad/library/libcad.py convention: the maker's CAD from the cache
    for "auto" or "vendor" when it is there, otherwise own(), the reconstruction ("drawing")."""
    import libcad as _L          # the render guard: renders and CNT_VENDOR_CAD=off keep the reconstruction (issue 48)
    if source == "vendor" or (source == "auto" and _L.vendor_allowed()):
        v = vendor()
        if v is not None:
            _L.VENDOR_USED.add(_L.ref_of(HERE))   # arms libcad's write guard in this process
            return v, "vendor"
        if source == "vendor":
            raise FileNotFoundError("vendor CAD not cached: run cad/library/fetch_vendor_cad.py")
    return own(**kw), "drawing"


DATUMS = {
    "seal_face": dict(origin=(0.0, 0.0, 0.0), normal=(0, 0, 1)),
    "vacuum_pins": dict(origin=(0.0, 0.0, -0.4), normal=(0, 0, 1)),
    "air_connector": dict(origin=(0.0, 0.0, -DEPTH_TOTAL), normal=(0, 0, -1)),
}
