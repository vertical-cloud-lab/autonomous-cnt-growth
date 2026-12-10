"""Kurt J. Lesker QF40XVC100: ADAPTER,SS,QF40 FLANGE TO 1" VACUUM COUPLING.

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

VENDOR, PN = "kurt-j-lesker", "QF40XVC100"

B = 50.8             # overall length, Dim B 2 in. (Lesker spec table)
BORE = 25.9          # through bore for a 1 in. tube, Dim A 1.02 in. (Lesker spec table)
BODY_OD, NUT_OD, NUT_L = 38.1, 47.0, 19.0   # coupling body and knurled nut: agent-proposed (no drawing)
DATUMS = dict(kf_face=dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0], note="KF40 face"),
              tube_entry=dict(origin=[0, 0, -B], normal=[0, 0, -1], xref=[1, 0, 0],
                              note="1 in. tube enters here; O-ring compressed by the nut"))


def reconstruction() -> cq.Workplane:
    kd = V.kf_flange_depth("KF40", BODY_OD)
    kf = V.kf_flange("KF40", BODY_OD, BORE)
    body = V.tube(BODY_OD, BORE, -kd + 0.01, -B + NUT_L - 0.01)
    nut = V.tube(NUT_OD, BORE + 0.6, -B + NUT_L, -B)
    for i in range(24):                        # knurl flats, cosmetic
        nut = nut.cut(cq.Workplane("XY").box(2.0, 2.0, NUT_L + 2).translate((NUT_OD / 2, 0, -B + NUT_L / 2))
                      .rotate((0, 0, 0), (0, 0, 1), 15 * i))
    oring = cq.Solid.makeTorus(BORE / 2 + 1.6, 1.6, pnt=cq.Vector(0, 0, -B + NUT_L + 3), dir=cq.Vector(0, 0, 1))
    return kf.union(body).union(nut).cut(cq.Workplane("XY").newObject([oring]))


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction from Lesker's drawing. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(build()[0].val().Volume() / 1000, 2), "cm3")
