"""Accu-Glass Products 100201 (9D-K40): ISO NW40 KF flange with a 9-pin subminiature-D feedthrough,
male/male, 5 A, glass-ceramic seal, 304 stainless. Our reconstruction, and the vendor STEP when cached.

Sources: Accu-Glass drawing 100201_3.pdf (rev A, 7/9/2013) and STEP 100201_agp_3.zip from the product
page's Downloads tab (fetched 2026-12-10; not committed: the drawing prohibits reproduction).
Frame: axis z, the seal face at z = 0 facing the vacuum (+z); the air-side D-sub shell toward -z; the D's long axis
along x, its wide side (the 5-pin row) toward +y.

The shape is measured from the maker's STEP (cached privately, otherwise used only to check the drawing; issue 48):
the KF40 flange (edge rounds, 15 degree taper, ring-lip groove with its chamfer), the oval hub behind it, the vacuum
side's oval recess, D pocket and pins, the two 4-40 jackscrew holes on each side (vacuum side: in bosses at the D
pocket's ends, from the recess floor), and the air side's jackscrew ears and D shell. Where the STEP departs from the
drawing or the D-sub standard, the default keeps the drawing: the overall depth (.59 in. on the drawing, 14.71 mm in
the STEP), the pin rows (2.84 mm apart, MIL-DTL-24308, as the 100330 cable's sockets have them; 3.05 in the STEP) and
the tapped holes (drawn at the 4-40 major diameter, the library's thread convention, so screws drawn at their major
diameter touch without overlap; the STEP draws the 2.26 mm tap drill). own(cad_true=True) draws the STEP's values,
the variant check_fidelity.py compares with the file.

own(markings=True) engraves the maker's name round the flange's rim as the STEP does: "Accu-Glass Products, Inc.",
0.127 mm deep (the floors on a 54.61 dia cylinder), capitals 1.398 tall, upright with the seal face down, centered on
the -x side. Each letter is fitted to its box in the STEP (markings.boxed_text, Liberation Sans: Arial's metrics).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))   # cad/library: libcad
sys.path.insert(0, str(HERE.parents[1] / "standards"))   # markings
ROOT = HERE.parents[3]
CACHE = ROOT / "cad/vendor-cache/accu-glass/100201/100201 AGP.stp"

IN = 25.4
FLANGE_T = 0.200 * IN          # drawing section A-A; the STEP's flange back face is at z = -5.08 too
DEPTH_TOTAL = 0.59 * IN        # drawing (the STEP: STEP_DEPTH)
STEP_DEPTH = 14.7066
OVAL_W, OVAL_H = 1.29 * IN, 0.63 * IN   # drawing: 1.29 wide oval, .63 tall air-side shell (kept for reference)

# --- measured on Accu-Glass's STEP (issue 48), in this frame (mm) ---
OD, EDGE_R, RIM_Z = 54.864, 0.254, 2.8531       # flange OD, the rounds at its seal-face and back edges, end of the rim
TAPER_IN = 19.8485                               # 15 deg clamping taper from the rim round down to r 19.85 at z -5.08
GROOVE_ID, GROOVE_OD, GROOVE_DEPTH, GROOVE_CH = 36.6776, 41.402, 2.4892, 0.127   # ring-lip groove; 45 deg chamfer
HUB_C, HUB_R, HUB_Z = 8.369, 7.9756, 12.7       # air-side oval hub: circle centers x = +-8.369, radius, bottom z
RECESS_R, RECESS_DEPTH = 7.1374, 1.0668         # vacuum-side oval recess (same centers as the hub)
POCKET_X, POCKET_Y, POCKET_R, POCKET_Z = 11.8564, 6.35, 2.3876, 5.8928   # vacuum D pocket: ends, sides, rounds, floor
POCKET_CY, FILLET_CY = 3.962, 3.682              # corner round and boss-fillet centers (y); x 9.4688
JACK_X = 12.509                                  # jackscrew holes at (+-12.509, 0): 0.985 in. apart
JACK_D, JACK_TAP_D = 0.112 * IN, 2.2606          # 4-40 major diameter (default) and the STEP's tap drill
VAC_HOLE_BOTTOM, AIR_HOLE_TOP = 6.9088, 7.5946   # blind holes: vacuum side from the recess floor, air side from the ears
EAR_R, EAR_Z = 2.921, 13.6398                    # air-side ears round the holes, from the hub (z -12.7) to z -13.64
EAR_LINES = (((0.2839, 0.9588), 6.4727), ((0.3025, -0.9531), 6.7056),   # (normal, offset) of the ears' flanks
             ((-0.3011, 0.9536), 6.688), ((-0.3058, -0.9521), 6.7464))
D_R, D_UP, D_LO = 3.5306, (5.829, 1.549), (5.24, -1.549)   # air D shell: corner radius, upper and lower corner centers
DIN_R, DIN_UP, DIN_LO, DIN_Z = 2.6416, (5.829, 1.549), (5.29, -1.549), 8.8138   # its inside, floor at z -8.8138
DIN_ODD = (5.767, 1.487, 2.704)                  # the STEP rounds one inside corner (+x, +y) r 2.70, its outline unchanged
PIN_D, PIN_TIP_R, PIN_TOP, PIN_BOTTOM = 0.9398, 0.381, 1.0668, 13.7668   # pins: rounded tips at z -1.0668 and -13.77
PINS = [(x, 1.42) for x in (-5.54, -2.77, 0.0, 2.77, 5.54)] + [(x, -1.42) for x in (-4.155, -1.385, 1.385, 4.155)]
PINS_STEP = ([(x, 1.422) for x in (-5.537, -2.7685, 0.0, 2.7685, 5.537)]
             + [(x, -1.627) for x in (-4.153, -1.3845, 1.3845, 4.153)])

# --- the maker's name engraved on the rim (markings=True), measured on the STEP ---
RIM_TEXT = "Accu-Glass Products, Inc."
RIM_DEPTH, RIM_BASE_Z, RIM_ANGLE = 0.127, -0.825, 180.0   # 0.127 deep; baseline z; text around the -x side
RIM_FONT = ("Liberation Sans", "regular")
T_TOP = 1.30   # the 't' measures 1.379 tall, but the STEP's font sets its crossbar 0.1 lower than Liberation Sans does:
               # squeezed to 1.30, its bar and stem top both sit within 0.08 of the STEP's (fitted)
# each letter's box (u0, u1, v0, v1): u along the text (mm at the rim's radius, from the -x axis, reading with the seal
# face down, so toward -y), v up from the baseline (v = RIM_BASE_Z - z: the letters stand toward the air side)
RIM_BOXES = [(-9.09, -8.055, 0.0, 1.398), (-7.965, -7.237, -0.019, 1.035), (-7.167, -6.439, -0.019, 1.035),
             (-6.314, -5.643, -0.019, 1.017), (-5.48, -5.044, 0.418, 0.581), (-4.917, -3.846, -0.023, 1.418),
             (-3.647, -3.502, 0.0, 1.398), (-3.322, -2.539, -0.021, 1.035), (-2.468, -1.778, -0.019, 1.036),
             (-1.67, -0.98, -0.019, 1.036), (-0.327, 0.544, 0.001, 1.398), (0.725, 1.18, 0.001, 1.036),
             (1.197, 1.977, -0.018, 1.035), (2.086, 2.812, -0.019, 1.398), (3.024, 3.701, -0.019, 1.017),
             (3.864, 4.59, -0.018, 1.035), (4.626, 5.043, -0.018, T_TOP), (5.096, 5.787, -0.019, 1.036),
             (5.966, 6.15, -0.272, 0.2), (6.93, 7.075, 0.0, 1.398), (7.329, 8.001, 0.0, 1.035),
             (8.164, 8.892, -0.019, 1.035), (9.053, 9.198, 0.001, 0.2)]


def rim_text_tool(shift: float = 0.0):
    """The cut tool for the rim lettering; shift moves it along the text (mm at the rim), for a sibling part whose
    STEP sets the same lettering a little further round."""
    import markings as M
    boxes = [(u0 + shift, u1 + shift, v0, v1) for u0, u1, v0, v1 in RIM_BOXES]
    faces = M.boxed_text(RIM_TEXT, boxes, *RIM_FONT)
    return M.rim_tool(faces, OD / 2, RIM_DEPTH, RIM_ANGLE, RIM_BASE_Z, reading=-1)


def _arc_pt(c, r, deg):
    return (c[0] + r * math.cos(math.radians(deg)), c[1] + r * math.sin(math.radians(deg)))


def _path_face(start, segs) -> cq.Workplane:
    """A closed outline in the XY plane: start point, then ('line', end) or ('arc', mid, end) segments."""
    wp = cq.Workplane("XY").moveTo(*start)
    for s in segs:
        wp = wp.lineTo(*s[1]) if s[0] == "line" else wp.threePointArc(s[1], s[2])
    return wp.close()


def _pocket(z0: float, z1: float) -> cq.Workplane:
    """The vacuum-side D pocket: a rounded rectangle whose two ends bulge inward round the jackscrew bosses, with a
    round of the same radius between each boss and the end wall."""
    r, cx = POCKET_R, POCKET_X - POCKET_R
    c1, c2, cb = (cx, POCKET_CY), (cx, FILLET_CY), (JACK_X, 0.0)
    a = math.degrees(math.atan2(-(c2[1] - cb[1]), cb[0] - c2[0]))        # fillet-to-boss tangent direction (deg)
    t = _arc_pt(c2, r, a)
    right = [("arc", _arc_pt(c1, r, 45), (POCKET_X, POCKET_CY)), ("line", (POCKET_X, FILLET_CY)),
             ("arc", _arc_pt(c2, r, a / 2), t), ("arc", (JACK_X - r, 0.0), (t[0], -t[1])),
             ("arc", _arc_pt((cx, -FILLET_CY), r, -a / 2), (POCKET_X, -FILLET_CY)), ("line", (POCKET_X, -POCKET_CY)),
             ("arc", _arc_pt((cx, -POCKET_CY), r, -45), (cx, -POCKET_Y))]
    pts = [(cx, POCKET_Y)] + [s[-1] for s in right]
    left = [("line", (-cx, -POCKET_Y))]
    for i in range(len(right) - 1, -1, -1):                            # the right side mirrored, walked back up
        s, prev = right[i], pts[i]
        m = (-prev[0], prev[1])
        left.append(("line", m) if s[0] == "line" else ("arc", (-s[1][0], s[1][1]), m))
    face = _path_face((cx, POCKET_Y), right + left)
    return face.extrude(z1 - z0).translate((0, 0, z0))


def _hull(circles, r, z0, z1) -> cq.Workplane:
    """The convex hull of circles (x, y), or (x, y, radius) to override r for one, extruded from z0 to z1."""
    sk = cq.Sketch()
    for c in circles:
        sk = sk.arc((c[0], c[1]), c[2] if len(c) > 2 else r, 0.0, 360.0)
    return cq.Workplane("XY").placeSketch(sk.hull()).extrude(z1 - z0).translate((0, 0, z0))


def _corners(up, lo):
    return [up, (-up[0], up[1]), lo, (-lo[0], lo[1])]


def _ears(z0: float, z1: float) -> cq.Workplane:
    """The air side's jackscrew ears: a rounded rectangle (the D's corners) joined to a disc round each hole by flanks
    tangent to the discs (their angles as the STEP has them)."""
    plate = _hull(_corners(D_UP, (D_UP[0], -D_UP[1])), D_R, z0, z1)
    for (n, d) in EAR_LINES:
        sx, sy = (1 if n[0] > 0 else -1), (1 if n[1] > 0 else -1)
        e = (sx * JACK_X, 0.0)
        c = (sx * D_UP[0], sy * D_UP[1])
        tng = (e[0] + EAR_R * n[0], e[1] + EAR_R * n[1])
        al = math.atan2(n[1], n[0])
        q = math.acos(max(-1.0, min(1.0, (d - (n[0] * c[0] + n[1] * c[1])) / D_R)))
        xs = [(c[0] + D_R * math.cos(al + k * q), c[1] + D_R * math.sin(al + k * q)) for k in (1, -1)]
        x = max(xs, key=lambda p: abs(p[0]))
        lobe = cq.Workplane("XY").polyline([e, tng, x, c]).close().extrude(z1 - z0).translate((0, 0, z0))
        disc = cq.Workplane("XY").center(*e).circle(EAR_R).extrude(z1 - z0).translate((0, 0, z0))
        plate = plate.union(lobe).union(disc)
    return plate


def _pin(x, y, d=PIN_D, tip=PIN_TIP_R, top=PIN_TOP, bottom=PIN_BOTTOM) -> cq.Workplane:
    p = cq.Workplane("XY").center(x, y).circle(d / 2).extrude(bottom - top).translate((0, 0, -bottom))
    return p.edges().fillet(tip)


def own(cad_true: bool = False, pins=None, pin_d: float = PIN_D, pin_tip: float = PIN_TIP_R,
        pin_ends=(PIN_TOP, PIN_BOTTOM), markings: bool = False, rim_shift: float = 0.0):
    """cad_true: the STEP's depth, pin rows, tap-drill holes and odd inside corner; pins: [(x, y)] to override the pin
    layout, with pin_d, pin_tip and pin_ends (the pins' vacuum and air ends, mm below the seal face) for 100791;
    markings: the maker's name engraved on the rim (rim_shift: along the text, mm)."""
    depth = STEP_DEPTH if cad_true else DEPTH_TOTAL
    hole_d = JACK_TAP_D if cad_true else JACK_D
    pins = pins if pins is not None else (PINS_STEP if cad_true else PINS)
    # flange: revolved profile (r, z)
    a1 = math.radians(-75.0)                                  # the back round's end, tangent to the 15 deg taper
    rc = OD / 2 - EDGE_R
    prof = (cq.Workplane("XZ").moveTo(0, 0).lineTo(GROOVE_ID / 2, 0).lineTo(GROOVE_ID / 2, -GROOVE_DEPTH)
            .lineTo(GROOVE_OD / 2, -GROOVE_DEPTH).lineTo(GROOVE_OD / 2, -GROOVE_CH).lineTo(GROOVE_OD / 2 + GROOVE_CH, 0)
            .lineTo(rc, 0).threePointArc(_arc_pt((rc, -EDGE_R), EDGE_R, 45), (OD / 2, -EDGE_R))
            .lineTo(OD / 2, -RIM_Z).threePointArc(_arc_pt((rc, -RIM_Z), EDGE_R, -37.5),
                                                  (rc + EDGE_R * math.cos(a1), -RIM_Z + EDGE_R * math.sin(a1)))
            .lineTo(TAPER_IN, -FLANGE_T).lineTo(0, -FLANGE_T).close())
    body = prof.revolve(360, (0, 0, 0), (0, 1, 0))
    hub = cq.Workplane("XY").slot2D(2 * (HUB_C + HUB_R), 2 * HUB_R, 0).extrude(HUB_Z - FLANGE_T + 0.5).translate(
        (0, 0, -HUB_Z))
    body = body.union(hub).union(_ears(-EAR_Z, -HUB_Z + 0.01))
    body = body.union(_hull(_corners(D_UP, D_LO), D_R, -depth, -HUB_Z + 0.01))
    inside = _corners(DIN_UP, DIN_LO)
    if cad_true:
        inside[0] = DIN_ODD
    body = body.cut(_hull(inside, DIN_R, -depth - 0.1, -DIN_Z))
    # vacuum side: oval recess, D pocket, jackscrew holes
    body = body.cut(cq.Workplane("XY").slot2D(2 * (HUB_C + RECESS_R), 2 * RECESS_R, 0).extrude(RECESS_DEPTH + 0.1)
                    .translate((0, 0, -RECESS_DEPTH)))
    body = body.cut(_pocket(-POCKET_Z, -RECESS_DEPTH + 0.01))
    for sx in (-1, 1):
        body = body.cut(cq.Workplane("XY").center(sx * JACK_X, 0).circle(hole_d / 2)
                        .extrude(VAC_HOLE_BOTTOM - RECESS_DEPTH + 0.01).translate((0, 0, -VAC_HOLE_BOTTOM)))
        body = body.cut(cq.Workplane("XY").center(sx * JACK_X, 0).circle(hole_d / 2)
                        .extrude(EAR_Z - AIR_HOLE_TOP + 0.01).translate((0, 0, -EAR_Z - 0.01)))
    for x, y in pins:
        body = body.union(_pin(x, y, pin_d, pin_tip, *pin_ends))
    if markings:
        body = body.cut(cq.Workplane("XY").newObject([rim_text_tool(rim_shift)]))
    return body


def vendor():
    if not CACHE.exists():
        return None
    # seal face at z = 0, shell toward -z; the file has the D's long axis along y: turned 90 deg about z so it runs
    # along x as in this frame (the 5-pin row, on the D's wide side, toward +y; issue 48)
    return cq.importers.importStep(str(CACHE)).rotate((0, 0, 0), (0, 0, 1), 90)


def build(source: str = "auto", **kw):
    """(workplane, source used), the cad/library/libcad.py convention: the maker's CAD from the cache for "vendor",
    otherwise own(), the reconstruction ("drawing"). "auto" keeps the reconstruction too while part.yaml marks the
    file fidelity_only (it is: the STEP's depth and pin rows depart from the drawing; issue 48), as libcad.choose
    does."""
    import libcad as _L          # the render guard: renders and CNT_VENDOR_CAD=off keep the reconstruction (issue 48)
    if source == "vendor" or (source == "auto" and _L.vendor_allowed() and not _L._surfaces_only(HERE)):
        v = vendor()
        if v is not None:
            _L.VENDOR_USED.add(_L.ref_of(HERE))   # arms libcad's write guard in this process
            return v, "vendor"
        if source == "vendor":
            raise FileNotFoundError("vendor CAD not cached: run cad/library/fetch_vendor_cad.py")
    return own(**kw), "drawing"


DATUMS = {
    "seal_face": dict(origin=(0.0, 0.0, 0.0), normal=(0, 0, 1)),
    "vacuum_pins": dict(origin=(0.0, 0.0, -RECESS_DEPTH), normal=(0, 0, 1)),
    "air_connector": dict(origin=(0.0, 0.0, -DEPTH_TOTAL), normal=(0, 0, -1)),
    "vacuum_jackscrews": dict(points=[(-JACK_X, 0.0, -RECESS_DEPTH), (JACK_X, 0.0, -RECESS_DEPTH)], axis=(0, 0, 1),
                              thread="4-40 UNC", depth=VAC_HOLE_BOTTOM - RECESS_DEPTH),
}
