"""Socket-head cap screw drawn from its standard (ASME B18.3 inch, ISO 4762 metric): head, shank, hex socket.

Part frame: +Z along the screw from the head toward the tip; origin at the bearing face under the head.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402


def shcs(d: float, length: float, head_d: float, head_h: float, key: float, socket_depth: float | None = None,
         top_edge: tuple | None = None, bearing_edge: tuple | None = None, csk_d: float | None = None,
         key_turn: float = 0.0, tip_chamfer: float | None = None) -> cq.Workplane:
    """Head from z = -head_h to 0, shank from 0 to length. The options (issue 48) draw what McMaster's STEPs show:
    socket_depth from the head's top face (default 0.6 x head_h); top_edge and bearing_edge ('round', r) or
    ('chamfer', c) on the head's outer edges; csk_d the 120 degree countersink round the socket mouth (its diameter at
    the top face); key_turn turns the socket (30: flats facing +-x, as McMaster draws them); tip_chamfer the 45 degree
    point chamfer on the shank's end (radial depth)."""
    head = L.cyl(head_d / 2, -head_h, 0.0)
    for sel, spec in (("<Z", top_edge), (">Z", bearing_edge)):
        if spec:
            e = head.faces(sel).edges()
            head = e.fillet(spec[1]) if spec[0] == "round" else e.chamfer(spec[1])
    depth = head_h * 0.6 if socket_depth is None else socket_depth
    sock = (cq.Workplane("XY").polygon(6, key / math.cos(math.pi / 6)).extrude(depth + 0.01)
            .translate((0, 0, -head_h - 0.01)))
    if key_turn:
        sock = sock.rotate((0, 0, 0), (0, 0, 1), key_turn)
    head = head.cut(sock)
    if csk_d:
        e = 0.05  # start the cone above the top face so the cut has no coincident faces
        r = csk_d / 2 + e * math.tan(math.radians(60))
        cone = cq.Solid.makeCone(r, 0.0, r / math.tan(math.radians(60)), cq.Vector(0, 0, -head_h - e),
                                 cq.Vector(0, 0, 1))
        head = head.cut(cq.Workplane("XY").newObject([cone]))
    shank = L.cyl(d / 2, 0.0, length)
    if tip_chamfer:
        shank = shank.faces(">Z").edges().chamfer(tip_chamfer)
    return head.union(shank)


def datums(length: float) -> dict:
    return {"head_bearing": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0)},
            "tip": {"origin": (0.0, 0.0, length), "normal": (0.0, 0.0, 1.0)}}
