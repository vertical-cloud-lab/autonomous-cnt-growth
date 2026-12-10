"""Kurt J. Lesker QF50-200-T: KF50 tee, 304L, 2 in. OD x 0.065 in. tube, A = 2.76 in. (70.104 mm).

Our reconstruction from Lesker's dimensional drawing (https://www.lesker.com/part/api/QF50-200-T.svg,
center to face A = 2.76 in. on all three arms) and the product page (flange OD 2.95 in., tube 2 in. x
0.065 in.). The flange profile is ISO-KF (../_kf.py). Frame: center at the origin, run along z
(faces at z = +/-70.104), branch along -y (face at y = -70.104).
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

_s = importlib.util.spec_from_file_location("lesker_kf", Path(__file__).resolve().parent.parent / "_kf.py")
kf = importlib.util.module_from_spec(_s)
_s.loader.exec_module(kf)

A, TUBE_OD, TUBE_ID = 70.104, 50.8, 50.8 - 2 * 1.651


def own():
    return kf.tee("KF50", A, TUBE_OD, TUBE_ID)


def vendor():
    return None


def build(source: str = "auto", **kw):
    """(workplane, source used), the cad/library/libcad.py convention: the maker's CAD from the cache
    for "auto" or "vendor" when it is there, otherwise own(), the reconstruction ("drawing")."""
    if source in ("auto", "vendor"):
        v = vendor()
        if v is not None:
            return v, "vendor"
        if source == "vendor":
            raise FileNotFoundError("vendor CAD not cached: run cad/library/fetch_vendor_cad.py")
    return own(**kw), "drawing"


DATUMS = {
    "face_run_pos": dict(origin=(0.0, 0.0, A), normal=(0, 0, 1)),
    "face_run_neg": dict(origin=(0.0, 0.0, -A), normal=(0, 0, -1)),
    "face_branch": dict(origin=(0.0, -A, 0.0), normal=(0, -1, 0)),
    "center": dict(origin=(0.0, 0.0, 0.0), normal=(0, 0, 1)),
}
