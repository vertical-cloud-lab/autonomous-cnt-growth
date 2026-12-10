"""Kurt J. Lesker ASVQF25-24DC: VENT VALVE / FORELINE SHUTOFF, ALUMINUM, KF25, 24 VDC SOLENOID.

Reconstruction from Lesker's public part page (spec table and dimensional drawing ASVQF25-24DC.svg); every dimension's source and
confidence is in part.yaml. Lesker's own STEP is behind a login, so it is not used here: a person can save
it in cad/vendor-cache/kurt-j-lesker/<part number>/, list it in part.yaml `vendor_cad.files` (file and
sha256), and build() will return it instead.
Frame: mm; see DATUMS (origin, outward normal, xref) for the mating faces.
"""
import sys
import math
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "standards"))
import vacuum_flanges as V  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import libcad  # noqa: E402

VENDOR, PN = "kurt-j-lesker", "ASVQF25-24DC"

# Stated on Lesker's drawing ASVQF25-24DC.svg: side-port face to body axis 70 mm; side-port axis 70 mm above the
# axial face; top of the body 74 mm above that; solenoid head 33 mm above the body; body flat 47 mm from the axis
# (side view); 108 mm across the hexagonal body's corners (top view); the solenoid reaches 31 mm beyond the flat.
# Read off the same drawing to scale (about 0.53 mm per pixel, medium confidence): base plate, top cap, solenoid width.
A = 70.0
BODY_H, HEAD_H = 74.0, 33.0
HEX_AF, HEX_AC = 94.0, 108.0           # 2 x 47 mm (stated); 108 mm (stated); a regular hexagon gives 108.5
BODY_Z0, BODY_Z1 = 19.0, 134.0         # hex body bottom and top (drawing, to scale)
BASE = dict(z0=12.5, z1=19.0, d=100.0)  # base plate under the hex (drawing, to scale)
CAP_D = 74.0                            # top cap, z 134 to 144 (drawing, to scale)
HEAD = dict(x0=-(47.0 + 31.0), x1=-22.0, w=30.0)   # solenoid and connector (stated reach; width agent-proposed)
NECK_OD = 28.6
DATUMS = dict(port_axial=dict(origin=[0, 0, 0], normal=[0, 0, -1], xref=[1, 0, 0], note="KF25 face, bottom"),
              port_side=dict(origin=[A, 0, A], normal=[1, 0, 0], xref=[0, 1, 0], note="KF25 face, side"))


def reconstruction() -> cq.Workplane:
    from libload import place
    f0 = dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0])
    kd = V.kf_flange_depth("KF25", NECK_OD)
    bore = 22.0
    top = A + BODY_H
    # hexagon with its flats facing +-x (the side port and the solenoid), corners on +-y (top view)
    body = (cq.Workplane("XY").polygon(6, HEX_AF / math.cos(math.radians(30))).extrude(BODY_Z1 - BODY_Z0)
            .rotate((0, 0, 0), (0, 0, 1), 30).translate((0, 0, BODY_Z0)))
    body = body.union(cq.Workplane("XY").circle(BASE["d"] / 2).extrude(BASE["z1"] - BASE["z0"]).translate((0, 0, BASE["z0"])))
    body = body.union(cq.Workplane("XY").circle(CAP_D / 2).extrude(top - BODY_Z1 + 0.01).translate((0, 0, BODY_Z1 - 0.01)))
    head = cq.Workplane("XY").box(HEAD["x1"] - HEAD["x0"], HEAD["w"], HEAD_H).translate(
        ((HEAD["x0"] + HEAD["x1"]) / 2, 0, top + HEAD_H / 2))
    pilot = cq.Workplane("XY").circle(6.0).extrude(12.0).translate((0, 0, top - 0.01))      # pilot fitting (drawing)
    axial = place(V.kf_flange("KF25", NECK_OD, bore), f0, at=(0, 0, 0), normal=(0, 0, -1), xref=(1, 0, 0))
    axial = axial.union(V.tube(NECK_OD, bore, kd - 0.01, BASE["z0"] + 0.02))
    side = place(V.kf_flange("KF25", NECK_OD, bore), f0, at=(A, 0, A), normal=(1, 0, 0), xref=(0, 1, 0))
    x_flat = HEX_AF / 2
    side = side.union(cq.Workplane("YZ").circle(NECK_OD / 2).extrude(A - kd - x_flat + 1.0).translate((x_flat - 1.0, 0, A)))
    out = body.union(head).union(pilot).union(axial).union(side)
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
