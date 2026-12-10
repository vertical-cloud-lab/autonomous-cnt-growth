"""Kurt J. Lesker KJL275808: TRANSDUCER, CONVECTION GAUGE W/ INTEGRATED CONTROLLER & TORR/MTORR DISPLAY, KF40, NON-LINEAR.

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

VENDOR, PN = "kurt-j-lesker", "KJL275808"

# KF40 flange from the spec table; housing size agent-proposed (no drawing on the page; 136 g stated),
# confidence low: a 40 mm x 40 mm x 75 mm body with the display on one face, as on KJLC 275 photos.
BODY = (40.0, 40.0, 75.0)
NECK_OD, NECK_L = 39.0, 12.0   # neck under the KF40 flange: agent-proposed (no drawing)
DATUMS = dict(kf_face=dict(origin=[0, 0, 0], normal=[0, 0, -1], xref=[1, 0, 0], note="KF40 face, gauge above it (+z)"))


def reconstruction() -> cq.Workplane:
    from libload import place
    f0 = dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0])
    kd = V.kf_flange_depth("KF40", NECK_OD)
    fl = place(V.kf_flange("KF40", NECK_OD, 30.0), f0, at=(0, 0, 0), normal=(0, 0, -1), xref=(1, 0, 0))
    neck = cq.Workplane("XY").circle(NECK_OD / 2).extrude(NECK_L).translate((0, 0, kd - 0.01))
    bx, by, bz = BODY
    body = cq.Workplane("XY").box(bx, by, bz).translate((0, 0, kd + NECK_L + bz / 2 - 0.02)).edges("|Z").fillet(4)
    window = cq.Workplane("XY").box(26, 1.0, 16).translate((0, -by / 2, kd + NECK_L + bz * 0.62))
    return fl.union(neck).union(body).cut(window)


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction from Lesker's drawing. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(build()[0].val().Volume() / 1000, 2), "cm3")
