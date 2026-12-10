"""Kurt J. Lesker QF25XQF16: NIPPLE,FULL,REDUCING,SS,QF25 TO QF16.

Reconstruction from Lesker's public part page (spec table and dimensional drawing QF25XQF16.svg); every dimension's source and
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

VENDOR, PN = "kurt-j-lesker", "QF25XQF16"

L = 43.18            # overall length 1.70 in. (Lesker spec table)
TUBE_OD, BORE = 19.05, 15.875   # nominal tube and bore (Lesker spec table)
DATUMS = dict(large_face=dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0], note="KF25 face"),
              small_face=dict(origin=[0, 0, -L], normal=[0, 0, -1], xref=[1, 0, 0], note="KF16 face"))


def reconstruction() -> cq.Workplane:
    a = V.kf_flange("KF25", TUBE_OD, BORE)
    b = V.flip(V.kf_flange("KF16", TUBE_OD, BORE), -L)
    da, db = V.kf_flange_depth("KF25", TUBE_OD), V.kf_flange_depth("KF16", TUBE_OD)
    return a.union(V.tube(TUBE_OD, BORE, -da + 0.01, -L + db - 0.01)).union(b)


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction from Lesker's drawing. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(build()[0].val().Volume() / 1000, 2), "cm3")
