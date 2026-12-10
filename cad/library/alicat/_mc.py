"""Alicat MC series mass flow controller, mid-range body (100 SCCM to 20 SLPM full scale), with display,
1/8 in. NPT female process ports and a DB-9 male connector (model codes MC-<range>-D-DB9M).

No vendor CAD: Alicat's CAD page (alicat.com/support/cad-files/) returned 404 on 2026-12-10 and the
product page links no STEP file. Reconstruction from the dimensioned drawing in DOC-SPECS-MC-MID (Rev 6,
July 2025; https://documents.alicat.com/specifications/DOC-SPECS-MC-MID.pdf), read 2026-12-10:
- W 91.1, D 26.7, H 103.3 mm overall; ports A 8.9 mm above the bottom, B 13.3 mm from the front (centered);
  1/8 in. NPT female for 100 SCCM to 20 SLPM. Exact (datasheet table).
- Mounting: 2 x 8-32 UNC, 0.350 in. (8.89 mm) deep, in the bottom face: hole 1 F 3.8 mm from the outlet
  end and C 3.2 mm from the front; hole 2 G 56.5 mm from the outlet end and E 23.5 mm from the front.
  Exact values; which edge is "front" read from the third-angle bottom view (medium).
- Flow body height, valve cap, electronics housing, display window, buttons, DC-in position: scaled from
  the drawing with separate x (W) and z (H) scales, about +-0.5 mm. Medium.
- DB-9 male shell on the top face: the drawing shows the 8-pin mini-DIN option; the DB-9 shell is drawn
  to the D-sub standard size at the DC-in position. Low (unconfirmed).
Frame (the datasheet's front view): x along the flow, 0 at the inlet end face (left, valve side), 91.1 at
the outlet end; y from the front (display) face 0 to the back 26.7; z from the bottom 0 to the top 103.3.
Units: mm.
"""
from __future__ import annotations

import cadquery as cq

W, D, H = 91.1, 26.7, 103.3
PORT_Z, PORT_Y = 8.9, 13.35
HOLES = [(W - 3.8, 3.2), (W - 56.5, 23.5)]   # 8-32 UNC x 8.89 deep, bottom face
FLOW_H = 14.8
VALVE_X0, VALVE_X1, VALVE_TOP, VALVE_D = 6.7, 30.7, 54.4, 24.5
ELEC_X0 = 30.7
NPT_DEPTH = 10.0           # tapped depth of the 1/8 NPT port (agent estimate, > L1 + wrench makeup 7.4)
NPT_FACE_D = 10.29 - (9.96 - 7.39) / 16 + 0.1   # male OD at the face when made up, plus 0.1


def _box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def build() -> cq.Workplane:
    flow = _box(0, W, 0, D, 0, FLOW_H)
    vx = (VALVE_X0 + VALVE_X1) / 2
    valve = cq.Solid.makeCylinder(VALVE_D / 2, VALVE_TOP - FLOW_H + 0.1, cq.Vector(vx, D / 2, FLOW_H - 0.1))
    valve = valve.fuse(_box(VALVE_X0, VALVE_X1, D / 2 - 0.1, D / 2 + VALVE_D / 2, FLOW_H - 0.1, VALVE_TOP))
    elec = _box(ELEC_X0, W, 0, D, FLOW_H - 0.1, H)
    body = flow.fuse(valve).fuse(elec).clean()
    # front face plate recess, display window and buttons (cosmetic, 0.6 mm)
    face = _box(34.8, 87.5, -0.1, 0.6, 24.7, 102.5)
    win = _box(39.1, 83.4, -0.1, 1.2, 53.1, 87.0)
    body = body.cut(face).cut(win)
    # buttons fill the 0.6 mm face recess flush with the front face (the datasheet D 26.7 is overall)
    btns = [_box(x, x + 11.5, 0.0, 0.6, z, z + 8.0) for z in (89.3, 43.6) for x in (40.0, 54.3, 68.6)]
    btns.append(_box(45.5, 76.7, 0.0, 0.6, 31.6, 39.5))
    for b in btns:
        body = body.fuse(b)
    # process ports: 1/8-27 NPT female, drawn as the thread envelope (1:16 taper on diameter, ASME B1.20.1):
    # 10.23 mm at the face, so a male thread made up hand-tight plus 3 turns (7.39 mm) sits 0.05 mm clear
    for x0, sgn in ((0.0, 1), (W, -1)):
        bore = cq.Solid.makeCone(NPT_FACE_D / 2, (NPT_FACE_D - NPT_DEPTH / 16) / 2, NPT_DEPTH,
                                 cq.Vector(x0, PORT_Y, PORT_Z), cq.Vector(sgn, 0, 0))
        body = body.cut(bore)
    for x, y in HOLES:
        body = body.cut(cq.Solid.makeCylinder(3.4 / 2, 8.89, cq.Vector(x, y, 0), cq.Vector(0, 0, 1)))
    # DB-9 male: flange 30.8 x 12.5 x 1, D shell 16.9 x 8.4 x 6.0, on the top face over the DC-in position
    cx = 41.2 + 15.4 - 4.0   # flange must sit on the electronics top (x >= 30.7): centered at 52.6
    fl = _box(cx - 15.4, cx + 15.4, D / 2 - 6.25, D / 2 + 6.25, H - 0.1, H + 1.0)
    sh = _box(cx - 8.45, cx + 8.45, D / 2 - 4.2, D / 2 + 4.2, H + 0.9, H + 6.9)
    body = body.fuse(fl).fuse(sh).clean()
    return cq.Workplane().add(body)


def datums() -> dict:
    return {"ports": {"inlet": {"point": (0.0, PORT_Y, PORT_Z), "axis": (-1.0, 0.0, 0.0), "kind": "1/8-27 NPT female"},
                      "outlet": {"point": (W, PORT_Y, PORT_Z), "axis": (1.0, 0.0, 0.0), "kind": "1/8-27 NPT female"}},
            "mount_face": {"point": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0),
                           "holes_8-32_8.89deep": HOLES},
            "display_normal": (0.0, -1.0, 0.0), "connector": {"type": "DB-9 male", "point": (52.6, D / 2, H + 6.9)},
            "envelope": (W, D, H)}
