"""Kurt J. Lesker QF40-150-SB: BLANK, KF40, STAINLESS.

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

VENDOR, PN = "kurt-j-lesker", "QF40-150-SB"

# KF40 blank: OD and rim from Lesker's KF technical note Figure 6C (0.20 in. at the center); confidence medium.
DATUMS = dict(face=dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0], note="KF40 face"))


def reconstruction() -> cq.Workplane:
    import math
    k = V.KF["KF40"]
    R = k["od"] / 2
    zt = 0.20 * 25.4
    prof = cq.Workplane("XZ").polyline([(0, 0), (R, 0), (R, -k["rim_t"]), (R - (zt - k["rim_t"]) / math.tan(math.radians(15)), -zt),
                                        (0, -zt)]).close().revolve(360, (0, 0, 0), (0, 1, 0))
    return prof.cut(cq.Workplane("XY").workplane(offset=-V.KF_CB_DEPTH).circle(k["cb"] / 2).extrude(V.KF_CB_DEPTH + 0.01))


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction from Lesker's drawing. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(build()[0].val().Volume() / 1000, 2), "cm3")
