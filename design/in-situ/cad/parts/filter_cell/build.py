"""Filter cell (drawn part, C7): screws into the 0.5X PlatinumTL's M46 x 0.75 filter thread and holds the
470 nm bandpass (Edmund #65-205) and the KG3 heat-absorbing glass (#19-346), retained by a Thorlabs
SM2RR ring in an internal SM2 thread. KG3 faces the hot side so it takes the infrared first.

Part frame: +Z toward the object along the lens axis; origin on the axis at the shoulder face that
seats on the lens's front face. Stack from the lens: lip (ID 45, the #65-205 clear aperture), #65-205
(5.0), #19-346 (2.0), SM2RR (2.54). 6061-T6, black anodized. Agent-proposed design.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4] / "cad" / "library"))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

THREAD_D, THREAD_L, STUB_ID = 46.0, 5.0, 42.0       # M46 x 0.75 male (lens thread is 5.5 deep); bore matches the lens's 42 aperture
OD, LIP_ID, LIP_T = 58.0, 45.0, 1.5
POCKET_D = 50.2                                     # 50.0 optics + 0.2 diametral clearance
BP_T, KG3_T, RR_T = 5.0, 2.0, 2.54                  # Edmund #65-205 ring, #19-346, Thorlabs SM2RR
GAP = 0.3                                           # axial float before the ring is snugged
Z_BP = LIP_T
Z_KG3 = Z_BP + BP_T
Z_RR = Z_KG3 + KG3_T
Z_THREAD = Z_RR - GAP                               # SM2 internal thread starts here
SM2_MAJOR = 51.75                                   # SM2 (2.035-40) internal thread, modeled at its major diameter + 0.06
LENGTH = Z_RR + RR_T + 1.8                          # 12.84: ring sits 1.8 below the front face

DATUMS = {
    "lens_thread": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0), "thread": "M46 x 0.75 male, 5.0 long",
                    "mates": "edmund-optics/62-932 filter_thread"},
    "bp_seat": {"origin": (0.0, 0.0, Z_BP), "normal": (0.0, 0.0, 1.0), "mates": "edmund-optics/65-205 face_lens_side"},
    "kg3_seat": {"origin": (0.0, 0.0, Z_KG3), "normal": (0.0, 0.0, 1.0), "mates": "edmund-optics/19-346 face_lens_side"},
    "ring_seat": {"origin": (0.0, 0.0, Z_RR), "normal": (0.0, 0.0, 1.0), "mates": "thorlabs/SM2RR bearing_face (bearing face toward the lens)"},
    "front_face": {"origin": (0.0, 0.0, LENGTH), "normal": (0.0, 0.0, 1.0)},
}


def drawing(lip_id: float = LIP_ID):
    stub = L.ring(THREAD_D / 2, STUB_ID / 2, -THREAD_L, 0.0)
    body = L.ring(OD / 2, lip_id / 2, 0.0, LENGTH)
    body = body.cut(L.cyl(POCKET_D / 2, Z_BP, Z_THREAD + 0.01)).cut(L.cyl(SM2_MAJOR / 2, Z_THREAD, LENGTH + 1))
    for a in (0.0, 180.0):                          # spanner holes (2 x 3.0, 3 deep) for tightening into the lens
        h = cq.Workplane("YZ").circle(1.5).extrude(3.0).translate((OD / 2 - 3.0, 0, LENGTH / 2)).rotate((0, 0, 0), (0, 0, 1), a)
        body = body.cut(h)
    return stub.union(body)


def build(source: str = "drawing"):
    return drawing(), "drawing"


if __name__ == "__main__":
    s = drawing().val()
    bb = s.BoundingBox()
    print(f"filter_cell: {bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f} mm, {s.Volume():.0f} mm3, "
          f"{s.Volume() * 2.70e-3:.1f} g (6061)")
