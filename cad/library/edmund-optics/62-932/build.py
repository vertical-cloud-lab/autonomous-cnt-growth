"""Edmund Optics #62-932, 0.5X 2/3" C-Mount PlatinumTL telecentric lens.

Part frame (part.yaml `frame`): +Z is the optical axis toward the object, origin on the axis at the
C-mount flange (the face the camera's front face seats on). Reconstruction from Edmund drawing 62932
(OAL 174.86, segment lengths, diameters, filter thread, iris screw); the 2.0 mm step behind the rear
body is OAL minus the dimensioned segments; the iris knurl diameter and the flare's shape were
measured on Edmund's STEP (cached, not committed). build("auto") uses Edmund's STEP when cached.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

# Edmund drawing 62932 (mm)
OAL = 174.86            # C-mount flange to front face
CMOUNT_LEN = 4.00       # 1"-32 UN-2A thread stub behind the flange
D_BODY = 33.50          # rear body and middle tube (clamp seat, #63-442 is 33.5 mm ID)
D_FRONT = 50.00         # maximum outer diameter
L_FRONT, L_FLARE, L_MID, L_IRIS, L_REAR = 30.72, 25.97, 35.01, 12.60, 68.56
STEP_BACK = OAL - (L_FRONT + L_FLARE + L_MID + L_IRIS + L_REAR)   # 2.00, inferred
FILTER_THREAD_D, FILTER_THREAD_DEPTH = 46.0, 5.50                 # M46 x 0.75-6g female
FRONT_ELEMENT_DEPTH = 7.00
IRIS_SCREW_PROTRUSION = 5.33   # above the 33.0 iris ring (Edmund STEP: tip at r 21.9)
Z_IRIS_SCREW = 75.6            # Edmund STEP: screw head spans z 73.6 to 77.6 on +Y
WD = 173.0              # working distance, Edmund page (in air, from the front face)

Z_REAR0 = STEP_BACK
Z_IRIS0 = Z_REAR0 + L_REAR
Z_MID0 = Z_IRIS0 + L_IRIS
Z_FLARE0 = Z_MID0 + L_MID
Z_FRONT0 = Z_FLARE0 + L_FLARE

DATUMS = {
    "cmount_flange": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0), "note": "camera front face seats here"},
    "front_face": {"origin": (0.0, 0.0, OAL), "normal": (0.0, 0.0, 1.0)},
    "filter_thread": {"origin": (0.0, 0.0, OAL), "normal": (0.0, 0.0, 1.0), "thread": "M46x0.75 female",
                      "depth": FILTER_THREAD_DEPTH},
    "object_plane": {"origin": (0.0, 0.0, OAL + WD), "normal": (0.0, 0.0, 1.0), "note": "focus in air"},
    "clamp_seat": {"origin": (0.0, 0.0, Z_REAR0), "normal": (0.0, 0.0, 1.0), "diameter": D_BODY,
                   "length": L_REAR, "note": "rear body, z from Z_REAR0 to Z_REAR0 + length"},
}


def drawing() -> cq.Workplane:
    r = D_BODY / 2
    pts = [(0.0, -CMOUNT_LEN), (12.70, -CMOUNT_LEN), (12.70, 0.0), (14.9, 0.0), (r, Z_REAR0),
           (r, Z_IRIS0), (16.5, Z_IRIS0), (16.5, Z_MID0), (r, Z_MID0), (r, Z_FLARE0)]
    n = 12  # flare: smooth S from 33.5 to 50 over 25.97 mm (drawing shape)
    for i in range(1, n + 1):
        t = i / n
        pts.append((r + (D_FRONT / 2 - r) * (1 - math.cos(math.pi * t)) / 2, Z_FLARE0 + L_FLARE * t))
    pts += [(D_FRONT / 2, OAL), (0.0, OAL)]
    body = L.revolve_profile(pts)
    body = body.cut(L.cyl(FILTER_THREAD_D / 2, OAL - FILTER_THREAD_DEPTH, OAL + 1))
    body = body.cut(L.cyl(21.0, OAL - FRONT_ELEMENT_DEPTH, OAL - FILTER_THREAD_DEPTH + 0.01))  # inferred aperture
    body = body.cut(L.cyl(10.5, -CMOUNT_LEN - 1, -0.5))                                         # rear opening, inferred
    zi = Z_IRIS_SCREW                                                   # Edmund STEP (the drawing gives no axial spot)
    screw = cq.Workplane("XZ").circle(2.0).extrude(-(16.5 + IRIS_SCREW_PROTRUSION)).translate((0, 0, zi))  # from the ring
    return body.union(screw.translate((0, 0, 0)).rotate((0, 0, 0), (0, 0, 1), 0)).clean()


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    print(used, [round(x, 2) for x in L.bbox_dims(wp)])
