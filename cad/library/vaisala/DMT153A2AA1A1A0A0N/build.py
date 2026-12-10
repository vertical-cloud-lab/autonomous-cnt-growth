"""Vaisala DMT153A2AA1A1A0A0N: DMT153 dew-point transmitter, ISO G1/2, 4-20 mA, -80 to +20 C Td/f, 1 bar abs.

Reconstruction from the outline drawing in data sheet B212905EN-B (p. 3). Vaisala's STEP (DOC260920-A) is free
to download, but its disclaimer forbids publishing or displaying it, so it is never committed: a person can save
`DMT153 ISO G.STEP` in cad/vendor-cache/vaisala/DMT153A2AA1A1A0A0N/, list it in part.yaml, and build() uses it.
Frame (mm): the hex's sealing face at z = 0; the sensor tip toward -Z, the M12 connector toward +Z.
"""
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import libcad  # noqa: E402

VENDOR, PN = "vaisala", "DMT153A2AA1A1A0A0N"

OAL = 137.8          # overall (data sheet)
BODY = 85.1          # connector end of the body to the hex sealing face (data sheet)
INSERT = 40.7        # sealing face to the filter tip (data sheet)
BODY_D, TIP_D = 25.0, 12.0     # body and filter diameters (data sheet)
HEX_AF, HEX_L = 30.0, 11.5     # AW30 hex (data sheet); length about 11-12 (read off Vaisala's model)
HEX_AC = 33.0                  # corners turned to 33.0 across (Vaisala's STEP, checked 2026-12-10)
THREAD_L, RELIEF = 10.5, 2.0   # G1/2 thread length incl. the relief groove (read off Vaisala's model)
G12_MAJOR = 20.955             # thread drawn at the G1/2 major diameter, as in Vaisala's STEP (20.95)
G12_MINOR = 18.631             # ISO 228-1 minor diameter (the relief groove is drawn below it)
CONNECTOR_D = 16.0             # M12 connector (12 mm thread, coupling body): agent-proposed
SEAL_T = 1.5                   # copper ring D21/28 x 1.5 (221524SP), between the hex and the mounting face
DATUMS = dict(seal_face=dict(origin=[0, 0, 0], normal=[0, 0, -1], xref=[1, 0, 0],
                             note="hex sealing face; the copper ring sits under it"),
              tip=dict(origin=[0, 0, -INSERT], normal=[0, 0, -1], xref=[1, 0, 0], note="filter tip"))


def reconstruction() -> cq.Workplane:
    import math
    hexw = (cq.Workplane("XY").polygon(6, HEX_AF / math.cos(math.radians(30))).extrude(HEX_L)
            .intersect(cq.Workplane("XY").circle(HEX_AC / 2).extrude(HEX_L)))
    body = cq.Workplane("XY").circle(BODY_D / 2).extrude(BODY - HEX_L + 0.01).translate((0, 0, HEX_L - 0.01))
    conn = cq.Workplane("XY").circle(CONNECTOR_D / 2).extrude(OAL - INSERT - BODY + 0.01).translate((0, 0, BODY - 0.01))
    relief = cq.Workplane("XY").circle(G12_MINOR / 2 - 0.8).extrude(-RELIEF - 0.01).translate((0, 0, 0.01))
    thread = cq.Workplane("XY").circle(G12_MAJOR / 2 - 0.01).extrude(-(THREAD_L - RELIEF)).translate((0, 0, -RELIEF))
    tip = cq.Workplane("XY").circle(TIP_D / 2).extrude(-(INSERT - THREAD_L) - 0.01).translate((0, 0, -THREAD_L + 0.01))
    return hexw.union(body).union(conn).union(relief).union(thread).union(tip)


def build(source: str = "auto", **kw):
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    wp, used = build()
    bb = wp.val().BoundingBox()
    print(PN, used, round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1))
