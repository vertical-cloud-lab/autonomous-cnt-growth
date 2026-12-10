"""Kurt J. Lesker HSS25028125P-7: STUD, NUT & WASHER SET FOR BLIND TAPPED DN35CF-DN40CF (2.75" OD), (7) 1/4-28 X 1.25" SILVER PLATED SOCKET SET SCREWS, NUTS AND WASHERS.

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

VENDOR, PN = "kurt-j-lesker", "HSS25028125P-7"

import inch_fasteners as F  # noqa: E402

SIZE, LENGTH_IN = "1/4", 1.25
DATUMS = dict(tapped_face=dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0],
                               note="face of the tapped flange; the stud goes into it along -z"))


def protrusion(engage: float, grip: float) -> float:
    return LENGTH_IN * 25.4 - engage - grip - F.washer_t(SIZE) - F.nut_h(SIZE)


def reconstruction(engage: float = 9.0, grip: float = 12.7) -> cq.Workplane:
    """One stud screwed `engage` mm into the tapped flange, through a `grip` mm flange, washer and nut."""
    L = LENGTH_IN * 25.4
    stud = F.set_screw(SIZE, LENGTH_IN).translate((0, 0, L - engage))
    w = F.flat_washer(SIZE).translate((0, 0, grip))
    nut = F.hex_nut(SIZE).translate((0, 0, grip + F.washer_t(SIZE)))
    return stud.union(w).union(nut)


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction from Lesker's drawing. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(build()[0].val().Volume() / 1000, 2), "cm3")
