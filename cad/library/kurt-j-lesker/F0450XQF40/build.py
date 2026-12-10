"""Kurt J. Lesker F0450XQF40: ADAPTER,SS,4-1/2"UHV FLANGE TO QF40 FLANGE.

Reconstruction from Lesker's public part page (spec table); every dimension's source and
confidence is in part.yaml. Lesker's own STEP is behind a login, so it is not used here: a person can save
it in cad/vendor-cache/kurt-j-lesker/<part number>/, list it in part.yaml `vendor_cad.files` (file and
sha256), and build() will return it instead.
Frame: mm; see DATUMS (origin, outward normal, xref) for the mating faces.
"""
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "standards"))
import vacuum_flanges as V  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import libcad  # noqa: E402

VENDOR, PN = "kurt-j-lesker", "F0450XQF40"

A = 49.53            # CF face to KF face, Dim A 1.95 in. (Lesker spec table)
TUBE_OD, WALL = 38.1, 1.651   # 1.5 in. tube (spec table); 0.065 in. wall as Lesker's QF40-150-T page
DATUMS = dict(cf_face=dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0], note="DN63CF, holes straddle xref"),
              kf_face=dict(origin=[0, 0, -A], normal=[0, 0, -1], xref=[1, 0, 0], note="KF40 face"))
BORE = TUBE_OD - 2 * WALL


def reconstruction() -> cq.Workplane:
    t = V.CF["DN63CF"]["t"]
    cf = V.cf_flange("DN63CF", bore=BORE)
    kd = V.kf_flange_depth("KF40", TUBE_OD)
    kf = V.flip(V.kf_flange("KF40", TUBE_OD, BORE), -A)
    tb = V.tube(TUBE_OD, BORE, -t + 0.01, -A + kd - 0.01)
    return cf.union(tb).union(kf)


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction from Lesker's drawing. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(build()[0].val().Volume() / 1000, 2), "cm3")
