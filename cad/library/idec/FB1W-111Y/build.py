"""IDEC FB1W-111Y: one-hole yellow control box (76 type) for a 22 mm operator such as the XW1E E-stop.

Part frame (part.yaml `frame`): origin at the center of the rear (wall) face, which is the plane of
the feet; +Z out of the wall toward the operator; +Y up; +X to the right facing the cover.

Reconstruction 15 (feature level), read from the vector drawing in IDEC's FB series datasheet
(distributor copy, page 2; https://wolfautomation.com/content/idec-fbseries-switchpilotenclosure-datasheet.pdf),
each view at its own scale: front view 0.6556 pt/mm (outer outline 76 x 76), top view 0.658 pt/mm
(the 59.5 arrows), back view 0.8189 pt/mm (hole centers 62, 41, 21 and 15.5 apart). See recon/.

What the drawing pins, and what changed against the earlier model:
- The box is widest (76) at the cover/base split, 22.1 below the cover face (z 37.4), with about
  1.6 deg of draft both ways: 74.0 wide at the back, 74.4 at the cover face, whose edges are rounded
  R3. The four edges along Z are 45 deg chamfers (3.3), not R6 rounds. The back stands on 0.5 mm pads.
- The back view is drawn as seen from behind (the internal plan view, seen from the front, shows the
  same two ø4.6 holes mirrored), so its u axis is -X. In this frame: ø4.6 front-mounting holes at
  (31, 20.5) and (-31, -20.5) (the earlier model had them mirrored); M4 rear-mounting holes (10 deep,
  drawn as tapped: two concentric circles) at (31, 10.5), (-31, -10.5), (31, -20.5) and (-31, 20.5)
  (the earlier model put them at the corners, which are the cover-screw bosses); ø14 rear knockout at
  (-15.5, 21).
- Cover screws at (+/-29.5, +/-29.5), heads ø7.0 in ø7.2 counterbores, flush with the cover face.
- 2 x ø21.3 knockouts on the top and bottom walls, centers 18 off the wall; two small windows
  (5.6 x 2.8) on each of those walls at X +/-20.7, 5.9 off the wall.
- Operator hole ø22.3 with two 3.2 wide anti-rotation notches to r 13 at +Y and +X (front view and
  the mounting-hole table).
Guessed (not dimensioned): wall thickness 2.5, boss diameters, pad outlines away from the
dimensioned holes, knockout groove depths, window depth. The internal section gives 3 (cover) and 2
(floor) for the wall thicknesses; its 55 does not close with the 59.5 overall, which is kept.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

W = H = 76.0           # IDEC drawing (at the cover/base split, the widest section)
D = 59.5               # IDEC drawing: wall face (pads) to cover face
FEET_H = 0.5           # top view: pads under the back face
Z_SPLIT = 37.4         # top view: split line 22.1 below the cover face
HALF_BACK, HALF_SPLIT, HALF_FRONT = 37.0, 38.0, 37.2   # top view: half-widths (draft) at back, split, cover face
CHAMFER = 3.3          # front and back views: 45 deg chamfer on the four edges along Z
FRONT_R = 3.0          # top view: round on the cover-face edges
BACK_R = 1.0           # top view: round on the back edges
COVER_T = 3.0          # IDEC internal dimensions: switch and pilot device mounting area thickness 3
FLOOR_T = 2.0          # IDEC internal dimensions: 2
WALL_T = 2.5           # guess (not dimensioned)
D_HOLE = 22.3          # IDEC drawing
NOTCH_W, NOTCH_R = 3.2, 13.0                 # mounting-hole table: 3.2 wide notches reaching r 13 (+Y and +X)
D_KO_SIDE, KO_SIDE_Z = 21.3, 18.0            # IDEC drawing: 2-ø21.3 knockouts, centers 18 from the base
KO_SIDE_RINGS = (17.1, 20.1)                 # top view: inner rings of the knockout (vector read)
D_KO_REAR, KO_REAR_XY = 14.0, (-15.5, 21.0)  # back view: ø14 (outer ring ø15), 15.5 and 21 from center
FRONT_HOLES = [(31.0, 20.5), (-31.0, -20.5)]  # back view, mirrored: 2-ø4.6 on the 62 x 41 diagonal
D_FRONT_HOLE = 4.6
REAR_M4 = [(31.0, 10.5), (-31.0, -10.5), (31.0, -20.5), (-31.0, 20.5)]  # back view, mirrored; 62, 21, 41
M4_DEPTH = 10.0
COVER_SCREWS = [(sx * 29.5, sy * 29.5) for sx in (1, -1) for sy in (1, -1)]  # front view (and back-view bosses)
WINDOWS_X, WINDOW_Z, WINDOW_WH = (20.7, -20.7), 5.9, (5.6, 2.8)              # top view

DATUMS = {
    "wall_face": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0), "note": "plane of the 0.5 mm pads"},
    "estop_hole": {"origin": (0.0, 0.0, D), "normal": (0.0, 0.0, 1.0), "diameter": D_HOLE,
                   "panel_thickness": COVER_T, "mates": "idec/XW1E-BV402M-R panel_front",
                   "anti_rotation_notches": "3.2 wide to r 13 at +Y and +X"},
    "front_mount_holes": {"points": [(x, y, 0.0) for x, y in FRONT_HOLES], "diameter": D_FRONT_HOLE,
                          "axis": (0.0, 0.0, 1.0), "screw": "M4 (not included)"},
    "rear_m4_tapped": {"points": [(x, y, 0.0) for x, y in REAR_M4], "thread": "M4", "depth": M4_DEPTH,
                       "axis": (0.0, 0.0, 1.0)},
    "side_knockouts": {"points": [(0.0, H / 2, KO_SIDE_Z), (0.0, -H / 2, KO_SIDE_Z)], "diameter": D_KO_SIDE,
                       "note": "M20 gland; top and bottom walls"},
    "rear_knockout": {"origin": (KO_REAR_XY[0], KO_REAR_XY[1], 0.0), "normal": (0.0, 0.0, -1.0), "diameter": D_KO_REAR},
    "cover_screws": {"points": [(x, y, D) for x, y in COVER_SCREWS], "axis": (0.0, 0.0, -1.0),
                     "note": "remove all four to open the box (service access from the front)"},
}


def _octagon(h: float, c: float) -> list[tuple[float, float]]:
    return [(h - c, h), (h, h - c), (h, -(h - c)), (h - c, -h), (-(h - c), -h), (-h, -(h - c)), (-h, h - c), (-(h - c), h)]


def _loft(z0: float, h0: float, z1: float, h1: float, c: float) -> cq.Workplane:
    return (cq.Workplane("XY").workplane(offset=z0).polyline(_octagon(h0, c)).close()
            .workplane(offset=z1 - z0).polyline(_octagon(h1, c)).close().loft(ruled=True))


def _half(z: float) -> float:
    """Outer half-width at height z (draft both ways from the split)."""
    if z <= Z_SPLIT:
        return HALF_BACK + (HALF_SPLIT - HALF_BACK) * (z - FEET_H) / (Z_SPLIT - FEET_H)
    return HALF_SPLIT - (HALF_SPLIT - HALF_FRONT) * (z - Z_SPLIT) / (D - Z_SPLIT)


def _stadium(x: float, y0: float, y1: float, w: float, z0: float, z1: float) -> cq.Workplane:
    return (cq.Workplane("XY").center(x, (y0 + y1) / 2).slot2D(abs(y1 - y0) + w, w, angle=90)
            .extrude(z1 - z0).translate((0, 0, z0)))


def _shell() -> cq.Workplane:
    base = _loft(FEET_H, HALF_BACK, Z_SPLIT, HALF_SPLIT, CHAMFER).faces("<Z").edges().fillet(BACK_R)
    cover = _loft(Z_SPLIT, HALF_SPLIT, D, HALF_FRONT, CHAMFER).faces(">Z").edges().fillet(FRONT_R)
    body = base.union(cover)
    ci = CHAMFER - WALL_T * (2 ** 0.5 - 1)
    z0, z1 = FEET_H + FLOOR_T, D - COVER_T
    cavity = _loft(z0, _half(z0) - WALL_T, Z_SPLIT, HALF_SPLIT - WALL_T, ci).union(
        _loft(Z_SPLIT, HALF_SPLIT - WALL_T, z1, _half(z1) - WALL_T, ci))
    for x, y in COVER_SCREWS:      # screw columns, tied to the corner walls by webs
        sx, sy = (1 if x > 0 else -1), (1 if y > 0 else -1)
        col = L.cyl(4.5, z0 - 0.1, z1 + 0.1, x, y)
        col = col.union(L.box(*sorted((x, sx * 40.0)), *sorted((y - sy * 4.5, sy * 40.0)), z0 - 0.1, z1 + 0.1))
        col = col.union(L.box(*sorted((x - sx * 4.5, sx * 40.0)), *sorted((y, sy * 40.0)), z0 - 0.1, z1 + 0.1))
        cavity = cavity.cut(col)
    for x, y in REAR_M4:           # bosses for the 10 deep rear-mounting threads
        cavity = cavity.cut(L.cyl(4.0, z0 - 0.1, FEET_H + M4_DEPTH + 0.5, x, y))
    for x, y in FRONT_HOLES:       # short bosses around the front-mounting holes
        cavity = cavity.cut(L.cyl(4.0, z0 - 0.1, z0 + 1.5, x, y))
    return body.cut(cavity)


def _pads() -> cq.Workplane:
    """0.5 mm pads the box stands on: stadiums around the hole pairs (back view) and corner pads (guess)."""
    pads = None
    for sx in (1, -1):
        for sy in (1, -1):
            p = _stadium(sx * 31.0, sy * 10.5, sy * 20.5, 8.0, 0.0, FEET_H + 0.2)
            p = p.union(L.box(*sorted((sx * 22.0, sx * 33.5)), *sorted((sy * 25.5, sy * 33.5)), 0.0, FEET_H + 0.2)
                        .edges("|Z").fillet(1.5))
            pads = p if pads is None else pads.union(p)
    return pads


def drawing() -> cq.Workplane:
    body = _shell().union(_pads())
    # operator hole with its two anti-rotation notches
    hole = L.cyl(D_HOLE / 2, D - COVER_T - 1, D + 1)
    hole = hole.union(L.box(-NOTCH_W / 2, NOTCH_W / 2, 0.0, NOTCH_R, D - COVER_T - 1, D + 1))
    hole = hole.union(L.box(0.0, NOTCH_R, -NOTCH_W / 2, NOTCH_W / 2, D - COVER_T - 1, D + 1))
    body = body.cut(hole)
    for x, y in COVER_SCREWS:      # counterbores, screw holes and cross-recessed heads
        body = body.cut(L.cyl(3.6, D - 1.2, D + 1, x, y)).cut(L.cyl(1.7, Z_SPLIT - 15.0, D, x, y))
        head = L.cyl(3.5, D - 1.2, D - 0.2, x, y)
        head = head.cut(L.box(x - 0.4, x + 0.4, y - 2.0, y + 2.0, D - 0.9, D)).cut(
            L.box(x - 2.0, x + 2.0, y - 0.4, y + 0.4, D - 0.9, D))
        body = body.union(head)
    for x, y in FRONT_HOLES:
        body = body.cut(L.cyl(D_FRONT_HOLE / 2, -1.0, FEET_H + FLOOR_T + 2.0, x, y))
    for x, y in REAR_M4:           # tap drill 3.3, 10 deep from the pads
        body = body.cut(L.cyl(1.65, -1.0, M4_DEPTH, x, y))
    # rear knockout: ring groove ø14 to ø15 in the back face
    kx, ky = KO_REAR_XY
    body = body.cut(L.ring(7.5, D_KO_REAR / 2, FEET_H - 0.1, FEET_H + 0.5).translate((kx, ky, 0)))
    # side knockouts: a ø21.3 land standing 0.4 proud of the drafted wall, with a break groove
    for sy in (1, -1):
        yw = sy * _half(KO_SIDE_Z)
        land = cq.Workplane("XZ").circle(D_KO_SIDE / 2).extrude(-sy * 1.4).translate((0, yw - sy * 1.0, KO_SIDE_Z))
        groove = (cq.Workplane("XZ").circle(KO_SIDE_RINGS[1] / 2).circle(KO_SIDE_RINGS[0] / 2).extrude(-sy * 0.8)
                  .translate((0, yw + sy * 0.4 - sy * 0.3, KO_SIDE_Z)))
        body = body.union(land).cut(groove)
        for x in WINDOWS_X:        # small windows near the wall (5.6 x 2.8, 1 deep)
            w = cq.Workplane("XZ").center(x, WINDOW_Z).rect(*WINDOW_WH).extrude(-sy * 2.0).edges("|Y").fillet(0.5)
            body = body.cut(w.translate((0, sy * _half(WINDOW_Z) - sy * 1.0, 0)))
    return body.clean()


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    print(used, [round(x, 2) for x in L.bbox_dims(wp)])
