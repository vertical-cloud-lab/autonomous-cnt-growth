"""Accu-Glass Products 100791 (9D-8TC-K40): ISO NW40 KF flange with a 9D-4TC feedthrough, four type K
pairs (chromel pins on one row, alumel on the other), so a thermocouple passes the flange without a copper
junction. Our reconstruction, and the vendor STEP when cached.

Sources: Accu-Glass drawing 100791.pdf (rev A, 11/11/2009) and STEP 100791_agp_3.zip from the product
page's Downloads tab (fetched 2026-12-10; not committed: the drawing prohibits reproduction). The drawing
gives the same flange (dia 2.16, .20 thick) and depth (.59) as the 9D-K40 (100201), and the maker's STEP
has the same envelope and volume within 0.02 %, so own() reuses 100201's reconstruction with the pin rows
marked. Frame: axis z, the seal face at z = 0 facing the vacuum (+z); the air-side shell toward -z.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))   # cad/library: libcad
ROOT = HERE.parents[3]
CACHE = ROOT / "cad/vendor-cache/accu-glass/100791/100791 AGP.stp"
_s = importlib.util.spec_from_file_location("ag_100201", HERE.parent / "100201" / "build.py")
base = importlib.util.module_from_spec(_s)
_s.loader.exec_module(base)

DEPTH_TOTAL = base.DEPTH_TOTAL
CHROMEL_ROW_Y, ALUMEL_ROW_Y = 1.42, -1.42      # drawing: chromel pins on the upper row, alumel on the lower


def own():
    return base.own()


def vendor():
    if not CACHE.exists():
        return None
    return cq.importers.importStep(str(CACHE))      # same frame as 100201 (checked: bbox and volume)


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
    "vacuum_pins": dict(origin=(0.0, 0.0, -0.4), normal=(0, 0, 1), note="row y = +1.42 chromel, y = -1.42 alumel"),
    "air_connector": dict(origin=(0.0, 0.0, -DEPTH_TOTAL), normal=(0, 0, -1)),
}
