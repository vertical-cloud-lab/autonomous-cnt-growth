"""Kurt J. Lesker QF40-150-C: KF40 cast aluminum hinged clamp with wing nut. Our reconstruction.

No public drawing (Lesker's drawing link shows a placeholder; the STEP needs a login, so it was not
downloaded). The groove that bears on the flanges follows the ISO-KF flange measured on Accu-Glass's
KF40 STEP (../_kf.py); the clamp's outside (ring wall, hinge, wing nut) is from product photos, low
confidence. Frame: joint axis z, joint plane z = 0 (between the two flange faces), hinge on -y, wing
nut on +y.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

_s = importlib.util.spec_from_file_location("lesker_kf", Path(__file__).resolve().parent.parent / "_kf.py")
kf = importlib.util.module_from_spec(_s)
_s.loader.exec_module(kf)


def own():
    return kf.clamp("KF40")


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
    "joint_plane": dict(origin=(0.0, 0.0, 0.0), normal=(0, 0, 1)),
    "wing_nut": dict(origin=(0.0, kf.SIZES["KF40"]["od"] / 2 + 7.0 + 24.0, 0.0), normal=(0, 1, 0)),
    "hinge": dict(origin=(0.0, -(kf.SIZES["KF40"]["od"] / 2 + 7.0 + 5.0), 0.0), normal=(0, 0, 1)),
}
