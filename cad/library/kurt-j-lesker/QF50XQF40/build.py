"""Kurt J. Lesker QF50XQF40: full reducing nipple, KF50 to KF40, 304L, 1.5 in. tube, bore 1.335 in.

Our reconstruction from the product page (overall length 1.70 in. = 43.18 mm, bore 33.909 mm, tube
1.5 in. OD, flanges 2.95 in. and 2.16 in. OD) and the drawing link https://www.lesker.com/part/api/QF50XQF40.svg;
the flange profiles are ISO-KF (../_kf.py). Frame: axis z, the KF50 face at z = 0 (body toward +z),
the KF40 face at z = 43.18.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

_s = importlib.util.spec_from_file_location("lesker_kf", Path(__file__).resolve().parent.parent / "_kf.py")
kf = importlib.util.module_from_spec(_s)
_s.loader.exec_module(kf)

L, BORE, TUBE_OD = 43.18, 33.909, 38.1


def own():
    return kf.nipple("KF50", "KF40", L, TUBE_OD, BORE)


def vendor():
    return None


def build(prefer: str = "vendor"):
    return own()


DATUMS = {
    "face_kf50": dict(origin=(0.0, 0.0, 0.0), normal=(0, 0, -1)),
    "face_kf40": dict(origin=(0.0, 0.0, L), normal=(0, 0, 1)),
}
