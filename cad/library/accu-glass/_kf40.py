"""ISO-KF40 flange profile measured on Accu-Glass's own STEP files (112056 and 100201, cached
2026-12-10): OD 54.86, cylindrical rim 3.0 mm, 15-degree clamping taper down to r = 19.6 at 5.1 mm
behind the face, ring-lip groove 37.0 to 42.0 mm dia x 2.5 mm deep on a blank's seal face.
Frame: seal face at z = 0, flange body toward -z."""
from __future__ import annotations

import math

import cadquery as cq

OD, RIM, TAPER, HUB_R = 54.86, 3.0, 15.0, 19.6
DEPTH = RIM + (OD / 2 - HUB_R) * math.tan(math.radians(TAPER))


def flange(bore: float = 0.0, groove: bool = True):
    pts = [(bore / 2, 0.0), (OD / 2, 0.0), (OD / 2, -RIM), (HUB_R, -DEPTH), (bore / 2, -DEPTH)]
    f = cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))
    if groove:
        f = f.cut(cq.Workplane("XY").circle(21.0).circle(18.5).extrude(-2.5).translate((0, 0, 0.01)))
    return f
