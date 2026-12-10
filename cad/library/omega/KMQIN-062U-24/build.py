"""Omega (DwyerOmega) KMQIN-062U-24: type K thermocouple probe, 1/16 in. (1.59 mm) Inconel 600 sheath,
24 in. (609.6 mm) long, ungrounded junction, miniature (SMP) male connector molded to the probe.

Sources: the product page (model, specs, $80.24, made to order, 4 weeks; read 2026-12-10 through the
lab's network) and Omega's JMQSS series data sheet (2017_JMQSS_EN_Datasheet.pdf: 0.040 in. and larger
probes have the miniature connector molded to the probe; mating connector SMPW-K-F, clamp PCLM-SMP).
Neither gives the connector's dimensions, so the connector is a generic miniature thermocouple
connector envelope (low confidence); the sheath is exact.

Frame: the sheath along +z from the junction (tip) at z = 0 to the molded connector at z = 609.6; the
connector's flat pins point +z; the pins' plane is x-z (pins at x = +-3.97).
own(path=None) draws the sheath straight; path = [(x, y, z), ...] (polyline, first point the tip, last
the connector end of the sheath, mm, in the caller's frame) bends it along that route, with the
connector continuing along the last segment. The route's length should be 609.6 mm (checked by the
caller's model, not here).
"""
from __future__ import annotations

import math

import cadquery as cq

IN = 25.4
SHEATH_D = 0.062 * IN            # product page: 0.062 in. probe diameter
SHEATH_L = 24.0 * IN             # product page: 24 in. probe length
BEND_R = 3.0 * SHEATH_D          # agent-applied: bend radius at least 2x the sheath diameter
# molded transition and miniature male connector: envelope, not dimensioned by Omega (low)
TRANS_D, TRANS_L = 6.0, 12.0
BODY_W, BODY_T, BODY_L = 19.0, 8.0, 25.0
PIN_W, PIN_T, PIN_L, PIN_PITCH = 3.2, 0.8, 8.0, 7.94


def _connector():
    """Connector in the local frame: starts at z = 0 (end of the sheath), pins toward +z."""
    trans = cq.Workplane("XY").circle(TRANS_D / 2).workplane(offset=TRANS_L).circle(BODY_T / 2).loft()
    body = cq.Workplane("XY").rect(BODY_W, BODY_T).extrude(BODY_L).translate((0, 0, TRANS_L)).edges("|Z").fillet(1.5)
    c = trans.union(body)
    for x in (-PIN_PITCH / 2, PIN_PITCH / 2):
        c = c.union(cq.Workplane("XY").center(x, 0).rect(PIN_W, PIN_T).extrude(PIN_L).translate((0, 0, TRANS_L + BODY_L)))
    return c


CONNECTOR_L = TRANS_L + BODY_L + PIN_L


def _sweep(points):
    """Sheath of SHEATH_D along a polyline, with rounded joints (a sphere at each corner)."""
    solid = None
    for a, b in zip(points[:-1], points[1:]):
        v = cq.Vector(*b) - cq.Vector(*a)
        seg = cq.Solid.makeCylinder(SHEATH_D / 2, v.Length, cq.Vector(*a), v.normalized())
        solid = seg if solid is None else solid.fuse(seg)
    for p in points[1:-1]:
        solid = solid.fuse(cq.Solid.makeSphere(SHEATH_D / 2, cq.Vector(*p), angleDegrees1=-90, angleDegrees2=90))
    return cq.Workplane("XY").add(solid.clean())


def own(path=None):
    if path is None:
        path = [(0.0, 0.0, 0.0), (0.0, 0.0, SHEATH_L)]
    sheath = _sweep(path)
    a, b = cq.Vector(*path[-2]), cq.Vector(*path[-1])
    d = (b - a).normalized()
    con = _connector()
    # orient local +z along d (pins' plane stays as close to the caller's x-z plane as possible)
    z = cq.Vector(0, 0, 1)
    ax = z.cross(d)
    if ax.Length > 1e-9:
        ang = math.degrees(math.acos(max(-1.0, min(1.0, z.dot(d)))))
        con = con.rotate((0, 0, 0), (ax.x, ax.y, ax.z), ang)
    elif d.z < 0:
        con = con.rotate((0, 0, 0), (1, 0, 0), 180)
    con = con.translate((b.x, b.y, b.z))
    return sheath.union(con)


def vendor():
    return None                  # Omega offers no STEP for this probe on its page (checked 2026-12-10)


def build(source: str = "auto", **kw):
    """(workplane, source used), the cad/library/libcad.py convention."""
    if source == "vendor":
        raise FileNotFoundError("no vendor CAD for KMQIN-062U-24")
    return own(**kw), "drawing"


DATUMS = {
    "junction": dict(origin=(0.0, 0.0, 0.0), normal=(0, 0, -1), note="ungrounded junction at the sheath tip"),
    "sheath_end": dict(origin=(0.0, 0.0, SHEATH_L), normal=(0, 0, 1)),
    "pins": dict(origin=(0.0, 0.0, SHEATH_L + CONNECTOR_L), normal=(0, 0, 1),
                 note="miniature male, mates SMPW-K-F; pins at x = +-3.97"),
}
