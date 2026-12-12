"""McMaster-Carr 7592T663: OSHA 'Danger - Hydrogen' sign, 10 in. wide x 7 in. high, 0.04 in. aluminum, 4 x 3/16 in. holes.

Gas cabinet and lab door. Part frame (part.yaml `frame`, wall-device convention): origin on the wall
at the center of the sign's back face; +Z out of the wall; +Y up; +X to the right facing the sign.
Hole positions, corner radius and the Danger header band's lower edge are measured from McMaster's STEP (cached
privately, otherwise used only to check the drawing; issue 48); the header band is scored 0.05 mm deep so a render
can color it (the STEP prints its graphics as raised faces 0.006 to 0.013 mm thick).

build(markings=True) prints the sign's face as the STEP does instead of the score: the black header band, the DANGER
oval (a white ring 2.54 mm wide round a red four-arc oval), the white DANGER letters on the red and the black HYDROGEN
legend, as ink layers 0.0063 mm (the red) and 0.0127 mm (the rest) thick. The oval's arcs, the band's edges and every
letter's box are measured on McMaster's STEP (markings.boxed_text fits Liberation Sans, Helvetica's metrics, bold for
DANGER and regular for the legend, to each letter's box); parts(markings=True) returns them as colored sub-solids for renders.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

IN = 25.4
W, H, T = 10 * IN, 7 * IN, 0.04 * IN   # 254 x 177.8 x 1.016 (McMaster table)
D_HOLE = 3 / 16 * IN                    # 4.76 (McMaster table)
INSET = 0.5 * IN                        # hole centers 12.7 mm (1/2 in.) from each edge (McMaster's STEP, issue 48)
R_CORNER = 0.35 * IN                    # 8.89 (McMaster's STEP, issue 48)
HEADER_H = H / 2 - 13.19                # Danger header band from the top edge down to y = 13.19 (McMaster's STEP)
SCORE = 0.05                            # score depth at the band's lower edge (render aid)
HOLES = [(sx * (W / 2 - INSET), sy * (H / 2 - INSET)) for sx in (-1, 1) for sy in (-1, 1)]

# --- printed face (markings=True), measured on McMaster's STEP (issue 48 follow-up), in this frame (mm) ---
INK_RED, INK = 0.0063, 0.0127                 # the red oval's layer and every other layer (black band, letters)
BAND = (-120.662, 120.638, 13.193, 84.313)    # black header band x0, x1, y0, y1 (sharp corners)
OVAL_C = (-0.0122, 48.7534)                   # the oval's center
OVAL_A = 90.7876                              # end arcs centered at x = OVAL_C[0] +- OVAL_A
OVAL_R_END, OVAL_R_SIDE = 27.4812, 665.6064   # outer outline: end arcs and the long top and bottom arcs, tangent
OVAL_RING = 2.54                              # white ring between the band and the red (inner outline 2.54 inside)
DANGER_BOXES = [(-98.966, -71.205, 33.037, 67.962), (-68.295, -34.266, 33.037, 67.962),
                (-29.116, -1.355, 33.037, 67.962), (4.913, 41.181, 32.142, 68.858),
                (47.450, 66.256, 33.037, 67.962), (72.524, 95.584, 33.037, 67.962)]       # ink boxes, white on red
LEGEND_BOXES = [(-119.880, -97.548, -49.183, -17.512), (-92.269, -67.907, -49.183, -17.512),
                (-63.441, -36.643, -49.183, -17.512), (-30.552, -9.844, -49.183, -17.512),
                (-4.972, 28.729, -49.995, -16.700), (33.601, 67.302, -49.995, -16.700),
                (73.799, 92.476, -49.183, -17.512), (97.755, 122.523, -49.183, -17.512)]  # HYDROGEN, black on white
COLORS = {"sign": "#f4f4f2", "band": "#1b1b1b", "oval": "#c8102e", "danger": "#f4f4f2", "legend": "#1b1b1b"}

DATUMS = {
    "wall_face": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0)},
    "front_face": {"origin": (0.0, 0.0, T), "normal": (0.0, 0.0, 1.0)},
    "mounting_holes": {"points": [(x, y, 0.0) for x, y in HOLES], "diameter": D_HOLE, "axis": (0.0, 0.0, 1.0),
                       "screw": "#8 or M4 (not included); positions from McMaster's STEP"},
}


def plate(w: float, h: float, t: float, holes, d_hole: float, r: float, header_h: float,
          score: float = 0.1) -> cq.Workplane:
    v = cq.Workplane("XY").rect(w, h).extrude(t).edges("|Z").fillet(r)
    for x, y in holes:
        v = v.cut(L.cyl(d_hole / 2, -1, t + 1, x, y))
    y_line = h / 2 - header_h
    return v.cut(L.box(-w / 2 + 3, w / 2 - 3, y_line - 0.4, y_line + 0.4, t - score, t + 1)).clean()


def _oval(shrink: float = 0.0) -> list:
    """The DANGER oval's outline (a contour for markings.outline_face), `shrink` mm inside the outer one: two end arcs
    and two long arcs, tangent where they meet."""
    import math
    x0, y0 = OVAL_C
    re, rs = OVAL_R_END - shrink, OVAL_R_SIDE - shrink
    h = math.sqrt((OVAL_R_SIDE - OVAL_R_END) ** 2 - OVAL_A ** 2)        # long arcs' centers: y0 -+ h
    b = rs - h                                                          # half height
    def tp(cx, cy, ex, ey):                                             # tangent point on the long arc toward an end arc
        d = math.hypot(ex - cx, ey - cy)
        return (cx + rs * (ex - cx) / d, cy + rs * (ey - cy) / d)
    tr, tl = tp(x0, y0 - h, x0 + OVAL_A, y0), tp(x0, y0 - h, x0 - OVAL_A, y0)
    br, bl = tp(x0, y0 + h, x0 + OVAL_A, y0), tp(x0, y0 + h, x0 - OVAL_A, y0)
    return [br, ("arc", (x0 + OVAL_A + re, y0), tr), ("arc", (x0, y0 + b), tl),
            ("arc", (x0 - OVAL_A - re, y0), bl), ("arc", (x0, y0 - b), br)]


def printed_layers() -> dict:
    """The sign's printed face as solids on the front face (z = T): name -> solid."""
    sys.path.insert(0, str(HERE.parents[1] / "standards"))
    import markings as M
    oval_out = M.outline_face([_oval()])
    band = M.outline_face([M.rounded_rect(BAND[1] - BAND[0], BAND[3] - BAND[2], 0.0, (BAND[0] + BAND[1]) / 2,
                                          (BAND[2] + BAND[3]) / 2), ])
    band = band.cut(oval_out)
    up = ((0.0, 0.0, T), (0.0, 0.0, 1.0), (1.0, 0.0, 0.0))
    out = {"band": M.raised(band.Faces(), *up, INK),
           "oval": M.raised([M.outline_face([_oval(OVAL_RING)])], *up, INK_RED),
           "danger": M.raised(M.boxed_text("DANGER", DANGER_BOXES, "Liberation Sans", "bold"), *up, INK),
           "legend": M.raised(M.boxed_text("HYDROGEN", LEGEND_BOXES, "Liberation Sans", "regular"), *up, INK)}
    holes = cq.Compound.makeCompound([L.cyl(D_HOLE / 2, -1, T + 1, x, y).val() for x, y in HOLES])
    return {k: v.cut(holes) for k, v in out.items()}


def drawing(markings: bool = False) -> cq.Workplane:
    if not markings:
        return plate(W, H, T, HOLES, D_HOLE, R_CORNER, HEADER_H, SCORE)
    v = plate(W, H, T, HOLES, D_HOLE, R_CORNER, HEADER_H, 0.0)        # no score: the band itself marks the edge
    for s in printed_layers().values():
        v = v.union(cq.Workplane("XY").newObject([s]))
    return v.clean()


def parts(markings: bool = False) -> dict:
    """Colored sub-solids for renders: name -> (workplane, color)."""
    if not markings:
        return {"sign": (drawing(), COLORS["sign"])}
    out = {"sign": (plate(W, H, T, HOLES, D_HOLE, R_CORNER, HEADER_H, 0.0), COLORS["sign"])}
    for k, s in printed_layers().items():
        out[k] = (cq.Workplane("XY").newObject([s]), COLORS[k])
    return out


def build(source: str = "auto", markings: bool = False):
    return L.choose(HERE, lambda: drawing(markings), source)


if __name__ == "__main__":
    wp, used = build()
    print(used, [round(x, 2) for x in L.bbox_dims(wp)])
