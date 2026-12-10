"""Kurt J. Lesker FN-0275: NIPPLE,FULL,SS,4.93"OAL,2-3/4" OD UHV,1-1/2"OD TUBE.

Reconstruction from Lesker's public part page (spec table and dimensional drawing FN-0275.svg); every dimension's source and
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

VENDOR, PN = "kurt-j-lesker", "FN-0275"

L = 125.222          # overall length 4.93 in. (Lesker spec table)
TUBE_OD, WALL = 38.1, 1.651   # 1.5 in. tube (spec table); wall as QF40-150-T
DATUMS = dict(fixed_face=dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0], note="DN40CF fixed flange"),
              rotatable_face=dict(origin=[0, 0, -L], normal=[0, 0, -1], xref=[1, 0, 0],
                                  note="DN40CF rotatable flange (drawing)"))


def reconstruction() -> cq.Workplane:
    t = V.CF["DN40CF"]["t"]
    bore = TUBE_OD - 2 * WALL
    a = V.cf_flange("DN40CF", bore=bore)
    b = V.flip(V.rotatable_cf_flange("DN40CF", bore=bore), -L)
    tb = V.tube(TUBE_OD, bore, -t + 0.01, -L + t - 0.01)
    parts = a.union(tb).solids().vals() + b.solids().vals()
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound(parts)])


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction from Lesker's drawing. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(build()[0].val().Volume() / 1000, 2), "cm3")
