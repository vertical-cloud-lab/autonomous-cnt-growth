"""Kurt J. Lesker ASVQF25-24DC: VENT VALVE / FORELINE SHUTOFF, ALUMINUM, KF25, 24 VDC SOLENOID.

Reconstruction from Lesker's public part page (spec table and dimensional drawing ASVQF25-24DC.svg); every dimension's source and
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

VENDOR, PN = "kurt-j-lesker", "ASVQF25-24DC"

# Stated on the drawing: side-port face to body axis 70 mm; side-port axis 70 mm above the axial face;
# body 74 mm above that; solenoid head 33 mm above the body; width 108 mm across the hexagonal body.
A = 70.0
BODY_H, HEAD_H, HEX_W = 74.0, 33.0, 108.0
NECK_OD = 28.6
DATUMS = dict(port_axial=dict(origin=[0, 0, 0], normal=[0, 0, -1], xref=[1, 0, 0], note="KF25 face, bottom"),
              port_side=dict(origin=[A, 0, A], normal=[1, 0, 0], xref=[0, 1, 0], note="KF25 face, side"))


def reconstruction() -> cq.Workplane:
    from libload import place
    f0 = dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0])
    kd = V.kf_flange_depth("KF25", NECK_OD)
    bore = 22.0
    body = cq.Workplane("XY").polygon(6, HEX_W * 0.62).extrude(A + BODY_H - 25.0).translate((0, 0, 25.0))
    head = cq.Workplane("XY").box(62, 30, HEAD_H).translate((-12, 0, A + BODY_H + HEAD_H / 2))
    axial = place(V.kf_flange("KF25", NECK_OD, bore), f0, at=(0, 0, 0), normal=(0, 0, -1), xref=(1, 0, 0))
    axial = axial.union(V.tube(NECK_OD, bore, kd - 0.01, 25.02))
    side = place(V.kf_flange("KF25", NECK_OD, bore), f0, at=(A, 0, A), normal=(1, 0, 0), xref=(0, 1, 0))
    side = side.union(cq.Workplane("YZ").circle(NECK_OD / 2).extrude(A - kd - 20.0).translate((20.0, 0, A)))
    out = body.union(head).union(axial).union(side)
    out = out.cut(cq.Workplane("XY").circle(bore / 2).extrude(A).translate((0, 0, -1)))
    return out.cut(cq.Workplane("YZ").circle(bore / 2).extrude(A + 1).translate((0, 0, A)))


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction from Lesker's drawing. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(build()[0].val().Volume() / 1000, 2), "cm3")
