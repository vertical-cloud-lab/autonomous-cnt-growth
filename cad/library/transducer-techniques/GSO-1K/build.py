"""Transducer Techniques GSO-1K (1000 g, about 10 N) load cell: the same body as the GSO-100.

The maker's drawing covers "GSO-10 through 1000" with one set of dimensions; only the capacity,
ringing frequency (2000 Hz against 610 Hz) and label differ. Geometry, datums and sources come from
../GSO-100/build.py and ../GSO-100/part.yaml.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("gso100_build", Path(__file__).resolve().parent.parent / "GSO-100" / "build.py")
_g = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_g)

DATUMS = _g.DATUMS


def own():
    return _g.own("GSO-1K")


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
