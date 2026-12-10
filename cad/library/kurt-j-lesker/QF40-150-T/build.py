"""Kurt J. Lesker QF40-150-T: TEE,SS,QF40 FLGS,1-1/2"OD TUBE "A"-2.56".

Reconstruction from Lesker's public part page (spec table and dimensional drawing QF40-150-T.svg); every dimension's source and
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

VENDOR, PN = "kurt-j-lesker", "QF40-150-T"

A = 65.024           # center to face, 2.56 in. (Lesker drawing)
TUBE_OD, WALL = 38.1, 1.651   # 1.5 in. tube, 0.065 in. wall (Lesker spec table)
DATUMS = {"run_-z": dict(origin=[0, 0, -A], normal=[0, 0, -1], xref=[1, 0, 0], note="KF40 face, run"),
          "run_+z": dict(origin=[0, 0, A], normal=[0, 0, 1], xref=[1, 0, 0], note="KF40 face, run"),
          "branch_+y": dict(origin=[0, A, 0], normal=[0, 1, 0], xref=[1, 0, 0], note="KF40 face, branch")}


def reconstruction() -> cq.Workplane:
    from libload import place
    bore = TUBE_OD - 2 * WALL
    kd = V.kf_flange_depth("KF40", TUBE_OD)
    run = cq.Solid.makeCylinder(TUBE_OD / 2, 2 * (A - kd) + 0.02, cq.Vector(0, 0, -(A - kd) - 0.01), cq.Vector(0, 0, 1))
    br = cq.Solid.makeCylinder(TUBE_OD / 2, A - kd + 0.01, cq.Vector(0, 0, 0), cq.Vector(0, 1, 0))
    body = run.fuse(br)
    body = body.cut(cq.Solid.makeCylinder(bore / 2, 2 * A + 2, cq.Vector(0, 0, -A - 1), cq.Vector(0, 0, 1)))
    body = body.cut(cq.Solid.makeCylinder(bore / 2, A + 1, cq.Vector(0, 0, 0), cq.Vector(0, 1, 0)))
    out = cq.Workplane("XY").newObject([body.clean()])
    f0 = dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0])
    for d in DATUMS.values():
        out = out.union(place(V.kf_flange("KF40", TUBE_OD, bore), f0, at=d["origin"], normal=d["normal"], xref=d["xref"]))
    return out


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction from Lesker's drawing. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(build()[0].val().Volume() / 1000, 2), "cm3")
