"""Kurt J. Lesker HBS31224200: HEX BOLT, NUT & WASHER SET, STAINLESS STEEL, 5/16-24 X 2.00" LONG HEX BOLTS, NUTS AND (2) FLAT WASHERS PER BOLT, PACK OF 25.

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

VENDOR, PN = "kurt-j-lesker", "HBS31224200"

import inch_fasteners as F  # noqa: E402

SIZE, LENGTH_IN = "5/16", 2.0
DATUMS = dict(head_seat=dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0],
                             note="back face of the flange under the head; shank runs along -z through the joint"))


def protrusion(grip: float) -> float:
    """mm of thread past the nut for a joint `grip` mm thick (washer under the head and under the nut)."""
    return LENGTH_IN * 25.4 - grip - 2 * F.washer_t(SIZE) - F.nut_h(SIZE)


def reconstruction(grip: float = 0.0) -> cq.Workplane:
    """One set (bolt, two washers, nut) made up on a joint `grip` mm thick; grip 0 draws the parts loose."""
    wt, nh = F.washer_t(SIZE), F.nut_h(SIZE)
    if grip <= 0:
        grip = LENGTH_IN * 25.4 - 2 * wt - nh - 6.0
    bolt = F.hex_bolt(SIZE, LENGTH_IN).translate((0, 0, wt))
    w1 = F.flat_washer(SIZE)
    w2 = F.flat_washer(SIZE).translate((0, 0, -grip - wt))
    nut = F.hex_nut(SIZE).translate((0, 0, -grip - wt - nh))
    return bolt.union(w1).union(w2).union(nut)


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction from Lesker's drawing. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(build()[0].val().Volume() / 1000, 2), "cm3")
