"""MKS Instruments AA01A13TGAS3B00000: alpha-Baratron AA01A capacitance manometer, 1000 Torr, KF16 (NW-KF-16),
0.25 % of reading, 15-30 VDC in, 0-10 VDC out, 15-pin D-sub (sold by Kurt J. Lesker under the same number).

Reconstruction from MKS's public dimensional drawing a-baratron-AA01-DIM.pdf (the same drawing as Lesker's
DWG-IG-a-baratron-AA01.svg). Neither MKS nor Lesker lists a 3D model for the AA01A (checked 2026-12-10).
Frame (mm): KF16 sealing face at z = 0 facing -z; the port, body and connector along +z.
Growth BOM row G45 is an option (qty 0): this part is in the library, not placed in the model.
"""
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "standards"))
import vacuum_flanges as V  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import libcad  # noqa: E402

VENDOR, PN = "mks-instruments", "AA01A13TGAS3B00000"

BODY_D, BODY_L = 65.0, 74.7      # body diameter and length (drawing: 2.56 in., 2.94 in.)
PORT_L = 40.4                    # body face to the KF16 sealing face (drawing: 1.59 in.)
CONN = (39.0, 12.5, 5.0)         # 15-pin D-sub shell on the rear face, 5 mm proud (drawing: 0.20 in.); shell size DE-15 standard
NECK_OD = 12.7                   # port tube: agent-proposed (1/2 in.), not dimensioned on the drawing
DATUMS = dict(kf_face=dict(origin=[0, 0, 0], normal=[0, 0, -1], xref=[1, 0, 0], note="KF16 sealing face; body along +z"),
              rear=dict(origin=[0, 0, PORT_L + BODY_L], normal=[0, 0, 1], xref=[1, 0, 0],
                        note="rear face: D-sub, RUN LED and ZERO button; leave about 60 mm for the plug and cable bend"))


def reconstruction() -> cq.Workplane:
    from libload import place
    f0 = dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0])
    kd = V.kf_flange_depth("KF16", NECK_OD)
    fl = place(V.kf_flange("KF16", NECK_OD, 9.0), f0, at=(0, 0, 0), normal=(0, 0, -1), xref=(1, 0, 0))
    neck = cq.Workplane("XY").circle(NECK_OD / 2).extrude(PORT_L - kd + 0.02).translate((0, 0, kd - 0.01))
    body = cq.Workplane("XY").circle(BODY_D / 2).extrude(BODY_L).translate((0, 0, PORT_L)).edges().fillet(2.0)
    split = cq.Workplane("XY").circle(BODY_D / 2 + 0.6).circle(BODY_D / 2 - 1).extrude(3.0).translate((0, 0, PORT_L + BODY_L / 2 - 1.5))
    conn = cq.Workplane("XY").box(*CONN).translate((0, 0, PORT_L + BODY_L + CONN[2] / 2 - 0.01))
    return fl.union(neck).union(body).union(split).union(conn)


def build(source: str = "auto", **kw):
    """(Workplane, source used): MKS's model from cad/vendor-cache/ if part.yaml ever lists one, else the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    bb = build()[0].val().BoundingBox()
    print(PN, round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1))
