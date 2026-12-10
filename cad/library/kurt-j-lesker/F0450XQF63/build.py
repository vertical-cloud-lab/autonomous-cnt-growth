"""Kurt J. Lesker F0450XQF63: NIPPLE,FULL,SS,ADPT,4-1/2"UHV FXD,QF63K,2.5"OD TUBE,4.31"OAL.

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

VENDOR, PN = "kurt-j-lesker", "F0450XQF63"

A = 109.474          # overall length 4.31 in. (Lesker spec table)
TUBE_OD, WALL = 63.5, 1.651   # 2.5 in. tube (spec table); wall agent-proposed
DATUMS = dict(cf_face=dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0], note="DN63CF fixed flange"),
              iso_face=dict(origin=[0, 0, -A], normal=[0, 0, -1], xref=[1, 0, 0], note="ISO63-K clamp flange"))


def reconstruction() -> cq.Workplane:
    t = V.CF["DN63CF"]["t"]
    bore = TUBE_OD - 2 * WALL
    cf = V.cf_flange("DN63CF", bore=bore)
    kt = V.ISO["ISO63"]["k_t"]
    iso = V.flip(V.iso_k_flange("ISO63", TUBE_OD, bore), -A)
    return cf.union(V.tube(TUBE_OD, bore, -t + 0.01, -A + kt - 0.01)).union(iso)


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction from Lesker's drawing. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(build()[0].val().Volume() / 1000, 2), "cm3")
