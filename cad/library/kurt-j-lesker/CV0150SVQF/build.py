"""Kurt J. Lesker CV0150SVQF: EXHAUST CHECK VALVE, 316L SS, KF40 (1.5 IN.), VITON SEAL, 7 MBAR MINIMUM RELIEF.

Reconstruction from Lesker's public part page (spec table and dimensional drawing CV0150SVQF.svg); every dimension's source and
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

VENDOR, PN = "kurt-j-lesker", "CV0150SVQF"

L = 80.0             # flange face to flange face, 3.15 in. (drawing, stated)
BODY_D = 66.0        # body OD, 2.60 in. (drawing, stated)
# Body sections along the axis, read off the drawing to scale (80 mm = 525 px, 0.152 mm per pixel): a 66 mm section
# (with the nut ring) from 9.9 to 30.5 mm below the inlet face, then 62.3 mm to 69.3 mm; short necks to the flanges.
BODY = [(-9.9, -30.5, BODY_D), (-30.5, -69.3, 62.3)]
NECK_OD = 41.0       # port tubes: the drawing reads 41.3 +- 0.4; drawn at 41.0 so the shared QF40-150-C clamp lip (41.2) clears it
FLOW = "inlet_face -> outlet_face"
DATUMS = dict(inlet_face=dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0], note="KF40, flow enters here"),
              outlet_face=dict(origin=[0, 0, -L], normal=[0, 0, -1], xref=[1, 0, 0], note="KF40, flow leaves here"))


def reconstruction() -> cq.Workplane:
    bore = 35.0
    kd = V.kf_flange_depth("KF40", NECK_OD)
    a = V.kf_flange("KF40", NECK_OD, bore)
    b = V.flip(V.kf_flange("KF40", NECK_OD, bore), -L)
    body = V.tube(BODY[0][2], bore, BODY[0][0], BODY[0][1] - 0.01).union(V.tube(BODY[1][2], bore, BODY[1][0], BODY[1][1]))
    necks = (V.tube(NECK_OD, bore, -kd + 0.01, BODY[0][0] - 0.01)
             .union(V.tube(NECK_OD, bore, BODY[1][1] + 0.01, -L + kd - 0.01)))
    return a.union(b).union(body).union(necks)


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction from Lesker's drawing. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(build()[0].val().Volume() / 1000, 2), "cm3")
